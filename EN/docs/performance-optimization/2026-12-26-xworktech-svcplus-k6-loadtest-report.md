---
title: xworktech.com and svc.plus End-to-End Read-Only Load Test Report (k6 · 100–500 VUs)
description: Staged end-to-end read-only k6 v2.4.0 load test against xworktech.com and svc.plus (5 -> 100 -> 250 -> 500 concurrent virtual users), correlating prod-k3s-v6 (2 vCPU / 3.8Gi RAM) and PostgreSQL 18.7 telemetry to identify the SSR throughput plateau and capacity boundaries.
entity: open-platform
doc_type: reference
lang: en
slug: xworktech-svcplus-k6-loadtest-report-20261226
status: published
category: performance-optimization
tags:
- performance
- k6
- load-testing
- k3s
- postgresql
- edge-architecture
---

# xworktech.com and svc.plus End-to-End Read-Only Load Test Report (2026-12-26)

> **Executive Summary**: Under strictly read-only stepped load testing simulating realistic online think time (`1–2s`), `xworktech.com` and `svc.plus` achieved **0.00% error rate, zero 5xx, zero 429, zero OOMKills, and zero new pod restarts** at both **100 VUs (68.58 req/s)** and **250 VUs (95.05 req/s)**. The true throughput plateau occurred at **~95 req/s**: pushing to **500 VUs** saturated CPU scheduling on the shared `2 vCPU` `prod-k3s-v6` node (1-minute load peak `6.09`). `web-saas-console-primary` (Next.js SSR) hit its `500m` CPU ceiling first, pushing frontend `p95` to `12,121.7 ms` and overall 15s client timeout error rate to **`9.64%` (757/7,852)**. Meanwhile, Go core services (`accounts` / `billing`) held median latency at **`293–328 ms`**, and PostgreSQL 18.7 used only **`14/40`** connections with a **`98.26%`** cache hit ratio.

---

## 1. Background and Objectives

This report builds on two preceding architectural initiatives:

1. **Cloud-Neutral Core + Edge Elastic Architecture Plan (session `b992c0f7`)**: Defined the split between `core-services/` (Go + PostgreSQL single-writer) and `edge-services/` (lightweight edge runtime + pluggable Bindings), plus the `Fluxgate` (Rust / Pingora) + Cloudflare edge offloading path for 1C1G/2C4G nodes and hybrid clouds.
2. **Product Panel and Auth UX Evolution (session `34c43cf4`)**: As `xconnect.svc.plus` and `console.svc.plus` iterate rapidly, we needed a quantified read-only production baseline to establish the real capacity ceiling of the single-node `prod-k3s-v6` cluster.

Objectives:

- Measure end-to-end throughput, latency distribution, and error profiles across `xworktech.com`, `xconnect.svc.plus`, `console.svc.plus`, `accounts.svc.plus`, and `billing.svc.plus` at **100 / 250 / 500 concurrent users**.
- Separate **Frontend SSR / edge entry**, **stateless Go APIs**, **DB-backed read APIs**, and **edge/controller fail-closed auth probes** to pinpoint the first bottleneck.
- Correlate pre-test, peak, and recovery telemetry from `prod-k3s-v6` and PostgreSQL 18.7 to produce actionable short-, medium-, and long-term optimization recommendations.

---

## 2. Test Topology, Endpoint Matrix, and Safety Boundaries

### 2.1 End-to-End Load Test Topology

```mermaid
flowchart LR
    K6["k6 v2.4.0 (macOS load generator)<br/>Read-only HTTP GET · 1–2s Think Time"]
    Edge["Edge Ingress / Reverse Proxy<br/>(xworktech.com / *.svc.plus)"]
    Console["web-saas-console-primary<br/>(Next.js SSR · 152–191Mi)"]
    Accounts["web-saas-accounts-primary<br/>(Go · 18–20Mi)"]
    Billing["web-saas-billing-primary<br/>(Go · 16–18Mi)"]
    XConnCtrl["web-saas-xconnect-controller-primary<br/>(Go · 14–15Mi)"]
    PG[("PostgreSQL 18.7<br/>postgresql-pg18-0 · max_conn=40")]

    K6 -->|"frontend"| Edge
    K6 -->|"api"| Edge
    K6 -->|"db_backed"| Edge
    K6 -->|"edge_ctrl (expects 401)"| Edge
    Edge --> Console
    Edge --> Accounts
    Edge --> Billing
    Edge --> XConnCtrl
    Accounts --> PG
    Billing --> PG
```

### 2.2 Endpoint Matrix (4 Layers, 13 Read-Only Endpoints)

| Layer (`layer`) | Endpoint ID (`endpoint`) | Method & URL | Expected Status | Purpose |
| :--- | :--- | :--- | :---: | :--- |
| `frontend` | `fe_xworktech_home` | `GET https://xworktech.com/` | `200` | Main brand homepage render & edge path |
| `frontend` | `fe_xconnect_home` | `GET https://xconnect.svc.plus/` | `200` | Product entrypoint homepage render |
| `frontend` | `fe_xconnect_login` | `GET https://xconnect.svc.plus/login` | `200` | Login page SSR & routing |
| `frontend` | `fe_xconnect_register` | `GET https://xconnect.svc.plus/register` | `200` | Registration page SSR & routing |
| `frontend` | `fe_console_ping` | `GET https://console.svc.plus/api/ping` | `200` | Console liveness & Node.js scheduling |
| `api` | `api_accounts_healthz` | `GET https://accounts.svc.plus/healthz` | `200` | `accounts` health check |
| `api` | `api_accounts_ping` | `GET https://accounts.svc.plus/api/ping` | `200` | `accounts` baseline API latency |
| `api` | `api_accounts_reg_policy` | `GET https://accounts.svc.plus/api/auth/registration-policy` | `200` | Public registration policy read |
| `api` | `api_billing_ping` | `GET https://billing.svc.plus/api/ping` | `200` | `billing` baseline API latency |
| `db_backed` | `db_accounts_billing_plans` | `GET https://accounts.svc.plus/api/billing/plans` | `200` | Public plan catalog (DB/cache read) |
| `db_backed` | `db_billing_readyz` | `GET https://billing.svc.plus/readyz` | `200` | `billing` DB readiness probe |
| `edge_ctrl` | `edge_ctrl_nodes_401` | `GET https://accounts.svc.plus/api/agent-server/v1/nodes` | `401` | Controller node list unauthenticated fail-closed |
| `edge_ctrl` | `edge_ctrl_session_401` | `GET https://accounts.svc.plus/api/auth/session` | `401` | Session lookup unauthenticated fail-closed |

