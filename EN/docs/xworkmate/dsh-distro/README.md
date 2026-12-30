---
title: "XWorkmate DeepSeek Harness Distribution: Architecture Overview and Documentation Index"
description: Systematically outlines XWorkmate v1.2.9 built on DeepSeek Harness (dsh@0.4.0-rc.1), covering Local Desktop (28 built-in default plugins) and Cloud-Web Multi-Tenant (20 lightweight built-in plugins), thin-shell runtime, dsh-litellm-panel Resource Center, 12 curated AgentTeams scenario templates, unified auth, and remote service contracts.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-readme
status: published
updated: 2026-12-30
author: Haitao Pan / XWork Technologies LLC
tags:
- xworkmate
- deepseek-harness
- dsh
- distro
- cloud-web
- architecture
- reference
---

# XWorkmate (Out-of-the-Box DeepSeek Harness Distribution) Engineering Reference and Architecture Overview

> [!NOTE]
> This directory consolidates the architectural decisions, verified implementations, dual-edition deployment model, plugin governance boundaries, UI slot specifications, remote service contracts, and build/troubleshooting playbooks for the **XWorkmate DSH distribution** (app version `v1.2.9`, kernel pinned to `@deepseek-ai/dsh@0.4.0-rc.1`, Cordis `~4.3.0`, Node `v24.20.0`). All specs comply with **Apache-2.0 / No-Anthropic** guardrails and contain no sensitive credentials or machine-local absolute paths.

---

## 1. Product Positioning and Core Engineering Principles

`xworkmate-app` is an out-of-the-box **DeepSeek Harness (DSH) distribution** spanning macOS, Windows 10/11, Linux (Debian 13 / Ubuntu 26.04 LTS / Fedora 44), iOS/Android companion apps, and Cloud-Web multi-tenant hosting:

1. **Zero Kernel Patches**:
   - The kernel is pinned to `@deepseek-ai/dsh@0.4.0-rc.1` (Cordis `~4.3.0`, Node `v24.20.0`).
   - All branding, layout, authentication, bridging, multi-tenant isolation, LiteLLM Resource Center, and ecosystem extensions ship as **standard DSH plugins + Cordis patch overlays** — never modifying `@deepseek-ai/*` kernel source code.
