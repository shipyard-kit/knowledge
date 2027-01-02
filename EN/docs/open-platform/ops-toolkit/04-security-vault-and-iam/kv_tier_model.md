---
title: "Vault KV Three-Tier Model (Specification)"
description: "This document is the normative definition of the kv/ layout: before adding any new secret, consult this guide to determine which tier it belongs to."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
---

# Vault KV Three-Tier Model (Specification)

This document is the **normative definition** of the `kv/` layout: before adding any new secret, consult this guide to determine which tier it belongs to.

For current inventory and concrete migration tasks, see [kv_layout_and_migration.md](kv_layout_and_migration.md);
for role bindings and policy generation, see [vault_authentication_and_policy_isolation.md](vault_authentication_and_policy_isolation.md).

---

## 1. Tier Table

| Tier | Path | sit | uat | prod | Permissions |
|---|---|---|---|---|---|
| **① Shared Services** | `kv/data/CICD` (GHCR), `kv/data/openclaw`, `kv/data/action-runner` | ✅ | ✅ | ✅ | **Read-only, immutable** |
| **② Base Credentials** | `kv/data/CICD/<env>` + `kv/data/CICD/<env>/iac_state` | `sit` only | `uat` only | `prod` only | **Read-only** |
| **③ Environment App Secrets** | `kv/data/<env>/*` | `sit` only | `uat` only | `prod` only | Read/write (no `delete` on prod) |

## 2. Classification Criteria

Ask these three questions in order; the first "yes" determines the tier:

1. **Does it grant the ability to "control infrastructure" or "log into hosts"?**
   → **② Base Credentials**. Cloud account API keys, Terraform state backend credentials, SSH deploy private keys, and (TBD) DNS API tokens all belong to this tier. These are actual privilege-escalation vectors and must be isolated per environment: a compromised `sit` environment must never obtain `prod`'s cloud account or host private keys.

2. **Does its value change across environments?**
   → If yes, **③ Environment App Secrets**; if no, **① Shared Services**.

3. Everything else goes into ③. **Default to isolation; sharing requires justification** — placing a secret into ① requires clearly explaining *why sharing a single copy across all three environments is correct*, rather than "we only have one right now anyway."

### Typical Examples

| Secret | Tier | Rationale |
|---|---|---|
| `GHCR_USERNAME` / `GHCR_TOKEN` | ① | All three environments pull the same batch of images; there is no environment dimension. |
| `VULTR_API_KEY` | ② | Can create or destroy arbitrary hosts. |
| `TF_STATE_*` | ② `iac_state` | Accesses the corresponding state prefix through the environment-level S3-compatible backend. |
| `SSH_PRIVATE_DEPLOY_KEY_B64` | ② | Can log into target hosts. |
| `POSTGRES_ROOT_PASSWORD` | ③ | Each environment has its own database. |
| `xray_uuid` | ③ | Already located under `kv/<env>/agent-proxy`, correct. |

## 3. Invariants

Tiering is not just a documentation convention — it is an **executable assertion**. The following 7 invariants are verified by
[`scripts/vault/vault_layout_verify.py`](../../scripts/vault/vault_layout_verify.py):

1. All three roles can read all paths in ①.
2. Paths in ① have **no** `create` / `update` / `delete` / `patch` / `sudo` permissions — shared assets must not be modified by any single environment's pipeline.
3. Each role can read **its own** `kv/data/CICD/<env>` and `kv/data/CICD/<env>/iac_state`.
4. Paths in ② are likewise read-only. Pipelines **consume** credentials; they do not **rotate** them.
5. No role's policy contains any other environment's `kv/data/CICD/<other>`.
6. **Wildcard `kv/data/CICD/*` is prohibited** — it breaks invariant #5 in one stroke.
7. `prod` has no `delete` permission on either `kv/data/prod/*` or `kv/metadata/prod/*`.
   (`delete` on `kv/metadata` **permanently destroys all versions of a secret**, which is far more dangerous than soft deletion on `kv/data`.)

```bash
./scripts/vault/vault_layout_verify.py    # 退出码 0 = 全过, 1 = 有失败, 可做 CI 门禁
```

### Why ① and ② Can Coexist

In KV v2, `kv/data/CICD` and `kv/data/CICD/<env>` are **two distinct secrets** — a path can simultaneously be a secret itself and a prefix for subpaths. In Vault policy, `path "kv/data/CICD"` **matches only the exact root path and does not match subpaths** (matching subpaths requires `kv/data/CICD/*`).

Therefore "shared read of the root path + exclusive read of one's own subpath" holds strictly without renaming or changing mounts. Invariant #6 is precisely what guards this premise.

---

## 4. Scripts

| Script | Purpose | Writes to Vault |
|---|---|---|
| [`scripts/backup/vault_backup_to_keychain.sh`](../../scripts/backup/vault_backup_to_keychain.sh) | Full export → macOS Keychain, read-back sha256 verification | No (read-only) |
| [`scripts/vault/vault_layout_verify.py`](../../scripts/vault/vault_layout_verify.py) | Verifies the 7 invariants above | No (read-only) |
| [`scripts/vault/vault_migrate_base_credentials.sh`](../../scripts/vault/vault_migrate_base_credentials.sh) | Migration step 1: provider/host creds → `kv/CICD/<env>`, state creds → `kv/CICD/<env>/iac_state` | Yes (add only, no delete) |
| [`docs/tasks/vault_auth_split.sh`](../tasks/vault_auth_split.sh) | Generates policies and JWT roles | Yes |

### Execution Order

```bash
# 0. 先备份 —— 后面每一步都改 Vault
./scripts/backup/vault_backup_to_keychain.sh

# 1. 基础凭据落到各环境路径 (先看要做什么)
./scripts/vault/vault_migrate_base_credentials.sh --dry-run
./scripts/vault/vault_migrate_base_credentials.sh

# 2. 应用 policy 与 role
./docs/tasks/vault_auth_split.sh

# 3. 校验分层不变式
./scripts/vault/vault_layout_verify.py
```

Two safety properties of the migration script deserve special mention:

- **No overwrite.** Keys that already exist at the target path are skipped by default. So once you later rotate an environment to **independent credentials**, re-running the script will not revert it to the shared copy. Use `--force` only when intentionally overwriting.
- **No delete.** Removing migrated keys from the root path is the final step of migration and carries a completely different risk level (see [kv_layout_and_migration.md §2.2](kv_layout_and_migration.md): 4 workflows still read from the root path), so it is intentionally excluded from this script.

---

## 5. What Is Not Yet True

Tiering describes the **target state**. The following items are not yet achieved — do not assume they are done:

- **`kv/CICD/{sit,uat,prod}` and their `iac_state` subpaths have not yet been created**; credentials still live at the root path.
- **`prod/` does not exist**; Tier ③ is empty in `prod`.
- **All three environments still share the same copy of credentials.** Running the step 1 script merely copies the same value into three places — **paths are isolated, credentials are still reused**. Real isolation benefits take effect only after each environment is rotated to independent Vultr keys and SSH key pairs. Until then, ② "per-environment isolation" is structurally in place, not yet delivering security separation.
- **`kv/data/WEB_SAAS`** is still shared-read by `uat` and `prod`, meaning both environments share the same database password. It belongs to Tier ③ and should migrate to `kv/data/<env>/web-saas`.