> Note: The script sets `http.setResponseCallback(http.expectedStatuses(200, 401))` globally so expected `401` responses from `edge_ctrl` probes are not miscounted as failures by `http_req_failed`; strict per-endpoint `check()` assertions and `strict_status_error_rate` validate the exact expected status code (`200` or `401`).

### 2.3 Safety Boundaries and Abort Red Lines

- **Strictly Read-Only**: 100% `HTTP GET`, zero `POST/PUT/DELETE`, zero signup/login brute-forcing, zero writes.
- **Zero Credentials / Zero Secrets**: Neither scripts nor reports contain API keys, tokens, cookies, passwords, UUIDs, or production host public IPs.
- **Realistic Pacing**: Each iteration picks 1 random read-only endpoint per layer (Smoke hits all 13), sleeping `1–2s` (`sleep(1 + Math.random())`) between iterations; per-request timeout `15s`.
- **Auto-Abort Red Lines**: Immediately stop and record the ceiling if any condition trips:
  1. `prod-k3s-v6` available RAM `< 200 Mi`;
  2. Kubernetes node transitions to `NotReady`;
  3. Stage `strict_status_error_rate >= 30%` (`delayAbortEval: 20s`).

None of the abort red lines were triggered during the run.

---

## 3. Staged Load Test Summary Table

Test environment: `k6 v2.4.0` (keep-alive connection reuse enabled, `discardResponseBodies: true`), window `2026-12-25T16:08:50Z` – `2026-12-25T16:13:47Z` (`2026-12-26 00:08` – `00:13` CST).

| Stage | Profile | Requests | RPS | Success Rate | Strict Error Rate | `200` | `401` | `429` | `5xx` | NetErr (15s timeout) | avg (ms) | p50 (ms) | p90 (ms) | p95 (ms) | p99 (ms) | max (ms) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Smoke (5 VUs)** | 10s | 52 | 2.44 | 100.00% | **0.00%** (0) | 44 | 8 | 0 | 0 | 0 | 512.0 | 306.7 | 1,044.0 | 1,294.1 | 1,449.6 | 1,563.9 |
| **Stage 1 (100 VUs)** | 15s↑ + 30s hold + 5s↓ | 3,656 | 68.58 | 100.00% | **0.00%** (0) | 2,742 | 914 | 0 | 0 | 0 | 613.0 | 297.8 | 1,335.6 | 2,001.2 | 2,924.5 | 10,186.2 |
| **Stage 2 (250 VUs)** | 15s↑ + 30s hold + 5s↓ | 5,520 | **95.05** | 100.00% | **0.00%** (0) | 4,140 | 1,380 | 0 | 0 | 0 | 1,328.6 | 324.4 | 4,981.0 | 6,959.2 | 8,167.6 | 10,938.7 |
| **Stage 3 (500 VUs)** | 20s↑ + 30s hold + 10s↓ | 7,852 | **94.95** | 90.36% | **9.64%** (757) | 5,165 | 1,930 | 0 | 0 | 757 | 1,196.8 | 324.0 | 2,692.6 | 6,203.6 | 12,343.9 | 14,585.1 |

Key observations:

- **Throughput plateaued at 250 VUs**: `250 VUs` reached `95.05 req/s`, and doubling concurrency to `500 VUs` stayed flat at `94.95 req/s`—classic CPU/scheduling-queue saturation.
- **Zero server-side crashes**: Across **17,080 total requests**, both `429` and `5xx` were **0**; all 757 failures at 500 VUs were client-side `status=0` (15s timeouts/queue drops), not Go or PostgreSQL errors.
- **Tail latency concentrated in the frontend**: Overall `p50` at 500 VUs stayed at `324.0 ms` (virtually identical to `324.4 ms` at 250 VUs), while `p99` spiked to `12,343.9 ms` (+51.1% vs. 250 VUs).

---

## 4. Layer Breakdown and Hotspot Identification

### 4.1 Four-Layer Latency and Error Comparison

