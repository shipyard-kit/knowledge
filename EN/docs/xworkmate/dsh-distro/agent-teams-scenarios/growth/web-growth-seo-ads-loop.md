---
title: "Scenario Whitepaper (growth): Web Growth, SEO/GEO & Ad-Ready Delivery Loop (web-growth-seo-ads-loop)"
description: "Implementation technical whitepaper for XWorkmate's 9th general-purpose AgentTeams scenario: a 4-Bot loop, 7-dimension configuration, and open-source-free-first dependency inventory covering multi-domain SEO/AEO/GEO and AI Bot governance, guided website design, Google/ChatGPT/X/Reddit ad compliance & attribution, and GitOps Flagger Canary delivery."
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-scenario-growth-web-growth-seo-ads-loop
status: published
tags:
- xworkmate
- agent-teams
- growth
- seo
- geo
- aeo
- paid-ads
- modern-web-guidance
- gitops
- flagger
- whitepaper
---

# Scenario Whitepaper (`growth`): Web Growth, SEO/GEO & Ad-Ready Delivery Loop (`web-growth-seo-ads-loop`)

> [!NOTE]
> This document is the implementation technical whitepaper for **XWorkmate's 9th general-purpose AgentTeams scenario (planned for implementation)**, under the newly added **`growth`** category (`Growth & Web`).
> The document clearly separates layout planning, code implementation targets, and open-source skill archiving plans, ensuring all default required dependencies adhere to the **100% open-source free (MIT / Apache-2.0)** principle.

---

> **Entrypoint Migration Notice**: Sections 9.5–9.8 preserve the original topology and historical measurements. Phase 1 is authorized and awaiting release and acceptance evidence. Currently, site responsibilities are separated per Section 9.9.

## 1. Background & Generalized Scenario Positioning

During real-world website evolution across a multi-domain SaaS and open-source product matrix, teams must simultaneously bridge four engineering domains that are usually siloed:

1. **Multi-Domain SEO / AEO / GEO & AI Bot Policy Governance**: Clarify boundaries for `canonical`, JSON-LD, `sitemap.xml` (preventing crawl failures triggered by high concurrency or rate limits), and `llms.txt` across the corporate brand primary domain, core platform domain, console domain, and standalone product domains, while enforcing edge WAF policies that explicitly allow search and ad review crawlers such as `Googlebot`, `AdsBot-Google`, and `OAI-AdsBot`.
2. **Guided Website Architecture & Modern Web Standards Optimization**: Build hero-level selection wizards around multi-product workflows and open-source solutions, responsive layouts (`@container`, `tabs`, native semantic `<details>` accordions), IME composition safeguards for CJK inputs, and Core Web Vitals optimization.
3. **Cross-Platform Paid Ad Compliance & Attribution Pipeline**: Simultaneously meet Google Ads, ChatGPT Ads (`ads.openai.com`), X Ads, and Reddit Ads review requirements for landing-page language consistency, same-domain HTTP 200 direct access, zero misleading claims, policy-safe copy, and GTM / GA4 / Pixel conversion attribution.
4. **GitOps + Flagger Canary Progressive Rollout & Live Probing**: Submit PRs from isolated `worktree`s, promote immutable images via Release Tags and GitOps, sync edge rate-limit allowlists, and complete compliance verification with live `Googlebot` / `OAI-AdsBot` probes.

`web-growth-seo-ads-loop` **generalizes this end-to-end battle-tested pipeline into a domain-agnostic 4-Bot growth engineering loop**, reusable for redesigns, ad-readiness upgrades, and continuous patrols on any multi-domain SaaS, developer tool, or open-source project website.

---

## 2. Scenario Metadata (`AgentTeamScenarioTemplate` Contract)

| Field | Planned Configuration Value |
| :--- | :--- |
| `id` | `web-growth-seo-ads-loop` |
| `category` | `growth` (Chinese: `官网增长` / English: `Growth & Web`) |
| `badgeZh` / `badgeEn` | `增长闭环` / `Growth Loop` |
| `titleZh` | `官网增长、SEO/GEO 与投放交付闭环` |
| `titleEn` | `Web Growth, SEO/GEO & Ad-Ready Delivery Loop` |
| `summaryZh` | `将多域 SEO/AEO/GEO 与 AI 爬虫治理、向导式官网改版、多平台广告合规与转化归因、以及 GitOps 金丝雀发版串联为可复用的 4-Bot 增长工程闭环。` |
| `summaryEn` | `Reusable 4-bot growth engineering loop combining multi-domain SEO/AEO/GEO & AI bot governance, guided website redesign, multi-platform ad compliance & attribution, and GitOps Canary delivery.` |
| `deliverableZh` | `多域可见度基线报告、交互式改版原型、隔离 worktree PR 与合规/性能测试证据、广告追踪与边缘路由灰度验收清单。` |
| `deliverableEn` | `Multi-domain visibility baseline report, interactive redesign prototype, isolated worktree PR with compliance & perf verification, and ad-tracking + Canary rollout checklist.` |
| `hasHumanGate` | `true` (enforces mandatory human approval gate) |

---

## 3. 4-Bot Collaboration Topology & Authority Boundaries

```mermaid
flowchart LR
    Auditor["1. visibility-ads-auditor (Visibility & Ads Audit · Read-only Baseline)"] --> Architect["2. web-product-architect (Web Arch & Wizard Design · Prototype & Compliant Copy)"]
    Architect --> Builder["3. frontend-seo-builder (Frontend & Policy Impl · Isolated worktree)"]
    Builder --> Gatekeeper["4. release-gatekeeper (Compliance & Canary Gate · Human Approval)"]
    Gatekeeper -. "After sign-off: merge / Tag / Canary & live probes" .-> Prod["Production Multi-Domain Verification (Googlebot / OAI-AdsBot / CWV)"]
```

### Role Responsibilities & Operational Boundaries

| Role ID | Chinese / English Name | Permission Boundary | Core Generalized Responsibilities |
| :--- | :--- | :--- | :--- |
| `visibility-ads-auditor` | 可见度与投放审计 / Visibility & Ads Auditor | **Strictly read-only** | Audit multi-domain `robots.txt`, `sitemap.xml`, `llms.txt`, `canonical`/JSON-LD, and reachability for AI and ad review crawlers (`AdsBot-Google`, `OAI-AdsBot`); inspect GTM / GA4 / Pixel conversion attribution and wasted ad-spend baselines. |
| `web-product-architect` | 官网架构与向导设计 / Web Product Architect | **Read-only code + prototype output** | Apply product matrix and ad platform landing-page policies (Google/ChatGPT/X/Reddit Ads) to deliver guided IA, responsive desktop/mobile prototypes, policy-safe copy tweaks, and a `modern-web-guidance` modernization checklist. |
| `frontend-seo-builder` | 前端与策略实现 / Frontend & SEO Builder | **Isolated `worktree` read/write** | Implement UI updates, multi-domain Host routing/Metadata/JSON-LD, Sitemap caching, and edge WAF/AI Bot policies in an isolated Git `worktree`; pass `typecheck`, unit tests, layout typography ladder, and local browser CWV / A11y checks. |
| `release-gatekeeper` | 合规验收与灰度闸门 / Release Gatekeeper | **Human approval gate prerequisite** | Consolidate test and preflight script evidence and pause pending human confirmation; only after sign-off execute PR merge, Release Tag, GitOps + Flagger Canary rollout, and live `Googlebot`/`OAI-AdsBot` probes. |

> [!IMPORTANT]
> **High-Risk Write Operation Red Line**: Any PR merge, Cloudflare WAF rule deployment, DNS record switch, ad account write, or production Flagger Canary promotion requires explicit human approval gate sign-off. Agents are strictly prohibited from acting unilaterally.

---

## 4. Dependency Bill of Materials: Plugins (Open-Source Free First)

Scenario dependencies strictly follow **"pure open-source free local stack as required (`required: true`), Freemium or commercial-subscription MCPs as optional (`required: false`), and proprietary closed-source plugins strictly excluded"**.

### 4.1 Core Default Required (100% Open-Source + Free Local Execution, Zero Paywall)

