---
title: "PROD to UAT Accounts Data One-Way Incremental Migration Plan and Operations Guide"
description: "Historical plan (superseded after 2026-10-04 by the unified entry point): legacy migration/rollback/Akamai Actions names and hard restore examples are no longer executable. The current entry point is environment-data-operations.yml; only explicit UAT legacy_import may perform a one-time..."
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - operations
  - runbook
---

# PROD to UAT Accounts Data One-Way Incremental Migration Plan and Operations Guide

> Historical plan (superseded after 2026-10-04 by the unified entry point): legacy migration/rollback/Akamai Actions names and hard restore examples are no longer executable.
> The current entry point is `environment-data-operations.yml`; only explicit UAT `legacy_import` may perform a one-time PROD→UAT import.
> Routine releases do not copy data, and automatic destructive restores are prohibited. See `docs/data_migration/environment-data-operations.md` for execution boundaries and unregistered capabilities.

This document records the one-way incremental migration plan, safeguard design, and step-by-step execution procedure from the PROD environment to the UAT environment specifically for the `accounts` account-center module.

---

## 1. Architecture and Migration Scope

- **Source Environment (PROD Source)**:
  - Host: `web-saas` node (`groups: [web_saas, debian, database]`), public site `console.svc.plus`
  - Database endpoint: **`postgresql-saas.svc.plus:5432`**
    (`service_domains` in IaC `vultr-vps/config/resources/prod/web-saas.yaml`)
  - Container name: **`web-saas-postgresql`** (consistent value across playbooks `roles/readonly_ssh_user/defaults/main.yml`
    and `initialize-web-saas-schemas.yml`)
  - Database/Owner: `account` / `account_user`
- **Target Environment (UAT Target)**:
  - Host: same-topology UAT `web-saas` node, public sites `console-uat.onwalk.net` / `accounts-uat.onwalk.net`
  - Database endpoint: **`postgresql-saas-uat.onwalk.net:5432`**
    (`service_domains` in `resources/uat/web-saas.yaml`)
  - Database/Owner: `account` / `account_user`

> **Do not treat `agent-proxy.onwalk.net` as a database endpoint.** Both CMDB and IaC show its
> `groups` as `[agent_proxy, debian]` — **there is no `database`**, and `service_domains` contains only
> `agent-proxy.<base>`. That host has no PostgreSQL instance at all.
>
> Likewise, `postgresql-platform.<base>` is the service domain of the **infra-platform host**
> (`resources/prod/infra-platform.yaml`), not the accounts database of the web-saas stack,
> and not a container name. The accounts database has always lived in the `web-saas-postgresql` container on the web-saas node.
- **Migration Scope**:
  - **Migrate only the `accounts` module** data (including `users`, `identities`, `sessions`, etc.).
  - Use the built-in `migratectl` CLI tool provided by the `accounts` service.

### 1.1 UUID Semantic Conventions

- `users.uuid` is an internal immutable account identity identifier, used only for internal Accounts relationships; it is not used as a proxy credential and is not exposed to users.
- `users.proxy_uuid` is a rotatable proxy credential. Portal QR codes, Accounts Agent pushes to Xray, runtime Xray clients, and the account overview all use it consistently.
- PROD→UAT migrations must use `--regenerate-user-uuids`: preserve `proxy_uuid` from the snapshot, assign a new `users.uuid` to target users, and rewrite dependent relational data referencing `users.uuid` within the same transaction.

---

## 2. Four-Layer Safeguard Design (Anti-Foolishness)

To strictly prevent data from the UAT test environment from overwriting or writing back into the PROD production environment, the following four safeguard barriers are enforced:

