---
title: GitOps Serverless 路由后端
description: serverless orchestrator 使用 ai-workspace-infra/gitops 作为环境运行时拓扑值的唯一事实源。
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - gitops
  - networking
---

# GitOps Serverless 路由后端

serverless orchestrator 使用 `ai-workspace-infra/gitops` 作为环境运行时拓扑值的唯一事实源。对于 UAT，serverless 模式文件为：

```text
topology/uat/serverless/runtime-topology.yaml
```

selfhost 与 hybrid 预配置并列存放于 `selfhost/` 与 `hybrid/` 路径下。这些模式目录有意放在云厂商目录之外：它们描述的是完整的运行时模式（DNS、VPS、Cloud Run、Supabase 与 Cloudflare 边界），而非仅限 Cloudflare 的资源。每个 Cloudflare 矩阵任务都会检出 `main`，校验与其流水线模式相匹配的声明，并将该文件的绝对路径传递给 portal 或 edge-gateway 仓库。应用源码与镜像版本由 orchestrator 的单个 `tag_ref` 输入选定；GitOps 路由保持在 `main` 上，因为它是环境配置源而非应用产物。仓库本地配置文件仅作为独立本地构建的兼容回退保留；orchestrator 不会使用这些回退。

该 YAML 声明掌管域名、Worker 名称、Pages 项目、路由边界以及 VPS/Cloud Run 源站策略。Billing 的公网主机由核心 Edge Gateway Worker 负责，并反向代理至所声明的 Cloud Run Billing 上游。已退役的 `billing_origin_host` 字段仅在迁移期间被接受，其旧 DNS 别名已被移除；无需 Cloudflare Origin Ruleset。工作流会将拓扑渲染为临时 JSON 文档供现有消费者使用；该生成文件绝不会被提交。密钥仍通过 GitHub OIDC 从 Vault 加载，绝不会提交到 GitOps。
