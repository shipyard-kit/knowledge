---
title: "XWorkmate DSH Distribution: Flutter Thin Shell, Embedded Runtime, and Launcher Architecture"
description: Details the narrowed responsibilities of the Flutter thin shell, DshRuntimeSupervisor lifecycle and readiness probing, host.mjs persistence syncing for user-installed plugins, and the minimal allowlisted NativeBridge security model.
entity: xworkmate
doc_type: architecture
lang: en
slug: xworkmate-dsh-distro-01-architecture-and-thin-shell
status: published
updated: 2026-12-30
tags:
- xworkmate
- flutter
- deepseek-harness
- runtime
- security
---

# 01. Flutter Thin Shell, Embedded Runtime, and Launcher Architecture

## 1. Clean-Cut Slimming and Thin-Shell Boundaries

After transitioning to a DeepSeek Harness distribution, `xworkmate-app` strictly enforces a **No Backward Compatibility** policy:

- **Full decommissioning**: Removed 313 legacy Flutter business code files (including `lib/app/**`, `lib/features/**`, `lib/runtime/**`, `lib/widgets/**` with all legacy sidebars and drawers, `lib/theme/**`, `lib/models/**`, `lib/i18n/**`, and orphaned legacy packages `packages/flutter_webrtc_no_ios/` and `tool/`).
- **Retained thin-shell modules** (`pubspec.yaml` retains only `webview_flutter`, `url_launcher`, `file_selector`, `flutter_secure_storage`, `http`, `path_provider`, `package_info_plus`, and `uuid`):
  - `lib/main.dart`: Thin-shell entry point.
  - `lib/shell/dsh_runtime_supervisor.dart`: Local DSH Node host process supervisor and mobile remote HTTPS validator.
  - `lib/shell/native_bridge.dart`: Minimal allowlisted JS↔Native channel handler.
  - `lib/shell/shell_webview_page.dart`: WebView container, first-launch loading state, redacted log failure panel, and retry button.
  - `lib/shell/shell_app.dart`: Top-level shell composition and lifecycle management.

### Desktop vs. Mobile Runtime Modes

