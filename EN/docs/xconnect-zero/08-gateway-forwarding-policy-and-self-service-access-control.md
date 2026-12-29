---
title: XConnect Zero Gateway Inter-Node Forwarding Policy Enforcer and Console Self-Service Access Control Plan
description: Plans the atomic forwarding policy compiler/enforcer on XConnect-Gateway (dedicated XCONNECT_ZERO_FWD chain), accounts negotiated v2 signed config + Explain Dry-Run API, xconnect-edge-agent policy pass-through, and console.svc.plus/panel/xconnect-zero self-service ACL UI.
entity: xconnect-zero
doc_type: reference
lang: en
slug: xconnect-zero-gateway-forwarding-policy-and-self-service-access-control
status: published
tags:
- xconnect
- xconnect-zero
- xconnect-gateway
- xconnect-edge-agent
- accounts
- portal
- policy
- firewall
- architecture
- planning
---

# XConnect Zero Gateway Inter-Node Forwarding Policy Enforcer and Console Self-Service Access Control Plan

> [!IMPORTANT]
> Building on [01-architecture-and-hybrid-deployment.md](01-architecture-and-hybrid-deployment.md) and [02-wire-contracts-and-apis.md](02-wire-contracts-and-apis.md), this document upgrades the coarse manual allow rule on pilot nodes (such as `ph-xconnect.svc.plus`: `-A FORWARD -i xconzero0 -o xconzero0 -j ACCEPT`) into a **Zero Trust inter-node forwarding policy closed loop**—centrally signed by the control plane, atomically enforced by Gateway, and self-managed/audited on `https://console.svc.plus/panel/xconnect-zero`.
>
> **Five Engineering Safety Red Lines**:
> 1. **Dynamic IP resolution — zero hardcoding**: Policies, APIs, and signatures bind strictly to `device_id` (or wildcard `"*"`). When compiling firewall rules locally, Gateway resolves each device's `WireGuardAddress` from the currently signed `Peers` list—**never** hardcoding `10.66.0.x` or static peer IPs in any rule.
> 2. **Backward-compatible rolling upgrades (`DisallowUnknownFields` safety)**: Older `XConnect-Gateway` clients enable `decoder.DisallowUnknownFields()` (`internal/gateway/client.go`). `GET /api/overlay/v1/gateway/signed-config` **must** negotiate `SchemaVersion: 2` (with embedded `policy` and `connection_mode`) via `Accept: application/vnd.xconnect.gateway-config.v2+json`, returning untouched `SchemaVersion: 1` responses to legacy clients for zero-downtime rollouts.
> 3. **Pure data-plane decoupling & atomic generation consistency**: Extending PR `#28` (`8ada08c`), `PolicyArtifact` and `Peers` live inside the same Ed25519-signed `runtime/signed-config.json`. `xconnect-gateway apply --config ...` validates, verifies, compiles, and applies locally offline with zero extra HTTP fetches, eliminating Peers/Policy generation skew.
> 4. **Strict host firewall isolation (`XCONNECT_ZERO_FWD` chain)**: Insert only one interface-scoped jump at the head of `FORWARD` (`-i <iface> -o <iface> -j XCONNECT_ZERO_FWD`), atomically replacing the contents of `XCONNECT_ZERO_FWD` via `iptables-restore --noflush`. **Never** flush host `FORWARD` or `INPUT`, or touch `f2b-table` / SSH / Docker rules; `xconnect-gateway down` must remove the jump and delete the custom chain cleanly.
> 5. **Tenant isolation, least privilege & preserved UI layout**: Policy reads, updates, audits, and simulations enforce `owner_user_id` tenant scoping in `accounts` `requireXConnectZeroAccess` with immutable audit logs; `portal` keeps the existing three-tab layout (`Zero Overview` / `Node Management` / `Configuration Management`), placing the self-service ACL panel inside `Configuration Management`.

---

## 1. Cross-Repository Baseline Audit (2026-11-22)

From audits across 5 repositories and live configs:

