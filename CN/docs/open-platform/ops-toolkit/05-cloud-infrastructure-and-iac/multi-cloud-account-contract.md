---
title: 多云账号契约
description: 本契约将云账号确立为一等部署边界。同一环境中同一云厂商可能拥有多个账号；每行资源选择一个具体账号，且所选身份必须匹配云厂商认证结果。
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - multi-cloud
  - gitops
---

# 多云账号契约

本契约将云账号确立为一等部署边界。同一环境中同一云厂商可能拥有多个账号；每行资源选择一个具体账号，且所选身份必须在 Terraform 运行前与云厂商的认证结果一致。

## 身份与 state key

规范的 Terraform 状态层级保持如下：

```text
terraform/<env>/<project>/<provider>/<concrete-account>/<workspace>/terraform.tfstate
```

`<concrete-account>` 应使用云厂商真实且稳定的标识符：AWS 12 位账号 ID、GCP 账号/项目标识、Akamai Cloud 账号名，或云厂商具体的组织/项目 ID。不要使用 `primary`、`default` 或 `main` 这类值。state key 绝不会从密钥中挑选，也不会在 Terraform 初始化之后从云厂商响应中推导。

GitOps 资源行掌管云厂商与账号选择。未来资源无需修改适配器即可使用同一云厂商下的其他账号；它会获得自己的账号声明、凭据绑定、state key 与最小权限策略前缀。

## 凭据边界

| 云厂商 | 需校验的账号身份 | 凭据模式 | 当前多账号就绪度 |
| --- | --- | --- | --- |
| AWS | `account_id`（12 位数字） | GitHub OIDC 换取该账号下的 IAM 角色；引导凭据仅为临时凭据 | 运行时现已在 `cloud_account` 不等于 GitOps OIDC 账号时 fail closed。当前每个环境支持一个 AWS 账号；在添加第二个前，引导密钥与声明选择必须改为按账号限定作用域。 |
| GCP | 稳定的 `gcp_account_id` 加 `project_id` | GitHub OIDC → Vault JWT → Google WIF | 已存在按账号区分的引导/运行时 Vault 路径与角色；在任何写入前校验项目与已认证身份。 |
| Azure | `tenant_id`、`subscription_id` 与 client/application ID | GitHub OIDC 联邦身份；无 client secret | 未就绪：Selfhost 当前包含占位符 ID。请替换为按账号选择的 GitOps 身份记录，并在 Terraform 前断言活动 tenant/subscription。 |
| Vultr VPS | 具体的 Vultr 账号标识符 | Vault 保存的 `VULTR_API_KEY` | 不支持多账号：Selfhost 读取单个环境级 token，且没有已认证账号校验。请将密钥/角色移至环境/账号作用域并校验账号身份。 |
| Akamai Cloud | 具体的 Akamai 账号名/ID | Vault 保存的 `LINODE_TOKEN` | 已存在按账号区分的 KV 与 JWT 角色；每个 token 有意覆盖整个账号，因此请为每个角色绑定一个具体账号并拒绝别名。 |
| UCloud | 具体的项目/账号 ID | Vault 保存的 UCloud API 凭据 | 不支持多账号：Selfhost 读取环境级基础路径。请将凭据/项目身份移至环境/账号作用域并校验返回的项目。 |
| ULightHost existing | 具体的 inventory 属主/账号 | Vault 保存的主机连接事实 | 仅限 inventory；按记录标识属主且绝不调用 Terraform。 |

云厂商凭据绝不用作 Terraform 后端凭据。所有云厂商均读取对应环境的 `kv/CICD/<env>/iac_state` 契约以连接 S3 兼容后端。AWS state 角色必须被限制在所请求的环境/项目/云厂商/账号/workspace 前缀（包括其 `.tflock` 对象）。

## Fail-closed 检查

在 `plan` 或 `apply` 之前，适配器必须：

1. 从 GitOps 行解析账号，并拒绝缺失值或别名。
2. 仅加载该账号的 GitOps 身份声明与 Vault 凭据路径/角色。
3. 将云厂商已认证身份与所选账号进行比对。
4. 使用同一账号值推导 state key 并校验锁文件作用域。
5. 若任一云厂商、账号、环境、项目或 state-key 值不一致，在运行 Terraform 之前停止。

不要为多个账号共用同一个环境级云厂商 token。多账号工作流 dispatch 可以为不同云厂商选择账号，但每一行仍独立绑定至其自身的具体账号与最小权限凭据。

## 当前 UAT AWS 修正

当前 UAT AWS 凭据解析至账号 `081434641398`。因此 UAT GitOps OIDC 声明必须使用：

```text
account_id: 081434641398
role_arn: arn:aws:iam::081434641398:role/GithubAction_IAC_Deploy_Role
```

生产环境保持在其独立声明的账号上。修改 UAT 账号声明不会影响生产环境，也不会迁移任何 Terraform 状态。

## 完整按账号引导仍需完成的迁移工作

当前 AWS 恢复工作流与 Vault 策略每个环境使用一条引导 KV 记录（`CICD/<env>/aws-bootstrap`）。在同一环境中添加第二个 AWS 账号前，需迁移至 `CICD/<env>/aws-bootstrap/<account_id>`、按账号配置 JWT 角色/策略，并选用类似 `resources/svc.plus/<env>/aws/accounts/<account_id>/github-actions-oidc.json` 的 GitOps 声明。既有环境级声明仅针对当前单账号 profile 保留。Vultr 的通用部署路径读取环境级 `VULTR_API_KEY`；UCloud 从同一环境基础路径读取凭据。在允许选择第二个账号前，二者都必须迁移至按账号路径与身份校验。Azure 当前的占位符 ID 必须在启用其适配器前替换为按账号的非敏感 GitOps 身份记录。

不要仅因为某云厂商的 Terraform 目录存在就声称其已支持多账号。只有当账号选择、按账号凭据或联邦、已认证身份校验、独立 state 前缀、最小权限策略以及不匹配回归测试全部就绪时，才算已启用。

以上均为显式前置条件；云厂商注册表列出某个厂商本身并不能证明其运行时适配器对多账号安全。
