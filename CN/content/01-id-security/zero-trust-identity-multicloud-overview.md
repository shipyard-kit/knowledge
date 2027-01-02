---
title: 多云零信任身份总览：人、服务与工作负载的统一身份边界
description: 在跨多云与混合部署架构中，网络边界已不再可靠。本文系统梳理人类用户、CI/CD 流水线与云原生工作负载的三类身份模型，以及基于三档权限与 Shared CMDB 的零信任安全治理框架。
date: 2026-12-26
author: 潘海涛
cover: /content/01-id-security/assets/cover-zero-trust-identity-overview.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
tags:
  - zero-trust
  - identity
  - security
legacy_suffix: zh
---
## 为什么多云架构必须以“身份”而非“内网 IP”作为边界？

当业务同时跨越 AWS、GCP、Cloudflare 边缘节点、自建 K3s 集群与开发者本地桌面时，传统“内网即信任”的防火墙模型已经失效。一台被攻陷的构建机或一张泄露的静态 AccessKey，就足以打穿跨云资源。

在 XWorkTech 的多云安全体系中，我们以**统一身份（Identity）**取代静态网络位置作为第一道防线，把所有访问主体收敛为三类：人类操作者、自动化流水线、运行时工作负载。

## 三类身份与三档权限治理模型

```mermaid
flowchart TB
  subgraph Principals["三类访问主体"]
    H["人类用户 / 运维<br/>Accounts SSO + MFA"]
    CI["CI/CD 流水线<br/>GitHub Actions OIDC"]
    WL["运行时工作负载<br/>K3s ServiceAccount / 节点身份"]
  end

  subgraph Broker["零信任凭据签发与审计中枢"]
    IAM["多云 IAM 角色映射"]
    Vault["HashiCorp Vault<br/>动态凭据 / KV v2"]
    CMDB["Shared CMDB<br/>资产与权限归属真相层"]
  end

  subgraph Tiers["三档权限分级"]
    T1["Tier 1：只读观测与审计<br/>（默认开放给排查与 AI 巡检）"]
    T2["Tier 2：受控业务变更<br/>（限定环境与命名空间）"]
    T3["Tier 3：高危基础设施与根凭据<br/>（显式审批 + 短期提权）"]
  end

  H --> IAM
  CI --> IAM
  WL --> Vault
  IAM --> Vault
  Vault --> CMDB
  IAM --> T1
  IAM --> T2
  IAM --> T3
```

| 权限档位 | 适用主体 | 典型操作 | 安全约束 |
| --- | --- | --- | --- |
| **只读档（Read-Only）** | 开发者、只读观测 Agent、监控采集 | 查询日志、指标、CMDB 资产、只读数据库视图 | 默认最小权限，严禁写入与导出敏感密文 |
| **受控变更档（Scoped Write）** | GitOps 流水线、应用发布服务 | 更新指定环境部署、轮换应用配置、推送制品 | 绑定分支保护、OIDC Subject 精确匹配 |
| **高危治理档（Break-Glass）** | 平台管理员（显式审批） | IAM 角色变更、Vault 根策略、生产库 DDL / 灾难恢复 | 必须短期令牌、强制审计日志与事后复盘 |

## 跨云资产与权限的闭环联动

身份治理若脱离资产台账，极易演变成“僵尸角色堆积”。通过将 IAM 角色、Vault 路径与 Shared CMDB 资产记录关联，每新增一个集群或微服务，其所需的身份契约、只读边界与回收生命周期都能被自动化校验。

## 延伸阅读（白皮书与安全规范）

- [多云资源三档权限、IAM 与 Vault 安全集成及 Shared CMDB 白皮书](/docs/whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper/)
- [通用 Vault 工作负载身份契约](/docs/open-platform/platform-delivery/vault-workload-identity-contract/)
- [Open Platform 解决方案合集 v1.1](/docs/open-platform/solutions/solutions-collection-v1-1/)
