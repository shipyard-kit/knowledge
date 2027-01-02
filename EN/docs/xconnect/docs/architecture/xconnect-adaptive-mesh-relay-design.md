---
title: XConnect Distributed One and Multi-Region Gateway Adaptive Network Architecture Design
description: 'Date: 2026-10-03 (Asia/Shanghai)'
entity: xconnect
doc_type: architecture
lang: en
status: published
date: 2026-10-03
category: reference
tags:
- xconnect
- networking
- architecture
slug: docs/architecture/xconnect-adaptive-mesh-relay-design.zh-CN
---
# XConnect Distributed One and Multi-Region Gateway Adaptive Network Architecture Design

Date: 2026-10-03 (Asia/Shanghai)

Status: Architecture design draft; includes local source verification and pending implementation plan.

Scope: N One nodes, LAN/public direct links, WireGuard over VLESS relay, multi-region Gateways, Zero control plane, and Edge Agent.

Delivery boundary: Design only—does not imply features are implemented, deployed, or accepted in production.

## 1. Design Conclusions and Locked Constraints

XConnect preserves existing repository ownership while evolving into a network with centralized identity/policy and edge-adaptive data paths.

- `xconnect-edge-agent` owns node registration, reporting, and control-plane integration across Gateway, One, and Zero.
- `XConnect-Gateway` remains the core relay forwarding end-to-end One↔One WireGuard ciphertext, with optional controlled Gateway↔Gateway relay for multi-region reachability.
- `XConnect-One` remains the edge endpoint running overlay/WireGuard and the path manager responsible for discovery, probing, selection, and fallback.
- Zero is the authority for identity, authorization, and signed configuration (primarily implemented in `accounts`, managed via Portal).
- There are N One nodes, co-located on a LAN or spread across home, enterprise, cloud, and mobile egresses.
- Gateways span regions, ISPs, and networks. Region assists coarse filtering; final path choice depends on full-path measurement.
- Relays prioritize **WireGuard over VLESS**. The first concrete carrier profile is **VLESS/XHTTP + TLS**, reusing the existing Xray stack.
- LAN and public UDP direct paths remain preferred candidates. The VLESS priority rule governs relay transport—it does not force all traffic through a Gateway.
- Path changes preserve the application-facing overlay IP and WireGuard peer identity; the path manager handles switching.

"Optimal path" means the best currently authorized, reachable, verified candidate meeting quality criteria. The system adapts continuously without claiming global Internet optimality or zero packet loss during switches.

## 2. Terminology and Security Boundaries

| Term | Meaning |
|---|---|
| overlay | Stable virtual IP space accessed by applications |
| underlay | Physical LAN, Internet, and relay transport network |
| One peer | Authorized peer One with an end-to-end WireGuard tunnel |
| path manager | Module taking WireGuard ciphertext and selecting direct or relay paths |
| Gateway relay | Service forwarding ciphertext over authenticated sessions |
| home / primary Gateway | Main relay where One holds an online session for incoming coordination |
| workload relay | Relay currently carrying a specific One↔One pair (may differ from home Gateway) |
| candidate address | Address eligible for probing; discovery ≠ authenticated or reachable |
| node heartbeat | Control-plane liveness; cannot replace end-to-end data-plane probes |
| config ACK | Confirmation a config generation was applied; cannot prove usability alone |

In the target data plane, One A and One B hold the WireGuard private keys and perform encryption/decryption. Gateways may terminate outer VLESS/TLS, never the inner A↔B WireGuard tunnel.

Gateways still observe metadata such as source, routing target ID, packet sizes, and timing. End-to-end encryption does not hide metadata.

## 3. Current Implementation Snapshot

### 3.1 Audit Scope and Evidence Level

Based on local workspaces and docs as of 2026-10-03; live One/Gateway/Zero nodes were not inspected and tests were not re-run.

| Repository | Local HEAD Short SHA | Notes |
|---|---|---|
| `XConnect-One` | `8be2be4` | Source inspected; README, install docs, and install script had local user edits |
| `XConnect-Gateway` | `4a88187` | Source inspected; README, install docs, and install script had local user edits |
| `xconnect-edge-agent` | `22913bc` | Source inspected; clean working tree |
| `accounts` | `3b8369c` | Overlay config-generation files read; not a full repo audit |
| Workspace `docs` | Uncommitted | Separate Git repo; holds this design |

"Existing" denotes code/contracts on disk, not necessarily released or live. Implementation records must pin full commit SHAs, immutable tags, and running versions.

### 3.2 Current One↔Gateway Data Path

```text
Application
  ↓ overlay IP
One WireGuard: peer = Gateway
  ↓ local loopback UDP
One Xray
  ↓ VLESS / XHTTP / TLS, public TCP 443
Gateway Xray
  ↓ forwarded to 127.0.0.1:51820
Gateway WireGuard: terminates One↔Gateway tunnel
  ↓ authorized private network / forwarded to another One
```

