---
title: 'XConnect Zero Control and Data Plane Architecture: Hybrid Deployment and End-to-End Console Design'
description: Target architecture, responsibility boundaries, Agent Proxy hybrid deployment specs, and follow-up task breakdown centered on xconnect-edge-agent, XConnect-Gateway, XConnect-One, accounts.svc.plus, and console.svc.plus/panel/xconnect-zero.
entity: xconnect-zero
doc_type: reference
lang: en
slug: xconnect-zero-control-data-plane-readme
status: published
tags:
- xconnect
- xconnect-zero
- xconnect-edge-agent
- xconnect-gateway
- xconnect-one
- architecture
- planning
---

# XConnect Zero Control/Data Plane Decoupling, Hybrid Deployment, and End-to-End Console Plan

> [!NOTE]
> This documentation directory represents an **implementation plan (Planning / Target Architecture)** recording the target architecture, responsibility boundaries, interface contracts, and follow-up task breakdown. It does not indicate that the corresponding code or live environments have completed acceptance. All current-state verification baselines are derived from the current implementations in the `xconnect-edge-agent`, `XConnect-Gateway`, `XConnect-One`, `accounts`, and `portal` repositories.

---

## 1. Background and Core Goals

The current XConnect Zero stack has the following cross-repository gaps:

1. **Control-plane and data-plane boundaries are not yet fully closed**: The `XConnect-Gateway` process still directly hosts `accounts.svc.plus` config polling and ACK loops (`syncConfig` / `serveContainer`) and lacks standardized local non-sensitive telemetry output. In `role: gateway` mode, `xconnect-edge-agent` only performs passive file reads and has not taken over Gateway control-plane orchestration or WireGuard/Xray/Relay data-plane collection and reporting.
2. **`XConnect-One` lacks a unified login and Gateway Endpoint selection experience**: The client lacks an `xconnect login` flow integrated with `accounts.svc.plus` authentication and interactive Gateway Endpoint selection, and still carries unsigned dual-track `ConfigContractLegacy` code (`/api/overlay/v1/devices/register` + `/api/overlay/v1/config`).
3. **`accounts.svc.plus` telemetry aggregation and mode-switching APIs are incomplete**: `reportAgentStatus` only updates device `last_seen_at` without persisting path, RTT, traffic, or connected-user information from `OverlayStatus`. Console-facing telemetry aggregation APIs and overlay network mode (`wg_vless_l3` / `wg_udp_l3` / `wg_vless_l2`) dispatch APIs are missing.
4. **`console.svc.plus/panel/xconnect-zero` data panels are awaiting activation**: Four SASE telemetry analysis cards on the overview page (`SASE Traffic Analysis`, `Connected Users`, `Top Private Applications`, `Top Users`) currently show `No data`, and three overlay network mode cards on the configuration management page are disabled because the control-plane dispatch API is not yet wired up.

This plan adopts a **Clean Cut (no backward compatibility required)** principle to complete end-to-end responsibility convergence and feature completion while **preserving the existing Web Console UI structure and interaction layout as much as possible**.

---

## 2. Target Architecture and Responsibility Boundaries

```text
+-----------------------+         +----------------------------------------+
|  console.svc.plus     | <-----> |           accounts.svc.plus            |
|  /panel/xconnect-zero |  BFF    |  - Unified Identity Auth (/api/auth/*) |
|  (preserve UI layout) |         |  - Overlay Control Plane               |
+-----------------------+         |    (/api/overlay/v1/*)                 |
                                  |  - Edge Agent Gateway Control Plane    |
                                  |    & Telemetry Aggregation             |
                                  +----+-----------------------------+-----+
                                       ^                             ^
         Control-plane sync            |                             | User login +
         + telemetry reporting         |                             | device session /
         (/api/agent-server/v1/*       |                             | signed config only
          & /api/overlay/v1/*)         |                             |
                                  +----+---------------+     +-------+-----------+
                                  | xconnect-edge-agent|     |   XConnect-One    |
                                  |  (role: gateway)   |     | (CLI / app-bridge)|
                                  |  - Gateway control |     | - login auth      |
                                  |  - Collect & report|     | - Select GW EP    |
                                  +----+---------------+     | - Local tunnel    |
                                       | Local control/      +---------+---------+
                                       | state contract                |
                                       v                               |
                                  +----+---------------+               |
                                  |  XConnect-Gateway  | <-------------+
                                  | (pure data plane)  |  VLESS/XHTTP + WG /
                                  |  WG + Xray + Relay |  UDP direct / Relay
                                  +--------------------+
```

### Four Rigid Design Principles

1. **Control-plane and data-plane decoupling**:
   - Aside from necessary device session and login authentication, `XConnect-Gateway` and `XConnect-One` are strictly responsible for the network data plane (WireGuard, Xray, Peer Relay) and no longer perform long-lived config polling or direct telemetry reporting.
   - `xconnect-edge-agent` handles the configuration control plane for `XConnect-Gateway` (fetching and verifying `GatewaySignedConfig`, triggering local `apply`, returning ACK) as well as runtime telemetry collection and reporting.
