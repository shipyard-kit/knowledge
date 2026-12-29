---
title: 'XConnect One: Productization Plan for One-Command Gateway Connection'
description: The object the user interacts with is "connecting to an authorized XConnect Gateway", not managing Xray, WireGuard, VLESS, peers, ports, private keys, routes, or platform services.
entity: xconnect-zero
doc_type: reference
lang: en
status: published
date: 2026-09-09
category: reference
tags:
- xconnect
- xconnect-one
- gateway
- plan
---

# XConnect One: Productization Plan for One-Command Gateway Connection

- Status: Approved product direction, pending phased implementation
- Date: 2026-09-09
- Scope: XConnect One, XConnect Gateway, Zero/Accounts integration, and UAT verification
- Out of scope: Merging XConnect APP, Zero Portal, or Gateway into a single process

## Core Product Boundary

The object the user interacts with is "connecting to an authorized XConnect Gateway", not managing Xray, WireGuard, VLESS, peers, ports, private keys, routes, or platform services.

```text
install One
  → join Gateway
  → status / diagnose
  → sync
  → leave
```

One preserves the exact same lifecycle semantics on macOS, Linux, and Windows:

- `join`: validates a short-lived invitation or approved self-registration, completes Zero enrollment, and generates local keys;
- `sync`: fetches, verifies, and applies updated signed configuration, renews the session, and sends an ACK;
- `status` / `diagnose`: displays One, transport, WireGuard, exact peer handshake, and authorized connectivity state;
- `down`: stops all local runtimes owned by One while retaining enrollment;
- `leave`: requests remote revocation and then removes all local state owned by One.

One manages only the local runtimes it owns; it does not take over XConnect APP's TUN interface, account, process, or state. Gateway is an independent Linux relay/service; Zero/Accounts is the single source of truth for networks, devices, invitations, policies, and signed configurations.

## Runtime Strategy

The current `v0.1.9` requires node administrators to preinstall external Xray/WireGuard. That is a transitional state and cannot be the final user experience.

The target is a "managed external runtime":

1. One fetches approved Xray/WireGuard runtime sources, versions, sha256 checksums, and platform constraints from a versioned manifest.
2. Interactive `join` requests authorization and performs bootstrap when the runtime is missing; non-interactive environments require an explicit `--bootstrap` flag to prevent silent downloads or privilege escalation in CI.
3. Runtimes and generated configs live inside One's own protected state directory; it does not overwrite any other VPN, Xray, or WireGuard configurations belonging to the user.
4. macOS uses a controlled root helper/`wireguard-go` adapter, Linux uses controlled Xray plus the system WireGuard kernel path, and Windows uses controlled signed Xray plus the WireGuard for Windows service adapter.
5. Every download must verify its signature/sha256, support explicit version pinning, allow mirror overrides, and record an auditable runtime version.

Homebrew, `curl install.svc.plus/...`, and Windows PowerShell are strictly CLI distribution channels; they do not replace One's runtime bootstrap semantics.

## Repository Division of Responsibilities

| Repository | Responsible For | Not Responsible For |
| --- | --- | --- |
| `XConnect-One` | Cross-platform CLI, managed runtime, platform adapters, installer, end-to-end client tests | Gateway service, Zero policy issuance, XConnect APP core |
| `XConnect-Gateway` | Linux relay, Gateway Xray/WireGuard, peer application, structured readiness/diagnostics | One desktop runtime, Portal UI |
| `accounts` / `portal` | Networks, devices, invitations, policies, signed config/ACK, and user-isolated UI | Running Xray/WireGuard |
| `iac_modules` | Reusable resource modules such as Spot, instances, and security groups | OS roles, device credentials, client logic |
| `gitops/vpn-overlay` | Non-sensitive versions, topology, and environment declarations | Private keys, invitations, node runtime state |
| `playbooks` | OS-level installation roles for Gateway/Linux/Windows/macOS | Zero policies, CLI product state |
| `platform-ops-toolkit` | Controlled UAT deployment, verification, and lease reclamation | Building One/Gateway release artifacts |

## Delivery Phases

### P0: Contracts and Observability

- Define a cross-platform runtime manifest, ownership directory, state schema, and machine-readable `status` / `diagnose` contract for One.
- Have Gateway expose stable peer, Xray, WireGuard, and configuration-generation readiness state.
- Specify UAT assertions: config generation, exact Gateway public key, exact One public key, handshake timestamp, ping, and HTTP marker.

### P1: Linux Managed Onboarding

- Implement `xconnect runtime bootstrap` and allow interactive `join` to invoke it.
- Consolidate Xray transport config, WireGuard config, and process/service lifecycle fully inside One.
- Prove unattended handshake/ping/HTTP with the existing one-hour Spot Gateway + Linux One.

### P2: macOS Managed Onboarding

- Implement the macOS runtime resolver, privilege prompt, `wireguard-go`, and Xray adapter.
- Verify XConnect APP is untouched; only the isolated One state directory is used.
- Validate join, sync, down, sync recovery, and revocation locally with a one-time UAT invitation.

### P3: Windows Managed Onboarding

- Implement signed runtime download, WireGuard for Windows service/adapter, Xray adapter, and administrator elevation flow.
- Validate on a LAN Windows host first, then reproduce on a Windows Spot instance in the cloud.

### P4: Full Zero Takeover

- Once the transport-only baseline passes, cut over to Accounts networks/invitations/enrollment/signed config/ACK.
- Portal keeps its existing layout and displays user-isolated Gateway/One configuration status; data-plane online status must come strictly from trusted runtime reports, never inferred from ACK.

## Acceptance Criteria

- Users never need to edit Xray JSON, WireGuard configs, peers, or routes.
- One executes join, sync, status, down, and leave with identical commands across macOS, Linux, and Windows.
- Exact Gateway/One peer handshake, private-network ping, and HTTP marker all pass.
- Runtime downloads, private keys, and state directories are verifiable and least-privilege.
- After device revocation, Gateway peers converge and One can no longer sync to obtain valid configuration.
- XConnect APP is neither modified nor taken over.

## Delivery Tracking

- [One Productization Epic #22](https://github.com/ai-workspace-xstream/XConnect-One/issues/22)
- [Linux Managed Runtime #23](https://github.com/ai-workspace-xstream/XConnect-One/issues/23)
- [macOS One runtime adapter #24](https://github.com/ai-workspace-xstream/XConnect-One/issues/24)
- [Windows One runtime adapter #25](https://github.com/ai-workspace-xstream/XConnect-One/issues/25)
- [Gateway readiness/peer evidence #9](https://github.com/ai-workspace-xstream/XConnect-Gateway/issues/9)
- [UAT Phased Verification #632](https://github.com/ai-workspace-infra/platform-ops-toolkit/issues/632)

## Risks and Constraints

- WireGuard drivers, root helpers, and Windows service installation require administrator privileges on each platform and cannot be disguised as unprivileged operations.
- Runtime downloads are a supply-chain boundary and must pin versions, verify integrity, and support controlled mirrors.
- Zero long-lived credentials, Vault values, or private keys must never be passed as bootstrap inputs.
- `WireGuard over VLESS` still requires Gateway Xray to forward dedicated VLESS traffic to local `127.0.0.1:51820`; WireGuard UDP is not exposed to the public internet.
