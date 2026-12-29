---
title: QMD Monolithic Runtime Engine, Distributed Async Sync, and Progressive Evolution Architecture Specification
description: Establishes QMD's strategic positioning around monolithic execution and distributed asynchronous sync, defining the complete architecture specification for Minimalist (QMD + SQLite + sync), Simple Distributed (QMD Hub-Spoke), Extended (QMD + PG vector), and Enterprise Persistent Archive (QMD + PG vector + External Archive/Google Drive/S3) modes.
entity: open-platform
doc_type: reference
lang: en
slug: qmd-monolithic-engine-distributed-async-sync-spec
status: release
date: 2026-11-14
category: reference
tags:
- qmd
- sqlite
- postgresql
- pgvector
- google-drive
- s3
- monolithic-runtime
- simple-distributed
- hub-spoke
- distributed-async-sync
- ai-memory-hub
version: '1.2'
---

# QMD Monolithic Runtime Engine, Distributed Async Sync, and Progressive Evolution Architecture Specification

> **Release Baseline**: 2026-11-14 · **Scope**: AI Workspace / Task Memory Hub (X-Memory-Hub) / QMD  
> **Core Principle**: **Lightweight High-Cohesion Monolith, Zero-Blocking Local Retrieval, Async Decoupled Eventual Consistency, Four-Tier On-Demand Evolution**

---

## 1. Core Architectural Philosophy and Four-Tier Evolution

Within the AI Workspace and multi-agent collaboration ecosystem (Antigravity, Codex, Claude, OpenCode, XWorkMate), QMD (Query Markup Documents) intentionally **remains a monolithic run-to-completion engine**, declining to introduce heavy distributed consensus state machines (Raft/Paxos), distributed transactions, or sharded/partitioned cluster management.

To simultaneously satisfy **zero-setup speed for local developers**, **lightweight distributed sync across multiple devices**, **team-scale concurrent vector collaboration**, and **enterprise long-term persistent cold archival**, QMD defines four strictly orthogonal, clean progressive tiers:

```mermaid
flowchart TD
    subgraph Level1 ["1. Minimalist Mode (Baseline)"]
        direction LR
        L1_Core["Monolithic QMD Engine"] --- L1_DB["Local SQLite (FTS5 / vec)"] --- L1_Sync["Async sync"]
    end

    subgraph Level1_5 ["2. Simple Distributed Mode (Hub-Spoke)"]
        direction LR
        Hub["1 Central QMD Hub\n(:8181 Ingest & Broadcast)"] <===>|HTTP SSE / Delta Sync| Nodes["N Spoke QMD Nodes\n(Local Monolithic SQLite · Local Read / Async Write)"]
    end

    subgraph Level2 ["3. Extended Mode"]
        direction LR
        L2_Core["Monolithic QMD Engine"] --- L2_PG["PostgreSQL (pgvector / HNSW index)"]
    end

    subgraph Level3 ["4. Enterprise Persistent Mode"]
        direction LR
        L3_Core["Monolithic QMD Engine"] --- L3_PG["PostgreSQL (pgvector)"] --- L3_Cold["External Cold Archive\n(Google Drive / S3 / WebDAV)"]
    end

    Level1 -->|Multi-device sync| Level1_5
    Level1_5 -->|Team concurrency / structured relations| Level2
    Level2 -->|Long-term compliance & cold backup| Level3
```

### 1. Four-Tier Comparison Matrix

