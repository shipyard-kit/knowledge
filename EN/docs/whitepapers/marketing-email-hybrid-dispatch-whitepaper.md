---
title: "`marketing-email-service` Hybrid Dispatch Architecture Design: Cloudflare Workers Primary + VPS/K3s Go Independent Fallback (Based on Fluxgate `hybrid_proxy`)"
description: "Document Status: Read-Only Architecture Design Proposal | Scope: ai-workspace-services/marketing-email-service, fluxgate-hybrid-fallback, gitops/services/prod-k3s-v6, ai-workspace-services/accounts"
entity: open-platform
doc_type: whitepaper
lang: en
status: published
tags:
  - fluxgate
  - cloudflare
  - k3s
  - whitepaper
---

# `marketing-email-service` Hybrid Dispatch Architecture Design: Cloudflare Workers Primary + VPS/K3s Go Independent Fallback (Based on Fluxgate `hybrid_proxy`)

> **Document Status**: Architecture Design Proposal (Read-Only Architecture Design)  
> **Target Scope**: `ai-workspace-services/marketing-email-service`, `fluxgate-hybrid-fallback`, `gitops/services/prod-k3s-v6`, `ai-workspace-services/accounts`  
> **Prerequisite Constraints**: Do not modify any repository files; adhere to the `xworkmate-email-delivery` dual-plane constraints (DNS before credentials, single SPF record, Vault stores sensitive credentials only).

---

## 1. Current State and Constraints (Verified Facts vs Unverified Assumptions)

### 1.1 Verified Facts (Based on Repository Source and GitOps Config)

1. **`accounts` still bears the entire marketing email and onboarding sequence workload in production**:
   - In `gitops/services/prod-k3s-v6/web-saas-prod/helmrelease.yaml` (lines 215–218), the `accounts` container configures:
     - `ACCOUNTS_ENABLE_LEGACY_MARKETING_EMAIL_ROUTES: "true"`
     - `ACCOUNTS_ENABLE_MARKETING_EMAIL_WORKER: "true"`
     - `ACCOUNTS_MARKETING_EMAIL_POLL_INTERVAL: "60s"`
   - In `ai-workspace-services/accounts/cmd/accountsvc/main.go` (lines 1429–1430), both environment variables default to `true`.
   - In `accounts/api/email_campaigns.go`, `startEmailWorker()` (lines 474–514) starts a `45s`-timeout context every `pollInterval` (default `60s`), paginates `users` (100 rows per page) to run `enrollEmailOnboarding()`, then calls `dispatchEmailBatch(ctx, 10)` -> `processEmailDelivery()` to send synchronously over `SMTP`; `knowledge/docs/.../PROD-K3S-V6-Accounts纯净回归与非核心服务双形态拆分规划.md` records that this loop previously caused a `33.2s` table-scan block and dragged the `/readyz` probe down to `503`.
2. **`marketing-email-service` has completed standalone Go scaffolding, but is not yet deployed to `prod-k3s-v6`**:
   - `ai-workspace-services/marketing-email-service` already contains the full entrypoint (`cmd/marketing-email-service/main.go`), offline Ed25519 JWKS + `INTERNAL_SERVICE_TOKEN` auth (`internal/auth/verifier.go`), GORM PostgreSQL store and lease state machine (`internal/marketing/store.go`, `models.go`), background polling dispatcher (`internal/marketing/worker.go`), HTTP handlers (`internal/marketing/handlers.go`), and STARTTLS/Implicit TLS SMTP mailer (`internal/marketing/mailer.go`).
   - Searching `gitops/services/prod-k3s-v6/` for `marketing-email` yields zero matches: **neither the production K3s cluster nor Traefik / Fluxgate routes currently deploy `marketing-email-service`**.
   - **Key Historical Decision Conflict**: `marketing-email-service/README.md` (lines 7–8) and the `knowledge` planning doc (2026-11-27) previously agreed that this service would be "pure Go self-hosted (no Cloudflare Worker)", citing "CF Worker Free lacks native TCP SMTP (587/465) and free Queues". This document provides the full hybrid dispatch architecture design addressing "**whether and how to introduce Cloudflare Workers as the primary execution plane while retaining standalone Go fallback**".
3. **The boundary between transactional email and marketing email is cleanly isolated**:
   - Latency-sensitive transactional emails such as registration OTPs, email verification, password reset, and MFA recovery remain permanently inside `accounts` over direct SMTP (`xworkmate-email-delivery/SKILL.md`, `marketing-email-service/README.md`).
   - `marketing-email-service` is strictly responsible for marketing campaigns (`email_campaigns`), post-registration onboarding sequences (`email_onboarding_steps`), user preferences and RFC 8058 one-click unsubscribe (`email_preferences`, `email_preference_tokens`, `email_preference_events`), bounce/complaint suppressions (`email_suppressions`), and sender compliance footer settings (`email_management_settings`).
4. **Shared PostgreSQL and Vault / Cloudflare infrastructure are ready but carry least-privilege debt**:
   - The shared database in `prod-k3s-v6` is `postgresql-postgresql.postgresql-prod.svc.cluster.local:5432` (database name `account`).
   - `web-saas-prod/cloudflared-pg-tunnel.yaml` already deploys `cloudflared` (`cloudflared-pg-tunnel`) connecting to Cloudflare Hyperdrive (comments indicate usage for `xconnect-controller-pg` / `pg-xconnect-prod.svc.plus`); the `knowledge` doc also mentions a Tunnel/VPC path via `jp-xconnect-gateway-01` (`10.67.0.1`) -> `prod-k3s-v6 xconnect-one` (`10.67.0.2:5432`).
   - In the existing `web-saas-prod/helmrelease.yaml`, `accounts`, `billing`, and `xconnectController` still use the `POSTGRES_USER: postgres` superuser (even though `postgresql-prod/vault-secrets.yaml` already defines separation-of-duties credentials for `admin` / `operator` / `auditor`).
5. **Fluxgate dual-form hybrid routing is already live in `ingress-prod`**:
   - `gitops/services/prod-k3s-v6/ingress-prod/fluxgate-helmrelease.yaml` uses `hybrid_proxy` (`mode weighted_failover`, `daily_budget`, `fallback_on_status`, `fallback_on_header`, `retry_safe_methods GET HEAD OPTIONS`) to route `xconnect-controller`, `portal-public-config`, `task-session-orchestrator`, `xworkmate-profile-bridge`, and `content-service`.
   - `fluxgate-noncore-routes.yaml` and sibling manifests explicitly warn: **Traefik v3 forbids `spec.healthCheck` / `spec.failover.service.healthCheck` on ClusterIP Services**; failover relies on K8s `readinessProbe` and `errors.status: ["502-504"]`.
6. **Current Cloudflare DNS Email Records (`gitops/resources/*/prod/cloudflare/email-dns.yaml`)**:
   - `xworktech.com`: configured with Google Workspace MX, a single `include:_spf.google.com`, populated `google._domainkey.xworktech.com` DKIM public key, and DMARC `v=DMARC1; p=none; rua=mailto:security@xworktech.com; adkim=s; aspf=s`.
   - `svc.plus`: configured as a Google Workspace domain alias of `xworktech.com`, with MX and `include:_spf.google.com`, but **`google._domainkey.svc.plus` still has empty `content: ""`**, and there is no `resend` block (Resend never completed domain verification historically).

### 1.2 Unverified Assumptions (Must Be Verified Manually or Against Live Environment Before Implementation)