| Repository | Workspace & Baseline Commit | Existing Foundation | Key Gaps & Caveats |
| :--- | :--- | :--- | :--- |
| `XConnect-Gateway` | `ai-workspace-xstream/XConnect-Gateway`<br>(`origin/main` `9b27194`; local `main` behind 2 commits — fast-forward `#28`/`#29` first) | PR `#28` (`8ada08c`) shipped pure data-plane `apply`, `signed-config.json` verification, `connection_mode` enum, `GatewayTelemetry`, and `Dockerfile` (with `iproute2`, `iptables`, `wireguard-tools`); `scripts/setup-xconnect-gateway.sh` enables `net.ipv4.ip_forward=1` | `Config` (`SchemaVersion == 1`) lacks `Policy`; `client.go` uses `DisallowUnknownFields()`; `applyCmd` / `applyRuntime` has no `iptables`/`nftables` policy compilation or chain cleanup |
| `xconnect-edge-agent` | `ai-workspace-xstream/xconnect-edge-agent`<br>(`main` `bd23d41`) | `internal/agentmode/gateway_syncer.go` polls `/api/overlay/v1/gateway/signed-config`, verifies Ed25519 signature, writes `runtime/signed-config.json`, invokes `xconnect-gateway apply --state-dir ... --config ...`, and posts `/ack` | `gatewaySignedConfig` lacks `Policy`; `Accept` header is hardcoded to `application/json` and must negotiate `v2` |
| `accounts` | `ai-workspace-services/accounts`<br>(`origin/main` `72007a37`; local branch `feat/overlay-runtime-observations` `c942db5e`) | `domain.go` defines `PolicyArtifact`/`PolicyRule`; `service.go` offers `AdminPolicy`/`AdminUpdatePolicy` (persisting `overlay_networks.policy_json` and bumping `config_generation`) and `PolicyArtifact` endpoints; `api/overlay_admin.go` serves `GET`/`PUT /api/overlay/v1/admin/networks/:networkID/policy` | `GatewaySignedConfig` does not embed `Policy` (no `v2` negotiation or `ConnectionMode` pass-through); `AdminUpdatePolicy` lacks semantic rule validation and audit writes; no `/policy/explain` dry-run API |
| `portal` | `ai-workspace-service/portal`<br>(`main` `9933f0a`) | `src/app/api/xconnect-zero/[...segments]/route.ts` (lines 75–81) proxies `GET`/`PUT /networks/:networkID/policy` -> `/admin/networks/:networkID/policy`; `xconnect-zero-node-management.tsx` already has the `configuration` tab | `route.ts` lacks `/networks/:networkID/policy/explain`; `src/lib/xconnectZero.ts` lacks Policy TS types; `Configuration Management` tab lacks isolation toggle, rule editor, and simulator |
| `knowledge` | `ai-workspace-service/knowledge`<br>(`main` `4caf841`) | `docs/reference/xconnect-zero-control-data-plane/` contains whitepapers `01`–`07` | Add this Gateway forwarding policy enforcer & console self-service plan |

> [!WARNING]
> **P0 Prerequisite Infrastructure Risk (Persistent Signing Key in Prod)**:
> On `prod-k3s-v6` (`152.32.131.48`), if `web-saas-accounts-primary` does not receive a persistent `XCONNECT_OVERLAY_SIGNING_PRIVATE_KEY` from Secret `web-saas-secrets-primary`, every Pod restart generates a fresh in-memory Ed25519 keypair (`zero-signing-current`), causing edge `XConnect-Gateway` nodes to fail verification with `gateway config signature is not trusted` until re-`join`ed. **Pin this key before Step 1 reaches production.**

---

## 2. End-to-End Target Architecture and Data Flow

