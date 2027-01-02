---
title: XConnect Adaptive Mesh and Multi-Region VLESS Relay Implementation Tasks
description: 'Date: 2026-10-03. Status: Pending implementation; task registration does not indicate completed development or UAT.'
entity: xconnect
doc_type: reference
lang: en
status: published
date: 2026-10-03
category: reference
tags:
- xconnect
- networking
- architecture
---

# XConnect Adaptive Mesh and Multi-Region VLESS Relay Implementation Tasks

Date: 2026-10-03. Status: Pending implementation; task registration does not indicate completed development or UAT.

Full architecture: [Design Document](../../architecture/xconnect-adaptive-mesh-relay-design.md).
GitHub Project: [XConnect Project #1](https://github.com/orgs/ai-workspace-xstream/projects/1).
Umbrella issue: [[EPIC-MESH] N One Nodes and Multi-Region Gateway Adaptive Network (WireGuard over VLESS Relay)](https://github.com/ai-workspace-xstream/docs/issues/5).

## Delivery Rules

Keep the three product repositories independent; Edge Agent owns node registration and reporting, while One and Gateway retain ownership of device enrollment and the data plane. Use end-to-end WireGuard between One↔One, carrying encrypted packets over VLESS/XHTTP + TLS relay by default.

Every feature ships as PR → merge → immutable release → UAT → live data-plane evidence. Design tasks close on doc review and contract decisions. Unstarted tasks stay in Todo. Because `accounts` disables Issues, control-plane tasks are tracked in `docs` while PRs target `ai-workspace-services/accounts`.

Legacy EPIC-M2's repo-merge plan conflicts with this architecture and is not a mesh prerequisite. Retain old issues historically with a superseding note rather than auto-closing them. Legacy E-3 Gateway HA links into this umbrella; existing INF-8/INF-9 baselines are reused without duplication.

## Phases and Dependencies

P0 Protocol / compatibility → P1 Single relay, ACL & state → P2 LAN adaptive → P3 Multi-region single relay → P4 Public direct → P5 Gateway federation & scale acceptance.

P3 and P4 may swap order per business priority. If initial delivery must cover peers lacking any shared reachable Gateway, P5 is mandatory; otherwise declare that scenario out of scope.

| Task | Phase | Implementation Repo | Prerequisites | GitHub Issue |
|---|---|---|---|---|
| [MESH-01][P0] Validate bidirectional WireGuard over VLESS relay & freeze session protocol | P0 | `ai-workspace-xstream/XConnect-Gateway` | — | [MESH-01](https://github.com/ai-workspace-xstream/xconnect-gateway/issues/20) |
| [MESH-22][P0] Freeze mesh capability negotiation, legacy/new signing contracts & rollback | P0 | `ai-workspace-xstream/docs` | MESH-01 | [MESH-22](https://github.com/ai-workspace-xstream/docs/issues/6) |
| [MESH-02][P1] Zero: issue end-to-end One peer & relay authorization signed configs | P1 | `ai-workspace-services/accounts` | MESH-22 | [MESH-02](https://github.com/ai-workspace-xstream/docs/issues/7) |
| [MESH-03][P1] Multi-peer config & incremental WireGuard apply across platforms | P1 | `ai-workspace-xstream/XConnect-One` | MESH-02 | [MESH-03](https://github.com/ai-workspace-xstream/xconnect-one/issues/43) |
| [MESH-04][P1] Stable loopback entry & VLESS relay path manager | P1 | `ai-workspace-xstream/XConnect-One` | MESH-01, MESH-03 | [MESH-04](https://github.com/ai-workspace-xstream/xconnect-one/issues/44) |
| [MESH-05][P1] Authenticated sessions & transparent One↔One encrypted packet relay | P1 | `ai-workspace-xstream/XConnect-Gateway` | MESH-01, MESH-02 | [MESH-05](https://github.com/ai-workspace-xstream/xconnect-gateway/issues/21) |
| [MESH-06][P1] Relay admission, queue rate limits, revocation & real health | P1 | `ai-workspace-xstream/XConnect-Gateway` | MESH-05 | [MESH-06](https://github.com/ai-workspace-xstream/xconnect-gateway/issues/22) |
| [MESH-07][P1] Post-decryption ACL enforcement & peer revocation | P1 | `ai-workspace-xstream/XConnect-One` | MESH-02, MESH-03 | [MESH-07](https://github.com/ai-workspace-xstream/xconnect-one/issues/45) |
| [MESH-08][P1] Unify Gateway/One enrollment binding, capabilities & real status reporting | P1 | `ai-workspace-xstream/xconnect-edge-agent` | MESH-02, MESH-04, MESH-06 | [MESH-08](https://github.com/ai-workspace-xstream/xconnect-edge-agent/issues/88) |
| [MESH-09][P1] Accept single-Gateway end-to-end relay baseline for N One nodes | P1 | `ai-workspace-xstream/docs` | MESH-04, MESH-06, MESH-07, MESH-08 | [MESH-09](https://github.com/ai-workspace-xstream/docs/issues/8) |
| [MESH-10][P2] Authorized LAN candidate exchange, mDNS assist & authenticated UDP direct | P2 | `ai-workspace-xstream/XConnect-One` | MESH-09 | [MESH-10](https://github.com/ai-workspace-xstream/xconnect-one/issues/46) |
| [MESH-11][P2] Auto LAN/relay switching, debounce & network-change recovery | P2 | `ai-workspace-xstream/XConnect-One` | MESH-10 | [MESH-11](https://github.com/ai-workspace-xstream/xconnect-one/issues/47) |
| [MESH-12][P2] Accept LAN discovery, N-node direct links & fallback | P2 | `ai-workspace-xstream/docs` | MESH-11 | [MESH-12](https://github.com/ai-workspace-xstream/docs/issues/9) |
| [MESH-13][P3] Zero: multi-region relay directory & device attachment updates | P3 | `ai-workspace-services/accounts` | MESH-02, MESH-08 | [MESH-13](https://github.com/ai-workspace-xstream/docs/issues/10) |
| [MESH-14][P3] Per-peer multi-Gateway negotiation & end-to-end path selection | P3 | `ai-workspace-xstream/XConnect-One` | MESH-09, MESH-13 | [MESH-14](https://github.com/ai-workspace-xstream/xconnect-one/issues/48) |
| [MESH-15][P3] Accept multi-region single-relay routing, failover & quality gain | P3 | `ai-workspace-xstream/docs` | MESH-14 | [MESH-15](https://github.com/ai-workspace-xstream/docs/issues/11) |
| [MESH-16][P4] IPv6/STUN/ICE public direct & NAT traversal | P4 | `ai-workspace-xstream/XConnect-One` | MESH-11, MESH-13 | [MESH-16](https://github.com/ai-workspace-xstream/xconnect-one/issues/49) |
| [MESH-17][P4] Accept remote public direct & restricted-network relay fallback | P4 | `ai-workspace-xstream/docs` | MESH-16 | [MESH-17](https://github.com/ai-workspace-xstream/docs/issues/12) |
| [MESH-18][P5] VLESS Gateway federation & max two-hop relay | P5 | `ai-workspace-xstream/XConnect-Gateway` | MESH-06, MESH-13 | [MESH-18](https://github.com/ai-workspace-xstream/xconnect-gateway/issues/23) |
| [MESH-19][P5] Single/dual-relay candidate probing & cross-region adaptation | P5 | `ai-workspace-xstream/XConnect-One` | MESH-14, MESH-18 | [MESH-19](https://github.com/ai-workspace-xstream/xconnect-one/issues/50) |
| [MESH-20][P5] Accept cross-region federated relay without shared Gateway | P5 | `ai-workspace-xstream/docs` | MESH-19 | [MESH-20](https://github.com/ai-workspace-xstream/docs/issues/13) |
| [MESH-21][P3] Aggregate path observability & Zero/App diagnostics contract | P3 | `ai-workspace-xstream/xconnect-edge-agent` | MESH-08, MESH-14 | [MESH-21](https://github.com/ai-workspace-xstream/xconnect-edge-agent/issues/89) |
| [MESH-23][P5] Complete N×M scale, fault injection & phased release acceptance | P5 | `ai-workspace-xstream/docs` | MESH-12, MESH-15, MESH-17, MESH-20, MESH-21 | [MESH-23](https://github.com/ai-workspace-xstream/docs/issues/14) |

## Task Scopes and Acceptance Criteria

### [MESH-01][P0] Validate bidirectional WireGuard over VLESS relay & freeze session protocol

Repo: `ai-workspace-xstream/XConnect-Gateway`.

Scope:
- [ ] Audit existing Xray/XHTTP/TLS/XUDP profile and contrast with Gateway local WireGuard forwarding.
- [ ] Prototype end-to-end ciphertext relay between two Ones, comparing XUDP vs. framed bidirectional stream adaptation, and version one v1 protocol.
- [ ] Define REGISTER/READY/DATA/PROBE/PING/CLOSE, framing, max payload, identity binding, and backpressure.

Acceptance:
- [ ] Prototype evidence for bidirectional initiation, return traffic after idle, and reconnect after transport drop.
- [ ] Proven target-session isolation with zero cross-stream leakage; shared VLESS UUID alone must never identify peers.
- [ ] Record HTTP version, TCP carrier, MTU, and queue pressure; publish protocol decision and versioned schema.

### [MESH-22][P0] Freeze mesh capability negotiation, legacy/new signing contracts & rollback

Repo: `ai-workspace-xstream/docs`.

Scope:
- [ ] Separate existing signed-config v1/v2 from the new mesh schema; never inject unknown fields into strict legacy decoders.
- [ ] Define new profile/media type, client capability negotiation, canonical signing bytes, dynamic candidate updates, and generation rules.
- [ ] Define isolated entrypoints and rollback plan between legacy Gateway WireGuard mode and new transparent relay.

Acceptance:
- [ ] Complete compatibility matrix, signing golden-vector plan, and rollout order for old/new clients and Gateways.
- [ ] Full rollback emits a new valid higher-generation config—no replaying old signatures and no false claims of seamless model switch.
- [ ] Closing evidence defined per phase: PR, immutable release, UAT, and live path evidence.

### [MESH-02][P1] Zero: issue end-to-end One peer & relay authorization signed configs

Repo: `ai-workspace-services/accounts`.

Scope:
- [ ] Extend overlay model and config generator to include One peer device ID, public key, overlay `/32` or `/128`, and policy refs.
- [ ] Emit independent relay descriptor, transport profile, discovery auth binding, network/device/audience, and TTL.
- [ ] Preserve legacy single-Gateway config generation and enrollment/session/ACK identity boundaries.

Acceptance:
- [ ] Two Ones receive matching, signature-verified end-to-end peer configs.
- [ ] Cross-network, expired, tampered, stale-generation, and unknown-schema payloads rejected; legacy clients still receive compatible configs.
- [ ] Control-plane API contract and tests added; zero private keys or VLESS creds leak into Portal/logs.

### [MESH-03][P1] Multi-peer config & incremental WireGuard apply across platforms

Repo: `ai-workspace-xstream/XConnect-One`.

Scope:
- [ ] Extend `signedconfig` Compile, runtime model, and renderer to lift the single-Gateway-peer limit.
- [ ] Bind each One peer to a stable loopback endpoint supporting add, revoke, and hot update.
- [ ] Clarify ownership between exact One `AllowedIPs` and legacy wide Gateway subnet routes to stop misrouting cold peers.

Acceptance:
- [ ] A↔B and A↔C coexist as distinct WireGuard peers with accurate key/address mappings.
- [ ] Adding or updating one peer never rebuilds the overlay interface or drops other active links.
- [ ] Linux/macOS/Windows runtime adapters verified; unsupported platforms report capabilities explicitly.

### [MESH-04][P1] Stable loopback entry & VLESS relay path manager

Repo: `ai-workspace-xstream/XConnect-One`.

Scope:
- [ ] Add per-peer path state and encrypted packet forwarder enabling VLESS relay only in v1.
- [ ] Deliver all return packets for a given peer back to WireGuard through a stable local endpoint; multiplex relay connections while isolating logical sessions.
- [ ] Integrate startup, shutdown, health checks, reconnect, and local status API.

Acceptance:
- [ ] WireGuard endpoint/overlay IP stays unchanged across relay reconnects and path-state updates.
- [ ] Bidirectional initiation and idle recovery pass; zero cross-peer mixing; bounded sockets/queues.
- [ ] Reported path state matches live runtime; diagnostics omit credentials.

### [MESH-05][P1] Authenticated sessions & transparent One↔One encrypted packet relay

Repo: `ai-workspace-xstream/XConnect-Gateway`.

Scope:
- [ ] Add relay service fed by the new Xray profile while keeping legacy profile routed to local WireGuard.
- [ ] Implement device proof-of-possession, short-lived grants, session epoch, target directory, and bidirectional DATA forwarding.
- [ ] Derive source identity strictly from the authenticated session; Gateway never terminates One↔One WireGuard tunnels.

Acceptance:
- [ ] End-to-end A↔B WireGuard traverses VLESS relay with bidirectional initiation.
- [ ] Multi-One session isolation enforced; spoofed sources and unauthorized targets rejected.
- [ ] Legacy Gateway resource access and Agent Proxy configs/entrypoints remain untouched.

### [MESH-06][P1] Relay admission, queue rate limits, revocation & real health

Repo: `ai-workspace-xstream/XConnect-Gateway`.

Scope:
- [ ] Add network/source/target delivery auth, session TTL, revocation, and stale-epoch cleanup on reconnect.
- [ ] Bound queues, max frames, rates, and slow consumers, separating admission overload from existing-session health.
- [ ] Expose protected local status API and forward/reject/drop counters.

Acceptance:
- [ ] Unauthorized, expired, and replayed sessions cannot forward; measurable upper bound on revocation enforcement.
- [ ] Slow consumers and high bursts never cause unbounded buffering or take down healthy peers.
- [ ] Health distinguishes process alive, relay READY, and forwarding capability; metrics exclude creds and high-cardinality peer matrices.

### [MESH-07][P1] Post-decryption ACL enforcement & peer revocation

Repo: `ai-workspace-xstream/XConnect-One`.

Scope:
- [ ] Reuse policy consumer signature ref, digest, generation, and expiry validation.
- [ ] Enforce network/source/destination/protocol/port policies bound to trusted peers after WireGuard decryption.
- [ ] Implement OS enforcement points, default-deny, atomic policy updates, revocation, and offline lease TTL.

Acceptance:
- [ ] Saving policy files never substitutes for enforcement; live data-plane proof for both allow and deny.
- [ ] Tampered, stale-generation, and expired policies rejected; online revocation and offline TTL defined explicitly.
- [ ] ACL baseline passes before opening direct paths; consistent across direct, single relay, and dual relay.

### [MESH-08][P1] Unify Gateway/One enrollment binding, capabilities & real status reporting

Repo: `ai-workspace-xstream/xconnect-edge-agent`.

Scope:
- [ ] Keep One/Gateway data-plane repos independent, reading runtime state over protected local interfaces.
- [ ] Verify agent/node/device/network/role bindings; report real versions, relay capabilities, candidate digests, and path events.
- [ ] Preserve Agent Proxy sync duties; Gateway/One roles never overwrite proxy WireGuard/Xray files; provide desktop/mobile embed adapters.

Acceptance:
- [ ] Self-reported fields cannot escalate bindings; Agent creds cannot mint arbitrary device sessions.
- [ ] Health reporting stops substituting config-sync timestamp for data-plane liveness.
- [ ] Heartbeat, config ACK, session READY, and end-to-end health observable independently; keys stay inside role runtimes.

### [MESH-09][P1] Accept single-Gateway end-to-end relay baseline for N One nodes

Repo: `ai-workspace-xstream/docs`.

Scope:
- [ ] Build repeatable multi-One UAT topology, version manifest, and bidirectional workload tests.
- [ ] Cover bidirectional initiation, idle, reconnect, ACL, MTU, concurrency isolation, and legacy coexistence.

Acceptance:
- [ ] Prove end-to-end WG peers are One public keys and Gateway only forwards inner ciphertext.
- [ ] Record RTT p50/p95, throughput, recovery time, resource use, and Gateway relayed bytes.
- [ ] Every component supplies PR/release/UAT evidence; ACK or handshake alone cannot close this task.

### [MESH-10][P2] Authorized LAN candidate exchange, mDNS assist & authenticated UDP direct

Repo: `ai-workspace-xstream/XConnect-One`.

Scope:
- [ ] Gather allowed physical-interface candidates, exchange via Zero-authorized visibility scope, using mDNS only as supplement.
- [ ] Separate discovery creds bound to device, network, and WG pubkey; validate bidirectional reachability on real sockets with nonce/epoch.
- [ ] Support IPv4 and properly scoped IPv6 LAN candidates, filtering loopback/overlay/irrelevant NICs.

Acceptance:
- [ ] Two or more Ones on the same LAN auto-establish direct encrypted paths.
- [ ] Same egress, same subnet, spoofed mDNS, or AP isolation never falsely verify identity or directness.
- [ ] Control-plane candidates still work without multicast; unauthorized nodes rejected and probes rate-limited.

### [MESH-11][P2] Auto LAN/relay switching, debounce & network-change recovery

Repo: `ai-workspace-xstream/XConnect-One`.

Scope:
- [ ] Establish and verify the new path before shifting TX (make-before-break), accepting packets on valid old/new paths.
- [ ] Add smoothed quality, stabilization window, minimum hold, failback, backoff, and standby relay.
- [ ] Advance network epoch on Wi-Fi, IP, NIC, or sleep/wake changes; never fail idle sessions blindly.

Acceptance:
- [ ] Blocking LAN auto-falls back to VLESS and stably upgrades on recovery; record sustained TCP/HTTP interruption distribution.
- [ ] Never alters WG peer/IP or requires simultaneous switching; asymmetric temporary paths keep working.
- [ ] Zero stale candidate/socket leaks on network change; jitter never causes flapping.

### [MESH-12][P2] Accept LAN discovery, N-node direct links & fallback

Repo: `ai-workspace-xstream/docs`.

Scope:
- [ ] Test multi-peer same-LAN, blocked mDNS, host firewalls, AP/VLAN isolation, and link recovery.
- [ ] Verify live path, policy parity, sustained workloads, and drop in Gateway bytes.

Acceptance:
- [ ] Direct path carries test workloads with clear reduction in Gateway relayed bytes.
- [ ] Reproducible LAN-block and recovery including large packets and bidirectional traffic.
- [ ] Record detect/recover latency and switch counts; small-packet ping alone is insufficient.

### [MESH-13][P3] Zero: multi-region relay directory & device attachment updates

Repo: `ai-workspace-services/accounts`.

Scope:
- [ ] Extend single-network/single-Gateway model to publish authorized finite candidates with addresses, TLS/profiles, regions, and admission state.
- [ ] Bind primary/backup relay sessions, epochs, and TTLs with authenticated dynamic updates.
- [ ] Separate config signatures, candidate TTLs, and attachment leases so caches never widen privilege.

Acceptance:
- [ ] One network uses multiple authorized Gateways; directories isolate cleanly across networks.
- [ ] Expired candidates/attachments and session updates propagate; legacy clients still receive legacy configs.
- [ ] Distinct Gateways remain explicitly addressable without blind stateless LB.

### [MESH-14][P3] Per-peer multi-Gateway negotiation & end-to-end path selection

Repo: `ai-workspace-xstream/XConnect-One`.

Scope:
- [ ] Separate primary home Gateway from per-peer workload relay; maintain few standbys and multiplexed connections.
- [ ] Negotiate mutually reachable relays and measure full A↔G↔B RTT/loss over real VLESS links.
- [ ] Implement candidate pruning, normalized cost/quality ranking, confidence, and switch debouncing.

Acceptance:
- [ ] A→B and A→C select distinct relays; peers on different home relays coordinate a shared relay.
- [ ] Picks the better full path even when the nearest Gateway yields worse end-to-end quality.
- [ ] Failed Gateway switches automatically to verified standby without flapping on recovery.

### [MESH-15][P3] Accept multi-region single-relay routing, failover & quality gain

Repo: `ai-workspace-xstream/docs`.

Scope:
- [ ] Prepare at least two regions with diverging single-hop vs. full-path latency.
- [ ] Inject Gateway disconnect, slow forwarding, congestion, and directory churn; log real VLESS paths.

Acceptance:
- [ ] Proves full-path selection rather than geographic distance or single-hop RTT.
- [ ] Distinct peers route independently; home Gateway and workload relay may differ.
- [ ] Failover, recovery debounce, ACLs, and sustained traffic pass with versioned quantitative evidence.

### [MESH-16][P4] IPv6/STUN/ICE public direct & NAT traversal

Repo: `ai-workspace-xstream/XConnect-One`.

Scope:
- [ ] Add global IPv6, public-mapped candidates, and authenticated signaling; evaluate Pion ICE dependency boundary.
- [ ] Validate NAT traversal while retaining VLESS relay; STUN success alone never proves direct connectivity.
- [ ] Record capabilities and live paths; re-gather/re-verify after cellular/egress changes.

Acceptance:
- [ ] Direct end-to-end WG works across IPv6 and punchable IPv4 NATs.
- [ ] Symmetric/restricted NAT, CGNAT, and UDP blocks fall back reliably without promising universal traversal.
- [ ] Public candidate identity binding, replay defense, and policy limits verified.

### [MESH-17][P4] Accept remote public direct & restricted-network relay fallback

Repo: `ai-workspace-xstream/docs`.

Scope:
- [ ] Cover IPv6, punchable IPv4, restricted NAT, cellular, and UDP-blocked egress.
- [ ] Compare real workload quality, MTU, and switch behavior across direct vs. VLESS relay.

Acceptance:
- [ ] Record candidates, live paths, and success/unsupported reasons per network type.
- [ ] UDP-blocked networks stay bidirectional; direct probes back off without hurting relay.
- [ ] Evidence for sustained TCP/HTTP, bidirectional UDP, ACLs, and network transitions.

### [MESH-18][P5] VLESS Gateway federation & max two-hop relay

Repo: `ai-workspace-xstream/XConnect-Gateway`.

Scope:
- [ ] Add authorized Gateway identity, dedicated VLESS/TLS peering, trusted source context, and remote attachment directory.
- [ ] Implement G1→G2 ciphertext forwarding, reverse delivery, session epochs, TTLs, and hop/path caps.
- [ ] On-demand or pooled regional backbones with rate limits, backpressure, stale-directory eviction, and revocation.

Acceptance:
- [ ] When A reaches only G1 and B reaches only G2, authorized peering carries bidirectional WG traffic.
- [ ] Spoofed sources, cross-network, stale attachments, loops, and third-hop Gateways rejected.
- [ ] Idle return, peering reconnect, and slow-consumer pressure pass; inner WG never decrypted on Gateways.

### [MESH-19][P5] Single/dual-relay candidate probing & cross-region adaptation

Repo: `ai-workspace-xstream/XConnect-One`.

Scope:
- [ ] Add Gi→Gj candidates probed along real A↔Gi↔Gj↔B paths.
- [ ] Pick dual relay when no shared Gateway exists; allow stable upgrade if materially faster.
- [ ] Share per-peer state machine and security leases with direct and single relay.

Acceptance:
- [ ] Nodes lacking a shared relay auto-establish a two-Gateway path.
- [ ] Measures actual full paths rather than guessing from each node's nearest Gateway.
- [ ] Failed paths try allowed backups; reports unavailable cleanly if all Gateways are unreachable.

### [MESH-20][P5] Accept cross-region federated relay without shared Gateway

Repo: `ai-workspace-xstream/docs`.

Scope:
- [ ] Build restricted topologies isolating Gateway reachability; test both permitted and broken peering.
- [ ] Verify end-to-end identity, ACLs, revocation, MTU, initiation, and sustained traffic.

Acceptance:
- [ ] Truly traverses G1→G2 when no shared relay exists, adapting back once single relay/direct returns.
- [ ] Peering faults are diagnosable and fall back; online Gateways never substitute for A↔B reachability.
- [ ] Complete evidence for hop/loop limits, queue pressure, and network isolation.

### [MESH-21][P3] Aggregate path observability & Zero/App diagnostics contract

Repo: `ai-workspace-xstream/xconnect-edge-agent`.

Scope:
- [ ] Report `direct_lan`/`direct_wan`/`relay_single`/`relay_federated` summaries, profiles, RTT, and switch reasons.
- [ ] Version local/control-plane diagnostic contracts clarifying Portal/App read/display duties without holding private keys.
- [ ] Separate registration, heartbeat, ACK, READY, and end-to-end health; curb high cardinality and sensitive logs.

Acceptance:
- [ ] Users see the active path and real failure reason without picking IPs/Gateways manually.
- [ ] Counters match real traffic with timestamps and sources; unknown quality never renders as zero.
- [ ] Delivers contract and local diagnostics for Portal/App with zero credentials in logs/metrics.

### [MESH-23][P5] Complete N×M scale, fault injection & phased release acceptance

Repo: `ai-workspace-xstream/docs`.

Scope:
- [ ] Parameterized N-One, M-Gateway load and fault injection maintaining state strictly for active peers.
- [ ] Validate candidate pruning, connection pooling, probe backoff, jittered reconnect, and CPU/RAM/socket/queue caps.
- [ ] Archive immutable versions, UAT conditions, ACL/MTU/recovery/throughput matrices, and rollback drills per phase.

Acceptance:
- [ ] Never runs continuous high-frequency N×N peers / N×M probes / M×M peering sweeps.
- [ ] Security TTLs and resource caps hold during Zero outage, batch Gateway loss, and slow consumers.
- [ ] Every phase records p50/p95, loss, recovery time, and live paths; uncovered cases explicitly listed.
