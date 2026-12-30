---
title: XWorkmate Multi-Agent Cross-Language Collaboration Network and Standard A2A Service Mesh Architecture Overview
description: Based on the ADR-001 selection decision, defines the two-layer decoupled architecture combining the DSH + QMD interactive collaboration layer with the standard A2A + dual-language MCP Bridge persistent service mesh layer, a 6-dimension technical comparison, Fluxgate zero-trust gateway, and phased rollout roadmap.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-a2a-agent-mesh-readme
status: proposed-not-applied
date: 2026-12-16
updated: 2026-12-30
author: Haitao Pan / XWork Technologies LLC
tags:
- xworkmate
- a2a
- mcp
- dsh
- agent-teams
- qmd
- fluxgate
- task-session-orchestrator
- reference
---

# XWorkmate Multi-Agent Cross-Language Collaboration Network and Standard A2A Service Mesh Architecture Overview

> [!IMPORTANT]
> **Document Status: Draft Plan (`proposed-not-applied`)**. This directory consolidates verified local DSH / QMD / `task-session-orchestrator` / Fluxgate baseline facts together with the target architecture specification for cross-language persistent service-type agents. All newly proposed APIs, schema migrations, Go/TS A2A MCP Bridge contracts, DSH Headless Worker designs, and Vault paths are target design specifications and **do not represent completed implementation or production acceptance**; examples contain no real secrets, tokens, or local absolute paths.

---

## 1. ADR-001: Core Selection Decision and Architectural Positioning

When building a multi-agent collaboration network spanning local IDEs/CLIs (Antigravity, Codex, OpenCode), the desktop workbench (XWorkmate / DSH), and backend multi-language persistent agents (Go, Python/LangGraph, Google ADK, Node.js), we lock in a **two-layer decoupled composite architecture**:

1. **Layer 1 — Interactive & Workbench Collaboration Layer (`dsh AgentTeam` + `dsh` plugin ecosystem + `qmd` MCP)**:
   - **`qmd` MCP + `xworkmate-bridge`**: Handles context handoff (`task_resume` / `task_handoff`), decision logging (`task_note`), and file-level advisory locks (`task_claim` / `task_who`) across multiple coding clients sharing the same Git worktree.
   - **`dsh AgentTeam` and the modular `dsh` ecosystem**: Built on `dsh-agents` (squad definitions and system prompt briefs), `dsh-task-board` (host-authoritative Schema v7 five-column Kanban board, Cron scheduling, sleep prevention, `<<<FREEZE` handoffs, human Permission Gate, daily `spendBudgetTokens` circuit breaker, and `record-external-outcome`), and `dsh-connectors` (encrypted credential store and remote MCP bridge), owning **human entry points, scheduling, permission approvals, and cost guardrails**.
2. **Layer 2 — Cross-Language Persistent Service Mesh Layer (Standard `A2A + Dual-Language MCP Bridge`)**:
   - **Protocol Division**: **MCP** handles "Agent → Tool" (reading observability data, querying repos, calling internal APIs); **A2A (Agent2Agent)** handles "Agent → Agent" (`/.well-known/agent-card.json` discovery, `message/send` / `message/stream` SSE task delegation and streaming, `tasks/get` / `cancel` / `resubscribe`, and `input-required` multi-turn human interrupt recovery).
   - **Dual-Language A2A MCP Bridge**: Co-designs a **Go version** (centralized Streamable HTTP/SSE service for K3s / 1 GB edge VPS, structurally aligned with `Infrastructure-MCP-Server` and `task-session-orchestrator`) and a **TypeScript/Node.js version** (local IDE `stdio` mode and DSH Cordis plugin reuse, aligned with `dsh-connectors` and `dsh-web`).
   - **Reuse of State & Edge Infrastructure**: Evolves existing `task-session-orchestrator` (dual-form Cloudflare Worker DO + Go 1.25 PostgreSQL) into a persistent A2A TaskStore and lease scheduler; reuses **Fluxgate** (Rust + Pingora) for TLS ACME DNS-01 and zero-buffer SSE stream forwarding; reuses `accounts.svc.plus` JWKS (Ed25519) and HashiCorp Vault KV v2 for zero-trust auth.
3. **Disposition of `obsyAgentTeams` MCP (`beak_*`)**:
   - **Rejected as the collaboration foundation**: Although `obsyAgentTeams` (10 `beak_*` tools) offers conversation and approval APIs inside Guance Cloud workspaces, its control plane is tightly coupled to Guance Cloud SaaS (`obs-agent` maintains a long-lived connection to `agent-api.guance.com/ws` via `BEAK_WS_URL`), relies on `wait_timeout_seconds` + `beak_get_turn` polling, lacks open Agent Card capability discovery and cross-language peer integration, and is constrained by workspace credits and commercial licensing.
   - **Degraded role**: Attach `obsyAgentTeams` solely as an **edge read-only tool / observability data source** when explicitly querying data planes already onboarded into Guance Cloud (e.g., specific RUM / synthetic check workspaces); do not place cross-language agent orchestration control on it.

