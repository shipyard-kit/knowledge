---
title: Stripe Multi-Entity Hybrid Architecture and Migration Guide (HK + US)
description: How accounts, portal, and gitops simultaneously mount both HK and US Stripe merchant entities with transparent plan-tier routing (Plus→HK, Pro/Custom→US), financial reconciliation tags, Vault/ESO templating, and a US Stripe cutover guide.
entity: open-platform
doc_type: architecture
lang: en
slug: stripe-multi-entity-architecture
status: published
tags:
- reference
- billing
- stripe
- vault
- multi-entity
---

# Stripe Multi-Entity Hybrid Architecture and Migration Guide (HK + US)

> Archive date: 2026-11-30. Source: [accounts `docs/stripe-multi-entity-architecture.md` @ `73d37ef5`](https://github.com/ai-workspace-services/accounts/blob/73d37ef5/docs/stripe-multi-entity-architecture.md) (for the mirror synced daily from the service repo, see [docs/02-accounts/stripe-multi-entity-architecture.md](../02-accounts/stripe-multi-entity-architecture.md)).
>
> This archive contains no real secrets or account IDs; `acct_*` / `sk_*` / `whsec_*` / `bpc_*` / `price_*` in examples are all placeholders.
>
> Related reference: [Stripe Environment Isolation Plan (dev / SIT / UAT / Prod)](stripe-environments.zh.md).

This document explains how `accounts`, `portal`, and `gitops` simultaneously support:
1. **Single-Entity Cutover**: Smoothly switching the default Stripe entity from HK to US via Vault KV templates and ESO parameterization.
2. **Multi-Entity Hybrid**: Mounting two independent Stripe merchant entities (HK and US) simultaneously in the same `accounts` + `console` stack, routing Checkout / upgrade / renewal / Portal / Webhook / refund operations by plan (`billing_plans.features.stripe_profile`) to avoid cross-entity commingling.

---

## 1. Core Design Principles

1. **Zero Destructive Database Migrations**:
   - Entity ownership is stored directly in existing JSONB fields:
     - `billing_plans.features`: `stripe_profile`, `business_line`, `merchant_entity`
     - `subscriptions.meta`: `stripe_profile`, `stripe_account_id`
   - The webhook idempotency deduplication table `stripe_webhook_events` reuses primary key `event_id`:
     - The default entity (usually `hk`) continues using the raw `evt_...` (compatible with previously processed records);
     - Non-default entities (such as `us`) use `<profile>:<event_id>` (e.g., `us:evt_...`), eliminating cross-entity event ID collisions or replay bypasses.
   - Neither `cmd/accountsvc/main.go` (preserving the native schema source manifest checksum) nor `full_business_contract.json` (preserving the 81-table business contract) is modified.

2. **Security Boundary (Strict Isolation)**:
   - Each `stripeClient` instance has an independent `secretKey`, `webhookSecret`, `accountID`, `merchantEntity`, `allowedPriceID`, `portalConfigurationID`, and Quote HMAC secret context.
   - Upgrading or renewing an existing `hk` subscription directly onto a `us` plan via proration or schedule is disallowed; cross-entity changes are rejected by the backend (customers must cancel/expire and re-subscribe under the new entity).
   - `GET /api/auth/admin/billing/stripe-profiles` returns only redacted summaries (`profile`, `accountId`, `merchantEntity`, `mode`, `liveMode`, `enabled`, `webhookPath`, `isDefault`) and **never returns** `sk_*` or `whsec_*`.

---

## 2. Environment Variables and Vault KV Templating

### 2.1 Runtime Configuration Precedence

`accounts` retains the existing single `STRIPE_*` environment variables as a backward-compatible fallback for the default entity, while supporting multiple named entities via `STRIPE_PROFILES_FILE` or `STRIPE_PROFILES_JSON` (default profile name controlled by `STRIPE_DEFAULT_PROFILE`, defaulting to `hk` when unset):

```json
{
  "defaultProfile": "hk",
  "profiles": {
    "hk": {
      "accountId": "acct_hk_...",
      "merchantEntity": "HK Entity Ltd",
      "mode": "live",
      "secretKey": "sk_live_hk_...",
      "webhookSecret": "whsec_hk_...",
      "frontendUrl": "https://console.svc.plus",
      "portalConfigurationId": "bpc_hk_..."
    },
    "us": {
      "accountId": "acct_us_...",
      "merchantEntity": "US Entity Inc",
      "mode": "live",
      "secretKey": "sk_live_us_...",
      "webhookSecret": "whsec_us_...",
      "frontendUrl": "https://console.svc.plus",
      "portalConfigurationId": "bpc_us_..."
    }
  }
}
```

> If you only need to cut over to a new entity (for example, changing the default receiving entity to US), simply update Vault KV and set `STRIPE_DEFAULT_PROFILE=us` or replace the corresponding profile keys; if only legacy single-entity `STRIPE_*` environment variables are present, the system automatically maps them to `defaultProfile` (`hk`).

### 2.2 Standard Vault KV Path Layout

| Entity | Vault KV v2 Path (Logical) | Vault API / ESO Policy Path | Key Fields |
|---|---|---|---|
| **Legacy Single Entity (Compat)** | `kv/prod/accounts/runtime` | `kv/data/prod/accounts/runtime` | `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_MODE`, `STRIPE_PORTAL_CONFIGURATION_ID` |
| **HK Independent Entity** | `kv/prod/payments/stripe/hk` | `kv/data/prod/payments/stripe/hk` | `account_id`, `merchant_entity`, `mode`, `secret_key`, `webhook_secret`, `portal_configuration_id`, `frontend_url` |
| **US Independent Entity** | `kv/prod/payments/stripe/us` | `kv/data/prod/payments/stripe/us` | `account_id`, `merchant_entity`, `mode`, `secret_key`, `webhook_secret`, `portal_configuration_id`, `frontend_url` |

The companion GitOps example template is located in the infra repo at `gitops/services/prod-k3s-v6/web-saas-prod/vault-secrets.stripe-multi-entity.example.yaml`.

---

## 3. Webhook Endpoints and Signature Verification Routing

| Endpoint | Purpose | Behavior |
|---|---|---|
| `POST /api/billing/stripe/webhook` | Legacy compatible entry | Verifies signature with `defaultProfile` (default `hk`) `whsec_*` and shares unprefixed idempotency keys with the default entity |
| `POST /api/billing/stripe/webhook/hk` | Dedicated HK entity entry | Strictly uses `hk` credentials for signature verification and Stripe API callbacks |
| `POST /api/billing/stripe/webhook/us` | Dedicated US entity entry | Strictly uses `us` credentials for signature verification and Stripe API callbacks; returns `503 stripe_not_configured` if `us` is not configured |

In the Stripe Live dashboard, configure each merchant entity with its own Webhook Endpoint URL and write the corresponding `Signing secret` to its respective Vault KV path—no overwriting required.

---

## 4. Catalog Sync and Ops Console Operations

### 4.1 Syncing Stripe Catalog for a Specific Entity

Use `scripts/stripe-sync-catalog.sh --stripe-profile <hk|us>` to filter and sync products/prices for the specified entity while validating its `/api/billing/stripe/webhook/<profile>` endpoint:

```bash
STRIPE_SECRET_KEY=sk_live_us_... \
STRIPE_WEBHOOK_URL=https://accounts.svc.plus/api/billing/stripe/webhook/us \
STRIPE_WEBHOOK_SECRET=whsec_us_... \
ACCOUNTS_ADMIN_TOKEN=... \
ACCOUNTS_BASE_URL=https://accounts.svc.plus \
  scripts/stripe-sync-catalog.sh --env prod --stripe-profile us --domain-base svc.plus --write-catalog
```

### 4.2 Ops Console Configuration (Portal) and Financial Reconciliation

1. **Plan-to-Entity Routing Matrix (Transparent to Users)**:
   - The public endpoint `GET /api/billing/plans` automatically strips `stripeProfile`, `businessLine`, `merchantEntity`, `reconciliationTag`, and `regionScope`, keeping routing completely invisible to end users.
   - **Plus (JP / PH / APAC subscriptions)** -> routed to `hk` (`businessLine=hk_apac_plus`, `reconciliationTag=FIN-HK-PLUS-APAC`, `regionScope=JP,PH,APAC`).
   - **Pro / Custom (US edge nodes and above)** -> routed to `us` (`businessLine=us_edge_pro`, `reconciliationTag=FIN-US-PRO-EDGE`, `regionScope=US`).
   - When a user upgrades from an HK Plus plan to a US Pro+ plan, the backend seamlessly creates a new subscription under the US entity and automatically cancels the original HK subscription once the first US payment webhook activates (preventing double billing), with zero errors or interruptions visible to the user.

2. **Stripe Metadata and Financial Reconciliation Export**:
   - Every Checkout, subscription, PaymentIntent, and Stripe Price automatically records `stripe_profile`, `business_line`, `reconciliation_tag`, `region_scope`, and `merchant_entity`.
   - The Ops console `/panel/ops/billing/ledger` calls `GET /api/auth/admin/billing/reconciliation`, supporting net-amount aggregation by `stripeProfile` (`hk` / `us`), `reconciliationTag`, and `businessLine`, plus one-click UTF-8 BOM CSV export (`?format=csv`).

---

## 5. Rollout and Migration Runbook

### Scenario A: Keep HK Online and Progressively Enable US Business Line (Zero Downtime)
1. In Vault, create `kv/prod/payments/stripe/hk` (synced with existing HK credentials) and `kv/prod/payments/stripe/us` (populated with US credentials).
2. Add read-only access to `kv/data/prod/payments/stripe/*` in the `web-saas-secrets-reader` `VaultWorkloadIdentity` / Vault Policy.
3. In `gitops/services/prod-k3s-v6/web-saas-prod/`, apply the changes based on `vault-secrets.stripe-multi-entity.example.yaml` to render `stripe-profiles.json` and mount it into `accounts`.
4. In the US Stripe Dashboard, create endpoint: `https://accounts.svc.plus/api/billing/stripe/webhook/us`.
5. Run `scripts/stripe-sync-catalog.sh --stripe-profile us --write-catalog` or create/publish dedicated `stripeProfile=us` plans in the Ops console.

### Scenario B: Cut Over New Default Collections from HK to US
1. Ensure the `us` entity is enabled per Scenario A and existing customers remain on `hk` (renewals, cancellations, Portal, and refunds for existing customers continue routing to HK via `subscriptions.meta.stripe_profile == "hk"`).
2. Switch `stripeProfile` on new plans (or `STRIPE_DEFAULT_PROFILE`) to `us`; active HK subscriptions are completely unaffected.

---

## 6. Detailed US Stripe Onboarding Configuration Guide (HK for Plus + US for Pro/Custom)

Enabling US Stripe (while keeping HK live for Plus and routing Pro/Custom to US) requires completing the following 4 configuration sections in order, strictly following the cutover sequence in step 5:

### 6.1 US Stripe Dashboard

Prepare and record the following from the US entity's Stripe Live account:

1. **API Secret Key**: `sk_live_...` (or restricted key `rk_live_...` with Checkout / Subscriptions / Invoices / Customers / Billing Portal / Prices permissions).
2. **Account ID**: `acct_...` (the US entity's Stripe Account ID).
3. **Webhook Endpoint**:
   - URL: `https://accounts.svc.plus/api/billing/stripe/webhook/us`
   - Events: at minimum `checkout.session.completed`, `customer.subscription.created`, `customer.subscription.updated`, `customer.subscription.deleted`, `invoice.paid`, `invoice.payment_failed`, `charge.refunded`, `charge.dispute.created`.
   - Record the generated **Signing secret**: `whsec_...`.
4. **Customer Portal Configuration**:
   - Configure self-service billing and payment method management under Billing → Customer Portal, and record Configuration ID: `bpc_...`.
5. **Products & Prices**:
   - Create or sync Prices corresponding to `PRO-*` / `CUSTOM-*` in US Stripe (obtaining `price_...`), or let `scripts/stripe-sync-catalog.sh` in Section 6.4 create them automatically with the `FIN-US-PRO-EDGE` tag.

### 6.2 Vault Credentials and Permissions (`https://vault.svc.plus`)

1. **Write HK and US Credentials**:
   - Populate HK path `kv/prod/payments/stripe/hk` (synced from existing `kv/prod/accounts/runtime` HK Live credentials) and US path `kv/prod/payments/stripe/us`. Both paths must include these 7 fields:
     - `account_id` (e.g., `acct_...`)
     - `merchant_entity` (e.g., `US Entity Inc` / `HK Entity Ltd`)
     - `mode` (`live`)
     - `secret_key` (`sk_live_...`)
     - `webhook_secret` (`whsec_...`)
     - `portal_configuration_id` (`bpc_...`)
     - `frontend_url` (`https://console.svc.plus`)
2. **Allow Vault Read Policy**:
   - Append read-only permission on `kv/data/prod/payments/stripe/*` to the Vault Policy for `prod-k3s-v6-web-saas-secrets-reader` (corresponding to `gitops/operations/workload-identities/prod-k3s-v6/web-saas-secrets-reader.yaml`).

### 6.3 GitOps / K3s (ExternalSecret and `accounts` Mount)

1. Following the reference template `gitops/services/prod-k3s-v6/web-saas-prod/vault-secrets.stripe-multi-entity.example.yaml`, add `ExternalSecret/accounts-stripe-profiles` in `gitops/services/prod-k3s-v6/web-saas-prod/vault-secrets.yaml` to render `hk` and `us` credentials into `stripe-profiles.json`.
2. In `gitops/services/prod-k3s-v6/web-saas-prod/helmrelease.yaml`, mount Secret `accounts-stripe-profiles` into the `web-saas-accounts` container (e.g., at `/var/run/accounts-stripe-profiles`), and set environment variables:
   - `STRIPE_PROFILES_FILE=/var/run/accounts-stripe-profiles/stripe-profiles.json`
   - `STRIPE_DEFAULT_PROFILE=hk` (unspecified profiles and fallback routing continue to use HK)

> Once ready, `POST https://accounts.svc.plus/api/billing/stripe/webhook/us` changes from `503` to `401` (awaiting Stripe signature verification), and `GET /api/auth/admin/billing/stripe-profiles` returns both `hk` and `us` with `enabled: true`.

### 6.4 Sync US Prices and Switch Plan Routing (Final Hop)

After the `accounts` container has loaded the `us` profile, point `PRO-*` / `CUSTOM-*` to US using either method:

- **Method A (Script auto-sync + write catalog)**:
  ```bash
  STRIPE_SECRET_KEY=sk_live_us_... \
  STRIPE_WEBHOOK_URL=https://accounts.svc.plus/api/billing/stripe/webhook/us \
  STRIPE_WEBHOOK_SECRET=whsec_us_... \
  ACCOUNTS_ADMIN_TOKEN=... \
  ACCOUNTS_BASE_URL=https://accounts.svc.plus \
    scripts/stripe-sync-catalog.sh --env prod --stripe-profile us --domain-base svc.plus --write-catalog
  ```
- **Method B (Ops Console visual switch)**: Navigate to `https://console.svc.plus` → Ops Console → Plan Catalog:
  1. For `Plus` plans, click **"Apply HK · Plus (JP/PH)"** (ensure tag `FIN-HK-PLUS-APAC`).
  2. For `Pro` / `Custom` plans, enter the US Stripe `Stripe Price ID` (`price_...`), click **"Apply US · Pro+ (US Edge Nodes)"** (automatically fills `us`, `us_edge_pro`, `FIN-US-PRO-EDGE`, `US`), and save.

### 6.5 Pre-Cutover Safety Red Line

> [!WARNING]
> Before steps 6.2 and 6.3 (Vault + ESO) take effect, **do not** prematurely change `stripeProfile` of live `PRO-*` / `CUSTOM-*` plans in the production database to `us`. Otherwise, users attempting to purchase Pro will fail to create a Checkout session because the `us` client is not initialized.
