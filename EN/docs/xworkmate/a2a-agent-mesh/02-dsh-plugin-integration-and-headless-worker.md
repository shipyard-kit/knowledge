---
title: DSH Plugin Integration, Community A2A Evaluation, and DSH Headless Worker Design
description: Grounded in DSH 0.4.0-rc.1 zero upstream kernel patches, Apache-2.0 / No-Anthropic compliance, and independent optional plugins (builtIn false), documents @ai-workspace-lab/dsh-connectors, dsh-a2a-bridge, dsh-isolated-workspaces, dsh-litellm-panel, dsh-subagent-antigravity boundaries and DSH Headless Worker A2A Server security red lines.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-a2a-agent-mesh-02-dsh-integration
status: proposed-not-applied
date: 2026-12-16
updated: 2026-12-30
author: Haitao Pan / XWork Technologies LLC
tags:
- dsh
- xworkmate
- cordis
- a2a
- dsh-connectors
- dsh-task-board
- headless-worker
- reference
---

# 02 · DSH Plugin Integration, Community A2A Evaluation, and DSH Headless Worker Design

> [!IMPORTANT]
> **Document Status: Planning & Integration Baseline (`proposed-not-applied` · aligned with DSH `0.4.0-rc.1` / XWorkmate `v1.2.9`)**. Strictly enforces **zero `@deepseek-ai/*` kernel patches**, **`builtIn: false` optional plugin boundaries**, and **Apache-2.0 / No-Anthropic** compliance (no Claude Code CLI / no Anthropic SDK).

---

## 1. Boundary Inventory of Multi-Agent & Isolation Components on DSH `0.4.0-rc.1`

Across the `@deepseek-ai/dsh@0.4.0-rc.1` (Cordis `~4.3.0`) distribution, core collaboration, isolation, resource-center, and bridge boundaries are:

| Existing Component | Core Positioning | Verified Strengths | Cross-Language / Persistent Service Mesh Boundary |
| :--- | :--- | :--- | :--- |
| **`dsh-isolated-workspaces`** | Dual-track shared/isolated workspaces & resource pool (built-in) | Auto-seeds **12 curated templates (`Template 12`)** from `shipyard-kit/dsh-workspace-templates`, Cloud-Web same-origin `/space-proxy/` (HTTP + WS `/api/remote.mux` + stale-cookie reauth + SHA-256 `scopeKey` isolation) | Provides project and tenant isolation; cross-network Agent RPC still routes via A2A / MCP Bridge. |
| **`dsh-litellm-panel`** | Unified LiteLLM Resource Center (built-in; replaces legacy MCP managers) | Consolidates Gateway / Models / MCP / Skills / Spend; renders 5-tab read-only view for normal tenants with zero upstream secret exposure | Controls model and tool access; does not own cross-agent task orchestration or lease scheduling. |
| **`@ai-workspace-lab/dsh-a2a-bridge`** | Standalone optional A2A & MCP bridge (`builtIn: false`) | Connects Codex, Antigravity (AGY), DSH, and optional QMD RAG/Task Board with native AGY and Codex manifests | Standard cross-host task delegation entry; persistent production gateways sit behind Fluxgate + JWKS verification. |
| **`@ai-workspace-lab/dsh-connectors`** | Connector settings panel & remote MCP bridge (built-in) | Encrypted `ctx.credentials` store, OAuth PKCE/Device Flow, `mcp-bridge.ts` (Streamable HTTP/SSE) | **Preferred plug-and-play entry (Path A)**; sole constraint is the default 60s `callRemoteMcpTool` timeout. |
| **`@ai-workspace-lab/dsh-subagent-antigravity`** | Antigravity CLI (`agy`) adapter (Desktop built-in only) | Controlled subprocess management, strict `stream-json` NDJSON result parsing, error redaction | One-shot stateless execution only (`inheritsParentContext = false`), no multi-turn `input-required`; excluded from Cloud-Web. |
| **`dsh-agents` / `.agent-teams`** | Squad ledger & Captain+Worker DAG runtime | `team.json` + `inbox/*.jsonl`, `attemptId` lease, `toolFilter.allow/deny`, `reviewPolicy` | Targets homogeneous DSH sessions; invoking external coding tools requires a compliant ACP engine. |
| **`dsh-task-board`** | Host-authoritative long-running Kanban board | Cron/one-shot scheduling, sleep prevention, `<<<FREEZE` handoff, Permission Gate, daily `spendBudgetTokens` circuit breaker, `record-external-outcome` | Oriented toward a single workbench ledger; not a cross-network standard Agent RPC protocol. |

