---
title: A2A Protocol Contracts, Dual-Language MCP Bridge, and QMD Collaboration Sequence Specification
description: Defines the standard A2A (v1.0 / v0.3-compatible) Agent Card specification, task state machine and input-required approval payloads, the 6 standard Tool contracts for Go server-side and TypeScript desktop A2A MCP Bridges, and collaboration boundaries with qmd MCP.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-a2a-agent-mesh-01-protocol-bridge
status: proposed-not-applied
date: 2026-12-16
tags:
- a2a
- mcp-bridge
- agent-card
- golang
- typescript
- qmd
- reference
---

# 01 · A2A Protocol Contracts, Dual-Language MCP Bridge, and QMD Collaboration Sequence Specification

> [!IMPORTANT]
> **Document Status: Draft Plan (`proposed-not-applied`)**. The Agent Card field extensions, `a2a_*` MCP Tool contracts, and Go/TS Bridge implementation architecture defined in this specification have not yet been landed as production code; all references to existing local `qmd` and `dsh-connectors` behavior are based on read-only source verification.

---

## 1. Standard A2A Protocol Baseline Specification (v1.0 / v0.3-Compatible)

### 1.1 Capability Discovery Endpoints and Compatibility Strategy

Persistent service-type agents must expose self-describing metadata (Agent Card) over a standard HTTP Well-Known endpoint:

- **Primary Specification Endpoint**: `GET /.well-known/agent-card.json` (aligned with the standardized `a2aproject/A2A` path; if mounted under a gateway subpath, it resides at `<base_url>/.well-known/agent-card.json`).
- **Compatibility Fallback Endpoint**: When performing discovery, the A2A MCP Bridge requests `/.well-known/agent-card.json` first and automatically falls back to probing `/.well-known/agent.json` (commonly used in earlier samples) upon receiving `404`.
- **Multi-Agent Aggregated Directory**: The centralized gateway or `task-session-orchestrator` provides `GET /.well-known/agents.json`, returning a summary list of registered, healthy Agent Cards within the current tenant/namespace so clients avoid blind scanning.

### 1.2 Core Operation Mapping (JSON-RPC 2.0 & HTTP+REST)

| Abstract Operation | JSON-RPC 2.0 `method` | HTTP+REST Mapping | Semantics and Constraints |
| :--- | :--- | :--- | :--- |
| **Send task (sync/async)** | `message/send` | `POST /a2a/v1/message:send` | Submit a `Message` (`contextId` + `parts`); returns a `Task` or direct terminal message |
| **Send task (streaming)** | `message/stream` | `POST /a2a/v1/message:stream` | Returns `text/event-stream` (SSE), incrementally pushing `TaskStatusUpdateEvent` and `TaskArtifactUpdateEvent` |
| **Get task status** | `tasks/get` | `GET /a2a/v1/tasks/{id}` | Query latest `Task` status, `history` (truncated by `historyLength`), and `artifacts` |
| **List tasks** | `tasks/list` | `GET /a2a/v1/tasks` | Retrieve by `contextId`, `status`, and pagination cursor (isolated by caller `owner_id`) |
| **Cancel task** | `tasks/cancel` | `POST /a2a/v1/tasks/{id}:cancel` | Idempotently request cancellation of a running or pending task |
| **Resubscribe to stream** | `tasks/resubscribe` | `POST /a2a/v1/tasks/{id}:resubscribe` | Reattach event stream using `task_id` after SSE disconnect (requires persistent event sequence numbers server-side) |

### 1.3 Task Lifecycle State Machine and `input-required` Approval Payload

```mermaid
stateDiagram-v2
    [*] --> submitted : message/send or message/stream
    submitted --> working : Worker claim with fencing_token
    working --> completed : Artifacts emitted
    working --> failed : Unrecoverable error or circuit break
    working --> canceled : tasks/cancel
    working --> input_required : Need clarification or human approval
    working --> auth_required : External credential or OAuth needed
    input_required --> working : Client sends follow-up Message (contextId + taskId)
    input_required --> canceled : Timeout or operator reject
    auth_required --> working : Auth completed and resumed
    completed --> [*]
    failed --> [*]
    canceled --> [*]
    submitted --> rejected : Policy or validation gate refused
    rejected --> [*]
```

