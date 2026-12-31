---
title: "2026 Wrap-Up: All 17 DeepSeek Harness (DSH) Plugins for XWorkmate APP Are Now Live on the Community Store"
description: "On December 30, 2026, all 17 DSH plugins built for the XWorkmate / Shipyard ecosystem were officially indexed in awesome-dsh-plugin, consolidated under shipyard-products with prebuilt GitHub Release .tgz packages."
entity: xworkmate
doc_type: blog
lang: en
slug: 17-dsh-plugins-awesome-dsh-plugin
translationKey: 17-dsh-plugins-awesome-dsh-plugin
status: published
date: 2026-12-30
updated: 2026-12-31
author: Haitao Pan / XWork Technologies LLC
cover: /content/00-global/assets/cover-17-dsh-plugins-live.webp
tags:
  - xworkmate
  - deepseek-harness
  - dsh-plugins
  - awesome-dsh-plugin
  - shipyard-products
  - open-source
---

# 2026 Wrap-Up: All 17 DeepSeek Harness (DSH) Plugins for XWorkmate APP Are Now Live on the Community Store

> **Author**: Haitao Pan / XWork Technologies LLC  
> **Published**: 2026-12-30 (Updated: 2026-12-31)

![2026 Wrap-Up: 17 DSH Plugins Live on awesome-dsh-plugin](/content/00-global/assets/cover-17-dsh-plugins-live.webp)

