---
title: "Dual-Link Observability Deepening Implementation Plan: Client, Proxy Nodes, and Traffic Accounting"
description: Fixes the two baselines (client-to-proxy-egress and independent traffic accounting), documenting tool selection, implementation contracts, progress, task breakdown, and acceptance gates.
slug: dual-link-client-edge-observability-implementation-plan
lang: en
date: 2026-10-23
version: '1.0'
status: published
category: reference
tags:
- observability
- performance
- networking
- opentelemetry
- xconnect
entity: open-platform
doc_type: reference
---

# Dual-Link Observability Deepening Implementation Plan

[Performance Methodology Whitepaper](network-full-path-performance-whitepaper.zh.md) · [JP Dual-Entry Diagnostic Case](network-performance-jp-comparison-20261023.zh.md) · [Projects #4](https://github.com/orgs/ai-workspace-services/projects/4)

## 1. Fixed Baselines and Deliverables in This Round

**Network latency link: Client → Local TUN/actual outbound → Public network path → Proxy node inbound and egress.**

**Traffic accounting link: Vault → Config validation → 0600 credential file → Exporter → Snapshot probe → Vector → Billing → PostgreSQL → Accounts → Portal.**

Network performance attribution ends at proxy node egress; databases do not belong to this link. DNS/dial/first-response timing at node egress uses controlled diagnostic targets as references and does not extend to tracing arbitrary websites or their databases. DB/API/UI latency in the traffic link is used solely to explain usage reporting/display latency and is never counted toward user proxy connection latency.

Deliverables produced in this round are reviewable documentation, tool decisions, and task contracts. No new collectors were implemented, no agents were deployed, no routing was changed, no application PRs were merged, and no load tests were run. Task IDs are planning IDs in this document—not newly created GitHub Issues—and board fields have not been modified.

## 2. Evidence Sources and Status Rules

- Historical plan and receipts: [Pinned merged plan document from Knowledge #183](https://github.com/ai-workspace-services/knowledge/blob/38d15a0840d71edb52ac9caf63782d544a6a8ab2/content/02-iac-devops/cloud-infrastructure-devsecops-baseline/records/prod-v3-v4-20261020/network-and-traffic-otel-plan-20261021.zh.md). The user additionally provided the full text of the 2026-10-21 plan and the 2026-10-23 handoff handbook.
- Online metadata for the seven PRs below was read in this round; their tests and remote runtime acceptance were not re-executed. The Project link serves as the organization entry point; card fields were not read, so board status cannot be claimed as verified.
- 2026-10-21 production/isolated receipts are historical evidence; 2026-10-23 Mac probes belong to a separate window and must not be conflated into the same event.
- Status values used: `PLANNED`, `CODE_REVIEW`, `MERGED`, `DEPLOYED`, `RUNTIME_PASS`, `FAIL`, `BLOCKED`, `NOT_RUN`. A mergeable PR does not imply all CI/review requirements are satisfied; `MERGED` does not imply it is active in production.

## 3. Existing PRs and Capability Mapping

| PR | Online Status (This Round) | Capability and Corresponding Link | Remaining Boundaries |
| --- | --- | --- | --- |
| [Billing #54](https://github.com/ai-workspace-services/billing-service/pull/54) | OPEN; mergeable=true; clean | Business-stage spans, W3C propagation, and Span Links for traffic ingest | Does not provide user-to-node TCP RTT; kept unmerged |
| [Billing #55](https://github.com/ai-workspace-services/billing-service/pull/55) | OPEN; mergeable=true; clean | Traffic accounting transaction, replay/same-minute idempotency fixes | Independent accounting review; not a prerequisite for network collection; kept unmerged |
| [Accounts #264](https://github.com/ai-workspace-services/accounts/pull/264) | OPEN; mergeable=null; unknown | Traffic query spans, SQL sanitization, error and freshness classification | Mergeability pending GitHub computation, cannot be marked CLEAN; kept unmerged |
| [Portal #462](https://github.com/ai-workspace-services/portal/pull/462) | OPEN; mergeable=true; clean | Usage loading/error/zero/stale states and UTC window | Not a proxy performance dashboard; kept unmerged |
| [Exporter #21](https://github.com/ai-workspace-xstream/xray-exporter/pull/21) | OPEN; mergeable=true; unstable | Snapshot upload envelope, probes, and httptrace | Measures upload HTTP, not user XHTTP/VLESS paths; unstable reason unaudited, kept unmerged |
| [Playbooks #722](https://github.com/ai-workspace-infra/playbooks/pull/722) | MERGED; 2026-10-21T10:59:17Z | Existing Collector/routing fixes, dual dashboards, zero-traffic script | Deployment, ingestion, query, and dashboard data each still require separate proof |
| [Knowledge #183](https://github.com/ai-workspace-services/knowledge/pull/183) | MERGED; 2026-10-23T04:03:19Z | Historical acceptance and cross-repository delivery records | Document merge does not mean new collectors are deployed |

All five OPEN application PRs remain unmerged. This document does not modify their source code or authorization scope.

## 4. Tool Selection Decisions

| Capability | Primary Choice | Alternative / Extension | Decision and Constraints |
| --- | --- | --- | --- |
| Client stage latency | Existing client diagnostic module + actual core dial/TLS/session hooks | Manual macOS curl/dig/route/mtr cross-checks | App-layer SDKs cannot masquerade as real core outbound; inventory capabilities per platform first |
| Dual-end TCP | Linux ss/TCP_INFO, nstat, node metrics; native client socket API (when available) | Linux node eBPF connection events | Do not deploy Linux eBPF agents on macOS/iOS; TUN userspace stack stats require separate adaptation |
| L7 inbound and reverse proxy | Existing Caddy metrics/sanitized logs, Xray core session events | eBPF plaintext capture on supported processes | TLS ciphertext cannot automatically yield L7; Go TLS/h2/Unix socket capability requires a PoC |
| Ad-hoc protocol analysis | Controlled dual-end tcpdump + Wireshark/tshark | Short diagnostic sessions targeting failing connections | No default full capture, no payload uploads, no default disabling of NIC offloads |
| Throughput / Goodput | Controlled-size resources and client effective-byte stats | Authorized temporary iperf3 single-stream/reverse tests | No new public ports by default; concurrency, bandwidth, and duration must all be capped |
| Telemetry aggregation | Existing Vector/OTel Collector → VictoriaMetrics/Logs/Traces → Grafana | No second default storage backend | Verify actual protocol and egress auth first; do not convert Prometheus pulls into duplicate writes |
| DeepFlow-class capability | Fill L4 connection summaries and L7 logs/spans using the existing stack first | Isolated Linux PoC comparing DeepFlow/BCC-class tools | Full DeepFlow platform is not added by default; do not assume its agent can directly replace an OTel exporter or natively write to the Victoria suite |

Recommendation: implement "real client outbound events + node connection summaries + Caddy/Xray events + existing backend" first, then decide whether a full DeepFlow platform is warranted. Any eBPF PoC must first prove incremental value, protocol coverage, overhead, and egress compatibility. If an extra backend is required, open a separate architectural decision rather than silently introducing a second observability hub.

## 5. Network Link Collection Contract

| Point | Collection / Implementation Method | Required Output | What Cannot Be Inferred |
| --- | --- | --- | --- |
| C0 Client session | Reuse diagnostic entry point to generate a short-lived diagnostic session; use monotonic clock | Client/core version, node alias, network type, TUN mode, connection reuse/coverage status | A single homepage request is not full tunnel acceptance |
| C1 App → TUN | Userspace TCP stack / core adapter events | Local accept, queue, actual outbound start events, and connection mapping | Local TCP ACK does not equal remote handshake |
| C2 Real outbound | Instrument the component performing actual DNS/dial/TLS; record reuse in proxy connection pool | DNS, dial, TLS, auth setup start/done/fail, first effective response; TCP_INFO where available | A separate sidecar curl is only an active probe and cannot substitute for production connections |
| P Public path | Matched active probes, dual-end TCP summaries, packet capture when needed | Endpoint RTT, retransmits/jitter, observation point and direction, whether probe path traverses TUN | Single-end retransmits cannot pinpoint a specific hop; single-hop mtr cannot prove zero public-path loss |
| E1 Node inbound | Linux socket summaries; eBPF accept/connect/state events if needed | Socket lifecycle, RTT/RTO, send retransmits, byte deltas, window, queues, process | Node-global counters cannot be attributed to an individual user |
| E2 Caddy | Available metrics, access/error logs for actual version; controlled request ID | TLS errors, HTTP status, handler/reverse-proxy duration, and upstream events (if available) | Without dedicated TLS events, access duration cannot be treated as TLS latency |
| E3 Xray | Credential-free session lifecycle, inbound/egress connection ID mapping | Auth result, session establishment, abnormal close, egress dial/queue/effective bytes (only where hooks exist) | Do not claim these hooks currently exist; custom protocols are not assumed decodable by generic L7 parsers |
| E4 Node egress | Egress socket TCP_INFO/connection events, controlled target tests | Send/receive bytes, retransmits, RTT, connect latency, directional throughput, egress resources | Does not extend to target application/database tracing |

Stage coverage enum: `observed`, `not_applicable`, `not_observed`, `failed`, `cancelled`. For reused connections, DNS/TLS are `not_applicable`; failed stages retain actual wait time and error, and unreached stages are never filled with zero. RTT and TTFB are named separately; queue time is computed only when explicit enqueue and dequeue events both exist.

### 5.1 Fields and Connection Correlation

Minimum fields for controlled logs/spans: `schema_version`, `diagnostic_session_id`, `event_id`, `wall_time`, `monotonic_duration`, `clock_quality`, `observation_point`, `node_alias`, `environment`, `revision`, `transport`, `direction`, `stage`, `outcome`, `error_class`, `coverage`, `connection_reused`, `connection_ref`, `parent_connection_ref`.

- `diagnostic_session_id` is a short-lived random value containing no account, permanent device ID, or VLESS UUID; it goes only into controlled logs/spans, never long-term metric labels.
- 5-tuples/ports are used briefly only in necessary controlled connection details and sanitized before persisting; connection reuse must include lifecycle context to avoid stitching across port reuse.
- Cross-proxy connections with explicit core mapping are linked by mapping; matching IP/time alone does not warrant strong correlation. When post-NAT mapping is unreliable, mark `probable`/`unknown`.
- HTTP/2 requests are distinguished by stream ID (scoped to the connection); XHTTP uplink/downlink sessions follow actual protocol correlation. Do not arbitrarily inject `traceparent` into VLESS or arbitrary user traffic.
- Propagate W3C context only on controlled HTTP endpoints or supported internal protocols; elsewhere use real event mapping / Span Links. Never fabricate continuous parent-child traces across raw TCP.

### 5.2 TCP and Throughput Metric Definitions

Record per socket / observation point / direction: RTT/rttvar/RTO, `bytes_sent`/`acked`/`received`/`retrans`, `segments_sent`/`retrans` (only if the field exists), cwnd/MSS, receive window, Send-Q/Recv-Q, unacked, close/reset. Map per platform capability matrix while preserving field origin and units.

Client retransmits = retransmissions on the client's real sending socket; server retransmits = retransmissions on the server's corresponding sending socket. Both can stem from data loss, ACK loss, reordering, or severe delay. Never count duplicate segments received by the client as client send retransmits. Retransmission rates must state the denominator and whether retransmits are included, using same-point, same-window deltas; mark uncomputable on counter reset or zero denominator.

Goodput = successfully delivered effective payload bytes / window seconds. Interface rate includes protocol overhead, retransmits, and other flows, and does not directly equal billable bytes. Window throughput, session-average throughput, and short new-flow latency are displayed separately. Never back-calculate instantaneous network throughput from minute-bucket byte deltas.

## 6. Traffic Accounting Hop-by-Hop Contract

| Hop | Implementation and Observation | Acceptance |
| --- | --- | --- |
| Vault → Validation → 0600 | Existing shared resolver; emit only resolution/validation outcome, file permissions, and content-equality boolean | Missing/invalid input fails closed; protect valid config; idempotent `changed=0`; never print values or fingerprints |
| Config → Exporter → Probe | Check actual EnvironmentFile, `push_enabled`, `collected_at`, and sample classification | Two consecutive fresh cycles; disabled push / empty sample / true zero / stale displayed separately |
| Exporter → Vector | #21 upload httptrace; push success, Vector receive increment | Correlate on the same controlled `snapshot_ref`; never bypass Vector |
| Vector → Billing | Received/sent/retry/disk queue/drop, sanitized errors | Evidence for failure/recovery/restart replay; delivery age does not masquerade as pure queue time |
| Billing → PostgreSQL | #54 stage spans; #55 independent transaction review | Separate cases for nonzero/zero/duplicate/out-of-order/reset/same-minute/concurrent; never judge billing facts from spans |
| PostgreSQL → Accounts → Portal | #264 query and error classification; #462 four states and UTC window | Cross-check DB/API/UI for the same account and window; missing data never masquerades as zero; DB belongs only to accounting link |

`snapshot_ref` is stable across retries; `batch_ref` belongs to a single delivery attempt. Neither participates in billing idempotency keys or enters metric labels. Async handoffs use Span Links; when Vector lacks dequeue events, `queue_duration=not_observed`. Historical `Samples: []` only proves empty-sample delivery, not true zero account usage.

## 7. Aggregation, Visualization, and Access Control

Network: controlled client diagnostic data passes through an existing authenticated API / permitted ingestion entry point, validated and rate-limited before entering the existing Collector. The exact reusable entry point requires code verification and is not yet implemented; never expose administrative OTLP to unauthenticated clients. Node metrics stay on existing scrape or remote-write paths, logs reuse Vector, and new spans reuse OTel; choose one write path per signal to prevent double-counting.

Traffic: keep Exporter → Vector → Billing. Business snapshots are not telemetry copies; metrics/logs/traces aggregate into the existing observability backend, and PostgreSQL remains the billing authority.

Grafana reuses the two dashboards (network and accounting). The network dashboard adds six views: client stages, TUN real outbound, dual-end L4, node inbound/egress, and collection coverage/health. The accounting dashboard shows credential-stage outcome, snapshot age, Vector queue/drop, Billing outcome, and DB/API/UI freshness. Cross-link dashboards by node/transport/environment/revision/window; exact session/trace drill-down occurs only in controlled detail views.

Low-cardinality metric labels are restricted to stage, outcome, node, environment, direction, transport, and bounded error classes—never account, email, raw URL/IP, UUID, 5-tuple, or trace/session/snapshot IDs. Fine-grained sampling stops when diagnostics are disabled; packet capture is off by default. Initial proposed retention (pending capacity/privacy review) is 7 days for diagnostic logs/traces and 24 hours for connection details. Export failures must be bounded and must not impact proxy or billing; "completely zero overhead" cannot be promised.

## 8. Task Breakdown and Dependencies

Owners below are responsible components, not assigned individuals; exact repository paths must be verified before implementation. No remote tasks have been created and Project statuses have not been updated.

| ID | Task / Owning Component | Deliverable | Dependency | Current Progress | Pass Criteria |
| --- | --- | --- | --- | --- | --- |
| PLAN-00 | Knowledge / Requirement Baseline | Dual-link baseline, scope, fields, PR map, task specs | User confirms baseline | Written locally in this document | Link/format checks pass; follow-up traceable Issues created |
| NET-01 | Client/core capability inventory | Hook matrix for macOS/iOS/Android/other platforms, separating native vs userspace TCP | PLAN-00 | PLANNED | Actual code location, available fields, and `NOT_SUPPORTED` items listed per stage |
| NET-02 | Client stage events | session/coverage, DNS/dial/TLS/first-response/cancel/reuse events | NET-01 | PLANNED | ≥20 runs per failure fixture classified correctly; no missing-as-zero |
| NET-03 | TUN/core real outbound mapping | local accept → outbound → node mapping and stage durations | NET-01 | PLANNED | Local proxy ACK never counted as remote RTT; reproducible direct vs TUN comparison |
| NET-04 | Linux node L4 summary | ss/TCP_INFO prototype, bidirectional counters, reset handling | PLAN-00 | PLANNED | Controlled loss fixture matched against kernel/capture semantics; host totals never masquerade as connection totals |
| NET-05 | Caddy/Xray inbound and egress | Sanitized events, upstream/session/egress mapping | NET-03/04 | PLANNED | Separate latency injections at TLS/auth/proxy/egress localized correctly, excluding DB |
| NET-06 | Throughput/dual-end diagnostic tooling | Time/rate-limited scripts, Goodput, tcpdump/Wireshark runbook | NET-03/04 | Manual method recorded, script NOT_RUN | Reproducible upload/download single-stream; capture drop and offload boundaries explicit |
| NET-07 | eBPF/DeepFlow adaptation PoC | Support matrix, kernel privileges, Go TLS/h2/UDS, resource/output comparison | NET-04/05 | PLANNED, non-blocking | Proves incremental value and existing-backend compatibility; otherwise do not adopt |
| OBS-01 | Playbooks/observability backend | Pinned pipeline, data contracts, network dashboard extensions | NET-02/04/05 | #722 MERGED; new extensions unimplemented | Data evidence independently verified for ingest → store → query → dashboard |
| FLOW-01 | Exporter | #21 upload probe/envelope | Existing contract | CODE_REVIEW, kept unmerged | Audit unstable reason; retry/restart verified with real pinned Vector |
| FLOW-02 | Billing | #54 observability-only | FLOW-01/OBS-01 | CODE_REVIEW, kept unmerged | W3C/Links, sanitization, bounded queue; accounting results unchanged |
| FLOW-03 | Accounts/Portal | #264/#462 query/four states | FLOW-02 | CODE_REVIEW, kept unmerged | Same-window API/UI parity plus error/stale states |
| FLOW-04 | Billing independent accounting | #55 transactions and idempotency | Independent accounting review | CODE_REVIEW, kept unmerged | Disposable PG crash/concurrency/replay; does not block network PoC |
| FLOW-05 | SG historical broken-link recheck | Localize ingest → delivery → bucket/freshness break | Target/access verification | 10-21 historical BLOCKED, not yet rechecked | Locate break first, do not mask with restarts; never report full-node PASS while unfixed |
| QA-01 | Isolated acceptance and overhead | Fault harness, retest report, diagnostic-toggle rollback | Corresponding NET/FLOW | PLANNED | Matrix below passes; unrun/skipped explicitly stated |
| REL-01 | Release delivery record | PR → artifact → GitOps pin → UAT → runtime evidence | Separate future authorization | NOT_RUN | Immutable ref/digest, explicit rollback; no merge/deploy in this round |

Recommended order: PLAN-00 → NET-01 → NET-02/03 and NET-04 in parallel → NET-05/06 → OBS-01 extensions → QA-01; NET-07 is optional enhancement. Traffic PRs remain independently under review—do not wait for them all to merge before starting network capability inventory, and do not treat #55 as a network measurement capability.

## 9. Unified Acceptance Matrix

Fault injection is restricted to isolated fixtures/UAT; production allows only authorized limited probing. Never modify production networking or certificates to induce failures.

| Scenario | Evidence to Distinguish | Success Criteria |
| --- | --- | --- |
| DNS failure/slowness | resolve vs subsequent unreached stages | Fixed-IP control comparison; failures never become zero latency |
| Fast TUN accept, slow real dial | `local_accept` vs `outbound_connect` | Injected delay lands only in real outbound; local mtr reply marked as blind spot |
| TCP loss/reordering/ACK delay | Dual-end retransmits, RTT/RTO, capture drops | Identifies observation direction and uncertainty; never fabricates loss hops |
| Slow/untrusted TLS | Healthy TCP, TLS wait or cert error | Controlled local TLS comparison; never misattributed to XHTTP auth |
| Reuse / HTTP/2 / split uplink-downlink | connection/stream/session mapping | No double-counted DNS/TLS; no mixing per-request latency by connection |
| Node queuing / slow egress | Explicit queue events, egress dial/RTT/window | Never subtract total latency to guess queue time; no DB attribution |
| Throughput bottleneck | Goodput / line rate / window / retransmits / CPU | Report single/multi-stream and up/down separately; distinct from billing rate |
| Sleep / cancel / network switch / reconnect | session lifecycle / coverage | No negative durations or eternally hanging spans |
| Disabled push / empty / zero / stale stats | `push_enabled`, sample/time/link errors | All four verified separately; empty samples never count as true zero |
| Vector retry / disconnect restart | ref/Links, queue/delivery/age | Without measured dequeue, pure queue time is `unknown`; billing keys unchanged |
| DB/API/UI display | Same account and UTC window | Applies only to accounting link; failures never render `0 B` |
| Backend unreachable / collector overload | SDK/Agent queue, drops, business control | Bounded and non-disruptive to proxy/billing; collection gaps visible |

Recommended minimum is 20 runs per scenario for stage-classification fixtures, all classified accurately; this is a classification gate, not a tail-latency statistical sample size. Proposed initial overhead budgets (unmeasured): ≤5% extra p95 latency at equal load, ≤5 percentage points extra CPU, ≤32 MiB app SDK RSS delta; node agents get a separate resource budget and do not inherit SDK limits. Recommended clock skew ≤100 ms; beyond that, do not compute cross-host one-way differences. Sub-millisecond breakdowns require tighter sync or same-host measurement.

Declaring `PASS` requires binding code SHA, artifact digest, config version, node/window, command/query, exit code, skip count, and actual data. The historical 350-round totals (`disabled=9.20 ms`, `enabled=25.87 ms`) support correctness and bounded-queue behavior for that fixture only—they do not prove p95 overhead ≤5% or a sustained 10-minute outage test.

## 10. Current Conclusions, Corrections, and Prerequisites

Existing foundation: dual-link plan / historical receipts, five pending application PRs, merged central config and doc PRs, and the Mac dual-node diagnostic case. Still missing: real outbound mapping, per-connection dual-end L4, Caddy/Xray/egress events, unified automated diagnostics, and current deployment/overhead evidence.

The following statements from the historical handbook must not be used as execution instructions:

- "Keep all PRs open" should be corrected to: keep the five OPEN application PRs unmerged; #722/#183 are already merged.
- SG's 404 root cause, hardcoded SSH user, role of port 8686, and health URL were not verified in this round. Port 8686 cannot automatically be assumed to be a snapshot HTTP source; inspect actual bindings and config first, and never print config bodies containing tokens.
- Whether `127.0.0.1:4318` is valid inside a container depends on network mode and the Collector's namespace; do not copy-paste blindly.
- Do not restart Caddy by default; let the Playbook confirm validate/reload/necessary-restart strategy. Noop behavior when clearing OTLP endpoints must be verified per service implementation and cannot promise complete elimination of overhead.
- "Historical accounting PASS" does not prove healthy current user networking; "slow TLS" does not prove usage stopped reporting. Correlate the two links only under the same node/transport/version/window; neither substitutes for the other's acceptance.

Follow-up implementation begins by creating traceable Issues with acceptance criteria linked to Project #4, then entering isolated implementation/PR workflows. This round delivers planning docs only, with no remote tasks or production changes.

## 11. Tool References

Official documentation checked on 2026-10-23; concrete implementation must pin actual versions rather than treating latest docs as live capabilities:

- [OTel Collector Receivers](https://opentelemetry.io/docs/collector/components/receiver/) and [Agent Mode](https://opentelemetry.io/docs/collector/deploy/agent/): used to verify receiver/exporter contracts against the existing aggregation pipeline.
- [DeepFlow Product and Platform Scope](https://deepflow.io/docs/about/editions/) and [Agent Config Source](https://github.com/deepflowio/deepflow/blob/main/server/agent_config/example.yaml): Linux collection scope and standalone platform boundaries; does not imply macOS/iOS support or verified direct integration with the existing backend.
- [iperf3 Invoking Manual](https://software.es.net/iperf/invoking.html): forward/reverse, parallel, JSON, and rate flags; actual load tests require separate targets/limits.
- [Linux TCP / TCP_INFO](https://man7.org/linux/man-pages/man7/tcp.7.html): foundation for kernel observability fields.

## Related Documents

- [Implementation and Delivery Handoff Handbook](dual-link-observability-handoff-handbook-20261023.md): delivery sequence, current progress, and corrections to historical notes.
- [Full-Path Performance Analysis Whitepaper](network-full-path-performance-whitepaper.zh.md): layered methodology, TCP retransmits, RTT, windows, throughput, and L4/L7 analysis.
- [Dual-Entry Empirical Measurement Record](network-performance-jp-comparison-20261023.zh.md): actual data, ranked root causes, and missing evidence.
