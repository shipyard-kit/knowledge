---
title: XConnect Zero / Gateway / One Phase 1 Closed-Loop Plan and Implementation Record
description: 'Updated: 2026-09-07 | Status: Phase 1 code and cloud integration pipeline are built; live AWS Spot apply is currently blocked by the live Vault JWT role allowlist.'
entity: xconnect-zero
doc_type: reference
lang: en
status: published
slug: xconnect-zero-one-gateway-plan
tags:
  - xconnect-zero
  - architecture
---

# XConnect Zero / Gateway / One Phase 1 Closed-Loop Plan and Implementation Record

Updated: 2026-09-07  
Status: Phase 1 code and cloud integration pipeline are built; live AWS Spot apply is currently blocked by the live Vault JWT role allowlist.

## 1. Phase 1 Objective

The Phase 1 objective is to complete an end-to-end run with one official XConnect Zero, one XConnect-Gateway, and at least two Linux XConnect One managed clients:

```text
XConnect Zero
├── accounts: authoritative API, devices, networks, policies, signed configs
└── portal: Zero admin WebUI

XConnect-Gateway
└── standalone Linux relay/service: forwarding, WireGuard/Xray, policy enforcement

XConnect One
└── standalone Linux controlled-client CLI:
    sync → generate config → start WireGuard/Xray → join private network
```

The end goal is not to embed the CLI inside `xconnect-app`, but to keep the One CLI and `xconnect-app` independent as products and codebases, composable through an optional plugin extension.

Phase 1 must prove real enrollment, connectivity, renewal, revocation, and service reachability before expanding to desktop and mobile.

## 2. Product Boundaries

### XConnect Zero

Zero is the single centralized control plane and configuration source, composed of two parts:

- `accounts`: authoritative persistent API managing organizations, networks, devices, invitations, address leases, device sessions, policies, signed configs, and audits.
- `portal`: Zero admin WebUI used by administrators to manage Gateways, One devices, networks, policies, and signed configs.

Zero owns "who may join, what config they receive, and what permissions they hold"; it does not replace the WireGuard/Xray runtime on nodes.

### XConnect-Gateway

Gateway is a standalone Linux server node with role `relay/service`, deployed on a self-hosted VPS or EC2 instance:

- Runs external WireGuard and Xray processes.
- Acts as the relay between One and private networks/services.
- Applies Zero-issued Gateway relay/service projections, peers, and ACLs.
- Handles forwarding, policy enforcement, health reporting, and post-revocation access blocking.
- Never runs the network data plane on Cloud Run, Cloudflare Workers, or other serverless/edge functions.

### XConnect One

One is an independent Linux managed client product with role `controlled-client`:

- Independently installed, built, versioned, and released.
- Does not require installing or running `xconnect-app`.
- Fetches invitations, device credentials, and signed configs from Zero.
- Generates/verifies configs locally, starts external WireGuard/Xray, and joins the Zero Trust private network.
- Manages local device identity, session, connection lifecycle, renewal, revocation response, and diagnostics.

Phase 1 CLI baseline:

```text
xconnect join <invite>
xconnect status --json
xconnect sync
xconnect diagnose
xconnect credential rotate
xconnect leave
```

### XConnect App

`xconnect-app` remains independent:

- Continues maintaining the GUI client, connection engine, platform host, and plugin management.
- Does not duplicate One's join/session state machine.
- Does not depend directly on CLI internals, internal databases, or plaintext credentials.
- Optionally integrates One via a versioned plugin interface.
- Existing App features continue working unchanged when the One plugin is disabled.

Composition:

```text
XConnect Zero
      ↑ Control-plane API
XConnect One Core
      ├── One CLI: standalone usage
      └── One plugin adapter: pluggable into xconnect-app
                              └── UI / platform host capabilities
```

Phase 1 plugin interface exposes only join, leave, sync, status, and diagnose; the App must not treat installing the CLI as an implicit dependency.