| Plugin Name | Role | License & Copyright | Upstream URL | Cost / Runtime Notes |
| :--- | :--- | :--- | :--- | :--- |
| `@nanmicoder/dsh-agent-teams` | 4-Bot orchestration and collaboration panel | **MIT** · `Copyright (c) 2026 程序员阿江 (Relakkes)` | https://github.com/NanmiCoder/dsh-agent-teams (Distro: https://github.com/ai-workspace-lab/dsh-agent-teams) | Open-source free, built into XWorkmate |
| `@ai-workspace-lab/dsh-connectors` | Remote MCP & GitHub/Cloud connector core | **MIT** · `ai-workspace-lab` (inspired by `GooDAnDReaDY` MIT) | https://github.com/ai-workspace-lab/dsh-connectors | Open-source free, built into XWorkmate |
| `@ai-workspace-lab/dsh-browser-use-bundle` | Local browser rendering, screenshots & CWV/A11y checks (wraps Chrome DevTools MCP + Playwright MCP) | **MIT** · `ai-workspace-lab` / `Copyright (c) 2026 DeepSeek` | https://github.com/deepseek-ai/deepseek-harness (Distro: https://github.com/ai-workspace-lab/deepseek-harness) | Open-source free, built into XWorkmate |
| `chrome-devtools-mcp` (`chrome-devtools-plugin`) | Standalone Chrome DevTools MCP (LCP / A11y / DOM / Cookie diagnostics) | **Apache-2.0** · `Chrome DevTools Team (Google)` | https://github.com/ChromeDevTools/chrome-devtools-mcp | Open-source free, runnable locally via `npx` |
| `modern-web-guidance-plugin` | Modern Web standard lookup & legacy code scanning (`npx modern-web-guidance`) | **Apache-2.0** · `Google Chrome` | https://github.com/GoogleChrome/modern-web-guidance | Open-source free, pure local/open-source CLI |
| `dsh-deja` | Cross-session retrospectives and ads/redesign memory | **MIT** · `Copyright (c) 2026 Vladislav Shulcz` | https://github.com/vshulcz/deja-vu (Distro: https://github.com/ai-workspace-lab/dsh-deja) | Open-source free, built into XWorkmate |

### 4.2 Open-Source Optional Plugins (`required: false`, Enable on Demand, Non-Blocking)

| Plugin Name | Role | License & Copyright | Upstream URL | Cost / External Deps & Fallback Notes |
| :--- | :--- | :--- | :--- | :--- |
| `dsh-slack` | Slack Socket Mode approval & notification channel | **MIT** · `Copyright (c) 2026 STARDUSTLC666` | https://github.com/STARDUSTLC666/dsh-slack | Open-source free, built into XWorkmate |
| `@ai-workspace-lab/dsh-subagent-antigravity` | Schedule Antigravity subagents via `agy` CLI | **MIT** · `Copyright (c) 2026 ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-subagent-antigravity | Plugin open-source free; requires local `agy` installation |
| `whywontai` | AI crawler `robots.txt` & 6-dimension SEO/AEO/GEO visibility scan | **MIT** · `Copyright (c) 2026 MVR Capital Holdings LLC` | https://github.com/mitchkj25/why-wont-ai | **Freemium**: MIT plugin; `check_robots` is free without login, deep scans require a free account key (paid overage); auto-falls back to local probes when unauthenticated |
| `adspirer-analytics` | Read-only cross-platform ads (Google/ChatGPT Ads) & GA4/GSC tracking audit | **MIT** · `Copyright (c) 2025-2026 Adspirer` | https://github.com/Adspirer/adspirer-analytics-antigravity-plugin | **Freemium**: MIT plugin; remote MCP `https://mcp.adspirer.com/analytics` requires an account and plan quotas; skips directly to code/UTM checks when disconnected |
| `semrush` | Deep keywords, backlinks, competitor & technical SEO audit | **Apache-2.0** · `Copyright 2026 Semrush Inc.` | https://github.com/semrush/semrush-antigravity-plugin | **Commercial backend optional**: Apache-2.0 plugin; remote MCP requires a paid Semrush API subscription |
| `mobbin` | Real product UI screenshot & interaction flow reference library | **MIT** · `Copyright (c) 2026 Mobbin` | https://github.com/mobbin/skills | **Commercial backend optional**: MIT plugin; remote MCP requires a matching Mobbin plan |

### 4.3 Compliance Exclusions (Strictly Prohibited from Open-Source Scenario Dependencies)

* **`product-design`** (OpenAI, `license: "Proprietary"`): Closed-source commercial plugin excluded from scenario dependencies; design prototypes and noise-reduction specs are covered by open-source `modern-web-guidance` and general design standards.
* **`generative_ui`** (host built-in proprietary interactive tool): Not a hard dependency of the open-source scenario; in XWorkmate, previews standardize on local static HTML / Next.js preview pages verified via `dsh-browser-use-bundle` / `chrome-devtools-mcp` viewport rendering and screenshots.

---

## 5. Dependency Bill of Materials: Skills (Open-Source Free First & Archiving Plan)

### 5.1 Core Required Skills (`required: true`)

| Skill Name | Category | License & Copyright | Upstream URL / Current Status |
| :--- | :--- | :--- | :--- |
| `modern-web-guidance` | Modern HTML/CSS/JS, responsive layout, CWV & accessibility | **Apache-2.0** · `Google Chrome` | https://github.com/GoogleChrome/modern-web-guidance (`skills/modern-web-guidance`) · Open-source available |
| `store-and-startup-homepage-spec` | 30-second homepage review readiness, same-domain 200 & compliance checks | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/store-and-startup-homepage-spec`) · Archived |
| `gitops-canonical-resource-delivery` | GitOps single source of truth & Flagger Canary rollouts | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/gitops-canonical-resource-delivery`) · Archived |
| `network-dns-tls-edge-management` | Multi-domain DNS, TLS, edge proxy rate limiting & crawler allowlists | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/operations-management/network-dns-tls-edge-management`) · Archived |
| `multi-domain-seo-geo-ai-bot-governance` | Multi-domain SEO/AEO/GEO, `robots`/`sitemap`/`llms.txt` & WAF policies | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/growth-web-seo-ads/multi-domain-seo-geo-ai-bot-governance`) · Archived |
| `paid-ads-platform-onboarding` | Google / ChatGPT / X / Reddit Ads landing-page compliance, UTM & attribution | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/growth-web-seo-ads/paid-ads-platform-onboarding`) · Archived |
| `web-agent-readiness` | Origin-native implementation & dual-channel verification of 4-layer, 21-item open Web Agent Readiness | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/growth-web-seo-ads/web-agent-readiness`) · Archived |

### 5.2 Recommended Optional Skills (`required: false`)

| Skill Name | Category | License & Copyright | Upstream URL / Current Status |
| :--- | :--- | :--- | :--- |
| `geo-seo-audit` | 10-step advisory GEO/SEO audit & anti-waste blacklist | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/growth-web-seo-ads/geo-seo-audit`) · Archived |
| `chrome-devtools` / `a11y-debugging` / `debug-optimize-lcp` | Browser verification, accessibility audits & LCP optimization | **Apache-2.0** · `Chrome DevTools Team` | https://github.com/ChromeDevTools/chrome-devtools-mcp · 100% open-source free |
| `vault-eso-tls-certificate-governance` | Automated certificates & secret rotation governance | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/operations-management/vault-eso-tls-certificate-governance`) · Archived |
| `check-ai-crawler-access` / `ai-visibility-scan` | Why Won't AI crawler reachability & 6-dimension visibility scan | **MIT** · `MVR Capital Holdings LLC` | https://github.com/mitchkj25/why-wont-ai · Optional (pairs with Freemium MCP) |
| `adspirer-analytics-tracking-audit` / `adspirer-analytics-wasted-spend` | Conversion tracking audit & wasted ad-spend triage | **MIT** · `Adspirer` | https://github.com/Adspirer/adspirer-analytics-antigravity-plugin · Optional (pairs with Freemium MCP) |
| `technical-seo-audit` / `schema-markup` | Semrush technical SEO & structured data audit | **Apache-2.0** · `Semrush Inc.` | https://github.com/semrush/semrush-antigravity-plugin · Optional (commercial backend) |

---

## 6. Workspace Bindings & 7-Dimension Scenario Configuration Contract

### 6.1 Bound Workspaces (`workspaces`)

| Workspace ID | Role Label | Path Hint (`pathHint`) | Isolation Mode (`role`) | Read-Only (`readOnly`) |
| :--- | :--- | :--- | :--- | :--- |
| `portal` | 官网与前端工程仓 / Web Portal Repo | `portal` | `worktree` | `false` |
| `knowledge` | 品牌文案与合规知识库 / Docs & Brand Repo | `knowledge` | `reference` | `true` |
| `gitops` | 边缘路由、WAF 与 Flagger 发布仓 / GitOps Repo | `gitops` | `worktree` | `false` |

