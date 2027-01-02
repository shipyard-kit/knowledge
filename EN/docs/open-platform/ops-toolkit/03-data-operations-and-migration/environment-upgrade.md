---
title: Standalone UAT / PROD Upgrade Pipeline
description: The entrypoint is unified at .github/workflows/environment-data-operations.yml, supporting dispatch/call. For entrypoints, execution ownership, restricted modes, and Vault migration, refer to the Unified Data Operations guide. All real drills run only in UAT; PROD forbids rehearsal, fault injection…
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - operations
  - runbook
---

# Standalone UAT / PROD Upgrade Pipeline

The entrypoint is unified at `.github/workflows/environment-data-operations.yml`, supporting dispatch/call.
For entrypoints, execution ownership, explicitly restricted modes, and Vault migration, refer to the [Unified Data Operations Guide](environment-data-operations.md).
**All real drills run only in UAT; PROD forbids rehearsal, fault injection, and application rollback drills.**

A UAT drill must complete **preparation → upgrade acceptance → rollback acceptance → re-upgrade with same artifact and re-verify → promotable**.
Rollback acceptance, like upgrade acceptance, requires original-password login, permissions, subscription entitlements, quotas, and financial/usage ledgers to remain intact, and verifies the actual running previous digest; checking only that the old container is healthy is insufficient. Accounts' old digest must differ from the candidate digest.

If any execution phase fails, times out, or produces an invalid receipt, the control plane saves a sanitized `attempt-failed.json` and stops all subsequent actions for that attempt. Inspect live state, fix the issue, and start a fresh run from preparation through the full drill; rehearsals with `GITHUB_RUN_ATTEMPT > 1` are rejected before reading credentials — you must re-dispatch rather than rerunning only the second half of a failed attempt. If migrations already ran, verify the version/dirty flag and old-app compatibility before choosing the new drill's starting point; reverting schema versions or using `force` to clear dirty state is forbidden.

Only after all eight phase receipts match the same candidate/run/environment is `uat-rehearsal-qualification.json` generated. The PROD unified upgrade entrypoint requires `rehearsal_run_id`, reads qualification from that successful main dispatch's `environment-data-evidence-uat-<run-id>` artifact, re-verifies every phase, and cross-checks the Hybrid run, release tag, full images/source SHA/digest, SQL checksum, and migration start/end versions. Missing rollback/re-upgrade/final acceptance or an unsuccessful run stops promotion.
These control-plane tests remain offline contract checks; the real executor registry remains closed until live recovery acceptance completes.

## Selfhost `web-saas` Fallback and Backup Responsibilities

UAT backups are stored on the UAT selfhost `web-saas` host; PROD backups are stored on the PROD selfhost `web-saas` host.
Never store across environments, treat Actions artifacts or runner temp directories as persistent backups, or copy to S3 by default.
Selfhost is the last-resort fallback runtime path and backup node — it does not thereby become a routine schema migration target.
Routine upgrades must preserve the fallback runtime, fallback database, and previous app capability without rebuilding or re-bootstrapping the fallback host.
Failover to the fallback path and restoring a live business database are separate, manually approved emergency operations.

A 2026-10-04 inspection found that current UAT GitOps `topology/uat/hybrid/runtime-topology.yaml` actually sets `accounts-selfhost-uat.onwalk.net` as primary and Cloud Run as fallback — contradicting the goal of "selfhost as last-resort fallback." Before starting a real drill, explicitly accept the current path or review and apply a routing change, then re-verify database write and rollback paths. Do not assume selfhost is already running as fallback based on this document alone.

Hosts are resolved and identity-verified from the selected environment's GitOps/CMDB; arbitrary user-supplied hosts/IPs are rejected.
Recommended encrypted directory: `/data/backups/web-saas/<environment>/<release-tag>/<run-id>/` with mode `0700`, key from that environment's Vault, unique per run so old checkpoints are never overwritten; retention policies are configured separately and must never auto-delete the current upgrade's rollback point. Check disk space and fallback health before backing up; verify post-copy checksum, ownership, and readability, then verify restore in a dedicated temporary database. Never restore a dump into the live database serving the fallback host.
If the fallback host fails, backups may also become inaccessible — this is not offsite DR; additional copies require separate planning and authorization.

## Current Delivery Boundary

Currently implemented: environment selection, candidate artifact provenance checks, Environment phases, phase execution contracts, non-sensitive evidence manifests, offline pass/fail drills, and explicit final verdicts.

