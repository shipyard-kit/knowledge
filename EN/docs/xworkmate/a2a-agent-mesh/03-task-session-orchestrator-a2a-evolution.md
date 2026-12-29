---
title: task-session-orchestrator A2A Protocol Evolution and Go SRE Persistent Agent Design
description: Plans the smooth evolution of the existing dual-form task-session-orchestrator (Cloudflare Worker DO + Go 1.25 PostgreSQL) into a standard A2A protocol gateway and persistent TaskStore, and designs the core Phase 1 persistent node Go SRE/Observability Agent (go-sre-observer).
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-a2a-agent-mesh-03-orchestrator-a2a
status: proposed-not-applied
date: 2026-12-16
tags:
- task-session-orchestrator
- a2a
- golang
- postgresql
- durable-objects
- sre
- infrastructure-mcp-server
- reference
---

# 03 · `task-session-orchestrator` A2A Protocol Evolution and Go SRE Persistent Agent Design

> [!IMPORTANT]
> **Document Status: Draft Plan (`proposed-not-applied`)**. Descriptions of existing `task-session-orchestrator` table schemas and routes come from read-only repository verification; the new A2A table/column DDL, `fencing_token` validation, and `go-sre-observer` implementation are target evolution designs and no running service code has been modified yet.

---

## 1. `task-session-orchestrator` Baseline Status and Incremental Gaps

Read-only inspection of the `task-session-orchestrator` repository confirms that it already provides a skeleton strongly aligned with an A2A task control plane:

- **Dual-Form Runtime**:
  - **Form B (Primary — Edge)**: Cloudflare Worker + Hono + SQLite Durable Objects (`TaskSessionDO`).
  - **Form A (Cold-Standby Fallback — K3s)**: Go 1.25 HTTP service + `MemoryStore` / `PostgresStore`.
- **4 Existing Core Tables**: `task_namespaces`, `task_sessions`, `task_session_events`, and `task_runs` (supporting `client_request_id` idempotent deduplication and `owner_id` isolation).
- **Existing Auth and Scheduling Contracts**:
  - User plane verifies `EdDSA` / `RS256` (with `HS256` fallback) JWTs offline via `accounts.svc.plus/.well-known/jwks.json`.
  - Internal workers invoke `/api/internal/task-scheduler/claim`, `renew`, and `events` with `TASK_SCHEDULER_TOKEN`, backed by a `lease_token` and `lease_expires_at` lease model.

### 5 Remaining A2A Evolution Gaps

1. **Agent Card Registry & Directory Service**: Missing `a2a_agent_cards` table and `/.well-known/agents.json`, `/a2a/v1/agents/{id}/.well-known/agent-card.json` endpoints.
2. **Standard A2A Protocol Adapter**: Currently exposes only custom `/api/v1/*` REST endpoints; lacks the JSON-RPC 2.0 adapter layer (`message/send`, `message/stream`, `tasks/get`, `tasks/cancel`, `tasks/resubscribe`).
3. **SSE Real-Time Event Streaming & Reconnect**: Events currently support only `GET /api/v1/sessions/:sessionID/events` polling, without `text/event-stream` long-lived push (and Form B CF Workers are ill-suited for long-running SSE).
4. **Structured Artifact Storage**: Missing a dedicated `task_artifacts` table to store multimodal / Markdown RCA reports and artifact revision versions.
5. **Monotonic `fencing_token` on Write Boundaries**: `TaskRun` currently carries only `lease_token`; it must be upgraded to a monotonically increasing `fencing_token` to prevent split-brain writes from stale workers whose leases have expired (aligned with `agent-team-harness`).

---

## 2. Backward-Compatible Data Model Mapping and Incremental Schema Migration

Evolution principle: **keep all existing `/api/v1/*` and `/api/internal/task-scheduler/*` interfaces and semantics unchanged**, mapping the A2A model through additive tables and nullable columns:

