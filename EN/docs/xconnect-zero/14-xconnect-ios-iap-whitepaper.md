---
title: XConnect iOS In-App Purchase and Cross-Channel Subscription Entitlement Whitepaper
description: From web plan mapping to StoreKit 2, Accounts transactions, dual-instance concurrency, Sandbox, and progressive rollout.
entity: xconnect-zero
doc_type: whitepaper
lang: en
slug: xconnect-ios-iap-whitepaper
status: published
tags:
- xconnect
- networking
- website
- security
- postgresql
- gitops
---

# XConnect iOS In-App Purchase and Cross-Channel Subscription Entitlement Whitepaper

**Implementation & Acceptance Plan · Part 14** — Applies to the iOS main app `plus.svc.xconnect`. Starting from review feedback on 1.1.5 (27), this document records the code, configuration, and acceptance boundaries for the next release. Product IDs below are proposed values; live activation is governed by App Store Connect and transaction receipts.

## 1. What the User Buys

Users can import self-hosted nodes directly with no account and no subscription. Users choosing managed service sign in to XConnect and purchase plans via Stripe on the web or StoreKit on iOS. Both channels resolve to the same XConnect account's effective entitlements for nodes and remaining quota. Apple manages Apple renewals and refunds; the website manages Stripe orders. Restoring purchases only recovers existing transactions and must never double-grant traffic quota.