## 3. Configuration Flow and State Model

Both Gateway and One configurations originate from Zero as role-specific projections:

```text
Administrator
  ↓
portal
  ↓
accounts (single source of truth)
  ├── Gateway relay/service signed projection
  └── One controlled-client signed config
```

The experimental `xconnect-zero-lab` is strictly for disposable cloud integration debugging and API/runtime contract testing—not the authoritative Accounts API, Portal, or production config source.

Distinguish three distinct states:

1. `registered`: device enrolled and holds a valid identity.
2. `config_applied`: signed config verified and applied to the local runtime.
3. `reachable`: authorized private service successfully reached over real WireGuard/Xray path.

Device joins must never produce Git commits or trigger Ansible; GitOps owns environments, Zero DB owns runtime state.

## 4. Phase 1 Closed-Loop Sequence

```mermaid
sequenceDiagram
    participant A as Admin
    participant P as Zero Portal
    participant Z as Zero Accounts
    participant G as XConnect-Gateway
    participant C as XConnect One CLI
    participant S as Private Test Service

    A->>P: Create network, policy, Gateway/One devices & one-time invite
    P->>Z: Write authoritative resources
    C->>C: Generate device identity & keys
    C->>Z: Redeem invite & enroll One device
    Z-->>C: Device session & signed config
    Z-->>G: Gateway relay/service signed projection
    G->>G: Verify & apply Peer/ACL
    C->>C: Verify, render config, start WireGuard/Xray
    C->>G: Establish relay tunnel
    C->>S: Access authorized private service
    C->>Z: Report applied version, health & ACK
    A->>P: Revoke device
    P->>Z: Persist revocation
    Z-->>G: Remove Peer/ACL
    G->>G: Confirm revocation applied
    C->>S: Access denied
```

## 5. Repository Responsibility Assignment

| Repository | Phase 1 Responsibility | Key Deliverables |
|---|---|---|
| `ai-workspace-xstream/accounts` | Authoritative XConnect Zero control plane | Networks, devices, invites, address leases, device sessions, policies, signed configs, Gateway projections, ACKs, audits |
| `ai-workspace-xstream/portal` | Zero admin WebUI | `/panel/xconnect-zero`, Gateway/One management, network/policy/signing config entrypoints, permissions & empty states |
| `ai-workspace-xstream/XConnect-One` | Standalone One product | CLI, device identity, join/session, signature verification, policy consumption, Linux WireGuard/Xray runtime, install/upgrade |
| `ai-workspace-xstream/xconnect-app` | Standalone GUI client | Existing connectivity, plugin manager, platform host, One plugin adapter (no One core logic) |
| `ai-workspace-infra/iac_modules` | Reusable infrastructure | VPC, Spot EC2, network constraints, input validation, Gateway/One resources & outputs |
| `ai-workspace-infra/playbooks` | Host OS delivery | WireGuard/Xray/Agent install, systemd, permissions, forwarding, firewall, upgrade & verification |
| `ai-workspace-infra/gitops` | Desired environment state | Zero/Gateway/One topology, pinned versions, CIDRs, domains, secret references |
| `ai-workspace-infra/platform-ops-toolkit` | Cross-repo orchestration & verification | Pinned SHAs, OIDC/Vault, build, Terraform, SSH bootstrap, real-traffic checks & cleanup |

Boundary principles:

- GitOps manages "what gets deployed, which version, and allowed network ranges."
- Zero DB manages "who joined, device public keys, IPs, sessions, policies, and revocations."
- Gateway enforces dynamic network policies and reports applied state.
- One CLI manages local keys, configs, process lifecycle, and diagnostics.
- IaC stores neither live device registrations nor secrets.

## 6. Authoritative Zero API

The API preserves compatibility with the existing `/api/overlay/v1` protocol; rebranding to XConnect Zero does not alter established technical paths.

Current contract coverage:

