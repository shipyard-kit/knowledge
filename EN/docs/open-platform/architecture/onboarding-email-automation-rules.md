---
title: New-User Onboarding Email Automation Rules and Hybrid Scheduling Architecture
description: Staged onboarding rules for XConnect / XWorkmate new users (time windows, skipping paid subscribers, batch preview and send, bilingual rendering, Slack support links, and CF Worker + VPS Go hybrid scheduling architecture).
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# New-User Onboarding Email Automation Rules and Hybrid Scheduling Architecture

This document defines the automation rules, data and API contracts, console workflows under `console.svc.plus/panel/management` → **Email & Notifications → Welcome Onboarding**, and the hybrid scheduling split architecture of `marketing-email-service`.

---

## 1. Three-Stage Automated Onboarding Rules

The system keeps 3 canonical step IDs (`hello` / `first_steps` / `discover_more`), controlling outreach cadence precisely via signup time windows (`[delayHours, maxAgeHours]`), the paid-subscriber skip switch (`skipPaidSubscribers`), and email category boundaries:

| Step ID | Name | Trigger Window (from `created_at`) | Audience & Skip Rules | Email Category | Content |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`hello`** | Step 1 · Hello Welcome | **0 – 24 hours** (queued immediately after signup / OAuth account creation; not backfilled past 24h) | Optional skip for paid subscribers (batch send skips paid/team users by default) | `""` (one-time account service guide; strictly no promotions) | Account ready + *XConnect Quickstart Guide* 3-step start (register/download/sign in) + cross-platform downloads & beta portals + Fluxgate-443 self-hosting preview + Slack support community (`{{slack_url}}`) + `support@xworktech.com` |
| **`first_steps`** | Step 2 · Getting Started & Troubleshooting | **24 – 72 hours** (can be enabled/disabled as needed) | Skips paid/team users by default per config | `tutorials` (tips and tutorials) | Core XConnect client onboarding (connector sign-in / local `+` import, Settings → Routing smart routing / global proxy, Settings → DNS DoH) and 3-step in-app self-check (Settings → Diagnostics network check & VPN conflict detection, Settings → Repair one-click DNS flush / tunnel reset, top bell & connector instant sync) + full-link mode (downloads, console, Windows DNS cleanup fix, CN all-platform guide overview, Fluxgate-443, support channel) |
| **`discover_more`** | Step 3 · Plus Annual Discount & Friend Referral | **72 – 168 hours** (day 3 through day 7 / within one week of signup; expired & cancelled past 168h) | **Enforced** skip for active paid personal subscriptions and valid team users (double-checked at enqueue + pre-send) | `offers` (discounts, plan recommendations, and promotions; auto-adds `AD:` prefix and one-click unsubscribe footer) | Direct Plus annual 20% off prompt (landing page `https://xconnect.svc.plus/panel/subscription`, no promo code; checkout price on the subscription page is authoritative) + *Quickstart Guide* referral program (10% cashback on first order + +30 days for friend's first annual plan + 3-step participation) + connection tips + support channel |

### Key Safeguards and Compliance Guarantees

1. **Strict Opt-in Compliance (Option A)**: `first_steps` belongs to `tutorials` and `discover_more` belongs to `offers`. Both strictly require the user to explicitly opt into the corresponding preference category — Root cannot enable them on the user's behalf. `discover_more` automatically prepends `AD:` to the subject and attaches email preference and one-click unsubscribe footers. It is currently enabled by default (still gated by the `offers` preference and actual subscription-page pricing).
2. **Step Independence & Frequency-Cap Exemption**: `OnboardingPredecessorSent` only enforces the `first_steps -> hello` ordering dependency; `discover_more` does not depend on `first_steps`. Onboarding steps are also exempt from the 7-day/30-day global marketing cap (`EmailFrequencyAvailable`) before dispatch (though once sent, they still count toward subsequent announcement campaign caps), preventing a 24h tutorial email from deferring the 72h–168h offer outside its window.
3. **Mid-Journey Conversion Suppression**: Even if a user was queued for Step 3 while unpaid, if they purchase a personal subscription or join an active team before actual delivery, real-time pre-send validation marks them as paid and records `suppressed` (`paid_subscriber_skipped`).
4. **Automatic Window Expiration**: If retries or delays push a delivery past `maxAgeHours` (e.g., `hello` > 24h, `discover_more` > 168h), pre-send validation automatically marks it `cancelled` (`window_expired`) so stale emails are never sent.
5. **Idempotent Deduplication**: The `email_deliveries` table preserves `dedupe_key` and the composite unique index on `(campaign_id, step_id, user_id)`, ensuring the same step is never queued twice for the same user.

---

## 2. Data Model, Bilingual Rendering, and Admin API Contract

### 1. Incremental Database Columns (Migration `2026121501_email_onboarding_automation`)

- **New columns on `email_onboarding_steps`**:
  - `subject_en TEXT NOT NULL DEFAULT ''`
  - `body_en TEXT NOT NULL DEFAULT ''`
  - `action_label_en TEXT NOT NULL DEFAULT ''`
  - `max_age_hours BIGINT NOT NULL DEFAULT 0` (`0` means unlimited; defaults: `hello=24`, `first_steps=72`, `discover_more=168`)
  - `skip_paid_subscribers BOOLEAN NOT NULL DEFAULT FALSE` (`discover_more` is enforced as `TRUE` with default `enabled=TRUE`)
- **New columns on `email_management_settings`**:
  - `slack_invite_url TEXT NOT NULL DEFAULT ''` (optional HTTPS invite URL; only `join.slack.com` or `*.slack.com` allowed)
  - `slack_invite_expires_at TIMESTAMPTZ NULL` (optional RFC3339 expiration timestamp)

### 2. Bilingual Merge Format and Template Variables

Frontend and backend share the same pure-function rule `mergeBilingual(step)`:

- **Email Subject**: If `subjectEn` is empty, use `subject`; otherwise concatenate as `subject + " | " + subjectEn`. If the merged result exceeds **200 UTF-8 bytes**, automatically fall back to `subject`.
- **Body Content**: If `bodyEn` is empty, use `body`; otherwise format as:
  ```text
  <Chinese body>

  ----------------------------------------
  English

  <English body>
  ```
- **Button Label**: If `actionLabelEn` is empty, use `actionLabel`; otherwise concatenate as `actionLabel + " / " + actionLabelEn`.
- **Send-time Variable Substitution**:
  - `{{name}}`: If username is empty, automatically falls back to the local part before `@` of the signup email.
  - `{{slack_url}}`: Reads `slackInviteUrl` from sender settings. If empty or past `slackInviteExpiresAt`, **the entire line containing `{{slack_url}}` is automatically removed** so no dead links are sent.

### 3. Admin HTTP Endpoints

- `GET /api/auth/admin/email-onboarding` & `PUT /api/auth/admin/email-onboarding/:stepId`:
  - Read/write bilingual fields, `maxAgeHours` (`0` or `delayHours < maxAgeHours <= 720`), and `skipPaidSubscribers` (`discover_more` must be `true`). `subjectEn` and `bodyEn` must either both be non-empty or both be empty.
- `POST /api/auth/admin/email-onboarding-batch/preview`:
  - Request body `{ stepIds?: string[], skipPaidSubscribers?: boolean }` (default `skipPaidSubscribers=true`).
  - Read-only scan of active, verified regular users whose signup falls within each step's `[delayHours, maxAgeHours]` window (steps without `maxAgeHours > 0` are not backfilled and are flagged `windowConfigured: false`). Returns counts for `windowMatched`, `skippedPaid`, `skippedAlreadyQueued`, `skippedIneligible`, and `eligible`.
- `POST /api/auth/admin/email-onboarding-batch/send`:
  - Requires explicit `confirm: true`, validates SMTP readiness and single-batch enqueue limit (`<= 10000`). Idempotently inserts into `email_deliveries`; if `dispatchNow !== false`, immediately runs one bounded dispatch round while the background Worker drains the rest.
- `GET/PUT /api/auth/admin/email-management`:
  - Adds optional fields `slackInviteUrl` and `slackInviteExpiresAt` without altering existing mandatory validations for company name, mailing address, contact email, and console HTTPS origin.

---

## 3. Console Workflow and Reserved Slack Extensions

1. **Bilingual Tab Editor (Chinese by Default)**:
   - Under **Email & Notifications → Welcome Onboarding**, each step card provides **中文 (default selected)** / **English** tabs via `role="tablist"` to maintain Chinese and English subjects, bodies, and button labels separately while sharing a single HTTPS action URL. A live "Bilingual Merged Preview" shows the exact concatenated output.
2. **Automated Batch Send Card**:
   - Check **Skip paid subscribers and team users** (enabled by default), click **Preview Eligible List** to verify per-step counts, then double-confirm with **Confirm Batch Enqueue & Send**.
3. **Slack Integration Extension Boundaries**:
   - **Phase 1 (current)**: Configure the dynamic invite link and expiration time under **Sender & Footer**. All onboarding templates reference `{{slack_url}}`, so rotating an expired link only requires updating one field in the console (no need to edit 6 templates or redeploy). Never hardcode active invite URLs into public repositories.
   - **Phase 2 (future extension)**: Slack Webhooks are sensitive credentials and must be injected at runtime from Vault rather than stored in `email_management_settings` columns. Asynchronous notification hooks can be attached to dispatch summaries and failure/bounce events, alongside a scheduled task to refresh `slack_invite_url`.

---

## 4. `marketing-email-service` Hybrid Scheduling Split Architecture

To reduce load on the core `accounts` service (preventing full-table scans and synchronous SMTP calls from blocking `/readyz`), marketing and onboarding capabilities have been extracted into the standalone `marketing-email-service` repository using **Cloudflare Workers edge HTTP primary execution + VPS-side Go standalone fallback (routed via Fluxgate `hybrid_proxy`)**:

1. **CF Worker Primary Execution Plane (`worker/`, `marketing-email-edge`)**:
   - Compatible with Workers Free. Serves `/healthz`, `/readyz` (Hyperdrive probe), user preference read/write and RFC 8058 one-click unsubscribe (with strict privacy headers), lightweight admin CRUD authenticated via offline Ed25519 JWKS, and single-user signup enqueue.
   - **The Worker primary path must NEVER carry direct SMTP sending or external email API credentials.**
2. **VPS-Side Go Standalone Service (Heavy Compute & All Email Delivery Channels)**:
   - Handles native `SMTP :587` STARTTLS (plus any future HTTP email proxy adapters such as Resend / Gmail REST API), large-audience scans (`campaigns/*/preview`, `launch`), batch onboarding rescans (`email-onboarding-batch/*`), and background polling dispatch (`email-dispatch`, `StartWorker`).
   - If the Worker receives a heavy or dispatch path request, it uniformly returns HTTP `503` with `X-Marketing-Fallback: origin-go`, allowing Fluxgate to transparently/circuit-break route to the Go service. Concurrent write safety across both execution planes continues to be guaranteed by shared PostgreSQL `email_recipient_leases` leases and state-machine CAS.
