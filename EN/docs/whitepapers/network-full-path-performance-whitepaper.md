---
title: 'Full-Path Network Performance Analysis Reference Whitepaper: DNS, TCP, TLS, L4/L7 & XHTTP'
description: From client routing to server and tunnel egress, defining evidence standards for dual-ended retransmissions, throughput, protocol latency, and DeepFlow-class observability.
entity: open-platform
doc_type: whitepaper
lang: en
slug: network-full-path-performance-whitepaper
status: diagnostic-reference-partial-evidence
date: 2026-10-23
category: reference
tags:
- performance
- tcp
- observability
- xhttp
- deepflow
version: '1.1'
---

# Full-Path Network Performance Analysis Reference Whitepaper

## Scope Addendum & Implementation Entry Points (2026-10-23)

The primary network path is fixed as **Client → Local TUN/Real Egress → Public Path → Proxy Node Ingress & Egress**. Databases are excluded from network latency attribution. Database and application tracing entries in the generic tool table below apply solely to the separate traffic-accounting pipeline.

The traffic-accounting pipeline is fixed as **Vault → Config Validation → 0600 Credential File → Exporter → Snapshot Probe → Vector → Billing → PostgreSQL → Accounts → Portal**. Both chains are measured independently and correlated by node, transport, version, and time window.

Tool selection, client/core and proxy-node collection contracts, PR progress, task breakdown, and acceptance criteria live in the [Dual-Link Implementation Plan](../../../internal/ops/plans/dual-link-client-edge-observability-implementation-plan.zh.md). Existing Exporter httptrace covers only snapshot-upload HTTP requests, not the user proxy path.

[Performance Optimization Technical Whitepaper](performance-optimization-whitepaper.md) · [2026-10-23 Dual-Ingress Measurement Record](../../../internal/ops/plans/network-performance-jp-comparison-20261023.zh.md)

This document defines an analysis methodology spanning client, node, reverse proxy, protocol tunnel, and business egress. Commands are operational references, not claims of execution; deploying capture agents, sniffing production packets, or running load tests requires separately specifying targets, capture windows, permissions, and data retention. In this cycle, an XHTTP Edge was deployed on the Shanghai node via an isolated Caddy `conf.d` site with low-frequency read-only observations; neither JP node was modified. Topology, UX feedback, sampling limits, and release gates appear below.

## Shanghai VLESS Edge Relay: Latency, Reliability & PRO Acceleration Boundaries (2026-10-23)

### Current Chain & Observation Conclusions

The Shanghai Edge uses Caddy as the public HTTPS/TLS ingress and reverse proxy, forwarding XHTTP requests to the existing Japan Caddy, which hands off to Xray over a local Unix socket/h2c:

```text
Client / TUN
  ── HTTPS/TLS ──→ Shanghai Caddy (TLS termination)
  ── HTTPS/TLS ──→ JP Caddy (TLS termination)
  ── Local Unix socket / h2c ──→ Xray VLESS / XHTTP
  ── freedom egress ──→ Target service
```

This path therefore genuinely adds one public transport segment, one proxy hop, and one Client–Edge TCP/TLS termination point compared to connecting directly to JP. Cross-border routing does not vanish — it splits into "Client to Shanghai" and "Shanghai to Japan." Any "latency" displayed in a UI from an HTTP probe may also include target response time, probe scheduling, and TUN proxy handling, and must not be read as a single-hop TCP RTT.

After importing and connecting `Edge-SH-to-JP`, the user reported smoother GPT interactions; a client screenshot simultaneously showed connection latency 366 ms, download 132 KB/s, and upload 62.0 KB/s. That 366 ms is a client UI readout likely derived from an HTTP request duration, not the RTT of any TCP socket on Edge. Subjective UX feedback is a valid observation, yet no same-time, same-target, same-device, same-network A/B dataset currently proves the cause.

Low-frequency sampling observed RTT around 64–74 ms on one Edge→JP socket, with zero added send retransmissions during a 20-second window. Other connections also showed zero delta in sample windows, but those sockets carry shared-node concurrent sessions and cannot be reliably attributed to a single user or GPT request. Cumulative historical retransmission counters cannot substitute for current-window loss rates. The accurate conclusion is: **a user reported smoother interaction; certain sampled sockets showed no new retransmissions during the observation window; improvement in end-to-end packet loss or TCP retransmission rate has not yet been validated under matched conditions.**

