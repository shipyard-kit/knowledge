---
title: "V1→V6 Deployment Architecture Evolution (5/7) · Streaming Vault Restore & 920k-Row Ledger Migration"
description: Zero secret leaks, full Vault Raft state replacement over HTTPS memory streams, and one-way migration of 42 PostgreSQL tables, 370 users, and 921,430 ledger entries.
entity: open-platform
doc_type: blog
lang: en
slug: v1-v6-05-vault-restore-and-92w-data-migration
status: published
date: 2026-11-03
category: cloud-infrastructure
tags:
- vault
- postgresql
- database-migration
- raft
- idempotent
cover: /content/00-global/assets/cover-column.webp
---
# V1→V6 Deployment Architecture Evolution (5/7) · Streaming Vault Restore & 920k-Row Ledger Migration

> **Author**: Haitao Pan / Platform Architecture & DevSecOps Practice Group  
> **Column**: WeChat Series *Racing From V1 to V6* (Part 5 of 7)  
> **Key Metrics**: 370 users, **921,430 ledger entries**, 42 business tables, zero-disk-leak Vault Raft restore

![Six-Generation Roadmap (Note 05 Focus: Vault Swap & 920k Atomic Ledger Promotion)](assets/v1-v6-roadmap-note-05.svg)

---

![2C4G Atomic Migration Guardrails for 920k Ledger Rows](assets/data-migration-pipeline-92w.svg)

---

### 1. Operation One: Full Streaming Vault Raft State Replacement

Replacing the secrets hub across generations is the riskiest part. Cross-internet Raft joins invite split-brain, so we used a safe **full Raft snapshot replacement over HTTPS memory streams**:

```mermaid
flowchart LR
    v5vault["V5 Vault"] -->|HTTPS Snapshot Export| mem["Operator Memory Stream (0700/0600)"]
    mem -->|Strict SHA-256 verify| verify["Inspect Index: 315185"]
    verify -->|POST HTTPS Stream| v6vault["V6 Vault (172.237.24.232)"]
    v6vault -->|204 Accepted async restore| status["post-unseal setup complete"]
```

1. **Strict evidence**: Exported `v5-source.snap` from source (SHA-256 `df27a644...`, Index 315185) and captured rollback snapshot `v6-before.snap` on target (SHA-256 `a2271c96...`);
2. **In-memory transfer**: Streamed directly via `POST /v1/sys/storage/raft/snapshot`, receiving `HTTP 204 Accepted`;
3. **Async unseal & check**: Logs confirmed `post-unseal setup complete`, cluster unsealed cleanly with zero Pod restarts, all 8 key KV versions and digests matched identically, and all 9 app `SecretStore` JWT exchanges succeeded 100%.

---

### 2. Operation Two: One-Way Atomic Promotion of 42 PostgreSQL Tables (920k Rows)

Skipping risky public DB ports, we used the dedicated `accounts-migration-listener` plus `migratectl`:

#### 1. Contract Lock & Freeze Guardrail
- **Scope**: Strictly locked to the **42 core tables** defined by the `identity-billing-v1` contract;
- **Dirty-write protection**: Suspended all background writers on the target before starting;
- **Pre-flight backup**: Captured encrypted target snapshot (`v6-pre-import-...`) and rehearsed restore in an isolated sandbox.

#### 2. Million-Row Write: Hitting an HTTP Client Timeout Crisis
Running `migratectl transfer-api --apply` pushed **921,430 ledger records**. Under 2C4G I/O and buffer limits, single-transaction batch inserts, FK checks, and B-Tree index builds ran several minutes—causing the HTTP client connection to time out and drop!

**On many teams, disaster starts right here—ops panics, kills the process, or immediately replays, triggering deadlocks or doubled records!**

#### 3. Idempotent Read-Back Self-Healing
We followed our playbook strictly:
- **Quiet read-back**: Restricted queries showed PostgreSQL had kept flushing WAL safely and completed the atomic `COMMIT`;
- **Idempotent replay**: Re-running immediately hit the idempotency lock and returned `state=applied` in seconds!

#### 4. Verified Point-in-Time Inventory
- **370 real users**
- **7 active subscriptions / 13 historical records**
- **921,430 billing ledger rows (~920k)**
- **20 product plans**
- Throughout the entire import, VM memory stayed below 72% with **zero `OOMKilled` events**.

> 💡 **Architect's Note: Why We Aren't Afraid to Write 920k Rows on a 2C4G Box**
> Many developers assume 2C4G only handles toy demos. Yet with **streaming decoupling + writer-frozen single transaction + dedicated `/data` I/O isolation + timeout read-back verification**, a single 4 GB VM calmly ingests **921,430 financial ledger entries** while keeping memory under 75% and zero OOMs.
>
> **Sophisticated architecture isn't measured by server count—it's measured by precision over every megabyte and transaction boundary.**

---

### Navigation & Discussion
- **Previous**: [Note 04: Production Finality—V6's Four Core Pillars](04-v6-production-finality-four-pillars.md)
- **Next**: [Note 06: 72-Hour Defusal Log—9 Troubleshooting Battles & RCA](06-72h-nine-battles-postmortem.md)
- **Series Index**: [Back to README.md](./README.md)