**Real database/application execution adapters are not yet wired in. Live preflight and upgrade currently fail explicitly without acquiring production credentials, backing up, migrating, or deploying. Do not treat this PR or drill simulations as PROD release completion.**
Both environments in `.github/scripts/environment-upgrade/adapters.json` are currently empty; this is a pre-start blocking gate, not a skip-and-pass stub. Missing full business acceptance or migration checksums in existing UAT artifact manifests will also fail PROD candidate validation.

Daily UAT schema-only requests now pass explicitly through `Daily → Hybrid → Serverless web-saas`: `APPLY_ACCOUNTS_SCHEMA_MIGRATION`, start/end versions, and SQL checksum are no longer dropped or prematurely blocked at the Hybrid entrypoint. Serverless still completes a persistent checkpoint first, runs Accounts' official migrator, and only then allows Cloud Run deployment; data merge migrations and XConnect release overrides still fail closed at the Daily entrypoint. Using `2026092703 → 2026092801` as an example, this removes only the orchestration blocker preventing the request from reaching the actual migration job — it does not constitute passing acceptance for legacy-account login, permissions, or non-empty subscription entitlements.

On 2026-10-04, the `prod` Environment had no protection/review rules configured; candidate validation blocks PROD accordingly.
The existing reviewed environment name `production` is not equivalent to the `prod` name used by this pipeline and must not be conflated.
The latest UAT selfhost build's CMDB marks `web-saas-uat` as GCP Spot; the corresponding GitOps resource declaration does not declare a separate `/data` data volume. Remote mounts and free space have not yet been verified, so `/data/backups` must not be assumed persistent. The `playbooks` role rejects backups if `/data` is not a separate mount. Capacity, mount, and CMDB provenance verification are IaC/GitOps and host-execution prerequisites — they cannot be satisfied by a caller passing `verified=true`.

## Operation Modes

| Mode | Actions Executed | Counts as Release Success Evidence? |
| --- | --- | --- |
| rehearsal (UAT only) | Real upgrade → acceptance → previous-digest app rollback (keeping schema) → re-promote same digest → re-verify | Yes for UAT drill evidence; not a PROD deployment |
| preflight (default) | Candidate provenance + Environment approval + registered read-only DB preflight | No, preflight only |
| upgrade | Preflight → isolated restore-verified backup → incremental migration → same-digest deploy → business verification | Yes, only after all steps really execute and pass |

Inputs: `environment`, `mode`, `release_tag`, `candidate_run_id`, `expected_schema_version`, `target_schema_version`, `migration_sha256`. `candidate_run_id` is the **Hybrid child run**, not the Daily parent run. UAT live runs from protected `main`; PROD runs from the corresponding annotated `v*` tag.
The PROD tag must match a UAT snapshot whose run succeeded with full business acceptance, matching versions, and matching SQL checksum. All environments forbid floating `latest` tags or rebuilding the app during promotion.

`rehearsal` requires `environment=uat`, using real UAT candidate artifacts, databases, and UAT-specific approvals/permissions.
`environment=prod` + `mode=rehearsal` is rejected directly during candidate validation without acquiring database credentials.
Fault injection must run against dedicated test DBs/resources in UAT without corrupting existing UAT user data; the current entrypoint accepts no arbitrary fault-injection parameters. Database restore verification always runs in an isolated restore DB for the target environment and never overwrites the release target. PROD restore verification is backup validation in an isolated restore DB only — not a fault or rollback drill.

## Phases and Evidence

Environment approval → DB preflight → recoverable backup → incremental migration → same-digest promotion → post-release verification.
Only validated non-sensitive receipts pass between phases; subsequent phases verify the same candidate, run, and environment.
Upgrade steps execute sequentially inside the same protected job so a failure in an earlier phase stops all subsequent steps.
The final verdict checks job success for the requested mode; failed, canceled, missing, or skipped steps never count as acceptance.

| Phase | What the Execution Adapter Must Actually Prove |
| --- | --- |
| preflight | Exact starting version/clean state, non-empty user and subscription samples, old app health, permission/ledger baseline, full old digest |
| backup | Same-environment selfhost `web-saas`, GitOps host identity verified, encrypted persistence, post-copy verification, isolated DB restore, restored data matches, fallback runtime and DB unaffected, starting version, unique checkpoint |
| migration | SQL checksum verified, bound to same backup, DB migration lock, timeout, reviewed additive SQL, old/new app compatibility, data preserved, idempotent, exact target/clean state |
| promotion | Identical running digest, no rebuild, no bootstrap of shared services, no PROD → UAT data copy, old rollback digest preserved |
| verification | Real login with original password, permissions/subscriptions/quotas/financial & usage ledgers preserved, no real charges or refunds, service health, digest and clean target version |