| ID | Unverified Assumption | Impact on Architecture | Verification Method |
| :--- | :--- | :--- | :--- |
| **A1** | Whether the Cloudflare account is on **Workers Free** or **Workers Paid ($5/mo)** | Free tier's `10ms` CPU and `10k ops/day` Queues restrict Worker-side batch dispatching and heavy SQL | Check Cloudflare Dashboard billing plan and `prod/serverless/cloudflare` quotas |
| **A2** | Whether a third-party HTTP email API (e.g., **Resend**) or **Gmail REST API** is approved | If only `smtp.gmail.com:587` is permitted, the Worker primary path must not carry direct SMTP sending | Product and security review decision (see Sections 5 & 10) |
| **A3** | Whether the standalone Go fallback runs in **K3s `web-saas-prod`** or on an **external VPS** | Affects Fluxgate upstream target (ClusterIP `svc.cluster.local:80` vs VPS HTTPS/WireGuard internal address) and `cloudflared` path | Check cluster memory headroom (`prod-k3s-v6` single-node free RAM vs external VPS) |
| **A4** | Which tunnel is currently active for Hyperdrive: `cloudflared-pg-tunnel` (`web-saas-prod`) or `xconnect-one` forwarding | Determines the Tunnel ID / VPC Service target bound to Hyperdrive | Inspect Cloudflare Zero Trust Tunnels and Hyperdrive Config |
| **A5** | Whether the production `account` DB already has all 9 marketing tables and indexes migrated (especially `email_recipient_leases`) | Missing tables or composite indexes make Hyperdrive queries prone to hitting the 60s timeout | Read-only check by `operator`/`auditor` of PG `\dt email_*` and query plans |

---

## 2. Responsibility Split (CF Worker Primary vs VPS/K3s Go Independent Fallback)

Given Cloudflare Workers runtime constraints and the workload profile of `marketing-email-service`, **not all logic should be moved verbatim into a Worker**. Instead, execution planes should follow the principle of "**push lightweight I/O to the edge; keep heavy state/SMTP on origin**":

### 2.1 Cloudflare Worker (Primary Execution Plane: `marketing-email-edge`)

Suitable for **low-CPU, short-transaction, public/lightweight admin endpoints and async dispatch via HTTP Email API**:

1. **Public Self-Service and Compliance Endpoints (high concurrency / low latency / end-user facing)**:
   - `GET /api/auth/email-preferences` (supports `?key=<opaque_token>` or `Bearer`/`xc_session` JWT)
   - `PUT /api/auth/email-preferences` (optimistic-lock `version` CAS + writes `email_preference_events` audit event)
   - `POST /api/auth/email-unsubscribe` (RFC 8058 One-Click Unsubscribe, idempotently clears marketing subscriptions and records audit event)
   - Must preserve privacy headers: `Cache-Control: no-store`, `Referrer-Policy: no-referrer`, `X-Robots-Tag: noindex, nofollow`.
2. **Root Admin Lightweight CRUD (offline JWKS verification + short Hyperdrive queries)**:
   - `GET/POST/PUT /api/auth/admin/email-campaigns`, `POST .../cancel`
   - `GET /api/auth/admin/email-campaigns/:campaignId/deliveries`
   - `POST /api/auth/admin/email-deliveries/:deliveryId/retry`, `.../confirm-accepted`
   - `GET/PUT /api/auth/admin/email-onboarding`, `.../email-onboarding/:stepId`
   - `GET/PUT /api/auth/admin/email-suppressions`
   - `GET/PUT /api/auth/admin/email-management`, `POST .../preview`
   - `POST /api/internal/marketing-email/onboarding/enroll` (single-user post-signup real-time insert of up to 3 `email_deliveries` rows)
   - Note: The Worker uses WebCrypto (`crypto.subtle.importKey('jwk', ...)`) to fetch and cache `ACCOUNTS_JWKS_URL` (Ed25519), and queries `users` and `account_quota_states` via Hyperdrive to verify `active`, `suspended`, `role=root`, and `ReadOnly`.
3. **Lightweight Dispatch Orchestration (only when HTTP Email API is enabled)**:
   - **Cron Triggers** (`scheduled()`, max granularity `* * * * *`, i.e., once per minute, aligned with `MARKETING_EMAIL_POLL_INTERVAL=60s`): claims a bounded small batch (e.g., `limit=5`~`10` due `email_deliveries`), dispatches via `fetch()` to an HTTP Email API (such as Resend / Gmail REST API), and writes back status.
   - **Cloudflare Queues (optional enhancement, Paid plan recommended)**: Worker pushes claimed or newly enqueued `delivery_id` items to a Queue; consumers dispatch asynchronously with built-in exponential backoff and Dead-Letter Queue (DLQ).

### 2.2 VPS / K3s Go Independent Service (Fallback & Heavy-State Plane: `marketing-email-service`)

The following workloads **must** remain on the VPS or K3s Go independent service (even when the primary route enables CF Worker):

