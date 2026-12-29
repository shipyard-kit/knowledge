---
title: Local Baseline Verification Summary and Technology Selection Rationale (Read-Only Audit Baseline)
description: Complete record of read-only verification facts for obsyAgentTeams MCP (beak_*), dsh AgentTeam and its plugin ecosystem, the qmd MCP local handoff baseline, Fluxgate, and task-session-orchestrator, along with the rationale for rejecting the obsyAgentTeams foundation in favor of a two-layer decoupled architecture.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-a2a-agent-mesh-00-baseline-audit
status: proposed-not-applied
date: 2026-12-16
tags:
- baseline-audit
- obsyAgentTeams
- dsh
- qmd
- a2a
- fluxgate
- task-session-orchestrator
- reference
---

# 00 · Local Baseline Verification Summary and Technology Selection Rationale (Read-Only Audit Baseline)

> [!NOTE]
> **Document Nature**: This document consolidates the **read-only investigation fact baseline** and **ADR-001 decision derivation** conducted on 2026-12-16 across existing local MCP contracts, `dsh` ecosystem repositories, `.agent-teams` historical archives, and surrounding self-hosted infrastructure. All facts are verified against code and configuration contracts, with no real secrets, tokens, or local absolute paths included.

---

## 1. Local Baseline Verification Summary (Read-Only Fact Baseline)

### 1.1 `obsyAgentTeams` MCP (10 `beak_*` Tools)

- **Tool Contract**: `obsyAgentTeams` MCP exposes 10 `beak_*` tools:
  - Directory & discovery: `beak_list_workspaces`, `beak_list_agents`, `beak_get_agent`, `beak_list_sessions`
  - Conversations & turns: `beak_open_conversation`, `beak_send_message`, `beak_get_turn`, `beak_cancel_turn`
  - Tool approvals: `beak_list_pending_tool_approvals`, `beak_resolve_tool_approval`
- **Control Plane & Protocol Characteristics** (cross-referenced with the `obs-agent` delivery whitepaper and Obsy comparison outline):
  - Although the `obs-agent` container can be self-hosted on Docker / Kubernetes (requiring 3 separate persistent volumes: `/app`, `/var/lib/obs-agent/profile-cache`, and `/app/.owl`), its control plane and session hub are bound to Guance Cloud SaaS (`BEAK_WS_URL` maintains a long-lived connection to `wss://agent-api.guance.com/ws`).
  - `beak_send_message` uses `wait_timeout_seconds` for synchronous waiting and degrades to the `running` state on timeout, requiring the caller to poll `beak_get_turn` and `beak_list_pending_tool_approvals`, with no native SSE streaming return.
  - There is no standard `/.well-known/agent-card.json` capability discovery, and Guance Cloud's official A2A capability remains in Beta / restricted authorization, constrained by workspace credits and commercial edition quotas.

### 1.2 `dsh AgentTeam` and the `dsh` Plugin Ecosystem

1. **Native `AgentTeams` Runtime (`.agent-teams` Historical Archive)**:
   - Persists state via `.agent-teams/<team>/team.json` and `inbox/*.jsonl`, supporting Captain + Worker DAGs, Tool Allow/Deny allowlists, `attemptId` lease re-entrancy guards, and `reviewPolicy`.
   - Measured archives (e.g., `xconnect-edge-sre-audit`) show that it is fundamentally **homogeneous LLM session orchestration within a single DSH host**, relying on ACP for external executors (observed to trip a circuit breaker due to `subagentAcp=no engines`).
2. **Web Workbench & Kanban Ecosystem (`dsh-agents`, `dsh-task-board`, `dsh-task-board-team`)**:
   - `dsh-agents`: Maintains `$DSH_HOME/dsh-agents/ledger.json`, provides 10 `squads_*` / `squad_member_*` tools and `team:squad` prompt context, but subagents are forced to inherit Lead permissions.
   - `dsh-task-board`: Host-authoritative Schema v7 five-column Kanban board, supporting SSE, 5-field Cron / one-shot scheduling, cross-platform sleep prevention, 1–3 level subtask trees, `<<<FREEZE` handoffs, manual Permission Gates, daily `spendBudgetTokens` circuit breaking, and `record-external-outcome` external result registration.
   - `dsh-task-board-team`: Connects to cloud `team-hub` (REST + WS v1.0.0, 15s heartbeat + 60s lease / 20s renewal), deliberately keeping `approval/request` local on the host, but does not provide generic cross-language Agent RPC.
