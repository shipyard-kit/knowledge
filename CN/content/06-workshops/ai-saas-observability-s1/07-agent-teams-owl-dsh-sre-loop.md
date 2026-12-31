---
title: "AI-SaaS 可观测首季 07：基于 DeepSeek Harness、Owl 与 ACP 构建生产 SRE 闭环"
description: "在 XWorkmate（DeepSeek Harness）中通过可插拔只读连接器接入观测云 Owl（83 个 owl_* 工具）与开源可观测后端，使用 4-Bot DAG 编排与标准 ACP JSON-RPC 2.0 协议打通告警归并、只读 RCA、隔离 worktree 修复 PR（accounts#359）与 Flagger 渐进发布验证。"
date: 2026-12-12
author: 潘海涛
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-07-owl-acp-sre-loop.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
categories:
  - 工作坊
tags:
  - Workshop
  - AI-SaaS 可观测首季
  - DeepSeek Harness
  - Agent Teams
  - ACP
  - SRE
---

## 一、从 15 分钟假象到 7 小时真相：接入观测云 Owl 与多数据源

接入 OpenTelemetry 与 DDTrace 双模链路后，数据采集已经跑通，但值班开发者仍需手动切换时间窗、关联 TraceId 与报错上下文再粘贴给模型——这种“人肉搬运上下文”在面对长尾慢查询和静默报错时效率很低。

我们在 XWorkmate（基于 DeepSeek Harness `dsh`）中，将采集侧抽象为两个通过 Cordis 动态发现的只读连接器，避免业务壳层与单一监控厂商紧耦合：

- **观测云 Owl 连接器（`dsh-connector-owl`）**：凭据托管于 Vault KV v2（`kv/observability/datakit/hk-commercial`），运行时严禁明文落盘 Token，启动后向 `cn6-owl-api.guance.one` 同步并缓存 **83 个 `owl_*` 只读诊断工具**；凭据异常时断路器直接熔断并输出明确阻塞信号。
- **开源可观测连接器（`dsh-connector-otel-prom`）**：挂载 `obs_promql_query`、`obs_logql_query`、`obs_trace_query` 与 `obs_alertmanager_alerts`，支持按通道降级，避免单数据源缺失阻断排障流。

![观测云 APM 7 小时总览](/content/06-workshops/ai-saas-observability-s1/assets/w07-02-guance-apm-7h-overview.jpg)

将观测云 APM 窗口从看似平稳的 15 分钟拉长至 **7 小时连续运行窗（2026/12/03 00:45–08:15 UTC+08:00）**，立即捕获两类隐蔽的生产稳定性问题：

1. **高错误率与日志盲区**：`GET /api/referrals/campaign` 累计 **258 次请求 100% 返回 503**，全链路出现 **11,452 个错误 Span** 与 **2,048 次错误请求**，但平台错误日志数却显示为 **0**。
2. **长尾聚合慢查询**：`GET /api/account/usage/summary` 760 次调用 P99 高达 **30.75 s**，其后几乎 1:1 伴随两条聚合慢 SQL（P99 分别达 **17.99 s** 与 **13.21 s**）。

## 二、组建 AI Bot 团队：AgentTeams 编排与标准外部 ACP 插件

针对上述问题，团队没有采用单一巨型 Prompt，而是通过 `dsh-sre-agent-loop` 与 `dsh-subagent-acp` 构建职责隔离的 4-Bot 协作拓扑：

![Bot 团队插件状态卡片](/content/06-workshops/ai-saas-observability-s1/assets/w07-05-xworkmate-plugins-cards.jpg)

- **声明式 DAG 闭环（`dsh-sre-agent-loop`）**：通过 `--profile sre-closed-loop` 定义 `t1-triage`（告警归并）→ `t2-rca`（只读归因与 Markdown 报告）→ `t3-repair`（隔离 worktree 修复）→ `t4-review`（人工审批闸门），前端面板每 5 秒静默轮询活跃 Incident 队列。
- **零 API Key 调度外部 ACP（`dsh-subagent-acp`）**：统一采用标准 ACP JSON-RPC 2.0 协议（`initialize` → 非 API Key `authenticate` → `session/new` → `session/set_mode`），直接复用本机登录态调度 `antigravity-acp`（`agy 1.5.22`）、`codex-acp`、`grok-build-acp` 与 `gemini-acp`：只读阶段强制沙箱 `plan` 模式，进入修复阶段切换为 `accept-edits`。

![4-Bot 编排闭环 DAG 与 Incident 队列](/content/06-workshops/ai-saas-observability-s1/assets/w07-06-xworkmate-sre-dag-and-incidents.jpg)

真实故障压测还反向推动修复了 4 项 Harness 底座缺陷：清理 `toolPolicies` 中未注册的虚构工具名以消除 `tools.restrict()` 0ms 死锁；修复 `codex-acp` 路径误路由与 stdio 鉴权阻塞；增加单引擎熔断隔离；新增 `dsh-compaction-resilient` 解决切换小窗口模型时触发 `MODEL_SWITCH_COMPACTION_FAILED` 的会话死锁。

## 三、从只读定位、修复 PR 到生产渐进验证的完整闭环

以 `GET /api/referrals/campaign` 为例，全流程严格遵守“不新增业务特性、不把 5xx 吞成 200、不直推主干”的工程红线：

![Antigravity ACP 隔离修复工作流](/content/06-workshops/ai-saas-observability-s1/assets/w07-08-agent-teams-task-tree-agy.jpg)

1. **只读定位与证据交叉核验**：`t1` 归并事件后，`t2` 将服务端 Go 代码与只读 `curl` 结果交叉比对，确认线上持续返回 `HTTP 503 campaign_unavailable`；调度 `antigravity-acp` 在隔离 `git worktree` 中定位根因：`api/referral_campaign.go` 把配置行缺失与真实 DB 异常全部吞为同一通用 503，未写入结构化日志，且 `GetReferralCampaign` 缺少查询超时上限。
2. **最小稳定性修复与门禁提交**：拆出 `classifyReferralCampaignError` 区分 5 类异常（`config_missing`、`db_timeout`、`context_canceled`、`store_unavailable`、`db_error`），通过单条 `slog.ErrorContext` 挂载 `trace_id`/`span_id` 消除日志盲区，并为读路径增加 3 秒 `context.WithTimeout` 兜底与回归单测。经 `go build`、`go test` 与 GitHub 9 项 CI 全绿后合入 `accounts#359`。
3. **GitOps 渐进发布与 DBA 接力收口**：通过 `gitops#1079` 升级镜像摘要，经 FluxCD 与 Flagger 金丝雀放量至 `prod-k3s-v6`。实测 `/api/ping` 100% 切换至 `sha-1914ccdf`，`/api/referrals/campaign` 保留真实 503 语义并输出可追踪结构化日志，同时 RCA 将生产库 `public.referral_campaign_revisions` 种子行与 `SELECT` 权限核查移交 DBA 人工确认。

![PR #359 复核与验证闭环](/content/06-workshops/ai-saas-observability-s1/assets/w07-10-xworkmate-rca-and-pr359-check.jpg)

## 小结

可观测平台解决的是“看得见”，而基于标准插件协议、隔离 worktree 与人工审批闸门的 AgentTeams，才真正把诊断能力转化为可审计、可回滚的生产交付力。
