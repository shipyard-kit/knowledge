---
title: Target Architecture, Control/Data Plane Boundaries, and Agent Proxy Hybrid Deployment Spec
description: Defines the boundaries across XConnect-Gateway, xconnect-edge-agent, XConnect-One, accounts.svc.plus, and console.svc.plus, plus the technical specification for co-located XConnect-Gateway and Agent Proxy deployment (shared proxy engine, distinct domains, separate Xray backends).
entity: xconnect-zero
doc_type: architecture
lang: en
slug: xconnect-zero-architecture-and-hybrid-deployment
status: published
tags:
- xconnect-zero
- hybrid-deployment
- xray
- architecture
---

# Target Architecture, Control/Data Plane Boundaries, and Agent Proxy Hybrid Deployment Spec

## 1. Five-Component Responsibility Matrix (Control Plane vs. Data Plane)

> Design principle: **Keep only the minimal necessary closed loop in the data plane and authentication layers; consolidate all long-lived control-plane governance, configuration convergence, and observability collection into `xconnect-edge-agent` and `accounts.svc.plus`.**

| Component | Plane | Responsibilities | Explicitly Out of Scope (Offloaded) |
| :--- | :--- | :--- | :--- |
| **`XConnect-Gateway`** | **Pure Network Data Plane** | 1. Executes local WireGuard (`wg-quick` / `wg syncconf` + route reconciliation)<br>2. Runs an independent `xray` backend for VLESS/XHTTP inbound to WireGuard/Relay forwarding<br>3. Runs Peer Relay (`127.0.0.1:51821`)<br>4. Exposes local non-sensitive state and traffic telemetry (scraped by `xconnect-edge-agent`)<br>5. Provides local `init` (key generation) and `apply` (applying signed config delivered by the Agent) | No longer runs a standalone long-lived control-plane polling loop (`serveContainer` / timer); does not push telemetry directly to `accounts.svc.plus`; never writes or overwrites Agent Proxy's Xray config |
| **`xconnect-edge-agent`** | **Edge Control Plane & Collector Agent** | 1. **Gateway control plane**: talks to `accounts.svc.plus`, fetches and verifies `GatewaySignedConfig` (Ed25519), drives local `XConnect-Gateway` `apply`, and returns config ACK<br>2. **Data-plane collection & reporting**: collects runtime state and non-sensitive traffic metrics from Gateway (WireGuard / Xray / Relay) and One (`overlay-status.json`), reporting to `accounts.svc.plus` and optional OTLP<br>3. **Agent Proxy sync (when co-located)**: independently maintains `agent-proxy`'s user allowlist and public Xray config | Never touches WireGuard private keys or user device private keys; does not forward tunnel packets directly; does not override client path-selection authority |
| **`XConnect-One`** | **Client Data Plane + Unified Login** | 1. **Unified login & endpoint selection**: uses `xconnect login` against `accounts.svc.plus` auth, fetches and selects an available Gateway Endpoint, and obtains `DeviceCredential` + `EnrollmentToken`<br>2. **Tunnel data plane**: fetches and verifies `SignedConfig v2`, runs local Xray client, WireGuard, and `path-manager` (`direct-lan` / `relay` switching)<br>3. Writes local non-sensitive `overlay-status.json` | Retires unsigned `ConfigContractLegacy`; never stores account passwords or temporary invite codes in persistent plaintext state or logs |
| **`accounts.svc.plus`** | **Authoritative Control Plane & Identity Hub** | 1. Unified user authentication (`/api/auth/login`, MFA, OAuth)<br>2. Overlay v1 signed-config issuance, key rotation, device credential lifecycle, and connection-mode persistence<br>3. Ingests `xconnect-edge-agent` reports, persists telemetry, and serves aggregated queries to Portal | Does not forward data-plane packets; never stores device WireGuard private keys |
| **`console.svc.plus`** | **Management Console (BFF + UI)** | 1. Proxies session requests to `accounts.svc.plus` via `/api/xconnect-zero/[...segments]` BFF<br>2. Preserves existing UI layout to display overview, SASE traffic analysis, connected users, nodes, and connection-mode controls | Never connects directly to the database; never bypasses `accounts.svc.plus` auth; never holds device credentials or private keys in the browser |

---

## 2. `XConnect-Gateway` and `Agent Proxy` Hybrid Deployment Architecture

To make full use of existing edge node capacity and reuse mature ingress and proxy engines, `XConnect-Gateway` supports two deployment shapes:
- **Standalone Gateway**: A dedicated host or container runs only `XConnect-Gateway` + `xconnect-edge-agent (role: gateway)`.
- **Hybrid (Co-located with Agent Proxy)**: One `XConnect-Gateway` service runs alongside an existing `Agent Proxy` node on the same host.

### 2.1 Three Rigid Constraints for Hybrid Deployment

