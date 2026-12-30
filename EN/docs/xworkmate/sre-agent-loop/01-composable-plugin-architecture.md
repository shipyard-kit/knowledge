---
title: Composable Plugin Architecture and Decoupled Extension Specification
description: Defines the responsibility matrix, flexible combination scenarios, Cordis 4.1 optional dependency discovery mechanism, and degradation contracts for the 5 independent optional plugins (builtIn false).
entity: xworkmate
doc_type: architecture
lang: en
slug: xworkmate-sre-composable-plugin-architecture
status: proposed-not-applied
date: 2026-12-02
tags:
- xworkmate
- plugin-architecture
- cordis
- acp
- mcp
- owl
- reference
---

# 01 · Composable Plugin Architecture and Decoupled Extension Specification

> [!NOTE]
> This document is a **planning draft (`proposed-not-applied`)**. All extension plugins follow the validated independent package pattern established by `dsh-workbench-analytics`: `"builtIn": false`, excluded from the `xworkmate-app` core distribution manifest, and with zero modifications to `@deepseek-ai/dsh*` or `@nanmicoder/dsh-agent-teams` source code.

---

## 1. Lego-Style Independent Optional Plugin Matrix

The entire SRE closed-loop system is decomposed into **5 single-responsibility, independently toggleable and publishable** standard DSH plugins:

| Plugin Package | Role | Exposed De Facto Standard Interfaces | Optional Collaborators (Zero Hard Dependencies) | Package Status |
|---|---|---|---|---|
| **`@ai-workspace-lab/dsh-subagent-acp`** | Generic local Code Agent ACP client | ACP (JSON-RPC 2.0 stdio) → `ctx.subagents` (`codex-acp`, `gemini-acp`, `grok-build-acp`) + `acp_readonly_run` / `acp_worktree_repair` tools (Claude Code CLI prohibited) | Standalone; auto-discovers locally installed CLIs and workspace `SKILL.md` | Planned (Phase 1) |
| **`@ai-workspace-lab/dsh-connector-owl`** | Guance Owl CLI adapter plugin | MCP tool proxy + `owl_sync` / `owl_show` / `owl_exec_readonly` / `owl_data_show` | Optionally injects `connectors`, `credentials` (reads Vault-exchanged credentials), optionally loads `owl-diagnostics` Skill | Planned (Phase 2) |
| **`@ai-workspace-lab/dsh-connector-otel-prom`** | Open-source observability stack connector | PromQL / LogQL / TraceQL / Alertmanager Webhook v4 / CloudEvents 1.0 | Optionally injects `connectors`, `credentials` (reads monitoring auth from Vault), adapts `observability.svc.plus` and CNCF stacks | Planned (Phase 2) |
| **`@ai-workspace-lab/dsh-sre-agent-loop`** | 4-Bot AgentTeams closed-loop orchestration package | AgentTeams `profiles` + `toolPolicies` + `quality-gates` + standard alert dedup/triage service + Runbook `SKILL.md` | Optionally discovers observability plugins, ACP/Subagent plugins, `workbenchAnalytics`, `connectors` (Git/Vault), `schedule` | Planned (Phase 3) |
| **`@ai-workspace-lab/dsh-workbench-analytics`** | Workbench board and GitHub sync plugin | `workbenchAnalytics` Host service + `/plugins/workbench-analytics/{summary,board,github/*}` HTTP endpoints | Standalone; provides 5-column board state persistence and GitHub sync for the SRE closed loop | Existing independent optional plugin (incremental extension) |

---

## 2. Typical Composable Combinations (Install on Demand)

Teams can freely combine the plugins above based on their infrastructure setup (commercial Guance Cloud, pure open-source self-hosted stack, or local CLI bridging only):

```mermaid
flowchart LR
  subgraph ComboA["Combo A · Local Coding Enhancement"]
    A1["dsh-subagent-acp"]
  end

  subgraph ComboB["Combo B · Guance Solo Troubleshooting"]
    B1["dsh-connector-owl"]
    B2["dsh-subagent-acp"]
  end

  subgraph ComboC["Combo C · Open-Source Stack 4-Bot Loop"]
    C1["dsh-connector-otel-prom"]
    C2["dsh-subagent-acp"]
    C3["dsh-sre-agent-loop"]
    C4["dsh-workbench-analytics"]
  end

  subgraph ComboD["Combo D · Guance + CodeAgent Full Loop"]
    D1["dsh-connector-owl"]
    D2["dsh-subagent-acp"]
    D3["dsh-sre-agent-loop"]
    D4["dsh-workbench-analytics"]
  end
```