| Stage | Layer | Requests | Error Rate (Fails) | avg (ms) | p50 (ms) | p90 (ms) | p95 (ms) | p99 (ms) | max (ms) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Smoke (5 VUs)** | `frontend` | 20 | 0.00% (0) | 799.7 | 741.1 | 1,338.8 | 1,350.9 | 1,521.3 | 1,563.9 |
| **Smoke (5 VUs)** | `api` | 16 | 0.00% (0) | 306.0 | 283.4 | 375.9 | 412.8 | 481.0 | 498.0 |
| **Smoke (5 VUs)** | `db_backed` | 8 | 0.00% (0) | 428.2 | 287.8 | 827.3 | 918.2 | 990.9 | 1,009.1 |
| **Smoke (5 VUs)** | `edge_ctrl` | 8 | 0.00% (0) | 288.4 | 283.1 | 306.8 | 316.2 | 323.7 | 325.6 |
| **100 VUs** | `frontend` | 914 | 0.00% (0) | 1,298.9 | 1,069.9 | 2,374.4 | 2,866.4 | 3,769.3 | 10,186.2 |
| **100 VUs** | `api` | 914 | 0.00% (0) | 411.6 | 280.7 | 848.9 | 1,034.7 | 1,379.2 | 2,597.6 |
| **100 VUs** | `db_backed` | 914 | 0.00% (0) | 399.2 | 289.8 | 759.3 | 978.8 | 1,449.4 | 2,421.0 |
| **100 VUs** | `edge_ctrl` | 914 | 0.00% (0) | 342.2 | 285.0 | 400.7 | 755.9 | 1,175.1 | 1,731.5 |
| **250 VUs** | `frontend` | 1,380 | 0.00% (0) | 3,937.6 | 3,726.6 | 7,732.5 | 8,066.4 | 8,917.9 | 10,938.7 |
| **250 VUs** | `api` | 1,380 | 0.00% (0) | 463.0 | 292.4 | 970.1 | 1,209.4 | 2,370.8 | 4,518.1 |
| **250 VUs** | `db_backed` | 1,380 | 0.00% (0) | 519.2 | 312.2 | 1,062.6 | 1,374.2 | 2,510.2 | 8,066.9 |
| **250 VUs** | `edge_ctrl` | 1,380 | 0.00% (0) | 394.5 | 298.1 | 752.1 | 940.9 | 1,449.9 | 4,560.9 |
| **500 VUs** | `frontend` | 1,964 | **19.96%** (392) | 3,410.1 | 1,802.6 | 10,493.0 | **12,121.7** | 13,381.7 | 14,585.1 |
| **500 VUs** | `api` | 1,964 | **9.73%** (191) | 417.0 | 294.8 | 874.9 | 1,108.1 | 2,278.8 | 4,698.1 |
| **500 VUs** | `db_backed` | 1,962 | **7.24%** (142) | 493.5 | 312.4 | 1,033.4 | 1,343.9 | 2,626.7 | 6,796.0 |
| **500 VUs** | `edge_ctrl` | 1,962 | **1.63%** (32) | 465.3 | 309.2 | 927.8 | 1,209.9 | 2,180.1 | 5,102.1 |

The layer comparison is unambiguous:

- **`frontend` is the dominant bottleneck**: At 250 VUs, frontend median latency jumped from `1,069.9 ms` to `3,726.6 ms` (3.48×); at 500 VUs it caused over half of all timeouts (**392 / 757 = 51.8%**).
- **Go core APIs and DB reads remained rock-solid**: From 100 VUs to 500 VUs (5× concurrency), `api`, `db_backed`, and `edge_ctrl` `p50` stayed flat at **`280–312 ms`** (mostly cross-border RTT), showing Go services remain far below their concurrency ceiling.

### 4.2 500 VUs Per-Endpoint Hotspot Ranking (by Error Rate)

| Endpoint ID | Layer | Error Rate (Fails/Total) | avg (ms) | p50 (ms) | p95 (ms) | p99 (ms) | max (ms) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `fe_console_ping` | `frontend` | **30.95%** (121/391) | 3,334.2 | 1,671.8 | 11,421.5 | 12,338.7 | 13,033.1 |
| `fe_xworktech_home` | `frontend` | **22.28%** (86/386) | 1,307.8 | 1,047.2 | 3,300.0 | 7,416.3 | 10,469.0 |
| `fe_xconnect_login` | `frontend` | **17.12%** (69/403) | 5,098.2 | 4,044.6 | **13,026.9** | 13,696.4 | 13,826.0 |
| `fe_xconnect_home` | `frontend` | **16.00%** (60/375) | 1,419.6 | 1,188.1 | 3,248.1 | 5,765.4 | 13,284.5 |
| `api_billing_ping` | `api` | **14.84%** (73/492) | 407.7 | 293.9 | 1,162.6 | 1,842.9 | 3,279.1 |
| `fe_xconnect_register` | `frontend` | **13.69%** (56/409) | 5,628.5 | 4,566.7 | **13,199.6** | 13,632.7 | 14,585.1 |
| `db_billing_readyz` | `db_backed` | **10.83%** (106/979) | 458.1 | 302.5 | 1,284.6 | 2,525.9 | 4,704.6 |
| `api_accounts_ping` | `api` | **8.82%** (44/499) | 418.7 | 294.5 | 1,084.2 | 2,281.4 | 4,698.1 |
| `api_accounts_healthz` | `api` | **8.30%** (43/518) | 415.1 | 294.3 | 1,050.1 | 2,189.9 | 4,623.8 |
| `api_accounts_reg_policy` | `api` | **6.81%** (31/455) | 427.3 | 295.8 | 1,092.3 | 1,881.2 | 4,663.2 |
| `db_accounts_billing_plans` | `db_backed` | **3.66%** (36/983) | 528.7 | 322.0 | 1,431.4 | 2,801.7 | 6,796.0 |
| `edge_ctrl_session_401` | `edge_ctrl` | **1.76%** (17/966) | 408.7 | 293.1 | 1,010.6 | 1,955.7 | 4,737.2 |
| `edge_ctrl_nodes_401` | `edge_ctrl` | **1.51%** (15/996) | 520.1 | 327.7 | 1,397.3 | 2,177.0 | 5,102.1 |

