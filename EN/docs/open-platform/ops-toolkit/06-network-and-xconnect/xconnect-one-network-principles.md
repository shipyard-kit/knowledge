---
title: XConnect One Network Design Principles
description: This document distills the principles from the existing VPS/CPA network design that apply to the XConnect Zero -> Gateway -> One mainline. LiteLLM, CPA, and specific business routes belong to upper-layer applications and are outside the responsibility of the XConnect Zero control plane or Gateway runtime.
entity: xconnect-zero
doc_type: reference
lang: en
status: published
slug: ops-toolkit/06-network-and-xconnect/xconnect-one-network-principles.zh-CN
tags:
  - xconnect
  - networking
  - architecture
  - open-platform
---
# XConnect One Network Design Principles

This document distills the principles from the existing VPS/CPA network design that apply to the XConnect Zero → Gateway → One mainline. LiteLLM, CPA, and specific business routes belong to upper-layer applications and are outside the responsibility of the XConnect Zero control plane or Gateway runtime.

## Principles That Must Be Preserved

### 1. Node Identity Does Not Depend on Public IP

Both One and Gateway use independent device keys, WireGuard public keys, and Zero device credentials. Public IPv4 addresses are used solely to establish TCP 443 transport connections or temporary SSH allowlists and must not be used as onboarding authorization criteria. When a single node's credentials are compromised, only that node is revoked; identity is never shared across an entire node pool.

### 2. Gateway Enforces Least-Connectivity Policy

Gateway is not merely a forwarder. Based on the networks, devices, and policies issued by Zero, it must install only authorized WireGuard peers and `AllowedIPs`; undeclared cross-node access is denied by default.

The minimum acceptance relationship for the current UAT is:

```text
One → Gateway overlay address
```

If business nodes later need to reach CPA, Zero policy should explicitly declare a minimal port set for `LiteLLM → cpa-*`, rather than opening full-mesh access across the entire overlay subnet.

### 3. Stable Names Over Manually Maintained Private IP Tables

Gateway, One, and future business nodes should have stable logical node IDs and internal names, such as `cpa-tokyo.internal`. Internal names are provided by the Zero/Gateway node directory or subsequent internal DNS; business configurations should not depend directly on mutable public addresses.

Current fixed UAT mappings:

| Role | Stable Identifier | Description |
|---|---|---|
| Gateway | `tw-xconnect.svc.plus` / `gw-uat-tw-xconnect` | Stable relay entry point |
| One | `observability.svc.plus` / `observability-uat` | Fixed UAT One |

### 4. Observe Network Health Separately from Business Health

XConnect metrics must separately record at least:

- node registration, signed configuration generation, ACK, and credential expiration;
- last handshake timestamp for each WireGuard peer;
- Gateway/One runtime, Xray, and WireGuard service status;
- overlay ping, port-specific HTTP/TCP probes, and latency.

Rate limits, HTTP errors, and fallback metrics for CPA, LiteLLM, or other business services are recorded separately. Business request failures must not be directly inferred as an overlay link outage.

### 5. Credentials Must Be Rotatable and Revocable

Short-lived invitations are used only for initial onboarding; after joining, nodes synchronize using device credentials and signed configurations. On revocation or lease expiration, Zero invalidates the device credentials and increments the network generation, and Gateway removes the peer on the next sync. Long-lived Gateway TLS/transport keys and One private keys are stored only in protected node directories or Vault, and must never enter GitOps, URLs, command arguments, or Actions artifacts.

## Gateway Boundaries

Gateway is the admission-change entry point for new node onboarding, configuration synchronization, and revocation enforcement; it is not a single point of failure for all business traffic. Established data-plane connections can continue operating during brief control-plane outages, but additions, rotations, and revocations must wait until Gateway/Zero recovers.

## Applicable Topology for Current UAT

```text
Portal → BFF → Accounts（唯一正式配置源）
                         ↓ signed config / enrollment / policy
          tw-xconnect.svc.plus（独立 Linux Gateway）
                         ↓ WireGuard over VLESS
          observability.svc.plus（独立 Linux One）
```

Only allowlisted TCP 443 is exposed publicly; WireGuard UDP 51820 is not exposed as a public entry point. `observability.svc.plus` is an existing fixed One and is not managed by Terraform or Spot lifecycles. This UAT procedure handles only onboarding, synchronization, Gateway peer reconciliation, handshake, overlay ping, and temporary private-network HTTP verification, without altering its existing business services.
