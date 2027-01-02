---
title: 工作坊 01：AWS × GitHub OIDC 一次性免密钥 Bootstrap 实战
description: 手把手完成多云零信任第一步：在 30 分钟内初始化 AWS Terraform S3 Remote State Backend、配置 GitHub Actions OIDC 联邦身份认证、验证免密钥 Plan/Apply 闭环并彻底撤销临时静态密钥。
date: 2026-12-26
author: 潘海涛
cover: /content/06-workshops/assets/cover-workshop-01-aws-github-oidc.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
tags:
  - workshop
  - multi-cloud
  - identity
  - terraform
  - zero-trust
---

## 实验目标与交付成果

本工作坊是 Open Platform 多云零信任落地的第一课。完成后，你将获得一套**完全不依赖长期 AccessKey/SecretKey** 的 AWS 基础设施自动化起点：
- 一个开启版本控制、加密与锁保护的 Terraform S3 Remote State 存储桶；
- 一个精确绑定到你指定 GitHub 仓库与分支的 AWS IAM OIDC Role；
- 一条通过 GitHub Actions 免密钥完成 `terraform plan` 验证的 CI 流水线。

## 实验步骤全览

```mermaid
flowchart LR
  S1["Step 1：前置准备<br/>确认 AWS CLI 临时会话与目标 GitHub 仓库"] --> S2["Step 2：初始化 State Backend<br/>创建加密 S3 Bucket 与防误删策略"]
  S2 --> S3["Step 3：注册 GitHub OIDC Provider<br/>配置精确 repo + branch Trust Policy"]
  S3 --> S4["Step 4：GitHub Actions 实测<br/>配置 id-token: write 验证免密钥 AssumeRole"]
  S4 --> S5["Step 5：收敛清理<br/>撤销一次性 Bootstrap 临时密钥并验证审计日志"]
```

## 核心验收检查清单

| 步骤 | 关键验证动作 | 预期通过标准 |
| --- | --- | --- |
| **1. State 后端** | 检查 S3 存储桶开启 `SSE-S3/KMS` 加密与 `Versioning`，禁止 Public Access | 远程状态文件可写入且支持历史版本回滚 |
| **2. 信任策略收敛** | 核验 IAM Role Trust Policy 的 `sub` 条件是否精确限定到目标仓库与受保护分支 | 非授权分支或外部 Fork 无法换取任何 AWS 临时凭据 |
| **3. 流水线免密钥运行** | 在 GitHub Actions 中移除所有 `AWS_ACCESS_KEY_ID` 静态 Secret，仅保留 Role ARN | Workflow 成功通过 STS 换取短期凭据并输出 `aws sts get-caller-identity` |
| **4. 静态密钥清零** | 在 IAM 控制台确认临时初始化密钥已停用并删除 | 账号下零活跃长期 CI AccessKey |

## 延伸阅读（配套原理与多云扩展）

- [GitHub Actions OIDC 免密钥访问 AWS 与 GCP 原理详解](/blogs/01-id-security/github-actions-oidc-aws-gcp-keyless/)
- [GCP Cloud IaC 方案：Bootstrap OIDC 与多云 Landing Zone 接入](/docs/open-platform/solutions/gcp-oidc-bootstrap-solution/)
- [六云统一 IaC Pipeline：Bootstrap、账号、资源与销毁设计](/docs/open-platform/multi-cloud-iac-unified-pipeline-design/)