> Note: `fe_xconnect_login` and `fe_xconnect_register` averaged `5.1–5.6 s` with `p95 > 13 s` at 500 VUs, while `fe_console_ping` (served by the same `console` Pod) had the highest error rate (`30.95%`), proving that SSR saturation on the single-threaded Node.js event loop starves even lightweight API routes.

---

## 5. `prod-k3s-v6` and PostgreSQL 18.7 Live Telemetry Comparison

Host spec: `prod-k3s-v6` (**2 vCPU / 3.8Gi RAM (`3925Mi`) / 1.5Gi Swap (`1535Mi`)**), running `web-saas-prod` and `postgresql-prod` (PostgreSQL 18.7, `max_connections = 40`).

| Snapshot | Load (1m) | Node CPU | Node Mem (`top`) | Avail Mem (`available`) | Swap Used | `console` Pod | `accounts` Pod | `billing` Pod | `xconnect-ctrl` Pod | PG 18.7 Pod | PG Conns (`max=40`) | `account` DB Cache Hit |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline` | 1.03 | 293m (14%) | 2,870Mi (73%) | 788Mi | 197Mi | 2m / 152Mi | 1m / 18Mi | 4m / 16Mi | 2m / 14Mi | 17m / 193Mi | 13 / 40 | 98.3196% |
| `smoke` (5 VU) | 0.81 | 460m (23%) | 2,886Mi (73%) | 715Mi | 196Mi | 15m / 152Mi | 3m / 18Mi | 3m / 16Mi | 3m / 14Mi | 31m / 193Mi | 13 / 40 | 98.3201% |
| `100vu_peak` | 2.52 | 1,029m (51%) | 2,893Mi (73%) | 724Mi | 196Mi | 323m / 174Mi | 37m / 19Mi | 9m / 17Mi | 4m / 14Mi | 23m / 193Mi | 14 / 40 | 98.3218% |
| `100vu_post` | 2.43 | 895m (44%) | 2,910Mi (74%) | 747Mi | 215Mi | 436m / 184Mi | 31m / 20Mi | 34m / 17Mi | 7m / 15Mi | 78m / 196Mi | 14 / 40 | 98.2552% |
| `250vu_peak` | 2.24 | 1,276m (63%) | 2,847Mi (72%) | 710Mi | 209Mi | **500m / 191Mi** | 42m / 20Mi | 32m / 17Mi | 2m / 14Mi | 73m / 201Mi | 14 / 40 | 98.2571% |
| `250vu_post` | 2.07 | **1,420m (71%)** | 2,899Mi (73%) | 716Mi | 210Mi | 479m / 189Mi | 49m / 20Mi | 43m / 18Mi | 6m / 14Mi | 73m / 201Mi | 14 / 40 | 98.2575% |
| `500vu_peak` | **6.09** | 873m (43%) | 2,887Mi (73%) | 651Mi | 214Mi | 402m / 189Mi | 40m / 20Mi | 22m / 18Mi | 2m / 14Mi | 30m / 202Mi | 14 / 40 | 98.2599% |
| `500vu_post` | — | — | — | — | — | — | — | — | — | — | — | — |
| `recovery` (+15s) | 2.43 | 495m (24%) | 2,842Mi (72%) | 622Mi | 229Mi | 14m / 173Mi | 1m / 20Mi | 3m / 18Mi | 3m / 14Mi | 14m / 200Mi | 14 / 40 | 98.2616% |

Telemetry anomalies and stability notes:

- **Transient SSH handshake timeout at `500vu_post`**: Right after 500 VUs ended (`2026-12-25T16:13:16Z`), the read-only collector experienced one transient SSH banner timeout due to heavy 2-vCPU scheduling queues; ~25s later (`16:13:41Z`) `recovery` completed cleanly.
- **Zero new pod restarts**: All business and database pods stayed `Running` and `Ready=true`; `web-saas-xconnect-controller-primary` kept its pre-existing restart count of `1`, and every other pod (`console`, `accounts`, `billing`, `postgresql-pg18-0`) stayed at `0`.
- **Controlled memory & swap**: Node `available` RAM moved mildly from `788 Mi` to `622 Mi` (422 Mi above the 200 Mi abort line); Swap edged from `197 Mi` to `229 Mi` (+32 Mi) with zero thrashing or OOMKills.

> [!NOTE]
> `kubectl top` sampled lower Node CPU during `500vu_peak` (`873m`) than `250vu_post` (`1,420m`), consistent with Metrics Server scrape lag plus connection timeouts and kernel scheduling contention at `load average 6.09`. Always evaluate CPU saturation using `load average`, the `console` Pod's `500m` cap, and `p95/p99` cliffs together.

---

## 6. Bottleneck Identification and Capacity Recommendations

### 6.1 Root Causes

1. **Primary bottleneck: single-replica `web-saas-console-primary` (Next.js SSR) CPU saturation**. At 250 VUs it maxed out its `500m` CPU cap, blocking the single-threaded Node.js event loop and queueing `fe_xconnect_login`, `fe_xconnect_register`, and `fe_console_ping` to `11–13 s`.
2. **Secondary bottleneck: shared 2-vCPU host scheduling contention**. Co-locating `accounts`, `billing`, `console`, `postgresql-pg18-0`, and `cloudflared-pg-tunnel` on one `2 vCPU / 3.8Gi` node drove `load avg` to `6.09` (>3× cores) at 500 VUs, causing collateral network timeouts and SSH jitter.
3. **Confirmed non-bottlenecks**: Go core APIs used only `14–20 Mi` RAM and `22–49m` peak CPU; PostgreSQL 18.7 held steady at `14/40` connections (`idle=7 / null/bg=6 / active=1`) with a `98.26%` cache hit ratio.

### 6.2 Capacity Boundaries

| Concurrency Tier | Current `prod-k3s-v6` (2C3.8G Single Node) | Recommended Strategy |
| :--- | :--- | :--- |
| **≤ 100 VUs (~69 req/s)** | Steady state, 0% errors, API `p95 ~1.0s`, frontend `p95 ~2.9s` | **Safe comfort zone** for routine production traffic |
| **100–250 VUs (~95 req/s)** | 0% errors, frontend `p95` degrades to `8.1s`, CPU near saturation | **Warning zone** — enable static/edge caching and prep offload |
| **≥ 500 VUs (~95 req/s plateau)** | Frontend timeout `19.96%`, overall `9.64%`, `load avg 6.09` | **Overload zone** — do not absorb without edge cache or elastic replicas |

### 6.3 Phased Optimization Recommendations

| Horizon | Initiative | Concrete Actions | Expected Impact |
| :--- | :--- | :--- | :--- |
| **Short-term (1–2 weeks)** | Static edge caching & SSR relief | Put Cloudflare Edge Cache / SSG/ISR (`s-maxage` + `stale-while-revalidate`) in front of public pages (`xworktech.com/`, `xconnect.svc.plus/`, `login`, `register`), and move `/api/ping` out of the heavy SSR process | Offloads **70%+** of repeated SSR CPU, unblocks the `console` event loop, raising safe capacity to **250–500+ VUs** |
| **Short-term (1–2 weeks)** | K3s isolation & alert thresholds | Set explicit CPU requests/limits and decouple liveness/readiness probes for `web-saas-console-primary`; add alerts for `node load > 3.0` and `console p95 > 2s` | Prevents SSR jitter from cascading to Go APIs and SSH ops access |
| **Mid-term (1–2 months)** | `edge-services/` & `Fluxgate` offload | Per `b992c0f7`, roll out `Fluxgate` (Rust/Pingora, `~5.4 MiB` cold start) + Cloudflare Workers for static/public reads; cache `GET /api/billing/plans` and `/api/auth/registration-policy` briefly in memory/KV | Zero-origin or microsecond hits for read-only config, freeing significant node headroom |
| **Mid-term (1–2 months)** | PG connection pooling & read/write isolation | Introduce PgBouncer transaction pooling before write/auth load grows; split connection budgets per service while keeping `postgresql-pg18-0` single-writer | Keeps PG connection counts bounded and cache hit >98% when scaling replicas |
| **Long-term (quarterly)** | Hybrid elastic offload (Cloud Run / HPA) | Keep control plane and single-writer PG self-hosted; add HPA or Cloud Run burst offload for `console` and stateless read APIs with ordered `Fluxgate` fallback and UTC `daily_budget` | Absorbs **500–2,000+ VUs** spikes while controlling baseline infra spend |

---

## 7. Reproduction Guide

All scripts and summaries maintain zero credentials, zero hardcoded secrets, and zero writes.

### 7.1 Stepped Load Test Script Excerpt (`k6_fullchain_xworktech_svcplus.js`)

```javascript
import http from 'k6/http';
import { check, sleep } from 'k6';

