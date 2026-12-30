---
title: "XWorkmate DSH Distribution: Build, Packaging, Automated Verification, and Troubleshooting Playbook"
description: Documents end-to-end build and verification commands for the XWorkmate DSH distribution, 8 real-world engineering issues and root causes resolved during live testing, and installation, persistence, and verification steps for standalone optional plugins.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-05-build-verification-and-troubleshooting
status: published
updated: 2026-12-30
tags:
- xworkmate
- build
- verification
- troubleshooting
- macos
- runbook
---

# 05. Build, Packaging, Automated Verification, and Troubleshooting Playbook

## 1. End-to-End Build and Quality Gates

From the root of the `xworkmate-app` distribution worktree, run the full gate chain in order:

```bash
# 1. DSH distribution workspace install, build, typecheck, and unit tests
pnpm -C dsh-distro install
pnpm -C dsh-distro run build
pnpm -C dsh-distro run typecheck
pnpm -C dsh-distro run test

# 2. Full manifest, dependency closure, client.js format, and dsh --dump-config gate
node dsh-distro/scripts/verify-distro.mjs

# 3. Package self-contained embedded DSH runtime (including Node binary)
node scripts/bundle-dsh-runtime.mjs --bundle-node

# 4. Flutter thin-shell static analysis and unit/widget tests
flutter analyze
flutter test

# 5. One-shot build and signing of macOS XWorkmate.app (--debug skips Release signing/arch check)
bash scripts/build-macos-distro.sh --debug --skip-install
```

### Automated Gate Coverage (`verify-distro.mjs`)

1. Verifies consistency between `distro.manifest.json` and `profile/package.json`.
2. Verifies `defaultPlugins` (24 entries) and `distroPlugins` (4 entries; 28 desktop manifest entries, trimmed to 20 lightweight entries for `cloud-web` via 8 excluded bundles) declare `builtIn: true`, `enabled: true`, `userToggleable: true`, `removable: false`, and that `distroPackageDir` contains a valid `package.json`.
3. Blocks any machine-local path dependencies (forbids `file:` / `link:`).
4. Enforces strict version alignment between all `@deepseek-ai/dsh*` dependencies and `kernel.dshVersion` (`0.4.0-rc.1`).
5. Verifies every workspace package declaring `dsh.client` has compiled a browser bundle containing `window.__ModuleLoader__.load(`.
6. Runs `dsh --profile xworkmate-distro --dump-config` in an isolated temporary `$DSH_HOME`, requiring exit code `0` with no unexpected stderr diagnostics; Cloud-Web additionally checks `cordis.patch.cloud-web.yml` (`ui-cua`/`cua-runtime` disabled, `allowClaudeSubagent: false`).

---

## 2. Eight Engineering Pitfalls Captured During Live Integration

| # | Symptom | Root Cause | Resolution and Regression Guard |
| ---: | :--- | :--- | :--- |
| 1 | `pnpm install` fails with `ERR_PNPM_IGNORED_BUILDS` | pnpm v12 blocks dependencies with native build scripts by default | Explicitly configure `allowBuilds` in `dsh-distro/pnpm-workspace.yaml` (`@deepseek-ai/dsh-subprocess-local`, `esbuild`, `koffi`, `node-pty`) |
| 2 | `dsh-nvidia-cloud-provider` type errors after upgrading to DSH `0.4.0-rc.1` (historically `0.2.2-rc.5`) | Upstream `@deepseek-ai/dsh-llm` changed error code union types | Map `UNSUPPORTED_MODEL` -> `MODEL_UNSUPPORTED` and `PROVIDER_HTTP_ERROR` -> `INVALID_REQUEST` / `MALFORMED_RESPONSE`, and add missing slots type imports |
| 3 | `bundle-dsh-runtime.mjs` hangs over 120 seconds while copying the runtime | `fs.cpSync(..., { dereference: true })` expands pnpm `.pnpm` symlinks causing exponential copy blowup | Change to `{ dereference: false, verbatimSymlinks: true }` to preserve symlink structure |
| 4 | `XWorkmate.app` host process killed ~20 seconds after launch | `DshRuntimeSupervisor` probed `/?token=...` using `http.Client.get()`, automatically following the `302/303` redirect to `/` without preserving `Set-Cookie`, looping on `401` until timeout | Switch to `http.Request('GET', uri)..followRedirects = false` with `_httpClient.send()`, declaring ready immediately on `200–399`, plus add a regression unit test |
| 5 | 5 custom UI plugins fail to load in DSH Web | Compiling `client.tsx` with `tsc` alone produced bare ESM incompatible with `@deepseek-ai/dsh-client-modules`'s lazy CJS protocol | Standardize on `tsdown.config.ts` emitting `window.__ModuleLoader__.load({ id, factory })`, and add static checks to `verify-distro.mjs` |
| 6 | `/plugins/xconnect-one/status` returns HTTP 400 `service.refreshStatus is not a function` | In `dsh-xconnect-one/src/index.ts`, `apply()` called `ctx.plugin(XConnectOneService, config)`, which returns a Cordis `ForkScope` rather than the service instance | Replace with `const service = new XConnectOneService(ctx, config)` and add unit tests covering `apply()` + route invocation |
| 7 | User-installed standalone optional plugins wiped on restart, or `dshmarket` fails writing `node_modules` | `host.mjs` forcibly overwrote `package.json` on every launch and symlinked the entire read-only `node_modules` directory | Upgrade `host.mjs` to `syncProfilePackageJson` (preserving user extensions) + `syncProfileNodeModules` (real writable directory + per-package symlinks) |
| 8 | macOS `flutter build macos --release` reports `does not contain architectures "arm64 x86_64"` | Flutter 3.41.4 `release_unpack_macos` compares `lipo -info` string order (actual fat binary reports `x86_64 arm64`) | `build-macos-distro.sh` supports `--debug` and automatic Debug fallback when Release fails; officially signed Release builds must run on a patched Flutter SDK / CI matrix |

