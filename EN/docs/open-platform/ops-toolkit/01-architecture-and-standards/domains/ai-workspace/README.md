---
title: 'AI Workspace Core Business Domain (Domain: ai-workspace)'
description: This domain covers core AI agent and model-scheduling workflows, responsible for migration and disaster recovery of LLM routing, gateways, and persistent workflow data.
entity: xworkmate
doc_type: architecture
lang: en
status: published
tags:
  - ai-workspace
  - architecture
  - open-platform
---

# AI Workspace Core Business Domain (Domain: ai-workspace)

This domain covers core AI agent and model-scheduling workflows, responsible for migration and disaster recovery of LLM routing, gateways, and persistent workflow data.

## 1. Asset and Component Inventory

Core applications and listening ports in this domain:
- **XWorkmate Bridge**: `xworkmate-bridge.svc.plus` (127.0.0.1:8787)
- **LiteLLM (API)**: `api.svc.plus` (127.0.0.1:4000)
- **LiteLLM (UI)**: `litellm.svc.plus` (127.0.0.1:4000)
- **OpenClaw (Bot)**: `openclaw.svc.plus` (127.0.0.1:18789)
- **Hermes**: `hermes.svc.plus` (127.0.0.1:18180)
- **QMD**
- **PostgreSQL**: `postgresql-ai-workspace.onwalk.net` — strongly stateful database for the AI core business domain (shares host resources with the primary service)

### Related Database Assets
Business databases running inside the AI core database Docker container (`postgresql-svc-plus`, `127.0.0.1:15432`):
- `account`
- `vault_storage`
- `artifact`
- `litellm`
- `openclaw`
- `qmd`
- `rag`
- `notification`
- `scheduler`
- `audit`

### Key Files and Stateful Volumes
- **OpenClaw (AI Gateway) working directory**: `openclaw workdir` (contains local AI Gateway caches, temporary embedding/vectorization data, and model assets)

## 2. Backup and Sync Strategy

### Database Backup Example (PostgreSQL)
Use `pg_dump` to export each database above individually:
```bash
DB_URL_BASE="postgres://svcplus_vps:<YOUR_PASSWORD>@127.0.0.1:15432"
for DB in account litellm openclaw qmd rag notification scheduler audit artifact vault_storage; do
    pg_dump "$DB_URL_BASE/$DB?sslmode=disable" | gzip > "/var/backups/postgresql/${DB}_backup.sql.gz"
done
```

### File State Synchronization
Synchronize `openclaw workdir` to the target host via incremental sync:
```bash
rsync -avz --delete /path/to/openclaw/workdir/ backup-server:/path/to/backup/openclaw/
```

## 3. Recovery and Bring-Up Procedure
1. **Restore databases**: Decompress and import each `sql.gz` backup into its corresponding database.
2. **Restore volumes**: Place `openclaw workdir` at the exact target absolute path and fix ownership/permissions.
3. **Start services**: Run `docker-compose up -d` via the corresponding IaC or Ansible role to start LiteLLM, OpenClaw, Hermes, and related services.
