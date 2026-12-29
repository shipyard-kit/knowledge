---
title: Flux / Flagger Canary External Elastic Offloading Whitepaper (Cloud Run + 15–60 min TTL Auto-Cleanup)
description: 'Flux / Flagger Canary External Elastic Offloading Whitepaper (Cloud Run + 15–60 min TTL Auto-Cleanup)'
entity: xconnect
doc_type: runbook
lang: en
status: published
date: '2026-12-25'
category: reference
tags:
- xconnect
- gitops
- flux
- flagger
- canary
- cloud-run
- offloading
- distribution
---

# Flux / Flagger Canary External Elastic Offloading Whitepaper (Cloud Run + 15–60 min TTL Auto-Cleanup)

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](../../../../LICENSE)
[![Addendum: NO CLAUDE (MITNC-1.0)](https://img.shields.io/badge/Addendum-NO%20CLAUDE%20(MITNC--1.0)-red.svg)](../../../../LICENSE-MITNC-1.0)

Date: 2026-12-25 (Asia/Shanghai)  
Status: Finalized architecture decision and phased implementation spec  
Target cluster: `prod-k3s-v6` (single node `2 vCPU / 3.8Gi RAM`, 2026-12-25 measured `701Mi` available / `126.6%` limit overcommit)  
External elastic target: Google Cloud Run (`asia-northeast1`, GCP project `xworktech`)  
Companion whitepaper: [XConnect GitOps + Flagger Canary Promotion Core API Checkpoints Whitepaper](2026-12-24-xconnect-gitops-flagger-canary-api-checkpoints.md)  
Unified image distribution: `shipyard-kit/distribution` (`catalog/canary-images.yaml` / `mirror-canary-image.yml`)  
Companion repos: `shipyard-platform/gitops`, `shipyard-kit/distribution`, `shipyard-kit/billing-service`, `shipyard-kit/.github` (implementation PRs: [`distribution#10`](https://github.com/shipyard-kit/distribution/pull/10), [`billing-service#83`](https://github.com/shipyard-kit/billing-service/pull/83), [`.github#80`](https://github.com/shipyard-kit/.github/pull/80))

> **Security boundary**: This document records only architectural decisions, resource budgets, label conventions, side-effect-free probe contracts, and phased acceptance criteria—no credentials, tokens, secret values, or sensitive production database connection strings.

---

## Final Architecture Decisions (2026-12-25)

| Decision Item | Final Choice | Key Rationale |
| :--- | :--- | :--- |
| **Execution Mode** | **Mode A (Phase 1, lowest risk)**: pre-promotion smoke & load-test offload | Runs all six-chain read-only/fail-closed probes against ephemeral `canary-<svc>-<sha>` Cloud Run instances with **zero production DB dual-write risk**; Mode B (live weighted split) remains a Phase 2 option. |
| **Image Distribution & AR Compatibility** | **Consolidated in `shipyard-kit/distribution`** | One canonical mirror workflow syncs `ghcr.io/shipyard-kit/<svc>` to `asia-northeast1-docker.pkg.dev/xworktech/serverless/<svc>` across `portal` (`console`), `accounts`, `billing-service`, and future services—eliminating per-repo custom AR push jobs. |
| **Cluster & DB Baseline Defaults** | `prod-k3s-v6`, `max_connections=60`, `asia-northeast1` | Verified via 2026-12-25 read-only audit: **`701Mi`** available RAM, **`126.6%`** limit overcommit; ephemeral instances enforce **`maxScale=1`**, **`minScale=0`**, **`DB_MAX_OPEN_CONNS=2`**, and **`DB_MAX_IDLE_CONNS=1`**. |
| **TTL & Orphan Cleanup Defaults** | **`ttl-minutes=30`** (allowed range **`15–60`**) + **`*/15`** reaper cron + **`90m`** hard cap | Balances manual debugging windows against cost/orphan risk; GCP label `ttl-expires-at` strictly uses Unix Epoch seconds. |

---

## 1. Background and Motivation (Why Now)

From the live read-only audit of `prod-k3s-v6.svc.plus` on 2026-12-25 (`04:22–04:24 UTC`):

- **Host memory & swap**: `3.8Gi` total, `3.1Gi` used, `free 123Mi`, `buff/cache 1.1Gi`, **`available 701Mi`**; `/dev/zram0` swap `1.5Gi` (`218Mi` used) with active swap-in churn.
- **Node allocatable & overcommit**: `allocatable=3925.7Mi`; running container `requests=2492.0Mi (63.5%)`, **`limits=4970.0Mi (126.6%)`**; `kubectl top node` showed CPU `278m (13%)`, MEM `2890Mi (73%)`.
- **Historical OOMs**: On `2026-12-22`, `docs-svc` (`~254MiB` x2) and `next-server` (`~511MiB`) hit cgroup OOMKills.

Per `shipyard-platform/gitops` (`services/prod-k3s-v6/`), core resident and canary budgets are:

| Component | Namespace | Memory Request | Memory Limit | Key Runtime Config (Source) |
| :--- | :--- | :---: | :---: | :--- |
| `web-saas-console` | `web-saas-prod` | `256Mi` | `512Mi` | `NODE_OPTIONS=--max-old-space-size=384` (`helmrelease.yaml`) |
| `web-saas-accounts` | `web-saas-prod` | `192Mi` | `512Mi` | `GOMEMLIMIT=400MiB` (`helmrelease.yaml`) |
| `web-saas-xconnect-controller` | `web-saas-prod` | `128Mi` | `256Mi` | `GOMEMLIMIT=160MiB` (`helmrelease.yaml`) |
| `web-saas-billing` | `web-saas-prod` | `96Mi` | `128Mi` | `BILLING_INGEST_MODE=push` (`helmrelease.yaml`) |
| `web-saas-flagger` | `web-saas-prod` | `32Mi` | `128Mi` | `meshProvider: traefik` (`helmrelease.yaml`) |
| `flagger-loadtester` | `web-saas-prod` | `32Mi` | `128Mi` | `flagger-loadtester:0.39.0` (`flagger-loadtester.yaml`) |
| `cloudflared-pg-tunnel` | `web-saas-prod` | `32Mi` | `96Mi` | Exposes PG to Hyperdrive (`cloudflared-pg-tunnel.yaml`) |
| `postgresql-pg18-0` | `postgresql-prod` | `512Mi` | `768Mi` | PG 18.7, `max_connections=60` (`postgresql-prod/helmrelease.yaml`) |
| `postgres_exporter` | `postgresql-prod` | `32Mi` | `96Mi` | `postgresql-prod/helmrelease.yaml` |
| `traefik-ingress` | `ingress-prod` | `96Mi` | `256Mi` | `replicas: 1` (`traefik-helmrelease.yaml`) |
| `fluxgate` | `ingress-prod` | `24Mi` | `64Mi` | `5s` ArcSwap hot reload (`fluxgate-helmrelease.yaml`) |

> Note: All four application services declare `replicas: 0` in `web-saas-prod/helmrelease.yaml`; Flagger owns `primary` and `canary` scaling.

**Core Pain Points**:

1. Every Flagger canary (`interval: 15s`, `threshold: 5`, `stepWeight: 10`, `maxWeight: 50`, `progressDeadlineSeconds: 300`) spawns an extra `canary` Pod (`console`: `+256Mi req / +512Mi limit`; `accounts`: `+192Mi req / +512Mi limit`; `billing`: `+96Mi req / +128Mi limit`).
2. With only **`701Mi`** free RAM and **`126.6%`** limit overcommit, a single `console`/`accounts` surge or concurrent rollouts easily trigger OOMKills, swap thrashing, and probe timeouts (`postgresql-prod/helmrelease.yaml` already had to relax `pg_isready` `timeoutSeconds` to `5s`).
3. Although `flagger-loadtester` is lightweight (`32Mi/128Mi`), executing six-chain probes and load tests concurrently competes with host CPU/RAM.

**Goal**: Start with **Mode A (Phase 1)** to offload pre-promotion canary verification and load traffic onto ephemeral, scale-to-zero **Google Cloud Run** services (`canary-<svc>-<sha>`), mirrored via `shipyard-kit/distribution`, and automatically reclaimed within **`15–60 min`** (default **`30m`**).

---

## 2. Overall Architecture (Architecture & Lifecycle)

### 2.1 Data and Control Flow (`flowchart LR`)

```mermaid
flowchart LR
    Git["GitOps Repo (shipyard-platform/gitops)"] -->|"Reconcile / Promote PR"| Flux["FluxCD Controller (prod-k3s-v6)"]
    CI["GitHub Actions (WIF OIDC)"] -->|"Immutable Digest"| GHCR["GHCR (ghcr.io/shipyard-kit/*)"]
    GHCR -->|"Unified Mirror (linux/amd64)"| Dist["shipyard-kit/distribution"]
    Dist -->|"Canonical Push"| GAR["Artifact Registry (asia-northeast1/serverless)"]
    GAR -->|"Deploy canary-svc-sha"| CR["Ephemeral Cloud Run (maxScale=1, TTL labels)"]
    Flux -->|"Mode A (Phase 1): pre-promotion gate"| LT["CI Runner / Loadtester (6-chain checks)"]
    LT -->|"HTTPS read-only / 401 probes"| CR
    Flux -.->|"Mode B (Phase 2): weighted split 10% to 50%"| Edge["Traefik / Fluxgate (ingress-prod)"]
    Edge -.->|"Primary weight"| K3S["prod-k3s-v6 Primary Pods"]
    Edge -.->|"Canary weight + failover"| CR
    CR -->|"Capped pool (max 2 conns)"| Tunnel["cloudflared / Hyperdrive / PG 18.7"]
    CR -.->|"Succeeded + 15-60m TTL or Orphan"| Reaper["Delayed Cleanup + Periodic Reaper (15m cron)"]
```

### 2.2 Lifecycle Sequence (`sequenceDiagram`)

```mermaid
sequenceDiagram
    participant CI as "GitHub Actions / Flux"
    participant Dist as "shipyard-kit/distribution"
    participant AR as "GCP Artifact Registry"
    participant CR as "Cloud Run (canary-svc-sha)"
    participant Gate as "Six-Chain Probes / Edge"
    participant Reaper as "Cleanup + Reaper Cron"

    CI->>Dist: Trigger canonical mirror (immutable sha/digest)
    Dist->>AR: Copy linux/amd64 image to serverless/<svc>
    CI->>CR: Deploy ephemeral service (maxScale=1, ttl-expires-at)
    alt Mode A - Pre-promotion Offload (Phase 1 Selected)
        Gate->>CR: Run 6-chain secret-free probes against run.app URL
        CR-->>Gate: 200 / 400 / 401 pass
        Gate->>CI: Approve promotion PR on prod-k3s-v6
    else Mode B - Live Weighted Split (Phase 2 Future)
        Gate->>CR: Shift weight 10% -> 20% -> ... -> 50%
        Gate->>CR: Continuous rollout probes + latency guard
        Gate->>CI: Promote primary on prod-k3s-v6, reset weight to 0%
    end
    CI->>Reaper: Schedule TTL delete (default 30m, range 15m-60m)
    Reaper->>CR: Verify weight=0% (Mode B) then delete service
    Note over Reaper,CR: Fallback - every 15m cron deletes expired or >90m orphans
```

---

## 3. Execution Mode Comparison (Mode A Final vs. Mode B Future)

| Dimension | **Mode A (Final Phase 1, lowest risk)**: Pre-Promotion Smoke & Load Offload | Mode B (Phase 2 future): Live Weighted Traffic Canary |
| :--- | :--- | :--- |
| **Mechanism** | Before changing `prod-k3s-v6`, spin up `canary-<svc>-<sha>` on Cloud Run and run six-chain checks + light load tests against `*.run.app` from an external CI Runner / `flagger-loadtester`. | Shift live traffic `10% → 50% → 0%` to Cloud Run via Traefik `ExternalName` + `TraefikService` weights or Fluxgate `hybrid_proxy` weights. |
| **Prod DB dual-write risk** | **Zero risk**: runs only read-only/unauthenticated fail-closed probes (`200/400/401`) against a read-only role or preview DB; background writers disabled (e.g., `BILLING_INGEST_MODE=disabled`). | **Medium risk**: requires backward-compatible Expand-and-Contract schema changes and strict `max_connections=60` pooling. |
| **Cluster RAM savings** | Eliminates trial/load-test canary RAM spikes completely; broken builds never enter `prod-k3s-v6`. | Eliminates live canary surge doubling on `prod-k3s-v6` (up to `256Mi–512Mi` saved). |
| **Latency & availability** | Off the user critical path; zero public backhaul jitter. | Adds `prod-k3s-v6 ↔ asia-northeast1` RTT; relies on `connect_timeout 1500ms` and failover. |
| **Six-chain template fit** | Reuses `templates/flagger/six-chain-canary-checks.yaml` in `shipyard-kit/.github` directly by swapping `*_CANARY_URL` to the Cloud Run URL (see [API Checkpoints Whitepaper](2026-12-24-xconnect-gitops-flagger-canary-api-checkpoints.md)). | Requires coordinating Flagger/controller updates with Fluxgate ConfigMap / `TraefikService` weights and `0%` drain. |
| **Rollback complexity** | Very low: probe failure blocks promotion; delete ephemeral Cloud Run service. | Medium: must drop weight to `0%` instantly (`5s` Fluxgate ArcSwap reload) back to `prod-k3s-v6` primary. |

**Rollout strategy**: Ship **Mode A** in Phase 1 to offload `console`, `accounts`, and `billing-service` pre-promotion checks immediately with zero dual-write risk. Revisit **Mode B** for stateless/read-heavy paths (e.g., `console` SSR, `billing` read APIs) only after pooling (`Hyperdrive`/`PgBouncer`) matures.

---

## 4. Network, Database, Secret, and Registry Boundaries

### 4.1 Database Connection Pool Red Line (`max_connections = 60`)

`services/prod-k3s-v6/postgresql-prod/helmrelease.yaml` caps PG 18.7 at **`max_connections: '60'`**. `web-saas-prod/cloudflared-pg-tunnel.yaml` exposes PG privately to Cloudflare Hyperdrive (`xconnect-controller-pg`) via Cloudflare Tunnel (`pg-xconnect-prod.svc.plus` + Access Service Token).

**Strict connection budget constraints**:

- Code baseline: `billing-service` defaults to `DB_MAX_OPEN_CONNS=5` / `DB_MAX_IDLE_CONNS=2` (`internal/config/config.go`); `accounts` reads both via env vars.
- Mandatory ephemeral Cloud Run constraints:
  - `autoscaling.knative.dev/maxScale: '1'` (prevents burst scaling from exhausting `60` slots).
  - `DB_MAX_OPEN_CONNS=2`, `DB_MAX_IDLE_CONNS=1`.
  - **Mode A** prefers an isolated preview DB or read-only DB role (no write/migration privileges); **Mode B** must sit behind Hyperdrive or PgBouncer before taking live traffic so it does not starve `accounts`, `billing`, `xconnect-controller`, `postgres_exporter`, or `backup-cronjob`.
- **Side-effect isolation**: Explicitly disable async writers on ephemeral instances:
  - `accounts`: `ACCOUNTS_ENABLE_MARKETING_EMAIL_WORKER="false"`; do not attach live Stripe webhook writes.
  - `billing-service`: `BILLING_INGEST_MODE=disabled` (natively supported in `internal/config/config.go` and `cmd/billing-service/main.go`, disabling exporter pull, snapshot push, and background FinOps/delinquency syncers).
- **`console` (Portal) note**: `console` connects to backends (`RUNTIME_AUTH_URL`, `RUNTIME_AGENT_SERVER_URL`, `RUNTIME_XCONNECT_ZERO_URL`, `RUNTIME_BILLING_SERVICE_URL`) rather than PG directly. Mode A covers home/login/register pages plus `/api/ping` and `/api/auth/session` (unauthenticated `200` + `{"user":null}`); any backend integration must traverse a controlled gateway with least-privilege read tokens—never exposing raw `INTERNAL_SERVICE_TOKEN` publicly.

### 4.2 Credentials and Secrets (Vault ↔ GCP Secret Manager)

- **K3s side**: Vault (`https://vault.svc.plus`) + ESO (`database-vault-secrets.yaml`: `accounts-db-runtime` / `billing-db-runtime` from `prod/accounts/runtime`).
- **Cloud Run side**: `billing-service`'s `deploy/gcp/cloud-run/preview-service.yaml` and `prod-service.yaml` inject runtime secrets from GCP Secret Manager.
- **Boundaries**:
  - Provision dedicated read-only/least-privilege secrets for canary offload (e.g., `canary-ro-database-url`)—**never reuse prod admin/operator creds**.
  - Keep Flagger/CI `pre-rollout` and `rollout` webhooks **secret-free and side-effect-free** (per `six-chain-canary-checks.yaml`).
  - Run authenticated smoke checks (`postPromotionSmoke`) solely from controlled external runners using runtime-injected credentials—never in Git or webhook YAML.

### 4.3 Unified Image Distribution & AR Compatibility (`shipyard-kit/distribution`)

**Key constraint**: Cloud Run cannot pull private `ghcr.io` images directly; they must be mirrored to GCP Artifact Registry (`asia-northeast1-docker.pkg.dev/xworktech/serverless/<svc>`).

**Final decision**: Consolidate all mirroring inside **`shipyard-kit/distribution`** rather than duplicating AR push workflows across `portal`, `accounts`, and `billing-service`:

- Declarative catalog: `shipyard-kit/distribution` `catalog/canary-images.yaml` maps `ghcr.io/shipyard-kit/<svc>` → `asia-northeast1-docker.pkg.dev/xworktech/serverless/<svc>` (`platform: linux/amd64`, `canary_mode: mode-a`, `ttl_cleanup_keep_canary_tags: 5`, `ttl_cleanup_older_than_days: 7`).
- Tooling: `scripts/mirror_canary_image.py` and `.github/workflows/mirror-canary-image.yml` (`dry_run: true` by default), rejecting mutable `:latest` tags in favor of immutable `sha-*` tags or digests and emitting valid Cloud Run TTL labels.

| Service | Source GHCR Image (`prod-k3s-v6`) | Target Artifact Registry (`shipyard-kit/distribution`) | Alignment Action |
| :--- | :--- | :--- | :--- |
| `billing-service` | `ghcr.io/shipyard-kit/billing-service:sha-...` | `asia-northeast1-docker.pkg.dev/xworktech/serverless/billing-service` | Fix `deploy/gcp/cloud-run/*.yaml` legacy `cloud-run-source-deploy/` → `serverless/` and pin immutable tag/digest (ban `:latest`). |
| `accounts` | `ghcr.io/shipyard-kit/accounts:sha-...` | `asia-northeast1-docker.pkg.dev/xworktech/serverless/accounts` | Register in `catalog/canary-images.yaml`; sync immutable digests via the unified mirror workflow. |
| `portal` (`console`) | `ghcr.io/shipyard-kit/console:sha-...` | `asia-northeast1-docker.pkg.dev/xworktech/serverless/console` | Reuse existing `EXPOSE 8080` image (no build-time `RUNTIME_ENV`) directly via `shipyard-kit/distribution` with zero `portal` push changes. |

---

## 5. 15–60 Minute Auto-Cleanup Lifecycle (Fail-Safe TTL Cleanup)

### 5.1 Mandatory Resource Labels (GCP Compliant)

GCP Cloud Run labels allow only lowercase letters, digits, `_`, and `-` (max 63 chars; no `:`), so `ttl-expires-at` **must use Unix Epoch seconds** (not ISO-8601):

```yaml
metadata:
  name: canary-billing-7d00cdfb
  labels:
    cloud.googleapis.com/location: asia-northeast1
    managed-by: canary-offloader
    service-name: billing
    release-sha: 7d00cdfb
    canary-mode: mode-a
    ttl-minutes: "30"              # allowed range 15-60, default 30
    ttl-expires-at: "1766641800"   # Unix epoch seconds (now + ttl-minutes*60)
```

### 5.2 Dual-Path Reclamation (Normal Path + Orphan Fallback)

1. **Happy Path (verification completed)**:
   - **Mode A**: after six-chain probes pass, hold for the observation window (default **`30m`**, configurable **`15m–60m`** for debugging/metrics) and delete via delayed cleanup; on failure with `cleanup_on_failure: true`, delete immediately.
   - **Mode B (future)**: once `prod-k3s-v6` promotes primary and edge weight returns to **`0%`**, start the `15–60 min` observation timer; **verify live Fluxgate/Traefik weight equals `0%`** before deleting.
2. **Orphan / Failure Reaper Path**:
   - Scheduled job (`schedule: '*/15 * * * *'`; initially a GitHub Actions reaper defaulting to `dry_run: true`, later portable to Cloud Scheduler + Cloud Run Job).
   - Selection filter: services in `asia-northeast1` labeled **`managed-by=canary-offloader`** whose names start with **`canary-`** (never touches unlabeled or non-`canary-` services).
   - Deletion condition (any match):
     - `now_epoch >= int(labels["ttl-expires-at"])`;
     - Missing/invalid `ttl-expires-at` and **`createTime + 90m < now`** (`90m` hard leak cap);
     - And (Mode B only) confirmed edge weight `== 0%` (alert and skip if `> 0%`).
3. **Artifact Registry lifecycle**:
   - AR cleanup policy on `xworktech/serverless/*`: retain only the latest `5` `canary-*` tags and purge temporary canary tags older than `7d`.

---

## 6. Cost, Latency, and Rollback Guardrails

- **Cost**:
  - `minScale: 0`, `maxScale: 1`, `cpu: 1000m`, `memory: 512Mi`, `startup-cpu-boost: true` (matching `preview-service.yaml`).
  - Lifetime capped at **`15–60 min`** (default `30m`); setting `minScale >= 1` on any `canary-*` service is banned.
- **Latency & Routing**:
  - **Mode B (Phase 2)** reuses `fluxgate-helmrelease.yaml` timeouts/fallbacks: `connect_timeout 1500ms`, `read_timeout 5000ms`, `fallback_on_status 429 500 501 502 503 504 522 524`.
  - **Exclusion list**: keep `@agent_origin_only` pinned to in-cluster Go services—**SSE streams, node heartbeats, and device enrollment state** (`/api/agent-server/v1/users/events`, `/api/agent-server/v1/status`, `/api/agent-server/v1/nodes/heartbeat`, `/api/overlay/v1/enrollment/*`, `/api/overlay/v1/devices/*`) never offload to Cloud Run.
  - Configure `startupProbe` / `readinessProbe` against `/readyz`, `/healthz`, or `/livez` so cold starts never pollute error rates.
- **Rollback**:
  - **Mode A**: any failed probe halts the GitOps promote PR with zero production impact.
  - **Mode B**: `5s` Fluxgate ArcSwap reload + `TraefikService` failover reverts weight to `0%` on `prod-k3s-v6` within `10s`.
  - **Flagger rule** (per `six-chain-canary-checks.yaml`): **never run `flux reconcile helmrelease`** while any canary is `Progressing` (`weight > 0`).

---

## 7. Dual-Plane Post-Success Cleanup Closed Loop

To keep `prod-k3s-v6` memory pressure low during and after releases, enforce both cleanup planes:

1. **Cloud Run plane (immediate delete + double-check)**:
   - `shipyard-kit/.github/.github/workflows/reusable-canary-offload.yml` defaults to **`cleanup_after_probe: true`**: immediately deletes `canary-<svc>-<shortid>` once probes pass and verifies absence with `gcloud run services describe` (optionally sweeping stale instances of the same service via `purge_stale_same_service: true`).
   - If kept alive manually (`cleanup_after_probe: false`), reclaim via `canary-offload-reaper.yml` (`service_filter=canary-<svc>-<shortid>`, `force_immediate=true`, `dry_run=false`), or let the `*/15` cron + `90m` hard cap handle it.
   - `billing-service` supports `BILLING_INGEST_MODE=disabled` natively, and `Makefile` dropped legacy `cloud-run-source-deploy` and `:latest` defaults.
2. **K3s / Flagger plane (zero replicas + zero FluxGate weight)**:
   - `shipyard-kit/.github/scripts/verify_canary_cleanup.py` checks `kubectl get canary -o json`, `kubectl get deploy -o json`, and `gcloud run services list --format=json`:
     - `Canary.status.phase == "Succeeded"` and `status.canaryWeight == 0`;
     - Target `Deployment` has `spec.replicas == 0` and `status.readyReplicas == 0` (no lingering surge Pods on `prod-k3s-v6`);
     - Corresponding `canary-*` (`managed-by=canary-offloader`) service is gone with zero expired/orphaned leftovers.
   - In Phase 2 (Mode B), verify FluxGate `hybrid_proxy` weight equals `0%` before deleting ephemeral instances, keeping `@agent_origin_only` pinned in-cluster.

---

## 8. Guance Observability Bypass Verification (Guance RUM + `@cloudcare/gfeature-web`)

To support canary bypass verification without bloating app bundles, locking into vendors, or consuming `prod-k3s-v6` RAM (`observability-prod/datakit` currently `0/0`), `shipyard-kit/portal` adds a pluggable bypass layer (`src/lib/guanceBypass.ts` + `src/components/analytics/GuanceBypass.tsx`):

- **Zero hardcoding & zero mandatory deps**: does not add `@cloudcare/browser-rum` or `@cloudcare/gfeature-web` to `package.json`; hardcodes no `applicationId`, `clientToken`, `site`, `endpoint`, or `environment`.
- **Disabled by default (zero requests)**: unless `GUANCE_BYPASS_ENABLED=true` (and global `NEXT_PUBLIC_ANALYTICS_DISABLED=1` is unset), renders `null` with **zero `<script>` tags and zero network calls**. Wrapped in `<EmailPrivacyBoundary>` so `/email*` stays strictly untracked.
- **Single-image runtime injection**: server-side `RootLayout` reads `process.env[key]` dynamically (with `NEXT_PUBLIC_GUANCE_*` fallback), allowing one immutable digest to toggle telemetry on Cloud Run or K3s without rebuilding.
- **Dual-channel & fail-open feature evaluation**:
  - RUM prefers **Public OpenWay** (`GUANCE_RUM_SITE` + `GUANCE_RUM_CLIENT_TOKEN` + `GUANCE_RUM_APPLICATION_ID`), with local **DataKit** fallback (`GUANCE_RUM_DATAKIT_ORIGIN`); auto-attaches `version` and `canary_lane`.
  - Feature flags call `evaluateGuanceFeatureFlag` via optional `@cloudcare/gfeature-web` / OpenFeature bridge (`window.__GUANCE_GFEATURE_CLIENT__`) or timeout-bounded **OFREP** (`Mode.RemoteOfrep`), failing open to the default value on any error/timeout/type mismatch and reporting `gfeature_flag_evaluation` when RUM is active.
- **Browser inspection**: DevTools `window.__SHIPYARD_GUANCE_BYPASS__.status` (sanitized metadata only—never exposes `clientToken` or `applicationId`) and `evaluateFlag('<flag_key>', false, { targetingKey: 'smoke' })`. Template at `shipyard-platform/gitops` `services/prod-k3s-v6/web-saas-prod/guance-bypass-configmap.example.yaml` (off by default).

---

## 9. Phased Roadmap

| Phase | Goal & Scope | Repos & Key Deliverables | Exit Criteria |
| :--- | :--- | :--- | :--- |
| **Phase 0: Unified Mirror & Cleanup Baseline** | Unify AR distribution, fix path drift, establish `ttl-expires-at` labels and `*/15` orphan reaper. | - `shipyard-kit/distribution`: `catalog/canary-images.yaml`, `scripts/mirror_canary_image.py`, `.github/workflows/mirror-canary-image.yml` (`dry_run: true`).<br/>- `shipyard-kit/billing-service`: fix `deploy/gcp/cloud-run/*.yaml` to `serverless/`, add `scripts/cloudrun-canary-ttl-reaper.py` and `scripts/cloudrun-canary-deploy.sh`.<br/>- `shipyard-kit/.github`: add `reusable-canary-offload.yml` and `canary-offload-reaper.yml` (`*/15`, `90m` hard cap, `dry_run: true`). | Unit tests green; a manually created `canary-billing-smoke` service with `ttl-minutes=15` is automatically deleted by Reaper within `<= 30m` with zero residue. |
| **Phase 1: Mode A Pre-Promotion Offload (Live Verified ✅)** | Run secret-free probes on ephemeral Cloud Run before `prod-k3s-v6` promotion, delete immediately on pass, and keep 100% traffic on VPS. | - Mirror to `asia-northeast1-docker.pkg.dev/xworktech-canary/serverless/<svc>` via `shipyard-kit/distribution` ([`distribution#11`](https://github.com/shipyard-kit/distribution/pull/11)).<br/>- `billing-service#84` native `BILLING_INGEST_MODE=disabled`.<br/>- `reusable-canary-offload.yml` defaults `cleanup_after_probe: true` + `describe` check. | 2026-12-25 live loop passed: `canary-billing-a3870b1b` (`xworktech-canary` / `799190557803`) → `/api/ping` 200 → deleted & `VERIFIED_ABSENT` → `verify_canary_cleanup.py` green; `prod-k3s-v6` 4/4 canaries `Succeeded`, `weight=0`, canary replicas all `0`. |
| **Phase 2: Mode B Live Weighted Split (Future)** | Enable only after PG pooling (Hyperdrive/PgBouncer) is ready and live surge spikes genuinely must be offloaded. | - `shipyard-platform/gitops`: optional `ExternalName` + `TraefikService` or Fluxgate `hybrid_proxy` canary templates in `services/prod-k3s-v6/ingress-prod/` (default `weight 0` off), with pre-delete `weight==0` gate. | `10% → 50% → 0%` drill and `< 10s` fault-injection revert pass; `max_connections=60` peak `< 70%`. |

---

## 10. Live Acceptance Record & Two Key Engineering Lessons (2026-12-25)

- **Hosting org & project**: `astral3100-org` (`556846462145`) → project **`xworktech-canary`** (`799190557803`), linked to `haitaopan@xworktech.com` (`roles/viewer` only, no compute workloads), `manbuzhe2010@gmail.com`, `manbuzhe2026@gmail.com`; GitHub WIF pool `github-actions-pool` / Provider `github-oidc` (restricted to `assertion.repository_owner == 'shipyard-kit'`).
- **End-to-end evidence**:
  - `shipyard-kit/distribution` pushed `billing-service` via WIF to `asia-northeast1-docker.pkg.dev/xworktech-canary/serverless/billing-service@sha256:046f47da6fbad454c79796032f8128628711b25e50bfe484d9255a014a4e8a6f` (`31.4 MB`).
  - Deployed `canary-billing-a3870b1b` (`min=0, max=1`, `512Mi`, `BILLING_INGEST_MODE=disabled`, `DATABASE_RUNTIME_ROLE=standby`, `ttl-minutes=15`) to ready state (Revision `canary-billing-a3870b1b-00001-x9l`).
  - Probed with ID token: `/api/ping` → **HTTP 200**; `/healthz` → HTTP 404 (reserved by Cloud Run edge); `/readyz` → HTTP 503 (expected standby fail-closed).
  - Deleted immediately and confirmed **`VERIFIED_ABSENT`** via `gcloud run services describe`; `verify_canary_cleanup.py` returned `OK: dual-plane canary cleanup verified (canaries=0, target_deployments=0, managed_cloudrun=0)`.
  - VPS `prod-k3s-v6` kept all 4 `*-primary` deployments at 100% traffic, 4/4 Flagger canaries `Succeeded`, `weight=0`, canary `replicas=0`, `702Mi` RAM available.
- **Two mandatory engineering lessons**:
  1. **Cloud Run reserved probe path**: Google Cloud Run's outer gateway reserves `/healthz` (returning Google's 404). Mode A probes for `billing-service` must target **`/api/ping`** (plus `/readyz` when attached to a real read-only DB), never `/healthz`.
  2. **Managed standby DSN**: When `dbruntime.ConnectionIdentity` runs `pgx.ParseConfig` to check the connection fingerprint, standby test DSNs must explicitly append **`?sslmode=disable`**; otherwise `pgx` synthesizes an implicit TLS fallback host and rejects startup.

---

## 11. Grounded Repo References

| Reference Path | Verified Fact |
| :--- | :--- |
| `prod-k3s-v6.svc.plus` read-only audit (`2026-12-25 04:22–04:24 UTC`) | `3.8Gi` RAM / `701Mi` available / `zram0` `218Mi` used; `allocatable=3925.7Mi`, `req=2492.0Mi (63.5%)`, `lim=4970.0Mi (126.6%)`; `postgresql-pg18-0` (PG 18.7); 2026-12-22 OOMKills. |
| `shipyard-platform/gitops` — `services/prod-k3s-v6/web-saas-prod/helmrelease.yaml` | 4 core services at `replicas: 0` (Flagger-managed), resource quotas, `flagger` `32Mi/128Mi`, `console` backend URL list. |
| `shipyard-platform/gitops` — `services/prod-k3s-v6/web-saas-prod/canary-{console,accounts,billing,controller}.yaml` | 4 Flagger canaries (`provider: traefik`, `interval: 15s`, `threshold: 5`, `maxWeight: 50`, `stepWeight: 10`, `progressDeadlineSeconds: 300`). |
| `shipyard-platform/gitops` — `services/prod-k3s-v6/web-saas-prod/{flagger-loadtester,cloudflared-pg-tunnel,database-vault-secrets}.yaml` | `flagger-loadtester:0.39.0` (`32Mi/128Mi`), private PG tunnel (`32Mi/96Mi`), Vault + ESO sync. |
| `shipyard-platform/gitops` — `services/prod-k3s-v6/postgresql-prod/helmrelease.yaml` | `max_connections: '60'`, `shared_buffers: '256MB'`, `resources: 512Mi/768Mi`, `probe timeoutSeconds: 5`. |
| `shipyard-platform/gitops` — `services/prod-k3s-v6/ingress-prod/{traefik-helmrelease,fluxgate-helmrelease,fluxgate-noncore-routes}.yaml` | `traefik-ingress` `replicas: 1` (`96Mi/256Mi`), `fluxgate` `24Mi/64Mi`, `5s` ArcSwap hot reload, `1500ms/5000ms` timeout fallback, `@agent_origin_only` pinned to local Go. |
| `shipyard-kit/.github` — `templates/flagger/six-chain-canary-checks.yaml` | 12 secret-free webhook templates across 4 canaries covering 6 chains (Homepage/Register/Login/Nodes/Sync/Subscription) + `postPromotionSmoke` guardrails. |
| `shipyard-kit/knowledge` — `docs/reference/xconnect-docs/runbooks/2026-12-24-xconnect-gitops-flagger-canary-api-checkpoints.zh.md` | Six-chain API checkpoint spec and measured baseline. |
| `shipyard-kit/distribution` — `catalog/canary-images.yaml`, `scripts/mirror_canary_image.py`, `.github/workflows/mirror-canary-image.yml` | Unified `GHCR → Artifact Registry (serverless)` image catalog and dry-run-first validation workflow. |
| `shipyard-kit/billing-service` — `deploy/gcp/cloud-run/*.yaml`, `scripts/cloudrun-canary-deploy.sh`, `scripts/cloudrun-canary-ttl-reaper.py` | Fixes `serverless/` path drift, Mode A ephemeral deploy constraints, and `*/15` TTL reaper. |

## License

- Primary License: [Apache-2.0](../../../../../LICENSE)
- Addendum: [NO CLAUDE License (`MITNC-1.0`)](../../../../../LICENSE-MITNC-1.0) (source: <https://github.com/the-shop/mitnc>)