The current Gateway implementation still terminates WireGuard locally—distinct from the target "ciphertext-only One↔One relay."

### 3.3 Current One Limitations

| Entrypoint | Finding | Impact on Target |
|---|---|---|
| `overlay/signedconfig/contract.go`: `Validate` | Peer uses `gateway_id`; endpoint must be loopback | Cannot yet represent One peers, direct candidates, or relay directory |
| Same file: `Compile` | Requires one address and one peer (`single-gateway runtime`) | A peers array in the schema does not imply multi-peer runtime |
| `overlay/model/config.go`: `WireGuardConfig` | `PeerPublicKey`, `PeerAllowedIPs`, `PeerEndpoint` are scalar | Needs multi-peer runtime model |
| `overlay/runtime/desktop.go`: `renderWireGuardConfig` | Renders a single `[Peer]` block | Cannot build A↔B, A↔C end-to-end tunnels |
| Same file: `renderXrayConfig` | Loopback UDP → `dokodemo-door` → VLESS/XHTTP outbound | Outer carrier reusable; lacks end-to-end relay session protocol |
| `overlay/policy/consumer.go`, `overlay/usecase/policy.go` | Validates ref, digest, generation, expiry, and stores policy | Consumer base exists; does not prove post-decrypt ACL enforcement |

No mDNS, STUN, `magicsock`, or path manager code was found in the three inspected Go repos at that commit.

### 3.4 Current Gateway Implementation

`internal/gateway/contract.go` validates signed Gateway configs, generates WireGuard peers, and renders Xray profiles routing inbound traffic to `freedom` at fixed `127.0.0.1:51820`.

It is not yet a session-routed transparent ciphertext relay. Session registration, identity binding, target directory, framing, and reverse delivery must be added.

`cmd/xconnect-gateway/main.go` already uses `wg syncconf` to avoid tearing down interfaces, useful as a reference.

### 3.5 Current Edge Agent Implementation

`internal/config/config.go` distinguishes `gateway`, `one`, and `agent-proxy` roles.

`internal/agentmode/runner.go` skips Agent Proxy Xray sync for Gateway/One roles while continuing auth and status reporting.

`internal/agentproto/types.go` already carries role, node ID, network ID, region, pool, and entry point; candidate addresses, relay capabilities, real health, path summaries, load, and TTLs must be added.

Notably, `Xray.Running` currently derives from sync-tracker success timestamps—it must not be treated as independent verification of Gateway/One data planes.

Gateway/One still run their own join, session, signed-config, and ACK loops. The goal unifies node registration and status aggregation without moving device keys into Agent.

### 3.6 Current Zero Implementation

`buildSignedConfig` in `accounts/internal/overlay/service.go` currently emits One configs against a single Gateway per network (Gateway pubkey, CIDR `AllowedIPs`, local endpoint).

`GatewayConfig` binds a Gateway device to the network's single `GatewayID`. Multi-region relay directories, multi-Gateway network grants, and One-to-One peer configs require versioned extensions.

Legacy transport naming (`vless-tls-xudp` vs. XHTTP client compat) must give way to explicit versioned profiles rather than name-guessing.

### 3.7 Gap Summary Matrix

| Capability | Current Evidence | Plan |
|---|---|---|
| WireGuard over VLESS/XHTTP | Render & config path exists | Reuse & verify relay session carrier |
| One↔Gateway WireGuard | Implemented | Keep compatible for gateway-resource access |
| One↔One end-to-end WireGuard | Blocked by single-Gateway compile path | Multi-peer & stable local entries |
| LAN auto direct | Not found | Candidate exchange, mDNS assist, auth probes |
| Public direct | Not found | IPv6, STUN/ICE & NAT traversal |
| Transparent Gateway relay | Currently feeds local WireGuard | New relay session & forwarding service |
| Multi-Gateway adaptation | Bound to single Gateway | Relay directory, negotiation, quality probing |
| Gateway↔Gateway relay | Not found | Controlled max-2-Gateway relay |
| One data-plane ACL | Policy consumer exists | Add post-decrypt enforcement & live tests |
| Seamless path switching | No full evidence | Preserve peer/IP, swap carrier |

## 4. Target Topology

### 4.1 Control Plane and Node Responsibilities

