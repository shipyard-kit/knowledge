---
title: EXPORTER_NODE_ID Uniqueness Constraint and Remediation for Billing Ping-Pong Loops Caused by Duplicate Identifiers
description: 'Consolidation note: Migrated from shipyard-platform/docs (original path: runbooks/2026-11-23-exporter-node-id-uniqueness-and-billing-pingpong.md). For the companion postmortem, see xconnect-docs/incidents/2026-11-2…'
entity: open-platform
doc_type: reference
lang: en
status: published
date: 2026-11-23
category: reference
tags:
- observability
- xray-exporter
- billing
- runbook
---

> **Consolidation Note**: Migrated from `shipyard-platform/docs` (original path: `runbooks/2026-11-23-exporter-node-id-uniqueness-and-billing-pingpong.md`). For the companion postmortem, see [xconnect-docs/incidents/2026-11-23-duplicate-exporter-node-id-billing-pingpong.md](../../xconnect/docs/incidents/2026-11-23-duplicate-exporter-node-id-billing-pingpong.md).

# Infra Runbook: `EXPORTER_NODE_ID` Uniqueness Constraint and Remediation for Billing Ping-Pong Loops Caused by Duplicate Identifiers

- **Date**: 2026-11-23
- **Organization**: `ai-workspace-infra`
- **Related Code PRs**:
  - [`ai-workspace-infra/playbooks#1046`](https://github.com/ai-workspace-infra/playbooks/pull/1046) (enforces the `EXPORTER_NODE_ID == AGENT_PROXY_DOMAIN` assertion and variable binding in `roles/vhosts/xray-exporter`)
  - [`ai-workspace-xstream/xconnect-edge-agent#167`](https://github.com/ai-workspace-xstream/xconnect-edge-agent/pull/167) (explicitly passes `agent_proxy_domain` and `xray_exporter_node_id` in `setup-observability.sh`)
- **Related Service and Data Docs**:
  - `ai-workspace-services/knowledge`: `docs/02-accounts/Runbook/Fix-Duplicate-Node-ID-Billing-Pingpong.md`
  - `ai-workspace-xstream/docs`: `incidents/2026-11-23-duplicate-exporter-node-id-billing-pingpong.md`

---

## 1. Background and Constraints

`ai-workspace-infra/playbooks` remains purely a collection of reusable standard Ansible roles; operational incident cases and cross-repository governance records are archived centrally in each organization's documentation repository.

During a production investigation on 2026-11-23, it was discovered that `/etc/xray-exporter.env` and `/etc/systemd/system/xray-exporter-{xhttp,tcp}.service` on `jp-xconnect-01.svc.plus` mistakenly retained `EXPORTER_NODE_ID=jp-xconnect-02.svc.plus`. As a result, two physical nodes pushed the same `(prod:jp-xconnect-02.svc.plus-xhttp, account_uuid)` checkpoint primary key to `billing-service`, triggering a per-minute ping-pong loop that reset and re-charged the full delta (inflating usage to `75.82 GiB` over 24h and `482.84 GiB` for the month).

---

## 2. Ansible / Infrastructure Mandatory Validation Rules (`playbooks#1046`)

1. `roles/vhosts/xray-exporter/defaults/main.yml`, `deploy_observability_agent.yml`, and `deploy_xray_exporter.yml` bind `xray_exporter_node_id` preferentially from `agent_proxy_domain` / `AGENT_PROXY_DOMAIN`.
2. `roles/vhosts/xray-exporter/templates/xray-exporter.env.j2` writes both `AGENT_PROXY_DOMAIN` and `EXPORTER_NODE_ID` as configuration comparison anchors.
3. `roles/vhosts/xray-exporter/tasks/main.yml` enforces assertions before rendering `.env`:
   - `xray_exporter_node_id` must be non-empty and must not be `localhost`, `localhost.localdomain`, or `127.0.0.1`;
   - if `AGENT_PROXY_DOMAIN` is present, `xray_exporter_node_id` must match it exactly.

---

## 3. Fleet-Wide Node Inspection Command (Read-Only Verification)

```bash
for host in \
  jp-xconnect-01.svc.plus \
  jp-xconnect-02.svc.plus \
  jp-xconnect-free-01.svc.plus \
  ph-xconnect.svc.plus \
  us-xconnect-los-angeles-custom-01.svc.plus \
  us-xconnect.svc.plus; do
  echo "=== $host ==="
  ssh -o ConnectTimeout=8 root@"$host" '
    grep -E "^(EXPORTER_NODE_ID|AGENT_PROXY_DOMAIN|EXPORTER_ENV)=" /etc/xray-exporter.env
    grep -h "ExecStart=" /etc/systemd/system/xray-exporter*.service
    systemctl is-active xray-exporter-xhttp xray-exporter-tcp vector
  '
done
```

Expected standard: on every host, `AGENT_PROXY_DOMAIN`, `EXPORTER_NODE_ID`, and the systemd `--node-id` prefix must match strictly and be globally unique.

---

## 4. Node Migration and Reinstallation Operational Discipline

1. Never copy `/etc/xray-exporter.env` or `/etc/systemd/system/xray-exporter*.service` verbatim from one node to a new node.
2. When switching the same domain between an old node and a new node, **you must first stop and disable `xray-exporter-*` and `vector` on the old node before enabling the exporter on the new node**, to prevent dual-active writes to the same `traffic_stat_checkpoints` primary key.
3. If abnormal pollution has already occurred in the production database, retain a backup table in `postgresql-prod` before taking action (for example, `public.traffic_minute_buckets_backup_20261123` in this incident), and perform historical bucket cleanup and `account_quota_states` recalculation in a single transaction.
