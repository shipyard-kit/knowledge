---
title: XConnect / Proxy-Server Deployment Routes Overview
description: 'Date: 2026-10-03 (Asia/Shanghai) | Status: Deployment architecture & runbook | Scope: Standalone Proxy-Server, Proxy-Server Full Stack, simple network data plane, XConnect Zero Full Stack.'
entity: xconnect
doc_type: runbook
lang: en
status: published
date: 2026-10-03
category: reference
tags:
- xconnect
- proxy-server
- deployment
- runbook
---

# XConnect / Proxy-Server Deployment Routes Overview

Date: 2026-10-03 (Asia/Shanghai)  
Status: Deployment architecture and runbook  
Scope: Standalone Proxy-Server, Proxy-Server Full Stack, simple network data plane, XConnect Zero Full Stack.  
Acceptance boundary: This document describes installation and acceptance paths; it does not imply that any specific node has completed production deployment or end-to-end acceptance.

## 1. Overall Positioning

The XStream ecosystem contains two control-plane routes plus one simple data-plane route not bound to a specific control plane:

```text
Proxy-Server Stack
  ├─ Standalone deployment: Edge Agent / Caddy / Xray
  └─ Full Stack: Vault → Accounts → Edge Agent → Observability

XConnect Zero Stack
  ├─ Simple network data plane: Gateway + One, control plane & creds provided externally
  └─ Full Stack: Zero Control Plane → Gateway + One → signed config / ACK
```

Both Full Stacks share a common rule: the control plane owns identity, authorization, and configuration; the data plane owns Xray, WireGuard, TLS, and packet forwarding. Node registration, an `active` service, or a single handshake cannot by itself prove end-user traffic works.

## 2. Terminology and Roles

| Name | Role | Primary Responsibilities |
| --- | --- | --- |
| Proxy-Server / Edge Agent | Node-side control agent | Syncs node and user configs, sends heartbeats, manages Xray lifecycle, and serves TLS entry via Caddy. |
| Accounts | Proxy-Server control plane | Maintains nodes, users, subscriptions, and Agent APIs; nodes connect over HTTPS with service credentials. |
| Vault | Runtime secret source | Injects short-lived runtime data such as service tokens, TLS material, and monitoring credentials. |
| XConnect Zero | Zero Trust control plane | Issues device/Gateway-bound invitations, signed configs, sessions, and ACK contracts. |
| xconnect-gateway | Linux server relay | Server-side Gateway for XConnect Zero handling enrollment, session renewal, config sync, and data-plane apply. |
| xconnect-one | Managed client | Manages local Xray/WireGuard and device state on macOS, Linux, and Windows. |
| xconnect-app | Desktop/mobile client | Provides GUI, node management, and diagnostics on top of One or managed client capabilities. |
| xray-exporter | Observability component | Converts Xray/V2Ray Stats API and access logs into Prometheus metrics. |

## 3. Choosing a Route

```mermaid
flowchart TD
    Start["Choose deployment method"] --> Q1{"Need control-plane registration & central monitoring?"}
    Q1 -->|No| Q2{"Need Proxy-Server node features?"}
    Q2 -->|Yes| A["1. Standalone Proxy-Server"]
    Q2 -->|No| B["3. Simple Network Data Plane"]
    Q1 -->|Yes| Q3{"Which control plane?"}
    Q3 -->|Accounts + Vault| C["2. Proxy-Server Full Stack"]
    Q3 -->|XConnect Zero| D["4. XConnect Zero Full Stack"]
```

| Route | Control Plane | Data Plane | Auto Registration | Auto Monitoring | Typical Use Case |
| --- | --- | --- | --- | --- | --- |
| 1. Standalone Proxy-Server | None or standalone | Caddy + Xray + Edge Agent | No | No | Personal single node |
| 2. Proxy-Server Full Stack | Accounts + Vault | Caddy + Xray + Edge Agent + exporters | Yes | Yes | Enterprise / multi-node Proxy-Server |
| 3. Simple Network Data Plane | Manual or external | Gateway + One + Xray/WireGuard | No | No | Manually built network link |
| 4. XConnect Zero Full Stack | XConnect Zero | Gateway + One + Xray/WireGuard | Yes | Per Zero status, ACK, and data-plane checks | Full-stack Zero Trust network |

