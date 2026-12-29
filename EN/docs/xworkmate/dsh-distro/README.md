---
title: "XWorkmate DeepSeek Harness Distribution: Architecture Overview and Documentation Index"
description: Systematically outlines XWorkmate's distribution architecture built on DeepSeek Harness (dsh@0.2.2-rc.5), covering the thin-shell runtime, plugin tiers and mirror matrix, branding and slot architecture, accounts.svc.plus auth and three independent remote service contracts, plus the build, verification, and troubleshooting playbook.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-readme
status: published
tags:
- xworkmate
- deepseek-harness
- dsh
- distro
- architecture
- reference
---

# XWorkmate (Out-of-the-Box DeepSeek Harness Distribution) Engineering Reference and Architecture Overview

> [!NOTE]
> This directory consolidates the architectural decisions, verified implementations, plugin governance boundaries, UI slot specifications, remote service contracts, and build/troubleshooting notes for the **XWorkmate DSH distribution** (`xworkmate-dsh-distro` v1.2.0, pinned to `@deepseek-ai/dsh@0.2.2-rc.5`). The docs clearly distinguish **verified implementations** from **independent remote deployments / future evolution contracts**, and contain no sensitive credentials or machine-local absolute paths.

---

## 1. Product Positioning and Core Engineering Principles

`xworkmate-app` has fully transitioned from a heavy Flutter business client to an **out-of-the-box DeepSeek Harness (DSH) distribution**:

1. **Zero Kernel Patches**:
   - The upstream kernel is mirrored at [`ai-workspace-lab/deepseek-harness`](https://github.com/ai-workspace-lab/deepseek-harness), pinned to `0.2.2-rc.5` (Cordis `~4.1.0`, Node `v24.20.0`, pnpm `12.4.2`).
   - All branding, layout, authentication, bridging, networking, and ecosystem extensions are delivered as **standard DSH plugins + Cordis patch layers** without modifying `@deepseek-ai/dsh*` upstream source code.
2. **Thin Native Shell (Flutter)**:
   - `xworkmate-app` retains only the cross-platform window/packaging shell, embedded DSH Node host supervisor (`DshRuntimeSupervisor`), native WebView container, and allowlisted JS↔Native bridge (`NativeBridge`).
   - Following a clean-cut (no backward compatibility) policy, legacy Flutter business UI, desktop controllers, old sidebars/drawers, and old runtime code were removed (313 legacy files deleted).
3. **Three-Tier Plugin Governance Model**:
   - **First-party distribution plugins (5)**: Account auth (`dsh-svcplus-account`), bridge routing (`dsh-bridge-connector`), branding (`xworkmate-ui-brand`), layout (`xworkmate-ui-layout`), and home (`xworkmate-ui-home`).
   - **Built-in curated extensions (17)**: Including the `XConnect-One` zero-trust remote connectivity plugin, third-party plugin marketplace `dshmarket`, `dsh-better-sidebar` preferred workbench sidebar, and 14 core extensions — all enabled by default (`builtIn: true, enabled: true`), individually user-toggleable (`userToggleable: true`), and non-removable (`removable: false`).
   - **Standalone optional plugins (non-built-in)**: Such as the workbench analytics dashboard `@ai-workspace-lab/dsh-workbench-analytics`, maintained in a separate repository, excluded from `distro.manifest.json` / `profile/package.json`, and installable/removable on demand.
4. **Decoupled Auth and Remote Services**:
   - Replaces official DeepSeek login with `https://accounts.svc.plus` (including TOTP MFA and `profile/sync`).
   - Three remote companion services (`bridge.svc.plus`, `ai-desktop.svc.plus`, `mausbot.svc.plus`) each maintain independent Compose, K3s/GitOps, Vault ESO credential paths, and upgrade lifecycles.

---

## 2. Overall Architecture Topology

```mermaid
flowchart TB
    subgraph Shell["XWorkmate Native Thin Shell (Flutter)"]
        App["ShellApp / ShellWebViewPage"]
        Sup["DshRuntimeSupervisor (Loopback + Process Lifecycle)"]
        Bridge["NativeBridge (Allowlisted JS to Native)"]
    end

    subgraph Runtime["Embedded DSH Runtime (Node 24 + dsh 0.2.2-rc.5)"]
        Host["host.mjs (User-Plugin Preserving Profile Sync)"]
        Core["@deepseek-ai/dsh + Cordis 4.1.0"]
        FirstParty["5 First-Party Distro Plugins (svcplus-account, bridge-connector, ui-brand, ui-layout, ui-home)"]
        BuiltIn["17 Built-in Curated Extensions (xconnect-one, dshmarket, dsh-better-sidebar, ...)"]
        Optional["Optional Standalone Plugins (e.g. dsh-workbench-analytics)"]
    end

    subgraph Remote["Independent *.svc.plus Remote Services"]
        Accounts["accounts.svc.plus (SSO / MFA / profile sync / Overlay Control)"]
        BridgeSvc["bridge.svc.plus (xworkmate-bridge: /acp/rpc)"]
        DesktopSvc["ai-desktop.svc.plus (xworkmate-remote-desktop: WebRTC + CUA)"]
        MausBotSvc["mausbot.svc.plus (OpenMausBot behind forward_auth)"]
    end

    App <--> Bridge
    App <-->|"HTTP/WS 127.0.0.1 Auth Cookie"| Core
    Sup -->|"spawn / probe / SIGTERM to SIGKILL"| Host
    Host --> Core
    Core --- FirstParty
    Core --- BuiltIn
    Core -. "user install/uninstall" .-> Optional

    FirstParty -->|"HTTPS Login/MFA/Sync"| Accounts
    FirstParty -->|"Unified /acp/rpc Bearer"| BridgeSvc
    BuiltIn -->|"ds-harness-remote / CUA"| DesktopSvc
    BuiltIn -->|"XConnect-One Overlay"| Accounts
    FirstParty -. "dsh-dbot-mausbot contract" .-> MausBotSvc
```

---

## 3. Documentation Directory Navigation

| Chapter | File | Core Content |
| :--- | :--- | :--- |
| 01 | [01-architecture-and-thin-shell.md](01-architecture-and-thin-shell.md) | Flutter thin-shell architecture, embedded Node/DSH supervisor, `followRedirects = false` readiness probing, token redaction, `host.mjs` user-plugin persistence, and `NativeBridge` security boundaries |
| 02 | [02-plugin-ecosystem-and-mirror-matrix.md](02-plugin-ecosystem-and-mirror-matrix.md) | Complete inventory of 5 first-party plugins + 17 built-in curated extensions + standalone optional plugin (`dsh-workbench-analytics`), `ai-workspace-lab` GitHub mirror matrix, `tsdown` browser module format, and Cordis v4 contract |
| 03 | [03-ui-ux-brand-and-slot-architecture.md](03-ui-ux-brand-and-slot-architecture.md) | XWorkmate branding (Worky-Bot SVG + dual-theme palette), DSH 0.2.2-rc.5 slot mapping, replacing upstream preview/local-build labels, consolidating Marketplace into the Plugins tab, and `dsh-better-sidebar` boundaries |
| 04 | [04-auth-security-and-remote-services.md](04-auth-security-and-remote-services.md) | Full `accounts.svc.plus` login/MFA/sync flow, fail-closed security guardrails, independent deployment specs for `bridge.svc.plus` / `ai-desktop.svc.plus` / `mausbot.svc.plus`, and `dsh-dbot-mausbot` integration contract |
| 05 | [05-build-verification-and-troubleshooting.md](05-build-verification-and-troubleshooting.md) | End-to-end build and verification gate commands, 8 real-world engineering pitfalls and fixes captured during live integration, and standalone optional plugin install/uninstall/verify workflow |
| 06 | [agent-teams-scenarios/README.md](agent-teams-scenarios/README.md) | AgentTeams curated scenario catalog plan, 9+ scenarios matrix including the new `growth` category, 7-dimension config model, and open-source/free-first dependency governance rules |
| 07 | [agent-teams-scenarios/growth/web-growth-seo-ads-loop.md](agent-teams-scenarios/growth/web-growth-seo-ads-loop.md) | Scenario #9 whitepaper (`growth`): website growth, multi-domain SEO/AEO/GEO, ad compliance attribution, and GitOps Canary delivery closed-loop technical design |

---

## 4. Core Code Repository Index

| Repository | Role | URL |
| :--- | :--- | :--- |
| `xworkmate-app` | Main XWorkmate DSH distribution repo (Flutter thin shell + `dsh-distro/` + `deploy/svc-plus/`, active dev branch `feat/dsh-distro-fusion`) | https://github.com/ai-workspace-lab/xworkmate-app |
| `deepseek-harness` | Upstream DSH kernel mirror (baseline `0.2.2-rc.5`) | https://github.com/ai-workspace-lab/deepseek-harness |
| `dsh-workbench-analytics` | Standalone optional workbench analytics dashboard plugin (non-built-in) | https://github.com/ai-workspace-lab/dsh-workbench-analytics |
| `xconnect-one` | Upstream repository for XConnect-One zero-trust intranet connectivity | https://github.com/ai-workspace-xstream/xconnect-one |
| `xworkmate-bridge` | Remote ACP bridge control plane for `bridge.svc.plus` | https://github.com/ai-workspace-lab/xworkmate-bridge |
| `xworkmate-remote-desktop` | Remote desktop and CUA execution node for `ai-desktop.svc.plus` | https://github.com/ai-workspace-lab/xworkmate-remote-desktop |
| `OpenMausBot` | Multi-bot group chat and `@mention` orchestration backend for `mausbot.svc.plus` | https://github.com/ai-workspace-lab/OpenMausBot |