```text
POST /api/overlay/v1/join-tokens/exchange
POST /api/overlay/v1/device/session
GET  /api/overlay/v1/enrollment/signed-config
POST /api/overlay/v1/enrollment/signed-config/{generation}/ack
POST /api/overlay/v1/device/credential/rotate
POST /api/overlay/v1/device/revoke
GET  /api/overlay/v1/signing-keys
GET  /api/overlay/v1/signed-config
GET  /api/overlay/v1/gateway/signed-config
```

Core objects:

| Object | Phase 1 Behavior |
|---|---|
| `Network` | Address pool, org ownership, default-deny policy, Gateway binding |
| `Invite` | TTL, max uses, network/role constraint, atomic single-use redemption |
| `Device` | Stable ID, public key, platform, role, status, credential version |
| `AddressLease` | Transactional allocation, uniqueness constraint, post-revocation reclamation rules |
| `DeviceSession` | Exchanges durable credential for short-lived session scoped to device/network/permissions |
| `Policy` | Default-deny; Phase 1 authorizes destination CIDRs, protocols, and ports |
| `Config/Snapshot` | Signature, generation, expiry, device/node binding, apply receipt |
| `Audit` | Invites, enrollments, policy edits, rotations, revocations, and failures |

Contract details to freeze: canonical signing bytes, generation semantics, error codes, idempotency keys, rotation window, revocation propagation, ACK semantics, and offline grace TTL when control plane is unreachable.

## 7. Gateway and One Runtime Baseline

Both share the same standalone Linux runtime principles:

- External WireGuard process (never embedded in CLI or Portal).
- External Xray process driven by Zero signed configuration.
- Supervised by systemd with auto-restart and tightened config file permissions.
- Runtime state and ACKs report back to Zero.
- Secrets reside only in Vault, protected runtime files, or OS secure storage.

Role differences:

| Dimension | Gateway | One |
|---|---|---|
| Zero role | `relay/service` | `controlled-client` |
| Direction | Relay & service node | Managed client |
| Runtime | WireGuard/Xray, forwarding, ACL, private service probe | WireGuard/Xray, CLI lifecycle, private access |
| Config projection | Peer/ACL/relay/service | Device config/policy/client endpoint |
| Deployment | Self-hosted VPS or EC2 | Managed Linux host (Phase 1 AWS Spot lab) |
| Public UDP | Closed by default | No public listener needed |

## 8. Cloud Integration Topology

UAT Spot lab:

```text
AWS ap-northeast-1 (reuses UAT account, default VPC/subnet)
├── XConnect One Gateway: t4g.small ARM64, 2C2G, one-time Spot, 1h, role=relay
    │   ├── external WireGuard
    │   ├── external Xray TLS 443
    │   ├── temporary lab controller 8443 (debug only)
    │   └── private probe 10.77.0.1:8080
└── XConnect One Linux client CLI: t4g.micro ARM64, 2C1G, one-time Spot, 1h, role=controlled-client
```

Default rules:

- Both Gateway and One run on AWS Spot EC2.
- Do not create a second control plane or VPC; attach to existing UAT default VPC/subnet preferring private transit.
- SSH allows only the GitHub runner's current `/32`.
- Gateway TLS/API allows only the controlled client security group.
- Public WireGuard UDP `51820` stays closed by default.
- Never deploy Gateway to Cloud Run or Cloudflare Workers.
- This UAT check uses AWS Spot exclusively—do not initialize or read Vultr provider/credentials.

## 9. Vault and Identity Auth

GitHub Actions authenticates to Vault via GitHub OIDC JWT using target role:

```text
github-actions-platform-ops-toolkit-uat-xconnect-cloud-lab
```

Fixed paths:

| Purpose | Vault KV v2 API path |
|---|---|
| CI / Infrastructure | `kv/data/CICD/uat` |
| XConnect-One UAT runtime | `kv/data/uat/xconnect-one` |
| XConnect-One PROD runtime | `kv/data/prod/xconnect-one` |
| GitHub App | `kv/data/CICD/github-app/daily-snapshot` |

