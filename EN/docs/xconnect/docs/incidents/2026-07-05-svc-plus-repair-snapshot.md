---
title: svc-plus-20260705-repair-snapshot Environment Notes
description: Documents the final live configuration baseline for svc-plus-20260705-repair-snapshot as a reference for future migration, deployment, and rollback.
entity: xconnect
doc_type: reference
lang: en
status: published
date: 2026-07-05
category: reference
tags:
- xconnect
- incident
- operations
---

# svc-plus-20260705-repair-snapshot Environment Notes

This document records the final production baseline corresponding to `svc-plus-20260705-repair-snapshot` for reference during future migrations, deployments, and rollbacks.

## Final Port Topology

| Component | Listen Address | Description |
| --- | --- | --- |
| `xray-exporter-xhttp.service` | `127.0.0.1:8080` | Scrapes upstream metrics from `xray.service` |
| `xray-exporter-tcp.service` | `127.0.0.1:8081` | Scrapes upstream metrics from `xray-tcp.service` |
| `xray.service` | `127.0.0.1:18080` | Xray API port for the XHTTP side |
| `xray-tcp.service` | `127.0.0.1:18081` | Xray API port for the TCP side |
| `node_exporter` | `127.0.0.1:9100` | Host metrics collection |
| `process_exporter` | `127.0.0.1:9256` | Process metrics collection |

## systemd Relationships

### Xray

- `xray.service`
  - Uses `/usr/local/etc/xray/config.json`
  - Exposes `StatsService` for the XHTTP side
  - API listens on `127.0.0.1:18080`

- `xray-tcp.service`
  - Uses `/usr/local/etc/xray/tcp-config.json`
  - Exposes `StatsService` for the TCP side
  - API listens on `127.0.0.1:18081`

### Exporter

- `xray-exporter-xhttp.service`
  - Listens on `127.0.0.1:8080`
  - Upstream points to `127.0.0.1:18080`

- `xray-exporter-tcp.service`
  - Listens on `127.0.0.1:8081`
  - Upstream points to `127.0.0.1:18081`

### Host Observability

- `node_exporter`
  - Binds strictly to `127.0.0.1:9100`

- `process_exporter`
  - Binds strictly to `127.0.0.1:9256`

## Vector Collection Pipeline

Vector scrapes Xray metrics from dual sources:

- `http://127.0.0.1:8080/scrape`
  - Scrapes `xray-exporter-xhttp.service`
  - Attaches `transport="xhttp"`

- `http://127.0.0.1:8081/scrape`
  - Scrapes `xray-exporter-tcp.service`
  - Attaches `transport="tcp"`

Host-level scraping is retained alongside:

- `http://127.0.0.1:9100/metrics`
  - `node_exporter`

- `http://127.0.0.1:9256/metrics`
  - `process_exporter`

All metrics are forwarded by Vector to remote Prometheus Remote Write.

## Corresponding Configuration Files

- [`roles/vhosts/agent-svc-plus/defaults/main.yml`](/Users/shenlan/workspaces/ai-workspace-infra/playbooks/roles/vhosts/agent-svc-plus/defaults/main.yml)
- [`roles/vhosts/agent-svc-plus/templates/xray.service.j2`](/Users/shenlan/workspaces/ai-workspace-infra/playbooks/roles/vhosts/agent-svc-plus/templates/xray.service.j2)
- [`roles/vhosts/agent-svc-plus/templates/xray-tcp.service.j2`](/Users/shenlan/workspaces/ai-workspace-infra/playbooks/roles/vhosts/agent-svc-plus/templates/xray-tcp.service.j2)
- [`roles/vhosts/agent-svc-plus/templates/xray.xhttp.template.json.j2`](/Users/shenlan/workspaces/ai-workspace-infra/playbooks/roles/vhosts/agent-svc-plus/templates/xray.xhttp.template.json.j2)
- [`roles/vhosts/agent-svc-plus/templates/xray.tcp.template.json.j2`](/Users/shenlan/workspaces/ai-workspace-infra/playbooks/roles/vhosts/agent-svc-plus/templates/xray.tcp.template.json.j2)
- [`roles/vhosts/xray-exporter/defaults/main.yml`](/Users/shenlan/workspaces/ai-workspace-infra/playbooks/roles/vhosts/xray-exporter/defaults/main.yml)
- [`roles/vhosts/xray-exporter/templates/xray-exporter.service.j2`](/Users/shenlan/workspaces/ai-workspace-infra/playbooks/roles/vhosts/xray-exporter/templates/xray-exporter.service.j2)
- [`roles/vhosts/vector-agent/templates/vector.toml.j2`](/Users/shenlan/workspaces/ai-workspace-infra/playbooks/roles/vhosts/vector-agent/templates/vector.toml.j2)

## Notes

- This specification takes `svc-plus-20260705-repair-snapshot` as the source of truth.
- The legacy single-instance `xray-exporter-bin.service` is deprecated.
- The goal of this configuration is to allow the XHTTP and TCP pipelines to start, scrape, and be observed independently.
