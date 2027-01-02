---
title: "UAT Feature Acceptance and In-Place Schema Upgrade Workflow"
description: "This entry records reusable delivery constraints; exact parameters follow the workflow and scripts in effect at the time. Requirements, PRs, CI runs, snapshot tags, UAT runs, and manual sign-off should cross-link inside the Issue. Release only one candidate per completed feature and wait for user UAT acceptance before starting the next feature; never treat a green run as manual acceptance."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# UAT Feature Acceptance and In-Place Schema Upgrade Workflow

This entry records reusable delivery constraints; exact parameters follow the workflow and scripts in effect at the time. Requirements, PRs, CI runs, snapshot tags, UAT runs, and manual sign-off should cross-link inside the Issue. Release only one candidate per completed feature and wait for user UAT acceptance before starting the next feature; never treat a "green run" as manual acceptance.

## Fixed Boundaries

- By default, perform UAT deployments only without syncing data from PROD. PROD→UAT is a separate, explicit, one-time action; never bundle it into routine releases or schema migrations.
- Users, subscriptions, payments, and usage ledgers must never be physically deleted. Existing registered user attributes must not be reset by migrations; confirm current state with a read-only probe first, then choose an incremental upgrade compatible with legacy data.
- UAT/PROD credentials are never reused across environments; obtain them via OIDC→Vault from mainline workflows. Never relax Vault's `ref`/`job_workflow_ref` constraints for PR branches, and never pass tokens in dispatch inputs.
- Tags are immutable delivery identities. UAT uses only `daily-build-*` / `uat-daily-build-*`, with new `-rN` suffixes for retries; never use `v*` tags for UAT experiments.

## Executable Loop per Feature

1. **Scope Definition**: Record the goal, affected repositories, acceptance assertions, and immutable data/interfaces in the Issue. Cross-link multi-repo PRs and specify merge order.
2. **Candidate Code**: PRs run static checks, tests, and any necessary isolated PostgreSQL upgrade/replay tests. Database changes prefer expand-only; never rely on rebuilding the `public` schema or `init-schema` to repair an existing UAT database.
3. **Pre-Release Checks**: Read-only probes record target database version, missing columns/constraints, and dirty-version flags; verify source SHA, tag, and artifact manifest for every participating repository. Scripts validate preconditions and roll back the transaction / abort deployment on mismatch.
4. **UAT Release**: Dispatch the full `daily-main-snapshot.yaml` from trusted `platform-ops-toolkit@main` with `deploy_env=uat`. Daily accepts no migration or schema parameters; when reviewed SQL is required, separately dispatch `environment-data-operations.yml` so Playbooks roles validate and execute against GitOps topology. Current implementation only supports full mainline snapshots; business features requiring pre-merge PR branch acceptance must wait for the candidate capability described below rather than merging early and calling it "pre-merge UAT verification".
5. **Automated Verification**: Check each repository's tag/SHA, CI artifacts, serverless and selfhost runs, DB migration version and dirty flag, columns/constraints, immutability of old rows, and key APIs/pages. On failure, retain the failed tag and evidence and generate a new tag after fixing; never overwrite old tags.
6. **Manual Gate**: Hand the UAT URL, tag, run records, and pre/post-migration assertions to the user for testing. Close the Issue and proceed to the next item only after explicit sign-off. Once single-repo PR branch candidate support ships, "acceptance pass → merge that business PR" can become mandatory; under the current mainline snapshot mode, truthfully record whether the business PR is already merged. Platform release-tooling fix PRs and business feature PRs are handled separately.

## Minimum Acceptance for Smooth Database Upgrades

- **Pre-upgrade**: Confirm read-only the real legacy schema, `schema_migrations` state, and key legacy rows; never assume missing legacy fields exist.
- **During upgrade**: Single transaction, forward-compatible `ADD`/backfill strategy, explicit version number and SQL digest; forbid implicit production data merges or table truncation. If a backfill is needed, evaluate locks, batch size, replayability, and rollback separately.
- **Post-upgrade**: Exact version number with `dirty=false`, new columns/constraints and verified indexes present, legacy user attributes and ledgers untouched; a second execution must perform zero writes or explicitly reject duplicate adoption. If legacy tables lack indexes that can be idempotently created from original migration SQL, verify all index columns and table size first, then include them in the same lock/statement-timeout-bounded transaction.
- **On failure**: Preserve logs and snapshot identity; never "recover" by rerunning `init-schema`, deleting rows, moving tags, or loosening authentication.

## Pending: Single-Repo PR Branch Candidates

Currently `snapshot_source_ref` is broadcast across the full repository matrix; supplying a single repository's PR branch requires all other repositories to have that same branch. Narrowing `repositories` to a subset skips the combined UAT deployment. Therefore, the existing entry point **cannot** deliver "deploy a single PR feature branch to UAT, verify, then merge".

Future work should add controlled per-repository `source-ref→SHA` overrides: unspecified repos keep `main`, specified repos permit only the head SHA of a PR in that same repo; preflight the full matrix and pin each repo's SHA into a single immutable candidate tag while build/deploy continues executing from `platform-ops-toolkit@main`, preserving current Vault trust boundaries. PR provenance/permissions, cross-repo compatibility, candidate rollback, and post-acceptance merge-SHA traceability must also be verified. Until this ships, never pretend to perform branch UAT releases via global `snapshot_source_ref` or partial repository snapshots.

## Reusable Counterexamples Found in This Round

- When a probe finds `schema_migrations` missing and legacy subscription columns absent, do not apply the next migration directly; perform a controlled baseline adoption first.
- Checking only "table exists, column count matches" is insufficient to prove legacy migration completeness; read-only probes should report index existence and verify columns required for index creation. Idempotently add genuinely missing replayable indexes in UAT before recording the baseline version.
- When dispatching a Vault-dependent workflow from a PR branch fails due to OIDC `ref` mismatch, merge the reviewed platform workflow fix and dispatch from `main` instead of widening the Vault role.
- If a data migration preview shows UAT UUID updates or PROD session inserts, it is not "schema-only verification"; turn off data migration inputs. When source and target have already converged, data migration should perform zero writes and produce no sensitive backup artifacts.
