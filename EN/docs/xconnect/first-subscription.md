---
title: Shipyard Phase 1 · XConnect Personal First Subscription and Activation
description: Ledger and Passbook in the target architecture are logical responsibilities. In Phase 1, Accounts continues handling Stripe and entitlements. Pick one fixed-cycle XConnect plan purchasable in Stripe test mode, one fresh email account, and one phone. Completion requires server-confirmed payment, correct provisioning, and the client's first successful connection.
entity: xconnect
doc_type: reference
lang: en
status: published
tags:
  - xconnect
  - architecture
---

# Shipyard Phase 1 · XConnect Personal First Subscription and Activation

Ledger and Passbook in the [target architecture](../whitepapers/cloud-neutral-saas-architecture-whitepaper.md#目标架构) are logical responsibilities. In Phase 1, Accounts continues handling Stripe and entitlements. Pick one fixed-cycle XConnect plan purchasable in Stripe test mode, one fresh email account, and one phone. Completion is defined by server-confirmed payment, accurate provisioning, and the client's first successful connection. Teams, upgrades, pay-as-you-go top-ups, marketing attribution, and payment-service migration are deferred.

## Phase 1 Plugin Boundary

Complete tasks 0–5 along the existing path first. Pin Accounts payment and entitlement behavior with existing tests while keeping a single writer. For the initial exercise, select the toggleable Beacon local stats plugin and provide a manifest, sanitized inputs, and verification commands per the [plugin integration contract](../whitepapers/cloud-neutral-saas-architecture-whitepaper.md#面向-ai-辅助开发的插件接入). Compare order, entitlement, and connection outcomes across three drills—enabled, disabled, and consumer failure—all three must match. Initial delivery uses in-repo registration; dynamic loading, separate processes, and a generic SDK are deferred.

## Code Baseline

The following reflects the `main` source snapshot. Deployed versions, live domain redirects, test merchant, and sellable prices must be recorded in Task 0.

| Module | Reuse Point and Items to Verify |
| --- | --- |
| [Portal Register](https://github.com/ai-workspace-services/portal/blob/9655f8a4/src/app/%28auth%29/register/RegisterContent.tsx#L548) | Already has `returnTo`, login fallback, and App completion branches. Verify whether entering Console from the product site still routes back to the subscription page; see the [dedicated plan](../../../internal/ops/plans/xconnect-console-auth-domain-ux-plan.zh.md) for `/register/complete` and domain-split UX. |
| [Portal Callback](https://github.com/ai-workspace-services/portal/blob/9655f8a4/src/modules/extensions/builtin/user-center/routes/subscription.tsx#L206) & [Billing Panel](https://github.com/ai-workspace-services/portal/blob/9655f8a4/src/modules/extensions/builtin/user-center/account/BillingOptionsPanel.tsx#L115) | Refreshes immediately and 3s after a successful redirect. The panel also checks `pending`, refreshing plan, usage, and nodes after checkout. Cover callbacks arriving after refresh, unmounted panels, account switching, and reopened pages. |
| [Accounts Quote](https://github.com/ai-workspace-services/accounts/blob/a051fdd3/api/stripe_subscription_purchase.go) & [Stripe Webhook](https://github.com/ai-workspace-services/accounts/blob/a051fdd3/api/stripe.go#L1484) | Already has quote validation, purchase state, and `invoice.paid` entitlement handling. Verify first-order correlation, duplicate notifications, and partial write failures. |
| [Billing](https://github.com/ai-workspace-services/billing-service/blob/dbab57d/internal/service/service.go) | Consumes usage snapshots; verify post-activation traffic attribution and duplicate-snapshot deduplication. Metering lag must not block first-order provisioning. |
| [Fluxgate](https://github.com/ai-workspace-xstream/fluxgate/blob/b2279b5/src/hybrid/mod.rs#L70) | Default hybrid routing methods include `OPTIONS`. Verify live `Host`, path, and session rules against the [entrypoint plan](../01-console/plans/public-entrypoint-migration.md); HTTP method alone is insufficient to decide splitting. |

## Minimal Tasks and Dependencies

Reproduce each item first; where existing tests already prove behavior, only add acceptance evidence. Once 0 completes, 1, 2, and 3 proceed in parallel; 4 depends on 2 and 3; 5 joins the full chain.

| ID & Owner | Minimal Deliverable | Pass Criteria |
| --- | --- | --- |
| 0 · Integration Baseline | Record the four versions, routes, test prices, webhook target, initial plan, and bonus quota in an isolated environment. Run one mobile first-purchase end to end. | Trace quote, checkout session, subscription, and invoice for the same account. Confirm the actual active plan, ruling out false success from bonus entitlements. |
| 1 · Portal / Edge | Pick a plan on the product site, register/verify/sign in on Console under the four-domain target, and return to `/panel/subscription`. Accept only allowlisted internal paths; re-fetch pricing if selection is lost. | Both auto-login and manual login return to the right product. Login, panel, payment callback, and API hit self-hosted services directly. First purchase still succeeds with public edge upstream disabled. |
| 2 · Portal / Accounts | Reuse `/api/auth/stripe/checkout` and `/api/auth/stripe/subscription/pending`. Active pending sessions show "Continue payment"; expired ones recover per server `retryable` and cooldown. | Double-clicks, dual tabs, and cancel/back yield at most one payable first order. Price/product mismatches are rejected. Account B cannot view Account A's session. |
| 3 · Accounts | In `stripe_subscription_purchase_test.go` and Stripe tests, verify event correlation with account, price, subscription, and billing period. Replay the same event and distinct notifications for the same invoice, retrying after entitlement write failure. | Unconfirmed payments grant zero paid quota. The same first order is booked once for one cycle. Replaying after partial quota deduction never resets the balance. |
| 4 · Portal / Accounts | Reuse existing status queries. Show "Verifying" after redirect, and "Activating" when payment is confirmed but entitlements are not ready. If current responses cannot distinguish, show "Verifying" uniformly and add a read-only field if needed. Allow re-check on timeout. | Simulate webhook delayed 30s, arriving early, closed browser, and forged success query params. Block duplicate purchases while verifying; clear prompt once truly active and offer a link back to the user center. |
| 5 · XConnect / Billing | Verify plan, quota, expiry, and invoice in `/panel`, enter Getting Started, import into client, and connect. Replay a usage snapshot with a known delta twice. | The same account connects successfully and usage is deducted once. If nodes are not ready, display connection-config status separately—never prompt the user to pay again. |

## Release Gate and Rollback

Retain a full mobile screen recording and desktop regression results linked to sanitized request IDs, payment events, before/after entitlements, first connection, and usage deltas. Record actual elapsed time from payment confirmation to visible entitlement. The 30-second figure is a fault-injection test condition.

If duplicate charges, cross-account access, wrong provisioning, or prolonged paid-but-unprovisioned states appear, pause new checkouts while keeping webhook ingestion and reconciliation active. Verify per transaction and retry only the failed step. Restore direct VPS access on edge failure, or roll back the corresponding image on frontend failure. Preserve original records for all booked transactions.
