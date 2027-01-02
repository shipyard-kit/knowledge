---
title: UAT Akamai Cloud Selfhost Profile
description: UAT Akamai 资源通过六个独立的 Terraform 命名空间进行管理。请勿调度聚合的 all、selfhost 或通用 agent-proxy 操作。
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - gitops
---

# UAT Akamai Cloud Selfhost Profile

UAT Akamai 资源通过六个独立的 Terraform 命名空间进行管理。请勿调度聚合的 `all`、`selfhost` 或通用 `agent-proxy` 操作。工作流默认值为 `web-saas`；每次运行请精确选择一个命名空间。

| 命名空间 | 工作负载 | GitOps 声明 | State 后缀 |
| --- | --- | --- | --- |
| `web-saas` | `console-selfhost-uat.onwalk.net` 全栈 | `resources/svc.plus/uat/akamai/web-saas.yaml` | `web-saas` |
| `open-platform` | `observability.svc.plus` 与 `vault.svc.plus` 的新永久主机 | `resources/svc.plus/uat/akamai/open-platform.yaml` | `open-platform` |
| `ai-workspace` | `xworkmate-bridge` 与 AI Workspace 套件；`sg-sin-2`、`g8-dedicated-8-4`（4C8G） | `resources/svc.plus/uat/akamai/ai-workspace.yaml` | `ai-workspace` |
| `agent-proxy-jp` | JP Agent Proxy | `resources/svc.plus/uat/akamai/agent-proxy-jp.yaml` | `agent-proxy-jp` |
| `agent-proxy-us` | US Agent Proxy | `resources/svc.plus/uat/akamai/agent-proxy-us.yaml` | `agent-proxy-us` |
| `agent-proxy-sg` | SG Agent Proxy | `resources/svc.plus/uat/akamai/agent-proxy-sg.yaml` | `agent-proxy-sg` |

每一行对应的规范 state key 为：

```text
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/<namespace>/terraform.tfstate
```

JP/US/SG Akamai Agent Proxy 资源各自拥有一份单主机清单与状态。TW/PH 仍作为 Ulighthost `existing` inventory 节点；它们绝不会通过 Terraform 创建或销毁。

## 调度

执行 plan 时，选择上述六个命名空间之一作为 `target_domains`，并设置 `vault_env_path=uat`、`cloud_provider=akamai-cloud` 与 `cloud_account=manbuzhe2026`。路由会拒绝聚合选择。`open-platform` 命名空间为永久命名空间，常规销毁会被拒绝。在 [拆分迁移运行手册](uat-split-selfhost-migration.md) 所述的迁移验收门禁与状态范围检查通过之前，销毁任何其他命名空间均采用 fail-closed 策略。绝不要将 `selfhost` 用作共享状态。

## 迁移源站边界

现有的 `ssh ubuntu@observability.svc.plus` 一体化主机属于外部迁移源站与回滚点。它不是 Akamai 资源：请勿将其导入、加入 Terraform 状态、修改它或将其纳入任何销毁范围。在新 Open Platform 服务通过已记录的健康门禁且受控切换被验收前，请保持该主机不变。切换后它也不会被自动销毁。

## 凭据

Akamai Cloud 使用 `linode/linode` provider。`LINODE_TOKEN` 在运行时通过 Vault/OIDC 注入。GitOps 声明仅包含非敏感资源设置与 SSH 公钥；绝不要提交 API token、密码或私钥。