## 4. Route 1: Standalone Proxy-Server

### 4.1 Scope

For a single domain, one Linux VPS, and one independent Proxy-Server node. Does not depend on Accounts, Vault, or centralized monitoring.

### 4.2 Legacy Compatible Entry Point

Historical URL:

```bash
curl -fsSL https://raw.githubusercontent.com/cloud-neutral-toolkit/agent.svc.plus/main/scripts/setup-proxy.sh | \
  bash -s -- --node xhttp.example.com
```

That URL points to the historical `cloud-neutral-toolkit/agent.svc.plus` path rather than the current standard repository under `ai-workspace-xstream`. If retained, review script origin, release provenance, permissions, and version pinning separately.

### 4.3 Current Standard XStream Entry Point

Standard node:

```bash
curl -fsSL https://raw.githubusercontent.com/ai-workspace-xstream/xconnect-edge-agent/main/scripts/setup-proxy.sh | \
  bash -s -- --node xhttp.example.com
```

Fully standalone mode:

```bash
curl -fsSL https://raw.githubusercontent.com/ai-workspace-xstream/xconnect-edge-agent/main/scripts/setup-proxy.sh | \
  bash -s -- --node xhttp.example.com --standalone
```

### 4.4 Script Behavior

Depending on the target node, the script installs dependencies, installs Xray, downloads runtime artifacts, configures Caddy and Edge Agent, registers systemd services, and applies required network settings. It is not a "download one CLI only" installer.

This route must NOT claim:

- That Accounts has registered the node;
- That Vault certificate sync is enabled;
- That metrics and logs are flowing into Observability;
- That the user data plane passed a real target-service request.

### 4.5 Minimum Acceptance

```bash
systemctl is-active caddy xray xconnect-edge-agent
ss -lntp | grep -E ':(80|443|1443)\b'
curl -fsS https://<node-domain>/healthz
```

Also import the printed node configuration into a real client and complete one real request to a target service. `active` services and listening ports only prove basic local readiness.

## 5. Route 2: Self-Hosted Proxy-Server Full Stack

### 5.1 Target Architecture

```text
Vault / Secret Manager
        │ runtime credentials
        ▼
Edge Agent ── HTTPS / service token ──► Accounts
    │                                      │
    ├─ Caddy + TLS                         ├─ Node registration & state
    ├─ Xray                                ├─ User / subscription config
    ├─ Vault Agent                         └─ Agent API
    └─ Observability exporters ── Vector ──► Observability
```

### 5.2 Prerequisites

Inject into the same protected root shell or Vault Agent runtime environment:

```text
AGENT_PROXY_DOMAIN
AUTH_URL
INTERNAL_SERVICE_TOKEN
VAULT_ADDR
VAULT_TOKEN
VAULT_TLS_SECRET_PATH
VECTOR_AUTH_USER
VECTOR_AUTH_PASSWORD
```

Credentials must never enter CLI flags, shell history, Git, logs, or metric labels. `VAULT_TOKEN` must be scoped strictly to reading the required KV v2 paths.

### 5.3 Full Install Command

```bash
curl -fsSL https://raw.githubusercontent.com/ai-workspace-xstream/xconnect-edge-agent/main/scripts/setup-proxy.sh | \
  bash -s -- --node "$AGENT_PROXY_DOMAIN" --with-observability
```

`--with-observability` requires complete Accounts integration variables and monitoring write credentials; otherwise the script must fail before mutating the host. It must not be combined with `--standalone` or `--upgrade-only`.

### 5.4 What Gets Deployed

- Reads or syncs TLS certificate and private key from Vault;
- Installs or updates Caddy, Xray, and Edge Agent;
- Generates `/etc/agent/account-agent.yaml`;
- Registers the node in Accounts and syncs config;
- Configures `xconnect-edge-agent.service`;
- Optionally enables resident Vault Agent certificate sync;
- Installs Xray Exporter, Node Exporter, Process Exporter, and Blackbox Exporter;
- Writes metrics and logs to Observability via Vector;
- Reports node heartbeats, health status, and sync status.

