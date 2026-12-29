---
title: "XWorkmate DSH Distribution: Layered Plugin Governance, 17 Built-In Curated Extensions, and GitHub Mirror Matrix"
description: Documents the 5 first-party distribution plugins, 17 default-enabled non-removable built-in curated extensions, standalone optional plugin dsh-workbench-analytics, the ai-workspace-lab mirror repository inventory, and DSH 0.2.2-rc.5 plugin build contracts.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-02-plugin-ecosystem-and-mirror-matrix
status: published
tags:
- xworkmate
- deepseek-harness
- plugins
- ecosystem
- cordis
---

# 02. Layered Plugin Governance, 17 Built-In Curated Extensions, and GitHub Mirror Matrix

## 1. Three-Tier Plugin Governance Strategy

Through `dsh-distro/distro.manifest.json`, `dsh-distro/profile/package.json`, and `dsh-distro/scripts/verify-distro.mjs`, the XWorkmate DSH distribution strictly partitions all plugins into three tiers:

| Tier | Count | Enabled by Default | User-Toggleable | Removable | Declaration Location |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **L1: First-party distribution plugins** | 5 | Yes | No (distribution core) | No | `distro.manifest.json -> distroPlugins` + `dsh-distro/packages/*` |
| **L2: Built-in curated extensions** | 17 | Yes (`enabled: true`) | Yes (`userToggleable: true`) | No (`removable: false`) | `distro.manifest.json -> defaultPlugins` + `dsh-distro/packages/*` |
| **L3: Standalone optional plugins** | On demand | No (user-installed) | Yes | Yes (`builtIn: false`) | Independent GitHub repositories, installed under `$DSH_HOME/profiles/<profile>/` |

---

## 2. L1: 5 First-Party Core Distribution Plugins

All located under `dsh-distro/packages/` in the `xworkmate-app` repository and included in the pnpm monorepo via `workspace:*`:

| Package Name | Responsibility | Key Routes / Slots |
| :--- | :--- | :--- |
| `@ai-workspace-lab/dsh-svcplus-account` | `accounts.svc.plus` login, TOTP MFA, secure credential storage, `profile/sync`, and the Settings Account page; disables upstream `deepseek-account` and `ui-settings-account` via `cordis.patch.yml` | `/plugins/svcplus-account/{state,login,mfa,mfa/cancel,sync,signout}`; `settings.section` (`svcplus-account`) |
| `@ai-workspace-lab/dsh-bridge-connector` | Unified `/acp/rpc` bridge executor strictly bound to `ctx.svcplusAccount` (disconnects immediately on sign-out or missing `BRIDGE_AUTH_TOKEN`) | Host Cordis service (no standalone UI) |
| `@ai-workspace-lab/xworkmate-ui-brand` | Disables upstream `ui-brand-official` and provides Worky-Bot brand mark, wordmark, and light/dark CSS variables | `sidebar.brand.mark`, `sidebar.brand.name`, `conversation.hero.brand.mark` |
| `@ai-workspace-lab/xworkmate-ui-layout` | Lightweight desktop shell navigation, top-bar utilities, native bridge client, and establishes `dsh-better-sidebar` as the sole preferred right workbench sidebar | `sidebar.panellist`, `conversation.session.header.utilities`, `sidebar.footer.action` |
| `@ai-workspace-lab/xworkmate-ui-home` | Empty-session home fusion zone and 4 quick-launch distribution cards (`dsh-chat-import` / `dsh-deja` / `dsh-agent-teams` / `ds-harness-remote`) | `conversation.input.dock`, `main` |

---

## 3. L2: 17 Built-In Curated Extensions and `ai-workspace-lab` Mirror Matrix

All 17 items are explicitly declared in `dsh-distro/distro.manifest.json -> defaultPlugins` with `builtIn: true, enabled: true, userToggleable: true, removable: false`, each with a corresponding wrapper directory in `dsh-distro/packages/` and zero machine-local `file:`/`link:` dependencies:

