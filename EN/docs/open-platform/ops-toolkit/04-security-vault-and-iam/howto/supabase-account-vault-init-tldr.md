---
title: Supabase Debug Environment Vault Initialization TL;DR
description: 'TL;DR for initializing Vault in the Supabase debug environment. The debug environment is managed as dev and mapped to its corresponding Supabase project.'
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

# Supabase Debug Environment Vault Initialization TL;DR

## Current Project

The debug environment is managed as `dev`, mapped to the Supabase project:

```text
project_ref: iqkxspmhcfqmhkbjdoms
region:      ap-northeast-1 (Tokyo)
database:    postgres
username:    postgres
```

## Vault Path

```text
kv/dev/serverless/supabase
```

The following keys have been initialized:

```text
  PROJECT_REF
  PROJECT_URL
  REGION
  DATABASE_PASSWORD
DATABASE_USERNAME
DATABASE_NAME
DATABASE_SESSION_POOLER_URL
DATABASE_DIRECT_URL
```

Already populated:

```text
PROJECT_REF       ✅
PROJECT_URL       ✅ https://iqkxspmhcfqmhkbjdoms.supabase.co
REGION            ✅ ap-northeast-1
DATABASE_USERNAME ✅ postgres
DATABASE_NAME     ✅ postgres
```

Still to be populated:

```text
DATABASE_PASSWORD
DATABASE_SESSION_POOLER_URL
DATABASE_DIRECT_URL
```

Never write passwords or full URIs into Git, Terraform tfvars, chat logs, or CI logs.

## URI Usage Convention

```text
DATABASE_SESSION_POOLER_URL  应用运行时，优先使用 Session pooler
DATABASE_DIRECT_URL           Terraform/DDL/迁移/备份使用 Direct connection
```

On a single Supabase project, the actual database is usually `postgres`; `account` is the logical name used by the Accounts service, not a second database automatically created by the Terraform provider.

## Initialization After Populating Values

Run inside an authenticated Vault CLI session:

```bash
cd /Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit

VAULT_ENV_PATH=dev \
  ./scripts/serverless_uat/init_supabase_account_db.sh \
  --env dev \
  --iac-root /path/to/iac_modules \
  --schema-file /path/to/ai-workspace-service/accounts/sql/schema.sql
```

The script reads project/password/URI values from `kv/dev/serverless/supabase`, runs standard Terraform `init`, optionally applies the Accounts schema, and merges the connection contract into:

```text
kv/dev/databases
```

By default, it does not overwrite existing database keys; pass `--force` only when rotating. Afterward, rotate any Vault token that was exposed in a terminal or chat.

## Current UAT Status

Successfully executed on 2026-08-16:

```bash
bash scripts/serverless_uat/init_supabase_account_db.sh \
  --env uat \
  --write-account-password
```

Results were merged into `kv/uat/databases`. Because the target already had `account_pg_password`, the script preserved the existing value by default instead of overwriting it; this command also did not run Terraform init or schema migration. Schema initialization prefers the IPv4-reachable `DATABASE_SESSION_POOLER_URL` and falls back to `DATABASE_DIRECT_URL` only when no Session URI is present.

If a URI copied from the Supabase Connect page still contains `[YOUR-PASSWORD]`, the script temporarily substitutes `DATABASE_PASSWORD` from Vault; if the real password is missing, initialization fails to avoid writing placeholders into the connection contract.
Existing target Vault keys remain idempotent; only a `YOUR-PASSWORD` placeholder is repaired automatically, and real values are never overwritten.

## Workflow Verification

`operation=init-schema` in `.github/workflows/serverless-orchestrator.yml` provides a standalone schema initialization job. It checks out only the Accounts schema, reads Vault, and runs schema initialization plus connectivity verification; it does not trigger Cloud Run or Cloudflare deployments.

Manual verification:

```bash
gh workflow run serverless-orchestrator.yml \
  --ref main \
  -f operation=init-schema \
  -f vault_env_path=uat \
  -f accounts_schema_ref=main
```

The workflow uses GitHub OIDC + `hashicorp/vault-action` to obtain a short-lived Vault token and does not depend on `secrets.VAULT_TOKEN`.
