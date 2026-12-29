---
title: Follow-Up Task Breakdown and Cross-Repository Parallel Scheduling Matrix
description: Breaks the overall goal into 5 modules and 16 dispatchable development tasks (with recommended branches, exact files, function signatures, contracts, and machine-verifiable acceptance criteria) plus a Wave 1–3 cross-repo parallel scheduling matrix.
entity: xconnect-zero
doc_type: reference
lang: en
slug: xconnect-zero-task-breakdown-and-roadmap
status: published
tags:
- xconnect-zero
- roadmap
- wbs
- tasks
---

# Follow-Up Task Breakdown and Cross-Repository Parallel Scheduling Matrix

> [!NOTE]
> This document breaks the XConnect Zero control/data plane decoupling, Agent Proxy hybrid deployment, and console activation goals into **5 modules and 16 directly dispatchable development tasks**. Each task specifies a recommended branch, objective, files to modify, function/struct/route signatures, and **machine-verifiable acceptance criteria**.

---

## 1. Detailed Development Task Breakdown (By Repository and Execution ID)

### Module A: `accounts.svc.plus` (Repo: `ai-workspace-services/accounts`)

#### Task A1: Overlay Network Mode Extension and Telemetry Persistence Schema

- **Branch**: `feature/zero-telemetry-and-mode-schema`
- **Goal**: Add a connection-mode column to the networks table and create a new persistence table for edge telemetry and traffic sampling.
- **Files**:
  - `repository.go`:
    - Add `ConnectionMode string` to `NetworkRecord` (column `connection_mode`, default `'wg_vless_l3'`, enum `wg_vless_l3 | wg_udp_l3 | wg_vless_l2`);
    - Add `DeviceTelemetryRecord` (table `overlay_device_telemetry`: `device_id, network_id, role, healthy, applied_config_id, applied_generation, connection_mode, active_path, endpoint, rtt_ms, rx_bytes, tx_bytes, internet_rx_bytes, internet_tx_bytes, private_rx_bytes, private_tx_bytes, latest_handshake_at, peers_json, top_apps_json, sampled_at, updated_at`);
    - Register the new model in `AutoMigrate`.
  - `domain.go`:
    - Add `ConnectionMode string` to `Network`, `GatewaySignedConfig`, and `SignedConfig` (included inside `signingBytes` and `gatewaySigningBytes` Ed25519 signature domains).
  - `sql/migrations/`: add matching `.up.sql` migration and update `sql/init/` manifest.
- **Acceptance Criteria**:
  - `go test ./internal/overlay/... ./internal/migrate/...` passes completely;
  - `GatewaySignedConfig` and `SignedConfig` include `connection_mode` and pass signing/verification unit tests.

#### Task A2: Edge-Agent Status and Gateway Telemetry Ingestion Loop

- **Branch**: `feature/zero-edge-agent-telemetry-ingest`
- **Goal**: Extend `/api/agent-server/v1/status` to accept Gateway/One runtime state and traffic telemetry collected by `xconnect-edge-agent` and persist it.
- **Files**:
  - `types.go`:
    - Add `GatewayTelemetry *GatewayTelemetry` to `StatusReport`;
    - Define `GatewayTelemetry`, `GatewayTrafficSummary`, `GatewayPeerTelemetry`, and `GatewayAppTraffic`.
  - `agent_server.go`:
    - In `reportAgentStatus`, validate ownership of `report.GatewayTelemetry` and `report.Overlay` (`DeviceID/GatewayID == identity.NodeID`) and slice bounds (`Peers <= 512, TopApps <= 64`);
    - Forward observations to `h.overlayService.RecordRuntimeObservation`.
  - `service.go`:
    - Upgrade `RecordRuntimeObservation`: transactionally update `overlay_devices.last_seen_at`, upsert `overlay_device_telemetry`, and map active One peer handshake/traffic entries from the Gateway report onto the corresponding One device observations.
- **Acceptance Criteria**:
  - `go test ./api/... ./internal/overlay/... -run "Test.*RuntimeObservation|Test.*AgentStatus"` passes;
  - Reports from `revoked` devices or forged cross-network `nodeId`s return `403`/`ErrNotFound` without polluting the database.

#### Task A3: XConnect-One Login Endpoint Selection & Direct Enrollment API (Retiring Legacy)