| Safeguard Layer | Defense Mechanism | Effect |
| :--- | :--- | :--- |
| **1. PROD DB Engine-Level Read-Only** | PostgreSQL role configured with `NOSUPERUSER NOCREATEDB NOCREATEROLE` and granted only `SELECT, USAGE` privileges | Any `INSERT/UPDATE/DELETE` is rejected directly by the Postgres engine (`permission denied`) |
| **2. Linux Account Privilege Isolation** | Linux `readonly` account is not added to `sudo`, `wheel`, `docker`, or any privileged group | Cannot modify containers or system configuration via `docker exec` or host filesystem operations |
| **3. CLI Script Circuit Breaker** | `accounts_data_migration.sh` enforces hard-coded string assertions | If `MIGRATION_TARGET_DSN` contains the PROD domain (`svc.plus`), does not contain the UAT domain (`onwalk.net` / loopback), or equals the source DSN, the script exits with `exit 1` **before touching any database** |
| **4. Vault JWT Credential Isolation** | The PROD Vault Role only decrypts the read-only account password in CI/CD | The migration pipeline cannot obtain the write-admin password for the PROD database |

---

## 3. PROD Read-Only User Configuration Plan (Playbook)

On the PROD `web-saas` node (the one hosting `console.svc.plus` / `postgresql-saas.svc.plus`),
deploy automatically via `playbooks/roles/readonly_ssh_user`:

### 3.1 Playbook File Locations
- Playbook: `playbooks/create_readonly_ssh_user.yml` (`hosts: all`; target host specified with `--limit`)
- Ansible Role: `playbooks/roles/readonly_ssh_user`

### 3.2 Variables and Configuration Notes
All variables for this playbook are read from **environment variables** (see the `vars:` block at the top of the file), rather than hard-coded role vars inside the play:

```bash
READONLY_SSH_USER_NAME=readonly \
READONLY_SSH_USER_PUBLIC_KEY="$(cat ~/.ssh/readonly.pub)" \
READONLY_SSH_MANAGE_POSTGRESQL=true \
READONLY_SSH_POSTGRES_CONTAINER=web-saas-postgresql \
READONLY_SSH_POSTGRES_DATABASES=account \
READONLY_SSH_POSTGRES_DEFAULT_PRIVILEGE_OWNERS=account_user \
READONLY_SSH_POSTGRES_PASSWORD="<从 Vault 取>" \
  ansible-playbook -i ../cmdb/inventory.ini create_readonly_ssh_user.yml \
    --limit <PROD web-saas 主机>
```

Watch out for a few common mistakes:

- The environment variable is `READONLY_SSH_POSTGRES_CONTAINER`, **not** `..._POSTGRESQL_CONTAINER_NAME`.
- The default value of `READONLY_SSH_POSTGRES_DATABASES` is the full list
  `account,gitea,litellm,rag,vault_storage,zitadel,postgres` — when performing only an accounts migration,
  explicitly narrow it to `account` to avoid granting the read-only account unnecessary access to unrelated databases.
- PostgreSQL integration is opt-in (`READONLY_SSH_MANAGE_POSTGRESQL`), and the DB password must be supplied via Vault/Ansible
  variables (`READONLY_SSH_POSTGRES_PASSWORD`); it **must not** share the same source as the SSH key.
- Use the hostname from the CMDB for `--limit`, not a service domain name.

---

## 4. Accounts One-Way Migration Execution Flow (`migratectl`)

### 4.1 Export PROD Snapshot (Export)
On an environment or runner that has the `migratectl` tool and can reach the PROD read-only DB:
```bash
migratectl export \
  --dsn "postgres://readonly:<PROD_READONLY_PASSWORD>@postgresql-saas.svc.plus:5432/account?sslmode=require" \
  --output /tmp/account-prod-snapshot.yaml
```

### 4.2 UAT Incremental Merge Dry-Run Preview
Before importing into UAT, run `--dry-run` to preview changes (without actually writing to the database):
```bash
migratectl import \
  --dsn "postgres://account_user:<UAT_PG_PASSWORD>@postgresql-saas-uat.onwalk.net:5432/account" \
  --file /tmp/account-prod-snapshot.yaml \
  --regenerate-user-uuids \
  --dry-run \
  --merge \
  --merge-strategy timestamp
```

### 4.3 UAT Formal Incremental Merge (Apply Import & Merge)
After confirming the dry-run output is correct, perform the formal import:
```bash
migratectl import \
  --dsn "postgres://account_user:<UAT_PG_PASSWORD>@postgresql-saas-uat.onwalk.net:5432/account" \
  --file /tmp/account-prod-snapshot.yaml \
  --regenerate-user-uuids \
  --merge \
  --merge-strategy timestamp
```

