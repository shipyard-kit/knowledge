---
title: Vault Server 目标规划
description: 'epic #958 的规划记录。目标由项目所有者设定；每个目标列出其任务以及标记完成的证据。'
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - vault
  - security
---

# Vault Server 目标规划

epic [#958](https://github.com/ai-workspace-infra/platform-ops-toolkit/issues/958) 的规划记录。目标由项目所有者设定；每个目标列出其任务以及标记完成的证据。`scripts/planning/sync_vault_server_project.sh` 会将本文件同步至组织 GitHub Project（每个 issue 上的“Goal”字段）。

**结果：** 流水线驱动（`vault-server.yml`，单个工作流）、XConnect Gateway/One + Playbook + 监控，将 `vault.svc.plus` 从现有节点迁移至任意云——Vault 本身使用本地 Raft 存储、单节点或三节点，不再依赖 PostgreSQL。

**原则：** 简单、可靠、安全优先、始终有备份、始终可迁移。CI 绝不持有 root token、解封分片或操作员凭据；初始化、解封、仲裁确认与 rekey 保持人工操作。

| 目标 | 目的 | 任务 | 完成标准 | 负责人目标 |
| --- | --- | --- | --- | --- |
| G1 底座 | 云厂商中立流水线已合并并获授权 | #959 A1, #960 A2, #961 A3 | `vault-server.yml` 已在 `main`；GitOps 声明已合并；所有共享 JWT 角色 `--check` 通过；`prod` 要求评审 | _set_ |
| G2 新节点可观测 | 在任何 Vault 变更前新节点可达、已校验且受监控 | #962 B1, #963 B2, #966 B5 | 预检通过；私有 Raft 规则已实时验证；node/process exporter + Vector 指标可见 | _set_ |
| G3 零信任网络 | XConnect overlay 连接新节点、旧节点、操作员 Mac 与 CI | #967 C1 – #972 C6 | GitOps 中已写入 overlay IP/内部 DNS；仅限 Mac 的 SSH 策略；公网 SSH 规则已移除 | _set_ |
| G4 迁移 | 现有 Vault 就地转换并无数据丢失迁至新集群 | #974, #975 M1 – #980 M6 | 旧节点运行于 Raft；加密快照已异地存储且恢复演练通过；新节点成为 voter；leader 切至新节点；旧 peer 已移除；CI 读取从未中断 | _set_ |
| G5 加固与退役 | 旧节点的任何残留均无法解封或访问新集群 | #981 M7, #982 M8 | rekey + 轮换完成；旧 root token 已吊销；`vault_init.json` 已删除；Raft 使用私有地址；旧主机不再留存 Vault 数据 | _set_ |
| G6 可移植性 | 同一组阶段在 GCP、其他云或 VPS 上部署全新 1 节点或 3 节点集群 | #964 B3, #965 B4, #973 D1 | 使用相同的 GitOps 服务声明完成一次全新 GCP 运行与一次 VPS 运行 | _set_ |

## 流水线阶段（每次 dispatch 执行一个；每个阶段先检查实时状态）

| 阶段 | 路径 | 前置检查 | 执行动作 | 随后人工步骤 |
| --- | --- | --- | --- | --- |
| `migrate-auto` | 迁移 | 实时状态 | 挑选并运行下方下一个 `migrate-*` 步骤 | 按其提示操作，然后再次 dispatch |
| `node-preflight` | 任意 | SSH、sudo、无 swap | — | — |
| `node-process-metrics` | 任意 | 可访问性 | exporter + Vector | — |
| `migrate-preflight` | 迁移 | 旧节点已解封、磁盘、存储、密钥文件 | 只读报告 | — |
| `migrate-convert` | 迁移 | 旧节点已解封、overlay 地址 | 备份、停止、PG→Raft 就地转换、端口守卫、单节点 Raft | 解封（现有密钥） |
| `migrate-rollback` | 迁移 | 可访问性 | 恢复 PostgreSQL 后端 Vault | 解封 |
| `vault-snapshot` | 任意 | — | Raft 快照 → age 加密 → S3 | 离线保管 age 密钥 |
| `migrate-join` | 迁移 | 旧节点 Raft + active、新节点为空 | 新节点通过 overlay 加入 | 逐个解封；`raft list-peers` |
| `migrate-cutover` | 迁移 | Raft 仲裁（旧 + 新） | 使旧节点 step down | 迁移 DNS |
| `migrate-remove` | 迁移 | 旧节点为 standby | 移除旧 peer，停止旧 Vault | M7 rekey/轮换/吊销 |
| `fresh-leader` / `fresh-peers` | 全新 | 可访问性 / leader 已解封 | 安装 | 初始化 + 解封 / 解封 |
| `vault-raft-verify` | 任意 | Raft 仲裁 | — | `raft list-peers` |

## 迁移所需的 GitOps 补充配置

```yaml
# resources/svc.plus/shared/vault/server.yaml (spec)
automation:
  raft_operator_role: github-actions-platform-ops-toolkit-shared-vault-raft-operator
migration:
  raft_network: overlay            # private once the Gateway routes the VPC
  overlay_interface: xconone0
  source:
    id: jp-xhttp-contabo
    address: jp-xhttp-contabo.svc.plus
    ssh_port: 22
    ssh_user: vault-migrate
    ssh_host_ed25519: <pinned Ed25519 host key>
    overlay_address: <assigned XConnect IP>
  ssh_ca:
    role: github-actions-platform-ops-toolkit-shared-vault-legacy-ssh
    sign_path: ssh-client-signer/sign/vault-legacy-ops
backup:
  snapshot_role: github-actions-platform-ops-toolkit-shared-vault-snapshot
  age_recipient: <age1… public key; private key offline>
  destination: s3://<bucket>/vault/shared
  endpoint: https://<s3-endpoint>
  region: <region>
  credentials_path: kv/data/CICD/shared/vault-backup
```

## 状态日志

| 日期 | 变更 |
| --- | --- |
| 2026-09-25 | 创建规划；实现云厂商中立拆分与迁移阶段（尚未线上运行） |
| 2026-09-25 | 合并为单一工作流（#985）；主机侧迁移移至 playbooks（playbooks#488）；阶段重命名为 node-/vault-/fresh-/migrate- 分组；新增 `migrate-auto` |
