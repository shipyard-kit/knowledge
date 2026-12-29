---
title: "XConnect Control Plane Launch and Anti-Interference Rollout"
description: "In Part 1 (\"One Person, Four Devices, Five Platforms (1): Why Off-the-Shelf Solutions Fall Short\"), I analyzed why mature commercial mesh tools (Tailscale, ZeroTier) and plain WireGuard repeatedly stumbled on real-world networks—raw UDP is heavily penalized or blocked by carrier QoS, public relay latency is unpredictable, and..."
entity: xconnect-zero
doc_type: blog
lang: en
slug: xconnect-zero-trust-network-05-control-plane-launch
status: published
date: 2026-10-06
author: shenlan
category: infra-cloud
tags:
- xconnect
- zero-trust
- wireguard
- networking
- indie-dev
weight: 5
series: xconnect-zero-trust-network
cover: /content/04-infra-platform/assets/cover-column.webp
---
# XConnect Control Plane Launch and Anti-Interference Rollout

> This is Part 5 of 5 in the series *One Person, Four Devices, Five Platforms: Building the XConnect Zero-Trust Private Network*. See the [series index](README.md) for the full guide.

## Summary

In the previous post, [One Person, Four Devices, Five Platforms (1): Why Off-the-Shelf Mesh Networks Fall Short](01-why-mature-mesh-falls-short.md), I unpacked why mature commercial mesh tools (Tailscale, ZeroTier) and raw WireGuard keep stumbling on real networks: raw UDP easily hits carrier QoS throttling and drops, public relay latency is unpredictable, and neither fits cleanly into self-hosted cloud-native credentials and microservice architectures.

After a focused sprint, our self-hosted **XConnect Zero zero-trust management network** has reached a concrete milestone: the serverless frontend control plane completed its first integration pass in UAT (`console-serverless-uat`), and the core "anti-interference data plane" (WireGuard over VLESS / XHTTP) is up and running end to end.

This isn't a grandiose "backbone network"—it's a **resilient private management network** tailored to my 4 primary devices and 5 platforms. Below I'll share Phase 1 results, open up the real repo and pipeline matrix behind it, and preview the next two hands-on installments.

## 1. Control Plane Launch: XConnect Zero Decoupling and Core Delivery

On the newly delivered UAT console, XConnect Zero's scope is tightly defined: **managing private networks, Gateways, and One nodes using Zero Trust**. The system separates into a lightweight serverless control plane and a resilient anti-interference data plane.

### 1. Killer Feature: Default "Anti-Interference Connection" (WireGuard over VLESS / XHTTP / L3)
Traditional self-hosted overlays drop easily behind harsh public NATs, hotel Wi-Fi, or cellular networks. In the console's "Config Management," I designed three interconnect modes, defaulting UAT to **Anti-Interference Connection**:
- **High-Performance Direct (WireGuard UDP / L3)**: Retains ultra-fast direct peering, while keeping UDP port 51820 closed on the public internet by default to minimize exposure;
- **Anti-Interference Connection (WireGuard over VLESS / XHTTP / L3, Recommended · Default)**: The key breakthrough is **encapsulating WireGuard packets over VLESS/XHTTP inside standard TLS TCP 443 traffic**. To outsiders and middleboxes, it looks like ordinary compliant HTTPS—retaining WireGuard's kernel-grade low latency and security while resisting carrier UDP loss, throttling, and fingerprinting;
- **Layer-2 Interconnect (WireGuard over VLESS / L2-MAC)**: Planned L2 extension for bridging broadcast domains and special network appliances across physical sites.

### 2. Strict Node Lifecycle and Zero-Trust Enrollment
The network topology enforces two distinct roles:
- **Gateway Nodes**: Fixed Linux instances deployed across multi-cloud or key ingress points, handling controlled relay and secure routing;
- **One Nodes**: Covering **all 5 platforms—Linux, macOS, Windows, iOS, and Android**—policy-protected and plug-and-play.

The console enforces end-to-end zero trust:
- **No Private Keys in the Cloud**: Client onboarding strictly follows `diagnose -> init (generate keypair locally) -> register network / issue Gateway or One invite -> join -> up`. Private keys never leave the device;
- **Short-Lived Token Handshake**: The console issues short-lived join invites valid for 15 / 30 / 60 minutes, exchanges public keys over backend APIs, and closes the loop via device-reported ACKs.

## 2. Scenario Integration: What Does This Private Management Network Actually Protect?

The ultimate purpose of this reliable management network is putting an "invisible bulletproof vest" around high-value assets. Upcoming posts dive into two core scenarios:

### [Reserved for Part 3] One Person, Four Devices, Five Platforms (3): Connecting the AI Aggregator Gateway Cluster Over Zero Trust
- **Pain point**: My private AI Aggregator Gateway brings together Caddy edge reverse proxy, Kong traffic gateway, LiteLLM and New API dispatch centers, and isolated-VPS CPA (CLIProxyAPI) multi-account pools (Codex, Claude Code, Grok, etc.). It carries high-value API keys and OAuth bundles—internal ports like 3000 and 8317 must never touch the public internet.
- **Approach**:
  1. **Zero public exposure**: CPA and New API bind solely to private virtual IPs and loopback, invisible to public scanners;
  2. **Instant cross-device access**: Once a laptop or phone mounts an XConnect One node, it calls native `/v1/responses` and `/v1/messages` endpoints as if sitting on the datacenter LAN;
  3. **Closed-loop credential security**: Combines HashiCorp Vault KV CAS single-writer refresh with host `tmpfs` in-memory auth injection to eliminate credential leakage risk.