// Only allow expected 200 and 401 (fail-closed probes); strict check() validates each endpoint
http.setResponseCallback(http.expectedStatuses(200, 401));

export const options = {
  stages: PROFILES[__ENV.MODE || 'smoke'].stages, // smoke | stage100 | stage250 | stage500
  summaryTrendStats: ['avg', 'min', 'med', 'p(90)', 'p(95)', 'p(99)', 'max'],
  discardResponseBodies: true,
  noConnectionReuse: false,
  thresholds: {
    strict_status_error_rate: [{ threshold: 'rate<0.30', abortOnFail: true, delayAbortEval: '20s' }],
  },
};

export default function () {
  // Hit 1 read-only GET per layer each iteration with 1-2s think time
  hit(pickOne(BY_LAYER.frontend));
  hit(pickOne(BY_LAYER.api));
  hit(pickOne(BY_LAYER.db_backed));
  hit(pickOne(BY_LAYER.edge_ctrl));
  sleep(1 + Math.random());
}
```

### 7.2 Staged Execution Commands

```bash
# 1. Smoke check (5 VUs, 10s across all 13 endpoints)
k6 run -e MODE=smoke -e SUMMARY_PATH=./summary_smoke.json k6_fullchain_xworktech_svcplus.js

# 2. Stage 1 (100 VUs: 15s↑ + 30s hold + 5s↓)
k6 run -e MODE=stage100 -e SUMMARY_PATH=./summary_100vu.json k6_fullchain_xworktech_svcplus.js

# 3. Stage 2 (250 VUs: 15s↑ + 30s hold + 5s↓)
k6 run -e MODE=stage250 -e SUMMARY_PATH=./summary_250vu.json k6_fullchain_xworktech_svcplus.js