---

## 3. Live Verification Checklist

After packaging and launching `XWorkmate.app`, execute the following non-invasive verification checklist:

1. **Process survives past timeout threshold (> 25 seconds)**:
   - Confirm `XWorkmate`, child process `Contents/Resources/dsh-runtime/node/bin/node ... dist/host.mjs`, and grandchild `@deepseek-ai/dsh/lib/bin.js --profile xworkmate-distro` hold stable PIDs without restart loops.
   - Run `lsof -nP -a -p <dsh_pid> -iTCP -sTCP:LISTEN` to verify it listens only on `127.0.0.1:<port>`.
2. **Auth and business route checks** (launch `host.mjs` from the bundle using a temporary isolated `$DSH_HOME` and ephemeral port to avoid exposing the running main process token):
   - `GET /?token=<proc_token>` (redirects disabled) returns `302`/`303` with `Set-Cookie`.
   - `GET /` with the cookie returns HTTP `200`, and the HTML contains `__DSH_BOOT__` covering all 5 first-party plugins, `dsh-better-sidebar`, and all 17 built-in curated extensions.
   - `GET /plugins/svcplus-account/state` returns HTTP `200` sanitized JSON (default `status: "signed-out"`, no raw token).
   - `GET /plugins/xconnect-one/status` returns HTTP `200` JSON (`enabled: true, builtIn: true, removable: false, userToggleable: true`).
   - Verify `0` stderr lines during boot.

---

## 4. Standalone Optional Plugin Install and Verification Example (`dsh-workbench-analytics`)

Standard workflow for installing a standalone optional plugin (e.g. https://github.com/shipyard-products/dsh-workbench-analytics) into the XWorkmate DSH runtime profile (`$DSH_HOME/profiles/xworkmate-distro`):

1. Ensure `host.mjs` is the version that preserves user plugins (`node_modules` and `@ai-workspace-lab/` are writable directories).
2. Clone from GitHub, run `pnpm install --frozen-lockfile && pnpm run build`, and copy the built `package.json`, `cordis.patch.yml`, and `lib/` into:
   ```text
   $DSH_HOME/profiles/xworkmate-distro/node_modules/@ai-workspace-lab/dsh-workbench-analytics/
   ```
3. Append to `$DSH_HOME/profiles/xworkmate-distro/package.json`:
   - `dependencies["@ai-workspace-lab/dsh-workbench-analytics"] = "github:ai-workspace-lab/dsh-workbench-analytics"`
   - Append `"@ai-workspace-lab/dsh-workbench-analytics"` to `dsh.profile.bundles`
4. Run offline config verification (require empty stderr and confirm `workbench-analytics` is mounted):
   ```bash
   DSH_HOME="$HOME/Library/Application Support/plus.svc.xworkmate/dsh-home" \
     /Applications/XWorkmate.app/Contents/Resources/dsh-runtime/node/bin/node \
     /Applications/XWorkmate.app/Contents/Resources/dsh-runtime/profile/node_modules/@deepseek-ai/dsh/lib/bin.js \
     --profile xworkmate-distro --dump-config | grep -A2 "workbench-analytics"
   ```
5. Restart `XWorkmate.app` to see the Workbench entry in the left sidebar. If no longer needed, remove it from `package.json` and `node_modules/@ai-workspace-lab/dsh-workbench-analytics` to uninstall cleanly without affecting the distribution baseline.
