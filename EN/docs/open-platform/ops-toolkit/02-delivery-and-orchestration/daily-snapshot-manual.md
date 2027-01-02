---
title: Daily Snapshot Manual Execution Guide
description: '2026-09-30 planning update: Daily''s target responsibility is a read-only readiness check of Vault → Observability → IAM before releasing workloads, without triggering Shared platform deployments or upgrades. Current code still has gaps, so legacy steps in this guide cannot be treated as evidence that the new rules are already active; read Shared / UAT / PROD multi-cloud environment and delivery planning first…'
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - gitops
---

# Daily Snapshot Manual Execution Guide

> 2026-09-30 planning update: Daily's target responsibility is a read-only readiness check of Vault → Observability → IAM before releasing workloads, without triggering Shared platform deployments or upgrades. Current code still has gaps, so legacy steps in this guide cannot be treated as evidence that the new rules are already active; read [Shared / UAT / PROD Multi-Cloud Environment and Delivery Pipeline Plan](plans/shared-uat-prod-multicloud-environment-delivery.md) first.

`Daily Main Snapshot` authenticates exclusively via a GitHub App. The workflow logs in to Vault
using GitHub OIDC, reads the App private key, and mints installation tokens per target organization.

Daily is responsible for SIT/UAT snapshot builds, read-only Shared readiness checks, and executing
the release matrix for the selected SIT/UAT/PROD environment. PROD accepts only already-verified
protected `v*` tags and deploys resources through Selfhost Orchestrator; Daily does not create
release tags, run data migrations, or cut over production DNS. See
[Multi-Environment Delivery and Release Standard](standards/multi-environment-delivery-and-release-standard.md).

## Prerequisites

Vault KV v2 path:

```text
kv/data/CICD/github-app/daily-snapshot
```

Field:

```text
app_private_key
```

SIT/UAT use the Vault role corresponding to the matrix environment; production releases use a
separate protected role. Daily does not read production release credentials and does not create
production release tags.

The GitHub App `daily-snapshot-tag` (App ID `4405545`) must be installed across all four target
organizations with the following repository permissions:

- `Contents: Read and write`
- `Actions: Read and write`
- `Workflows: Read and write` (snapshot tags trigger target repository CI)

Before writing the first tag, the snapshot preflights every target repository using installation
tokens. If preflight returns 403, check the App's actual installation scope in the target
organization; do not retry by manually deleting or moving an existing tag, because snapshot tags
are immutable. PROD `v*` tags are never created by Daily.

## Execution Steps

1. Open `Actions` in `platform-ops-toolkit`.
2. Select `Daily Main Snapshot`.
3. Click `Run workflow`.
4. Confirm the workflow ref is the protected `main` branch.
5. Choose `deploy_env` (`sit`, `uat`, or `prod`). The matrix runs only the mapping for the selected
   environment instead of hardcoding UAT as the default dispatch target; PROD requires an
   already-verified protected `v*` tag, with optional `snapshot_tag` / `snapshot_source_ref`.

The workflow creates immutable `daily-build-YYYY.MM.DD` tags from each repository's current `main`
SHA and triggers the target repository build flows. Build polling matches both tag name and SHA to
avoid accidentally picking up historical runs with the same tag name.

The summary job records the environment (`sit`, `uat`, or `prod`) on every matrix entry and
uploads the `daily-snapshot-summary-<environment>` artifact. Environment overview pages and other
read-only syncers should read `daily-snapshot-summary.json` from that artifact and present status
by `environment`, organization, and repository; never merge same-named tags or build results from
UAT and PROD into a single resource record.

Resource overviews must also comply with the
[UAT / PROD resource aggregation contract](resource-aggregation-model.md): GitOps represents only
desired state, whereas provider APIs, DNS, health checks, and deployment CMDBs prove observed
state. Resources that have only declarations without observation records must display as
`declared_only`.

## Automatic Environment Matrix Chaining

When `repositories` is not used to narrow the scope, once all snapshot matrix builds succeed the
workflow automatically:

1. Resolves the unique immutable snapshot tag from each organization's status artifact;
2. Runs read-only Shared readiness checks: Vault → Observability → IAM (`check-shared-readiness.sh`).
   Any failure stops execution without releasing workloads; deploying, upgrading, and migrating
   Shared components belongs to the standalone `open-platform-orchestrator.yml`, which Daily never touches;
3. Selects the GitOps topology file and corresponding orchestrator based on `deploy_env`: Serverless
   for SIT, Hybrid for UAT, and Selfhost for PROD. Dispatch parameters, target domains, and Vault
   environment all come from the matrix/GitOps rather than hardcoded scripts; waits for child
   workflows to complete and records environment receipts in the summary job. PROD keeps
   `dns_mode=none` and does not switch primary databases or DNS.

