---
title: 'FluxGate Extension Design Whitepaper: Port 443 SNI Splitting and REALITY Scheduling in Swarm Mode'
description: Design whitepaper targeting AI acceleration. Extending only FluxGate while keeping Xray-core and clients stock v26.11.9, lets primary VLESS + RAW + REALITY + Vision share port 443 with existing HTTPS/XHTTP fallback routes on every swarm node, scheduling REALITY connections under swarm principles (local-first, max 1-hop spillover). Includes 2026-12-12 follow-up progress.
entity: xconnect-zero
doc_type: whitepaper
lang: en
slug: fluxgate-443-sni-split-swarm-reality-design-whitepaper
status: proposed-design-draft
date: 2026-12-12
category: reference
tags:
- fluxgate
- xconnect
- reality
- xhttp
- sni-split
- swarm
- ai-acceleration
- whitepaper
- design
---

# FluxGate Extension Design: Port 443 SNI Splitting and REALITY Scheduling in Swarm Mode

> [!NOTE]
> **Archive note (Design Whitepaper, archived 2026-12-12)**: Archives the earlier FluxGate extension design plan as a **Design Whitepaper**. Original status is **Proposed**, retained verbatim below with the complete body. PDF edition: [12-fluxgate-443-sni-split-swarm-reality-design-whitepaper.zh.pdf](12-fluxgate-443-sni-split-swarm-reality-design-whitepaper.zh.pdf) (original 2026-12-11 draft, without this note or the follow-up section at the end).
>
> **Background summary**:
> - Prior rounds selected two Xray profiles for AI acceleration: **primary VLESS + RAW + REALITY + Vision** (direct, VLESS Encryption off, preserving Vision Splice) and **fallback VLESS Encryption + XHTTP + TLS + Vision** (via CDN).
> - Constraint: **Extend only FluxGate**; Xray servers and clients remain stock `v26.11.9` with config-only changes.
> - Goal: **Unify port 443** on every swarm node so existing HTTPS sites, XHTTP fallback, and primary REALITY share port 443, scheduling REALITY connections without modifying REALITY bytes (local-first, spilling over to peer nodes at most 1 hop on overload or failure).
> - Design baseline: FluxGate `origin/main` @ `d26765c` (0.2.1), Xray-core v26.11.9. Post-design implementation progress appears in "[Follow-Up Progress (2026-12-12)](#follow-up-progress-2026-12-12)" at the end.

> **Document Status**: Proposed design draft. All new FluxGate modules, config syntax, ports, and metrics herein are **proposals**—not yet implemented, compiled, or benchmarked as of writing.
> **FluxGate baseline**: `ai-workspace-xstream/fluxgate` `origin/main` @ `d26765c` (2026-12-06 22:38 UTC+8). `Cargo.toml` version `0.2.1`; Helm Chart `0.3.1`, `appVersion` `0.3.0`. Swarm grouping exists only as a roadmap plan in `docs/roadmap-v0.3.0.md`, not yet in `src/`.
> **Xray-core baseline**: Official upstream `v26.11.9` (`676eaf6`), **kept completely unmodified**.
> **Focus profiles**: Primary **VLESS + RAW + REALITY + Vision** (no VLESS Encryption); fallback **VLESS Encryption + XHTTP + TLS + Vision** (via CDN).
> **Primary workload**: AI acceleration.
> **Constraint**: Extend only FluxGate; keep Xray server and client stock `v26.11.9` (config edits only).

---

## Table of Contents

