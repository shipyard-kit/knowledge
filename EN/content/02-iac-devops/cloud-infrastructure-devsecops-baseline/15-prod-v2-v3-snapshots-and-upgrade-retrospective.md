---
title: "PROD V2 → V3: Snapshots, Cross-Host Recovery, and Upgrade Retrospective Index"
description: "Recorded: 2026-10-19 (Asia/Shanghai). Index of executed generational upgrade and snapshot evidence for future changes such as V3→V4. Historical records preserve point-in-time counts, releases, and acceptance boundaries rather than asserting live online state."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - gitops
---
# PROD V2 → V3: Snapshots, Cross-Host Recovery, and Upgrade Retrospective Index

Recorded: 2026-10-19 (Asia/Shanghai). This page gathers evidence from executed generational upgrades and snapshots to inform subsequent changes such as V3→V4. Historical records preserve their point-in-time counts, releases, and acceptance boundaries and must not be read automatically as current live status.

Archive navigation: [Unified Procedure](https://github.com/ai-workspace-services/.github/blob/main/docs/control-plane-deployment-and-migration.zh.md) → `Cross-generation baseline, round-by-round receipts, real cases, and re-verification index` (archived in internal audit records). The latter closes historical field gaps and indexes later V5 VPS/k3s entrypoints without rewriting the 10-19 snapshot results on this page.

## Browse by Category

Next generation: [V3→V4 Runtime Baseline and Full Issue Retrospective (2026-10-21)](16-prod-v3-v4-baseline-and-upgrade-retrospective.md). Historical V2/V3 snapshot counts are never retroactively treated as current V4 state.

2026-10-20 update: `V2→V3 Upgrade-Related Billing/Vector P0 Timeline` (archived in internal audit records). Health probes passed while ingestion POSTs were blocked by recovery-phase ingress rules; first real ingestion recovery was confirmed, with per-node and gap-coverage acceptance tracked separately.

2026-10-21 update: `V3→V4 Upgrade P0 Incidents, Regression Cases, and Evidence Index` (archived in internal audit records). Maps each item across business DB permissions, Stripe egress/webhooks, Agent registration, Exporter/Vector/Billing flow chains, duplicate collectors, last-hour usage display, and login/onboarding APIs. Automated checks and uncovered manual acceptance remain clearly separated; unrun or blocked cases do not count as passing.

| Category | Document |
| --- | --- |
| Full round record & issue retrospective | `V2/V3 Snapshots and Upgrade Retrospective` (archived in internal audit records) |
| Historical V2 full snapshot | `Cold Backup, DR, and Cross-Host Recovery Whitepaper` (archived in internal audit records) |
| V2→V3 data restore & SQL upgrade | `Snapshot Refresh, Candidate DB Switch, and Migration Acceptance` (archived in internal audit records) |
| Public SNI & certificates | `Public SNI Fix` (archived in internal audit records) |
| Shared auth credentials | `Vault Authoritative Source and Runtime Verification` (archived in internal audit records) |
| VLESS transport path | `P0 Fix and Immutable Artifact Release` (archived in internal audit records) |
| Future generation evidence template | `Snapshot and Recovery Evidence Template` (archived in internal audit records) |
| Historical maintenance script source | `Source Directory and Execution Boundary` (archived in internal audit records) |
| V3→V4 P0 faults & regression cases | `Incident Timeline, Case IDs, and Acceptance Status` (archived in internal audit records) |

## Latest V3 Snapshot Results

- Snapshot start time: 2026-10-19 23:16:28 (Beijing time).
- Host path: `/data/backups/web-saas/prod-v3/full-snapshot-20261019/20261019T151628Z/`.
- Database: `account`, schema `2026101902 / dirty=false`.
- Business counts: 33 users, 13 subscriptions, 32,847 ledger rows.
- All 75 tables were read and exported from the same snapshot; row fingerprints matched after restoring into an isolated PostgreSQL container.
- DB, globals, configs/TLS, full container inspects, and Vault snapshot were each encrypted separately; the integrity manifest passed verification.
- Vault decryption readback and inspect passed; standalone instance restore has not yet been executed.
- Off-host copies reside on a protected maintenance workstation; a third-location store and independent key custody still need to be added.

Here "full" means the recoverable logical business database and service config bundle; it excludes cloud disk images, legacy inactive databases, registry image layers, and regenerable Docker caches. DB, Vault, and runtime configs were captured separately and do not constitute a globally atomic cross-component snapshot.

## Facts That Must Stay Separate When Reusing

1. Host generation, release version, and database schema are three distinct dimensions—always record full SHAs and digests.
2. Point-in-time user/subscription/billing counts from a snapshot must be interpreted separately from later live data.
3. DB restore success, shared token parity, fresh Agent registration, client connectivity, and payment acceptance each require separate evidence.
4. DNS rollback does not equal database rollback; once a new generation accepts writes, you cannot blindly revert to a lagging old DB.
5. `/split` is a transport path; resource class controls authorization and filtering, and a `v2` suffix in node names does not mean traffic still hits the old Accounts service.

## Ownership

Knowledge maintains documentation, evidence, and non-executable historical samples. Formal host execution belongs in [Playbooks](https://github.com/ai-workspace-infra/playbooks) roles/entrypoints; GitOps owns release declarations; IaC Modules owns cloud resources and DNS; Toolkit owns control entrypoints and gating.

The same-snapshot maintenance code from this round still needs parameterization and hard gating before being promoted; archived source must not be treated as a verified generic Role. Separating backup from fingerprint reads in `web_saas_cold_recovery` is also tracked as a follow-up item in the retrospective.

For prior design see [Database Sync and Release Promotion State Machine](12-uat-database-sync-and-prod-promotion-state-machine.md). For the earlier V2 case see [Zero-Data-Loss Upgrade Case](13-prod-v2-upgrade-recovery-zero-data-loss-case.md). This page organizes knowledge base records only and does not trigger deployments or live data operations.

## Generational Links and Re-Verification Entrypoints

Unified procedure: [Selfhost Control Plane Deployment and Core Data Migration](https://github.com/ai-workspace-services/.github/blob/main/docs/control-plane-deployment-and-migration.zh.md). Historical V2→V3 receipts and dedicated records retain their original timestamps; subsequent generational entrypoints live in [V3→V4 Retrospective](16-prod-v3-v4-baseline-and-upgrade-retrospective.md) and [V4→V5 Baseline and Retrospective](17-prod-v4-v5-baseline-and-upgrade-retrospective.md). Per-case links for shared service tokens, public SNI, VLESS paths, Billing/Vector ingestion, restore permissions, and follow-up regressions are listed in "Browse by Category" above; failed items remain authoritative in their original receipts.

## Declarative Delivery and Verification Loop

```mermaid
flowchart LR
  Git["Git Declarative Source of Truth"] --> OIDC["Keyless OIDC Pipeline"]
  OIDC --> Infra["IaC / Ansible Infra Orchestration"]
  Infra --> Deploy["GitOps Canary Rollout & Health Gates"]
  Deploy --> Audit["Snapshot Retention & Verifiable Rollback"]
```
