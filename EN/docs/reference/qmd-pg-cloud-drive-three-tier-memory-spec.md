---
title: QMD + PG + Cloud Drive Three-Tier Task Aggregation and Memory System Implementation Specification
description: Architecture design, data flows, implementation rules, and multi-mode deployment acceptance specifications for the QMD + PostgreSQL + pgvector + Cloud Drive three-tier task aggregation and memory system, as well as the full xworkmate-bridge + AI Workspace topology.
entity: open-platform
doc_type: reference
lang: en
slug: qmd-pg-cloud-drive-three-tier-memory-spec
status: approved
date: 2026-10-22
category: reference
tags:
- ai-workspace
- xworkmate-bridge
- qmd
- postgresql
- pgvector
- three-tier-memory
- cloud-drive
- gitops
version: 1.0-release
---

# QMD + PG + Cloud Drive Three-Tier Task Aggregation and Memory System Implementation Specification

**Version: 1.0-release · Status: Approved & Archived · Scope: AI Workspace / XWorkMate / Storage Architecture**

This document defines the end-to-end implementation architecture, data tiering model, interface contracts, security red lines, and production deployment acceptance criteria for the **"QMD + PG + Cloud Drive Three-Tier Task Aggregation and Memory System"** and **"full xworkmate-bridge + AI Workspace"** in the AI Workspace ecosystem.

---

## 1. Overall System Topology and Responsibility Split

![AI Workspace Layered Architecture (Target State · v2.1)](assets/ai-workspace-agent-memory/ai-workspace-layered-architecture-v2.1.png)

*Figure 1-1: Target AI Workspace layered architecture (v2.1), covering lightweight XWorkMate App interactions, the Bridge shared control plane, DSH orchestration with WebRTC remote human takeover, multiple executors (DSH, OpenCode, Codex, Claude, Grok), and the L1/L2/L3 three-tier memory system.*

The overall architecture forms a five-layer closed loop: **lightweight client UI layer**, **shared control-plane bridge layer**, **L1 hot retrieval layer**, **L2 authoritative storage layer**, and **L3 cloud-drive cold archive layer**:

```text
       ┌─────────────────────────────────────────────────────────┐
       │             XWorkMate App (Flutter Client)              │
       │ (Read-only sidebar task list aggregation, session view, │
       │  human approval, source tag differentiation)            │
       └────────────────────────────┬────────────────────────────┘
                                    │ (ACP / HTTP REST :8787)
                                    ▼
       ┌─────────────────────────────────────────────────────────┐
       │          xworkmate-bridge + AI Workspace Core           │
       │ (Thin control plane: Agent Catalog, session mapping,    │
       │  auth checks, multi-executor routing)                   │
       └────────────────────────────┬────────────────────────────┘
                                    │ (HTTP Ingest & MCP API :8181)
                                    ▼
       ┌─────────────────────────────────────────────────────────┐
       │         L1 Hot Layer: QMD Server (QMD_BACKEND=pg)       │
       │ (Fast BM25 + hybrid vector search, rebuildable from L2) │
       └────────────────────────────┬────────────────────────────┘
                                    │ (SQL TCP :15432 / :5432)
                                    ▼
       ┌─────────────────────────────────────────────────────────┐
       │ L2 Authoritative: PostgreSQL 17 + pgvector + jieba/pgmq │
       │ (Structured facts, task threads, authoritative vectors, │
       │  transactional audit, durable state)                    │
       └────────────────────────────┬────────────────────────────┘
                                    │ (Cold archive / scheduled snapshots / S3/WebDAV)
                                    ▼
       ┌─────────────────────────────────────────────────────────┐
       │        L3 Cold Layer: Cloud Drive / Object Storage      │
       │ (Large binaries, cached LLM weights, multimodal files,  │
       │  30+ days of full history)                              │
       └─────────────────────────────────────────────────────────┘
```

### 1. Component Responsibility Matrix

