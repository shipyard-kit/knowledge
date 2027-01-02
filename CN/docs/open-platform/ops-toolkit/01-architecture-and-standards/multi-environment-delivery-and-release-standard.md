---
title: 多云多环境交付与发布规范
description: 多环境交付与发布规范（Multi-Environment Delivery and Release Standard）
entity: open-platform
doc_type: architecture
lang: zh
status: published
tags:
  - open-platform
  - multi-cloud
  - architecture
---

# 多云多环境交付与发布规范
(Multi-Environment Delivery and Release Standard)

本页定义 `platform-ops-toolkit` 内面向整个基础设施的多环境交付、分支使用、发布标签和密钥治理工作规范。

## 1. 环境 Profile 发布与路由规则

触发后，`selfhost-orchestrator.yml` 会根据当前 Git 分支或标签自动将 selfhost 基础设施路由到对应的交付环境。Terraform 会先创建或更新主机，然后生成 CMDB；随后，Ansible 将严格使用本次运行所生成的 CMDB inventory。

| 触发事件 / 来源 | 目标环境 | 资源声明 | State Key / Workspace |
|---|---|---|---|
| `pull_request` | `sit` | `sit/all-in-one.yaml` | `sit/vultr-vps/platform-ops-toolkit/all-in-one.tfstate` |
| `refs/heads/main` 或除 `refs/heads/release/v*` 外的 `refs/heads/release/*` | `uat` | `uat/web-saas-uat.yaml` | `uat/vultr-vps/platform-ops-toolkit/web-saas.tfstate` |
| `refs/heads/release/v*` push | `prod` | `prod/web-saas-prod.yaml` | `prod/vultr-vps/platform-ops-toolkit/web-saas.tfstate` |
| `refs/tags/v*` push | `prod` | `prod/web-saas-prod.yaml` | `prod/vultr-vps/platform-ops-toolkit/web-saas.tfstate` |
| `workflow_dispatch` | 用户自选；PROD 仍要求受保护的 `v*` / `release/v*` 来源 ref | `[env]/web-saas-[env].yaml` | 按环境隔离 |

State key 必须遵循 `<env>/<cloud>/<project>/<resource-set>.tfstate`。
Terraform workspace 使用相同维度：`<env>-<cloud>-<project>-<resource-set>`。
apply 与 destroy 必须通过同一路由脚本解析这两个值。

### 1.1 Ref 与环境组合

跨仓库打标操作使用同一套打标脚本处理稳定发布标签与每日构建标签。标签前缀是唯一的发布类别选择器；既有标签绝不会被移动或覆盖。

| 组合 | 含义 | 策略 |
|---|---|---|
| `main + uat` | 常规持续交付 | 默认分支交付路径；日常变更的安全默认值 |
| `release/v* + prod` | 受控生产操作 | 唯一的生产分支路由；必须显式审批并受保护 |
| `main + sit` | 低频验证 | 仅限手动验证；不是定时交付路径 |
| `v*` 标签 | 受控稳定生产发布 | 仅限手动选择的发布标签；不可变，绝不移动/覆盖/删除，且绝不用作自动构建标签 |
| `daily-build-*` 标签 | 每日自动构建快照 | 面向 UAT/构建验证的定时每日构建产物路径 |
| `uat-daily-build-*` 标签 | 允许的 UAT 构建/重试快照 | 显式允许的 UAT 变体，用于重试、验证与环境交接 |
| `sit-*` 标签 | SIT 快照 | 低频测试快照；仅在显式请求 SIT 验证时使用 |

共享打标脚本必须显式接收目标标签。稳定发布与每日快照发布是两条独立路由：Daily 为 SIT/UAT 创建 `daily-build-*` / `uat-daily-build-*` 快照，而 PROD 只能从受保护的 `v*` 标签、`release/v*` 分支进入，或在 UAT 运行验收通过后通过专用的 Daily Main Snapshot 发布创建路由进入。该路由仅在生产 Environment 审批通过后创建新的不可变 `v*` 标签，并从该标签触发 PROD。

生产部署采用 fail-closed 策略，仅允许两个产物 ref：
`refs/tags/v*` 和 `refs/heads/release/v*`。`main`、其他 `release/*` 分支以及所有每日快照标签均不得作为生产来源。所选的已验证来源标签必须记录在部署证据中。

### 1.2 PROD 公网 DNS 切换边界

