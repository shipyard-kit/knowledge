---
title: 场景白皮书（growth）目录与 xworkmate-dsh-distro 文档索引
description: 汇总 docs/xworkmate/dsh-distro 核心架构文档、12 套 AgentTeams 场景模板总览及站内技术白皮书索引。
entity: xworkmate
doc_type: reference
lang: zh
slug: xworkmate-dsh-distro-scenario-growth-readme
status: published
updated: 2026-12-30
author: 潘海涛
tags:
- xworkmate
- agent-teams
- growth
- index
- documentation
---

# 场景白皮书（growth）目录 & `xworkmate-dsh-distro` 文档索引

本索引汇总 `docs/xworkmate/dsh-distro/` 下的核心技术文档，并与主场景白皮书 [官网增长、SEO/GEO 与投放交付闭环（web-growth-seo-ads-loop）](web-growth-seo-ads-loop.md) 双向关联。全部 **12 套精选场景模板**（含第 12 套 `chaos-mesh-resilience-drill`）单源制品位于 [`shipyard-kit/dsh-workspace-templates`](https://github.com/shipyard-kit/dsh-workspace-templates)。

---

## 一、本目录文档（`agent-teams-scenarios/growth/`）

| 文档 | 类型 | 标题 / 说明 |
| :--- | :--- | :--- |
| [README.md](README.md) | 目录索引 | 场景白皮书（growth）目录与 `xworkmate-dsh-distro` 文档索引（本文件） |
| [web-growth-seo-ads-loop.md](web-growth-seo-ads-loop.md) | 场景白皮书 | 官网增长、SEO/GEO 与投放交付闭环（含 Web Agent Readiness 4 层 21 项 Checklist） |

---

## 二、XWorkmate DSH `0.4.0-rc.1` 发行版核心架构文档（6 篇）

| 序号 | 文档 | 标题 |
| :--- | :--- | :--- |
| 0 | [README.md](../../README.md) | XWorkmate（开箱即用的 DeepSeek Harness 发行版）架构总览与文档索引 |
| 1 | [01-architecture-and-thin-shell.md](../../01-architecture-and-thin-shell.md) | XWorkmate DSH 发行版：Flutter 薄壳、嵌入式运行时与启动器架构 |
| 2 | [02-plugin-ecosystem-and-mirror-matrix.md](../../02-plugin-ecosystem-and-mirror-matrix.md) | XWorkmate DSH 发行版：双形态插件矩阵、LiteLLM 资源中心与 GitHub 仓库索引 |
| 3 | [03-ui-ux-brand-and-slot-architecture.md](../../03-ui-ux-brand-and-slot-architecture.md) | XWorkmate DSH 发行版：品牌视觉、插槽体系与 UI/交互设计规范 |
| 4 | [04-auth-security-and-remote-services.md](../../04-auth-security-and-remote-services.md) | XWorkmate DSH 发行版：统一认证、安全红线与三大独立远端服务契约 |
| 5 | [05-build-verification-and-troubleshooting.md](../../05-build-verification-and-troubleshooting.md) | XWorkmate DSH 发行版：构建打包、自动化验收与排障实战手册 |

---

## 三、AgentTeams 12 大场景模板索引

| 分类 | 场景 ID | 站内白皮书 | SSOT 模板仓库 |
| :--- | :--- | :--- | :--- |
| `sre` | `sre-closed-loop` | [观测驱动 SRE 自动闭环](../sre/sre-closed-loop.md) | [templates/sre-closed-loop](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/sre-closed-loop) |
| `automation` | `daily-briefing-cron` | [每日值守巡检 & 晨报生成](../automation/daily-briefing-cron.md) | [templates/daily-briefing-cron](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/daily-briefing-cron) |
| `engineering` | `multi-repo-pr-review` | [多仓 PR 联合评审 & 安全门禁](../engineering/multi-repo-pr-review.md) | [templates/multi-repo-pr-review](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/multi-repo-pr-review) |
| `content` | `indie-content-factory` | [技术内容多端创作工厂](../content/indie-content-factory.md) | [templates/indie-content-factory](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/indie-content-factory) |
| `data` | `data-reconciliation-clean` | [多格式文件清洗 & 账单/日志对账](../data/data-reconciliation-clean.md) | [templates/data-reconciliation-clean](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/data-reconciliation-clean) |
| `research` | `ecosystem-competitor-research` | [竞品与开源生态深度调研](../research/ecosystem-competitor-research.md) | [templates/ecosystem-competitor-research](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/ecosystem-competitor-research) |
| `engineering` | `multi-platform-release-loop` | [五端协同构建 & 合规发版闭环](../engineering/multi-platform-release-loop.md) | [templates/multi-platform-release-loop](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/multi-platform-release-loop) |
| `finops` | `finops-cost-governance` | [FinOps 多云成本归因与协作闭环](../finops/finops-cost-governance.md) | [templates/finops-cost-governance](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/finops-cost-governance) |
| `growth` | `web-growth-seo-ads-loop` | [官网增长、SEO/GEO 与投放交付闭环](web-growth-seo-ads-loop.md) | [templates/web-growth-seo-ads-loop](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/web-growth-seo-ads-loop) |
| `engineering` | `static-analysis-arch-governance` | [静态分析、代码质量与架构约束治理闭环](../engineering/static-analysis-arch-governance.md) | [templates/static-analysis-arch-governance](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/static-analysis-arch-governance) |
| `data` | `pg-dba-audit-optimization` | [开源 PG DBA 工具矩阵审计与优化](../data/pg-dba-audit-optimization.md) | [templates/pg-dba-audit-optimization](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/pg-dba-audit-optimization) |
| `sre` | `chaos-mesh-resilience-drill` | 见 SSOT 模板仓库 | [templates/chaos-mesh-resilience-drill](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/chaos-mesh-resilience-drill) |