Daily does not accept migration, baseline adoption, or release-tag creation parameters. For database
imports, schema migrations, baselines, or production data cutovers, use
`environment-data-operations.yml` and its Playbooks roles directly, validating the target
environment and execution path against GitOps topology. Daily's PROD path deploys only verified
`v*` artifacts and never touches data.

Partial repository filters or SIT snapshots do not automatically trigger UAT, preventing incomplete
artifact sets from entering UAT.

UAT's downstream Agent Proxy deployment is routed by `selfhost-orchestrator.yml` to Akamai Cloud
JP/US/SG, with Ulighthost existing TW as a standalone non-IaC leg. PROD splits into two selfhost
legs: existing AWS nodes use `aws-cloud` without existing nodes, while Akamai Cloud JP/US/SG uses
`akamai-cloud` and includes Ulighthost existing PH/TW. Legacy PROD AWS nodes remain in the matrix,
but AWS SPOT is no longer a default newly provisioned resource for Daily Snapshot.

Stable release tags and daily build tags share the same cross-repo tagging script, differing only
in tag value and routing semantics: `daily-build-*` is the daily automated build,
`uat-daily-build-*` is an allowed UAT build/retry tag, and `sit-*` is infrequent SIT verification.
Production `v*` / `release/v*` tags are managed by protected Playbooks + GitOps flows; Daily only
consumes existing, verified `v*` tags to dispatch Selfhost and never creates or promotes them.

Routing combination conventions:

- `main + uat`: default path for routine delivery.
- `main + sit`: infrequent manual verification, rarely part of daily schedules.
- `main + prod`: allows only verified `v*` tags, dispatching Selfhost Orchestrator with `dns_mode=none`.
- `daily-build-*`: daily automated build entry point.
- `uat-daily-build-*`: allowed UAT build, retry, and verification entry point.
- `release/*` (excluding `release/v*`): UAT path; must never enter PROD.
- `vYYYY.MM.DD[-rN]`: stable PROD release tag created by protected formal release workflows; Daily
  only validates and consumes this tag, rejecting if it already exists pointing elsewhere without
  moving, overwriting, or deleting it.

`main` serves only as the control-plane entry point for workflows, never as the PROD artifact
source; PROD artifacts are image digests from the UAT acceptance manifest. Do not manually
pre-create `v*` tags.

To manually create a retry snapshot tag:

```bash
bash docs/tasks/tag-ai-workspace-mains.sh \
  --tag daily-build-2026.07.29-r1 \
  --apply \
  --ref main \
  --build
```

### Force-Cleaning Historical Snapshot Leftovers

If a snapshot tag was manually deleted for exceptional reasons without cleaning up its associated
GitHub Release, re-triggering the workflow can fail with build errors such as `manifest_missing`.
Use the cleanup script to forcibly remove all leftover records for that snapshot:

```bash
# 清理四大组织内所有相关仓库的某个 Tag 及关联 Release
bash docs/tasks/clean-snapshot-tag-and-release.sh --tag daily-build-2026.07.29

# 或者仅针对构建报错的特定仓库清理
bash docs/tasks/clean-snapshot-tag-and-release.sh \
  --tag daily-build-2026.07.29 \
  --repo ai-workspace-services/accounts,ai-workspace-services/billing-service
```

All tags remain immutable. When the base tag for a day already exists and its build failed or
`main` has moved forward, retry with a new tag such as `-r1` or `-r2`. Environment dashboards and
downstream deployments should select the "most recently created tag with a successful build" from
these immutable snapshots rather than moving old tags.

No `GH_TOKEN`, `CROSS_REPO_GH_TOKEN`, or GitHub PAT is required.

## Vault Role Requirements

The tagging workflow uses `github-actions-platform-ops-toolkit-uat`, while individual service
build workflows must not reuse ordinary `sit` / `uat` roles. Builds execute on
`refs/tags/daily-build-*`, so each service requires a dedicated role, for example:

```text
github-actions-accounts-uat
github-actions-billing-service-uat
github-actions-content-service-uat
github-actions-console-uat
github-actions-postgresql-uat
```

These roles are created through the unified script `docs/tasks/vault_auth_split.sh` and must at
minimum bind:

```text
ref = refs/tags/daily-build-*
repository = <service repository>
job_workflow_ref = <service repository>/.github/workflows/ci-pipeline.yml@refs/tags/daily-build-*
```

Each role only reads the Vault paths required for builds and only allows `sit` / `uat` GHCR or
artifact publishing paths. Never add `daily-build-*`, `uat-daily-build-*`, `sit-*`, `snapshot-*`,
or `prod-*` to a production role; production roles accept only `refs/tags/v*` and
`refs/heads/release/v*`.

If a service workflow still uses `workflow_dispatch` instead of tag push, it must also explicitly
use `daily-build-*` as the checkout ref, image tag, binary/zip name, and chart version.
