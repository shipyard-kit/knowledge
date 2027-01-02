---
title: Vault KV Layout Inventory and Migration Plan
description: "Paths under kv/ were added ad hoc over time and currently lack a unified convention: some are organized by environment (sit/, uat/), some by service (gitea.svc.plus, postgresql.svc.plus), and some mix concerns (CICD holds both shared and base credentials)."
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
  - runbook
---

# Vault KV Layout Inventory and Migration Plan

Paths under `kv/` were added ad hoc over time and currently lack a unified convention: some are organized by environment (`sit/`, `uat/`), some by service (`gitea.svc.plus`, `postgresql.svc.plus`), and some mix concerns (`CICD` holds both shared credentials and base infrastructure credentials).

This document maps every existing path onto the **three-tier model** defined in [vault_authentication_and_policy_isolation.md §2](vault_authentication_and_policy_isolation.md) and outlines the migration sequence.

There is only one criterion for placing a secret in a tier: **does this secret vary by environment?**

| Tier | Criterion | Path Pattern | Access |
|---|---|---|---|
| ① Shared services | All three environments use the same value; switching environments does not change it | `kv/<name>` | Readable by all three environments, **read-only** |
| ② Base credentials | Grants the ability to control infrastructure or log in to hosts | `kv/CICD/<env>` | Each environment reads only its own |
| ③ Environment business secrets | Secrets belonging to a specific service within a specific environment | `kv/<env>/<service>` | Each environment reads/writes only its own |

---

## 1. Current Inventory and Placement

> The findings below come from a read-only Vault CLI inventory conducted on 2026-07-22 (only paths and **key names** were inspected; no secret values were read).

### `CICD` — 24 Keys Mixed Together

There are actually **24 keys**, far more than the 12 referenced by pipelines. Grouped by the three tiers:

| Key | Tier | Target Path |
|---|---|---|
| `GHCR_USERNAME` / `GHCR_TOKEN` | ① Shared services | Remains in `kv/CICD` |
| `SSH_PRIVATE_DEPLOY_KEY_B64` | ② Base credentials | `kv/CICD/{sit,uat,prod}` |
| `VULTR_API_KEY` | ② Base credentials | `kv/CICD/{sit,uat,prod}` |
| `TF_STATE_ENDPOINT/BUCKET/ACCESS_KEY/SECRET_KEY/REGION` | ② Terraform state credentials | `kv/CICD/{sit,uat,prod}/iac_state` |
| `CLOUDFLARE_DNS_API_TOKEN` | ② Recommended (**to be decided**) | DNS control is infrastructure control. Leaving it in the shared tier means the `sit` role can read a credential capable of modifying production DNS records. Splitting requires creating zone-scoped tokens in Cloudflare first. |
| `AI_WORKSPACE_AUTH_TOKEN` | **Pending confirmation** | Unknown whether it varies by environment. |
| `INTERNAL_SERVICE_TOKEN` | ⚠️ **Duplicated in 3 places** | Exists simultaneously in `CICD`, `WEB_SAAS`, and `accounts.svc.plus`. Must confirm which copy is authoritative. |

**Another 12 keys are not referenced by any of the 5 workflows in this repository**:

```
BACKUP_ENCRYPTION_PASS            CODEX_GITHUB_PERSONAL_ACCESS_TOKEN
CLOUDFLARE_ACCOUNT_ID             GPG_KEY_ID / GPG_PRIVATE_KEY
CLOUDFLARE_API_TOKEN              NPM_TOKEN / OBS_TOKEN
CLOUDFLARE_WEB_ANALYTICS_SITE_TAG SINGLE_NODE_VPS_SSH_PRIVATE_KEY
SSH_PRIVATE_DEPLOY_KEY (非 B64)   SSH_PUBLIC_DEPLOY_KEY
```

> ⚠️ **"Unreferenced" ≠ "safe to delete"**. `kv/CICD` is shared across repositories, and these keys are likely consumed by pipelines in other repositories such as `xworkspace-console`. Confirm across repositories before deleting anything; this document only notes that "this repository does not use them." `SSH_PRIVATE_DEPLOY_KEY` and `SSH_PUBLIC_DEPLOY_KEY` appear to be the plaintext/public-key counterparts of `SSH_PRIVATE_DEPLOY_KEY_B64`.

### Remaining Root Paths

