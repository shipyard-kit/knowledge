---
title: 统一数据库备份与容灾方案（PostgreSQL）
description: 本文基于 install.svc.plus 生产环境的实际部署，说明全局 PostgreSQL 数据库备份、恢复与容灾（DR）的标准操作流程。
entity: open-platform
doc_type: runbook
lang: zh
status: published
tags:
  - open-platform
  - postgresql
  - operations
  - runbook
---

# 统一数据库备份与容灾方案（PostgreSQL）

本文基于 `install.svc.plus` 生产环境的实际部署，说明全局 PostgreSQL 数据库备份、恢复与容灾（DR）的标准操作流程。

## 1. 生产数据库架构清单

| 实例用途 | 运行模式 | 监听端口/地址 | 包含的业务数据库 |
| :--- | :--- | :--- | :--- |
| **全局 AI/IAM/代码数据库** | Docker (`postgresql-svc-plus`) | `127.0.0.1:5432` | Account、LiteLLM、Knowledge DB (RAG)、Zitadel IAM、Gitea Code |

## 2. 统一备份策略

为了实现无缝容灾恢复，建议采用**逻辑备份**结合**异地同步**的策略。

### 2.1 编写全局备份脚本

在宿主机（`install.svc.plus`）的 `/opt/backup/` 目录下创建统一备份脚本 `pg_backup.sh`：

```bash
#!/bin/bash
# ==========================================
# Unified PostgreSQL Backup Script
# ==========================================
BACKUP_DIR="/var/backups/postgresql"
DATE=$(date +"%Y%m%d_%H%M%S")
mkdir -p $BACKUP_DIR

echo "[INFO] Backing up all business databases (Port 15432)..."
DB_URL_BASE="postgres://svcplus_vps:<YOUR_PASSWORD>@127.0.0.1:15432"
for DB in account litellm knowledge_db; do
    pg_dump "$DB_URL_BASE/$DB?sslmode=disable" | gzip > "$BACKUP_DIR/${DB}_$DATE.sql.gz"
done

echo "[INFO] Backing up Zitadel IAM database..."
docker exec postgresql-svc-plus pg_dump -U postgres zitadel | gzip > "$BACKUP_DIR/zitadel_$DATE.sql.gz"

echo "[INFO] Backing up Gitea Code database..."
docker exec postgresql-svc-plus pg_dump -U postgres gitea | gzip > "$BACKUP_DIR/gitea_$DATE.sql.gz"

echo "[INFO] Cleaning up backups older than 7 days..."
find $BACKUP_DIR -type f -name "*.sql.gz" -mtime +7 -delete

echo "[INFO] Backup complete!"
```

> [!TIP]
> 建议将备份文件推送到异地 S3（如 MinIO），或通过 `rclone` 同步至其他云存储，以防数据中心级灾难。

### 2.2 配置定时任务（Cron）

使用 `crontab -e` 添加每天凌晨 3:00 的自动备份任务：
```cron
0 3 * * * /bin/bash /opt/backup/pg_backup.sh >> /var/log/pg_backup.log 2>&1
```

## 3. 容灾与恢复

发生数据损坏或整机迁移时，请严格遵循以下恢复顺序。

> [!WARNING]
> 执行恢复前，必须停止产生写入流量的业务服务（如 Gitea、LiteLLM 等），仅保持 PostgreSQL 进程运行。

### 3.1 恢复全局业务数据库
包括：`Account`、`LiteLLM`、`Knowledge DB (RAG)`
```bash
# Decompress the backup file and import directly using credentials (using account as an example)
gunzip -c /var/backups/postgresql/account_YYYYMMDD.sql.gz | psql "postgres://svcplus_vps:<YOUR_PASSWORD>@127.0.0.1:15432/account?sslmode=disable"
```

### 3.2 恢复 Zitadel IAM 数据库
```bash
# Decompress the backup file and import
gunzip -c /var/backups/postgresql/zitadel_YYYYMMDD.sql.gz | docker exec -i postgresql-svc-plus psql -U postgres -d zitadel
```

### 3.3 恢复 Gitea Code 数据库
```bash
# Decompress the backup file and import
gunzip -c /var/backups/postgresql/gitea_YYYYMMDD.sql.gz | docker exec -i postgresql-svc-plus psql -U postgres -d gitea
```

## 4. 高可用与进阶建议

对于当前单节点架构，逻辑备份（`pg_dumpall`）足以满足大多数场景，但会带来约 24 小时的 RPO（恢复点目标，取决于备份频率）。

> [!IMPORTANT]
> **容灾等级升级建议：**
> 1. **增量备份（WAL 归档）**：对于高关键度的核心 AI 业务数据库和 Gitea，可考虑引入 `pgBackRest` 或 `WAL-G`，将物理 WAL 日志实时归档至 S3（MinIO）。这可将丢失数据风险（RPO）降至分钟级。
> 2. **应用级容灾**：
>    - Vault 存储加密密钥不能仅保存在数据库中。请确保 Vault 的物理 Root Token / Unseal Keys 已安全离线保存。
>    - 对于 Gitea，除了备份数据库外，还必须定期备份宿主机上的 `/var/lib/gitea/data`（Git 裸仓库数据与 LFS 产物）。可利用 Gitea 内置的 `gitea dump` 命令实现数据 + 仓库的统一备份。
