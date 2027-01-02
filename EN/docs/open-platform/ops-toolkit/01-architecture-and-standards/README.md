---
title: 'Site Migration Toolkit: AI-Driven Site-Level Automated Migration and Disaster Recovery Solution'
description: Site Migration Toolkit is an automated site-migration and disaster-recovery toolkit for cross-cloud and cross-host scenarios, covering environment provisioning, service deployment, and site data migration
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - operations
  - architecture
---

# Site Migration Toolkit: AI-Driven Site-Level Automated Migration and Disaster Recovery Solution

**Site Migration Toolkit** is an automated site-migration and disaster-recovery toolkit for cross-cloud and cross-host scenarios, covering environment provisioning, service deployment, and site data migration.

For high-risk, heavy-load cross-cloud and cross-host migrations, it uses **S3 object storage as a streaming relay**, avoiding local archiving on the source host. Credentials are obtained dynamically at runtime via **HashiCorp Vault OIDC JWT**, with no persistent GitHub Actions Secrets. Supported data types include Gitea source repositories, PostgreSQL business databases, Docker image sets, and persistent workspace data for AI applications.

## Documentation Directory Conventions

`docs/` is layered by domain boundaries, standards, plans, tasks, and verification artifacts. Place new documentation in the appropriate directory instead of mixing deployment steps, long-term standards, and one-off troubleshooting logs.

```text
docs/
├── README.md                         # Documentation entry point and navigation
├── domains/                          # Business domain boundaries, component inventories, image/tag conventions
├── standards/                        # Mandatory cross-environment delivery, branching, and release standards
├── plans/                            # Architecture designs, migration plans, and long-term proposals
├── tasks/                            # Date-stamped implementation tasks, troubleshooting, and E2E test cases
├── cases/                            # Repeatable runbooks and operational cases
├── vault/                            # Vault KV, OIDC, policies, and migration guides
├── assets/                           # Screenshots, flowcharts, and metric diagrams
├── EN/                               # English documentation
├── ZH/                               # Chinese topical/historical documentation
├── daily-snapshot-manual.md          # Manual entry point for Daily Snapshot
└── resize-instance.md                # Entry point for instance resizing
```

Current UAT probe and production endpoint verification entry point: [2026-08-01 UAT E2E Test Cases](tasks/2026-08-01-uat-probes-production-endpoints.md). Other Codex agents can independently execute TC-01 through TC-09 from this document and record command outputs, run links, and conclusions back into the execution log.

Core entry points:

- [Business Domain Delivery Manifest](domains/DELIVERY-MANIFEST.md)
- [Business Domain Directory Guide](../../../../../EN/docs/open-platform/ops-toolkit/01-architecture-and-standards/domains/README.md)
- [Multi-Environment Delivery and Release Standard](standards/multi-environment-delivery-and-release-standard.md)
- [Public Homepage and App Store Review Standard](standards/public-website-review-and-homepage-standard.md)
- [Daily Snapshot Manual](daily-snapshot-manual.md)
- [Shared / UAT / PROD Multi-Cloud Environment and Release Pipeline Plan](plans/shared-uat-prod-multicloud-environment-delivery.md) (2026-09-30 draft: Daily read-only platform readiness gate, multi-cloud renderer, and acceptance gaps)
- [Instance Resizing](resize-instance.md)
- [Stripe Billing Catalog Init TL;DR](howto/stripe-billing-catalog-tldr.md)
- [UAT r2: Xray → Exporter → Billing → PostgreSQL → Accounts → Portal Change Log](tasks/2026-08-02-uat-r2-xray-billing-observability-change-log.md)
- [UAT r5: Xray → Exporter → Vector → Billing Closed-Loop Rerun](tasks/2026-08-02-uat-xray-billing-fanout-r5-rerun.md)
- [UAT Dual Xray Chain Segmented Audit and Acceptance Checklist](tasks/2026-08-02-uat-xray-billing-observability-chain-audit.md)
- [UAT r6 Chain Closeout and Release Gate](tasks/2026-08-02-uat-r6-chain-closeout.md)

## 🌟 Core Concepts and Features (Core Features)

- 🤖 **AI-Assisted Configuration Generation**: Leverages LLMs to generate migration strategies and render complex configuration files (such as cross-domain Caddy Domain cascading rewrites).
- 🌊 **Streaming Relay, Avoiding Local Archiving on Source**: Built on Linux pipes and S3, data is uploaded as it is exported and extracted as it is downloaded on the target host, avoiding filling up the source disk with local `tar` archives. The transfer itself consumes no extra source disk space (temporary space for containers and databases must still be reserved).
- 🛡️ **Dynamic Credential Delivery via Vault**: No persistent GitHub Actions Secrets or static `.env` secret files. At runtime, an OIDC JWT is exchanged for a short-lived token to read S3 AK/SK; the token is a non-renewable `batch` token that expires with its TTL.
  > Note: This refers to the **credential source** not being persisted. Some deployment steps still write rendered configuration files such as `app.env` to the target host, which is required for services to run and is outside this scope.