| Current Path | Tier | Action | Rationale |
|---|---|---|---|
| `action-runner` | ① Shared services | Keep path, **fix key name** (see §2.2b) | Contains only a single key `TOKEN`, whereas the workflow reads `GITEA_RUNNER_TOKEN` / `GITHUB_RUNNER_TOKEN`. Runner registration tokens are shared across environments, so the path tier is correct and policies already allow it. |
| `openclaw` | ① Shared services | **Keep as is** | Already shared read-only by all three roles; policy is in place. |
| `sit/` `uat/` | ③ Environment business | **Keep as is** | Already follows the model. Contains subkeys such as `databases` and `agent-proxy`. |
| **`prod/`** | ③ Environment business | ⚠️ **Missing; must be created** | Policies already authorize `kv/data/prod/*`, yet the path does not exist—meaning the `prod` path has never actually been exercised. |
| `WEB_SAAS` | ③ Environment business | Migrate to `kv/{uat,prod}/web-saas` | Currently `uat` and `prod` **read the same record**, meaning both environments share the same database passwords. |
| `accounts.svc.plus` | ③ Environment business | Migrate to `kv/<env>/accounts` | See "Unauthorized" issue below. |
| `console.svc.plus` | ③ Environment business | Migrate to `kv/<env>/console` | Same as above. |
| `billing-service` | ③ Environment business | Migrate to `kv/<env>/billing` | Same as above. |
| `gitea.svc.plus` | ③ Environment business | Migrate to `kv/<env>/gitea` | Read **at runtime** by `roles/vhosts/gitea`. |
| `iam.svc.plus` | ③ Environment business | Migrate to `kv/<env>/iam` | Read **at runtime** by `roles/docker/zitadel`. |
| `postgresql.svc.plus` | ③ Environment business | Migrate to `kv/<env>/postgresql` | Read **at runtime** by `roles/docker/postgres`. |
| ~~`cloud`~~ | — | **Deleted** (2026-07-22) | Contained keys `aws` / `azure` / `gcp`, unreferenced by any of the 5 workflows in this repository; removed after confirming it was unused residue. |
| `github-actions/` | Out of scope | **Keep as is** | Subpaths `openclaw-multi-session-plugins` / `xworkmate-app` / `xworkmate-bridge` belong to **other repositories' CI secrets** (Android/Apple/Windows signing certificates, dedicated SSH keys, etc.), outside the `platform-ops` environment model. |
| `xworkmate/` `xworkmate-bridge/` | Out of scope | **Keep as is** | Belongs to the XWorkMate product line. |

### Parts Already Matching the Model

`kv/{sit,uat}/databases` already matches Tier ③, organized with per-service keys:

```
account_pg_password  billing_pg_password  gitea_pg_password  litellm_pg_password
rag_pg_password      vault_pg_password    zitadel_pg_password  postgres_root_password
```

**However, it duplicates the root-level service secrets**—`<env>/databases.account_pg_password` overlaps with `WEB_SAAS.ACCOUNT_DB_PASSWORD`, and `<env>/databases.gitea_pg_password` overlaps with `gitea.svc.plus.DB_PASSWORD`. During migration, treat `<env>/databases` as authoritative rather than creating another duplicate.

> ⚠️ `uat/databases` is **missing `postgres_root_password`** (present in `sit/databases`). The key sets across the two environments are inconsistent.

> Naming service paths after production domains like `*.svc.plus` inherently implies there is only one copy (the production copy). Migrating to `kv/<env>/<service>` removes environment assumptions from the name itself and expresses environment through the path prefix.

---

## 2. Four Issues Uncovered During the Inventory

### 2.1 The `prod/` Path Does Not Exist

The `prod` policy authorizes `kv/data/prod/*`, yet there is no `prod/` path under `kv/`. Combined with the tag-based authentication issue noted in [§1 role bindings](vault_authentication_and_policy_isolation.md), this shows the **entire `prod` path has never been validated end to end**. Do not assume `prod` deployments work before `prod/` is created.

### 2.2 Four Workflows Still Read Base Credentials from the `CICD` Root

`platform-ops.yaml` has been switched to `VAULT_KV_BASE`, but these have not:

| Workflow | Still Reads from Root Path |
|---|---|
| `deploy-action-runner-iac.yaml` | `SSH_PRIVATE_DEPLOY_KEY_B64`, `VULTR_API_KEY`, `TF_STATE_*` (state is read from `iac_state`) |
| `iac-pipeline-multi-cloud-account-matrix.yaml` | `TF_STATE_*` (hardcoded path, not using env variable) |
| `iac-pipeline-multi-cloud-resources-matrix.yaml` | `TF_STATE_*` (same) |
| `iac-pipeline-multi-cloud-landingzone-baseline.yaml` | `TF_STATE_*` (same) |

**All 4 workflows must be updated before migration Step 4 (removing base credentials from the root path)**; otherwise they will silently read empty values—because `vault-action` has `ignoreNotFound` enabled, a missing path produces an empty string with no error.

### 2.2b Key Name Mismatch in `action-runner` — Workflow Reads Empty Values

`deploy-action-runner-iac.yaml` reads `GITEA_RUNNER_TOKEN` and `GITHUB_RUNNER_TOKEN`, while `kv/action-runner` contains **only a single key `TOKEN`**.

With `ignoreNotFound` enabled in `vault-action`, missing keys do not raise an error, so both variables receive **empty strings**—runner registration runs with an empty token. This is the same class of silent failure as the web-saas false-green incident: **not an authentication error, but continuing onward with an empty value**.

Confirm which runner `TOKEN` belongs to (or whether both runners share one value), then align the key names.

### 2.3 Six Service Paths Are Not Authorized by Any Policy