### 5.5 Full Acceptance Sequence

1. Confirm Vault read succeeded without exposing credentials in output.
2. Confirm `vault-agent-tls`, `caddy`, `xray`, and `xconnect-edge-agent` are active.
3. Confirm certificate, listening ports, and local metrics endpoints exist.
4. Confirm Accounts received a fresh heartbeat from this node—not a stale record.
5. Confirm Observability received authenticated metrics and logs from this node.
6. Complete one real Xray/HTTP target request from a client.

"Service active", "logs written", or "node exists in Accounts" cannot individually prove end-to-end success.

## 6. Route 3: Simple Network Data Plane

### 6.1 Scope

Covers only the data plane between Gateway and One, leaving XConnect Zero enrollment, signed configs, session management, and central control outside this deployment. Configs, credentials, and runtimes can come from manual processes or an external control plane.

### 6.2 Gateway: Linux Server Only

Install the Gateway CLI:

```bash
curl -fsSL https://install.svc.plus/xconnect-gateway | \
  sudo env XCONNECT_GATEWAY_VERSION=<approved-release-tag> bash
```

The installer downloads the platform release and checks the matching `SHA256SUMS`. It only installs `/usr/local/bin/xconnect-gateway` and does NOT automatically:

- Execute Zero enrollment;
- Generate or read long-lived invites, TLS private keys, or WireGuard private keys;
- Install Xray or WireGuard;
- Start network services.

### 6.3 One: macOS, Linux, Windows

Linux/macOS shell install:

```bash
curl -fsSL https://install.svc.plus/xconnect-one | \
  sudo env XCONNECT_ONE_VERSION=<approved-release-tag> bash
```

Windows uses the repository's PowerShell installer (outside this shell section's scope).

The One installer only installs and verifies the CLI artifact. On Linux it writes `xconnect-one-sync.service` but does not enable/start it, join a network, or start the data plane.

### 6.4 Additional Data-Plane Steps

After installing the CLIs, the deployer must still:

1. Provide trusted identity, TLS, and WireGuard configs for the Gateway.
2. Provide device config and client runtime for One.
3. Configure Xray VLESS/XHTTP/TLS transport or another approved carrier.
4. Start the Gateway and One data-plane services.
5. Verify WireGuard peers, latest handshake, routing, and a real target request.

Therefore, "install script succeeded" does not equal "simple network data plane succeeded."

## 7. Route 4: Self-Hosted XConnect Zero Full Stack

### 7.1 Target Architecture

```text
XConnect Zero Control Plane
  ├─ Device / Gateway identity
  ├─ Short-lived invitation
  ├─ Signed configuration
  ├─ Session renewal
  └─ ACK contract
           │
           ├──────────────► xconnect-gateway (Linux Server)
           │                  enrollment → relay config → WireGuard/Xray
           │
           └──────────────► xconnect-one (macOS/Linux/Windows)
                              enrollment → device config → local runtime
```

### 7.2 Gateway Enrollment Flow

```text
Install xconnect-gateway
  ↓
Initialize protected Gateway identity
  ↓
Consume one-time invite & enroll
  ↓
Establish Zero session
  ↓
Fetch & verify signed Gateway config
  ↓
Apply WireGuard / Xray
  ↓
Send config ACK & status
  ↓
Serve Linux relay data plane
```

Gateway supports Linux Server only. Public entry, TLS, WireGuard, Xray, and security groups must be configured separately per the Gateway runbook; installing the CLI alone does not do that.

### 7.3 One Enrollment Flow

```text
Install xconnect-one
  ↓
Consume one-time XConnect Zero invite
  ↓
Register device identity
  ↓
Establish One session
  ↓
Fetch & verify signed client config
  ↓
Configure local Xray / WireGuard
  ↓
Sync runtime status & send ACK
  ↓
Verify Gateway peer handshake & business target
```