On December 30, 2026, all **17 DeepSeek Harness (DSH) plugins** built for the **XWorkmate / Shipyard** ecosystem were officially indexed in the [awesome-dsh-plugin](https://awesome-dsh-plugin.com) registry.

All repositories have been consolidated under the GitHub organization [`shipyard-products`](https://github.com/shipyard-products) (the npm scope remains `@ai-workspace-lab`). Every plugin ships with prebuilt `.tgz` packages via GitHub Releases for one-line installation, and can also be searched directly in **DSH Market**.

> **Note**: In a local XWorkmate Desktop `dsh-market` view, the **Installed** count (e.g., 29) includes upstream and built-in plugins alongside the **17 plugins I maintain** that were just indexed in `awesome-dsh-plugin`.

---

## 1. Workbench & UI Experience (2)

### 1. `dsh-workbench-analytics` (`v0.2.1`)

Workbench analytics dashboard featuring KPI overview, contribution heatmap, workload trends, and todo board with real-time Chinese/English switching.

- Repo: https://github.com/shipyard-products/dsh-workbench-analytics

```bash
dsh plugin add https://github.com/shipyard-products/dsh-workbench-analytics/releases/download/v0.2.1/ai-workspace-lab-dsh-workbench-analytics-0.2.1.tgz
```

### 2. `xworkmate-ui` (`v1.2.0`)

Branded XWorkmate UI, layout, and home screen experience for DSH.

- Repo: https://github.com/shipyard-products/xworkmate-app/tree/main/dsh-distro/packages/xworkmate-ui

```bash
dsh plugin add https://github.com/shipyard-products/xworkmate-app/releases/download/xworkmate-ui-v1.2.0/ai-workspace-lab-xworkmate-ui-1.2.0.tgz
```

---

## 2. Cloud Model Providers (2)

### 3. `dsh-aistudio-cloud-provider` (`v0.1.1`)

Connects Google AI Studio Gemini models with matrix accounts and per-account quota management.

- Repo: https://github.com/shipyard-products/dsh-aistudio-cloud-provider

```bash
dsh plugin add https://github.com/shipyard-products/dsh-aistudio-cloud-provider/releases/download/v0.1.1/ai-workspace-lab-dsh-aistudio-cloud-provider-0.1.1.tgz
```

### 4. `dsh-nvidia-cloud-provider` (`v0.1.40`)

NVIDIA NIM cloud model provider supporting dynamic model discovery, tool calling, and reasoning streams for DSH `0.4.0-rc.1`.

- Repo: https://github.com/shipyard-products/dsh-nvidia-cloud-provider

```bash
dsh plugin add https://github.com/shipyard-products/dsh-nvidia-cloud-provider/releases/download/v0.1.40/ai-workspace-lab-dsh-nvidia-cloud-provider-0.1.40.tgz
```

---

## 3. Subagents & Collaboration (2)

### 5. `dsh-subagent-acp` (`v0.1.1`)

External ACP subagent plugin supporting Gemini CLI, Codex ACP, and isolated git worktree fixes.

- Repo: https://github.com/shipyard-products/dsh-subagent-acp

```bash
dsh plugin add https://github.com/shipyard-products/dsh-subagent-acp/releases/download/v0.1.1/ai-workspace-lab-dsh-subagent-acp-0.1.1.tgz
```

### 6. `dsh-subagent-antigravity` (`v0.1.1`)

Runs one-shot Google Antigravity subagents via the official Antigravity CLI headless mode.

- Repo: https://github.com/shipyard-products/dsh-subagent-antigravity

```bash
dsh plugin add https://github.com/shipyard-products/dsh-subagent-antigravity/releases/download/v0.1.1/ai-workspace-lab-dsh-subagent-antigravity-0.1.1.tgz
```

---

## 4. Observability & Connectors (3)

### 7. `dsh-connector-otel-prom` (`v0.1.1`)

Vault-managed read-only observability connector for OTel, Prometheus, VictoriaMetrics, Loki, and Alertmanager.

- Repo: https://github.com/shipyard-products/dsh-connector-otel-prom

```bash
dsh plugin add https://github.com/shipyard-products/dsh-connector-otel-prom/releases/download/v0.1.1/ai-workspace-lab-dsh-connector-otel-prom-0.1.1.tgz
```

### 8. `dsh-connector-owl` (`v0.1.1`)

Read-only Guance Owl connector backed by Vault KV v2 credential resolution and a stdio MCP server.

- Repo: https://github.com/shipyard-products/dsh-connector-owl

```bash
dsh plugin add https://github.com/shipyard-products/dsh-connector-owl/releases/download/v0.1.1/ai-workspace-lab-dsh-connector-owl-0.1.1.tgz
```

### 9. `dsh-connectors` (`v0.1.1`)

Remote MCP and cloud connector hub plugin with settings UI and DSH credential store integration.

- Repo: https://github.com/shipyard-products/dsh-connectors

```bash
dsh plugin add https://github.com/shipyard-products/dsh-connectors/releases/download/v0.1.1/ai-workspace-lab-dsh-connectors-0.1.1.tgz
```

---

## 5. Multi-Device Sync & Remote Access (4)

### 10. `dsh-bridge-connector` (`v0.1.0`)

Connects ACP clients to XWorkmate via a unified `/acp/rpc` bridge and XWorkmate account credentials.

- Repo: https://github.com/shipyard-products/xworkmate-app/tree/main/dsh-distro/packages/dsh-bridge-connector

```bash
dsh plugin add https://github.com/shipyard-products/xworkmate-app/releases/download/dsh-bridge-connector-v0.1.0/ai-workspace-lab-dsh-bridge-connector-0.1.0.tgz
```

### 11. `dsh-cloud-handoff` (`v0.1.0`)

Syncs sessions between XWorkmate Desktop and Cloud-Web via cloud relay handoff and incremental resume.

- Repo: https://github.com/shipyard-products/xworkmate-app/tree/main/dsh-distro/packages/dsh-cloud-handoff

```bash
dsh plugin add https://github.com/shipyard-products/xworkmate-app/releases/download/dsh-cloud-handoff-v0.1.0/ai-workspace-lab-dsh-cloud-handoff-0.1.0.tgz
```

### 12. `dsh-env-sync` (`v0.1.0`)

Scans environment manifests, pushes secret-free snapshots, and diffs local vs. Cloud-Web environments.

- Repo: https://github.com/shipyard-products/xworkmate-app/tree/main/dsh-distro/packages/dsh-env-sync

```bash
dsh plugin add https://github.com/shipyard-products/xworkmate-app/releases/download/dsh-env-sync-v0.1.0/ai-workspace-lab-dsh-env-sync-0.1.0.tgz
```

### 13. `dsh-xconnect-one` (`v0.1.0`)

Built-in XConnect-One zero-trust overlay remote connectivity plugin for the XWorkmate DSH distribution.

- Repo: https://github.com/shipyard-products/xworkmate-app/tree/main/dsh-distro/packages/dsh-xconnect-one

```bash
dsh plugin add https://github.com/shipyard-products/xworkmate-app/releases/download/dsh-xconnect-one-v0.1.0/ai-workspace-lab-dsh-xconnect-one-0.1.0.tgz
```

---

## 6. SRE Loops, Backup & Release Orchestration (4)

### 14. `dsh-sre-agent-loop` (`v0.1.1`)

Four-role SRE closed-loop orchestrator with Alertmanager and Owl ingestion, alert deduplication, and Markdown RCA.

- Repo: https://github.com/shipyard-products/dsh-sre-agent-loop

```bash
dsh plugin add https://github.com/shipyard-products/dsh-sre-agent-loop/releases/download/v0.1.1/ai-workspace-lab-dsh-sre-agent-loop-0.1.1.tgz
```

### 15. `dsh-profile-backup-rollback-and-cloud-sync` (`v0.1.1`)

Backs up DSH profiles, exports plugin lists and versions, rolls back state, and supports cross-account cloud sync.

- Repo: https://github.com/shipyard-products/dsh-profile-backup-rollback-and-cloud-sync

```bash
dsh plugin add https://github.com/shipyard-products/dsh-profile-backup-rollback-and-cloud-sync/releases/download/v0.1.1/ai-workspace-lab-dsh-profile-backup-rollback-and-cloud-sync-0.1.1.tgz
```

### 16. `dsh-release-agent-loop` (`v0.1.1`)

Orchestrates DSH plugin build, test, and release workflows across macOS, iOS, Android, Windows, and Linux with store and distribution checks.

- Repo: https://github.com/shipyard-products/dsh-release-agent-loop

```bash
dsh plugin add https://github.com/shipyard-products/dsh-release-agent-loop/releases/download/v0.1.1/ai-workspace-lab-dsh-release-agent-loop-0.1.1.tgz
```

### 17. `dsh-release-orchestrator#dsh-plugin` (`v0.1.1`)

Coordinates 5-platform DSH plugin releases via Cordis host and client plugins.

- Repo: https://github.com/shipyard-products/dsh-release-orchestrator/tree/main/packages/dsh-plugin

```bash
dsh plugin add https://github.com/shipyard-products/dsh-release-orchestrator/releases/download/dsh-release-orchestrator-v0.1.1/ai-workspace-lab-dsh-release-orchestrator-0.1.1.tgz
```

---

From cloud model providers, observability connectors, and cross-device handoff to SRE closed-loop automation and 5-platform release orchestration, this plugin suite powers our daily Desktop and Cloud-Web workflows.

Browse and try them on https://awesome-dsh-plugin.com, and feel free to open issues or PRs at https://github.com/shipyard-products.

For architecture and dual-edition governance details, see the product documentation: [Dual-Edition Plugin Matrix, LiteLLM Resource Center, and GitHub Repository Index](/docs/en/xworkmate/xworkmate-dsh-distro-02-plugin-ecosystem-and-mirror-matrix/).
