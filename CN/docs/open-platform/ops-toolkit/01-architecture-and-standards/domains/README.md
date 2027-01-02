---
title: 领域交付模型
description: 'platform-ops-toolkit 负责环境生命周期：Terraform 资源编排、CMDB/inventory 生成、节点引导、迁移与 DNS 切换。它不构建应用镜像或二进制文件。'
entity: open-platform
doc_type: architecture
lang: zh
status: published
tags:
  - open-platform
  - architecture
---

# 领域交付模型

`platform-ops-toolkit` 负责环境生命周期：Terraform 资源编排、CMDB/inventory 生成、节点引导、迁移与 DNS 切换。它不构建应用镜像或二进制文件。

| 领域 | 运行时交付边界 | 引导 / 交付入口 |
| --- | --- | --- |
| `web-saas` | Caddy、Web Console、Accounts、Billing、postgresql；由 Doco-CD 管理仓库定义的应用部署。 | `setup-Doco-CD.yaml` |
| `ai-workspace` | OpenClaw 使用 rootless NPM 安装；Hermes 使用 rootless Python 环境。 | `setup-ai-workspace-rootless.yml` |
| `agent-proxy` | Caddy、Xray、exporter、Vector 与 agent-svc-plus 通过 Playbook role 安装。 | `deploy_agent_proxy` workflow job |
| `open-platform` | Caddy、Gitea、Vault、Zitadel、Grafana、VictoriaMetrics 及相关基础设施通过 Playbook role 安装。 | `deploy_infra_platform` workflow job |

`infra-platform` 与 `infra_platform` 仍作为现有 Terraform 资源与 CMDB 分组的内部兼容名称保留。`open-platform` 是面向用户的规范领域名称。