| Architecture Tier | Core Stack | Use Cases & Positioning | External Dependencies | Retrieval & Sync Mechanism |
| :--- | :--- | :--- | :--- | :--- |
| **Minimalist Mode**<br>*(Minimalist)* | **`QMD + SQLite + sync`** | • Individual / local developer desktops (macOS / Linux)<br>• Standalone offline development | **Zero external deps**<br>(Single SQLite file) | • Local SQLite FTS5 full-text index + sqlite-vec vectors<br>• Sub-millisecond local read/write<br>• Standalone `sync` timer/script handles async delta sync |
| **Simple Distributed**<br>*(Simple Distributed)* | **`QMD Hub-Spoke`**<br>*(1 Hub + N Spoke Nodes)* | • Multiple dev machines (Mac + Linux + remote VPS)<br>• 8 overseas Edge Agent nodes collaborating<br>• Cross-device memory sync without heavy clusters | Public HTTP/HTTPS port<br>(No etcd/Raft overhead) | • **Local reads**: Each node keeps a local SQLite replica for 0 ms read latency<br>• **Delta sync**: Bidirectional async alignment via HTTP SSE or Delta API<br>• **Offline autonomy**: Nodes keep working offline and reconcile on reconnect |
| **Extended Mode**<br>*(Extended)* | **`QMD + PG (vector)`** | • Concurrent multi-agent team writes and sharing<br>• Centralized production memory hub<br>• Cross-microservice and task-thread retrieval | PostgreSQL 17 + pgvector | • Native HNSW / IVFFlat high-dimensional vector indexing with namespace isolation<br>• Structured ACID transactions<br>• Optimistic concurrency control via `thread_id` + `fence` |
| **Persistent Archive**<br>*(Enterprise)* | **`QMD + PG (vector) + External Archive`**<br>*(Google Drive / Object Storage S3)* | • Enterprise multi-cloud, multi-environment DR<br>• 30+ day full historical transcript archival<br>• Long-term retention of large binaries & model weights | PostgreSQL + Cloud Drive/S3/WebDAV | • **L1 Hot Retrieval**: Monolithic QMD ultra-fast retrieval (rebuildable anytime)<br>• **L2 Authoritative Relational**: PG stores only lightweight structured metadata ($\le 16\text{ KiB}$)<br>• **L3 Cold Archive**: External drive stores redacted originals supporting disaster replay |

---

## 2. Mode 1: Minimalist Mode (QMD + SQLite + sync)

Minimalist mode is the foundation keeping QMD lightweight, pure, and ready out of the box.

```text
┌────────────────────────────────────────────────────────┐
│               Local Agent / IDE (Client)               │
└───────────────────────────┬────────────────────────────┘
                            │ (stdio / 127.0.0.1:8182)
                            ▼
┌────────────────────────────────────────────────────────┐
│               Monolithic QMD Runtime Engine            │
│  - BM25 Lexical Analyzer                               │
│  - Local Embedding Adapter (Ollama / Llama.cpp)        │
│  - Context Assembly and Reranking                      │
└───────────────────────────┬────────────────────────────┘
                            │ (Local In-Process Driver)
                            ▼
┌────────────────────────────────────────────────────────┐
│                 Local SQLite Storage File              │
│  - ~/.local/share/qmd/index.sqlite                     │
│  - FTS5 Full-Text Table + sqlite-vec Virtual Table     │
│  - Local Outbox Change Log Table                       │
└───────────────────────────┬────────────────────────────┘
                            │ (Background Non-Blocking Poll)
                            ▼
┌────────────────────────────────────────────────────────┐
│                  Async sync Module                     │
│  - Content-hash (SHA-256) delta reconciliation         │
│  - Incremental push to peer node or central repo       │
│  - Silent queue offline, idempotent catch-up online    │
└────────────────────────────────────────────────────────┘
```

### Core Characteristics
1. **Single-File Storage**: All index metadata and vectors live inside a single `.sqlite` file—no database server installation required.
2. **Ultra-Fast Startup**: Cold start takes $< 50\text{ ms}$, with memory footprint $< 60\text{ MB}$.
3. **Async Sync Decoupling**: Agents interact solely with local SQLite; the `sync` module runs as a non-blocking background coroutine or lightweight daemon script that asynchronously syncs with a Git knowledge base or peer.

---

## 3. Mode 2: Simple Distributed Mode (QMD Hub-Spoke)

To share memory across multiple workstations (e.g., local macOS workstation, staging servers, and 8 overseas Edge Agent nodes) while **completely avoiding Raft/Paxos/etcd cluster complexity**, QMD adopts a **Hub-Spoke minimalist distributed architecture**.

