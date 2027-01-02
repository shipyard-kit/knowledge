---
title: Open Platform Open-Source Solutions Collection v1.0 — Cloud-Neutral Platform Engineering Overview
description: 'Version: v1.0 | Date: 2026-12-14 (Asia/Shanghai) | Nature: first formal collection baseline on the knowledge side (entries existing in products/solution/ before observability/FinOps solutions were added) | Status: archived baseline; see v1.1 for subsequent additions'
entity: open-platform
doc_type: solution
lang: en
status: published
tags:
  - open-platform
  - cloud-neutral
---

# Open Platform Solutions Collection v1.0

> Version: v1.0  
> Date: 2026-12-14 (Asia/Shanghai)  
> Nature: **first formal collection baseline on the knowledge side** (cataloging entries that existed in `products/solution/` prior to adding observability/FinOps solutions)  
> Status: archived baseline; see [v1.1](solutions-collection-v1-1.md) for subsequent additions  
> Note: Navigation data for the website docs center "Solutions Collection" page lives in portal `src/data/content/open-platform.json` (4 navigation groups). **This file neither replaces nor modifies the portal page**; responsibilities are separate — portal handles site navigation, while this knowledge collection tracks the solution inventory and status.

## 1. Versioning Basis

| Item | Content |
| --- | --- |
| Version number | v1.0 = first formalized collection in knowledge `products/solution/` |
| Cutoff scope | Prior to creation of the observability / FinOps solutions directory |
| Retaining old versions | This file is the baseline; do not delete — record updates in newer versioned files |

## 2. Included Inventory (v1.0)

### 2.1 Multi-Cloud IaC / Identity (`open-platform/IAC/`)

| Name | Purpose | Status | Document |
| --- | --- | --- | --- |
| GCP Cloud IAC: Bootstrap OIDC & Credential Tiering | Describes GCP Bootstrap/Runtime credential tiering, one-off Admin SA key lifecycle, and Landing Zone onboarding | **Partially implemented (code/PRs merged)**; E2E requires live user credentials locally | [gcp-oidc-bootstrap-solution.md](gcp-oidc-bootstrap-solution.md) |
| GCP OIDC Bootstrap Handoff | Progress, repo PRs, and next steps for subsequent agents | Handoff doc (updated as work proceeds) | [gcp-oidc-bootstrap-handoff.md](../../../../internal/ops/handoff/gcp-oidc-bootstrap-handoff.md) |
| GCP Account Transition Migration Implementation (2026-09) | Stateless UAT/PROD Cloud Run redeployment and domain upstream alignment record | **Implemented record** (historical execution log) | [gcp-account-transition-implementation-2026-09.md](gcp-account-transition-implementation.md) |
| XConnect + Vault Migration Runbook | Migration, deployment, scaling, and rollback | Runbook (executed per environment) | [zh-CN](../../xconnect/vault-migration-runbook.md) · [en](../../../../EN/docs/xconnect/vault-migration-runbook.md) |

### 2.2 Four Groups in Site Navigation (portal, outside this repo's solution body)

portal `open-platform.json` organizes public entry points into four display groups. v1.0 only registers the group names without promoting blog/whitepaper links into `products/solution` solution documents:

| Group | Purpose | Status |
| --- | --- | --- |
| Multi-Cloud Architecture | Multi-cloud boundaries, orchestration, and whitepaper entry points | Navigation / reference (mixes plans and overviews; check each doc's status) |
| Deployment & Delivery | OIDC Bootstrap, GitOps, and four-repo entry points | Navigation / implementation repo links |
| Data Migration & DR | Snapshots, hybrid deployment, and guides | Navigation / plans and guides |
| Security & Engineering Standards | Secretless CI, content contracts, and coverage matrices | Navigation / standards |

## 3. Status Semantics

| Label | Meaning |
| --- | --- |
| Implemented | Has merged declarations or execution records explicitly scoping completed work |
| Partially implemented | Code/declarations merged, with runtime or manual gates still open |
| Planned | Solution or whitepaper outlines the path without claiming completion |
| Unverified | Missing runtime receipts or uncovered by read-only snapshots |
| Handoff / Runbook | Process document; not itself proof of "live in production" |

## 4. Next Version

For newly added observability data and FinOps/OpenCost implementable solutions, see **[Solutions Collection v1.1](solutions-collection-v1-1.md)**.