Shanghai Caddy to JP Caddy uses verified upstream TLS/SNI; both public segments are encrypted. JP Caddy to Xray over Unix socket/h2c stays local to the host. TLS encrypts transport without shrinking RTT, and does not blind Edge to XHTTP/VLESS payloads processed after TLS termination. Under VLESS `encryption: none`, treat Edge as a trusted data plane.

### Why Adding a Hop Can Still Feel Smoother

| Mechanism | Possible UX Effect | Current Evidence Required |
| --- | --- | --- |
| Extra public segment & proxy hop | Cold connections add Shanghai→JP setup/handshake and forwarding latency; path RTT sums propagation, queueing, and processing per segment | Record TCP/TLS, TTFB, and reuse state separately for Client→Edge and Edge→JP |
| TCP split termination | Each TCP leg maintains independent cwnd, ACK, RTO, and retransmissions; recovering loss on one leg no longer forces end-to-end retransmission of the same segment across the other | Correlate both legs per proxied session; compute Δretrans/Δsent, RTT, RTO, queues, and drops over identical windows |
| Improved ingress routing stability | A steadier Client→Shanghai leg can trim tail waits on interactive calls; Edge→JP still carries its own path quality | Compare against direct JP on same device, ISP, target, and protocol, segmented by cold/warm connections (P50/P95/P99 + failure rate) |
| HTTP/2 upstream connection reuse | Warm pooled connections amortize repeated TCP/TLS setup; cold connections still pay setup cost, and congestion or slow upstreams still hurt streams | Track Caddy upstream reuse, connect counts, handshake duration, and per-request TTFB |
| Queueing, buffering & flow control | Backpressure or queueing on either leg amplifies latency; multiplexing can cause cross-stream interference | Inspect Send-Q/Recv-Q, HTTP/2 streams, Caddy/Xray processing time, throughput, and app timeouts |

TCP splitting isolates congestion control and retransmission recovery per leg, but cannot eliminate physical packet loss. Loss on Edge→JP still retransmits on Edge→JP; loss on Client→Edge still retransmits on Client→Edge. A stalling backend leg can also pause reads on the front leg and induce backpressure. Always distinguish "each leg recovers independently" from "packet loss decreased."

An extra hop feeling smoother is therefore not contradictory: interactive UX reacts to tail latency, timeouts, jitter, connection reuse, and retries, not average RTT alone. Current evidence supports treating the relay as an optional path for controlled comparison — not promising lower latency or lower TCP retransmissions unconditionally.

### Acceptance Design for Proving "Smoother" & Reliability Gains

Alternate between Direct-to-JP and Client→Edge→JP using the same client, target, and time window, stratified at minimum by new vs. reused connections, request type, direction, and success vs. timeout. Keep failed samples and randomize/alternate run order to avoid time-of-day bias. Start with low-frequency interactive calls; do not run unauthorized throughput load tests against production nodes.

Tag each sample with an anonymous test ID, route, timestamp, client/core version, target, actual egress, connection ID mapping, and outcome. For both TCP legs capture: connect success rate, TCP RTT/rttvar/RTO, TX/RX byte deltas, sent-segment deltas, retransmit segment/byte deltas, cwnd, unacked, Send-Q/Recv-Q, RST/timeout, TLS handshake time, HTTP TTFB, and total duration. Compute deltas independently per leg; mark window restarts or counter resets as `reset`, and missing fields as `unknown`/`not_observed` — never `0`.

Track UX via success rate, timeout rate, inter-request interval, TTFT/TTFB (where observable in-app), P50/P95/P99, and subjective user ratings. Only after sufficient samples across multiple time windows can stable gains be claimed. Report RTT deltas, tail latency deltas, timeout deltas, per-leg retransmission deltas, and UX scores separately — never collapse them into a single "speedup percentage."

### Current Shanghai Edge Scope & Rollback

