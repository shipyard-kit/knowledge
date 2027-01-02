---
title: Unified Vault Data Backup and Disaster Recovery Plan
description: Based on the actual production deployment at install.svc.plus, this document outlines and organizes the standard operating procedures (SOPs) for HashiCorp Vault backup, restore, and disaster recovery (DR).
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
---

# Unified Vault Data Backup and Disaster Recovery Plan

Based on the actual production deployment at `install.svc.plus`, this document outlines and organizes the standard operating procedures (SOPs) for HashiCorp Vault backup, restore, and disaster recovery (DR).

---

## 1. Vault Disaster Recovery Architecture Overview

Vault data backup and recovery can be performed at two distinct layers:

1. **Underlying Storage-Level Backup (Storage Engine Layer)**
   - **Mechanism**: In production, Vault uses PostgreSQL as its storage backend (specifically, the `vault_storage` database in the `postgresql-svc-plus` container).
   - **Characteristics**: Backing up the `vault_storage` database produces a complete cold backup of all Vault data. The backed-up data remains encrypted at rest, so restoring requires the original Vault instance's **Shamir Unseal Keys**.
   - **Use Case**: Full infrastructure-level recovery after total host failure, a failed major version upgrade, or storage media corruption.

2. **Application/API-Level Backup (KV2 Secrets Engine Layer)**
   - **Mechanism**: Uses the Vault API to recursively retrieve all plaintext key-value pairs across all KV secrets engines, export them into a local JSON structure, symmetrically encrypt them with an external passphrase, and upload them to object storage.
   - **Characteristics**: Independent of the underlying database and supports cross-platform and cross-storage-backend migration. Allows backing up and restoring individual KV secrets using only an admin token, without requiring physical host access.
   - **Use Case**: Recovering accidentally deleted secret paths, or selectively synchronizing/migrating KV configurations across environments.

> [!CAUTION]
> **Physical Security Line of Defense**:
> Regardless of whether you use storage-level or API-level backups, Vault's **Shamir Unseal Keys** and **Root Token** **cannot** be automatically backed up from the running API or database. Be sure to store them securely offline (for example, printed on paper or stored on offline physical media). If the Shamir Keys are lost, database backups become completely unusable because the master key cannot be decrypted.

---

## 2. Automated Backup Strategy (API-Level / Full KV2 Backup)

Automated backup and restore scripts are provided in the project:
- **Backup script**: [backup_vault_kv.py](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/scripts/backup/backup_vault_kv.py)
- **Restore script**: [restore_vault_kv.py](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/scripts/backup/restore_vault_kv.py)

### 2.1 Backup Workflow
1. The script connects to Vault using `VAULT_ADDR` and `VAULT_TOKEN` (or dynamic login via `VAULT_JWT` + `VAULT_ROLE`).
2. It automatically queries `/v1/sys/mounts` and filters for all active secrets engines with `type: kv`.
3. If S3 environment variables are not configured, it automatically reads the S3 access credentials from `kv/CICD` in Vault.
4. It recursively crawls all secrets under each KV engine and assembles them into a unified JSON structure.
5. It encrypts the JSON data locally using strong `openssl aes-256-cbc` PBKDF2 encryption.
6. It uploads the encrypted `.json.enc` archive to the `vault-backups/` prefix in the S3 bucket.

### 2.2 Local Cron Job Configuration

1. Copy `backup_vault_kv.py` to `/opt/backup/backup_vault_kv.py` on the host and ensure it is executable.
2. Create the credentials environment file `/opt/backup/.backup_env` (`chmod 600`):
```bash
# Vault API 访问地址
export VAULT_ADDR="https://vault.svc.plus"

# 鉴权方式（二选一）：
# 选项 A：使用静态 Admin Token
export VAULT_TOKEN="your_vault_admin_token"
# 选项 B：使用 JWT Role 鉴权
# export VAULT_JWT="your_jwt_string"
# export VAULT_ROLE="backup-role"

# 异地备份强加密口令（务必保管好，解密必须）
export BACKUP_ENCRYPTION_PASS="YourSuperSecurePassphrase"
```
3. Add a Cron job on the host (runs automatically every day at 03:30):
```cron
30 3 * * * /bin/bash -c "source /opt/backup/.backup_env && /usr/bin/python3 /opt/backup/backup_vault_kv.py" >> /var/log/vault_backup_s3.log 2>&1
```

---

## 3. Disaster Recovery and Restore Procedures

### 3.1 Restoring Storage-Level Data (Storage Backend Recovery)
When Vault fails completely and you need to restore data to the last database backup point:

1. **Stop the Vault service** (to prevent further writes to the database):
   ```bash
   systemctl stop vault
   ```
2. **Restore the `vault_storage` database**:
   Following the PostgreSQL disaster recovery plan, restore the encrypted `vault_storage` database backup into `postgresql-svc-plus`.
3. **Start the Vault service**:
   ```bash
   systemctl start vault
   ```
4. **Manually unseal Vault**:
   Vault starts in a Sealed state. From a secure terminal, enter the Shamir key shares one by one until Vault is unsealed:
   ```bash
   vault operator unseal
   ```

### 3.2 Restoring API/KV-Level Secrets (Using the Automated Script)
When you want to restore specific KV secrets from an encrypted backup downloaded from S3:

1. **Prepare the backup file**: Download the encrypted backup archive `vault_backup_YYYYMMDD_HHMMSS.json.enc` from S3.
2. **Run the restore script**:
   Export the required environment variables and pass the encrypted backup file path:
   ```bash
   export VAULT_ADDR="https://vault.svc.plus"
   export VAULT_TOKEN="your_vault_token"
   export BACKUP_ENCRYPTION_PASS="YourSuperSecurePassphrase"

   /opt/backup/restore_vault_kv.py ./vault_backup_YYYYMMDD_HHMMSS.json.enc
   ```
3. **The script automatically performs the following steps**:
   - Decrypts the backup archive to JSON using OpenSSL.
   - Parses all secrets engines recorded in the backup and checks whether each is enabled on the target Vault. If not, it automatically enables the corresponding KV secrets engine (detecting KV v1 or v2 mode automatically).
   - Writes every secret back to its target path.

---

## 4. Routine Disaster Recovery Checklist
- [ ] Verify that the backup passphrase `BACKUP_ENCRYPTION_PASS` is recorded in the team's offline password manager.
- [ ] Verify that the three/five Shamir key shares generated during Vault initialization are stored on separate, secure offline media.
- [ ] Periodically (for example, quarterly) download a backup archive from S3 and run `openssl enc -d` in a test environment to verify decryption and confirm there is no corruption or passphrase mismatch.