2. **Dual Deployment Editions (Local Desktop vs. Cloud-Web Multi-Tenant)**:
   - **Local Desktop (`desktop`)**: Flutter thin shell + embedded DSH Node runtime targeting macOS, Windows 10/11, Debian 13 / Ubuntu 26.04 LTS / Fedora 44; bundles **28** built-in default plugins (including `dsh-aistudio-cloud-provider`, `dsh-ollama-cloud-provider`, `dsh-nvidia-cloud-provider`, `dsh-daily-backup`, `dsh-litellm-panel`, `dsh-isolated-workspaces`, `dsh-butler-memory`, `dsh-cloud-handoff`, etc.) and supports on-demand installation of standalone optional plugins such as `dsh-workbench-analytics`.
   - **Cloud-Web Multi-Tenant (`cloud-web`)**: Hosted at [`https://xworkmate-cloud.svc.plus/`](https://xworkmate-cloud.svc.plus/) (lightweight zero-Docker `cloud-web .tar.gz` artifact); trims down via `editions.cloud-web.excludedBundles` and `cordis.patch.cloud-web.yml` to **20** lightweight built-in default plugins, disables `ui-cua`, `cua-runtime`, and host dotfile importers, and strictly enforces **No Claude** (excludes `@deepseek-ai/dsh-subagent-claude-code`).
   - Cloud-Web security & UX guarantees: tenant/account workspace isolation, **SSO + RBAC + Vault KV zero-disk-secret injection**, same-origin `/space-proxy/` (HTTP + WebSocket `/api/remote.mux` + **per-instance stale-cookie reauth & trailing-slash normalization** + **`scopeKey` SHA-256 isolation**), and Cloud-Web-only mobile UI/UX (`html[data-xw-surface="cloud-web"]`).
3. **Three-Tier Plugin Governance & Unified Resource Center**:
   - **L1 Core Distribution Plugins (`distroPlugins` · 4)**: `@ai-workspace-lab/dsh-xworkmate-account`, `@ai-workspace-lab/dsh-bridge-connector`, `@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync`, and `@ai-workspace-lab/xworkmate-ui`.
   - **L2 Built-In Default Extensions (`defaultPlugins` · 24)**: Covers `dsh-litellm-panel` (unified Gateway / Models / MCP / Skills / Spend Resource Center replacing retired legacy MCP managers), `dsh-isolated-workspaces` (dual-track shared/isolated workspaces & resource pool), `dsh-daily-backup`, `dsh-butler-memory`, `@ai-workspace-lab/dsh-cloud-handoff`, `@ai-workspace-lab/dsh-connectors`, `@nanmicoder/dsh-agent-teams`, `@linxin666/dsh-client-ui-task-board`, `dsh-mobile-plugin`, `dsh-slack`, `dsh-deja`, `dsh-better-sidebar`, `dshmarket`, and more.
   - **L3 Standalone Optional Plugins (`builtIn: false`)**: Such as `@ai-workspace-lab/dsh-gfeature-flags`, `@ai-workspace-lab/dsh-env-sync`, `@ai-workspace-lab/dsh-workbench-analytics`, `@ai-workspace-lab/dsh-a2a-bridge`, and `@ai-workspace-lab/dsh-subagent-acp` — installable and removable on demand without bloating the core baseline.
4. **12 Curated AgentTeams Scenario Templates (Single Source of Truth)**:
   - Maintained in [`https://github.com/shipyard-kit/dsh-workspace-templates`](https://github.com/shipyard-kit/dsh-workspace-templates) with lossless JSON / YAML / MD import & export, auto-seeded into `dsh-isolated-workspaces` as **Template 12**, and supporting one-click isolated workspace instantiation directly from Bot Team.

---

## 2. Overall Architecture Topology

```mermaid
flowchart TB
    subgraph Clients["5-Platform Entry Surfaces"]
        Desktop["Local Desktop Flutter Thin Shell (macOS / Windows 10/11 / Linux)"]
        Mobile["Mobile Companion (iOS / Android · HTTPS Remote)"]
        CloudBrowser["Cloud-Web Browser (Desktop / Mobile html[data-xw-surface='cloud-web'])"]
    end

    subgraph DesktopRT["Local Desktop DSH Runtime (Node 24 + dsh 0.4.0-rc.1)"]
        DCore["28 Built-in Default Plugins + Local CUA / Browser Use / Importers"]
    end

    subgraph CloudRT["Cloud-Web Multi-Tenant Runtime (xworkmate-cloud.svc.plus · Zero-Docker .tar.gz)"]
        Proxy["Same-Origin /space-proxy/ (HTTP + WS /api/remote.mux + Cookie Reauth + scopeKey SHA-256)"]
        CCore["20 Lightweight Built-in Plugins (No-Claude · Enforced Tenant Root)"]
        Proxy --> CCore
    end

    subgraph Remote["*.svc.plus Independent Control Planes & Services"]
        Accounts["accounts.svc.plus (SSO / RBAC / MFA / Profile Sync / XConnect-One)"]
        Vault["HashiCorp Vault KV v2 (Zero-Disk Secret Injection)"]
        BridgeSvc["bridge.svc.plus (xworkmate-bridge: /acp/rpc)"]
        DesktopSvc["ai-desktop.svc.plus (xworkmate-remote-desktop)"]
        LiteLLM["LiteLLM Gateway (Virtual Keys · Models / MCP / Skills / Spend)"]
        Templates["shipyard-kit/dsh-workspace-templates (12 Curated Scenarios SSOT)"]
    end

    Desktop --> DCore
    Mobile -->|"HTTPS + Bearer"| Proxy
    CloudBrowser -->|"SSO Cookie / RBAC"| Proxy

    DCore -->|"HTTPS"| Accounts
    DCore -->|"Unified /acp/rpc"| BridgeSvc
    DCore -->|"ds-harness-remote"| DesktopSvc
    CCore -->|"SSO + RBAC"| Accounts
    CCore -. "Zero-disk secret injection" .-> Vault
    DCore --> LiteLLM
    CCore --> LiteLLM
    Templates -. "Auto-seeded Template 12" .-> DCore
    Templates -. "Auto-seeded Template 12" .-> CCore
```

---

## 3. Documentation Directory Navigation

| Chapter | File | Core Content |
| :--- | :--- | :--- |
| 01 | [01-architecture-and-thin-shell.md](01-architecture-and-thin-shell.md) | Flutter thin-shell architecture, embedded Node/DSH `0.4.0-rc.1` supervisor, `followRedirects = false` readiness probing, token redaction, `host.mjs` user-plugin persistence, and `NativeBridge` security boundaries |
| 02 | [02-plugin-ecosystem-and-mirror-matrix.md](02-plugin-ecosystem-and-mirror-matrix.md) | Desktop 28 built-in default plugins / Cloud-Web 20 lightweight built-in plugins matrix, `dsh-litellm-panel` Resource Center, `dsh-isolated-workspaces` Template 12, `shipyard-products/*` repo matrix, and DSH `0.4.0-rc.1` plugin build contracts |
| 03 | [03-ui-ux-brand-and-slot-architecture.md](03-ui-ux-brand-and-slot-architecture.md) | XWorkmate branding (Worky-Bot SVG + dual-theme palette), DSH `0.4.0-rc.1` slot mapping, Cloud-Web-only mobile UX (`html[data-xw-surface="cloud-web"]`), and `dsh-better-sidebar` boundaries |
| 04 | [04-auth-security-and-remote-services.md](04-auth-security-and-remote-services.md) | `accounts.svc.plus` SSO/RBAC/MFA/sync flow, Vault KV zero-disk-secret injection, fail-closed red lines, same-origin `/space-proxy/` isolation, and three independent remote service contracts |
| 05 | [05-build-verification-and-troubleshooting.md](05-build-verification-and-troubleshooting.md) | DSH `0.4.0-rc.1` distribution build, Cloud-Web `.tar.gz` packaging checks, automated verification gates, and troubleshooting playbook |
| 06 | [agent-teams-scenarios/README.md](agent-teams-scenarios/README.md) | **12 curated AgentTeams scenario templates** master table, SSOT repo `shipyard-kit/dsh-workspace-templates` (lossless JSON/YAML/MD import/export), and open-source/free-first dependency governance |
| 07 | [agent-teams-scenarios/growth/web-growth-seo-ads-loop.md](agent-teams-scenarios/growth/web-growth-seo-ads-loop.md) | Scenario #9 whitepaper (`growth`): website growth, multi-domain SEO/AEO/GEO, ad compliance attribution, and GitOps Canary delivery closed loop |

---

## 4. Core Code Repository Index

| Repository | Role | URL |
| :--- | :--- | :--- |
| `xworkmate-app` | Main XWorkmate DSH `0.4.0-rc.1` distribution repo (Flutter thin shell + `dsh-distro/` + Cloud-Web packaging + `deploy/svc-plus/`) | https://github.com/shipyard-products/xworkmate-app |
| `dsh-workspace-templates` | **Single Source of Truth for 12 AgentTeams scenario templates** (JSON / YAML / MD + `catalog.json` + SHA-256 digests) | https://github.com/shipyard-kit/dsh-workspace-templates |
| `dsh-litellm-panel` | LiteLLM Resource Center plugin (Gateway / Models / MCP / Skills / Spend + normal-tenant 5-tab read-only view) | https://github.com/shipyard-products/dsh-litellm-panel |
| `dsh-isolated-workspaces` | Dual-track shared/isolated workspaces, shared resource pool, and same-origin `/space-proxy/` multi-tenant proxy | https://github.com/shipyard-products/dsh-isolated-workspaces |
| `dsh-daily-backup` | Tenant-scoped daily R2 backup and rollback sync plugin | https://github.com/shipyard-products/dsh-daily-backup |
| `dsh-butler-memory` | Tenant-scoped memory namespace plugin | https://github.com/shipyard-products/dsh-butler-memory |
| `dsh-workbench-analytics` | Standalone optional workbench analytics dashboard plugin (`builtIn: false`) | https://github.com/shipyard-products/dsh-workbench-analytics |
| `dsh-a2a-bridge` | Standalone A2A & MCP bridge plugin connecting DSH, AGY, and Codex | https://github.com/shipyard-products/dsh-a2a-bridge |
| `xworkmate-bridge` | Remote ACP bridge control plane for `bridge.svc.plus` | https://github.com/shipyard-products/xworkmate-bridge |
| `xworkmate-remote-desktop` | Remote desktop and CUA execution node for `ai-desktop.svc.plus` | https://github.com/shipyard-products/xworkmate-remote-desktop |
