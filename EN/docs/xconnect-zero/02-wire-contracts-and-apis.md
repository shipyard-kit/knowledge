---
title: End-to-End Wire Contracts, Data Models, and Console Alignment Specification
description: Details wire contracts, field definitions, and security validation boundaries across XConnect-Gateway, xconnect-edge-agent, XConnect-One, accounts.svc.plus, and console.svc.plus/panel/xconnect-zero.
entity: xconnect-zero
doc_type: reference
lang: en
slug: xconnect-zero-wire-contracts-and-apis
status: published
tags:
- xconnect-zero
- api-contract
- telemetry
- accounts
- portal
---

# End-to-End Wire Contracts, Data Models, and Console Alignment Specification

## 1. `XConnect-Gateway` ↔ `xconnect-edge-agent` Local Contracts

### 1.1 Local Config Apply Contract (Control-Plane Dispatch)

`xconnect-edge-agent` (`role: gateway`) fetches `GatewaySignedConfig` from `accounts.svc.plus`, verifies the Ed25519 signature and monotonic `generation`, writes it to disk, and triggers pure data-plane application on `XConnect-Gateway`:

- **Staged file** (`0700` dir / `0600` file): `<gateway-state-dir>/runtime/signed-config.json`
- **Local apply command**:
  ```bash
  xconnect-gateway apply \
    --state-dir /var/lib/xconnect-gateway \
    --config /var/lib/xconnect-gateway/runtime/signed-config.json \
    --frontend caddy-unix-h2c \
    --listen-socket /run/xconnect-gateway/xray.sock
  ```