```mermaid
flowchart TB
    Z["Zero / accounts: identity, auth, signed config, candidate directory"]
    E["Edge Agent: node registration, capabilities & status reporting"]
    A["One A: WireGuard + Path Manager"]
    B["One B ... One N: WireGuard + Path Manager"]
    G1["Gateway G1: Region 1 relay"]
    G2["Gateway G2: Region 2 relay"]
    A -. "Local status API" .-> E
    B -. "Local status API" .-> E
    G1 -. "Local status API" .-> E
    G2 -. "Local status API" .-> E
    E -. "Aggregated node state (per-node Agent instance)" .-> Z
    Z -. "Signed config & directory" .-> A
    Z -. "Signed config & directory" .-> B
    Z -. "Relay auth config" .-> G1
    Z -. "Relay auth config" .-> G2
    A <--> |"LAN / Public UDP"| B
    A <--> |"VLESS/XHTTP + TLS"| G1
    G1 <--> |"VLESS/XHTTP + TLS"| B
    G1 <--> |"Authorized inter-Gateway relay"| G2
    G2 <--> |"VLESS/XHTTP + TLS"| B
```

Edge Agent represents per-node integration—not a single central agent funneling all nodes. Data traffic never traverses Zero.

### 4.2 Three Data-Plane Path Classes

```text
Direct:       One A WG ↔ PM A ↔ LAN / Public UDP ↔ PM B ↔ One B WG
Single relay: One A WG ↔ PM A ↔ VLESS ↔ G1 ↔ VLESS ↔ PM B ↔ One B WG
Dual relay:   One A WG ↔ PM A ↔ VLESS ↔ G1 ↔ VLESS ↔ G2 ↔ VLESS ↔ PM B ↔ One B WG
```

PM = path manager. All three paths carry the same One↔One WireGuard ciphertext without re-encryption on Gateways.

Dual relay applies conditionally when peers lack a shared reachable Gateway or full-path measurement proves it clearly superior.

## 5. Repository Ownership and Module Boundaries

| Component | Owns | Must Not Mix In |
|---|---|---|
| Edge Agent | Registration, identity mapping, capability/health/path summaries, config glue | Forwarding data packets, real-time path switching, overwriting One/Gateway Xray configs |
| Zero / accounts | Network/device identity, auth, pubkey binding, signed configs, relay directory, policies, candidate visibility | Data forwarding, per-switch central coordination |
| Gateway | Relay sessions, target delivery, inter-Gateway forwarding, queues, rate limits, status API | Impersonating One peers, decrypting inner traffic, acting as generic proxy |
| One | Multi-peer WG, path manager, discovery, auth probes, direct, relay client, ACL enforcement | Self-widening auth, trusting unauthenticated discovery |
| Portal / App | Management, path visibility, diagnostics | Holding device private keys, forcing manual Gateway picking |

Share small versioned protocol schemas—never copy whole Gateway/One implementations across repos.

## 6. Registration, Reporting, and Config Contracts

### 6.1 Dual Identity Boundary

Separate node-reporting identity from overlay-device identity:

- Agent credentials report bound node status; they cannot alter WireGuard keys, grant peers, or mint arbitrary device credentials.
- One/Gateway private keys and device credentials stay strictly inside their runtime state.
- Zero verifies `agent_id ↔ node_id ↔ device_id ↔ network_id ↔ role` binding—never trusting self-declared body fields alone.
- Sensitive enrollment, session, signed-config, and ACK flows may stay on One/Gateway; any Agent adapter preserves role isolation and device auth.
- Mobile/desktop clients need not run systemd Agent—embed a lightweight reporter or local adapter instead.

### 6.2 Proposed Data Models

Target field designs (not yet published APIs):

| Model | Key Fields |
|---|---|
| `NodeRegistration` | node/device/network/agent ID, role, OS, version, capabilities, auth binding |
| `EndpointCandidate` | candidate ID, device, IP/host, port, family, source, interface scope, `observed_at`, `expires_at`, network epoch |
| `PeerAuthorization` | peer device ID, pubkey, overlay `/32` or `/128`, discovery auth pubkey, policy ref & TTL |
| `RelayDescriptor` | stable Gateway ID, dedicated endpoint, TLS SNI, profile, region, capabilities, config version |
| `RelayAttachment` | reachable Gateway/session, session epoch, TTL, standbys |
| `PathPolicy` | allowed path types, preferred VLESS carrier, candidate caps, probe/switch params, max Gateways |
| `PathStatus` | peer, active path, Gateway sequence, transport profile, RTT/loss, switch timestamp & reason |
| `GatewayHealth` | admission state, session count, queue/bandwidth summary, version, heartbeat time |

Zero signs authorizations and directories; dynamic candidates/attachments use authenticated source-bound updates. Separate authorization TTL, candidate TTL, and session TTL so IP churn never triggers network-wide ACL re-signing.

Share LAN addresses only with authorized peers; never leak credentials, full ACLs, or long-lived IDs in public mDNS TXT records.

### 6.3 Local Status Interface

Expose an access-controlled Unix socket, named pipe, or protected loopback API read by Edge Agent.

Distinguish process alive, config applied, relay session READY, and end-to-end path usable—never collapse into one `healthy=true`. Aggregate high-frequency probes locally and report summaries/transitions.

## 7. One Multi-Peer and Stable Encryption Boundary

### 7.1 WireGuard Peer Mapping

