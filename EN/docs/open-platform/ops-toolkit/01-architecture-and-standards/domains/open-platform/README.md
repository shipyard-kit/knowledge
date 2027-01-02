---
title: 'Open Platform and Infrastructure Domain (Domain: open-platform)'
description: This domain contains the underlying development components, security authentication mechanisms, and global observability foundation powering the entire AI workspace
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Open Platform and Infrastructure Domain (Domain: open-platform)

This domain contains the underlying development components, security authentication mechanisms, and global observability foundation powering the entire AI workspace.

## 1. Asset and Component Inventory

### Open Platform Core
- **Gitea**: `gitea.svc.plus` (localhost:3001) - Private Git code hosting platform
- **Vault**: `vault.svc.plus` (127.0.0.1:8200) - Unified secrets and configuration center
- **IAM (Zitadel)**: `iam.svc.plus` - IAM Global SSO (API & UI)
- **PostgreSQL**: `postgresql-platform.onwalk.net` - Core stateful database for the open platform (shares host resources with primary services)
- **PostgreSQL Tunnel**: `postgresql-contabo...` - Static responder endpoint used for TLS handshake probes or specific proxy entry points

### Observability Stack
Unified monitoring and observability cluster: `observability.svc.plus`, routed by path to internal components:
- **`/grafana/*`**: Grafana (127.0.0.1:3000) - Visualization dashboards (including default root redirect)
- **`/ingest/metrics/*`, `/vmetrics/*`**: VictoriaMetrics (127.0.0.1:8428) - Prometheus metrics ingestion and query
- **`/ingest/logs/*`, `/vlogs/*`**: VictoriaLogs / Loki (127.0.0.1:9428) - Log ingestion and query
- **`/ingest/otlp/*`, `/vtraces/*`**: OpenTelemetry (127.0.0.1:4318 / 10428) - Distributed tracing
- **`/insight/*`**: Insight Workbench (127.0.0.1:8082) - ⚠️[Planned Deprecation] Data analytics workbench
- **`/vmalert/*`**: VictoriaMetrics Alerting Engine (127.0.0.1:8880) - Alerting engine
- **`/alertmgr/*`**: Alertmanager (127.0.0.1:9059) - Alert routing and dispatch
- **`/blackbox/*`**: Blackbox Exporter (127.0.0.1:9115) - Network and domain synthetic probing

## 2. Backup and Sync Strategy

### Gitea Incremental Sync and Database Backup
Gitea migration is the centerpiece of this domain; avoid filling up the disk.
1. **Database Export**: Gitea uses a dedicated PostgreSQL 16 instance (`127.0.0.1:5434`)
```bash
sudo -u postgres pg_dumpall -p 5434 | gzip > /var/backups/postgresql/gitea_backup.sql.gz
```
2. **Incremental Streaming Transfer of Git Repositories and LFS**:
```bash
rsync -avz --delete /var/lib/gitea/data/ backup-server:/var/lib/gitea/data/
```

### Zitadel (IAM) Backup
Zitadel IAM database (inside container):
```bash
docker exec zitadel-db-1 pg_dumpall -U postgres | gzip > /var/backups/postgresql/zitadel_backup.sql.gz
```

### Vault Migration
Because Vault's storage layer is managed by the AI core domain or uses integrated Raft, ensure that JWT Role authorizations and the corresponding unseal keys can be faithfully reproduced on the target server during migration.

### Observability Stack Sync
VictoriaMetrics (`vmetrics-data`) and VictoriaLogs (`vlogs-data`) hold huge data volumes. Directory-level incremental `rsync` or long-term object storage archiving is normally used, migrating only the latest hot data.

## 3. Recovery and Bring-Up Procedure

1. **Start Core Dependencies First**: Restore the Zitadel database first and bring up IAM to ensure a healthy login channel.
2. **Restore Credentials**: Restore Vault state and unseal it using its unseal keys.
3. **Mount and Restore Bulk Data**: Restore data volumes for Gitea and the observability stack, then restart via `docker-compose`.