```mermaid
flowchart TD
    subgraph CentralHub ["Central Hub (QMD Central Hub · e.g., mcp.svc.plus)"]
        Hub_API["HTTP Ingest & Broadcast API (:8181)"]
        Hub_Engine["QMD Hub Monolith Engine"]
        Hub_Embed["Central Embedding Worker (GPU Compute Offload)"]
        Hub_Store["Central Metadata Store (SQLite / Light PG)"]
        
        Hub_API --> Hub_Engine
        Hub_Engine --> Hub_Embed
        Hub_Engine --> Hub_Store
    end

    subgraph Spoke_Mac ["Endpoint A: macOS Local"]
        Mac_Agent["Antigravity / Cursor / Claude"] --> Mac_QMD["Monolithic QMD (stdio)"]
        Mac_QMD --> Mac_SQLite["Local SQLite (Local Read 0ms)"]
        Mac_QMD -.->|Async Outbox Push| Mac_Sync["Sync Client"]
    end

    subgraph Spoke_VPS ["Endpoint B: Edge Agent Node (Linux VPS)"]
        VPS_Agent["Edge Agent CLI"] --> VPS_QMD["Monolithic QMD (:8182)"]
        VPS_QMD --> VPS_SQLite["Local SQLite (Local Read 0ms)"]
        VPS_QMD -.->|Async Outbox Push| VPS_Sync["Sync Client"]
    end

    subgraph Spoke_Remote ["Endpoint C: Remote Test Host (SIT-K3S-V6)"]
        Rem_Agent["CI/CD Runner"] --> Rem_QMD["Monolithic QMD"]
        Rem_QMD --> Rem_SQLite["Local SQLite (Local Read 0ms)"]
        Rem_QMD -.->|Async Outbox Push| Rem_Sync["Sync Client"]
    end

    Mac_Sync <==>|SSE Events / Delta Pull| Hub_API
    VPS_Sync <==>|SSE Events / Delta Pull| Hub_API
    Rem_Sync <==>|SSE Events / Delta Pull| Hub_API
```

### 1. Core Design Principles: Read Local, Write Central, Async Stream
1. **Local-First Read (Zero Network RTT)**:
   - Every Spoke node maintains a complete local SQLite mirror;
   - When agents call `qmd query`, `qmd search`, or `qmd vsearch`, **100% of queries hit local SQLite** with zero public HTTP calls;
   - Response times stay $< 5\text{ ms}$, fully insulated from WAN latency, packet loss, or outages.
2. **Write Forwarding or Local Staging (Asynchronous Delta Sync)**:
   - When a new note or handoff is created, the Spoke writes to its local Outbox table and immediately returns success to the agent;
   - The Sync Client then pushes deltas over unidirectional HTTPS to the Hub via `POST /api/v1/sync/push`;
   - The Hub assigns a globally monotonic version sequence (`fence`) and broadcasts update notifications to online Spokes over SSE (Server-Sent Events).
3. **Centralized Compute Offload (Embedding as a Service)**:
   - Small edge VPS nodes (e.g., 1C/1G Agent hosts) do not need to run heavy local Ollama or Llama models;
   - Edge nodes sync text only; the Hub computes 1024-dimensional embeddings asynchronously in the background and broadcasts ready-made vector chunks to edge nodes to store directly in `sqlite-vec`.
4. **Partition Tolerance and Self-Healing**:
   - When a device goes offline (laptop closed, in-flight, edge network jitter), local retrieval, reading, and local writes remain completely unaffected;
   - Upon reconnecting, the Sync Client sends `GET /api/v1/sync/pull?since_fence=<last_local_fence>`, replays only the offline delta, and converges automatically.

---

## 4. Mode 3: Extended Mode (QMD + PG vector)

When usage scales from single-user multi-device workflows to concurrent multi-executor team collaboration or container clusters (such as SIT-K3S-V6), transition seamlessly to **QMD + PG (vector)**.

### Core Characteristics
1. **Driver Switch with Identical Interfaces**:
   Switch the underlying storage adapter via `QMD_BACKEND=pg`; QMD core logic, MCP tool interfaces, and search APIs remain completely unchanged.
2. **Namespaces and Multi-Dimensional Isolation**:
   - `namespace: "knowledge-reference"`: Official delivery reference documentation vectors;
   - `namespace: "knowledge-platform-delivery"`: Platform operations and handoff delivery whitepapers;
   - `namespace: "agent-threads"`: Multi-agent relay task contexts.
3. **Concurrency Safety and Distributed Lease (`Fence`)**:
   Uses `thread_id` + `fence` optimistic locking to guarantee monotonically increasing state machines across concurrent agent writes and eliminate overwrite conflicts.

---

## 5. Mode 4: Enterprise Persistent Storage Mode (QMD + PG vector + External Archive)

This is the target state for production observability and compliance governance (**L1 Hot Layer + L2 Authoritative Layer + L3 Cold Archive Layer**).

