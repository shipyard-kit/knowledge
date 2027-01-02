---
title: Stripe Billing Catalog Bootstrap TL;DR
description: When deploying a new environment, Products and Prices are synced by orchestration; the Webhook must be pre-created through a controlled Stripe configuration flow. Orchestration only verifies that endpoint—it never creates, modifies, or outputs its signing secret. Catalog definitions come from ai-workspace-services/accounts/scripts/…
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - operations
  - runbook
---

# Stripe Billing Catalog Bootstrap TL;DR

## Summary

When deploying a new environment, Products and Prices are synced by orchestration; the Webhook must
be pre-created through a controlled Stripe configuration flow. Orchestration only verifies that
endpoint—it never creates, modifies, or outputs its signing secret. Catalog definitions come from
`ai-workspace-services/accounts/scripts/stripe-catalog.yaml`; after Accounts, the database, and
public domains are healthy, the release orchestrator automatically performs:

1. Seeds the idempotent plan if the new database does not yet contain `PRO-MONTHLY`;
2. Creates or reuses Stripe Products and Prices, and verifies the Stripe Webhook specified in Vault;
3. Writes the actual Stripe `price_*`, `priceAmount`, `priceCurrency`, and `priceUnit` back into
   Accounts' `billing_plans`;
4. Fails the deployment immediately on error, avoiding a half-baked state where Stripe has prices
   but the application catalog lacks corresponding records.

The Serverless entry point is the `Stripe / Catalog Bootstrap` job in `serverless-orchestrator.yml`;
the self-hosted entry point is the `[4] Stripe catalog` job in `selfhost-orchestrator.yml`.

## Vault Prerequisites

Read only from the target environment's Vault path; never place any of the values below into Git,
workflow inputs, scripts, or chat transcripts:

```text
kv/<env>/billing-service
  SANDBOX_STRIPE_SECRET_KEY       # UAT/SIT 使用 sk_test_
  SANDBOX_STRIPE_WEBHOOK_SECRET   # UAT/SIT webhook secret
  SANDBOX_STRIPE_WEBHOOK_URL      # UAT/SIT 预先创建的 https endpoint
  STRIPE_XCONNECT_PAY_URL         # 同环境 Payment Link

kv/prod/billing-service
  PROD_STRIPE_SECRET_KEY          # 生产独立 sk_live_
  PROD_STRIPE_WEBHOOK_SECRET      # 生产 webhook secret
  PROD_STRIPE_WEBHOOK_URL         # 生产预先创建的 https endpoint
  STRIPE_XCONNECT_PAY_URL          # 生产 Payment Link

kv/CICD
  ROOT_BOOTSTRAP_EMAIL    # 可选；默认 admin@svc.plus
  ROOT_BOOTSTRAP_PASSWORD # 仅用于编排临时登录 Accounts 管理 API
```

The release workflow obtains a temporary Vault token via GitHub OIDC; it never stores
`ACCOUNTS_ADMIN_TOKEN`. The Accounts token minted by automated login lives only inside that job's
process. Therefore, the bootstrap admin account must not have MFA enabled; day-to-day operator
admins should use separate MFA-enabled accounts.

## Manual Remediation Command

Run this only when re-syncing is required and automated orchestration is unavailable. Below is the
correct shell format: URLs are plain strings, and backslashes must sit at the very end of each line.

```bash
cd /Users/shenlan/workspaces/ai-workspace-services/accounts

STRIPE_SECRET_KEY='从 Vault kv/uat/billing-service/SANDBOX_STRIPE_SECRET_KEY 读取' \
ACCOUNTS_ADMIN_TOKEN='短期 Accounts 管理员会话 token' \
ACCOUNTS_BASE_URL='https://accounts-cloudflare-uat.onwalk.net' \
scripts/stripe-sync-catalog.sh \
  --env uat \
  --domain-base onwalk.net \
  --write-catalog
```

This command creates or reuses Products and Prices, validates the pre-created Webhook endpoint,
and writes the catalog back via the Accounts admin API. It never writes tokens, Stripe keys, or
webhook signing secrets to files or logs. Preview operations with `--dry-run` first; for
production, switch to `--env prod`, the production domain, and the `PROD_STRIPE_*` keys in
`kv/prod/billing-service`.

## Merge and Release Order

1. Merge the price fields, seed, and sync script in `accounts`;
2. Merge the new-database plan seed in `playbooks`;
3. Merge the release orchestration changes in this repository;
4. Execute schema initialization, then run a full `deploy` or `deploy+migrate`.

Stripe Price amounts cannot be modified in place. When changing pricing, add a new `lookup_key`,
re-sync, and deactivate the old Price; never edit catalog objects manually in the Stripe Dashboard.