3. **Heterogeneous Extensions & Integration Seams**:
   - `dsh-subagent-antigravity`: Supports only one-shot stateless subprocess execution via `agy -p ... --output-format stream-json` (`inheritsParentContext = false`), without multi-turn `input-required` resumption.
   - `dsh-connectors`: Built-in encrypted credential store (`ctx.credentials`) and remote Streamable HTTP / SSE MCP bridge (`mcp-bridge.ts`, default `callRemoteMcpTool` timeout `60_000` ms).
   - `awesome-dsh-plugin` community references: Already indexes A2A/ACP plugin references including `zyfgood/dsh-a2a`, `ryubyte/dsh-a2a`, `kouyichi/dsh-plugins#dsh-a2a`, and `scottzx/1acp#acp-service`.

### 1.3 IDE/CLI Handoff Baseline and Self-Hosted Foundation

- **Local Handoff Baseline (`qmd-task-coordination`)**: `qmd` MCP (`task_catalog`, `task_resume`, `task_claim`, `task_who`, `task_note`, `task_handoff`) solves memory, decisions, and file-level advisory locks across clients such as Codex / Antigravity / OpenCode within the same Git checkout; it does not handle remote service scheduling.
- **Self-Hosted Gateway & Orchestration Foundation**:
  - **Fluxgate** (Rust + Cloudflare Pingora): Caddyfile-compatible, `5.4 MiB` idle RSS, `34–105 MiB` RSS under high-concurrency long streams (compared to Go GC OOM risk for Caddy on 1 GB nodes), zero-buffer SSE passthrough, and ACME DNS-01 + Vault KV v2 CAS.
  - **`task-session-orchestrator`**: Dual-form microservice using Cloudflare Worker (SQLite Durable Objects) + Go 1.25 (PostgreSQL), already implementing offline signature verification via `accounts.svc.plus/.well-known/jwks.json` (EdDSA/RS256/HS256) and internal `claim/renew/events` lease scheduling with `TASK_SCHEDULER_TOKEN`.

---

## 2. Technology Selection Rationale (Why Not Obsy / Why DSH + A2A)

### 2.1 Why Not Use `obsyAgentTeams MCP` as the Underlying Collaboration Framework?

1. **Positioning Mismatch**: `obsyAgentTeams` (`beak_*`) is a remote conversational proxy interface oriented toward Guance Cloud workspaces. Its control plane is tightly coupled to Guance SaaS (`agent-api.guance.com`), lacks an open Agent Card discovery protocol, lacks SSE streaming task updates (relying solely on `beak_get_turn` polling), and introduces control-plane redundancy and commercial quota constraints alongside the self-hosted `observability.svc.plus` / K3s / Fluxgate stack.
2. **Degraded Role**: Retain `obsyAgentTeams` solely as an **optional read-only edge tool node** (e.g., when querying RUM / specific workspaces already onboarded into Guance Cloud), and do not build a cross-language agent collaboration network on top of it.

### 2.2 Why Decouple `dsh` from `Standard A2A + MCP Bridge` into Two Layers?

1. **The Local Interaction Layer (`dsh` + `qmd`) Is Irreplaceable**: Human developers need a visual Kanban board, Cron-scheduled inspections, daily token circuit breaking (`spendBudgetTokens`), local code sandbox approvals (Permission Gate), and cross-IDE context handoff on the same Git worktree (`qmd`'s `task_resume` / `task_claim` / `task_handoff`). The A2A protocol itself does not solve local Git locking or desktop scheduling UI.
2. **The Service Mesh Layer (`A2A + MCP Bridge`) Fills DSH's Gaps**: Native `dsh-agents` and `.agent-teams` are tightly bound to in-process DSH sessions and local CLIs (`dsh-subagent-antigravity` is even a stateless single-turn subprocess), making it awkward to integrate persistent Python (LangGraph), Google ADK, or Go agent services deployed on K3s / VPS. By using **A2A Server to standardize the backend service protocol** and a **dual-language A2A MCP Bridge to standardize the frontend access protocol**, while reusing `dsh-connectors` or community `dsh-a2a` plugin patterns, we avoid reinventing the wheel.
3. **Aligned with Engineering Standards**: Two-layer decoupling strictly conforms to the separation of responsibilities among `TaskSource` (authoritative task source), `Executor` (isolated executor), and `KnowledgeIndex` (`qmd`) defined in `agent-team-harness`.
