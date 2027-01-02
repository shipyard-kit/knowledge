---
title: "Environment Data Operations: Unified Control Plane and Execution Ownership"
description: The single public entrypoint is environment-data-operations.yml, selecting environment=uat|prod and an explicit mode. Replaces data-migration.yaml (also commonly called migration.yaml), rollback-orchestrator.yml, akam…
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - operations
  - runbook
---

# Environment Data Operations: Unified Control Plane and Execution Ownership

The single public entrypoint is `environment-data-operations.yml`, selecting `environment=uat|prod` and an explicit `mode`.
It replaces `data-migration.yaml` (also commonly called `migration.yaml`), `rollback-orchestrator.yml`,
`akamai-uat-migration-preflight.yml`, and `environment-upgrade.yml`; no separate `application-rollback` entrypoint will be created.

## Ownership and Invocation

| Owner | Responsibility |
| --- | --- |
| Toolkit | Input/environment approvals, unified concurrency lock, synchronous dispatch, run correlation, immutable candidate/evidence validation, final failure propagation |
| Playbooks | Parameterized DB probes, explicit imports, migrations, backup/isolated restore, host operations, and implementation-level tests |
| GitOps | Declarative source of truth for environment topology, host targets, primary write paths, persistent volumes, and non-sensitive config |
| IaC Modules | Provider/resource/state checks; Akamai read-only preflight implementation and tests |
| Accounts and other app repos | Business SQL, migration versions, application source code, and container images |