Each authorized One peer gets an end-to-end WireGuard peer bound to its overlay IP. Path switching never moves that `/32` or `/128` between Gateway and One public keys.

If retaining Gateway resource access, manage overlapping `AllowedIPs` and route precedence so exact One `/32`/`/128` entries win over wide Gateway routes and unauthorized peers never leak via Gateway.

Peer removal, revocation, and key rotation are security state transitions separate from normal path switching.

### 7.2 Initial Integration Approach

Reuse external WireGuard initially by giving each One peer a stable loopback UDP endpoint managed by the path manager:

```text
WireGuard peer B → 127.0.0.1:port-B → PM peer B state
WireGuard peer C → 127.0.0.1:port-C → PM peer C state
```

Return packets enter WireGuard from the same stable local socket so underlay endpoint churn never leaks into WireGuard state. Guard sockets with strict local permissions and lifecycle management.

One socket per peer is a v1 compatibility choice, not a protocol requirement; a future userspace WireGuard could multiplex via a custom `conn.Bind` after separate perf/security validation.

Add incremental peer updates and hot path updates rather than restarting WireGuard on every config change.

## 8. Auto-Discovery and Direct Connectivity

### 8.1 LAN Discovery

Combine two candidate sources in v1:
1. Control-plane exchange of authorized local interface addresses and ports.
2. mDNS supplemental discovery (control-plane candidates still work if multicast is blocked).

Advertise/probe only physical or allowlisted underlay NICs—filter overlay, loopback, and unrelated virtual interfaces; preserve scope IDs on IPv6 link-local candidates.

Shared subnet, shared NAT IP, or mDNS receipt never proves direct LAN reachability (AP isolation, VLANs, and host firewalls can block traffic).

### 8.2 Identity Binding and Authenticated Probes

Use a dedicated discovery key or short-lived Zero-issued credential bound to device identity, pubkey, and network—never reuse the WireGuard private key for general signing.

Include challenge nonce, response, expiry, and network epoch against replay. Success requires mutual identity proof plus bidirectional reachability over the actual workload socket. Rate-limit unauthenticated UDP to stop amplification and spoofing.

### 8.3 Public Direct Connectivity

Later add global IPv6, STUN-mapped addresses, and ICE negotiation / NAT hole-punching. STUN only reports mappings—it does not guarantee traversal, relay, or authorization.

Evaluate mature libraries such as Pion ICE without pulling in full WebRTC DataChannels. Pass signaling over existing relay channels while Zero keeps authorization.

Fall back to VLESS relay on blocked UDP, restrictive NAT, or policy restrictions; re-gather after network handoffs or wake-from-sleep.

## 9. Gateway Relay Protocol and VLESS Carrier

### 9.1 Layering

```text
App IP packet
  → One WireGuard encryption
  → XConnect relay framing / session
  → VLESS
  → XHTTP + TLS
  → Peer Gateway / One
```

VLESS/XHTTP provides outer transport; target routing, live sessions, recovery, end-to-end probing, and authorization belong to the XConnect relay protocol. Plain Xray `freedom redirect` alone cannot do this.

Proposed separately versioned names (not yet shipped): `relay_session_protocol=v1` and `transport_profile=vless-xhttp-tls-v1`.

### 9.2 Session Ops and Framing

Cover at minimum: `REGISTER`, `READY`, `DATA`, `PROBE`, `PING`/`PONG`, `CLOSE`, `REVOKE`/`ERROR`. Session auth binds Zero-authorized device, network, Gateway audience, expiry, and proof of possession.

`DATA` frames carry version, type, target routing ID, session epoch, length, and WireGuard ciphertext. Source identity comes strictly from the authenticated session—never frame headers. Inter-Gateway forwarding adds trusted source chain, path ID, and hop cap.

Forwarding grants zero application authorization; fine-grained port/protocol ACLs execute post-decryption on One.

Prototype and lock one carrier adaptation in v1:
- XUDP / UDP mode: verify long-lived bidirectional mapping, idle keepalives, peer-initiated return packets, packet boundaries, and session isolation.
- Framed bidirectional stream: length-prefixed multiplexing inside VLESS stream with max frame, backpressure, and queue bounds.

Avoid shipping both framing schemes in v1.

### 9.3 Xray to Gateway Relay Integration

Add a local relay listener on Gateway. Xray forwards the new profile to the relay while sending legacy traffic to local WireGuard.

If Xray forwarding cannot preserve verified device identity, the relay must run independent app-layer auth—never identify Ones via a shared VLESS UUID or loopback source IP.

Enforce per-session TX queue caps, rate/byte quotas, idle TTLs, and max payload; reject/drop on overload rather than buffering unboundedly.

### 9.4 Transport Constraints

