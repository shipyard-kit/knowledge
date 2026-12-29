---
title: "XWorkmate AgentTeams Curated Scenario Catalog Plan and Open-Source Dependency Governance Overview"
description: Defines the 11 curated general scenario categories for XWorkmate Bot Teams (including the growth website-growth category and engineering static-analysis architecture governance), the 7-dimension scenario configuration model, and open-source/free-first governance guardrails for plugins and Skills.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-agent-teams-scenarios-readme
status: published
tags:
- xworkmate
- deepseek-harness
- agent-teams
- scenario-catalog
- growth
- open-source
---

# XWorkmate AgentTeams Curated Scenario Catalog Plan and Open-Source Dependency Governance Overview

> [!NOTE]
> This document defines the curated scenario catalog architecture, category expansion plan, 7-dimension scenario configuration contract, and **open-source/free-first** plugin and Skills dependency governance guardrails for **Bot Teams (AgentTeams)** in **XWorkmate (`xworkmate-dsh-distro`)**.
> It covers **11 curated general scenarios merged into code (including the 11th scenario under `data`: `pg-dba-audit-optimization`)**, along with the `growth` category (`web-growth-seo-ads-loop`) and the 10th scenario under `engineering` (`static-analysis-arch-governance`).

---

## 1. Catalog Positioning and Category Architecture

XWorkmate's Bot Teams catalog is driven by `CURATED_AGENT_TEAM_SCENARIOS` and `AGENT_TEAM_SCENARIO_CATEGORIES`, offering out-of-the-box engineering closed-loop templates for multi-agent collaboration.

Building on the 7 existing business categories (alongside view filters `all` and `pinned`), an 8th standalone category — **`growth` (Growth & Web)** — decouples multi-domain SEO/AEO/GEO governance, guided website redesign, multi-platform ad compliance and attribution tracking, and GitOps canary releases from pure technical content creation (`content`) and general code review (`engineering`):

| Category ID (`AgentTeamScenarioCategory`) | Chinese Label | English Label | Core Scope and Boundaries |
| :--- | :--- | :--- | :--- |
| `sre` | SRE 闭环 | `SRE Ops` | Observability-alert-driven root cause isolation, fix PRs, and post-release regression loops |
| `finops` | FinOps 成本 | `FinOps` | Multi-cloud and local resource inventory, OpenCost attribution, and safe lifecycle governance |
| `automation` | 定时巡检 | `Automation` | Daily on-call inspections, morning health briefings, and scheduled read-only rollups |
| `engineering` | 工程协同 | `Engineering` | Multi-repo joint PR review, security gates, multi-platform compliant releases, and static-analysis architecture governance |
| `content` | 技术创作 | `Content` | Topic planning, outlining, cover visuals, and multi-platform technical content factories |
| `data` | 数据对账 | `Data` | Multi-format heterogeneous file cleaning, billing/log reconciliation, and verification |
| `research` | 生态调研 | `Research` | Deep comparative research on competitor architectures, open-source licenses, and ecosystems |
| **`growth`** (merged) | **官网增长** | **`Growth & Web`** | **Multi-domain SEO/AEO/GEO and AI Bot policy, website product design, paid ads compliance/attribution, and canary rollout loops** |

---

## 2. Master Table of 11 Curated General Scenarios

