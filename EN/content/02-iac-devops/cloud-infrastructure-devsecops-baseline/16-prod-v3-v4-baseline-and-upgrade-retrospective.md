---
title: "PROD V3 → V4: Runtime Baseline, Snapshots, and Upgrade Retrospective"
description: "Updated: 2026-10-21, Asia/Shanghai. Live inspection window approx. 03:16–03:22."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - gitops
---
# PROD V3 → V4: Runtime Baseline, Snapshots, and Upgrade Retrospective

Updated: 2026-10-21, Asia/Shanghai. Live inspection window approx. 03:16–03:22.

All runtime facts and OPEN PR statuses below reflect the original inspection window. 2026-10-25 backlink: `Cross-generation evidence, pinned-source cases, and re-verification` (archived in internal audit records); [Playbooks #712](https://github.com/ai-workspace-infra/playbooks/pull/712) was later merged with SHA `611cc12b443ea669dc1460e6597320acaed7a418`. Merging does not substitute for re-deploying or re-running regressions on the candidate referenced here.

V4 now serves the three public service domains for Console, Accounts, and Billing; the formal Caddy ingress is active, and Agent status reporting has recovered. At 03:27, under explicit supplementary authorization, the two brand domains were also aligned to V4. **This does not mean the full upgrade is accepted**: background write switches remain off, the latest full-snapshot candidate lacks a completion receipt, and portions of business regression lack passing evidence on the current version.

The environment audit only read live state and organized documentation—no new snapshots, data syncs, restarts, charges, or refunds occurred. The subsequently authorized brand DNS change and earlier ingress fix are each recorded separately.

| Reading Goal | Document |
| --- | --- |
| Current host, pinned artifacts, config, permissions, data, and snapshots | `V4 Runtime Baseline and Snapshot Inventory` (archived in internal audit records) |
| Timeline, all identified issues, root causes, fixes, and open items | `V3→V4 Upgrade Retrospective` (archived in internal audit records) |
| Scripts, expectations, and evidence gaps per historical issue | `Regression Checkpoints and Closure Checklist` (archived in internal audit records) |
| Brand apex/www migration from V3 to V4 | `03:27 DNS Change Receipt` (archived in internal audit records) |
| Earlier candidate builds and no-go conclusions at the time | `Mainline Candidate Acceptance History` (archived in internal audit records) |
| Prior upgrade round and incident origins | [V2→V3 Historical Index](15-prod-v2-v3-snapshots-and-upgrade-retrospective.md) |
| V5 deployment interruption while V4 kept serving, evidence bounds, and recovery gates | `V5 Deployment Retrospective` (archived in internal audit records) |
| Reusable recording format | `Generational Snapshot and Recovery Template` (archived in internal audit records) |
| V5 VPS historical sampling, clean-room deploy, and real recovery points | `V5 VPS Runtime Baseline and Snapshot Inventory` (archived in internal audit records) |
| Subsequent V5 k3s PROD hosting and standalone acceptance status | `V5 k3s all-in-one Runtime Baseline` (archived in internal audit records) |

## Key Facts Verified in This Window

- Doco-CD pinned to `refs/tags/v2026.10.21-r4`, resolving to GitOps `cbdd876e088176e10128cc5f9f3153b82c0500e4`, `target=prod-v4`, 60-second poll interval.
- Both Accounts and Billing connect as `account_user`, holding `SELECT/INSERT/UPDATE/DELETE` on all four inspected tables; the background write toggle remains `false`, which is a separate control plane from DB permissions and HTTP ingress.
- PostgreSQL 17.10, `account` schema=`2026102002`, `dirty=false`; 33 users, 13 `subscription_records`, 1 `subscriptions`, 33 quota-state rows. The two subscription tables use distinct semantics and must not be conflated.
- Within a single read-only transaction, both traffic buckets and ledger rows stood at 35,369; a separate query showed latest timestamps around 03:17:53 in both tables, confirming fresh ingestion. Per-node completeness and historical gap backfill are not yet proven.
- All five public SNIs reached V4 over trusted TLS; the initial audit saw the 3 service domains on V4 and 2 brand domains on V3, and by 03:27 the 2 brand domains moved to V4 with verification across authoritative and two public resolvers.
- After the 03:09 ingress fix, Agent status POSTs returned `204` across multiple consecutive cycles. The permanent fix [Playbooks #712](https://github.com/ai-workspace-infra/playbooks/pull/712) remained OPEN in this window and must not be logged as merged as of 03:22.

## Rules for Using Evidence

Every record must bind candidate SHA, digest, SQL checksum, `run_id`, and capture timestamp. Passing an old snapshot restore, passing an earlier integration test, and passing a current probe must be stated separately—never stitched together to imply an end-to-end acceptance run that never happened. Raw backups, DB contents, credentials, and user identifiers never enter Knowledge.

Because V4 is actively accepting writes, pointing public DNS back to the old DB cannot act as a database rollback. Any concrete recovery plan must first assess new writes, data divergence, and single-writer ownership under separate review. Until formal stability acceptance completes, V4 is not registered as the source for the next generation.

## Generational Links and Re-Verification Entrypoints

Unified procedure: [Selfhost Control Plane Deployment and Core Data Migration](https://github.com/ai-workspace-services/.github/blob/main/docs/control-plane-deployment-and-migration.zh.md). This round comprises `V4 Runtime Baseline` (archived in internal audit records), `Regression Checklist` (archived in internal audit records), `Domain Handoff` (archived in internal audit records), and `V3→V4 P0 Case Records` (archived in internal audit records); the next generation begins at [V4→V5 Baseline and Retrospective](17-prod-v4-v5-baseline-and-upgrade-retrospective.md). Original timestamps and `PASS`/`FAIL`/`BLOCKED`/`NOT_RUN` statuses remain authoritative in their respective receipts.

## Declarative Delivery and Verification Loop

```mermaid
flowchart LR
  Git["Git Declarative Source of Truth"] --> OIDC["Keyless OIDC Pipeline"]
  OIDC --> Infra["IaC / Ansible Infra Orchestration"]
  Infra --> Deploy["GitOps Canary Rollout & Health Gates"]
  Deploy --> Audit["Snapshot Retention & Verifiable Rollback"]
```
