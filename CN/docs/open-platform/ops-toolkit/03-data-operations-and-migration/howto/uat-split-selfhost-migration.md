---
title: UAT 拆分 Selfhost 部署与迁移运行手册
description: 本运行手册描述隔离的 UAT 工作负载与安全迁移边界，不授权部署、数据复制、DNS 变更或退役现有 observability.svc.plus 主机。
entity: open-platform
doc_type: runbook
lang: zh
status: published
tags:
  - open-platform
  - operations
  - runbook
---

# UAT 拆分 Selfhost 部署与迁移运行手册

本运行手册描述隔离的 UAT 工作负载与安全迁移边界。它不授权部署、数据复制、DNS 变更或退役现有的 `observability.svc.plus` 主机。

## 工作负载映射

| 工作负载 | UAT 职责 | 编排边界 |
| --- | --- | --- |
| `web-saas` | `console-selfhost-uat.onwalk.net` 上的完整 Selfhost 栈（Console、Accounts、Billing、PostgreSQL 及配套服务） | 独立 Terraform 命名空间/状态 |
| `open-platform` | 用于 `observability.svc.plus` 与 `vault.svc.plus` 的新标准化永久节点 | 独立、保留的 Terraform 命名空间/状态 |
| `ai-workspace` | 完整 AI Workspace 套件，包括 `xworkmate-bridge` 及其 ACP/运行时组件 | 独立 Terraform 命名空间/状态；固定于 `sg-sin-2` / `g8-dedicated-8-4`（4C8G） |
| `agent-proxy-jp` | JP Agent Proxy | 独立 Terraform 命名空间/状态 |
| `agent-proxy-us` | US Agent Proxy | 独立 Terraform 命名空间/状态 |
| `agent-proxy-sg` | SG Agent Proxy | 独立 Terraform 命名空间/状态 |

TW/PH 必须保持 `management_mode: existing`、`provisioner: ansible` 与 `lifecycle: external`。它们绝不是 Terraform 创建/销毁目标。

六个 Akamai UAT 命名空间精确为：

```text
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/web-saas/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/open-platform/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/ai-workspace/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/agent-proxy-jp/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/agent-proxy-us/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/agent-proxy-sg/terraform.tfstate
```

请勿对 UAT Akamai 使用共享的 `selfhost`、`all` 或通用 `agent-proxy` 状态。每次运行仅调度一个命名空间。UAT Akamai 路由器会拒绝聚合目标，独立的 Akamai IaC 工作流也仅接受上述六个规范清单/工作区配对。

## Open Platform 迁移阶段

当前的 `ssh ubuntu@observability.svc.plus` 主机是一体化源站与回滚点。在迁移与验收全过程中，请保持其主机、用户、服务、DNS 与 Terraform 管理边界不变。不要将源站主机指向新节点、对其执行编排、将其加入 Terraform 清单/状态或自动退役它。

1. **盘点与备份** — 记录服务版本、数据位置、归属关系、数据库拓扑、Vault 存储/解封要求、证书、Caddy 路由与 DNS。执行应用一致性备份并记录其不可变位置/校验和。不要将密钥值写入运行日志。
2. **部署新目标** — 仅编排 `open-platform` 清单/状态；在新的标准化节点上引导服务。不要在任何目标列表或销毁计划中包含旧源站。
3. **同步数据** — 从已验证备份恢复/复制，并执行经显式评审的最终增量同步。每个有状态服务仅保留一个写入方；不要启动相互竞争的 Vault/PostgreSQL 写入方。
4. **双端健康验证** — 分别验证旧源站与新目标节点，包括 Vault 解封/健康状态、可观测性写入/查询、Caddy TLS/主机路由以及代表性应用读取。源站必须保持健康且未被修改，作为回滚端点。
5. **门禁式切换** — 需要操作员审批、备份引用、成功的目标与源站健康证据，以及经过演练的回滚至源站的 DNS 方案。仅在这些门禁通过后切换 `vault.svc.plus` / `observability.svc.plus`；立即复查两个公网名称与服务级健康状态。若任一检查失败，将记录的切换前 DNS 值恢复至源站并验证源站恢复。

验收通过后，新的 `open-platform` 节点作为永久资源继续承载 `observability.svc.plus` 与 `vault.svc.plus`。旧节点退役不在本运行手册范围内，必须在稳定观察窗口后作为独立、显式的未来变更执行。不存在自动源站销毁步骤；旧的 `observability.svc.plus` 源站绝不会被导入 Akamai Terraform 状态或销毁范围。

## 销毁门禁

Akamai 销毁预检仅允许以下五个清理命名空间之一：`web-saas`、`ai-workspace`、`agent-proxy-jp`、`agent-proxy-us` 或 `agent-proxy-sg`。它始终拒绝 `open-platform`、`selfhost` 与 `all`。在允许清理上述五个中的任何一个之前，必须在已评审 PR 中更新 `config/open-platform-uat-cleanup-acceptance.json`，填入迁移完成标志、验收期间源站未变更断言、双端健康门禁、状态隔离验证以及非空的备份/验收引用。该文件默认保持 pending，因此当前清理默认 fail closed。

上方列出的六个命名空间 key 是唯一受支持的状态布局。`open-platform` key 为永久保留；其余五个在验收通过后可独立销毁。不支持共享的 `selfhost` 状态。门禁会将每个受管 `linode_instance` 标签与所选 profile 清单对比；无标签或超出 profile 范围的资源会 fail closed。`observability.svc.plus` 默认是受保护的外部源站标签。由于聚合的 Akamai UAT 路由会被拒绝，该源站也无法通过聚合清单被捕获。

仅当以下条件全部满足后才允许执行清理序列：新 Open Platform 迁移已验收；目标与源站健康检查已通过；旧源站在验收期间保持未变更；已验证六个命名空间彼此独立且每个清理清单/状态均不包含 `open-platform`；备份与回滚引用已记录。随后分别销毁这五个非永久命名空间。绝不要执行工作区级或 `all` 销毁。

在不依赖云凭据或云 API 访问的情况下运行本地契约检查：

```bash
# Resource and host scope checks run in the pinned IaC/Playbooks owner. The
# Toolkit records the dispatch receipt and immutable ref only.
```

## 域名隔离

UAT Selfhost Caddy 名称必须来自 UAT CMDB/服务域名事实。绝不要将 PROD 主机名复制到 UAT inventory 或工作流中。源站名称 `observability.svc.plus` 与 `vault.svc.plus` 属于共享服务标识，但在门禁式切换阶段之前，其新目标路由保持不变。