| # | Scenario ID | Category (`category`) | Badge (`badge`) | Title (English / Chinese) | Status / Deliverables (Whitepaper · XHS · Cover · PDF) |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | `sre-closed-loop` | `sre` | `4-Bot Loop` | Observability-Driven SRE Closed-Loop (`观测驱动 SRE 自动闭环`) | Archived · [Whitepaper](sre/sre-closed-loop.md) · [XHS](sre/sre-closed-loop-xhs.md) · [Cover](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/sre-closed-loop-xhs-cover.png) · [PDF](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/sre-closed-loop-solution.pdf) |
| 2 | `daily-briefing-cron` | `automation` | `Daily Cron` | Daily Ops Inspection & Briefing (`每日值守巡检 & 晨报生成`) | Archived · [Whitepaper](automation/daily-briefing-cron.md) · [XHS](automation/daily-briefing-cron-xhs.md) · [Cover](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/daily-briefing-cron-xhs-cover.png) · [PDF](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/daily-briefing-cron-solution.pdf) |
| 3 | `multi-repo-pr-review` | `engineering` | `Multi-Repo PR` | Multi-Repo PR Review & Security Gate (`多仓 PR 联合评审 & 安全门禁`) | Archived · [Whitepaper](engineering/multi-repo-pr-review.md) · [XHS](engineering/multi-repo-pr-review-xhs.md) · [Cover](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/multi-repo-pr-review-xhs-cover.png) · [PDF](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/multi-repo-pr-review-solution.pdf) |
| 4 | `indie-content-factory` | `content` | `Content Factory` | Multi-Channel Tech Content Factory (`技术内容多端创作工厂`) | Archived · [Whitepaper](content/indie-content-factory.md) · [XHS](content/indie-content-factory-xhs.md) · [Cover](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/indie-content-factory-xhs-cover.png) · [PDF](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/indie-content-factory-solution.pdf) |
| 5 | `data-reconciliation-clean` | `data` | `Data Clean` | Multi-Format File Cleaning & Reconciliation (`多格式文件清洗 & 账单/日志对账`) | Archived · [Whitepaper](data/data-reconciliation-clean.md) · [XHS](data/data-reconciliation-clean-xhs.md) · [Cover](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/data-reconciliation-clean-xhs-cover.png) · [PDF](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/data-reconciliation-clean-solution.pdf) |
| 6 | `ecosystem-competitor-research` | `research` | `Research` | Competitor & Ecosystem Deep Research (`竞品与开源生态深度调研`) | Archived · [Whitepaper](research/ecosystem-competitor-research.md) · [XHS](research/ecosystem-competitor-research-xhs.md) · [Cover](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/ecosystem-competitor-research-xhs-cover.png) · [PDF](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/ecosystem-competitor-research-solution.pdf) |
| 7 | `multi-platform-release-loop` | `engineering` | `5-Platform Release` | 5-Platform Build, Test & Release Loop (`五端协同构建 & 合规发版闭环`) | Archived · [Whitepaper](engineering/multi-platform-release-loop.md) · [XHS](engineering/multi-platform-release-loop-xhs.md) · [Cover](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/multi-platform-release-loop-xhs-cover.png) · [PDF](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/multi-platform-release-loop-solution.pdf) |
| 8 | `finops-cost-governance` | `finops` | `FinOps Loop` | FinOps Multi-Cloud Cost Attribution & Agent Loop (`FinOps 多云成本归因与协作闭环`) | Archived · [Whitepaper](finops/finops-cost-governance.md) · [XHS](finops/finops-cost-governance-xhs.md) · [Cover](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/finops-cost-governance-xhs-cover.png) · [PDF](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/finops-cost-governance-solution.pdf) |
| 9 | `web-growth-seo-ads-loop` | `growth` | `Growth Loop` | **Web Growth, SEO/GEO & Ad-Ready Delivery Loop** (`官网增长、SEO/GEO 与投放交付闭环`) | Archived · [Whitepaper](growth/web-growth-seo-ads-loop.md) · [XHS](growth/web-growth-seo-ads-loop-xhs.md) · [Cover](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/web-growth-seo-ads-loop-xhs-cover.png) · [PDF](https://github.com/ai-workspace-services/knowledge/releases/download/xworkmate-scenarios-v1.2.5/web-growth-seo-ads-loop-solution.pdf) |
| 10 | `static-analysis-arch-governance` | `engineering` | `Static Arch` | **Static Analysis, Code Quality & Architecture Governance Loop** (`静态分析、代码质量与架构约束治理闭环`) | Archived · [Whitepaper](engineering/static-analysis-arch-governance.md) · [XHS](engineering/static-analysis-arch-governance-xhs.md) |
| 11 | `pg-dba-audit-optimization` | `data` | `PG DBA` | Open-Source PG DBA Audit & Optimization (`开源 PG DBA 工具矩阵审计与优化`) | Archived · [Whitepaper](data/pg-dba-audit-optimization.md) · [XHS](data/pg-dba-audit-optimization-xhs.md) |

---

## 3. Seven-Dimension Scenario Configuration Model and Safety Gates

Beyond base metadata, `roles` (multi-bot topology), `recommendedPlugins`, `requiredSkills`, and `workspaces` (bindings and isolation modes), every scenario defines a full **7-dimension configuration model** in `CURATED_SCENARIO_CONFIG_DIMENSIONS`:

1. **Knowledge Bases (`knowledgeBases`)**: Links `shared` specification runbooks and `local` `/deja` historical memory stores.
2. **Automations (`automations`)**: Distinguishes scheduled `read-only` inspections from `human-gated` manually triggered executions.
3. **Task Ingestions (`taskIngestions`)**: Uniformly describes `alert`, `mention`, `webhook`, `poll`, and `manual` trigger sources.
4. **Skills (`requiredSkills`)**: Loads verifiable engineering and operations skill packs with explicit upstream repos and open-source licenses per role workflow.
5. **MCP Services (`mcpServices`)**: Declares local credential-free and remote degradable MCP endpoints along with read-only boundaries.
6. **Message Channels (`messageChannels`)**: Defaults to the XWorkmate `dsh` session as primary thread, optionally mounting `dsh-slack` for approval notifications and audit trail mirroring.
7. **Collaboration Topology (`collaboration`)**: Enforces thread isolation (`threadIsolation`), targeted `@mention` wakeup (`mentionOnly`), bounded relay depth (`maxBotRelays`), and **`hasHumanGate: true` human approval gates** on high-risk write operations (PR merges, WAF policy rollouts, DNS cutovers, and production canary promotions must never run automatically without explicit human approval).

---

## 4. Open-Source/Free-First Dependency Governance Tiers (Tier 1–3 + Exclusion Redline)

To ensure any community or enterprise user can run scenarios end-to-end locally without purchasing mandatory commercial third-party subscriptions, the entire curated catalog enforces this four-tier governance matrix:

| Tier | Tagging Strategy | Admission & License Rules | Runtime & Degradation Behavior |
| :--- | :--- | :--- | :--- |
| **Tier 1 · Core Default Required** | `required: true` | **100% open source (MIT / Apache-2.0)** and runnable locally for free, with no third-party SaaS paywall. | Bundled with the XWorkmate distribution or launched locally via `npx`; must fully support the core loop offline or without commercial accounts. |
| **Tier 2 · Open-Source Shell + Freemium MCP** | `required: false` | Plugin wrapper itself is **MIT / Apache-2.0** open source; remote MCP backend offers a free tier or freemium quota. | Allows anonymous/free-tier quick scans; degrades gracefully to local read-only probing on quota exhaustion or `Unauthorized`, never blocking the main flow. |
| **Tier 3 · Open-Source Shell + Commercial Backend** | `required: false` | Plugin wrapper is open source (MIT / Apache-2.0), but its remote MCP data source depends on a paid subscription (e.g. Semrush, Mobbin). | Exposed strictly as an optional extension for users who already hold a subscription; never marked required by default. |
| **Compliance Exclusion Redline** | **Forbidden in open-source scenario deps** | Closed-source plugins licensed as `Proprietary` (e.g. OpenAI `product-design`) or capabilities tightly bound to a single proprietary host (e.g. Antigravity `generative_ui`). | Must be excluded from open-source scenario whitepapers and code configs, replaced with equivalent open-source free options (e.g. `modern-web-guidance` + local static preview + `dsh-browser-use-bundle` / `chrome-devtools-mcp`). |

---

## 5. Subdirectory Organization Convention

This directory mirrors `AgentTeamScenarioCategory` (`agent-teams-scenarios/<category>/<scenario-id>.md`) to maintain a single-source structural mapping with `CURATED_AGENT_TEAM_SCENARIOS` in code.

The Git repository stores pure Markdown documents only (whitepapers `.md` and Xiaohongshu copy `-xhs.md`). The accompanying 9 vertical 3:4 cover images (`-xhs-cover.png`) and 9 A4 solution PDFs (`-solution.pdf`) are published in GitHub Release [`xworkmate-scenarios-v1.2.5`](https://github.com/ai-workspace-services/knowledge/releases/tag/xworkmate-scenarios-v1.2.5):

```text
agent-teams-scenarios/
├── README.md                                  # This file: category matrix, 11-scenario table, 7D model, and OSS governance
├── sre/
│   ├── sre-closed-loop.md                     # #1 Whitepaper: Observability-Driven SRE Closed-Loop
│   └── sre-closed-loop-xhs.md                 # #1 Xiaohongshu copy (cover/PDF in GitHub Release)
├── automation/
│   ├── daily-briefing-cron.md                 # #2 Whitepaper: Daily Ops Inspection & Briefing
│   └── daily-briefing-cron-xhs.md
├── engineering/
│   ├── multi-repo-pr-review.md                # #3 Whitepaper: Multi-Repo PR Review & Security Gate
│   ├── multi-repo-pr-review-xhs.md
│   ├── multi-platform-release-loop.md         # #7 Whitepaper: 5-Platform Build, Test & Release Loop
│   ├── multi-platform-release-loop-xhs.md
│   ├── static-analysis-arch-governance.md     # #10 Whitepaper: Static Analysis, Code Quality & Architecture Governance Loop
│   └── static-analysis-arch-governance-xhs.md
├── content/
│   ├── indie-content-factory.md               # #4 Whitepaper: Multi-Channel Tech Content Factory
│   └── indie-content-factory-xhs.md
├── data/
│   ├── data-reconciliation-clean.md           # #5 Whitepaper: Multi-Format File Cleaning & Reconciliation
│   ├── data-reconciliation-clean-xhs.md
│   ├── pg-dba-audit-optimization.md             # #11 Whitepaper: Open-Source PG DBA Audit & Optimization
│   └── pg-dba-audit-optimization-xhs.md
├── research/
│   ├── ecosystem-competitor-research.md       # #6 Whitepaper: Competitor & Ecosystem Deep Research
│   └── ecosystem-competitor-research-xhs.md
├── finops/
│   ├── finops-cost-governance.md              # #8 Whitepaper: FinOps Multi-Cloud Cost Attribution & Agent Loop
│   └── finops-cost-governance-xhs.md
└── growth/
    ├── web-growth-seo-ads-loop.md             # #9 Whitepaper: Web Growth, SEO/GEO & Ad-Ready Delivery Loop
    └── web-growth-seo-ads-loop-xhs.md
```