- ⚡ **Incremental Sync and Resumable Transfer**: Based on `aws s3 sync` incremental comparison, interrupted transfers over large files or unstable networks can resume without wasting bandwidth on retransmission.
- 📦 **Offline Docker Image Delivery**: For rate-limited pulls (e.g., DockerHub Rate Limit) or air-gapped target hosts, supports `docker save` on the source, relay via S3, and direct `docker load` on the target.

## 🔐 Vault OIDC Authentication and Policy Isolation (Vault Authentication & Policies)

To ensure strict credential isolation across environments during CI/CD deployments, we designed three parallel sets of Vault policies and OIDC JWT roles. Run `docs/tasks/vault_auth_split.sh` to bootstrap this hierarchy in Vault in one step:

| Environment (Env) | Vault Policy / JWT Role | Bound Git Ref (`bound_claims.ref`) |
| :--- | :--- | :--- |
| **SIT** | `github-actions-platform-ops-toolkit-sit` | `refs/pull/*/merge`, `refs/heads/*` (PR verification and branch dispatch) |
| **UAT** | `github-actions-platform-ops-toolkit-uat` | `refs/heads/main`, `refs/heads/release/*` (excluding PROD runs on `refs/heads/release/v*`) |
| **PROD** | `github-actions-platform-ops-toolkit-prod` | **ONLY `refs/tags/v*` or `refs/heads/release/v*`** |

All three roles enforce three additional constraints: `user_claim` uses `sub` (bound to the workload rather than the triggering username), `job_workflow_ref` is pinned to the allowlist of workflows in this repository that use Vault, and `token_no_default_policy` is paired with `batch` tokens.

> **The `job_workflow_ref` allowlist is the single most critical constraint here**: `ref` alone cannot prevent someone from adding a new workflow file to the repository to obtain a token; pinning the workflow filename blocks that. Whenever a new workflow uses these roles, you must also update the allowlist in `vault_auth_split.sh` or it will fail to mint a token.

> ⚠️ **PROD only accepts `refs/tags/v*` or `refs/heads/release/v*`**.
> `main`, other `release/*` branches, daily/UAT/SIT/prod snapshot tags, and all other sources are prohibited from entering PROD; `workflow_dispatch` environment inputs cannot override this ref allowlist.

KV paths are isolated across three tiers (shared services read-only / base credentials per-env read-only / environment business secrets per-env read-write). See [Vault KV Three-Tier Model](vault/kv_tier_model.md) and [Authentication and Policy Isolation](vault/vault_authentication_and_policy_isolation.md).

*Script path:* `bash docs/tasks/vault_auth_split.sh` (requires a Vault Admin Token in the same terminal session)

## 🛠️ Technology Stack

- **Core Orchestration Engine**: Ansible / Ansible Vault
- **Security and Identity Gateway**: HashiCorp Vault (dynamic JWT / KV2)
- **Underlying Object Storage Tunnel**: AWS S3 (or compatible MinIO / OSS / OBS)
- **CLI / Automation Foundation**: AWS CLI v2 / Shell Pipelines (`gzip` / `gunzip` stream)
- **First-Batch Out-of-the-Box Stacks**:
  - PostgreSQL (via `pg_dump` pipe)
  - Gitea Server (including seamless cutover from static archive to native S3 backend)
  - Docker Containers (hot container backup)
  - Caddy / APISIX (adaptive gateway configuration rendering)
  - QMD / OpenClaw (custom data directory hot sync)

## 📖 Directory Navigation

For detailed disaster recovery plans, system overviews, and implementation procedures, refer to:

- [Live Systems Overview](ZH/Systems-Overview/PROD/live_systems_overview.md)
- [Backup & DR Plan](ZH/BackUP/backup_dr_plan.md)
- [PostgreSQL Disaster Recovery](ZH/BackUP/postgresql_disaster_recovery.md)
- [Vault OIDC Policy & 403 Troubleshooting](ZH/BackUP/vault_oidc_policy_troubleshooting.md)
- [Site Migration Implementation History](ZH/BackUP/Site-Migration/implementation_plan.md)
- [Daily Snapshot Manual Edition](daily-snapshot-manual.md)