---

## 2. Survey and Integration Plan for Community DSH A2A / ACP Plugins

Five relevant ecosystem reference implementations verified from the `awesome-dsh-plugin` catalog are summarized below:

| Plugin / Reference | Protocol Shape & Capabilities | Reuse Assessment & Caveats |
| :--- | :--- | :--- |
| **`@ai-workspace-lab/dsh-connectors`** (internal repo) | Streamable HTTP / SSE MCP client + `ctx.credentials` store + automatic `mcp__<id>__<tool>` registration | **Preferred plug-and-play entry (Path A)**: connects to the Go/TS A2A MCP Bridge with zero new plugins; set the Bridge's `a2a_send_task` wait cap to `<= 25s` to avoid the 60s timeout. |
| **`zyfgood/dsh-a2a`** | Built-in A2A Server & Client (Agent Card, `message/send`, `message/stream` SSE, `tasks/get/cancel/resubscribe`, `input-required` resumption), 4 `a2a_*` tools, and Web task board | High alignment with standard A2A; **priority evaluation target for Path B**. Before installation, audit credential storage, permission boundaries, and whether `package.json` erroneously lists `@deepseek-ai/dsh*` in `dependencies`. |
| **`ryubyte/dsh-a2a`** | A2A v1.0 Server & Client + visual connection management settings page | Aligned with A2A v1.0 spec; compare side-by-side with `zyfgood/dsh-a2a` inside an isolated test Profile. |
| **`kouyichi/dsh-plugins#dsh-a2a`** | Lightweight HTTP JSON-RPC A2A Server | Reference only for server exposure; lacks client discovery and SSE streaming. |
| **`scottzx/1acp#acp-service`** | Persistent Codex / Grok Build ACP sessions + optional A2A delegation | Note: **Per XWorkmate's `Apache-2.0 / No-Anthropic` compliance red line, enabling Claude Code CLI or Anthropic SDK in DSH Headless Worker, Cloud-Web, or SRE loops is strictly prohibited**. Reference only its persistent session and A2A glue-layer design. |

### 2.1 Progressive Dual Integration Paths (Path A → Path B)

1. **Path A (Zero Custom Plugins — Testable Immediately in Phase 1)**:
   - Run `a2a-mcp-bridge-ts` locally (or `a2a-mcp-bridge-go` remotely) and add a connector via **Custom Remote MCP** in `dsh-connectors` (configured with Bearer JWT or injected via `ctx.credentials`).
   - `dsh-connectors` automatically registers the Bridge tools as `mcp__a2a_bridge__a2a_discover`, `mcp__a2a_bridge__a2a_send_task`, etc., immediately callable by `dsh-agents` Squad Leads and `dsh-task-board` Cron jobs.
2. **Path B (Evaluate Community Plugins in an Isolated Profile → Decide Direct Use vs Adoption as `@ai-workspace-lab/dsh-a2a`)**:
   - Strictly forbid directly modifying the production `desktop` Profile or adding it to `xworkmate-app`'s `distro.manifest.json` (enforce `builtIn: false`).
   - Install community plugins in a separate temporary DSH Profile (`--profile a2a-eval`) and complete the following **6 mandatory checks** before deciding whether to reference directly or fork/adopt under family conventions:
     1. **SDK Dependency Purity**: `@deepseek-ai/dsh*` appears only in `devDependencies`; Cordis row IDs do not conflict with official plugins or `dsh-web`.
     2. **Credential Safety**: Tokens must be stored in `ctx.credentials`; never write plaintext into `settings.json` or leak back to browser state.
     3. **Agent Card Compliance**: Supports both `/.well-known/agent-card.json` and `/.well-known/agent.json`.
     4. **Long-Stream & Interrupt Recovery**: `message/stream` SSE recovers across disconnects; `input-required` resumption preserves original `task_id` and `context_id`.
     5. **Permission Isolation (Fail-Closed)**: Remote A2A requests cannot bypass the DSH `Permission Gate` to escalate local file or Shell permissions.
     6. **Prompt Cleanliness**: Follows the `announceToAgent` default `false` convention so general conversation system prompts remain unpolluted.