### 6.2 7-Dimension Configuration Details (`CURATED_SCENARIO_CONFIG_DIMENSIONS['web-growth-seo-ads-loop']`)

| Dimension | Config Item ID | Description & Contract |
| :--- | :--- | :--- |
| **1. Knowledge Bases (`knowledgeBases`)** | `growth-seo-geo-specs` | Multi-domain SEO/GEO and homepage review standards handbook (`scope: shared`, `readOnly: true`) |
| | `growth-ads-compliance-guide` | Google/ChatGPT/X/Reddit ad compliance & conversion attribution baseline (`scope: shared`, `readOnly: true`) |
| | `deja-growth-history` | `/deja` historical website redesigns, crawler blocks & ad-campaign retrospectives (`scope: local`, `readOnly: false`) |
| **2. Automations (`automations`)** | `growth-weekly-visibility-patrol` | Every Monday `0 9 * * 1`: read-only multi-domain `robots.txt`/`sitemap.xml`/`llms.txt` & AI crawler reachability patrol (`owner: xworkmate`, `mode: read-only`) |
| | `growth-weekly-ads-attribution-audit` | Every Wednesday `0 10 * * 3`: read-only cross-platform wasted spend & GA4/GTM conversion tracking audit (`owner: xworkmate`, `mode: read-only`) |
| | `growth-gated-rollout` | `manual`: website redesign PRs, WAF rule rollouts & production Flagger Canary promotions (`owner: shared`, `mode: human-gated`) |
| **3. Task Ingestions (`taskIngestions`)** | `gsc-sitemap-index-alert` | Search Console sitemap fetch error or indexing drop alert (`triggerType: alert`) |
| | `ads-policy-tracking-poll` | Ad platform landing-page rejection or attribution dropout check (`triggerType: poll`) |
| | `manual-growth-campaign-brief` | Manually triggered website refactor, new domain launch, or campaign brief (`triggerType: manual`) |
| **4. Skills (`requiredSkills`)** | — | See Section 5 (7 core open-source/archived + 6 optional) |
| **5. MCP Services (`mcpServices`)** | `chrome-devtools-mcp` | Local keyless Chrome DevTools MCP (`required: true`, `readOnly: false`) |
| | `whywontai` | `https://mcp.whywontai.com/` (`required: false`, `readOnly: true`, optional Freemium) |
| | `adspirer-analytics` | `https://mcp.adspirer.com/analytics` (`required: false`, `readOnly: true`, optional Freemium) |
| | `semrush` | `https://mcp.semrush.com/antigravity/v2/mcp` (`required: false`, `readOnly: true`, optional commercial subscription) |
| **6. Message Channels (`messageChannels`)** | `dsh-growth-thread` | Primary XWorkmate session thread (`provider: dsh`) |
| | `slack-growth-gate` | Optional `#growth-release` approval & patrol summary channel (`provider: slack`, `mode: Optional · Socket Mode (dsh-slack)`) |
| **7. Collaboration Topology (`collaboration`)** | Orchestration & Fallback Policy | `threadIsolation: true`, `mentionOnly: true`, `maxBotRelays: 4`; pause at the human approval gate before PR merge, WAF rollout, DNS changes, or production Canary promotion; when `whywontai`/`adspirer-analytics`/`semrush` are unauthenticated or offline, automatically fall back to local `curl`/`Googlebot` probes + local static preview checks so the primary loop never breaks. |

---

## 7. Reusable Bilingual Launch Prompt Templates

The templates below are generalized for any multi-domain website without binding to a single product name or fixed domain:

* **Chinese Launch Template (`promptZh`)**:
  > 启动【官网增长、SEO/GEO 与投放交付闭环】4-Bot 协作流：
  > 1. **可见度与投放审计（只读基线）**：核查目标主站与各产品域名的 `robots.txt`、`sitemap.xml`、`llms.txt`、`canonical`/JSON-LD、搜索与广告审核爬虫放行状态，以及 GTM/GA4/Pixel 归因健康度（外部 MCP 未登录时自动降级为本地探针）。
  > 2. **官网架构与向导设计**：依据目标产品矩阵与 Google/ChatGPT/X/Reddit Ads 合规要求，结合 `modern-web-guidance` 输出向导式信息架构、桌面/移动原型与审核友好的委婉文案。
  > 3. **前端与策略实现（隔离 worktree）**：在 `portal` 与 `gitops` 隔离 worktree 中实现页面改造、Metadata/JSON-LD、Sitemap 缓存及边缘限流白名单，跑通 `typecheck`、单测与本地浏览器 CWV/A11y 检查。
  > 4. **合规验收与灰度闸门（人工审批）**：提交变更对照表与探针证据并在人工审批闸门暂停；获批后执行 PR 合并、Release Tag、GitOps + Flagger Canary 晋级与线上爬虫实测验收。

* **English Launch Template (`promptEn`)**:
  > Launch the [Web Growth, SEO/GEO & Ad-Ready Delivery Loop] 4-bot workflow:
  > 1. **Visibility & Ads Auditor (Read-Only Baseline)**: Audit multi-domain `robots.txt`, `sitemap.xml`, `llms.txt`, `canonical`/JSON-LD, search & ad crawler reachability, and GTM/GA4/Pixel tracking health (gracefully fall back to local probes if optional remote MCPs are unauthenticated).
  > 2. **Web Product Architect**: Apply `modern-web-guidance` and multi-platform ad policies (Google, ChatGPT, X, Reddit Ads) to produce a guided IA, responsive desktop/mobile prototype, and policy-safe copy updates.
  > 3. **Frontend & SEO Builder (Isolated Worktree)**: Implement UI updates, host metadata/JSON-LD, sitemap caching, and edge rate-limit/WAF exemptions inside isolated `portal` and `gitops` worktrees, passing typecheck, unit tests, and local CWV/a11y checks.
  > 4. **Release Gatekeeper (Human Gate)**: Present verification evidence and pause at the explicit human approval gate before merging PRs, tagging releases, promoting GitOps/Flagger Canary rollouts, and running live crawler probes.

---

## 8. Next-Stage Engineering Implementation Checklist & Acceptance Gates

Once this whitepaper is approved, implementation proceeds in three ordered phases (no business code repos modified yet):

### Phase A: Sanitize & Archive Self-Developed Skills (`ai-workspace-lab/xworkspace-core-skills`)

1. Sanitize and generalize the 3 locally developed skills under the `MIT` license (strip hard-coded private paths and session-specific context), adding examples and checklists:
   * `multi-domain-seo-geo-ai-bot-governance`
   * `paid-ads-platform-onboarding`
   * `geo-seo-audit`
2. Archive them under the corresponding engineering/ops standard directories in `xworkspace-core-skills` and update the `skills/README.md` index.

### Phase B: Wire Into XWorkmate Scenario Catalog (`shipyard-products/xworkmate-app` & `shipyard-kit/dsh-workspace-templates`)

1. `dsh-distro/packages/xworkmate-ui/src/layout/agent-teams-catalog.ts`:
   * Add `'growth'` to `AgentTeamScenarioCategory` and `VALID_CATEGORIES`;
   * Add `{ id: 'growth', labelZh: '官网增长', labelEn: 'Growth & Web' }` to `AGENT_TEAM_SCENARIO_CATEGORIES`;
   * Append the 9th template `web-growth-seo-ads-loop` to `CURATED_AGENT_TEAM_SCENARIOS`.
2. `dsh-distro/packages/xworkmate-ui/src/layout/scenario-config-dimensions.ts`:
   * Add full 7-dimension presets for `CURATED_SCENARIO_CONFIG_DIMENSIONS['web-growth-seo-ads-loop']`.
3. `dsh-distro/packages/xworkmate-ui/src/layout/scenario-artwork.ts`:
   * Add the 9th offline-ready Base64 SVG cover image (matching the dark frosted-glass geometric style) and `FALLBACK_CATEGORY_GRADIENTS.growth`.
4. `dsh-distro/packages/xworkmate-ui/tests/agent-teams-catalog.test.ts`:
   * Bump the curated scenario count assertion from `8` to `9`, covering category filtering, open-source required/optional flags, 7-dimension rendering, and SSR tests;
   * Pass `pnpm --filter @ai-workspace-lab/xworkmate-ui typecheck` and `pnpm --filter @ai-workspace-lab/xworkmate-ui test`.

