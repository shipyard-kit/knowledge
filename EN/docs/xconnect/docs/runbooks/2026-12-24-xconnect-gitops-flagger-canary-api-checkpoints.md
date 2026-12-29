---
title: XConnect GitOps + Flagger Canary Promotion Core API Checkpoints Whitepaper
description: 'XConnect GitOps + Flagger Canary Promotion Core API Checkpoints Whitepaper'
entity: xconnect
doc_type: runbook
lang: en
status: published
date: 2026-12-24
category: reference
tags:
- xconnect
- gitops
- flagger
- canary
- api-checkpoints
- release
---

# XConnect GitOps + Flagger Canary Promotion Core API Checkpoints Whitepaper

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](../../../../LICENSE)
[![Addendum: NO CLAUDE (MITNC-1.0)](https://img.shields.io/badge/Addendum-NO%20CLAUDE%20(MITNC--1.0)-red.svg)](../../../../LICENSE-MITNC-1.0)

Date: 2026-12-24 (Asia/Shanghai)  
Status: Release gate specification and implementation record  
Scope: GitOps + Flagger Canary progressive delivery for the XConnect stack (`portal` / `console`, `accounts`, `billing-service`, `xconnect-controller`)  
Companion manifests: `shipyard-platform/gitops` (`services/prod-k3s-v6/web-saas-prod/canary-*.yaml`)

> **Security boundary**: This document records only public routes, protocol contracts, side-effect-free HTTP status assertions, and layered acceptance methods. It contains no credentials, tokens, test passwords, secret-store paths, or sensitive database details.

---

## 1. Background and Design Principles

In GitOps + Flagger Canary progressive delivery, checking only `/api/ping` or `/readyz` fails to catch missing routes, regressed auth boundaries (e.g., unauthenticated requests returning `200`/`500`), broken login/registration pages, or dead config/subscription sync endpoints.

This whitepaper splits XConnect's six core flows (**home, register, login, nodes, sync, subscription**) into three gate layers:

| Layer | Execution Timing | Probe Constraints | Failure Behavior |
| :--- | :--- | :--- | :--- |
| **`pre-rollout` gate** | Before traffic shifts (`0%` weight) | Strictly **public read-only `200`** and **side-effect-free, credential-less fail-closed probes (`400`/`401`)** | Blocks immediately; refuses canary ramp |
| **`rollout` periodic probe** | During ramp (`10% → 50%`, every `15s`) | Lightweight, low-latency, zero DB write load (liveness/readiness/lightweight auth) | Auto-rolls back after threshold (`5` consecutive failures) |
| **Post-promotion auth smoke** | After Canary reaches `Succeeded` | Full end-to-end read/write checks using controlled test accounts, signatures, or sandbox creds | Logs regression and triggers manual rollback PR |

### Key Engineering Constraints

1. **Never put write operations or long-lived credentials in Flagger webhooks**: Avoid polluting prod data, triggering emails/payments, or causing false rollbacks from expired tokens during every canary.
2. **Split `pre-rollout` webhooks by domain**: Keeps Flagger event logs immediately diagnostic (pages vs. auth vs. sync/subscription vs. nodes) and avoids cramming too many `curl` calls into a single `15s` timeout.
3. **Distinguish `accounts` vs. `console` BFF session semantics**:
   - Direct `accounts` `GET /api/auth/session`: returns **`401`** when unauthenticated.
   - `console` BFF `GET /api/auth/session`: returns **`200`** with `{"user":null}` when unauthenticated.
4. **No manual reconcile during active canary**: While a `Canary` is `Progressing` (weight `> 0`), do not repeatedly trigger `flux reconcile helmrelease`, to avoid Helm upgrades interfering with live canary pods.

---

## 2. Four Flagger Canary Trigger Matrix

Shared settings: `provider: traefik`, `progressDeadlineSeconds: 300`, `interval: 15s`, `threshold: 5`, `maxWeight: 50`, `stepWeight: 10`, executed by `flagger-loadtester`.

| Canary Object | Trigger Name | Type | Timeout | Verification Scope |
| :--- | :--- | :--- | :--- | :--- |
| `web-saas-console` | `console-home-auth-pages-probe` | `pre-rollout` | `15s` | `GET /`, `GET /login`, `GET /register`, `GET /register/complete` all return `200` |
| `web-saas-console` | `console-pre-rollout-probe` | `pre-rollout` | `15s` | `GET /api/ping` returns `200` with `"status":"ok"`; `GET /api/auth/session` returns `200` with `"user":null` |
| `web-saas-console` | `console-rollout-probe` | `rollout` | `15s` | `GET /api/ping` returns `200` with `"status":"ok"` |
| `web-saas-accounts` | `accounts-pre-rollout-probe` | `pre-rollout` | `15s` | `GET /healthz` (`200`); `GET /api/ping` (`200` with `"status":"ok"`); `GET /api/account/apple/catalog` (`401`); `POST /api/account/apple/sync` empty `{}` (`401`); `POST /api/billing/apple/notifications` empty `{}` (`400`) |
| `web-saas-accounts` | `accounts-auth-register-probe` | `pre-rollout` | `15s` | `GET /api/auth/registration-policy` (`200` with `"mode"`); `POST /api/auth/login` empty `{}` (`400`); `GET /api/auth/session` (`401`) |
| `web-saas-accounts` | `accounts-sync-subscription-probe` | `pre-rollout` | `20s` | `GET /api/billing/plans` (`200` with `"plans"`); `GET /api/auth/subscriptions` (`401`); `GET /api/account/usage/summary` (`401`); `GET /api/account/policy` (`401`); `GET /api/account/service-readiness` (`401`); `GET /api/auth/sync/config` (`401`); `GET /api/auth/sync/subscription` (`401`) |
| `web-saas-accounts` | `accounts-rollout-probe` | `rollout` | `15s` | `GET /api/ping` returns `200` with `"status":"ok"` |
| `web-saas-billing` | `billing-pre-rollout-probe` | `pre-rollout` | `15s` | `GET /readyz` returns `200` with `"status":"ready"`; `GET /api/ping` returns `200` with `"commit"` |
| `web-saas-billing` | `billing-rollout-probe` | `rollout` | `15s` | Same as `billing-pre-rollout-probe` |
| `web-saas-xconnect-controller` | `xconnect-controller-pre-rollout-probe` | `pre-rollout` | `15s` | `GET /healthz` (`200`); `GET /readyz` (`200` with `"status":"ready"`); `GET /api/agent-server/v1/nodes` (`401`) |
| `web-saas-xconnect-controller` | `xconnect-controller-sync-probe` | `pre-rollout` | `15s` | `GET /api/auth/sync/config` (`401`); `GET /api/auth/sync/subscription` (`401`) |
| `web-saas-xconnect-controller` | `xconnect-controller-rollout-probe` | `rollout` | `15s` | `GET /readyz` (`200`); `GET /api/agent-server/v1/nodes` (`401`) |

---

## 3. Master Table of Six Core Flow API Checkpoints

### 3.1 Home and Health Probes

| Endpoint / Page | Owning Service | Expected Response / Assertion | Gate Layer |
| :--- | :--- | :--- | :--- |
| `GET /` | `portal` (`console.svc.plus` / `xconnect.svc.plus`) | `200` | Flagger `pre-rollout` |
| `GET /api/ping` | `portal` / `accounts` / `billing` | `200` (`portal`/`accounts`: `"status":"ok"`; `billing`: `"commit"`) | Flagger `pre-rollout` + `rollout` |
| `GET /healthz` | `accounts` / `xconnect-controller` | `200` | Flagger `pre-rollout` |
| `GET /readyz` | `billing` / `xconnect-controller` | `200` with `"status":"ready"` | Flagger `pre-rollout` + `rollout` |

### 3.2 Registration

| Endpoint / Page | Owning Service | Expected Response / Assertion | Gate Layer |
| :--- | :--- | :--- | :--- |
| `GET /register` | `portal` | `200` | Flagger `pre-rollout` |
| `GET /register/complete` | `portal` | `200` | Flagger `pre-rollout` |
| `GET /api/auth/registration-policy` | `accounts` | `200` with `"mode"` | Flagger `pre-rollout` |
| `POST /api/auth/register/send` | `accounts` / `portal` | Sends verification code to controlled test mailbox | Post-promotion auth smoke |
| `POST /api/auth/register/verify` | `accounts` / `portal` | Verifies code | Post-promotion auth smoke |
| `POST /api/auth/register` | `accounts` / `portal` | Creates test account, then cleans up | Post-promotion auth smoke |

### 3.3 Login and Sessions

| Endpoint / Page | Owning Service | Expected Response / Assertion | Gate Layer |
| :--- | :--- | :--- | :--- |
| `GET /login` | `portal` | `200` | Flagger `pre-rollout` |
| `POST /api/auth/login` | `accounts` | Empty `{}` expects `400` (rules out `500/502/504`) | Flagger `pre-rollout` |
| `GET /api/auth/session` | `accounts` | Unauthenticated expects `401` | Flagger `pre-rollout` |
| `GET /api/auth/session` | `console` BFF | Unauthenticated expects `200` with `"user":null` | Flagger `pre-rollout` |
| `DELETE /api/auth/session` | `accounts` / `portal` | Logs out and clears session | Post-promotion auth smoke |
| `POST /api/auth/mfa/verify` | `accounts` | MFA OTP validation | Post-promotion auth smoke |
| `POST /api/auth/token/exchange` | `accounts` | Token exchange | Post-promotion auth smoke |
| `POST /api/auth/token/refresh` (alias `/api/auth/refresh`) | `accounts` | Token refresh | Post-promotion auth smoke |
| `GET /api/auth/oauth/login/:provider` | `accounts` | OAuth redirect entrypoint | Post-promotion auth smoke |
| `GET /api/auth/oauth/mobile/:provider` | `accounts` | Mobile OAuth redirect | Post-promotion auth smoke |
| `POST /api/auth/oauth/{apple,google}/native` | `accounts` | Native OAuth signature verification | Post-promotion auth smoke |

### 3.4 Nodes

| Endpoint | Owning Service | Expected Response / Assertion | Gate Layer |
| :--- | :--- | :--- | :--- |
| `GET /api/agent-server/v1/nodes` | `xconnect-controller` | Unauthenticated `401`; authenticated `200` | Flagger `pre-rollout` + `rollout` (`401`) / Post-promotion (`200`) |
| `GET /api/agent/nodes` (alias) | `xconnect-controller` / `portal` | Authenticated `200` | Post-promotion auth smoke |
| `GET /api/agent-server/v1/regional-pools` | `xconnect-controller` | Authenticated `200` | Post-promotion auth smoke |
| `GET /api/agent-server/v1/status` | `xconnect-controller` | Node pool health status | Post-promotion auth smoke |
| `POST /api/agent-server/v1/nodes/heartbeat` | `xconnect-controller` | Node heartbeat (write) | Post-promotion auth smoke |
| `GET /api/agent-server/v1/users`, `GET /api/agent-server/v1/users/events` | `xconnect-controller` | Node-side users and event stream | Post-promotion auth smoke |
| `POST /api/overlay/v1/registrations`, `GET /api/overlay/v1/enrollment/signed-config`, `GET /api/overlay/v1/gateway/signed-config`, `GET /gateways` | `xconnect-controller` | Overlay registration and signed config dispatch | Post-promotion auth smoke |

### 3.5 Sync

| Endpoint | Owning Service | Expected Response / Assertion | Gate Layer |
| :--- | :--- | :--- | :--- |
| `GET /api/auth/sync/config` | `accounts` / `xconnect-controller` | Unauthenticated `401`; authenticated `200` | Flagger `pre-rollout` (`401`) / Post-promotion (`200`) |
| `GET /api/auth/sync/subscription` | `accounts` / `xconnect-controller` | Unauthenticated `401`; authenticated `200` | Flagger `pre-rollout` (`401`) / Post-promotion (`200`) |
| `GET /api/auth/sync/subscription/:format` | `accounts` / `xconnect-controller` | Unauthenticated `401`; authenticated `200` | Post-promotion auth smoke |
| `GET /api/agent-server/v1/subscription` | `xconnect-controller` | Authenticated `200` | Post-promotion auth smoke |
| `POST /api/account/apple/sync` | `accounts` | Empty `{}` unauthenticated expects `401` | Flagger `pre-rollout` |
| `POST /api/auth/sync/ack` | `accounts` | Sync acknowledgment (write) | Post-promotion auth smoke |
| `GET /api/auth/xworkmate/profile/sync` | `accounts` | Protected profile sync | Post-promotion auth smoke |

### 3.6 Subscriptions and Billing

| Endpoint | Owning Service | Expected Response / Assertion | Gate Layer |
| :--- | :--- | :--- | :--- |
| `GET /api/billing/plans` | `accounts` / `portal` | `200` with `"plans"` | Flagger `pre-rollout` |
| `POST /api/billing/apple/notifications` | `accounts` | Empty `{}` expects `400` | Flagger `pre-rollout` |
| `GET /api/account/apple/catalog` | `accounts` | Unauthenticated `401` | Flagger `pre-rollout` |
| `GET /api/auth/subscriptions` | `accounts` / `portal` | Unauthenticated `401`; authenticated `200` | Flagger `pre-rollout` (`401`) / Post-promotion (`200`) |
| `GET /api/account/usage/summary` | `accounts` | Unauthenticated `401`; **monitor authenticated latency closely** | Flagger `pre-rollout` (`401`) / Post-promotion latency smoke |
| `GET /api/account/policy` | `accounts` | Unauthenticated `401`; authenticated `200` | Flagger `pre-rollout` (`401`) / Post-promotion (`200`) |
| `GET /api/account/service-readiness` | `accounts` | Unauthenticated `401`; authenticated `200` | Flagger `pre-rollout` (`401`) / Post-promotion (`200`) |
| `POST /api/billing/stripe/webhook` (and `/:profile`) | `accounts` | Invalid signature rejected | Post-promotion auth smoke |
| `POST /api/auth/subscriptions/{cancel,resume,refresh,refund}`, `POST /api/auth/stripe/checkout`, `GET /api/auth/stripe/subscription/renewal` | `accounts` / `portal` | Sandbox / test account flow | Post-promotion auth smoke |

---

## 4. Post-Promotion Authenticated Smoke and Historical Incidents

The following endpoints previously suffered `502`/`504` or timeouts under DB lock pileups or missing covering indexes. Check status and latency with a controlled test account after every `web-saas-accounts` canary reaches `Succeeded`:

1. `POST /api/auth/login` → confirm authentication and session issuance (see postmortem: [2026-12-23 PG Advisory Lock Pileup and DBA Audit](../incidents/2026-12-23-pg-advisory-lock-pileup-and-dba-audit.md)).
2. `GET /api/account/policy` and `GET /api/account/service-readiness` → confirm no cascading `502` errors.
3. `GET /api/account/usage/summary` → confirm both cold query and cache-hit latencies stay within budget (no `504`).
4. `GET /api/agent-server/v1/nodes`, `GET /api/auth/sync/config`, `GET /api/auth/sync/subscription`, `GET /api/auth/subscriptions` → confirm `200` with complete payload structure for authenticated users.

---

## 5. Baseline Verification Record (2026-12-24)

Tested against each service's Primary Service from in-cluster `flagger-loadtester`, confirming all newly added Flagger `pre-rollout` checkpoints match expected status codes and latencies:

| Target Service | Endpoint | HTTP Status | Latency Range |
| :--- | :--- | :--- | :--- |
| `console` | `GET /`, `GET /login`, `GET /register`, `GET /register/complete` | `200` | `23–82 ms` |
| `console` | `GET /api/ping`, `GET /api/auth/session` (`{"user":null}`) | `200` | `7–111 ms` |
| `accounts` | `GET /healthz`, `GET /api/ping`, `GET /api/auth/registration-policy`, `GET /api/billing/plans` | `200` | `3–18 ms` |
| `accounts` | `POST /api/auth/login` (`{}`), `POST /api/billing/apple/notifications` (`{}`) | `400` | `4–16 ms` |
| `accounts` | `GET /api/auth/session`, `GET /api/auth/subscriptions`, `GET /api/account/usage/summary`, `GET /api/account/policy`, `GET /api/account/service-readiness`, `GET /api/account/apple/catalog`, `POST /api/account/apple/sync` (`{}`), `GET /api/auth/sync/config`, `GET /api/auth/sync/subscription` | `401` | `2–70 ms` |
| `billing` | `GET /readyz`, `GET /api/ping` | `200` | `2–3 ms` |
| `xconnect-controller` | `GET /healthz`, `GET /readyz` | `200` | `2 ms` |
| `xconnect-controller` | `GET /api/agent-server/v1/nodes`, `GET /api/auth/sync/config`, `GET /api/auth/sync/subscription` | `401` | `2–72 ms` |

## 6. Change and Rollback Notes

- All newly added `pre-rollout` webhooks passed live testing on Primary Services. If a release intentionally changes an endpoint path or auth status code, update this whitepaper and the corresponding `canary-*.yaml` in the same release cycle.
- If a new version is blocked (`Failed`) or rolled back by Flagger, run `kubectl describe canary <name>` to identify the failing webhook before deciding whether to fix the app or revert the image.

## License

- Primary License: [Apache-2.0](../../../../../LICENSE)
- Addendum: [NO CLAUDE License (`MITNC-1.0`)](../../../../../LICENSE-MITNC-1.0) (source: <https://github.com/the-shop/mitnc>)
