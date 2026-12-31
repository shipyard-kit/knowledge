---
title: "2026 年度 GitHub Issues 全量汇总与归档报告（三组织）"
description: "覆盖 shipyard-kit、shipyard-platform、shipyard-products 三个组织及全部 112 个子仓库的 2026 年 Issues 统计（已完成、历史关闭、年度统一归档关闭、周期性巡检保持开启与已归档仓库只读保留）及完整索引。"
doc_type: internal
lang: zh
status: archived
updated: 2026-12-31
author: 潘海涛
tags:
  - github
  - issues
  - archive
  - 2026
  - shipyard
---

# 2026 年度 GitHub Issues 全量汇总与归档报告（三组织）

## 一、执行摘要与统计口径

- **统计范围**：`shipyard-kit`、`shipyard-platform`、`shipyard-products` 三个 GitHub 组织及其全部 **112** 个子仓库（其中活跃仓库 **108** 个，已归档只读仓库 **4** 个）。
- **时间范围**：`2026-01-01` 至 `2026-12-31`（UTC）。仅统计 **Issue**，不包含 Pull Request。
- **2026 年度相关 Issue 总数**：**459** 条（其中 2026 年创建 **457** 条，跨年于 2026 年关闭 **2** 条）。
  - 已完成（`completed`）：**100** 条
  - 历史已关闭（`not_planned`，批量归档前已关闭）：**19** 条
  - 年度统一归档关闭（本次 `not_planned` + 评论「2026 年度统一归档关闭」）：**261** 条
  - 周期性巡检保持开启（`周度静态分析与技术债巡检` / `tech-debt-audit`，已恢复开启）：**64** 条
  - 已归档仓库只读保留（仓库已归档，Issue 维持 Open 只读状态）：**15** 条