### Phase C: Multi-Domain Launch & Compliance Regression Gates

* **Crawler & Edge Verification**: `Googlebot`, `AdsBot-Google`, and `OAI-AdsBot` return HTTP `200` on core landing pages plus `/sitemap.xml`, `/robots.txt`, and `/llms.txt`, with edge concurrency rate limiting exempting static sitemaps and bot manifest routes.
* **Homepage Compliance Probe**: Homepage acceptance script passes every check — allowing only approved cross-site jumps, zero dead external links, and complete privacy/terms/contact/deletion entrypoints.
* **Canary Rollout**: Complete live post-check verification after GitOps + Flagger Canary promotes to `Succeeded`.

---

## 9. Web Agent Readiness 4-Layer, 21-Item Policy & Acceptance Checklist

Paired with the required core skill `web-agent-readiness`, websites and multi-domain SaaS matrices should implement the **4-layer, 21-item** open protocol baseline under **"origin-native first (zero paid plan lock-in), edge enhancement optional, dual-channel testable"**. The tables and checklists below cover all 21 items for direct use by `visibility-ads-auditor` baseline checks, `frontend-seo-builder` implementation, and `release-gatekeeper` launch sign-off.

### 9.1 Level 1 · Quick Wins (5 Items · High-ROI Must-Haves)

| Check Item | Priority | Protocol / Endpoint / Signal | Engineering Implementation Key Points | Acceptance Gate |
| :--- | :--- | :--- | :--- | :--- |
| `Markdown Negotiation` | `Must-Have` | Request header `Accept: text/markdown` | Origin Next.js / OpenNext / Worker middleware routes `Accept: text/markdown` to an internal renderer (excluding private prefixes like `/api/**` and `/panel/**`), returning clean Markdown + `x-markdown-tokens` + `Vary: Accept` with zero Pro+ CDN plan requirement | `curl -H "Accept: text/markdown"` returns `200 text/markdown; charset=utf-8` with `Vary: Accept`, `x-markdown-tokens`, and `Content-Signal`; `Accept: text/html` and `/api/**` remain unaffected |
| `robots.txt` | `Must-Have` | `GET /robots.txt` (RFC 9309) | Origin reliably outputs rules for the current Host, declaring `Sitemap:` and public/private path boundaries | Returns `HTTP 200` with `text/plain; charset=utf-8`; `isitagentready.com` `robotsTxt` is `pass` |
| `Sitemap` | `Must-Have` | `GET /sitemap.xml` (Sitemaps XML) | `<loc>` strictly matches the current public Host Canonical Origin, includes valid `<lastmod>`, and uses sensible caching to avoid rate limits | Returns `HTTP 200` with `application/xml`; `isitagentready.com` `sitemap` is `pass` |
| `AI Crawler Rules` | `Must-Have` | Explicit AI UA rules in `robots.txt` | Explicitly differentiate allowed vs. blocked major AI crawlers (`GPTBot`, `OAI-SearchBot`, `Google-Extended`, `ClaudeBot`, `CCBot`, etc.) and align with Cloudflare AI Crawl Control policies | `robots.txt` rules are clear and unambiguous; critical ad/search crawlers are not blocked by mistake |
| `Content Signals` | `Must-Have` | `contentsignals.org` (`Content-Signal` header & `robots.txt` directive) | Explicitly state content usage boundaries, e.g. `Content-Signal: ai-train=no, search=yes, ai-input=yes` (or `search=yes,ai-train=no,use=reference`) | Valid `Content-Signal` directive is parseable from both Markdown response headers and `robots.txt` |

- [ ] **1.1 Markdown Negotiation**: Origin middleware + internal Markdown renderer returns `200 text/markdown; charset=utf-8`, `x-markdown-tokens`, and `Vary: Accept`, with zero paid CDN plan dependency and private/API paths excluded from negotiation.
- [ ] **1.2 robots.txt**: `GET /robots.txt` conforms to RFC 9309, returns `HTTP 200 text/plain`, and points to the authoritative `Sitemap`.
- [ ] **1.3 Sitemap**: `GET /sitemap.xml` returns `HTTP 200 application/xml`, with every `<loc>` aligned to the current Host canonical.
- [ ] **1.4 AI Crawler Rules**: `robots.txt` explicitly declares allow/block rules for AI crawlers, consistent with Cloudflare AI Crawl Control telemetry.
- [ ] **1.5 Content Signals**: Both `robots.txt` and Markdown response headers declare `contentsignals.org` usage signals (`ai-train` / `search` / `ai-input` or `use=reference`).

### 9.2 Level 2 · Technical Foundations (3 Items · Priority Rollout)

| Check Item | Priority | Protocol / Endpoint / Signal | Engineering Implementation Key Points | Acceptance Gate |
| :--- | :--- | :--- | :--- | :--- |
| `API Catalog` | `Priority` | `GET /.well-known/api-catalog` (RFC 9727) | Return `Content-Type: application/linkset+json; charset=utf-8`, listing `service-desc`, `service-doc`, and `status` links anchored to the current public Origin | `HTTP 200` + `application/linkset+json` + valid JSON linkset structure with proper CORS headers |
| `Link Headers` | `Priority` | Public HTML `Link` response header (RFC 8288) | Emit `rel="api-catalog"`, `rel="service-doc"`, `rel="describedby"`, `rel="agent-card"` discovery relations on the homepage and public HTML responses; guard against Nginx / CDN static cache or preload rewrites stripping headers | `curl -sSI https://<host>/` reliably returns multiple RFC 8288 `Link` relations with self-referential Origin |
| `Auth.md` | `Priority` | `GET /auth.md` | Return public Agent authentication documentation (`text/markdown`) guiding OAuth 2.0 + PKCE / Scoped API Token, rate limits, public scopes, and sandbox endpoints; never expose private keys, secrets, or internal routes | `HTTP 200 text/markdown; charset=utf-8`, containing auth guidance & rate-limit details, passing zero-credential-leak scans |

- [ ] **2.1 API Catalog**: `GET /.well-known/api-catalog` returns RFC 9727 `application/linkset+json` listing `service-desc` / `service-doc` / `status`.
- [ ] **2.2 Link Headers**: Homepage and public HTML responses preserve RFC 8288 `Link` headers (`api-catalog`, `service-doc`, `describedby`, `agent-card`) unstripped by edge caching or preload rewrites.
- [ ] **2.3 Auth.md**: `GET /auth.md` is live, detailing OAuth / API Token onboarding, rate limits, and sandbox endpoints with zero secret or internal endpoint leaks.

### 9.3 Level 3 · Advanced Integration (8 Items · P1 / P2 Tiered)

#### 9.3.1 P1 (Strongly Recommended, 5 Items)

| Check Item | Priority | Protocol / Endpoint / Signal | Engineering Implementation Key Points | Acceptance Gate |
| :--- | :--- | :--- | :--- | :--- |
| `OAuth Discovery` | `P1` | `/.well-known/oauth-authorization-server` (RFC 8414) & `/.well-known/openid-configuration` (OIDC 1.0) | Reuse or reverse-proxy unified identity center metadata declaring `issuer`, `authorization_endpoint`, `token_endpoint`, `jwks_uri`, and PKCE `S256` | Both endpoints return `HTTP 200 application/json`; `isitagentready.com` `oauthDiscovery` is `pass` |
| `OAuth Protected Resource` | `P1` | `/.well-known/oauth-protected-resource` (RFC 9728) | Declare `resource` (current public Origin), `authorization_servers`, `scopes_supported`, and `resource_documentation` | Returns `HTTP 200 application/json`; `isitagentready.com` `oauthProtectedResource` is `pass` |
| `A2A Agent Card` | `P1` | `/.well-known/agent-card.json` (retain `/.well-known/agent.json` compat alias) | Include `name`, `version`, `description`, `supportedInterfaces`, `capabilities`, and `skills` for A2A Agent Mesh | Returns `HTTP 200 application/json` with non-empty `supportedInterfaces`; `a2aAgentCard` is `pass` |
| `Skills Index` | `P1` | `/.well-known/agent-skills/index.json` (RFC v0.2.0) | Set `$schema` to `https://schemas.agentskills.io/discovery/0.2.0/schema.json`; declare `type` (`"skill-md"` or `"archive"`) and live-computed `digest: "sha256:{hex}"` per item mapped to open-source skill repos | Returns `HTTP 200 application/json`, reachable URLs, matching SHA-256 checksums; `agentSkills` is `pass` |
| `MCP Server Card` | `P1` | `/.well-known/mcp/server-card.json` (SEP-1649) | Declare `serverInfo`, Streamable HTTP `endpoint`, and `capabilities`; never fabricate dead links when live MCP transport is unavailable | Returns `HTTP 200 application/json` aligned with real MCP capabilities; `mcpServerCard` is `pass` |