| Component Tier | Representative Service | Core Responsibility | Data Authority | DR / Recovery Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **UI Interaction** | XWorkMate App | Minimalist UI, approval prompts, aggregated sidebar task display | Stateless (read-only cache) | Restart anytime; re-fetches from Bridge |
| **Shared Control Plane** | `xworkmate-bridge` | Multi-executor onboarding, ACP protocol mapping, token auth, task aggregation gateway | Stateless (metadata routing) | Restart anytime; zero local data residue |
| **L1 Hot Search** | `qmd` (`pg` backend) | Millisecond context recall, chunking/tokenization, prompt injection, MCP server | Discardable / rebuildable | Recreate immediately; full replay rebuild from L2 |
| **L2 Authoritative Store** | `postgresql.svc.plus` | Primary task records, state machine transitions, structured fact triples, pgvector embeddings | **Single Source of Truth (SSOT)** | WAL archiving, local pgdata volume mount, primary-replica backup |
| **L3 Cloud Archive** | Cloud Drive / S3 / WebDAV | Historical session archive snapshots, GGUF model cache, multimodal attachments, evidence bundles | Immutable long-term archive | Multi-AZ redundancy, hash-based tamper verification |

---

## 2. QMD + PG + Cloud Drive Three-Tier Task Aggregation and Memory System Specification

### 1. Data Tiering Model and Lifecycle (L1 / L2 / L3)

```mermaid
flowchart TD
    subgraph IngestionFlow [Ingestion Flow]
        Agent[Agent / Executor Output] --> Bridge[xworkmate-bridge]
        Bridge -->|1. Transactional commit| L2[L2: PostgreSQL Authoritative DB]
        L2 -->|2. Async notify / table change trigger| L1[L1: QMD Hot Search Index]
        L2 -.->|3. >30 days or cold archive| L3[L3: Cloud Drive / Object Storage]
    end

    subgraph RetrievalFlow [Retrieval Flow]
        User[User Request / Agent Inference] -->|Hybrid search| L1
        L1 -->|Vector similarity + BM25| Candidates[Candidate Chunk Recall]
        Candidates -->|Enrich metadata & auth check| L2
        L2 --> InjectedContext[Assemble Structured Context]
    end
```

#### (1) L1: QMD Hot Retrieval and Indexing Layer
* **Storage Engine**: Built-in in-memory and high-frequency chunk hot index, connected directly to the backend vector database at runtime via `QMD_BACKEND=pg`.
* **Contract Constraints**:
  * **Fully Rebuildable**: L1 must never hold exclusive data. When a node fails or a container is rebuilt, running `qmd index` fully repopulates it from L2.
  * **High Concurrency**: Exposes `mcp://` and HTTP REST endpoints as an MCP server, shielding the core database from direct concurrent search load.

#### (2) L2: PostgreSQL + pgvector Authoritative Layer
* **Extension List**: The PostgreSQL 17 image ships with `pgvector` (vector distance calculations), `pg_jieba` (Chinese semantic tokenization), `pg_trgm` (trigram fuzzy matching), and `pgmq` (event message queue).
* **Core Schema Specification**:
  ```sql
  -- 1. Primary task table and state machine
  CREATE TABLE IF NOT EXISTS agent_tasks (
      task_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      workspace_id VARCHAR(64) NOT NULL,
      title VARCHAR(255) NOT NULL,
      status VARCHAR(32) NOT NULL DEFAULT 'open', -- open, running, completed, archived
      priority VARCHAR(16) NOT NULL DEFAULT 'medium',
      executor_type VARCHAR(32) NOT NULL,        -- dsh, opencode, codex, claude
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
      updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
  );

  -- 2. Threads and sessions table
  CREATE TABLE IF NOT EXISTS agent_task_threads (
      thread_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      task_id UUID NOT NULL REFERENCES agent_tasks(task_id) ON DELETE CASCADE,
      role VARCHAR(32) NOT NULL,                 -- user, assistant, system, tool
      content TEXT NOT NULL,
      metadata JSONB DEFAULT '{}',
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
  );

  -- 3. Memory and fact triples table
  CREATE TABLE IF NOT EXISTS agent_task_facts (
      fact_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      task_id UUID REFERENCES agent_tasks(task_id) ON DELETE SET NULL,
      subject VARCHAR(128) NOT NULL,
      predicate VARCHAR(64) NOT NULL,
      object TEXT NOT NULL,
      confidence REAL DEFAULT 1.0,
      extracted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
  );

  -- 4. Vector embedding index table (supports 768 / 1536 dimensions)
  CREATE TABLE IF NOT EXISTS agent_task_embeddings (
      embedding_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      source_id UUID NOT NULL,                   -- links to thread_id or fact_id
      source_type VARCHAR(32) NOT NULL,
      embedding vector(1536),                    -- pgvector extension type
      chunk_text TEXT NOT NULL,
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
  );
  CREATE INDEX IF NOT EXISTS idx_embeddings_cosine ON agent_task_embeddings USING hnsw (embedding vector_cosine_ops);
  ```

