---
title: XConnect Control Plane (xconnect-controller) and accounts Core Service Domain Split, State Persistence, and Dual-Form Deployment Plan
description: Documents the complete API domain ownership matrix for splitting the XConnect Overlay / Agent-Server control plane out of accounts IAM, signing/policy/IP persistence, idempotent One re-join, dual-form Go self-hosted + JS/TS Cloudflare Worker (Hyperdrive + PostgreSQL) architecture, and 4-phase roadmap.
entity: xconnect-zero
doc_type: reference
lang: en
slug: xconnect-controller-accounts-split-and-persistence-plan
status: published
tags:
- xconnect
- xconnect-controller
- xconnect-zero
- xconnect-one
- accounts
- cloudflare-workers
- hyperdrive
- architecture
- planning
---

# XConnect Control Plane (`xconnect-controller`) and `accounts` Core Service Domain Split, State Persistence, and Dual-Form Deployment Plan

> [!NOTE]
> This document is an **implementation plan (Planning / Target Architecture)** capturing architecture boundary issues uncovered during **2026-11-25 ~ 2026-11-26** live troubleshooting on `prod-k3s-v6` (`152.32.131.48`), `jp-xconnect-gateway-01.svc.plus`, and multi-OS `xconnect-one` clients (macOS / Fedora / SIT), along with a phased engineering task list.

---

## 1. Background and Verified Baseline

### 1.1 Four Core Pain Points Exposed in Production

1. **Unisolated failure domains: high-frequency polling took down core IAM (P0)**:
   - `accounts` (low-frequency, strongly consistent login, OAuth, subscription, and billing auth) shared the same process as high-frequency XConnect Overlay/Agent polling (in a 4-minute window: 335 `POST /api/overlay/v1/device/session`, 90 `POST /api/agent-server/v1/status`, 27 `GET /api/overlay/v1/gateway/signed-config`).
   - One large `policy_json` (383 KB) on `net-jp-xconnect-01` under a `256Mi / 100m` pod quota caused `web-saas-accounts-primary` to OOMKill (Exit 137) every 3–4 minutes, cascading into 502/503s for Console login and Billing auth.
2. **Restarts/rollouts rotated ephemeral signing keys, disconnecting all live nodes (P0)**:
   - `accounts/internal/overlay/service.go` (`ConfigFromEnv()` / `NewService()`) generated an ephemeral random Ed25519 keypair whenever `XCONNECT_OVERLAY_SIGNING_PRIVATE_KEY` was unset.
   - Every Pod restart or Flagger canary shift rotated `signing_keys`, failing `signingKeyRingsOverlap` on `xconnect-one` with `validate device session: device_session_invalid`, forcing macOS (`10.67.0.4`), Fedora (`10.67.0.5`), SIT (`10.67.0.3`), and PROD (`10.67.0.2`) nodes to manually re-`join`.
3. **Re-running `login` / `join` / `up` on bound One nodes conflicted or dropped bindings (P0)**:
   - Strict one-shot registration caused `xconnect-one join` on an already-bound node to fail with `HTTP 409 state_conflict`, forcing manual DB deletion.
   - Deleting records or `device_id` drift (e.g., macOS dual state dirs under `sudo` vs. regular user changing `xconnect-darwin-macos-jp-01` to `xconnect-darwin-haitaodemacbook-pro-4-ac90ad85`) left `device_id`-referenced ACL rules in `policy_json` dangling and risked Overlay IP reassignment.
4. **Three-way policy contract drift and uncodified node hotfixes (P1)**:
   - `accounts`, `xconnect-edge-agent`, and `xconnect-one` diverged on rule `action` (`allow` vs `accept`) and default ICMP handling.
   - `jp-xconnect-gateway-01.svc.plus` carried 3 manual hotfixes (`/etc/fluxgate/conf.d/jp-xconnect-gateway-01.conf`, systemd drop-in for Xray `26.10.10` `finalRules` allowing `127.0.0.1/32:51820-51821`, and `xconnect-gateway-sync` `20-macos-fedora-allow.conf`) that needed to be codified in IaC and source.