When a persistent agent needs additional parameters from a human or approval for a high-risk change, it must never proceed autonomously. It must transition the state to `input-required` and attach a unified structured `DataPart` (JSON):

```json
{
  "kind": "xworkmate.approval_request.v1",
  "approval_id": "apr_01j...xyz",
  "action_summary": "Update K3s deployment timeout and emit Draft PR",
  "risk_level": "medium",
  "requires_human_gate": true,
  "target_scope": {
    "repo": "ai-workspace-infra/gitops",
    "branch": "fix/edge-timeout",
    "environment": "uat"
  },
  "rollback_plan": "Revert Draft PR commit or restore previous Flux HelmRelease revision",
  "expires_at": "2026-12-16T12:00:00Z"
}
```

---

## 2. Standard Agent Card Examples for the First Batch of Phase 1 Persistent Agents

### 2.1 Role 1: `go-sre-observer` (Go SRE / Observability Persistent Agent)

```json
{
  "name": "Go SRE Observer",
  "description": "Read-only observability triage and root-cause analysis agent backed by Infrastructure-MCP-Server.",
  "version": "0.1.0",
  "supportedInterfaces": [
    {
      "url": "https://a2a.svc.plus/a2a/v1/agents/go-sre-observer",
      "protocolBinding": "JSONRPC",
      "protocolVersion": "1.0"
    }
  ],
  "capabilities": {
    "streaming": true,
    "pushNotifications": false,
    "stateTransitionHistory": true
  },
  "securitySchemes": {
    "svcplusBearer": {
      "type": "http",
      "scheme": "bearer",
      "bearerFormat": "JWT"
    }
  },
  "security": [
    { "svcplusBearer": ["a2a:discover", "a2a:invoke"] }
  ],
  "defaultInputModes": ["text/plain", "application/json"],
  "defaultOutputModes": ["text/markdown", "application/json"],
  "skills": [
    {
      "id": "sre.cluster_health_check",
      "name": "Cluster & Edge Node Health Audit",
      "description": "Inspect VictoriaMetrics/VictoriaLogs/Grafana readiness and edge service saturation in read-only mode.",
      "tags": ["sre", "observability", "readonly"],
      "examples": ["Inspect edge node CPU/RSS saturation over the last 30 minutes"]
    },
    {
      "id": "sre.incident_rca_readonly",
      "name": "Evidence-Backed Incident RCA",
      "description": "Correlate metrics, logs, and traces across services and output structured RCA Markdown with facts vs inferences.",
      "tags": ["rca", "observability", "readonly"]
    }
  ]
}
```

### 2.2 Role 3: `dsh-headless-worker` (DSH Headless Worker A2A Service)

```json
{
  "name": "DSH Headless Worker",
  "description": "Sandboxed DeepSeek Harness worker exposing bounded repository audit and Draft PR planning skills via A2A.",
  "version": "0.1.0",
  "supportedInterfaces": [
    {
      "url": "https://a2a.svc.plus/a2a/v1/agents/dsh-headless-worker",
      "protocolBinding": "JSONRPC",
      "protocolVersion": "1.0"
    }
  ],
  "capabilities": {
    "streaming": true,
    "pushNotifications": false,
    "stateTransitionHistory": true
  },
  "securitySchemes": {
    "svcplusBearer": {
      "type": "http",
      "scheme": "bearer",
      "bearerFormat": "JWT"
    }
  },
  "security": [
    { "svcplusBearer": ["a2a:discover", "a2a:invoke", "a2a:approve"] }
  ],
  "defaultInputModes": ["text/plain", "application/json"],
  "defaultOutputModes": ["text/markdown", "application/json"],
  "skills": [
    {
      "id": "repo.readonly_audit",
      "name": "Read-Only Repository Audit",
      "description": "Run bounded read-only codebase inspection in a pinned DSH workspace without mutating files.",
      "tags": ["dsh", "audit", "readonly"]
    },
    {
      "id": "worktree.draft_pr_plan",
      "name": "Isolated Worktree Fix & Draft PR Plan",
      "description": "Prepare minimal patch in an isolated git worktree; halts at input-required before any external PR or write gate.",
      "tags": ["dsh", "worktree", "approval-gated"]
    }
  ]
}
```

