---
title: "V1→V6 Deployment Architecture Evolution Overview: Six Generations of AI-Era Infrastructure"
description: A retrospective covering six architectural iterations—from monolithic Docker to dual-host failover, from the full HashiCorp stack to ultra-light 2C4G K3s, and finally to separation of powers and GitOps production finality.
entity: open-platform
doc_type: blog
lang: en
slug: v1-v6-architecture-evolution
status: published
date: 2026-11-03
category: cloud-infrastructure
tags:
- devops
- cloud-native
- k3s
- gitops
- vault
- postgresql
- datakit
- architecture
cover: /content/00-global/assets/cover-column.webp
---

# V1→V6 Deployment Architecture Evolution Overview: Six Generations of AI-Era Infrastructure

> **Author**: Haitao Pan / Platform Architecture & DevSecOps Practice Group  
> **Column**: WeChat Series *Racing From V1 to V6* (7 Parts Total)  
> **Key Metrics**: 370 active users, 921,430 ledger entries, 42 core business tables, cloud-native production under extreme Linode 2C4G ($24/mo) constraints

---

![Cloud-Native 2C4G Minimalist Architecture Cover](assets/cloud_native_2c4g_cover.jpg)

## Series Introduction

This is a long-form engineering evolution and architecture retrospective written for hands-on practitioners.

Amid today's AI and cloud-native wave, microservices, service meshes, and heavyweight observability suites pile up everywhere. Yet for most small teams, indie developers, and budget-constrained startups, **spending dozens of vCPUs and hundreds of gigabytes of RAM is simply unsustainable**.

**We follow a pragmatic, experience-driven philosophy**:
> **"We study the newest cutting-edge frameworks deeply, yet never blindly chase trends. Everything starts from practicality: do the most with the fewest resources, and firmly say no to over-engineering and bloated architectures."**

This series documents how—on a monthly budget of just **$24 (Linode 2C4G)**—we ran **370 active users**, **921,430 real ledger transactions**, and **42 business tables** across six generational iterations: **V1 → V2 → V3 → V4 → V5 → V6**.

---

## Chapter Index & Full Navigation

| Part | Title | Core Theme & Turning Point | Accompanying Diagrams & Cards |
| :---: | :--- | :--- | :--- |
| **01** | [Selection Philosophy & V1–V2 Origins](01-selection-philosophy-and-v1-v2.md) | Pragmatic philosophy, 2C4G constraints, V1 Docker monolith & V2 process supervision | `cloud_native_2c4g_cover.jpg`<br>`pragmatic-engineering-philosophy-card.svg`<br>`v1-v6-evolution-roadmap.svg`<br>`v1-v6-roadmap-note-01.svg` |
| **02** | [Cross-Host DR & V3–V4 Exploration](02-cross-host-dr-and-v3-v4.md) | Growing load, V3 Keepalived VIP pitfalls, V4 full-stack HashiCorp resource backlash | `v1-v6-roadmap-note-02.svg` |
| **03** | [Extreme Cost Reduction & V5 All-In](03-extreme-cost-reduction-v5.md) | Budget-driven single-node K3s compression, root-disk exhaustion incident & WireGuard tunnel | `v1-v6-roadmap-note-03.svg` |
| **04** | [Production Finality: V6's Four Core Pillars](04-v6-production-finality-four-pillars.md) | Lightweight separation of powers, 100GB `/data` block volume, FluxCD GitOps, external Datakit SaaS observability | `v6-four-pillars-architecture.svg`<br>`v1-v6-roadmap-note-04.svg` |
| **05** | [Zero Secret Leaks & the 920k-Row Data Migration](05-vault-restore-and-92w-data-migration.md) | Vault Raft snapshot restore, one-way migration of 370 users / 921,430 ledger rows, timeout-safe transactions | `data-migration-pipeline-92w.svg`<br>`v1-v6-roadmap-note-05.svg` |
| **06** | [72-Hour Defusal Log & 9 Troubleshooting Battles](06-72h-nine-battles-postmortem.md) | DevSecOps 8-step postmortem: GHCR 403, Datakit OOM, non-root 500, US 400 (restraint over bloat), and more | `nine-battles-postmortem-card.svg` |
| **07** | [Objective Acceptance Matrix, 7 Golden Rules & Runbook](07-acceptance-matrix-and-runbook.md) | Four evidence boundaries (`PASS`/`PARTIAL`/`BLOCKED`), user confirmation ("US appeared"), 7 SRE golden rules, 7-phase migration manual | `acceptance-matrix-dashboard.svg`<br>`seven-golden-rules-card.svg` |

---

## Visual Asset Library (`./assets/`)

The series ships with 8 crisp, professional architecture diagrams and summary cards:
1. `cloud_native_2c4g_cover.jpg`: Clean surreal tech-style cover artwork
2. `pragmatic-engineering-philosophy-card.svg`: Pragmatic engineering core mindset & selection card
3. `v1-v6-evolution-roadmap.svg`<br>`v1-v6-roadmap-note-01.svg`: Full V1–V6 six-generation evolution roadmap
4. `v6-four-pillars-architecture.svg`: V6 production finality four-pillar topology
5. `data-migration-pipeline-92w.svg`: One-way safe migration pipeline for 920k rows and 42 tables
6. `nine-battles-postmortem-card.svg`: Overview card of the 72-hour, 9-battle troubleshooting log
7. `acceptance-matrix-dashboard.svg`: DevSecOps objective evidence acceptance dashboard
8. `seven-golden-rules-card.svg`: Summary card of the seven SRE survival rules for pragmatic architects

---

## Knowledge-Base References & Related Specs

- **Underlying Technical Evidence**: [DevSecOps Baseline 18](../../../02-iac-devops/cloud-infrastructure-devsecops-baseline/18-prod-v5-v6-deployment-and-migration-retrospective.md)
- **Detailed Archive**: `prod-v5-v6-20261103 archive` (preserved in internal audit records)
