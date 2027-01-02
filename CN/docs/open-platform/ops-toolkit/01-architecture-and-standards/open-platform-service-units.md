---
title: Open Platform 服务单元
description: open-platform 仍保留为单一永久 Terraform 命名空间/状态，但其业务服务可通过 selfhost-orchestrator.yml 独立部署。
entity: open-platform
doc_type: architecture
lang: zh
status: published
tags:
  - open-platform
  - architecture
---

# Open Platform 服务单元

`open-platform` 仍保留为单一永久 Terraform 命名空间/状态，但其业务服务可通过 `selfhost-orchestrator.yml` 独立部署。

| `open_platform_service` | 服务 | Playbook | 公网端点 |
| --- | --- | --- | --- |
| `vault` | Vault | `deploy_vault_domain.yml` | `vault.svc.plus` |
| `iam` | Zitadel | `deploy_iam_domain.yml` | `iam.svc.plus` |
| `observability` | Grafana/VictoriaMetrics/VictoriaLogs/VictoriaTraces | `deploy_observability_domain.yml` | `observability.svc.plus` |
| `all` | 按依赖顺序部署以上全部三个服务 | `setup-open-platform-domain.yml` | 以上全部 |

## 调度契约

使用现有的 Selfhost Orchestrator，参数如下：

```text
target_domains=open-platform
open_platform_service=all|vault|iam|observability
operation=deploy
dns_mode=none
```

`all` 会先运行 Vault，再运行 IAM 与 Observability。基础组件就绪后可单独重新运行任一服务。服务选择器仅切换 Ansible playbook，不会创建额外的 Terraform 状态。

遗留的 `observability.svc.plus` 主机属于迁移源站，绝不会由这些 playbook 管理，也不会被纳入新的 `open-platform` 状态。

如需定向 UAT 灰度，请使用独立的 [`Observability server` 工作流](../.github/workflows/observability-server.yml)。它会以 `target_domains=open-platform`、`open_platform_service=observability` 和 `dns_mode=none` 调度 `Selfhost Orchestrator`；默认 Akamai 规格为 2C4G，工作负载需要更大余量时可选 4C8G。旧源站仍作为回滚端点。该工作流暴露独立的 `deployment_action`、`migration_mode`、`data_components` 与 `dns_action` 控制项。历史存储通过三组件矩阵及独立验证矩阵执行。`baseline` 使用在线应用快照；`final` 要求显式确认源站写入方已暂停。DNS 默认关闭。可选的 `cutover` 与 `rollback` 操作仅限于 `observability.svc.plus` A 记录并需要显式确认；切换还要求涵盖全部存储、验证通过，以及操作员证明基线恢复后历史查询一致。参数与恢复步骤请参见 [Observability 迁移运行手册](open-platform-observability-migration.md)。

## 仅部署模式

UAT Akamai `open-platform` 部署会设置 `OPEN_PLATFORM_DEPLOY_ONLY=true`。对于全新的 IAM 节点，这允许服务在环境级 IAM 密钥尚未迁移之前先行启动。除非显式提供 `ZITADEL_ADMIN_PASSWORD`，否则 role 会生成一次性初始密码。常规 UAT/PROD 部署仍保持严格模式，并要求存在：

```text
kv/data/<env>/iam
  zitadel-admin@iam.svc.plus
```

业务迁移与 DNS 切换仍为独立操作。
