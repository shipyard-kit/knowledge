---
title: Vault Authentication and Policy Isolation
description: This document details the multi-environment (sit, uat, prod) isolation strategy used by platform-ops-toolkit when authenticating to Vault via GitHub OIDC JWT.
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
---

# Vault Authentication and Policy Isolation

This document details the multi-environment (`sit`, `uat`, `prod`) isolation strategy used by `platform-ops-toolkit` when authenticating to Vault via GitHub OIDC JWT.

## Architecture Principles

The platform enforces a strict "isolate by environment" authentication model. Across both Vault Policies and GitHub OIDC JWT Roles, permissions for different environments never overlap.

During pipeline execution, persistent GitHub Actions Secrets are never used to store sensitive values. All runtime deployment credentials are dynamically fetched from the corresponding environment's Vault KV path after authenticating via **GitHub OIDC → Vault JWT**.

---

## 1. Environment-to-Role Mapping Strategy

To safeguard sensitive environments (especially `prod`), Vault defines distinct JWT Roles. Using Vault's `bound_claims` feature, each role strictly restricts credential exchange to GitHub Actions runs whose Git `ref` (branch or tag) matches a specific pattern or allowlist.

| Target Environment (Env) | Vault JWT Role Name | Allowed Git Branch / Tag (`bound_claims` / `ref`) | Purpose |
| --- | --- | --- | --- |
| **`sit`** | `github-actions-platform-ops-toolkit-sit` | **`refs/pull/*/merge`**, **`refs/heads/*`** | Pull Request verification and branch-initiated `workflow_dispatch`. The ref pattern remains broad; actual tightening comes from the `job_workflow_ref` allowlist. |
| **`uat`** | `github-actions-platform-ops-toolkit-uat` | **`refs/heads/main`**, **`refs/heads/release/*`** (see production exception below) | Pushes to `main` and non-`release/v*` `release/*` branches route to UAT. |
| **`prod`** | `github-actions-platform-ops-toolkit-prod` | **`refs/tags/v*` or `refs/heads/release/v*` only** | Controlled official tags or protected release branches. |
| **`prod` release authoring** | `github-actions-platform-ops-toolkit-prod-release` | **`refs/heads/main` + `daily-main-snapshot.yaml` only** | May only re-tag an already validated immutable `v*` or `uat-daily-build-*` source tag as a new `v*` release tag. |
| **`TLS rotation`** | `github-actions-platform-ops-toolkit-tls-rotation` | **`refs/heads/main` + `cron-rotate-domain-tls-certs.yaml` only** | Reads only Cloudflare DNS credentials and writes only `kv/CICD/domains/*`; inherits no general PROD privileges. |

The ref allowlist for the general `prod` role is strict and closed: any ref outside `refs/tags/v*` and `refs/heads/release/v*` must be rejected. `main` can run Daily Main Snapshot only through the dedicated release-authoring role and cannot serve as an artifact source; non-`release/v*` branches, `daily-build-*`, `uat-daily-build-*`, `sit-*`, `snapshot-*`, `prod-*`, and other tags/branches must not pass the general production role.

> **Note**: In the `platform-ops.yaml` pipeline, the role name is computed dynamically from the environment variable:  
> `VAULT_ROLE: github-actions-platform-ops-toolkit-${{ env.DEPLOY_ENV }}`

### 1.1 Three Universal Hardening Controls (2026-07-22)

All roles uniformly enforce:

| Setting | Value | Rationale |
| --- | --- | --- |
| `user_claim` | `sub` | Binds identity to the workload (repo+ref+workflow) rather than the triggering GitHub username (`actor`). |
| `job_workflow_ref` | Allowlist of the 6 workflow files in this repository (trailing `@*` permits any ref, including protected `resize-instance.yaml`) | **Adding a new workflow to the repository cannot exchange for any role.** Outside of `ref`, this is the single most critical constraint. |
| `token_no_default_policy` | `true` | Does not attach the `default` policy; enforces least privilege. |
| `token_type` / `token_ttl` | `batch` / `20m` | A deployment takes well under an hour; batch tokens are non-renewable. |

> ⚠️ **Behavioral Constraint**: The general `prod` role can be triggered only by `refs/tags/v*` or `refs/heads/release/v*`. The dedicated `prod-release` role is the sole exception, granted exclusively to `daily-main-snapshot.yaml@refs/heads/main` for cutting new release tags; workflow inputs, tag names, or script heuristics must never widen this scope.

Certificate rotation is another controlled exception: it uses the dedicated `tls-rotation` role, pinned exactly to the certificate rotation workflow on `main`, and its policy allows only reading `kv/data/CICD` and updating `kv/data/CICD/domains/*`.
>
> Removed dead role: `github-actions-platform-ops-toolkit-prod-tags` was never requested by any workflow; its responsibilities have been merged into `-prod`.

---

## 2. Vault Policy Data-Path Isolation