1. **Native TCP SMTP (`:587` STARTTLS / `:465` Implicit TLS) Delivery**:
   - Although Cloudflare Workers `connect()` (`cloudflare:sockets`) technically permits port `587` (`secureTransport: "starttls"` + `socket.startTls()`) and port `465` (`secureTransport: "on"`), blocking only port `25` ([Cloudflare TCP Sockets Docs](https://developers.cloudflare.com/workers/runtime-apis/tcp-sockets/)), running `smtp.gmail.com:587` directly from a Worker suffers four fatal flaws:
     1. Without persistent SMTP connection pooling, every invocation must execute full TCP + `EHLO` + `STARTTLS` + TLS handshake + `AUTH PLAIN` + `DATA` + `QUIT`, easily timing out on the Free tier's `10ms` CPU budget;
     2. Shared Cloudflare edge egress IPs frequently trigger Gmail anti-spam controls or `proxy request failed` rejections;
     3. Cannot reuse Go stdlib `net/smtp` + `textproto.Error` for exact `4xx`/`5xx` classification;
     4. Conflicts with `xworkmate-email-delivery`, which mandates fixed `tls.mode = starttls` + fixed trusted origin egress IP.
   - **Conclusion**: As long as delivery still relies on `smtp.gmail.com:587`, actual SMTP sending **must** be performed by Go `marketing-email-service`.
2. **Large-Scale Audience Scan and Materialization**:
   - `CollectEmailRecipients()` in `POST /api/auth/admin/email-campaigns/:campaignId/preview` and `.../launch` paginates all `users` (200 per page, capped at 10,000 recipients), checking `network_team_members`, `network_teams`, `subscriptions`, joined `finance_invoices` latency queries (`ReferralExtensionEnd`), `email_suppressions`, `email_blacklist`, `email_preferences`, and `EmailFrequencyAvailable`, then batch-inserts up to 10,000 `email_deliveries` on `launch`.
   - Subrequest and query counts vastly exceed Free tier limits (`50 subrequests`, `10ms CPU`), and a single request can easily breach Hyperdrive's **60-second single-query/statement timeout** ([Hyperdrive Limits](https://developers.cloudflare.com/hyperdrive/platform/limits/)). This path must therefore route straight to the Go origin.
3. **Write-Heavy Full-Table Onboarding Reconciliation and Lease Sweep Loops**:
   - `ListUsersPage(ctx, after, 100)` + `EnrollEmailOnboarding` inside `RunTick()` constitutes periodic high-DB-write load and must not burn Cloudflare Hyperdrive's daily `100k` query quota (Free) or Workers request quotas.
4. **Full-Surface Deterministic Fallback**:
   - Whenever the CF Worker trips `daily_budget`, suffers Hyperdrive/Tunnel jitter, or returns `429`/`5xx`/`522`/`524`, Go `marketing-email-service` seamlessly takes over all HTTP and background worker traffic.

### 2.3 Route Responsibility Matrix

| Capability / Route | Primary Plane | Fallback / Pinned Origin | Rationale & Constraints |
| :--- | :--- | :--- | :--- |
| `GET/PUT /api/auth/email-preferences` | **CF Worker** | Go standalone service | Read-heavy user self-service, short txn + `version` CAS |
| `POST /api/auth/email-unsubscribe` | **CF Worker** | Go standalone service | RFC 8058 idempotent unsubscribe; edge HA (works even during brief K3s maintenance) |
| `GET/POST/PUT /api/auth/admin/email-campaigns*` (excl. preview/launch) | **CF Worker** | Go standalone service | Lightweight CRUD + offline JWKS verification |
| `POST .../email-campaigns/:id/preview` & `.../launch` | **Go standalone (pinned)** | — | Full-table audience scan (up to 10k users) + large batch insert txn |
| `GET/PUT /api/auth/admin/email-onboarding*`, `suppressions`, `management*` | **CF Worker** | Go standalone service | Lightweight admin reads and config updates |
| `POST /api/auth/admin/email-dispatch`, `POST /api/internal/marketing-email/dispatch` | **Go standalone** (SMTP mode) / **CF Worker** (HTTP API mode) | Go standalone service | Depends on chosen delivery channel; SMTP must stay on Go |
| `POST /api/internal/marketing-email/onboarding/enroll` | **CF Worker** | Go standalone service | Single-user signup trigger, max 3 inserts |
| Background periodic table scan (`EnrollEmailOnboarding` full reconciliation) | **Go standalone** | — | Avoids consuming Hyperdrive query quota |
| Background delivery (`DispatchBatch`) | **Active-active / mode switch** (Worker Cron/Queue via HTTP API; or pure Go `StartWorker` via SMTP) | Go standalone service | Mutually exclusive via `email_recipient_leases` to prevent duplicates |

---

## 3. Fluxgate Hybrid Routing, Health Checks, and Failover

### 3.1 K3s Ingress and Fluxgate Dual-Layer Topology

Following `fluxgate-hybrid-fallback/docs/roadmap-v0.3.0.md` Feature 6: **Fluxgate is a non-intrusive enhancement in front of / alongside `traefik-ingress`, never a replacement for `traefik-ingress`**.

```mermaid
flowchart LR
    Client["Public Clients / Admin Console / Mail Client"] -->|"HTTPS 443 (accounts.svc.plus)"| Traefik["traefik-ingress (ingress-prod)<br/>IngressRoute priority=250"]
    
    Traefik -->|"TraefikService failover<br/>(errors: 502-504)"| Fluxgate["Fluxgate (ingress-prod)<br/>Pingora HTTP :8080 (<25MiB RSS)"]
    Traefik -.->|"Fluxgate fault / Pod NotReady / 502-504<br/>Auto direct fallback"| GoSvc["Go marketing-email-service<br/>(K3s ClusterIP or VPS upstream)"]

    Fluxgate -->|"Heavy paths direct (preview/launch/dispatch)"| GoSvc
    Fluxgate -->|"hybrid_proxy (weight 100, daily_budget 85000)<br/>HTTPS + SNI + Host rewrite"| CFW["CF Worker Primary<br/>(marketing-email-edge.*.workers.dev)"]
    Fluxgate -->|"weight 0 fallback / 429,5xx,522,524 /<br/>X-Marketing-Fallback=origin-go"| GoSvc
```

> [!IMPORTANT]
> **Traefik v3 ClusterIP Probe Constraint (Verified)**:  
> `fluxgate-noncore-routes.yaml` and `fluxgate-console-routes.yaml` explicitly document that **Traefik v3 forbids configuring `spec.failover.service.healthCheck` on ClusterIP Services in a `TraefikService`**. Therefore, HA from `traefik-ingress` -> `fluxgate` relies on:
> 1. Native Kubernetes `readinessProbe` (`GET /healthz`) to remove unhealthy Fluxgate Pods from the EndpointSlice;
> 2. `TraefikService` configuring `errors.status: ["502-504"]`, transparently falling back to Go `marketing-email-service` (during transition cutover waves, fallback can even temporarily target `web-saas-accounts:80`).

### 3.2 Health Check Endpoint Contract (`/healthz` and `/readyz`)

| Component | `/healthz` (Liveness / Traefik probe) | `/readyz` (Readiness / Dependency check) | Failure Behavior |
| :--- | :--- | :--- | :--- |
| **Fluxgate (`ingress-prod`)** | `respond "ok" 200` (Pingora process alive) | K8s `readinessProbe` -> `:8080/healthz` | Pod removed; Traefik `TraefikService` falls straight through to `fallback` |
| **CF Worker (`marketing-email-edge`)** | Returns `200 {"status":"ok","executor":"cf-worker","mode":"http-api\|api-only"}` | Checks `env.HYPERDRIVE` (`SELECT 1`, 1.5s timeout) + JWKS reachability + Email API Key presence; returns `503` with `X-Marketing-Fallback: origin-go` if unavailable | Fluxgate matches `503` or `X-Marketing-Fallback=origin-go` and falls back to Go (idempotent requests) or trips passive circuit breaker |
| **Go `marketing-email-service`** | `handlers.go:78` returns `200 {"status":"ok","senderReady":bool,"workerEnabled":bool}` | `handlers.go:89` executes `Store().Ping(2s)`; returns `503 {"status":"not_ready","database":"unavailable"}` if DB unreachable | K8s marks Pod `NotReady` and stops routing traffic |

### 3.3 Declarative Fluxgate Configuration Design (`Fluxgatefile` + `TraefikService`)

#### A. `gitops/services/prod-k3s-v6/ingress-prod/fluxgate-marketing-email-routes.yaml` (Conceptual Design)
- `IngressRoute` matches `Host(\`accounts.svc.plus\`)` and paths:
  - `Path(\`/api/auth/email-preferences\`)`
  - `Path(\`/api/auth/email-unsubscribe\`)`
  - `PathPrefix(\`/api/auth/admin/email-\`)`
- `priority: 250` (higher than default priority of the fallback `accounts` route in `prod-platform-routes` and legacy routes).
- Points to `TraefikService` `fluxgate-marketing-email-failover`:
  - Primary service: `fluxgate:8080`
  - Fallback service: `web-saas-marketing-email.web-saas-prod.svc.cluster.local:80` (if Go runs on an external VPS, target via `ExternalName` or Traefik `ServersTransport` HTTPS to the VPS internal/public endpoint)
  - `errors.status: ["502-504"]`

#### B. `accounts.svc.plus` Site Block Extension in `fluxgate-helmrelease.yaml` (Conceptual Design)
```caddyfile
# 1) Heavy compute / large txn / direct SMTP paths: pin directly to Go standalone origin (prevents Hyperdrive 60s timeout & Worker 10ms CPU truncation)
@marketing_origin_only path /api/auth/admin/email-campaigns/*/preview /api/auth/admin/email-campaigns/*/launch /api/auth/admin/email-dispatch /api/internal/marketing-email/dispatch
handle @marketing_origin_only {
    reverse_proxy http://web-saas-marketing-email.web-saas-prod.svc.cluster.local:80
}

# 2) Edge-first dual-form hybrid paths: preferences/unsubscribe + lightweight admin CRUD + single-user enroll
@marketing_dual path /api/auth/email-preferences /api/auth/email-unsubscribe /api/auth/admin/email-campaigns* /api/auth/admin/email-deliveries* /api/auth/admin/email-onboarding* /api/auth/admin/email-suppressions /api/auth/admin/email-management* /api/internal/marketing-email/onboarding/enroll
handle @marketing_dual {
    hybrid_proxy {
        mode weighted_failover
        sticky_key header(Authorization)
        retry_safe_methods GET HEAD OPTIONS

        upstream cf_worker https://marketing-email-edge.manbuzhe2008.workers.dev {
            weight 100
            rewrite_host marketing-email-edge.manbuzhe2008.workers.dev
            header_up X-Forwarded-By fluxgate-hybrid
            connect_timeout 1500ms
            read_timeout 5000ms
            daily_budget 85000
            fallback_on_status 429 500 501 502 503 504 522 524
            fallback_on_header X-Marketing-Fallback=origin-go
        }

        upstream go_origin http://web-saas-marketing-email.web-saas-prod.svc.cluster.local:80 {
            weight 0
            role fallback
            connect_timeout 2000ms
            read_timeout 15000ms
        }
    }
}
```

### 3.4 Circuit Breaker and Non-Idempotent Write Method Safety Boundary (Critical Detail)

Inspection of `fluxgate-hybrid-fallback/src/hybrid/mod.rs` lines 68–95 and `roadmap-v0.3.0.md` lines 574–576 establishes:
1. **In-request transparent retry is restricted to idempotent methods**: `hybrid_proxy` defaults `retry_safe_methods` to `GET HEAD OPTIONS`. When `cf_worker` returns `429`/`5xx`/`522`/`524` or `X-Marketing-Fallback: origin-go` before response headers are written, Fluxgate automatically retries idempotent requests against `go_origin`, trips the passive circuit breaker (`Open -> Half-Open`), and sends subsequent new requests directly to `go_origin`.
2. **`POST` / `PUT` write requests must NEVER be blindly replayed**: If `POST /api/auth/admin/email-campaigns` (create draft) times out after CF Worker has already written to PG, blind replay would create duplicate drafts. Therefore:
   - Write requests hitting network disconnects are **not replayed cross-origin within the same request**; instead, the passive circuit breaker routes the **next request** to `go_origin`;
   - **Sole nuance**: `POST /api/auth/email-unsubscribe` is idempotent in SQL (`ON CONFLICT (user_id) DO UPDATE`), yet to keep standards uniform it is still recommended to retain `retry_safe_methods GET HEAD OPTIONS` and rely on passive circuit breaking and client retry (because Fluxgate currently scopes `retry_safe_methods` by HTTP method, not by path, **keeping `GET HEAD OPTIONS` is safest**).
3. **Daily quota soft breaker (`daily_budget 85000`)**: Leaves `15,000/day` headroom below Workers Free's `100,000 req/day` for Cron Triggers, `/readyz` probes, and sibling Workers; hitting `85,000` zeroes `cf_worker`'s effective weight automatically until UTC `00:00` reset.

---

## 4. Dual-Executor Concurrency Safety (`email_recipient_leases` and CAS State Machine)

Whenever two potential dispatch executors coexist (e.g., Cloudflare Worker Cron/Queue and VPS/K3s Go Worker, or overlapping canary windows), **preventing duplicate marketing emails to the same user** depends entirely on atomic locking and CAS state transitions in the shared PostgreSQL database (already implemented in `marketing-email-service/internal/marketing/store.go` lines 476–620 and `accounts/internal/service/email_campaigns.go` lines 346–449).

### 4.1 Shared State Machine and Two-Phase Lease Transitions

```mermaid
stateDiagram-v2
    [*] --> queued: NewEmailDelivery()<br/>dedupe_key unique constraint
    queued --> processing: ClaimEmailDelivery()<br/>Txn: grab email_recipient_leases(user_id) + CAS status IN ('queued','retry')
    retry --> processing: ClaimEmailDelivery()
    processing --> retry: Expired lease sweep (lease_until < now)<br/>or DeferEmailDelivery() / transient error (4xx)
    processing --> suppressed: Eligibility / consent / blacklist / frequency check failed
    processing --> cancelled: Campaign cancelled / onboarding step disabled
    processing --> sending: MarkEmailSending()<br/>CAS: status='processing' AND lease_token=$tok AND lease_until>now<br/>+ re-check suppression & consent version
    sending --> sent: FinishEmailDelivery('sent')<br/>Write sent_at + release lease
    sending --> retry: Confirmed unsent (SMTP 4xx / HTTP 429,503)<br/>attempts < 3 + release lease
    sending --> failed: Confirmed permanent reject (SMTP 5xx / HTTP 400,422)<br/>or attempts >= 3 + release lease
    sending --> uncertain: Unknown timeout / crash (lease_until < now)<br/>Blocks future marketing sends for user (uncertain > 0)
    uncertain --> sent: ConfirmEmailAcceptance()<br/>Admin or Provider API confirms delivered
    uncertain --> retry: RetryEmailDelivery(ackUnknown=true)<br/>Admin confirms undelivered & resets
```

### 4.2 Why Concurrent Dual-Executor Operation Cannot Cause Duplicate Sends

1. **Enqueue-Level Deduplication (`email_deliveries`)**:
   - Unique index on `dedupe_key` (`campaign:<campaign_id>:<user_id>` or `onboarding:<step_id>:<user_id>`) plus composite unique index `idx_email_delivery_identity (campaign_id, step_id, user_id)` with `ON CONFLICT DO NOTHING` guarantees at most one delivery row per campaign/step per user.
2. **Per-User Concurrency Mutex (`email_recipient_leases`)**:
   - `ClaimEmailDelivery` executes inside a single PostgreSQL transaction:
     ```sql
     INSERT INTO email_recipient_leases (user_id, token, expires_at)
     VALUES ($1, $2, $3)
     ON CONFLICT (user_id) DO UPDATE
       SET token = EXCLUDED.token, expires_at = EXCLUDED.expires_at
       WHERE email_recipient_leases.expires_at < $4;
     ```
   - Only the executor observing `RowsAffected == 1` proceeds to update `email_deliveries` (`WHERE id = $1 AND status IN ('queued', 'retry') AND due_at <= $2`). If the Worker and Go process scan the same candidate batch in the same millisecond, PostgreSQL row locks guarantee **exactly one transaction acquires the lease and moves status to `processing`**; the other receives `ErrEmailQueueConflict` and skips the candidate.
3. **Final Pre-Send Fencing Token (`MarkEmailSending`)**:
   - Even if executor A stalls during `processing` past the `2-minute` lease (`lease_until` expires) and the sweeper resets it to `retry` so executor B takes over, when executor A wakes up it must execute `MarkEmailSending`, whose `WHERE id = $1 AND status = 'processing' AND lease_token = $2 AND lease_until > now()` matches `RowsAffected == 0` and atomically aborts — **an email can never be sent after losing the lease**.
4. **Critical Hyperdrive Transaction-Pooling Constraints**:
   - When connecting to PostgreSQL through Cloudflare Hyperdrive, Hyperdrive runs in **Transaction Pooling mode** ([How Hyperdrive Works](https://developers.cloudflare.com/hyperdrive/concepts/how-hyperdrive-works/)).
   - `ClaimEmailDelivery`, `MarkEmailSending`, and `FinishEmailDelivery` rely purely on short standard transactions and row-level CAS — they use **neither** cross-transaction `SET` state **nor** session-level `pg_advisory_lock` (Hyperdrive explicitly does not support session-level advisory locks, and drivers should keep prepared statements enabled by default).
   - **Safety Prerequisite**: Per-request/Cron send timeout on CF Worker must be strictly capped at **`<= 25s`** (well below the `2-minute` `lease_until` window and Hyperdrive's `60s` query cap), ensuring sending never crosses lease expiration.

### 4.3 Cross-Executor `uncertain` State Handling

The current Go implementation (`worker.go:645`) transitions unknown network/timeout errors (non-`textproto.Error`) to `uncertain`. Whenever a user has even a single row with `status = 'uncertain'`, `EmailFrequencyAvailable()` (`store.go:448-453`) immediately freezes all further marketing emails for that user until resolved manually via `confirm-accepted` or `retry (acknowledgeUnknown=true)`.

Under a hybrid dual-executor architecture, two non-breaking observability columns should be added to `email_deliveries` (applied first via migration script by `operator`, keeping Worker/Go backward-compatible):
1. **`executor_id` / `channel`**: Records whether `cf-worker:resend` or `go-origin:smtp` initiated the send, preventing operators from hunting in Go logs for Worker-sent `uncertain` rows.
2. **`provider_message_id`**:
   - **Decisive Advantage of HTTP Email APIs (e.g., Resend)**: Sending `POST /emails` includes a deterministic `Idempotency-Key: <delivery.id>:<attempts>` header. If the Worker times out into `uncertain`, Go background reconciliation or Worker retry can safely resend with the identical `Idempotency-Key` (provider guarantees idempotent non-duplication), or query the provider API receipt to auto-converge `uncertain` → `sent` without human guesswork.
   - **SMTP Channel**: Gmail SMTP provides no delivery-status lookup API by `Message-ID`; `uncertain` rows must continue requiring manual confirmation (`confirm-accepted`) with automatic retry forbidden.

---

## 5. Delivery Channel Comparison and SPF / DKIM / DMARC Impact

### 5.1 Channel Capability and Cloudflare Workers Compatibility Matrix

| Dimension | Gmail SMTP (`smtp.gmail.com:587` STARTTLS) | CF Workers TCP `connect()` Direct SMTP | Resend HTTP API (`fetch`) | Gmail REST API (`fetch` OAuth2) | MailChannels | Cloudflare Email Service (Email Sending) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Executor Fit** | **Go standalone exclusive** | Technically possible but **strongly discouraged** | **CF Worker top pick** (also usable from Go) | Usable from CF Worker / Go | Free tier discontinued | Requires Paid plan |
| **Protocol & Port Limits** | `net/smtp` + `STARTTLS :587` (prod-verified) | Port `25` blocked; `:587` (`starttls`) & `:465` (`on`) allowed | HTTPS `443` `fetch()` | HTTPS `443` `fetch()` | HTTPS `443` `fetch()` | Workers Binding `env.SEND_EMAIL.send()` / REST / SMTP |
| **Workers Plan Limits** | No CF limit (uses VPS/K3s egress) | Free `10ms` CPU risks TLS+AUTH handshake timeouts; no pooling | Free works for single sends; Paid recommended for batches | OAuth2 token cached in KV; Paid recommended for batches | **Free CF Workers integration ended 2024-06-30**; paid only | **Free only sends to verified owned addresses**; cannot reach external users |
| **Idempotency & `uncertain` Reconciliation** | No `Idempotency-Key`; timeout forces `uncertain` | Same, plus higher disconnect likelihood | Supports `Idempotency-Key` + bounce Webhook into `email_suppressions` | Returns Gmail Message ID, but no standard send idempotency key | Paid plans only | Emits delivery events, gated by Paid tier |
| **Daily Quota & Cost** | Google Workspace ~2,000/day (zero marginal cost on existing account) | Same + high Gmail anti-abuse risk | Free: 3,000/mo (100/day); Pro: $20/mo for 50k | Shares same 2,000/day Google Workspace account quota | Paid tiers | Requires Workers Paid ($5/mo) + usage billing |
| **Alignment with `xworkmate-email-delivery`** | **100% reuses existing stack** | Violates fixed trusted egress & clean TLS constraints | Needs new ESP credentials & DNS changes | Reuses Google Workspace, no new ESP, but adds OAuth2 token lifecycle | Not applicable | Requires switching sending path & DNS config |

### 5.2 DNS Plane Impact Analysis (SPF / DKIM / DMARC)

Strictly per `xworkmate-email-delivery/SKILL.md` and live GitOps declarations (`gitops/resources/xworktech.com/prod/cloudflare/email-dns.yaml`, `gitops/resources/svc.plus/prod/cloudflare/email-dns.yaml`):

1. **Absolute Rule: DNS Must Take Effect Before Credentials**
   - Never enable sending on a new channel in Worker or Go before completing `gitops -> platform-ops-toolkit (configure-email-dns.yaml) -> playbooks (configure_email_dns.yml)` reconciliation.
2. **Never Publish a Second `v=spf1` Record (RFC Iron Rule)**:
   - Both `xworktech.com` and `svc.plus` currently carry exactly one Google Workspace SPF (`include:_spf.google.com`).
   - If a Worker later adopts the **Resend HTTP API**, do **not** add a second `v=spf1` TXT record. Use **subdomain Return-Path isolation** (e.g., `bounce.xworktech.com` / `send.svc.plus` as Resend's custom sending domain with dedicated MX/SPF + DKIM) so that:
     - Apex domains (`xworktech.com` / `svc.plus`) keep their `v=spf1` pristine;
     - If strict apex alignment (`aspf=s`) is required, the reconciler must merge the needed `include` into the single existing `v=spf1` record inside `email-dns.yaml`.
3. **Default Sending Domain Is Locked to `xworktech.com` (No Need to Backfill `svc.plus` DKIM)**:
   - `xworktech.com` already has complete Google Workspace MX, single SPF (`include:_spf.google.com`), `google._domainkey.xworktech.com` DKIM public key, and DMARC records.
   - Default sender identity is standardized on `no-reply@xworktech.com`; **backfilling Google Workspace DKIM on `svc.plus` (`google._domainkey.svc.plus`) is not a launch blocker**. Only if a non-Google ESP (like Resend) is added later should its ESP DKIM be reconciled via a Return-Path subdomain.
4. **Zero-DNS-Change Advantage of Gmail REST API**:
   - If **Gmail REST API** (rather than Resend) is ever enabled on the VPS Go proxy side, outbound mail still originates from Google Workspace infrastructure, **completely reusing `xworktech.com`'s Google MX + `include:_spf.google.com` + `google._domainkey`** with zero new ESP entries in DNS.

---

## 6. Credential Flow and Least-Privilege Database Isolation

### 6.1 Dual-Plane Credential Injection (Zero Plaintext in Git)

```mermaid
flowchart TB
    Vault["HashiCorp Vault KV v2 (vault.svc.plus)"]
    
    subgraph K8s["K3s / VPS Go Standalone Service Credential Flow"]
        ESO["External Secrets Operator<br/>JWT Auth (jwt-prod-k3s-prod-k3s-v6)"]
        K8sSec["K8s Secret: marketing-email-secrets<br/>+ marketing-email-db-runtime"]
        GoApp["Go marketing-email-service"]
        ESO --> K8sSec --> GoApp
    end

    subgraph CF["Cloudflare Worker Credential Flow"]
        CI["GitHub Actions OIDC<br/>(platform-ops-toolkit)"]
        CFSec["CF Worker Secrets (wrangler secret put)<br/>+ Hyperdrive Connection String"]
        Worker["CF Worker: marketing-email-edge"]
        CI --> CFSec --> Worker
    end

    Vault -->|"kv/data/prod/platform/smtp/google<br/>(platform scope)"| ESO
    Vault -->|"kv/data/prod/accounts/runtime<br/>(INTERNAL_SERVICE_TOKEN)"| ESO
    Vault -->|"kv/data/prod/database/postgresql/marketing-email-go"| ESO
    Vault -->|"kv/data/prod/serverless/marketing-email<br/>(RESEND_API_KEY / GMAIL_OAUTH / INTERNAL_SERVICE_TOKEN)"| CI
    Vault -->|"kv/data/prod/database/postgresql/marketing-email-edge"| CI
```

- **Vault Path and Scope Constraints**:
  - SMTP credentials continue reusing `kv/data/prod/platform/smtp/google` (`platform` scope, 16-char spaceless App Password, per `xworkmate-email-delivery`); **CF Worker must NEVER hold Google SMTP App Passwords**.
  - If the Worker enables Resend, store the API key at `kv/data/prod/serverless/marketing-email` (`RESEND_API_KEY`) and push it to Cloudflare Worker Secrets via CI OIDC without touching local plaintext files.
  - Keep `INTERNAL_SERVICE_TOKEN` and `ACCOUNTS_JWKS_URL` (`https://accounts.svc.plus/.well-known/jwks.json`) identical across Worker and Go so internal calls fail over cleanly.

### 6.2 Least-Privilege Hyperdrive / PostgreSQL Role Separation (Hard Security Requirement)

> [!CAUTION]
> **NEVER use the `postgres` superuser inside Cloudflare Hyperdrive!**  
> Using `POSTGRES_USER: postgres` for `accounts`/`xconnectController` in `web-saas-prod/helmrelease.yaml` is existing technical debt slated for remediation. Adding any new connection for `marketing-email-service` (especially via Cloudflare Edge Hyperdrive) **must enforce role separation and least privilege**:

1. **Create Dedicated Restricted Database Roles**:
   - `marketing_email_edge` (for CF Hyperdrive; password in Vault `kv/data/prod/database/postgresql/marketing-email-edge`)
   - `marketing_email_go` (for K3s/VPS Go service; password in Vault `kv/data/prod/database/postgresql/marketing-email-go`)
2. **Disallow DDL and Out-of-Scope Table Access**:
   - Both roles must have `NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS`.
   - **Enforce `MARKETING_EMAIL_SCHEMA_MANAGED=true` in production**, disabling startup GORM `AutoMigrate`; all DDL executes exclusively through `operator`/`postgres` migration jobs.
3. **Read-Only Convergence Across Service Tables (Column-Level / View Isolation)**:
   - `marketing_email_edge` must **never** receive `INSERT`/`UPDATE`/`DELETE` on `accounts`-domain tables and must **never** read sensitive auth columns like `users.password_hash`, `mfa_secret`, or `oauth_tokens`:
     - Grant `SELECT` only on necessary `users` columns (`uuid, username, email, email_verified_at, role, groups, active, created_at, subscription_valid_from, subscription_valid_until`) or expose a dedicated read-only view `v_marketing_account_users`;
     - Grant `SELECT (user_id, suspend_state)` on `account_quota_states`;
     - Grant `SELECT` on `email_blacklist`, `network_teams`, `network_team_members`, and `subscriptions` (`marketing_email_edge` needs zero access to `finance_*` / `referral_*` because heavy audience scanning stays pinned to the Go origin!).
4. **Scoped DML on the 9 Marketing Tables**:
   - Grant `SELECT, INSERT, UPDATE, DELETE` solely on `email_campaigns`, `email_onboarding_steps`, `email_deliveries`, `email_recipient_leases`, `email_suppressions`, `email_management_settings`, `email_preferences`, `email_preference_tokens`, and `email_preference_events` (note: grant `SELECT, INSERT` only on `email_preference_events` to preserve an immutable audit log).
5. **Connection Pool Isolation and Limits**:
   - Apply role-level caps to `marketing_email_edge`: `ALTER ROLE marketing_email_edge CONNECTION LIMIT 20; ALTER ROLE marketing_email_edge SET statement_timeout = '15s';`, preventing edge traffic spikes from exhausting `postgresql-prod` connections (whose Pod memory limit is currently just `512Mi`).

---

## 7. Migration and Cutover Plan from the Built-In `accounts` Worker

### 7.1 Single-Writer and Progressive Takeover Principles

1. Throughout migration, the built-in `startEmailWorker` inside `accounts` and the standalone `marketing-email-service` worker **must not simultaneously run blind full-table scans**. Follow strict single-writer cutover: stop the `accounts` worker first, then start the new worker (even though `email_recipient_leases` guards against duplicates, single-writer cutover ensures clean observability and eliminates the `33s` lock contention inside `accounts`).
2. **Zero Impact on `accounts` Transactional Email**: Disabling `ACCOUNTS_ENABLE_MARKETING_EMAIL_WORKER` and `ACCOUNTS_ENABLE_LEGACY_MARKETING_EMAIL_ROUTES` does **not** affect registration OTPs, email verification, password recovery, or MFA recovery inside `accounts`.

### 7.2 Exact Cutover Sequence

1. **Pre-Flight Readiness**:
   - Verify all 9 marketing tables and indexes exist in PostgreSQL; create least-privilege roles `marketing_email_go` and `marketing_email_edge`;
   - Confirm sender identity stays locked on DKIM/SPF/DMARC-complete `no-reply@xworktech.com` (if a non-Google ESP like Resend is added later, complete subdomain Return-Path and DKIM DNS reconciliation first).
2. **Deploy Standalone Go `marketing-email-service` (Silent Standby)**:
   - Deploy `marketing-email-service` in K3s `web-saas-prod` (or standalone VPS) with `MARKETING_EMAIL_SCHEMA_MANAGED="true"`, `MARKETING_EMAIL_WORKER_ENABLED="false"`, and `SMTP_TLS_MODE="starttls"`.
   - Verify `/healthz` (`senderReady: true, workerEnabled: false`) and `/readyz` (`200 database: ok`).
3. **Deploy CF Worker (Cron Off) and Attach to Fluxgate (0% Weight Start)**:
   - Deploy `marketing-email-edge` (`crons = []`), verifying `/healthz` and `/readyz` (Hyperdrive connectivity).
   - Apply `fluxgate-marketing-email-routes.yaml` (priority 250) in `ingress-prod`, pinning `@marketing_origin_only` to Go and initializing `@marketing_dual` to `cf_worker weight 0`, `go_origin weight 100`.
   - **Verify HTTP Cutover**: All `/api/auth/email-preferences`, `/api/auth/email-unsubscribe`, and `/api/auth/admin/email-*` requests now bypass `accounts` and are served by Go `marketing-email-service`.
4. **Single-Writer Background Worker Cutover (Eliminate `accounts` Blocking)**:
   - Update `gitops/services/prod-k3s-v6/web-saas-prod/helmrelease.yaml`: set `ACCOUNTS_ENABLE_MARKETING_EMAIL_WORKER: "false"` and wait for `accounts` rolling restart.
   - Wait past one lease window (`>= 2 minutes`) and confirm read-only that no stale expired `processing`/`sending` rows remain in `email_deliveries` (or let the new worker sweep them).
   - Set `MARKETING_EMAIL_WORKER_ENABLED="true"` on Go `marketing-email-service`; observe `15–30 minutes` confirming onboarding reconciliation and SMTP delivery succeed while the `33s` block disappears from `accounts` logs.
5. **Enable Fluxgate Hybrid Canary (Promote CF Worker to Primary)**:
   - Via GitOps, update the Fluxgate ConfigMap (5s `ArcSwap` zero-downtime hot reload) shifting `@marketing_dual` weights `10/90 -> 50/50 -> 100/0` (`cf_worker: 100, go_origin: 0`).
   - If CF Worker delivery (HTTP Email API) is approved, enable Cron Triggers / Queue Consumers now while deciding whether to keep Go solely as fallback (`MARKETING_EMAIL_WORKER_ENABLED=false` or `onboarding-only` reconciliation) or active-active via `email_recipient_leases`.
6. **Retire Legacy `accounts` Routes**:
   - After `48–72 hours` of clean stability, set `ACCOUNTS_ENABLE_LEGACY_MARKETING_EMAIL_ROUTES` to `"false"` (remove legacy source in Wave 4).

### 7.3 Emergency Rollback Sequence

1. **Edge CF Worker Fault (Second-Level Mitigation)**:
   - Set `cf_worker` weight to `0` in Fluxgate ConfigMap (5s hot reload), or stop/scale down `fluxgate` so `TraefikService` falls straight through to Go `marketing-email-service` on `502-504`.
   - If CF Worker Cron is active, clear `crons` in `wrangler.toml` and redeploy immediately.
2. **Go `marketing-email-service` Fault (Minute-Level Rollback to `accounts`)**:
   - While `ACCOUNTS_ENABLE_LEGACY_MARKETING_EMAIL_ROUTES` remains `"true"`, suspend/delete the `IngressRoute` in `fluxgate-marketing-email-routes.yaml` to revert traffic immediately to `web-saas-accounts` in `prod-platform-routes`.
   - Restore `ACCOUNTS_ENABLE_MARKETING_EMAIL_WORKER: "true"` in `web-saas-prod/helmrelease.yaml` (**critical: set `MARKETING_EMAIL_WORKER_ENABLED="false"` on `marketing-email-service` first to preserve single-writer safety**).

---

## 8. Cost and Cloudflare Plan Requirements (Free vs Workers Paid `$5/mo`)

All quotas below are verified against official Cloudflare documentation (2026 current baseline):

### 8.1 Cloudflare Capability and Quota Matrix

| Capability | Workers Free ($0/mo) | Workers Paid ($5/mo+) | Official Source |
| :--- | :--- | :--- | :--- |
| **Workers Requests & CPU** | `100,000 req/day`; **`10 ms` CPU time/invocation**; **`50` subrequests/invocation**; `128 MB` RAM | Includes `10M req/mo`; **up to `5 min` CPU time/invocation** (up to 15 min on 1h+ Cron); **`10,000` subrequests/invocation** | [Workers Limits](https://developers.cloudflare.com/workers/platform/limits/) |
| **Cron Triggers** | Max `3`/Worker (`5`/account); counts toward `100k req/day`; **`10 ms` CPU cap**; 1-min max precision (`* * * * *`) | Max `5`/Worker (`1,000`/account); up to `5–15 min` CPU; 1-min max precision | [Cron Triggers](https://developers.cloudflare.com/workers/configuration/cron-triggers/) & [Limits](https://developers.cloudflare.com/workers/platform/limits/) |
| **Cloudflare Queues** | Includes **`10,000` ops/day** (per 64KB chunk, 1 msg ≈ 3 ops ≈ `3,333` msgs/day); **fixed `24h` retention** (non-configurable) | Includes **`1,000,000` ops/mo**, then **`$0.40`/million ops**; default `4d` retention (up to `14d`); zero egress fees | [Queues Pricing](https://developers.cloudflare.com/queues/platform/pricing/) & [Limits](https://developers.cloudflare.com/queues/platform/limits/) |
| **Cloudflare Hyperdrive** | Available; **`100,000` queries/day** (resets UTC 00:00); min `5` origin conns; `60s` query timeout; `50 MB` cache cap | No extra feature fee; higher limits (up to `100` Configs, **`1,500` origin conns/Config**); `60s` query timeout | [Hyperdrive Limits](https://developers.cloudflare.com/hyperdrive/platform/limits/) & [Pricing](https://developers.cloudflare.com/hyperdrive/platform/pricing/) |
| **CF Email Service** | Sends only to **verified destination addresses inside your account** (cannot send to arbitrary end users) | Supports sending to arbitrary external recipients | [Cloudflare Email Service](https://developers.cloudflare.com/email-service/) |
| **K3s / VPS Go Fallback Cost** | K3s Pod `50m CPU / 64–128Mi RAM` (reuses cluster) or low-tier 1C/1G VPS | Same | Existing `prod-k3s-v6` capacity plan |

### 8.2 Selection and Plan Conclusion

1. **Scenario A (CF Worker handles HTTP APIs only: preferences/unsubscribe/lightweight admin CRUD; Go handles all sending & Cron) — Runs on Workers Free ($0/mo)**:
   - Each HTTP API call needs only 1–3 Hyperdrive SQL queries + 1 cached JWKS verification (~`< 3–5 ms` CPU, `< 10` subrequests), staying comfortably within Free limits (`10ms CPU / 50 subrequests / 100k req/day`), protected by Fluxgate `daily_budget 85000`.
   - **Sole risk**: Sharing the account-wide `100,000 req/day` and `100,000 queries/day` across multiple services means peak spikes rely on Fluxgate automatic fallback to Go.
2. **Scenario B (CF Worker handles scheduled/queued dispatch: Cron Triggers + HTTP Email API + Queues) — Strongly recommend upgrading to Workers Paid ($5/mo)**:
   - Under Free's `10ms` CPU and `50` subrequests, a single Cron batch of 10 emails (`ClaimEmailDelivery` + read `users` + read `preferences` + insert `token` + `MarkEmailSending` + external `fetch()` Email API + `FinishEmailDelivery`) easily blows past CPU or subrequest caps; exceeding 3,333 campaign emails/day immediately hits Free Queues' `10k ops/day` rejection wall.
   - **Workers Paid ($5/mo)** expands CPU to 5 minutes, subrequests to 10,000, Queues to 1M ops/month with 4–14 day retention, and removes the 100k/day Hyperdrive query ceiling — reliably supporting hybrid primary dispatch.

---

## 9. Phased Rollout and Rollback Plan

| Phase | Deliverables | Exit Gate / Acceptance | Rollback Action |
| :--- | :--- | :--- | :--- |
| **Phase 0: Security, DNS & DB Prep** | 1. Create least-privilege PG roles `marketing_email_go` & `marketing_email_edge`; verify 9 tables & indexes;<br>2. Confirm sender `no-reply@xworktech.com` (subdomain DNS reconciliation needed only if adding Resend later);<br>3. Populate Vault secrets & verify Hyperdrive/Tunnel reachability. | - `auditor` confirms schema completeness read-only;<br>- `marketing_email_edge` blocked from `users.password_hash` and DDL;<br>- `xworktech.com` SPF/DKIM/DMARC green. | Zero business impact; drop new PG roles and test DNS records. |
| **Phase 1: Standalone Go Deploy (Worker Silent)** | 1. Deploy `marketing-email-service` in K3s `web-saas-prod` (or VPS) with `MARKETING_EMAIL_WORKER_ENABLED=false`, `MARKETING_EMAIL_SCHEMA_MANAGED=true`;<br>2. Mount `web-saas-secrets` (`SMTP_*`) and `marketing-email-db-runtime`. | - `/healthz` returns `senderReady: true`;<br>- `/readyz` returns `200 database: ok`;<br>- No change to `accounts`. | Scale `marketing-email-service` to `0` or roll back HelmRelease. |
| **Phase 2: Cut HTTP & Worker from `accounts` to Go** | 1. Apply `fluxgate-marketing-email-routes.yaml` (`cf_worker: 0, go_origin: 100`);<br>2. Set `ACCOUNTS_ENABLE_MARKETING_EMAIL_WORKER="false"`, wait `>=2m` lease window;<br>3. Enable Go `MARKETING_EMAIL_WORKER_ENABLED="true"`. | - Preferences, one-click unsubscribe, and admin APIs 100% healthy;<br>- Test onboarding & campaign SMTP sends succeed;<br>- No `33s` SQL block alerts on `accounts`; registration OTP/password-reset emails verified. | Disable Go `WORKER=false`, remove `fluxgate-marketing-email-routes.yaml`, restore `accounts` `WORKER=true`. |
| **Phase 3: CF Worker HTTP Edge Onboarding (Fluxgate Canary 10% → 100%)** | 1. Deploy `marketing-email-edge` (Cron off, HTTP routes only);<br>2. Pin `@marketing_origin_only` (`preview/launch/dispatch`) to Go;<br>3. Ramp `@marketing_dual` `10% -> 50% -> 100%` to `cf_worker`. | - Verify edge latency & privacy headers for `GET/PUT /email-preferences`, `POST /email-unsubscribe`;<br>- Inject Worker fault (`503` / `X-Marketing-Fallback: origin-go`) and stop Fluxgate to confirm lossless fallback to Go. | Set `cf_worker` weight to `0` in Fluxgate ConfigMap (5s `ArcSwap` hot revert to Go). |
| **Phase 4: Hybrid Dispatch Activation (Optional: Workers Paid + HTTP Email API)** | 1. If **Workers Paid + Resend/Gmail REST API** approved: enable Worker Cron (`* * * * *`) and/or Queues for primary HTTP API dispatch;<br>2. Keep Go `email_recipient_leases`-compatible fallback (SMTP hot standby or full `EnrollEmailOnboarding` reconciliation). | - Concurrent load test with Worker & Go both running `ClaimEmailDelivery`: confirm zero duplicate sends per user;<br>- Simulate Resend timeout into `uncertain` and confirm idempotency-key convergence;<br>- Confirm zero errors after setting `ACCOUNTS_ENABLE_LEGACY_MARKETING_EMAIL_ROUTES="false"`. | Clear Worker Cron/Queue (`crons = []`) and ensure Go `MARKETING_EMAIL_WORKER_ENABLED=true` handles all SMTP delivery. |
| **Phase 5: Wave 4 Cleanup** | After >=7 days stable soak, remove legacy marketing email code from `accounts` repo and slim binary. | - Zero regressions; zero `accounts` writes to marketing tables. | Restore from Git history (code cleanliness only; no prod impact). |

---

## 10. Risk Register and Open Decisions for Approval

### 10.1 Core Engineering Risks

| Risk | Severity | Mitigation |
| :--- | :---: | :--- |
| **R1: Worker Free `10ms` CPU / `50` subrequests abort batch dispatch mid-flight, flooding `uncertain`** | High | **Forbid** scheduled batch sending on CF Worker before upgrading to Workers Paid; keep Free-tier Worker strictly on HTTP APIs (preferences/unsubscribe/lightweight CRUD) and keep polling/sending on Go. |
| **R2: Hyperdrive reusing `postgres` superuser exposes privilege escalation & pool exhaustion** | High | Require dedicated `marketing_email_edge` role (`CONNECTION LIMIT 20`, `statement_timeout = 15s`, zero DDL, blocked from `password_hash`/`mfa_secret`). |
| **R3: Adding a new 3rd-party ESP without SPF/DKIM reconciliation causes bounces or spam-foldering** | High | Default to DKIM/SPF/DMARC-complete `no-reply@xworktech.com` over Google SMTP (zero DNS changes); only add ESP domain verification & subdomain Return-Path / single-SPF reconciliation if Resend is introduced later. |
| **R4: Fluxgate non-idempotent `POST`/`PUT` retry constraints** | Medium | Keep `retry_safe_methods GET HEAD OPTIONS` to prevent replaying writes that duplicate drafts; rely on passive circuit breaker for subsequent requests. |
| **R5: Cross-executor `uncertain` debugging blind spots** | Medium | Add `executor_id` and `provider_message_id` columns on `email_deliveries`; require `Idempotency-Key` on HTTP Email API sends. |
| **R6: Tight single-node memory on `prod-k3s-v6` & legacy `accounts` conflicts** | Medium | `marketing-email-service` needs only `50m / 64-128Mi` (matching `noncore-standby-workloads.yaml`); if K3s memory is tight, deploy the Go fallback binary onto a low-tier overseas VPS (`~15–25 MiB` RSS) behind Fluxgate over intranet/HTTPS. |

### 10.2 Key Open Decisions Requiring User Approval

Before proceeding to code edits and GitOps PRs, please confirm these **5 architectural decisions**:

1. **[Decision 1] Hybrid Boundary Scope (Phase 3 vs Phase 4)**:
   - **Option 1A (Recommended Conservative Path: Edge HTTP + Pure Go Async Dispatch)**: CF Worker serves public/admin HTTP APIs (`/email-preferences`, `/email-unsubscribe`, `/admin/email-*` CRUD) on **Workers Free**; all background scanning and `smtp.gmail.com:587` sending run in standalone Go `marketing-email-service` (reusing the proven SMTP channel with zero DNS changes).
   - **Option 1B (Full Active-Active Hybrid Dispatch)**: In addition to HTTP APIs, Worker runs Cron/Queues + HTTP Email API as primary dispatcher; Go handles large audience `preview/launch` plus SMTP fallback.
2. **[Decision 2] If Option 1B, Worker HTTP Email Channel**:
   - **Option 2A (Resend HTTP API)**: Supports `Idempotency-Key` and bounce webhooks, but requires a new Resend account, API key, and Cloudflare DNS reconciliation (subdomain Return-Path recommended).
   - **Option 2B (Gmail REST API)**: Reuses Google Workspace reputation and existing SPF/DKIM with no new ESP, but requires OAuth2 refresh-token rotation + RFC 2822 encoding on the Worker side and remains capped at 2,000 emails/day.
3. **[Decision 3] Cloudflare Plan Selection**:
   - **Option 1A** runs on **Workers Free ($0/mo)**; if choosing **1B** (Worker Cron dispatch + Queues), is upgrading to **Workers Paid ($5/mo)** approved?
4. **[Decision 4] Go Independent Fallback Placement**:
   - **Option 4A**: Deploy inside `prod-k3s-v6` `web-saas-prod` namespace (`web-saas-marketing-email`, `ClusterIP` direct to PG and Fluxgate, `replicas: 1`).
   - **Option 4B**: Deploy on a standalone VPS (connected to `prod-k3s-v6` Fluxgate via WireGuard/XConnect Mesh or mTLS HTTPS, consuming zero K3s node RAM).
5. **[Decision 5] Default Sender Domain Policy (Confirmed)**:
   - **Confirmed as `xworktech.com`**: standardize on DKIM-configured `no-reply@xworktech.com`; no need to backfill `google._domainkey.svc.plus` in `gitops`.

---

## Authoritative External References (Official Cloudflare Documentation)

1. Cloudflare Workers TCP Sockets (`connect()`, Port 25 block, `:587` STARTTLS & `:465` TLS): https://developers.cloudflare.com/workers/runtime-apis/tcp-sockets/
2. Cloudflare Workers Cron Triggers (`scheduled()`, UTC, 1-minute max frequency): https://developers.cloudflare.com/workers/configuration/cron-triggers/
3. Cloudflare Workers Platform Limits (Free vs Paid CPU time, subrequests, daily caps): https://developers.cloudflare.com/workers/platform/limits/
4. Cloudflare Queues Pricing (Free 10k ops/day & 24h retention vs Paid 1M ops/month & 4–14d retention): https://developers.cloudflare.com/queues/platform/pricing/
5. Cloudflare Queues Limits (128 KB message, 100 batch size, 250 concurrent consumers): https://developers.cloudflare.com/queues/platform/limits/
6. Cloudflare Hyperdrive Concepts (Transaction pooling, prepared statements, edge query caching): https://developers.cloudflare.com/hyperdrive/concepts/how-hyperdrive-works/
7. Cloudflare Hyperdrive Connect to PostgreSQL: https://developers.cloudflare.com/hyperdrive/configuration/connect-to-postgres/
8. Cloudflare Hyperdrive Platform Limits (60s query timeout, 50 MB cache limit, Paid 1,500 origin conns): https://developers.cloudflare.com/hyperdrive/platform/limits/
9. Cloudflare Hyperdrive Pricing (Free 100k queries/day vs Paid scaled limits): https://developers.cloudflare.com/hyperdrive/platform/pricing/
10. Send Emails With Resend on Cloudflare Workers: https://developers.cloudflare.com/workers/tutorials/send-emails-with-resend/
11. Cloudflare Email Service (Email Sending Free verified-address restriction vs Paid): https://developers.cloudflare.com/email-service/