---

## 3. Phase 1 Role 2: Exposing `DSH Headless Worker` as a Standard A2A Server

To allow remote or IDE-side agents (such as the Go SRE Agent or a Python analysis agent) to delegate "isolated Git worktree analysis / draft patch planning / controlled code review" tasks to a headlessly running DSH Host, we plan an independent optional plugin: **`@ai-workspace-lab/dsh-a2a-server`** (`builtIn: false`).

### 3.1 Runtime Shape and Task Execution Flow

```mermaid
sequenceDiagram
    participant Caller as Remote A2A Caller (IDE / Go Agent / Orchestrator)
    participant Edge as Fluxgate + JWKS Auth
    participant A2ASrv as DSH Headless Worker (dsh-a2a-server)
    participant Board as dsh-task-board / dsh-agents
    participant Gate as Local Human Operator (Permission Gate)

    Caller->>Edge: POST /a2a/v1/agents/dsh-headless-worker (message/stream + Bearer JWT)
    Edge-->>A2ASrv: Signature valid (sub, scope=a2a:invoke)
    A2ASrv->>A2ASrv: Validate skill allowlist & input size (untrusted content only)
    A2ASrv->>Board: Create controlled mirror task (pinned preset + workspaceId + read-only baseline)
    Board-->>A2ASrv: Return task_id and execution stream
    A2ASrv-->>Caller: SSE: working
    alt Read-only skill triggered (repo.readonly_audit)
        Board-->>A2ASrv: Emit structured audit findings
        A2ASrv-->>Caller: SSE: completed (Artifact)
    else Write op or exceeds permission baseline (worktree.draft_pr_plan)
        Board-->>Gate: Local Permission Gate pauses for human confirmation
        A2ASrv-->>Caller: SSE: input-required (with diff summary & approval link)
        Gate->>Board: Human clicks confirm to allow
        Board-->>A2ASrv: Resume execution, emit Draft PR / record-external-outcome
        A2ASrv-->>Caller: SSE: completed (Artifact)
    end
```

### 3.2 Four Mandatory Security Red Lines (Continuing `dsh-task-board-team` Semantics)

1. **Remote Text Is Content, Not Authority**:
   - A2A `Message.parts` are injected into an isolated wrapper template strictly as task description data. Reading or overriding local `workspaceId`, `agent_preset`, `permission` (`read-only` / `workspace-write` / `danger-full-access`), or system prompt prefixes from the remote payload is **strictly forbidden**. All execution targets must be pre-pinned by local DSH config files or `dsh-agents` member definitions (Fail-Closed).
2. **Never Expose Auto-Approval Interfaces for Tool Permissions**:
   - Tool-level sandbox approvals (`approval/request`) and confirmations for actions exceeding the baseline permission **always stay on the local DSH host**. Remote callers only observe the task entering `input-required` and may supply text context or cancel the task; only an authenticated human operator on the local machine can approve high-risk actions via the DSH UI/CLI.
3. **Reuse Daily Budget and Concurrency Guardrails**:
   - All executions queued via A2A are uniformly governed by `dsh-task-board`'s `spendBudgetTokens` (daily token cap) and `runLaunchWidth` (1..16, default 3) admission queue; over-budget requests immediately return an A2A `rejected` error at the entry point.
4. **Zero Kernel Patches & No-Anthropic Local ACP Compliance**:
   - Modifying `@deepseek-ai/*` kernel source code is forbidden; A2A Server / Bridge plugins strictly stay in the optional `builtIn: false` boundary.
   - If `DSH Headless Worker` drives a local coding CLI via ACP inside an isolated `git worktree`, only `codex`, `gemini`, `grok-build`, or `antigravity` CLI are permitted — **Claude Code CLI and Anthropic SDK are strictly prohibited**.