- Default to VLESS/XHTTP + TLS on public TCP 443.
- Validate TLS cert and SNI; in Caddy Unix/h2c mode TLS terminates at Caddy over a protected local socket.
- Do not equate XHTTP with QUIC—log and verify actual HTTP version and outer transport.
- Reliable stream carriers can suffer head-of-line blocking; test multi-peer sharing rather than assuming faster than UDP.
- Alternative relay carriers require explicit signed policy opt-in.

## 10. Multi-Gateway Discovery, Attachment, and Negotiation

### 10.1 Gateway Directory

Zero ships a bounded authorized relay directory: stable ID, dedicated address, cert name, region, transport capabilities, admission state, and TTL.

Region, ISP, load, and policy narrow candidates; One probes real VLESS links. Every Gateway must remain directly addressable—never hide behind blind stateless load balancers that lose session location.

Use DNS/GeoDNS only as discovery assistance, never as a per-peer live router.

### 10.2 Primary and Standby Attachments

One holds a primary Gateway session plus a few standbys, multiplexing multiple peers per relay connection.

Primary attachment supports reachability and signaling; data paths are chosen per peer (e.g., A→B LAN, A→C public UDP, A→D G2, A→N G1→G4).

### 10.3 Single-Gateway Path

A and B exchange reachable candidates, pick one shared relay, bring both sessions `READY`, and run end-to-end probes.

If initially attached to different home Gateways, one joins the other's relay or both join a third candidate—no inter-Gateway forwarding needed. Coordinate via deterministic tie-breaker (e.g., sorted device ID) while tolerating temporary asymmetric paths.

## 11. Gateway↔Gateway Multi-Region Relay

### 11.1 Activation Conditions

Used when peers share no reachable Gateway yet their home Gateways allow/reach each other, or when full-path measurement proves dual relay materially faster.

Cap at **at most two Gateways**—avoid arbitrary multi-hop global routing to bound loops, state, and debugging complexity.

### 11.2 Session Directory and Routing

Gateways track local live sessions and exchange remote attachments (network/device, owning Gateway, session epoch, TTL) via an authenticated directory or federation channel.

Zero publishes peering permissions, identities, and topology scope; live disconnect, revocation, and cache expiry happen in the data plane. Cache hits never guarantee delivery—probe to verify.

Inter-Gateway links use separate identities and least-privilege VLESS/TLS multiplexed sessions. Target Gateways validate trusted source context, network, and delivery auth—never trusting self-declared forwarding identity.

Path history, 2-hop cap, session epochs, and expiry prevent loops and stale delivery. During Zero/federation outages, valid grants run until expiry—never extend indefinitely.

### 11.3 Scaling

Build peering on demand or reuse regional backbones rather than forcing full `M×(M-1)/2` meshes by default. Verify bidirectional delivery, reverse initiation, idle recovery, isolation, and queue pressure.

## 12. Path Quality Evaluation and "Optimal" Selection

### 12.1 Layered Filtering

1. Policy filter: valid identity/auth, allowed path type and relay sequence.
2. Reachability filter: both sessions `READY`, live carrier usable.
3. Coarse ranking: single-hop RTT, region, capacity prune candidates.
4. Full-path probing: measure A↔B, A↔G↔B, or A↔Gi↔Gj↔B.
5. Stable selection: smoothed quality + switch cost preserving current path stability.

Normally prefer LAN direct → public direct → single/dual relay, downgrading lossy direct links and allowing dual relay when clearly superior.

### 12.2 Full-Path Probing

Measuring only A→Gateway picks the wrong path:

| Gateway | A↔G RTT | B↔G RTT | Estimated A↔B via G RTT |
|---|---:|---:|---:|
| G1 | 10 ms | 150 ms | 160 ms |
| G2 | 35 ms | 40 ms | 75 ms |
| G3 | 80 ms | 15 ms | 95 ms |

Hop sums only coarse-rank; final choice uses authenticated end-to-end probes forced down the candidate path (including dual relay).

### 12.3 Initial Cost Model

Normalized cost (lower is better):

```text
cost = w_rtt  × normalized(smoothed_rtt)
     + w_loss × normalized(loss_rate)
     + w_jit  × normalized(jitter)
     + w_q    × normalized(queue_delay)
     + path_policy_penalty
     + switch_penalty
```

Never sum raw incompatible units; missing throughput/loss is not zero (lower confidence instead). Start v1 with RTT, loss, and hysteresis. Pick one path per peer in v1 (future per-flow routing must preserve flow stickiness); infer throughput from real traffic rather than continuously flooding candidates.

## 13. Path State Machine and Failure Recovery

Each peer tracks active path, candidates, standbys, network epoch, quality window, and last switch reason:

```mermaid
stateDiagram-v2
    [*] --> Connecting
    Connecting --> Relay: Authorized relay ready & probe passed
    Connecting --> Direct: Direct link ready & probe passed
    Relay --> Direct: Direct quality stably better
    Direct --> Relay: Direct failed or degraded
    Relay --> Relay: Better relay ready / current failed
    Direct --> Connecting: Direct failed & no valid standby
    Relay --> Connecting: No usable relay or direct
    Connecting --> Revoked: Auth revoked or expired
    Relay --> Revoked: Auth revoked or expired
    Direct --> Revoked: Auth revoked or expired
```

