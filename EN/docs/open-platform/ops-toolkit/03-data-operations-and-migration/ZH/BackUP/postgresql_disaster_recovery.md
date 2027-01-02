---
title: Unified Database Backup and Disaster Recovery Plan (PostgreSQL)
description: Based on the actual production deployment at install.svc.plus, this document plans and organizes standard operating procedures (SOPs) for global PostgreSQL backup, restore, and disaster recovery (DR).
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - postgresql
  - operations
  - runbook
---

# Unified Database Backup and Disaster Recovery Plan (PostgreSQL)

Based on the actual production deployment at `install.svc.plus`, this document plans and organizes standard operating procedures (SOPs) for global PostgreSQL backup, restore, and disaster recovery (DR).

## 1. Production Database Architecture Inventory

| Instance Purpose | Runtime Mode | Listen Port / Address | Hosted Application Databases |
| :--- | :--- | :--- | :--- |
| **Core AI/IAM/Code Global DB** | Docker (`postgresql-svc-plus`) | `127.0.0.1:5432` | Account, LiteLLM, Knowledge DB (RAG), Zitadel IAM, Gitea Code |

## 2. Unified Backup Strategy

To achieve seamless disaster recovery, use **logical backups** combined with **scheduled offsite sync**.

### 2.1 Write the Global Backup Script

Create a unified backup script `pg_backup.sh` under `/opt/backup/` on the host (`install.svc.plus`):

```bash
#!/bin/bash
# ==========================================
# 统一 PostgreSQL 备份脚本
# ==========================================
BACKUP_DIR="/var/backups/postgresql"
DATE=$(date +"%Y%m%d_%H%M%S")
mkdir -p $BACKUP_DIR

echo "[INFO] 开始备份所有业务库 (15432 端口)..."
DB_URL_BASE="postgres://svcplus_vps:<YOUR_PASSWORD>@127.0.0.1:15432"
for DB in account litellm knowledge_db; do
    pg_dump "$DB_URL_BASE/$DB?sslmode=disable" | gzip > "$BACKUP_DIR/${DB}_$DATE.sql.gz"
done

echo "[INFO] 开始备份 Zitadel 认证库..."
docker exec postgresql-svc-plus pg_dump -U postgres zitadel | gzip > "$BACKUP_DIR/zitadel_$DATE.sql.gz"

echo "[INFO] 开始备份 Gitea 代码库..."
docker exec postgresql-svc-plus pg_dump -U postgres gitea | gzip > "$BACKUP_DIR/gitea_$DATE.sql.gz"

echo "[INFO] 清理 7 天前的旧备份..."
find $BACKUP_DIR -type f -name "*.sql.gz" -mtime +7 -delete

echo "[INFO] 备份完成！"
```

> [!TIP]
> Encrypt backup files and ship them to offsite S3-compatible object storage. We have implemented the automated script `backup_postgres.sh`, which fetches S3 credentials dynamically from Vault and performs strong encrypted backups.

### 2.2 Automated Encrypted Backup to S3 (Recommended)

The updated backup script is located at [backup_postgres.sh](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/scripts/backup/backup_postgres.sh). It performs the following steps:
1. Runs a Python helper script to authenticate to Vault (`https://vault.svc.plus`) via JWT auth or token.
2. Dynamically pulls S3 object storage credentials (`TF_STATE_BUCKET`, `TF_STATE_ACCESS_KEY`, `TF_STATE_SECRET_KEY`, `TF_STATE_ENDPOINT`, `TF_STATE_REGION`) from Vault secret path `kv/CICD/<env>/iac_state`.
3. Runs `pg_dump` to create a logical backup of each database inside `postgresql-svc-plus`.
4. Uses `openssl` to apply strong symmetric encryption (AES-256-CBC, PBKDF2 key derivation) to each exported archive.
5. Calls `aws s3 cp` to upload the encrypted cold backup to the designated S3 bucket.

#### 2.2.1 Local Deployment Steps

1. Copy the script to `/opt/backup/backup_postgres.sh` on the host and ensure it is executable.
2. Create the credentials config file `/opt/backup/.backup_env` on the host (permissions `chmod 600`):
```bash
# 高强度对称加密口令（务必离线备份）
export BACKUP_ENCRYPTION_PASS="YourSuperSecurePassphrase"

# Vault 连接信息与鉴权
export VAULT_ADDR="https://vault.svc.plus"
export VAULT_TOKEN="your_vault_token" # 或者是 JWT 方式对应的环境变量 VAULT_JWT 和 VAULT_ROLE
```

#### 2.2.2 Configure Cron Schedule

Use `crontab -e` to run the encrypted S3 backup daily at 03:00 AM:
```cron
0 3 * * * /bin/bash -c "source /opt/backup/.backup_env && /bin/bash /opt/backup/backup_postgres.sh" >> /var/log/pg_backup_s3.log 2>&1
```


## 3. Disaster Recovery and Restore

When data corruption or a full-host migration occurs, strictly follow the restore order below.

> [!WARNING]
> Before restoring, stop all application services that generate write traffic (such as Gitea, LiteLLM, etc.), leaving only the PostgreSQL process running.

### 3.1 Restore Global Business Databases
Includes: `Account`, `LiteLLM`, `Knowledge DB (RAG)`
```bash
# 解压备份文件并使用凭证直接导入 (以 account 为例)
gunzip -c /var/backups/postgresql/account_YYYYMMDD.sql.gz | psql "postgres://svcplus_vps:<YOUR_PASSWORD>@127.0.0.1:15432/account?sslmode=disable"
```

### 3.2 Restore the Zitadel Auth Database
```bash
# 解压备份文件并导入
gunzip -c /var/backups/postgresql/zitadel_YYYYMMDD.sql.gz | docker exec -i postgresql-svc-plus psql -U postgres -d zitadel
```

### 3.3 Restore the Gitea Code Database
```bash
# 解压备份文件并导入
gunzip -c /var/backups/postgresql/gitea_YYYYMMDD.sql.gz | docker exec -i postgresql-svc-plus psql -U postgres -d gitea
```

## 4. High Availability and Advanced Recommendations (Disaster Recovery)

For the current single-host multi-instance architecture, logical backups (`pg_dumpall`) suffice for most scenarios, but carry an RPO (Recovery Point Objective) of roughly 24 hours (depending on backup frequency).

> [!IMPORTANT]
> **Recommendations to raise DR readiness:**
> 1. **Incremental backups (WAL archiving)**: For mission-critical AI core service databases and Gitea, adopt `pgBackRest` or `WAL-G` to archive physical WAL logs in real time to S3 (MinIO). This reduces the data loss window (RPO) to minutes.
> 2. **Application-level DR**:
>    - Vault Storage encryption/decryption keys must not live solely in the database; ensure Vault's physical Root Token and Unseal Keys are stored safely offline.
>    - Beyond backing up the Gitea database, regularly back up `/var/lib/gitea/data` on the host (bare Git repositories and LFS artifacts). Use Gitea's built-in `gitea dump` command for combined database + repository backups.