Hybrid, Selfhost, and Serverless dispatch the same entrypoint via the thin control script `dispatch.py`, matching the child run with an independent correlation ID and awaiting its final conclusion; a failed, canceled, or timed-out child run never turns into a passing parent pipeline.
The unified entrypoint calls the execution repository's reusable workflow pinned by **commit SHA**; the execution repository checks out itself via `job.workflow_repository` / `job.workflow_sha` rather than accidentally checking out Toolkit code.
See the [official GitHub job context documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#job-context).
Actions concurrency locks are unified per environment; database implementations must still acquire database migration locks and execution timeouts — Actions locks cannot substitute for them.

## Operational Scope and Current Capabilities

| mode | Scope / Precondition Gate |
| --- | --- |
| akamai_preflight | UAT-only; `config_json.account` explicitly names the account; IaC read-only query, no `state rm`/`apply`/`destroy` |
| legacy_import | UAT-only; `config_json.confirm_legacy_import` must be JSON `true`; defaults to `dry_run`; forbids `replace_public` and full-site restore |
| probe / selfhost_probe / selfhost_verify | Read-only database / retained-data checks by the respective owner; not equivalent to full release acceptance |
| checkpoint | Controlled checkpoint execution by Playbooks; metadata or supplemental S3 backups must not masquerade as a release backup that passed `/data` isolated restore |
| baseline / migrate | UAT-only; reviewed additive SQL, exact versions, checksum, and trusted backup/restore evidence; stops if evidence is missing |
| selfhost_init | Explicit UAT initialization only; never used for ordinary deploy/upgrade; implicit rebuild of existing databases is forbidden |
| preflight / backup / upgrade / rehearsal | Retains the full release control contract; current `adapters.json` has not yet registered full executors, so these block explicitly rather than claiming a real drill completed |
| rollback | Standalone same-digest app rollback executor is not yet registered and blocks explicitly; legacy hard DB restore is retired and will not automatically overwrite live databases |

`config_json` accepts non-sensitive configuration only; DSNs, passwords, private keys, and arbitrary commands/SQL are forbidden. Credentials are fetched by the execution repository via OIDC → Vault.
Routine releases never automatically copy PROD → UAT. Legacy `migrate`/`deploy+migrate` auto-import paths are blocked; administrators must explicitly launch `legacy_import`, and this is not a smooth schema upgrade.

### Independent Approval Policy for PROD Selfhost Data Chains

`native-init`, `native-billing`, and `native-business-*` use `independent_data_review_required` from their respective controlled repo contracts. All three contracts currently default to `false` to fit single-operator maintenance; this skips only the control-script layer requiring "configured reviewers, `prevent_self_review=true`, and an independent data approval bound to this run."
It does **not** skip the initial run/attempt/event, pinned head SHA, release tag branch, and repository identity checks, nor does it skip pinned owner SHA/digest, source identity, init/billing/copy/consistency receipts, single-writer, rollback, or fresh-run gates.
Missing, non-boolean, or mismatched-scope fields fail closed; `workflow_dispatch` provides no parameter to override or disable this policy.

Changing the field to `true` fully enables the original independent review mechanism: PROD required reviewers must exist, `prevent_self_review=true`, and a non-triggering reviewer must approve the current run / PROD environment. All three jobs still declare `environment: prod`, so if the shared GitHub Environment itself still configures reviewers, runtime will still wait on that layer; this code flag controls only the independent data-review layer and does not claim or alter shared environment rules.

Release tags continue to reuse the existing native standby checks (`refs/tags/v\d[0-9.r-]*` and 40-hex SHA). No new tag format is introduced, `v*` strings are not treated as protected tags, and GitHub environments, IAM, Vault, OIDC, and networking are unchanged.
Current repo code does not provide complete proof of remote tag → SHA mapping, tag protection, or actor permissions; this change does not fabricate such proof.

### Boundary Between Daily and Data Operations

`daily-main-snapshot.yaml` no longer exposes `enable_migration`, `migration_config_json`, baseline, or schema migration inputs, and does not implicitly dispatch data operations. When importing, migrating, baselining, or restoring, operators must dispatch this workflow directly with an explicit `environment` and `mode`, executed by the corresponding Playbooks role after validating environment, target, and primary write path against GitOps topology.

A passing preview does not deploy the application and cannot substitute for real migration or upgrade acceptance. Reviewed write requests must explicitly pass `dry_run=false` and supply the source, target, identity, and backup conditions required by the execution owner; IPs, databases, and replacement strategies are never inferred. DSNs, passwords, SQL, and commands in config are rejected before dispatch.

Direct-connection credentials continue to use Vault `kv/uat/accounts-migration`:
`MIGRATION_SOURCE_DSN` and `MIGRATION_TARGET_DSN`; SSH source access uses
`MIGRATION_SOURCE_SSH_PRIVATE_KEY_B64`, read only at runtime by the execution owner.
If source credentials fail read-only identity/environment guards, execution stops rather than downgrading security gates to finish an import.

### Data Subtask Closure

Import completion cannot be gated on dispatch or workflow conclusion alone. Playbooks publishes a sanitized receipt with the exact run/attempt, correlation, owner SHA, Accounts ref/actual SHA, UAT host, and CMDB caller; Toolkit downloads and verifies it from that exact child run rather than guessing from the latest run.
Direct import previews accept only `target_preview/not_attempted`; explicit real writes must reach `target_verify/verified` with `convergence_verified=true` and converge under same-snapshot read-only replay.
Missing receipts, wrong source/target, stale attempts, or apply-only success without verification all stop subsequent releases.

`unverified` indicates that the write or verification phase has not yet proven the target state; failure, timeout, and cancellation do not equal rollback.
Verify actual state before recovery and do not automatically retry writes. Legacy token-primary-key `sessions` tables are handled according to the actual schema by the Accounts importer rather than having the import script implicitly rebuild tables or replace the `public` schema; old immutable tags do not move. Fixed importer runs and original release tags are recorded separately; new Daily releases use a new snapshot containing the fix.

Note: `legacy_import` currently merges the user/identity domain, not a full business database copy; its success does not prove subscriptions, ledger, schema baseline, or UAT Selfhost two-hop initialization are complete. Full DB baselining requires a separate reviewed execution contract and evidence, not a hidden dispatch toggle on Daily.

Example: read-only UAT Akamai preflight:

```sh
gh workflow run environment-data-operations.yml -R ai-workspace-infra/platform-ops-toolkit \
  --ref main -f environment=uat -f mode=akamai_preflight \
  -f config_json='{"account":"manbuzhe2026"}'
```

One-time import (dry run first; still reads production identity data and requires authorization):

```sh
gh workflow run environment-data-operations.yml -R ai-workspace-infra/platform-ops-toolkit \
  --ref main -f environment=uat -f mode=legacy_import \
  -f config_json='{"confirm_legacy_import":true,"dry_run":true,"accounts_transport":"ssh","accounts_source_backend":"supabase","accounts_target_backend":"vps"}'
```

Host targets are authoritative from reviewed environment GitOps/CMDB; arbitrary targets may not bypass identity checks.
Selfhost baseline/acceptance is currently restricted to one `web-saas-<environment>` host per environment; multi-host requests stop to prevent matrix shared outputs from overwriting or cross-contaminating baseline receipts across hosts. Scaling to multiple hosts requires explicit per-host receipt mapping.

## Vault Migration Sequence

1. Merge the execution repositories first, then pin their merge SHAs; never execute from floating `main`.
2. Add the called workflow at that SHA to the corresponding role's `job_workflow_ref`. `repository`/`ref` still constrain the **calling Toolkit**; never change `repository` to Playbooks to widen permissions improperly.
3. Only UAT allows import and Akamai; PROD retains tag/release ref restrictions with no import allowlist.
4. Add the new claims first, then merge the unified entrypoint/callers and delete old files, and finally remove old claims; verify live by reading them back.
5. PROD must have reviewers configured and `prevent_self_review=true`. If environment protection is missing, the unified entrypoint blocks immediately.

## Non-Destructive Upgrade and Acceptance

Approval → preflight → same-environment encrypted checkpoint at `/data/backups/web-saas/<env>/<tag>/<run-id>/` (`0700`) → restore verification into an isolated temporary DB → reviewed incremental migration → same-digest promotion → acceptance covering original password, permissions, subscriptions, quotas, and ledger.
Never upload SQL dumps, password hashes, emails, DSNs, or private probe contents to public Actions; publish sanitized receipts only.
Never repeat PROD → UAT sync, rebuild tables, or bootstrap Vault/Observability.
Application rollback retains the expanded schema; DB failures fix forward, and dirty states must never be cleared with `force`. Overwriting PROD or switching databases requires separate approval.

Unregistered full capabilities, missing backup/restore evidence, version/checksum/digest mismatches, dirty state, or failed business acceptance all halt promotion.
Passing tests, merged PRs, and successful dispatches do not equal runtime acceptance. Complete release evidence continues to follow the [Upgrade Acceptance Contract](environment-upgrade.md); old entrypoints and hard-restore examples in legacy docs no longer apply.

## Parameterized Selfhost Component Roles

`mode=preflight|backup` can explicitly select `config_json.execution_path=selfhost_roles`.
The control plane dispatches only Playbooks `selfhost-data-lifecycle.yml` at a pinned SHA; roles, dynamic CMDB inventory, host operations, encrypted backups, and isolated restores belong to Playbooks. This component path is currently UAT-only and does not support schema initialization, data copying, migration, app deployment, or PROD promotion.
`backup` requires explicit opt-in, source/baseline/authorized non-empty subscription samples, and secrets resolved only at runtime from Vault. Component success does not constitute G1/G2/G3 or full release acceptance.

See [State Machine Role Mapping and Execution Boundaries](https://github.com/ai-workspace-infra/playbooks/blob/main/docs/data-operations/uat-state-machine-role-map.zh.md). Accounts' controlled Selfhost migrator is not yet implemented, so the migration role blocks explicitly; full upgrade/rehearsal adapters are not auto-registered by this.

`.github/scripts` cleanup is gated by `scripts/ci/script_ownership_verify.py`: adding execution scripts or modifying frozen legacy execution scripts fails CI; scripts may only be moved out by responsibility. Currently 27 legacy execution candidates remain, registered in `scripts/ci/legacy-execution-inventory.json`; full migration cannot yet be claimed.
