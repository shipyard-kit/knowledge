---
title: 工作坊 02：从零在 2C4G 云主机搭建 Open Platform 自主部署底座
description: 面向独立开发者与小团队的实战工作坊：一步步在单台 2C4G Linux 主机上完成安全基线加固、轻量 K3s 安装、自动 TLS 入口配置、PostgreSQL 持久化与基础可观测接入，跑通可随时迁移的云中立底座。
date: 2026-12-25
author: 潘海涛
cover: /content/06-workshops/assets/cover-workshop-02-open-platform-selfhost.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
tags:
  - workshop
  - k3s
  - open-platform
  - self-host
legacy_suffix: zh
---
## 实验目标与资源预算

很多开发者误以为运行 Kubernetes 与完整平台工程体系需要动辄 16G 内存起步的多节点集群。本工作坊演示如何在**一台普通 2C4G 云主机**上，通过克制的组件裁剪与声明式编排，搭建出稳定、省内存且具备生产迁移能力的 Open Platform 最小可用底座。

## 2C4G 单机 K3s 底座部署路线

```mermaid
flowchart TB
  H1["1. 主机基线加固<br/>SSH 密钥登录 / UFW 最小端口 / Swap 与内核参数"] --> H2["2. 安装轻量 K3s<br/>禁用冗余内置插件，保留核心调度与 Ingress"]
  H2 --> H3["3. 证书与域名接入<br/>Cloudflare DNS + cert-manager 自动签发 TLS"]
  H3 --> H4["4. 数据与密钥就绪<br/>挂载持久化卷 + 部署 PostgreSQL 与定时 S3 备份"]
  H4 --> H5["5. 应用冒烟与资源审计<br/>核查内存水位 < 65% 与重启自愈能力"]
```

## 关键资源预算与验收基线

| 组件层 | 推荐内存预留 | 核心验收指标 |
| --- | --- | --- |
| **OS + K3s 控制面** | ~700 MB | `kubectl get nodes` 状态 `Ready`，系统重启后核心 Pod 自动恢复 |
| **入口网关与 TLS** | ~150 MB | HTTPS 证书自动签发成功，HTTP 自动 301 跳转 HTTPS |
| **PostgreSQL 数据层** | ~512 MB | 开启连接数上限保护，逻辑备份脚本可成功归档至对象存储并试恢复 |
| **业务服务 + 轻量采集** | ~1.2 GB | 留足至少 30% 突发内存余量，杜绝 OOM Kill 连锁雪崩 |

## 延伸阅读（架构文档与下一课）

- [Open Platform 部署与运行手册指南](/docs/open-platform/ops-toolkit/02-delivery-and-orchestration/prod-selfhost-mainline-status/)
- [Open Platform 开源解决方案合集 v1.1](/docs/open-platform/solutions/solutions-collection-v1-1/)
- [工作坊 03：Vault + GitOps + 可观测闭环 SRE 实战](/blogs/06-workshops/workshop-03-vault-gitops-observability-sre/)
