---
title: Supabase Account DB Initialization
description: Supabase project details and database passwords are read solely from Vault server KV, and the target environment is selected via external arguments — passwords are never written into scripts, YAML, Terraform tfvars, or GitHub Actions parameters.
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - postgresql
  - vault
  - security
---

# Supabase Account DB Initialization

Supabase project details and database passwords are read solely from Vault server KV, and the target environment is selected via external arguments — passwords are never written into scripts, YAML, Terraform tfvars, or GitHub Actions parameters.

## Vault Paths

Source path (KV v2 CLI syntax):

```text
kv/<env>/serverless/supabase
  PROJECT_REF
  DATABASE_PASSWORD                 # 可选；如果没有，则从 DATABASE_DIRECT_URL 提取
  DATABASE_USERNAME                 # 可选；没有则从 URI 解析
  DATABASE_NAME                     # 可选；没有则从 URI 解析，通常是 postgres
  DATABASE_SESSION_POOLER_URL       # 运行时 URI，优先使用
  DATABASE_DIRECT_URL                # DDL/迁移 URI，也可携带密码
```

Results are merged into:

```text
kv/<env>/databases
  account_supabase_project_ref
  account_supabase_database_password
  account_database_username
  account_database_name
  account_database_uri
  account_database_direct_uri
```

An existing `account_pg_password` is not overwritten by default; pass `--write-account-password` explicitly to sync the Supabase password into that compatibility key.
If a target value is still a `YOUR-PASSWORD` placeholder, it is treated as incomplete and filled automatically; other existing real values are preserved by default.

`<env>` is supplied via `--env dev|sit|uat|prod` or `VAULT_ENV_PATH`. User-facing serverless workflows currently expose `dev|uat|prod`; `sit` is retained for compatibility with existing platform Vault policies.

## Execution

Read-only check:

```bash
VAULT_ADDR=https://vault.svc.plus \
  ./scripts/serverless_uat/init_supabase_account_db.sh --env uat --dry-run
```

Standard IaC init (`iac_modules` checked out at `infra/iac_modules`):

```bash
VAULT_ADDR=https://vault.svc.plus \
  ./scripts/serverless_uat/init_supabase_account_db.sh \
  --env uat \
  --iac-root "$PWD/infra/iac_modules"
```

To load the Accounts baseline schema as well, pass the schema file; the script connects using the Vault URI without putting the URI in command arguments or logs. IPv4-only GitHub-hosted runners prefer `DATABASE_SESSION_POOLER_URL` and fall back to `DATABASE_DIRECT_URL` only when no Session URI is present:

```bash
./scripts/serverless_uat/init_supabase_account_db.sh \
  --env uat \
  --schema-file /path/to/accounts/sql/schema.sql
```

If a URI copied directly from the Supabase Connect page still contains the `[YOUR-PASSWORD]` placeholder, the script fills it in memory from `DATABASE_PASSWORD` at the same path; the placeholder is never written into the final `account_database_uri`. If no real password is present, the script fails immediately.

The script writes the actual database name from the Supabase URI (usually `postgres`) into `account_database_name`, keeping `account` as the logical database contract for the Accounts service. A single Supabase Cloud project does not support arbitrarily renaming its default database to `account`; if an `account_user` least-privilege model is required, execute audited role/grant SQL separately in the Supabase database rather than assuming the Supabase Terraform provider creates it automatically.