1. **Each Agent Proxy node may co-host one `XConnect-Gateway` service with a unique `Gateway ID` and independent domain**:
   - For example, if a Japan node serves Agent Proxy at `jp-xhttp.svc.plus`, the co-located `XConnect-Gateway` gets a globally unique `gateway_id` (e.g., `gw-jp-01`) and its own Gateway domain (e.g., `gw-jp-01.svc.plus`, written into `network.transport_server_name` and `network.gateway_endpoint_host`).
2. **Shared proxy engine binary, distinct domain entrypoints, completely separate Xray backends**:
   - **Shared host proxy engine**: Reuses the host's installed `xray` (`xray-core`) binary and host Ingress (`Caddy` / `Fluxgate` / `HAProxy`).
   - **Distinct domain entrypoints**: The host Ingress splits traffic on public port `443` by SNI / HTTP Host:
     - `jp-xhttp.svc.plus` (Agent Proxy domain) → routes to the Agent Proxy Xray backend;
     - `gw-jp-01.svc.plus` (unique Gateway domain) → routes to the `XConnect-Gateway` Xray backend.
   - **Independent Xray backend processes and configs**: Merging `XConnect-Gateway`'s VLESS/XHTTP inbound or WireGuard outbound into Agent Proxy's `/usr/local/etc/xray/config.json` is **strictly prohibited**. The two backends must stay fully isolated in process, config file, listening socket, Stats port, and restart boundary:

| Dimension | Agent Proxy Backend (Existing) | `XConnect-Gateway` Backend (Added in Hybrid) |
| :--- | :--- | :--- |
| **Entry domain** | Public node proxy domain (e.g., `jp-xhttp.svc.plus`) | Unique Gateway domain (e.g., `gw-jp-01.svc.plus`) |
| **Host Ingress split** | `Caddy` / `Fluxgate` / `HAProxy` (`:443`) routed by Host/SNI | Same host Ingress (`:443`) routed by dedicated Gateway Host/SNI |
| **Xray engine binary** | Host `/usr/local/bin/xray` (shared engine version) | Same `/usr/local/bin/xray` binary (separate systemd/child process) |
| **Systemd unit** | `xray.service` / `xray-tcp.service` | `xconnect-gateway-xray.service` |
| **Config path** | `/usr/local/etc/xray/config.json` (and `tcp.json`) | `/var/lib/xconnect-gateway/runtime/xray.json` |
| **Listen socket / port** | `/dev/shm/xray.sock` (XHTTP) and/or TCP port | `/run/xconnect-gateway/xray.sock` (`caddy-unix-h2c` mode) or separate port |
| **Xray Stats API** | `127.0.0.1:10086` (Agent Proxy user stats only) | Separate local address such as `127.0.0.1:10087` (Gateway traffic stats only, avoiding collision) |
| **Outbound target** | Public `freedom` / `blackhole` | `127.0.0.1:51820` (WireGuard `xconzero0`) and `127.0.0.1:51821` (Peer Relay) |
| **Config ownership** | `xconnect-edge-agent` (`agent-proxy` syncer) | `xconnect-edge-agent` (`gateway` controller) → `xconnect-gateway apply` |

### 2.2 Hybrid Deployment Traffic and Control Topology

```mermaid
flowchart LR
    subgraph Clients["Clients"]
        ProxyClient["Agent Proxy Client<br/>(Xray Client)"]
        OneClient["XConnect-One<br/>(Selects Gateway EP after accounts.svc.plus login)"]
    end

    subgraph Host["Co-located Hybrid Node (Agent Proxy + XConnect-Gateway)"]
        Ingress["Host Ingress (Caddy / Fluxgate / HAProxy :443)<br/>Routed by SNI/Host"]

        subgraph ProxyBackend["Agent Proxy Independent Backend"]
            XrayProxy["xray.service (xray-core)<br/>/dev/shm/xray.sock<br/>/usr/local/etc/xray/config.json<br/>Stats: 127.0.0.1:10086"]
            InternetOut1["Public Egress (freedom)"]
        end

        subgraph GatewayBackend["XConnect-Gateway Independent Backend (Pure Data Plane)"]
            XrayGW["xconnect-gateway-xray.service (xray-core)<br/>/run/xconnect-gateway/xray.sock<br/>/var/lib/xconnect-gateway/runtime/xray.json<br/>Stats: 127.0.0.1:10087"]
            WG["WireGuard (xconzero0 :51820)"]
            Relay["Peer Relay (:51821)"]
            GWState["runtime/overlay-status.json<br/>runtime/gateway-telemetry.json"]
        end

        subgraph EdgeAgent["xconnect-edge-agent Control & Collection Plane"]
            ProxyCtrl["Agent Proxy Syncer<br/>(users SSE + config.json)"]
            GWCtrl["Gateway Controller<br/>(GatewaySignedConfig + apply + ACK)"]
            Collector["Unified Collector & Status Reporter<br/>(/api/agent-server/v1/status)"]
        end
    end

    Accounts["accounts.svc.plus<br/>Control Plane & Identity Hub"]
    Console["console.svc.plus<br/>/panel/xconnect-zero"]

    ProxyClient -- "SNI: jp-xhttp.svc.plus" --> Ingress
    OneClient -- "SNI: gw-jp-01.svc.plus<br/>(VLESS/XHTTP)" --> Ingress
    OneClient -. "wg_udp_l3 direct mode (:51820)" .-> WG

    Ingress -- "Host = jp-xhttp.svc.plus" --> XrayProxy --> InternetOut1
    Ingress -- "Host = gw-jp-01.svc.plus" --> XrayGW
    XrayGW --> WG
    XrayGW --> Relay

    ProxyCtrl -- "writes config.json & reloads" --> XrayProxy
    GWCtrl -- "pushes signed-config & runs apply" --> GatewayBackend
    GWState -- "read-only scrape (<=256KiB non-symlink)" --> Collector
    WG -. "wg show dump" .-> Collector
    XrayGW -. "Stats 10087" .-> Collector

    Accounts <-- "Control-plane sync + telemetry" --> EdgeAgent
    Accounts <-- "auth login + gateways + enroll + SignedConfig" --> OneClient
    Console <-- "BFF (/api/xconnect-zero/*)" --> Accounts
```

