---
title: GitHub Actions OIDC 免密钥访问 AWS 与 GCP：消除长期 AK/SK
description: 长期静态云账号密钥是 CI/CD 供应链中最常见的安全隐患。本文详解如何通过 GitHub Actions OIDC 联邦身份认证对接 AWS IAM Role 与 GCP Workload Identity Federation，实现全链路免密钥部署。
date: 2026-12-24
author: 潘海涛
cover: /content/01-id-security/assets/cover-github-oidc-aws-gcp.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
tags:
  - security
  - gitops
  - multi-cloud
  - zero-trust
legacy_suffix: zh
---
## 为什么必须淘汰 CI/CD 中的长期 AK/SK？

在传统 CI/CD 配置中，团队习惯在 GitHub Secrets 里保存一张拥有广泛权限的 AWS AccessKey 或 GCP Service Account JSON 文件。这种做法存在三个根本缺陷：
1. **永不过期**：只要没有手动轮换，密钥一旦外泄便长期有效。
2. **权限过宽**：多个仓库和分支往往共享同一张密钥，无法区分 PR 预览与生产发布。
3. **审计模糊**：云端审计日志只看到同一个静态账号，难以追溯具体是哪一次 Workflow Run 触发的变更。

通过 **OIDC（OpenID Connect）联邦身份认证**，GitHub Actions 在每次运行任务时动态签发一枚带有仓库名、分支、环境与提交哈希的短期 JWT，云厂商验证签名后直接换发仅持续数十分钟的临时凭据，彻底告别静态密钥。

## OIDC 免密钥认证交互流程

```mermaid
sequenceDiagram
  participant GHA as GitHub Actions Workflow
  participant OIDC as GitHub OIDC Provider
  participant Cloud as AWS STS / GCP STS
  participant Target as S3 State / Cloud Run / IAM

  GHA->>OIDC: 请求本次 Job 专属 OIDC JWT（含 repo / ref / env）
  OIDC-->>GHA: 返回短期签名 JWT
  GHA->>Cloud: AssumeRoleWithWebIdentity / ExchangeToken
  Cloud->>Cloud: 校验 Trust Policy（精确匹配 org/repo 与分支）
  Cloud-->>GHA: 签发短期临时凭据（15–60 分钟自动失效）
  GHA->>Target: 执行 Terraform / 镜像推送 / 服务发布
```

## AWS 与 GCP 落地关键配置对比

| 维度 | AWS IAM OIDC | GCP Workload Identity Federation |
| --- | --- | --- |
| 信任实体 | IAM OIDC Identity Provider (`token.actions.githubusercontent.com`) | Workload Identity Pool + OIDC Provider |
| 最小权限约束 | Trust Policy 中限制 `sub: repo:<org>/<repo>:ref:refs/heads/main` | Attribute Condition 限制 `assertion.repository_owner` 与 `assertion.ref` |
| 临时凭据换取 | `aws-actions/configure-aws-credentials` 调用 STS | `google-github-actions/auth` 换取短期 Access Token |
| 一次性 Bootstrap | 首次初始化 S3 Backend 与 Role 后立即删除 Root AK/SK | 初始化 WIF Pool 与 Service Account 后撤销静态 JSON 密钥 |

## 工程实践中的避坑清单

- **永远不要用通配符 `repo:org/*` 授予生产写权限**：只读 Plan 角色与生产 Apply 角色必须拆分，Apply 角色强制绑定 `environment: production` 或受保护主分支。
- **把 Bootstrap 写成可审计的幂等代码**：初始化完成后立即验证旧静态密钥已吊销，并确保后续所有多云流水线只依赖 OIDC。

## 延伸阅读（解决方案与工作坊）

- [GCP Cloud IaC 方案：Bootstrap OIDC 与多云 Landing Zone 接入](/docs/open-platform/solutions/gcp-oidc-bootstrap-solution/)
- [六云统一 IaC Pipeline：Bootstrap、账号、资源与销毁设计](/docs/open-platform/multi-cloud-iac-unified-pipeline-design/)
- [工作坊 01：AWS × GitHub OIDC 一次性免密钥 Bootstrap 实战](/blogs/06-workshops/id-security-workshop-01-AWS-Global-Bootstrap-Terraform-Backend-GitHub-OIDC/)