- **Branch**: `feature/zero-user-gateways-and-enroll`
- **Goal**: Give authenticated `XConnect-One` clients an API to query available Gateway Endpoints and issue signed device credentials directly, while removing legacy unsigned endpoints.
- **Files**:
  - `overlay_v1.go` & `http.go`:
    - Under `userGroup` (`AuthMiddleware` + `RequireActiveUser`), add:
      - `GET /api/overlay/v1/gateways` → `overlayHTTP.UserGateways`
      - `POST /api/overlay/v1/devices/enroll` → `overlayHTTP.UserEnrollDevice`
  - `service.go`:
    - `UserGateways(ctx, userID)`: queries authorized `overlay_networks` and associated Gateway `overlay_device_telemetry`, returning `gateway_id`, `network_id`, `display_name`, `gateway_endpoint_host`, `gateway_endpoint_port`, `transport_server_name`, `transport_port`, `connection_mode`, `runtime_healthy`, and `last_seen_at`;
    - `UserEnrollDevice(ctx, userID, req)`: verifies user access to `network_id + gateway_id`, idempotently creates/updates `DeviceRecord` (allocating Overlay IP), and issues `DeviceCredential` (`xdc_...`) + `EnrollmentToken` (`xenr_...`) + `SigningKeys` (response matches `ExchangeResponse`).
  - `overlay.go` & `api.go`:
    - Remove legacy `registerOverlayRoutes` (`/api/overlay/networks`, `/devices/register`, `/config`, `/config/ack`).
- **Acceptance Criteria**:
  - `go test ./api/... -run "TestOverlay"` and contract test `overlay_routes_inventory_test.go` updated and passing;
  - With a valid user Bearer token, calling `GET /api/overlay/v1/gateways` and `POST /api/overlay/v1/devices/enroll` completes device registration and fetches `SignedConfig v2`.

#### Task A4: Admin Overview Enhancement, SASE Telemetry Aggregation & Connection Mode Switch API

- **Branch**: `feature/zero-admin-telemetry-and-mode`
- **Goal**: Expose aggregated telemetry queries and connection-mode switching APIs for `console.svc.plus/panel/xconnect-zero`.
- **Files**:
  - `overlay_admin.go`:
    - Add `GET /api/overlay/v1/admin/telemetry` (permission `xconnect.zero.read`);
    - Add `PUT /api/overlay/v1/admin/networks/:networkID/mode` (permission `xconnect.zero.manage`).
  - `service.go` & `domain.go`:
    - `toAdminDevice` and `AdminOverview`: merge `AckRecord` and `DeviceTelemetryRecord` so `AdminDevice` exposes `runtime_healthy`, `active_path`, `rtt_ms`, `rx_bytes`, `tx_bytes`, `applied_generation`, and `connection_mode`;
    - `AdminTelemetry(ctx, ownerUserID, window)`: returns aggregated `sase_traffic` (Internet vs. private RX/TX), `connected_users`, `top_private_apps`, and `top_users`;
    - `AdminUpdateNetworkMode(ctx, ownerUserID, networkID, mode)`: validates mode legality (Linux Gateway check for `wg_vless_l2`), updates `overlay_networks.connection_mode`, and increments `config_generation = config_generation + 1`.
- **Acceptance Criteria**:
  - `go test ./internal/overlay/... ./api/... -run "TestAdmin"` passes;
  - Calling `PUT /api/overlay/v1/admin/networks/:id/mode` increments `generation` and updates `connection_mode` in both `GatewayConfig` and `EnrollmentConfig`.

---

### Module B: `XConnect-Gateway` (Repo: `ai-workspace-xstream/XConnect-Gateway`)

#### Task B1: Pure Data-Plane Convergence (Remove Embedded Control-Plane Polling, Add `apply` Command)

- **Branch**: `feature/pure-dataplane-apply`
- **Goal**: Converge `XConnect-Gateway` into a pure data-plane executor by removing standalone polling against `accounts.svc.plus` and having `xconnect-edge-agent` drive config application.
- **Files**:
  - `main.go` & `container.go`:
    - Add `xconnect-gateway apply --state-dir <dir> --config <signed-config.json>`: validates signed config structure, renders `<state-dir>/runtime/xray.json` and `<iface>.conf`, runs `wg syncconf` / `wg-quick up`, reconciles routes, restarts `xconnect-gateway-xray.service` and `xconnect-gateway-relay.service` as needed, and prints JSON `{ "config_id", "generation", "applied": true }`;
    - Remove the HTTP polling timer to `accounts` from `serveContainer`, converting it to a pure data-plane supervisor (watching local config signals or waiting for `xconnect-edge-agent` to invoke `apply`, while supervising `xray` + `relay`).