# 4. Stage 3 (500 VUs: 20s↑ + 30s hold + 10s↓)
k6 run -e MODE=stage500 -e SUMMARY_PATH=./summary_500vu.json k6_fullchain_xworktech_svcplus.js
```

### 7.3 Follow-Up 60-Minute Soak Test Prep

To further verify memory leaks, swap drift, and authenticated path stability over long durations, a 60-minute macOS soak suite was prepared (`caffeinate -dimsu`, polling `prod-k3s-v6` and PG 18.7 every 5 min, auto-aborting on `avail RAM < 200Mi` or `err > 20%`):

- Scenario A (always on): public read-only path (`100 VUs` steady + 3 mild peaks to `200 VUs`).
- Scenario B (opt-in): injects `K6_TEST_EMAIL` / `K6_TEST_PASSWORD` at runtime via a local `chmod 600 ~/K6_TEST_ENV` file (optional `K6_AUTH_VUS=10` / `K6_LOGIN_RPS=1`) for low-frequency login and authenticated read-only journeys—never hardcoded, persisted, or logged.

---

## 8. Integration with "macOS Chaos Mesh + GitOps + Guance + Mobile Approval Brake"

The stepped load test and 60-minute macOS soak suite connect directly with **`16698aac-3268-4a79-9f85-da84dbd894ee`** (macOS Chaos Mesh + GitOps rules + Guance Cloud + mobile approval brake) to form a closed loop of **"Traffic Injection × Fault Injection × Live Observability × Auto-Circuit-Break × Human Brake"**:

```mermaid
flowchart LR
  MacK6["macOS k6 Soak (caffeinate)\n100 -> 200 VUs + 1 RPS Auth"] --> Edge["xworktech.com / svc.plus\n(CF Edge + Fluxgate + K3s)"]
  Chaos["macOS Chaos Mesh\nLatency / Packet Loss / Pod Faults"] -.->|GitOps declarations| Edge
  GitOps["shipyard-platform/gitops\nThresholds / Probes / Chaos SSOT"] --> Chaos
  Edge -->|OTel 0.1 sampling / probe filter| Collector["observability-otel-collector\n(prod-k3s-v6)"]
  Collector --> Guance["Guance Cloud\nAPM Topology + p95 + Error Rate"]
  Guance -->|Alert threshold hit| Brake["Auto-Circuit-Break (ABORT_REASON)\n+ Mobile Approval Brake"]
  MacK6 -.->|avail RAM < 200Mi / err > 20%| Brake
```

### Combined Drill Recommendations (Low Risk, Zero Production Writes)

1. **Overlay traffic × faults**: Run Chaos Mesh latency/packet loss or single-replica fault injection strictly inside the `100 VUs` comfort zone (`0%` errors) to verify `Fluxgate` fallback, Cloudflare cache shielding, and Go API `p50/p95` recovery; never run chaos at `>= 500 VUs` before relieving SSR.
2. **Centralize rules in GitOps**: Store abort thresholds (`avail RAM < 200Mi`, `err > 20%`, `node load > 3.0`, `console p95 > 2s`), OTel `0.1` sampling rates, and Chaos Experiment manifests in `shipyard-platform/gitops`.
3. **Monitor centrally in Guance Cloud**: Rely on `observability-otel-collector` → Guance Cloud (`gitops#1315/#1317` live; merging `gitops#1318` completes `accounts`/`billing`/`xconnect-controller` topology links) to watch SSR `500m` saturation, span errors, and dependency links with zero heavy analyzer memory overhead on `prod-k3s-v6`.
4. **Auto-circuit-break + mobile approval brake**: Automatically stop traffic or roll back via Flagger when safety lines trip; raising load to `500 VUs`, enlarging PG pools, or widening fault blast radius requires explicit mobile approval.

---

## 9. 60-Minute macOS Soak Test Results (with Authenticated Complex Paths)

- **Window**: `2026-12-25T16:15:55Z` ~ `2026-12-25T17:16:31Z` (`1h0m13s` active load, `k6_rc=0`, `caffeinate -dimsu`)
- **Load Model**: public read-only (`100 VUs` steady + 3 peaks to `200 VUs`) + `auth_readonly_journey` (`10 VUs`, 8-endpoint authenticated user journey) + `login_churn` (`1.00 iters/s` rate-limit probe); test credentials injected strictly via local `chmod 600 ~/K6_TEST_ENV`, never written to disk or logs.
- **Overall Metrics**: **`379,221`** total requests (avg **`104.96 req/s`**), `avg=883.7ms` / `p50=417.8ms` / `p90=1,728.5ms` / `p95=3,281.3ms` / `p99=6,149.9ms` / `max=15,002.4ms`.
- **Status Codes**: `200`: `283,362` · `401` (expected fail-closed): `90,815` · **`5xx`: `0`** · `429` (login rate-limit): `3,481` · `4xx_other`: `1,545` · `neterr` (15s timeout): `18`; **`0` OOMKills, `0` dropped iterations, `0` new pod restarts**.

### 9.1 60-Minute Layer Breakdown

| Layer | Requests | Error Rate | avg (ms) | p50 (ms) | p95 (ms) | p99 (ms) | max (ms) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `frontend` | 90,815 | **0.02%** (17) | 1,851.7 | 1,244.1 | 5,304.4 | 6,650.6 | 15,002.4 |
| `api` | 90,815 | **0.00%** (0) | 387.9 | 290.6 | 984.2 | 1,182.4 | 7,108.9 |
| `db_backed` | 90,815 | **0.00%** (0) | 692.3 | 531.8 | 1,544.3 | 2,149.4 | 7,742.8 |
| `edge_ctrl` | 90,815 | **0.00%** (0) | 371.9 | 296.3 | 854.3 | 1,177.2 | 6,996.7 |
| `auth_chain` (10 VUs / 8 endpoints) | 12,360 | **12.51%** (1,546) | 2,727.0 | 1,260.2 | 8,829.4 | 10,716.3 | 15,002.3 |
| `auth_login` (`1 RPS` rate-limit test) | 3,601 | **96.67%** (3,481× `429`) | 379.2 | 292.0 | 858.4 | 1,460.2 | 2,574.6 |

### 9.2 5-Minute Telemetry Sampling (`prod-k3s-v6` & PG 18.7)

