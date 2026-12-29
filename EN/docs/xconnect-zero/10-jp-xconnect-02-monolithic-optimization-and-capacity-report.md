---
title: XConnect Edge Node Monolithic Optimization, End-to-End Load Test, and 2C1G ROI Capacity Report
description: Uses jp-xconnect-02.svc.plus as a canary to document migrating from split services to embedded Xray-core + in-memory stats.Manager, Fluxgate v0.2.1 low-latency tuning, journald/Vector/daemon slimming, 40 VU / 500 VU × 30m k6 load tests, Little's Law knee, P95 SLOs, and AWS Lightsail 2C1G ROI analysis.
entity: xconnect-zero
doc_type: reference
lang: en
slug: jp-xconnect-02-monolithic-optimization-and-capacity-report
status: published
tags:
- xconnect
- xconnect-proxy-xray
- xconnect-gateway-xray
- fluxgate
- vector
- k6
- lightsail
- capacity-planning
- roi
---

# XConnect Edge Node Monolithic Optimization, End-to-End Load Test, and 2C1G ROI Capacity Report

> [!NOTE]
> This report captures end-to-end optimization, live measurements, load-test data, and cross-repository evidence gathered on **2026-11-24 ~ 2026-11-25** using `jp-xconnect-02.svc.plus` (`AWS Lightsail 2 vCPU / 939 MiB RAM / 0 Swap`) as the canary and `jp-xconnect-01.svc.plus` (`1936 MiB RAM`) as the control baseline.

- **Interactive Grafana dynamic ROI dashboard preview**: [xconnect-core-topology.html](xconnect-core-topology.html) (4-in-1 live topology + `40 vs 500 VU` time series + knee/memory scaling + `P95 SLO & Lightsail ROI` simulator)
- **Grafana dashboard JSON definition**: [xconnect-topology-roi-dashboard.json](xconnect-topology-roi-dashboard.json) (corresponds to `ai-workspace-infra/artifacts` plugin `plugins/xconnect-topology-roi-panel`)
- **Archived PDF edition**: [10-jp-xconnect-02-monolithic-optimization-and-capacity-report.pdf](10-jp-xconnect-02-monolithic-optimization-and-capacity-report.pdf)

---

## 1. Optimization Timeline and Cross-Repository Implementation List

Optimization followed five stages: **"fix control-plane query blocking -> merge proxy and telemetry in-process to cut RAM -> low-latency media tuning -> extreme OS & collector slimming -> 40/500 VU stress testing & capacity calibration"**. All runtime changes were codified via PRs:

| Stage | Problem & Change | Key Quantified Gain | Repos & PRs |
| :--- | :--- | :--- | :--- |
| **1. Usage/quota query timeout fix** | Converted `accounts` `usage/summary` to server-side PostgreSQL aggregation and stripped zero rows from `buckets` | Scans dropped from `64,835` rows to `2,606` (`~308ms`); live `/api/account/usage/buckets` recovered to `200 OK` (`556–780ms`) | `ai-workspace-services/accounts#338`, `ai-workspace-infra/gitops#976` |
| **2. Embedded `Xray-core` + in-memory `stats.Manager`** | Embedded `Xray-core` inside `xray-exporter`, reading in-memory `stats.Manager` directly for `/scrape` and pushing directly to Vector `:8686` every minute, removing gRPC `:10086/:10087` | Reuses the same `/usr/local/bin/xray` binary shared with Gateway; supports `SIGHUP` hot reload | [`ai-workspace-xstream/xray-exporter#23`](https://github.com/ai-workspace-xstream/xray-exporter/pull/23) |
| **3. Low-latency TCP stack & Fluxgate 0.2.1 tuning** | Enabled `tcp_slow_start_after_idle=0`, `tcp_notsent_lowat=131072`; Fluxgate 0.2.1 set `h2_stream_window_size=4MiB`, `h2_connection_window_size=16MiB`, `h2_ping_interval=15s`; Xray set `bufferSize=128`, `uplinkOnly=15`, `downlinkOnly=30` | Eliminated idle slow-start resets and HTTP/2 window bottlenecks for bursty voice/image streams; `jp-01` HAProxy aligned with `bufsize 65536` / `http-no-delay` | `ai-workspace-xstream/fluxgate#4`, `ai-workspace-infra/gitops#977`, `ai-workspace-infra/playbooks#1062` |
| **4. `jp-02` monolith consolidation & Gateway fix** | Retired `xray-tcp.service` and dual `xray-exporter`; merged `proxy-xhttp-in` + `proxy-tcp-in` into **`xconnect-proxy-xray.service`**; fixed `gateway_id` mismatch in `02-xconnect-gateway.yaml` (`jp-xconnect-gateway-02` / `net-jp-xconnect-02`); aligned `ansible-pull` auto-detection | Proxy + telemetry dropped from **4 processes `319.1 MiB` to 1 process `54.3–59.4 MiB` (-83%)**; Fluxgate (`28.1 MiB`) vs. HAProxy (`110.0 MiB`) saved another ~82 MiB | `ai-workspace-infra/playbooks#1063` |
| **5. `systemd-journald` & non-core daemon disable** | Tightened journald (`64M` disk, `8M` file, `3day`, `16M` runtime, `daily` vacuum + `24M/48M` cgroup caps); disabled `unattended-upgrades`, `apt-daily*`, `fail2ban`, `auditd`, and `polkit` by default in `roles/vhosts/common` | `systemd-journald` RSS fell from `105.8 MiB` (`jp-02`) / `59.8 MiB` (`jp-01`) to **`9.9–16.0 MiB`**; freed ~35–40 MiB of redundant daemons | `ai-workspace-infra/gitops#978`, `ai-workspace-infra/playbooks#1064`, `ai-workspace-infra/playbooks#1065` |
| **6. Vector jemalloc THP memory slimming** | Identified `61–73 MiB AnonHugePages` from Vector 0.41.1's embedded jemalloc 5.3.0 under Linux `THP=always`; injected `MALLOC_CONF=narenas:1,dirty_decay_ms:1000,muzzy_decay_ms:0,thp:never,retain:false`, `TOKIO_WORKER_THREADS=1`, `MALLOC_ARENA_MAX=2`, dropped unused `system_logs` source, lowered `disk_v2` buffer to `256 MiB`, capped `MemoryHigh=72M / MemoryMax=128M` | `vector` RSS fell to **`71.5 MiB`** (`jp-02`, **-39.6%**) and **`80.4 MiB`** (`jp-01`, **-38.5%**); `AnonHugePages` hit zero (`61.4 MiB -> 0`); cgroup dropped to `45–54 MiB`; zero disruption to `:8686` or remote write | `ai-workspace-infra/gitops#979`, `ai-workspace-infra/playbooks#1066` |

---

## 2. XConnect Five Core Services Topology Diagram

After consolidation, edge nodes run strictly **5 core/support services** (control plane, L7 ingress, two isolated data planes, and core metrics/billing collector) with full isolation across configs, ports, and Unix sockets:

![XConnect Five Core Services Topology Diagram](assets/xconnect-core-topology.png)

### Mapping Core Services to Playbook Roles

| Core Service | Binary & Runtime Mode | Listen / Socket / Key Paths | Playbook Role |
| :--- | :--- | :--- | :--- |
| **`xconnect-edge-agent`** | `/usr/local/bin/agent-proxy` (single control-plane syncer) | `/etc/agent/conf.d/01-agent-proxy.yaml` (Proxy)<br>`/etc/agent/conf.d/02-xconnect-gateway.yaml` (Gateway) | `roles/vhosts/xconnect-edge-agent` |
| **`fluxgate`** | `/usr/local/bin/fluxgate v0.2.1` (L7 TLS ingress) | `*:443` (`*.svc.plus`), `127.0.0.1:9102/metrics`<br>`/split/* -> /dev/shm/xray.sock`<br>`/xconnect/* -> /run/xconnect-gateway/xray.sock` | `roles/vhosts/fluxgate` |
| **`xconnect-proxy-xray`** | `/usr/local/bin/xray` (embedded `xray-exporter` + in-memory `stats.Manager`) | `/dev/shm/xray.sock,0666` (`proxy-xhttp-in`)<br>`0.0.0.0:1443` (`proxy-tcp-in` Vision)<br>`127.0.0.1:8080/scrape`, POST `:8686` | `roles/vhosts/xconnect_proxy` (`xray_merged_mode: true`, depends on `xray-core`) |
| **`xconnect-gateway-xray`** | `/usr/local/bin/xray` (standalone bare `-config` process, no exporter) | `/run/xconnect-gateway/xray.sock,0660` (`xconnect-vless-in`)<br>outbound `redirect 127.0.0.1:51820` (WireGuard `xconzero0`) | `roles/vhosts/xconnect_gateway` |
| **`vector`** | `/usr/bin/vector 0.41.1` (`MemoryHigh=72M / MemoryMax=128M`) | `127.0.0.1:8686` billing relay (256 MiB disk_v2)<br>15s scrape `:8080 / :9102 / :9100 / :9256` + single `journald` | `roles/vhosts/vector-agent` + `roles/vhosts/xconnect_node_log_policy` |

---

## 3. 40 VU × 30 min vs. 500 VU × 30 min k6 Load-Test Results

Both runs drove continuous load from a macOS client through local `/opt/homebrew/bin/xray` (VLESS+XHTTP+TLS, `address=jp-xconnect-02.svc.plus:443`, `path=/split`, `mode=auto`, `fp=chrome`, `alpn=h2,http/1.1,h3`) against `https://cp.cloudflare.com/generate_204` (`k6_test_profile=proxy_capacity`: `7.5m` linear ramp-up -> `15m` steady peak -> `7.5m` ramp-down, `sleep(1)` think time per request).

![40 VU vs 500 VU 30-minute 1s throughput and latency comparison](assets/k6-40vu-vs-500vu-timeseries.png)

### A. Client k6 Full-Cycle Core Metrics Comparison

| Metric | 40 VU × 30 min Baseline | 500 VU × 30 min Stress Test | Threshold |
| :--- | :---: | :---: | :--- |
| **Max concurrent VUs** | `40` VUs | **`500` VUs** (`ulimit -n 65536`) | — |
| **Total requests / avg QPS** | `47,896` (`26.60 req/s`; steady `35.34/s`) | **`250,172` (`138.90 req/s`; warmed steady `206.24/s`)** | — |
| **HTTP error rate (`http_req_failed`)** | `0.10%` (`50`; availability `99.90%`) | **`0.33%` (`843 / 250,172`; availability `99.66%`)** | **`PASS`** (`< 1.00%`) |
| **Latency Min / Avg / P50** | `0.00 / 130.70 / 107.75 ms` | `0.00 / 1,623.76 / 965.44 ms` | — |
| **Latency P90 / P95 / Max** | `172.20 /` **`207.10 ms`** `/ 3,235.09 ms` | `3,082.56 /` **`4,591.57 ms`** `/ 60,003.77 ms` | 40 VU **`PASS`** / 500 VU **`FAIL`** (`<= 1500 ms`) |
| **Total transfer** | `28 MB` RX / `4.2 MB` TX | `147 MB` RX / `23 MB` TX | — |

- **500 VU failure breakdown (`843 / 250,172`)**: `647` `unexpected EOF`, `185` `request timeout (60s)`, `10` `EOF`, `1` local `connection reset by peer`. Full-cycle share of `proxy duration < 1500ms` was `69%` (`174,508 / 250,172`); `k6` exited `99` (availability passed, latency budget exceeded).
- **Connection-pool hysteresis**: As visible in the time series above, early steady-state under 500 VUs (`455–660s`) stalled at `86.22 req/s` (implied avg latency `4,798.8 ms`). After a connection reset around `t ≈ 600s` rebuilt the H2/XHTTP multiplexed pool, **steady-state from `900–1350s` surged and held at `206.24 req/s` (implied avg latency dropping to `1,424.3 ms`)**.

### B. `jp-xconnect-02.svc.plus` Server Health During the 500 VU Run

On `939 MiB RAM / 0 Swap`: **zero OOMs, `NRestarts = 0` across all 5 core services, and zero `error/warn` lines in core service logs**:

| Server Metric | Pre-test (`01:12Z`) | 500 VU Peak (`01:30Z`) | End of Test (`01:43Z`) | Delta / Note |
| :--- | :---: | :---: | :---: | :--- |
| **Load Avg (`2 vCPU`)** | `0.00, 0.03, 0.06` | `0.79, 0.70, 0.44` | `0.28, 0.49, 0.48` | CPU not saturated |
| **Memory Used / Free / Avail (MiB)** | `499 / 165 / 440` | **`810 / 93 / 128`** | `798 / 59 / 141` | Tight at peak, no OOM |
| **Sockets (Total / TCP / Estab)** | `207 / 65 / 45` | **`1,498 / 1,274 / 1,222`** | `835 / 700 / 591` | Sustained >1,200 concurrent conns |
| **`fluxgate` RSS / CPU** | `28.1 MiB` (`0.8%`) | `199.1 MiB` (`2.0%`) | `202.0 MiB` (`2.9%`) | UDS `status=200` **`+270,033`**, `502` **`+0`**, `upstream_errors` **`+0`** |
| **`xconnect-proxy-xray` RSS / CPU** | `60.0 MiB` (`0.3%`) | `149.1 MiB` (`1.9%`) | `179.7 MiB` (`3.1%`) -> settled to `121.0 MiB` | `goroutines` peak `2,923`; `alloc` peak `60.68 MB` |

---

## 4. Measured Knee and Memory Scaling Model (k6 1s Sampling Curves)

![Measured concurrency knee and 939 MiB memory scaling curves](assets/knee-and-memory-scaling.png)

### 1. Ramp-Up Little's Law Knee Analysis

Because each VU runs `XHTTP GET + sleep(1s)`, Little's Law derives implied average request latency from instantaneous QPS: $\text{Lat}_{\text{ms}} = (\text{VUs}/\text{QPS} - 1)\times 1000$:

| Ramp-Up Sample VU | Measured QPS (req/s) | Marginal Efficiency (`QPS/VU`) | Implied Avg Latency | Region Assessment |
| :---: | :---: | :---: | :---: | :--- |
| **`40`** *(40VU steady)* | `35.34` | **`0.8835`** | `131.9 ms` | Linear, uncongested (actual `P95 = 207.1 ms`) |
| **`100`** | `59.24` | `0.5945` | `682.1 ms` | Healthy linear scaling |
| **`150`** | **`86.62`** | **`0.5790`** | **`727.0 ms`** | **Top of sweet spot before knee** |
| **`200`** | `84.67` | **`0.4244`** | **`1,356.3 ms`** | **Little's Law queueing knee (flat QPS, ~2× latency)** |
| **`250`** | `96.24` | `0.3858` | `1,592.0 ms` | Avg latency crosses `1500 ms` |
| **`300` – `500`** | `92.0 – 100.5` | `0.327 -> 0.187` | `2,056 -> 4,348 ms` | Throughput plateau; added concurrency becomes queue delay |

### 2. 939 MiB Memory Scaling Model and Physical OOM Boundary

- **Proxy marginal RAM slope (`Fluxgate + xconnect-proxy-xray`)**: Scales from `88.1 MiB` (`0 VU`) -> `~90 MiB` (`40 VU`) -> `381.7 MiB` (`500 VU` peak; combined `VmHWM` `390.8 MiB`), giving a linear slope of **`0.587 – 0.634 MiB/VU`**.
- **Fixed non-proxy overhead (measured post-Vector tuning at `09:50 CST`)**: Total committed non-proxy memory is **`451.7 MiB`** (`vector 71.1 + journalctl 15.1 MiB`, `xconnect-host-metrics 49.0 MiB`, `xconnect-edge-agent 19.2 MiB`, `xconnect-gateway-xray 13.5 MiB`, plus OS/kernel/`/tmp` tmpfs **`75 MiB`**). Clearing the `75 MiB` `/tmp` tmpfs lowers fixed overhead to **`376.7 MiB`**.
- **OOM safety capacity comparison**:

| Memory Watermark | Current (with `/tmp` `75 MiB`) | After Clearing `/tmp` |
| :--- | :---: | :---: |
| **75% RAM (`704.2 MiB`, `235 MiB` headroom)** | Proxy budget `252.6 MiB` -> **`280 – 296 VUs`** | Proxy budget `327.6 MiB` -> **`408 – 415 VUs`** |
| **80% RAM (`751.2 MiB`, `188 MiB` headroom)** | Proxy budget `299.5 MiB` -> **`360 – 370 VUs`** | Proxy budget `374.5 MiB` -> **`488 – 489 VUs`** |
| **Operating sweet spot (CPU/latency bound)** | **`100 – 150 VUs` (~`300 – 750` online users)** | Same (CPU knee arrives before RAM redline) |

---

## 5. P95 Latency Monitoring Ceiling and 2C1G AWS Lightsail ROI Comparison

![Tiered P95 latency thresholds and AWS Lightsail 2C1G ROI curves](assets/p95-slo-and-lightsail-roi.png)

### 1. Tiered P95 Latency SLO and Alert Thresholds

Live Fluxgate `:9102/metrics` (`328,397` UDS requests) showed **`87.61%` completing in `<= 50 ms`** (`83.47% <= 10 ms`), with the remaining `~12.4%` long tail coming from persistent XHTTP streams. End-to-end latency monitoring must therefore be paired with gateway connection counts:

| Alert Tier | End-to-End P95 (Blackbox / k6) | Fluxgate UDS Fast Path (`<= 50 ms` share) | `fluxgate_active_connections` | `MemAvailable` | Automated / Ops Action |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Healthy SLO** | **`<= 500 ms`** (40 VU baseline `207 ms`) | `>= 85%` | `< 150` | `>= 300 MiB` (`< 68%` used) | Normal scheduling |
| **P1 Warn** | **`> 800 ms` for 5m** | `< 80%` | `>= 160` for 5m | `< 235 MiB` (`> 75%` used) | Lower node weight / warm standby node |
| **P2 Drain / Scale (Page)** | **`> 1,500 ms` for 3m** | `< 70%` or `5xx > 0.5%` | `>= 200` for 3m | `< 188 MiB` (`> 80%` used) | **Drain new connections** to peer nodes in region |
| **P3 Circuit Break** | **`> 3,000 ms` for 2m** or error `> 1%` | `5xx > 1%` | `>= 280` | `< 120 MiB` (`> 87%` used) | **Evict from pool** to prevent OOM |

```yaml
- alert: XConnectProxyP95LatencyWarn
  expr: histogram_quantile(0.95, sum by (le, instance) (rate(k6_http_req_duration_bucket[5m]))) > 0.8
  for: 5m
  labels: { severity: warning }

- alert: XConnectProxyP95LatencyPage
  expr: histogram_quantile(0.95, sum by (le, instance) (rate(k6_http_req_duration_bucket[5m]))) > 1.5
  for: 3m
  labels: { severity: critical }

- alert: FluxgateShortPathDegraded
  expr: |
    sum by (instance) (rate(fluxgate_http_request_duration_seconds_bucket{route="uds",le="0.05"}[5m]))
    / sum by (instance) (rate(fluxgate_http_request_duration_seconds_count{route="uds"}[5m])) < 0.75
  for: 3m
  labels: { severity: critical }

- alert: FluxgateActiveConnsDrain
  expr: fluxgate_active_connections >= 200
  for: 3m
  labels: { severity: critical }
```

### 2. 2C1G AWS Lightsail ROI Comparison (Amortized Compute + Amortized Traffic)

AWS Lightsail Linux `2 vCPU / 1 GiB RAM` (`$7/mo` IPv4 reference tier, alongside `$10/mo` and `$12/mo` comparison tiers) includes a **`2 TB/mo` (`2,048 GB`) free transfer allowance**. True per-user monthly unit cost must sum **amortized compute (`Compute/user`)** and **amortized traffic (`Traffic/user`)**:

- **Compute baseline**: With online users `U = 4 × VU`, per-user compute cost is `C_comp = P_plan / U`, with `G_free = 2048 GB / U` bundled transfer (e.g., at `120 VU = 480 users`, compute is **`$0.0146/user/mo`** with **`4.27 GB/user/mo`** included).
- **Two traffic scaling strategies** when per-user transfer `G_user > G_free`:
  1. **Scale out 2C1G nodes to pool `2 TB` transfer bundles (recommended)**: Each added `$7/mo` node scales CPU/RAM linearly and locks marginal transfer at **`$7 / 2048 GB = $0.00342 / GB`** (`$0.00488/GB` at `$10`; `$0.00586/GB` at `$12`), yielding `C_total = C_comp + max(0, G_user - G_free) × $0.00342/GB`.
  2. **Absorb AWS Asia-Pacific (Tokyo) overage on one node (anti-pattern)**: Beyond `2 TB/mo`, AWS bills **`$0.09 / GB`** (**26.3×** more expensive than pooled node bundles), causing bandwidth cost to dominate instantly.

#### A. Compute, Free Allowance, and Blended Cost Matrix (`$7 / $10 / $12` Tiers)

| Concurrency Target (`@4x` Users) | Steady QPS / Mo. Requests | Included Free Quota (`2048GB / U`) | `$7/mo` Compute + Traffic<br>(`≤Free` \| `10GB Pooled` \| `20GB Pooled`) | `$10/mo` Tier<br>(`Compute` \| `10GB Pooled`) | `$12/mo` Tier<br>(`Compute` \| `10GB Pooled`) | Single-Node `$0.09/GB` Overage<br>(`@10GB/user` Anti-pattern) | SLO Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`40 VU` Conservative** (`~160` users) | `35.34` (`91.6M`) | `12.80 GB/user` | `$0.0438` \| `$0.0438` *(within free)* \| `$0.0684` | `$0.0625` \| `$0.0625` | `$0.0750` \| `$0.0750` | `$0.0438` *(1.6TB total, no overage)* | `PASS` (`207ms`) |
| **`120 VU` Sweet Spot** (`~480` users) | `80.0` (`207.4M`) | **`4.27 GB/user`** | **`$0.0146` \| `$0.0342` \| `$0.0684`** | **`$0.0208` \| `$0.0488`** | **`$0.0250` \| `$0.0586`** | **`$0.5306/user`** *($247.7/mo overage)* | **`PASS` (Best ROI)** |
| **`160 VU` Soft Cap** (`~640` users) | `100.0` (`259.2M`) | `3.20 GB/user` | `$0.0109` \| `$0.0342` \| `$0.0684` | `$0.0156` \| `$0.0488` | `$0.0188` \| `$0.0586` | `$0.6229/user` *($391.7/mo overage)* | Approaching warn |
| **`200 VU` Drain Line** (`~800` users) | `110.0` (`285.1M`) | `2.56 GB/user` | `$0.0088` \| `$0.0342` \| `$0.0684` | `$0.0125` \| `$0.0488` | `$0.0150` \| `$0.0586` | `$0.6784/user` *($535.7/mo overage)* | Queue knee (shift traffic) |
| **`500 VU` Stress Test** (`~2000` users) | `138.9` (`360.0M`) | `1.02 GB/user` | `$0.0035` \| `$0.0342` \| `$0.0684` | `$0.0050` \| `$0.0488` | `$0.0060` \| `$0.0586` | `$0.8113/user` *($1,615.7/mo overage)* | **`FAIL` (`4.59s`, 89% RAM)** |

#### B. Cost Breakdown for Three User Profiles at `120 VU` (`480` Users, `$7/mo` Tier)

| User Traffic Profile | Per-User Monthly (`Node Total`) | ① Compute (`Compute/user`) | ② Traffic (`Pooled $0.00342/GB`) | **Blended Monthly Cost** | vs. Single-Node Overage (`$0.09/GB`) | Takeaway |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Light signaling / web** | **`<= 4.27 GB/user`** (`<= 2.0 TB`) | **`$0.0146 / user`** | **`$0.0000 / user`** *(inside 2TB)* | **`$0.0146 / user / mo`** | **`$0.0146 / user / mo`** | One `120 VU` node captures both compute and free transfer |
| **Daily office / AI coding** | **`10.0 GB/user`** (`4.8 TB`) | **`$0.0146 / user`** | **`+$0.0196 / user`** *(5.73 GB extra)* | **`$0.0342 / user / mo`** | `$0.5306 / user / mo` *(15.5× pricier)* | Pool `2.4` × `$7` nodes for ~3.4¢/user/mo |
| **Heavy streaming / video** | **`20.0 GB/user`** (`9.6 TB`) | **`$0.0146 / user`** | **`+$0.0538 / user`** *(15.73 GB extra)* | **`$0.0684 / user / mo`** | `$1.4306 / user / mo` *(20.9× pricier)* | Bandwidth dominates; scale out horizontally per `2 TB/node` |

### Key Operating Recommendations
1. **Target `120–150 VUs` (~`480–600` online users) per 2C1G node**: Cuts pure compute cost **3×** vs. `40 VU` (`$0.0438 -> $0.0146/user/mo`); at `10 GB/user/mo`, pooling multiple `$7/mo` nodes (`$0.00342/GB`) achieves a Pareto-optimal **`$0.0146 + $0.0196 = $0.0342/user/mo`**.
2. **Use four unified autoscaling/drain triggers: `200 VUs` / `P95 > 1500 ms` / `MemAvailable < 188 MiB` / `monthly egress > 1.8 TB (90%)`**, keeping 0-Swap instances out of `> 80%` RAM and away from `$0.09/GB` overage penalties.
3. **Purge the `75 MiB` `/tmp` tmpfs residue and wire Vector `:8686` traffic snapshots into billing circuit-breaking**: When any node hits `1.8 TB` cumulative monthly egress, `accounts.svc.plus` automatically lowers its routing weight to shift new flows to sibling nodes still below `2 TB`.