```mermaid
flowchart TD
    UI["console.svc.plus /panel/xconnect-zero (Configuration tab)"]
    BFF["portal BFF: /api/xconnect-zero/networks/:id/policy & explain"]
    API["accounts control plane: overlay_admin.go + overlay/service.go"]
    DB["PostgreSQL: overlay_networks.policy_json + config_generation + audit_logs"]
    AGENT["xconnect-edge-agent (role: xconnect-gateway): gateway_syncer.go"]
    GW["XConnect-Gateway: apply --config signed-config.json"]
    COMP["internal/policy Compiler: device_id -> Peers WireGuardAddress"]
    FW["Linux kernel iptables-nft: FORWARD -> XCONNECT_ZERO_FWD"]
    TELEM["runtime/telemetry.json & POST /signed-config/:generation/ack"]

    UI -->|"PUT policy / POST explain"| BFF
    BFF -->|"Bearer Session + owner scope"| API
    API -->|"Validate + save + generation+1 + audit"| DB
    AGENT -->|"GET /gateway/signed-config (Accept: v2)"| API
    API -->|"Ed25519-signed v2 snapshot (Peers + Policy)"| AGENT
    AGENT -->|"Write signed-config.json & invoke apply"| GW
    GW -->|"Offline verify + resolve dynamic IPs"| COMP
    COMP -->|"iptables-restore --noflush"| FW
    GW -->|"Write applied_policy_revision"| TELEM
    AGENT -->|"Return generation ACK"| API
    API -->|"Drive Policy Converged badge in UI"| UI
```

### Key Design Decisions

1. **Why embed `Policy` in `GatewaySignedConfig` v2 instead of fetching `/policy-artifacts` separately like `One`?**
   - Gateway enforces **source/destination WireGuard IP** forwarding rules in kernel space. Fetching `Peers` and `PolicyArtifact` via two separate HTTP calls invites generation skew where a policy references a new `device_id` before `Peers` includes it.
   - Bundling `Policy` and `Peers` inside one Ed25519-signed `GatewaySignedConfig` (v2) preserves the **single-file, zero-network-IO, atomic verification, single-generation consistency** data-plane boundary between `xconnect-edge-agent` and `xconnect-gateway apply`.
2. **Why default to `DefaultAction = "deny"` (Zero Trust micro-segmentation)?**
   - When personal laptops (macOS) and automated ops containers (e.g., Grok Bot) share a tenant overlay, default full-mesh magnifies lateral-movement blast radius.
   - `accounts`'s `defaultPolicyArtifact()` already defaults to `DefaultAction: "deny"`; `ACCEPT` rules appear in `XCONNECT_ZERO_FWD` only when an admin enables full-mesh or defines explicit `device_id -> device_id` protocol/port rules.

---

## 3. Wire Contracts and Firewall Enforcer Design

### 3.1 Gateway Signed Config v2 Contract (`GatewaySignedConfig` v2)

Add the media type constant and `SchemaVersion: 2` signing rules identically across `accounts`, `xconnect-edge-agent`, and `XConnect-Gateway`:

- **Content negotiation header**:
  - `GatewaySignedConfigV2MediaType = "application/vnd.xconnect.gateway-config.v2+json"`
  - When `Accept` includes this v2 media type, `accounts` returns `schema_version: 2` carrying `connection_mode` and embedded `policy`.
  - When legacy Gateways/Agents send only `Accept: application/json`, `accounts` returns `schema_version: 1` omitting new fields (`Policy == nil`), keeping legacy `decoder.DisallowUnknownFields()` 100% happy.