### 1.2 Completed Prerequisite Optimizations

| Repository | PR / Commit | What Shipped & Measured Effect |
| :--- | :--- | :--- |
| `ai-workspace-services/accounts` | [#340](https://github.com/ai-workspace-services/accounts/pull/340) (`d451cf36`) | Cached immutable policies by `(network_id, config_generation)`, added `Omit("policy_json")` on hot reads, and added HTTP `ETag`/`If-None-Match` `304`; live `accounts-primary` settled to `~27 MiB` |
| `ai-workspace-services/accounts` | [#341](https://github.com/ai-workspace-services/accounts/pull/341) (`b81b1a54`) | Lowered `SignedConfig` WireGuard `PersistentKeepaliveSeconds` from `25s` to `12s` |
| `ai-workspace-xstream/xconnect-one` | [#74](https://github.com/ai-workspace-xstream/xconnect-one/pull/74) (`7c64f47`) | Xray `xhttpSettings.xmux.hKeepAlivePeriod: 10`, `sockopt` (`10/5`), `wgHost.NudgePeer` `0 -> keepalive` immediate handshake, `NetworkMonitor` 300ms debounce, `defaultTxStallWait: 12s` |
| `ai-workspace-xstream/xconnect-edge-agent` | `#169` | Added `--with-xconnect-gateway` and `XCONNECT_GATEWAY_DOMAIN` |
| `ai-workspace-infra/gitops` | [#983](https://github.com/ai-workspace-infra/gitops/pull/983) / [#985](https://github.com/ai-workspace-infra/gitops/pull/985) / [#986](https://github.com/ai-workspace-infra/gitops/pull/986) | Tuned `accounts` (`500m/512Mi`, `GOMEMLIMIT=400MiB`, `3s` probes) and `traefik` (`500m/256Mi`) on `prod-k3s-v6`, rolled out via Flagger |
| `ai-workspace-infra/playbooks` | `#1058`–`#1061` | Converged `ansible-pull` config for `jp-xconnect-01` / `jp-xconnect-02` |

---

## 2. Target Architecture: Dual-Form Go Self-Hosted + JS/TS Cloudflare Worker Control Plane

Code audits showed `accounts/internal/overlay/` is cleanly isolated—**internally depending only on `account/internal/agentproto`**, with external entrypoints solely in `api/overlay_v1.go`, `api/overlay_admin.go`, `api/overlay.go`, and `cmd/accountsvc/main.go`.

Rather than heavy/complex Go WASM, the target uses **dual Go (self-hosted) + JS/TS (Cloudflare Worker edge) implementations** sharing the **exact same PostgreSQL schema and Ed25519 signing keyring via Cloudflare Hyperdrive**, guaranteed byte-for-byte consistent through a **shared cross-language OpenAPI + Golden Test Vectors contract suite**.

```mermaid
flowchart TD
    Clients["xconnect-one clients / xconnect-edge-agent gateways"]
    Console["Console Web / Admin UI"]

    subgraph EdgeOrIngress["Unified Entrypoint (accounts.svc.plus — zero domain changes for existing clients)"]
        Router["Traefik IngressRoute / Cloudflare Route"]
    end

    subgraph IAM["accounts Core Service (Go, low-frequency strong-consistency IAM / billing)"]
        AuthAPI["/api/auth/* · /api/account/* · /api/billing/* · /api/referrals/*"]
        JWKS["/.well-known/jwks.json + Authoritative Entitlements"]
    end

    subgraph Controller["xconnect-controller Standalone Control Plane (high-frequency polling, isolated failure domain)"]
        GoCtrl["Form A: Self-hosted Go service\n(K3s Pod / single container + in-process cache)"]
        TSCtrl["Form B: Cloudflare Worker (JS/TS)\n(Hono + Web Crypto Ed25519 + Edge Cache)"]
        Hyperdrive["Cloudflare Hyperdrive\n(Global edge pooling & query acceleration)"]
    end

    subgraph Infra["Shared Data & Secret Planes"]
        PG[("PostgreSQL (account / xconnect schema)\noverlay_* · agent_* · read-only entitlement views")]
        Vault["Vault KV / Cloudflare Secrets\nPinned Ed25519 keyring (current + previous)"]
    end

    Clients --> Router
    Console --> Router

    Router -->|"/api/auth/* · /api/account/* · /api/billing/*"| AuthAPI
    Router -->|"/api/overlay/v1/* · /api/overlay/* · /api/agent-server/v1/*"| GoCtrl
    Router -.->|"Edge mode / canary cutover"| TSCtrl

    GoCtrl --> PG
    TSCtrl --> Hyperdrive --> PG
    GoCtrl -.->|"Offline JWT verify"| JWKS
    TSCtrl -.->|"Offline JWT verify"| JWKS
    Vault -.-> GoCtrl
    Vault -.-> TSCtrl
```

### Dual-Form Comparison

| Dimension | Form A: Self-Hosted (`Go`: `xconnect-controller`) | Form B: Edge (`JS/TS`: `xconnect-controller-edge`) |
| :--- | :--- | :--- |
| **Best for** | K3s production clusters (`prod-k3s-v6`), private/self-hosted single nodes | Global low-latency Serverless edge control plane |
| **Stack** | Native Go (`net/http` / `pgx` / `crypto/ed25519`) | TypeScript + Hono + native Workers Web Crypto API (`Ed25519`, `JWKS`), `<100KB` bundle, `~0ms` cold start |
| **Database path** | Direct PostgreSQL | **Cloudflare Hyperdrive → same PostgreSQL** (shared schema, atomic IPAM & `config_generation` increments) |
| **Hot read cache** | In-process `(network_id, generation)` immutable policy cache | Cloudflare Cache API / KV for `policy-artifacts`, `signing-keys`, `JWKS` + `ETag/304` |
| **Secret injection** | Vault KV → ExternalSecret → K8s Secret | Cloudflare Worker Secrets (identical `current + previous` Ed25519 keyring) |
| **Consistency guarantee** | CI enforces shared `contracts/xconnect-overlay-v1/` Golden Vectors | Same (Go and TS emit byte-identical `signingBytes`, signatures, and digests) |

---

## 3. Complete API Domain Ownership Matrix

From a full inventory of `api/api.go`, `api/overlay_v1.go`, `api/overlay_admin.go`, and `api/overlay.go` in `ai-workspace-services/accounts`:

### 3.1 Moved to `xconnect-controller` (XConnect Networking & Node Runtime Control Plane)

#### Batch 1: Overlay Private Networking Control Plane (Autonomous, Low Coupling, First to Cut Over)
| Route Group | Endpoints | Auth Mechanism | Migration Strategy |
| :--- | :--- | :--- | :--- |
| **Device / Gateway data plane**<br>`/api/overlay/v1` | `POST /registrations`<br>`POST /registrations/:registrationID/exchange`<br>`POST /join-tokens/exchange`<br>`POST /device/session`<br>`GET /enrollment/signed-config`<br>`GET /gateway/signed-config`<br>`POST /enrollment/signed-config/:generation/ack`<br>`GET /enrollment/policy-artifacts/:generation/:digest` | Device Credential / Registration Token / Enrollment Bearer (100% autonomous) | Highest-frequency traffic; moving first immediately isolates `accounts` from OOM risk |
| **User-facing onboarding**<br>`/api/overlay/v1` | `GET /signing-keys`<br>`GET /gateways`<br>`POST /devices/enroll`<br>`GET /signed-config`<br>`POST /signed-config/:generation/ack` | `accounts` JWT (**offline JWKS verify**) | Pairs with T1.2 for idempotent same-`device_id` re-join |
| **Overlay Admin**<br>`/api/overlay/v1/admin` | `GET /overview` · `GET /telemetry`<br>`GET /networks` · `DELETE /networks/:networkID` · `PUT /networks/:networkID/mode` · `POST /networks/bootstrap`<br>`GET/POST/DELETE /networks/:networkID/members(/:userID)`<br>`GET/PUT /networks/:networkID/policy` · `POST /networks/:networkID/policy/explain`<br>`GET /devices` · `POST /devices/:deviceID/revoke`<br>`GET/POST /invites`<br>`GET /registrations` · `POST /registrations/:registrationID/approve\|reject` | `accounts` Admin JWT (offline JWKS + `role`/`permissions` claims) | Decouple audit writes into a dedicated audit table or async callback |
| **Internal control & observability**<br>`/api/internal/overlay/*`<br>`/api/internal/nodes/*`<br>`/api/observability/internal/xconnect/*` | `POST /api/internal/overlay/nodes/heartbeat`<br>`POST /api/internal/overlay/networks/bootstrap`<br>`POST /api/internal/overlay/gateways/reconcile-stable-owner`<br>`POST /api/internal/nodes/heartbeat`<br>`POST /api/observability/internal/xconnect/identity` | Internal Service Token / Observability Token | Tightly coupled to Overlay topology; migrates in Batch 1 |
| **Legacy compatibility**<br>`/api/overlay/*` | `GET /networks` · `POST /devices/register` · `GET /devices` · `GET /config` · `POST /config/ack` | User JWT | Served temporarily by `xconnect-controller`; retired once legacy clients reach zero |

#### Batch 2: Agent-Server Node Runtime Plane (High-Frequency Heartbeats / Configs)
| Route Group | Endpoints | Cross-Domain Dependency & Decoupling |
| :--- | :--- | :--- |
| **Node status & config**<br>`/api/agent-server/v1`<br>`/api/agent` | `POST /status` (high-frequency heartbeat)<br>`GET /managed-config`<br>`GET /nodes` · `GET /api/agent/nodes`<br>`GET /regional-pools` | Pure node runtime state & pool config; belongs directly in `xconnect-controller` |
| **User entitlement consumption**<br>`/api/agent-server/v1` | `GET /users`<br>`GET /users/events` (SSE/stream)<br>`GET /subscription` | **Cross-domain boundary**: initially reads `accounts` entitlements via shared PostgreSQL read-only views; later evolves to lightweight projections/event streams rather than billing core tables |

### 3.2 Retained in `accounts` (Core IAM / Subscriptions / Billing / Commercial Domain)
- **Identity & Auth**: `/api/auth/*` (login, register, OAuth, TOTP, session, token issuance, **new `/.well-known/jwks.json`**), `/api/users`
- **Team & commercial access grants**: `/api/auth/network-access`, `/api/auth/network-team*`, `/api/auth/admin/agents/grants`, `/api/auth/admin/agents/team-enrollments`, `/api/auth/admin/users/:userId/network-access`
- **Billing, usage & content**: `/api/account/*`, `/api/billing/*`, `/api/referrals/*`, `/api/task-sessions/*`
- **Authoritative internal identity read API**: `GET /api/internal/network/identities` (served by `accounts` as the identity & subscription source of truth)

---

## 4. Key Deep-Dive Designs

### 4.1 Control-Plane State Persistence and Restart Resilience
1. **Persistent Ed25519 signing keyring & graceful rotation**:
   - Store the pinned Ed25519 private key in `vault-prod` KV and sync via ExternalSecret into K8s Secret (and Worker Secrets for Cloudflare), eliminating random ephemeral keys.
   - Startup check: outside dev mode, missing `XCONNECT_OVERLAY_SIGNING_PRIVATE_KEY` must **fail-fast and refuse to boot**.
   - **Dual public-key ring (`current` + `previous`)**: `SigningKeys()` publishes both active signing and previous verification public keys so planned rotations pass `signingKeyRingsOverlap` on every live client with zero disconnects.
2. **IPAM, device identity, and policy version persistence**:
   - Use PostgreSQL unique constraints and row locks (`SELECT ... FOR UPDATE`) for atomic `wireguard_address` assignment and `config_generation` increments.
   - Add periodic cleanup of `overlay_enrollment_sessions` expired >24h ago (live DB once accumulated 20,226 rows for a single device).

### 4.2 Idempotent `login` / `join` / `up` Contract for Bound One Nodes

| Scenario | Control-Plane Behavior (`accounts` / `xconnect-controller`) | Client Behavior (`xconnect-one`) |
| :--- | :--- | :--- |
| **Same `device_id` + same owner/member re-running `login` / `join` / `up`** | 1. **Never return `HTTP 409 state_conflict`**;<br>2. **Preserve `device_id`, `wireguard_address` (sticky Overlay IP), and all ACL refs in `policy_json`**;<br>3. Revoke old `device_credential` and issue new credential, `enrollment_session`, and latest `signing_keys`;<br>4. If `wireguard_public_key` changed, update atomically and bump `config_generation` for Gateway sync | Automatically clears stale `.operation-lock` and expired `policy-state.json`, overwrites local creds and `signing_keys`, recovers via `up -D` |
| **`device_id` actually changed** (new host, deleted `/etc/xconnect-one/device-id`, or explicit `--regenerate-device-id`) | Treat as a new device: **allocate new IP via IPAM + new binding**, bump `config_generation` | Standardize `/etc/xconnect-one/device-id` precedence so `sudo` vs. non-root `state-dir` (`~/.xconnect-one` vs `~/.xconnect-one-user`) never silently creates dual IDs |
| **Cross-user / unauthorized attempt to reclaim someone else's `device_id`** | Strictly enforce `owner_user_id` / `device.user_id` and membership; reject with `403 Forbidden` / `409 Conflict` | Fail clearly noting device belongs to another account |

---

## 5. Phased Executable Roadmap (Phase 1 → Phase 4)

### Phase 1: Stop the Bleeding & Persist State (P0, Immediate)

| Task ID | Task Name | Repos | Deliverable & Acceptance Criteria |
| :--- | :--- | :--- | :--- |
| **T1.1** | Pin Ed25519 signing key & dual public-key ring rotation | `accounts`, `gitops` | Inject pinned key via Vault KV → ExternalSecret; publish `current + previous` ring; fail-fast in prod if missing. Acceptance: 2 rolling restarts of `accounts` cause 0 `device_session_invalid` and 0 tunnel drops |
| **T1.2** | Idempotent Re-join / Re-login for bound One nodes | `accounts`, `xconnect-one` | Same `device_id` + same user keeps IP and ACLs while rotating creds/WG pubkey; cross-user returns `403/409`; unify client `device-id` precedence and stale-lock cleanup. Acceptance: unit tests + real nodes re-`join`/`up` with stable IP and policy |
| **T1.3** | Unify 3-way policy contract & codify Gateway hotfixes | `accounts`, `xconnect-edge-agent`, `playbooks` | Align `allow`/`accept` and default ICMP (`deny`-first); codify `jp-xconnect-gateway-01` Fluxgate route, Xray `26.10.10` `finalRules`, and `XCONNECT_ZERO_FWD` rules |
| **T1.4** | Expired `overlay_enrollment_sessions` cleanup | `accounts` | Periodic purge of rows expired >24h with SQL index check and unit tests |

### Phase 2: Domain Split & Standalone Go Service (`xconnect-controller`)

| Task ID | Task Name | Repos | Deliverable & Acceptance Criteria |
| :--- | :--- | :--- | :--- |
| **T2.1** | Offline JWKS verification & cross-language contract repo | `accounts`, `xconnect-controller` | Expose `/.well-known/jwks.json` from `accounts`; verify offline without querying user table; publish `contracts/xconnect-overlay-v1/` (OpenAPI + Golden Vectors) |
| **T2.2** | Build standalone Go service `xconnect-controller` | `xconnect-controller` (dedicated repo recommended) | Move all Overlay V1/Admin/Legacy/Internal routes (Batch 1) and Agent-Server routes (Batch 2) with independent `GOMEMLIMIT`, probes, and Flagger Canary |
| **T2.3** | Zero-touch Traefik `PathPrefix` canary cutover | `gitops` (`ingress-prod/traefik-routes.yaml`) | Add higher-priority `PathPrefix` routes on `Host(accounts.svc.plus)` (`/api/overlay/v1`, `/api/overlay`, `/api/internal/overlay`, `/api/observability/internal/xconnect`, then `/api/agent-server/v1`, `/api/agent`). Clients/gateways cut over with zero config change and instant rollback |

### Phase 3: JS/TS Cloudflare Worker Edge Control Plane (Hyperdrive + PostgreSQL)

| Task ID | Task Name | Repos | Deliverable & Acceptance Criteria |
| :--- | :--- | :--- | :--- |
| **T3.1** | TS Worker implementation (`workers/xconnect-controller-edge`) | `xconnect-controller` | TypeScript + Hono + Web Crypto `Ed25519`/`JWKS` + **Hyperdrive PostgreSQL**; passes all `contracts/xconnect-overlay-v1/` Golden Vectors |
| **T3.2** | Hyperdrive strong-consistency writes + Edge Cache/KV hot reads | `xconnect-controller` | IPAM / Re-join / policy writes go via Hyperdrive transactions; `policy-artifacts`, `signing-keys`, and `JWKS` use Edge Cache/KV while keeping external `Cache-Control: private, no-store` and `ETag/304` |
| **T3.3** | Bidirectional Go self-hosted ↔ TS Worker cutover drill | `xconnect-controller`, `gitops` | Switch live `xconnect-one` (macOS / Fedora / SIT) and `jp-xconnect-gateway-01` both ways; verify 0 `device_session_invalid`, 0 packet loss, identical IPs/policies |

### Phase 4: Cleanup & Full Decoupling

| Task ID | Task Name | Repos | Deliverable & Acceptance Criteria |
| :--- | :--- | :--- | :--- |
| **T4.1** | Remove legacy Overlay/Agent-Server routes from `accounts` | `accounts` | After 1–2 weeks of stable prod traffic, disable via feature flag and delete legacy routes and `/api/overlay/*`, returning `accounts` to pure IAM + subscriptions + billing |

---

## 6. Pre-Execution Decisions

1. **Repository layout**: Create dedicated repo `ai-workspace-services/xconnect-controller` (recommended: Go self-hosted + `workers/edge` TS Worker + `contracts/` together), or stage temporarily under `cmd/xconnect-controller` in `accounts`?
2. **Kickoff order**: Once approved, execute sequentially through **Phase 1 (T1.1 pinned Ed25519 key → T1.2 idempotent One re-join → T1.3 policy contract & Gateway hotfix codification → T1.4 expired session cleanup)** with per-item live acceptance.


---

## 7. Execution & Acceptance Record (Form A Complete / Form B Code Ready)

- **Phase 1 (T1.1–T1.4)**: Completed and live (`accounts#343`, `gitops#989`, `xconnect-gateway#32/#33`, `xconnect-one#75/#76`).
- **Phase 2 (T2.1–T2.3)**: Completed and live (`accounts#344` enabled `EdDSA` JWKS, `xconnect-controller#1/#3` standalone Go service & contracts, `gitops#992/#994` finished Stage-1/Stage-2 cutover and pointed `console` `RUNTIME_XCONNECT_ZERO_URL` at `xconnect-controller`).
- **Phase 3 (T3.1–T3.2, Form B Code Ready)**: Completed `workers/xconnect-controller-edge/` (TypeScript + Hono + Cloudflare Hyperdrive + Web Crypto `Ed25519`/JWKS + byte-level Golden Vectors CI, `xconnect-controller#2`); **T3.3** live rollout awaits Cloudflare Tunnel / Hyperdrive ID for private PostgreSQL.
- **Phase 4 (T4.1, Form A Domain Isolation Closed)**: `accounts#345` disabled `/api/overlay/*`, `/api/overlay/v1/*`, and `/api/internal/overlay/*` by default (retaining IAM, team/network entitlements, billing, Task Sessions, and `GET /api/internal/network/identities`), returning `accounts` to its core business domain.