The live deployment is static transparent forwarding: clients select the Edge ingress, and Shanghai Caddy forwards only the `/split` XHTTP path to the configured JP upstream. Edge runs no new Xray/VLESS user database, no automated speed-based selection, no smart routing, and no account subscription checks. Both existing JP ingress nodes and Exit remain untouched. Edge ingress selection is distinct from its fixed upstream exit; this deployment pins upstream to `jp-xconnect.svc.plus` so one XHTTP session stays on a single Exit without splitting uplink/downlink sessions.

A repeatable `roles/vhosts/xray-edge` role was submitted in [playbooks PR #737](https://github.com/ai-workspace-infra/playbooks/pull/737). Unit tests and Ansible syntax checks pass; the live Edge still runs the earlier standalone config and has not yet been re-applied through the role. Track PR merge, host deployment, and live acceptance separately.

Minimal rollback removes or restores Edge's dedicated Caddy `conf.d` site and validates/reloads Caddy; clients switch back to original JP ingress entries. Never modify JP configs or the shared Caddy main config to roll back Edge. Verify existing sites and PID/service health before and after rollback.

### PRO Advanced Acceleration: Product Constraints & Release Gates

The product may position this as a **PRO-only advanced relay / smart acceleration capability**. However, "displaying Edge nodes only to PRO users" is not authorization: a copied VLESS URI still works for any client holding valid Exit VLESS credentials. Server-side authorization must check authoritative subscription entitlements via a capability key such as `xconnect.smart_edge_relay`, granted strictly by real PRO entitlement — never by node name, client label, or user-submitted `PRO` strings. Free, Plus, and Team eligibility must be set explicitly by product policy; this requirement is PRO-only and must not auto-inherit to other tiers.

A transparent TLS reverse proxy (Caddy) cannot securely prove from outer XHTTP HTTP requests which Accounts subscription owns an inner VLESS UUID. If short-lived Edge admission credentials are introduced later, an authoritative auth service must issue them, Edge must validate them before opening new sessions and strip them before forwarding to JP, credentials must stay out of logs/URLs/metrics, and TTL, revocation, expiry, and fail-closed behavior on auth outages must be defined. Binding those credentials to VLESS identity requires a concrete protocol design or trusted issuance chain — never claim a plain Bearer header binds accounts. Immediate revocation of long-lived connections also remains unsolved and requires lease re-checks / session termination with a bounded maximum revocation delay.

Minimum PRO launch gates: authoritative server-side entitlement check, non-PRO denial, PRO success, expiry/revocation denial, fail-closed on auth outage (no anonymous fallback), zero credentials in logs, bounded session revocation delay, fallback to direct legacy path, and per-account concurrency/traffic/audit limits. **The currently deployed Edge is a diagnostic/trial relay; PRO server-side gating and auto-selection are unimplemented. Do not announce PRO-exclusive acceleration as GA until all gates pass.**

[Historical Full-Path Measurements & Status](../../../internal/ops/plans/network-performance-jp-comparison-20261023.zh.md) · [Dual-Link Observability Implementation Plan](../../../internal/ops/plans/dual-link-client-edge-observability-implementation-plan.zh.md)

## 1. Path & Collection Points

```text
Business App → Client TCP/TUN → Proxy Real Outbound Connection → Upstream / Public Internet
 → Node TCP:443 → Caddy TLS/HTTP → Xray XHTTP/VLESS
 → Node Outbound TCP → Business Target
```

Every proxy terminating TCP creates an independent connection. Sequence numbers, RTT, windows, and retransmit counts from different connections cannot be stitched into one end-to-end TCP stream; NAT, pooling, and HTTP/2 multiplexing further alter correlations.

Distinguish at least four observation points: client app side, client real egress side, node ingress side, and node business egress side. TCP connect success inside TUN may reflect only the local proxy accepting the socket; always inspect the proxy's real egress, chosen node, and routing rule. Never mistake sub-millisecond local responses for cross-border RTT.

Tag every record with test ID, timestamp/timezone, network & TUN state, target hostname/SNI, resolved IP, interface, protocol, tool version, sample count, timeout cap, and direction. One-way latency requires bounded clock-sync error; without sync, prefer same-host time deltas and dual-ended sequence numbers.

## 2. Layered Tools, Operations & Metrics

| Layer | Tool / Operation | Observed Metrics | Interpretation Boundary |
| --- | --- | --- | --- |
| DNS | `dig A/AAAA`; `scutil --dns` | Resolved IP, latency, failure rate, cache delta | `dig` and the OS resolver may take different paths; record missing AAAA separately from unreachable IPv6 |
| Routing | `route -n get IP`; `scutil --nwi` | Egress interface, IPv6 status, TUN/proxy path | `--noproxy` does not bypass system TUN |
| TCP Connect | `nc`; `curl`; dual-ended pcap | SYN/SYN-ACK/ACK, handshake success, retransmits & latency | Local TUN TCP completion ≠ remote connect completion |
| Path Quality | `ping`, `mtr`, `traceroute` | Endpoint loss, RTT, jitter, route shifts | Rate-limiting / silent intermediate hops ≠ forwarding loss |
| TLS | `curl`, handshake pcap, node-local control | Handshake success, ClientHello/ServerHello gap, cert errors | TLS wait may hide real proxy outbound connect; ≠ pure crypto CPU |
| HTTP | `curl`, Caddy access log, OTel | Status code, TTFB, duration, TX/RX bytes | TTFB blends network, transport, and server work; access logs usually exclude full TLS handshake |
| Host | `ss`, `nstat`, `ip -s link`, host/process metrics | Socket RTT/retrans/queues, NIC drops, CPU/RAM/restarts | Host totals cannot be attributed directly to one domain or user |
| XHTTP/VLESS | Real client, Xray/Caddy events | Auth, uplink/downlink setup, first valid response, drops/reconnects | `GET /split/` or HTTP 400 cannot prove authenticated tunnel health |
| Egress Business | Controlled target via tunnel | Business success rate, first byte, goodput | Measure node→target separately from client→node |

## 3. Minimal Client Measurements

macOS example; substitute authorized targets. Record cold and repeat DNS lookups separately so cache hits are not mistaken for authoritative DNS latency.

```bash
h=target.example.com
ip=203.0.113.10

dig +time=3 +tries=1 "$h" A
dig +time=3 +tries=1 "$h" AAAA
scutil --dns
scutil --nwi
route -n get "$ip"
nc -vz -G 5 "$ip" 443
ping -c 10 "$ip"
sudo /opt/homebrew/sbin/mtr -n -r -c 20 -T -P 443 "$ip"
traceroute -n -m 16 -q 1 -w 1 "$ip"

# Repeat after removing --resolve to compare normal resolution against pinned IP.
curl --noproxy '*' --resolve "$h:443:$ip" \
  --connect-timeout 8 --max-time 15 -sS -o /dev/null \
  -w 'ip=%{remote_ip} code=%{http_code} http=%{http_version} dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} first=%{time_starttransfer} total=%{time_total}\n' \
  "https://$h/"
```

`curl` timestamps are in seconds accumulated from request start: DNS = `namelookup`; TCP = `connect − namelookup`; TLS = `appconnect − connect`; post-TLS to TTFB = `starttransfer − appconnect`; body download = `total − starttransfer`. Zeros on incomplete stages are not zero latency; apply this breakdown only when each stage completed without redirects or confounders.

Test TUN on, target bypassed from TUN, and alternate networks separately while pinning IP/SNI, path, protocol, timeouts, and sample counts. Verify true bypass via both route tables and proxy outbound logs. Stratify cold vs. warm connections and HTTP/1.1 vs. HTTP/2. IPv6 comparisons are valid only when a valid AAAA exists and the client has IPv6 reachability.

## 4. TCP Internals: Dual-Ended Retransmissions, Windows & Congestion

### 4.1 Linux Node Sampling

Read-only examples below. Confirm service names and connection direction; capture multiple timestamps rather than inferring trends from one snapshot.

```bash
date -u
uptime
free -m
sudo ss -lntp
sudo ss -lxnp
sudo ss -tinmp '( sport = :443 or dport = :443 )'
nstat -az
ip -s link
systemctl show caddy xray -p ActiveState -p SubState -p NRestarts -p MemoryCurrent
sudo journalctl -u caddy -u xray --since '15 minutes ago' --no-pager -n 150
```

`ss -i` fields vary by kernel/iproute2 version and socket state; mark missing fields unobserved. On macOS, `netstat -s -p tcp` gives cumulative host stats but cannot replace Linux `ss` or per-socket metrics; supplement macOS clients with controlled pcaps and app/proxy telemetry.

| Metric | Observation / Formula | Diagnostic Meaning & Limits |
| --- | --- | --- |
| RTT/rttvar, RTO | Sender socket `TCP_INFO`/`ss` | Distinguishes steady high RTT, jitter, and timeout backoff; ≠ pure server processing time |
| Retransmit segs/bytes | Window delta on sender socket counters on both ends | Client retransmits = data client resent; same on server — cannot pinpoint loss location alone |
| Retransmit rate | Δretrans segs / Δsent segs, or bytes equivalent | Specify whether denominator includes retransmits, data/control scope, and observation point; undefined if 0; never mix definitions |
| cwnd, ssthresh, MSS | `ss`/`TCP_INFO` (verify units per impl) | Congestion + receive windows bound in-flight bytes; `cwnd` is usually in segments, not bytes |
| Receive window / Zero Window | Packet headers & socket fields | Receiver read/buffer pressure clue; separate TCP window from HTTP/2 flow control |
| Send-Q/Recv-Q, unacked | Consecutive samples | Combine with app reads, ACKs, and windows; a single non-zero sample is not an anomaly |
| out-of-order, Dup ACK, SACK | Pcap / protocol analysis | May indicate loss, reordering, ACK-path issues, or capture drops; dissector flags ≠ root cause |
| TCP timeout/reset/handshake fail | Sockets, kernel counters, dual pcaps | Separate connect, transfer, and close stages; corroborate RST origin via capture point |
| NIC drop/error, softnet, CPU | Node/interface counter deltas | Separate host RX pressure from public loss; verify whether the capture itself dropped packets |

### 4.2 Pinpointing Retransmission Direction

Client retransmissions mean sent data went unacknowledged in time — forward data loss, reverse ACK loss, reordering, severe delay, or local queueing. Server retransmissions follow the same logic. Match dual-ended pcaps by TCP sequence number/length and ACK/SACK: a segment seen at sender but absent at receiver hints at loss between those two capture points, after ruling out capture drops and offload differences. Across TUN/proxy TCP termination, correlate each leg independently — never match sequence numbers across a proxy.

### 4.3 Controlled Packet Capture & Wireshark/tshark

Confirm the real egress interface first. Template only (does not auto-start capture):

```bash
# Replace interface/IP on each end; agree on 120s window and stop manually; ring files cap disk.
# snaplen=128 trims payload yet may retain app metadata; keep pcaps in a controlled directory.
sudo tcpdump -i INTERFACE -nn -s 128 -U -C 10 -W 3 \
  -w tcp-diagnostic.pcap 'host 203.0.113.10 and tcp port 443'
# Ctrl-C at window end; record tcpdump captured / dropped stats.
```

Wireshark display filters: `tcp.analysis.retransmission`, `tcp.analysis.fast_retransmission`, `tcp.analysis.spurious_retransmission`, `tcp.analysis.out_of_order`, `tcp.analysis.duplicate_ack`, `tcp.analysis.zero_window`, `tcp.flags.reset == 1`. Split flows with `tcp.stream` and inspect sequence graphs, ACK RTT, and throughput charts; treat heuristic labels as clues, not exact kernel retransmit counters.

TSO/GSO/GRO/LRO and checksum offloading can produce oversized segments, apparent bad checksums, and differing segmentation. Do not diagnose live corruption from them or disable production offloads by default. Record capture point, snaplen, and drops. Header-only captures cannot decode full L7; define data boundaries before expanding capture depth.

## 5. Throughput, Goodput & Capacity

| Measurement | Definition | Variables to Control |
| --- | --- | --- |
| Wire/interface rate | Interface byte delta × 8 / window seconds | Includes retransmits, overhead, and other tenants; ≠ goodput |
| TCP transfer throughput | TCP rate at a stated observation point | Retransmit accounting, direction, concurrency, window, duration |
| Business Goodput | Successfully delivered payload bytes / duration | Whether TLS/tunnel overhead, compression, cache, and retries are included |
| Request capacity | RPS, concurrency, success rate, P50/P95/P99 | Request/response sizes, connection reuse, request mix, timeouts & failures |

Rough window bound: throughput ≤ `min(cwnd_bytes, rwnd_bytes) / RTT`; an approximation also constrained by bandwidth, pacing, CPU, app supply, and protocol flow control. Estimate target in-flight bytes via `BDP = bandwidth(bit/s) × RTT(s) / 8`, without blindly tuning production buffers from it.

Run `iperf3` only against authorized, dedicated test endpoints — never against Caddy port 443 or newly opened production ports:

```bash
# Assumes test server already exists and is authorized; 20s per direction, agreed max rate/window.
iperf3 -c TEST_ENDPOINT -p TEST_PORT -t 20 -P 1 -J
iperf3 -c TEST_ENDPOINT -p TEST_PORT -t 20 -P 1 -R -J
# Multi-stream tests inform capacity only; never substitute for single-stream UX.
```

The commands above omit a generic safe bandwidth cap; configure your agreed rate limit per `iperf3` version before running and never run directly on busy production links. Compare direct vs. tunnel, upload vs. download, and single vs. multi-stream; retain both sender and receiver JSON reports, CPU, TCP retransmits, and rate curves. Slow TTFB with normal long-flow throughput points to setup/handshake; slow single-stream with fast multi-stream suggests window/loss/per-socket bounds pending metric confirmation. Fixed-file checks must use authorized assets with recorded size, checksum, and cache state.

## 6. Isolating TLS, Caddy, and Xray

Caddy TLS termination is only one candidate cause. Verify in order: client pinned IP/SNI → bypass TUN control → node-local same-SNI TLS → dual-ended handshake timing → Caddy CPU/errors/lifecycle → Xray upstream/auth/business egress.

Node-local example (confirm listen address first; substitute if Caddy binds a specific IP):

```bash
h=target.example.com
curl --noproxy '*' --resolve "$h:443:127.0.0.1" \
  --connect-timeout 5 --max-time 10 -sS -o /dev/null \
  -w 'tcp=%{time_connect} tls=%{time_appconnect} first=%{time_starttransfer}\n' \
  "https://$h/"
```

Fast locally / slow remotely points toward the path or client, though external listeners, firewalls, certs, or routing must still be checked. Slow locally warrants examining CPU, memory, and handshake events — never tune cipher suites or restart blindly. Slow SSH confirms the issue extends beyond HTTPS, yet cannot rule out independent SSH config quirks or exonerate Caddy entirely.

TLS 1.3 encrypts later handshake messages and application data, so passive packet capture cannot always observe full handshake completion; never treat a single `ServerHello` as completion. XHTTP HTTP/2 multiplexing, uplink/downlink sessions, and VLESS authentication require correlating real client and server logs — healthy TLS alone does not prove tunnel health.

## 7. DeepFlow-Class L4/L7 Observability Design

This section defines target capabilities; it does not imply DeepFlow Agent is currently installed, enabled, or reporting. Before deploying, verify Agent/Server versions, kernel/eBPF support, runtime languages/TLS libraries, protocol coverage, overhead, and permissions.

| Layer | Target Data | Key Correlation Fields | Acceptance Criteria |
| --- | --- | --- | --- |
| L4 Flow | TCP open/close, directional bytes, RTT, retransmits, errors | Observation point, window, conn lifecycle, 5-tuple, process/container/node | Matches same-host `ss`/controlled pcap over identical windows |
| L7 Request | Protocol, req/resp pairing, status, latency, bytes | Protocol req ID, conn/stream ID, service & process identity | Controlled requests correlate cleanly; failures/timeouts broken out; sampling ratio stated |
| App Tracing | Caddy upstream, Xray session, business deps | Trace/span or test ID, timestamp, conn mapping | Explains where a single user request waited, not just aggregate host traffic |
| Collector Health | Agent CPU/RAM, drops, queues, decode errors, lag | Agent version, point, last sample timestamp | Clearly separates no-data from zero errors; exposes overload & blind spots |

Encrypted TLS headers support L4 analysis, not HTTP URLs, status codes, or full request latency by default. L7 requires a plaintext boundary, supported process/eBPF hooks, app logs, or OTel. Confirm actual Caddy/Go TLS support for the target version — do not assume OpenSSL hooks apply. Likewise, Unix socket/h2c links are not automatically visible to NIC captures or every agent.

HTTP/2 multiplexing must correlate requests per stream; connection-level aggregates mask outliers. When custom XHTTP/VLESS frames are unparsed, report only observable L4/TLS/HTTP and app events rather than claiming full VLESS dissection.

Recommended Grafana/VictoriaMetrics views: DNS/handshake success & latency, per-point L4 RTT/retrans/traffic, L7 status & percentile latency, node resources, collector health, and deploy/restart markers. Confirm real metric names and labels before authoring queries; treat the guidelines below as design rules rather than live metrics:

- Apply `rate`/`increase` to counters per node/direction handling resets; use gauges for point-in-time values.
- Compute retransmission rate as the ratio of same-host, same-window counter deltas; sum numerators and denominators across nodes rather than averaging percentages.
- Compute P95/P99 from mergeable histograms or raw distributions; never average percentiles. Avoid tail-latency claims on low-sample windows.
- Retain requests, failures, and timeouts together — never filter to successes only and hide failure latency.
- Store high-cardinality 5-tuple/user/URL records in controlled flow logs; restrict long-term metrics to bounded node, service, direction, and error-type labels.

## 8. Root-Cause Triage & Minimal Fix Order

| Evidence Combination | Verify First | Minimal Action |
| --- | --- | --- |
| Slow DNS, fast pinned IP | DNS / TUN resolver | Compare resolver paths before touching servers |
| Sub-ms TCP inside TUN, stalled TLS | Real outbound connect, proxy rule/upstream | Bypass target from TUN and verify real egress |
| Synchronized RTT/retrans spikes on both ends | Data/ACK direction, path congestion | Dual-ended header diff & alternate-network test |
| Persistent Zero Window / Recv-Q backlog | Receiver reads & buffer pressure | Check receiver resources/logic before raising buffers |
| Slow TLS even locally with CPU/error spikes | Caddy / host | Inspect handshake CPU, events & config version; propose minimal change |
| Fast TLS, slow upstream / auth | Caddy→Xray / auth service | Align errors, sockets, and dependency metrics |
| Healthy ingress, slow node egress | Egress network / business target | Test node→target independently |

Deliverables must include: observed facts, ranked root causes with falsification criteria, unobserved fields, minimal fix proposal, and rollback plus retest steps. Checks, builds, or `active` processes never replace real user-path acceptance. Do not add new relays, upgrade hardware, or tune TCP sysctls without supporting evidence.

## 9. Official References & Verification Scope

Consulted on 2026-10-23 strictly for methodology and capability boundaries — not evidence of live deployment:

- [Linux TCP and `TCP_INFO`](https://man7.org/linux/man-pages/man7/tcp.7.html).
- [DeepFlow Agent Config Example](https://github.com/deepflowio/deepflow/blob/main/server/agent_config/example.yaml): options change across versions; pin a specific release/commit before deploying.
- [DeepFlow L7 Protocols & Call Logs Overview](https://web.deepflow.io/embedded-docs/features/l7-protocols/overview).

## Related Documents

- [Dual-Link Deep Implementation Plan](../../../internal/ops/plans/dual-link-client-edge-observability-implementation-plan.zh.md): tool selection, collection contracts, task breakdown, and acceptance gates.
- [Implementation & Delivery Handoff Handbook](../../../internal/ops/plans/dual-link-observability-handoff-handbook-20261023.md): delivery sequence, current progress, and historical corrections.
- [Dual-Ingress Measurement Record](../../../internal/ops/plans/network-performance-jp-comparison-20261023.zh.md): live data, ranked root causes, and missing evidence.
