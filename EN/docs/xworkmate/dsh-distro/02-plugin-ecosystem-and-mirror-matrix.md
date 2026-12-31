---
title: "XWorkmate DSH Distribution: Dual-Edition Plugin Matrix, LiteLLM Resource Center, and GitHub Repository Index"
description: Documents XWorkmate v1.2.9 (DSH 0.4.0-rc.1) Local Desktop's 28 built-in default plugins and Cloud-Web Multi-Tenant's 20 lightweight built-in plugins, dsh-litellm-panel (replacing legacy MCP managers), 12 AgentTeams templates, and plugin build contracts.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-02-plugin-ecosystem-and-mirror-matrix
status: published
updated: 2026-12-31
author: Haitao Pan / XWork Technologies LLC
tags:
- xworkmate
- deepseek-harness
- plugins
- litellm
- ecosystem
- cordis
---

# 02. Dual-Edition Plugin Matrix, LiteLLM Resource Center, and GitHub Repository Index

## 1. Three-Tier Plugin Governance & Dual-Edition Scoping

XWorkmate `v1.2.9` (`@deepseek-ai/dsh@0.4.0-rc.1`, Cordis `~4.3.0`) governs plugins in three tiers via `dsh-distro/distro.manifest.json`, `dsh-distro/profile/package.json`, `dsh-distro/profile/cordis.patch.cloud-web.yml`, and `dsh-distro/scripts/verify-distro.mjs`, strictly scoping **Local Desktop** vs. **Cloud-Web Multi-Tenant**:

| Tier | Count | Enabled by Default | User-Toggleable | Removable | Declaration Location |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **L1: Core distribution plugins (`distroPlugins`)** | 4 | Yes | No (core) | No | `distro.manifest.json -> distroPlugins` |
| **L2: Built-in default extensions (`defaultPlugins`)** | 24 (**28** Desktop manifest entries; **20** Cloud-Web lean baseline) | Yes (`enabled: true`) | Yes (`userToggleable: true`) | No (`removable: false`) | `distro.manifest.json -> defaultPlugins` |
| **L3: Standalone optional plugins (`optionalPlugins` / external repos)** | On demand | No (`builtIn: false`) | Yes | Yes | `optionalPlugins` or standalone `shipyard-products/*` repos |

> [!NOTE]
> In `dsh-distro/distro.manifest.json`, `@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync` is listed in both `distroPlugins` and `defaultPlugins`. The `cloud-web` edition excludes 8 local/provider/Claude bundles via `editions.cloud-web.excludedBundles` and disables `ui-cua` and `cua-runtime` via `cordis.patch.cloud-web.yml`, producing the lightweight **20**-plugin baseline for `https://xworkmate-cloud.svc.plus/`.

---

## 2. L1: 4 Core Distribution Plugins (`distroPlugins`)