| Combination | Installed Extension Plugins | Runtime Behavior and Degradation Boundary |
|---|---|---|
| **Combo A: Local Code Agent Enhancement Only** | `dsh-subagent-acp` | Inside any XWorkmate chat or default AgentTeams session, invoke local `codex` / `gemini` / `grok-build` CLIs via standard ACP with isolated worktree repairs. |
| **Combo B: Guance Single-Session Troubleshooting** | `dsh-connector-owl` + `dsh-subagent-acp` | Run `owl` queries directly in a single session to pinpoint anomalies, then manually hand off to local Codex / Gemini / Grok-build CLI to inspect related source code without starting a 4-Bot team. |
| **Combo C: Pure Open-Source Observability 4-Bot Loop** | `dsh-connector-otel-prom` + `dsh-subagent-acp` + `dsh-sre-agent-loop` + `dsh-workbench-analytics` | Alertmanager Webhook triggers the 4-Bot closed loop, PromQL/LogQL pinpoints the root cause, and worktree repairs sync to the workbench board and GitLab/GitHub Draft PRs. |
| **Combo D: Guance Owl + 4-Bot Loop** | `dsh-connector-owl` + `dsh-subagent-acp` + `dsh-sre-agent-loop` + `dsh-workbench-analytics` | Reuses Owl CLI and the `owl-diagnostics` Skill in place of the PromQL connector; the same 4-Bot orchestration automatically switches to the Owl channel with zero code changes. |
| **Combo E: Minimal Loop Without Workbench** | Any observability plugin + `dsh-subagent-acp` + `dsh-sre-agent-loop` | When `dsh-workbench-analytics` is not installed, board writes gracefully degrade to structured Markdown reports under `./sre-reports/` and Git Issues without raising errors. |

---

## 3. Cordis 4.1 Plugin Decoupling Contracts (Key Pitfall Guards)

Under the strict service injection model of `dsh@0.4.0-rc.1` (Cordis `~4.3.0`), **all composable plugins must adhere to these 5 runtime contracts**:

### 1. Always Use `ctx.inject([...])` for Optional Service Binding
Cordis `~4.3.0` immediately throws `cannot get property "<service>" without inject` when accessing a property not declared in `export const inject`, and calling `ctx.get('<service>')` directly without declaring injection may return `undefined`.
Therefore, cross-plugin collaboration **must not** place optional plugins directly in the `inject` array (otherwise missing that plugin prevents the entire plugin from starting). Instead, bind and dispose dynamically as follows:

```ts
// Correct pattern: list only core required services in inject; bind all optional services via ctx.inject(...) callbacks
export const inject = ['tools'] // or on the client side: export const inject = ['slots']

export function apply(ctx: Context): void {
  // Register required local capabilities immediately
  registerCoreCapabilities(ctx)

  // Optional: integrate workbench task board (silently skipped if dsh-workbench-analytics is absent)
  ctx.inject(['workbenchAnalytics'], (wbCtx) => {
    const dispose = bindIncidentBoardSync(wbCtx)
    wbCtx.effect(() => dispose, 'sre-agent-loop: workbenchAnalytics')
  })

  // Optional: integrate connector registry and Vault (degrades to local config mode if dsh-connectors is absent)
  ctx.inject(['connectors'], (connCtx) => {
    const dispose = registerConnectorPackage(connCtx)
    connCtx.effect(() => dispose, 'sre-agent-loop: connectors')
  })

  // Optional: integrate standalone scheduler (disables auto patrol/verification creation if dsh-schedule is absent)
  ctx.inject(['schedule'], (schedCtx) => {
    const dispose = bindPostDeployVerification(schedCtx)
    schedCtx.effect(() => dispose, 'sre-agent-loop: schedule')
  })
}
```

### 2. Service Discovery by Capability Prefix and Interface Contract (Interfaces, Not Plugin Names)
The `dsh-sre-agent-loop` orchestration layer does not hardcode specific plugin packages; it probes available components at runtime via **standard capability interfaces**:
- **Observability discovery**: Scans `ctx.tools` (or tools registered in the global MCP registry) for toolsets declaring `sre.observability.read` (e.g., `owl_*`, `prom_*`, `loki_*`, `mcp__<id>__*`), dynamically injecting the currently available tool list into OPS / Alert Bot system prompts.
- **Code Agent discovery**: Reads registered providers from `ctx.subagents` (routing to `codex-acp`, `gemini-acp`, `grok-build-acp` by policy, while remaining compatible with existing `antigravity`; **Claude Code CLI is strictly prohibited, including `custom` command passthrough**). When a member runs in `memberMaxDepth: 0` mode, dispatch goes through the `acp_readonly_run` / `acp_worktree_repair` tool gateway.
- **Git Forge discovery**: Queries enabled `github` / `gitlab` / `gitea` connector instances via `dsh-connectors` first, with all credentials managed by Vault KV v2.

### 3. Package Manifest and Bundling Baseline
- Every plugin's `package.json` must explicitly declare `"dsh": { "builtIn": false, "bundle": { "patch": "./cordis.patch.yml" } }`.
- `dependencies` may only include pure third-party protocol libraries (stateless parsers, Zod/Schemastery, etc.); cross-references to other optional `@ai-workspace-lab/dsh-*` plugins are **prohibited**. `@deepseek-ai/*` contracts belong strictly in `peerDependencies`.
- If a plugin ships Web UI (`./client`), it must be bundled with `tsdown` as a single lazy-loaded CJS bundle wrapped with `window.__ModuleLoader__.load({ id, factory })`, keeping `['@deepseek-ai/cordis', 'react', 'react/jsx-runtime']` in `neverBundle`.
- All Host HTTP routes must be protected by `webServer.verifyDesktop`, and the existing standalone `Automated Tasks` sidebar panel must never be hidden or hijacked.