Make-before-break: verify the new path before moving TX; accept valid packets on old and new paths during transition, closing revoked paths immediately. Upgrades require sustained quality win + hold window; failovers never wait for upgrade windows. Temporary asymmetric TX paths are fine.

| Event | Action |
|---|---|
| First workload packet | Use ready path; search for better path in background |
| Frequent peer | Pre-warm direct/standby to avoid first-packet relay detour |
| Idle traffic | Never fail solely on silence; use low-frequency probes + session state |
| LAN/public direct drop | Fail over to verified relay; retry direct with backoff |
| Gateway outage | Move to standby relay or direct; refresh attachment |
| Wi-Fi/IP/NIC change | Bump network epoch, drop stale candidates, re-probe |
| Wake from sleep | Check sockets, TTLs, and sessions; rebuild broken carriers |
| Persistent UDP block | Stay on VLESS relay; lower direct retry frequency |
| Revoke / expiry | Close peer and forwarding—never treat as availability failover |

Probe intervals, timeouts, hold windows, margins, and standby counts are versioned policy parameters (no unmeasured millisecond SLAs claimed here).

## 14. Session Stability, MTU, and Packet Ordering

- Switching never rebuilds the overlay interface, alters app IPs, or moves peer public keys.
- One TX path per peer in v1 (accepting on multiple valid paths) to avoid per-packet reordering.
- Do not abuse WireGuard replay window as reliable delivery; drain old queues tightly during switches.
- Control frames may retry; data ciphertext should not undergo unbounded relay retries (avoiding stacked reliability/bufferbloat).
- Pick a conservative overlay MTU accounting for every header layer; verify IPv4, IPv6, large packets, and PMTU—never rely on tiny pings alone.
- TCP survives brief drops via retransmit; UDP, real-time AV, and timeout-sensitive flows require separate validation.

## 15. ACL, Revocation, and Control-Plane Outages

Because direct paths bypass Gateways, fine-grained ACLs must run post-decryption on the receiving One, bound to trusted peer identity and overlay source IP.

Reuse the existing policy consumer (signature ref, digest, generation, expiry, anti-rollback) and pair with real OS firewall or userspace packet filters—saving policy JSON alone is insufficient.

Gateways enforce network, source, target, and relay-scope auth (unable to inspect inner ports/protocols).

Define revocation propagation (push/poll), cache lease, and max enforcement lag. Online revokes apply immediately; offline nodes rely strictly on finite TTLs.

During transient Zero outages, keep using last trusted unexpired configs/directories—never admit new unauthenticated peers or extend expiry infinitely. Separate control-plane failures from data-plane failures.

Keep private keys, device creds, VLESS creds, and TLS keys inside protected runtime state; never log or commit real keys. Use distinct creds between Gateways.

## 16. Scaling for N Ones and M Gateways

Full `N×(N-1)` peers, `N×M` probes, and `M×(M-1)/2` peering must never run continuously at high frequency.

- Zero prunes directories per authorization and candidate scope.
- One tracks active peers, pre-warms frequent peers, and evicts idle state by TTL (never letting cold peers leak onto wide Gateway routes).
- Multiplex primary/standby relay links across peers while isolating end-to-end identities and WG keys.
- Cap probe fanout with jittered intervals, backoff, and cooldowns to avoid reconnect storms.
- Ship summaries and key events to Zero—keep per-probe telemetry local.
- Bound Gateway session directories and queues; separate admission overload from existing-session health.

## 17. Observability and UX

Expose per peer on One: active path, relay sequence, transport profile, RTT, loss, last verified timestamp, last switch reason, and config/policy generation.

Planned path types (not yet CLI output): `direct_lan`, `direct_wan`, `relay_single`, `relay_federated`.

```text
peer B: direct_lan, RTT 2 ms
peer C: direct_wan, RTT 28 ms
peer D: relay_single, G2, VLESS/XHTTP/TLS, RTT 75 ms
peer N: relay_federated, G1 → G4, VLESS/XHTTP/TLS, RTT 110 ms
```

*(Display examples only, not measured numbers.)*

Gateway logs session errors, auth denials, delivery failures, queue drops, peering state, and forwarded bytes. Zero displays registration, reporting, ACK, and path summaries separately with source and timestamp. Avoid high-cardinality peer-pair labels and credential leaks. Users never hand-pick IPs, DNS, or Gateways by default.

## 18. Minimal Scope and Phased Delivery