生产部署与面向客户的 DNS 切换属于相互独立的审批事项。部署流水线可以发布并验证带模式限定的 Cloudflare/Web SaaS 服务，但不得自动切换以下规范别名。仅在就绪度与安全检查通过后，才由操作员执行此 CNAME 变更。serverless 目标名称使用规范的 `*-serverless-prod.*` 名称；不得使用已退役的 `*-cloudflare-prod.*` 变体：

| 公网入口 | CNAME 目标 |
|---|---|
| `www.svc.plus` | `console-serverless-prod.svc.plus` |
| `console.svc.plus` | `console-serverless-prod.svc.plus` |
| `accounts.svc.plus` | `accounts-serverless-prod.svc.plus` |
| `billing.svc.plus` | `billing-serverless-prod.svc.plus` |

`assets.svc.plus` 与 `install.svc.plus` 不属于本次切换范围。
任何使用 `*-cloudflare-prod.*` 名称的工作流输入或脚本均为无效配置；请改用声明的 `*-serverless-prod.*` 或 `*-selfhost-prod.*` 端点。

生产平台入口使用 `svc.plus` 域名族。
`frontend_router.website` 将 `xworktech.com` 与 `www.xworktech.com` 声明为 `frontend-router-prod` 上仅服务首页的自定义域名（位于 `xworktech.com` zone 下）。它们不是 `console_aliases`，也不会被添加为认证来源（authentication origins）。
路由器会就地响应 `/` 与首页静态资源；其他只读路径会保留路径和查询参数并重定向至 `https://svc.plus`。官网域名上的非只读请求会被拒绝。即使在 `dns_mode=none` 下，domains job 也会使用声明的 zone 对齐两个主机以完成 apex 绑定。

请在域名对账之前先部署支持官网策略的 frontend-router 版本。就绪度检查会验证两个首页不会发生重定向，且 `/login` 和 `/ai-workspace?entry=trial` 会跳转至 `svc.plus`。通过 `?entry=trial` 的访客试用现已退役；`/ai-workspace` 现在需要登录。从 GitOps 移除既有遗留绑定并不会删除它们；待调用方迁移完成后再单独退役。Pages 仍作为静态资源源站，`assets.svc.plus` 作为其自定义域名单独对账。

### 1.3 PROD 来源白名单（强制）

唯一允许面向 `prod` 的产物 ref 为：

- `refs/tags/v*`
- `refs/heads/release/v*`

以下来源被明确禁止作为 PROD 来源，即使工作流输入或标签前缀看似请求了 `prod`：

- `refs/heads/main`、feature/bugfix/hotfix 分支以及任何其他分支；
- 除 `refs/heads/release/v*` 以外的 `refs/heads/release/*`；
- `refs/tags/daily-build-*`、`refs/tags/uat-daily-build-*`、`refs/tags/sit-*`、`refs/tags/snapshot-*` 与 `refs/tags/prod-*`；
- pull-request ref，以及从任何非白名单 ref 触发的 `workflow_dispatch` 运行（受保护 `main` 上的专用 Daily Main Snapshot 发布创建工作流除外）。

受保护 `main` 上的专用 Daily Main Snapshot 发布创建工作流是已验证 `daily-build-*` 与 `uat-daily-build-*` 来源标签的唯一例外；它会将任一来源晋级为一个新的不可变 `v*` 发布标签，而不会直接部署每日标签。它必须接收一个已完成的 Daily 运行，且该运行的 UAT Hybrid 产物清单已经过验证；任意标签或来源 ref 均不满足要求。

任何环境输入、部署标签、Vault role 名称或辅助脚本推断均不得扩大此白名单。非白名单 ref 必须在接触生产凭据或执行生产部署步骤之前 fail closed。

### State 演进与迁移治理

状态 key 是资源生命周期的唯一索引，不得在普通 deploy 中自动尝试旧 key。平台切换层级、项目名、云厂商或资源集合时，必须走一次显式迁移：

1. 冻结旧 key 的 apply/destroy，并记录旧 key、旧 workspace、资源清单和云厂商实例 ID。
2. 备份并校验旧 state，确认所有实例均属于目标环境和资源集合。
3. 在受控迁移任务中复制 state 到新 key，或使用 Terraform state migration/adopt 流程更新资源地址。
4. 使用新 key/workspace 执行 `terraform plan`，必须是预期的 `0 to add`、`0 to destroy`。
5. 完成一次 apply、destroy 演练和 CMDB 对账后，才允许恢复常规部署。
6. 旧 key 保留审计记录，但常规流水线不得回退读取。