- [ ] **3.1 OAuth Discovery (`P1`)**: `/.well-known/oauth-authorization-server` and `/.well-known/openid-configuration` return full RFC 8414 / OIDC 1.0 metadata reusing or proxying the unified identity center.
- [ ] **3.2 OAuth Protected Resource (`P1`)**: `/.well-known/oauth-protected-resource` accurately declares `resource`, `authorization_servers`, and `scopes_supported`.
- [ ] **3.3 A2A Agent Card (`P1`)**: Canonical endpoint `/.well-known/agent-card.json` (with `supportedInterfaces`) and compatibility alias `/.well-known/agent.json` both return `200 JSON` for A2A Agent Mesh.
- [ ] **3.4 Skills Index (`P1`)**: `/.well-known/agent-skills/index.json` strictly complies with RFC v0.2.0 (`$schema`, `type`, `digest: "sha256:{hex}"`) mapping accurately to open-source skill repos.
- [ ] **3.5 MCP Server Card (`P1`)**: `/.well-known/mcp/server-card.json` complies with SEP-1649, declaring `serverInfo`, Streamable HTTP `endpoint`, and real `capabilities`.

#### 9.3.2 P2 (Evaluate on Demand, 3 Items)

| Check Item | Priority | Protocol / Endpoint / Signal | Engineering Implementation Key Points | Acceptance Gate |
| :--- | :--- | :--- | :--- | :--- |
| `WebMCP` | `P2` | Browser `navigator.modelContext.registerTool()` + `AbortController` | Best suited for interactive utility pages like node diagnostics, latency checks, or pricing calculators; optional on pure static marketing pages | Target interactive page registers tools and cleans up on unmount via `AbortController`; `webMcp` is `pass` |
| `Web Bot Auth` | `P2` | `/.well-known/http-message-signatures-directory` (RFC 9421) | Publish compliant public-key JWKS; outbound/first-party bots sign requests with `Signature-Agent` and `Signature-Input` headers | Directory endpoint returns valid JWKS (≥1 public key) and outbound signatures validate; `webBotAuth` is `pass` |
| `DNS-AID` | `P2` | `_agents` namespace `SVCB` / `HTTPS` records + `keyNNNNN` + **DNSSEC** | Publish ServiceMode records under `_index._agents.<domain>` / `_a2a._agents.<domain>` (with `alpn`, `port`, experimental `keyNNNNN`) with DNSSEC enabled for zero-hop service discovery | DoH query returns ServiceMode record with valid AD (DNSSEC) bit; `dnsAid` is `pass` |

- [ ] **3.6 WebMCP (`P2`)**: Evaluate registering `navigator.modelContext.registerTool()` + `AbortController` on node diagnostics/pricing calculator pages (skip as needed on static marketing pages).
- [ ] **3.7 Web Bot Auth (`P2`)**: Publish JWKS at `/.well-known/http-message-signatures-directory` and attach RFC 9421 `Signature-Agent` / `Signature-Input` to outbound Agent/Bot requests.
- [ ] **3.8 DNS-AID (`P2`)**: Publish `SVCB`/`HTTPS` ServiceMode records (with `keyNNNNN`) under authoritative DNS `_agents` and enable **DNSSEC**.

### 9.4 Optional · Commerce (5 Items · Non-Penalized, Evaluate by Monetization Stage)

> [!NOTE]
> These 5 items do not deduct from the core Agent Readiness score. They may be deferred during Stripe subscription stages; once usage-based API billing or Agent self-serve plan purchasing opens, **prioritize evaluating `x402 Protocol` + `ACP`**.

| Check Item | Priority | Protocol / Positioning | Commercial Rollout Guidance |
| :--- | :--- | :--- | :--- |
| `ACP` | `Optional` | Agentic Commerce Protocol (agent-oriented catalog & checkout sessions) | Evaluate alongside `x402` first when opening agent self-serve subscriptions or upgrades |
| `AP2 Protocol` | `Optional` | Agent Payments Protocol (Mandate-based delegated payments) | Adopt when enterprise delegated agent billing and quota auditing are needed |
| `MPP` | `Optional` | Machine Payments Protocol (machine micropayment negotiation) | Adopt on demand for high-frequency micro-billing machine calls |
| `UCP` | `Optional` | Universal Commerce Protocol (cross-channel product & fulfillment discovery) | Evaluate when expanding to multi-channel distribution / aggregated catalogs |
| `x402 Protocol` | `Optional` | HTTP `402 Payment Required` + `PAYMENT-REQUIRED` / `x402` settlement headers | **Prioritize rollout** when launching pay-per-call APIs (e.g., proxy check / GEO scan APIs) |

- [ ] **4.1 ACP (`Optional`)**: Evaluate agentic checkout sessions (defer during Stripe subscription phase; prioritize with `x402` when opening agent self-serve purchasing).
- [ ] **4.2 AP2 Protocol (`Optional`)**: Evaluate Mandate-based delegated payments (adopt on demand in monetization phase 2).
- [ ] **4.3 MPP (`Optional`)**: Evaluate machine micropayment negotiation (adopt on demand).
- [ ] **4.4 UCP (`Optional`)**: Evaluate cross-channel unified commerce discovery (adopt on demand).
- [ ] **4.5 x402 Protocol (`Optional`)**: Evaluate HTTP `402`-based usage-based API billing (prioritize with `ACP` when opening pay-per-call APIs).

### 9.5 Multi-Surface Edge Topology Comparison

In a multi-domain production matrix, different domains sit behind distinct edge layers and static offload stacks. Applying a single origin routing assumption across every surface creates subtle failures where "the origin Pod returns 200, yet the public edge still returns 404 or strips negotiation headers." Diagnose and modify strictly per the following three-surface topology:

| Production Entrypoint Domain | Actual Edge & Origin Path | Core Routing / Offload Traits | High-Frequency Failure Modes | Change & Release Constraints |
| :--- | :--- | :--- | :--- | :--- |
| **`www.svc.plus`** | Cloudflare orange-cloud -> `frontend-router` -> OpenNext `frontend-ssr-public-prod` (Cloudflare Worker) | Responses typically carry `x-opennext: 1` and `x-frontend-route: ssr-public`; Cloudflare Worker executes SSR and edge dispatch directly | Updating only K3s HelmRelease without rebuilding/redeploying the OpenNext Worker leaves `/auth.md` and `/.well-known/*` stale or 404 on `www.svc.plus` | Every routing, middleware, or cache-header change targeting `www.svc.plus` must rebuild and deploy the OpenNext `frontend-ssr-public-prod` Worker and verify Worker version parity with `frontend-router` |
| **`xworktech.com` / `xconnect.svc.plus`** | DNS-Only (grey-cloud, direct to origin IP) -> K3s Pod `nginx` `try_files` static front -> `@frontend_server` (Next.js) | `server: nginx/...`, `dig +short` resolves to origin public IP; requests hit Nginx static `try_files` on disk first, proxying misses to `@frontend_server` | 1) Nginx serves `/` directly from static disk or omits `Accept` from cache key, bypassing `@frontend_server` `Accept: text/markdown` negotiation and stripping dynamic `Link` headers; 2) DNS-Only bypasses Cloudflare orange-cloud so no edge-injected `Content-Signal` is added | 1) Never assume Cloudflare injects headers automatically — origin must emit full protocol headers and `/robots.txt` directives; 2) Ensure Nginx forwards `Accept: text/markdown`, dynamic `/` `Link` headers, and `/.well-known/*` to `@frontend_server` or explicitly sets `Vary: Accept` with cache bypass; 3) Troubleshoot by comparing Pod-local `127.0.0.1` vs. public edge |
| **`console.svc.plus`** | Traefik `prod-console-static-hybrid` (Fluxgate static offload) -> `web-saas-console` | Traefik IngressRoute / Fluxgate performs hybrid static asset offload and forwards dynamic requests to `web-saas-console` | Static offload rules or path-matching precedence hijack public discovery routes or strip discovery/negotiation headers on the console entrypoint; forgetting to sync GitOps routing leaves the hybrid layer serving stale static assets | 1) Changes on `console.svc.plus` must inspect both `web-saas-console` app code and GitOps Traefik `prod-console-static-hybrid` Fluxgate split/Header middleware configs; 2) Strictly isolate `/.well-known/*` and `/auth.md` from private backend routes (`/api/**`, `/panel/**`) so opening public metadata never weakens console auth boundaries |