#### (3) L3: Cloud Drive / S3 Cold Archive Layer
* **Archive Triggers**:
  * Task is in `completed` or `archived` state with last updated time $\ge 30$ days ago.
  * Individual attachment size $\ge 10\text{ MB}$ (e.g., audio, long execution recordings, build image tarballs).
* **Directory Layout Specification**:
  ```text
  /cloud-drive/xworkmate/
  ├── models-cache/                # Shared local GGUF / embedding cache
  │   └── bge-m3-q8_0.gguf
  ├── task-archives/               # Cold task archive bundles (immutable JSONL + sha256)
  │   └── 2026/10/
  │       └── task-9d94951b.archive.jsonl.gz
  └── artifacts/                   # Build artifacts and execution evidence bundles
      └── snapshots/
  ```

---

## 3. Full xworkmate-bridge + AI Workspace Collaboration Contract

### 1. Bridge Thin Control-Plane Contract
As the central translator between multiple executors and the memory hub, Bridge implements three standard APIs:
* `GET /api/v1/agent/catalog`: Broadcasts callable executors in the current workspace (DSH, OpenCode, Codex, etc.), their capabilities, and health status.
* `POST /api/v1/agent/ingest`: Accepts context snapshots, execution results, and fact snippets from external executors, writes them to L2, and notifies L1.
* `GET /api/v1/agent/threads`: Provides unified task-thread queries for multi-source aggregation in the App sidebar.

### 2. XWorkMate App Presentation and Sidebar Task Aggregation Constraints

![XWorkMate App Overview Dashboard and Task Threads](assets/ai-workspace-agent-memory/xworkmate-app-dashboard-threads.png)

*Figure 3-1: XWorkMate App overview dashboard and multi-executor/task-thread summary board.*

![XWorkMate App Sidebar Task Aggregation and Bridge Connection Flow](assets/ai-workspace-agent-memory/xworkmate-app-sidebar-bridge-connect.png)

*Figure 3-2: XWorkMate App sidebar task aggregation view and self-hosted ACP Bridge authentication onboarding.*

* **Source Tag Identification**: Tasks blended into the existing task list must explicitly display the `[Bridge/QMD]` source badge.
* **Zero Intrusion and Read-Only Principle**: Phase 1 implements only read-only listing and detail views; the App must not mutate or bypass permissions to write back to authoritative L2 state.
* **Zero UI Breakage Standard**: Do not modify `lib/widgets` or break existing mobile/desktop responsive grid layouts.

---

## 4. Production Delivery and Automated Deployment Standard

To support both local development and production deployments of varying scale, the system provides two completely decoupled one-click deployment scripts that strictly enforce the **"zero disk persistence, zero log leakage, print once to terminal"** security red lines.

### 1. Script Inventory and Responsibilities

