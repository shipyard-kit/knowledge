---
title: '2026-11-23 Postmortem: Duplicate EXPORTER_NODE_ID Causing Edge Checkpoint Ping-Pong Loop and Inflated Billing'
description: 'Consolidation note: migrated from shipyard-products/xconnect-docs (main branch); see platform-delivery/observability/2026-11-23-exporter-node-id-uniqueness-and-billing-pingpong.md for the infrastructure runbook.'
entity: xconnect
doc_type: reference
lang: en
status: published
date: 2026-11-23
category: reference
tags:
- xconnect
- operations
- website
- observability
---

> **Consolidation note**: Migrated from `shipyard-products/xconnect-docs` (`main` branch). For the infrastructure-side remediation runbook, see [platform-delivery/observability/2026-11-23-exporter-node-id-uniqueness-and-billing-pingpong.md](../../../open-platform/platform-delivery/exporter-node-id-uniqueness-and-billing-pingpong.md).

# 2026-11-23 Postmortem: Duplicate `EXPORTER_NODE_ID` Causing Edge Checkpoint Ping-Pong Loop and Inflated Billing

- **Status**: Resolved with preventive guardrails deployed
- **Date**: 2026-11-23
- **Impact Scope**: `jp-xconnect-01.svc.plus`, `jp-xconnect-02.svc.plus`, real-time billing delta ingestion, and desktop client connectivity
- **Related PRs**:
  - [`ai-workspace-xstream/xconnect-edge-agent#167`](https://github.com/ai-workspace-xstream/xconnect-edge-agent/pull/167) (`setup-observability.sh` explicitly binds `agent_proxy_domain` to `xray_exporter_node_id`)
  - [`ai-workspace-infra/playbooks#1046`](https://github.com/ai-workspace-infra/playbooks/pull/1046) (`roles/vhosts/xray-exporter` asserts `EXPORTER_NODE_ID == AGENT_PROXY_DOMAIN` before rendering)
- **Related ORG Docs**:
  - `ai-workspace-services/knowledge`: `docs/02-accounts/Runbook/Fix-Duplicate-Node-ID-Billing-Pingpong.md`
  - `ai-workspace-infra/docs`: `runbooks/2026-11-23-exporter-node-id-uniqueness-and-billing-pingpong.md`

---

## Symptoms

1. A test/operations account's billing dashboard showed **`75.82 GiB`** over the last 24 hours (**`482.84 GiB`** month-to-date), triggering a `50 GiB` quota-exhaustion block.
2. Checking the raw local counters in `/var/lib/xray-exporter/xhttp-snapshots.json` on both nodes revealed:
   - Actual 24-hour traffic on `jp-xconnect-01.svc.plus` was ~`19.20 GiB`, on `jp-xconnect-02.svc.plus` was ~`0.09 GiB`, and total actual traffic across all nodes for the entire day was only ~`21.78 GiB`.
3. Clients exhibited a split symptom where **macOS desktop disconnected abnormally from `jp-xconnect-01.svc.plus`, while the mobile app stayed connected**.

---

## Root Cause

1. **Edge Exporter `node_id` collision**:
   - `/etc/xray-exporter.env` on `jp-xconnect-01.svc.plus` was misconfigured as `EXPORTER_NODE_ID=jp-xconnect-02.svc.plus`, and `--node-id` in `/etc/systemd/system/xray-exporter-{xhttp,tcp}.service` also pointed to `jp-xconnect-02.svc.plus-{xhttp,tcp}`.
   - Both physical hosts reported the exact same `node_id` to `billing-service` via local Vector every minute, staggered by ~30 seconds.
   - Because the cumulative Xray user counters differed across the two hosts (for example, at `16:59 UTC`, `jp-01` accumulated `1.177 GB` while `jp-02` accumulated `44.5 MB`), the smaller value arrived first and triggered `reset_epoch++`, overwriting the checkpoint. When the larger value arrived shortly afterward, the entire historical delta (`1.132 GB`) was billed as a single minute's new usage, creating a minute-by-minute double-charging "ping-pong loop".
2. **macOS vs. mobile behavior divergence**:
   - After phantom billing exhausted the quota, `accounts` returned `403 quota_exhausted`, putting macOS `DesktopSyncService` into `quotaPaused` state, and `jp-xconnect-01` removed the user UUID (Xray logged `rejected proxy/vless/encoding: invalid request user id`). Meanwhile, `jp-xconnect-02` still retained the `allowedEmails` whitelist fallback in `/etc/agent/account-agent.yaml`, and the mobile app happened to route to `jp-02`, so it remained connected.
   - Additionally, `jp-xconnect-01.svc.plus:1443` (`xray-tcp.service`) was not open in the public security group, causing TCP Vision probes to time out; only port `443` (HAProxy XHTTP `/split`) was reachable.

---

## Remediation and Verification

1. **Audit and fix all 6 live edge nodes**:
   - Stopped the `jp-xconnect-01` exporter → corrected `/etc/xray-exporter.env` and systemd `--node-id` to `jp-xconnect-01.svc.plus` → rewrote `node_id` in the local 72h cached snapshots and synchronized the database `traffic_stat_checkpoints` watermark → restarted services.
   - Verified that `AGENT_PROXY_DOMAIN == EXPORTER_NODE_ID` is unique and all services are `active` across all 6 nodes: `jp-xconnect-01`, `jp-xconnect-02`, `jp-xconnect-free-01`, `ph-xconnect`, `us-xconnect-los-angeles-custom-01`, and `us-xconnect`.
2. **Database cleanup and restoration**:
   - Backed up November raw minute buckets to `traffic_minute_buckets_backup_20261123`, rebuilt the past 72h of deltas from local raw snapshots, deduplicated historical ping-pong buckets, and recalculated quotas for all `41` accounts. 24h usage dropped from `75.82 GiB` back to `20.65 GiB`, and month-to-date dropped from `482.84 GiB` back to `205.19 GiB`.
3. **Preventive code changes**:
   - `xconnect-edge-agent#167` explicitly binds `AGENT_PROXY_DOMAIN` to `xray_exporter_node_id` in `scripts/setup-observability.sh`.

---

## Future Safeguards

- Never copy `/etc/xray-exporter.env` or `/etc/systemd/system/xray-exporter*.service` across hosts.
- Changes made via `setup-observability.sh` or Ansible roles must pass the `AGENT_PROXY_DOMAIN == EXPORTER_NODE_ID` assertion gate.
