---
title: VPS Data Migration Modes
description: "Historical design (superseded after 2026-10-04 by the unified entrypoint): legacy migration/rollback/Akamai Actions names and hard-restore examples are no longer executable. The current entrypoint is environment-data-operations.yml; only explicit UAT legacy_import allows one-time…"
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - postgresql
  - operations
  - runbook
---

# VPS Data Migration Modes

> Historical design (superseded after 2026-10-04 by the unified entrypoint): legacy migration/rollback/Akamai Actions names and hard-restore examples are no longer executable.
> The current entrypoint is `environment-data-operations.yml`; only explicit UAT `legacy_import` allows one-time PROD → UAT import.
> Routine releases never copy data and forbid automatic destructive restores. See `docs/data_migration/environment-data-operations.md` for execution boundaries and unregistered capabilities.

`.github/workflows/data-migration.yaml` supports two mutually exclusive target modes:

| Target Configuration | Behavior |
|---|---|
| `accounts_target_backend=vps` + `accounts_migration_mode=data` | **VPS → VPS**: Runs `migratectl` over SSH inside both PostgreSQL container networks; uses `accounts_source_host` and `accounts_target_host` without Supabase DSNs |
| `accounts_target_backend=supabase` + `accounts_migration_mode=metadata` | **PROD Console → UAT Supabase**: Exports the `public` schema read-only over SSH and performs read-only preflight on the Supabase target |
| `accounts_target_backend=supabase` + `accounts_migration_mode=metadata_and_data` | **PROD Console → UAT Supabase**: Exports the `public` schema and business data read-only over SSH and writes them once to the Supabase target |

When the Supabase target already contains data, `workflow_dispatch`'s
`supabase_target_existing_strategy` determines the write strategy:

| Strategy | Use Case | Behavior |
|---|---|---|
| `reject` (default) | Target state unconfirmed | Stops without writing if target `public` is non-empty |
| `replace_public` | UAT is disposable and needs rebuild | Backs up target `public` with `pg_dump`, drops `public` objects, then rebuilds per `metadata`/`metadata_and_data`; requires `supabase_target_confirm_replace=true` |
| `accounts_merge` | UAT data must be preserved | Allowed only with `metadata_and_data`; uses Accounts' dedicated `migratectl import --merge --merge-strategy timestamp` for incremental merge without dropping target tables or rows |

`replace_public` backups are uploaded as GitHub Actions artifacts retained for 1 day; backups may contain sensitive business data and should be deleted promptly after verification. `accounts_merge` runs a target dry-run before writing and runs a second dry-run afterward to verify `users`, `identities`, and `sessions` are not duplicated.

VPS → VPS and VPS → Supabase cannot be mixed: the former requires both SSH hosts and `migratectl`, while the latter requires the PROD source SSH host, the `readonly` role inside the source container, and the Supabase target DSN.

Supabase migration flow:

```text
PROD PostgreSQL container（SSH + container-local trust，readonly role）
  → SSH 执行 pg_dump public schema metadata
  → SSH 执行 pg_dump public business data
  → target preflight
  → schema + data 同一事务写入
  → schema/data SHA-256 marker 收敛校验
Supabase Cloud（直连 target DSN）
```

## Vault Configuration

Injected via GitHub OIDC → Vault; GitHub Actions Secrets are not used:

```text
kv/data/<env>/serverless/supabase
  PROJECT_REF          = <20-character Supabase project ref>
  DATABASE_SESSION_POOLER_URL = postgres://postgres.<project-ref>:...@aws-0-<region>.pooler.supabase.com:5432/postgres
  DATABASE_DIRECT_URL         = postgres://postgres:...@db.<project-ref>.supabase.co:5432/postgres

kv/data/uat/accounts-migration
  MIGRATION_SOURCE_SSH_PRIVATE_KEY_B64 = <base64 of the dedicated key authorized only for root@console.svc.plus>
```

The workflow always runs `pg_dump -U readonly -d account` inside the `postgresql-svc-plus` container over SSH to `root@console.svc.plus`, streaming SQL back to the Runner; it no longer authenticates to the source via Runner-side DSNs, passwords, database port forwarding, or `stunnel`. Container-local loopback `trust` in `pg_hba` skips only password verification; the `readonly` role still restricts the source side to read-only access.

Source container readiness is verified by running `pg_isready` inside the container over SSH. The source key must be separate from UAT deployment keys and grant only the access required on PROD `console.svc.plus`.

The Session pooler (`pooler.supabase.com:5432`) suits current IPv4 VPS hosts and migration runners and supports `pg_dump`/`psql`. The Transaction pooler (port `6543`) is suitable only for short-request application traffic and is rejected by migration scripts. If the target network supports IPv6 or has the IPv4 add-on, set `supabase_target_connection_mode=direct` and switch to `DATABASE_DIRECT_URL`.
The script enforces that the target DSN is a Supabase endpoint and rejects `svc.plus`, Transaction pooler, and same-source targets; `PROJECT_REF` in Vault must match the target DSN. `supabase_project_ref` in workflow inputs may be left empty (recommended, using the Vault value directly); if supplied, it must match Vault.

## Execution Order

1. Run a source/target connectivity, object completeness, and target state preflight using `accounts_target_backend=supabase`, `accounts_migration_mode=metadata`, `supabase_target_existing_strategy=reject`, and `supabase_metadata_dry_run=true`.
2. When UAT is disposable, select `replace_public` with `supabase_target_confirm_replace=true`; inspect a dry-run first, then set `supabase_metadata_dry_run=false` to back up, clear, and rebuild.
3. When UAT data must be preserved, select `accounts_merge` with `accounts_migration_mode=metadata_and_data`; dry-run first, confirm the merge plan, then disable dry-run.

Under the default strategy, the pipeline refuses to overwrite existing business tables implicitly; target `public` is cleared only when `replace_public` is explicitly chosen and confirmed. `accounts_merge` never drops target tables; the source side runs only `pg_dump` with zero source DDL or business writes.
Content Service currently operates in Git/file-index mode without PostgreSQL metadata tables, so no dummy Content tables are created; it continues to keep the database optional when running on Supabase.

Business data may contain sensitive fields such as password hashes, sessions, and MFA secrets; complete data classification confirmation before live execution. GitHub-hosted runners may only run read-only exports inside the PROD source container over managed SSH; the source SSH key in Vault must be auditable.
For VPS Accounts/Billing runtimes, use the Session pooler; consider the `6543` Transaction pooler only when applications explicitly support transaction pooling (disabling prepared statement / session state dependencies).