| Script File | Positioning | Default Behavior (No Args) | Advanced Options |
| :--- | :--- | :--- | :--- |
| [`setup-ai-memory-hub.sh`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/scripts/setup-ai-memory-hub.sh)<br>*(alias/compat `setup-qmd-storage.sh`)* | AI-Memory-Hub<br>(Storage & retrieval foundation) | **All-in-One Full Stack**: Launches QMD Server + PostgreSQL (pgvector + jieba/trgm) + extended storage (`pgdata` + `models` + `storage`), bound to `127.0.0.1` | `--mode https --domain <domain>` enables Caddy production TLS; `--mode intranet` binds LAN interface; `--pg-only` deploys only the authoritative DB foundation; supports Vault env injection |
| [`setup-xworkmate-workspace.sh`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/scripts/setup-xworkmate-workspace.sh) | AI Workspace<br>(Business & control-plane hub) | **All-in-One Full Stack**: Launches the full Bridge + QMD + PostgreSQL collaboration suite with Agent catalog, task aggregation, and client onboarding | `--mode https --domain <domain>` production TLS convergence; `--standalone` / `--bridge-only` deploys only the Bridge node linked to an external AI-Memory-Hub; supports Vault env injection |

### 2. Deployment Mode Matrix

```text
┌───────────────┬─────────────────────────────┬─────────────────────────────┐
│ Deploy Mode   │ Network Exposure            │ Security Constraint         │
├───────────────┼─────────────────────────────┼─────────────────────────────┤
│ 1. dev/local  │ 127.0.0.1:8787 / 8181/15432 │ Local only, no external exp │
│ 2. intranet   │ LAN NIC IP / 0.0.0.0        │ LAN-only, enforced by Token │
│ 3. https      │ 80/443 (Caddy auto TLS)     │ DB internal only, edge TLS  │
└───────────────┴─────────────────────────────┴─────────────────────────────┘
```

### 3. Implementation of the Three Security Red Lines
1. **Zero Disk Persistence**:
   * Generating `.env` files on disk or writing plaintext secrets into script files is strictly prohibited.
   * Passwords and tokens are generated strictly in memory and passed directly to the Docker Compose runtime via parent-process environment variables:
     ```bash
     AI_WORKSPACE_AUTH_TOKEN="$AI_WORKSPACE_AUTH_TOKEN" docker compose up -d
     ```
2. **Zero Log Leakage**:
   * Scripts enforce `set +x`, prohibiting any shell trace output of variable assignments.
   * Automated health probes use silent redirection (`curl -s ... >/dev/null`).
3. **Single Terminal Print and Immediate Cleanup**:
   * Once all health probes converge, the terminal prints a standardized ANSI summary card with endpoints and auth tokens.
   * Before exit, `trap cleanup_secrets EXIT` immediately invokes `unset` to scrub secrets from memory.

---

## 5. Acceptance Baseline and Self-Check Checklist

Before formal delivery and production go-live, all four health checks below must pass:

1. **L2 Database Extension Check**:
   ```bash
   docker exec -i agent-postgresql psql -U postgres -d postgres -c \
     "SELECT extname, extversion FROM pg_extension WHERE extname IN ('vector', 'pg_trgm', 'pg_jieba');"
   ```
   *Expected*: Returns all 3 extensions in a healthy installed state.

2. **L1 QMD Hybrid Search Connectivity**:
   ```bash
   curl -s -f -H "Authorization: Bearer <QMD_INGEST_TOKEN>" \
     http://127.0.0.1:8181/api/v1/agent/ingest/health | jq .
   ```
   *Expected*: HTTP 200 with `status: ok`.

3. **Bridge Agent Catalog Accessibility**:
   ```bash
   curl -s -f -H "Authorization: Bearer <AI_WORKSPACE_AUTH_TOKEN>" \
     http://127.0.0.1:8787/api/v1/agent/catalog | jq .
   ```
   *Expected*: HTTP 200 listing active Agent roles and endpoints.

4. **End-to-End Smoke Test**:
   * Configure the Bridge URL and Token under XWorkMate App "Settings -> Account & Sync".
   * Confirm in the client sidebar task list that remote QMD tasks appear blended alongside local tasks with the `[Bridge]` source tag.
