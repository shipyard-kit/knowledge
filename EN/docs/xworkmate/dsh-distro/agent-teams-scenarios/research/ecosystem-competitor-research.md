---
title: "Scenario Whitepaper (research): Competitor & Ecosystem Deep Research (ecosystem-competitor-research)"
description: "Technical whitepaper for XWorkmate's 6th curated built-in AgentTeams scenario: parallel Product and Tech research plus Synthesizer matrix integration to analyze UX, plugin marketplaces, extension architectures, and user pain points into an actionable comparison matrix and phased roadmap."
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-scenario-research-ecosystem-competitor-research
status: published
tags:
- xworkmate
- agent-teams
- research
- competitor-analysis
- open-source
- plugin-architecture
- playwright-mcp
- whitepaper
---

# Scenario Whitepaper (`research`): Competitor & Ecosystem Deep Research (`ecosystem-competitor-research`)

> [!NOTE]
> This document is the reference technical whitepaper for **XWorkmate's 6th curated AgentTeams scenario (merged into code)** under the **`research` (Research)** category.
> The scenario definition is single-sourced from `agent-teams-catalog.ts` and `scenario-config-dimensions.ts`, and all default and recommended dependencies follow **MIT open-source/free licensing**.

---

## 1. Background and Scenario Positioning

In the fast-moving landscape of AI desktop clients, agent orchestration platforms, and plugin ecosystems, engineering and product teams planning new slots, plugin marketplaces, or cross-device UX frequently stumble over inefficient research:

1. **UX detached from architecture**: Reviewing marketing pages and screenshots without inspecting underlying extension mechanisms (Skill loading, MCP hosting models, JSON declarative extensibility, and permission sandboxes) leads to copying UI patterns that do not fit the architecture.
2. **Serial manual research is slow and non-reusable**: Opening competitor sites, docs, and GitHub repos one by one leaves fragmented notes that fail to map cleanly onto internal ADRs.
3. **No phased minimum-change roadmap**: Reports stop at feature checklists instead of evaluating existing repo extension slots to propose a prioritized adoption plan.

`ecosystem-competitor-research` pairs **parallel Product UX + Technical/Plugin research with a Synthesizer matrix builder (3-Bot workflow)**, delivering strictly read-only external exploration mapped onto internal architecture in a single review-ready report.

---

## 2. Scenario Metadata (`AgentTeamScenarioTemplate` Contract)

| Field | Contract Value |
| :--- | :--- |
| `id` | `ecosystem-competitor-research` |
| `category` | `research` (English: `Research` / Chinese: `生态调研`) |
| `badgeZh` / `badgeEn` | `生态调研` / `Research` |
| `titleZh` | `竞品与开源生态深度调研` |
| `titleEn` | `Competitor & Ecosystem Deep Research` |
| `summaryZh` | Parallel research across target product UX, plugin marketplaces, extension architecture, and user pain points (Chinese UI copy configured in catalog). |
| `summaryEn` | `Run parallel product UX and technical plugin architecture research to produce an actionable comparison matrix and roadmap.` |
| `deliverableZh` | Multi-dimensional comparison matrix + architecture breakdown + phased adoption roadmap (Chinese UI copy configured in catalog). |
| `deliverableEn` | `Comparison Matrix + Architecture Breakdown + Phased Adoption Roadmap` |
| `hasHumanGate` | `false` (external read-only collection + doc output; no production mutations) |
| `source` | `curated` (built-in curated scenario #6) |

---

## 3. Multi-Bot Collaboration Topology and Boundaries

```mermaid
flowchart LR
    Target["Target Products / Open-Source Docs & URLs"] --> ScoutP["1. scout-product (UX · Parallel Read-Only)"]
    Target --> ScoutT["2. scout-tech (Architecture · Parallel Read-Only)"]
    ScoutP --> Synth["3. synthesizer (Synthesis · Map Slots & Emit Roadmap)"]
    ScoutT --> Synth
    Synth --> Output["docs/ Architecture Docs (Matrix + Minimal Plugin Roadmap)"]
```

### Role Responsibilities and Permission Boundaries

| Role ID | Label (EN) | Permission Boundary | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| `scout-product` | `Scout-Product (UX)` | **External read-only collection** | Analyzes competitor onboarding flows, scenario plazas, mobile/remote companion UX, and recurring user pain points, extracting interaction patterns and funnel traits. |
| `scout-tech` | `Scout-Tech (Architecture)` | **External read-only collection** | Dissects plugin openness in competitors and OSS projects (Skills specs, MCP onboarding, marketplace install mechanics, declarative JSON configs, and OSS licenses) plus reusable interaction protocols. |
| `synthesizer` | `Synthesizer (Synthesis)` | **Read-only code + writes `docs`** | Maps both research streams onto the reference repo's (`xworkmate-app`) existing slots and boundaries, producing a *Comparison Matrix + Architecture Breakdown + Minimal Plugin Adoption Roadmap*. |

> [!NOTE]
> **Research boundary**: `hasHumanGate` is `false` because the reference codebase (`xworkmate-app`) is strictly locked to `readOnly: true`, allowing outputs only inside the architecture documentation workspace (`docs`) with zero mutations to source code or production configs.

---

## 4. Plugin and Skills Dependency List (Open-Source/Free-First)

### 4.1 Plugin Dependencies

| Plugin Name | Flag | Role | License & Attribution | Upstream / Mirror Repo | Cost Notes |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `@nanmicoder/dsh-agent-teams` | `required: true` | 3-Bot parallel collection and matrix synthesis board | **MIT** · `Copyright (c) 2026 Relakkes (NanmiCoder)` | https://github.com/NanmiCoder/dsh-agent-teams (Distro: https://github.com/ai-workspace-lab/dsh-agent-teams) | Open source and free; bundled with XWorkmate |
| `@ai-workspace-lab/dsh-browser-use-bundle` | Recommended | Wraps Playwright MCP (Headless Chromium) and Chrome DevTools MCP for headless doc scraping, page interactions, and rendering verification | **MIT** · `ai-workspace-lab` / `Copyright (c) 2026 DeepSeek` | https://github.com/deepseek-ai/deepseek-harness (Distro: https://github.com/ai-workspace-lab/deepseek-harness) | Open source and free; bundled with XWorkmate |
| `dsh-deja` | Recommended | Searches past research notes, rejected tech choices, and historical architecture context to avoid repeating pitfalls | **MIT** · `Copyright (c) 2026 Vladislav Shulcz` | https://github.com/vshulcz/deja-vu (Distro: https://github.com/ai-workspace-lab/dsh-deja) | Open source and free; bundled with XWorkmate |

### 4.2 Required Skills

| Skill Name | Flag | Core Constraints | License & Attribution | Upstream Archive Location |
| :--- | :---: | :--- | :--- | :--- |
| `harness-workflow` | `required: true` | Iterative engineering closed-loop methodology governing evidence gathering, trade-off analysis, and phased delivery | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/harness-workflow`) |
| `programming-paradigms` | Recommended | Standards for evaluating module boundaries, plugin extension slots, state management, and Twelve-Factor architecture | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/development-standards/programming-paradigms`) |