```json
{
  "schema_version": 2,
  "role": "gateway",
  "config_id": "net_prod_01:gw_ph_01:42",
  "network_id": "net_prod_01",
  "gateway_id": "gw_ph_01",
  "generation": 42,
  "issued_at": "2026-11-22T06:30:00Z",
  "expires_at": "2026-11-22T07:00:00Z",
  "connection_mode": "wg_vless_l3",
  "interface_name": "xconzero0",
  "address": "10.66.0.1/32",
  "listen_port": 51820,
  "mtu": 1420,
  "peers": [
    {
      "device_id": "macbook-pro",
      "wireguard_public_key": "...",
      "wireguard_address": "10.66.0.2/32",
      "allowed_ips": "10.66.0.2/32"
    },
    {
      "device_id": "grok-bot",
      "wireguard_public_key": "...",
      "wireguard_address": "10.66.0.4/32",
      "allowed_ips": "10.66.0.4/32"
    }
  ],
  "transport": { "...": "..." },
  "mesh": null,
  "policy": {
    "schema_version": 1,
    "compiler_version": "xconnect-policy-v1",
    "network_id": "net_prod_01",
    "revision": 42,
    "default_action": "deny",
    "protected_flows": [
      "control:controller-session",
      "control:gateway-apply-result",
      "control:gateway-heartbeat",
      "control:gateway-policy-artifact",
      "control:gateway-snapshot"
    ],
    "rules": [
      {
        "id": "allow-mac-to-grok-ssh-icmp",
        "action": "allow",
        "source_devices": ["macbook-pro"],
        "destination_devices": ["grok-bot"],
        "protocols": ["icmp", "tcp"],
        "ports": [22, 8080]
      }
    ]
  },
  "signature": {
    "algorithm": "Ed25519",
    "key_id": "zero-signing-current",
    "value": "..."
  }
}
```

#### Ed25519 Backward-Compatibility Constraints

- **`SchemaVersion == 1`**: signed payload matches existing `gatewaySigningBytes` in `accounts/internal/overlay/service.go` (`SchemaVersion`, `Role`, `ConfigID`, `NetworkID`, `GatewayID`, `Generation`, `IssuedAt`, `ExpiresAt`, `InterfaceName`, `Address`, `ListenPort`, `MTU`, `Peers`, `Transport`, `Mesh`), plus non-empty `ConnectionMode` check.
- **`SchemaVersion == 2`**: signed payload additionally covers `ConnectionMode` and the full `Policy` object. `Verify()` rejects downgrade attempts (e.g., if `Policy != nil`, `SchemaVersion` must equal `2`).

---

### 3.2 `PolicyArtifact` / `PolicyRule` Validation and Evaluation Semantics

| Field / Attribute | Allowed Values & Validation | Evaluation Semantics |
| :--- | :--- | :--- |
| `default_action` | `"deny"` (default) or `"allow"` | Fallback action when no explicit rule matches |
| `rules` | Up to **200** rules; order-sensitive; unique non-empty `id` per network (`^[a-zA-Z0-9][a-zA-Z0-9._:-]{0,63}$`) | **First-Match-Wins** (top to bottom) |
| `action` | `"allow"` or `"deny"` | Action enum |
| `source_devices` / `destination_devices` | At least 1 entry: `"*"`, registered `device_id` in the network, or own `gateway_id`. Offline/revoked devices absent from `Peers` **may remain in policy (with warning); Gateway compiler skips unresolved entries without blocking other rules** | Cartesian match: any `src in source_devices` and `dst in destination_devices` |
| `protocols` | Empty slice equals `["all"]`; enum: `"all"`, `"tcp"`, `"udp"`, `"icmp"` | `"all"` matches all L3/L4 protocols including ICMP |
| `ports` | Integers `1..65535`; allowed only when `protocols` includes `"tcp"`, `"udp"`, or `"all"`; **pure `"icmp"` rules reject `ports`** | If `protocols` includes `"all"` with non-empty `ports`, compiler splits into `tcp` + `udp` (`iptables` requires `-p tcp`/`-p udp` for `--dport`); chunks at 15 ports per `-m multiport --dports` rule |
| `protected_flows` | Preserved server-side (auto-filled with the 5 default control flows when omitted) | Control-plane flows stay unblocked |

---

### 3.3 `XConnect-Gateway` Policy Compiler and Atomic `iptables` Enforcer

#### Why `iptables` + `iptables-restore --noflush`?

1. `XConnect-Gateway/Dockerfile` is built on `debian:bookworm-slim` and already ships `iptables` (without `nftables` CLI).
2. On Bookworm and Ubuntu 22.04+ hosts (e.g., `ph-xconnect.svc.plus`), `iptables` uses the `iptables-nft` backend natively, requiring zero extra packages.
3. `iptables-restore --noflush` swaps the entire custom chain in a single atomic call, eliminating transient rule gaps compared to sequential `iptables -A`.

