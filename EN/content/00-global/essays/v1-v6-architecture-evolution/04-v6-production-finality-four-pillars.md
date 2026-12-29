---
title: "V1→V6 Deployment Architecture Evolution (4/7) · V6's Four Pillars & Lightweight Separation of Powers"
description: V6 physical rebuild, lightweight three-role separation of powers, dedicated 100GB block volume at /data, FluxCD GitOps, and external SaaS observability.
entity: open-platform
doc_type: blog
lang: en
slug: v1-v6-04-v6-production-finality-four-pillars
status: published
date: 2026-11-03
category: cloud-infrastructure
tags:
- k3s
- gitops
- flux
- datakit
- security
- debian13
cover: /content/00-global/assets/cover-column.webp
---
# V1→V6 Deployment Architecture Evolution (4/7) · V6's Four Pillars & Lightweight Separation of Powers

> **Author**: Haitao Pan / Platform Architecture & DevSecOps Practice Group  
> **Column**: WeChat Series *Racing From V1 to V6* (Part 4 of 7)  
> **Key Metrics**: Debian 13 Linux 6.12, dedicated 100GB volume mounted at `/data`, lightweight separation of powers, zero-drift GitOps

![V6 Architecture Four Core Pillars](assets/v6-four-pillars-architecture.svg)

---

![Six-Generation Roadmap (Note 04 Focus: PROD V6 Four Pillars)](assets/v1-v6-roadmap-note-04.svg)

---

### 1. The Physical Rebuild of PROD-K3S-V6

On November 1, 2026, we stood up V6 on a brand-new standalone instance:
- **Compute & OS**: Linode `g6-standard-2` (2C4G) running **Debian 13 (Linux 6.12 kernel)** and **K3s v1.37.1+k3s1**;
- **Physical storage isolation**: Attached a dedicated **100GB block volume (`/data`)**, binding `local-path` storage to `/data/k3s-storage`—completely isolated from the OS root disk;
- **Network decoupling**: Assigned clean cluster Pod CIDR `10.52.0.0/16` (`/24` per node) and Service CIDR `10.53.0.0/16`, joined to V5 via a temporary WireGuard P2P tunnel (`v5v6`, `10.254.250.0/30`) for smooth cross-generation migration.

---

### 2. The Four Industrial-Grade Pillars Supporting V6

#### 1. Lightweight "Separation of Powers" (Host · Cluster · Database)
Ending the reckless "one root / cluster-admin rules all" era:
- **Host OS layer**: Provisioned `admin` (kernel/OS maintenance), `operator` (routine ops), and `auditor` (read-only audit, `uid=1001`). Live troubleshooting always uses `auditor` without blanket sudo;
- **K3s cluster layer**: Admin kubeconfig stays sealed; inspection uses a restricted `auditor` credential. RBAC allows only `get`/`list`—**strictly blocking `exec`, `proxy`, Pod creation, and Token issuance**;
- **Database layer**: Enforced `system-db-three-role-security`, restricting inspections to a dedicated `db_readonly` role and approved views—never touching write credentials directly.

#### 2. FluxCD GitOps Declarative Reconciliation
- **Zero environment drift**: Every `HelmRelease` and Kustomize manifest lives inside Git;
- **One-way closed loop**: Flux continuously polls Git and reconciles the cluster. **Manually patching anything live gets ruthlessly overwritten within minutes**—forcing every incident fix (like `#743` through `#773`) through PR review, merge, and automated pull!

#### 3. Crisp Six-Namespace Isolation
```
┌────────────────────────────────────────────────────────────────────────┐
│                    PROD-K3S-V6 Multi-Namespace Matrix                  │
├────────────────────────────────────────────────────────────────────────┤
│ • ingress-prod        : Caddy edge proxy, automated TLS certs          │
│ • web-saas-prod       : Console UI, Accounts auth, Billing, Content    │
│ • vault-prod          : Single-node Vault Server Raft secrets hub      │
│ • postgresql-prod     : PostgreSQL DB on dedicated 100GB /data volume  │
│ • observability-prod  : Datakit collector & lightweight metrics pipe   │
│ • accounts-migration  : Dedicated migration listener (idle when done)  │
└────────────────────────────────────────────────────────────────────────┘
```
Paired with Kubernetes `NetworkPolicy`, cross-namespace traffic passes only explicit rules—eliminating lateral-movement blast radius if a single container is compromised.

#### 4. Maximum Leverage: External SaaS Observability
**Our proudest pragmatic cost-saving move:**
- Refuse to cram a 3 GB self-hosted monitoring stack onto a 2C4G host;
- Run only the lightweight **Datakit DaemonSet** locally (limits 128/512Mi, resting steadily around ~180Mi);
- Datakit fetches credentials from Vault and streams metrics, logs, and cross-border latency straight to **external SaaS observability**—trading 180Mi RAM for enterprise second-level topology dashboards and multi-month retention while leaving compute 100% for core workloads!

---

### 3. Core Topology & Identity Flows

#### 1. Delivery Management & Workload Identity Chain
```mermaid
flowchart TD
    gitops["GitOps Repo"] -->|Git poll| flux["Flux CD Controller"]
    flux -->|Reconcile| k3s["K3s Pod Workloads"]
    sa["ServiceAccount TokenRequest"] --> eso["External Secrets Operator"]
    eso -->|JWT login| vault["Vault Server (Raft)"]
    vault -->|Return KV fields| eso
    eso -->|Render Secret| sec["Kubernetes Secret"]
    sec -->|Inject| saas["Console / Accounts / Billing"]
```

#### 2. Public Ingress Traffic Flow
```mermaid
flowchart LR
    client["Clients / Agents"] -->|HTTPS 443| cf["Cloudflare (DNS-only)"]
    cf --> svclb["K3s ServiceLB (Host 443)"]
    svclb --> caddy["Caddy Pod (TLS Term / 8443)"]
    caddy --> saasSvc["web-saas-prod Services"]
    caddy --> vaultSvc["vault Service"]
    caddy --> obsSvc["observability Service"]
```

---

### Navigation & Discussion
- **Previous**: [Note 03: Extreme Cost Reduction & V5 All-In](03-extreme-cost-reduction-v5.md)
- **Next**: [Note 05: Zero Secret Leaks & the 920k-Row Data Migration](05-vault-restore-and-92w-data-migration.md)
- **Series Index**: [Back to README.md](./README.md)