> [!IMPORTANT]
> **Three-Surface Modification Red Lines & Full-Traffic Fallback Invariant**:
> 1. **VPS `prod-k3s-v6` Full-Traffic Fallback Principle (Full-Traffic Fallback vs. Edge Offload)**: Frontend and core services on the self-hosted VPS (`prod-k3s-v6`) **must remain capable of serving 100% of traffic for all 4 public domains (`www.svc.plus`, `xworktech.com`, `xconnect.svc.plus`, `console.svc.plus`)** — including Ingress/Traefik `Host()` rules & TLS SAN coverage, dynamic `middleware.ts` content negotiation, `Link` headers, and every `/.well-known/*` endpoint. **Traefik Fluxgate, Cloudflare Pages, and Cloudflare OpenNext Workers handle static offload and load balancing only**; never assume the edge can substitute for origin completeness or leave origin unable to serve traffic independently if offload fails.
> 2. **Three-Surface Troubleshooting & Acceptance Boundary**: Never modify edge configs before confirming which routing chain owns a domain; DNS-Only domains (`xworktech.com`, `xconnect.svc.plus`) do not appear in Cloudflare Dashboard's proxied diagnostic main list (forcing `?hostname=` falls back to the apex domain), so acceptance must rely on **origin/public `curl` dual-channel matrix + direct VPS `--resolve` fallback check + `POST https://isitagentready.com/api/scan`**.

---

### 9.6 `isitagentready.com` Protocol Alignment Details & Practical Pitfalls

During live integration against the `isitagentready.com` open scanner and Cloudflare Agent Readiness baseline, six protocol, edge-middleware, and caching details repeatedly tripped up deployments and must be enforced as mandatory code/config checks:

1. **A2A Agent Card Dual Paths & Required `supportedInterfaces` Field**:
   * Serve both the compatibility endpoint `GET /.well-known/agent.json` and canonical endpoint `GET /.well-known/agent-card.json` from origin (both `HTTP 200 application/json`).
   * The JSON payload must contain a non-empty **`supportedInterfaces`** field (alongside `name`, `version`, `description`, `capabilities`, and `skills`) to avoid failing A2A v0.3+ interface discovery checks.
2. **`/auth.md` First-Line Heading (`# Auth.md`) & Self-Contained Registration Flow (`authMd`)**:
   * The first H1 heading of `GET /auth.md` must explicitly contain **`# Auth.md`** (e.g., `# Auth.md — Authentication & Access Guide`), or scanners trigger **`check.authMd.headingMissing`**.
   * When an upstream unified identity center (e.g., `accounts.svc.plus`) does not yet expose complete `agent_auth` AS metadata, scanners fail with `agent_auth metadata was not found`. Populate **self-contained registration/auth endpoint details (`registrationEndpoints` and credential markers)** inside `/auth.md` so it reliably passes `check.authMd.detected` while retaining `Content-Type: text/markdown; charset=utf-8` and zero credential leaks.
3. **Origin `/robots.txt` Proactively Emits `Content-Signal` for DNS-Only Domains**:
   * Domains proxied via Cloudflare orange-cloud with AI Crawl Control can receive edge-injected policy hints, but **DNS-Only grey-cloud domains** (direct to K3s origin) completely bypass Cloudflare's edge proxy.
   * Therefore, the origin `/robots.txt` route must proactively and reliably output the standard `Content-Signal` directive: `Content-Signal: search=yes, ai-input=yes, ai-train=no`, matching the `Content-Signal` header on Markdown negotiation responses.
4. **Exempt Markdown Negotiation Requests from `s-maxage=3600` in `next.config.mjs`**:
   * If `next.config.mjs` `headers()` injects `Cache-Control: public, max-age=..., s-maxage=3600` globally across public pages without strict per-`Accept` cache sharding at the edge CDN/proxy, `text/html` and `text/markdown` overwrite each other in shared cache slots (**cross-format cache poisoning**).
   * **Fix Standard**: Use `missing` / `has` matchers in `next.config.mjs` (matching `Accept` containing `text/markdown`) or a dedicated negotiation header policy to **exempt Markdown negotiation requests from `s-maxage=3600`**, and ensure both HTML and Markdown responses always carry `Vary: Accept`.
5. **OpenNext Worker `x-forwarded-host` Overwrite Trap Behind `frontend-router`**:
   * `frontend-router` strips the upstream `host` header per `HOP_BY_HOP_HEADERS` and sets `X-Forwarded-Host: <public_host>`, yet `@opennextjs/aws` (`.open-next/middleware/handler.mjs`) overwrites `"x-forwarded-host"` with `result.internalEvent.headers.host` (`undefined`), causing server-side Host parsing to fall back to the default domain and breaking **self-referential Origin checks** on Canonical, `api-catalog`, `oauth-protected-resource`, and `agent-card.json`.
   * **Fix Standard**: Post-process `.open-next/middleware/handler.mjs` inside the OpenNext boundary build script (`scripts/build-open-next-boundary.mjs`) to prefer `headers["x-forwarded-host"] || headers.host || new URL(url).host`.
6. **Bypass Routing for Nginx `try_files` and Traefik Fluxgate Static Offload**:
   * For `nginx`-fronted static sites, bypass local static `try_files` for `/`, `/products/*`, and `Accept: text/markdown` directly to `@frontend_server` while preserving `Vary: Accept` and RFC 8288 `Link` headers.
   * For Traefik Fluxgate static offload (e.g., `prod-console-static-hybrid`), route `Accept: text/markdown` around static offload straight to the app Pod, and inject complete RFC 8288 `Link` discovery headers and `Vary: Accept` onto offloaded HTML responses.

---

### 9.7 Live Baseline Measurements & Edge Troubleshooting Notes (2026-12-18 Run)

The `2026-12-18` multi-surface baseline probe exposed three classic edge-layer and deployment-sync skews that future deliveries and patrols must enforce as mandatory regression gates:

1. **Direct Origin Pod vs. Public `nginx/1.22.1` Root-Path Cache Stripping**:
   * **Observed Symptom**: Direct probes against the `prod-k3s-v6` application Pod showed healthy `Accept: text/markdown` responses and RFC 8288 `Link` discovery headers from origin middleware; however, requests to `/` through public `nginx/1.22.1` hit root static/proxy cache and **stripped both the `Accept: text/markdown` negotiation branch and `Link` headers**, returning cached pure HTML with missing discovery headers to scanners and Agents.
   * **Fix & Verification**: Explicitly include `Accept` in the edge Nginx / CDN cache key (or configure `proxy_cache_bypass` / `Vary: Accept` passthrough for `Accept: text/markdown` and HTML routes carrying dynamic `Link` headers), and prohibit any rewrite or preload optimizer from overwriting or truncating `Link` headers.
2. **`www.svc.plus` OpenNext Worker Deployment Sync Gap (`frontend-ssr-public-prod`)**:
   * **Observed Symptom**: Several route and header updates had landed in app source code, yet the OpenNext Worker backing `www.svc.plus` (`frontend-ssr-public-prod`) had not synced the latest build artifact, creating behavioral drift between the K3s origin and Cloudflare Worker edge.
   * **Fix & Verification**: After every multi-surface release, verify deployment version/SHA parity across both K3s origin and the `frontend-ssr-public-prod` Worker so `/.well-known/*`, `/auth.md`, and `Accept: text/markdown` behave identically on all edge nodes.
3. **Dual-Channel Acceptance & Cloudflare Diagnostics Loop**:
   * **Local / Origin Channel**: Run `curl -sS -D - -H "Accept: text/markdown"` and the full `/.well-known/*` probe suite comparing **Pod/origin direct** vs. **public domain entrypoint** on HTTP status, `Content-Type`, `Vary: Accept`, `x-markdown-tokens`, and `Link` headers.
   * **External Scanner Channel**: Call `POST https://isitagentready.com/api/scan` to verify public endpoints and Level 1–3 scan results, cross-checking with **Cloudflare Diagnostics** (cache status, AI Crawl Control logs, WAF blocks, and Edge Worker response headers) to pinpoint edge stripping or rate limiting before signing off.

