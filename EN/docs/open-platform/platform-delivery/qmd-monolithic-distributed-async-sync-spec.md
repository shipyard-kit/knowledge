---
title: QMD Monolithic Runtime and Distributed Asynchronous Sync Architecture Spec
description: "Release baseline: 2026-11-14 · Architecture domain: AI Workspace / Task Memory Hub (X-Memory-Hub) / QMD · Core principles: lightweight high-cohesion monolith, local zero-blocking retrieval, async decoupled eventual consistency, four-tier progressive ladder"
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# QMD Monolithic Runtime and Distributed Asynchronous Sync Architecture Spec

> **Release Baseline**: 2026-11-14 · **Architecture Domain**: AI Workspace / Task Memory Hub (X-Memory-Hub) / QMD  
> **Core Principles**: **Lightweight high-cohesion monolith, local zero-blocking retrieval, async decoupled eventual consistency, four-tier progressive ladder**

---

## 1. Architectural Background and Strategic Decision

Within the AI Workspace and multi-agent collaboration ecosystem (Antigravity, Codex, Claude, OpenCode, XWorkmate), QMD (Query Markup Documents) firmly **remains a monolithic runtime (Monolithic Run-to-Completion Engine)** and rejects heavyweight distributed consensus state machines (Raft/Paxos), distributed transactions, and sharded/partitioned cluster management.

To simultaneously satisfy **instant local developer ergonomics**, **lightweight multi-device distributed collaboration**, **team-scale concurrent vector collaboration**, and **enterprise long-term cold archival**, QMD defines a clean, orthogonal four-tier evolution ladder:

```mermaid
flowchart TD
    subgraph Level1 ["1. Baseline Mode"]
        direction LR
        L1_Core["Monolithic QMD Engine"] --- L1_DB["Local SQLite (FTS5 / vec)"] --- L1_Sync["sync Async Replication"]
    end

    subgraph Level1_5 ["2. Simple Distributed Mode (Hub-Spoke)"]
        direction LR
        Hub["1 Central QMD Hub\n(:8181 Ingest & Broadcast)"] <===>|HTTP SSE / Delta Sync| Nodes["N Terminal QMD Spoke Nodes\n(Local Monolithic SQLite · Local Read / Async Write)"]
    end

    subgraph Level2 ["3. Extended Mode"]
        direction LR
        L2_Core["Monolithic QMD Engine"] --- L2_PG["PostgreSQL (pgvector / HNSW Index)"]
    end

    subgraph Level3 ["4. Enterprise Persistent Storage Mode"]
        direction LR
        L3_Core["Monolithic QMD Engine"] --- L3_PG["PostgreSQL (pgvector)"] --- L3_Cold["External Cold Archive\n(Google Drive / S3 / WebDAV)"]
    end

    Level1 -->|Multi-device collaboration| Level1_5
    Level1_5 -->|Team concurrency / structured relations| Level2
    Level2 -->|Long-term compliance & cold backup| Level3
```

### 1. Definitions of the Four Tiers

1. **Baseline / Minimalist Mode**:
   - **`QMD + SQLite + sync`**
   - Local monolith with zero external database dependencies;
   - Uses local SQLite (FTS5 full-text search + sqlite-vec vectors) for instant, zero-config startup;
   - A standalone `sync` module/scheduled job handles cross-device async reconciliation.
2. **Simple Distributed Mode (Hub-Spoke)**:
   - **`QMD Hub-Spoke (1 Central Hub + N Edge/Terminal Nodes + Delta Sync)`**
   - Local reads: every terminal maintains a local SQLite replica with 0 ms network overhead for search;
   - Incremental streaming: async alignment via lightweight HTTP SSE event streams or delta bundles;
   - Centralized compute: the Hub runs heavy embedding computations while resource-constrained edge nodes sync vector fragments directly;
   - Offline autonomy: every node operates completely self-contained offline and resumes incrementally when reconnected.
3. **Extended Mode (Hybrid Vector)**:
   - **`QMD + PG (vector)`**
   - Enabled when team collaboration, concurrent multi-agent sharing, multi-environment services, authoritative structured facts, and large-scale vector search are required;
   - QMD connects to PostgreSQL 17 + pgvector (supporting HNSW indexes, namespace isolation, complex metadata relation queries, and `fence` optimistic concurrency locking).