| Existing Model | A2A Protocol Mapping | Incremental Changes |
| :--- | :--- | :--- |
| `task_namespaces` | Tenant and capability isolation domain | Reuse `owner_id` + `id` as the multi-tenant isolation boundary |
| `task_sessions` | A2A `contextId` (multi-turn conversation context) | Add index to associate multiple A2A `Task` records by `context_id` |
| `task_runs` | A2A `Task` (single stateful task unit) | Append `agent_id`, `a2a_state`, `fencing_token`, `parent_task_id`, `hop_depth`, `input_required_json` |
| `task_session_events` | A2A `TaskStatusUpdateEvent` / message history | Add `a2a_kind` / `artifact_id` references for incremental SSE replay |
| *(New)* `a2a_agent_cards` | Agent Card registry and health status | Store Agent Card JSON, protocol endpoint, source (self-hosted/remote), and health probe timestamp |
| *(New)* `task_artifacts` | A2A `Artifact` | Store `artifact_id`, `mime_type`, `parts_json`, revision number, and read-only summary |

### 2.1 Draft PostgreSQL Incremental DDL (Form A; Equivalent Schema in SQLite DO)

```sql
CREATE TABLE IF NOT EXISTS a2a_agent_cards (
    owner_id TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    display_name TEXT NOT NULL,
    card_json JSONB NOT NULL,
    endpoint_url TEXT NOT NULL,
    health_status TEXT NOT NULL DEFAULT 'unknown',
    last_probed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (owner_id, agent_id)
);

ALTER TABLE task_runs
    ADD COLUMN IF NOT EXISTS agent_id TEXT NOT NULL DEFAULT 'default',
    ADD COLUMN IF NOT EXISTS a2a_state TEXT NOT NULL DEFAULT 'submitted',
    ADD COLUMN IF NOT EXISTS fencing_token BIGINT NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS parent_task_id TEXT,
    ADD COLUMN IF NOT EXISTS hop_depth INT NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS input_required_json JSONB;

CREATE INDEX IF NOT EXISTS idx_task_runs_claim_agent
    ON task_runs (agent_id, status, lease_expires_at, created_at);

CREATE TABLE IF NOT EXISTS task_artifacts (
    id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES task_runs(id) ON DELETE CASCADE,
    session_id TEXT NOT NULL REFERENCES task_sessions(id) ON DELETE CASCADE,
    owner_id TEXT NOT NULL,
    name TEXT NOT NULL,
    mime_type TEXT NOT NULL DEFAULT 'text/markdown',
    parts_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    revision INT NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_task_artifacts_task
    ON task_artifacts (task_id, revision);
```

---

## 3. New A2A Protocol Routes, Split-Brain-Safe Scheduling, and Dual-Form Traffic Splitting

### 3.1 External and Internal Incremental Routes

| Group | Path / Method | Description |
| :--- | :--- | :--- |
| **Discovery API** | `GET /.well-known/agents.json` | List authorized, visible persistent agents |
| **Single Agent Card** | `GET /a2a/v1/agents/{agentID}/.well-known/agent-card.json` | Return the standard Agent Card JSON for the specified agent |
| **JSON-RPC Entry** | `POST /a2a/v1/agents/{agentID}` | Handle `message/send`, `message/stream` (SSE), `tasks/get`, `tasks/list`, `tasks/cancel`, `tasks/resubscribe` |
| **REST Shortcuts** | `GET /a2a/v1/tasks/{taskID}` / `POST /a2a/v1/tasks/{taskID}:cancel` | Shares the same service layer as JSON-RPC |
| **Internal Worker Scheduling** | `POST /api/internal/task-scheduler/claim` | Extend to filter by `agent_id`; atomically increment `fencing_token = fencing_token + 1` on each successful claim and return it to the worker |
| **Internal Status / Artifact Write-Back** | `POST /api/internal/task-scheduler/runs/{runID}/events` | Strictly validate the `(worker_id, lease_token, fencing_token)` tuple; mismatched `fencing_token` returns `409 Conflict (stale_fencing_token)` |

### 3.2 Traffic Division Between Form B (CF Worker) and Form A (K3s Go)