---

### 9.8 Historical Case Study · Agent Teams 4-Role Field Record & Quadruple Verification Matrix (2026-12-18 Finalized)

> [!NOTE]
> **Historical Delivery Status (original release only)**: All four domains (`www.svc.plus`, `xworktech.com`, `xconnect.svc.plus`, `console.svc.plus`) completed application fixes (Portal PR `#631`–`#634`), immutable build Release `prod-release-agent-readiness-2026.12.18-r4`, OpenNext Worker (`frontend-ssr-public-prod`) rebuild/deploy, and GitOps (`#1201`, `#1202`) Flagger Canary promotion on `2026-12-18`. Gate 1 (4×13 live HTTP matrix), Gate 2 (`isitagentready.com` 4-domain `12/12 Agent-Native`), and Gate 4 (VPS `prod-k3s-v6` full-traffic fallback direct probe) passed **100%**; Gate 3 (Cloudflare Dashboard GUI rescan) captured the `-r3` baseline (L1 `5/5`, L2 `2/3`, L3 `6/8`), and after `-r4` fixed `authMd`, same-engine `isitagentready.com` retesting passed all checks — only the final GUI panel click was left pending because the host macOS screen was locked (`screen_locked`).

#### 9.8.1 Four-Role Field Execution Record

| Agent Teams Role | Execution Stage & Status | Core Outputs & Key Findings |
| :--- | :--- | :--- |
| **1. `visibility-ads-auditor`** | **Completed** | Executed initial 4-domain probes, `isitagentready.com` scans, and Cloudflare Diagnostics baseline inventory; isolated Pod-direct vs. public `nginx/1.22.1` cache stripping, `frontend-ssr-public-prod` sync lag, `check.authMd.headingMissing`, missing A2A `supportedInterfaces`, and missing DNS-Only `Content-Signal`. |
| **2. `web-product-architect`** | **Completed** | Mapped the 3-surface production edge topology and **VPS `prod-k3s-v6` full-traffic fallback invariant** (FluxGate / CF Pages / Workers as edge offload only); aligned `isitagentready.com` protocol contracts, OpenNext `x-forwarded-host` preservation, and `/auth.md` self-contained registration flow specs. |
| **3. `frontend-seo-builder`** | **Completed (merged & released)** | Merged Portal PR `#631` (`b229fd6`), `#632` (`2d9be5a9`), `#633` (`f49b5c8`), and `#634` (`bb6033d`); released immutable `-r4` image & OpenNext `v1fedb8b2`; merged GitOps PR `#1201` (`41779b60`) and `#1202` (`86d6723f`), completing Nginx `$prefers_markdown`, FluxGate bypass, `prod-platform-routes` 4-domain fallback, and Flagger Canary `Succeeded`. |
| **4. `release-gatekeeper`** | **Completed quadruple verification** | Completed the 4×13 live HTTP matrix (including 6 alternating HTML/Markdown hits on `www.svc.plus` with zero cache poisoning), `isitagentready.com` 4-domain `12/12 Agent-Native` scans, local `prod-k3s-v6` 4-domain fallback checks, plus Cloudflare Dashboard `-r3` rescan comparison and honest recording of `-r4` `screen_locked`. |

#### 9.8.2 Fix PRs & Release Version Index

