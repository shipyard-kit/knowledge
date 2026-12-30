---
title: XWorkmate AgentTeams 12 大通用场景模板目录与开源依赖治理总览
description: 定义 XWorkmate v1.2.9（DSH 0.4.0-rc.1）12 套精选 AgentTeams 场景模板、单源仓库 shipyard-kit/dsh-workspace-templates（无损 JSON/YAML/MD 导入导出与 dsh-isolated-workspaces 自动预置模板 12）、7 维配置模型与开源免费优先治理红线。
entity: xworkmate
doc_type: reference
lang: zh
slug: xworkmate-dsh-distro-agent-teams-scenarios-readme
status: published
updated: 2026-12-30
author: 潘海涛
tags:
- xworkmate
- deepseek-harness
- agent-teams
- dsh-workspace-templates
- scenario-catalog
- growth
- open-source
---

# XWorkmate AgentTeams 12 大通用场景模板目录与开源依赖治理总览

> [!NOTE]
> 本文档定义 **XWorkmate `v1.2.9`（`@deepseek-ai/dsh@0.4.0-rc.1`）** 中 **Bot 团队（AgentTeams）** 的 **12 套精选场景模板**目录、单源仓库契约与开源免费优先依赖治理红线。
> 所有模板统一以 [`https://github.com/shipyard-kit/dsh-workspace-templates`](https://github.com/shipyard-kit/dsh-workspace-templates) 为 **Single Source of Truth（SSOT）**，支持无损 **JSON / YAML / Markdown** 导入与导出，自动预置进 `dsh-isolated-workspaces`（**`模板 12`**），并支持从 Bot 团队一键实例化为隔离工作空间。

---

## 一、目录定位与分类架构

| 分类 ID (`category`) | 中文标签 | 英文标签 | 核心职责边界 |
| :--- | :--- | :--- | :--- |
| `sre` | SRE 闭环 | `SRE Ops` | 可观测性告警驱动的根因定位、Chaos Mesh 混沌演练、修复 PR 与发布后回归闭环 |
| `finops` | FinOps 成本 | `FinOps` | 多云与本地资源盘点、OpenCost 归因与安全生命周期治理 |
| `automation` | 定时巡检 | `Automation` | 每日值守巡检、巡检晨报与定时只读聚合推送 |
| `engineering` | 工程协同 | `Engineering` | 多仓 PR 联合评审、安全门禁、五端构建合规发版与静态分析架构治理 |
| `content` | 技术创作 | `Content` | 选题、大纲、配图与多平台技术内容创作工厂 |
| `data` | 数据对账 | `Data` | 多格式异构文件清洗、账单/日志对账与开源 PG DBA 审计优化 |
| `research` | 生态调研 | `Research` | 竞品架构、开源协议与生态情报深度对比调研 |
| `growth` | 官网增长 | `Growth & Web` | 多域 SEO/AEO/GEO 与 AI Bot 策略、官网产品设计、付费广告合规归因与灰度上线闭环 |

---

## 二、12 套精选 AgentTeams 场景模板总表

全部 12 套模板均已在 [`shipyard-kit/dsh-workspace-templates/catalog.json`](https://github.com/shipyard-kit/dsh-workspace-templates/blob/main/catalog.json) 发布并附带 SHA-256 校验摘要，自动预置进 `dsh-isolated-workspaces` 作为 **`模板 12`**：

| # | Scenario ID | 分类 | 角色数 / 人工闸门 | 中文标题 / 英文标题 | 单源模板 & 站内白皮书 |
| :-: | :--- | :--- | :---: | :--- | :--- |
| 1 | `sre-closed-loop` | `sre` | 4 / `hasHumanGate: true` | 观测驱动 SRE 自动闭环 / Observability-Driven SRE Closed-Loop | [白皮书](sre/sre-closed-loop.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/sre-closed-loop) |
| 2 | `daily-briefing-cron` | `automation` | 3 / `false` | 每日值守巡检 & 晨报生成 / Daily Ops Inspection & Briefing | [白皮书](automation/daily-briefing-cron.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/daily-briefing-cron) |
| 3 | `multi-repo-pr-review` | `engineering` | 4 / `hasHumanGate: true` | 多仓 PR 联合评审 & 安全门禁 / Multi-Repo PR Review & Security Gate | [白皮书](engineering/multi-repo-pr-review.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/multi-repo-pr-review) |
| 4 | `indie-content-factory` | `content` | 4 / `hasHumanGate: true` | 技术内容多端创作工厂 / Multi-Channel Tech Content Factory | [白皮书](content/indie-content-factory.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/indie-content-factory) |
| 5 | `data-reconciliation-clean` | `data` | 3 / `false` | 多格式文件清洗 & 账单/日志对账 / Multi-Format File Cleaning & Reconciliation | [白皮书](data/data-reconciliation-clean.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/data-reconciliation-clean) |
| 6 | `ecosystem-competitor-research` | `research` | 3 / `false` | 竞品与开源生态深度调研 / Competitor & Ecosystem Deep Research | [白皮书](research/ecosystem-competitor-research.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/ecosystem-competitor-research) |
| 7 | `multi-platform-release-loop` | `engineering` | 4 / `hasHumanGate: true` | 五端协同构建 & 合规发版闭环 / 5-Platform Build, Test & Release Loop | [白皮书](engineering/multi-platform-release-loop.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/multi-platform-release-loop) |
| 8 | `finops-cost-governance` | `finops` | 4 / `hasHumanGate: true` | FinOps 多云成本归因与协作闭环 / FinOps Multi-Cloud Cost Attribution & Agent Loop | [白皮书](finops/finops-cost-governance.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/finops-cost-governance) |
| 9 | `web-growth-seo-ads-loop` | `growth` | 4 / `hasHumanGate: true` | 官网增长、SEO/GEO 与投放交付闭环 / Web Growth, SEO/GEO & Ad-Ready Delivery Loop | [白皮书](growth/web-growth-seo-ads-loop.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/web-growth-seo-ads-loop) |
| 10 | `static-analysis-arch-governance` | `engineering` | 4 / `hasHumanGate: true` | 静态分析、代码质量与架构约束治理闭环 / Static Analysis, Code Quality & Architecture Governance Loop | [白皮书](engineering/static-analysis-arch-governance.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/static-analysis-arch-governance) |
| 11 | `pg-dba-audit-optimization` | `data` | 4 / `hasHumanGate: true` | 开源 PG DBA 工具矩阵审计与优化 / Open-Source PG DBA Audit & Optimization | [白皮书](data/pg-dba-audit-optimization.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/pg-dba-audit-optimization) |
| 12 | `chaos-mesh-resilience-drill` | `sre` | 4 / `hasHumanGate: true` | Chaos Mesh 混沌工程与韧性自愈闭环 / Chaos Mesh Resilience & Fault Injection Loop | [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/chaos-mesh-resilience-drill) |

> [!TIP]
> 在 **Bot 团队** 面板选中任意模板即可通过 **一键创建隔离工作空间** 直接在 `dsh-isolated-workspaces` 中落地独立项目空间，自动携带角色、推荐插件白名单、`allowedSkills` 与隔离策略，绝不复制私有凭据或历史对话。

---

## 三、7 维场景配置模型与安全闸门

1. **知识库（`knowledgeBases`）**：关联 `shared` 规范手册与 `local` `/deja` 历史记忆库。
2. **自动化任务（`automations`）**：区分 `read-only` 定时只读巡检与 `human-gated` 人工触发执行。
3. **任务接入（`taskIngestions`）**：统一描述 `alert`、`mention`、`webhook`、`poll` 与 `manual` 触发源。
4. **Skills（`allowedSkills` / `requiredSkills`）**：按角色流程加载可验证、有明确开源许可证的工程与运营技能包。
5. **MCP 服务（`mcpServices`）**：声明本地免密与远端可降级 MCP 端点及只读边界（生产侧推荐统一经 `dsh-litellm-panel` 授权）。
6. **消息通道（`messageChannels`）**：默认以 XWorkmate `dsh` 会话为主线程，可选挂载 `dsh-slack` 作为审批通知与审计轨迹镜像。
7. **协作拓扑（`collaboration`）**：强制线程隔离、`@mention` 定向唤醒、有限接力深度，以及对高风险写操作启用 **`hasHumanGate: true` 人工审批闸门**。

---

## 四、开源免费优先的依赖治理分级（Tier 1–3 + 合规红线）

| 分级 | 标记策略 | 准入与许可证要求 | 运行与降级规则 |
| :--- | :--- | :--- | :--- |
| **Tier 1 · 核心默认必选** | `required: true` | **100% 开源（MIT / Apache-2.0）** 且支持本地免费运行，无第三方 SaaS 付费门槛。 | 随 XWorkmate 发行版内置或支持 `npx` 本地拉起，离线/无商业账号环境下必须完整支撑主闭环跑通。 |
| **Tier 2 · 开源外壳 + Freemium MCP** | `required: false` | 插件外壳为 **MIT / Apache-2.0**；远端 MCP 服务端提供免费层级。 | 遇到配额超限或未登录时自动降级为本地只读探测，绝不阻塞主流程。 |
| **Tier 3 · 开源外壳 + 商业订阅后端** | `required: false` | 插件外壳开源，远端数据源依赖商业付费订阅。 | 仅作为可选扩展暴露，严禁设为默认必填项。 |
| **合规剔除红线** | **禁止写入** | 闭源 `Proprietary` 插件、单厂商锁死能力，以及违背 **No-Anthropic** 合规基线的组件（Cloud-Web 与 Headless Worker 严禁启用 Claude Code CLI）。 | 统一替换为同等开源免费合规能力。 |

---

## 五、子目录组织规范

产品文档目录仅维护纯净的技术场景白皮书（不再存放社媒草稿）：

```text
agent-teams-scenarios/
├── README.md                                  # 本文件：12 大场景模板总表、SSOT 仓库契约与治理规范
├── sre/
│   └── sre-closed-loop.md                     # #1 白皮书：观测驱动 SRE 自动闭环
├── automation/
│   └── daily-briefing-cron.md                 # #2 白皮书：每日值守巡检 & 晨报生成
├── engineering/
│   ├── multi-repo-pr-review.md                # #3 白皮书：多仓 PR 联合评审 & 安全门禁
│   ├── multi-platform-release-loop.md         # #7 白皮书：五端协同构建 & 合规发版闭环
│   └── static-analysis-arch-governance.md     # #10 白皮书：静态分析、代码质量与架构约束治理闭环
├── content/
│   └── indie-content-factory.md               # #4 白皮书：技术内容多端创作工厂
├── data/
│   ├── data-reconciliation-clean.md           # #5 白皮书：多格式文件清洗 & 账单/日志对账
│   └── pg-dba-audit-optimization.md             # #11 白皮书：开源 PG DBA 工具矩阵审计与优化闭环
├── research/
│   └── ecosystem-competitor-research.md       # #6 白皮书：竞品与开源生态深度调研
├── finops/
│   └── finops-cost-governance.md              # #8 白皮书：FinOps 多云成本归因与协作闭环
└── growth/
    ├── README.md                              # growth 目录与发行版文档索引
    └── web-growth-seo-ads-loop.md             # #9 白皮书：官网增长、SEO/GEO 与投放交付闭环
```

> 模板 #12 [`chaos-mesh-resilience-drill`](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/chaos-mesh-resilience-drill) 及全部 12 套模板的 `.scenario.json` / `.scenario.yaml` / `.scenario.md` 制品统一由 [`shipyard-kit/dsh-workspace-templates`](https://github.com/shipyard-kit/dsh-workspace-templates) 维护发布。