- **Acceptance Criteria**:
  - `go test ./...` passes completely;
  - Without external control-plane connectivity, given valid local `signed-config.json` and `state.json`, `xconnect-gateway apply` validates and renders cleanly.

#### Task B2: Independent Xray Backend Isolation & Multi-Mode Support (`wg_vless_l3` / `wg_udp_l3` / `wg_vless_l2`)

- **Branch**: `feature/independent-xray-and-connection-modes`
- **Goal**: Support a standalone Xray backend when co-located with Agent Proxy (separate config, socket, and Stats API port) and render all three connection modes.
- **Files**:
  - `contract.go`:
    - Add `ConnectionMode string` (`json:"connection_mode,omitempty"`, default `wg_vless_l3`) to `Config` and include in `signingBytes()`;
    - When `Xray()` renders the standalone config, default to an isolated local Stats API (`127.0.0.1:10087`, overridable via `--stats-listen` or env to avoid colliding with Agent Proxy's `127.0.0.1:10086`) plus `policy.levels.0` traffic counters;
    - When `ConnectionMode == "wg_udp_l3"`, let WireGuard accept public peer handshakes directly on `ListenPort`, keeping or bypassing Xray as configured.
- **Acceptance Criteria**:
  - `go test ./internal/gateway/...` passes, including `xray_local_validation_test.go` verifying via `xray run -test` that rendered config is valid and does not collide with `10086`.

#### Task B3: Local Non-Sensitive State and SASE Telemetry Export (`overlay-status.json` & `gateway-telemetry.json`)

- **Branch**: `feature/local-telemetry-export`
- **Goal**: Collect local WireGuard, standalone Xray Stats, and Relay session metrics and emit standardized non-sensitive JSON files for `xconnect-edge-agent`.
- **Files**:
  - New `internal/gateway/telemetry.go`:
    - Parses `wg show <iface> dump` to map each peer's `public_key` → `device_id` (via `Peers` in `signed-config.json`), `endpoint`, `latest_handshake`, `rx_bytes`, and `tx_bytes`;
    - Queries standalone Xray Stats (`127.0.0.1:10087`) and active sessions from `internal/relay/server.go` to compute `internet_rx/tx_bytes`, `private_rx/tx_bytes`, and `top_apps`;
    - Atomically writes `<state-dir>/runtime/overlay-status.json` and `<state-dir>/runtime/gateway-telemetry.json` (TTL `60s`, mode `0640`, never including `PrivateKey` or `Credential`).
  - `main.go`:
    - `xconnect-gateway status [--json] [--write-runtime]` supports on-demand collection and file emission.
- **Acceptance Criteria**:
  - Unit tests confirm emitted `overlay-status.json` and `gateway-telemetry.json` contain zero private key/credential strings and deserialize directly in `xconnect-edge-agent`.

---

### Module C: `xconnect-edge-agent` (Repo: `ai-workspace-xstream/xconnect-edge-agent`)

#### Task C1: Add Gateway Control-Plane Coordinator (`internal/gatewayctrl`)

- **Branch**: `feature/gateway-control-plane-syncer`
- **Goal**: When running in Gateway control mode, automatically sync `GatewaySignedConfig` from `accounts.svc.plus`, invoke local `xconnect-gateway apply`, and send back ACKs.
- **Files**:
  - `config.go`:
    - Add `Gateway GatewayConfig` (or extend `Agent`): `StateDir` (default `/var/lib/xconnect-gateway`), `TelemetryPath`, `ApplyCommand` (default `["xconnect-gateway", "apply", "--state-dir", "/var/lib/xconnect-gateway"]`), `Frontend`, `ListenSocket`.
  - New `internal/gatewayctrl/syncer.go`:
    - Reads `GatewayID, NetworkID, Credential, SigningKeys` from `<state-dir>/state.json`;
    - Automatically renews `EnrollmentToken` via `POST /api/overlay/v1/device/session`;
    - Polls `GET /api/overlay/v1/gateway/signed-config` (skipping unchanged payloads via `ETag`), verifies Ed25519 signature and `generation`;
    - Atomically writes `<state-dir>/runtime/signed-config.json`, runs `ApplyCommand`, and on success calls `POST /api/overlay/v1/enrollment/signed-config/:generation/ack` and updates tracker state.
  - `runner.go`:
    - Start `gatewayctrl.Syncer` when `opts.Agent.EffectiveRole() == config.RoleGateway` (or `opts.Gateway.Enabled` is true).
- **Acceptance Criteria**:
  - `go test ./internal/gatewayctrl/... ./internal/agentmode/...` passes, covering bad-signature rejection and full `generation` change → `apply` + ACK flow.

#### Task C2: Collect `XConnect-Gateway` Telemetry and Report to `accounts.svc.plus`

- **Branch**: `feature/gateway-telemetry-collector`
- **Goal**: Read `overlay-status.json` and `gateway-telemetry.json`, ship them with heartbeats to `accounts.svc.plus`, and export OTel metrics.
- **Files**:
  - `types.go`:
    - Add `GatewayTelemetry` matching `accounts` and attach to `StatusReport.GatewayTelemetry`.
  - `overlay_status.go`:
    - Allow `"direct-lan"`, `"relay"`, `"vless-xhttp"`, and `"wg-udp"` for `path.Path` in `readOverlayStatus`;
    - Add `readGatewayTelemetry(agent config.Agent, path string) *agentproto.GatewayTelemetry` (enforcing absolute path, non-symlink, size `<= 256 KiB`, `GatewayID == NodeID`, `NetworkID`, and unexpired `ExpiresAt`).
  - `runner.go` & `telemetry.go`:
    - In `buildStatusReport` under `RoleGateway`, populate `report.Overlay`, `report.GatewayTelemetry`, `report.Users = len(connectedPeers)`, and `report.SyncRevision = fmt.Sprint(appliedGeneration)`.
- **Acceptance Criteria**:
  - `go test -race ./internal/agentmode/...` passes, verifying symlinks, oversized files, cross-device IDs, and expired telemetry are safely rejected.

#### Task C3: Support Co-located Agent Proxy + `XConnect-Gateway` Hybrid Deployment

- **Branch**: `feature/hybrid-agent-proxy-gateway-deploy`
- **Goal**: Allow any Agent Proxy host to co-host one `XConnect-Gateway` with a unique `Gateway ID` and independent domain (shared host `xray-core` and Ingress, separate Xray backends).
- **Files**:
  - `scripts/setup-proxy.sh` & `deploy/ansible/roles/xconnect_edge_agent/`:
    - Add optional `--gateway-domain <gw-domain>` and `--gateway-socket /run/xconnect-gateway/xray.sock` flags;
    - Emit a separate Gateway vhost block (forwarding to `/run/xconnect-gateway/xray.sock`) alongside the existing Agent Proxy block (`/dev/shm/xray.sock`) inside host Ingress (`Caddyfile` / `Fluxgate` / `HAProxy`);
    - Provide an isolated `xconnect-edge-agent-gateway.service` (or dual-profile config) template decoupled from the `xconnect-edge-agent.service` managing `/usr/local/etc/xray/config.json`.
- **Acceptance Criteria**:
  - `go test ./internal/config/... -run "TestSetupProxy"` and `pytest tests/` pass;
  - Restarting the Gateway Xray backend on the same host does not impact Agent Proxy's `xray.service`, and vice versa.

---

### Module D: `XConnect-One` (Repo: `ai-workspace-xstream/XConnect-One`)

#### Task D1: Add `xconnect login` / `logout` Integrated with `accounts.svc.plus` Auth

- **Branch**: `feature/cli-accounts-login`
- **Goal**: Provide `xconnect login` supporting password+MFA and browser OAuth against `accounts.svc.plus` with secure session storage.
- **Files**:
  - New `overlay/controlplane/auth.go`:
    - `LoginPassword(ctx, LoginRequest)` (`POST /api/auth/login`, handling `mfaRequired` TOTP challenges);
    - `LoginOAuthWeb(ctx, OAuthLoginRequest)` (ephemeral `127.0.0.1:0` callback server, opens `/api/auth/oauth/login/:provider`, exchanges `exchange_code` via `POST /api/auth/token/exchange`).
  - `overlay/credential/`:
    - Add user-level `AccountSessionRecord` storage (reusing Keychain / `0600` file, separate key from `DeviceCredential`).
  - `main.go`:
    - Add `case "login":` and `case "logout":` in `runWithFactories`;
    - Flags: `--server` (default `https://accounts.svc.plus`), `--email`/`--identifier`, `--password-stdin`, `--totp`, `--web`, `--provider`, `--status`.
- **Acceptance Criteria**:
  - `go test ./overlay/controlplane/... ./cmd/xconnect/... -run "TestLogin"` passes;
  - Passing plaintext `--password` on CLI is rejected outright; only `--password-stdin`, hidden interactive prompt, or `--web` are accepted.

#### Task D2: Gateway Endpoint Discovery, Selection & Removing `ConfigContractLegacy`

- **Branch**: `feature/select-gateway-endpoint-and-drop-legacy`
- **Goal**: List and select `xconnect-gateway` endpoints during `xconnect login` or `xconnect join`, complete signed enrollment using the user session, and delete unsigned legacy config code.
- **Files**:
  - `enrollment.go` & `routes.go`:
    - Add `RouteUserGateways` (`GET /api/overlay/v1/gateways`) and `RouteUserDeviceEnroll` (`POST /api/overlay/v1/devices/enroll`) plus client methods `ListGateways` and `EnrollDevice`.
  - `client.go` & `join.go`:
    - Delete `RegisterDevice` (`/devices/register`), `GetConfig` (`/config`), and the `ConfigContractLegacy` branch; unify on `SignedConfig v2` + `DeviceCredential`;
    - Allow `Joiner.Join` to accept `GatewayID` / `Endpoint` / `NetworkID` and automatically invoke `EnrollDevice` when a user session token exists without an invite code.
  - `main.go`:
    - Add `--gateway-id`, `--endpoint`, `--network-id`, and `--list-gateways` to `xconnect login` (and `xconnect join`), prompting interactively when unset in a TTY.
- **Acceptance Criteria**:
  - `go test ./...` passes, with `routes_contract_test.go` and `signed_join_test.go` updated;
  - Running `xconnect login --gateway-id <id>` authenticates, selects the Gateway, obtains `DeviceCredential`, and fetches/applies `SignedConfig v2` in one step.

#### Task D3: Extend `app-bridge` for Desktop Client Login and Endpoint Selection

- **Branch**: `feature/app-bridge-login-and-gateways`
- **Goal**: Expose the new login and Gateway Endpoint selection capabilities through `xconnect app-bridge`.
- **Files**:
  - `app_bridge.go` & `app_bridge_test.go`:
    - Add `"login", "logout", "gateways"` to `appBridgeMethods`;
    - Add optional `"gateway_id"` and `"endpoint"` to `appBridgeJoinParams` (allowing invite-free join when logged in).
- **Acceptance Criteria**:
  - `go test ./cmd/xconnect/... -run "TestAppBridge"` passes.

---

### Module E: `console.svc.plus/panel/xconnect-zero` (Repo: `ai-workspace-services/portal`)

#### Task E1: BFF Proxy Routes and Frontend Type Contract Extensions

- **Branch**: `feature/xconnect-zero-telemetry-and-mode-bff`
- **Goal**: Wire Portal-to-`accounts` telemetry query and connection-mode switching BFF routes without changing UI layout.
- **Files**:
  - `route.ts`:
    - Add `["GET telemetry", "/admin/telemetry"]` to `ALLOWED_ROUTES` (forwarding safe `window` query param);
    - Add `method === "PUT" && segments.length === 3 && segments[0] === "networks" && segments[2] === "mode"` mapped to `/admin/networks/${encodeURIComponent(segments[1])}/mode` in `resolveRoute`.
  - `xconnectZero.ts`:
    - Extend `XConnectZeroAdminOverview`, `XConnectZeroNetwork` (adding `connection_mode`), and `XConnectZeroDevice` (adding `runtime_healthy, active_path, rtt_ms, rx_bytes, tx_bytes, applied_generation`);
    - Add `XConnectZeroTelemetry` type and type guard `isXConnectZeroTelemetry`.
- **Acceptance Criteria**:
  - `pnpm test src/app/api/xconnect-zero/[...segments]/route.test.ts` passes.

#### Task E2: Light Up `Zero Overview`, `Node Management`, and `Configuration Management` (Layout Unchanged)

- **Branch**: `feature/xconnect-zero-console-live-data`
- **Goal**: Keep the three-tab structure and card skeletons in `xconnect-zero-node-management.tsx` intact while activating all live data and connection-mode switching.
- **Files**:
  - `xconnect-zero-node-management.tsx`:
    - **`Zero Overview` Tab**:
      - Fetch `/api/xconnect-zero/telemetry` in parallel inside `refresh()`;
      - Keep existing `Telemetry` card frames, titles, and descriptions, rendering live data for:
        - **SASE Traffic Analysis**: Internet vs. private TX/RX comparison bars and totals;
        - **Connected Users**: online users/devices, attached Gateway, path (`vless-xhttp` / `direct-lan` / `relay`), and RTT list;
        - **Top Private Applications**: top app/port byte rankings;
        - **Top Users**: top user byte rankings (still rendering `No data` gracefully when empty).
    - **`Node Management` Tab**:
      - Append `Online/Offline`, `active_path`, `RTT`, `RX/TX`, and `gen` to each joined node's subtitle;
      - Add `xconnect login --server https://accounts.svc.plus --gateway-id <gateway_id>` quick command under the One onboarding script section.
    - **`Configuration Management` Tab**:
      - Remove `disabled` from the 3 `Gateway / One Overlay Network Mode` cards, bind to the selected network's `connection_mode`, call `PUT /api/xconnect-zero/networks/:id/mode`, and refresh `config_generation`;
      - Populate `IP Allocation` and `WG & Signing Certs` with real allocated IP counts / subnet capacity, `overview.signingKeyId`, and current `config_generation`.
- **Acceptance Criteria**:
  - All unit and snapshot tests under `pnpm test src/modules/extensions/builtin/xconnect-zero/` pass.

---

## 2. Cross-Repository Execution Order and Parallel Scheduling Matrix

```mermaid
flowchart LR
    subgraph W1["Wave 1 (Parallel First)"]
        A["Agent 1 · accounts<br/>Task A1 → A2 → A3 → A4"]
        B["Agent 2 · XConnect-Gateway<br/>Task B1 → B2 → B3"]
    end

    subgraph W2["Wave 2 (Three-Way Parallel)"]
        C["Agent 3 · xconnect-edge-agent<br/>Task C1 → C2 → C3"]
        D["Agent 4 · XConnect-One<br/>Task D1 → D2 → D3"]
        E["Agent 5 · portal<br/>Task E1 → E2"]
    end

    subgraph W3["Wave 3 (Integration & Acceptance)"]
        M["Isolated worktree branches & PR merges<br/>accounts → XConnect-Gateway →<br/>xconnect-edge-agent / XConnect-One / portal"]
    end

    A --> C
    A --> D
    A --> E
    B --> C
    C --> M
    D --> M
    E --> M
```

| Execution Wave | Parallel Workstreams (Assignable to Independent Sub-Agents) | Dependencies |
| :--- | :--- | :--- |
| **Wave 1 (Parallel First)** | - **Agent 1 (`accounts`)**: `Task A1` → `A2` → `A3` → `A4`<br>- **Agent 2 (`XConnect-Gateway`)**: `Task B1` → `B2` → `B3` | No compile dependency between the two repos; align JSON field names and develop concurrently |
| **Wave 2 (Three-Way Parallel)** | - **Agent 3 (`xconnect-edge-agent`)**: `Task C1` → `C2` → `C3`<br>- **Agent 4 (`XConnect-One`)**: `Task D1` → `D2` → `D3`<br>- **Agent 5 (`portal`)**: `Task E1` → `E2` | Align to Wave 1 API contracts and implement + unit-test all three in parallel |
| **Wave 3 (Integration & Acceptance)** | Submit isolated worktree branches and PRs, merging in order: `accounts` → `XConnect-Gateway` → `xconnect-edge-agent` / `XConnect-One` / `portal` | End-to-end closed-loop acceptance |