| Target Plane / Repo | Domains Covered | Merged Fix PRs | Release Tag / Image Digest / Worker Version | Release & Canary Status |
| :--- | :--- | :--- | :--- | :--- |
| **App Origin (`ai-workspace-services/portal`)** | All 4 domains (shared origin capabilities) | [PR #631](https://github.com/ai-workspace-services/portal/pull/631) (`b229fd6`), [PR #632](https://github.com/ai-workspace-services/portal/pull/632) (`2d9be5a9`), [PR #633](https://github.com/ai-workspace-services/portal/pull/633) (`f49b5c8`), [PR #634](https://github.com/ai-workspace-services/portal/pull/634) (`bb6033d`) | Tag `prod-release-agent-readiness-2026.12.18-r4` ([Build Run `50268554587`](https://github.com/ai-workspace-services/portal/actions/runs/50268554587)); GHCR: `ghcr.io/ai-workspace-services/console:prod-release-agent-readiness-2026.12.18-r4@sha256:fdd3fa69c68a5c4b196c589aa18941d6fce7beb23d357a194a0c77f0becf021c` | **Released** (immutable Digest pinned) |
| **Cloudflare Edge Worker (`frontend-ssr-public-prod`)** | `www.svc.plus` | Rebuilt & deployed from `origin/main` (`bb6033d`, including PR #633 `x-forwarded-host` fix & PR #634 `/auth.md` fix) | Worker: `frontend-ssr-public-prod`, Version ID `1fedb8b2-c6d7-494d-b4b1-74bdf4a138a6` (`PORTAL_RELEASE_TAG=bb6033d823778444-cf-edge`) | **Live** (`200`, self-referential `https://www.svc.plus`) |
| **GitOps / Ingress / Nginx (`ai-workspace-infra/gitops`)** | `xworktech.com`, `xconnect.svc.plus`, `console.svc.plus`, and `prod-k3s-v6` 4-domain fallback | [PR #1201](https://github.com/ai-workspace-infra/gitops/pull/1201) (`41779b60`), [PR #1202](https://github.com/ai-workspace-infra/gitops/pull/1202) (`86d6723f`) | `HelmRelease web-saas-prod` (`web-saas.v128`, `Ready: True`); Primary Pod `web-saas-console-primary-d45fdf88b-b5v7m` | **Flagger Canary `Succeeded`** (`2026-12-18T09:51:14Z`) |

#### 9.8.3 4×13 Live Probe Verification Matrix (Gate 1 All Green)

> Acceptance criterion: 4 target domains × 13 core endpoint/negotiation probes all return **`HTTP 200`**, strictly self-reference the current public Origin, and **6 consecutive alternating requests** for `Accept: text/html` and `Accept: text/markdown` on `www.svc.plus` show zero cache poisoning.

| # | Probe Endpoint / Request | `www.svc.plus` | `xworktech.com` | `xconnect.svc.plus` | `console.svc.plus` | Live Verification Evidence |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `GET /` (`Accept: text/html`) | ✅ `200` | ✅ `200` | ✅ `200` | ✅ `200` | `200 text/html`, full 4/4 RFC 8288 `Link` relations + `Vary: Accept` |
| 2 | `GET /` (`Accept: text/markdown`) | ✅ `200` (479 tokens) | ✅ `200` (490 tokens) | ✅ `200` (496 tokens) | ✅ `200` (483 tokens) | `200 text/markdown; charset=utf-8`, `Vary: Accept`, zero `s-maxage=3600` poisoning |
| 3 | `GET /` (RFC 8288 `Link` response header) | ✅ 4/4 rels | ✅ 4/4 rels | ✅ 4/4 rels | ✅ 4/4 rels | Carries `api-catalog`, `describedby`, `authenticate`, and `service-meta` |
| 4 | `GET /robots.txt` | ✅ `200` | ✅ `200` | ✅ `200` | ✅ `200` | `200 text/plain` + valid `Sitemap:` + `Content-Signal: search=yes, ai-input=yes, ai-train=no` |
| 5 | `GET /sitemap.xml` | ✅ `200` | ✅ `200` | ✅ `200` | ✅ `200` | `200 application/xml` + `<loc>` aligned with current Host canonical |
| 6 | `GET /llms.txt` | ✅ `200` | ✅ `200` | ✅ `200` | ✅ `200` | `200 text/plain` + site navigation summary matching current domain |
| 7 | `GET /auth.md` | ✅ `200` | ✅ `200` | ✅ `200` | ✅ `200` | `200 text/markdown` + `# Auth.md` H1 + self-contained `accounts.svc.plus` registration flow, zero credential leaks |
| 8 | `GET /.well-known/api-catalog` | ✅ `200` | ✅ `200` | ✅ `200` | ✅ `200` | `200 application/linkset+json` + `anchor` self-referencing current domain |
| 9 | `GET /.well-known/oauth-authorization-server` | ✅ `200` | ✅ `200` | ✅ `200` | ✅ `200` | `200 application/json` + RFC 8414 unified identity metadata |
| 10 | `GET /.well-known/oauth-protected-resource` | ✅ `200` | ✅ `200` | ✅ `200` | ✅ `200` | `200 application/json` + RFC 9728 `resource` self-referencing current domain |
| 11 | `GET /.well-known/agent.json` & `agent-card.json` | ✅ `200` | ✅ `200` | ✅ `200` | ✅ `200` | Both return `200 application/json` + non-empty `supportedInterfaces` + `url` self-referencing current domain |
| 12 | `GET /.well-known/agent-skills/index.json` | ✅ `200` | ✅ `200` | ✅ `200` | ✅ `200` | `200 application/json` + RFC v0.2.0 `$schema` & `sha256` verification |
| 13 | `GET /.well-known/mcp/server-card.json` | ✅ `200` | ✅ `200` | ✅ `200` | ✅ `200` | `200 application/json` + SEP-1649 `serverInfo` & `endpoint` |

#### 9.8.4 `isitagentready.com` External Scan (Gate 2) vs. Cloudflare Dashboard Rescan (Gate 3)

| Target Domain | Access Mode | `isitagentready.com` Pre-Fix -> Post `-r4` | Level 1–3 Key Fix Status (`-r4`) | Cloudflare Dashboard Rescan Score (Proxied Domains Only) |
| :--- | :--- | :---: | :--- | :--- |
| **`www.svc.plus`** | Cloudflare proxied (OpenNext Worker) | Baseline missing `/auth.md`, `/.well-known/*`, Markdown negotiation & `Link` headers -> **`level: 5 (Agent-Native)`, 12/12 target checks `pass`** | `robotsTxt` / `sitemap` / `contentSignals` / `markdownNegotiation` / `linkHeaders` / `apiCatalog` / `authMd` (`check.authMd.detected`) / `oauthDiscovery` / `oauthProtectedResource` / `a2aAgentCard` / `agentSkills` / `mcpServerCard` all green; `webMcp` (2 tools) and `searchForAgents` also `pass` | `-r3` GUI rescan measured: **L1 `5/5`, L2 `2/3`, L3 `6/8`** (only `Auth.md` lacked `agent_auth` at the time); after `-r4` (PR #634) added self-contained registration flow, same-engine verification turned `authMd` to **`pass`** (12/12); final `-r4` GUI screenshot click blocked by host macOS `screen_locked` |
| **`xworktech.com`** | DNS-Only (grey-cloud direct to origin) | Baseline failed `markdownNegotiation`, `linkHeaders`, `a2aAgentCard`, `authMd`, `contentSignals` -> **`level: 5 (Agent-Native)`, 12/12 target checks `pass`** | All 12/12 core checks `pass` (including origin-generated `contentSignals` & `authMd` `check.authMd.detected`) | `N/A (DNS-Only grey-cloud domain, equivalently verified via isitagentready.com API + dual-channel curl)` |
| **`xconnect.svc.plus`** | DNS-Only (grey-cloud direct to origin) | Baseline failed `markdownNegotiation`, `linkHeaders`, `a2aAgentCard`, `authMd`, `contentSignals` -> **`level: 5 (Agent-Native)`, 12/12 target checks `pass`** | All 12/12 core checks `pass` (including origin-generated `contentSignals` & `authMd` `check.authMd.detected`) | `N/A (DNS-Only grey-cloud domain, equivalently verified via isitagentready.com API + dual-channel curl)` |
| **`console.svc.plus`** | Cloudflare proxied / Traefik Fluxgate hybrid offload | Baseline failed `markdownNegotiation`, `linkHeaders`, `a2aAgentCard`, `authMd` -> **`level: 5 (Agent-Native)`, 12/12 target checks `pass`** | All 12/12 core checks `pass` (Fluxgate bypass for Markdown + Header middleware injecting `Link`/`Vary: Accept`) | Apex-domain policies and `-r4` same-engine scan all green; `console.svc.plus` fully verified by `isitagentready.com` (12/12 `pass`) + public/VPS dual channels |

#### 9.8.5 VPS `prod-k3s-v6` Full-Traffic Fallback Direct Verification (Gate 4 All Green)

> Verification method: On `prod-k3s-v6` directly, run `curl --resolve <host>:443:127.0.0.1` to bypass local TUN / Cloudflare edge proxies and hit the cluster entrypoint directly, proving that even if all Cloudflare Workers / Pages edge offloads go offline, the VPS origin can independently serve full traffic for all 4 domains.

| Target Domain | Fallback Ingress / TLS Match | HTML + `Link` / `Vary: Accept` | `Accept: text/markdown` | `/robots.txt` (`Content-Signal`) & `/auth.md` | `7` `/.well-known/*` Endpoints |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`www.svc.plus`** | `prod-platform-routes` + `console-tls` (`server: nginx/1.22.1`) | ✅ `200` + `Link` | ✅ `200 text/markdown` + `Vary: Accept` | ✅ `200` (`has_reg=True`) | ✅ `7/7` all `200` |
| **`xworktech.com`** | `traefik-routes.yaml` + `brand-console-tls` (`server: nginx/1.22.1`) | ✅ `200` + `Link` | ✅ `200 text/markdown` + `Vary: Accept` | ✅ `200` (`has_reg=True`) | ✅ `7/7` all `200` |
| **`xconnect.svc.plus`** | `xconnect-product-route.yaml` + `console-tls` (`server: nginx/1.22.1`) | ✅ `200` + `Link` | ✅ `200 text/markdown` + `Vary: Accept` | ✅ `200` (`has_reg=True`) | ✅ `7/7` all `200` |
| **`console.svc.plus`** | `prod-platform-routes` + `console-tls` (HTML `/` via FluxGate CF Pages + `Link` header; Markdown & discovery endpoints straight to Pod) | ✅ `200` + `Link` | ✅ `200 text/markdown` + `Vary: Accept` | ✅ `200` (`has_reg=True`) | ✅ `7/7` all `200` |

---

### 9.9 Growth Scenario Practice · Legacy Links to Product Subscriptions

Take a legacy website campaign link carrying source attribution parameters. After visiting the `www` homepage, a user should 307 to the brand site, select XConnect to enter the standalone product site, and finally enter Console when clicking subscribe. If the click targets a legacy blog deep link, Phase 1 must keep opening that article. Redirecting both clicks to the homepage hides missing content and artificially inflates homepage traffic.

| Role | Evidence to Deliver in This Phase |
| --- | --- |
| `visibility-ads-auditor` | Compare pre- vs. post-migration landing success rate, product CTR, login return success rate, and subscription conversion rate segmented by source, language, and device. Use deduplicated visits as the landing success denominator; do not count 307 hops as new visits or conversions. |
| `web-product-architect` | Separate brand vs. product search intent per the [four-domain entrypoint architecture](../../../../01-console/architecture/public-entrypoints.md). Both sites retain independent canonicals targeting 12/12 Agent-Native as a regression baseline. Console focuses on auth protection & public discovery; `www` focuses on legacy link compatibility. |
| `frontend-seo-builder` | Verify ad final URLs, navigation, and footers. Point new campaigns straight to target content; pass through only approved marketing parameters on legacy links. Verify Console `/` 307s to `/panel` with safe post-login return redirects, avoiding counting login views as conversions. |
| `release-gatekeeper` | Reconcile public edge vs. `prod-k3s-v6` domain by domain per the [migration checklist](../../../../01-console/plans/public-entrypoint-migration.md), recording first hop, final response, discovery endpoints, and Flagger results separately. Keep any gap marked pending verification. |

If legacy link clicks stay steady while login return success drops, audit the redirect chain, source parameters, and session restoration per entrypoint before evaluating campaign performance. Use only aggregated, redacted metrics. Permanent migration, DNS decommissioning, and new ad spend remain outside the current authorization.

---

## 10. Related Documentation Index (Full `xworkmate-dsh-distro` Markdown List)

* **Full summary for this directory (`growth/README.md`)**: [Scenario Whitepaper (growth) Directory & Full `xworkmate-dsh-distro` Markdown Documentation Index (26 Docs)](README.md)
* **Single Source of Truth template**: [`shipyard-kit/dsh-workspace-templates/templates/web-growth-seo-ads-loop`](https://github.com/shipyard-kit/dsh-workspace-templates/tree/main/templates/web-growth-seo-ads-loop)
* **AgentTeams 9-Scenario Overview**: [agent-teams-scenarios/README.md](../README.md)
* **XWorkmate DSH Distro Architecture Overview (`01`–`05`)**: [xworkmate-dsh-distro/README.md](../../README.md)