---

## 3. Dual-Language A2A MCP Bridge Architecture (Go + TypeScript)

To cover both a **low-resource centralized server-side gateway** and **native desktop IDE / DSH plugin integration**, the A2A MCP Bridge adopts a "same contract, dual-language implementation" strategy:

| Dimension | Go Bridge (`a2a-mcp-bridge-go`) | TypeScript Bridge (`a2a-mcp-bridge-ts` / `@ai-workspace-lab/dsh-a2a-bridge`) |
| :--- | :--- | :--- |
| **Target Runtime** | K3s cluster or 1 vCPU / 1 GB edge VPS (single static binary behind Fluxgate) | Developer local desktop IDE (`stdio` mode) and DSH Host (direct Cordis plugin or loopback service) |
| **MCP Transport Protocol** | Streamable HTTP + SSE (`/mcp`), reusing the `Infrastructure-MCP-Server` operations pattern | `stdio` (spawned locally by Codex / Antigravity / OpenCode) + optional loopback Streamable HTTP |
| **Credential & Auth Source** | HashiCorp Vault KV v2 / OIDC / `accounts.svc.plus` JWT exchange | DSH `ctx.credentials` (same as `dsh-connectors`) or controlled local environment variables |
| **Agent Directory Cache** | In-memory + optional PostgreSQL / Redis TTL cache, aggregating multi-tenant `agents.json` | In-memory TTL cache + local config manifest (supports dynamic URL discovery) |
| **Long-Stream Handling** | Background goroutine consumes remote A2A `message/stream` SSE, writes deltas into a bounded ring buffer, and supports `after_seq` polling | Local async iterator consumes SSE and immediately releases the MCP tool call after a short wait timeout to avoid blocking the client |
| **Primary Use Case** | Team-shared remote agent routing, unified auditing, OTel aggregation, centralized auth | Individual developer zero-deployment direct access to remote A2A services, DSH Web workbench extension |

### 3.1 Unified MCP Tool Contract (6 Core Tools)

Whether calling the Go or TypeScript Bridge, the tool names and contracts exposed to the LLM are identical.

> [!WARNING]
> **Hard Timeout Avoidance Constraint**: It has been verified that `callRemoteMcpTool` in `@ai-workspace-lab/dsh-connectors` defaults `timeoutMs` to `60_000` (60 seconds). Therefore, `a2a_send_task` **must never block indefinitely waiting for a long-running remote task to complete**. It must enforce an upper cap of `25` seconds on `wait_timeout_seconds` (when `execution_mode: "sync_wait"`); on timeout, it immediately returns `status: "working"` and `task_id`, and the caller polls incrementally via `a2a_get_task`.

