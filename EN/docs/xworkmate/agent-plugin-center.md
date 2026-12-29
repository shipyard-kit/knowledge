---
title: "Agent Plugin Center: Download Center, 17 First-Party @ai-workspace-lab Plugins, 7 Recommended Community DSH Plugins, and One-Click Multi-Host Install Guide"
description: Introduces the XWorkTech Download Center (https://xworktech.com/download) and the standalone Agent Plugin Center view (https://xworktech.com/download?product=plugins), listing all 17 first-party @ai-workspace-lab/* plugins from shipyard-products and 7 officially recommended community DSH plugins on npm, detailing host support for DSH, XWorkmate, AGY (Antigravity), Codex, GPT Actions, Grok Build, and QMD, along with three one-click install methods and multi-platform client support notes.
entity: xworkmate
doc_type: guide
lang: en
slug: agent-plugin-center
linkTitle: Agent Plugin Center
status: published
date: 2026-12-27
updated: 2026-12-27
author: 潘海涛
tags:
- xworkmate
- deepseek-harness
- agent-plugin-center
- plugins
- download
- antigravity
- codex
---


> [!NOTE]
> This guide reflects data displayed live on the [Download Center](https://xworktech.com/download) and [Agent Plugin Center](https://xworktech.com/download?product=plugins) as of 2026-12-27. Plugin versions update with npm releases; please refer to the Plugin Center page for the latest versions, install commands, and host integration links.

## 1. Download Center and Agent Plugin Center Overview

### 1.1 Two Entry Points

| Entry Point | URL | Content |
| --- | --- | --- |
| Official Download Center | [https://xworktech.com/download](https://xworktech.com/download) | Multi-platform client download matrix for XConnect-APP, XConnect-One, XWorkmate-APP, and Open Platform; also displays the **Agent Plugin Center** section below |
| Agent Plugin Center (Standalone View) | [https://xworktech.com/download?product=plugins](https://xworktech.com/download?product=plugins) | Displays only the plugin matrix: 17 first-party `@ai-workspace-lab/*` plugins from `shipyard-products` + 7 officially recommended community DSH plugins on npm |

Plugin Center page description: "Covers first-party `@ai-workspace-lab/*` plugins from `shipyard-products` and officially recommended community DSH plugins on npm, marking native AGY (Antigravity), Codex, GPT Actions, DSH, and XWorkmate support with one-click copy install commands."

The page provides two plugin collection tabs and four first-party category filters:

- Collection tabs: **First-Party Plugins (shipyard-products · 17)**, **Recommended Community DSH Plugins (official npm) 7**.
- Category filters: **All**, **Release & Ops**, **Multi-Agent & Bridges**, **Models & Connectors**, **Workbench & Sync**.
- Host filters: **All Hosts**, **AGY (Antigravity)**, **Codex (GPT)**, **GPT Actions**, **DSH**, **XWorkmate**, **Grok Build**, **QMD**.

### 1.2 Three One-Click Install Methods

Each plugin card in the Plugin Center offers switchable, one-click copyable install commands across three methods (where `<package>` represents the plugin's npm package name):

| Method | Command | When to Use |
| --- | --- | --- |
| `dsh plugin add` | `dsh plugin add <package>` | Install plugins into the DeepSeek Harness (DSH) or XWorkmate workbench (default shown on the page) |
| `npm i -g` | `npm i -g <package>` | Install globally via npm; ideal for CLIs, MCP gateways, and packages invoked directly from the shell |
| `npx` | `npx -y <package>` | Fetch and run temporarily without global installation |

### 1.3 Multi-Host Ecosystem Support Overview

The counts below reflect the Plugin Center's "Supported Hosts" filter across **First-Party Plugins (17)**:

| Host | Supported First-Party Plugins | Representative Plugins |
| --- | :---: | --- |
| DSH | 17 | All 17 first-party plugins |
| XWorkmate | 17 | All 17 first-party plugins |
| AGY (Antigravity) | 6 | 4 release orchestration packages, `dsh-a2a-bridge`, `dsh-chat-import` |
| Codex (GPT) | 6 | 4 release orchestration packages, `dsh-a2a-bridge`, `dsh-chat-import` |
| GPT Actions | 4 | `dsh-release-orchestrator`, `release-orchestrator-core`, `release-orchestrator-mcp`, `release-orchestrator-cli` |
| Grok Build | 3 | `dsh-release-orchestrator`, `release-orchestrator-mcp`, `release-orchestrator-cli` |
| QMD | 2 | `dsh-a2a-bridge`, `dsh-chat-import` |

> [!TIP]
> "Native host support" follows the host badges on each Plugin Center card. For example, `dsh-subagent-antigravity` is a subagent plugin that invokes the `agy` CLI from inside DSH—it is not an AGY host plugin; `dsh-subagent-acp` calls Codex / Gemini CLI over ACP from inside DSH—it is not a Codex host plugin.

### 1.4 Client Device and OS Support

From the "Device & OS Support Notes" at the bottom of the Plugin Center:

- **Supported devices**: Mainstream versions of macOS, Windows, Linux, iOS, and Android.
- **Unsupported devices**: Huawei HarmonyOS is not currently supported.

### 1.5 Relationship to Built-In Plugins in the XWorkmate DSH Distribution

The Plugin Center handles "install-on-demand" plugin distribution, whereas the XWorkmate DSH distribution also maintains its own built-in plugin tiering (5 first-class distribution plugins, 17 built-in curated extensions, and independent optional plugins). See [XWorkmate DSH Distribution: Plugin Tiering Governance, 17 Built-In Curated Extensions, and GitHub Mirror Matrix](/docs/xworkmate/xworkmate-dsh-distro-02-plugin-ecosystem-and-mirror-matrix/). Note that the "17" refers to different sets in each document: in the distribution doc it means built-in curated extensions, while in the Plugin Center it means independently installable first-party `@ai-workspace-lab/*` plugins.

## 2. First-Party Plugin Matrix (`shipyard-products` · 17 `@ai-workspace-lab/*`)

### 2.1 Release & Ops (6)

| Plugin | npm Package | Version | Supported Hosts | Description |
| --- | --- | :---: | --- | --- |
| Multi-Platform Release Orchestrator Plugin | [`@ai-workspace-lab/dsh-release-orchestrator`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-release-orchestrator) | v0.1.0 | DSH, XWorkmate, AGY, Codex, GPT Actions, Grok Build | Multi-host orchestration plugin for releasing across macOS, Windows, Linux, iOS, and Android, with native support for DSH, AGY, Codex, GPT Actions, and Grok Build. Includes AGY Release Ops sidebar plugin + Codex integration + ChatGPT Actions OpenAPI |
| Release Orchestrator Core Engine | [`@ai-workspace-lab/release-orchestrator-core`](https://www.npmjs.com/package/@ai-workspace-lab/release-orchestrator-core) | v0.1.0 | DSH, XWorkmate, AGY, Codex, GPT Actions | Zero-host-dependency core engine, state store, and credential contract library for five-platform release orchestration, backing AGY, Codex, GPT Actions, and DSH |
| Release Orchestrator MCP Gateway | [`@ai-workspace-lab/release-orchestrator-mcp`](https://www.npmjs.com/package/@ai-workspace-lab/release-orchestrator-mcp) | v0.1.0 | DSH, XWorkmate, AGY, Codex, GPT Actions, Grok Build | MCP stdio server and Fail-Closed HTTP/REST gateway for AGY, Codex, ChatGPT Custom GPT Actions, and DSH |
| Release Orchestrator CLI | [`@ai-workspace-lab/release-orchestrator-cli`](https://www.npmjs.com/package/@ai-workspace-lab/release-orchestrator-cli) | v0.1.0 | DSH, XWorkmate, AGY, Codex, GPT Actions, Grok Build | Five-platform release orchestration CLI (`release-orch`) supporting preflight checks, sidebar UI, and one-click AGY / Codex host installation (`install-agy` / `install-host`) |
| Release Agent Loop | [`@ai-workspace-lab/dsh-release-agent-loop`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-release-agent-loop) | v0.1.0 | DSH, XWorkmate | Standalone AgentTeams closed-loop plugin for multi-platform build, test, and release in DSH and XWorkmate. Bundles 3 `SKILL.md` files reusable by AGY / Codex (no native `plugin.json`) |
| SRE Incident Loop Plugin | [`@ai-workspace-lab/dsh-sre-agent-loop`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-sre-agent-loop) | v0.1.0 | DSH, XWorkmate | Standalone SRE incident closed-loop orchestration plugin integrating Alertmanager and observability diagnostics |

Source code and host integration guides for the release orchestration suite are consolidated in [shipyard-products/dsh-release-orchestrator](https://github.com/shipyard-products/dsh-release-orchestrator):

- [AGY Native Plugin](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/agy-plugin/README.md)
- [Codex Integration](https://github.com/shipyard-products/dsh-release-orchestrator/tree/main/integrations/codex-skill)
- [GPT Actions OpenAPI](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/gpt-actions/openapi.yaml)
- [Grok Build Plugin](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/grok-build/plugin.json)

```bash
# DSH / XWorkmate
dsh plugin add @ai-workspace-lab/dsh-release-orchestrator
dsh plugin add @ai-workspace-lab/release-orchestrator-core
dsh plugin add @ai-workspace-lab/release-orchestrator-mcp

# CLI method (release-orch)
npm i -g @ai-workspace-lab/release-orchestrator-cli

dsh plugin add @ai-workspace-lab/dsh-release-agent-loop
dsh plugin add @ai-workspace-lab/dsh-sre-agent-loop
```

Related repositories: [dsh-release-agent-loop](https://github.com/shipyard-products/dsh-release-agent-loop), [dsh-sre-agent-loop](https://github.com/shipyard-products/dsh-sre-agent-loop). For SRE closed-loop design and implementation, see [Composable SRE / OPS Closed-Loop Plugin Overview](/docs/xworkmate/xworkmate-sre-agent-loop-readme/).

### 2.2 Multi-Agent & Bridges (4)

| Plugin | npm Package | Version | Supported Hosts | Description |
| --- | --- | :---: | --- | --- |
| A2A Agent Bridge | [`@ai-workspace-lab/dsh-a2a-bridge`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-a2a-bridge) | v0.1.0 | DSH, XWorkmate, AGY, Codex, QMD | Native A2A bridge plugin across DSH, AGY, and Codex, supporting MCP / JSON-RPC task delegation and structured handoffs. Native AGY plugin + Codex plugin (including MCP and Rules) |
| Multi-Client Chat Import/Export | [`@ai-workspace-lab/dsh-chat-import`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-chat-import) | v0.27.0 | DSH, XWorkmate, AGY, Codex, QMD | Session migration plugin with native AGY, Codex, and DSH support, importing/exporting full histories across 25+ coding assistants. Native AGY sidebar plugin + Codex plugin (verified on both hosts) |
| Antigravity Subagent | [`@ai-workspace-lab/dsh-subagent-antigravity`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-subagent-antigravity) | v0.1.0 | DSH, XWorkmate | Subagent adapter plugin for DSH/XWorkmate to invoke the official Antigravity CLI (`agy`) in headless mode from the workbench. Invokes `agy` CLI inside DSH (not an AGY host plugin) |
| ACP Protocol Subagent | [`@ai-workspace-lab/dsh-subagent-acp`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-subagent-acp) | v0.1.0 | DSH, XWorkmate | Standalone ACP (Agent Client Protocol) subagent plugin for calling external agents like Gemini CLI and Codex from DSH/XWorkmate. Invokes Codex / Gemini CLI over ACP inside DSH (not a Codex host plugin) |

Native host integration links:

| Plugin | AGY Native Plugin | Codex Native Plugin | GitHub |
| --- | --- | --- | --- |
| A2A Agent Bridge | [integrations/antigravity/plugin.json](https://github.com/shipyard-products/dsh-a2a-bridge/blob/main/integrations/antigravity/plugin.json) | [integrations/codex/.codex-plugin/plugin.json](https://github.com/shipyard-products/dsh-a2a-bridge/blob/main/integrations/codex/.codex-plugin/plugin.json) | [shipyard-products/dsh-a2a-bridge](https://github.com/shipyard-products/dsh-a2a-bridge) |
| Multi-Client Chat Import/Export | [integrations/antigravity/plugin.json](https://github.com/shipyard-products/dsh-chat-import/blob/main/integrations/antigravity/plugin.json) | [integrations/codex/.codex-plugin/plugin.json](https://github.com/shipyard-products/dsh-chat-import/blob/main/integrations/codex/.codex-plugin/plugin.json) | [shipyard-products/dsh-chat-import](https://github.com/shipyard-products/dsh-chat-import) |

```bash
dsh plugin add @ai-workspace-lab/dsh-a2a-bridge
dsh plugin add @ai-workspace-lab/dsh-chat-import
dsh plugin add @ai-workspace-lab/dsh-subagent-antigravity
dsh plugin add @ai-workspace-lab/dsh-subagent-acp
```

For A2A bridge protocol and integration design, see [Multi-Agent Cross-Language Collaboration and A2A Service Mesh Overview](/docs/xworkmate/xworkmate-a2a-agent-mesh-readme/).

### 2.3 Models & Connectors (5)

| Plugin | npm Package | Version | Supported Hosts | Description |
| --- | --- | :---: | --- | --- |
| Google AI Studio Model Provider | [`@ai-workspace-lab/dsh-aistudio-cloud-provider`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-aistudio-cloud-provider) | v0.1.0 | DSH, XWorkmate | Provides Google AI Studio cloud model integration for DeepSeek Harness and XWorkmate |
| NVIDIA NIM Model Provider | [`@ai-workspace-lab/dsh-nvidia-cloud-provider`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-nvidia-cloud-provider) | v0.1.39 | DSH, XWorkmate | Provides NVIDIA NIM cloud model integration for DeepSeek Harness and XWorkmate |
| Remote MCP & Cloud Connectors | [`@ai-workspace-lab/dsh-connectors`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-connectors) | v0.1.0 | DSH, XWorkmate | Connector management plugin for remote MCP services, cloud platforms, and DevOps APIs, supporting OAuth and token authentication |
| Guance Cloud Owl Connector | [`@ai-workspace-lab/dsh-connector-owl`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-connector-owl) | v0.1.0 | DSH, XWorkmate | Standalone Guance Cloud Owl observability connector supporting Vault KV credential reads and diagnostic queries |
| OTel / Prometheus Connector | [`@ai-workspace-lab/dsh-connector-otel-prom`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-connector-otel-prom) | v0.1.0 | DSH, XWorkmate | Observability plugin connecting to OpenTelemetry, Prometheus, VictoriaMetrics, Loki, and Alertmanager |

```bash
dsh plugin add @ai-workspace-lab/dsh-aistudio-cloud-provider
dsh plugin add @ai-workspace-lab/dsh-nvidia-cloud-provider
dsh plugin add @ai-workspace-lab/dsh-connectors
dsh plugin add @ai-workspace-lab/dsh-connector-owl
dsh plugin add @ai-workspace-lab/dsh-connector-otel-prom
```

> [!IMPORTANT]
> Model and connector plugins handle third-party API keys, OAuth tokens, or Vault credentials. Always supply them through each host's secure configuration or credential store—never write secrets into documentation, example configs, or repository commits.

### 2.4 Workbench & Sync (2)

| Plugin | npm Package | Version | Supported Hosts | Description |
| --- | --- | :---: | --- | --- |
| Workbench Analytics Dashboard | [`@ai-workspace-lab/dsh-workbench-analytics`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-workbench-analytics) | v0.2.0 | DSH, XWorkmate | Standalone workbench productivity analytics dashboard plugin with KPI summaries and 12-month activity trends |
| Profile Snapshot Backup & Cloud Sync | [`@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync) | v0.1.0 | DSH, XWorkmate | Supports config snapshot backups, plugin manifest import/export, state rollback, and multi-account cloud sync |

```bash
dsh plugin add @ai-workspace-lab/dsh-workbench-analytics
dsh plugin add @ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync
```

## 3. Recommended Community DSH Plugins (Official npm · 7)

The following 7 plugins come from the Plugin Center's "Recommended Community DSH Plugins (official npm)" tab. Names, package names, summaries, versions, and links are verified against the 2026-12-27 page snapshot:

| Plugin | npm Package | Listed Version | Supported Hosts | Purpose | Source |
| --- | --- | :---: | --- | --- | --- |
| DSH Visual Plugin Marketplace | [`dshmarket`](https://www.npmjs.com/package/dshmarket) | 1.89.1 | DSH, XWorkmate | Built-in visual plugin marketplace for DeepSeek Harness to browse, search, and one-click install community plugins | [dsh-market/dsh-market](https://github.com/dsh-market/dsh-market) |
| AgentTeams Multi-Agent Collaboration | [`@nanmicoder/dsh-agent-teams`](https://www.npmjs.com/package/@nanmicoder/dsh-agent-teams) | 0.1.34 | DSH, XWorkmate | Multi-agent team collaboration plugin supporting captain orchestration, member specialization, task dependencies, and messaging | [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) |
| Ollama Cloud Model Provider | [`@goodandready/dsh-ollama-cloud-provider`](https://www.npmjs.com/package/@goodandready/dsh-ollama-cloud-provider) | 0.1.46 | DSH, XWorkmate | Provides Ollama Cloud LLM integration for DeepSeek Harness | [GooDAnDReaDY/dsh-ollama-cloud-provider](https://github.com/GooDAnDReaDY/dsh-ollama-cloud-provider) |
| Multi-Column Task Board UI | [`@linxin666/dsh-client-ui-task-board`](https://www.npmjs.com/package/@linxin666/dsh-client-ui-task-board) | 0.4.40 | DSH, XWorkmate | DSH Web sidebar multi-column task board where cards dispatch directly to live agent sessions and scheduled jobs | [zhu1090093659/dsh-web](https://github.com/zhu1090093659/dsh-web) |
| DSH Mobile Companion Plugin | [`dsh-mobile-plugin`](https://www.npmjs.com/package/dsh-mobile-plugin) | 0.5.226 | DSH | Exposes `/api/mobile/v1` and a relay client to connect desktop DSH configs with mobile companion apps | [WNLUO/dsh-mobile-plugin](https://github.com/WNLUO/dsh-mobile-plugin) |
| Session-Level Repo Watcher Superagent | [`dsh-session-superagent`](https://www.npmjs.com/package/dsh-session-superagent) | 2.0.136 | DSH | Superagent that watches GitHub repository activity and automatically wakes DSH sessions when action items appear | [MYCF711/dsh-session-superagent](https://github.com/MYCF711/dsh-session-superagent) |
| macOS Computer Use Capability Bundle | [`@deepseek-ai/dsh-cua-bundle`](https://www.npmjs.com/package/@deepseek-ai/dsh-cua-bundle) | 0.2.2-alpha.2 (snapshot; check live npm version) | DSH | Official optional macOS Computer Use and system permission configuration bundle. Page note: optional on macOS · verify dsh version compatibility before installing (also see DSH `0.2.2-rc.5` distro matrix) | [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) |

Install commands (the page also lets you toggle to `npm i -g <package>` or `npx -y <package>`):

```bash
dsh plugin add dshmarket
dsh plugin add @nanmicoder/dsh-agent-teams
dsh plugin add @goodandready/dsh-ollama-cloud-provider
dsh plugin add @linxin666/dsh-client-ui-task-board
dsh plugin add dsh-mobile-plugin
dsh plugin add dsh-session-superagent
dsh plugin add @deepseek-ai/dsh-cua-bundle
```

## 4. Multi-Host Quick-Start Guide

### 4.1 DSH / XWorkmate

DSH and XWorkmate support all 17 first-party plugins plus every community recommended plugin tagged for DSH / XWorkmate. Recommended steps:

1. Open the [Agent Plugin Center](https://xworktech.com/download?product=plugins) and filter plugins by category or host.
2. Keep the install mode set to `dsh plugin add` and click copy.
3. Run the copied command in your terminal, for example:

```bash
dsh plugin add @ai-workspace-lab/dsh-connectors
dsh plugin add dshmarket
```

For CLI tooling, switch to `npm i -g`; for one-off execution, use `npx -y`.

### 4.2 AGY (Antigravity)

6 first-party plugins are marked with native AGY support in the Plugin Center:

- Release orchestration: `@ai-workspace-lab/dsh-release-orchestrator`, `@ai-workspace-lab/release-orchestrator-core`, `@ai-workspace-lab/release-orchestrator-mcp`, and `@ai-workspace-lab/release-orchestrator-cli`. See [AGY Native Plugin](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/agy-plugin/README.md); the CLI provides `install-agy` for one-click setup.
- Multi-agent & bridges: `@ai-workspace-lab/dsh-a2a-bridge` ([AGY Native Plugin](https://github.com/shipyard-products/dsh-a2a-bridge/blob/main/integrations/antigravity/plugin.json)) and `@ai-workspace-lab/dsh-chat-import` ([AGY Native Plugin](https://github.com/shipyard-products/dsh-chat-import/blob/main/integrations/antigravity/plugin.json)).

```bash
npm i -g @ai-workspace-lab/release-orchestrator-cli
```

### 4.3 Codex (GPT)

6 first-party plugins are marked with Codex support in the Plugin Center (the same set as AGY):

- 4 release orchestration packages: see [Codex Integration](https://github.com/shipyard-products/dsh-release-orchestrator/tree/main/integrations/codex-skill); the CLI provides `install-host` for one-click host installation.
- `@ai-workspace-lab/dsh-a2a-bridge`: [Codex Native Plugin](https://github.com/shipyard-products/dsh-a2a-bridge/blob/main/integrations/codex/.codex-plugin/plugin.json).
- `@ai-workspace-lab/dsh-chat-import`: [Codex Native Plugin](https://github.com/shipyard-products/dsh-chat-import/blob/main/integrations/codex/.codex-plugin/plugin.json).

`@ai-workspace-lab/dsh-release-agent-loop` bundles 3 `SKILL.md` files reusable by AGY / Codex, but has no native `plugin.json`, so the Plugin Center does not count it under AGY / Codex hosts.

### 4.4 ChatGPT Custom GPT Actions

4 first-party plugins are marked with GPT Actions support in the Plugin Center: `dsh-release-orchestrator`, `release-orchestrator-core`, `release-orchestrator-mcp`, and `release-orchestrator-cli`.

- OpenAPI definition: [GPT Actions OpenAPI](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/gpt-actions/openapi.yaml).
- `release-orchestrator-mcp` provides an MCP stdio server and a Fail-Closed HTTP/REST gateway for ChatGPT Custom GPT Actions, ready to act as an Actions backend.

### 4.5 Grok Build

3 first-party plugins are marked with Grok Build support in the Plugin Center: `dsh-release-orchestrator`, `release-orchestrator-mcp`, and `release-orchestrator-cli`. See the plugin manifest at [Grok Build Plugin](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/grok-build/plugin.json).

### 4.6 QMD

2 first-party plugins are marked with QMD support in the Plugin Center:

- `@ai-workspace-lab/dsh-a2a-bridge`: Cross-host A2A task delegation and structured handoffs.
- `@ai-workspace-lab/dsh-chat-import`: Multi-client session history import/export.

```bash
dsh plugin add @ai-workspace-lab/dsh-a2a-bridge
dsh plugin add @ai-workspace-lab/dsh-chat-import
```

## 5. Multi-Platform Client Downloads and OS Support

The [Official Download Center](https://xworktech.com/download) offers download entry points for the products below. Users can switch between Mainland China (Alibaba Cloud OSS) and Global / Overseas (Cloudflare R2) mirrors based on network conditions, choose direct store-free downloads or app store channels, distinguish stable releases from latest builds, and verify SHA-256 checksums for installers.

| Product | Download Center Listing (2026-12-27) | Quick CLI Install |
| --- | --- | --- |
| XConnect-APP | Cross-platform secure connectivity client covering macOS, Windows, Linux, Android, and iOS; links to Microsoft Store, Google Play, TestFlight, and more | `curl -fsSL https://repo.svc.plus/install.sh \| sh -s -- --product xconnect` |
| XConnect-One | Multi-platform client providing Linux, macOS, and Windows installers | `curl -fsSL https://repo.svc.plus/install.sh \| sh -s -- --product xconnect-one` |
| XWorkmate-APP | Multi-platform client providing Linux and Windows installers | `curl -fsSL https://repo.svc.plus/install.sh \| sh -s -- --product xworkmate` |
| Open Platform | Offline open-source solution documentation package | — |
| Agent Plugin Center | 17 first-party plugins and 7 recommended community DSH plugins, [standalone view](https://xworktech.com/download?product=plugins) | See Sections 1, 2, and 3 |

OS support:

- **Supported devices**: Mainstream versions of macOS, Windows, Linux, iOS, and Android.
- **Unsupported devices**: Huawei HarmonyOS is not currently supported.

## Related Documents

- [XWorkmate Product Documentation Overview](/docs/xworkmate/overview/)
- [XWorkmate DeepSeek Harness Distribution Architecture Overview and Index](/docs/xworkmate/xworkmate-dsh-distro-readme/)
- [XWorkmate DSH Distribution: Plugin Tiering Governance, 17 Built-In Curated Extensions, and GitHub Mirror Matrix](/docs/xworkmate/xworkmate-dsh-distro-02-plugin-ecosystem-and-mirror-matrix/)
- [Multi-Agent Cross-Language Collaboration and A2A Service Mesh Overview](/docs/xworkmate/xworkmate-a2a-agent-mesh-readme/)
- [Composable SRE / OPS Closed-Loop Plugin Overview](/docs/xworkmate/xworkmate-sre-agent-loop-readme/)