4. **Enterprise Persistent Storage Mode (Long-Term Archival)**:
   - **`QMD + PG (vector) + External Archive (Google Drive or Object Storage S3)`**
   - Full-lifecycle persistence and multi-layer disaster recovery;
   - L1 (QMD hot search) + L2 (PG vector authoritative tier) + L3 (Google Drive / S3 cold tier for large objects, full session logs, and immutable historical evidence archives);
   - At any time, L1/L2 can be fully rebuilt from L3 snapshots and GitOps.

---

## 2. Mode 1: Baseline Mode (`QMD + SQLite + sync`)

Baseline mode is the foundation that keeps QMD lightweight, clean, and ready out of the box.

```text
┌────────────────────────────────────────────────────────┐
│               Local Agent / IDE (Client)               │
└───────────────────────────┬────────────────────────────┘
                            │ (stdio / 127.0.0.1:8182)
                            ▼
┌────────────────────────────────────────────────────────┐
│                Monolithic QMD Runtime Engine           │
│  - BM25 Lexical Analyzer                               │
│  - Local Embedding Adapter (Ollama / Llama.cpp)        │
│  - Context Assembly and Reranking                      │
└───────────────────────────┬────────────────────────────┘
                            │ (Local In-Process Driver)
                            ▼
┌────────────────────────────────────────────────────────┐
│                 Local SQLite Storage File              │
│  - ~/.local/share/qmd/index.sqlite                     │
│  - FTS5 Full-Text Index + sqlite-vec Virtual Table     │
│  - Local Outbox Change Log Table                       │
└───────────────────────────┬────────────────────────────┘
                            │ (Background Non-Blocking Poll)
                            ▼
┌────────────────────────────────────────────────────────┐
│                 sync Asynchronous Module               │
│  - Content Hash (SHA-256) Reconciliation               │
│  - Incremental Push to Remote Peer or Central Repo     │
│  - Silent Offline Backlog, Idempotent Catch-Up Online  │
└────────────────────────────────────────────────────────┘
```

---

## 3. Mode 2: Simple Distributed Mode (QMD Hub-Spoke)

To solve memory sharing across multiple workstations (such as a local macOS workbench, test servers, and 8 overseas Edge Agent nodes) while **completely avoiding Raft/Paxos/etcd cluster complexity**, QMD adopts a **Hub-Spoke minimal distributed architecture**.

```mermaid
flowchart TD
    subgraph CentralHub ["Central Node (QMD Central Hub · e.g. mcp.svc.plus)"]
        Hub_API["HTTP Ingest & Broadcast API (:8181)"]
        Hub_Engine["QMD Hub Monolith Engine"]
        Hub_Embed["Centralized Embedding Worker (GPU Offload)"]
        Hub_Store["Central Metadata Store (SQLite / Lightweight PG)"]
        
        Hub_API --> Hub_Engine
        Hub_Engine --> Hub_Embed
        Hub_Engine --> Hub_Store
    end

    subgraph Spoke_Mac ["Terminal A: Local macOS"]
        Mac_Agent["Antigravity / Cursor / Claude"] --> Mac_QMD["Monolithic QMD (stdio)"]
        Mac_QMD --> Mac_SQLite["Local SQLite (Local Read 0ms)"]
        Mac_QMD -.->|Outbox Async Push| Mac_Sync["Sync Client"]
    end

    subgraph Spoke_VPS ["Terminal B: Edge Agent Node (Linux VPS)"]
        VPS_Agent["Edge Agent CLI"] --> VPS_QMD["Monolithic QMD (:8182)"]
        VPS_QMD --> VPS_SQLite["Local SQLite (Local Read 0ms)"]
        VPS_QMD -.->|Outbox Async Push| VPS_Sync["Sync Client"]
    end

    subgraph Spoke_Remote ["Terminal C: Remote Test Host (SIT-K3S-V6)"]
        Rem_Agent["CI/CD Runner"] --> Rem_QMD["Monolithic QMD"]
        Rem_QMD --> Rem_SQLite["Local SQLite (Local Read 0ms)"]
        Rem_QMD -.->|Outbox Async Push| Rem_Sync["Sync Client"]
    end

    Mac_Sync <==>|SSE Subscription / Delta Pull| Hub_API
    VPS_Sync <==>|SSE Subscription / Delta Pull| Hub_API
    Rem_Sync <==>|SSE Subscription / Delta Pull| Hub_API
```