`accounts.svc.plus`, `console.svc.plus`, `billing-service`, `gitea.svc.plus`, `iam.svc.plus`, and `postgresql.svc.plus` are not covered by any policy. Three of them are indeed queried **at runtime** by Ansible roles (`roles/vhosts/gitea`, `roles/docker/zitadel`, and `roles/docker/postgres` issue direct requests to `{{ vault_addr }}/v1/kv/data/<name>`).

### 2.4 The Ansible Runtime Vault Path Was Never Wired Up

`exportToken: true` is **set only in the `provision` job**. In all 14 other places, `VAULT_TOKEN: ${{ steps.vault.outputs.vault_token }}` evaluates to an **empty string**. Even a comment inside `platform-ops.yaml` (under `deploy_web_saas`) acknowledges that "this path is not wired up yet."

Consequently, §2.3 does not surface as `403` today; instead, **Vault lookups in those roles simply never take effect**, and each role falls back to environment variables or auto-generation. **Before fixing authorization for §2.3, decide whether this runtime path should be enabled at all**—if yes, add those service paths to the policies simultaneously; if not, pass those values explicitly via environment variables from the deployment layer (as `web-saas` already does for `ACCOUNT_DB_PASSWORD`).

---

## 3. Target Layout

```
kv/
├── CICD                    ① 公共服务：GHCR_USERNAME / GHCR_TOKEN
│   ├── sit                 ② provider/主机凭据：VULTR_API_KEY / SSH_PRIVATE_DEPLOY_KEY_B64
│   │   └── iac_state       ② Terraform state 凭据：TF_STATE_*
│   ├── uat                 ②
│   └── prod                ②
├── openclaw                ① 公共服务
├── action-runner           ① 公共服务：TOKEN (键名待修, 见 §2.2b)
├── sit/                    ③ 环境业务
│   ├── databases
│   ├── agent-proxy
│   ├── web-saas
│   └── <service>...
├── uat/                    ③ 同上
├── prod/                   ③ 同上（待创建）
├── xworkmate/              域外，不动
└── xworkmate-bridge/       域外，不动
```

In KV v2, `kv/CICD` and `kv/CICD/<env>` are **two independent secrets**—a path can simultaneously hold a secret itself and act as a prefix for child paths—so the hierarchy above works directly without renaming.

---

## 4. Migration Sequence

Every step is reversible, and pipelines should remain functional after each step completes.

1. **Create `kv/CICD/{sit,uat,prod}`** and populate each environment's `VULTR_API_KEY` and `SSH_PRIVATE_DEPLOY_KEY_B64`; also create `kv/CICD/{sit,uat,prod}/iac_state` with `TF_STATE_*`.
   > Initially you can copy the existing single set of credentials to all three paths to get the chain running, but be aware: **paths are isolated while credentials are still reused**. True isolation gains take effect only after each environment receives distinct Vultr keys and SSH key pairs.
2. **Apply the policies** (run `vault_auth_split.sh`). At this point both old and new paths remain readable, so pipelines are unaffected.
3. **Merge the workflow changes**: `platform-ops.yaml` is already switched to `VAULT_KV_BASE`; **update the remaining 4 workflows listed in §2.2**.
4. **Create `prod/`** and populate production business secrets.
5. **Split `WEB_SAAS`** → `kv/{uat,prod}/web-saas` so the two environments no longer share database passwords, and update `VAULT_KV_WEB_SAAS` in tandem.
6. **Decide on the runtime path in §2.4**, then handle the 6 service paths accordingly (either migrate + authorize in policy, or switch to explicit environment variable injection).
7. **Finally**, remove the migrated base credentials from the `kv/CICD` root, leaving only shared service keys such as GHCR.

> ⚠️ Step 7 is the only irreversible step. Do not execute it until all 4 workflows in §2.2 have been updated and verified with at least one successful run each.

---

## 5. Four Items Requiring Confirmation

1. Should **`CLOUDFLARE_DNS_API_TOKEN`** be split per environment? Splitting requires first creating zone-scoped tokens in Cloudflare. Otherwise `sit` can read a credential capable of altering production DNS records.
2. Does **`TOKEN` in `action-runner`** (§2.2b) belong to the Gitea runner, the GitHub runner, or both? Today both variables receive empty strings.
3. Does **`AI_WORKSPACE_AUTH_TOKEN`** vary by environment? And among the three copies of **`INTERNAL_SERVICE_TOKEN`**, which one is authoritative?
4. Should the **Ansible runtime Vault path** (§2.4) be enabled? This determines whether the 6 service paths are authorized in Vault policies or passed explicitly via deployment-time environment variables.

## 6. Inventory Methodology

All paths and key names in this document come from a read-only Vault CLI inventory conducted on 2026-07-22 (`vault kv list`, plus `vault kv get` inspecting `keys` only). **No secret values were read or recorded.** References were determined by exact key-name matching across the 5 workflows in this repository that use `vault-action`.

The keys in `billing-service` distinguish environments using `PROD_` / `SANDBOX_` prefixes (`PROD_STRIPE_SECRET_KEY` / `SANDBOX_STRIPE_SECRET_KEY`)—a textbook anti-pattern of **encoding environment in key-name prefixes instead of path hierarchy**. After migrating to `kv/<env>/billing`, those prefixes should be dropped so the path carries the environment dimension.