---

## 2. 6-Dimension Horizontal Comparison Matrix

| Evaluation Dimension | `obsyAgentTeams MCP` (`beak_*`) | `dsh AgentTeam` (`dsh-agents` / `.agent-teams` / `task-board`) | Standard `A2A + MCP Bridge` (Persistent Service Mesh) | Selected Architecture: **Two-Layer Decoupled** (`DSH + QMD` + `A2A/MCP Bridge`) |
| :--- | :--- | :--- | :--- | :--- |
| **Protocol openness & cross-language / cross-framework interop** | **Closed proprietary protocol**. Connects only to Beak/Obsy-managed agents via `beak_*`; Python / Go / LangGraph / ADK cannot join directly as peers without adapting `obs-agent`. | **Semi-open host plugin ecosystem**. Natively orchestrates DSH sessions and local CLIs (`agy`/`acp`); remote cross-language services require bridging via `dsh-connectors` or `dsh-a2a` plugins. | **Fully open standard** (Linux Foundation `a2aproject/A2A`). JSON-RPC 2.0 / HTTP+REST / gRPC bindings; native interop across Python / Go / Node.js / LangGraph / ADK. | **Full-stack interoperability**. Persistent backend services speak standard A2A; IDEs and DSH dispatch transparently via Go/TS A2A MCP Bridge; local coding handoffs retain QMD. |
| **Capability discovery & schema governance** | **Platform directory lookup**. `beak_list_agents` / `beak_get_agent` query by `agent_uuid`, with no standardized skill I/O schemas or security declarations. | **Static local ledger**. `dsh-agents` (`ledger.json`) and `.agent-teams` (`team.json`) define presets, models, and `toolFilter` for single-host role orchestration. | **Dynamic contract discovery**. Exposes `skills`, `capabilities`, and `securitySchemes` via `/.well-known/agent-card.json` (with `agent.json` fallback) and `agents.json`. | **Layered governance**. Persistent agents use Agent Cards for dynamic discovery; DSH squads and boards focus on human presets, budgets, and local scheduling policies. |
| **Long-task async/streaming lifecycle & human approval interrupts** | **Sync timeout degrades to polling**. `beak_send_message` returns `running` on timeout, requiring `beak_get_turn` and `beak_*_tool_approval` polling; no SSE stream. | **Host-authoritative long-running execution**. `dsh-task-board` offers SSE, Cron, 1–3 level subtasks, `<<<FREEZE`, and local Permission Gate; `.agent-teams` uses `attemptId` + `inbox/*.jsonl`; `dsh-subagent-antigravity` is one-shot stateless only. | **Native state machine & streaming push**. `message/send`, `message/stream` (SSE), `tasks/get` / `cancel` / `resubscribe`, webhooks, and multi-turn `input-required` / `auth-required` resumption. | **Unified short & long closed loop**. Remote services use A2A SSE + `input-required`; local approval gates, Cron, sleep prevention, and external outcomes consolidate in `dsh-task-board`. |
| **AuthN/AuthZ, security boundary & multi-tenant isolation** | **SaaS account tenant isolation**. Depends on Beak account tokens and `wksp_*` workspaces; context and streams traverse the Guance Cloud control plane. | **Primarily single-host loopback isolation**. `dsh-web` enforces `loopback`/same-origin and `ctx.credentials`; `dsh-agents` subagents inherit Lead permissions; `dsh-task-board-team` connects to `team-hub` with a single `Host Token`. | **Standardized zero-trust boundary**. Agent Card declares Bearer JWT / OAuth2 / mTLS; integrates with `accounts.svc.plus` JWKS (Ed25519) + Vault KV v2, isolated by `sub` / `scope` / `namespace`. | **Least privilege & escalation guard**. Remote input is treated as untrusted data (Content ≠ Authority); write boundaries enforce `fencing_token` and human confirmation gates. |
| **SaaS lock-in vs self-hosted (K3s / VPS / Fluxgate) operability** | **Control plane bound to SaaS**. Even if `obs-agent` is self-hosted on K3s (requiring 3 separate PVCs), its control plane and session hub strongly depend on Guance Cloud services and quotas. | **Desktop / single-host centric**. Runs on local desktops or a single `dsh web` host; scaling across K3s / 1 GB VPS requires an external Hub or A2A plugin. | **100% self-hostable & cloud-native lightweight**. A2A Server and Go Bridge deploy on K3s or 1 GB edge VPS behind **Fluxgate** (~5.4 MiB idle RAM) for stable SSE passthrough. | **Sovereign infrastructure control**. Self-hosted observability runs on `Infrastructure-MCP-Server` + VictoriaStack; the service mesh runs on K3s/VPS + Fluxgate with no single-SaaS lock-in. |
| **Desktop / IDE developer experience** | Supports only MCP Q&A remote control of Beak agents; lacks local Git locks and cross-IDE handoff views. | **Complete developer workbench**. Five-column Kanban, live browser view, Web SSH, `dsh-remote-bridge` mobile access, and unified external outcome recording. | No standalone UI, yet once connected via **A2A MCP Bridge**, any MCP-capable IDE/CLI can discover and invoke remote heterogeneous agents with zero changes. | **UX and engineering combined**. Local multi-IDE collaboration uses `qmd` collision-avoidance handoffs, long-running control uses `dsh-web`, and heterogeneous services plug in via Bridge. |