#### Package Layout (`XConnect-Gateway/internal/policy/`)

```text
XConnect-Gateway/internal/policy/
├── compiler.go        # Pure compiler: Compile(iface string, peers []gateway.Peer, policy *gateway.PolicyArtifact)
├── compiler_test.go   # Unit tests: default deny/allow, wildcard *, IPv4/IPv6, 15-port chunking, skip unresolved peers, deterministic digest
├── enforcer_linux.go  # Linux enforcer: ip_forward=1, iptables-restore --noflush, FORWARD pos 1 jump, clean Teardown
└── enforcer_stub.go   # Non-Linux stub (e.g., macOS dev) so cross-platform go test ./... passes
```

#### Compiled `XCONNECT_ZERO_FWD` Atomic Ruleset Template

```text
*filter
:XCONNECT_ZERO_FWD - [0:0]
-F XCONNECT_ZERO_FWD
# 1. Allow stateful return traffic first (one-way A -> B rules don't need duplicate reverse rules)
-A XCONNECT_ZERO_FWD -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
-A XCONNECT_ZERO_FWD -m conntrack --ctstate INVALID -j DROP
# 2. User rules in order (dynamic 10.66.0.x/32 resolved from device_id, with traceable comments)
-A XCONNECT_ZERO_FWD -s 10.66.0.2/32 -d 10.66.0.4/32 -p icmp -m comment --comment "xcz:rev=42:rule=allow-mac-to-grok-ssh-icmp" -j ACCEPT
-A XCONNECT_ZERO_FWD -s 10.66.0.2/32 -d 10.66.0.4/32 -p tcp -m multiport --dports 22,8080 -m comment --comment "xcz:rev=42:rule=allow-mac-to-grok-ssh-icmp" -j ACCEPT
# 3. Default fallback: -j ACCEPT when policy.default_action == "allow", else fail-closed -j DROP
-A XCONNECT_ZERO_FWD -m comment --comment "xcz:rev=42:default=deny" -j DROP
COMMIT
```

#### Safe Host Hook & Teardown Rules

- **Idempotent hook (on every `apply`)**:
  1. Ensure IPv4 forwarding: read `/proc/sys/net/ipv4/ip_forward`, write `"1"` if not `"1"` (optionally `sysctl -w net.ipv4.ip_forward=1`).
  2. Run `iptables-restore --noflush` to atomically replace `XCONNECT_ZERO_FWD`.
  3. Check `iptables -C FORWARD -i <iface> -o <iface> -j XCONNECT_ZERO_FWD`: if missing, run `iptables -I FORWARD 1 -i <iface> -o <iface> -j XCONNECT_ZERO_FWD`; if present but not at rule position `1` (preventing manual `-A FORWARD -i xconzero0 -o xconzero0 -j ACCEPT` from shadowing it), delete and re-insert at position `1`.
  4. Compare compiled digest against `runtime/policy-applied.sha256` to skip no-op reloads and update telemetry.
- **Fail-closed fallback**:
  - When `cfg.Policy == nil` (e.g., speaking to an older `SchemaVersion == 1` control plane), Gateway **compiles a default-deny ruleset** (`ESTABLISHED,RELATED` allowed, everything else `-j DROP`). Upgrade the control plane before enabling the enforcer to avoid disrupting live flows (see Section 5).
- **Clean teardown (`xconnect-gateway down`)**:
  - Loop-remove all `-D FORWARD -i <iface> -o <iface> -j XCONNECT_ZERO_FWD`, then `-F XCONNECT_ZERO_FWD` and `-X XCONNECT_ZERO_FWD`, leaving zero leftover host rules.