- **Core behavior (isolated from Agent Proxy's Xray backend)**:
  1. Parses `GatewaySignedConfig.connection_mode` (`wg_vless_l3` / `wg_udp_l3` / `wg_vless_l2`):
     - `wg_vless_l3`: Renders isolated `/var/lib/xconnect-gateway/runtime/xray.json` (sharing the host `xray-core` binary under separate unit `xconnect-gateway-xray.service`, listening on `/run/xconnect-gateway/xray.sock` or a dedicated TLS port with its own Stats API e.g. `127.0.0.1:10087`) + WireGuard `xconzero0` + Peer Relay.
     - `wg_udp_l3`: Applies WireGuard `xconzero0` public UDP `listen_port` and peer configs for direct connectivity; keeps or stops the Xray VLESS inbound as needed.
     - `wg_vless_l2`: Reserves field validation and capability flags for Linux L2/TAP bridging.
  2. Runs `xray run -test -config <gateway-xray.json>` and, on pass, restarts/reloads only `xconnect-gateway-xray.service` (**never touching Agent Proxy's `xray.service` or `/usr/local/etc/xray/config.json`**).
  3. Performs lossless `wg syncconf` and route reconciliation (`reconcileWireGuardRoutes`) for WireGuard.
  4. Returns structured exit status and applied digest (`config_id`, `generation`, `xray_config_sha256`), which `xconnect-edge-agent` uses to send an ACK to `accounts.svc.plus`.

### 1.2 Local Non-Sensitive Telemetry Export Contract (Collection & Reporting)

`XConnect-Gateway` periodically (e.g., every 10s, atomic `.tmp` → `rename`, mode `0640`/`0600`) emits two read-only JSON files **strictly free of private keys and bearer credentials** (also triggerable on demand via `xconnect-gateway status --json`):

1. **`<gateway-state-dir>/runtime/overlay-status.json`** (aligned with `xconnect-edge-agent/internal/agentproto.OverlayStatus`):
   ```json
   {
     "network_id": "net_prod_jp",
     "device_id": "gw-jp-01",
     "role": "gateway",
     "capabilities": ["wg_vless_l3", "gateway-relay-v1", "caddy-unix-h2c"],
     "healthy": true,
     "updated_at": "2026-11-17T12:30:00Z",
     "expires_at": "2026-11-17T12:31:00Z",
     "paths": [
       {
         "device_id": "one-macbook-01",
         "path": "vless-xhttp",
         "endpoint": "203.0.113.10:54321",
         "rtt_ms": 28,
         "sent_packets": 14200,
         "received_packets": 18950,
         "reason": "handshake_recent"
       }
     ]
   }
   ```
   > Note: Widen the `path` enum validation in `xconnect-edge-agent`'s `readOverlayStatus` to allow `direct-lan`, `relay`, `vless-xhttp`, and `wg-udp`.

2. **`<gateway-state-dir>/runtime/gateway-telemetry.json`** (aggregated by `xconnect-edge-agent` for SASE and connection analytics):
   ```json
   {
     "schema_version": 1,
     "network_id": "net_prod_jp",
     "gateway_id": "gw-jp-01",
     "endpoint_host": "gw-jp-01.svc.plus",
     "connection_mode": "wg_vless_l3",
     "applied_config_id": "cfg_...",
     "applied_generation": 12,
     "wireguard_running": true,
     "xray_running": true,
     "relay_running": true,
     "relay_active_sessions": 4,
     "sampled_at": "2026-11-17T12:30:00Z",
     "expires_at": "2026-11-17T12:31:00Z",
     "traffic": {
       "rx_bytes_total": 1073741824,
       "tx_bytes_total": 2147483648,
       "internet_rx_bytes": 600000000,
       "internet_tx_bytes": 1200000000,
       "private_rx_bytes": 473741824,
       "private_tx_bytes": 947483648
     },
     "peers": [
       {
         "device_id": "one-macbook-01",
         "wireguard_address": "10.77.0.10/32",
         "connected": true,
         "path": "vless-xhttp",
         "latest_handshake_at": "2026-11-17T12:29:48Z",
         "rx_bytes": 52428800,
         "tx_bytes": 104857600,
         "rtt_ms": 28
       }
     ],
     "top_apps": [
       { "app": "ssh (tcp/22)", "rx_bytes": 10485760, "tx_bytes": 20971520, "connections": 3 },
       { "app": "https (tcp/443)", "rx_bytes": 512000000, "tx_bytes": 1024000000, "connections": 42 }
     ]
   }
   ```
   - `xconnect-edge-agent` enforces existing security boundaries: reads only **absolute paths, non-symlinks, regular files bounded in size (e.g., 256 KiB)**, unmarshals strictly into typed allowlisted structs, validates `NetworkID`, `GatewayID/NodeID`, and unexpired `ExpiresAt`, and discards unknown fields.

---

## 2. `xconnect-edge-agent` → `accounts.svc.plus` Reporting and Control Contracts

### 2.1 Gateway Status & Telemetry Report (`POST /api/agent-server/v1/status`)

Extend `agentproto.StatusReport` (defined in lockstep in both `xconnect-edge-agent` and `accounts`):

```go
type StatusReport struct {
    Overlay          *OverlayStatus    `json:"overlay,omitempty"`
    GatewayTelemetry *GatewayTelemetry `json:"gatewayTelemetry,omitempty"`
    AgentID          string            `json:"agentId"`
    Role             string            `json:"role,omitempty"`
    Healthy          bool              `json:"healthy"`
    Message          string            `json:"message,omitempty"`
    HeartbeatAt      time.Time         `json:"heartbeatAt"`
    Users            int               `json:"users"`
    SyncRevision     string            `json:"syncRevision,omitempty"`
    Xray             XrayStatus        `json:"xray"`
}
```

- On the `accounts` side, `reportAgentStatus` (`api/agent_server.go`) validates `identity.NodeID` and bounds, then:
  1. Verifies `report.GatewayTelemetry` bindings (`NetworkID`, `GatewayID == identity.NodeID`, non-empty, `Peers <= 512`, `TopApps <= 64`);
  2. Calls `h.overlayService.RecordRuntimeObservation`, which **not only updates `overlay_devices.last_seen_at`** but also persists live telemetry and per-peer deltas/snapshots to PostgreSQL telemetry tables;
  3. Rejects observations for `revoked` devices explicitly (triggering alerts and config convergence on Edge Agent).

### 2.2 Gateway Control-Plane Sync (Taken Over by `xconnect-edge-agent`)

`xconnect-edge-agent` (`role: gateway`) takes over these `accounts.svc.plus` API calls (formerly in `XConnect-Gateway/internal/gateway/client.go`):
- `POST /api/overlay/v1/device/session`: exchanges the node's protected `DeviceCredential` for a short-lived `EnrollmentToken`;
- `GET /api/overlay/v1/gateway/signed-config`: pulls the latest `GatewaySignedConfig` (checking `ETag` and Ed25519 signature);
- `POST /api/overlay/v1/enrollment/signed-config/:generation/ack`: returns ACK after `xconnect-gateway apply` succeeds and interface/Xray/Relay health checks pass.

---

## 3. `XConnect-One` ↔ `accounts.svc.plus` Unified Login and Gateway Selection Contracts

### 3.1 Login Commands (`xconnect login` / `xconnect logout`)

1. **Username/password + MFA login**:
   - Calls `accounts.svc.plus`'s existing `POST /api/auth/login` (`identifier` + `password` + optional `totp`);
   - When `mfaRequired: true` and `mfaTicket` are returned, prompts interactively for the 6-digit TOTP code and resubmits to complete exchange;
   - Plaintext passwords via CLI flags are strictly forbidden (interactive hidden input, `--password-stdin`, or `--token-file` only).
2. **Browser OAuth / SSO login**:
   - `xconnect login --web --server https://accounts.svc.plus [--provider github|google]`;
   - Listens on `127.0.0.1:<ephemeral_port>/callback`, opens `accounts.svc.plus` in the browser, captures `exchange_code`, and exchanges it via `POST /api/auth/token/exchange` for a session `access_token`.
3. **Credential persistence**:
   - Stores `{ server, access_token, expires_at, user_email, user_id }` securely in platform credential storage (macOS Keychain / Linux `0600` file / Windows DPAPI), partitioned separately from the device-level `DeviceCredential`.

### 3.2 New: Available Gateway Endpoint Discovery (`GET /api/overlay/v1/gateways`)

Mounted on `accounts`'s `userGroup` (protected by `AuthMiddleware` + `RequireActiveUser`):

```json
{
  "gateways": [
    {
      "network_id": "net_prod_jp",
      "display_name": "JP Hybrid Mesh",
      "cidr": "10.77.0.0/24",
      "gateway_id": "gw-jp-01",
      "gateway_endpoint_host": "gw-jp-01.svc.plus",
      "gateway_endpoint_port": 51820,
      "transport_server_name": "gw-jp-01.svc.plus",
      "transport_port": 443,
      "connection_mode": "wg_vless_l3",
      "runtime_healthy": true,
      "last_seen_at": "2026-11-17T12:30:00Z",
      "connected_peers": 6
    }
  ]
}
```

### 3.3 New: Post-Login Direct Device Enrollment (`POST /api/overlay/v1/devices/enroll`)

Invoked after signing in to `accounts.svc.plus` and picking `network_id` + `gateway_id` (replaces legacy `/devices/register` + `/config` and removes manual invite copy/paste):

- **Request**:
  ```json
  {
    "network_id": "net_prod_jp",
    "gateway_id": "gw-jp-01",
    "device_id": "xconnect-darwin-macbook",
    "name": "MacBook Pro",
    "platform": "darwin",
    "hostname": "macbook.local",
    "wireguard_public_key": "<base64-32B>"
  }
  ```
- **Response** (aligned with `ExchangeResponse` so downstream flows stay unified on `SignedConfig v2`):
  ```json
  {
    "enrollment_token": "xenr_...",
    "token_type": "Bearer",
    "expires_at": "2026-11-17T13:30:00Z",
    "scope": ["overlay:config:read", "overlay:config:ack", "overlay:device:revoke"],
    "device_credential": {
      "credential_id": "xdcid_...",
      "credential": "xdc_...",
      "token_type": "Device",
      "issued_at": "2026-11-17T12:30:00Z",
      "expires_at": "2026-12-17T12:30:00Z",
      "scope": ["overlay:session:mint", "overlay:credential:rotate", "overlay:device:revoke"]
    },
    "device": { "...": "..." },
    "network": { "...": "..." },
    "signing_keys": [ "..." ]
  }
  ```
- **Desktop bridge (`cmd/xconnect/app_bridge.go`)**: Extend `appBridgeMethods` with `"login"`, `"logout"`, and `"gateways"`, and add optional `"gateway_id"` and `"endpoint"` to `appBridgeJoinParams` (enabling invite-free join while logged in) so `xconnect-app` reuses the exact same auth and endpoint-selection logic.

---

## 4. `accounts.svc.plus` ↔ `console.svc.plus/panel/xconnect-zero` Console Contracts

### 4.1 Non-Breaking Backend Field Additions

1. **`GET /api/overlay/v1/admin/overview`** (extends `AdminOverview` with non-sensitive fields):
   - Keeps existing `status`, `networkCount`, `deviceCount`, `gatewayCount`, `oneCount`, `gatewayStatus`, `oneStatus`, and `signingKeyId`;
   - Adds: `onlineGatewayCount`, `onlineOneCount`, `ackedDeviceCount`, `totalRxBytes`, `totalTxBytes`, `lastTelemetryAt`.
   - **Unified health status**: Combines `overlay_signed_config_acks` (current-gen ACK) with live `runtime_healthy` / `last_seen_at` reported by `xconnect-edge-agent` (considered online within the active window), fixing the issue where reported devices still displayed "unconfigured / no recent ack" without a current-gen ACK.
2. **`GET /api/overlay/v1/admin/devices`** (extends `AdminDevice` with non-sensitive fields):
   - Adds: `runtime_healthy` (bool), `active_path` (`direct-lan` / `relay` / `vless-xhttp` / `wg-udp`), `rtt_ms`, `rx_bytes`, `tx_bytes`, `applied_generation`, `connection_mode`, `latest_handshake_at`.
3. **New `GET /api/overlay/v1/admin/telemetry?window=1h|24h|7d`**:
   - Directly backs the **4 existing Telemetry cards** on `console.svc.plus/panel/xconnect-zero`:
     1. `sase_traffic` (**SASE Traffic Analysis**): time-bucketed `internet_rx_bytes`, `internet_tx_bytes`, `private_rx_bytes`, `private_tx_bytes`;
     2. `connected_users` (**Connected Users**): currently online devices with owner email, attached Gateway, path type, RTT, and latest handshake;
     3. `top_private_apps` (**Top Private Applications**): top N apps/destinations by bytes and connections;
     4. `top_users` (**Top Users**): top N users by total RX/TX bytes.
4. **New `PUT /api/overlay/v1/admin/networks/:networkID/mode`**:
   - Request body: `{ "connection_mode": "wg_vless_l3" | "wg_udp_l3" | "wg_vless_l2" }`;
   - Permission: `xconnect.zero.manage` plus network `owner_user_id` check;
   - Behavior: validates mode legality (Linux Gateway check for `wg_vless_l2`), updates `overlay_networks.connection_mode`, **increments `config_generation`**, and re-signs so `xconnect-edge-agent` and `XConnect-One` pick it up on the next sync.

### 4.2 `portal` BFF and Page Mapping (Zero UI Breakage)

| Portal Location | Change | UI Impact |
| :--- | :--- | :--- |
| `src/app/api/xconnect-zero/[...segments]/route.ts` | Add `GET telemetry -> /admin/telemetry` (forwarding `?window=`) to `ALLOWED_ROUTES`; add `PUT networks/:id/mode -> /admin/networks/:id/mode` in `resolveRoute` | No UI change |
| `src/lib/xconnectZero.ts` | Add optional read-only fields to `XConnectZeroAdminOverview`, `XConnectZeroNetwork`, `XConnectZeroDevice`; add `XConnectZeroTelemetry` interface | No UI change |
| `xconnect-zero-node-management.tsx` (`Zero Overview`) | 1. Top `Account Health` 4 rows show real online count, ACK count, and control-plane status<br>2. Lower 4 `Telemetry` cards keep original frames, titles, and descriptions, rendering lightweight SVG lines/bars and lists when data exists and retaining `No data` otherwise | **Card grid, titles, and layout 100% preserved** |
| `xconnect-zero-node-management.tsx` (`Node Management`) | 1. Append `Online/Offline · Path · RTT · Traffic` to each joined node's subtitle<br>2. Add `xconnect login` + Gateway selection commands to One onboarding instructions | **Reuses existing list and collapsible script styles** |
| `xconnect-zero-node-management.tsx` (`Configuration Management`) | 1. Remove `disabled` from the 3 `Gateway / One Overlay Network Mode` cards, wired to `PUT .../mode` for the selected network<br>2. Populate `IP Allocation` and `WG & Signing Certs` with real allocated IP counts and `signingKeyId` / `config_generation` | **Three-card styling and 2×2 config frame unchanged** |