---

## 3. Overall Architecture Topology

```mermaid
flowchart TB
    subgraph Layer1["Layer 1: Interactive & Workbench Collaboration Layer (IDE / DSH Workbench)"]
        IDE["IDE & CLI Agents (Antigravity, Codex, OpenCode)"]
        QMD["qmd MCP + xworkmate-bridge (Git memory, task_claim, task_handoff)"]
        DSH["dsh Host + dsh-web (dsh-agents, dsh-task-board Cron, Permission Gate)"]
        TSBridge["TypeScript A2A MCP Bridge (stdio / dsh-connectors / Cordis plugin)"]
        GoBridge["Go A2A MCP Bridge (Streamable HTTP / SSE centralized gateway)"]

        IDE <-->|"MCP: local Git handoff & advisory locks"| QMD
        IDE <-->|"MCP stdio"| TSBridge
        IDE <-->|"MCP Streamable HTTP"| GoBridge
        DSH <-->|"dsh-connectors / dsh-a2a"| TSBridge
        DSH <-->|"Custom Remote MCP"| GoBridge
        DSH <-->|"External outcome record-external-outcome"| IDE
    end

    subgraph Edge["Edge Zero-Trust & Traffic Gateway (Self-Hosted Edge & Identity)"]
        Fluxgate["Fluxgate Rust/Pingora Gateway (ACME TLS, zero-buffer SSE, hybrid_proxy)"]
        Accounts["accounts.svc.plus JWKS (Ed25519) + HashiCorp Vault KV v2"]

        Fluxgate -.->|"Offline verification & credential sync"| Accounts
        TSBridge -->|"HTTPS JSON-RPC + SSE + Bearer JWT"| Fluxgate
        GoBridge -->|"HTTPS JSON-RPC + SSE + Bearer JWT"| Fluxgate
    end

    subgraph Layer2["Layer 2: Cross-Language Persistent Service Mesh Layer (Persistent A2A Agent Mesh)"]
        Orch["task-session-orchestrator (A2A TaskStore, Fencing Lease, CF DO + Go/PG)"]
        GoSRE["Go SRE / Observability Persistent Agent (go-sre-observer, read-only triage & RCA)"]
        DSHWorker["DSH Headless Worker (dsh-a2a-server, isolated worktree & human gate)"]
        ExtAgents["Future Extension Service Agents (Python / LangGraph / Google ADK)"]

        Fluxgate -->|"Fast RPC / Card discovery"| Orch
        Fluxgate -->|"Long-lived SSE message/stream"| GoSRE
        Fluxgate -->|"Controlled workbench task routing"| DSHWorker
        Fluxgate -->|"Standard A2A extensions"| ExtAgents
        Orch <-->|"claim / renew (fencing_token) / events"| GoSRE
        Orch <-->|"claim / renew (fencing_token) / events"| DSHWorker

        InfraMCP["Infrastructure-MCP-Server (VictoriaMetrics, Logs, Traces, Grafana)"]
        ObsyOpt["Obsy / Beak MCP (optional read-only secondary channel)"]

        GoSRE -->|"MCP: read-only telemetry query"| InfraMCP
        GoSRE -.->|"On-demand read-only lookup"| ObsyOpt
    end
```

---

## 4. Five Core Engineering Principles

1. **Clear Protocol Boundaries — Never Mix Responsibilities**:
   - **MCP handles Agent → Tool**; **A2A handles Agent → Agent**; **QMD handles local IDE Git handoffs**; **DSH Task Board handles human scheduling, calendars, and budgets**.
