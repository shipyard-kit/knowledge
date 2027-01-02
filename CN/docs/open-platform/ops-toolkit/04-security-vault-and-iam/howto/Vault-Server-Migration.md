---
title: 将 vault.svc.plus 迁移至新 Raft 集群
description: '目标与任务链接：docs/planning/vault-server-goals.md（epic #958）'
entity: open-platform
doc_type: runbook
lang: zh
status: published
tags:
  - open-platform
  - vault
  - security
  - runbook
---

# 将 vault.svc.plus 迁移至新 Raft 集群

目标与任务链接：`docs/planning/vault-server-goals.md`（epic [#958](https://github.com/ai-workspace-infra/platform-ops-toolkit/issues/958)）。

现有节点会就地转换为单节点 Raft（Vault 自身的本地存储，此后不再依赖 PostgreSQL）。随后新节点通过 XConnect 加入该集群并接管 leader 角色，最后移除旧节点。唯一停机时间是短暂的就地转换过程。所有步骤均通过 **Actions → Vault server**（`vault-server.yml`）以 `deploy_action=none`、每次 dispatch 执行一个 `service_stage` 的方式运行。每个阶段都会先检查实时状态，若前置步骤（包括手动步骤）尚未完成则拒绝继续。

GitHub Actions 绝不会接收 root token、解封分片或操作员凭据。变更线上 Vault 的操作需要提供下方所示的 `confirm` 短语；受保护的 `prod` Environment 仍会请求审批。

## 一次性准备

1. **Vault 角色**，在 `main` 分支上从经授权的管理员终端执行：
   ```bash
   bash scripts/vault/bootstrap_shared_gcp_roles.sh --apply   # adds legacy-ssh, snapshot, raft-operator
   VAULT_LEGACY_SSH_USER=vault-migrate bash scripts/vault/bootstrap_shared_ssh_ca.sh --apply
   bash scripts/vault/bootstrap_shared_ssh_ca.sh --print-ca    # public key for step 2
   ```
2. **现有节点**（仅执行一次，以 root 身份）：创建具备免密 sudo 的 `vault-migrate` 用户，将打印的 CA 公钥安装为 `/etc/ssh/vault-user-ca.pub`，在 `sshd_config` 中添加 `TrustedUserCAKeys /etc/ssh/vault-user-ca.pub` 与 `AuthorizedPrincipalsFile /etc/ssh/auth_principals/%u`，将 `vault-migrate` 写入 `/etc/ssh/auth_principals/vault-migrate`，并重载 sshd。确保主机无 swap 且已安装 `nftables`。此后 CI 仅使用 30 分钟有效期的证书登录。
3. **备份目标**：将 S3 兼容存储桶的 `access_key_id` / `secret_access_key` 写入 `kv/CICD/shared/vault-backup`；离线生成 age 密钥对，并确保私钥不留在任何服务器与 CI 中。
4. **GitOps**：向 `resources/svc.plus/shared/vault/server.yaml` 添加 `automation.raft_operator_role`、`migration` 与 `backup`（模板见目标文档）。`migration.source.overlay_address` 是分配给旧节点的 XConnect IP；Raft 绝不使用公网地址。

## 自动模式（推荐）

以 `service_stage=migrate-auto` 与 `confirm=MIGRATE-VAULT-AUTO`（且 `deploy_action=none`）进行 dispatch。每次运行都会探测旧节点与新节点，执行唯一安全的下一步，并在需要人工介入时停止并在运行摘要中提示。完成该人工步骤后再次 dispatch `migrate-auto`；重复直到摘要提示迁移完成。

| 探测到的实时状态 | 执行动作 | 随后需人工完成 |
| --- | --- | --- |
| 旧节点运行于 PostgreSQL 且已解封 | `migrate-convert` | 使用现有密钥解封旧节点 |
| 旧节点运行于 Raft，新节点为空 | `vault-snapshot`，随后 `migrate-join` | 解封每个新节点；检查 `vault operator raft list-peers` |
| 所有节点已解封，旧节点为 leader | `migrate-cutover` | 将 `vault.svc.plus` DNS 指向新入口 |
| 旧节点为 standby，DNS 已迁移 | `migrate-remove` | rekey、轮换并吊销旧 root token（M7） |
| 旧节点已退役，新节点为 leader | 无动作（已完成） | 从 GitOps 移除 `spec.migration` |

自动模式绝不会执行初始化或解封，绝不会自行回滚，除非声明了 `spec.backup` 否则拒绝让新节点加入（它会先获取加密快照），且在服务域名仍解析到旧节点时拒绝移除旧 peer。每个被选中的步骤仍会执行其自身的前置/后置检查。

## 阶段列表（手动模式）

每个步骤也可按名称单独 dispatch。命名分组如下：`node-*` 与 `vault-*` 适用于两条路径，`fresh-*` 适用于全新集群，`migrate-*` 适用于迁移现有节点。

| # | `service_stage` | `confirm` | 完成后需人工操作 |
| --- | --- | --- | --- |
| 1 | `node-preflight` | — | — |
| 2 | `node-process-metrics` | — | 检查仪表盘 |
| 3 | `migrate-preflight` | — | 阅读告警（磁盘密钥文件、版本） |
| 4 | `migrate-convert` | `CONVERT-VAULT-TO-RAFT` | 使用现有密钥解封旧节点；检查 `vault.svc.plus` |
| 5 | `vault-snapshot` | — | 在临时节点上执行恢复演练（M3） |
| 6 | `migrate-join` | — | 解封每个新节点（现有密钥）；`vault operator raft list-peers` 显示全部 voter |
| 7 | `vault-raft-verify` | — | — |
| 8 | `migrate-cutover` | `MOVE-VAULT-LEADER` | 将 `vault.svc.plus` DNS 迁移至新入口 |
| 9 | `migrate-remove` | `REMOVE-LEGACY-VAULT-PEER` | **rekey、轮换、吊销旧 root token，并删除 `vault_init.json`** |

各变更阶段的作用说明。主机变更作为 `ai-workspace-infra/playbooks` 中 `deploy_vault_legacy_migration.yml` 的 tag 执行（role 为 `vhosts/vault_legacy_migration` 与 `vhosts/vault_port_guard`）；toolkit 仅负责编排并调用 Vault API。

- `migrate-convert`（先执行 tag `vault-legacy-convert`，再执行 `vault-single-raft`）：在旧主机上备份 `vault_storage`（`/var/backups/vault-migration`，权限 0600，sha256），停止 Vault，通过经评审的 `vault_operator_data.sh migrate-offline` 运行 `vault operator migrate`，将本地 PostgreSQL（只读，127.0.0.1）迁移至 `/opt/vault/data`，加载 `vault_port_guard` nftables 表（仅从回环地址与 overlay 接口开放 8200/8201），随后写入 Raft 配置并启动 Vault。PostgreSQL 本身不会被重启或写入。可通过 `migrate-rollback`（`ROLLBACK-VAULT-TO-POSTGRESQL`，tag `vault-legacy-rollback`）撤销；转换后写入 Raft 的数据不会回迁。
- `vault-snapshot`：通过 API 使用仅限快照的 token 获取快照，校验校验和，在 runner 上进行 age 加密，仅上传密文。
- `migrate-cutover`：使旧节点 step down（若其再次当选则重试）直到新节点成为 leader。旧节点通过向新 leader 转发继续提供服务，因此 DNS 可按自身节奏切换。
- `migrate-remove`：仅当新节点为 leader 且全部新节点均为 voter 时，通过 Vault API 仅移除已声明的源 peer，随后（tag `vault-legacy-retire`）停止并禁用旧主机上的 Vault；其数据在正式下线前予以保留。

完成第 9 步后，从 GitOps 移除 `spec.migration`；此后 `vault-raft-verify` 仅检查新节点。