### [Reserved for Part 4] One Person, Four Devices, Five Platforms (4): Connecting Multi AI-Workspace Over Zero Trust
- **Pain point**: Four core physical devices (MacBook Pro, Linux compute workstation, home NAS/lab server, mobile terminal) sit across separate networks. Workspaces continuously run CodeAgent and Antigravity SDK agent fleets, and cross-machine remote debugging (VS Code Remote, LSP semantic indexing, cross-host Agent RPC) hits brutal NAT traversal barriers and IP drift.
- **Approach**:
  1. **Flat private-subnet security**: XConnect Zero assigns static dedicated private IPs to every physical machine and cloud workspace for seamless direct reachability;
  2. **Real-time multi-Agent state sync**: Eliminates public-proxy overhead across machines, forming a resilient, weak-network-tolerant personal distributed dev workstation.

## 3. Engineering Delivery: Real Local Repositories and CI/CD Pipeline Inventory

No "slideware architecture"—everything is committed in a structured GitOps and code repository matrix:

### 1. Core Repository Matrix
| Repository Path | Core Responsibility & Engineering Split |
| :--- | :--- |
| **`ai-workspace-service/portal`** | **Frontend control plane**: Serverless console deployed to Cloudflare Pages via Next.js / OpenNext, housing the `src/modules/extensions/builtin/xconnect-zero` extension and `/api/xconnect-zero` BFF proxy layer |
| **`ai-workspace-service/accounts`** | **Core control-plane service**: Go + PostgreSQL powering `/api/overlay/v1`, managing `overlay_devices`, `overlay_nodes`, and `overlay_config_acks` state machines, plus the `cmd/overlayctl` ops CLI |
| **`xconnect-edge-agent`** | **Edge node agent**: Control daemon on Linux Gateways syncing with the accounts control plane, dynamically generating/hot-reloading Xray transport configs alongside Caddy automated TLS certs |
| **`ai-workspace-infra/gitops`** | **Declarative plane**: Defines Gateway topology, private CIDR layout, VPC peering, and ACL policies as code |
| **`ai-workspace-infra/playbooks`** | **Automated delivery**: Ansible orchestration for Linux host BBR tuning, WireGuard interface setup, and systemd service management |
| **`ai-workspace-infra/platform-ops-toolkit`** | **Delivery pipelines**: Cross-platform binary builds, Gitleaks secret scanning, and end-to-end anti-interference link probe scripts |
| **`ai-workspace-service/knowledge`** | **Architecture knowledge base**: Technical source of truth for this series and Architecture Decision Records (ADRs) |

### 2. Core CI/CD Pipeline Inventory
- **`ci-xconnect-client-build.yml`**: Cross-compiles macOS, Linux, and Windows client binaries automatically, signing artifacts and emitting SHA-256 checksums;
- **`cd-portal-cloudflare-pages.yml`**: Push-triggered Portal builds synced to Cloudflare Pages edge nodes in seconds;
- **`deploy-overlay-gateway-ansible.yml`**: Idempotent Ansible reconciliation pipeline provisioning remote Linux Gateway nodes and anti-interference relay channels;
- **`e2e-overlay-mesh-verify.yml`**: Runs end-to-end handshakes plus XHTTP encapsulation loss-rate and latency probes between Gateway and One nodes in UAT.

## 4. Closing Notes & Real Talk

> **Real engineering life**:  
> The underlying data plane (WireGuard over VLESS / XHTTP) came together surprisingly fast—backed by rock-solid protocols and the Linux kernel networking stack, once routing rules and encapsulation clicked, packets flowed immediately.  
> It was the frontend control plane that burned serious time and energy: Next.js SSR / BFF proxy boundary validation, Accounts API CORS and auth, short-lived invite modals for client public-key initialization, and closing the config-sync ACK state machine.  
> 
> After a week of wiring the entire pipeline and debugging frontend + backend, **my AI pair-programming token quota hit absolute zero!** 😅  
> 
> Taking a quick breather until tokens recharge next week—then we jump straight into Part 3: **One Person, Four Devices, Five Platforms (3): Connecting the AI Aggregator Gateway Cluster Over Zero Trust**. See you in the next one!

---

Previous: [Benchmark Comparison and Final Reflections](04-benchmarks-and-reflections.md) · [Back to Series Index](README.md)

## Core Architecture Overview

```mermaid
flowchart LR
  Client["Multi-Device Clients"] --> Edge["Edge Entrypoint / Gateway Forwarding"]
  Edge --> Mesh["Zero-Trust Overlay Mesh"]
  Control["Self-Hosted Control Plane"] -. "Identity & Policy Dispatch" .-> Edge
  Control -. "Topology & Health Probes" .-> Mesh
```
