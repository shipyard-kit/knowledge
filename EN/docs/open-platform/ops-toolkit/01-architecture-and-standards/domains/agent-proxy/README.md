---
title: 'Acceleration Proxy & Gateway Domain (Domain: agent-proxy)'
description: This domain contains edge proxy servers (Gateways) used for client connection acceleration, encrypted request transport, and status reporting
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Acceleration Proxy & Gateway Domain (Domain: agent-proxy)

This domain contains edge proxy servers (Gateways) used for client connection acceleration, encrypted request transport, and status reporting.

## 1. Asset and Component Inventory

- **Caddy**: Edge reverse proxy responsible for terminating public TLS requests and forwarding them to Xray.
- **Xray (xHTTP / TCP)**: Core encrypted tunnel transport engine.
- **Xray Exporter (xHTTP / TCP)**: Collects core metrics such as connection counts and uplink/downlink traffic from Xray containers/services and exposes Prometheus metrics.
- **Vector Agent**: Collects `node_exporter`, `process_exporter`, and `xray-exporter` metrics and uniformly remote-writes them to the central VictoriaMetrics observability plane.
- **Agent Service Plus (agent-svc-plus)**: Heartbeat controller communicating with the Accounts control plane to report node health and synchronize dynamic tunnel configurations.

## 2. Deployment and Configuration Architecture

1. **Certificates and Networking**:
   - Relies on the primary Caddy instance to provide the public ingress.
   - Xray communicates with Caddy over localhost or a UDS (Unix Domain Socket).
2. **Status Reporting and Sync**:
   - `agent-svc-plus` periodically sends a heartbeat to `https://accounts.<domain>`, pulls the latest configuration, dynamically updates `/usr/local/etc/xray/config.json`, and reloads the Xray process.
