---
title: "V1→V6 Deployment Architecture Evolution (3/7) · Extreme Cost Reduction on Single-Node 2C4G K3s"
description: Budget-driven single-node K3s consolidation, three-round clean-room reconciliation, root-disk sharing hazards, and V5's physical ceiling.
entity: open-platform
doc_type: blog
lang: en
slug: v1-v6-03-extreme-cost-reduction-v5
status: published
date: 2026-11-03
category: cloud-infrastructure
tags:
- k3s
- cost-reduction
- gitops
- flux
- vault
cover: /content/00-global/assets/cover-column.webp
---
# V1→V6 Deployment Architecture Evolution (3/7) · Extreme Cost Reduction on Single-Node 2C4G K3s

> **Author**: Haitao Pan / Platform Architecture & DevSecOps Practice Group  
> **Column**: WeChat Series *Racing From V1 to V6* (Part 3 of 7)  
> **Key Metrics**: 60% cost reduction on Linode 2C4G ($24/mo), single-node K3s all-in-one, three-round clean-room reconciliation

---

![Six-Generation Roadmap (Note 03 Focus: V5 Compression)](assets/v1-v6-roadmap-note-03.svg)

---

### 1. The Cost-Cutting Showdown: Single-Node K3s All-in-One

On October 25, 2026, facing cloud-budget pressure, the team kicked off **PROD V5**: **consolidating Web-SaaS, Vault secrets server, and Grafana/observability onto one single Linode 2C4G VPS.**

```mermaid
flowchart TB
  entry["Public Domain Ingress"] --> caddy["Caddy (ServiceLB: 443)"]
  subgraph vps["Linode 2C4G VM (V5 K3s all-in-one)"]
    caddy --> saas["web-saas-prod (Console / Accounts / Billing)"]
    caddy --> vault["vault-prod (Single-Node Vault Raft)"]
    caddy --> obs["observability-prod (Grafana / Datakit)"]
    saas --> pg[("PostgreSQL Local Volume")]
    flux["Flux v2 Reconciliation"] --> saas
    flux --> obs
    eso["ESO (External Secrets Sync)"] --> vault
    eso --> saas
  end
```

Many engineers ask: isn't K8s on a single machine overkill?
**The pragmatic answer: tap K3s's lightweight abstraction to gain enterprise standardization dividends.**
- **Tiny footprint**: K3s uses only a few hundred megabytes of RAM instead of heavyweight vanilla K8s;
- **Clear logical isolation**: Namespaces cleanly separate business apps, secrets, and observability;
- **Declarative control loop**: **Flux v2** brings GitOps reconciliation;
- **No plaintext secrets**: **External Secrets Operator (ESO)** plus a strict 30-role / 11-policy GitHub ↔ Vault auth matrix cut **total infrastructure spend by 60%**.

---

### 2. Three-Round Clean-Room Reconciliation

To guarantee migration tooling never introduced dirty writes, we ran `migratectl` through a strict **three-round idempotent clean-room reconciliation**:
1. **Round 1 (initial load)**: Import into target and compare row counts, column hashes, and sequences;
2. **Rounds 2 & 3 (replays)**: Re-run the exact same migration twice with identical input;
3. **Strict gate**: Confirm both replays execute as pure `no-op` (zero duplicate writes, zero PK conflicts, zero column drift);
4. **Routing fix**: Resolved a blank frontend page caused by a missing Caddy host matcher.

---

### 3. V5's Ceiling: Why We Had to Advance to V6

Although V5 slashed monthly bills by 60%, growing data quickly pushed it into three physical walls:

```
┌────────────────────────────────────────────────────────┐
│        PROD V5 Core Bottlenecks & Security Risks       │
├────────────────────────────────────────────────────────┤
│ 1. Shared-Storage Hazard                               │
│    PostgreSQL volumes, Vault Raft logs, and OS root    │
│    shared one 50GB disk—filling root triggers Kubelet  │
│    catastrophic Pod eviction!                          │
│                                                        │
│ 2. Aging Host OS                                       │
│    Debian 12 lacked modern isolation & newer eBPF.     │
│                                                        │
│ 3. Pod CIDR Overlap Risk                               │
│    Default 10.42.0.0/16 collided with hybrid-cloud nets│
└────────────────────────────────────────────────────────┘
```

**Those three hazards directly drove our final generation—PROD-K3S-V6.**

---

### Navigation & Discussion
- **Previous**: [Note 02: Cross-Host DR & V3–V4 Exploration](02-cross-host-dr-and-v3-v4.md)
- **Next**: [Note 04: Production Finality—V6's Four Core Pillars](04-v6-production-finality-four-pillars.md)
- **Series Index**: [Back to README.md](./README.md)
