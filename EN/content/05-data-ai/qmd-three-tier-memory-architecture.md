---
title: "QMD Three-Tier Memory Architecture: Building Autonomous AI Memory Across Sessions and Devices"
description: An architectural deep dive into the L1/L2/L3 three-tier memory model for autonomous AI bots and agent workspaces—combining local QMD vector search, structured PostgreSQL sync, and long-term Git/cloud-drive archiving into auditable, portable persistent memory.
date: 2026-12-24
author: 潘海涛
cover: /content/05-data-ai/assets/cover-qmd-three-tier-memory.webp
entity: xworkmate
doc_type: blog
lang: en
status: published
tags:
  - QMD
  - AI Memory
  - Vector Search
  - Knowledge Base
---
## Why Can't Long-Term AI Memory Be Just a Black-Box Vector Database?

When AI agents assist across weeks, multiple machines, and multiple projects, teams usually hit one of two extremes: either zero memory (re-explaining context in every fresh session), or dumping every conversation into a cloud black-box vector store where stale conclusions cannot be edited by humans and offline/cross-device sync is unreliable.

Built on our self-maintained **QMD (Quick Markdown Docs)** stack, we designed a transparent, readable, versioned **L1 / L2 / L3 three-tier memory architecture** where every memory unit remains a human-readable, reviewable, rollback-safe plain-text or structured asset.

## L1 / L2 / L3 Three-Tier Memory Sync Architecture

```mermaid
flowchart TB
  subgraph L1["L1 Hot Memory (Local / Sandbox, Millisecond Retrieval)"]
    LocalMD["Structured Markdown Notes & Session Summaries"]
    QMD["QMD Local Full-Text + Hybrid Vector Engine"]
  end

  subgraph L2["L2 Shared Sync Layer (Cross-Device Overlay Network)"]
    Sync["Incremental Sync & Conflict Resolution"]
    PG["PostgreSQL Structured Memory & Task Metadata"]
  end

  subgraph L3["L3 Long-Term Archive (Immutable Source of Truth)"]
    Git["Git Knowledge Repo (ADRs / Specs / Whitepapers)"]
    Drive["Cloud Drive Long-Term Archive (Collections / Deliverables)"]
  end

  LocalMD <--> QMD
  QMD <--> Sync
  Sync <--> PG
  PG --> Git
  Git --> Drive
```

## Responsibilities Across the Three Memory Tiers

| Memory Tier | Storage Form | Retrieval Latency | Core Responsibility & Governance |
| --- | --- | --- | --- |
| **L1 Local Hot Memory** | Markdown + QMD index | Milliseconds | Powers high-frequency recall in the active session, offline-ready with fast semantic matching |
| **L2 Cross-Device Sync** | PostgreSQL + Overlay sync | Seconds | Synchronizes fresh working state across MacBook, Linux workstations, and automated bot nodes |
| **L3 Long-Term Truth** | Git repo + cloud archive | Durable retention | Preserves validated ADRs, retrospectives, and standard SOPs while retiring stale L1 drafts |

## Further Reading (Whitepapers & Architecture Plans)

- [Open-Source Autonomous AI Bot and Self-Hosted Three-Tier Memory Whitepaper](/docs/whitepapers/ai-bot-desktop-qmd-selfhost-whitepaper/)
- [AI Workspace Three Architecture Variants Diagrams and Migration Acceptance Index](/docs/en/xworkmate/ai-workspace-agent-memory-variants/)
- [XWorkmate: From Chat to Deliverable Agent Workspace](/blogs/00-global/products/2026-09-22-xworkmate-product-focus/)
