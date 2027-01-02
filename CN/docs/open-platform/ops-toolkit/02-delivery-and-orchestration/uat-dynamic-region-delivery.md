---
title: UAT 动态区域入口交付
description: 公网服务契约声明于 config/iac_environment_defaults.json。机器源站来自所选环境的 GitOps 拓扑。
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - gitops
---

# UAT 动态区域入口交付

## 环境契约

| 环境 | 公网 Accounts | 公网 Billing |
| --- | --- | --- |
| UAT | `https://accounts-uat.onwalk.net` | `https://billing-uat.onwalk.net` |
| PROD | `https://accounts.svc.plus` | `https://billing.svc.plus` |

公网服务契约声明于 `config/iac_environment_defaults.json`。机器源站来自所选环境的 GitOps 拓扑，并带有显式环境校验。Agent 机器请求使用 `/api/agent-server/v1/users`；`/nodes` 需要用户会话，不能作为 bearer-token 部署预检入口。生产发布 ref 与 Vault OIDC 角色保持与 UAT 隔离。

## 交付与验收

1. PR → main → 不可变快照 → UAT Serverless 部署。使用 `dns_mode=uat-records` 对齐规范的 UAT Accounts 自定义域名。Billing 使用其规范主机绑定至核心网关；绝不要将其指向 frontend router，也不要根据 Accounts 主机前缀推断其源站。
2. GitOps 主机变量声明 `xconnect_region`、`xconnect_pool`、`xconnect_fqdn` 与 `xconnect_open_to_users`。Terraform 运行时事实与这些变量必须同时保留到 CMDB/inventory 生成阶段。Ansible 会在 `/etc/agent/account-agent.yaml` 中将相同值渲染为 `region`、`pool`、`entryPoint` 与 `openToUsers`；凭据保留在 Vault 中。
3. 新增或未经验证的入口显式保持关闭状态。针对 agent 上报的入口运行 **UAT Regional Entry Acceptance**。它会从 GitHub runner 检查 TCP 443 与 1443 上受信任的公网 TLS，并记录报告。监听器就绪并不能证明已完成经认证的 VLESS 会话。
4. 监听器门禁通过后，通过 PR 开放声明的节点并部署配置。要求看到新鲜的真实 agent 心跳、匹配的已开放 regional-pools 行，以及 `/panel` 中相同的区域及其订阅二维码。在宣称端到端验收通过前，请验证真实的客户端连接。
5. 不要仅仅为了更新 SG 元数据就创建替换用的 JP/US 实例或牵动现有生产 TW 代理流量。本流程不意味着任何生产切换。

处于关闭状态的区域有意不提供用户订阅 URI 或二维码。面板必须说明该可用性状态，而不是留下无解释的短横线。