- **State & telemetry additions (`internal/gateway/state.go` & `telemetry.go`)**:
  - Add `AppliedPolicyRevision uint64` and `AppliedPolicyDigest string` to `State`.
  - Add `PolicyRevision uint64`, `PolicyDefaultAction string`, `PolicyRuleCount int`, and `PolicyDigest string` to `GatewayTelemetry`, shipped via `xconnect-edge-agent`.

---

### 3.4 `accounts` Policy Explain Dry-Run API Contract

Add `POST /api/overlay/v1/admin/networks/:networkID/policy/explain` so the console can simulate in milliseconds which rule matches any source/destination/protocol/port tuple before or after saving:

- **Request Body**:
  ```json
  {
    "source_device_id": "macbook-pro",
    "destination_device_id": "grok-bot",
    "protocol": "tcp",
    "port": 8080,
    "policy": { "...optional unsaved draft PolicyArtifact..." }
  }
  ```
- **Response Body (`200 OK`)**:
  ```json
  {
    "decision": "allow",
    "matched_rule_id": "allow-mac-to-grok-ssh-icmp",
    "reason": "matched_rule",
    "source_ip": "10.66.0.2/32",
    "destination_ip": "10.66.0.4/32",
    "policy_revision": 42
  }
  ```

---

### 3.5 `portal` BFF and `/panel/xconnect-zero` UI Integration

- **BFF routes** (`src/app/api/xconnect-zero/[...segments]/route.ts`):
  - `GET /networks/:networkID/policy` and `PUT /networks/:networkID/policy` **already exist** (lines 75–81).
  - Add `POST /networks/:networkID/policy/explain` mapping to `/admin/networks/${encodeURIComponent(segments[1])}/policy/explain` gated by `permissionXConnectZeroRead` (read-only simulation) / `permissionXConnectZeroManage` (writes).
  - Pass upstream `404` through on `PUT /networks/:networkID/policy` instead of swallowing it as `control_plane_unavailable`.
- **Console UI (`xconnect-zero-node-management.tsx` -> `page === "configuration"` tab)**:
  Insert a non-intrusive third card **`Inter-Node Access Control Policy (Zero Trust ACL)`** between `Gateway / One Overlay Network Mode` and `Account Authorization Bindings`:
  1. **Global default policy radio cards**:
     - **Zero Trust Node Isolation (`default_action: "deny"`, recommended)**: allow only explicit rules; drop all other inter-node traffic.
     - **Full-Mesh Trust (`default_action: "allow"`)**: Tailscale-like default mesh with optional `deny` blocklist rules.
     - Header **convergence badge**: compares `network.config_generation` vs. Gateway's `applied_generation`, showing `Converged (Rev 42)` or `Syncing...` (clickable refresh).
  2. **Fine-grained ACL rule list (First-Match-Wins)**:
     - Source/destination multi-selects display **`Device Name · 10.66.0.x`** or **`All Devices (*)`** while submitting only stable `device_id` or `"*"`.
     - Quick templates (e.g., "Allow Ping (ICMP) only", "Allow ops host to all ports"), row move up/down (priority), protocol (`ALL / TCP / UDP / ICMP`), comma-separated ports (`22,80,8080`), and action (`Allow / Deny`).
     - Sticky footer with "Discard / Save & Push to Gateway", noting `config_generation` incremented and convergence expected within ~60s.
  3. **Connectivity simulator (Policy Explain)**:
     - Select `[Source] -> [Destination] + [Protocol] + [Port]` and call `POST /api/xconnect-zero/networks/:id/policy/explain`, highlighting the matched rule ID and reason to quickly separate "control-plane deny" from "edge node offline / local firewall".

---

## 4. Phased Executable Task Breakdown