Beyond trigger-source isolation at the Role layer, the Vault Policy attached to each role strictly isolates the KV data paths that role can read or write.

Paths are organized into **three tiers**: shared services (read-only for all environments), base credentials (split by environment, read-only for the owning environment), and environment-specific business secrets (read/write for the owning environment).

| Tier | KV Path | sit | uat | prod | Access |
| --- | --- | --- | --- | --- | --- |
| **① Shared services** | `kv/data/CICD` (GHCR pull credentials)<br>`kv/data/openclaw`<br>`kv/data/action-runner` | ✅ | ✅ | ✅ | **Read-only; immutable** |
| **② Base credentials** | `kv/data/CICD/<env>` (provider/host credentials) + `kv/data/CICD/<env>/iac_state` (`TF_STATE_*`) | `sit` only | `uat` only | `prod` only | **Read-only** |
| **③ Environment business secrets** | `kv/data/<env>/*` | `sit` only | `uat` only | `prod` only | Read/write (no `delete` on `prod`) |
| Business (pending split) | `kv/data/WEB_SAAS` | ❌ | ✅ | ✅ | Read-only |

### 2.1 Rationale for the Three Tiers

**① Shared services** — GHCR pulls the same set of images across environments; there is no environment dimension here. Splitting them into three copies would only create three copies to rotate in lockstep with zero isolation benefit. This tier grants **only `read` and no role may write**: shared assets must never be mutated by a single environment's pipeline.

**② Base credentials must be split by environment** — Provider/host credentials and `TF_STATE_*` are isolated per environment because they grant the ability to control infrastructure or access state, making them the actual vector for privilege escalation. A compromised `sit` run must never obtain `prod` cloud accounts, state, or host private keys. This tier also grants **only `read`**—pipelines consume credentials; they do not rotate them.

> **KV v2 Path Semantics**: `kv/data/CICD` and `kv/data/CICD/<env>` are two **independent secrets** (a path can be both a secret itself and a prefix for child paths). In a policy, `path "kv/data/CICD"` **matches only the exact root path, not child paths** (matching child paths requires `kv/data/CICD/*`). Therefore "shared read on the root + own-env read on the child path" holds strictly, and environments cannot read one another's base credentials.

Claim binding and path isolation are **two independent lines of defense**: binding (`job_workflow_ref` allowlist + per-role `ref`) decides *who can obtain a token*, while paths decide *what that token can see*.

> ⚠️ **Open Issue**: `kv/data/WEB_SAAS` is read by both `uat` and `prod` and contains `POSTGRES_ROOT_PASSWORD` and `ACCOUNT_DB_PASSWORD`—meaning both environments share the same database passwords. Database passwords belong to Tier ③ (environment-specific business secrets), not shared services, and should be split into `kv/data/<env>/web-saas`.

> 📋 For the **item-by-item placement and migration plan** of existing root paths under `kv/`, see [kv_layout_and_migration.md](kv_layout_and_migration.md)—covering uncovered issues including missing `prod/`, 4 workflows still reading base credentials from the root path, and 7 unauthorized service paths.

### 2.2 Migration Order (Important)

Moving base credentials from the root path to `kv/data/CICD/<env>` must happen in sequence; otherwise pipelines will read empty values:

1. **Write data first**: Populate provider/host credentials in `kv/CICD/{sit,uat,prod}` and `TF_STATE_*` in `kv/CICD/{sit,uat,prod}/iac_state` for each environment.
2. Apply this policy (run `vault_auth_split.sh`).
3. Merge the `VAULT_KV_BASE` updates on the workflow side.
4. **Finally**, remove the migrated base credentials from the `kv/CICD` root, retaining only shared service keys such as GHCR.

> Step 1 can initially duplicate the existing single set of credentials across all three paths to get the chain working, but **true isolation benefits apply only once each environment gets its own distinct credentials** (separate Vultr API keys and separate SSH key pairs). Until then, paths are isolated while credentials remain shared.

> ⚠️ **Additional Security Constraints**:
> 1. The policy attached to the `sit` role must never grant read or write access to `kv/data/uat/*` or `kv/data/prod/*`.
> 2. The `prod` policy **strips the `delete` capability**, allowing only `create`/`read`/`update`. Note that `delete` on `kv/metadata/*` **permanently destroys all versions of a secret**, so `prod` metadata access is likewise restricted to `list`/`read`.

---

## 3. Automated Initialization and Deployment Practice

None of the environment Roles or Policies should be configured manually in the Vault UI. An automated, idempotent initialization Bash script is provided.

When deploying `platform-ops-toolkit` for the first time or performing a full policy refresh, run the initialization script using a Vault Admin Token:

```bash
# 位于 platform-ops-toolkit 项目根目录中
chmod +x docs/tasks/vault_auth_split.sh
./docs/tasks/vault_auth_split.sh
```

Once the script completes, the three isolated Policies, Roles, and binding rules take effect immediately in Vault to secure downstream pipeline runs.