UAT runtime fields:

```text
ADMIN_TOKEN
SIGNING_KEY
VLESS_ID
```

Requirements:

- Secrets never enter Git, Terraform tfvars, Actions artifacts, plain logs, or diagnostic output.
- Only short-lived GitHub OIDC identities and the Vault JWT role may fetch secrets.
- Do not read `VULTR_API_KEY` during this UAT run.
- Vault role `job_workflow_ref` must match `xconnect-zero-cloud.yaml` exactly.
- Workflows never alter Vault roles or bypass JWT with static tokens.

## 10. Pipeline Execution Model

Stages of `platform-ops-toolkit/.github/workflows/xconnect-zero-cloud.yaml`:

1. Validate pinned immutable SHAs for IaC/GitOps plus release tags for XConnect-One/Xray.
2. Authenticate to Vault via GitHub OIDC JWT.
3. Read-only clone IaC/GitOps and fetch private XConnect-One Release via GitHub App.
4. Download and checksum-verify XConnect-One and official Xray releases; builds stay in each project's own CI.
5. Parse static GitOps UAT topology.
6. Obtain short-lived AWS OIDC credentials.
7. IaC module reuses the default UAT VPC/subnet, adding only `t4g.small` Spot Gateway, `t4g.micro` Spot One, and ephemeral security groups.
8. Bootstrap both Linux hosts over SSH.
9. Generate ephemeral CA and temporary runtime configs.
10. Execute real Gateway/One enrollment and data-plane checks.
11. On success, failure, or cancellation, run cleanup scoped strictly to this run.
12. Scheduled reaper clears expired leases if a runner vanishes.

No Terraform provisioners are used, and hosts are never folded into long-lived prod.

## 11. Phase 1 Live Acceptance Criteria

Retain verifiable end-to-end evidence rather than local readiness alone:

### Gateway

- `/etc/xconnect-lab/node-role` equals `relay`.
- `wg-quick@wg0` is active.
- External Xray service is active and listening on TLS `443`.
- Temporary Zero API TLS health returns expected auth status.
- Gateway sees a fresh WireGuard handshake from the One peer.
- Gateway route table contains `10.77.0.2/32 dev wg0`.

### One CLI

- `/etc/xconnect-lab/node-role` equals `controlled-client`.
- `join` consumes the one-time invite once; replays do not create duplicate registrations.
- `sync` verifies signature and generates configs.
- External WireGuard/Xray services are up.
- `status` and `diagnose` reflect live processes, sockets, and tunnel state.
- One sees a fresh handshake.

### Real Private Traffic

- One can ping `10.77.0.1`.
- One can reach Gateway private HTTP `10.77.0.1:8080`, returning this run's marker.
- Stopping the One tunnel causes the same HTTP request to fail.
- Unauthorized ports and CIDRs are dropped by Gateway default-deny.
- Revoking One removes its Peer/ACL from Gateway within target window even without client cooperation.
- Target Phase 1 revocation propagation is `< 60s`.

### Persistence and Recovery

- Restarting Zero preserves devices, IPs, consumed invites, and policies.
- Restarting or interrupting One recovers its session cleanly.
- Invalid signatures, stale generations, or expired configs are rejected.
- Failed Gateway updates keep the verified previous config and report failure.
- Lost responses during credential rotation can be retried safely.

## 12. Phased Delivery Roadmap

