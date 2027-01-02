---
title: 实例变配工作流（Resize Instance）
description: resize-instance.yaml 是变更 Vultr 实例规格的显式工作流。不得使用常规平台部署对现有实例执行降配。
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - gitops
---

# 实例变配工作流（Resize Instance）

`resize-instance.yaml` 是变更 Vultr 实例规格的显式工作流。不得使用常规平台部署对现有实例执行降配：Vultr 会拒绝诸如 `vc2-4c-8gb -> vc2-2c-4gb` 这样的就地降配。

## 模式

- `same`：无基础设施变更。
- `upgrade`：将现有实例导入本地操作用 Terraform 状态，应用更高规格，随后执行常规健康检查。
- `downgrade`：创建快照，在隔离的 Terraform 状态中基于该快照创建替换实例，通过目标主机名检查替换实例，可选切换 Cloudflare A 记录，在观察窗口期间保留源实例，且仅在显式选择 `destroy_old_instance=true` 时才删除源实例。

替换模块位于 `iac_modules` 仓库的 `terraform-hcl-standard/vultr-vps/modules/resize-instance`。

## 安全门禁

1. 预检会从 Vultr 读取当前实例，并在任何变更前校验规格变更方向。
2. 降配要求 `confirm_resize=true`。
3. 替换 Terraform 必须精确包含一次创建与零次删除。
4. 仅在替换实例健康检查通过且选择了 `switch_dns=true` 时才修改 DNS。
5. 默认在观察窗口期间保留源实例。
6. 生产运行应使用配置了审批规则的 `resize-prod` GitHub Environment，审批通过后方可继续。
7. 基于快照的替换要求目标规格磁盘不小于源磁盘。更小的目标磁盘会在创建快照前的预检阶段被拒绝；这类场景需改用应用级备份与恢复迁移。

工作流使用 Vault OIDC 凭据。它不接受云厂商 token 作为工作流输入，也不将凭据放入 Terraform 状态变量中。