One supports macOS, Linux, and Windows. External Xray, WireGuard, privilege models, and system services vary by OS, while device identity, signed config, and ACK contracts remain consistent.

### 7.4 Required Acceptance for Zero Full Stack

All of the following evidence must be present simultaneously:

- Gateway enrollment succeeded and identity is bound to the target network/Gateway;
- One enrollment succeeded with an active device identity;
- Signature verification passed for the current generation's signed config;
- Both Gateway and One report ACKs for the current generation;
- WireGuard peer latest handshake updated within the acceptance window;
- Xray/VLESS/XHTTP data plane is established;
- One real overlay or authorized private service returns the expected response.

None of the following suffices alone:

- `systemctl is-active` returning `active`;
- A device record existing in the control plane;
- A stale historical handshake;
- Generated config files on disk;
- An ACK without a real target-service response.

## 8. Install Commands and Versioning Policy

### 8.1 Pin Versions Explicitly

Do not rely on an unreviewed `latest` tag in production. Install commands for `xconnect-one` and `xconnect-gateway` must specify an approved Release tag:

```bash
curl -fsSL https://install.svc.plus/xconnect-one | \
  sudo env XCONNECT_ONE_VERSION=<approved-release-tag> bash

curl -fsSL https://install.svc.plus/xconnect-gateway | \
  sudo env XCONNECT_GATEWAY_VERSION=<approved-release-tag> bash
```

The installer must fetch from the exact same release path:

```text
/<release-tag>/<asset>
/<release-tag>/SHA256SUMS
```

### 8.2 Pre-Release Checklist

- Version in README matches the install script's default version;
- Hosted script on `install.svc.plus` comes from the same reviewed commit as the repo;
- Target OS/architecture artifacts exist in the Release;
- `SHA256SUMS` includes the target artifact;
- Installer never echoes tokens, private keys, or invites;
- Control-plane URL, Vault paths, and monitoring endpoints for Full Stack come from runtime environment;
- Full acceptance records tag, commit SHA, target host, environment, and verification output.

## 9. Credentials and Security Boundaries

### Proxy-Server Full Stack

- `INTERNAL_SERVICE_TOKEN` is strictly for Edge Agent → Accounts service auth;
- `VAULT_TOKEN` exists only at runtime, scoped strictly to required KV v2 paths;
- TLS private keys are written only to protected host directories;
- Monitoring auth credentials never enter CLI args, logs, or metric labels;
- Never hardcode real production domains or credentials in public scripts.

### XConnect Zero Full Stack

- One-time invites are consumed once and never written to Git or plain logs;
- Device/Gateway private keys stay solely inside their protected state directory;
- Signed configs must validate signature, generation, expiration, network, and role binding;
- Gateway and One never connect directly to the control-plane database;
- ACK confirms config application only—never business ACL or target-service availability.

## 10. Related Repositories

| Repository | Description |
| --- | --- |
| [xconnect-edge-agent](https://github.com/ai-workspace-xstream/xconnect-edge-agent) | Proxy-Server node-side Agent and composable install scripts |
| [xconnect-gateway](https://github.com/ai-workspace-xstream/xconnect-gateway) | XConnect Zero Linux Gateway |
| [xconnect-one](https://github.com/ai-workspace-xstream/xconnect-one) | XConnect Zero cross-platform managed client CLI |
| [xconnect-app](https://github.com/ai-workspace-xstream/xconnect-app) | Desktop and mobile clients |
| [xray-exporter](https://github.com/ai-workspace-xstream/xray-exporter) | Xray/V2Ray Prometheus exporter |
| [accounts](https://github.com/ai-workspace-services/accounts) | Reference control-plane API implementation for Proxy-Server/Zero |
| [ai-workspace-xstream/.github](https://github.com/ai-workspace-xstream/.github) | Organization landing page and project index |

## 11. Final Criterion

```text
Install complete
  ≠ Service active
  ≠ Node registered
  ≠ Historical handshake exists
  ≠ ACK succeeded

Full success
  = Correct control-plane identity/config
  + Local services active
  + Fresh valid handshake
  + Data plane truly reachable
  + Real user target request returns expected result
```