### 2.3 How `xconnect-edge-agent` Runs in Hybrid Mode

Currently `xconnect-edge-agent/internal/agentmode/runner.go` checks a single `agent.role` to decide whether to skip Xray sync (`agentOwnsXraySync` is true only for `agent-proxy`). To support hybrid deployment without coupling the two backends, two compatible execution modes are planned (both keeping internal logic fully decoupled):

1. **Process-isolated mode (recommended baseline)**: Run two separate `xconnect-edge-agent` systemd units on the same host:
   - `xconnect-edge-agent.service` (`role: agent-proxy`, manages the public Proxy Xray backend);
   - `xconnect-edge-agent-gateway.service` (`role: gateway`, uses separate config `/etc/xconnect-edge-agent/gateway.yaml` and a Gateway-specific `id`/`nodeId`/`gateway_id`, handling local `XConnect-Gateway` control plane and telemetry reporting).
2. **Single-process multi-profile mode (optional enhancement)**: Allow the `xconnect-edge-agent` config to declare both `agent` (`agent-proxy`) and an optional `gateway` block (or `profiles[]`), running two independent `runner` goroutines with zero shared state files inside one Go process to further reduce resident process count and RAM footprint on edge nodes.

> Regardless of single-process multi-profile or dual systemd units, **Agent Proxy and `XConnect-Gateway` must carry separate authentication and scopes in `accounts.svc.plus`**: Agent Proxy uses proxy node credentials to sync subscribed users, while `XConnect-Gateway` uses its unique `gateway_id` bound to its network and signed-config contract—permissions are never mixed.

---

## 3. `XConnect-One` Unified Authentication and Gateway Selection Model

### 3.1 Unified Auth Entrypoint (Clean Cut Retiring Legacy Dual-Track)

- **User-plane auth**: `XConnect-One` adds `xconnect login`, integrating directly with `accounts.svc.plus`'s existing authentication stack:
  - Terminal credential login (`POST /api/auth/login`): email/username + password (via `--password-stdin` or interactive hidden prompt) plus MFA TOTP;
  - Browser OAuth login (`GET /api/auth/oauth/login/:provider` + local loopback callback + `POST /api/auth/token/exchange`).
- **Device-plane credentials**: After signing in and choosing a Gateway Endpoint, call `POST /api/overlay/v1/devices/enroll` (or keep invite-based `join-tokens/exchange` for headless automation) to obtain `DeviceCredential` (`xdc_...`) and short-lived `EnrollmentToken` (`xenr_...`).
- **Retire Legacy completely**: Remove unsigned `RegisterDevice` (`/devices/register`) and `GetConfig` (`/config`) from `XConnect-One/overlay/controlplane/client.go`, delete the `ConfigContractLegacy` enum, and verify every device config via Ed25519 signatures issued by `accounts.svc.plus` (`SignedConfig v2`).

### 3.2 User Journey for Selecting a Gateway Endpoint

```text
User runs xconnect login
  │
  ├─► 1. Authenticate with accounts.svc.plus (password+MFA or --web OAuth)
  │      └─► Persist User Access Token (Keychain / 0600 file)
  │
  ├─► 2. Call GET /api/overlay/v1/gateways
  │      └─► Display available Gateways:
  │          [1] gw-jp-01 · net_prod_jp · gw-jp-01.svc.plus:443 · wg_vless_l3 · online (RTT 28ms)
  │          [2] gw-tw-01 · net_uat    · tw-xconnect.svc.plus:443 · wg_vless_l3 · online (RTT 42ms)
  │
  ├─► 3. User selects interactively (or passes --gateway-id / --endpoint / --network-id)
  │      └─► Generate local WireGuard keypair, call POST /api/overlay/v1/devices/enroll
  │      └─► Receive DeviceCredential + EnrollmentToken + SigningKeys
  │
  └─► 4. xconnect up / sync --watch
         └─► Fetch SignedConfig v2 + PolicyArtifact
         └─► Start local Xray client + WireGuard + path-manager (connecting to selected Gateway)
```