1. [Background, Goals, and Scope](#1-background-goals-and-scope)
2. [Cluster Topology](#2-cluster-topology)
3. [Port 443 SNI Splitting Design](#3-port-443-sni-splitting-design)
4. [REALITY Scheduling in Swarm Mode](#4-reality-scheduling-in-swarm-mode)
5. [Handling the Fallback Profile](#5-handling-the-fallback-profile-vless-encryption--xhttp--tls--vision)
6. [Module Breakdown](#6-module-breakdown)
7. [Proposed Config Syntax](#7-proposed-config-syntax)
8. [Implementation Order](#8-implementation-order)
9. [Risks, Open Questions, and Unverified Items](#9-risks-open-questions-and-unverified-items)
10. [References](#10-references)

---

## 1. Background, Goals, and Scope

### 1.1 Background

- Prior evaluations selected two AI-acceleration combinations:
  - **Primary: VLESS + RAW + REALITY + Vision**. Direct connection; Vision uses zero-copy Splice. Enabling VLESS Encryption disables Splice when outer REALITY/TLS is present (`v26.11.9` `proxy/vless/inbound/inbound.go` around line 564), so primary keeps ENC off.
  - **Fallback: VLESS Encryption + XHTTP + TLS + Vision**. Author-recommended CDN path. Vision over XHTTP requires VLESS Encryption; otherwise clients fail with `XTLS only supports TLS and REALITY directly for now.`
- FluxGate is currently an HTTP/HTTPS reverse proxy built on Pingora 0.9.1. HTTPS terminates TLS locally and routes by Host; existing nodes proxy `/split` to Xray's local Unix socket (`examples/conf.d/jp-xconnect.conf`).
- For load balancing, FluxGate currently has only `hybrid_proxy` `weighted_failover` (sticky by `sticky_key`, single failover hop), with no active health checks or Layer-4 forwarding.
- Planned v0.3.0 **swarm grouping mode** removes any standalone front LB: every node is a public entrypoint, serves locally while healthy, spills new sessions at most 1 hop to a lower-load peer on overload/failure, and pairs with DNS GTM at the edge.

### 1.2 Goals

1. Share **port 443 on every swarm node** across existing HTTPS services (sites, XHTTP fallback) and primary REALITY.
2. Schedule REALITY connections under swarm principles without altering REALITY byte streams: **local-first, spilling over to peer nodes at most 1 hop on overload or failure**.
3. Co-host CDN + XHTTP fallback alongside primary on the same fleet, documenting how clients/DNS fail over.
4. Provide module breakdown, draft syntax, implementation phases, and acceptance criteria.

### 1.3 Non-Goals

- Zero modifications to Xray-core code.
- No decrypting or parsing of REALITY or VLESS payloads inside FluxGate.
- No protocol conversion between REALITY and XHTTP at Layer 4 (see Section 5).
- No standalone front L4 LB node (conflicts with swarm principles).
- Out of scope: Helm deployment behind Kubernetes `traefik-ingress`; targets edge nodes holding public 443 directly (Tokyo Plus pool on roadmap).

### 1.4 AI Acceleration Traffic Characteristics and Design Choices

| Traffic Trait | Design Impact |
| :--- | :--- |
| Long-lived chat / SSE streams with small frames | Established REALITY TCP sockets stay **pinned to one node**; scheduling applies only to **new connections**—never drop live streams to rebalance. |
| Time-to-first-token (TTFT) sensitivity | Route to **local** Xray by default with zero extra hop; spill cross-node only on overload or outage. |
| File/image uploads & batch bursts need throughput | Keep Vision Splice on primary; FluxGate forwards raw bytes bidirectionally with zero buffering or rewriting. |
| Dropped stream aborts active AI response | Dead nodes cannot migrate live sockets; clients reconnect fast, so FluxGate must detect failure and close dead sockets promptly. |

---

## 2. Cluster Topology

### 2.1 Overall Topology

```mermaid
flowchart TB
    subgraph SRC["Source Scheduling (DNS Plane)"]
        GTM["DNS GTM Unified Entry<br/>jp-xconnect-plus.svc.plus<br/>Multi-A DNS-only (no CDN proxy)"]
        CDN["CDN Fallback Entry<br/>CDN_DOMAIN<br/>VLESS Encryption + XHTTP + TLS + Vision"]
    end

    C1["Client A<br/>Stock Xray v26.11.9<br/>Primary outbound: REALITY, SNI=TARGET_DOMAIN"]
    C2["Client B<br/>Stock Xray v26.11.9<br/>Fallback outbound: XHTTP + TLS"]

    C1 -->|"Resolve unified entry"| GTM
    C2 -->|"Fallback route"| CDN

    subgraph SWARM["Swarm Group jp-plus (Every node is a public entry)"]
        direction LR
        subgraph N1["jp-xconnect-plus-01"]
            F1["FluxGate :443<br/>SNI Split (proposed)"]
            R1["Xray REALITY inbound<br/>127.0.0.1:8443 (proposed)"]
            X1["Xray XHTTP inbound<br/>/dev/shm/xray.sock"]
            P1["Internal REALITY port<br/>PEER_INTERNAL_IP:9443 (proposed)"]
            F1 -->|"SNI ∈ REALITY serverNames"| R1
            F1 -->|"Other SNI: terminate TLS"| X1
            P1 -->|"Local only"| R1
        end
        subgraph N2["jp-xconnect-plus-02"]
            F2["FluxGate :443<br/>SNI Split (proposed)"]
            R2["Xray REALITY inbound<br/>127.0.0.1:8443"]
            X2["Xray XHTTP inbound<br/>/dev/shm/xray.sock"]
            P2["Internal REALITY port<br/>PEER_INTERNAL_IP:9443"]
            F2 -->|"SNI ∈ REALITY serverNames"| R2
            F2 -->|"Other SNI: terminate TLS"| X2
            P2 -->|"Local only"| R2
        end
        subgraph N3["jp-xconnect-plus-03 ... N"]
            F3["FluxGate :443"]
            R3["Xray REALITY inbound"]
            F3 --> R3
        end
        F1 -.->|"Local overload/fault:<br/>spill new REALITY 1 hop"| P2
        F1 <-.->|"Gossip heartbeat<br/>/_fluxgate/swarm/heartbeat"| F2
        F2 <-.-> F3
    end

    GTM -->|"TCP 443"| F1
    GTM -->|"TCP 443"| F2
    GTM -->|"TCP 443"| F3
    CDN -->|"Origin HTTPS/HTTP<br/>Host = node site domain"| F2
```

Notes:
- **Primary path**: Client connects to an IP resolved from the unified domain; TLS ClientHello SNI is the REALITY `serverNames` (`TARGET_DOMAIN`), **not** the entry hostname itself.
- **Fallback path**: Client connects to `CDN_DOMAIN`; CDN terminates TLS and pulls origin via the node's site hostname, entering standard HTTPS termination and `/split` XHTTP routing.
- The unified entry domain must be **DNS-only** (e.g., Cloudflare DNS only). Proxying through a CDN terminates TLS and breaks REALITY handshakes.

### 2.2 Single-Node Internal Architecture

```mermaid
flowchart LR
    IN["Public TCP :443"] --> ACC["L4 Accept Loop<br/>Peek ClientHello (read-only)"]
    ACC -->|"SNI ∈ REALITY serverNames"| SCH["REALITY Scheduler<br/>Local-first / spillover"]
    ACC -->|"SNI matches HTTPS site"| TLS["HTTPS Termination<br/>Reuse DynamicTlsAccept"]
    ACC -->|"No SNI / unknown / non-TLS"| DEF["default policy"]
    DEF -.-> TLS
    DEF -.-> SCH

    SCH -->|"Local healthy & not overloaded"| LX["Local Xray REALITY<br/>127.0.0.1:8443"]
    SCH -->|"Overloaded or unhealthy"| PEER["Peer internal port<br/>PEER:9443"]

    PIN["Internal ingress port<br/>PEER_INTERNAL_IP:9443<br/>Source IP allowlist"] -->|"Force local, no re-forward"| LX

    TLS --> RT["Existing Site Router<br/>CompiledRouter"]
    RT -->|"/split, /split/*"| XU["Xray XHTTP<br/>unix:/dev/shm/xray.sock"]
    RT --> OTHER["Other site responses"]

    HC["Health Check<br/>TCP probe + stock xray probe"] -.-> SCH
    SW["Swarm score / PeerTable<br/>(roadmap)"] -.-> SCH
```

### 2.3 Normal Path (Local-First)

```mermaid
sequenceDiagram
    participant C as Client (stock Xray)
    participant D as DNS GTM
    participant F as Node 01 FluxGate :443
    participant X as Node 01 Xray REALITY 127.0.0.1:8443
    C->>D: Resolve jp-xconnect-plus.svc.plus
    D-->>C: Node 01 / 02 / ... IPs
    C->>F: TCP connect, ClientHello (SNI=TARGET_DOMAIN)
    F->>F: Peek SNI, classify as REALITY
    F->>F: Local score ≤ low_watermark & REALITY healthy
    F->>X: Open local socket, relay peeked + subsequent bytes verbatim
    X-->>C: REALITY handshake & VLESS data (passthrough via FluxGate)
```

### 2.4 Overload Spillover Path (1 Hop)

```mermaid
sequenceDiagram
    participant C as Client
    participant F1 as Node 01 FluxGate (overloaded)
    participant P2 as Node 02 Internal :9443
    participant X2 as Node 02 Xray REALITY
    C->>F1: New TCP conn, SNI=TARGET_DOMAIN
    F1->>F1: Score in yellow/red zone; pick lower-load Node 02
    F1->>P2: New TCP conn (private net / overlay)
    F1->>P2: Forward ClientHello + subsequent bytes verbatim
    P2->>P2: Check source IP, tag as from-swarm (no further spillover)
    P2->>X2: Hand off to local Xray REALITY
    X2-->>C: Reply flows 02 → 01 → Client transparently
```

### 2.5 Failure Path

```mermaid
sequenceDiagram
    participant C as Client
    participant F1 as Node 01 FluxGate
    participant X1 as Node 01 Xray (failed)
    participant P2 as Node 02 Internal port
    participant G as DNS GTM Coordinator
    Note over X1: Local Xray REALITY probe fails
    X1--xF1: Probe fails -> mark local REALITY unhealthy
    F1->>F1: Close active local REALITY sockets on X1
    C->>C: Socket closes, client reconnects
    C->>F1: Reconnect (while DNS still returns 01)
    F1->>P2: Forward new conn to healthy Node 02 (1 hop)
    G->>G: Remove 01 from GTM based on Gossip (TTL-bounded)
```

### 2.6 Fallback CDN Path

```mermaid
sequenceDiagram
    participant C as Client (fallback outbound)
    participant CDN as CDN
    participant F as Node FluxGate :443
    participant X as Node Xray XHTTP (/dev/shm/xray.sock)
    C->>CDN: TLS (SNI=CDN_DOMAIN), XHTTP /split/...
    CDN->>F: Origin HTTPS/HTTP, SNI/Host = node site domain
    F->>F: SNI not in REALITY serverNames -> HTTPS termination
    F->>X: Existing /split route over h2c
    X-->>C: Response flows FluxGate → CDN → Client
```

### 2.7 Proposed Ports and Listeners

| Listener | Location | Purpose | Current State |
| :--- | :--- | :--- | :--- |
| `0.0.0.0:443` / `[::]:443` | Every swarm node | Owned by FluxGate L4 accept loop for SNI split | Directly held by Pingora HTTPS service |
| `0.0.0.0:80` | Every node | HTTP (308 redirect to HTTPS when TLS enabled) | Existing |
| `127.0.0.1:8443` | Every node | Local Xray REALITY inbound (loopback only) | Requires Xray **config** change only |
| `/dev/shm/xray.sock` | Every node | Local Xray XHTTP inbound | Existing |
| `PEER_INTERNAL_IP:9443` | Every node | Internal peer REALITY spillover ingress (local-only) | Proposed |
| `127.0.0.1:10999` | Every node | Stock `xray` health-probe client SOCKS port | Proposed (optional) |

---

## 3. Port 443 SNI Splitting Design

### 3.1 Core Idea

FluxGate listens on port 443, **peeks without consuming or rewriting** opening bytes (`MSG_PEEK` semantics), parses SNI from TLS ClientHello, and dispatches:

1. SNI matches a REALITY `server_names` rule → pass connection (including all peeked bytes) to the REALITY scheduler.
2. SNI matches an existing HTTPS site → pass to HTTPS termination.
3. Otherwise → apply `default` policy.

Nothing is decrypted or modified, leaving REALITY auth data and client fingerprints completely intact.

### 3.2 ClientHello Reading and Parsing

**Read loop**: peek until ClientHello completes, hits `max_client_hello`, hits `hello_timeout`, or peer closes. TLS records carry a 5-byte header (type, version, length) with max payload $2^{14}$ bytes.

**Edge cases**:
- **TCP fragmentation**: keep peeking across reads until complete.
- **Handshake spanning TLS records**: reassemble across records by handshake length.
- **Record interleaving**: reassemble handshake bytes or fail cleanly on malformed interleaving.
- **Legacy record version**: typically `0x0301` or `0x0303`; never reject based on record version.

**Parsing steps**:
1. Check first byte == `0x16` (handshake); else non-TLS.
2. Confirm handshake type == `0x01` (ClientHello).
3. Skip version (2), random (32), session ID (1-byte len), cipher suites (2-byte len), compression methods (1-byte len).
4. Walk extensions to find type `0x0000` (`server_name`).
5. Extract `name_type = 0` (`host_name`).
6. Normalize lowercase, strip trailing dot, reject invalid characters.

**Proposed bounds & timeouts**: `max_client_hello = 16 KiB`, `hello_timeout = 3s`; bounds-check every length field.

**ECH**: REALITY clients send plaintext `serverNames` SNI. ECH-enabled ordinary HTTPS clients present an outer public name and fall into HTTPS termination (verify in integration tests).

### 3.3 Dispatch Table

| Condition | Target | Notes |
| :--- | :--- | :--- |
| SNI exact-matches `sni_passthrough.server_names` | Matching REALITY scheduler | Highest priority |
| SNI matches HTTPS site (exact or single-level wildcard via `DynamicCertStore::lookup_sni`) | HTTPS termination | Preserves cert lookup |
| Missing SNI | `default` | See 3.5 |
| Unknown SNI | `default` | See 3.5 |
| Non-TLS or parse failure | `non_tls` | See 3.5 |

**Validation rules**: REALITY `server_names` must **not overlap** any HTTPS site domain/wildcard or appear in two `sni_passthrough` rules.

### 3.4 Handing Off to HTTPS Termination

Inspecting Pingora 0.9.1 source under `/tmp/pg`:
- `pingora-proxy`'s `http_proxy()` doc explicitly mentions custom accept loops for SNI-based passthrough vs. termination.
- `pingora_core::protocols::tls::server::handshake_with_callback` is public and `DynamicTlsAccept` implements `TlsAccept`.
- However, `TlsSettings::build()` and `Acceptor` are `pub(crate)`, so FluxGate **cannot extract Pingora's `Acceptor` directly**.

| Option | Approach | Pros | Cons / Unverified |
| :--- | :--- | :--- | :--- |
| **A. In-process termination (target)** | Build FluxGate's own OpenSSL `SslAcceptor`, call `handshake_with_callback` with `DynamicTlsAccept`, construct HTTP/1.1 or HTTP/2 session per ALPN, invoke `HttpServerApp::process_new_http()`. | Zero loopback copy; preserves true client IP. | Must rebuild ALPN, H2 lifecycle, and graceful shutdown; setting `ssl_digest` and H2 hookup **unverified**. |
| **B. Local loopback forward (fallback)** | Bind Pingora HTTPS to `127.0.0.1:<internal>`; L4 loop relays HTTPS bytes verbatim. | Reuses all existing HTTPS/cert/H2 behavior with minimal change. | Extra local hop; upstream sees `127.0.0.1` (`X-Forwarded-For` distorted unless PROXY protocol added). |

**Recommendation**: ship Option B first to pass compatibility regressions end-to-end, then evaluate Option A. Neither modifies Pingora or Xray.

**`ssl_digest` requirement**: `src/proxy/service.rs` checks `session.digest().ssl_digest` to detect TLS and issues 308 redirects otherwise—Option A must populate `ssl_digest`.

### 3.5 Defaults and Error Handling

| Case | Proposed Default | Alternative |
| :--- | :--- | :--- |
| Missing or unknown SNI | `default https` (matches current behavior) | `default reality <rule>` (Xray falls back unauthenticated conns to `target`) |
| Non-TLS (byte 0 ≠ `0x16`) | `non_tls close` | `non_tls https` |
| ClientHello timeout / too large | Treat as indeterminate → `default` | Close |
| EOF before data | Release immediately | — |

With `default https`, probes carrying `TARGET_DOMAIN` still hit Xray and see `target`, while unknown/missing SNIs see FluxGate's site cert—different from standalone REALITY on 443. Set `default reality` if probes must see `target` instead (weigh against HTTPS behavior; observe in real networks).

### 3.6 Hot Reload and Listener Lifecycle

Store the SNI dispatch table behind `ArcSwap` so reloads swap rules cleanly without dropping active connections. Changes to bound listen addresses or internal ports require restart (logged during reload). Switching 443 from Pingora to the L4 loop happens at startup only.

---

## 4. REALITY Scheduling in Swarm Mode

### 4.1 Alignment with Swarm Principles

| Swarm Principle (Roadmap) | REALITY Mapping |
| :--- | :--- |
| No front LB; every node is public entry | Every node splits SNI on 443; local-first |
| 100% local when healthy & light | Local if REALITY healthy & score ≤ `low_watermark` |
| Max 1-hop spillover on overload/fault | Forward to peer's **internal port**; internal port always forces local |
| Loop prevention (`X-Fluxgate-Swarm-Hop`) | Cannot inject headers into REALITY bytes → separate internal port = already hopped |
| L7 `/split/<session_id>` stickiness | TCP socket is naturally pinned to one node—no stickiness table |
| 100% autonomous when partitioned | Fall back to local if peers unreachable (when local healthy) |
| 1 GiB edge RAM budget | Two-way byte buffers + counters only |

### 4.2 Local REALITY Health Checks

Plain TLS checks cannot prove REALITY works because unauthenticated probes still receive `target`'s response:
1. **TCP probe (base)**: connect `127.0.0.1:8443` periodically (catches stopped process/port only).
2. **Stock `xray` client probe (recommended)**: run a separate stock `xray` probe client with a dedicated probe user connecting to `127.0.0.1:8443`, issuing periodic requests via its SOCKS port (`127.0.0.1:10999`). Exercises full REALITY + VLESS auth without FluxGate implementing REALITY (`xray run -test` passed; live run pending).

**Passive signals**: local connect failures and rapid zero-reply closes (thresholds require field tuning).

**Peer health**: extend planned swarm heartbeat payload with `local_reality_healthy` alongside `local_uds_healthy`.

### 4.3 Load Score Reuse and REALITY Connections

Reuse roadmap score $S \in [0, 100]$ (weighted base score, RAM hard cap, local backend health), adding **active local REALITY TCP connections** alongside HTTP/XHTTP `active_streams` (reusing `low_watermark 70`, `high_watermark 85`, `hysteresis 15`).

### 4.4 Spillover Decision (New Connections Only)

| Local State | Decision |
| :--- | :--- |
| Healthy, $S \le$ `low_watermark` | Local |
| Healthy, `low_watermark` < $S$ < `high_watermark` | Probabilistic spillover to healthy peers where $S_{\text{peer}} + \Delta \le S_{\text{local}}$; else local |
| $S \ge$ `high_watermark` or local unhealthy | Spill to healthy peer with $S_{\text{peer}} <$ `high_watermark` |
| No eligible peer | Local if healthy; else close so client reconnects |
| `Draining` | Spill new conns to healthy peers; drain existing until idle/timeout |

Use P2C candidate selection factoring RTT and in-flight forwarded count; allow at most 1 retry to another peer within the same first hop.

### 4.5 Enforcing 1 Hop via Internal Port

Bind `PEER_INTERNAL_IP:9443` strictly on private/overlay networking with firewall allowlist (`allow_peers`). Connections arriving there verify source IP and go **directly to local Xray REALITY** with zero SNI checks or re-forwarding. Optional PROXY protocol stays **off** by default because stock Xray `acceptProxyProtocol` enforces `REQUIRE` (`transport/internet/system_listener.go`), breaking direct connections sharing the same inbound.

### 4.6 Forwarding Semantics

Copy bytes verbatim with proper **half-close** handling (AI SSE streams can send long after client half-closes), generous idle timeout, optional Linux `splice` (unbenchmarked), and noting that upstream Xray sees FluxGate's loopback/peer internal IP as source.

### 4.7 Draining and Shutdown

Mark `Draining` via Gossip → spill new conns → let active streams finish up to a dedicated REALITY drain grace period (roadmap's 15s default may be too short for long AI streams) → GTM pulls node from unified DNS.

### 4.8 Interaction with DNS GTM

DNS GTM distributes new clients across healthy/unloaded nodes (bounded by TTL); L4 spillover reacts immediately to spikes or stale DNS. GTM health must incorporate REALITY health, unified domain stays DNS-only, and CDN fallback uses its own domain.

### 4.9 Behavior for Long-Lived AI Connections

| Scenario | Behavior |
| :--- | :--- |
| Load rises mid-stream | Existing socket stays pinned locally |
| Local Xray restarts/crashes | Socket closes; client reconnects to healthy node |
| Inter-node link drops | Socket closes; client reconnects |
| Reconnect | Handled by client; L4 cannot resume dropped REALITY sessions |
| Token streaming | Unbuffered low-latency forwarding (unbenchmarked) |

### 4.10 Proposed Metrics (`src/metrics.rs`)

- `fluxgate_l4_connections_total{result="reality|https|default|closed|error"}`
- `fluxgate_l4_client_hello_errors_total{reason="timeout|too_large|malformed|non_tls"}`
- `fluxgate_l4_reality_active_connections{rule="...",target="local|<peer>|inbound_peer"}`
- `fluxgate_l4_reality_decisions_total{rule="...",decision="local|spillover|failover|forced_local_internal|reject"}`
- `fluxgate_l4_reality_bytes_total{rule="...",direction="up|down"}`
- `fluxgate_l4_reality_connect_failures_total{rule="...",target="local|<peer>"}`
- `fluxgate_l4_reality_health{rule="...",check="tcp|xray_probe"}`
- `fluxgate_l4_reality_probe_duration_seconds{rule="..."}`

---

## 5. Handling the Fallback Profile: VLESS Encryption + XHTTP + TLS + Vision

### 5.1 Placement on the Node

Clients connect to `CDN_DOMAIN`; CDN terminates TLS and pulls origin via the node's site domain (not in REALITY `serverNames`), entering existing HTTPS termination and `/split` → `unix:/dev/shm/xray.sock` with VLESS Encryption + `xtls-rprx-vision`. (If CDN pulls origin over plain HTTP on port 80, check FluxGate's 308 HTTPS redirect in `src/proxy/service.rs`.)

### 5.2 Swarm L7 Spillover

Planned L7 `swarm_spillover` and `/split/<session_id>` stickiness apply to XHTTP over HTTPS—sharing the load score and peer table with L4 REALITY while using distinct forwarding paths.

### 5.3 No Protocol Conversion at Layer 4

FluxGate cannot convert a raw TCP REALITY stream into HTTP XHTTP requests at L4; switching between primary and fallback must happen on the **client** or via distinct hostnames/configs.

### 5.4 Switching Options

| Option | Approach | Notes |
| :--- | :--- | :--- |
| Client multi-outbound + balancer | Configure primary (`jp-xconnect-plus.svc.plus`, REALITY) and fallback (`CDN_DOMAIN`, XHTTP) with `burstObservatory` + `fallbackTag` | See Section 7.5 (`xray run -test` passed; live untested) |
| Subscription / config push | Push both profiles for client/user selection | Independent of FluxGate |
| DNS | Keep **separate domains** for primary and fallback (never point one domain at both CDN and REALITY IPs) | DNS cannot switch protocols |

---

## 6. Module Breakdown

### 6.1 Existing Files (Verified at `origin/main` @ `d26765c`)

| File | Current Role | Proposed Change |
| :--- | :--- | :--- |
| `src/main.rs` | Pingora HTTP/HTTPS server, reload/metrics/Vault/ACME tasks | Hand port 443 to L4 loop when `l4_split` is set; bind Pingora HTTPS internally in Option B |
| `src/lib.rs` | Exports core modules | Add `pub mod l4;` (and later `pub mod swarm;`) |
| `src/tls.rs` | `DynamicCertStore`, `DynamicTlsAccept`, `build_dynamic_tls_settings` | Reuse for Option A handshake / SNI lookup |
| `src/proxy/service.rs` | `FluxgateProxy`, `ssl_digest` 308 check, `X-Forwarded-For` | Unchanged (Option A must populate `ssl_digest` & client IP) |
| `src/proxy/route.rs` | `CompiledRouter` | Unchanged |
| `src/config/ast.rs` | `GlobalConfig`, `Directive` | Add `l4: Option<L4Config>` |
| `src/config/parser.rs` | Global directive parser | Parse `l4_split { ... }` (incl. `import` drop-ins) |
| `src/config/validate.rs` | Validation incl. `--strict-gitops` | Check SNI overlaps, port conflicts, addresses, timeouts |
| `src/metrics.rs` | `MetricsRegistry` | Add Section 4.10 metrics |
| `src/cli.rs` | `version`, `validate`, `run`, `reload`, `doctor` | Print L4 summary in `validate`/`doctor` |
| `tests/` | Existing integration tests | Add `l4_sni_split_test.rs`, `l4_reality_swarm_test.rs` |

### 6.2 Proposed New Modules

| Module | Responsibility |
| :--- | :--- |
| `src/l4/mod.rs` | L4 subsystem wiring |
| `src/l4/listener.rs` | Port 443 loop, internal peer listener, max-conn cap |
| `src/l4/client_hello.rs` | ClientHello peek & SNI parser (fragmentation, multi-record, bounds) |
| `src/l4/router.rs` | `ArcSwap`-backed SNI dispatch table |
| `src/l4/https_handoff.rs` | Option A (in-process) or Option B (loopback) handoff |
| `src/l4/pipe.rs` | Bidirectional relay, half-close, idle timeout, counters, optional `splice` |
| `src/l4/reality.rs` | Local-first scheduler, spillover, forced-local internal ingress |
| `src/l4/health.rs` | TCP probe & stock `xray` SOCKS5 probe |

### 6.3 Reused Planned Swarm Modules (Not Yet Implemented)

`src/swarm/{mod,score,gossip,gtm,auth}.rs` — until built, L4 runs in single-node local-only mode.

### 6.4 Dependencies

Use `tokio` (verify `copy_bidirectional` half-close semantics; write dual-half copy if needed) and a minimal SOCKS5 prober.

---

## 7. Proposed Config Syntax

> All FluxGate syntax below is **proposed** (current builds reject `l4_split`). Xray snippets are valid stock `v26.11.9`.

### 7.1 Main Config `/etc/fluxgate/Fluxgatefile`

```caddy
{
    grace_period 15s
    metrics 127.0.0.1:9102
}

import /etc/fluxgate/conf.d/*.conf
```

### 7.2 Proposed Drop-In `/etc/fluxgate/conf.d/L4-SNI-Split-REALITY.conf`

```caddy
# Proposed syntax — not yet implemented
{
    l4_split {
        listen              :443
        hello_timeout       3s          # Max wait for full ClientHello
        max_client_hello    16KiB       # Peek cap
        https_handoff       loopback    # loopback (Option B) | in_process (Option A)
        https_loopback      127.0.0.1:8444
        default             https       # https | reality <rule> | close
        non_tls             close       # close | https
        max_connections     20000       # Proposed cap; size per host

        sni_passthrough reality_main {
            server_names    TARGET_DOMAIN

            local           127.0.0.1:8443
            connect_timeout 2s
            idle_timeout    1h          # Align with AI streaming keepalives

            health {
                tcp             interval 10s timeout 3s
                xray_probe      socks5 127.0.0.1:10999 url https://PROBE_HOST/generate_204 interval 30s timeout 5s
                fail_threshold  3
            }

            # Peer-forwarded REALITY ingress (local only)
            swarm_ingress {
                listen          PEER_INTERNAL_IP:9443
                allow_peers     PEER_02_INTERNAL_IP PEER_03_INTERNAL_IP
                proxy_protocol  off
            }

            # Spill new conns to peer internal port on overload/fault
            swarm_spillover {
                enabled         true
                peer_port       9443
                retry_other_peer 1
            }
        }
    }
}
```

Use private/overlay addresses for `PEER_INTERNAL_IP`. Without `swarm {}`, all REALITY connections route locally.

### 7.3 Swarm Config

Unchanged from roadmap `/etc/fluxgate/conf.d/Swarm-Grouping-Mode.conf`.

### 7.4 Stock Xray v26.11.9 Node Configs

**Server** (`design-configs/node-xray-server.json`; `xray run -test`: `Configuration OK.`, warning: `REALITY: Listening on non-443 ports will increase the likelihood of your server's IP being blocked by the GFW`):

```json
{
  "log": { "loglevel": "warning" },
  "inbounds": [
    {
      "tag": "reality-vision-local",
      "listen": "127.0.0.1",
      "port": 8443,
      "protocol": "vless",
      "settings": {
        "clients": [
          { "id": "00000000-0000-4000-8000-000000000001", "flow": "xtls-rprx-vision" },
          { "id": "00000000-0000-4000-8000-0000000000f0", "flow": "xtls-rprx-vision", "email": "fluxgate-probe" }
        ],
        "decryption": "none"
      },
      "streamSettings": {
        "network": "raw",
        "security": "reality",
        "realitySettings": {
          "target": "TARGET_DOMAIN:443",
          "serverNames": ["TARGET_DOMAIN"],
          "privateKey": "SERVER_REALITY_PRIVATE_KEY",
          "shortIds": ["0123456789abcdef"]
        }
      }
    },
    {
      "tag": "xhttp-enc-vision-uds",
      "listen": "/dev/shm/xray.sock,0666",
      "protocol": "vless",
      "settings": {
        "clients": [
          { "id": "00000000-0000-4000-8000-000000000001", "flow": "xtls-rprx-vision" }
        ],
        "decryption": "mlkem768x25519plus.native.600s.SERVER_DECRYPTION_KEY"
      },
      "streamSettings": {
        "network": "xhttp",
        "xhttpSettings": { "path": "/split", "mode": "auto" },
        "security": "none"
      }
    }
  ],
  "outbounds": [{ "protocol": "freedom" }]
}
```

Regenerate demo keys with `xray x25519` and `xray vlessenc` before deployment. Unix socket listen (`/dev/shm/xray-reality.sock,0660`) also passes validation with the same non-443 warning.

**Stock `xray` probe client** (`design-configs/probe-xray-client.json`; `xray run -test`: `Configuration OK.`):

```json
{
  "log": { "loglevel": "warning" },
  "inbounds": [{ "listen": "127.0.0.1", "port": 10999, "protocol": "socks" }],
  "outbounds": [
    {
      "protocol": "vless",
      "settings": {
        "address": "127.0.0.1",
        "port": 8443,
        "id": "00000000-0000-4000-8000-0000000000f0",
        "encryption": "none",
        "flow": "xtls-rprx-vision"
      },
      "streamSettings": {
        "network": "raw",
        "security": "reality",
        "realitySettings": {
          "serverName": "TARGET_DOMAIN",
          "fingerprint": "chrome",
          "password": "CLIENT_REALITY_PUBLIC_KEY",
          "shortId": "0123456789abcdef"
        }
      }
    }
  ]
}
```

### 7.5 Client Configs (Stock Xray v26.11.9)

**Primary client targeting unified swarm entry** (`design-configs/client-primary-swarm-entry.json`; `xray run -test`: `Configuration OK.`):

```json
{
  "log": { "loglevel": "warning" },
  "inbounds": [
    { "listen": "127.0.0.1", "port": 10808, "protocol": "socks", "settings": { "udp": true } }
  ],
  "outbounds": [
    {
      "protocol": "vless",
      "settings": {
        "address": "jp-xconnect-plus.svc.plus",
        "port": 443,
        "id": "USER_UUID",
        "encryption": "none",
        "flow": "xtls-rprx-vision"
      },
      "streamSettings": {
        "network": "raw",
        "security": "reality",
        "realitySettings": {
          "serverName": "TARGET_DOMAIN",
          "fingerprint": "chrome",
          "password": "CLIENT_REALITY_PUBLIC_KEY",
          "shortId": "0123456789abcdef"
        }
      }
    }
  ]
}
```

**Primary + fallback auto-switch (optional)** (`design-configs/client-primary-plus-cdn-backup-balancer.json`): combines `swarm-reality` + `cdn-xhttp-backup` with `burstObservatory` and `leastLoad` balancer (`fallbackTag: "cdn-xhttp-backup"`).

### 7.6 Example DNS Records

| Name | Type | Value | Notes |
| :--- | :--- | :--- | :--- |
| `jp-xconnect-plus.svc.plus` | A / AAAA | Healthy node public IPs | Primary DNS-only entry (no CDN proxy), managed by GTM |
| `jp-xconnect-plus-01.svc.plus`, etc. | A / AAAA | Per-node public IP | Unchanged |
| `_fluxgate-swarm._tcp.jp-plus.svc.plus` | SRV / A | Node addresses | Planned swarm discovery |
| `CDN_DOMAIN` | CNAME / A | CDN | Proxied fallback entry |

---

## 8. Implementation Order

| Phase | Scope | Acceptance Criteria |
| :--- | :--- | :--- |
| **P0: Prep** | Confirm edge 443 topology, Option A vs B, `default` policy | Decision record |
| **P1: ClientHello Parser** | `src/l4/client_hello.rs` | Unit tests for full, fragmented, multi-record, missing SNI, non-TLS, oversized, truncated, malformed, case/trailing dot; zero panics |
| **P2: Single-Node 443 Split** | L4 accept, router, HTTPS handoff, pipe | Stock Xray v26.11.9 primary passes; HTTPS/H2/H1.1/`/split` unchanged; port 80 redirect unchanged; reload preserves live conns |
| **P3: Local REALITY Health** | TCP + stock `xray` probe | Stopping Xray marks unhealthy; bad probe key fails xray check while TCP still passes; auto-recovers |
| **P4: Internal Port & 1-Hop** | `swarm_ingress`, allowlist, forced-local | 01→02 stays local on 02; unauthorized source rejected; zero second hop |
| **P5: Swarm Scheduling** | Wire load score & PeerTable, spillover, drain | Overload/unhealthy spills new conns only; live conns stay pinned |
| **P6: GTM & Observability** | Feed REALITY health to GTM; add metrics | Unhealthy node pulled from GTM; metrics accurate |
| **P7: Canary & Benchmarks** | Shadow/canary rollout on test node | Compare connectivity, TTFT, streaming stability, throughput, CPU/RAM (zero data yet) |

Regression focus: disabling `l4_split` preserves current behavior identically; ACME renewal, dynamic certs, and `hybrid_proxy` remain unaffected.

---

## 9. Risks, Open Questions, and Unverified Items

### 9.1 Risks
1. Pingora 0.9.1 `TlsSettings::build()`/`Acceptor` visibility (`pub(crate)`) complicates Option A; Option B masks client IP.
2. Spillover adds a hop and ties connection fate to the forwarding node.
3. Upstream sees loopback or peer internal IP.
4. Stock `xray` probing consumes real auth overhead; tune interval carefully.
5. `default` policy alters what external scanners observe on port 443.
6. Real-world impact of Xray's non-443 REALITY warning is unverified.
7. Internal port must never be exposed publicly without IP restrictions.

### 9.2 Decisions Needed
1. Option B (loopback) first or Option A (in-process) directly?
2. `default https` or `default reality` for missing/unknown SNI?
3. Which private/overlay network carries peer port 9443, and is extra encryption needed?
4. Is PROXY protocol needed for true client IPs?
5. Local REALITY inbound on `127.0.0.1:8443` or Unix socket?
6. Wait for swarm module or ship single-node 443 split first?
7. CDN origin protocol/port (HTTPS vs. HTTP)?

### 9.3 Unverified Items
- All proposed FluxGate extensions are unbuilt and untested.
- In-process Pingora TLS handoff, H2 session attachment, and `ssl_digest` are unverified.
- No throughput, latency, CPU, or RAM benchmarks exist.
- Stock `xray` probe and balancer configs passed `xray run -test` only.
- Swarm grouping itself remains roadmap-only.

---

## 10. References

**FluxGate (`origin/main` @ `d26765c`)**: `docs/roadmap-v0.3.0.md`, `src/main.rs`, `src/tls.rs`, `src/proxy/service.rs`, `src/config/{ast,parser,validate}.rs`, `src/metrics.rs`, `examples/conf.d/jp-xconnect.conf`, `charts/fluxgate/Chart.yaml`, `CHANGELOG.md`.

**Pingora 0.9.1 (`/tmp/pg`)**: `pingora-proxy-0.9.1/src/lib.rs`, `pingora-core-0.9.1/src/protocols/tls/boringssl_openssl/server.rs`, `pingora-core-0.9.1/src/listeners/tls/boringssl_openssl/mod.rs`.

**Xray-core v26.11.9 (`676eaf6`)**: `proxy/vless/inbound/inbound.go`, `proxy/proxy.go`, `infra/conf/vless.go`, `transport/internet/system_listener.go`.

**Companion files**: `design-configs/`, `/workspace/xray-configs/`, `xray-client-balancer-optional.json`.

---

## Follow-Up Progress (2026-12-12)

> Added at archive time to document post-draft implementation and live probing. Unverified items are explicitly marked.

### Implementation: Single-Node 443 SNI Split (PR #19, Unmerged)

- PR: [ai-workspace-xstream/fluxgate#19](https://github.com/ai-workspace-xstream/fluxgate/pull/19), branch `feat/l4-sni-passthrough-443` based on `main` @ `d26765c`, targeting `0.2.2`.
- **Status (checked via `gh` at 2026-12-12 10:43 UTC+8)**: OPEN, unmerged, no reviews, `mergeable: MERGEABLE`.
- **CI**: `Build & Test (linux-amd64)`, `Build & Test (linux-arm64)`, and `Helm Chart & Docker Image` pass; `Publish Multi-Arch GitHub Release` skipped.
- **Scope**: Implements P1 (ClientHello parser) and P2 (single-node 443 split). Uses **Option B (local loopback)**—so upstream sees `127.0.0.1`; `https_handoff in_process` is rejected by validation. Swarm spillover, internal port, health checks, and GTM remain unimplemented (`health` and `swarm_*` parse as no-ops).
- **Testing**: `cargo clippy` and `cargo test` pass; local stock Xray v26.11.9 verified HTTPS H2 and REALITY passthrough (XHTTP `/split` not separately E2E-tested). Not yet deployed to a live node.

### Live External Probe: `jp-xconnect-05:443`

| Probe | Result |
| --- | --- |
| SNI `jp-xconnect-05.svc.plus` | TLS 1.3, Let's Encrypt cert, ALPN h2; `/` → 200 ("XConnect Edge Agent"); `/split` → 400 with `x-padding` |
| SNI `www.microsoft.com`, `www.apple.com`, or nonexistent | TLS alert 40, no cert returned |

Inference (unconfirmed on host): port 443 appears to terminate HTTPS directly without REALITY passthrough. SSH dropped before banner, preventing host inspection.

---

## JP05 Three-Route Comparison Test (2026-12-12)

Snapshot captured after the 10:43 check above. On JP05, Fluxgate v0.2.2 and Xray proxy run separately sharing public 443.

From macOS Apple Silicon using stock Xray-core 26.11.9 bound to Wi-Fi `en0` against `speed.cloudflare.com` (HTTP/1.1): 3× 1 KiB TTFB, 3× 5,000,000 B download, 3× 1,000,000 B upload (medians below; throughput covers full request time):

| Metric | Standard XHTTP + TLS | RAW + REALITY + Vision | Encrypted XHTTP + TLS + Vision |
| --- | ---: | ---: | ---: |
| TTFB | 505 ms | 415 ms | 505 ms |
| Download throughput | 14.85 Mbps | 18.20 Mbps | 25.99 Mbps |
| Upload throughput | 8.87 Mbps | 5.80 Mbps | 10.25 Mbps |
| Peak download | 27.11 Mbps | 20.89 Mbps | 29.36 Mbps |
| Success rate | 9/9 | 9/9 | 9/9 |

Short single-workstation sample only—does not prove long-term ranking, ICMP RTT, or AI TTFT/long SSE stability.

### Failure Under Active VPN

Routing through XConnect's active `utun6`, standard XHTTP passed, REALITY received a real cert and failed verification, and encrypted XHTTP `/split` hit EOF. Pinning JP05's IP still failed TLS over `utun6` for encrypted XHTTP SNI while passing over `en0`. DNS lookup for `jp-xconnect-05-encrypted.svc.plus` returned empty at the time; root cause remains unconfirmed.

### App Compatibility and Acceptance Boundary

Local XConnect APP commit `a647ed6` adjusted macOS PacketTunnel Vision handling and set local SOCKS/HTTP inbounds to `routeOnly`. Five follow-up probes per route succeeded via standalone Xray bound to `en0` (REALITY timed out once earlier). Does not replace full installed-app system VPN acceptance. No credentials or import links are recorded here.