| # | Package Name | Version / Source | Purpose | `bundleLayer` | Org Mirror Repository |
| ---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `@ai-workspace-lab/dsh-xconnect-one` | `workspace:*` | Built-in XConnect-One zero-trust intranet connectivity (WireGuard-over-VLESS/XHTTP TLS) and settings page | `true` | [ai-workspace-xstream/xconnect-one](https://github.com/ai-workspace-xstream/xconnect-one) |
| 2 | `dshmarket` | `1.85.1` (npm) | Third-party plugin marketplace (merged into the Plugins page `plugins.tab` by default) | `true` | [ai-workspace-lab/dsh-market](https://github.com/ai-workspace-lab/dsh-market) |
| 3 | `@ai-workspace-lab/dsh-connectors` | `workspace:*` | Remote MCP & Cloud/DevOps Connectors (GitHub/Gitea/GitLab/Vault/Cloudflare/GCP, etc.) | `true` | [ai-workspace-lab/dsh-connectors](https://github.com/ai-workspace-lab/dsh-connectors) |
| 4 | `@ai-workspace-lab/dsh-subagent-antigravity` | `workspace:*` | Antigravity ACP subagent provider (`agy acp`) | `true` | [ai-workspace-lab/dsh-subagent-antigravity](https://github.com/ai-workspace-lab/dsh-subagent-antigravity) |
| 5 | `@deepseek-ai/dsh-browser-use` | `0.2.2-rc.5` (npm) | Browser control provider registration (mounted by `dsh-browser-use-bundle`) | `false` | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |
| 6 | `@deepseek-ai/dsh-cua-bundle` | `0.2.2-rc.5` (npm) | macOS Computer Use control and permission setup (`darwin` only) | `true` | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |
| 7 | `@deepseek-ai/dsh-experimental-browser-use-playwright-mcp` | `0.2.2-rc.5` (npm) | Per-session isolated Playwright MCP Chromium tooling (mounted by `dsh-browser-use-bundle`) | `false` | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |
| 8 | `@deepseek-ai/dsh-subagent-claude-code` | `0.2.2-rc.5` (npm) | Official Claude Code Agent SDK subagent | `true` | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |
| 9 | `@goodandready/dsh-ollama-cloud-provider` | `0.1.42` (npm) | Ollama Cloud model integration and quota display | `true` | [ai-workspace-lab/dsh-ollama-cloud-provider](https://github.com/ai-workspace-lab/dsh-ollama-cloud-provider) |
| 10 | `@ai-workspace-lab/dsh-nvidia-cloud-provider` | `workspace:*` | NVIDIA NIM cloud model provider (aligned with `dsh-llm@0.2.2-rc.5` error codes; compatibility alias `@haitaopanhq/dsh-nvidia-cloud-provider`) | `true` | [ai-workspace-lab/dsh-nvidia-cloud-provider](https://github.com/ai-workspace-lab/dsh-nvidia-cloud-provider) |
| 11 | `@linxin666/dsh-client-ui-task-board` | `0.4.22` (npm) | Sidebar multi-column task board and Host-side scheduled execution | `true` | [ai-workspace-lab/dsh-client-ui-task-board](https://github.com/ai-workspace-lab/dsh-client-ui-task-board) |
| 12 | `@nanmicoder/dsh-agent-teams` | `0.1.31` (npm) | AgentTeams multi-agent collaboration teams | `true` | [ai-workspace-lab/dsh-agent-teams](https://github.com/ai-workspace-lab/dsh-agent-teams) |
| 13 | `ds-harness-remote` | `0.6.8` (npm) | End-to-end encrypted remote access and cross-device collaboration (default `serverUrl: https://ai-desktop.svc.plus`) | `true` | [ai-workspace-lab/ds-harness-remote](https://github.com/ai-workspace-lab/ds-harness-remote) |
| 14 | `dsh-better-sidebar` | `0.33.0` (npm) | Preferred right/bottom workbench (file rendering/editing, terminal, Git, and subagents; replaces retired `ui-sidebar-files`) | `true` | [ai-workspace-lab/DSH-better-sidebar](https://github.com/ai-workspace-lab/DSH-better-sidebar) |
| 15 | `@ai-workspace-lab/dsh-browser-use-bundle` | `workspace:*` | Standardized browser capability aggregation bundle (replaces legacy local-path symlinks) | `true` | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |
| 16 | `dsh-chat-import` | `0.26.9` (npm) | Imports historical sessions from Claude Code / Codex / ChatGPT / Cursor / Gemini / OpenCode, etc. | `true` | [ai-workspace-lab/dsh-chat-import](https://github.com/ai-workspace-lab/dsh-chat-import) |
| 17 | `dsh-deja` | `0.25.2` (npm) | Cross-session long-term memory and `/deja` context recall (forked from `deja-vu` and renamed `dsh-deja`) | `true` | [ai-workspace-lab/dsh-deja](https://github.com/ai-workspace-lab/dsh-deja) |

> [!TIP]
> `dsh-browser-use` and `dsh-experimental-browser-use-playwright-mcp` are marked `bundleLayer: false` in the manifest and mounted uniformly by `@ai-workspace-lab/dsh-browser-use-bundle` to prevent route conflicts from inserting the same service twice into `dsh.profile.bundles`.

---

## 4. L3: Standalone Optional Plugin — `@ai-workspace-lab/dsh-workbench-analytics`

To keep the distribution core lean, the **workbench analytics dashboard** from the legacy XWorkmate client has been extracted into a non-built-in DSH plugin repository:

- **Repository URL**: https://github.com/ai-workspace-lab/dsh-workbench-analytics (`main` branch)
- **Positioning**: `dsh.builtIn: false`; excluded from the distribution's `distro.manifest.json` / `profile/package.json`. Users can install it into `$DSH_HOME/profiles/xworkmate-distro` on demand and disable or uninstall it anytime.
- **Core capabilities**:
  - **Host-side read-only aggregation** (`GET /plugins/workbench-analytics/summary?range=all|30d|7d`): Protected by `webServer.verifyDesktop`, reads actual session logs directly under `$DSH_HOME/sessions/` (supporting both `.v4.jsonl.zstd` and `.jsonl`).
  - **5 views**: Overview, Model Analytics, My To-Dos, Projects / Initiatives, and Inbox, with live `All / 30d / 7d` range filtering and a `+` button for new sessions.
  - **Overview dashboard**: 2×4 KPI cards (`TaskThreads` / Messages / Total Tokens / Active Days / Pending / Active Initiatives / Archived Artifacts / Top Model), a 52-week GitHub-style activity contribution heatmap, a recent `TaskThreads` table with fixed column width overlap and truncation issues, and a right-side insights rail (7-day workload trend, weekly rhythm progress ring, and AI curation tips).

---

## 5. Strict DSH `0.2.2-rc.5` Plugin Development Contracts

Every newly integrated or custom-built DSH plugin must satisfy these three hard rules:

1. **Browser module format (`window.__ModuleLoader__.load`)**:
   - `@deepseek-ai/dsh-client-modules@0.2.2-rc.5` uses a lazy CJS module registry to load browser code and **does not support bare ESM `import ... from "react"` emitted directly by `tsc`**.
   - Dual-target builds via `tsdown` are mandatory:
     - Node target: `lib/index.js` (ESM + `.d.ts`).
     - Browser target: `lib/client.js` (CJS, `platform: 'browser'`, keeping only `@deepseek-ai/cordis`, `react`, and `react/jsx-runtime` as externals), wrapped with `banner` / `intro` / `footer`:
       ```js
       window.__ModuleLoader__.load({ id: "<package-name>", factory: (require) => {
         var module = { exports: {} }; var exports = module.exports;
         // bundled code
         return module.exports;
       } });
       ```
   - `dsh-distro/scripts/verify-distro.mjs` includes a static gate verifying that every workspace package declaring `dsh.client` emits `window.__ModuleLoader__.load(` in its `exports["./client"]` artifact.
2. **Do not import cross-package React components from `./client`**:
   - Browser `./client` artifacts contain the `window.__ModuleLoader__` wrapper and cannot be imported directly by other packages in Node/Vitest or `tsdown`. Pure React components shared across packages (such as `XWorkmateBrandMark`) must be extracted into separate modules and exported from the package root entry.
3. **Cordis v4 service instantiation contract**:
   - When registering HTTP routes, hold the real `Service` instance (`const service = new MyService(ctx, config)`). **Never** cast the `ForkScope` returned by `ctx.plugin(MyService, config)` to a service instance, or route handlers will throw `is not a function` when invoking service methods.