| Timestamp | Avail Mem | Swap Used | Load (1m) | `console` | `accounts` | `billing` | `postgresql-pg18-0` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline` | 664Mi | 216Mi | 0.72 | 5m / 173Mi | 1m / 18Mi | 4m / 17Mi | 18m / 199Mi |
| `t+5m` | 593Mi | 233Mi | 8.98 | 418m / 189Mi | 80m / 21Mi | 40m / 19Mi | **300m** / 250Mi |
| `t+10m` | 618Mi | 230Mi | 15.69 | 379m / 194Mi | 82m / 21Mi | 35m / 19Mi | **300m** / 251Mi |
| `t+15m` | 539Mi | 303Mi | 19.28 | 497m / 202Mi | 112m / 21Mi | 39m / 19Mi | **300m** / 233Mi |
| `t+20m` | 565Mi | 239Mi | 14.12 | 319m / 199Mi | 59m / 20Mi | 43m / 19Mi | 288m / 227Mi |
| `t+25m` | 565Mi | 252Mi | 13.66 | 362m / 201Mi | 69m / 20Mi | 41m / 19Mi | **301m** / 223Mi |
| `t+30m` | **499Mi** | 270Mi | **19.91** | 481m / 205Mi | 91m / 21Mi | 40m / 19Mi | **300m** / 267Mi |
| `t+35m` | 524Mi | 248Mi | 10.79 | 370m / 207Mi | 79m / 19Mi | 41m / 19Mi | **300m** / 240Mi |
| `t+40m` | 532Mi | 215Mi | 11.66 | 367m / 205Mi | 74m / 21Mi | 38m / 19Mi | 298m / 257Mi |
| `t+45m` | 555Mi | 295Mi | 10.75 | 487m / 213Mi | 89m / 21Mi | 43m / 19Mi | **300m** / 254Mi |
| `t+50m` | 553Mi | 273Mi | 15.19 | 346m / 207Mi | 78m / 21Mi | 42m / 18Mi | **300m** / 220Mi |
| `t+55m` | 580Mi | 290Mi | 9.29 | 328m / 207Mi | 70m / 21Mi | 42m / 19Mi | **300m** / 227Mi |
| `recovery` | 632Mi | 241Mi | 3.79 | 26m / 167Mi | 14m / 20Mi | 4m / 18Mi | 110m / 206Mi |

### 9.3 Key 60-Minute Soak Findings

1. **Zero memory leaks, zero `5xx`**: After `379,221` requests in 1 hour, available memory recovered to `632Mi` (`console` `167Mi`, `accounts` `20Mi`, `billing` `18Mi`, `postgresql-pg18-0` `206Mi`), and Swap drifted only `+25Mi` (`216Mi → 241Mi`).
2. **PostgreSQL `300m` CPU cap emerged as the new auth-read bottleneck**: Adding `10 VUs` of 8-step authenticated reads pinned `postgresql-pg18-0` against its **`300m`** CPU limit almost continuously, driving `load avg` to `9–19.9` (recovering to `3.79`). Follow up by raising the PG CPU limit and inspecting hot auth read queries/indexes.
3. **Login rate-limiter performed as expected**: `login_churn` allowed 120 requests per IP then consistently returned `429` (`3,481 / 3,601`), preventing password-hashing CPU storms.
4. **One deterministic `4xx` endpoint in `auth_chain`**: `4xx_other = 1,545` matches `12,360 / 8 = 1,545` exactly; audit which route contract among the 8 steps returns non-`200`.

---

## 10. Before/After Comparison: Edge Cache + Fluxgate + Nginx Ping Micro-Cache (Phase 1) & Phase 2 OpenNext Dual-Active Roadmap

### 10.1 Phase 1 Changes Actually Deployed (Zero Runtime Swap · Instant Rollback)

1. **`shipyard-platform/gitops#1321`** (`91cff4c`):
   - `ingress-prod/xconnect-product-route.yaml`: offloaded direct `xconnect.svc.plus/products/xconnect{,/}` requests through `fluxgate-console-failover` to `xconnect-product-pages.pages.dev` (`w=100`, VPS hot standby `w=0`).
   - `web-saas-prod/console-nginx-configmap.yaml`: added a 5-second Nginx micro-cache for `location = /api/ping` (`proxy_cache ping_cache`, `proxy_cache_lock on`, `?live=1`/`?nocache=1` bypass), eliminating `/readyz` storms triggered by `CONSOLE_PING_UPSTREAM_PROBE="true"`.
   - `ingress-prod/cloudflare-edge-cache-rules.yaml`: codified two Cloudflare Free `http_request_cache_settings` rules in YAML (caching `HTTP 200` only).
2. **Cloudflare Edge Cache Rules Active**:
   - `xworktech.com` (ruleset `dba4b053a8d14195a7943761d7945210`): public static/doc `HTTP 200` cached `300s`, bypassing `Accept: text/markdown`, `session` cookies, `/api/*`, `/panel*`, `/login*`, `/register*`, `/dashboard*`, `/referrals*`, `/download*`, `/.well-known/*`, and discovery files.
   - `svc.plus` (ruleset `e3a9c557a7014e62a69ce3bb380d26bf`): `xconnect.svc.plus` `/` and `/products/xconnect{,/}` cached `300s`; anonymous `/login` and `/register` HTML shells (no query, no `RSC`/`next-router-prefetch`/`next-router-state-tree`, no `session` cookie) cached `120s` with `browser_ttl=0`.
3. **Dual-Channel Verification**:
   - All 5 public entrypoints returned `MISS` then **`HIT`**; `Accept: text/markdown`, `Cookie: xc_session=...`, `RSC: 1`, and `/api/auth/session` stayed **`DYNAMIC`**.
   - `console.svc.plus/api/ping` returned `x-ping-cache: MISS` then **`x-ping-cache: HIT`** (`"status":"ok"`); `?live=1` and `?nocache=1` returned **`BYPASS`**.
   - `web-saas-console` Flagger Canary auto-promoted to `Succeeded` (`weight=0, failed=0`).