Database backups remain in the restricted encrypted directory on the same-environment selfhost `web-saas` host and are not uploaded as Actions artifacts. Public manifests permit allowlisted fields only; raw script output, DSNs, passwords, emails, and SQL dumps are never published. Login acceptance uses a dedicated account, permitting necessary session/login-time/audit writes without altering real user entitlements or ledgers.

## Wiring Real Execution Adapters (Required Before Enabling Live Mode)

1. Implement and review DB, backup, restore, deploy, and business probes in the domain CD / playbooks that own execution; this repo registers only a single fixed thin delegate entrypoint and accepts no arbitrary scripts/commands from workflow inputs.
2. The delegate entrypoint is fixed at `.github/scripts/environment-upgrade/delegate.sh`. `adapters.json` declares reviewed `phases` per environment plus that entrypoint's `path` and `sha256`; never copy a separate script per environment or phase. The delegate calls the parameterized role in `playbooks` based on `UPGRADE_PHASE`.
3. The script reads `UPGRADE_CANDIDATE_FILE`, reads validated prior evidence from `UPGRADE_EVIDENCE_DIR`, and writes raw JSON results to `UPGRADE_RECEIPT_FILE`. Non-sensitive results are published only on exit 0 with full receipt verification passing; boolean fields are actual execution assertions, never manual approvals or unexecuted `true` values.
4. Declare and apply environment-isolated OIDC → Vault roles and **exact workflow allowlists** in the infrastructure config source. Until completed, grant no `id-token` / cloud write permissions to the pipeline and do not fall back to GitHub Secrets.
5. Configure ref restrictions on the `uat` and `prod` GitHub Environments; PROD must require reviewers and forbid self-review. Having a matching Environment name does not prove protection is configured; administrators must verify independently.
6. Lock objects must correspond to the actual database and enforce mutual exclusion across entrypoints; Actions concurrency covers only this entrypoint. Support controlled timeouts and post-interrupt status inspection without auto-clearing `dirty` via `force`.
7. Backup verification must create a dedicated restore DB per run and confirm the actual database identity differs — never compare DSN strings alone. Restore tools must not touch the source DB and must not invoke legacy scripts that `DROP public`.
8. Drill success, transactional failure, non-transactional failure, app rollback, and re-promotion against real older UAT versions to produce auditable evidence before enabling PROD. Receipt schema tests cannot prove remote facts.

`playbooks` has begun implementing the `web_saas_release_upgrade` role, providing component evidence for read-only DB preflight and same-environment backup/isolated restore. Full business acceptance, incremental migration, and same-digest release do not yet have reviewed execution roles, so the adapter registry remains empty and the pipeline continues blocking live execution.

## Rollback Boundary

No automatic down migrations, no automatic overwriting or switching of production databases, and no automatic re-initialization after upgrade failure.
Migration failures halt promotion; app failures permit an administrator to initiate a separate previous-digest app rollback while keeping the compatible schema.
For data corruption, restore into an isolated instance first and formulate a remediation plan; overwriting production requires separate approval and must preserve new transactions.
The standalone app rollback entrypoint is not yet wired in, so this pipeline does not claim to restore production availability automatically.
Rollback inside UAT `rehearsal` is a drill phase executed by a reviewed UAT-only adapter and is never exposed to PROD.

## How to Run Drills

Offline contract test: `python3 scripts/tests/control_plane/environment_upgrade_test.py` — accesses no databases or cloud resources and cannot substitute for live UAT drills.
GitHub: After wiring real adapters and merging to main, select **Environment Upgrade** in Actions with `mode=rehearsal`, `environment=uat`, and supply the real UAT tag, Hybrid run, start/end versions, and checksum.
UAT drill passes only when upgrade, rollback, re-promotion, and re-verification all genuinely succeed; any missing adapter fails the run.

`environment-upgrade-ci.yml` automatically runs the same offline test on related PRs and pushes to the current feature branch.
Fault injection cases cover: mismatched parameters, non-official PROD ref, missing adapter, preflight privilege escalation, empty samples, same-DB restore, checksum/target-version/backup/digest mismatches, failed business checks, cross-environment replay, missing prior evidence, sensitive-output filtering, and failed or skipped final verdicts.