---

## 5. CI/CD Pipeline Integration and Safeguard Script

### 5.1 Safeguard Execution Script
- Script location: `platform-ops-toolkit/.github/scripts/data-migration/accounts_data_migration.sh`
- Functions:
  1. Accepts `MIGRATION_SOURCE_DSN` and `MIGRATION_TARGET_DSN`.
  2. Runs DSN direction assertions (target is not PROD, target is UAT, source and target differ).
  3. Executes `migratectl export` -> `import --regenerate-user-uuids --dry-run` -> `import --regenerate-user-uuids --merge` -> **convergence check**.
  4. Snapshots contain password hashes and session tokens; `trap ... EXIT` guarantees cleanup on every failure path.
  5. All DSN passwords in logs are masked/redacted.

### 5.2 Step 4 Convergence Check (Did the Migration Really Take Effect?)
After `--merge`, the script runs `--dry-run` once more with the **same snapshot** and asserts that all three tables report `inserted=0`.
If any table still shows inserts, it means rows from PROD did not land in UAT, and the script exits with `exit 1`.
This is the only automated defense against a "pipeline turned green but data never landed" outcome (can be skipped with `SKIP_VERIFY=true`).

### 5.3 GitHub Actions Integration
Workflow: `.github/workflows/data-migration.yaml`, job `accounts_data_migration` (`migration_scope=accounts`).

| Input | Default | Description |
| :--- | :--- | :--- |
| `migration_scope` | `accounts` | `accounts` = the `migratectl` accounts migration described here; `site` = domain-driven full-site migration |
| `accounts_dry_run` | `true` | Defaults to preview only and never writes to the target DB; must be explicitly set to `false` for a formal merge |
| `accounts_ref` | `main` | `accounts` repository ref used to build `migratectl` |
| `vault_env_path` | — | Determines the Vault role and KV path; select `uat` for PROD→UAT migration |

Vault KV (**both DSNs are stored under the target environment path**):

```
kv/data/<env>/accounts-migration
  MIGRATION_SOURCE_DSN   postgres://readonly:<PW>@postgresql-saas.svc.plus:5432/account?sslmode=require
  MIGRATION_TARGET_DSN   postgres://account_user:<PW>@postgresql-saas-uat.onwalk.net:5432/account
```

Placing the PROD-side credential under the UAT path is intentional: it is a `SELECT`-only `readonly` role (Safeguard Layer 4),
allowing a single environment-scoped Vault role to complete the migration **without** granting read access to `kv/data/prod/*`.
`data-migration_accounts_assert-credentials.sh` asserts that the source DSN must use the `readonly` user,
so a write-privileged PROD admin credential can never appear in this pipeline.

> **Prerequisite**: The Vault role's `job_workflow_ref` allowlist (`ALLOWED_WORKFLOWS` in `docs/tasks/vault_auth_split.sh`)
> must include `data-migration.yaml@*`; otherwise token exchange fails with
> `claim "job_workflow_ref" does not match any associated bound claim values`.
> After updating the allowlist, someone holding a Vault admin token must re-run `vault_auth_split.sh` for it to take effect.

### 5.4 One Single `migratectl` Binary Must Serve Both Ends
`metadata.schemaHash` in the snapshot is computed from the **`schema.sql` embedded in the binary** (`Hash()` in `sql/embed.go`),
and `import` verifies that it matches its own hash. Therefore export and import must use the **exact same** `migratectl` binary;
using different versions of `migratectl` from the PROD and UAT containers directly fails with `snapshot schema hash mismatch`.
In CI, `data-migration_accounts_build-migratectl.sh` builds it once for both steps.

---

## 6. Verification and Audit Record

### 6.1 Automated Verification Scripts
| Script | Dependencies | Coverage |
| :--- | :--- | :--- |
| `.github/scripts/tests/accounts_data_migration_safeguard_test.sh` | None (stubs `migratectl`) | 10 DSN assertions for Safeguard Layer 3 |
| `.github/scripts/tests/accounts_data_migration_e2e.sh` | docker + go | Full Section 4 workflow against two disposable PostgreSQL containers, 31 assertions |