All live under `dsh-distro/packages/` in [`shipyard-products/xworkmate-app`](https://github.com/shipyard-products/xworkmate-app) via `workspace:*`:

| Package Name | Responsibility | Editions |
| :--- | :--- | :---: |
| `@ai-workspace-lab/dsh-xworkmate-account` | `accounts.svc.plus` SSO/RBAC/TOTP MFA login, secure credential storage, `profile/sync`, and Settings Account view; disables upstream DeepSeek login | `desktop`, `cloud-web` |
| `@ai-workspace-lab/dsh-bridge-connector` | Unified `/acp/rpc` bridge executor strictly bound to account auth state (disconnects immediately on sign-out or missing `BRIDGE_AUTH_TOKEN`) | `desktop`, `cloud-web` |
| `@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync` | Profile snapshot backups, plugin manifest import/export, rollback, and multi-account cloud sync | `desktop`, `cloud-web` |
| `@ai-workspace-lab/xworkmate-ui` | Unified branding (Worky-Bot SVG + dual-theme tokens), lightweight navigation shell, home fusion, and Cloud-Web-only mobile UX (`html[data-xw-surface="cloud-web"]`) | `desktop`, `cloud-web` |

---

## 3. L2: 24 Built-In Default Extensions & Canonical Repo Matrix (`defaultPlugins`)

All entries declare `builtIn: true, enabled: true, userToggleable: true, removable: false` with zero machine-local `file:` / `link:` dependencies:

| # | Package Name | Version / Source | Editions | Purpose Summary | Canonical Repo |
| ---: | :--- | :--- | :---: | :--- | :--- |
| 1 | `dsh-litellm-panel` | `workspace:*` | `desktop`, `cloud-web` | **LiteLLM Resource Center**: unified Gateway / Models / MCP / Skills / Spend tabs with normal-tenant 5-tab read-only view (**replaces retired legacy MCP managers**) | [shipyard-products/dsh-litellm-panel](https://github.com/shipyard-products/dsh-litellm-panel) |
| 2 | `dsh-isolated-workspaces` | `workspace:*` | `desktop`, `cloud-web` | Dual-track shared/isolated workspaces, shared resource pool, auto-seeded **12 AgentTeams templates (`Template 12`)**; Cloud-Web provides same-origin `/space-proxy/` (HTTP + WS `/api/remote.mux` + stale-cookie reauth + `scopeKey` SHA-256 isolation) | [shipyard-products/dsh-isolated-workspaces](https://github.com/shipyard-products/dsh-isolated-workspaces) |
| 3 | `dsh-daily-backup` | `workspace:*` | `desktop`, `cloud-web` | Tenant-scoped daily R2 backup and rollback sync | [shipyard-products/dsh-daily-backup](https://github.com/shipyard-products/dsh-daily-backup) |
| 4 | `dsh-butler-memory` | `workspace:*` | `desktop`, `cloud-web` | Tenant-scoped memory namespace management | [shipyard-products/dsh-butler-memory](https://github.com/shipyard-products/dsh-butler-memory) |
| 5 | `@ai-workspace-lab/dsh-cloud-handoff` | `workspace:*` | `desktop`, `cloud-web` | Seamless Desktop ↔ Cloud-Web session handoff and resumption | [shipyard-products/xworkmate-app](https://github.com/shipyard-products/xworkmate-app) |
| 6 | `@ai-workspace-lab/dsh-connectors` | `workspace:*` | `desktop`, `cloud-web` | Remote MCP & Cloud/DevOps connectors with encrypted `ctx.credentials` storage | [shipyard-products/dsh-connectors](https://github.com/shipyard-products/dsh-connectors) |
| 7 | `dsh-mobile-plugin` | `workspace:*` | `desktop`, `cloud-web` | `/api/mobile/v1` mobile companion API and relay client | [ai-workspace-lab/dsh-mobile-plugin](https://github.com/ai-workspace-lab/dsh-mobile-plugin) |
| 8 | `dshmarket` | `1.89.1` (npm) | `desktop`, `cloud-web` | Plugin marketplace (consolidated into Plugins page `plugins.tab`) | [dsh-market/dsh-market](https://github.com/dsh-market/dsh-market) |
| 9 | `@linxin666/dsh-client-ui-task-board` | `0.4.41` (npm) | `desktop`, `cloud-web` | Multi-column task board, Cron scheduling, Permission Gate, and daily spend guardrails | [shipyard-products/dsh-client-ui-task-board](https://github.com/shipyard-products/dsh-client-ui-task-board) |
| 10 | `@nanmicoder/dsh-agent-teams` | `0.1.34` (npm) | `desktop`, `cloud-web` | AgentTeams multi-agent collaboration engine | [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) |
| 11 | `dsh-better-sidebar` | `0.36.0` (npm) | `desktop`, `cloud-web` | Preferred right/bottom workbench (file preview/edit, terminal, Git, subagents) | [ai-workspace-lab/DSH-better-sidebar](https://github.com/ai-workspace-lab/DSH-better-sidebar) |
| 12 | `dsh-deja` | `0.26.3` (npm) | `desktop`, `cloud-web` | Cross-session long-term memory and `/deja` recall | [ai-workspace-lab/dsh-deja](https://github.com/ai-workspace-lab/dsh-deja) |
| 13 | `dsh-slack` | `0.7.2` (npm) | `desktop`, `cloud-web` | Optional Slack thread approval notifications and audit mirror | [STARDUSTLC666/dsh-slack](https://github.com/STARDUSTLC666/dsh-slack) |
| 14 | `@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync` | `workspace:*` | `desktop`, `cloud-web` | Profile snapshot backup, import/export, rollback, and cloud sync (shared with L1) | [shipyard-products/dsh-profile-backup-rollback-and-cloud-sync](https://github.com/shipyard-products/dsh-profile-backup-rollback-and-cloud-sync) |
| 15 | `@ai-workspace-lab/dsh-xconnect-one` | `workspace:*` | `desktop` | XConnect-One zero-trust overlay connectivity (WireGuard-over-VLESS/XHTTP TLS) | [ai-workspace-xstream/xconnect-one](https://github.com/ai-workspace-xstream/xconnect-one) |
| 16 | `@ai-workspace-lab/dsh-subagent-antigravity` | `workspace:*` | `desktop` | Stateless one-shot Antigravity CLI (`agy`) subagent adapter | [shipyard-products/dsh-subagent-antigravity](https://github.com/shipyard-products/dsh-subagent-antigravity) |
| 17 | `@goodandready/dsh-ollama-cloud-provider` | `0.1.46` (npm) | `desktop` (excluded in `cloud-web`) | Ollama Cloud model provider and quota display | [GooDAnDReaDY/dsh-ollama-cloud-provider](https://github.com/GooDAnDReaDY/dsh-ollama-cloud-provider) |
| 18 | `@ai-workspace-lab/dsh-nvidia-cloud-provider` | `workspace:*` | `desktop` (excluded in `cloud-web`) | NVIDIA NIM cloud model provider | [shipyard-products/dsh-nvidia-cloud-provider](https://github.com/shipyard-products/dsh-nvidia-cloud-provider) |
| 19 | `@ai-workspace-lab/dsh-aistudio-cloud-provider` | `workspace:*` | `desktop` (excluded in `cloud-web`) | Compliant Google AI Studio (Gemini API) provider with matrix-account quota enforcement | [shipyard-products/dsh-aistudio-cloud-provider](https://github.com/shipyard-products/dsh-aistudio-cloud-provider) |
| 20 | `dsh-chat-import` | `0.27.3` (npm) | `desktop` | Import/export resumable conversation history across 25+ AI coding agents | [shipyard-products/dsh-chat-import](https://github.com/shipyard-products/dsh-chat-import) |
| 21 | `@ai-workspace-lab/dsh-browser-use-bundle` | `workspace:*` | `desktop` | Standardized browser-use aggregation bundle | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |
| 22 | `@deepseek-ai/dsh-browser-use` | `0.4.0-rc.1` (npm) | `desktop` (`bundleLayer: false`) | Browser provider registration (mounted by `dsh-browser-use-bundle`) | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |
| 23 | `@deepseek-ai/dsh-experimental-browser-use-playwright-mcp` | `0.4.0-rc.1` (npm) | `desktop` (`bundleLayer: false`) | Per-session isolated Playwright MCP Chromium tools (mounted by `dsh-browser-use-bundle`) | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |
| 24 | `@deepseek-ai/dsh-subagent-claude-code` | `0.4.0-rc.1` (npm) | `desktop` (**strictly banned** in `cloud-web`) | Upstream optional subagent package; Cloud-Web (`allowClaudeSubagent: false`), SRE loops, and A2A Headless Worker enforce zero Anthropic / Claude Code usage | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |

> [!IMPORTANT]
> **Cloud-Web `excludedBundles` & No-Anthropic Compliance**: `cloud-web` explicitly excludes 8 local/provider/Claude bundles and disables `ui-cua` and `cua-runtime`. All multi-tenant, SRE automation, and A2A Headless Worker surfaces strictly enforce **Apache-2.0 / No-Anthropic** compliance.

---

## 4. `dsh-litellm-panel`: Unified LiteLLM Resource Center

[`dsh-litellm-panel`](https://github.com/shipyard-products/dsh-litellm-panel) replaces retired legacy MCP managers by consolidating gateway configuration previously scattered in YAML into a single sidebar panel with **5 tabs**:

1. **LiteLLM (Gateway)**: Connect once with a Gateway Base URL and personal Virtual Key; sensitive inputs collapse after connecting, and toggling the gateway off disables LiteLLM models, installed MCP servers, and gateway-installed skills together. Admins retain `LITELLM_MASTER_KEY` and Salt Key exclusively on the gateway side.
2. **Models**: Select from models authorized for the Virtual Key and write them to the `litellm` provider (`DSH_LITELLM_KEY` stored in the DSH credential store). Properties reflect read-only `model_info` returned by the gateway.
3. **MCP**: Lists authorized MCP servers with install/uninstall toggles; requests proxy through `/<server>/mcp` on LiteLLM so upstream provider secrets never reach the client.
4. **Skill**: Single-toggle install/remove under `~/.dsh/skills` with hot reload. Existing local skills are marked as already present and cannot be overwritten; install sources come solely from the gateway response (arbitrary client URLs are rejected).
5. **Spend**: Summarizes the past month's requests, tokens (per million), and USD spend scoped strictly to the caller's Virtual Key.

For **normal tenants (`visibility: tenant-readonly`)**, the panel renders a **5-tab read-only view** exposing authorized gateway state, models, MCP servers, skills, and spend quotas without allowing global routing edits or exposing upstream secrets.

---

## 5. L3: Optional Plugins (`builtIn: false`)

| Package Name | Purpose | Declaration / Repo |
| :--- | :--- | :--- |
| `@ai-workspace-lab/dsh-gfeature-flags` | Admin/operator feature flags (e.g., `panel-ai-workspace-cloud-web`, canary cohorts) | `distro.manifest.json -> optionalPlugins` |
| `@ai-workspace-lab/dsh-env-sync` | Bidirectional env awareness, Ansible Pull alignment, and PQC archive sync | `distro.manifest.json -> optionalPlugins` |
| `@ai-workspace-lab/dsh-workbench-analytics` | Standalone workbench analytics dashboard (5 views, KPIs, heatmap, recent TaskThreads) | [shipyard-products/dsh-workbench-analytics](https://github.com/shipyard-products/dsh-workbench-analytics) |
| `@ai-workspace-lab/dsh-a2a-bridge` | Standalone A2A & MCP bridge connecting DSH, AGY, and Codex | [shipyard-products/dsh-a2a-bridge](https://github.com/shipyard-products/dsh-a2a-bridge) |
| `@ai-workspace-lab/dsh-subagent-acp` | Standalone ACP subagent for Codex / Gemini CLI (strictly rejects `claude` passthrough) | [shipyard-products/dsh-subagent-acp](https://github.com/shipyard-products/dsh-subagent-acp) |

---

## 6. DSH `0.4.0-rc.1` Plugin Development Contracts

1. **Browser module format (`window.__ModuleLoader__.load`)**:
   - `@deepseek-ai/dsh-client-modules@0.4.0-rc.1` loads browser bundles via a lazy CJS registry. Plugins must emit dual targets with `tsdown` (Node ESM `lib/index.js` + browser CJS wrapper `lib/client.js`).
   - `dsh-distro/scripts/verify-distro.mjs` enforces that every package declaring `dsh.client` emits `window.__ModuleLoader__.load(`.
2. **SDK dependency purity**:
   - Optional standalone plugins must declare `@deepseek-ai/dsh*` under `devDependencies` or `peerDependencies` — never bundle kernel copies inside `dependencies` or hardcode local `file:` / `link:` paths.
3. **Cordis `~4.3.0` service instantiation & credential safety**:
   - Route handlers must hold real `Service` instances (never cast the `ForkScope` returned by `ctx.plugin(...)`).
   - Secrets and OAuth tokens must use `ctx.credentials` (or Cloud-Web Vault KV zero-disk injection) — never `settings.json` or browser-exposed state.

---

## 7. 17 Plugins Listed on `awesome-dsh-plugin` (2026-12-30)

As of **December 30, 2026**, **17 self-maintained DSH plugins** for the XWorkmate / Shipyard ecosystem are officially indexed in [awesome-dsh-plugin](https://awesome-dsh-plugin.com). All repositories live under [`shipyard-products`](https://github.com/shipyard-products) (npm scope `@ai-workspace-lab`) with prebuilt GitHub Release `.tgz` packages for one-line installation.

See the full release announcement and install commands in the blog post: [2026 Wrap-Up: All 17 DeepSeek Harness (DSH) Plugins for XWorkmate APP Are Now Live on the Community Store](/blogs/en/00-global/essays/2026-12-30-17-dsh-plugins-awesome-dsh-plugin/).

| Category | Listed Plugins (Version) |
| :--- | :--- |
| **Workbench & UI (2)** | `dsh-workbench-analytics` (`v0.2.1`), `xworkmate-ui` (`v1.2.0`) |
| **Cloud Model Providers (2)** | `dsh-aistudio-cloud-provider` (`v0.1.1`), `dsh-nvidia-cloud-provider` (`v0.1.40`) |
| **Subagents & Collaboration (2)** | `dsh-subagent-acp` (`v0.1.1`), `dsh-subagent-antigravity` (`v0.1.1`) |
| **Observability & Connectors (3)** | `dsh-connector-otel-prom` (`v0.1.1`), `dsh-connector-owl` (`v0.1.1`), `dsh-connectors` (`v0.1.1`) |
| **Multi-Device Sync & Remote Access (4)** | `dsh-bridge-connector` (`v0.1.0`), `dsh-cloud-handoff` (`v0.1.0`), `dsh-env-sync` (`v0.1.0`), `dsh-xconnect-one` (`v0.1.0`) |
| **SRE, Backup & Release Orchestration (4)** | `dsh-sre-agent-loop` (`v0.1.1`), `dsh-profile-backup-rollback-and-cloud-sync` (`v0.1.1`), `dsh-release-agent-loop` (`v0.1.1`), `dsh-release-orchestrator#dsh-plugin` (`v0.1.1`) |

> [!NOTE]
> The local XWorkmate Desktop `dsh-market` **Installed** count (e.g., 29) includes upstream and built-in plugins alongside the 17 self-maintained plugins listed above.
