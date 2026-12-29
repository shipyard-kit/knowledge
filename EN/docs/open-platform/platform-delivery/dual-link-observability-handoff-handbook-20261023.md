---
title: Dual-Link Observability Implementation and Delivery Handoff Handbook
lang: en
date: 2026-10-23
status: published
category: reference
tags:
- observability
- performance
description: '**Document Version**: v2026.10.23-r2 (retains r1 historical receipts) **Prepared**: 2026-10-23T20:28:00+08:00
  **Project Board**: [GitHub Projects #4: Network Latency and Traffic Accounting Observability](https://github.com/orgs/ai-workspace-service'
entity: open-platform
doc_type: reference
slug: dual-link-observability-handoff-handbook-20261023
---

# Dual-Link Observability Implementation and Delivery Handoff Handbook

> **2026-10-23 r2 Addendum (supersedes r1 historical execution examples below)**: The network link ends at proxy node egress and excludes databases; the full traffic accounting link remains independent. The five OPEN application PRs remain unmerged; #722/#183 are merged, though deployment was not re-verified in this round. Hardcoded ports/SSH users, container loopback, unconditional restarts, and "zero overhead" claims in r1 must not be executed directly; see Section 8.


**Document Version**: v2026.10.23-r2 (retains r1 historical receipts)
**Prepared**: 2026-10-23T20:28:00+08:00
**Project Board**: [GitHub Projects #4: Network Latency and Traffic Accounting Observability](https://github.com/orgs/ai-workspace-services/projects/4)
**Plan Baseline**: [network-and-traffic-otel-plan-20261021.zh.md](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/records/prod-v3-v4-20261020/network-and-traffic-otel-plan-20261021.zh.md)

---

## 1. Plan Overview and Core Safety Constraints

This project builds and deepens **dual-link observability** in parallel while strictly protecting core business operations, proxy connectivity, and billing data consistency:

1. **Network latency link**: Measure and separate network RTT, DNS resolution, TCP connect, TLS handshake, TTFB, total request duration, application processing, queuing, and database latency. Missing data is strictly marked `unknown`/`not_observed`—never filled with `0`.
2. **Traffic accounting link**: End-to-end observation, metric aggregation, and acceptance covering Vault → config validation → 0600 credential file → Exporter → snapshot probe → Vector → Billing → PostgreSQL → Accounts → Portal.

### Core Safety Red Lines and Constraints
- **Single backend aggregation**: All metrics, logs, and traces aggregate **exclusively** to the existing `observability.svc.plus` (`observability-shared-0` node), reusing the existing Collector, VictoriaMetrics, VictoriaLogs, VictoriaTraces, and Grafana. Do not create a second gateway or dual-write to external platforms.
- **Unchanged business ownership**: Telemetry is for observation only—never a billing, deduplication, or financial fact. Business usage, quotas, and ledgers remain owned by the business PostgreSQL database.
- **Single delivery path**: Keep **Xray Exporter → Vector → Billing** as the sole usage reporting path; never enable active Billing pulling, and never allow agents to bypass Vector to hit Billing directly.
- **Fault isolation**: When telemetry fails, times out, overflows its queue, or loses Collector connectivity, use a bounded queue (`2048`) and asynchronous non-blocking batching so business connections, snapshot collection, billing settlement, and API responses are never blocked.
- **Credentials and privacy**: The sole authority for the token is `INTERNAL_SERVICE_TOKEN` at the Vault path (`existing Vault runtime path (resolved by deployment declarations)`). Never output tokens, passwords, emails, full UUIDs, SQL parameters, DSNs, or request bodies in metric labels, logs, trace attributes, events, or PRs.
- **Current execution status**: All code changes and unit tests were completed in isolated worktrees. **Keep the relevant PRs open and strictly unmerged to `main`**; no production deployment, service restart, synthetic production traffic, or database migration has been executed.

---

## 2. Current Progress and Project Board Inventory

All PRs associated with GitHub Project 4 ([Network Latency and Traffic Accounting Observability](https://github.com/orgs/ai-workspace-services/projects/4)) are listed below:

```mermaid
flowchart TD
    subgraph S1["Merged to Main (Baseline Merged)"]
        K1["knowledge#181: Planning Spec"] -->|Merged| KM["Knowledge main"]
        K2["knowledge#183: Acceptance Receipts"] -->|Merged| KM
        P1["playbooks#722: Collector/Dashboards/Scripts"] -->|Merged| PM["Playbooks main"]
    end

    subgraph S2["In Review and Kept Unmerged (Open & Unmerged)"]
        direction TB
        E1["xray-exporter#21: Probe Metrics & W3C/httptrace"]
        B1["billing-service#54: P1a Ingest Pipeline Spans"]
        B2["billing-service#55: P2b Atomic Accounting Tx & Idempotency Fixes"]
        A1["accounts#264: Query Spans & DB Error Classification"]
        UI1["portal#462: Four Usage States & Date.UTC"]
    end

    E1 -.->|Upload Snapshot| B1
    B1 -.->|Tx & Ingest| B2
    B2 -.->|Read Usage| A1
    A1 -.->|Display| UI1
```

### PR Status Matrix

| Repository | PR # | Branch & Latest Commit SHA | Board Status | Current Merge Status | Responsibility & Scope |
| --- | --- | --- | --- | --- | --- |
| `ai-workspace-services/billing-service` | [#54](https://github.com/ai-workspace-services/billing-service/pull/54) | `feat/billing-otel-pipeline-spans-20261021`<br>`4d7bc29f93160c0b294aa4000eb9f5362242a78f` | `In Progress` | **`OPEN`**<br>(kept unmerged) | **Phase 1a observability-only**: W3C `TraceContext` propagator; 8 business-stage spans (`decode`, `validate`, `deduplicate`, `delta`, `bucket.write`, `ledger.write`, `quota.write`, `checkpoint.write`); upstream `traceparent` Span Links; `otelsql` `DisableQuery: true`; 2048 bounded queue. |
| `ai-workspace-services/billing-service` | [#55](https://github.com/ai-workspace-services/billing-service/pull/55) | `fix/billing-atomic-accounting-tx-20261021`<br>`a47fa5337c22b95830c73e0fa654d21b48d6d525` | `In Progress` | **`OPEN`**<br>(kept unmerged) | **Phase 2b independent accounting tx PR**: `WithinAccountSampleTx` (`BeginTx` + `FOR UPDATE` row lock); prevents duplicate snapshot replay zeroing; prevents out-of-order old snapshots from triggering false resets; accumulates multiple increasing snapshots in the same minute to prevent dropped bytes or missed quota deductions. |
| `ai-workspace-services/accounts` | [#264](https://github.com/ai-workspace-services/accounts/pull/264) | `feat/accounts-usage-otel-window-20261021`<br>`500f051f831d68094aaf7864050e0f3e95fe3f07` | `In Progress` | **`OPEN`**<br>(kept unmerged) | **Phase 1a & 1c**: W3C propagation; `otelsql` SQL sanitization; usage/billing/identity query spans; backward-compatible `freshnessState` field; DB errors return 500 instead of silently masquerading as 0; 100% independent classification of slow service vs slow DB. |
| `ai-workspace-services/portal` | [#462](https://github.com/ai-workspace-services/portal/pull/462) | `feat/portal-usage-error-freshness-state-20261021`<br>`03465a30516ab89ab0b4e4c6668f7eae937cddaf` | `In Progress` | **`OPEN`**<br>(kept unmerged) | **Phase 1c**: Strictly distinguishes query failure (`—`), loading (`—`), true zero usage (`0 B`), and stale-data hint (`syncDelaySeconds > 300`); `monthStart` uses `Date.UTC` to eliminate browser timezone drift. |
| `ai-workspace-xstream/xray-exporter` | [#21](https://github.com/ai-workspace-xstream/xray-exporter/pull/21) | `feat/exporter-telemetry-envelope-probe-20261021`<br>`a5f57c7f56ea71db4e6a40be903b6ce233de289c` | `In Progress` | **`OPEN`**<br>(kept unmerged) | **Phase 1 & 2a**: Optional `snapshot_ref` and W3C `traceparent`; `push_enabled` distinguishes disabled push from active; `httptrace` staged metrics (DNS/TCP/TLS/TTFB/Total; reused connections never filled with 0). |
| `ai-workspace-infra/playbooks` | [#722](https://github.com/ai-workspace-infra/playbooks/pull/722) | `feat/dual-link-otel-observability-20261021`<br>`3b825079bedfeadc61538ef93b7eace8f66640df` | `In Progress` | `MERGED` | Central Collector `:10428` port and Caddy `/otlp/*` route fixes; PII attribute scrubbing; cross-linked dual Grafana dashboards; V4 container `OTEL_*` injection; `v4_traffic_chain_acceptance.sh` zero-traffic support. |
| `ai-workspace-services/knowledge` | [#183](https://github.com/ai-workspace-services/knowledge/pull/183) | `docs/dual-link-otel-acceptance-receipts-20261021`<br>`ab0c391dac211849f9e68aaa824c69127058f434` | `In Progress` | `MERGED` | Knowledge update: records live two-cycle verification facts, 7-node two-cycle matrix, full test receipts, and cross-repo delivery checklist. |
| `ai-workspace-services/knowledge` | [#181](https://github.com/ai-workspace-services/knowledge/pull/181) | `feature/traffic-otel-plan-20261021`<br>`ff51a4614e3bf0b07741f15b3bef14d902f5eba7` | `Done` | `MERGED` | Authoritative baseline planning document committed. |

---

## 3. Live Verification Facts and Evidence Ledger

Read-only verification of production and observability nodes was executed during `2026-10-21T09:38:00Z`–`09:50:00Z` (`17:38`–`17:50 +08:00`):

### 3.1 Centralized Observability Hub (`observability-shared-0`)
- **Host environment**: GCP project `OBSERVABILITY_PROJECT`, zone `asia-east1-a`, public IP `OBSERVABILITY_NODE_ADDRESS`.
- **Running components verified**:
  - `xstream_otel_collector` (`otel/opentelemetry-collector-contrib:0.114.0`)
  - `xstream_victoriametrics` (`victoriametrics/victoria-metrics:v1.106.1`, listening on `:9090`)
  - `xstream_victorialogs` (`victoriametrics/victoria-logs:v1.4.0-victorialogs`, listening on `:9428`)
  - `xstream_victoriatraces` (`victoriametrics/victoria-traces:v0.1.0`, listening on `:10428`)
  - `xstream_grafana` (`grafana/grafana:11.3.1`, listening on `:3000`)
- **Metrics and Traces verification**:
  - Active VictoriaMetrics scrape jobs: `["aws-costs","azure-costs","blackbox","gcp-costs","node-exporter","process-exporter","prometheus","vector","victoria-traces","web-saas-accounts","web-saas-billing","web-saas-console","xhttp-caddy","xray"]`.
  - `spanmetrics` is actively emitting `traces_span_metrics_calls_total` and `traces_span_metrics_duration_milliseconds_*` in real time.
- **Live configuration defects identified and fixed**:
  1. In `/opt/observability-server/otel/otel-collector.yml`, `otlphttp/victoria-traces` previously pointed to `endpoint: http://victoria-traces:4318`, causing connection-refused errors; fixed in [#722](https://github.com/ai-workspace-infra/playbooks/pull/722) to `http://victoria-traces:10428/insert/opentelemetry`.
  2. In `observability.caddy.j2`, `@otlp_*` matchers shadowed `handle_path /otlp/*` (`127.0.0.1:4319`); fixed in [#722](https://github.com/ai-workspace-infra/playbooks/pull/722).

### 3.2 Production Application Node (`web-saas-prod-v4`)
- **Host environment**: GCP project `APPLICATION_PROJECT`, zone `asia-east1-b`, public IP `APPLICATION_NODE_ADDRESS`.
- **Running components**:
  - `billing-service:sha-77557d796a66dcd3373d7731125890bd91ebc5d3`
  - `accounts:v2026.10.21-r13`
  - `portal:v2026.10.21-r9`
  - `postgres:17-alpine`
- **Ingestion heartbeat**: The Billing container steadily receives **12** `POST /v1/ingest/snapshots` requests per minute (`0` errors), corresponding to 6 of the 7 remediated nodes × 2 transports.

### 3.3 Seven-Node × Dual-Transport Two-Cycle Read-Only Acceptance Matrix

```mermaid
graph LR
    subgraph SGP["Singapore Node (Abnormal)"]
        SG["sg-free-selfhost-prod-v2"] -.->|Vector not forwarding / 404 / blocked| BL["Billing Ingest"]
    end
    subgraph OK_Nodes["Healthy Reporting Nodes (6 nodes x 2 transports)"]
        JP1["jp-xconnect (xhttp: positive 134MB / tcp: 0 conns)"] -->|POST 200 OK| BL
        JP2["jp-xconnect-01 (xhttp: positive 1.8MB / tcp: 0 conns)"] -->|POST 200 OK| BL
        PH["ph-xconnect (xhttp: zero 0B / tcp: 0 conns)"] -->|POST 200 OK| BL
        US["us-free-selfhost (xhttp & tcp: 0 conns)"] -->|POST 200 OK| BL
        AF["agent-server-free (xhttp & tcp: 0 conns)"] -->|POST 200 OK| BL
        AP["agent-server-plus (xhttp & tcp: 0 conns)"] -->|POST 200 OK| BL
    end
    BL --> PG[(PostgreSQL 17)]
    PG --> AC[Accounts API]
    AC --> UI[Portal User Center]
```

| Node Domain | Transport | Billing Per-Minute Arrival Offset / Latency | Last 5m Buckets / Bytes / Checkpoint Advance | Verdict |
| --- | --- | --- | --- | --- |
| `jp-xconnect.svc.plus` | `xhttp` | `:42.815Z` / `~12.4ms` | Buckets `10`, delta `134,311,912 B`, checkpoint advances every 60s (`age <= 45s`) | **`PASS`** (positive traffic healthy) |
| `jp-xconnect.svc.plus` | `tcp` | `:42.928Z` / `~89µs` | 200 OK every 60s, `Samples: []` (no active conns, no DB write) | **`PASS`** (empty-sample delivery healthy) |
| `jp-xconnect-01.svc.plus` | `xhttp` | `:11.098Z` / `~7.1ms` | Buckets `5`, delta `1,859,259 B`, checkpoint advances every 60s | **`PASS`** (positive traffic healthy) |
| `jp-xconnect-01.svc.plus` | `tcp` | `:11.087Z` / `~91µs` | 200 OK every 60s, `Samples: []` | **`PASS`** (empty-sample delivery healthy) |
| `ph-xconnect.svc.plus` | `xhttp` | `:18.333Z` / `~11.2ms` | Buckets `10`, delta `0 B`, checkpoint advances every 60s (`age=25s`) | **`PASS`** (true zero-traffic healthy) |
| `ph-xconnect.svc.plus` | `tcp` | `:19.353Z` / `~80µs` | 200 OK every 60s, `Samples: []` | **`PASS`** (empty-sample delivery healthy) |
| `us-free-selfhost-prod-v2.svc.plus` | `xhttp` & `tcp` | `:11.477Z` / `:11.590Z` (`~90µs`) | Vector sent counter in VictoriaMetrics increments `+2`/min exactly, `buffer_events=0` | **`PASS`** (Vector forwarding healthy) |
| `agent-server-free-prod-v2` | `xhttp` & `tcp` | `:01.238Z` / `:01.239Z` (`~70µs`) | 200 OK every 60s, `Samples: []` | **`PASS`** (empty-sample delivery healthy) |
| `agent-server-plus-prod-v2` | `xhttp` & `tcp` | `:07.823Z` / `:08.103Z` (`~110µs`) | 200 OK every 60s, `Samples: []` | **`PASS`** (empty-sample delivery healthy) |
| `sg-free-selfhost-prod-v2.svc.plus` | `xhttp` & `tcp` | **No requests arriving at Billing** | Local snapshot probe succeeds, but VictoriaMetrics lacks metrics, Billing receives nothing, DB checkpoint stuck at 10-18 (`age=268,159s`) | **`FAIL` / `BLOCKED`**<br>(Vector forwarding broken) |

> [!WARNING]
> Singapore node `sg-free-selfhost-prod-v2.svc.plus` is in **`FAIL / BLOCKED`** status. Do NOT declare 100% end-to-end acceptance while it remains unresolved. See Section 5 for troubleshooting guidance.

---

## 4. Offline and Isolated Verification Evidence Receipts

All functional verifications were completed against real test suites, disposable isolated containers (Docker PG17), or pinned image digests:

### 4.1 Core Test Case Execution Summary

| Case ID | Execution Target & Test Harness | Verification Scope & Assertions | Result | Exit Code / Skips |
| --- | --- | --- | --- | --- |
| `CASE-P0-CRED` | Playbooks local Python 3.14 + Ansible 14.3.1 | Missing/invalid token fails closed; `0600` permissions; repeated runs `changed=0`; Xray never restarted; zero credential leakage in output. | **`PASS`** (8/8 passed) | `0` / `0` |
| `CASE-P0-PROD-ID` | Playbooks `v4_duplicate_producer_identity_test.py` | Uniqueness across 14 active producers (7 nodes × 2 transports), blocking dual-source contention on the same identity. | **`PASS`** (4/4 passed) | `0` / `0` |
| `CASE-P1B-COLL` | Playbooks `test_dual_link_observability_contract.py` | Collector points to `:10428`; sensitive PII attributes scrubbed; Caddy route unshadowed; unique UIDs and cross-links across both dashboards; zero-traffic mode. | **`PASS`** (15/15 passed) | `0` / `0` |
| `CASE-P1A-BILL-SPANS` | Billing `feat/billing-otel-pipeline-spans-20261021` | W3C propagation; Span Links; 8-stage business spans; UUID, email, token, SQL, and bodyPrefix strictly excluded. | **`PASS`** (all packages passed) | `0` / `0` |
| `CASE-P1A-BILL-LOAD` | Billing `TestOTelBeforeAfterLoadParityAndBoundedQueueUnderCollectorOutage` | 350 consecutive rounds (`>2,800` spans, overflowing 2048 queue) while Collector unreachable; accounting 100% identical, heap delta `<=32MiB`. | **`PASS`**<br>(balance identical at `-26250`, heap delta `2.30 MiB`) | `0` / `0` |
| `CASE-P2B-BILL-TX` | Billing `fix/billing-atomic-accounting-tx-20261021` + **disposable local Docker PG17** | `BeginTx` + `FOR UPDATE`; fault injection at each write point rolls back cleanly without double-charging on retry; duplicate replay cannot zero; out-of-order snapshot cannot falsely reset; same-minute snapshots accumulate without dropping bytes; 8-way concurrency. | **`PASS`**<br>(includes PG17 table writes and concurrency tests) | `0` / `0` |
| `CASE-P2A-VEC-0411` | Pinned `timberio/vector:0.41.1-debian@sha256:87ef5d...` | Vector 0.41.1 live test: `503` retry recovery; disk buffering on Billing disconnect (512MiB disk buffer); replay after Vector restart; `snapshot_ref` and `traceparent` preserved intact. | **`PASS`**<br>(`retry_503_recovered=true`<br>`disk_restart_recovered=true`) | `0` / `0` |
| `CASE-P1A-ACC-LAT` | Accounts `feat/accounts-usage-otel-window-20261021` | W3C propagation; SQL sanitization; DB error returns 500 rather than masquerading as 0; `freshnessState`; 20 runs each of slow service vs slow DB classified 100% independently. | **`PASS`**<br>(20/20 slow service and 20/20 slow DB classified accurately) | `0` / `0` |
| `CASE-P1C-PORTAL-UI` | Portal `feat/portal-usage-error-freshness-state-20261021` | Four-state distinction: query failure (`—`), loading (`—`), true zero (`0 B`), stale-data hint; `currentUtcMonthStartIso` strictly uses `Date.UTC`. | **`PASS`** (28/28 tests passed, typecheck 0 errors) | `0` / `0` |
| `CASE-P1-EXP-HTTP` | Exporter `feat/exporter-telemetry-envelope-probe-20261021` | `snapshot_ref`/`traceparent` injection; `push_enabled` distinction; `httptrace` connect/reuse (no zero-fill)/plaintext/untrusted TLS/Refused/Cancel classification. | **`PASS`** (12/12 tests passed) | `0` / `0` |

---

## 5. Future Production Release Guide and Troubleshooting Runbook

Future production rollout requires explicit authorization and must follow an immutable, progressive delivery sequence:

### 5.1 Admission and Release Sequence (Runbook)

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Platform Admin
    participant PR as GitHub PRs
    participant CI as CI / Immutable Images
    participant Ops as Ansible Playbook
    participant Obs as observability-shared-0
    participant App as web-saas-prod-v4
    participant Edge as Edge Proxy Nodes

    Admin->>PR: Review & merge PRs (#722, #21, #54, #264, #462, #55)
    PR->>CI: Build immutable artifact image Tag / Digest
    Admin->>Obs: Step 1: Deploy & restart observability-server (Caddy & Collector)
    Note over Obs: Collector connects to VictoriaTraces:10428; import dual dashboards
    Admin->>App: Step 2: Update web-saas-prod-v4 services & inject OTEL_* env vars
    Note over App: Confirm billing/accounts traces aggregate to observability.svc.plus
    Admin->>Edge: Step 3: Canary update xray-exporter node by node (0600 credential protection)
    Admin->>Obs: Step 4: Run two-cycle business acceptance & dual-link dashboard review
```

1. **Step 1: Review and merge PRs**
   - Recommended merge order: `playbooks#722` → `xray-exporter#21` → `billing-service#54` → `accounts#264` → `portal#462` → `billing-service#55`.
2. **Step 2: Apply central observability configuration**
   - Apply the merged Playbooks changes on `observability-shared-0`, restarting `xstream_otel_collector` and `xstream_caddy`.
   - Verify VictoriaTraces connectivity: `curl -sI http://127.0.0.1:10428/health`, ensuring zero `connection refused` errors in Collector logs.
   - Confirm both cross-linked dashboards (`dual-link-network-latency` and `dual-link-traffic-accounting`) are ready in Grafana.
3. **Step 3: Inject env vars into application layer (`web-saas-prod-v4`)**
   - Re-render `services.env` for `web-saas-prod-v4`, inject `OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318`, and restart containers.
   - Check the Grafana dashboards on `observability.svc.plus` to verify SpanMetrics for `web-saas-billing` and `web-saas-accounts` increment normally.
4. **Step 4: Roll out edge node Exporter artifacts**
   - Strictly follow: **resolver → format validation → protect-existing-snapshots → 0600 write → restart Exporter only on change**.
   - Never restart the Xray proxy process itself or disrupt active user connections.

### 5.2 Targeted Troubleshooting for Singapore Node (`sg-free-selfhost-prod-v2`)
Snapshot uploads from the Singapore node are currently failing to reach Billing. Troubleshooting steps:
1. **Check node Vector service status**:
   ```bash
   ssh -o StrictHostKeyChecking=yes admin@sg-free-selfhost-prod-v2.svc.plus "systemctl status vector --no-pager"
   ```
2. **Verify Vector listener and ingestion**:
   ```bash
   ssh admin@sg-free-selfhost-prod-v2.svc.plus "netstat -tlpn | grep 8686"
   # 查看是否有写入错误或满盘阻塞
   ssh admin@sg-free-selfhost-prod-v2.svc.plus "journalctl -u vector -n 100 --no-pager"
   ```
3. **Check egress connectivity and DNS resolution**:
   ```bash
   # 测试从新加坡节点到 Billing 服务的 HTTP 连通性
   ssh admin@sg-free-selfhost-prod-v2.svc.plus "curl -v --connect-timeout 5 https://billing.svc.plus/healthz"
   ```
4. **Verify auth token synchronization**:
   Confirm `INTERNAL_SERVICE_TOKEN` in `/etc/xray-exporter/runtime.env` and `/etc/vector/vector.toml` matches Vault via the shared resolver from `#720`.

---

## 6. Rollback Plan and Emergency Controls

If anomalies occur during a future rollout, execute the following rollback procedures:

### 6.1 Application Layer Rollback (`billing-service` / `accounts` / `portal`)
- **Quickly silence observability**: Clear `OTEL_EXPORTER_OTLP_ENDPOINT` and `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` in `services.env` and run `docker compose up -d`; services automatically fall back to a noop tracer, eliminating telemetry overhead.
- **Image version rollback**: Switch back to the prior immutable image digests (`billing-service:sha-77557d7...`, `accounts:v2026.10.21-r13`, `portal:v2026.10.21-r9`). Because these PRs contain no destructive database migrations, rolling back requires no schema rollback and never reverts accounting facts.

### 6.2 Edge Node Rollback (`xray-exporter`)
- All new fields (`snapshot_ref`, `traceparent`) use `omitempty`; roll back the image or config to `1094bd8e11af30eda62fdbb2ecf9d8560d493829`.

### 6.3 Central Observability Rollback (`playbooks`)
- Restore the previous configuration via GitOps and re-run the Ansible Playbook; historical telemetry already written to VictoriaMetrics and VictoriaLogs is preserved.

---

## 7. Appendix and Key Resource Index

- **Project management**:
  - [ai-workspace-services Projects #4 (board)](https://github.com/orgs/ai-workspace-services/projects/4)
- **Knowledge base planning docs**:
  - [network-and-traffic-otel-plan-20261021.zh.md](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/records/prod-v3-v4-20261020/network-and-traffic-otel-plan-20261021.zh.md)
  - [prod-v4-runtime-and-snapshot-baseline-20261021.zh.md](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/records/prod-v3-v4-20261020/prod-v4-runtime-and-snapshot-baseline-20261021.zh.md)
- **Dashboard definitions**:
  - [dual-link-network-latency-dashboard.json](https://github.com/ai-workspace-infra/playbooks/blob/3b825079bedfeadc61538ef93b7eace8f66640df/roles/docker/observability-server/files/dual-link-network-latency-dashboard.json)
  - [dual-link-traffic-accounting-dashboard.json](https://github.com/ai-workspace-infra/playbooks/blob/3b825079bedfeadc61538ef93b7eace8f66640df/roles/docker/observability-server/files/dual-link-traffic-accounting-dashboard.json)
- **Local verification scripts and assets**:
  - `v4_producer_inventory_20261021.json` (historical isolated verification asset; not archived with this document)
  - `test_vector_0411_envelope_retry_restart.py` (historical isolated verification asset; not archived with this document)


## 8. r2: Client–Proxy Egress Collection and Dual-Link Implementation Plan

### 8.1 Fixed Baselines

- Network latency: Client → Local TUN/actual outbound → Public network path → Proxy node inbound and egress. Databases do not participate in performance attribution on this link.
- Traffic accounting: Vault → Config validation → 0600 credential file → Exporter → Snapshot probe → Vector → Billing → PostgreSQL → Accounts → Portal.

The complete implementation plan is written to the knowledge base at `docs/reference/dual-link-client-edge-observability-implementation-plan.zh.md`; the performance methodology and JP dual-entry case are `network-full-path-performance-whitepaper.zh.md` and `network-performance-jp-comparison-20261023.zh.md`, respectively. Local reviewable copies are delivered alongside.

### 8.2 Tool and Implementation Decisions

Clients prioritize the existing diagnostic module and real core DNS/dial/TLS/session hooks to build local TUN-to-real-outbound mappings; Linux eBPF agents are not used on macOS/iOS. Linux nodes first implement inbound/egress summaries via ss/TCP_INFO, existing node metrics, Caddy logs, and Xray session events, and evaluate eBPF/DeepFlow incremental value in isolation later. The full DeepFlow platform is not added by default; do not assume its agent can write directly to the existing Victoria backend.

Correlate by session, connection lifecycle, and explicit mapping; distinguish HTTP/2 by stream; never fabricate continuous traces without protocol context. Client and server retransmits come from each sender's own socket; Goodput, interface rate, and billing minute buckets are tracked separately. Exporter #21's httptrace measures snapshot upload requests and cannot substitute for user-to-proxy-node measurements.

### 8.3 Online PR Corrections and Historical Evidence Boundaries (This Round)

Billing #54/#55 and Portal #462 are OPEN/`mergeable=true`/`clean`; Accounts #264 is OPEN/`mergeable=null`/`unknown`; Exporter #21 is OPEN/`mergeable=true`/`unstable` (cause unaudited). #722/#183 are merged; all five OPEN PRs remain unmerged. Project card fields were not read, so `In Progress`/`Done` in the original table are not verified results from this round.

The SG link break comes from 10-21 historical receipts and has not been re-verified; the 404 root cause, SSH user, and whether port 8686 is the snapshot source remain unverified. Configs contain credentials—never `cat` them directly. Collector `127.0.0.1` must be checked per container network namespace. Caddy follows managed validate/reload rather than unconditional restarts. Noop behavior must be verified per service; complete overhead elimination cannot be promised. Fixture accounting parity and memory results do not equate to passing the p95 overhead budget.

### 8.4 Tasks and Gates

| Phase | Tasks | Current Status | Acceptance Focus |
| --- | --- | --- | --- |
| Planning | PLAN-00 dual-link baseline & tool/field contract | Written locally | Register traceable Issues later; board not updated |
| Client | NET-01/02/03 capability inventory, stage events, real outbound mapping | PLANNED | Reuse/cancel/network-switch, false-fast TUN vs `unknown` distinction |
| Node | NET-04/05 dual-end TCP & Caddy/Xray/egress events | PLANNED | Retransmit direction, RTT/window, TLS/auth/egress breakdown |
| Deep Analysis | NET-06 controlled throughput/capture; NET-07 optional eBPF PoC | PLANNED | Bounded load, capture drop/offload, backend compatibility |
| Aggregation | OBS-01 existing backend & dashboard extensions | #722 merged; extensions unimplemented | Ingest/store/query/dashboard accepted separately |
| Accounting | FLOW-01/02/03 pending PRs; FLOW-04 independent accounting | CODE_REVIEW | Disabled/empty/zero/stale, Span Links, same-window DB/API/UI |
| Acceptance | QA-01 fault/overhead; FLOW-05 SG recheck | NOT_RUN / historical BLOCKED | Separate fixture vs live evidence; missing evidence never PASS |
| Release | REL-01 immutable artifacts & UAT/prod gates | NOT_RUN | No merge/deploy/restart in this round |

Full task specs, dependencies, metric definitions, and the acceptance matrix follow the deepened plan in the knowledge base. This addendum does not implement collection or re-run historical tests.

## Related Documents

- [Deepening Implementation Plan](dual-link-client-edge-observability-implementation-plan.md): tool selection, collection contracts, task breakdown, and acceptance criteria.
- [Full-Path Performance Analysis Whitepaper](network-full-path-performance-whitepaper.zh.md): layered methodology, TCP retransmits, RTT, windows, throughput, and L4/L7 analysis.
- [Dual-Entry Empirical Measurement Record](network-performance-jp-comparison-20261023.zh.md): actual data, ranked root causes, and missing evidence.
