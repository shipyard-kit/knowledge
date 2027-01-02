---
title: "AI-SaaS 可观测首季 08：多 AI Bot 协同压降 Hyperdrive 80% SQL 消耗与可观测闭环实践"
description: "针对 Cloudflare Hyperdrive 连续 8 天触顶 100k SQL/Day 限流问题，拆解 4 层放大根因，通过 3 路并发 Subagent 完成 CTE 合并、L0 LRU 缓存、Hyperdrive 缓存与边缘轮询治理，将消耗从 ~5,580 SQL/h 压降 ~80%，并以零额外 Pod 接入观测云与 Obsy AI 一键建盘告警。"
date: 2026-12-18
author: 潘海涛
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-08-hyperdrive-sql-reduction.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
categories:
  - 工作坊
tags:
  - workshop
  - ai-saas-observability
  - cloudflare
  - ai-agents
  - observability
  - guance
---

## 一、故障背景：4 层叠加放大导致连续 8 天触顶

11 月 28 日至 12 月 5 日，生产环境 `xconnect-controller-pg` 连续 8 天触及 Cloudflare Hyperdrive 免费版 `100k SQL/Day` 上限（峰值 `121.1k/天`），12 月 6 日半天速率仍高达 **`~5,580 SQL/h`**。

通过只读溯源，定位到 4 层叠加放大根因：

1. **缓存未开启**：`caching.disabled = true`，**99.96%** 请求直接穿透数据库；
2. **单次请求反复查库**：`/users` 并发 7 条查询、`/signed-config` 串行 4 条查询；且 `*.workers.dev` 上 `caches.default` 失效、未绑定 KV；
3. **边缘硬编码轮询**：`xconnect-edge-agent` 强制 `30s` 上限，截断了配置的 `5m` 轮询周期；
4. **预算阈值过宽**：Fluxgate `daily_budget 85000` 过高，写请求误走 `hybrid_proxy` 返回 `503`。

## 二、3 路并发治理与零额外 Pod 监控接入

我们在 `/tmp/` 隔离工作树拉起 **3 路并发 Subagent**（`P0 -> P1 -> P2`）同步落地治理与监控：

![多 Bot SRE 闭环架构](/content/06-workshops/ai-saas-observability-s1/assets/w08-01-multi-bot-sre-loop.jpg)

- **Worker 侧（`xconnect-controller#18`）**：将多条查询合并为 **1 条 CTE 查询**，手写 256 项 L0 Isolate LRU 缓存兜底 `*.workers.dev`，`17/17` 单测通过；
- **Hyperdrive 与网关（`gitops#1101`）**：开启缓存（`max_age=30, swr=60`），将 `daily_budget` 下调至 `25000`，写请求直连 Go 源站；
- **边缘去硬编码（`xconnect-edge-agent#173`）**：移除 `30s` 封顶限制，节点错配项安全挂起不盲改。

监控采用零额外 Pod 的 **方案 A**：`fluxgate#18` 每 5 分钟拉取 GraphQL 指标并在 `:9102/metrics` 暴露 `cloudflare_hyperdrive_*`，DataKit `[[inputs.prom]]` 每 60 秒上报至观测云（`gitops#1103`）。

## 三、独立 SRE 验收与人工审批门禁

通过 **DSH APP `/agent-teams`** 启动 `sre-observability-closed-loop`（`t1–t5`）执行独立交叉验收：

![XWorkmate Agent Teams 5/5 闭环验收](/content/06-workshops/ai-saas-observability-s1/assets/w08-02-xworkmate-agent-teams-5of5.jpg)

在**人工放行门禁**环节，核对线上 ConfigMap 已生效为 `25000`，当场**拦截并回滚**了基于旧基线把 `daily_budget` 改回 `70000` 的回退补丁，仅放行日志改进 PR `accounts#365`。

## 四、端到端实测数据

治理后 Hyperdrive SQL 消耗速率从 `~5,580 SQL/h` 压降至 `~1,050 SQL/h`（**降幅 ~80%**），全程零业务中断：

![Hyperdrive 优化前后实测对比表](/content/06-workshops/ai-saas-observability-s1/assets/w08-05-hyperdrive-metrics-table.jpg)

![观测云 12 小时 Hyperdrive 实测曲线](/content/06-workshops/ai-saas-observability-s1/assets/w08-04-guance-hyperdrive-metrics-12h.jpg)

借助 AI Copilot 或 CLI，开发者无需手写复杂 DQL，用自然语言描述统计口径即可生成等效查询（以下 3 条作为对照）：

![Hyperdrive DQL 查询表达式对照](/content/06-workshops/ai-saas-observability-s1/assets/w08-06-guance-dql-queries.jpg)

## 五、用 Obsy AI 一键生成面板与告警

在观测云控制台打开右侧 **Obsy AI（Obsy Agent Teams）** Copilot 面板，直接用自然语言描述需求（例如：“基于 `cloudflare_hyperdrive_*` 生成 3 张趋势图，并在日用量达 80% 预警、100% 严重时告警”）：

![Obsy AI Copilot 入口](/content/06-workshops/ai-saas-observability-s1/assets/w08-07-guance-obsy-ai-copilot-entry.jpg)

Obsy AI 自动检索指标定义、生成 DQL 并创建 **3 图仪表板**与 **4 条告警规则**：

![Obsy AI 自动生成的仪表板与告警规则](/content/06-workshops/ai-saas-observability-s1/assets/w08-03-guance-obsy-ai-dashboard-monitors.jpg)

此外，新插件 **`dsh-aistudio-cloud-provider`** 支持 **XWorkmate** 便捷接入 **Google AI Studio**，将每月 **$10** 额度即可用于跑完 **3–5 个**完整 SRE/研发闭环任务。