Apple explicitly cited §3.1.1 on 1.1.5 (27): because web-purchased subscriptions work inside the app, iOS must provide equivalent in-app purchase options. Review scope includes post-login synced nodes, quota, upgrades, and historical subscriptions. US storefront external-link rules must be handled separately per distribution region. [App Review Guidelines §3.1.1 and §3.1.3(b)](https://developer.apple.com/app-store/review/guidelines/#business)

## 2. Products and Quota Baseline

The active monthly catalog returned by the [web plans API](https://xconnect.svc.plus/api/billing/plans) is below. Web prices are stored in minor units (cents/fen). The table lists marketed GB on the product page; the server meters in bytes. Client prices, currencies, and billing periods come from StoreKit localized product metadata.

| Product | Web `planId` | Web Monthly Price | VPS Bytes | High-Speed Bytes | Apple Product ID |
|---|---|---:|---:|---:|---|
| Plus Go | `PLUS` | ¥20 | 32212254720 | 0 | `plus.svc.xconnect.plusgo.monthly` |
| Plus | `PLUS-MONTHLY-2026` | ¥39 | 64424509440 | 0 | `plus.svc.xconnect.plus.monthly` |
| Pro | `PRO-MONTHLY-V2` | ¥59 | 64424509440 | 32212254720 | `plus.svc.xconnect.pro.monthly` |

**Mapping is keyed strictly by `planId`.** `PLUS` maps to Plus Go. Pro's 60 GB VPS and 30 GB high-speed buckets deduct separately. Acceptance must verify both traffic classes and visible nodes—total bytes alone cannot prove high-speed entitlement is correct.

- Business owners must verify the effective billing cycle of the Plus annual discount, historical annual orders, and iOS entitlements. If a distinct annual entitlement exists, complete mapping before submission.
- `CUSTOM-AI-CONSULT-2026` is a one-time custom SKU in the catalog. Separate human consulting from digital node delivery and confirm how any iOS-consumed entitlement is purchased.
- Within the subscription group, rank Pro highest, followed by Plus and Plus Go. Upgrade/downgrade effective dates follow Apple transactions. App Store Connect owners must review product IDs, periods, pricing, and regional availability.

## 3. Purchase, Restore, and Web Sync

~~~mermaid
sequenceDiagram
    participant U as iOS User
    participant F as Flutter / StoreKit 2
    participant S as App Store
    participant A as Accounts
    participant P as PostgreSQL
    U->>F: Sign in and view plans
    F->>A: GET /api/account/apple/catalog
    A-->>F: appAccountToken and product map
    F->>S: Fetch localized products and purchase
    S-->>F: Verified transaction JWS
    F->>A: POST /api/account/apple/sync
    A->>P: Lock user and write subscription, billing, quota, group
    P-->>A: Commit succeeded
    A-->>F: HTTP 200
    F->>S: finish
    F->>A: Refresh usage, access state, and nodes
    S->>A: Notifications V2 renewal or refund webhook
~~~

| Endpoint | Caller & Contract | Acceptance Focus |
|---|---|---|
| `GET /api/billing/plans` | Portal reads dynamic catalog | Active SKUs match internal primary keys |
| `POST /api/auth/stripe/checkout`, `GET /api/auth/subscriptions` | Web starts checkout, reads subscriptions | Existing buyers sync immediately upon sign-in without paying twice |
| `GET /api/account/apple/catalog` | Authenticated call returns `appAccountToken` and `products` | Refreshes on account switch; retryable when products are missing |
| `POST /api/account/apple/sync` | Authenticated submit of `signedTransactionInfo` | Validates owner, signature, environment, SKU, and period; returns 200 after commit |
| `POST /api/billing/apple/notifications` | Apple posts `signedPayload` | Verifies outer + transaction JWS, app, and environment; idempotent on redelivery |
| `GET /api/auth/network-access`, `/api/account/usage/summary`, `/api/agent-server/v1/nodes` | Client refresh | Reconciles plan, nodes, actual usage, and network access state |

Canceled purchases preserve existing entitlements. Pending approvals display a waiting state. If network drops, app exits, or server errors occur after payment, retain unfinished transactions for retry. On a new device, restore using the original Apple Account and XConnect account to fetch active entitlements and unfinished transactions. Cross-account claims must be rejected. Verify stale callbacks from a previous account never refresh a newly signed-in account's entitlements.

## 4. Server Invariants and Conflict Resolution

1. Verify the Apple root certificate chain (`AppleRootCA-G3` SHA-256 fingerprint pinned), signing purpose, transaction JWS, Bundle ID, environment, product ID, and `appAccountToken`. Production `accounts.svc.plus` runs fail-closed `APPLE_IAP_ENVIRONMENT="Production,Sandbox"` allowlist verification (defaulting to `Production` only if unset), paired with `validAppleAppID` (`Production` strictly checks `6794950499`, `Sandbox` allows `0` or `6794950499`) and `apple:<Environment>:<OriginalTransactionID>` primary-key isolation so TestFlight / App Review Sandbox transactions neither collide with production keys nor spuriously return HTTP 400.
2. Identify subscription chains by environment + `originalTransactionId`, and transactions by `transactionId`. Order periods by purchase time and handle duplicates/out-of-order deliveries with `signedDate` and revocation state. Refunds on an older cycle must never overwrite a newer active renewal.
3. Use Apple's `purchaseDate` and `expiresDate`. End-of-month, leap years, and accelerated Sandbox cycles all use exact millisecond timestamps. Turning off auto-renew keeps paid validity through expiry; refunds and revocations recompute from verified state.
4. **Dual-channel tier selection.** When both channels are active, select the higher tier (preferring Stripe on ties). Overlapping cycles preserve consumed VPS and high-speed bytes independently. When the higher tier expires or refunds, fall back to whichever tier remains valid on the other channel. Web revenue booking keeps its existing path; entitlement calculation re-reads subscriptions under the transaction lock.
5. Reconcile subscription state separately from cash revenue. Record Apple transaction IDs, currency, price units, and refund discrepancies. Active entitlements alone do not confirm Apple payout settlement.

## 5. PostgreSQL Cross-Table Transactions and Multi-Instance Verification

Acquire a per-user transactional lock, read the latest subscriptions, compute the effective plan, update `subscriptions`, `account_billing_profiles`, `account_quota_states`, and `users`, and commit—all within one database transaction on a single connection. Any required failure propagates and rolls back. Notify the client to refresh only after commit. Distinct instances share the PostgreSQL lock, with lock conflicts retryable.

| Test Case | Action | Pass Criteria |
|---|---|---|
| Atomic rollback | After writing subscription and billing, make a test DB quota trigger raise | Before/after snapshots match across all four tables; retry succeeds once fault is removed |
| Two-instance contention | A pauses holding lock; B processes same user on a separate connection | B sees no partial write, returns retryable conflict error; B succeeds after A commits |
| Idempotency | Consume partial traffic after first purchase, then restore and replay notifications | Subscription stays unique; remaining quota keeps post-consumption value |
| Account isolation | Process another user while A is blocked | The other user commits independently with zero cross-account attribution |
| Channel interleaving | Concurrent web renewal, Apple webhook, and expiry sweep | Final active subscription wins; billing, quota, and group match |

Run in the Accounts repo against an isolated ephemeral PostgreSQL instance (requires local PostgreSQL toolchain). Record run counts, versions, failure points, and retry outcomes. Retain separate evidence for multi-connection tests and live multi-Pod integration.

~~~sh
go test ./...
go test -tags integration ./api -run '^TestAppleIAPPostgres$' -count=3
go test -tags integration ./api -run 'TestPaidChannel|TestApple' -count=1
go test -race ./api ./internal/store -run Apple
go vet ./...
~~~

## 6. Ownership, Dependencies, and Delivery Order

| ID | Owner | Depends On | Deliverable & Completion Criteria |
|---|---|---|---|
| A1 | Product, Billing | Web catalog | Freeze 3-tier SKU mapping; audit annual, custom, and dual-channel conflicts |
| A2 | App Store Connect Owner | A1 | Verify paid-apps agreement; create subscription group and 3 auto-renewable SKUs with pricing, territories, localized names/descriptions, and review screenshots |
| B1 | Accounts | A1 | Catalog, JWS verification, notifications, restore, expiry sweep, and DB transactions pass tests |
| B2 | Billing, QA | B1 | Pass concurrency, rollback, replay, and Stripe conflict matrix; confirm actual entitlements |
| C1 | Flutter, iOS | A1 | Product load, purchase, restore, manage subscription, pending state, retry, and bilingual copy |
| C2 | Client QA | C1 | Self-hosted guest mode, server URL validation, account switching, and unsigned builds pass |
| D1 | Release Owner | B2, C2 | Record both PRs, CI, `main` SHAs, image digests, and previous rollback references |
| D2 | Ops | D1 | Candidate health, auth, and bad-webhook rejections pass; ramp traffic and recheck live version |
| E1 | iOS QA, Accounts | A2, B2, C2 | Isolated Sandbox real-device purchase, restore, refund, renewal, and node connection acceptance |
| E2 | Submission Owner | D2, E1 | Check privacy disclosures, review account, SKU attachments, and build; submit initial subscriptions + build |

## 7. Sandbox and App Review Acceptance

Use ordinary test accounts and Sandbox Apple Accounts. Confirm the backend URL and verification environment the client actually hits; default service restrictions and Sandbox routing must both hold. Record build number, environment, SKU, last digits of transaction ID, before/after usage, node tier, and disconnect outcomes. Keep credentials, raw receipts, and private keys strictly inside controlled systems.

- [ ] Clean install without login imports a self-hosted config, connects, browses, disconnects, and reconnects.
- [ ] First purchase across all 3 tiers verifies localized price, period, receipt binding, nodes, and traffic buckets.
- [ ] Cancel, pending approval, force-quit post-payment, offline retry, same-account restore on a new device, and cross-account rejection.
- [ ] Accelerated renewal, downgrade, refund, expiration, and out-of-order webhooks. Test recovery and reconciliation after missed webhooks.
- [ ] Web-subscribed user signs in and syncs directly; check cross-channel conflict handling without double billing.
- [ ] Real-device system VPN permission, Safari browsing, DNS, and network recovery after disconnect. Review-account grants do not replace testing with a regular paid user.
- [ ] Display VPN data disclosure before purchase or first use. Verify log fields, 3-day retention policy, operator handling scope, and privacy policy. Review notes explain self-hosted, web-purchased, and Apple purchase paths.

## 8. Progressive Rollout and Rollback

Production follows GitOps → Flux → Flagger → Traefik. Blue is the current stable instance; green is the candidate. Current config uses weighted canary: 15s analysis interval, +10% step weight, 50% max weight, failure threshold 5. Single-cut blue/green requires separate config. Re-read live cluster policy before every release.

1. Check `image`, `IMAGE`, and `/api/ping` inside GitOps. Keep the full old image reference. Pull candidate images from `main` build evidence and verify commit + immutable digest.
2. Verify `/api/ping`, unauthenticated `401` on catalog/sync, and `400` on invalid notifications on the candidate. Confirm existing web login and sync stay healthy before ramping.
3. Monitor Flagger events, error rate, lock waits, sync failures, duplicate grants, and Stripe user entitlements. Halt promotion and roll back immediately on any privilege leak, double grant, or erroneous downgrade.
4. Roll back by restoring both old image references in GitOps, then checking Flux, stable pods, and public version. Keep all booked transactions and reconcile per chain—never wipe user traffic during rollback. If the older build lacked webhook ingestion, replay missed events after recovery.
5. Production acceptance records must include the GitOps PR, actual image, timestamp, candidate vs. stable versions, HTTP codes, and regular-user verification. Real transaction acceptance is separate from HTTP health probes.

## 9. Implementation and Verification Record

| Item | Evidence Obtained | Remaining Verification |
|---|---|---|
| Client | [PR #392](https://github.com/shipyard-products/xconnect-app/pull/392) merged to `main` (`6241691b0d68199f8b312139153c7bee8f963584`, `2026-12-21T11:49:15Z`); bumped to `1.2.0+30`, removed external web URL from iOS quota-exhausted notice (§3.1.1), added Apple subscription cancellation reminder to account-deletion dialog (§5.1.1(v)); `flutter analyze` zero issues, 430 passed / 1 skipped, all-platform builds (including rerun `build (ios, arm64)`) and `verify-release-provenance` green, post-merge `main` release workflow `50794064372` triggered | Signed release build and real-device purchase |
| Accounts | [PR #394](https://github.com/shipyard-kit/accounts/pull/394) merged to `main` (`b2abfe81159f00832f9ea1c1e6b6cc2e662ff948`), adding fail-closed `APPLE_IAP_ENVIRONMENT="Production,Sandbox"` allowlist verification and primary-key isolation; `go test ./...`, race tests, and store vet pass (existing unreachable code in `overlay_admin.go:628` untouched) | Fix hardcoded legacy org name in `.github/scripts/write-main-image-build.py` |
| Database | Ephemeral PostgreSQL 17.11 with isolated admin, app, and read-only audit roles; dual app connections, rollback, and replay passed 3 consecutive runs | Multi-Pod and live webhook concurrency |
| Dual-channel | In-memory repro: web Plus test quota 100, Apple Pro test quota 500 stayed at 100 post-purchase; 20 cross-channel integration tests pass after fix | Live transaction reconciliation |
| Capacity reclaim (PR #A) | [gitops#1240](https://github.com/shipyard-platform/gitops/pull/1240) (`cb257c40094764bae0763341c4d79deb2dcca576`): stopped DataKit, disabled `DD_TRACE_ENABLED` (keeping `OTEL_SDK_DISABLED: "false"` toward `otel-collector:4318`), lowered `otel-collector` to 60s collection with `fsync: false`; `MemAvailable` rose from `542 MiB` to `1,078 MiB` | Evaluate `zram` and OCB-trimmed `otelcol` later |
| Production release (PR #B) | [gitops#1241](https://github.com/shipyard-platform/gitops/pull/1241) (`ff52ad767b07a05cc3f921adea3f8aee2ebb4047`, `2026-12-21T11:33:49Z`) promoted immutable image `ghcr.io/shipyard-kit/accounts:sha-b2abfe81159f00832f9ea1c1e6b6cc2e662ff948@sha256:5f8f6e259b6882e27d71626a20e7f0e311762293a0a2010d7e1858b7f94e703f` (rollback ref `sha-aa35757cd768918bf50fad882325375c576b14e1@sha256:ec76a6840267e673c2a82590560c12f96879d94403bc83418ae11d5aa155db71`); Flagger progressive shift completed | Live Sandbox / Production first purchase and webhook test |

### `prod-k3s-v6` Production Verification Log (2026-12-21 UTC)

- **Origin closed loop (`127.0.0.1:443` / `accounts-selfhost-prod-v6.svc.plus`, `11:58:27Z`)**: 5 consecutive `GET /api/ping` calls returned HTTP `200` (`35–49ms`), all reporting commit `b2abfe81159f00832f9ea1c1e6b6cc2e662ff948` and image digest `sha256:5f8f6e259b6882e27d71626a20e7f0e311762293a0a2010d7e1858b7f94e703f`; anonymous `GET /api/account/apple/catalog` returned `401`, anonymous `POST /api/account/apple/sync` returned `401`, empty `POST /api/billing/apple/notifications` returned `400`, and `GET /api/billing/plans` returned `200`.
- **Public endpoints (`accounts.svc.plus` and `accounts-selfhost-prod-v6.svc.plus`)**: `/api/ping` returned HTTP `200` with matching commit and digest (`188–491ms`; intermittent local SSL handshake timeouts observed during checks), `catalog` `401`, `sync` `401`, `notifications` `400`, `billing/plans` `200`.
- **Host read-only inspection (`auditor@152.32.131.48`)**: `11:47:14Z` `MemAvailable=737 MiB`, PSI `memory full avg10=0.00%`, `io full avg10=0.39%`, `oom_kill=338`, `k3s active`, 0 `datakit` processes, 1 `otelcol-contrib` process (`89 MiB` RSS / `0.4%` CPU); `11:58:52Z` `MemAvailable=867 MiB`, `memory full avg10=0.79%`, `io full avg10=1.16%`, `oom_kill=338` (no new OOMs).

Values `100` and `500` above are test-fixture units using temporary identities; actual SKU quotas are listed in Section 2. Also inspect production capacity, PostgreSQL health, and candidate probes before cutover.

## 10. Verification Sources

- [XConnect Client PR #392](https://github.com/shipyard-products/xconnect-app/pull/392)
- [Accounts Transactions & Dual-Channel Entitlement PR #394](https://github.com/shipyard-kit/accounts/pull/394)
- [prod-k3s-v6 P0 Capacity Reclaim gitops#1240](https://github.com/shipyard-platform/gitops/pull/1240)
- [prod-k3s-v6 Accounts Apple IAP Promotion gitops#1241](https://github.com/shipyard-platform/gitops/pull/1241)
- [Apple Sandbox Testing](https://developer.apple.com/documentation/storekit/testing-in-app-purchases-with-sandbox)
- [Apple Submitting In-App Purchases for the First Time](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-in-app-purchase)
- [Apple VPN App Requirements](https://developer.apple.com/app-store/review/guidelines/#vpn-apps)
