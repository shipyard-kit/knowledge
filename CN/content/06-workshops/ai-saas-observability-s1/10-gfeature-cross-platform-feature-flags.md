---
title: "AI-SaaS 可观测首季 10：基于观测云 GFeature 重构 Web 与 Flutter 五端跨端灰度开关体系"
description: "基于 CNCF OpenFeature 与 OFREP 标准引入观测云 GFeature，重构 Web 与 Flutter 五端（iOS/Android/macOS/Windows/Linux）灰度开关；完成服务端 R6 实测验收（P95 214.03 ms、0% 错误率），复盘 scope_name 与 DataKit customer_tags_all 两个零入侵 Collector 排障细节。"
date: 2026-12-28
author: 潘海涛
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-10-gfeature-feature-flags.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
categories:
  - 工作坊
tags:
  - Workshop
  - AI-SaaS 可观测首季
  - Feature Flags
  - OpenFeature
  - GFeature
  - 灰度发布
---

## 一、背景与痛点

早期 `xworkmate` 与跨端客户端依赖 Flutter 静态 `config/feature_flags.yaml`，Web 依赖 `portal` 局部开关，服务端仅靠简单内测分组灰度。扩展到 Web 与 Flutter 五端（iOS / Android / macOS / Windows / Linux）后，改开关必须重发版本、规则难以统一，灰度与监控完全割裂。

## 二、观测云 GFeature：核心特性与应用场景

对比自建方案后，我们引入**观测云（Guance）GFeature** 作为统一灰度平台，核心看中四项能力：

![创建 Feature Flag 并绑定同工作空间 RUM 应用](/content/06-workshops/ai-saas-observability-s1/assets/w10-01-create-bind-rum.jpg)

1. **开放标准，零厂商锁定**：`@cloudcare/gfeature-web` 原生兼容 CNCF OpenFeature，经标准 OFREP 协议读取已发布策略；业务代码只依赖抽象接口，避免绑定私有 SDK。
2. **精细化定向规则与 A/B 流量权重**：在同一 Flag 详情页即可按角色或版本编排规则——如 `admin`/`operator` 白名单 100% 返回 `True`，外部用户按 `False 90% / True 10%` 分流，默认分支兜底 `False`，无需重建镜像即可平滑放量与秒级回滚。

![GFeature 定向规则与 A/B 流量权重配置](/content/06-workshops/ai-saas-observability-s1/assets/w10-03-targeting-rules-90-10.jpg)

3. **与 RUM、变更观测原生合一**：创建 Flag 直接绑定同工作空间 RUM 应用，每次求值自动上报 `gfeature_flag_evaluation` 至 RUM Action 查看器（含 `gfeature_flag_key`、`gfeature_outcome`、`gfeature_variant` 与版本信息）；配 `exposureFlags` 可记录去重后的 `gfeature_flag_exposure`。开关切换自动打为曲线变更标记，并在「指标与影响」中直接按变体对照**错误率**与**响应时间**。

![Feature Flag 详情面板与已发布指标影响视图](/content/06-workshops/ai-saas-observability-s1/assets/w10-04-published-metrics-impact.jpg)

4. **生命周期治理与边界**：支持临时/永久标签、团队关联、版本历史与多环境隔离。边界同样清晰：RUM 与 GFeature 须同工作空间且 `applicationId` 一致；前端直连求值需将 SDK 可用范围设为“客户端与服务端”，并配套隐私遮罩与断网回退。

## 三、AI 驱动接入与实测验收

改造坚持中立开放、旁路解耦、零硬编码：业务应用只对接标准 OpenTelemetry/OTLP 与 OpenFeature/OFREP（Web 端在 `portal` 的 `guanceBypass.ts` 默认关闭、环境变量注入并动态加载，异常 fail-open；Flutter 五端将原 `config/feature_flags.yaml` 保留为离线 `defaultValue` 种子），厂商字段映射与鉴权全部收敛在独立 Collector 出口分支中。

### 服务端实测验收（Flag：`panel-ai-workspace-cloud-web` · 环境：`xworkmate_web_canary_cohort` · 规则：`R6`）

- **规则与链路**：线上保持 `admin`/`operator` 返回 `True`、外部用户按 `False 80% / True 20%` 分流、默认兜底 `False`（`SDK 可用范围 = 仅服务端`）。
- **「指标与影响」原生三图全线出数**：
  - **求值（最近 1 小时）**：服务端求值合计 **`6 次`**（`False`：`6 次 / 100.0%`，`True`：`0 次 / 0.0%`）；
  - **错误（最近 24 小时）**：`False` 请求错误率 **`0%`**（`0 / 4 个请求样本`），`True` 暂为 `无有效样本`（`0 / 0`）；
  - **延迟（最近 1 小时）**：`False` 响应时间 **P95 `214.03 ms`**（`4 个有效耗时样本`，支持「查看慢样本」），`True` 暂为 `无有效样本`。

![GFeature 求值、错误率与 P95 延迟三图实测](/content/06-workshops/ai-saas-observability-s1/assets/w10-06-metrics-grid.png)

![R6 版本详情与求值计数核验](/content/06-workshops/ai-saas-observability-s1/assets/w10-07-detail-r6-eval-7.jpg)

### 两个零入侵业务代码的排障收获

1. **求值图口径**：CN6 原生求值图按当前发布版本与 GFeature SDK `scope_name` 白名单筛选；在专用指标 Collector 出口增加一次 `scope_name` 兼容映射（保留原始 `R6` 与 Delta 口径）即恢复出数（`gitops#1378`）。
2. **错误率与 P95 口径**：两张图均按 Trace 顶层标签 `gfeature_flag_version="R6"` 筛选并关联业务入口 Span；将专用 Trace 出口切至集群内 DataKit `2.16.1` OTLP/HTTP（默认开启 `customer_tags_all=true` 提升顶层字段并保留父子关系）后即恢复出数（`gitops#1379`）。

> 说明：上述 4 个匿名验证请求按 80/20 权重均命中 `control`（`False`），因此 `True` 变体暂显示 `无有效样本`；后续结合 `admin`/`operator` 流量或更长采样窗口可补齐双变体对比与 Flutter 五端实测。

## 四、对后续迭代的四点工程建议

1. **补齐自动化与 GitOps 能力**：提供 CLI、OpenAPI 或 Terraform/YAML 声明式管理，便于规则评审与多环境同步接入 CI/CD；
2. **增加图表自检与一键诊断**：无数据时支持查看实际 DQL 或提示版本/字段/时间窗不匹配原因；
3. **放开标准 OTel / OFREP 开箱兼容**：公网 Headless OTLP 入口直接解析 `gfeature_flag_version` 等属性，兼容更多标准 OFREP 网关 `scope_name`；
4. **支持历史版本对比与更细空状态提示**：支持同屏对比 `R5` 与 `R6`，并区分「灰度权重暂未命中」与「暂无上报」。
