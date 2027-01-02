---
title: Cloud Infrastructure DevSecOps Baseline and Generational Evolution Index (PROD V2 - V6)
description: "Complete deployment record chain: existing unified procedure → cross-generation baselines, per-round receipts, dedicated incidents, pinned-source cases, and re-verification → V5→V6 retrospective summary. V5 VPS/Compose and V5 k3s PROD are sampled independently; missing fields, old OPEN PRs, and superseding receipts are itemized in the evidence index."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - gitops
---

# Cloud Infrastructure DevSecOps Baseline and Generational Evolution Index (PROD V2 - V6)

Complete deployment record chain: [Existing Unified Procedure](https://github.com/ai-workspace-services/.github/blob/main/docs/control-plane-deployment-and-migration.zh.md) → `Cross-generation baselines, per-round receipts, dedicated incidents, pinned-source cases, and re-verification` (archived in internal audit records) → [V5→V6 Retrospective Summary](18-prod-v5-v6-deployment-and-migration-retrospective.md). V5 VPS / Compose and V5 k3s PROD are sampled independently; missing fields, old OPEN PRs, and superseding relationships are listed item by item in that evidence index.

## 1. Overview and Generational Evolution Specs

This directory archives the core `cloud-infrastructure-devsecops-baseline` series covering cross-cloud DevSecOps fundamentals, multi-cloud orchestration blueprints, OIDC identity contracts, and the full production lifecycle (**PROD V2 → V3 → V4 → V5 → V6**) including runtime baselines, snapshot evidence, upgrade retrospectives, and incident fix receipts.

- **Infrastructure scope**: Akamai Cloud (Linode), AWS, GCP, Cloudflare, and local self-hosted environments.
- **Architectural evolution timeline**:
  - **V2**: Single high-spec containerized control plane (Caddy + Next.js Console + Accounts/Billing + PostgreSQL), establishing immutable artifacts and incremental migration recovery baselines.
  - **V2 → V3**: Full generational cold backup, cross-host restore, and smooth DB cutover drills; fixed SNI, service tokens, and transport routes; established incident archiving.
  - **V3 → V4**: Production traffic cutover for Console/Accounts/Billing, brand domain alignment, dual-path OTel observability design, and P0 regression suite.
  - **V4 → V5**: Clean-room fresh deployment verification, three-round idempotent user reconciliation, frontend route fix, live business traffic append, and post-fix full environment snapshot; later consolidated into V5 k3s all-in-one (single Linode 2C4G).
  - **V5 → V6**: Evolved from V5 k3s to a standalone fresh k3s v1.37.1 cluster (dedicated 100 GB data volume, separate Pod/Service CIDRs), streaming external Vault Raft restore, one-way migration of 42 Accounts tables with transactional consistency, ServiceLB and Caddy gateway fixes, canonical DNS cutover for 7 domains, and single-node custom-tier edge Agent recovery.
- **Security & reconciliation principle**: Every generational upgrade and restore strictly follows "one-way data flow, immutable snapshot evidence, least-privilege access, zero data loss."

---

## 2. Common Architecture Baselines and Cross-Generation Contracts

Contains foundational DevSecOps methodology, multi-cloud orchestration architecture, OIDC identity contracts, and the one-way data promotion state machine applicable across all generations.

| # | Document Title | Relative Path & Link | Type | Scope & Summary |
| :---: | :--- | :--- | :---: | :--- |
| **01** | **Cloud Infrastructure DevSecOps Baseline Methodology** | [`09-cloud-infrastructure-devsecops-baseline-closing-the-loop.md`](09-cloud-infrastructure-devsecops-baseline-closing-the-loop.md) | Methodology | Lifecycle-wide security thread, immutable artifacts, and closed security loops |
| **02** | **Multi-Cloud Hybrid / Selfhost / Serverless Orchestration Plan** | [`10-multi-cloud-orchestrator-architecture.zh.md`](10-multi-cloud-orchestrator-architecture.md) | Architecture Plan | State contracts, environment tiers (UAT/SIT/PROD), and orchestration control plane |
| **03** | **Multi-Cloud Identity Bootstrap and State Contract** | [`11-cloud-oidc-bootstrap-contract.zh.md`](11-cloud-oidc-bootstrap-contract.md) | Ops Contract | Vault KV + GitHub Actions OIDC integration, state locking, and keyless delivery |
| **04** | **Database Sync and Release Promotion State Machine** | [`12-uat-database-sync-and-prod-promotion-state-machine.zh.md`](12-uat-database-sync-and-prod-promotion-state-machine.md) | State Machine | Six-step UAT-to-PROD promotion flow, one-way data movement, and gating |

---

## 3. PROD V2 Baseline and Hands-On Retrospectives

Focuses on cold backup DR, recovery templates, and the "zero data loss" battle across 7 cascading failures in a single-host containerized Selfhost architecture.

| # | Document Title | Relative Path & Link | Type | Scope & Summary |
| :---: | :--- | :--- | :---: | :--- |
| **01** | **PROD V2 Zero-Data-Loss Upgrade Recovery Case** | [`13-prod-v2-upgrade-recovery-zero-data-loss-case.zh.md`](13-prod-v2-upgrade-recovery-zero-data-loss-case.md) | Deep Case Study | Autonomous Code Agent recovery across 7 faults including digest mismatch and schema drift |
| **02** | **PROD V2 Multi-Point Failure Self-Healing Story** | [`14-wechat-mp-prod-v2-code-agent-zero-loss-case.zh.md`](14-wechat-mp-prod-v2-code-agent-zero-loss-case.md) | Public/Media Edition | WeChat article edition focusing on engineering guardrails and automated DR |
| **03** | **web-saas PROD V2 Cold Backup, DR & Cross-Host Recovery Whitepaper** | `records/prod-v2-v3-20261019/web-saas-prod-v2-cold-backup-disaster-recovery-whitepaper.zh.md` (archived in internal audit records) | Whitepaper | Cold-backup policy, persistent disk specs, and cross-host drill standards |
| **04** | **web-saas Generational Snapshot and Recovery Evidence Template** | `records/prod-v2-v3-20261019/web-saas-generation-snapshot-recovery-template.zh.md` (archived in internal audit records) | Template | Standard evidence capture and data integrity comparison template across generations |

---

## 4. PROD V2 → V3 Migration, Snapshots, and Fix Receipts

Records the 2026-10-19 V2-to-V3 jump, full snapshot scripts, SNI and route fixes, and the Vector ingestion outage P0 postmortem.

| # | Document Title | Relative Path & Link | Type | Scope & Summary |
| :---: | :--- | :--- | :---: | :--- |
| **01** | **PROD V2 → V3: Snapshots, Cross-Host Recovery & Upgrade Index** | [`15-prod-v2-v3-snapshots-and-upgrade-retrospective.zh.md`](15-prod-v2-v3-snapshots-and-upgrade-retrospective.md) | Master Index | V2→V3 navigation linking P0 incidents and historical snapshot evidence |
| **02** | **V2/V3 Snapshot and Recovery Archive Guide** | `records/prod-v2-v3-20261019/README.md` (archived in internal audit records) | Archive Note | V2/V3 archive manifest and environment status summary |
| **03** | **PROD V2 → V3 Full Snapshot, Restore & Upgrade Retrospective** | `records/prod-v2-v3-20261019/20261019-prod-v2-v3-snapshot-and-upgrade-retrospective.zh.md` (archived in internal audit records) | Retrospective | Cross-host move, DB switch, maintenance window, and full verification |
| **04** | **V2 → V3 Snapshot Refresh, DB Cutover & Smooth Upgrade Acceptance** | `records/prod-v2-v3-20261019/v2-to-v3-snapshot-refresh-20261019.zh.md` (archived in internal audit records) | Receipt | Data mount, DB sync, and business cutover acceptance evidence |
| **05** | **New-Generation Host Snapshot Restore Drill** | `records/prod-v2-v3-20261019/new-generation-recovery-runbook.zh.md` (archived in internal audit records) | Runbook | Target host init, snapshot extraction, and sandbox rebuild instructions |
| **06** | **V3 Canonical Service Token Fix & Deployment Acceptance** | `records/prod-v2-v3-20261019/20261019-prod-v3-canonical-service-token.zh.md` (archived in internal audit records) | Fix Receipt | Convergence of shared inter-service token source and deployment checks |
| **07** | **V3 Public SNI Certificate Recovery & Release Acceptance** | `records/prod-v2-v3-20261019/20261019-prod-v3-public-sni-repair.zh.md` (archived in internal audit records) | Fix Receipt | Edge TLS/SNI cert gap repair and probe validation |
| **08** | **V3 VLESS Transport Path P0 Fix Release Acceptance** | `records/prod-v2-v3-20261019/20261019-prod-v3-vless-path-p0-release.zh.md` (archived in internal audit records) | P0 Fix | Transport gateway path forwarding fix and release verification |
| **09** | **V2 → V3 Related P0: Vector Traffic Ingestion Blocked** | `records/prod-v2-v3-20261019/20261020-billing-vector-ingest-p0.zh.md` (archived in internal audit records) | P0 Postmortem | Analysis of healthy probes alongside blocked ingestion POSTs |
| **10** | **V3 Full Snapshot Maintenance Source Archive & Scripts** | `examples/prod-v3-full-snapshot-20261019/README.md` (archived in internal audit records) | Tooling Archive | Includes 5 snapshot tools such as `capture.py`, `capture_remote.py`, `capture_vault.py` |

---

## 5. PROD V3 → V4 Runtime Baseline, DNS Changes, and OTel Plan

Records the 2026-10-21 V3-to-V4 candidate acceptance, brand domain handoff receipts, end-to-end OTel design, and closure checklist.

| # | Document Title | Relative Path & Link | Type | Scope & Summary |
| :---: | :--- | :--- | :---: | :--- |
| **01** | **PROD V3 → V4: Runtime Baseline, Snapshots & Upgrade Retrospective** | [`16-prod-v3-v4-baseline-and-upgrade-retrospective.zh.md`](16-prod-v3-v4-baseline-and-upgrade-retrospective.md) | Master Index | V3→V4 navigation, live service inventory, and open items |
| **02** | **PROD V4 Runtime Baseline and Snapshot Inventory** | `records/prod-v3-v4-20261020/prod-v4-runtime-and-snapshot-baseline-20261021.zh.md` (archived in internal audit records) | Authoritative Baseline | V4 component versions, digests, DB status, and snapshot inventory |
| **03** | **V3 → V4 Upgrade Retrospective: From Candidate Restore to Live** | `records/prod-v3-v4-20261020/v3-v4-upgrade-retrospective-20261021.zh.md` (archived in internal audit records) | Retrospective | Candidate spin-up, data alignment, and live traffic cutover |
| **04** | **Brand Domains Aligned to V4: DNS Change Receipt** | `records/prod-v3-v4-20261020/brand-dns-handoff-20261021.zh.md` (archived in internal audit records) | Change Receipt | Evidence and resolver checks for aligning both brand domains to V4 |
| **05** | **V3 → V4 Mainline Candidate and Actual Acceptance Checkpoints** | `records/prod-v3-v4-20261020/main-candidate-acceptance-20261021.zh.md` (archived in internal audit records) | Acceptance List | End-to-end service availability and item-by-item test checkpoints |
| **06** | **V3 → V4 Regression Checkpoints and Closure Checklist** | `records/prod-v3-v4-20261020/regression-and-closure-checklist-20261021.zh.md` (archived in internal audit records) | Closure List | Permissions, outbound webhooks, usage display, and follow-up items |
| **07** | **Network Latency & Traffic Stats: Dual-Path OTel Plan & Acceptance** | `records/prod-v3-v4-20261020/network-and-traffic-otel-plan-20261021.zh.md` (archived in internal audit records) | Spec | Client and edge dual-path OpenTelemetry tracing and acceptance spec |
| **08** | **PROD V3 → V4 P0 Incident Record and Regression Cases** | `records/prod-v2-v3-20261019/20261021-prod-v3-v4-p0-regression-record.zh.md` (archived in internal audit records) | Regression Suite | Cross-generation boundary P0 faults and automated regression cases |

---

## 6. PROD V4 → V5 Clean-Room Deploy, Route Repair, and Environment Snapshots

Records the 2026-10-23 to 2026-10-24 V5 clean-room validation, Console blank-screen route fix, live traffic append, and post-repair baseline.

| # | Document Title | Relative Path & Link | Type | Scope & Summary |
| :---: | :--- | :--- | :---: | :--- |
| **01** | **PROD V4 → V5: Baseline and Upgrade Retrospective Index** | [`17-prod-v4-v5-baseline-and-upgrade-retrospective.zh.md`](17-prod-v4-v5-baseline-and-upgrade-retrospective.md) | Master Index | V4→V5 navigation connecting unified procedure, receipts, and regressions |
| **02** | **PROD V5 Runtime Baseline and Snapshot Inventory** | `records/prod-v5-20261023/prod-v5-runtime-and-snapshot-baseline-20261023.zh.md` (archived in internal audit records) | Authoritative Baseline | Summary of V5 services, pinned sources, local DB, and snapshot status |
| **03** | **PROD V4 → V5 Deployment Process Retrospective** | `records/prod-v5-20261023/prod-v5-deployment-postmortem-20261023.zh.md` (archived in internal audit records) | Postmortem | Interruption/recovery review highlighting clean-room and boundary gaps |
| **04** | **PROD V5: Clean-Room Deploy, User Sync & 3-Round Idempotency Receipt** | `records/prod-v5-20261023/prod-v5-cleanroom-deployment-migration-validation-20261024.zh.md` (archived in internal audit records) | Verification Receipt | Fresh clean-room boot, incremental user sync, and idempotency test |
| **05** | **V5 Public Console Blank Screen: Missed Route & Fix Receipt** | `records/prod-v5-20261023/20261024-prod-v5-public-console-route-repair.zh.md` (archived in internal audit records) | Fix Receipt | Emergency debug and fix receipt for missing Caddy host matcher |
| **06** | **V5 Live Business Append & Real-Time Traffic Regression Receipt** | `records/prod-v5-20261023/20261024-prod-v5-business-append-and-traffic-regression.zh.md` (archived in internal audit records) | Verification Receipt | Live data append, real traffic probes, and integrity reconciliation |
| **07** | **PROD V5 Post-Repair Environment Snapshot & Restore Verification** | `records/prod-v5-20261023/20261024-prod-v5-post-repair-environment-snapshot.zh.md` (archived in internal audit records) | Snapshot Check | Final clean snapshot after route repair and cross-env restore check |

---

## 7. Kubernetes UAT (`web-saas-k3s-v5`) Runtime Baseline and Snapshot Inventory

Records the 2026-10-24 fresh Kubernetes UAT closeout built on k3s + Flux v2 + ESO on Akamai Cloud VPS (Tokyo 3, Debian 13), including 7 live acceptance checks and full baseline snapshots.

| # | Document Title | Relative Path & Link | Type | Scope & Summary |
| :---: | :--- | :--- | :---: | :--- |
| **01** | **Kubernetes UAT (`web-saas-k3s-v5`) Runtime Baseline & Snapshot Inventory** | `records/uat-k3s-v5-20261024/web-saas-k3s-v5-runtime-and-snapshot-baseline-20261024.zh.md` (archived in internal audit records) | Authoritative Baseline | Full-stack workloads on Akamai VPS, pinned digests, public HTTPS checks, and snapshots |
| **02** | **Kubernetes UAT GitOps `web-saas-k3s-v5` Acceptance Receipt** | [`/docs/open-platform/ops-toolkit/02-delivery-and-orchestration/prod-selfhost-mainline-status/`](/docs/open-platform/ops-toolkit/02-delivery-and-orchestration/prod-selfhost-mainline-status/) | Receipt | Cross-repo PR tracking, pipeline Run `40086294084` evidence, and 7-stage acceptance |

---

> [!NOTE]
> **Reading guide**:
> - For **general standards and multi-cloud identity**: see Section 2 (articles 09–12);
> - For **a specific generation's baseline and snapshots**: start with its master index (`15-...`, `16-...`, `17-...`) and authoritative `runtime-and-snapshot-baseline` table.

### Kubernetes UAT Follow-Up Plan Archives

- `Business data migration, isolated Vault restore, and observability integration plan (2026-10-24)` (archived in internal audit records): redacted archive keeping open items and stage statuses; unexecuted items never count as accepted.

- `Kubernetes UAT enhanced security and strict admission plan (2026-10-24)` (archived in internal audit records): appends plan IDs, desired state, and evidence gaps; does not signify completed migration.

## Addendum: 2026-10-25 V5 VPS → k3s Containerized Hosting

This section retains the sampling context above without rewriting earlier VPS/UAT successes as full PROD k3s passes.

- `V5 VPS → V5 k3s Runtime Snapshot, Service Config Paths, and Acceptance TODO` (archived in internal audit records)
- `Reusable Markdown Acceptance Checklist` (archived in internal audit records)
- `GitHub ↔ New Vault: 30 Roles / 11 Policies Matrix and Reuse TODO` (archived in internal audit records) (Impl: [Toolkit #1443](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1443), [#1444](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1444); [Playbooks #765](https://github.com/ai-workspace-infra/playbooks/pull/765); Archive: [Knowledge #225](https://github.com/ai-workspace-services/knowledge/pull/225))

This snapshot and checklist bundle is archived in [Knowledge #224](https://github.com/ai-workspace-services/knowledge/pull/224), with org process entry at [.github #48](https://github.com/ai-workspace-services/.github/pull/48).

This round consolidates the core control plane—Web-SaaS, Vault Server, and Grafana/observability—onto one Linode 2C4G VPS running V5 k3s all-in-one to lower costs; see the new receipt for pinned artifacts, DNS, data scope, approved exceptions, and open items. Consolidation does not imply old resources have been retired or savings realized.

GitHub and new Vault `30 Roles / 11 Policies Matrix and Reuse TODO` (archived in internal audit records): lists workflow/ref, permission type, readback, idempotency, and real CI evidence by repository and environment.

- `Dev k3s V5: SIT / UAT Environment Snapshot and Release Gaps (2026-10-27)` (archived in internal audit records)

- `Dev V5 Role Adjustment: Ephemeral SIT, Persistent Serverless UAT, 2C4G` (archived in internal audit records)

---

## 8. PROD V5 → V6 Migration, k3s Fixes, and Generational Retrospective (2026-11-03)

Records the 2026-11-01 to 2026-11-03 migration from V5 k3s all-in-one (`104.105.141.213`) to the fresh standalone PROD-K3S-V6 (`172.237.24.232`, Debian 13, dedicated 100 GB `/data` disk), including architecture evolution, troubleshooting, acceptance matrix, and standardized runbook.

| # | Document Title | Relative Path & Link | Type | Scope & Summary |
| :---: | :--- | :--- | :---: | :--- |
| **01** | **PROD V5 → V6: Architecture Evolution, Control Plane Migration & Postmortem** | [`18-prod-v5-v6-deployment-and-migration-retrospective.zh.md`](18-prod-v5-v6-deployment-and-migration-retrospective.md) | Master Index / Retrospective | Full narrative, architecture diff, 3 Mermaid diagrams, and core lessons |
| **02** | **PROD V5 → V6 Migration, k3s Fixes & Evolution Archive Overview** | `records/prod-v5-v6-20261103/README.md` (archived in internal audit records) | Archive Note | 2026-11-03 archive rules, security redlines (read-only identity, zero state change), and nav |
| **03** | **PROD V5 → V6 Baseline Params, Network Topology & Timeline** | `records/prod-v5-v6-20261103/baseline-and-timeline.zh.md` (archived in internal audit records) | Authoritative Baseline / Timeline | Hardware/storage/CIDR diff, WireGuard tunnel role, dual-timezone execution timeline |
| **04** | **PROD V5 → V6 Evidence Index, Cross-Repo PRs & Immutable Artifacts** | `records/prod-v5-v6-20261103/evidence-and-pr-index.zh.md` (archived in internal audit records) | Evidence Index | Cross-repo PRs (GitOps/Playbooks/Accounts), pinned digests, snapshot archives, checksums |
| **05** | **PROD V5 → V6 Root-Cause Analysis & Corrective Actions** | `records/prod-v5-v6-20261103/root-cause-and-corrective-actions.zh.md` (archived in internal audit records) | Deep Postmortem | 8-step RCA across 9 faults incl. GHCR 403, Datakit OOM, ServiceLB, Nginx perms, Caddy reload |
| **06** | **PROD V5 → V6 Acceptance Status & Open Items Matrix** | `records/prod-v5-v6-20261103/acceptance-and-todo-matrix.zh.md` (archived in internal audit records) | Acceptance Matrix | 23 fine-grained items classified (`PASS`/`PARTIAL`/`BLOCKED`/`NOT_RUN`) with live/user checks |
| **07** | **Control Plane Generational Migration & k3s Deployment Runbook** | `records/prod-v5-v6-20261103/migration-runbook.zh.md` (archived in internal audit records) | Standardized Runbook | Reusable 7-phase operational runbook for future migrations and DR drills |

## Declarative Delivery and Verification Loop

```mermaid
flowchart LR
  Git["Git Declarative Source of Truth"] --> OIDC["Keyless OIDC Pipeline"]
  OIDC --> Infra["IaC / Ansible Infra Orchestration"]
  Infra --> Deploy["GitOps Canary Rollout & Health Gates"]
  Deploy --> Audit["Snapshot Retention & Verifiable Rollback"]
```