```bash
# 防呆断言（秒级，CI 每次都跑）
.github/scripts/tests/accounts_data_migration_safeguard_test.sh

# 端到端（本地，需 docker）
ACCOUNTS_REPO=/path/to/ai-workspace-service/accounts \
  .github/scripts/tests/accounts_data_migration_e2e.sh
```

### 6.2 Verified Items (2026-08-15, Local Dual-Container Drill, 42/42 Passed)
- [x] PROD read-only DB SQL `INSERT/UPDATE/DELETE` all return `permission denied`
- [x] `migratectl export` succeeds with the read-only DSN; snapshot is `version: v1` with `schemaHash` and `0600` permissions
- [x] `migratectl import --dry-run` executes inside a transaction and rolls back; zero row-count change across all three UAT tables
- [x] Formal import with `--merge --merge-strategy timestamp` lands all `users`/`identities`/`sessions`
- [x] PROD `proxy_uuid` is preserved as-is; target `users.uuid` is regenerated and no longer equals `proxy_uuid`
- [x] Existing target users with old `users.uuid` are rekeyed within the transaction; `identities`/`sessions` and other foreign-key references follow the new UUID
- [x] Replaying the same snapshot is idempotent and produces no duplicate rows
- [x] On conflict, the UAT row with the newer `updated_at` is retained, reflected as `Conflicts skipped` in the report
- [x] UAT-only data is not deleted by the merge
- [x] On failure paths, the snapshot is cleaned up by `trap` and plaintext passwords never appear in logs

### 6.3 Pending Real-Environment Verification
- [ ] PROD read-only SSH login and write-permission block test (requires `create_readonly_ssh_user.yml` deployed to the PROD web-saas node)
- [ ] Network reachability from the runner to `postgresql-saas.svc.plus:5432` and `postgresql-saas-uat.onwalk.net:5432`
      (if unreachable over the public internet, set `runner_type` to `self-hosted`)
- [ ] Both DSN keys written to Vault `kv/data/uat/accounts-migration`
- [ ] `vault_auth_split.sh` re-run after allowlist update so `data-migration.yaml` can obtain a token
- [ ] One real pipeline dry-run with `accounts_dry_run=true`
- [ ] One formal incremental merge with `accounts_dry_run=false`

---

## 7. Future Plan: Domain-Driven Full-Site Migration

Section 4 of this document covers the minimal-data **accounts-module-only** migration and is the core path. Running alongside it is
`migration_scope=site` in `data-migration.yaml` — a business-agnostic, domain-driven full-site migration
(`make migrate DOMAIN=... → scripts/run_toolkit.py → Ansible playbooks`, for domains
`ai-workspace` / `web-saas` / `infra-platform` / `agent-proxy`).

The data planes of the two paths are completely different and should not be coupled: `accounts` performs a logical-layer incremental merge via `migratectl`,
while `site` performs a host/container/volume-layer full-site move.

**The `site` path is currently unavailable.** Before onboarding it, at least the following must be fixed:

1. `working-directory: platform-ops-toolkit` on the `Run Toolkit Action` step — `actions/checkout`
   places the repository at the workspace root, so that subdirectory does not exist and the step inevitably fails.
2. The six variables required by `platform-ops_data_migration_run-toolkit-action-*.sh` — `PROVISION_TOOLKIT_ACTION` /
   `PROVISION_TARGET_DOMAINS` / `PROVISION_SOURCE_HOST` / `PROVISION_*_DOMAIN_BASE` —
   are never defined in `data-migration.yaml` (they come from the outputs of the `provision` job in `platform-ops.yaml`).
   Empty values cause `make migrate DOMAIN=` to act on the wrong target instead of failing.
3. `Download CMDB` has `continue-on-error: true`; when the artifact is missing, the inventory is empty,
   and Ansible matching zero hosts still exits 0 — a `--list-hosts` guard checking for `hosts (0)` is required.