- **不在 2026 年度关闭范围内的遗留 Issue**：**1** 条
  - [`shipyard-products/isobuilder#1`](https://github.com/shipyard-products/isobuilder/issues/1)：please create deepin 23 iso builder（创建于 `2023-09-21`，维持原状）
- **跨年于 2026 年关闭的 Issue 对账**：
  - [`shipyard-platform/artifacts#80`](https://github.com/shipyard-platform/artifacts/issues/80)：Sync-images（创建于 `2024-11-28`，关闭于 `2026-07-22`，分类：已完成）
  - [`shipyard-products/xconnect-app#31`](https://github.com/shipyard-products/xconnect-app/issues/31)：macOS Compatibility Issue（创建于 `2025-06-02`，关闭于 `2026-12-22`，分类：已完成）

## 二、全局与分组织汇总

| 组织 | 仓库总数 | 活跃仓库 | 已归档仓库 | 2026 Issue 总数 | 已完成 (`completed`) | 历史已关闭 (`not_planned`) | 年度归档关闭 | 周期性巡检(保持开启) | 已归档仓库只读 | 活跃仓库剩余 Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `shipyard-kit` | 16 | 16 | 0 | 57 | 22 | 0 | 29 | 6 | 0 | 6 |
| `shipyard-platform` | 20 | 18 | 2 | 218 | 51 | 1 | 142 | 23 | 1 | 23 |
| `shipyard-products` | 76 | 74 | 2 | 184 | 27 | 18 | 90 | 35 | 14 | 35 |
| **合计** | **112** | **108** | **4** | **459** | **100** | **19** | **261** | **64** | **15** | **64** |

### 已归档仓库清单（保持只读，不临时解档）

| 仓库 | 2026 Open（只读保留） | 2026 Closed |
| --- | ---: | ---: |
| `shipyard-platform/docs` | 1 | 0 |
| `shipyard-platform/postgresql.svc.plus` | 0 | 0 |
| `shipyard-products/ds-harness-remote` | 0 | 0 |
| `shipyard-products/xconnect-docs` | 14 | 0 |

## 三、2026 年月度分布统计

> 注：「常规关闭」仅统计本次 2026-12-31 批量归档前已关闭的 Issue。

| 月份 | 新建总数 | 已完成 | 历史已关闭 | 年度归档关闭 | 周期性巡检(保持开启) | 已归档只读 | 当月常规关闭（含跨年） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2026-01` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2026-02` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2026-03` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2026-04` | 9 | 5 | 2 | 2 | 0 | 0 | 2 |
| `2026-05` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2026-06` | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| `2026-07` | 5 | 0 | 0 | 5 | 0 | 0 | 3 |
| `2026-08` | 1 | 0 | 0 | 1 | 0 | 0 | 1 |
| `2026-09` | 156 | 37 | 0 | 119 | 0 | 0 | 37 |
| `2026-10` | 175 | 34 | 17 | 114 | 0 | 10 | 35 |
| `2026-11` | 41 | 19 | 0 | 18 | 0 | 4 | 18 |
| `2026-12` | 70 | 3 | 0 | 2 | 64 | 1 | 21 |
| **合计** | **457** | **98** | **19** | **261** | **64** | **15** | **119** |

## 四、各子仓库汇总统计

### `shipyard-kit`（有 2026 Issue 仓库：8 个；0 Issue 仓库：8 个）

| 仓库 | 仓库状态 | 总数 | 已完成 | 历史已关闭 | 年度归档关闭 | 周期性巡检(保持开启) | 已归档只读 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `shipyard-kit/portal` | 活跃 | 20 | 7 | 0 | 12 | 1 | 0 |
| `shipyard-kit/.github` | 活跃 | 19 | 5 | 0 | 14 | 0 | 0 |
| `shipyard-kit/knowledge` | 活跃 | 11 | 9 | 0 | 2 | 0 | 0 |
| `shipyard-kit/billing-service` | 活跃 | 3 | 1 | 0 | 1 | 1 | 0 |
| `shipyard-kit/accounts` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-kit/content-service` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-kit/dsh-workspace-templates` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-kit/frontend-router` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |

### `shipyard-platform`（有 2026 Issue 仓库：13 个；0 Issue 仓库：7 个）

| 仓库 | 仓库状态 | 总数 | 已完成 | 历史已关闭 | 年度归档关闭 | 周期性巡检(保持开启) | 已归档只读 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `shipyard-platform/orchestrator` | 活跃 | 98 | 16 | 0 | 80 | 2 | 0 |
| `shipyard-platform/gitops` | 活跃 | 35 | 13 | 0 | 20 | 2 | 0 |
| `shipyard-platform/playbooks` | 活跃 | 34 | 16 | 1 | 15 | 2 | 0 |
| `shipyard-platform/iac_modules` | 活跃 | 25 | 4 | 0 | 19 | 2 | 0 |
| `shipyard-platform/artifacts` | 活跃 | 10 | 2 | 0 | 6 | 2 | 0 |
| `shipyard-platform/Infrastructure-MCP-Server` | 活跃 | 3 | 0 | 0 | 1 | 2 | 0 |
| `shipyard-platform/.github` | 活跃 | 2 | 0 | 0 | 1 | 1 | 0 |
| `shipyard-platform/diagram-generator` | 活跃 | 2 | 0 | 0 | 0 | 2 | 0 |
| `shipyard-platform/fluxgate` | 活跃 | 2 | 0 | 0 | 0 | 2 | 0 |
| `shipyard-platform/global-mesh` | 活跃 | 2 | 0 | 0 | 0 | 2 | 0 |
| `shipyard-platform/observability` | 活跃 | 2 | 0 | 0 | 0 | 2 | 0 |
| `shipyard-platform/observability-auth-proxy` | 活跃 | 2 | 0 | 0 | 0 | 2 | 0 |
| `shipyard-platform/docs` | 已归档 | 1 | 0 | 0 | 0 | 0 | 1 |

### `shipyard-products`（有 2026 Issue 仓库：37 个；0 Issue 仓库：39 个）

| 仓库 | 仓库状态 | 总数 | 已完成 | 历史已关闭 | 年度归档关闭 | 周期性巡检(保持开启) | 已归档只读 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `shipyard-products/xconnect-edge-agent` | 活跃 | 70 | 13 | 0 | 56 | 1 | 0 |
| `shipyard-products/xworkmate-app` | 活跃 | 31 | 3 | 18 | 9 | 1 | 0 |
| `shipyard-products/xconnect-one` | 活跃 | 19 | 4 | 0 | 14 | 1 | 0 |
| `shipyard-products/xconnect-docs` | 已归档 | 14 | 0 | 0 | 0 | 0 | 14 |
| `shipyard-products/xconnect-gateway` | 活跃 | 7 | 1 | 0 | 5 | 1 | 0 |
| `shipyard-products/xconnect-app` | 活跃 | 5 | 4 | 0 | 0 | 1 | 0 |
| `shipyard-products/xworkmate-bridge` | 活跃 | 5 | 0 | 0 | 4 | 1 | 0 |
| `shipyard-products/qmd` | 活跃 | 2 | 1 | 0 | 1 | 0 | 0 |
| `shipyard-products/xconnect-proxy` | 活跃 | 2 | 0 | 0 | 1 | 1 | 0 |
| `shipyard-products/xworkspace-core-skills` | 活跃 | 2 | 1 | 0 | 0 | 1 | 0 |
| `shipyard-products/.github` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/X-Memory-Hub` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/XDock` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/XLaunch` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/Xworkmate-mobile` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/ai-aggregator` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/ai-aggregator-gateway` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/ai-desktop` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-a2a-bridge` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-aistudio-cloud-provider` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-client-ui-task-board` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-connector-otel-prom` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-connector-owl` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-profile-backup-rollback-and-cloud-sync` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-release-agent-loop` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-release-orchestrator` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-sre-agent-loop` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-subagent-acp` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-subagent-antigravity` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/dsh-workbench-analytics` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/isobuilder` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/litellm-rs` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/task-session-orchestrator` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/xconnect-controller` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/xworkmate-profile-bridge` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/xworkmate-remote-desktop` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |
| `shipyard-products/xworkspace-console` | 活跃 | 1 | 0 | 0 | 0 | 1 | 0 |

## 五、2026 年度完整 Issue 明细清单

### shipyard-kit（57 条）

#### `shipyard-kit/.github`（19 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#7](https://github.com/shipyard-kit/.github/issues/7) | P0-1 能力清单 schema 与 v1 内容（描述现状，不接线） | 2026-09-20 | 2026-09-28 | 已完成 | - |
| [#8](https://github.com/shipyard-kit/.github/issues/8) | P5-2 ADR：模块化模型与新增模块流程 | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#9](https://github.com/shipyard-kit/.github/issues/9) | P2-L｜Supabase 迁移基线与生命周期状态模型（原 P0-1，后置） | 2026-09-23 | 2026-12-31 | 年度归档关闭 | - |
| [#10](https://github.com/shipyard-kit/.github/issues/10) | P0-0｜清除既有用户硬删除路径（首个 UAT 阻断） | 2026-09-23 | 2026-12-31 | 年度归档关闭 | - |
| [#21](https://github.com/shipyard-kit/.github/issues/21) | P0-F｜本地账单、付款与退款模型 + Stripe Sandbox 闭环 | 2026-10-18 | 2026-12-31 | 年度归档关闭 | - |
| [#22](https://github.com/shipyard-kit/.github/issues/22) | P0-F0｜核定 Sandbox 运行基线与测试隔离 | 2026-10-18 | 2026-10-21 | 已完成 | - |
| [#23](https://github.com/shipyard-kit/.github/issues/23) | P0-F1｜Webhook 持久接收、去重与失败重放 | 2026-10-18 | 2026-12-31 | 年度归档关闭 | - |
| [#24](https://github.com/shipyard-kit/.github/issues/24) | P0-F2｜Stripe 发票与付款落入本地财务事实 | 2026-10-18 | 2026-12-31 | 年度归档关闭 | - |
| [#25](https://github.com/shipyard-kit/.github/issues/25) | P0-F3｜退款持久操作、部分退款与对账恢复 | 2026-10-18 | 2026-12-31 | 年度归档关闭 | - |
| [#26](https://github.com/shipyard-kit/.github/issues/26) | P0-F4｜支付与订阅状态联动配额和 Agent 热恢复 | 2026-10-18 | 2026-12-31 | 年度归档关闭 | - |
| [#27](https://github.com/shipyard-kit/.github/issues/27) | P0-F5｜Portal 原布局订阅账单退款契约回归 | 2026-10-18 | 2026-12-31 | 年度归档关闭 | - |
| [#28](https://github.com/shipyard-kit/.github/issues/28) | P0-F6｜V3 增量迁移与升级回滚再升级演练 | 2026-10-18 | 2026-12-31 | 年度归档关闭 | - |
| [#29](https://github.com/shipyard-kit/.github/issues/29) | P0-F7｜Stripe Sandbox 闭环验收与 P0 放行证据 | 2026-10-18 | 2026-12-31 | 年度归档关闭 | - |
| [#30](https://github.com/shipyard-kit/.github/issues/30) | P1-C1｜不定期 Referral 活动规则与财务归因 | 2026-10-18 | 2026-12-31 | 年度归档关闭 | - |
| [#32](https://github.com/shipyard-kit/.github/issues/32) | P0-F8｜Stripe Sandbox/Live 模式对称校验与错误配置拒绝 | 2026-10-21 | 2026-10-21 | 已完成 | - |
| [#33](https://github.com/shipyard-kit/.github/issues/33) | P1-S1｜套餐年付转换与期末降级闭环 | 2026-10-21 | 2026-12-31 | 年度归档关闭 | - |
| [#34](https://github.com/shipyard-kit/.github/issues/34) | DONE-MCP｜Stripe MCP Sandbox 调试手册与目录索引 | 2026-10-21 | 2026-10-21 | 已完成 | - |
| [#35](https://github.com/shipyard-kit/.github/issues/35) | DONE-ACT｜Free 首次付费订阅完整额度激活实现 | 2026-10-21 | 2026-10-21 | 已完成 | - |
| [#36](https://github.com/shipyard-kit/.github/issues/36) | P0-F9｜建立隔离 Sandbox Accounts、数据库与 Agent 验收目标 | 2026-10-21 | 2026-12-31 | 年度归档关闭 | - |

#### `shipyard-kit/accounts`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#415](https://github.com/shipyard-kit/accounts/issues/415) | 周度静态分析与技术债巡检 — shipyard-kit/accounts (滚动趋势汇总 / 最新: 2026-W53) [shipyard-kit/accounts] [rolling-audit] | 2026-12-22 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-kit/billing-service`（3 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#1](https://github.com/shipyard-kit/billing-service/issues/1) | feat(rating): implement replay-safe minute traffic rating into accounts postgresql schema | 2026-04-09 | 2026-08-10 | 已完成 | - |
| [#43](https://github.com/shipyard-kit/billing-service/issues/43) | P3-4 edition → 计量档案映射（账单结果零变化） | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#74](https://github.com/shipyard-kit/billing-service/issues/74) | 周度静态分析与技术债巡检 — shipyard-kit/billing-service (滚动趋势汇总 / 最新: 2026-W53) [shipyard-kit/billing-service] [rolling-audit] | 2026-12-22 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-kit/content-service`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#64](https://github.com/shipyard-kit/content-service/issues/64) | 周度静态分析与技术债巡检 — shipyard-kit/content-service (滚动趋势汇总 / 最新: 2026-W53) [shipyard-kit/content-service] [rolling-audit] | 2026-12-22 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-kit/dsh-workspace-templates`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#3](https://github.com/shipyard-kit/dsh-workspace-templates/issues/3) | 周度静态分析与技术债巡检 — shipyard-kit/dsh-workspace-templates (滚动趋势汇总 / 最新: 2026-W53) [shipyard-kit/dsh-workspace-templates] [rolling-audit] | 2026-12-31 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-kit/frontend-router`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#6](https://github.com/shipyard-kit/frontend-router/issues/6) | 周度静态分析与技术债巡检 — shipyard-kit/frontend-router (滚动趋势汇总 / 最新: 2026-W53) [shipyard-kit/frontend-router] [rolling-audit] | 2026-12-31 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-kit/knowledge`（11 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#184](https://github.com/shipyard-kit/knowledge/issues/184) | docs(reference): add QMD + PG + Cloud Drive three-tier memory specification | 2026-10-22 | 2026-12-31 | 年度归档关闭 | - |
| [#187](https://github.com/shipyard-kit/knowledge/issues/187) | docs: 为历史会话归档补充可复用 Agent 执行提示词 | 2026-10-23 | 2026-10-23 | 已完成 | - |
| [#199](https://github.com/shipyard-kit/knowledge/issues/199) | docs and operations: record V4-to-V5 clean-room repeatability evidence | 2026-10-23 | 2026-10-23 | 已完成 | - |
| [#227](https://github.com/shipyard-kit/knowledge/issues/227) | docs: complete generation archive links and receipt coverage | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#229](https://github.com/shipyard-kit/knowledge/issues/229) | docs: 将 GitOps #428 的 Proxy Server 部署形态归档至知识库白皮书 | 2026-10-25 | 2026-10-26 | 已完成 | - |
| [#232](https://github.com/shipyard-kit/knowledge/issues/232) | docs: reconcile Observability Chart ownership and Flux recovery evidence | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#240](https://github.com/shipyard-kit/knowledge/issues/240) | 归档 XConnect 与 EasyTier、Tailscale、NetBird 技术选型分析 | 2026-10-26 | 2026-10-26 | 已完成 | - |
| [#351](https://github.com/shipyard-kit/knowledge/issues/351) | docs: 记录 Pro Custom 工作台与 Grafana 持久化、恢复及租户隔离规划 | 2026-11-03 | 2026-11-03 | 已完成 | - |
| [#353](https://github.com/shipyard-kit/knowledge/issues/353) | docs: 补充 Grafana V5/V6 迁移缺项证据并明确共用 PostgreSQL 实例 | 2026-11-03 | 2026-11-03 | 已完成 | - |
| [#355](https://github.com/shipyard-kit/knowledge/issues/355) | docs: Antigravity Dashboard 检查与 Code APP 接力归档 | 2026-11-03 | 2026-11-04 | 已完成 | - |
| [#382](https://github.com/shipyard-kit/knowledge/issues/382) | 补充 SIT-K3S-V6 换机重部署与 DNS 切换手册 | 2026-11-12 | 2026-11-12 | 已完成 | - |

#### `shipyard-kit/portal`（20 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#69](https://github.com/shipyard-kit/portal/issues/69) | feat(user-center): surface authoritative traffic usage and billing from accounts api | 2026-04-09 | 2026-07-12 | 已完成 | - |
| [#365](https://github.com/shipyard-kit/portal/issues/365) | P0-2 portal 生成 capabilities.generated.ts 并断言与现状等价 | 2026-09-20 | 2026-09-28 | 已完成 | - |
| [#366](https://github.com/shipyard-kit/portal/issues/366) | P1-1 portal 模块注册表改由能力清单驱动（快照零 diff） | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#367](https://github.com/shipyard-kit/portal/issues/367) | P1-2 appModules 降级为生成物，消除双源 | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#368](https://github.com/shipyard-kit/portal/issues/368) | P2-1 产品 → 模块绑定，company.ts 成为清单投影 | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#369](https://github.com/shipyard-kit/portal/issues/369) | P3-3 portal 消费模块权益并 fail-open 到现状 | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#389](https://github.com/shipyard-kit/portal/issues/389) | fix: avoid unbounded docs prerender in SSR content boundary | 2026-09-27 | 2026-09-27 | 已完成 | - |
| [#456](https://github.com/shipyard-kit/portal/issues/456) | fix: align download breadcrumbs with page content | 2026-10-21 | 2026-10-21 | 已完成 | - |
| [#458](https://github.com/shipyard-kit/portal/issues/458) | fix: align breadcrumbs consistently across public pages | 2026-10-21 | 2026-12-31 | 年度归档关闭 | - |
| [#460](https://github.com/shipyard-kit/portal/issues/460) | fix: refresh account data after refund settlement | 2026-10-21 | 2026-12-31 | 年度归档关闭 | - |
| [#484](https://github.com/shipyard-kit/portal/issues/484) | next-contentlayer is unmaintained and doesn't declare support for Next 16 | 2026-11-01 | 2026-12-31 | 年度归档关闭 | - |
| [#487](https://github.com/shipyard-kit/portal/issues/487) | Simplify registration and separate account access from proxy controls | 2026-11-01 | 2026-12-31 | 年度归档关闭 | - |
| [#492](https://github.com/shipyard-kit/portal/issues/492) | Add XConnect plan comparison | 2026-11-02 | 2026-12-31 | 年度归档关闭 | - |
| [#501](https://github.com/shipyard-kit/portal/issues/501) | Fix and soften the site-wide dark theme while preserving light appearance | 2026-11-04 | 2026-11-04 | 已完成 | - |
| [#512](https://github.com/shipyard-kit/portal/issues/512) | Avoid MFA provisioning before account status loads | 2026-11-07 | 2026-11-07 | 已完成 | - |
| [#525](https://github.com/shipyard-kit/portal/issues/525) | 站点级爬虫防护与可选边缘执行器 | 2026-11-13 | 2026-12-31 | 年度归档关闭 | - |
| [#534](https://github.com/shipyard-kit/portal/issues/534) | [Prototype] 将组织提交历史改编为可探索的 Web 3D 赛博武侠编年史 | 2026-11-19 | 2026-12-31 | 年度归档关闭 | - |
| [#570](https://github.com/shipyard-kit/portal/issues/570) | XConnect 独立产品站：移动端三页与产品域名模板 | 2026-12-02 | 2026-12-03 | 已完成 | - |
| [#624](https://github.com/shipyard-kit/portal/issues/624) | fix(seo): xworktech.com sitemap fetch fails in Search Console | 2026-12-16 | 2026-12-31 | 年度归档关闭 | - |
| [#664](https://github.com/shipyard-kit/portal/issues/664) | 周度静态分析与技术债巡检 — shipyard-kit/portal (滚动趋势汇总 / 最新: 2026-W53) [shipyard-kit/portal] [rolling-audit] | 2026-12-22 | - | 周期性巡检(保持开启) | tech-debt-audit |

### shipyard-platform（218 条）

#### `shipyard-platform/.github`（2 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#5](https://github.com/shipyard-platform/.github/issues/5) | Epic: Akamai Cloud/Linode IAC 对接与统一状态管理 | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#9](https://github.com/shipyard-platform/.github/issues/9) | 周度静态分析与技术债巡检 — shipyard-platform/.github (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/.github] [rolling-audit] | 2026-12-31 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-platform/Infrastructure-MCP-Server`（3 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#15](https://github.com/shipyard-platform/Infrastructure-MCP-Server/issues/15) | Add default SSH auditor MCP client configuration | 2026-11-11 | 2026-12-31 | 年度归档关闭 | - |
| [#22](https://github.com/shipyard-platform/Infrastructure-MCP-Server/issues/22) | 周度静态分析与技术债巡检 — cloud-neutral-infra/Infrastructure-MCP-Server (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/Infrastructure-MCP-Server] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#23](https://github.com/shipyard-platform/Infrastructure-MCP-Server/issues/23) | 周度静态分析与技术债巡检 — shipyard-platform/Infrastructure-MCP-Server (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/Infrastructure-MCP-Server] [rolling-audit] | 2026-12-27 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-platform/artifacts`（10 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#80](https://github.com/shipyard-platform/artifacts/issues/80) | Sync-images | 2024-11-28 | 2026-07-22 | 已完成 | - |
| [#221](https://github.com/shipyard-platform/artifacts/issues/221) | [OBS-03] K3s / containerd 采集器 Chart 与部署声明适配 | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#225](https://github.com/shipyard-platform/artifacts/issues/225) | feat(observability): extend reusable observability-agent chart and publish independently | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#226](https://github.com/shipyard-platform/artifacts/issues/226) | refactor(observability): converge canonical agent/stack ownership with legacy migration gates | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#227](https://github.com/shipyard-platform/artifacts/issues/227) | feat(observability): migrate optional journald logs into canonical agent with runtime permission evidence | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#230](https://github.com/shipyard-platform/artifacts/issues/230) | fix(observability): make kubeletstats metric groups explicit before cAdvisor activation | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#232](https://github.com/shipyard-platform/artifacts/issues/232) | fix(observability): decouple process exporter health probes from synchronous collection | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#234](https://github.com/shipyard-platform/artifacts/issues/234) | fix(grafana): accept verified plugin archives within a bounded 64MiB limit | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#316](https://github.com/shipyard-platform/artifacts/issues/316) | 周度静态分析与技术债巡检 — cloud-neutral-infra/artifacts (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/artifacts] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#321](https://github.com/shipyard-platform/artifacts/issues/321) | 周度静态分析与技术债巡检 — shipyard-platform/artifacts (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/artifacts] [rolling-audit] | 2026-12-27 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-platform/diagram-generator`（2 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#5](https://github.com/shipyard-platform/diagram-generator/issues/5) | 周度静态分析与技术债巡检 — cloud-neutral-infra/diagram-generator (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/diagram-generator] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#6](https://github.com/shipyard-platform/diagram-generator/issues/6) | 周度静态分析与技术债巡检 — shipyard-platform/diagram-generator (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/diagram-generator] [rolling-audit] | 2026-12-27 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-platform/docs`（1 条）（仓库已归档 · 只读）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#17](https://github.com/shipyard-platform/docs/issues/17) | 周度静态分析与技术债巡检 — cloud-neutral-infra/docs (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/docs] [rolling-audit] | 2026-12-23 | - | 已归档仓库只读 | tech-debt-audit |

#### `shipyard-platform/fluxgate`（2 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#25](https://github.com/shipyard-platform/fluxgate/issues/25) | 周度静态分析与技术债巡检 — cloud-neutral-infra/fluxgate (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/fluxgate] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#31](https://github.com/shipyard-platform/fluxgate/issues/31) | 周度静态分析与技术债巡检 — shipyard-platform/fluxgate (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/fluxgate] [rolling-audit] | 2026-12-27 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-platform/gitops`（35 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#191](https://github.com/shipyard-platform/gitops/issues/191) | [P2] 固化 XConnect Zero/Gateway/One SIT-UAT-PROD 拓扑声明 | 2026-09-07 | 2026-12-31 | 年度归档关闭 | - |
| [#254](https://github.com/shipyard-platform/gitops/issues/254) | P4-1 topology 的域↔模块映射由能力清单派生（渲染零 diff） | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#255](https://github.com/shipyard-platform/gitops/issues/255) | [Akamai Cloud][UAT] 登记首个项目的 GitOps 资源声明 | 2026-09-20 | 2026-09-20 | 已完成 | - |
| [#256](https://github.com/shipyard-platform/gitops/issues/256) | task(gitops): declare UAT GCP Spot verification resource | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#288](https://github.com/shipyard-platform/gitops/issues/288) | Make AI Aggregator UAT AWS declaration canonical in GitOps | 2026-09-23 | 2026-09-23 | 已完成 | - |
| [#376](https://github.com/shipyard-platform/gitops/issues/376) | P0 · iam.svc.plus：定义身份接入声明与 Vault 引用契约 | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#419](https://github.com/shipyard-platform/gitops/issues/419) | task(cmdb/P0): 定义云账号、OS 与自建服务三层三档权限矩阵 | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#482](https://github.com/shipyard-platform/gitops/issues/482) | fix: add explicit sandbox payment egress profile | 2026-10-21 | 2026-12-31 | 年度归档关闭 | - |
| [#503](https://github.com/shipyard-platform/gitops/issues/503) | Declare Selfhost Control Plane deployment and Accounts migration input contracts | 2026-10-23 | 2026-10-23 | 已完成 | - |
| [#505](https://github.com/shipyard-platform/gitops/issues/505) | Block migration API acceptance on encrypted chunk resume and verified restore gate | 2026-10-23 | 2026-12-31 | 年度归档关闭 | - |
| [#557](https://github.com/shipyard-platform/gitops/issues/557) | [OBS] Observability 数据闭环修复：16 个迁入 Dashboard + K3s 总览数据与 CMDB/主机/K3s 采集对齐 | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#558](https://github.com/shipyard-platform/gitops/issues/558) | [OBS-00] 基线与公共契约：17 Dashboard 全 Panel 清单、资源覆盖清单与统一资源键契约 | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#559](https://github.com/shipyard-platform/gitops/issues/559) | [OBS-04] 16 个迁入 Dashboard + K3s 总览全量数据与关联查询修复 | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#564](https://github.com/shipyard-platform/gitops/issues/564) | feat(observability): StarsL K8s Dashboard 与 k3s-v5 exporter 数据闭环 | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#565](https://github.com/shipyard-platform/gitops/issues/565) | feat(observability): 声明 StarsL K8s Dashboard 并保留现有面板 | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#566](https://github.com/shipyard-platform/gitops/issues/566) | feat(observability): standalone agent HelmRelease with configurable Kubernetes producers | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#570](https://github.com/shipyard-platform/gitops/issues/570) | release(prod): Observability-only Flux snapshot and live acceptance for k3s-v5 | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#571](https://github.com/shipyard-platform/gitops/issues/571) | fix(observability): retain namespace/pod grouping for canonical cAdvisor overview | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#574](https://github.com/shipyard-platform/gitops/issues/574) | fix(observability): pin lightweight process health probe agent release | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#578](https://github.com/shipyard-platform/gitops/issues/578) | fix(observability): restrict collector RBAC to direct kubelet and discovery reads | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#582](https://github.com/shipyard-platform/gitops/issues/582) | fix(observability): scope existing Node and Process dashboards by cluster/environment | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#585](https://github.com/shipyard-platform/gitops/issues/585) | fix(observability): correct StarsL taint-free count and conditional panel notes | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#589](https://github.com/shipyard-platform/gitops/issues/589) | fix(observability): isolate Node exporter self-process FD targets | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#593](https://github.com/shipyard-platform/gitops/issues/593) | fix(resources): right-size the single-node PROD declared resource budget | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#768](https://github.com/shipyard-platform/gitops/issues/768) | Allow operator to inspect pods across namespaces with bounded read-only RBAC | 2026-11-03 | 2026-11-03 | 已完成 | - |
| [#774](https://github.com/shipyard-platform/gitops/issues/774) | fix: restore Grafana dashboards omitted from migrated observability unit | 2026-11-03 | 2026-11-03 | 已完成 | - |
| [#846](https://github.com/shipyard-platform/gitops/issues/846) | Repair SIT K3s role identities and read-only auditor delivery | 2026-11-08 | 2026-12-31 | 年度归档关闭 | - |
| [#878](https://github.com/shipyard-platform/gitops/issues/878) | feat: 打通 xworkmate-remote-desktop 服务端、ai.svc.plus 控制台与 accounts.svc.plus 统一账户/租户体系 | 2026-11-09 | 2026-12-31 | 年度归档关闭 | 需求收集 |
| [#879](https://github.com/shipyard-platform/gitops/issues/879) | fix(observability): canonicalize V6 cluster labels and remove duplicate SIT writers | 2026-11-09 | 2026-11-09 | 已完成 | - |
| [#881](https://github.com/shipyard-platform/gitops/issues/881) | Fix blank Cluster filter in Progressive Release Validation | 2026-11-09 | 2026-12-31 | 年度归档关闭 | - |
| [#936](https://github.com/shipyard-platform/gitops/issues/936) | prod-k3s-v6: idle accounts-migration to 0 and retire caddy ingress | 2026-11-15 | 2026-11-15 | 已完成 | - |
| [#990](https://github.com/shipyard-platform/gitops/issues/990) | Deploy SIT K3s V6 replacement candidate on Fedora 44 | 2026-11-26 | 2026-12-31 | 年度归档关闭 | - |
| [#1093](https://github.com/shipyard-platform/gitops/issues/1093) | SIT K3s V6 迁移到 Home-Lab Windows WSL2 | 2026-12-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1269](https://github.com/shipyard-platform/gitops/issues/1269) | 周度静态分析与技术债巡检 — cloud-neutral-infra/gitops (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/gitops] [rolling-audit] | 2026-12-22 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#1332](https://github.com/shipyard-platform/gitops/issues/1332) | 周度静态分析与技术债巡检 — shipyard-platform/gitops (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/gitops] [rolling-audit] | 2026-12-27 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-platform/global-mesh`（2 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#3](https://github.com/shipyard-platform/global-mesh/issues/3) | 周度静态分析与技术债巡检 — cloud-neutral-infra/global-mesh (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/global-mesh] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#4](https://github.com/shipyard-platform/global-mesh/issues/4) | 周度静态分析与技术债巡检 — shipyard-platform/global-mesh (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/global-mesh] [rolling-audit] | 2026-12-27 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-platform/iac_modules`（25 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#271](https://github.com/shipyard-platform/iac_modules/issues/271) | [P2] 完善 XConnect Gateway/One AWS Spot disposable lab IaC | 2026-09-07 | 2026-12-31 | 年度归档关闭 | - |
| [#313](https://github.com/shipyard-platform/iac_modules/issues/313) | [Akamai Cloud][UAT] 接管首个 workspace 并实现零漂移 Terraform plan | 2026-09-20 | 2026-09-20 | 已完成 | - |
| [#314](https://github.com/shipyard-platform/iac_modules/issues/314) | task(gcp): add minimal Spot VM module and runtime outputs | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#315](https://github.com/shipyard-platform/iac_modules/issues/315) | task(azure): implement Azure federated identity landing-zone adapter | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#329](https://github.com/shipyard-platform/iac_modules/issues/329) | Keep iac_modules free of environment resource configs | 2026-09-23 | 2026-09-23 | 已完成 | - |
| [#330](https://github.com/shipyard-platform/iac_modules/issues/330) | Document environment-scoped UCloud Vault credentials path | 2026-09-23 | 2026-09-23 | 已完成 | - |
| [#333](https://github.com/shipyard-platform/iac_modules/issues/333) | Route UCloud UHost through standard Terraform IaC | 2026-09-23 | 2026-09-23 | 已完成 | - |
| [#373](https://github.com/shipyard-platform/iac_modules/issues/373) | P0 · iam.svc.plus：实现 ZITADEL 应用与角色声明模块 | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#374](https://github.com/shipyard-platform/iac_modules/issues/374) | P1 · iam.svc.plus：GCP 人员 OIDC 与工作负载 JWT 联邦 | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#375](https://github.com/shipyard-platform/iac_modules/issues/375) | P1 · iam.svc.plus：AWS JWT/STS 与人员 SSO 协议适配 | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#421](https://github.com/shipyard-platform/iac_modules/issues/421) | task(cmdb/P1): 实现多云 reader/operator/admin 云账号身份契约 | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#422](https://github.com/shipyard-platform/iac_modules/issues/422) | task(cmdb/P1): 接入 identity_ref 的 collector runtime 与标准 CMDB snapshot | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#423](https://github.com/shipyard-platform/iac_modules/issues/423) | task(cmdb/P3): 完成 GCP Shared/UAT/PROD collector 垂直切片 | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#424](https://github.com/shipyard-platform/iac_modules/issues/424) | task(cmdb/P4): 实现 AWS、Linode、UCloud TW/PH、Cloudflare、Serverless collectors | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#425](https://github.com/shipyard-platform/iac_modules/issues/425) | Guance 01: Vault KV bootstrap 与 UAT 凭据验收 | 2026-10-12 | 2026-12-31 | 年度归档关闭 | - |
| [#426](https://github.com/shipyard-platform/iac_modules/issues/426) | Guance 02: UAT Dashboard YAML 渲染与 Provider 验证 | 2026-10-12 | 2026-12-31 | 年度归档关闭 | - |
| [#427](https://github.com/shipyard-platform/iac_modules/issues/427) | Guance 03: 统一远端 state 与 UAT plan | 2026-10-12 | 2026-12-31 | 年度归档关闭 | - |
| [#428](https://github.com/shipyard-platform/iac_modules/issues/428) | Guance 04: 测试通知对象与告警策略 | 2026-10-12 | 2026-12-31 | 年度归档关闭 | - |
| [#429](https://github.com/shipyard-platform/iac_modules/issues/429) | Guance 05: 三个监控器与发布静默 | 2026-10-12 | 2026-12-31 | 年度归档关闭 | - |
| [#430](https://github.com/shipyard-platform/iac_modules/issues/430) | Guance 06: GitHub Actions 编排与 Grafana 回退验证 | 2026-10-12 | 2026-12-31 | 年度归档关闭 | - |
| [#431](https://github.com/shipyard-platform/iac_modules/issues/431) | Guance 07: PROD 推广门禁 | 2026-10-12 | 2026-12-31 | 年度归档关闭 | - |
| [#462](https://github.com/shipyard-platform/iac_modules/issues/462) | Support isolated candidate compute cleanup for clean-room validation | 2026-10-23 | 2026-12-31 | 年度归档关闭 | - |
| [#471](https://github.com/shipyard-platform/iac_modules/issues/471) | [OBS-01] IaC / CMDB / Serverless 事实修复与跨环境对账契约 | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#520](https://github.com/shipyard-platform/iac_modules/issues/520) | 周度静态分析与技术债巡检 — cloud-neutral-infra/iac_modules (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/iac_modules] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#521](https://github.com/shipyard-platform/iac_modules/issues/521) | 周度静态分析与技术债巡检 — shipyard-platform/iac_modules (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/iac_modules] [rolling-audit] | 2026-12-27 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-platform/observability`（2 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#21](https://github.com/shipyard-platform/observability/issues/21) | 周度静态分析与技术债巡检 — cloud-neutral-infra/observability (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/observability] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#22](https://github.com/shipyard-platform/observability/issues/22) | 周度静态分析与技术债巡检 — shipyard-platform/observability (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/observability] [rolling-audit] | 2026-12-27 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-platform/observability-auth-proxy`（2 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#3](https://github.com/shipyard-platform/observability-auth-proxy/issues/3) | 周度静态分析与技术债巡检 — cloud-neutral-infra/observability-auth-proxy (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/observability-auth-proxy] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#4](https://github.com/shipyard-platform/observability-auth-proxy/issues/4) | 周度静态分析与技术债巡检 — shipyard-platform/observability-auth-proxy (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/observability-auth-proxy] [rolling-audit] | 2026-12-27 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-platform/orchestrator`（98 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#573](https://github.com/shipyard-platform/orchestrator/issues/573) | [P2] 跑通 XConnect Gateway + One 真实 AWS Spot 联调流水线 | 2026-09-07 | 2026-12-31 | 年度归档关闭 | - |
| [#632](https://github.com/shipyard-platform/orchestrator/issues/632) | feat: stage UAT verification for one-command XConnect One Gateway onboarding | 2026-09-09 | 2026-12-31 | 年度归档关闭 | - |
| [#798](https://github.com/shipyard-platform/orchestrator/issues/798) | P4-3 部署后校验线上边界与能力清单一致 | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#799](https://github.com/shipyard-platform/orchestrator/issues/799) | P5-1 selfhost edition 打包 profile（dry-run） | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#800](https://github.com/shipyard-platform/orchestrator/issues/800) | [Akamai Cloud][UAT] 配置 Vault KV、JWT role 与最小权限策略 | 2026-09-20 | 2026-09-20 | 已完成 | - |
| [#801](https://github.com/shipyard-platform/orchestrator/issues/801) | [Akamai Cloud][UAT] 配置 S3 兼容 state 权限并验证锁与环境隔离 | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#802](https://github.com/shipyard-platform/orchestrator/issues/802) | [Akamai Cloud][UAT] 执行端到端工作流与安全验收 | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#803](https://github.com/shipyard-platform/orchestrator/issues/803) | [Akamai Cloud][PROD] 复制隔离配置并完成受审批上线 | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#804](https://github.com/shipyard-platform/orchestrator/issues/804) | Epic: Multi Cloud IAC 对接与 Landing Zone | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#805](https://github.com/shipyard-platform/orchestrator/issues/805) | task(gcp): execute UAT GCP OIDC Bootstrap to runtime WIF E2E | 2026-09-20 | 2026-09-22 | 已完成 | - |
| [#806](https://github.com/shipyard-platform/orchestrator/issues/806) | task(gcp): provision a real UAT Spot VM through the runtime OIDC pipeline | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#807](https://github.com/shipyard-platform/orchestrator/issues/807) | task(iac): enforce multi-cloud provider input and canonical state boundaries | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#808](https://github.com/shipyard-platform/orchestrator/issues/808) | task(vault): validate environment-scoped JWT roles and IaC state KV | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#809](https://github.com/shipyard-platform/orchestrator/issues/809) | task(test): complete Multi Cloud IAC regression and release evidence | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#810](https://github.com/shipyard-platform/orchestrator/issues/810) | task(docs): publish Multi Cloud IAC operating runbook | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#837](https://github.com/shipyard-platform/orchestrator/issues/837) | [Akamai Cloud][UAT] 迁移验证、规格回归与受控清理计划 | 2026-09-20 | 2026-12-31 | 年度归档关闭 | - |
| [#838](https://github.com/shipyard-platform/orchestrator/issues/838) | [UAT][Epic] Akamai 六 namespace 建设、业务部署与受控迁移 | 2026-09-21 | 2026-12-31 | 年度归档关闭 | enhancement |
| [#839](https://github.com/shipyard-platform/orchestrator/issues/839) | [UAT][Migration] JP/US/SG Agent Proxy 部署与五区域矩阵验证 | 2026-09-21 | 2026-12-31 | 年度归档关闭 | enhancement |
| [#840](https://github.com/shipyard-platform/orchestrator/issues/840) | [UAT][Deploy+Migration] AI Workspace 4C8G 重建与 QMD 记忆迁移 | 2026-09-21 | 2026-12-31 | 年度归档关闭 | enhancement |
| [#841](https://github.com/shipyard-platform/orchestrator/issues/841) | [UAT][Deploy] Web SaaS 按 Selfhost 标准流程全新部署 | 2026-09-21 | 2026-12-31 | 年度归档关闭 | enhancement |
| [#842](https://github.com/shipyard-platform/orchestrator/issues/842) | [UAT][Migration] Open Platform 独立节点与受控迁移 | 2026-09-21 | 2026-12-31 | 年度归档关闭 | enhancement |
| [#843](https://github.com/shipyard-platform/orchestrator/issues/843) | [UAT][State] 拆分 Akamai 六个 namespace 并保护 Open Platform 常驻节点 | 2026-09-21 | 2026-09-21 | 已完成 | - |
| [#845](https://github.com/shipyard-platform/orchestrator/issues/845) | [UAT][阶段 A] 六个独立 Terraform namespace/state 与资源建设 | 2026-09-21 | 2026-12-31 | 年度归档关闭 | - |
| [#846](https://github.com/shipyard-platform/orchestrator/issues/846) | [UAT][阶段 B-E] 节点初始化、业务部署、受控迁移与验收清理门禁 | 2026-09-21 | 2026-12-31 | 年度归档关闭 | - |
| [#929](https://github.com/shipyard-platform/orchestrator/issues/929) | REL-0｜UAT 安全增量 Schema 迁移入口 | 2026-09-23 | 2026-12-31 | 年度归档关闭 | - |
| [#937](https://github.com/shipyard-platform/orchestrator/issues/937) | [UAT][Release] 单仓 PR 分支候选版参与完整快照，验收后合并 | 2026-09-23 | 2026-12-31 | 年度归档关闭 | - |
| [#958](https://github.com/shipyard-platform/orchestrator/issues/958) | [Epic][Vault Server] 可移植的分阶段 Vault Raft 部署（GCP 首个适配器，XConnect 零信任收口） | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#959](https://github.com/shipyard-platform/orchestrator/issues/959) | [P0][Vault Server] A1 合并通用编排拆分：vault-server.yml 入口 + vault-shared-iac.yml + GCP 适配器 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#960](https://github.com/shipyard-platform/orchestrator/issues/960) | [P0][Vault Server][GitOps] A2 合并 VaultServerDeployment 服务声明 | 2026-09-25 | 2026-09-25 | 已完成 | - |
| [#961](https://github.com/shipyard-platform/orchestrator/issues/961) | [P0][Vault Server][Vault] A3 重新应用 shared JWT roles，并为 prod Environment 配置审批 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#962](https://github.com/shipyard-platform/orchestrator/issues/962) | [P1][Vault Server] B1 阶段 1：IaC plan/apply 与私网 Raft 通道核验 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#963](https://github.com/shipyard-platform/orchestrator/issues/963) | [P1][Vault Server] B2 阶段 2：node-preflight 实跑 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#964](https://github.com/shipyard-platform/orchestrator/issues/964) | [P1][Vault Server] B3 阶段 3：安装 Vault leader + 人工 init/unseal + MFA 管理员 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#965](https://github.com/shipyard-platform/orchestrator/issues/965) | [P1][Vault Server] B4 阶段 4：安装 peers + 逐台人工 unseal + Raft quorum 确认 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#966](https://github.com/shipyard-platform/orchestrator/issues/966) | [P1][Vault Server] B5 阶段 5：安装 node exporter、process exporter、Vector | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#967](https://github.com/shipyard-platform/orchestrator/issues/967) | [P1][Vault Server][playbooks] C1 Gateway 节点 Caddy 前端：vault.svc.plus TLS 443 + /xconnect | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#968](https://github.com/shipyard-platform/orchestrator/issues/968) | [P1][Vault Server] C2 XConnect 发布制品与 shared 控制面凭据（Vault 路径与策略） | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#969](https://github.com/shipyard-platform/orchestrator/issues/969) | [P1][Vault Server] C3 启用 xconnect-gateway 阶段：创建 net_shared_vault 并签发 Gateway 一次性邀请 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#970](https://github.com/shipyard-platform/orchestrator/issues/970) | [P1][Vault Server] C4 启用 xconnect-one 阶段 + "仅运维 Mac → 三节点 TCP/22" 访问策略 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#971](https://github.com/shipyard-platform/orchestrator/issues/971) | [P1][Vault Server] C5 运维 Mac 一次性邀请加入，overlay IP 与内部域名回写 GitOps | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#972](https://github.com/shipyard-platform/orchestrator/issues/972) | [P1][Vault Server] C6 CI runner 的 overlay 接入、切换 xconnect-zero、撤销公网 SSH | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#973](https://github.com/shipyard-platform/orchestrator/issues/973) | [P2][Vault Server] D1 已有 VPS / 其他云适配器（Vault SSH CA 短期证书）+ 单节点 Raft 模式 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#974](https://github.com/shipyard-platform/orchestrator/issues/974) | [P0][Vault Server] M 迁移轨道：vault.svc.plus 原地转 Raft，经 XConnect 滚动迁移到任意云 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#975](https://github.com/shipyard-platform/orchestrator/issues/975) | [P0][Vault Server] M1 旧节点接入流水线：existing 适配器 + 只读 legacy-preflight | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#976](https://github.com/shipyard-platform/orchestrator/issues/976) | [P0][Vault Server] M2 旧节点原地转 Raft 单节点（去掉 PostgreSQL 依赖） | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#977](https://github.com/shipyard-platform/orchestrator/issues/977) | [P0][Vault Server] M3 备份：Raft 快照（最小权限、离线加密存放、恢复演练） | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#978](https://github.com/shipyard-platform/orchestrator/issues/978) | [P0][Vault Server] M4 旧节点接入 XConnect One + 监控采集 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#979](https://github.com/shipyard-platform/orchestrator/issues/979) | [P0][Vault Server] M5 新节点经 overlay 滚动加入旧集群 + 人工解封 + voter 确认 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#980](https://github.com/shipyard-platform/orchestrator/issues/980) | [P0][Vault Server] M6 leader 转移、vault.svc.plus 入口切换、移除旧节点（含回滚） | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#981](https://github.com/shipyard-platform/orchestrator/issues/981) | [P0][Vault Server] M7 迁移后安全收口：rekey、rotate、吊销旧 root token、清除 vault_init.json | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#982](https://github.com/shipyard-platform/orchestrator/issues/982) | [P1][Vault Server] M8 Raft 地址收敛到 VPC + 旧节点退役 | 2026-09-25 | 2026-12-31 | 年度归档关闭 | - |
| [#984](https://github.com/shipyard-platform/orchestrator/issues/984) | [P0][Vault Server] M9 控制面打薄：旧节点转换/回滚/退役移入 playbooks，toolkit 只做编排 | 2026-09-25 | 2026-09-25 | 已完成 | - |
| [#986](https://github.com/shipyard-platform/orchestrator/issues/986) | [P1][Vault Server] M10 简化 service_stage：分组命名 + migrate-auto 自动迁移模式 | 2026-09-25 | 2026-09-25 | 已完成 | - |
| [#1064](https://github.com/shipyard-platform/orchestrator/issues/1064) | fix(uat): align bridge health probe with protected endpoint contract | 2026-09-27 | 2026-09-27 | 已完成 | - |
| [#1066](https://github.com/shipyard-platform/orchestrator/issues/1066) | fix(uat): preserve HTTP status when large brand pages time out | 2026-09-27 | 2026-09-27 | 已完成 | - |
| [#1068](https://github.com/shipyard-platform/orchestrator/issues/1068) | [P1][UAT] Resolve cross-state Agent Proxy sources for Billing Caddy ingress | 2026-09-28 | 2026-09-28 | 已完成 | - |
| [#1070](https://github.com/shipyard-platform/orchestrator/issues/1070) | [P1][UAT] Expose GitOps provider directory to Billing ingress resolver | 2026-09-28 | 2026-09-28 | 已完成 | - |
| [#1072](https://github.com/shipyard-platform/orchestrator/issues/1072) | [P1][UAT] Use provision outputs in deploy-base Billing resolver | 2026-09-28 | 2026-09-28 | 已完成 | - |
| [#1074](https://github.com/shipyard-platform/orchestrator/issues/1074) | [P1][UAT] Checkout reviewed Agent Proxy resources in deploy-base | 2026-09-28 | 2026-09-28 | 已完成 | - |
| [#1076](https://github.com/shipyard-platform/orchestrator/issues/1076) | fix(uat): support reviewed split-state Billing Agent Proxy CIDRs | 2026-09-28 | 2026-09-28 | 已完成 | - |
| [#1220](https://github.com/shipyard-platform/orchestrator/issues/1220) | Epic: iam.svc.plus 多平台身份接入（OIDC 优先） | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#1221](https://github.com/shipyard-platform/orchestrator/issues/1221) | P0 · iam.svc.plus：实现 Vault KV bootstrap 公共库与最小权限策略 | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#1222](https://github.com/shipyard-platform/orchestrator/issues/1222) | P2 · iam.svc.plus：Linode 控制台 SSO 与 Vault bootstrap | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#1223](https://github.com/shipyard-platform/orchestrator/issues/1223) | P2 · iam.svc.plus：Vultr 原生 OIDC SSO 与 Vault bootstrap | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#1224](https://github.com/shipyard-platform/orchestrator/issues/1224) | P2 · iam.svc.plus：UCloud Global SSO、API 身份评估与 KV bootstrap | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#1225](https://github.com/shipyard-platform/orchestrator/issues/1225) | P1 · iam.svc.plus：接入编排、协议能力检查与分阶段发布 | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#1226](https://github.com/shipyard-platform/orchestrator/issues/1226) | P2 · iam.svc.plus：六平台端到端验收、撤权轮换与回滚 | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#1229](https://github.com/shipyard-platform/orchestrator/issues/1229) | Epic: AI Gateway 统一标准模型入口与 APISIX 内部分流 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#1269](https://github.com/shipyard-platform/orchestrator/issues/1269) | Epic: .github/scripts 执行职责归属迁移（IaC · Playbooks · Toolkit） | 2026-10-04 | 2026-12-31 | 年度归档关闭 | - |
| [#1275](https://github.com/shipyard-platform/orchestrator/issues/1275) | task(playbooks): implement caddy pem restore role and tests | 2026-10-04 | 2026-12-31 | 年度归档关闭 | - |
| [#1288](https://github.com/shipyard-platform/orchestrator/issues/1288) | task(iac): implement cloudflare bulk dns reconcile executor and tests | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1289](https://github.com/shipyard-platform/orchestrator/issues/1289) | task(playbooks): own xconnect lab host deployment and runtime roles | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1290](https://github.com/shipyard-platform/orchestrator/issues/1290) | task(iac): split smtp secret manager writes into iac executor | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1291](https://github.com/shipyard-platform/orchestrator/issues/1291) | task(vault): update uat-xconnect-cloud-lab role bound claims for runtime control | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1294](https://github.com/shipyard-platform/orchestrator/issues/1294) | task(toolkit): wire caddy pem restore caller and run uat route acceptance | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1295](https://github.com/shipyard-platform/orchestrator/issues/1295) | task(toolkit): delete legacy restore-caddy-certs script and update frozen inventory | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1296](https://github.com/shipyard-platform/orchestrator/issues/1296) | task(toolkit): delegate dns reconciliation callers to iac executor | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1297](https://github.com/shipyard-platform/orchestrator/issues/1297) | task(toolkit): delete legacy dns reconcile scripts and update frozen inventory | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1298](https://github.com/shipyard-platform/orchestrator/issues/1298) | task(iac): own xconnect cloud vm and lease storage adapters | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1299](https://github.com/shipyard-platform/orchestrator/issues/1299) | task(toolkit): verify uat xconnect runtime control and delete legacy lab scripts | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1300](https://github.com/shipyard-platform/orchestrator/issues/1300) | task(toolkit): delegate smtp secret sync to iac executor and delete legacy script | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1301](https://github.com/shipyard-platform/orchestrator/issues/1301) | task(playbooks): own observability telemetry migration and service health roles | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1302](https://github.com/shipyard-platform/orchestrator/issues/1302) | task(toolkit): wire observability callers to playbooks roles and verify uat gates | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1303](https://github.com/shipyard-platform/orchestrator/issues/1303) | task(test): verify frozen inventory zero unowned scripts contract | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1304](https://github.com/shipyard-platform/orchestrator/issues/1304) | task(docs): publish execution ownership migration handoff and runbook | 2026-10-05 | 2026-12-31 | 年度归档关闭 | - |
| [#1381](https://github.com/shipyard-platform/orchestrator/issues/1381) | Epic: Shared CMDB 多云三档权限、IAM/Vault 安全集成与受控采集 | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#1382](https://github.com/shipyard-platform/orchestrator/issues/1382) | task(cmdb/P1): 适配 Vault runtime path、OIDC role 与三层身份引用 | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#1383](https://github.com/shipyard-platform/orchestrator/issues/1383) | task(cmdb/P6): 完成 UAT 权限拒绝、轮换、备份恢复与生产推广门禁 | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#1423](https://github.com/shipyard-platform/orchestrator/issues/1423) | [Delivery Board] 《图解平台工程 · 云中立实践》全书快速开始脚本交付看板 | 2026-10-22 | 2026-10-22 | 已完成 | - |
| [#1424](https://github.com/shipyard-platform/orchestrator/issues/1424) | feat(scripts): add setup-xworkmate-workspace and setup-ai-memory-hub installers | 2026-10-22 | 2026-10-22 | 已完成 | - |
| [#1445](https://github.com/shipyard-platform/orchestrator/issues/1445) | Refactor Serverless Orchestrator with a 3–5 job critical path | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#1448](https://github.com/shipyard-platform/orchestrator/issues/1448) | Fix Portal top-level YAML domain preflight before latest daily UAT validation | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#1450](https://github.com/shipyard-platform/orchestrator/issues/1450) | Serverless UAT deployment blocked by missing declared GCP runtime OIDC role | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#1468](https://github.com/shipyard-platform/orchestrator/issues/1468) | Trigger Serverless UAT from complete Main candidates | 2026-10-28 | 2026-12-31 | 年度归档关闭 | - |
| [#1483](https://github.com/shipyard-platform/orchestrator/issues/1483) | test: Feature ID 驱动的 SIT 到 UAT 发布流验证 | 2026-10-28 | 2026-10-29 | 已完成 | - |
| [#1602](https://github.com/shipyard-platform/orchestrator/issues/1602) | Prepare AI Aggregator prod single-node deployment to ai-gateway.svc.plus | 2026-11-01 | 2026-12-31 | 年度归档关闭 | - |
| [#1633](https://github.com/shipyard-platform/orchestrator/issues/1633) | 周度静态分析与技术债巡检 — cloud-neutral-infra/orchestrator (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/orchestrator] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#1634](https://github.com/shipyard-platform/orchestrator/issues/1634) | 周度静态分析与技术债巡检 — shipyard-platform/orchestrator (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/orchestrator] [rolling-audit] | 2026-12-27 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-platform/playbooks`（34 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#5](https://github.com/shipyard-platform/playbooks/issues/5) | ACP vhosts 结构微调：单入口 playbook + 聚合 role + Gemini provider | 2026-04-09 | 2026-07-22 | 已完成 | - |
| [#360](https://github.com/shipyard-platform/playbooks/issues/360) | 需求收集：MCP Forward Auth 与 Zitadel 多租户统一认证 | 2026-08-15 | 2026-12-31 | 年度归档关闭 | documentation, enhancement |
| [#405](https://github.com/shipyard-platform/playbooks/issues/405) | [P2] 完成 XConnect Gateway/One Linux 运行时交付与回滚 | 2026-09-07 | 2026-12-31 | 年度归档关闭 | - |
| [#504](https://github.com/shipyard-platform/playbooks/issues/504) | fix(vector): validate rendered config before service start and expose safe failure diagnostics | 2026-09-27 | 2026-09-27 | 已完成 | - |
| [#506](https://github.com/shipyard-platform/playbooks/issues/506) | fix(vector): render valid VRL control flow in add_labels transform | 2026-09-28 | 2026-09-28 | 已完成 | - |
| [#553](https://github.com/shipyard-platform/playbooks/issues/553) | P1 · iam.svc.plus：Grafana OIDC 试点与独立 KV bootstrap | 2026-10-02 | 2026-12-31 | 年度归档关闭 | - |
| [#641](https://github.com/shipyard-platform/playbooks/issues/641) | task(cmdb/P2): 初始化 Shared PostgreSQL 独立 cmdb 数据库与 reader/operator/admin | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#642](https://github.com/shipyard-platform/playbooks/issues/642) | task(cmdb/P2): 初始化自建服务 reader/operator/admin 与 Supabase 权限边界 | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#643](https://github.com/shipyard-platform/playbooks/issues/643) | task(cmdb/P4): 接入 Grafana CMDB reader datasource 与覆盖率视图 | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#644](https://github.com/shipyard-platform/playbooks/issues/644) | task(cmdb/P5): Shared 主机 OS 三档用户与 host probe 受控部署 | 2026-10-10 | 2026-12-31 | 年度归档关闭 | - |
| [#715](https://github.com/shipyard-platform/playbooks/issues/715) | fix: resolve sandbox Stripe KV path from declared inputs | 2026-10-21 | 2026-10-21 | 历史已关闭(not_planned) | - |
| [#766](https://github.com/shipyard-platform/playbooks/issues/766) | [OBS-02] 现有主机 Agent 与数据对接核实与修复 | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#767](https://github.com/shipyard-platform/playbooks/issues/767) | [OBS-05] Observability 集成验收探针与发布证据汇总 | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#772](https://github.com/shipyard-platform/playbooks/issues/772) | feat(observability): 可复现导入 StarsL K8s Dashboard 并生成 GitOps ConfigMap | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#774](https://github.com/shipyard-platform/playbooks/issues/774) | feat(gitops): add scoped Flux Source promotion operator owner | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#775](https://github.com/shipyard-platform/playbooks/issues/775) | feat(observability): bounded Viewer audit session with ephemeral Vault-backed credentials | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#777](https://github.com/shipyard-platform/playbooks/issues/777) | fix(observability): scope StarsL container queries to canonical cAdvisor workload semantics | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#780](https://github.com/shipyard-platform/playbooks/issues/780) | fix(observability): reject semantic query errors in audit negative checks | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#782](https://github.com/shipyard-platform/playbooks/issues/782) | fix(observability): bind Grafana service-account DTO and inspect Viewer rule dependencies | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#783](https://github.com/shipyard-platform/playbooks/issues/783) | fix(gitops): permit explicit ancestor rollback from failed Flux health baseline | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#786](https://github.com/shipyard-platform/playbooks/issues/786) | fix(observability): bind audit signals to canonical jobs and external node inventory | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#788](https://github.com/shipyard-platform/playbooks/issues/788) | feat(observability): bounded management alert-configuration review | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#790](https://github.com/shipyard-platform/playbooks/issues/790) | fix(observability): close readonly target and container verification gaps | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#791](https://github.com/shipyard-platform/playbooks/issues/791) | fix(ops): permit explicit scoped forward recovery from known unhealthy Flux root | 2026-10-25 | 2026-12-31 | 年度归档关闭 | - |
| [#793](https://github.com/shipyard-platform/playbooks/issues/793) | fix(observability): isolate host dashboards and document restricted process metrics | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#797](https://github.com/shipyard-platform/playbooks/issues/797) | feat(observability): execute dashboard manifest inside existing Viewer audit lifecycle | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#799](https://github.com/shipyard-platform/playbooks/issues/799) | fix(observability): correct taint-free node count and explain conditional StarsL panels | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#801](https://github.com/shipyard-platform/playbooks/issues/801) | fix(observability): scope Node exporter self-process FD queries and manifest ownership | 2026-10-25 | 2026-10-25 | 已完成 | - |
| [#996](https://github.com/shipyard-platform/playbooks/issues/996) | Prevent desktop bridge credential exposure and overwrite | 2026-11-09 | 2026-12-31 | 年度归档关闭 | - |
| [#998](https://github.com/shipyard-platform/playbooks/issues/998) | Constrain desktop ingress to an internal backend path | 2026-11-09 | 2026-12-31 | 年度归档关闭 | - |
| [#999](https://github.com/shipyard-platform/playbooks/issues/999) | Install pinned official Antigravity CLI in AI Desktop addon | 2026-11-09 | 2026-11-09 | 已完成 | - |
| [#1029](https://github.com/shipyard-platform/playbooks/issues/1029) | flux controllers: bound resource limits and add ansible-pull convergence entrypoint | 2026-11-15 | 2026-11-15 | 已完成 | - |
| [#1113](https://github.com/shipyard-platform/playbooks/issues/1113) | 周度静态分析与技术债巡检 — cloud-neutral-infra/playbooks (滚动趋势汇总 / 最新: 2026-W52) [cloud-neutral-infra/playbooks] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#1118](https://github.com/shipyard-platform/playbooks/issues/1118) | 周度静态分析与技术债巡检 — shipyard-platform/playbooks (滚动趋势汇总 / 最新: 2026-W53) [shipyard-platform/playbooks] [rolling-audit] | 2026-12-27 | - | 周期性巡检(保持开启) | tech-debt-audit |

### shipyard-products（184 条）

#### `shipyard-products/.github`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#6](https://github.com/shipyard-products/.github/issues/6) | 周度静态分析与技术债巡检 — shipyard-products/.github (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/.github] [rolling-audit] | 2026-12-31 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/X-Memory-Hub`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#5](https://github.com/shipyard-products/X-Memory-Hub/issues/5) | 周度静态分析与技术债巡检 — shipyard-products/X-Memory-Hub (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/X-Memory-Hub] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/XDock`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#9](https://github.com/shipyard-products/XDock/issues/9) | 周度静态分析与技术债巡检 — shipyard-products/XDock (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/XDock] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/XLaunch`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#38](https://github.com/shipyard-products/XLaunch/issues/38) | 周度静态分析与技术债巡检 — shipyard-products/XLaunch (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/XLaunch] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/Xworkmate-mobile`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#6](https://github.com/shipyard-products/Xworkmate-mobile/issues/6) | 周度静态分析与技术债巡检 — shipyard-products/Xworkmate-mobile (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/Xworkmate-mobile] [rolling-audit] | 2026-12-31 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/ai-aggregator`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#6](https://github.com/shipyard-products/ai-aggregator/issues/6) | 周度静态分析与技术债巡检 — shipyard-products/ai-aggregator (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/ai-aggregator] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/ai-aggregator-gateway`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#10](https://github.com/shipyard-products/ai-aggregator-gateway/issues/10) | 周度静态分析与技术债巡检 — shipyard-products/ai-aggregator-gateway (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/ai-aggregator-gateway] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/ai-desktop`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#8](https://github.com/shipyard-products/ai-desktop/issues/8) | 周度静态分析与技术债巡检 — shipyard-products/ai-desktop (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/ai-desktop] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-a2a-bridge`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#7](https://github.com/shipyard-products/dsh-a2a-bridge/issues/7) | 周度静态分析与技术债巡检 — shipyard-products/dsh-a2a-bridge (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-a2a-bridge] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-aistudio-cloud-provider`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#5](https://github.com/shipyard-products/dsh-aistudio-cloud-provider/issues/5) | 周度静态分析与技术债巡检 — shipyard-products/dsh-aistudio-cloud-provider (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-aistudio-cloud-provider] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-client-ui-task-board`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#3](https://github.com/shipyard-products/dsh-client-ui-task-board/issues/3) | 周度静态分析与技术债巡检 — shipyard-products/dsh-client-ui-task-board (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-client-ui-task-board] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-connector-otel-prom`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#4](https://github.com/shipyard-products/dsh-connector-otel-prom/issues/4) | 周度静态分析与技术债巡检 — shipyard-products/dsh-connector-otel-prom (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-connector-otel-prom] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-connector-owl`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#4](https://github.com/shipyard-products/dsh-connector-owl/issues/4) | 周度静态分析与技术债巡检 — shipyard-products/dsh-connector-owl (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-connector-owl] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-profile-backup-rollback-and-cloud-sync`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#4](https://github.com/shipyard-products/dsh-profile-backup-rollback-and-cloud-sync/issues/4) | 周度静态分析与技术债巡检 — shipyard-products/dsh-profile-backup-rollback-and-cloud-sync (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-profile-backup-rollback-and-cloud-sync] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-release-agent-loop`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#8](https://github.com/shipyard-products/dsh-release-agent-loop/issues/8) | 周度静态分析与技术债巡检 — shipyard-products/dsh-release-agent-loop (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-release-agent-loop] [rolling-audit] | 2026-12-31 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-release-orchestrator`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#9](https://github.com/shipyard-products/dsh-release-orchestrator/issues/9) | 周度静态分析与技术债巡检 — shipyard-products/dsh-release-orchestrator (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-release-orchestrator] [rolling-audit] | 2026-12-31 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-sre-agent-loop`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#4](https://github.com/shipyard-products/dsh-sre-agent-loop/issues/4) | 周度静态分析与技术债巡检 — shipyard-products/dsh-sre-agent-loop (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-sre-agent-loop] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-subagent-acp`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#4](https://github.com/shipyard-products/dsh-subagent-acp/issues/4) | 周度静态分析与技术债巡检 — shipyard-products/dsh-subagent-acp (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-subagent-acp] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-subagent-antigravity`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#4](https://github.com/shipyard-products/dsh-subagent-antigravity/issues/4) | 周度静态分析与技术债巡检 — shipyard-products/dsh-subagent-antigravity (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-subagent-antigravity] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/dsh-workbench-analytics`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#5](https://github.com/shipyard-products/dsh-workbench-analytics/issues/5) | 周度静态分析与技术债巡检 — shipyard-products/dsh-workbench-analytics (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/dsh-workbench-analytics] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/isobuilder`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#10](https://github.com/shipyard-products/isobuilder/issues/10) | 周度静态分析与技术债巡检 — shipyard-products/isobuilder (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/isobuilder] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/litellm-rs`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#4](https://github.com/shipyard-products/litellm-rs/issues/4) | 周度静态分析与技术债巡检 — shipyard-products/litellm-rs (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/litellm-rs] [rolling-audit] | 2026-12-31 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/qmd`（2 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#8](https://github.com/shipyard-products/qmd/issues/8) | [MEM-APP] Lazy PG bridge, auto-collect interval, and E2E smoke tests | 2026-10-22 | 2026-10-22 | 已完成 | - |
| [#11](https://github.com/shipyard-products/qmd/issues/11) | fix: local task access and cross-app handoff discovery | 2026-11-03 | 2026-12-31 | 年度归档关闭 | - |

#### `shipyard-products/task-session-orchestrator`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#3](https://github.com/shipyard-products/task-session-orchestrator/issues/3) | 周度静态分析与技术债巡检 — shipyard-products/task-session-orchestrator (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/task-session-orchestrator] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/xconnect-app`（5 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#31](https://github.com/shipyard-products/xconnect-app/issues/31) | macOS Compatibility Issue | 2025-06-02 | 2026-12-22 | 已完成 | - |
| [#321](https://github.com/shipyard-products/xconnect-app/issues/321) | Add a read-only app privacy check | 2026-11-20 | 2026-12-01 | 已完成 | - |
| [#343](https://github.com/shipyard-products/xconnect-app/issues/343) | Release pipeline rejects vMAJOR.MINOR-YYYY.M.D-rN revision tags | 2026-12-01 | 2026-12-22 | 已完成 | - |
| [#411](https://github.com/shipyard-products/xconnect-app/issues/411) | 周度静态分析与技术债巡检 — shipyard-products/xconnect-app (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xconnect-app] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |
| [#434](https://github.com/shipyard-products/xconnect-app/issues/434) | chore(apple,privacy): [1.2.2] drop Darwin CSQLite, add iOS PacketTunnel PrivacyInfo, and bundle macOS PrivacyInfo | 2026-12-27 | 2026-12-27 | 已完成 | - |

#### `shipyard-products/xconnect-controller`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#22](https://github.com/shipyard-products/xconnect-controller/issues/22) | 周度静态分析与技术债巡检 — shipyard-products/xconnect-controller (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xconnect-controller] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/xconnect-docs`（14 条）（仓库已归档 · 只读）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#5](https://github.com/shipyard-products/xconnect-docs/issues/5) | [EPIC-MESH] N 个 One 与多地域 Gateway 自适应网络（WireGuard over VLESS relay） | 2026-10-03 | - | 已归档仓库只读 | - |
| [#6](https://github.com/shipyard-products/xconnect-docs/issues/6) | [MESH-22][P0] 定稿 mesh 能力协商、新旧签名契约与灰度回滚方案 | 2026-10-03 | - | 已归档仓库只读 | - |
| [#7](https://github.com/shipyard-products/xconnect-docs/issues/7) | [MESH-02][P1] Zero：下发端到端 One peer 与 relay 授权签名配置 | 2026-10-03 | - | 已归档仓库只读 | - |
| [#8](https://github.com/shipyard-products/xconnect-docs/issues/8) | [MESH-09][P1] 验收 N 个 One 的单 Gateway 端到端 relay 基线 | 2026-10-03 | - | 已归档仓库只读 | - |
| [#9](https://github.com/shipyard-products/xconnect-docs/issues/9) | [MESH-12][P2] 验收 LAN 自动发现、N 节点直连与回退 | 2026-10-03 | - | 已归档仓库只读 | - |
| [#10](https://github.com/shipyard-products/xconnect-docs/issues/10) | [MESH-13][P3] Zero：实现多地域 relay 目录与设备 attachment 更新 | 2026-10-03 | - | 已归档仓库只读 | - |
| [#11](https://github.com/shipyard-products/xconnect-docs/issues/11) | [MESH-15][P3] 验收多地域单 relay 选路、故障切换和质量收益 | 2026-10-03 | - | 已归档仓库只读 | - |
| [#12](https://github.com/shipyard-products/xconnect-docs/issues/12) | [MESH-17][P4] 验收异地公网直连与受限网络 relay 兜底 | 2026-10-03 | - | 已归档仓库只读 | - |
| [#13](https://github.com/shipyard-products/xconnect-docs/issues/13) | [MESH-20][P5] 验收无共同 Gateway 的跨地域联邦 relay | 2026-10-03 | - | 已归档仓库只读 | - |
| [#14](https://github.com/shipyard-products/xconnect-docs/issues/14) | [MESH-23][P5] 完成 N×M 规模、故障注入与分阶段 release 验收 | 2026-10-03 | - | 已归档仓库只读 | - |
| [#18](https://github.com/shipyard-products/xconnect-docs/issues/18) | [EPIC-ZERO] XConnect Zero 控制面/数据面解耦、统一登录选点、实时遥测与 prod-k3s-v6 渐进发布路线图 | 2026-11-18 | - | 已归档仓库只读 | - |
| [#19](https://github.com/shipyard-products/xconnect-docs/issues/19) | [ZERO-ACCOUNTS][P0] accounts.svc.plus 连接模式分发、遥测持久化与网关/设备入网路由 | 2026-11-18 | - | 已归档仓库只读 | - |
| [#20](https://github.com/shipyard-products/xconnect-docs/issues/20) | [ZERO-PORTAL][P0] console.svc.plus 布局冻结下的节点管理、实时遥测与连接模式切换 | 2026-11-18 | - | 已归档仓库只读 | - |
| [#21](https://github.com/shipyard-products/xconnect-docs/issues/21) | [ZERO-RELEASE][P0] prod-k3s-v6 渐进发布流水线与金丝雀灰度验证 | 2026-11-18 | - | 已归档仓库只读 | - |

#### `shipyard-products/xconnect-edge-agent`（70 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#2](https://github.com/shipyard-products/xconnect-edge-agent/issues/2) | chore(control-plane): add billing and policy controller integration scaffolding for phase 2 | 2026-04-09 | 2026-12-31 | 年度归档关闭 | - |
| [#18](https://github.com/shipyard-products/xconnect-edge-agent/issues/18) | [META] Agent 执行规范：认领 → PR → 发版 → UAT 验证 → 证据 → 立即关闭 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | meta |
| [#19](https://github.com/shipyard-products/xconnect-edge-agent/issues/19) | [EPIC-M0] 现场整理与基础设施修复 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | epic |
| [#20](https://github.com/shipyard-products/xconnect-edge-agent/issues/20) | [EPIC-M1] 面板常绿（ACK 闭环） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | epic |
| [#21](https://github.com/shipyard-products/xconnect-edge-agent/issues/21) | [EPIC-M2] 一个仓库、两个二进制 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | epic |
| [#22](https://github.com/shipyard-products/xconnect-edge-agent/issues/22) | [EPIC-M3] 同机双角色（proxy + gateway） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | epic |
| [#23](https://github.com/shipyard-products/xconnect-edge-agent/issues/23) | [EPIC-M4] 配额与限流 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | epic |
| [#24](https://github.com/shipyard-products/xconnect-edge-agent/issues/24) | [EPIC-M5] One Core 移动端适配器（iOS / Android，交付 XConnect-One#5 与 xconnect-app#76/#77） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | epic |
| [#25](https://github.com/shipyard-products/xconnect-edge-agent/issues/25) | [EPIC-E] regionpool 与区域入口（只出设计） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | epic |
| [#26](https://github.com/shipyard-products/xconnect-edge-agent/issues/26) | [I-0][T0-1] 归档原型工作区并提交规划文档 | 2026-09-18 | 2026-09-18 | 已完成 | agent-task, infra, repo:edge-agent |
| [#27](https://github.com/shipyard-products/xconnect-edge-agent/issues/27) | [INF-1] gitops：恢复迁移时丢失的配置，并写入 ai-aggregator 改动 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, infra, repo:gitops |
| [#28](https://github.com/shipyard-products/xconnect-edge-agent/issues/28) | [INF-2] toolkit：route 脚本改读 gitops resources（plan 确认无 destroy 后再合并） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, infra, repo:toolkit |
| [#29](https://github.com/shipyard-products/xconnect-edge-agent/issues/29) | [INF-3] iac_modules：删除残留的环境配置，只保留模块 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, infra, repo:iac_modules |
| [#30](https://github.com/shipyard-products/xconnect-edge-agent/issues/30) | [INF-4] Zero Lab bootstrap 返回 400 invalid_request：定位并修复 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, infra, repo:toolkit |
| [#31](https://github.com/shipyard-products/xconnect-edge-agent/issues/31) | [INF-5] observability One：升级并修复 invalid_signed_config（Zero 已中断约 4 天） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, infra, repo:ops |
| [#32](https://github.com/shipyard-products/xconnect-edge-agent/issues/32) | [INF-6] tw-xconnect：开通只读巡检访问并完成巡检 | 2026-09-18 | 2026-09-18 | 已完成 | agent-task, infra, repo:ops |
| [#33](https://github.com/shipyard-products/xconnect-edge-agent/issues/33) | [INF-7] 记录：iac_modules 本地清理与 gitops 迁移审计（已完成） | 2026-09-18 | 2026-09-18 | 已完成 | agent-task, infra, record, repo:iac_modules |
| [#34](https://github.com/shipyard-products/xconnect-edge-agent/issues/34) | [I-1][A1] Gateway 同步间隔改为 60s，配置未变化时也 ACK | 2026-09-18 | 2026-09-18 | 已完成 | agent-task, track:A-ack, repo:gateway |
| [#35](https://github.com/shipyard-products/xconnect-edge-agent/issues/35) | [I-2][A4] accounts：导出 overlay v1 路由清单（golden） | 2026-09-18 | 2026-09-18 | 已完成 | agent-task, track:A-ack, repo:accounts |
| [#36](https://github.com/shipyard-products/xconnect-edge-agent/issues/36) | [I-3][A3] One：删除旧 ACK 路径 `/api/overlay/v1/config/ack`，增加路由契约测试 | 2026-09-18 | 2026-09-18 | 已完成 | agent-task, track:A-ack, repo:one |
| [#37](https://github.com/shipyard-products/xconnect-edge-agent/issues/37) | [I-4][T0-2/T0-3] One：按决策处理 7417a57，并提交 NOTICE | 2026-09-18 | 2026-09-18 | 已完成 | agent-task, track:A-ack, repo:one |
| [#38](https://github.com/shipyard-products/xconnect-edge-agent/issues/38) | [I-5][A2a] One：新增 `sync --watch` 循环 | 2026-09-18 | 2026-09-18 | 已完成 | agent-task, track:A-ack, repo:one |
| [#39](https://github.com/shipyard-products/xconnect-edge-agent/issues/39) | [I-6][A2b] One：常驻服务（systemd / brew services / Windows 计划任务） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:A-ack, repo:one |
| [#40](https://github.com/shipyard-products/xconnect-edge-agent/issues/40) | [I-7][A5] portal：同步卡片分开显示 recent / stale / never_seen | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:A-ack, repo:portal |
| [#41](https://github.com/shipyard-products/xconnect-edge-agent/issues/41) | [I-8][A6] M1 验收：面板常绿、新设备加入恢复、归属核对 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:A-ack, repo:ops |
| [#42](https://github.com/shipyard-products/xconnect-edge-agent/issues/42) | [I-9][B1] 用 git filter-repo 带历史迁入 One 和 Gateway | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:B-converge, repo:edge-agent |
| [#43](https://github.com/shipyard-products/xconnect-edge-agent/issues/43) | [I-10][B2] 两个二进制、依赖边界检查、Go 1.26 Dockerfile | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:B-converge, repo:edge-agent |
| [#44](https://github.com/shipyard-products/xconnect-edge-agent/issues/44) | [I-11][B3] 行为等价验证，并让 toolkit 支持 cli_release_repo | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:B-converge, repo:edge-agent |
| [#45](https://github.com/shipyard-products/xconnect-edge-agent/issues/45) | [I-12][B4] Gateway 改用共享的 controlplane | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:B-converge, repo:edge-agent |
| [#46](https://github.com/shipyard-products/xconnect-edge-agent/issues/46) | [I-13][B5] 迁移发布渠道，旧仓库标注已迁移 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:B-converge, repo:edge-agent |
| [#47](https://github.com/shipyard-products/xconnect-edge-agent/issues/47) | [I-14][C1] accounts：gateway 签名配置 v2（按能力协商） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:C-hybrid, repo:accounts |
| [#48](https://github.com/shipyard-products/xconnect-edge-agent/issues/48) | [I-15][C2/C3] gateway v2 渲染、Caddy 分流、--roles=proxy,gateway | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:C-hybrid, repo:edge-agent |
| [#49](https://github.com/shipyard-products/xconnect-edge-agent/issues/49) | [I-16][C4] tw-xconnect 同机双角色灰度（需要用户批准） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:C-hybrid, repo:ops |
| [#50](https://github.com/shipyard-products/xconnect-edge-agent/issues/50) | [I-17][D1] 调研计费键：Xray email 标签迁移设计（只出文档） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:D-quota, repo:edge-agent |
| [#51](https://github.com/shipyard-products/xconnect-edge-agent/issues/51) | [I-18][D2] 用 xray api rmu 移除用户，失败时重启兜底 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:D-quota, repo:edge-agent |
| [#52](https://github.com/shipyard-products/xconnect-edge-agent/issues/52) | [I-19][D3] 上报在线 IP 数，由 accounts 决定处置 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:D-quota, repo:edge-agent |
| [#53](https://github.com/shipyard-products/xconnect-edge-agent/issues/53) | [I-20][F0] 移动端承载方式评估（回答 XConnect-One#5 的评估项 1/2/4） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:F-mobile, repo:xconnect-app |
| [#54](https://github.com/shipyard-products/xconnect-edge-agent/issues/54) | [I-21][F1] 新增公开包 `pkg/onecore`：协议对齐已发布的 app-bridge v1（negotiate/join/status/diagnose） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:F-mobile, repo:edge-agent |
| [#55](https://github.com/shipyard-products/xconnect-edge-agent/issues/55) | [I-22][F2] `sync`/`leave`、移动端 credential 后端（回答 XConnect-One#5 评估项 3）与 MergeXrayConfig | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:F-mobile, repo:edge-agent |
| [#56](https://github.com/shipyard-products/xconnect-edge-agent/issues/56) | [I-23][F3] Android 集成：go_core 导入公开包 pkg/onecore，交付 xconnect-app#77 的 Android 部分 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:F-mobile, repo:xconnect-app |
| [#57](https://github.com/shipyard-products/xconnect-edge-agent/issues/57) | [I-24][F4] iOS 集成：交付 xconnect-app#77 的 iOS 部分 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:F-mobile, repo:xconnect-app |
| [#58](https://github.com/shipyard-products/xconnect-edge-agent/issues/58) | [I-25][F5]（可选）给非 Flutter 原生 App 的 gomobile 产物，以及插件/Core/Zero API/Xray 兼容矩阵文档 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:F-mobile, repo:edge-agent |
| [#59](https://github.com/shipyard-products/xconnect-edge-agent/issues/59) | [E-1] 设计：regionpool registry 迁到控制面 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:E-regionpool, repo:edge-agent |
| [#60](https://github.com/shipyard-products/xconnect-edge-agent/issues/60) | [E-2] 设计：区域入口放在 DNS/LB 层，≥2 个节点，客户端直连 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:E-regionpool, repo:edge-agent |
| [#61](https://github.com/shipyard-products/xconnect-edge-agent/issues/61) | [E-3] 设计：Zero gateway 高可用 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, track:E-regionpool, repo:edge-agent |
| [#62](https://github.com/shipyard-products/xconnect-edge-agent/issues/62) | [DEC-1] One 的 7417a57（accept formal Zero enrollment metadata）是否合并 | 2026-09-18 | 2026-09-18 | 已完成 | decision |
| [#63](https://github.com/shipyard-products/xconnect-edge-agent/issues/63) | [DEC-2] 网络归属与面板登录账号不一致时如何修正 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | decision |
| [#64](https://github.com/shipyard-products/xconnect-edge-agent/issues/64) | [DEC-3] gateway 配置 v2 的协商方式 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | decision |
| [#65](https://github.com/shipyard-products/xconnect-edge-agent/issues/65) | [DEC-4] wip/multicall-prototype 是否推送到远端 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | decision |
| [#66](https://github.com/shipyard-products/xconnect-edge-agent/issues/66) | [DEC-5] XConnect-Gateway 的 LICENSE | 2026-09-18 | 2026-12-31 | 年度归档关闭 | decision |
| [#67](https://github.com/shipyard-products/xconnect-edge-agent/issues/67) | [DEC-6] UAT 的 enable_migration 策略 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | decision |
| [#68](https://github.com/shipyard-products/xconnect-edge-agent/issues/68) | [DEC-7] 移动端数据面选型与凭据存储机制（回答 XConnect-One#5 评估项 3） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | decision |
| [#69](https://github.com/shipyard-products/xconnect-edge-agent/issues/69) | [DEC-8] 配置更新时允许的隧道中断上限 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | decision |
| [#70](https://github.com/shipyard-products/xconnect-edge-agent/issues/70) | [DEC-9] Zero 与 proxy 同时开启的策略和网段冲突处理 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | decision |
| [#71](https://github.com/shipyard-products/xconnect-edge-agent/issues/71) | [DEC-10] 首版的邀请入口 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | decision |
| [#72](https://github.com/shipyard-products/xconnect-edge-agent/issues/72) | [DEC-11] 是否需要 gomobile 产物（F5） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | decision |
| [#73](https://github.com/shipyard-products/xconnect-edge-agent/issues/73) | [DEC-12] UAT 集成测试的邀请与测试账号 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | decision |
| [#74](https://github.com/shipyard-products/xconnect-edge-agent/issues/74) | [DEC-13] gitops 新文件命名（已确认） | 2026-09-18 | 2026-09-18 | 已完成 | decision |
| [#75](https://github.com/shipyard-products/xconnect-edge-agent/issues/75) | [INF-8] Zero overlay 数据面实测：observability(One) ↔ tw-xconnect(Gateway) ping/L4/L7 | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, infra, track:A-ack, repo:ops |
| [#76](https://github.com/shipyard-products/xconnect-edge-agent/issues/76) | [INF-9] macOS 本机加入 net_uat 并实测到 tw-xconnect 的连通性（桌面对照组，供 I-20 移动端评估参照） | 2026-09-18 | 2026-12-31 | 年度归档关闭 | agent-task, blocked, track:F-mobile, repo:ops |
| [#88](https://github.com/shipyard-products/xconnect-edge-agent/issues/88) | [MESH-08][P1] 统一 Gateway／One 注册绑定、能力与真实状态上报 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#89](https://github.com/shipyard-products/xconnect-edge-agent/issues/89) | [MESH-21][P3] 汇总路径可观察性与 Zero／App 诊断契约 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#127](https://github.com/shipyard-products/xconnect-edge-agent/issues/127) | custom 节点可选允许白名单内 Free 用户（默认关闭） | 2026-11-02 | 2026-11-02 | 已完成 | - |
| [#130](https://github.com/shipyard-products/xconnect-edge-agent/issues/130) | Virtual nodes: isolated identities, runtimes and reliable per-node billing | 2026-11-02 | 2026-12-31 | 年度归档关闭 | - |
| [#132](https://github.com/shipyard-products/xconnect-edge-agent/issues/132) | 公开节点支持套餐准入与指定邮箱的并集授权 | 2026-11-02 | 2026-11-02 | 已完成 | - |
| [#141](https://github.com/shipyard-products/xconnect-edge-agent/issues/141) | 允许节点 Free 准入开关组合资源等级并保持白名单优先 | 2026-11-03 | 2026-12-31 | 年度归档关闭 | - |
| [#150](https://github.com/shipyard-products/xconnect-edge-agent/issues/150) | XConnect Agent 配置收敛与 Free 临时白名单 | 2026-11-06 | 2026-12-31 | 年度归档关闭 | - |
| [#152](https://github.com/shipyard-products/xconnect-edge-agent/issues/152) | 验证 Free 临时授权的零 schema 持久化路径 | 2026-11-06 | 2026-12-31 | 年度归档关闭 | - |
| [#161](https://github.com/shipyard-products/xconnect-edge-agent/issues/161) | [ZERO-AGENT][P0] xconnect-edge-agent Gateway 控制面同步与数据面遥测上报 | 2026-11-18 | 2026-11-18 | 已完成 | - |
| [#177](https://github.com/shipyard-products/xconnect-edge-agent/issues/177) | 周度静态分析与技术债巡检 — shipyard-products/xconnect-edge-agent (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xconnect-edge-agent] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/xconnect-gateway`（7 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#9](https://github.com/shipyard-products/xconnect-gateway/issues/9) | feat: machine-readable Gateway readiness for One onboarding | 2026-09-09 | 2026-12-31 | 年度归档关闭 | - |
| [#20](https://github.com/shipyard-products/xconnect-gateway/issues/20) | [MESH-01][P0] 验证 WireGuard over VLESS 双向 relay 承载并定稿会话协议 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#21](https://github.com/shipyard-products/xconnect-gateway/issues/21) | [MESH-05][P1] 实现认证会话与 One↔One 透明加密包 relay | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#22](https://github.com/shipyard-products/xconnect-gateway/issues/22) | [MESH-06][P1] 实现 relay 准入、队列限流、撤销与真实健康 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#23](https://github.com/shipyard-products/xconnect-gateway/issues/23) | [MESH-18][P5] 实现 VLESS Gateway 联邦与最多两跳中继 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#27](https://github.com/shipyard-products/xconnect-gateway/issues/27) | [ZERO-GW][P0] XConnect-Gateway 纯数据面化改造与本地非敏感遥测导出 | 2026-11-18 | 2026-11-18 | 已完成 | - |
| [#37](https://github.com/shipyard-products/xconnect-gateway/issues/37) | 周度静态分析与技术债巡检 — shipyard-products/xconnect-gateway (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xconnect-gateway] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/xconnect-one`（19 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#1](https://github.com/shipyard-products/xconnect-one/issues/1) | [P0] XConnect Zero + Gateway + Linux One 首期闭环 | 2026-09-07 | 2026-12-31 | 年度归档关闭 | - |
| [#2](https://github.com/shipyard-products/xconnect-one/issues/2) | [P1] Linux One CLI 完成加入、同步、续期、撤销首期闭环 | 2026-09-07 | 2026-12-31 | 年度归档关闭 | - |
| [#3](https://github.com/shipyard-products/xconnect-one/issues/3) | [P2] 独立 Windows controlled-client CLI | 2026-09-07 | 2026-12-31 | 年度归档关闭 | - |
| [#4](https://github.com/shipyard-products/xconnect-one/issues/4) | [P2] 独立 macOS controlled-client CLI | 2026-09-07 | 2026-12-31 | 年度归档关闭 | - |
| [#5](https://github.com/shipyard-products/xconnect-one/issues/5) | [P2] 评估 Android/iOS One Core 与移动端承载方式 | 2026-09-07 | 2026-12-31 | 年度归档关闭 | - |
| [#22](https://github.com/shipyard-products/xconnect-one/issues/22) | epic: one-command Gateway onboarding with managed runtimes | 2026-09-09 | 2026-12-31 | 年度归档关闭 | - |
| [#23](https://github.com/shipyard-products/xconnect-one/issues/23) | feat: Linux managed runtime bootstrap for Gateway join | 2026-09-09 | 2026-09-09 | 已完成 | - |
| [#24](https://github.com/shipyard-products/xconnect-one/issues/24) | feat: macOS One runtime adapter and local Gateway join | 2026-09-09 | 2026-09-09 | 已完成 | - |
| [#25](https://github.com/shipyard-products/xconnect-one/issues/25) | feat: Windows One runtime adapter and Gateway join | 2026-09-09 | 2026-09-09 | 已完成 | - |
| [#43](https://github.com/shipyard-products/xconnect-one/issues/43) | [MESH-03][P1] 实现多 peer 配置与各平台 WireGuard 增量应用 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#44](https://github.com/shipyard-products/xconnect-one/issues/44) | [MESH-04][P1] 实现稳定入口与 VLESS relay 路径管理器 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#45](https://github.com/shipyard-products/xconnect-one/issues/45) | [MESH-07][P1] 实现解密后 ACL 执行与 peer 撤销 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#46](https://github.com/shipyard-products/xconnect-one/issues/46) | [MESH-10][P2] 实现授权 LAN 候选交换、mDNS 补充与认证 UDP 直连 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#47](https://github.com/shipyard-products/xconnect-one/issues/47) | [MESH-11][P2] 实现 LAN／relay 自动切换、防抖与网络变化恢复 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#48](https://github.com/shipyard-products/xconnect-one/issues/48) | [MESH-14][P3] 实现按 peer 的多 Gateway 协商与完整路径选路 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#49](https://github.com/shipyard-products/xconnect-one/issues/49) | [MESH-16][P4] 实现 IPv6／STUN／ICE 公网直连与 NAT 打洞 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#50](https://github.com/shipyard-products/xconnect-one/issues/50) | [MESH-19][P5] 实现单／双 relay 候选探测和跨地域自适应 | 2026-10-03 | 2026-12-31 | 年度归档关闭 | - |
| [#54](https://github.com/shipyard-products/xconnect-one/issues/54) | [ZERO-ONE][P0] XConnect-One 统一登录 (CLI/Web)、Gateway 选点与 SignedConfig v2 入网 | 2026-11-18 | 2026-11-18 | 已完成 | - |
| [#90](https://github.com/shipyard-products/xconnect-one/issues/90) | 周度静态分析与技术债巡检 — shipyard-products/xconnect-one (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xconnect-one] [rolling-audit] | 2026-12-25 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/xconnect-proxy`（2 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#1](https://github.com/shipyard-products/xconnect-proxy/issues/1) | feat(control-plane): stabilize xray traffic snapshot and metric contract for billing v1 | 2026-04-09 | 2026-12-31 | 年度归档关闭 | - |
| [#27](https://github.com/shipyard-products/xconnect-proxy/issues/27) | 周度静态分析与技术债巡检 — shipyard-products/xconnect-proxy (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xconnect-proxy] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/xworkmate-app`（31 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#2](https://github.com/shipyard-products/xworkmate-app/issues/2) | Bug: 本地 openclaw gateway 执行远程任务时报 ACP_HTTP_404 / unexpected content type | 2026-04-06 | 2026-06-28 | 历史已关闭(not_planned) | - |
| [#3](https://github.com/shipyard-products/xworkmate-app/issues/3) | 对话模式下无法选择 Auto 或单机智能体模式 | 2026-04-06 | 2026-04-06 | 已完成 | - |
| [#4](https://github.com/shipyard-products/xworkmate-app/issues/4) | Fix local OpenClaw task send failure from unsupported chat.send metadata | 2026-04-06 | 2026-04-06 | 已完成 | - |
| [#7](https://github.com/shipyard-products/xworkmate-app/issues/7) | GoTaskService single-agent Codex run fails with unsupported custom provider | 2026-04-06 | 2026-06-28 | 历史已关闭(not_planned) | - |
| [#213](https://github.com/shipyard-products/xworkmate-app/issues/213) | [Design Review] AI Workspace Work Management and built-in learning loop | 2026-07-28 | 2026-12-31 | 年度归档关闭 | documentation, enhancement |
| [#214](https://github.com/shipyard-products/xworkmate-app/issues/214) | [Design Review] Connector foundation and Connector Center | 2026-07-28 | 2026-12-31 | 年度归档关闭 | documentation, enhancement |
| [#215](https://github.com/shipyard-products/xworkmate-app/issues/215) | [Design Review] GitHub Issues read-only connector | 2026-07-28 | 2026-12-31 | 年度归档关闭 | documentation, enhancement |
| [#216](https://github.com/shipyard-products/xworkmate-app/issues/216) | [Design Review] Open-source Browser Use connector | 2026-07-28 | 2026-12-31 | 年度归档关闭 | documentation, enhancement |
| [#217](https://github.com/shipyard-products/xworkmate-app/issues/217) | [Design Review] Open-source Local Computer Use connector | 2026-07-28 | 2026-12-31 | 年度归档关闭 | documentation, enhancement |
| [#276](https://github.com/shipyard-products/xworkmate-app/issues/276) | [W0] 环境核实：网关可达性、live 模型目录、别名与强度能力、线上版本 | 2026-10-12 | 2026-12-31 | 年度归档关闭 | enhancement, phase:W, repo:ai-aggregato-Gateway |
| [#277](https://github.com/shipyard-products/xworkmate-app/issues/277) | [W1] qmd feat/memory-tiers 推送合并，并在 AI 桌面 OS 上常驻 :8181 | 2026-10-12 | 2026-12-31 | 年度归档关闭 | enhancement, phase:W, repo:qmd, repo:gitops |
| [#278](https://github.com/shipyard-products/xworkmate-app/issues/278) | [W2] 角色策略 schema v0.4：level / gateway_alias / effort_map / data_class_allow + 校验器 | 2026-10-12 | 2026-12-31 | 年度归档关闭 | enhancement, phase:W, repo:xworkmate-bridge |
| [#279](https://github.com/shipyard-products/xworkmate-app/issues/279) | [W3] 用 live 目录补证据并填 gateway_model_id；决定 Opus 5.5 替补 | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:W, repo:gitops |
| [#280](https://github.com/shipyard-products/xworkmate-app/issues/280) | [W4] 生成器 policy-gen：一份策略生成各工具配置 | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:W, repo:xworkmate-bridge, repo:gitops |
| [#281](https://github.com/shipyard-products/xworkmate-app/issues/281) | [W5] 网关别名 role-l0…l5（New API 渠道模型映射） | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:W, repo:ai-aggregato-Gateway |
| [#282](https://github.com/shipyard-products/xworkmate-app/issues/282) | [W6] 启用 Chat（L0）和 Worker（L1，执行器 dsh） | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:W, repo:gitops |
| [#283](https://github.com/shipyard-products/xworkmate-app/issues/283) | [W7] 启用 Architect（L3）：执行器改为 opencode-acp 只读或 Codex | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:W, repo:xworkmate-bridge, repo:gitops |
| [#284](https://github.com/shipyard-products/xworkmate-app/issues/284) | [W8] Researcher（L4）：Grok 渠道验收或可用检索执行器 | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:W, repo:xworkmate-bridge, repo:ai-aggregato-Gateway |
| [#285](https://github.com/shipyard-products/xworkmate-app/issues/285) | [W9] xworkmate-app：A6 持久化、A7 L 编号标签、A8 模式默认角色、A9 花费显示 | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:W, repo:xworkmate-app |
| [#286](https://github.com/shipyard-products/xworkmate-app/issues/286) | [W10] 决策 webhook、迁移 006、New API 消费日志 ETL、周报视图 | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:W, repo:xworkmate-bridge, repo:session-center |
| [#287](https://github.com/shipyard-products/xworkmate-app/issues/287) | [W11] 五个工具的记忆接入模板与会话采集器 | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:W, repo:qmd |
| [#288](https://github.com/shipyard-products/xworkmate-app/issues/288) | [W12] DeepSeek V4.1 Flash 晋升评估 | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:W, repo:ai-aggregato-Gateway, repo:gitops |
| [#289](https://github.com/shipyard-products/xworkmate-app/issues/289) | [MEM-P3] 三级记忆 迁移余项：aax-import 与 sc 兼容别名 | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:MEM, repo:box-ops |
| [#290](https://github.com/shipyard-products/xworkmate-app/issues/290) | [MEM-P4] 三级记忆 L3 Drive 冷层：文件夹、例程胶水、历史补传 | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:MEM, repo:box-ops |
| [#291](https://github.com/shipyard-products/xworkmate-app/issues/291) | [MEM-P6] 三级记忆 6.4：经 bridge 透传 mem_search | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:MEM, repo:qmd, repo:xworkmate-bridge, repo:box-ops |
| [#292](https://github.com/shipyard-products/xworkmate-app/issues/292) | [MEM-P7] 三级记忆 夜间整理接入例程：数据源适配 + 发帖例程改读 mem | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:MEM, repo:box-ops |
| [#293](https://github.com/shipyard-products/xworkmate-app/issues/293) | [MEM-P8] 三级记忆 加固、观测与文档 | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:MEM, repo:qmd, repo:box-ops |
| [#294](https://github.com/shipyard-products/xworkmate-app/issues/294) | [MEM-P9] 三级记忆 Home-Lab 部署 | 2026-10-12 | 2026-12-31 | 年度归档关闭 | enhancement, phase:MEM, repo:box-ops |
| [#295](https://github.com/shipyard-products/xworkmate-app/issues/295) | [MEM-P10] 三级记忆 可选收敛：X-Memory-Hub / rag-server / pgmq | 2026-10-12 | 2026-12-30 | 历史已关闭(not_planned) | enhancement, phase:MEM, repo:qmd |
| [#305](https://github.com/shipyard-products/xworkmate-app/issues/305) | [MEM-APP] App 只读同步 QMD 聚合的 Code Agent 任务会话（UI 不变） | 2026-10-22 | 2026-10-22 | 已完成 | - |
| [#341](https://github.com/shipyard-products/xworkmate-app/issues/341) | 周度静态分析与技术债巡检 — shipyard-products/xworkmate-app (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xworkmate-app] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/xworkmate-bridge`（5 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#35](https://github.com/shipyard-products/xworkmate-bridge/issues/35) | [Epic] Local agent history archival and five-client incremental sync | 2026-10-23 | 2026-12-31 | 年度归档关闭 | - |
| [#36](https://github.com/shipyard-products/xworkmate-bridge/issues/36) | [H2] Restore native collector repository resolution in local QMD image | 2026-10-23 | 2026-12-31 | 年度归档关闭 | - |
| [#37](https://github.com/shipyard-products/xworkmate-bridge/issues/37) | [H3] Implement OpenCode v2 and Grok report adapters with real fixtures | 2026-10-23 | 2026-12-31 | 年度归档关闭 | - |
| [#38](https://github.com/shipyard-products/xworkmate-bridge/issues/38) | [H5] Expose archived session references in Bridge catalog and verify App history | 2026-10-23 | 2026-12-31 | 年度归档关闭 | - |
| [#45](https://github.com/shipyard-products/xworkmate-bridge/issues/45) | 周度静态分析与技术债巡检 — shipyard-products/xworkmate-bridge (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xworkmate-bridge] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/xworkmate-profile-bridge`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#4](https://github.com/shipyard-products/xworkmate-profile-bridge/issues/4) | 周度静态分析与技术债巡检 — shipyard-products/xworkmate-profile-bridge (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xworkmate-profile-bridge] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/xworkmate-remote-desktop`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#13](https://github.com/shipyard-products/xworkmate-remote-desktop/issues/13) | 周度静态分析与技术债巡检 — shipyard-products/xworkmate-remote-desktop (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xworkmate-remote-desktop] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/xworkspace-console`（1 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#4](https://github.com/shipyard-products/xworkspace-console/issues/4) | 周度静态分析与技术债巡检 — shipyard-products/xworkspace-console (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xworkspace-console] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

#### `shipyard-products/xworkspace-core-skills`（2 条）

| #编号 | 标题 | 创建日期 | 关闭日期 | 最终分类 | 标签 |
| --- | --- | --- | --- | --- | --- |
| [#68](https://github.com/shipyard-products/xworkspace-core-skills/issues/68) | 建立并验证实用型开发规范 skills | 2026-11-13 | 2026-11-13 | 已完成 | - |
| [#89](https://github.com/shipyard-products/xworkspace-core-skills/issues/89) | 周度静态分析与技术债巡检 — shipyard-products/xworkspace-core-skills (滚动趋势汇总 / 最新: 2026-W53) [shipyard-products/xworkspace-core-skills] [rolling-audit] | 2026-12-23 | - | 周期性巡检(保持开启) | tech-debt-audit |

## 六、本次批量归档关闭与周期性巡检恢复核验记录

- **执行日期**：`2026-12-31`
- **批量归档关闭**：最初关闭全部 **325** 条活跃仓库 2026 Open Issues（`--reason "not planned" --comment "2026 年度统一归档关闭"`），成功 325/325，失败 0。
- **周期性巡检恢复开启**：按确认，将 **64** 条 `周度静态分析与技术债巡检`（`tech-debt-audit` / `[rolling-audit]`）恢复开启（评论：「恢复开启：周度静态分析与技术债巡检为周期性滚动巡检 Issue，不随 2026 年度归档关闭」），成功 **64/64**，失败 0。
- **最终 GitHub Search API 复核**：
  - `shipyard-kit`：活跃仓库 Open 2026 = **6**（全部为周期性巡检，非巡检 = **0**），已归档仓库只读 = **0**
  - `shipyard-platform`：活跃仓库 Open 2026 = **23**（全部为周期性巡检，非巡检 = **0**），已归档仓库只读 = **1**（`shipyard-platform/docs#17`）
  - `shipyard-products`：活跃仓库 Open 2026 = **35**（全部为周期性巡检，非巡检 = **0**），已归档仓库只读 = **14**（`shipyard-products/xconnect-docs`）
  - **合计**：活跃仓库剩余非巡检 2026 Open Issue = **0**；周期性巡检保持开启 = **64**；已归档仓库只读保留 = **15**。
- **保留未动范围**：`shipyard-products/isobuilder#1`（创建于 `2023-09-21`）非 2026 年度 Issue，维持 Open 原状。