### 10.2 Before/After k6 End-to-End Comparison (Same Script `k6_fullchain_xworktech_svcplus.js`)

| Stage | Metric | Before | After Phase 1 | Delta |
| :--- | :--- | ---: | ---: | ---: |
| **Smoke (5 VUs)** | RPS / p95 / `fe_p95` | `2.44` / `1,294.1ms` / `1,350.9ms` | **`6.04`** / **`332.7ms`** / **`387.7ms`** | **RPS +147.5%** · **p95 -74.3%** · **fe_p95 -71.3%** |
| **100 VUs** | RPS / Total / Err% | `68.58` / `3,656` / `0.00%` | **`113.43`** / **`6,132`** / **`0.00%`** | **RPS +65.4%** |
| **100 VUs** | Overall p50 / p95 / `fe_p50` | `297.8ms` / `2,001.2ms` / `1,069.9ms` | **`161.9ms`** / **`533.4ms`** / **`216.8ms`** | **p95 -73.3%** · **fe_p50 -79.7%** |
| **100 VUs** | `console` Pod CPU / Mem | `323m` / `174Mi` | **`7m`** / **`119Mi`** | **CPU -97.8%** · **Mem -31.6%** |
| **250 VUs** | RPS / Total / Err% | `95.05` / `5,520` / `0.00%` | **`240.78`** / **`13,432`** / **`0.01%`** (2 timeouts) | **RPS +153.3% (2.53×)** |
| **250 VUs** | Overall p50 / p95 / `fe_p50` / `fe_p95` | `324.4ms` / `6,959.2ms` / `3,726.6ms` / `8,066.4ms` | **`223.2ms`** / **`784.7ms`** / **`240.5ms`** / **`1,613.3ms`** | **p95 -88.7% (8.9×)** · **fe_p50 -93.5%** |
| **250 VUs** | `console` Pod CPU / Mem | **`500m` (capped)** / `191Mi` | **`15m`** / **`119Mi`** | **CPU -97.0%** · **Mem -37.7%** |
| **500 VUs** | RPS / Err% (all `neterr`, `5xx=0`) | `94.95` / `9.64%` (757 timeouts) | `82.46` / `13.60%` (994 timeouts) | See root-cause note below |
| **500 VUs** | Successful req p50 / p95 / `fe_p95` | `324.0ms` / `6,203.6ms` / `12,121.7ms` | **`174.8ms`** / **`666.0ms`** / **`1,486.8ms`** | **p95 -89.3%** · **fe_p95 -87.7%** |

- **500 VUs bottleneck shifted fundamentally**: After Phase 1, all successful responses had `p95` of just `666.0ms` (`fe_console_ping` `max=1,174.4ms`, `dur_db_backed` `max=1,761.9ms`)—`console` Node.js SSR is **no longer the bottleneck**. However, both `500vu_peak` and `recovery` hit transient SSH banner timeouts (fully recovered ~25s later: `load avg 1.11`, `avail 636Mi`, `console 2m/131Mi`, `0` new pod restarts, `4/4` Canaries `Succeeded`), showing that 500 VUs (~250–400 concurrent direct TLS connections) now hit **DNS-Only origin (`console`/`accounts`/`billing`) and single-host TCP/connection/egress bandwidth limits** rather than Node.js CPU.
- **Safe capacity jumped substantially**: Error-free headroom on `prod-k3s-v6` (2C3.8G) rose from **`≤ 100 VUs (~69 req/s)`** to **`≤ 250 VUs (~241 req/s, 0.01% timeout, abundant CPU headroom)`**.

### 10.3 Instant Rollback Runbook

- **2-second Cloudflare edge cache disable** (either zone):
  ```bash
  cf rulesets entrypoint replace http_request_cache_settings --zone <zone_id> --body '{"rules":[]}'
  ```
  - `xworktech.com`: `a342f194bf4f598ee62709ea2e4c885d`
  - `svc.plus`: `bf3427f83a2c52c8285ab3d741a6ee27`
- **5-second cutback to VPS `web-saas-console`**: Set `cf_pages` / `xconnect_pages` weights to `0` and `console_pod` / `portal_origin` to `100` in `fluxgate-helmrelease.yaml` (5s lossless `ArcSwap` hot reload).
- **Revert `/api/ping` 5s micro-cache**: Revert the `ping_cache` block in `console-nginx-configmap.yaml`.

### 10.4 Phase 2 Roadmap (OpenNext Workers Dual-Active Canary)

- Existing `frontend-ssr-{auth,console,content,workspace}-prod` OpenNext Workers in Cloudflare account `svc-design` were last deployed `2026-10-06` (stale), so **Phase 1 intentionally did not route live traffic to them**.
- **Phase 2 steps**:
  1. Refresh `frontend-ssr-{auth,console}-prod` deploys in `shipyard-kit/portal` CI to latest `main`;
  2. Ramp weights `0 → 10 → 50 → 100` in `fluxgate-helmrelease.yaml`, keeping VPS `web-saas-console` warm fallback (`fallback_on_status 429 500-504 522 524`);
  3. Simultaneously evaluate raising the `300m` CPU limit on `postgresql-pg18-0` (addressing PG throttling seen in the §9 60-minute auth soak).

---

## Related Archives

- [Performance Optimization Archive Index](README.md)
- [Edge Reverse Proxy Evolution and Low-Latency Streaming Performance Optimization Overview](edge-reverse-proxy-performance-and-architecture-evolution-20261116.md)
- [jp-xconnect Memory and Log Optimization Analysis Report](jp-xconnect-memory-log-optimization-20261010.md)