| Phase | Task ID | Repo | Recommended Branch | Files & Symbols | Machine-Verifiable Acceptance |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P0** | `Task P0-K1` | `gitops` / prod cluster | `ops/persist-overlay-signing-key` | Inject `XCONNECT_OVERLAY_SIGNING_PRIVATE_KEY` into `prod-k3s-v6` Secret `web-saas-secrets-primary` | Restarting `web-saas-accounts-primary` leaves `/api/overlay/v1/signing-keys` fingerprint unchanged |
| **Step 1** | `Task S1-G1` | `XConnect-Gateway` | `feat/gateway-policy-enforcer` | `internal/gateway/contract.go`, `client.go`, `contract_test.go`, `client_test.go` | Pull `#28`/`#29` first; `Config` supports `SchemaVersion: 1|2` & `Policy *PolicyArtifact`; `Client.Config` sends `Accept: application/vnd.xconnect.gateway-config.v2+json, application/json`; `go test ./internal/gateway` passes |
| **Step 1** | `Task S1-G2` | `XConnect-Gateway` | `feat/gateway-policy-enforcer` | `internal/policy/compiler.go`, `compiler_test.go`, `enforcer_linux.go`, `enforcer_stub.go` | Tests cover dynamic IP, `*`, 15-port chunking, rejecting ICMP ports, skipping unresolved peers, v1 fail-closed deny; generates safe `iptables-restore --noflush` without touching host chains |
| **Step 1** | `Task S1-G3` | `XConnect-Gateway` | `feat/gateway-policy-enforcer` | `cmd/xconnect-gateway/main.go`, `cmd/xconnect-gateway/apply_test.go`, `internal/gateway/state.go`, `telemetry.go` | `applyCmd` atomically applies `XCONNECT_ZERO_FWD`, records `AppliedPolicyRevision`/`Digest` & `GatewayTelemetry`; `down` cleans jump & chain; `CGO_ENABLED=0 GOARCH=amd64 GOOS=linux go build ./cmd/xconnect-gateway` and tests pass |
| **Step 1** | `Task S1-A1` | `accounts` | `feat/gateway-policy-v2` | `internal/overlay/domain.go`, `service.go`, `http.go`, `http_test.go` | `GatewaySignedConfig` adds `ConnectionMode` & `Policy *PolicyArtifact`; `GatewayConfig` & `gatewaySigningBytes` negotiate v1/v2 via `Accept`; tests cover legacy v1 (no extra fields) and v2 Ed25519 verify |
| **Step 1** | `Task S1-E1` | `xconnect-edge-agent` | `feat/gateway-policy-sync` | `internal/agentmode/gateway_syncer.go`, `gateway_syncer_test.go` | `gatewaySignedConfig` supports `SchemaVersion: 2` + `Policy` verification; sends `Accept` v2; forwards policy-bearing `signed-config.json` unchanged to `xconnect-gateway apply`; `go test ./internal/agentmode/...` passes |
| **Step 2** | `Task S2-A2` | `accounts` | `feat/overlay-policy-explain` | `internal/overlay/service.go`, `api/overlay_admin.go`, `internal/store/store.go` | `AdminUpdatePolicy` enforces rule length, unique IDs, device ownership, and ICMP port ban, preserves `ProtectedFlows`, and writes audit `overlay.network.policy_update` |
| **Step 2** | `Task S2-A3` | `accounts` | `feat/overlay-policy-explain` | `internal/overlay/policy_explain.go`, `api/overlay_admin.go`, `overlay_test` | Add `POST /api/overlay/v1/admin/networks/:networkID/policy/explain` reusing the shared evaluator and returning matched rule ID + resolved IPs |
| **Step 2** | `Task S2-P1` | `portal` | `feat/xzero-policy-ui` | `src/app/api/xconnect-zero/[...segments]/route.ts`, `route.test.ts`, `src/lib/xconnectZero.ts` | Register `POST /networks/:networkID/policy/explain` BFF proxy and `XConnectZeroPolicy*` types; route tests pass |
| **Step 3** | `Task S3-P2` | `portal` | `feat/xzero-policy-ui` | `src/modules/extensions/builtin/xconnect-zero/routes/xconnect-zero-node-management.tsx` | Wire default policy mode switch card and convergence badge in `Configuration` tab (layout preserved) |
| **Step 3** | `Task S3-P3` | `portal` | `feat/xzero-policy-ui` | Same | Wire visual rule editor (`device_id` selectors, protocol/port validation, reorder, save/reset) |
| **Step 3** | `Task S3-P4` | `portal` | `feat/xzero-policy-ui` | Same + `.test.tsx` | Wire Policy Explain dry-run simulator form, highlighted match card, and interaction unit tests |