### P0: Baseline and Protocol Proof
Verify live One↔Gateway signed configs, WG handshakes, bidirectional traffic, MTU, Xray profiles, and versions. Prove bidirectional VLESS/XHTTP relay sessions and lock XUDP vs. framed stream.
Exit: reproducible prototype & protocol decision (local WG Gateway path does not substitute).

### P1: Single-Gateway End-to-End Relay
Multi-peer One + stable loopback entries + relay-only path manager; Gateway auth sessions, routing, reverse delivery, TTLs, and rate limits; versioned Zero end-to-end peer grants & relay profile; Edge Agent runtime adapter; One post-decrypt ACL (mandatory before enabling direct paths).
Exit: bidirectional A↔B WireGuard over VLESS relay with N-node identity isolation.

### P2: LAN Auto-Direct and Fallback
LAN candidate exchange, mDNS assist, auth probes, direct UDP, network-change handling, debounce, and standby relay.
Exit: auto-upgrade on same LAN, fallback on block, clean re-upgrade on recovery, consistent ACLs.

### P3: Multi-Region Single-Gateway Adaptation
Multi-Gateway Zero directory; primary/standby attachments; per-peer shared relay negotiation using full VLESS path quality.
Exit: auto-failover on Gateway loss, independent per-peer relays, proven full-path selection.

### P4: Public Direct
Global IPv6, STUN/ICE, NAT traversal, cross-network recovery (order swappable with P3).
Exit: verified punchable and unpunchable networks, clean relay hold when UDP is blocked.

### P5: Inter-Gateway Relay
Controlled federation, attachment directory, trusted source context, 2-hop cap, full-path probing.
Exit: peers lacking any shared Gateway communicate via G1→G2 (mandatory in initial release if that scenario is required).

### 18.1 Primary Code Entrypoints

| Repo | Current Entrypoint | Required Changes |
|---|---|---|
| One | `overlay/signedconfig/contract.go` | New versioned peer/directory/profile validation, compile & signing |
| One | `overlay/model/config.go` | Multi-peer, stable entries, path policy model |
| One | `overlay/runtime/desktop.go` & OS runtimes | Multi-peer render, incremental apply, path-manager lifecycle |
| One | `overlay/policy`, `overlay/usecase/policy.go` | Reuse policy validation + real enforcement adapters |
| One | New path-manager module | Candidates, auth, direct, relay, probes, state machine |
| Gateway | `internal/gateway/contract.go` | Separate legacy WG profile from transparent relay profile |
| Gateway | New relay module & CLI/service | Sessions, delivery, auth, queues, peering, status API |
| Edge Agent | `internal/config`, `internal/agentproto`, `internal/agentmode` | Role adapters, bindings, capability/status summaries |
| accounts | `internal/overlay/domain.go`, `service.go`, etc. | Multi-Gateway auth, signing contract, directory & updates |

Exact module names and API paths are finalized during implementation.

## 19. Compatibility, Rollout, and Rollback

Because the current One decoder rejects unknown fields, use capability negotiation and a new schema/media type while keeping legacy config generators and golden signing vectors intact. Do not overload the existing v2 policy-ref schema as the mesh contract.

Rollout order: control plane (old + new) → Gateway relay service → Agent adapter → canary One rollout → expand. Isolate new relay entrypoints from legacy Gateway WG paths.

Two rollback modes:
- Data-plane fault: fall back to another direct/relay path under the same One peer identity.
- Feature rollback: issue a valid higher-generation legacy profile from the control plane coordinating teardown—may disrupt active connections (never claim seamless). Never replay expired lower-generation configs.

Record evidence as PR → merge → immutable tag → UAT → live path verification with versions, network conditions, profiles, and timestamps.

## 20. Acceptance Matrix

| Scenario | Must Prove |
|---|---|
| Two Ones on same LAN | Bidirectional overlay IPs; LAN path; test traffic bypasses Gateway |
| N Ones on same LAN | Concurrent isolation; independent peer paths; zero cross-talk |
| mDNS blocked | Control-plane candidates still work; relay fallback available |
| Same public IP, isolated LAN | Does not falsely assume direct; uses verified path |
| Public direct | IPv6 / hole-punch works with full WG workloads |
| All UDP blocked | VLESS relay stays bidirectional; background probes back off |
| LAN drop & recovery | Sustained TCP/HTTP across fallback; record downtime; stable upgrade |
| Multi-region Gateways | Picks by full path, not always nearest Gateway |
| Gateway outage | Detects dead session; standby takes over |
| No shared Gateway | Cross-Gateway relay works (or marked out of scope if phase pending) |
| Reverse traffic after VLESS idle | Both A and B can initiate and receive |
| Wi-Fi/cellular switch & sleep | Epoch bumped, stale paths dropped, new session established |
| ACL parity | Identical allow/deny across direct, single relay, and dual relay |
| Spoofed/unauthorized device | Discovery, session, and delivery denied; no secret leaks |
| Revocation & expiry | Bounded online propagation and offline TTL |
| MTU & large packets | Large packets, IPv4/IPv6, HTTP/throughput pass |
| Relay overload & slow consumer | Bounded queues, observable drops, healthy peers unaffected |
| Transient Zero outage | Valid sessions keep running; stop on expiry |
| Legacy clients & rollback | Old/new coexist; canary never breaks legacy |