### Core Mechanisms
1. **Local-First Read (Zero Network RTT)**: Each Spoke maintains a complete local SQLite mirror; Agent search runs 100% locally with response time $< 5\text{ ms}$;
2. **Asynchronous Delta Write**: Writes hit the local Outbox and return immediately; background sync pushes to the Hub, which assigns a globally monotonic `fence` and broadcasts updates via SSE to other Spokes;
3. **Compute Offload (Embedding As A Service)**: Low-compute edge nodes skip heavy local inference while the Hub computes embeddings and broadcasts them alongside deltas;
4. **Offline Isolation and Self-Healing**: Nodes stay self-sufficient during network partitions and catch up automatically using `since_fence` upon reconnection.

---

## 4. Mode 3: Extended Mode (`QMD + PG vector`)

When scaling from single-user multi-device usage to concurrent multi-agent team collaboration or container clusters (such as SIT-K3S-V6), switch seamlessly to **`QMD + PG (vector)`**.

- Switch the storage adapter via `QMD_BACKEND=pg` with identical API and CLI surfaces;
- Native HNSW vector indexes and multi-dimensional namespaces (`knowledge-reference`, `platform-delivery`, `agent-threads`);
- Optimistic locking via `thread_id` + `fence` safeguards concurrent multi-agent writes.

---

## 5. Mode 4: Enterprise Persistent Storage Mode (`QMD + PG vector + External Archive`)

The end-state architecture for production observability and compliance governance (**L1 Hot Tier + L2 Authoritative Tier + L3 Cold Archive Tier**).

- **Google Drive / local cloud-drive client**: incremental immutable archival in a locally mounted directory;
- **S3-compatible object storage (Cloudflare R2 / AWS S3 / MinIO)**: sanitized, compressed storage of full JSONL session logs and knowledge-base Git snapshots;
- **Tamper-evident hashing**: accompanied by SHA-256 checksums recorded in `manifest.json`;
- **Catastrophic disaster rebuild**: pull snapshots from external cloud storage and restore PG plus QMD indexes within seconds.

---

## 6. Environment Configuration and Quick-Switch Guide

### 1. Mode 1: Baseline Mode (macOS / Standalone Local)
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
# [Central Hub Node]
export QMD_ROLE=hub
export QMD_LISTEN_PORT=8181
export QMD_EMBED_WORKER_ENABLE=1
export QMD_EMBED_MODEL="qwen3-embedding:0.6b"
qmd-hub --daemon

# [Edge / Terminal Spoke Node]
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

### 4. Mode 4: Enterprise Persistent Storage Mode (PG + External Archive)
```bash
export QMD_ARCHIVE_STORAGE_TYPE="s3"  # or "gdrive"
export QMD_ARCHIVE_S3_ENDPOINT="https://s3.us-west-004.backblazeb2.com"
export QMD_ARCHIVE_S3_BUCKET="ai-workspace-archive"
export QMD_ARCHIVE_RETENTION_DAYS=30
export QMD_ARCHIVE_CRON="0 3 * * *"  # Daily archive at 03:00
```

---

## 7. Summary and Rollout Verification

This spec establishes QMD's end-state roadmap: **stay monolithic, distribute via async sync, and progress along a four-tier ladder on demand**:
1. Lightweight individual dev: **`QMD + SQLite + sync`**, zero dependencies, zero overhead;
2. Multi-device collaboration: **`QMD Hub-Spoke` simple distributed**, 0 ms local reads, incremental async streaming;
3. Team multi-agent collaboration: **`QMD + PG (vector)`**, shared transactional state and unified HNSW vectors;
4. Enterprise DR and compliance: add **external archive (Google Drive / S3)** for a self-healing three-tier memory asset.

---

## 8. Rollout Receipts

- 2026-11-14: Bidirectional async sync between the Grok Bot box (Tier 1 Spoke) and sit-k3s-v6 (Tier 4 Enterprise + Hub-Spoke center) deployed and verified; see [QMD Hub-Spoke Deployment Receipt (2026-11-14)](../../../../internal/ops/platform-delivery/architecture/QMD-Hub-Spoke部署回执-20261114.md).
- 2026-11-14: Spoke-side `qmd login` (reusing accounts.svc.plus, supporting official/custom Hub domains and interactive or single-shot non-interactive MFA) documented in [QMD Hub Login: `qmd login` Unified Authentication Guide](qmd-hub-login-auth-guide.md).