---

## 5. Pilot Acceptance Matrix (`ph-xconnect.svc.plus`) and Zero-Downtime Rollout Order

### 5.1 Strict Rolling Upgrade Order (Avoiding `DisallowUnknownFields` Crashes)

1. **Step 0 (`Task P0-K1`)**: Persist `XCONNECT_OVERLAY_SIGNING_PRIVATE_KEY` on `prod-k3s-v6`.
2. **Step 1A (`Task S1-A1`)**: Deploy `accounts` first (negotiating v1/v2 via `Accept`). Existing Gateways/Agents continue requesting v1 with zero impact.
3. **Step 1B (`Task S1-G1..G3` + `Task S1-E1`)**: Build and deploy new `XConnect-Gateway` and `xconnect-edge-agent` onto pilot node `ph-xconnect.svc.plus`.
4. **Step 1C (Remove manual rule & pilot sign-off)**: Confirm `-i xconzero0 -o xconzero0 -j XCONNECT_ZERO_FWD` sits at `FORWARD` rule `1` and behaves as expected, then delete the manual `-A FORWARD -i xconzero0 -o xconzero0 -j ACCEPT`.
5. **Step 2 & Step 3 (`accounts` Explain + `portal` UI)**: Enable self-service controls in the `Configuration` tab.

### 5.2 `ph-xconnect.svc.plus` Live Acceptance Matrix

Using dynamically assigned `macbook-pro` (`10.66.0.2`), `gw_ph_01` (`10.66.0.1`), and `grok-bot` (`10.66.0.4`) (IPs come dynamically from `Peers`, never hardcoded):

| Case | Policy Config | `mac (10.66.0.2)` -> `gw (10.66.0.1)` | `mac (10.66.0.2)` -> `bot (10.66.0.4)` | `bot (10.66.0.4)` -> `mac (10.66.0.2)` | Focus |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T1** | `default_action: "deny"`, empty `rules` | `ping` OK (gateway INPUT) | `ping` timeout, `TCP 8080` dropped | `ping` timeout | Default fail-closed micro-segmentation; gateway control plane intact |
| **T2** | `default: "deny"` + Rule1 `allow mac -> bot [icmp]` | OK | **`ping` OK**, `TCP 8080` dropped | Replies OK; bot-initiated `ping mac` times out (`conntrack ESTABLISHED`) | Protocol isolation & stateful return path |
| **T3** | `default: "deny"` + Rule2 `allow mac -> bot [tcp:8080]` | OK | `TCP 8080` OK, `TCP 22` dropped | Replies OK | Exact port / multiport allow |
| **T4** | `default_action: "allow"` + Rule1 `deny bot -> mac [all]` | OK | One-way/return per match | Bot-initiated traffic blocked | First-Match-Wins & blocklist semantics |
| **T5** | `default_action: "allow"`, empty `rules` | OK | Full reachability | Full reachability | Full-mesh quick mode |
| **T6** | Run `xconnect-gateway down` + inspect host | — | Jump removed, `XCONNECT_ZERO_FWD` deleted, `f2b-table`/SSH untouched | — | Clean rollback & zero host contamination |

### 5.3 Emergency Rollback Plan (< 30 Seconds)

- If a bad policy disrupts traffic:
  1. **Control-plane rollback**: switch network `default_action` back to `"allow"` in the console (`generation + 1`; converges via `xconnect-edge-agent` in ~30–60s).
  2. **Immediate edge escape hatch**: remove the jump on the Gateway host and restore temporary allow:
     ```bash
     iptables -D FORWARD -i xconzero0 -o xconzero0 -j XCONNECT_ZERO_FWD
     iptables -I FORWARD 1 -i xconzero0 -o xconzero0 -j ACCEPT
     ```