| Tool Name | Required Args | Optional Args | Return Structure (Key Fields) |
| :--- | :--- | :--- | :--- |
| `a2a_discover` | — | `agent_urls[]`, `registry_url`, `skill_tag`, `refresh` | `{ agents: [{ agent_id, name, url, version, streaming, skills[], security_schemes[] }], warnings[] }` |
| `a2a_send_task` | `agent_url` (or `agent_id`), `message` | `skill_id`, `context_id`, `data`, `execution_mode` (`"async"` \| `"sync_wait"`), `wait_timeout_seconds` (1..25, default 15), `idempotency_key` | `{ task_id, context_id, status, history_tail[], artifacts[], pending_input?, next_cursor }` |
| `a2a_get_task` | `agent_url` (or `agent_id`), `task_id` | `after_seq`, `history_length` | `{ task_id, status, events[], artifacts[], pending_input?, next_cursor, terminal }` |
| `a2a_reply_input` | `agent_url` (or `agent_id`), `task_id` | `decision` (`"approve"` \| `"reject"` \| `"provide_input"`), `message`, `data`, `wait_timeout_seconds` | `{ task_id, status, artifacts[], pending_input? }` |
| `a2a_cancel_task` | `agent_url` (or `agent_id`), `task_id` | `reason` | `{ task_id, status, canceled_at }` |
| `a2a_list_tasks` | — | `agent_url`, `context_id`, `status`, `limit` | `{ tasks: [{ task_id, agent_id, context_id, status, updated_at }] }` |

#### `a2a_send_task` Input Schema Specification Example

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["agent_ref", "message"],
  "properties": {
    "agent_ref": {
      "type": "string",
      "description": "Discovered agent_id or base URL hosting /.well-known/agent-card.json"
    },
    "skill_id": { "type": "string" },
    "context_id": {
      "type": "string",
      "description": "Shared correlation id (e.g., QMD thread_id or DSH card_id)"
    },
    "message": { "type": "string" },
    "data": { "type": "object" },
    "execution_mode": {
      "type": "string",
      "enum": ["async", "sync_wait"],
      "default": "sync_wait"
    },
    "wait_timeout_seconds": {
      "type": "integer",
      "minimum": 1,
      "maximum": 25,
      "default": 15
    },
    "idempotency_key": { "type": "string" }
  }
}
```

---

## 4. Collaboration Sequence with `qmd` MCP Local Handoff

`qmd` MCP and A2A MCP Bridge have orthogonal responsibilities and correlate bidirectionally via `context_id` (mapped to QMD `thread_id`) and `task_id`:

```mermaid
sequenceDiagram
    participant Dev as Developer / IDE Agent (Antigravity / Codex)
    participant QMD as qmd MCP (:8787 / :8181)
    participant Bridge as A2A MCP Bridge (TS stdio / Go HTTP)
    participant SRE as Go SRE Agent (K3s A2A Server)
    participant DSH as DSH Task Board / Permission Gate

    Dev->>QMD: task_resume(cwd) fetch branch progress & past decisions
    QMD-->>Dev: return thread_id, goal, pitfalls, next_action
    Dev->>QMD: task_claim(resource="deploy/*", intent="investigate timeout")
    Dev->>Bridge: a2a_discover(skill_tag="rca")
    Bridge-->>Dev: return go-sre-observer Agent Card
    Dev->>Bridge: a2a_send_task(agent_ref="go-sre-observer", context_id=thread_id, message="diagnose edge node P95 jitter")
    Bridge->>SRE: POST /a2a/v1/agents/go-sre-observer (message/stream SSE + Bearer JWT)
    SRE-->>Bridge: SSE: working -> completed (Markdown RCA Artifact)
    Bridge-->>Dev: return task_id and RCA evidence summary
    Dev->>QMD: task_note(kind="verification", text="a2a task_id=... confirmed non-code defect")
    Dev->>DSH: task_board_manage(action="record-external-outcome", result="succeeded")
    Dev->>QMD: task_handoff(thread_id, next_action="next client tunes gateway timeout per RCA")
```

### Non-Overlap Rules for Responsibilities

1. **Do Not Use `qmd` as a Remote Task Queue**: `qmd` does not handle process lifecycles, remote authentication, or streaming execution; long-running tasks are handled solely by A2A Server + `task-session-orchestrator`.
2. **Do Not Write Raw Remote A2A Task Transcripts into the `qmd` Knowledge Base**: `qmd` records only distilled `decision` / `pitfall` / `verification` summaries and `task_id` reference pointers, following the minimal-metadata principle for `KnowledgeIndex` in `agent-team-harness`.