---

## 5. Workspace Bindings and 7-Dimension Configuration Contract

### 5.1 Bound Workspaces (`workspaces`)

| Workspace ID | Label (EN) | Path Hint (`pathHint`) | Role (`role`) | Read-Only (`readOnly`) |
| :--- | :--- | :--- | :--- | :---: |
| `docs` | `Architecture Docs` | `docs` | `primary` | `false` |
| `xworkmate-app` | `XWorkmate Repo` | `xworkmate-app` | `reference` | `true` |

### 5.2 Seven-Dimension Config Details (`CURATED_SCENARIO_CONFIG_DIMENSIONS['ecosystem-competitor-research']`)

| Dimension | Config Item ID | Contract Details |
| :--- | :--- | :--- |
| **1. Knowledge Bases (`knowledgeBases`)** | `architecture-adrs` | Internal architecture ADRs and slot contracts (`sourceHint: docs/architecture`, `scope: local`, `readOnly: true`) |
| **2. Automations (`automations`)** | `ecosystem-watch` | On-demand competitor and OSS ecosystem research (`schedule: manual`, `owner: xworkmate`, `mode: read-only`) |
| **3. Task Ingestions (`taskIngestions`)** | `browser-research-targets` | Target website and documentation URL collection (`source: dsh-browser-use-bundle`, `triggerType: manual`) |
| **4. Skills (`requiredSkills`)** | — | `harness-workflow` (required), `programming-paradigms` (recommended) |
| **5. MCP Services (`mcpServices`)** | `playwright-mcp` | Playwright MCP Headless browser capture (`endpoint: dsh-experimental-browser-use-playwright-mcp`, `readOnly: true`) |
| **6. Message Channels (`messageChannels`)** | `dsh-research-report` | XWorkmate research report output (`provider: dsh`, `target: docs`) |
| **7. Collaboration Topology (`collaboration`)** | Orchestration policy | Topology: `Scout-Product + Scout-Tech (parallel research) -> Synthesizer (matrix synthesis)`; `threadIsolation: true` |

---

## 6. Reusable Launch Prompt Templates (EN / ZH)

* **English launch prompt (`promptEn`)**:
  > Launch the "Competitor & Ecosystem Deep Research" AgentTeams workflow:
  > 1. Scout-Product: analyze onboarding flows, scenario plazas, mobile companion UX, and user pain points;
  > 2. Scout-Tech: dissect plugin openness (Skills, MCP, marketplace installs, JSON extensibility);
  > 3. Synthesizer: map findings onto current repository extension slots and produce a phased adoption roadmap.

* **Chinese launch prompt (`promptZh`)** — equivalent structured instructions stored in the catalog for Chinese-locale UI launches:
  1. `Scout-Product`: inspect competitor onboarding, scenario template plazas, mobile companion UX, and frequent user complaints;
  2. `Scout-Tech`: dissect plugin openness (Skills, MCP, marketplace installs, declarative configs) and reusable interaction patterns;
  3. `Synthesizer`: map findings onto existing repo slots and boundaries to produce a *Comparison Matrix + Minimal Plugin Adoption Roadmap*.

---

## 7. Acceptance Gates and Security Guardrails

1. **Verifiability and anti-fabrication**: Every feature claim, license, star/version count, and architecture slot reference in the comparison matrix must stem from fetched public pages or verified repo code. Undisclosed or unverified data must be explicitly marked as undisclosed / pending verification — never guessed.
2. **License compatibility review**: Before recommending external OSS components or plugin patterns, `Scout-Tech` must check upstream SPDX licenses (preferring `MIT` / `Apache-2.0`) and exclude proprietary or unassessed strong-copyleft options from recommended adoption plans.
3. **Non-intrusive browsing and anti-bot compliance**: Playwright MCP accesses public docs and product sites strictly in `readOnly: true` mode, respecting rate limits and anti-scraping boundaries without bypassing authentication or CAPTCHAs. All outputs write to `docs` only, never modifying `xworkmate-app` reference source code.
