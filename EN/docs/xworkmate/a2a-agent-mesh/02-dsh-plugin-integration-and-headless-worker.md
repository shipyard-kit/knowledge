---
title: DSH Plugin Integration, Community A2A Evaluation, and DSH Headless Worker Design
description: Grounded in zero upstream kernel patches and fully independent optional plugins (builtIn false), evaluates dsh-connectors and community A2A/ACP plugins, outlines local DSH integration paths, and designs security boundaries and human confirmation gates for exposing DSH Headless Worker as a standard A2A Server.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-a2a-agent-mesh-02-dsh-integration
status: proposed-not-applied
date: 2026-12-16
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
> **Document Status: Draft Plan (`proposed-not-applied`)**. Descriptions of `dsh-agents`, `dsh-task-board`, `dsh-connectors`, and `dsh-subagent-antigravity` are based on read-only verification of existing code and documentation; Path A/B verification steps and the `@ai-workspace-lab/dsh-a2a-server` wrapper design remain pending acceptance in an isolated DSH Profile.

---

## 1. Boundary Inventory of Existing Multi-Agent Components in the DSH Ecosystem

Based on read-only analysis of local `dsh-web`, `dsh-connectors`, and `dsh-subagent-antigravity`, DSH already provides complete single-host collaboration and workbench capabilities internally, while clear boundaries exist for cross-host, cross-language service orchestration:

| Existing Component | Core Positioning | Verified Strengths | Cross-Language / Persistent Service Mesh Boundary |
| :--- | :--- | :--- | :--- |
| **`dsh-agents`** | Squad & member definition ledger (`ledger.json`) | `team:squad` system prompt injection, pinned member presets/models, 10 `squads_*` tools, automatic Lead Team mode activation | Subagents strongly depend on DSH presets and inherit Lead permissions (`subagent` has no independent permission parameter); members execute inside the same DSH Host session tree. |
| **`.agent-teams` runtime** | Captain + Worker DAG task and mailbox engine | `team.json` + `inbox/*.jsonl`, `attemptId` lease, `toolFilter.allow/deny`, `reviewPolicy` | Natively targets homogeneous DSH session scheduling; invoking external coding tools requires an ACP engine (trips circuit breaker if none is available). |
| **`dsh-task-board`** | Host-authoritative long-running Kanban board (Schema v7) | Cron/one-shot scheduling, sleep prevention, `<<<FREEZE` handoff, Permission Gate, daily `spendBudgetTokens` circuit breaker, `record-external-outcome` | Oriented toward a single workbench ledger and parent-card subtask scheduling; not a cross-network standard Agent RPC protocol. |
| **`dsh-task-board-team`** | Cloud `team-hub` lease mirror bridge | 15s heartbeat + 60s lease (20s renewal), `question-report` routing, forced local retention of `approval/request` | Coupled to the `team-hub` REST/WS v1.0.0 Kanban protocol; does not implement A2A Agent Card or `message/stream`. |
| **`dsh-subagent-antigravity`** | Antigravity CLI (`agy`) adapter | Controlled subprocess management, strict `stream-json` NDJSON result parsing, error redaction | Supports only one-shot stateless runs (`inheritsParentContext = false`), lacking multi-turn `input-required` and persistent service capabilities. |
| **`dsh-connectors`** | Connector settings panel and remote MCP bridge | Encrypted `ctx.credentials` store, OAuth PKCE/Device Flow, `mcp-bridge.ts` (Streamable HTTP/SSE) | **Ready to use now** as the mounting entry point for a remote A2A MCP Bridge; the sole constraint is the default 60s `callRemoteMcpTool` timeout. |

---

## 2. Survey and Integration Plan for Community DSH A2A / ACP Plugins

Five relevant ecosystem reference implementations verified from the `awesome-dsh-plugin` catalog are summarized below:

| Plugin / Reference | Protocol Shape & Capabilities | Reuse Assessment & Caveats |
| :--- | :--- | :--- |
| **`@ai-workspace-lab/dsh-connectors`** (internal repo) | Streamable HTTP / SSE MCP client + `ctx.credentials` store + automatic `mcp__<id>__<tool>` registration | **Preferred plug-and-play entry (Path A)**: connects to the Go/TS A2A MCP Bridge with zero new plugins; set the Bridge's `a2a_send_task` wait cap to `<= 25s` to avoid the 60s timeout. |
| **`zyfgood/dsh-a2a`** | Built-in A2A Server & Client (Agent Card, `message/send`, `message/stream` SSE, `tasks/get/cancel/resubscribe`, `input-required` resumption), 4 `a2a_*` tools, and Web task board | High alignment with standard A2A; **priority evaluation target for Path B**. Before installation, audit credential storage, permission boundaries, and whether `package.json` erroneously lists `@deepseek-ai/dsh*` in `dependencies`. |
| **`ryubyte/dsh-a2a`** | A2A v1.0 Server & Client + visual connection management settings page | Aligned with A2A v1.0 spec; compare side-by-side with `zyfgood/dsh-a2a` inside an isolated test Profile. |
| **`kouyichi/dsh-plugins#dsh-a2a`** | Lightweight HTTP JSON-RPC A2A Server | Reference only for server exposure; lacks client discovery and SSE streaming. |
| **`scottzx/1acp#acp-service`** | Persistent Codex / Grok Build / Claude Code ACP sessions + optional A2A delegation | Note: **Per `xworkmate-sre-agent-loop` engineering red lines, the Claude Code CLI channel is strictly prohibited in XWorkmate DSH environments**. Reference only its ACP persistent session and A2A glue-layer design. |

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
4. **Local ACP Engine Compliance**:
   - If `DSH Headless Worker` drives a local coding CLI via ACP inside an isolated `git worktree`, only `codex`, `gemini`, `grok-build`, or `antigravity` CLI are permitted, strictly adhering to the platform restriction against enabling Claude Code CLI.