Following the existing hybrid routing pattern in `Fluxgatefile.k3s-hybrid.example`, strictly separate the two traffic classes:
- **Form B (Cloudflare Worker DO)**: Serves `/.well-known/agents.json`, `agent-card.json` lookups, `tasks/get`, `tasks/list`, and short-duration `message/send`, benefiting from low edge latency and zero idle baseline cost.
- **Form A (K3s Persistent Go Origin)**: **All `message/stream` and `tasks/resubscribe` (`Accept: text/event-stream`) long-lived SSE traffic** is routed directly by Fluxgate to the K3s Go Origin (`replicas >= 1` A2A Streamer/Origin mode), completely avoiding Serverless Worker CPU/connection duration limits; PostgreSQL serves as the authoritative shared `TaskStore`.

---

## 4. Phase 1 Role 1: Go SRE / Observability Persistent Agent (`go-sre-observer`)

### 4.1 Service Form and Security Baseline

- **Language & Engineering Reuse**: Single-binary Go 1.25 microservice directly reusing the JWKS `Verifier` pattern from `task-session-orchestrator/internal/tasksession` and the Streamable HTTP MCP Client stack from `Infrastructure-MCP-Server`.
- **Dual Runtime Modes**:
  1. **Direct A2A Server Mode**: Exposes standard A2A HTTP/SSE directly (suited for POCs and standalone single-node deployments).
  2. **Managed Worker Mode**: Polls `claim` from `task-session-orchestrator` under the `go-sre-observer` role and writes back status and artifacts using `fencing_token` (suited for multi-replica K3s elastic scaling).
- **Container Security Baseline**: Follows the platform non-privileged baseline (`runAsUser: 10001`, `cap-drop: ALL`, `allowPrivilegeEscalation: false`, `seccompProfile.type: RuntimeDefault`).

### 4.2 Internal MCP Tool Integration and Read-Only Anti-Loop Policy

Internally, `go-sre-observer` acts **strictly as an MCP Client** calling the existing centralized gateway (`Infrastructure-MCP-Server`) and optional external read-only interfaces. It never connects directly to production databases with write privileges and never exposes SSH/Shell tools:

| Internal Capability | Target Endpoint / Contract | Permission & Circuit-Breaker Policy |
| :--- | :--- | :--- |
| **Grafana / metrics / logs / traces queries** | `/v1/grafana/mcp`, `/v1/metrics/mcp`, `/v1/logs/mcp`, `/v1/traces/mcp` on `mcp.svc.plus` (Streamable HTTP + Bearer Token) | **Read-only enforced**; tokens injected into memory from Vault KV v2 and prohibited from being written to any artifact or log. |
| **Obsy / Guance Cloud data plane (optional)** | `obsyAgentTeams` MCP (read-only scope) or read-only Owl CLI | Enabled only when the request explicitly specifies a Guance Cloud workspace scope; never an orchestration dependency. |
| **Anti-loop circuit breaker** | Draws from historical troubleshooting lessons in `.agent-teams/archive/xconnect-edge-sre-audit` | Trips immediately after more than `2` consecutive errors (401/403/missing arg/timeout) on the same tool class; prohibits fabricating conclusions and must emit `evidence_status: "actionable" \| "insufficient_evidence" \| "no_defect"`. |

### 4.3 Output Specification (Markdown RCA Artifact)

Every completed `sre.incident_rca_readonly` task must return a structured Markdown report via an A2A `Artifact` containing 5 mandatory fixed sections:
1. `Evidence Status` (`actionable` / `insufficient_evidence` / `no_defect`) and confidence score;
2. `Verified Facts` (observability evidence with exact time windows, PromQL/LogQL/TraceID);
3. `Inferences & Hypotheses` (explicitly marking inference boundaries and blind spots, e.g., missing `otel_traces`);
4. `Suspected Components / Files` (read-only references to code or configuration locations);
5. `Recommended Next Action & Rollback Plan` (handed off to a human operator or downstream `DSH Headless Worker` for review).