2. **Coordinated Dual-Language A2A MCP Bridge with Unified Tool Contract**:
   - Whether calling the local `stdio` TypeScript Bridge or the remote K3s/VPS-deployed Go Streamable HTTP Bridge, the 6 exposed MCP tool names, input schemas, and timeout fallback semantics (immediately returning `task_id` for long tasks instead of blocking until client timeout) are completely identical.
3. **Zero Upstream Kernel Patches on DSH `0.4.0-rc.1`, Optional Boundary (`builtIn: false`), & No-Anthropic Compliance**:
   - Strictly follow [XWorkmate DSH Distribution Engineering Spec](../dsh-distro/README.md) and [XWorkmate SRE Closed-Loop Plugin Spec](../sre-agent-loop/README.md): never modify `@deepseek-ai/*` kernel source code; keep A2A/MCP bridge plugins (such as `@ai-workspace-lab/dsh-a2a-bridge`) optional (`builtIn: false`), integrating cleanly with `dsh-isolated-workspaces`, `dsh-litellm-panel`, and `dsh-connectors` via Cordis `ctx.inject([...])`, and strictly prohibit Claude Code CLI / Anthropic SDK.
4. **Content ≠ Authority and Write-Boundary Fencing**:
   - Remote A2A `Message` payloads, Issue text, or external agent outputs are strictly untrusted data inputs and can never overwrite local `permission`, `workspaceId`, or `preset`. Concurrent worker writes are guarded by monotonically increasing `fencing_token` checks to reject split-brain updates, and high-risk changes always pass through `input-required` + local Permission Gate human approval.
5. **Progressive Evolution, Evidence First**:
   - Start by validating community A2A plugins and the dual-language Bridge via existing `dsh-connectors` in an isolated Profile; then layer incremental A2A routes and persistent `TaskStore` support onto `task-session-orchestrator`, ensuring zero breaking changes to existing `/api/v1/*` and `/api/internal/task-scheduler/*` endpoints.

---

## 5. Document Directory Navigation

| Chapter | File | Core Content | Status |
| :--- | :--- | :--- | :--- |
| 00 | [00-local-baseline-audit-and-selection.md](00-local-baseline-audit-and-selection.md) | Local baseline audit summary (`obsyAgentTeams` / `dsh` / `qmd` / `Fluxgate` / `task-session-orchestrator`) and ADR-001 selection rationale | Verified Baseline & Plan |
| 01 | [01-protocol-contracts-and-dual-mcp-bridge.md](01-protocol-contracts-and-dual-mcp-bridge.md) | A2A v1.0/v0.3 protocol baseline, Agent Card spec, task state machine & `input-required` payloads, Go/TS dual-language MCP Bridge architecture, 6 standard MCP Tool contracts, and QMD collaboration sequence | Draft Plan |
| 02 | [02-dsh-plugin-integration-and-headless-worker.md](02-dsh-plugin-integration-and-headless-worker.md) | DSH plugin red lines, evaluation & local test matrix for `dsh-connectors` / `zyfgood/dsh-a2a` / `ryubyte/dsh-a2a` / `1acp`, Path A/B integration paths, and **DSH Headless Worker** A2A Server security design | Draft Plan |
| 03 | [03-task-session-orchestrator-a2a-evolution.md](03-task-session-orchestrator-a2a-evolution.md) | Dual-form evolution of `task-session-orchestrator` into an A2A gateway & persistent `TaskStore` (incremental DDL + `fencing_token` split-brain protection + Form B/A split) and **Go SRE/Observability Persistent Agent** (`go-sre-observer`) design | Draft Plan |
| 04 | [04-fluxgate-zero-trust-security-and-roadmap.md](04-fluxgate-zero-trust-security-and-roadmap.md) | Fluxgate zero-buffer SSE & `hybrid_proxy` gateway config, `accounts.svc.plus` JWKS auth, Vault KV v2 path contract, OTel end-to-end tracing, cost circuit breakers, and Phase 0–2 cross-repo delivery roadmap | Draft Plan |

---

## 6. Related Baseline Documents

- [XWorkmate DSH Distribution Architecture Overview and Documentation Index](../dsh-distro/README.md)
- [XWorkmate Composable SRE / OPS / Alert / CodeAgent Closed-Loop Plugin Planning Overview](../sre-agent-loop/README.md)
- [Infrastructure-MCP-Server Deployment, Centralized Observability, CMDB, and QMD Memory System Delivery Panoramic Technical Spec](../../reference/infrastructure-mcp-observability-cmdb-qmd-delivery-spec.md)
- [CMDB Multi-Cloud Collection and Database Vault Path Plan](../../../../internal/ops/plans/cmdb-vault-paths.zh.md)
- [Multi-Cloud Resource Three-Tier Permissions, IAM & Vault Security Integration, and Shared CMDB Technical Spec Whitepaper](../../whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper.md)
