---
title: 'Open Platform Open-Source Solutions Collection v1.1: DevOps, Multi-Cloud Governance, and IaC/GitOps'
description: 'Version: v1.1. Date: 2026-12-14 (Asia/Shanghai). Changes from v1.0: adds the Observability Data Solution and Multi-Cloud FinOps & OpenCost Solution, and registers related whitepapers/ledgers as supporting materials (supporting materials ≠ solution body). Currently recommended version: this file (v1.1); v1.0 is retained.'
entity: open-platform
doc_type: solution
lang: en
status: published
tags:
  - open-platform
  - multi-cloud
  - gitops
---

# Open Platform Solutions Collection v1.1

> Version: v1.1  
> Date: 2026-12-14 (Asia/Shanghai)  
> Changes from [v1.0](solutions-collection-v1-0.md): adds **Observability Data Solution** and **Multi-Cloud FinOps and OpenCost Solution**, and registers related whitepapers/ledgers as supporting materials (supporting materials ≠ solution body).  
> Currently recommended reading version: this file (v1.1). v1.0 is retained without deletion.  
> Portal `open-platform.json`: **not modified in this round**; the website's four-group navigation remains governed by the portal, while this Knowledge collection is the source manifest for solutions.

## 1. Version Basis

| Item | Content |
| --- | --- |
| Baseline | [v1.0](solutions-collection-v1-0.md) |
| Additions in this version | Two solutions + index under `products/solution/open-platform/observability/` |
| Supporting revisions | Storage-compute separation whitepaper v1.1 revision, FinOps plan v0.2 revision, ledger v1 cross-links added (figures unchanged) |
| Evidence sources | knowledge [#466](https://github.com/ai-workspace-services/knowledge/pull/466)–[#469](https://github.com/ai-workspace-services/knowledge/pull/469); gitops [#1154](https://github.com/ai-workspace-infra/gitops/pull/1154)–[#1164](https://github.com/ai-workspace-infra/gitops/pull/1164) |

## 2. Overview of All Solutions

### 2.1 Observability and FinOps (New in This Version)

| Name | Purpose | Status | Document |
| --- | --- | --- | --- |
| Observability Data Solution | Execution path for three-signal ingestion, Hong Kong JuiceFS archiving, `obs-archive` read-only sync, and on-demand Home-Lab compute | **Partially landed**: ingest/JuiceFS/edge and production collection are marked landed in the whitepaper; incremental import, 23 Grafana panels, and OpenCost runtime are **pending acceptance**; production OpenCost workloads are **stopped** | [可观测数据解决方案.md](observability-data-solution.md) |
| Multi-Cloud FinOps and OpenCost Solution | Ledger + billing + K8s allocation + variance; explicitly states production is stopped and Home-Lab is declared to host `opencost.svc.plus` | **Partially landed (GitOps declarations)**: [#1156](https://github.com/ai-workspace-infra/gitops/pull/1156)–[#1164](https://github.com/ai-workspace-infra/gitops/pull/1164) are merged; CUR/CloudCost output and UI connectivity are **unverified**; ledger v1 is a read-only snapshot | [多云FinOps与OpenCost解决方案.md](multi-cloud-finops-opencost-solution.md) |

Supporting materials (not solution bodies):

| Name | Type | Status | Link |
| --- | --- | --- | --- |
| Observability Data Ingestion, Archiving, and Storage-Compute Separation Whitepaper | Whitepaper | Release; 2026-12-14 revision clarifies OpenCost boundary | [Whitepaper](../../whitepapers/observability-data-ingestion-archiving-whitepaper.md) |
| Multi-Cloud FinOps and OpenCost Deployment Whitepaper Plan | Plan | v0.2 review draft | [Plan](../../../../internal/ops/platform-delivery/observability/多云FinOps与OpenCost部署白皮书规划.md) |
| Multi-Cloud FinOps Unified Resource and Cost Inventory Ledger v1 | Read-only ledger | 2026-12-13 snapshot committed | [Ledger](../../../../internal/ops/platform-delivery/observability/多云FinOps统一资源与成本盘点台账-v1.md) |

### 2.2 Multi-Cloud IaC / Identity (from v1.0)

| Name | Purpose | Status | Document |
| --- | --- | --- | --- |
| GCP Cloud IAC: Bootstrap OIDC and Credential Layering | Bootstrap/Runtime credential layering and Landing Zone | Partially landed (PR merged; E2E pending local execution) | [solution](gcp-oidc-bootstrap-solution.md) |
| GCP OIDC Bootstrap Handoff | Implementation progress and next steps | Handoff doc | [handoff](../../../../internal/ops/handoff/gcp-oidc-bootstrap-handoff.md) |
| GCP Account Transition Migration Implementation (2026-09) | Cloud Run cutover implementation record | Implemented record | [implementation](gcp-account-transition-implementation.md) |
| XConnect + Vault Migration Runbook | Migration / scaling / rollback | Runbook | [zh-CN](../../xconnect/vault-migration-runbook.md) · [en](../../../../EN/docs/xconnect/vault-migration-runbook.md) |

### 2.3 Mapping to the Four Portal Navigation Groups (Portal Unchanged in This Round)

| Portal Group | Primary Location in Knowledge Collection |
| --- | --- |
| Multi-Cloud Architecture | Still primarily whitepapers/blogs linked by the portal; IaC solutions in this repo add execution detail |
| Deployment & Delivery | IaC Bootstrap / Vault migration runbook; four-repo GitOps entrypoints remain in the portal |
| Data Migration & Disaster Recovery | Still driven by portal navigation (no standalone DR solution file added in this version) |
| Security & Engineering Standards | Still driven by portal navigation |
| (Proposed next-round portal addition) Observability & FinOps | Two solutions in §2.1 above; **requires a separate portal update to appear on the website collection page** |

## 3. Status Semantics (Same as v1.0)

- **Landed**: Declaration or implementation is complete with scope explicitly documented.  
- **Partially landed**: Declaration/code is merged, but runtime or billing gates have not yet passed.  
- **Planned**: Path is documented, not yet completed.  
- **Unverified**: Missing receipt or not covered by a snapshot.  

**Prohibited**: Do not describe "GitOps merged", "whitepaper published", or "ledger collected" as "business reconciliation complete" or "production OpenCost live".

## 4. Directory Structure

```text
products/solution/
├── 解决方案合集-v1.0.md          # 基线（保留）
├── 解决方案合集-v1.1.md          # 当前推荐
├── README.md                     # 指向当前版本
└── open-platform/
    ├── IAC/                      # v1.0 已有
    └── observability/            # v1.1 新增
        ├── README.md
        ├── 可观测数据解决方案.md
        └── 多云FinOps与OpenCost解决方案.md
```