这样可以支持后续从单项目、单云扩展到多项目、多云，而不把旧 state 漂移隐藏在“自动兼容”逻辑中。

> [!IMPORTANT]
> 在首次执行 UAT / Prod 发布之前，必须先为目标环境配置 DNS（例如 `console.uat.svc.plus` 或生产域名），并将对应的 `kv/data/[env]/web-saas` 凭据注入 Vault。若缺少这些凭据，工作流将直接失败。各环境严格隔离，流水线绝不会跨环境读取密钥。

## 2. Vault 认证配置（OIDC → Vault JWT）

流水线**不会**在 GitHub Actions Secrets 中存储敏感值。所有凭据均在通过 GitHub OIDC → Vault JWT 完成认证后，于运行时从 Vault KV 路径（`sit`、`uat`、`prod`）动态下发。

### 初始化隔离的 Role 与 Policy（一次性配置）

我们已废弃全局单体 Vault Policy，改为按环境独立授权。只需使用 Vault 管理员 Token 执行内置初始化脚本即可：

```bash
export VAULT_ADDR=https://vault.svc.plus
export VAULT_TOKEN="hvs.xxxxxxxxx"   # Admin Token

# Grant execution permissions and run
chmod +x docs/tasks/vault_auth_split.sh
./docs/tasks/vault_auth_split.sh
```

该脚本会自动创建：
- 三个环境级策略：`github-actions-platform-ops-toolkit-sit`、`-uat`、`-prod`
- 三个 OIDC JWT 认证角色：`github-actions-platform-ops-toolkit-sit`、`-uat`、`-prod`
- **安全约束**：通用 `prod` 角色严格绑定为仅接受 `refs/tags/v*` 或 `refs/heads/release/v*`。另一个独立角色仅允许受保护 `main` 上的 Daily Main Snapshot 从已验证的不可变来源创建发布标签。

## 3. 分支角色与交付生命周期

我们严格遵循以下继承自应用级开发规范的分支角色：

| Ref | 角色 | 典型生命周期 | 合并目标 |
|---|---|---|---|
| `main` | 主时间线 / 主干（触发 `uat` 环境） | 长期存在 | 接收 `feature/*`、`bugfix/*`、`cherry-pick/*` |
| `release/*` | LTS 维护线（触发 `uat`，`release/v*` 除外） | 长期存在，按版本划分 | 接收 `hotfix/*` 与有意进行的 `backport/*` |
| `feature/*` | 新特性开发（通过 PR 触发 `sit`） | 短期存在 | `main` |
| `bugfix/*` | 面向主干的常规缺陷修复 | 短期存在 | `main` |
| `hotfix/*` | 面向已发布版本的紧急修复 | 短期存在 | `release/*` |
| `tag` (`v*`) | 已发布版本快照（触发 `prod` 环境） | 不可变 | 标记发布点 |

### 允许的路径与 Pull Request
- 所有变更必须通过 Pull Request 完成。分支保护规则禁止直接向 `main` 与 `release/*` 推送；`release/v*` 还需要走生产发布审批路径。
- `feature/*`、`bugfix/*` 的 PR 必须指向 `main` 并采用 squash-merge。
- `hotfix/*` 的 PR 必须指向 `release/*`。

### 版本切分与发布
1. 从稳定的 `main` commit 切出 `release/vMAJOR.MINOR` 分支。
2. 生产环境**仅**从已审批的 `refs/heads/release/v*` 分支推送或不可变的 `refs/tags/v*` 标签部署。Daily Main Snapshot 通过对已验证的不可变来源重新打标，在受保护 `main` 上创建该标签；它绝不会将 `main` commit 作为生产环境部署。
3. 每个生产产物与基础设施状态都必须可追溯到部署证据中记录的确切来源 ref 与不可变产物摘要（digest）。

## 4. 紧急密钥泄露处置流程

如果基础设施密钥、令牌或私钥被意外提交：
1. 立即在 Vault 或云厂商侧**吊销（Revoke）**泄露的凭据。
2. **生成**或轮换替换凭据。
3. 审查访问日志与审计轨迹，排查可疑使用记录。
4. 仅在凭据已失效后，再重写 Git 历史。
5. 强制推送（force-push）重写后的分支与标签。
6. 通知协作者执行 `git fetch --all` 并按需重新对齐本地分支。

> [!CAUTION]
> 密钥扫描门禁可防止新的泄露，但不能替代本应急流程。绝不要企图只在新 commit 中“删除文件”来掩盖泄露；必须彻底清除 Git 历史。