Capture RTT p50/p95, loss, controlled throughput, detect/recover times, switch counts, Gateway byte deltas, and CPU/RAM/socket usage under matched conditions. Keep registration, heartbeat, ACK, handshake, relay connect, and real workload acceptance distinct.

## 21. Technical Decisions to Freeze Before Implementation

1. VLESS relay framing: XUDP vs. framed bidirectional stream, and secure Xray↔relay handoff.
2. New signing schema version, capability negotiation, and dynamic directory/candidate APIs.
3. LAN probe auth mechanism, discovery key lifecycle, and candidate privacy scope.
4. Per-OS incremental multi-peer WireGuard updates, loopback socket ownership, and ACL enforcement points.
5. Primary/standby Gateway counts, probe budgets, debounce, and quality thresholds.
6. Gateway federation directory, peering auth, revocation lag, and availability targets.
7. On-demand activation for cold peers without falling back to wide Gateway routes.

## 22. Industry References and Local Source Index

### 22.1 Industry References
- [Tailscale connection types](https://tailscale.com/docs/reference/connection-types): UDP direct and end-to-end WireGuard relaying.
- [Tailscale DERP](https://tailscale.com/docs/reference/derp-servers): ciphertext relay, discovery messages, and home-relay directory.
- [Tailscale magicsock source](https://github.com/tailscale/tailscale/blob/main/wgengine/magicsock/magicsock.go): path management beneath WireGuard.
- [NetBird NAT & relay](https://docs.netbird.io/about-netbird/understanding-nat-and-connectivity): P2P, traversal, and relay layering (uses non-VLESS relay).
- [NetBird multi-relay scaling](https://docs.netbird.io/selfhosted/maintenance/scaling/high-availability): dedicated relay addresses and peer-relay access.
- [Nebula host discovery](https://nebula.defined.net/docs/guides/host-discovery/): reporting local candidates to a directory without requiring mDNS.
- [ZeroTier protocol](https://docs.zerotier.com/protocol/): LAN discovery, background direct upgrades, and relay fallback.
- [Pion ICE](https://github.com/pion/ice): Go ICE implementation option for public candidates.

### 22.2 Local Source and Existing Docs
- [One signed config & compile](https://github.com/ai-workspace-xstream/xconnect-one/blob/8be2be4/overlay/signedconfig/contract.go)
- [One runtime model](https://github.com/ai-workspace-xstream/xconnect-one/blob/8be2be4/overlay/model/config.go)
- [One desktop WireGuard/Xray render](https://github.com/ai-workspace-xstream/xconnect-one/blob/8be2be4/overlay/runtime/desktop.go)
- [One policy consumer](https://github.com/ai-workspace-xstream/xconnect-one/blob/8be2be4/overlay/policy/consumer.go)
- [One policy persistence](https://github.com/ai-workspace-xstream/xconnect-one/blob/8be2be4/overlay/usecase/policy.go)
- [One control-plane routes](https://github.com/ai-workspace-xstream/xconnect-one/blob/8be2be4/overlay/controlplane/routes.go)
- [Gateway signed config & render](https://github.com/ai-workspace-xstream/xconnect-gateway/blob/4a88187/internal/gateway/contract.go)
- [Gateway runtime lifecycle](https://github.com/ai-workspace-xstream/xconnect-gateway/blob/4a88187/cmd/xconnect-gateway/main.go)
- [Gateway README](https://github.com/ai-workspace-xstream/xconnect-gateway/blob/4a88187/README.md)
- [Edge Agent role config](https://github.com/ai-workspace-xstream/xconnect-edge-agent/blob/22913bc/internal/config/config.go)
- [Edge Agent reporting model](https://github.com/ai-workspace-xstream/xconnect-edge-agent/blob/22913bc/internal/agentproto/types.go)
- [Edge Agent runner & isolation](https://github.com/ai-workspace-xstream/xconnect-edge-agent/blob/22913bc/internal/agentmode/runner.go)
- [Zero overlay domain](https://github.com/ai-workspace-services/accounts/blob/3b8369c/internal/overlay/domain.go)
- [Zero overlay service](https://github.com/ai-workspace-services/accounts/blob/3b8369c/internal/overlay/service.go)
- [Existing WireGuard over VLESS architecture doc](https://github.com/ai-workspace-xstream/xconnect-one/blob/8be2be4/docs/architecture/xconnect-zero-wireguard-over-vless.zh-CN.md)

Source links are pinned to the commits listed in Section 3 for traceability. Actual remote for Accounts is `ai-workspace-services/accounts`.
