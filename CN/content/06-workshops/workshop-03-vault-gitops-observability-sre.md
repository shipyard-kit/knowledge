---
title: 工作坊 03：Vault + GitOps + 可观测闭环 SRE 实战
description: 将安全凭据、声明式持续交付与全链路可观测串成一条完整生产线：通过实战演练 Vault 动态注入、GitOps 受控发布、Vector + VictoriaMetrics 观测大盘以及异常 5 分钟自动回滚。
date: 2026-12-24
author: 潘海涛
cover: /content/06-workshops/assets/cover-workshop-03-vault-gitops-sre.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
tags:
  - workshop
  - vault
  - gitops
  - observability
  - sre
legacy_suffix: zh
---
## 实验目标：打通“安全发版 → 实时观测 → 快速回滚”闭环

单点工具都会装，但真正决定线上稳定性的，是**工具之间能否形成闭环**。本工作坊在前两课的基础上，把 HashiCorp Vault、Argo CD/GitOps 与 VictoriaMetrics/VictoriaLogs 串联起来，演练一次从配置变更到故障注入、指标告警再到一键回滚的完整 SRE 闭环。

## SRE 端到端实战闭环

```mermaid
sequenceDiagram
  participant Dev as 工程师（Git PR）
  participant Vault as Vault KV v2 + ESO
  participant GitOps as Argo CD / GitOps 控制器
  participant App as K3s 业务服务
  participant Obs as Vector + VictoriaMetrics / Logs

  Dev->>Vault: 更新受控环境密文新版本
  Dev->>GitOps: 合并配置/镜像版本变更 PR
  GitOps->>App: 触发滚动更新并挂载最新 Secret
  App->>Obs: 上报发布前后指标、错误日志与 Trace
  Obs-->>Dev: 注入故障验证告警触发与根因定位
  Dev->>GitOps: 执行 git revert 验证分钟级无损回滚
```

## 四项实战演练验收项

| 演练环节 | 操作内容 | 通过标准 |
| --- | --- | --- |
| **1. 无明文配置注入** | 在 Git 仓库中零明文密钥，通过 ESO 从 Vault KV 同步 Secret | Pod 成功启动读取配置，Git 历史无任何敏感凭据 |
| **2. GitOps 漂移自愈** | 手工修改集群内一个非关键副本数，观察控制器行为 | GitOps 自动探测漂移并在 3 分钟内还原为 Git 声明态 |
| **3. 观测与脱敏验证** | 向测试接口发送携带模拟 Token 的请求 | VictoriaLogs 中可按 `trace_id` 检索到日志，且敏感 Token 已被管道自动脱敏 |
| **4. 故障回滚演练** | 发布一个故意触发 500 错误的镜像版本并执行回滚 | 告警按预期触发，回滚后错误率在 2 分钟内归零 |

## 延伸阅读（架构文档与系列专栏）

- [通用 Vault 工作负载身份契约](/docs/open-platform/platform-delivery/vault-workload-identity-contract/)
- [OpenTelemetry + Vector 可观测数据管道白皮书](/docs/whitepapers/observability-data-ingestion-archiving-whitepaper/)
- [XConnect + Vault 迁移、部署、扩缩容与回滚运行手册](/docs/xconnect/vault-migration-runbook/)
- [自建高性价比可观测平台：VictoriaMetrics + VictoriaLogs 实战](/blogs/03-observability/observability-server-core/)
