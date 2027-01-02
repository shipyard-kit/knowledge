---
title: "XConnect Gateway Public Secure Transport Entry Point"
description: "The public entry point of XConnect Gateway carries only protected VLESS transport; it does not carry the control plane and does not expose WireGuard directly."
entity: xconnect
doc_type: reference
lang: en
status: published
tags:
  - xconnect
  - networking
  - security
  - open-platform
---

# XConnect Gateway Public Secure Transport Entry Point

The public entry point of XConnect Gateway carries only protected VLESS transport; it does not carry the control plane and does not expose WireGuard directly.

## Current UAT Baseline

```text
受控节点 WireGuard
  → 本机外部 Xray UDP relay（127.0.0.1:51830）
  → Gateway TCP 443 / VLESS + TLS
  → Gateway 本地 WireGuard UDP 51820
  → XConnect 私网
```

The security group allows only explicitly passed controlled-node public IPv4 `/32` addresses to reach Gateway TCP `443`. `22/TCP` is a separate temporary operations allowlist; `8443/TCP` is reserved only for controlled clients within the same lab network; `51820/UDP` is never added to the public security group.

The workflow dispatch input `gateway_transport_ingress_cidrs` applies only to the current run to handle NAT egress changes and is never written to GitOps. An empty value closes the external transport entry point. It accepts at most two unique canonical IPv4 `/32` addresses — IPv6, wider CIDR ranges, and `0.0.0.0/0` are rejected.

The current Gateway v0.1.4 signed-config and runtime implement only `vless-tls-xudp`/TCP `443`. Future extensions should add new transport profiles rather than altering WireGuard's local `51820/UDP` boundary:

| Profile | Default Port | Status |
|---|---:|---|
| `vless-tls-xudp` | 443/TCP | Current UAT baseline |
| `vless-xhttp` | 443/TCP | Future extension; requires synchronized signed-config/runtime support |
| `vless-reality` | 1443/TCP | Optional future entry point; disabled by default |

Paths, SNI, certificates, and private keys required for XHTTP or Reality must be injected by the trusted control plane/Vault and must never enter GitOps, public handoffs, or Actions logs. Before enabling `1443`, Gateway config generation, One client profile selection, IaC TCP rules, and exact end-to-end verification must all be completed together.
