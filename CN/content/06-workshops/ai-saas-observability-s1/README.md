---
title: "独立开发观察者计划：AI-SaaS 可观测（首季）工作坊系列导读"
description: "基于真实 2C4G 生产节点、多云边缘代理与多仓 AI-SaaS 演进沉淀的 13 篇实战工作坊（12 篇专题实录 + 1 篇收官验收总览），覆盖免费专区 GitOps 接入、Grafana 平迁、MCP vs Agent Teams 对照、K3s 隐形 OOM 自愈、双模 SDK 火焰图、Owl/ACP SRE 闭环、Hyperdrive 压降、多云 FinOps、GFeature 跨端灰度、Token ROI 与 Chaos Mesh 混沌演练。"
date: 2026-12-31
author: 潘海涛
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-index.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
categories:
  - 工作坊
tags:
  - workshop
  - ai-saas-observability
  - observability
---

## 系列定位与阅读路径

本系列收录《独立开发观察者计划：AI-SaaS 可观测（首季）》全部 13 篇微信长文实战记录（12 篇生产实战专题 + 1 篇季度收官验收总结），以中英双语发布于 XWorkTech 工作坊栏目。

全系列围绕两条克制的工程准绳展开：**压缩真实故障的定位与恢复耗时（MTTR）**，并**守住 5 分钟内通过 GitOps 无损退回自建底座的可逆性底线**。

## 全季 13 篇实战目录

| 期次 | 主题与核心工程成果 | 中文版 |
| :--- | :--- | :--- |
| **01** | 多云免费专区边界与 AI + IaC + GitOps 声明式接入 | [01 · 多云免费可观测接入实践](/blogs/06-workshops/ai-saas-observability-s1/01-ai-gitops-multicloud-free-monitoring/) |
| **02** | AI 辅助 Grafana 大盘平迁观测云、4 大代码陷阱与 k6 2,000 VUs 验收 | [02 · Grafana 大盘迁移与可逆回退](/blogs/06-workshops/ai-saas-observability-s1/02-ai-grafana-to-guance-migration/) |
| **03** | 自建 MCP vs 观测云 Agent Teams 统一四题巡检考卷与初测（13/20） | [03 · MCP 与 Agent Teams 巡检对照](/blogs/06-workshops/ai-saas-observability-s1/03-mcp-vs-agent-teams-ops-benchmark/) |
| **04** | 2C4G K3s 生产节点隐形 OOM 排查、RSS 955→601 MiB 与 13s 零中断自愈 | [04 · 2C4G K3s 隐形 OOM 与自愈](/blogs/06-workshops/ai-saas-observability-s1/04-2c4g-k3s-oom-resource-self-healing/) |
| **05** | 边缘节点计量归零（0 B）假健康与观测 Agent + Antigravity 双 Agent 自愈 | [05 · 边缘计量断流与双 Agent 自愈](/blogs/06-workshops/ai-saas-observability-s1/05-edge-proxy-zero-traffic-dual-agent-healing/) |
| **06** | Self-Host 轻量 OTel/DDTrace 双模 SDK（34M→12M）与 41.78s 503 火焰图 | [06 · 双模 SDK 与 41.78s 503 火焰图](/blogs/06-workshops/ai-saas-observability-s1/06-selfhost-otel-ddtrace-503-flamegraph/) |
| **07** | DeepSeek Harness + Owl（83 只读工具）+ ACP 4-Bot SRE 闭环与 `accounts#359` | [07 · DeepSeek Harness + Owl SRE 闭环](/blogs/06-workshops/ai-saas-observability-s1/07-agent-teams-owl-dsh-sre-loop/) |
| **08** | 多 AI Bot 协同压降 Cloudflare Hyperdrive 80% SQL 与 Obsy AI 一键建盘 | [08 · Hyperdrive 压降 80% 与监控闭环](/blogs/06-workshops/ai-saas-observability-s1/08-multi-bot-hyperdrive-sql-reduction/) |
| **09** | Beakro × OpenCost（Home-Lab + MCP）× XWorkmate 多云 FinOps 4 案例 | [09 · 多云 FinOps 三层协同实践](/blogs/06-workshops/ai-saas-observability-s1/09-multicloud-finops-beakro-opencost-xworkmate/) |
| **10** | 基于 OpenFeature/OFREP 与观测云 GFeature 重构 Web 与 Flutter 五端灰度 | [10 · GFeature 跨端灰度开关体系](/blogs/06-workshops/ai-saas-observability-s1/10-gfeature-cross-platform-feature-flags/) |
| **11** | 5.7M Token 复盘：云端 Agent 监测 + 本地 Workbench Analytics 双轨 ROI | [11 · AI 运维真实 Token ROI 核算](/blogs/06-workshops/ai-saas-observability-s1/11-sre-agent-token-roi-analytics/) |
| **12** | macOS OrbStack + Chaos Mesh 2.8.10 + GitOps 演练与手机端人工审批刹车 | [12 · macOS Chaos Mesh 与手机端审批](/blogs/06-workshops/ai-saas-observability-s1/12-macos-chaos-mesh-gitops-self-healing/) |
| **13** | 15 项观测云特性验收矩阵、8 场战役 MTTR 复盘与四位一体终局架构 | [13 · 收官验收清单与终局架构](/blogs/06-workshops/ai-saas-observability-s1/13-season-1-observability-acceptance-and-architecture/) |