| Platform | Runtime Source | Transport Security Boundary | Behavior When Unconfigured |
| :--- | :--- | :--- | :--- |
| **Desktop** (macOS / Windows 10/11 / Linux: Debian 13 / Ubuntu 26.04 LTS / Fedora 44) | Bundled `Contents/Resources/dsh-runtime/` inside the app package (self-contained Node `v24.20.0` + `dist/host.mjs` + `profile/`, 28 built-in default plugins) | Strictly bound to `127.0.0.1:<ephemeral_port>` (HTTP allowed on loopback only) | Enters `error` state directly if the embedded runtime is missing; never silently falls back to an external address |
| **Cloud-Web Multi-Tenant** ([`https://xworkmate-cloud.svc.plus/`](https://xworkmate-cloud.svc.plus/)) | Zero-Docker lightweight `cloud-web .tar.gz` bundle (20 lightweight built-in plugins; no local GUI/CUA) | Same-origin `/space-proxy/` (HTTP + WS `/api/remote.mux` + stale-cookie reauth + `scopeKey` SHA-256 isolation) | Rejects unauthenticated requests failing SSO/RBAC |
| **Mobile** (iOS / Android) | Does not spawn a local Node process; connects to a configured remote HTTPS endpoint (e.g. `https://ai-desktop.svc.plus`) | Enforces `https://` and forbids credentials embedded in URLs; rejects any non-TLS downgrade | Remains in `disconnected` state when unconfigured |

---

## 2. `DshRuntimeSupervisor` Process Supervision and Readiness Contract

### 1. Isolated User Home (`$DSH_HOME`)

- On macOS, the default isolated directory is `plus.svc.xworkmate/dsh-home/` under Application Support, completely separate from official DeepSeek Harness's `~/.dsh/`.
- Calls `prepareUserHome()` before launch:
  - Syncs only the distribution layer (`distro/distro.manifest.json` and `distro/profile/`).
  - Permanently preserves user data directories: `sessions/`, `memory/`, `workspace/`, `storages/`, and `.credentials.yaml`.

### 2. Startup, Token Capture, and Redirect-Free Readiness Probing

1. The supervisor allocates an ephemeral free loopback port and generates a 256-bit random `DSH_AUTH_TOKEN` (passed solely via child process environment variables; strictly forbidden in CLI arguments).
2. Spawns `node <runtimeDir>/dist/host.mjs --host 127.0.0.1 --port <port> --home <userHomeDir>`.
3. After starting, `@deepseek-ai/dsh-web-app@0.4.0-rc.1` prints to stdout:
   ```text
   dsh web: http://127.0.0.1:<port>/?token=<process_token>
   ```
   The supervisor parses this loopback URL and immediately adds `<process_token>` to its redaction list (replaced with `[REDACTED]` in both the log buffer and `DshRuntimeState.toString()`).
4. **Critical readiness probe rule (`followRedirects = false`)**:
   - DSH Web responds to `GET /?token=<process_token>` with `302/303` + `Set-Cookie: dsh-auth-...; HttpOnly; SameSite=Strict` + `Location: /`, while requesting `GET /` directly without the cookie returns `401 Unauthorized`.
   - In `_waitForReadiness()`, the supervisor must use `http.Request('GET', activeProbeUri)..followRedirects = false` together with `_httpClient.send(request)`, marking the host ready immediately when `200 <= status < 400` and draining the response stream. Following redirects by default drops the cookie, causing repeated `401` responses until the 20-second timeout kills the host process.
5. **Crash backoff and graceful shutdown**:
   - If the child process exits unexpectedly after entering `ready`, bounded exponential backoff restarts are performed (default maximum of 3 retries before entering `error` state).
   - Shutdown executes `SIGTERM` -> grace period wait (3 seconds) -> escalation to `SIGKILL` if necessary.

---

## 3. `host.mjs` Launcher and Persistence for User-Installed Plugins

`dsh-distro/dist/host.mjs` establishes the startup sync bridge between the read-only embedded runtime inside the app bundle and the writable `$DSH_HOME/profiles/xworkmate-distro/`.

### Legacy Whole-Directory Symlink Flaw vs. Current Persistence Design

Earlier versions directly overwrote `package.json` and symlinked the entire `profiles/xworkmate-distro/node_modules` directory to the read-only `node_modules` inside the app bundle, causing two problems:
1. Standalone optional plugins installed by users via `dshmarket` or the CLI (such as `@ai-workspace-lab/dsh-workbench-analytics`) could not be written or were wiped on restart.
2. Overwriting inside the bundle violated application signing boundaries.

**Current `host.mjs` sync strategy**:
- **`syncProfilePackageJson()`**:
  - Syncs the distribution's bundled `dependencies` and `dsh.profile.bundles` into the target `package.json`, while **preserving any additional dependency entries and bundle declarations installed by the user**.
  - If `$DSH_HOME/profiles/<profile>/cordis.patch.yml` already exists, user enable/disable preferences for built-in plugins are never overwritten.
- **`syncProfileNodeModules()`**:
  - Maintains the target `node_modules` as a **real writable directory** rather than a single whole-directory symlink.
  - Iterates over top-level entries of the bundled `node_modules`: regular packages are symlinked individually; `@scope` namespaces (such as `@ai-workspace-lab/` and `@deepseek-ai/`) are created as real directories on the target side with each bundled package symlinked individually inside them.
  - Consequently, user-installed optional packages within the same namespace (such as `node_modules/@ai-workspace-lab/dsh-workbench-analytics`) coexist seamlessly with built-in packages and persist across app upgrades and restarts.

---

## 4. Minimal Allowlisted `NativeBridge` Security Contract

The DSH frontend inside the WebView may only invoke the following allowlisted methods via `window.xworkmateNative`, and every call enforces origin validation (allowing only the current trusted loopback or configured HTTPS origin):

| Method Name | Purpose | Security Constraints |
| :--- | :--- | :--- |
| `pickDirectory` | Opens the OS native folder picker (for home/workspace selection) | Must be triggered by user interaction; silent disk scanning is forbidden |
| `openExternalUrl` | Opens external links via the OS default browser | Allows `https://` only; rejects `http://`, `file://`, `javascript:`, and URLs with embedded credentials |
| `revealInFinder` | Reveals a user-specified path in the OS file manager | Restricted to explicit local paths; does not execute arbitrary commands |
| `getPlatformInfo` | Returns OS, architecture, and app version metadata | Read-only with no sensitive data |
| `secureStorageGet / Set / Delete` | Reads/writes OS secure storage (Keychain / Keystore) | Keys must start with the `xworkmate.dsh.` prefix; out-of-scope credential access is forbidden |

Any method not in the allowlist or originating from an untrusted origin is rejected immediately.