```mermaid
flowchart TD
    subgraph Ingestion ["Data Production & Session Input"]
        Agent[Multi-Agent Collaboration] --> Bridge[xworkmate-bridge Control Plane]
    end

    subgraph MemoryTier ["Three-Tier Storage Matrix"]
        L1["L1: QMD Monolithic Hot Search Layer\n(ms-level BM25 + vector recall · discardable & rebuildable)"]
        L2["L2: PostgreSQL Authoritative Layer\n(pgvector · transactional audit · lightweight metadata)"]
        L3["L3: External Cold Archive Storage\n(Google Drive / Object Storage S3 / WebDAV)"]
    end

    Bridge -->|1. Write lightweight metadata in ms| L2
    L2 -.->|2. Async trigger/backfill| L1
    L2 -->|3. Pack >30 days or terminal state| L3

    subgraph SelfHealing ["Extreme DR & Self-Healing Pipeline"]
        L3 -.->|Pull snapshot from cloud drive| L2
        L2 -.->|Full replay to rebuild index| L1
    end
```

### 1. External Archive Media Selection and Integration Contract
- **Google Drive / Local Cloud Drive Client**:
  Suitable for desktop/personal workbench environments, writing immutable incremental archives into a locally mounted directory (e.g., `~/Google Drive/AI-Workspace-Archive/`).
- **S3-Compatible Object Storage (Cloudflare R2 / AWS S3 / MinIO)**:
  Suitable for production container clusters, periodically archiving compressed bundles through a unified S3 client:
  - Session transcript archive path: `s3://xworkmate-archive/{env}/transcripts/{year}/{month}/{conversation_id}.jsonl.gz`
  - Knowledge base snapshot path: `s3://xworkmate-archive/knowledge-snapshots/{git_commit_sha}.tar.gz`

---

## 6. Environment Configuration and Quick-Switch Guide for All Four Modes

### 1. Mode 1: Minimalist Mode (macOS / Standalone Local)
```bash
export QMD_BACKEND=sqlite
export QMD_LOCAL_NO_AUTH=1
export QMD_DATA_DIR="$HOME/.local/share/qmd"
export QMD_ASYNC_SYNC_ENABLE=1
export QMD_SYNC_TARGET_GIT="git@github.com:ai-workspace-services/knowledge.git"

qmd mcp --http --port 8182
```

### 2. Mode 2: Simple Distributed Mode (Hub-Spoke)
```bash
# [Central Hub Node Startup]
export QMD_ROLE=hub
export QMD_LISTEN_PORT=8181
export QMD_EMBED_WORKER_ENABLE=1
export QMD_EMBED_MODEL="qwen3-embedding:0.6b"
qmd-hub --daemon

# [Edge / Endpoint Spoke Node Startup]
export QMD_ROLE=spoke
export QMD_BACKEND=sqlite
export QMD_HUB_URL="https://mcp.svc.plus/api/v1/memory"
export QMD_HUB_TOKEN="<VAULT_INJECTED_TOKEN>"
export QMD_AUTO_SYNC_INTERVAL="60s"
qmd mcp --http --port 8182
```

### 3. Mode 3: Extended Mode (PG vector)
```bash
export QMD_BACKEND=pg
export PGHOST="postgresql.svc.plus"
export PGPORT=15432
export PGDATABASE="qmd_memory"
export PGUSER="qmd_writer"
export PGPASSWORD="<VAULT_INJECTED_PASSWORD>"
export QMD_EMBED_MODEL="qwen3-embedding:0.6b"
export QMD_EMBED_API_BASE_URL="http://127.0.0.1:11434/v1"
```

### 4. Mode 4: Enterprise Persistent Storage Mode (PG + External Drive Archive)
```bash
export QMD_ARCHIVE_STORAGE_TYPE="s3"  # or "gdrive"
export QMD_ARCHIVE_S3_ENDPOINT="https://s3.us-west-004.backblazeb2.com"
export QMD_ARCHIVE_S3_BUCKET="ai-workspace-archive"
export QMD_ARCHIVE_RETENTION_DAYS=30
export QMD_ARCHIVE_CRON="0 3 * * *"  # Daily archive at 03:00
```

---

## 7. Summary and Rollout Verification

This specification establishes QMD's end-state evolution roadmap—**"stay monolithic, distribute via async sync, advance across four tiers on demand"**:
1. Lightweight individual development: **`QMD + SQLite + sync`**, zero dependencies and zero overhead.
2. Multi-device / multi-endpoint collaboration: **`QMD Hub-Spoke` simple distributed mode**, 0 ms local reads with async delta streaming.
3. Multi-agent team collaboration: **`QMD + PG (vector)`**, shared transactional state and unified HNSW vector indexing.
4. Enterprise DR and compliance: extend with **external archiving (Google Drive / S3)** to form a closed-loop, self-healing three-tier memory asset.