| Phase | Owning Repos | Exit Criteria |
|---|---|---|
| P0 Recovery & Alignment | accounts, XConnect-One, xconnect-app, iac_modules | Confirm prior work; freeze roles, APIs, and signing fixtures |
| P1 Minimal Zero Control Plane | accounts, portal | Persistent networks, invites, enrollments, signed configs, ACKs done |
| P1 Standalone One Loop | XConnect-One | Recoverable Linux join/sync/up/down/renew/revoke |
| P2 Dynamic Gateway Loop | accounts, playbooks, Gateway runtime | Peer/ACL projection, verify, rollback, and status reporting |
| P2 Test Lab | gitops, iac_modules, platform-ops-toolkit | Reproducible pinned-version Vault + AWS Spot disposable lab |
| P3 Policy & Revocation | All relevant repos | Passing real allow/deny/revoke evidence |
| P4 Release & Ops | accounts, XConnect-One, platform-ops-toolkit | Installers, backup/restore, upgrade/rollback, monitoring & runbooks |
| P5 App Plugin | xconnect-app, XConnect-One | Versioned plugin contract & matrix (does not block CLI Phase 1) |

After P0, Zero, One, and Gateway proceed in parallel, converging on live join, access, and revocation verification.

## 13. Completed Implementation and Commits

### XConnect-One

Standalone repository created with:

- Standalone Go CLI and `overlay` core.
- `sync`, signed config verification, external WireGuard/Xray runtime.
- Experimental Zero lab controller.
- Optional APP bridge JSON Lines protocol (App does not import One domain code).
- Linux amd64/arm64 builds, `go test`, `vet`, and race checks.

### accounts

