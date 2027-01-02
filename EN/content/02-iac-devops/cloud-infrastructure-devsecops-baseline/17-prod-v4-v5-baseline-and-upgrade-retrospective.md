---
title: "PROD V4 → V5: Baseline and Upgrade Retrospective Index"
description: "2026-10-25 archive backlink: unified procedure whitepaper → bidirectional V2→V5 evidence index → per-generation baselines → per-round receipts → failure retrospectives → pinned-source cases → independent re-verification. Distinguishes V5 VPS vs k3s and flags legacy field gaps; 'latest' entries dated 10-24 refer to that sampling window, with later hosting tracked on the k3s page."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - gitops
---
# PROD V4 → V5: Baseline and Upgrade Retrospective Index

2026-10-25 archive backlink: [Unified Procedure Whitepaper](https://github.com/ai-workspace-services/.github/blob/main/docs/control-plane-deployment-and-migration.zh.md) → `V2→V5 Bidirectional Evidence Index` (archived in internal audit records) → per-generation baselines → per-round receipts → failure retrospectives → pinned-source cases → independent re-verification. The index distinguishes V5 VPS from k3s and flags legacy field gaps; "latest" references from 10-24 still denote that sampling window, with subsequent hosting tracked on the dedicated k3s page.

Updated: 2026-10-24 (Asia/Shanghai). This page connects the unified procedure, V4/V5 runtime baselines, deployment receipts, recovery evidence, and in-repo regression cases; it does not replace owner-repo GitOps, Playbooks, or IaC configs. The public copy uses logical generation names and redacted summaries; host identities, addresses, credentials, secret store paths, raw state, databases, and backups stay in controlled locations.

Unified procedure: [Selfhost Control Plane Deployment and Core Data Migration](https://github.com/ai-workspace-services/.github/blob/main/docs/control-plane-deployment-and-migration.zh.md). Prior records: [V3→V4 Snapshots and Upgrade Retrospective](16-prod-v3-v4-baseline-and-upgrade-retrospective.md); [V2→V3 Snapshots and Upgrade Retrospective](15-prod-v2-v3-snapshots-and-upgrade-retrospective.md).

## Latest Entrypoint and Environment Revision (2026-10-24 12:18 +08)

`Current V5 Environment Summary` (archived in internal audit records) now aggregates services, pinned sources, DB links, proxy state, and acceptance scope. `Public Console Blank-Screen Receipt` (archived in internal audit records) corrects the false assumption that "DNS reached = page passed": all three business aliases had been handed off, but Console required a follow-up host-matcher fix before page verification passed. The public PostgreSQL alias still points to V2 while V5 services connect internally to the local database—do not conflate the two. The 11:21 snapshot predates this routing fix, so any restore must converge against the latest pinned config.

## Post-Fix Business and Snapshot Conclusions (2026-10-24 Follow-Up Receipts)

`Live Business Append and Real-Time Traffic Regression` (archived in internal audit records) logs appending 152,353 rows, three `r106` zero-write live replays, two JP Plus real-ingestion cycles, and page checks; `Post-Fix Environment Snapshot` (archived in internal audit records) completes the 76-table standalone and cross-host restore covering plans, subscriptions, and billing. `users-only` no longer represents the latest recovery scope. A single proxy UUID discrepancy on the default Sandbox was explicitly accepted to keep the target value; the policy snapshot was also empty on the source side. Idle/unverified states on other nodes, role-login restore, and full-host drills remain tracked separately and do not authorize declaring final cutover complete.

<!-- BEGIN CLEANROOM 20261024 -->
## Clean-Room Execution and Three-Round Re-Verification (2026-10-24 03:09 +08)

Added `Actual Execution Receipt` (archived in internal audit records), bidirectionally linked to `Current V5 Baseline` (archived in internal audit records). Exact candidate deletion, clean-room creation, initial deploy, `r104` users-only sync, and standalone restore containing 33 users all passed; full replay with data scored **PASS (3/3)**. Initial failure, fix PR, and in-repo regression cases are linked item by item in that receipt. Scope remains `users-only`; endpoint V4 fields drifted ahead of the snapshot, so final catch-up remains BLOCKED, and unexecuted business/cutover checks are not upgraded to PASS by the 3/3 replay result.

<!-- END CLEANROOM 20261024 -->

## Reading Chain

| Stage | Authoritative Record | Purpose |
| --- | --- | --- |
| V4 source baseline | `PROD V4 Runtime Baseline and Snapshot Inventory` (archived in internal audit records) | Records services, artifacts, data, permissions, domains, and snapshots at sampling time; does not automatically reflect live V4 |
| V4→V5 execution / faults | `V5 Deployment Process Retrospective` (archived in internal audit records) | Preserves the old-instance / old-apply failure timeline; marks historical sampling superseded by later receipts |
| V5 current candidate baseline | `PROD V5 Runtime Baseline and Snapshot Inventory` (archived in internal audit records) | Binds fixed refs, image/tool digests, schema, exit codes, migrations, restores, and unverified items per run |
| Regression & re-verification | `V4 Regression Checklist`, `V3→V4 P0 Case Records` (archived in internal audit records), plus dedicated records below | Links each case to tests/PRs in config-owner repos; unrun items remain `NOT_RUN` |

## Recorded Stage Conclusions (Prior to 2026-10-24 01:07 +08)

- Both the initial `r5` pinned deploy on the V5 candidate and one rerun with identical inputs exited `0`, passing 8 component/DB/trusted-HTTPS probes with zero diff in containers, config, or DB identity. That single repeat does not satisfy the separate clean-room gate of "at least three identical runs."
- `r102` migration preview failed against an empty target with zero writes; after [Accounts #270](https://github.com/ai-workspace-services/accounts/pull/270), the prebuilt `r103` users-only tool appended 33 users from logical source V4 to V5, exit `0`, with field digests matching. Services stayed up and V4 remained read-only.
- Post-migration full encrypted backup and isolated restore passed with 33 users restored and 0 subscriptions—therefore not equivalent to full business recovery or acceptance.
- Real credential login, OAuth, payments, Agent, subscriptions, full Billing/Vector cycles, and final business acceptance remained `NOT_RUN`/`BLOCKED`; final DNS/traffic/write cutover had not run and requires explicit human sign-off.
- As of 01:07, the fresh V5 delete/rebuild cycle and three-repeat deploy/migration gates were still `NOT_RUN`; see the clean-room receipt above for later progress. Earlier notes about "Docker not installed / old apply running" apply strictly to 2026-10-23 sampling and were superseded by `r5`/`r103` receipts.

## Dedicated Faults and In-Repo Real Regressions

| Risk | Original Record / Navigable Regression | Status Boundary |
| --- | --- | --- |
| Shared token source & process injection | `V3 canonical service token`, `V3→V4 P0 case` (archived in internal audit records) | Historical PASS does not replace fresh-value checks on current generation; never expose tokens or Vault paths |
| Public SNI / cert chain | `Public SNI Fix` (archived in internal audit records), [Playbooks #741](https://github.com/ai-workspace-infra/playbooks/pull/741) | Initial `r4` deploy still failed; subsequent `r5` trust probe passed without rewriting `r4` failure |
| VLESS path | `VLESS P0 Release Record` (archived in internal audit records) | Real regression on historical version; not used as acceptance for V5 user migration |
| Billing/Vector | `Billing/Vector Ingestion P0`, `V4 Network and Traffic Regression Plan` (archived in internal audit records) | Old sampling had probes only; subsequent JP Plus two-cycle positive ingestion and unverified nodes appear in the newer receipt above |
| Data restore permissions | `New-Generation Restore Runbook`, `V4 Restore Record` (archived in internal audit records) | Old users-only restore retained; full-table/schema/sequence standalone restore with business data passed later, while prod role login and app grant restore remain unverified |
| Domain handoff | `Brand Domain Handoff Receipt` (archived in internal audit records) | Historical V3→V4 handoff; V4→V5 makes no public DNS changes |
| Regression checklist | `V4 regression and closure checklist` (archived in internal audit records) | Every case binds source/test/result; uncovered items remain `BLOCKED`/`NOT_RUN` |

## Clean-Room Acceptance Standards

Use pinned GitOps/Playbooks/installer refs and a prebuilt `migratectl`; safeguard existing backups, state, and any recoverable data before replacing only the V5 candidate. Each independent run logs Asia/Shanghai start/end, `run_id`, logical source/target IDs, pinned commit/tag/digest, schema/checksum, stage, exit code, cause, fix PR, and redacted evidence index.

- Deploy: after the first successful run, rerun three more times with identical pinned inputs; each must exit `0` with zero unexpected diff in config, runtime version, data identity, or container state and no unnecessary restarts.
- Migrate: read-only snapshot on source; write only the approved preview scope on target; preview/apply three more times afterward. Identical inputs must be no-ops, all user field digests must remain stable, and target-only facts must never be overwritten; V4 business and source state stay untouched.
- Restore: perform an isolated restore of a representative target backup and verify schema/data/sequences/permissions and app connectivity. Empty-target backups count only as pre-deploy restore drills, never post-migration restores.
- Regression/Cutover: execute each historical case for real; business acceptance cannot be declared complete until login, external OAuth/payments, Agent, and billing pass. This page does not authorize DNS cutover or writer-ownership transfer.

Results are appended only after actual execution to `V5 Runtime Baseline` (archived in internal audit records); failures remain on the original timeline, with fixes and re-tests recorded under a new run/revision.

## System and Business Inspection Permission Completion (2026-10-24 13:14 +08)

`V5 Permissions Receipt` (archived in internal audit records) records OS `auditor`, DB `db_readonly`, and fixed `sudo` inspection entrypoints. Read-only grants across 76 business tables, negative read/write checks, and zero-diff rerun passed; the [real regression case](https://github.com/ai-workspace-infra/playbooks/blob/93fb9b95a752fb5d06a1c56c69e274e17164402b/tests/test_inspection_access.py) and merged [Playbooks #747](https://github.com/ai-workspace-infra/playbooks/pull/747) are cross-linked. The older logical snapshot predates this permission fix, so after any restore permissions must be re-converged and re-verified—do not widen this inspection-permission PASS into a full-host restore or full business acceptance PASS.

## Addendum: 2026-10-25 V5 VPS → k3s Containerized Hosting

This section preserves the sampling context above without rewriting earlier VPS/UAT successes as full PROD k3s passes.

- `V5 VPS → V5 k3s Runtime Snapshot, Service Config Paths, and Acceptance TODO` (archived in internal audit records)
- `Reusable Markdown Acceptance Checklist` (archived in internal audit records)
- `GitHub ↔ New Vault: 30 Roles / 11 Policies Matrix and Reuse TODO` (archived in internal audit records)

Archive PRs: Knowledge [#224](https://github.com/ai-workspace-services/knowledge/pull/224) (snapshot & checklist), [#225](https://github.com/ai-workspace-services/knowledge/pull/225) (role/policy matrix); implementation PRs: Toolkit [#1443](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1443), [#1444](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1444), Playbooks [#765](https://github.com/ai-workspace-infra/playbooks/pull/765); org process index: [.github #48](https://github.com/ai-workspace-services/.github/pull/48). All these PRs are merged; runtime and acceptance statuses remain governed by their own receipts.

This round consolidates the core control plane—Web-SaaS, Vault Server, and Grafana/observability—onto a single Linode 2C4G VPS running V5 k3s all-in-one to lower costs; see the new receipt for pinned artifacts, DNS, data scope, approved exceptions, and open items. Consolidation does not imply old resources have been retired or bill savings realized.

GitHub and new Vault `30 Roles / 11 Policies Matrix and Reuse TODO` (archived in internal audit records): lists workflow/ref, permission type, readback, idempotency, and real CI evidence by repository and environment.

## Declarative Delivery and Verification Loop

```mermaid
flowchart LR
  Git["Git Declarative Source of Truth"] --> OIDC["Keyless OIDC Pipeline"]
  OIDC --> Infra["IaC / Ansible Infra Orchestration"]
  Infra --> Deploy["GitOps Canary Rollout & Health Gates"]
  Deploy --> Audit["Snapshot Retention & Verifiable Rollback"]
```