2. **Co-located hybrid deployment spec for Agent Proxy and `XConnect-Gateway`**:
   - Every Agent Proxy node may co-host one `XConnect-Gateway` service with a unique `Gateway ID` and independent domain entry point.
   - Both share the same host proxy engine binary (`xray-core`) and host Ingress (`Caddy` / `Fluxgate` / `HAProxy :443`, routed by domain SNI/Host), but run separate `xray` backend processes, config files, and sockets:
     - **Agent Proxy**: `xray.service` + `/usr/local/etc/xray/config.json` + `/dev/shm/xray.sock` + Stats `127.0.0.1:10086`;
     - **`XConnect-Gateway`**: `xconnect-gateway-xray.service` + `/var/lib/xconnect-gateway/runtime/xray.json` + `/run/xconnect-gateway/xray.sock` + Stats `127.0.0.1:10088` (planned; `10087` is already occupied by Agent Proxy's `xray-tcp.service` — see Sections 3 and 7 of [doc 04](04-ansible-role-decomposition-and-orchestration.md)).
3. **Clean Cut (no backward compatibility required)**:
   - Retire the unsigned legacy `ConfigContractLegacy` (`/api/overlay/v1/devices/register` + `/api/overlay/v1/config`) from `XConnect-One` and `accounts`, along with the embedded standalone control-plane poller inside `XConnect-Gateway`.
4. **Preserve Web Console UI layout**:
   - `https://console.svc.plus/panel/xconnect-zero` retains the existing three tabs (`Zero Overview`, `Node Management`, `Configuration Management`) and all card skeletons, lighting up the 4 SASE telemetry cards, real-time node statuses, and 3 overlay network mode switch cards strictly with live data streams.

---

## 3. Directory Document Index

| Document | Summary |
| :--- | :--- |
| [01-architecture-and-hybrid-deployment.md](01-architecture-and-hybrid-deployment.md) | Control/data plane boundary definitions, `XConnect-Gateway` and `Agent Proxy` hybrid deployment architecture (shared binary / independent domain / independent Xray backend), and `XConnect-One` unified authentication & endpoint selection model |
| [02-wire-contracts-and-apis.md](02-wire-contracts-and-apis.md) | Local contracts and HTTP API specifications between components (Gateway local status/telemetry, `xconnect-edge-agent` reporting & sync, `XConnect-One` login & enrollment, `accounts` aggregation storage, `portal` BFF & UI data bindings) |
| [03-task-breakdown-and-roadmap.md](03-task-breakdown-and-roadmap.md) | **5 modules, 16 concrete dispatchable development tasks** (`Task A1–A4` / `B1–B3` / `C1–C3` / `D1–D3` / `E1–E2`, with recommended branches, files/signatures, and machine-verifiable acceptance criteria) plus **Wave 1–3** cross-repo parallel scheduling matrix |
| [04-ansible-role-decomposition-and-orchestration.md](04-ansible-role-decomposition-and-orchestration.md) | Responsibility boundaries, resource ownership matrix, contract variables, Proxy/Gateway traffic & billing tag specs, composition scenarios, and migration steps for 8 edge-node Ansible roles (`xray-core` / `caddy` / `fluxgate` / `haproxy` / `xconnect-proxy` / `xconnect-gateway` / `xray-exporter` / `xconnect-edge-agent`) based on `ph-xconnect.svc.plus` runtime state |
| [05-three-tier-traffic-split-routing-and-observability.md](05-three-tier-traffic-split-routing-and-observability.md) | Three-tier traffic-split routing plan based on `5+1` node groups (`Free` / `Shared` / `Plus` / `Pro` / `Custom` / `Team`): Tier 1 domestic & LAN `DIRECT` -> Tier 2 `Media-Pool` VPS traffic priority & `MATCH` fallback -> Tier 3 `Pro-EC2-Pool` defined as high-speed traffic with no streaming or download restrictions; `Pro` uses both pools, `Plus` uses only `Media-Pool` with `Pro` nodes hidden; `Custom` dedicated nodes keep whitelist binding with no usage limits. Includes cross-repo design and Grafana traffic-scheduling dashboards |
| [06-implementation-task-breakdown-and-pilot-verification.md](06-implementation-task-breakdown-and-pilot-verification.md) | Live baseline verification on pilot nodes (`jp-xconnect-free-01` / `ph-xconnect` / `jp-xconnect-pro-01`), plus 5-module executable task lists (`A1–A3`, `B1–B2`, `C1–C3`, `D1–D2`, `E1–E3`) for `accounts`, `portal` (GitOps sync & `/panel/gateway`), `xconnect-edge-agent`, `xray-exporter`, `xconnect-app` (auto-push override + zero-impact third-party `vless://`), and `gitops`/`playbooks` |
| [07-dual-bucket-quota-metering-and-smooth-upgrade-plan.md](07-dual-bucket-quota-metering-and-smooth-upgrade-plan.md) | Task breakdown (`DB-1`, `B-1~B-2`, `A-1~A-3`, `P-1`, `G-1`) for dual-bucket quota metering (`Pro`: 30GB high-speed + 50GB VPS traffic; `Plus`: `Media-Pool` only with `Pro` nodes hidden; `Custom`: dedicated whitelist unlimited) and zero-downtime rolling upgrade plan (`Expand -> Shadow -> Verify -> Enforce`) |
| [08-gateway-forwarding-policy-and-self-service-access-control.md](08-gateway-forwarding-policy-and-self-service-access-control.md) | End-to-end plan for the Gateway inter-node forwarding policy enforcer (`XCONNECT_ZERO_FWD` + `iptables-restore --noflush`) and self-service access control policies on `console.svc.plus/panel/xconnect-zero` (including v1/v2 `Accept` negotiation, `accounts` Explain API, and `ph-xconnect.svc.plus` pilot acceptance matrix) |
| [09-xconnect-one-embedded-runtime-libxray-wireguard-go.md](09-xconnect-one-embedded-runtime-libxray-wireguard-go.md) | `XConnect-One` Phase 1 single-binary embedded runtime plan (`--runtime=embedded\|external`: minimal-registration `xray-core` / `libXray` integration, embedded `wireguard-go` UAPI and Level-1 hot restart, Linux/macOS/Windows `NetConfigurator` replacing `wg-quick`) |
| [10-jp-xconnect-02-monolithic-optimization-and-capacity-report.md](10-jp-xconnect-02-monolithic-optimization-and-capacity-report.md) ([PDF](10-jp-xconnect-02-monolithic-optimization-and-capacity-report.pdf) · [Topology](xconnect-core-topology.html)) | **`jp-xconnect-02.svc.plus` monolithic consolidation field report**: five-service core topology, embedded `xray-core` + `stats.Manager` merge, extreme memory tuning for Fluxgate 0.2.1/sysctl/journald/Vector THP, full-cycle 40/500 VU × 30m k6 benchmarks, Little's Law inflection point, and 2C1G AWS Lightsail ROI sizing |
| [11-xconnect-controller-accounts-split-and-persistence-plan.md](11-xconnect-controller-accounts-split-and-persistence-plan.md) | **`xconnect-controller` and `accounts` domain split and state persistence plan**: complete API domain ownership matrix (Overlay V1/Admin/Legacy + Agent-Server), Ed25519 signing keyring persistence and graceful rotation, idempotent One re-join (preserving IP/ACL), dual-form Go self-hosted + JS/TS Cloudflare Worker (Hyperdrive + PostgreSQL) architecture, and 4-phase roadmap |
| [12-fluxgate-443-sni-split-swarm-reality-design-whitepaper.zh.md](12-fluxgate-443-sni-split-swarm-reality-design-whitepaper.md) ([PDF](12-fluxgate-443-sni-split-swarm-reality-design-whitepaper.zh.pdf)) | **Design Whitepaper: FluxGate extension design, port 443 SNI splitting, and REALITY scheduling in swarm mode**. Primary VLESS + RAW + REALITY + Vision and fallback VLESS Encryption + XHTTP + TLS + Vision (via CDN) share port 443; only FluxGate is extended while `Xray-core` stays stock v26.11.9. Proposed draft; includes 2026-12-12 follow-up note (fluxgate PR #19 single-node split, unmerged) | Proposed Draft |

---

## 4. Associated Code Repositories

| Component | GitHub Repository | Core Responsibility |
| :--- | :--- | :--- |
| `xconnect-edge-agent` | `https://github.com/ai-workspace-xstream/xconnect-edge-agent` | Agent Proxy user sync, Gateway config control plane, Gateway/One runtime telemetry collection and reporting |
| `xconnect-gateway` | `https://github.com/ai-workspace-xstream/xconnect-gateway` | Pure data-plane node (WireGuard + independent Xray backend + Peer Relay) and local status export (formerly `XConnect-Gateway`) |
| `xconnect-one` | `https://github.com/shipyard-products/xconnect-one` | Client CLI / `app-bridge`, `accounts.svc.plus` login and Gateway Endpoint selection, local tunnel and path management (transferred from `ai-workspace-xstream/XConnect-One`) |
| `accounts` | `accounts.svc.plus` control-plane backend | Unified user auth, Overlay v1 signed control plane, Edge Agent status ingestion and telemetry persistence/aggregation |
| `portal` | `console.svc.plus/panel/xconnect-zero` | Zero Trust console BFF and frontend pages (lighting up features while preserving existing UI layout) |

For release certificates and Vault paths, see [XConnect Release Signing Certificates and Vault Management Whitepaper](13-xconnect-release-signing-vault-whitepaper.md).

For subscription implementation and acceptance, see [XConnect iOS In-App Purchase and Cross-Channel Subscription Entitlement Whitepaper](14-xconnect-ios-iap-whitepaper.md).
