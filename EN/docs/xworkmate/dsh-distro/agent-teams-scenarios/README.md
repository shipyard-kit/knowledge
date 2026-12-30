---
title: "XWorkmate AgentTeams 12 Curated Scenario Templates Catalog and Open-Source Dependency Governance"
description: Defines the 12 curated AgentTeams scenario templates for XWorkmate v1.2.9 (DSH 0.4.0-rc.1), the Single Source of Truth repo shipyard-kit/dsh-workspace-templates (lossless JSON/YAML/MD import/export auto-seeded into dsh-isolated-workspaces as Template 12), the 7-dimension config model, and open-source/free-first governance rules.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-agent-teams-scenarios-readme
status: published
updated: 2026-12-30
author: Haitao Pan / XWork Technologies LLC
tags:
- xworkmate
- deepseek-harness
- agent-teams
- dsh-workspace-templates
- scenario-catalog
- growth
- open-source
---

# XWorkmate AgentTeams 12 Curated Scenario Templates Catalog and Open-Source Dependency Governance

> [!NOTE]
> This document defines the **12 curated AgentTeams scenario templates**, Single Source of Truth repository contract, and open-source/free-first dependency governance guardrails for **XWorkmate `v1.2.9` (`@deepseek-ai/dsh@0.4.0-rc.1`)**.
> All templates originate from the **Single Source of Truth (SSOT)** repo [`https://github.com/shipyard-kit/dsh-workspace-templates`](https://github.com/shipyard-kit/dsh-workspace-templates), support lossless **JSON / YAML / Markdown** import & export, are auto-seeded into `dsh-isolated-workspaces` as **`Template 12`**, and support one-click isolated workspace instantiation directly from Bot Team.

---

## 1. Catalog Positioning and Category Architecture

| Category ID (`category`) | Chinese Label | English Label | Core Scope & Boundaries |
| :--- | :--- | :--- | :--- |
| `sre` | SRE 闭环 | `SRE Ops` | Observability-alert-driven root cause isolation, Chaos Mesh resilience drills, fix PRs, and post-release regression loops |
| `finops` | FinOps 成本 | `FinOps` | Multi-cloud and local resource inventory, OpenCost attribution, and safe lifecycle governance |
| `automation` | 定时巡检 | `Automation` | Daily on-call inspections, morning health briefings, and scheduled read-only rollups |
| `engineering` | 工程协同 | `Engineering` | Multi-repo joint PR review, security gates, 5-platform compliant releases, and static-analysis architecture governance |
| `content` | 技术创作 | `Content` | Topic planning, outlining, cover visuals, and multi-platform technical content factories |
| `data` | 数据对账 | `Data` | Multi-format heterogeneous file cleaning, billing/log reconciliation, and open-source PG DBA audits |
| `research` | 生态调研 | `Research` | Deep comparative research on competitor architectures, open-source licenses, and ecosystems |
| `growth` | 官网增长 | `Growth & Web` | Multi-domain SEO/AEO/GEO and AI Bot policy, website product design, paid ads compliance/attribution, and canary rollout loops |

---

## 2. Master Table of 12 Curated AgentTeams Scenario Templates

All 12 templates are published in [`shipyard-kit/dsh-workspace-templates/catalog.json`](https://github.com/shipyard-kit/dsh-workspace-templates/blob/main/catalog.json) with SHA-256 digests and auto-seeded into `dsh-isolated-workspaces` as **`Template 12`**:

| # | Scenario ID | Category | Roles / Human Gate | Title (English / Chinese) | Whitepaper & SSOT Template |
| :-: | :--- | :--- | :---: | :--- | :--- |
| 1 | `sre-closed-loop` | `sre` | 4 / `hasHumanGate: true` | Observability-Driven SRE Closed-Loop (`观测驱动 SRE 自动闭环`) | [Whitepaper](sre/sre-closed-loop.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/sre-closed-loop) |
| 2 | `daily-briefing-cron` | `automation` | 3 / `false` | Daily Ops Inspection & Briefing (`每日值守巡检 & 晨报生成`) | [Whitepaper](automation/daily-briefing-cron.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/daily-briefing-cron) |
| 3 | `multi-repo-pr-review` | `engineering` | 4 / `hasHumanGate: true` | Multi-Repo PR Review & Security Gate (`多仓 PR 联合评审 & 安全门禁`) | [Whitepaper](engineering/multi-repo-pr-review.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/multi-repo-pr-review) |
| 4 | `indie-content-factory` | `content` | 4 / `hasHumanGate: true` | Multi-Channel Tech Content Factory (`技术内容多端创作工厂`) | [Whitepaper](content/indie-content-factory.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/indie-content-factory) |
| 5 | `data-reconciliation-clean` | `data` | 3 / `false` | Multi-Format File Cleaning & Reconciliation (`多格式文件清洗 & 账单/日志对账`) | [Whitepaper](data/data-reconciliation-clean.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/data-reconciliation-clean) |
| 6 | `ecosystem-competitor-research` | `research` | 3 / `false` | Competitor & Ecosystem Deep Research (`竞品与开源生态深度调研`) | [Whitepaper](research/ecosystem-competitor-research.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/ecosystem-competitor-research) |
| 7 | `multi-platform-release-loop` | `engineering` | 4 / `hasHumanGate: true` | 5-Platform Build, Test & Release Loop (`五端协同构建 & 合规发版闭环`) | [Whitepaper](engineering/multi-platform-release-loop.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/multi-platform-release-loop) |
| 8 | `finops-cost-governance` | `finops` | 4 / `hasHumanGate: true` | FinOps Multi-Cloud Cost Attribution & Agent Loop (`FinOps 多云成本归因与协作闭环`) | [Whitepaper](finops/finops-cost-governance.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/finops-cost-governance) |
| 9 | `web-growth-seo-ads-loop` | `growth` | 4 / `hasHumanGate: true` | Web Growth, SEO/GEO & Ad-Ready Delivery Loop (`官网增长、SEO/GEO 与投放交付闭环`) | [Whitepaper](growth/web-growth-seo-ads-loop.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/web-growth-seo-ads-loop) |
| 10 | `static-analysis-arch-governance` | `engineering` | 4 / `hasHumanGate: true` | Static Analysis, Code Quality & Architecture Governance Loop (`静态分析、代码质量与架构约束治理闭环`) | [Whitepaper](engineering/static-analysis-arch-governance.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/static-analysis-arch-governance) |
| 11 | `pg-dba-audit-optimization` | `data` | 4 / `hasHumanGate: true` | Open-Source PG DBA Audit & Optimization (`开源 PG DBA 工具矩阵审计与优化`) | [Whitepaper](data/pg-dba-audit-optimization.md) · [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/pg-dba-audit-optimization) |
| 12 | `chaos-mesh-resilience-drill` | `sre` | 4 / `hasHumanGate: true` | Chaos Mesh Resilience & Fault Injection Loop (`Chaos Mesh 混沌工程与韧性自愈闭环`) | [SSOT](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/chaos-mesh-resilience-drill) |

> [!TIP]
> Select any template inside **Bot Team** to trigger **one-click isolated workspace instantiation** inside `dsh-isolated-workspaces`, automatically carrying roles, recommended plugin allowlists, `allowedSkills`, and isolation policies — without copying private credentials or chat history.

---

## 3. Seven-Dimension Scenario Configuration Model & Safety Gates

1. **Knowledge Bases (`knowledgeBases`)**: Links `shared` specification runbooks and `local` `/deja` historical memory stores.
2. **Automations (`automations`)**: Distinguishes scheduled `read-only` inspections from `human-gated` manually triggered executions.
3. **Task Ingestions (`taskIngestions`)**: Uniformly describes `alert`, `mention`, `webhook`, `poll`, and `manual` trigger sources.
4. **Skills (`allowedSkills` / `requiredSkills`)**: Loads verifiable engineering and operations skill packs with explicit open-source licenses.
5. **MCP Services (`mcpServices`)**: Declares local credential-free and remote degradable MCP endpoints with read-only boundaries (centralized via `dsh-litellm-panel` in production).
6. **Message Channels (`messageChannels`)**: Defaults to the XWorkmate `dsh` session as primary thread, optionally mounting `dsh-slack` for approval notifications and audit mirroring.
7. **Collaboration Topology (`collaboration`)**: Enforces thread isolation, targeted `@mention` wakeup, bounded relay depth, and **`hasHumanGate: true` human approval gates** on high-risk write operations.

---

## 4. Open-Source/Free-First Dependency Governance Tiers

| Tier | Tagging Strategy | Admission & License Rules | Runtime & Degradation Behavior |
| :--- | :--- | :--- | :--- |
| **Tier 1 · Core Default Required** | `required: true` | **100% open source (MIT / Apache-2.0)** and runnable locally for free with no SaaS paywall. | Bundled with XWorkmate or launched via `npx`; must complete the core loop offline or without commercial accounts. |
| **Tier 2 · Open-Source Shell + Freemium MCP** | `required: false` | **MIT / Apache-2.0** plugin shell with a free-tier remote MCP backend. | Degrades gracefully to local read-only probing on quota exhaustion or `Unauthorized`. |
| **Tier 3 · Open-Source Shell + Commercial Backend** | `required: false` | Open-source shell backed by a paid subscription API. | Exposed strictly as an optional extension; never marked required. |
| **Compliance Exclusion Redline** | **Forbidden** | Closed-source `Proprietary` plugins, single-vendor lock-ins, or components violating **No-Anthropic** compliance (Claude Code CLI is strictly prohibited in Cloud-Web & Headless Worker). | Replaced with equivalent open-source compliant alternatives. |

---

## 5. Subdirectory Organization Convention

Product docs contain technical scenario whitepapers only (social media drafts are excluded):

```text
agent-teams-scenarios/
├── README.md                                  # This file: 12-template catalog, SSOT contract & governance
├── sre/
│   └── sre-closed-loop.md                     # #1 Whitepaper: Observability-Driven SRE Closed-Loop
├── automation/
│   └── daily-briefing-cron.md                 # #2 Whitepaper: Daily Ops Inspection & Briefing
├── engineering/
│   ├── multi-repo-pr-review.md                # #3 Whitepaper: Multi-Repo PR Review & Security Gate
│   ├── multi-platform-release-loop.md         # #7 Whitepaper: 5-Platform Build, Test & Release Loop
│   └── static-analysis-arch-governance.md     # #10 Whitepaper: Static Analysis, Code Quality & Architecture Governance Loop
├── content/
│   └── indie-content-factory.md               # #4 Whitepaper: Multi-Channel Tech Content Factory
├── data/
│   ├── data-reconciliation-clean.md           # #5 Whitepaper: Multi-Format File Cleaning & Reconciliation
│   └── pg-dba-audit-optimization.md             # #11 Whitepaper: Open-Source PG DBA Audit & Optimization
├── research/
│   └── ecosystem-competitor-research.md       # #6 Whitepaper: Competitor & Ecosystem Deep Research
├── finops/
│   └── finops-cost-governance.md              # #8 Whitepaper: FinOps Multi-Cloud Cost Attribution & Agent Loop
└── growth/
    ├── README.md                              # growth directory & distro doc index
    └── web-growth-seo-ads-loop.md             # #9 Whitepaper: Web Growth, SEO/GEO & Ad-Ready Delivery Loop
```

> Template #12 [`chaos-mesh-resilience-drill`](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/chaos-mesh-resilience-drill) and lossless `.scenario.json` / `.scenario.yaml` / `.scenario.md` artifacts for all 12 templates are published in [`shipyard-kit/dsh-workspace-templates`](https://github.com/shipyard-kit/dsh-workspace-templates).