[PR #2](https://github.com/ai-workspace-xstream/accounts/pull/2) merged:

- `internal/overlay` Zero domain/service/repository.
- GORM + PostgreSQL/SQLite test migrations.
- One invite/session/signed-config/policy/ACK APIs.
- Gateway `role=gateway` and Gateway signed-config API.
- One `role=one` strict JSON compatibility.
- Centralized Ed25519 signing; invites store hashes only.

### portal

[PR #1](https://github.com/ai-workspace-xstream/portal/pull/1) merged:

- Feature-flagged, protected `/panel/xconnect-zero`.
- Management views for Zero devices, networks, policies, and signed configs.
- Designates `accounts` as the sole central control plane.
- Never displays fake data, device credentials, private keys, or plaintext signed configs.

### Infrastructure and Pipelines

All PRs below merged:

- [iac_modules #270](https://github.com/ai-workspace-infra/iac_modules/pull/270): AWS Spot Gateway/One, ephemeral networking, role outputs, optional Vultr.
- [gitops #189](https://github.com/ai-workspace-infra/gitops/pull/189): Zero sources, Gateway/One roles, AWS Spot default topology.
- [platform-ops-toolkit #570](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/570): cloud lab pipeline and acceptance scripts.
- [platform-ops-toolkit #571](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/571): Vault workflow allowlist fix.

Related low-priority maintenance tracked in [xconnect-app issue #75](https://github.com/ai-workspace-xstream/xconnect-app/issues/75).

## 14. Current Live Execution Status

Live AWS apply runs attempted from `main`:

- [Run 34108361076](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/34108361076)
- [Run 34108471362](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/34108471362)
- [Run 34110178990](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/34110178990)
- [Run 34110239295](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/34110239295), attempts 1–4

Every run stopped at Vault JWT login with:

```text
claim "job_workflow_ref" does not match any associated bound claim values
```

Therefore, as of this document's update timestamp:

- AWS OIDC was never reached.
- Terraform apply never ran.
- No Gateway or One Spot instances were created.
- No live join, sync, WireGuard/Xray, ping/HTTP, or handshake tests ran.
- No AWS resources remain to clean up.

Pipeline code is ready; the remaining blocker is that the live Vault role must include:

```text
ai-workspace-infra/platform-ops-toolkit/.github/workflows/xconnect-zero-cloud.yaml@refs/heads/main
```

## 15. Next Action Checklist

1. Inspect the dedicated UAT role on the exact Vault URL and JWT mount used by GitHub Actions; confirm `job_workflow_ref` equals `xconnect-zero-cloud.yaml@refs/heads/main`.
2. If missing, run `scripts/create_vault_service_repo_roles.sh` from merged `platform-ops-toolkit/main`.
3. Confirm Terraform backend fields exist under `kv/data/CICD/uat`.
4. Confirm `ADMIN_TOKEN`, `SIGNING_KEY`, and `VLESS_ID` exist and are valid under `kv/data/uat/xconnect-one`.
5. Confirm GitHub App holds Contents read on `iac_modules`, `gitops`, and private `XConnect-One`.
6. Confirm AWS role `GithubAction_IAC_Deploy_Role` can query ARM64 AMIs, read default VPC/subnets, and create/delete ephemeral SGs and Spot EC2.
7. Re-run `XConnect Cloud Lab` `apply`.
8. Archive Gateway/One role, enrollment, signed config, handshake, private traffic, and tunnel-down evidence.
9. Confirm cleanup succeeded regardless of outcome and the dedicated Terraform state is empty.

## 16. Operations and Security Constraints

- Never commit live device state to GitOps.
- Never log tokens, private keys, Vault response bodies, or full configs.
- Never copy Vault, GitHub, or AWS credentials onto Gateway/One hosts.
- Never use unreviewed branch SHAs, `latest` images, or unpinned Xray versions.
- Treat Spot interruptions as expected; labs must be rebuildable.
- Config apply must be idempotent with rollback on failure.
- Bound offline grace TTL jointly with revocation SLO and config expiry—never retain permissions indefinitely.
- Production Gateways remain long-lived VPS/EC2 hosts; Spot is strictly for disposable cloud validation.

## 17. Portfolio and Release Boundaries

This technical track spans four collaborating yet independently advancing projects:

| Project | Current Positioning | Relationship to This Plan |
|---|---|---|
| **XConnect One** | Standalone managed-client CLI / Linux runtime (Phase 1 active) | Implements join, sync, renew, revoke, WireGuard/Xray, and Zero config consumption |
| **XConnect APP** | Standalone GUI client nearing release/store submission | Composes One via optional plugin; does not block CLI Phase 1 or host Zero control plane |
| **OpenPlatform** | Open-source solution | Captures publicly reusable connectivity, infra, and integration patterns isolated from private Zero state |
| **Xworkmate / AI Workspace** | Higher-level workspace product | Consumes connectivity/platform APIs without duplicating Zero's source of truth |

Release and dependency principles:

- All four projects are maintained, built, versioned, and released independently.
- XConnect APP store submissions must never gate XConnect One Linux or Zero control-plane delivery.
- OpenPlatform exposes only open-source-safe designs, interfaces, and deployments; credentials, policy state, and prod secrets stay in Zero.
- Xworkmate / AI Workspace consumes connectivity via stable APIs or plugin contracts—never copying One's state machine or Gateway's enforcer.
- Coordination occurs via version compatibility matrices, API contracts, and plugin protocols—not shared internal databases.

## 18. Historical Branches and Recovery Record

Initial local repository inspected:

```text
/Users/shenlan/workspaces/ai-workspace-xstream/xconnect-app
```

Read-only findings:

- Remote XConnect One branches still exist on GitHub; no wholesale remote loss occurred.
- Local working tree carried uncommitted edits to `Makefile`, iOS/macOS files, and Android `jniLibs`—user work that must not be overwritten, cleaned, or reset.
- No recoverable stashes existed.
- Local branch refs generally mapped to `origin`; keep pushed branch work distinct from unpushed local edits.

Key remote branches:

```text
codex/xconnect-overlay-productization
codex/xconnect-batch-00-docs
codex/xconnect-batch-01-product-plugin
codex/xconnect-batch-02-cli-join
codex/xconnect-batch-03-desktop-runtime
codex/xconnect-batch-04-invite-join
codex/xconnect-batch-04-signed-config-client
codex/xconnect-batch-05-mobile-enrollment
codex/xconnect-batch-06-cli-lifecycle-policy
codex/xconnect-batch-07-device-session
codex/xconnect-batch-08-signed-config-v2
```

Reusable capabilities:

| Branch | Recoverable Capability |
|---|---|
| batch-00 | Design and implementation docs |
| batch-01 | Product plugin direction |
| batch-02 | Resumable CLI Join |
| batch-03 | Desktop runtime |
| batch-04 | One-time invites & signed config client |
| batch-05 | Mobile enrollment |
| batch-06 | CLI lifecycle & policy interface |
| batch-07 | Durable device credential, session, rotation, leave |
| batch-08 | Signed config v2 & policy binding |

Because these branches are stacked, do not cherry-pick/merge them blindly as independent features. Notably, later doc commits on `batch-07` are not necessarily contained in `batch-08`; preserve source commits and tests when porting.

Current recovery strategy:

1. Port One core business logic cleanly from `xconnect-app` into `XConnect-One`, preserving commit provenance and tests.
2. Complete the Linux closed loop in the standalone One CLI first.
3. Keep `xconnect-app` independent, integrating One via a versioned plugin contract.
4. Keep historical branches as low-priority maintenance rather than deleting or rewriting them.

Tracked in [xconnect-app issue #75](https://github.com/ai-workspace-xstream/xconnect-app/issues/75).

## 19. Client Platform Expansion Roadmap

### Windows controlled-client CLI

Windows ships as an independent XConnect One controlled-client product:

- One Core owns Zero API, device identity, signed configs, policy, sessions, and lifecycle state machine.
- Windows CLI/service handles only OS runtime adaptation, WireGuard/Xray process supervision, routing, and diagnostics.
- Does not require `xconnect-app`.
- Ships via its own installer, versioning, and upgrade channel.
- Requires dedicated testing of Windows service privileges, reboot recovery, system proxy/routes, antivirus compatibility, and clean uninstall.

### macOS controlled-client CLI

macOS likewise stays an independent controlled-client product, isolating macOS permissions and networking as an adapter:

- One Core and CLI lifecycle remain App-independent.
- macOS runtime handles WireGuard/Xray, routing, elevation, Keychain/secure storage, and diagnostics.
- Evaluate Network Extension, Packet Tunnel, background launch, and signing/notarization requirements.
- Never make installing `xconnect-app` an implicit prerequisite for One CLI on macOS.

### Android / iOS Special Strategy

Mobile platforms cannot mirror the "standalone CLI + daemon" desktop model due to stricter VPN, backgrounding, permission, signing, and app-store rules. Preferred architecture:

```text
One Core / protocol
        ↓
XConnect One mobile adapter
        ↓
XConnect App plugin + OS VPN host
        ├── Android VpnService / platform runtime
        └── iOS NetworkExtension / Packet Tunnel runtime
```

Android:

- Reusable One Core still owns identity, Zero API, signature verification, and lifecycle.
- The XConnect App One plugin hosts UI, authorization flows, and Android `VpnService`.
- Whether to offer a standalone Android One app requires separate evaluation of install, background survival, notifications, upgrades, and store compliance—not a Phase 1 blocker.

iOS:

- Hosted primarily inside XConnect App + One plugin because Packet Tunnel / Network Extension, entitlements, signing, notarization, and lifecycle usually require a host App.
- One Core remains independent with zero iOS UI, Network Extension, or App DB coupling.
- Decide on a standalone iOS One product only after validating entitlements, background VPN lifecycle, key storage, App Review, and upgrades.

Mobile assessment questions to answer:

1. Which One Core capabilities stay cross-platform vs. platform adapter?
2. Can Android/iOS safely ship standalone, or strictly as an App plugin?
3. How do device private keys, sessions, signed configs, and revocations enter OS secure storage?
4. How does recovery behave across process kills, reboots, network switches, config expiry, and revocations?
5. How is the compatibility matrix maintained across plugin, One Core, Zero API, and WireGuard/Xray runtimes?

Conclusion: proceed with Windows and macOS as standalone controlled-client CLIs first; proceed on Android and iOS via "independent One Core + XConnect App plugin extension" first, deferring standalone mobile apps pending dedicated evaluation.
