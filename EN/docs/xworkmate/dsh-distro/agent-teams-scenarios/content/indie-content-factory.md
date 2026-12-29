---
title: "Scenario Whitepaper (content): Multi-Channel Tech Content Factory (indie-content-factory)"
description: "Reference whitepaper for XWorkmate's 4th curated AgentTeams scenario: a 4-Bot collaborative workflow with a human final-review gate that turns real engineering troubleshooting logs and /deja decision context into long-form deep dives, social carousel copy, and reproducible copy-paste prompts."
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-scenario-content-indie-content-factory
status: published
tags:
- xworkmate
- agent-teams
- content
- tech-writing
- wechat
- xiaohongshu
- dsh-deja
- whitepaper
---

# Scenario Whitepaper (`content`): Multi-Channel Tech Content Factory (`indie-content-factory`)

> [!NOTE]
> This document is the reference technical whitepaper for **XWorkmate's 4th curated AgentTeams scenario (merged into the catalog implementation)** under the **`content` (Content)** category.
> The scenario enforces **facts before prose**: every long-form article and social card is grounded in real engineering logs, `/deja` historical decision memory, and workbench analytics, and must pass a final fact-checking gate to prevent fabricated benchmarks or incorrect paths from shipping.

---

## 1. Background and Scenario Positioning

When writing technical retrospectives or product updates, engineering teams, indie developers, and open-source maintainers routinely face three friction points:

1. **Scattered sources and weak traceability**: Debugging traces, architecture trade-offs, and measured metrics live across terminal logs, PR threads, and personal sessions — reconstructing them by memory leads to paths or figures that drift from actual code.
2. **High rework across channels**: The same body of engineering evidence must become both a rigorous ~1,500-word blog/WeChat deep dive and bite-sized social carousel copy paired with copy-pasteable prompts; rewriting manually takes hours.
3. **Missing fact-check and redaction gates**: Unchecked LLM generation risks hallucinating benchmarks, leaking internal domains/paths, or dropping source citations.

`indie-content-factory` converts verified engineering evidence into multi-channel publishable drafts via a **4-Bot mining -> parallel drafting -> final review DAG**, keeping source repositories strictly read-only while enforcing `hasHumanGate: true`.

---

## 2. Scenario Metadata (`AgentTeamScenarioTemplate` Contract)

| Field | Code Implementation Value |
| :--- | :--- |
| `id` | `indie-content-factory` |
| `category` | `content` (English: `Content` / Chinese: `技术创作`) |
| `badgeZh` / `badgeEn` | `内容工厂` / `Content Factory` |
| `titleZh` | `技术内容多端创作工厂` |
| `titleEn` | `Multi-Channel Tech Content Factory` |
| `summaryZh` | Distills real troubleshooting logs and screenshots into long-form articles, social copy, and reproducible prompts (Chinese UI copy configured in catalog). |
| `summaryEn` | `Distill real debugging logs and screenshots into long-form technical articles, social carousel copy, and reproducible prompts.` |
| `deliverableZh` | Deep-dive article + social card copy + copy-paste prompt kit (Chinese UI copy configured in catalog). |
| `deliverableEn` | `Deep-Dive Article + Social Card Copy + Copy-Paste Prompt Kit` |
| `hasHumanGate` | `true` (enforces mandatory human final-review gate) |

---

## 3. Four-Bot Collaboration Topology and Boundaries

```mermaid
flowchart LR
    Miner["1. evidence-miner (Facts · Read-Only Repo & /deja)"] --> Writer["2a. tech-writer (Deep-Dive · ~1500-word Article)"]
    Miner --> Editor["2b. social-editor (Social · 3 Cards + C+V Prompts)"]
    Writer --> Checker["3. fact-checker (Review · Human Sign-Off Gate)"]
    Editor --> Checker
    Checker -. "Verify paths, metrics & links before release" .-> Publish["Deliver Final Drafts to docs/"]
```

### Role Responsibilities and Permission Boundaries

| Role ID | Label (EN) | Permission Boundary | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| `evidence-miner` | `Evidence-Miner (Facts)` | **Strictly read-only** | Extracts 100% verifiable facts from `xworkmate-app` engineering records, `/deja` historical decision context, `dsh-workbench-analytics` metrics, and local screenshots. Never fabricates figures or logs. |
| `tech-writer` | `Tech-Writer (Article)` | **Writes to `docs` draft area** | Drafts a ~1,500-word deep dive following `wechat-topic-outline-planner` / `wechat-draft-writer` guidelines, covering problem context, architectural trade-offs, verified data, and reproducible steps. |
| `social-editor` | `Social-Editor (Social)` | **Parallel writes to `docs` draft area** | Concurrently adapts the same verified evidence into 3 concise social carousel posts (Xiaohongshu/social format), each paired with a single copy-paste executable prompt and high-contrast cover specs (`xhs-tech-cover-design`). |
| `fact-checker` | `Fact-Checker (Review)` | **Gated by human sign-off** | Cross-checks every filename, CLI command, benchmark number, redaction boundary, and link against source evidence; rejects unsupported claims for revision and moves drafts to final `docs` delivery only after human approval. |

> [!IMPORTANT]
> **Truthfulness and redaction redline**: Source engineering repos (`xworkmate-app`) remain `readOnly: true` throughout. No draft may be published or pushed externally before `fact-checker` verifies paths, strips sensitive data (local absolute paths, secrets, internal credentials), and receives explicit human sign-off.

---

## 4. Dependency Bill: Plugins (Open-Source/Free-First)

All required and recommended capabilities rely on open-source components and local runtimes — no commercial SaaS writing subscription is needed.

### 4.1 Core and Recommended Plugins

| Plugin Name | Role | Flag | License & Attribution | Upstream / Distro Repo | Runtime Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `@nanmicoder/dsh-agent-teams` | 4-Bot team orchestration and parallel collaboration board | `required: true` | **MIT** · `Copyright (c) 2026 Relakkes (NanmiCoder)` | https://github.com/NanmiCoder/dsh-agent-teams (Distro: https://github.com/ai-workspace-lab/dsh-agent-teams) | Open source and free; bundled with XWorkmate |
| `dsh-deja` | Cross-session decision context and debugging memory search (`/deja`) | Recommended (`recommendedPlugins`) | **MIT** · `Copyright (c) 2026 Vladislav Shulcz` | https://github.com/vshulcz/deja-vu (Distro: https://github.com/ai-workspace-lab/dsh-deja) | Open source and free; bundled with XWorkmate. Falls back to local `docs` and Git commits offline |
| `@ai-workspace-lab/dsh-workbench-analytics` | Workbench session, model usage, and delivery metrics MCP source | Recommended (`recommendedPlugins`) | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-workbench-analytics | Optional standalone open-source plugin (`builtIn: false`); skips analytics enrichment when uninstalled without blocking drafting |

---

## 5. Dependency Bill: Skills List

| Skill Name | Role & Responsibilities | Flag | License & Owner | Source & Status |
| :--- | :--- | :--- | :--- | :--- |
| `wechat-topic-outline-planner` | Turns rough ideas, troubleshooting logs, or voice transcripts into topic angles, primary/backup outlines, and evidence checklists | `required: true` | Local workspace skill (planned **MIT** redacted archive) | Loaded from workspace skills directory; planned for generalization into `ai-workspace-lab/xworkspace-core-skills` |
| `wechat-draft-writer` | Produces a high-fidelity technical deep-dive draft from an approved outline, references, and author style DNA, with self-checks | Recommended (`requiredSkills`) | Local workspace skill (planned **MIT** redacted archive) | Loaded from workspace skills directory; planned for generalization into `ai-workspace-lab/xworkspace-core-skills` |
| `xhs-tech-cover-design` | Defines 3:4 vertical high-contrast Xiaohongshu/WeChat tech covers, avoiding corner cropping and enforcing screenshot redaction | Recommended (`requiredSkills`) | Local workspace skill (planned **MIT** redacted archive) | Loaded from workspace skills directory; planned for generalization into `ai-workspace-lab/xworkspace-core-skills` |

> [!TIP]
> Teams connected to `ai-workspace-lab/xworkspace-core-skills` (MIT) can also layer optional open-source combo skills such as `evolutionary-social-copy-pack` and `article-to-image-series` after the long-form draft is ready to scale multi-platform serialization.

---

## 6. Workspace Bindings and 7-Dimension Configuration Contract

### 6.1 Bound Workspaces (`workspaces`)

| Workspace ID | Role Label | Path Hint (`pathHint`) | Isolation Mode (`role`) | Read-Only (`readOnly`) |
| :--- | :--- | :--- | :--- | :---: |
| `docs` | `Docs Workspace` | `docs` | `primary` | `false` |
| `xworkmate-app` | `Source Engineering Repo` | `xworkmate-app` | `reference` | `true` |

### 6.2 Seven-Dimension Config Details (`CURATED_SCENARIO_CONFIG_DIMENSIONS['indie-content-factory']`)

| Dimension | Config Item ID | Notes & Contract |
| :--- | :--- | :--- |
| **1. Knowledge Bases (`knowledgeBases`)** | `engineering-notes-deja` | Real debugging logs and `/deja` decision material (`sourceHint: docs + dsh-deja`, `scope: local`, `readOnly: true`) |
| **2. Automations (`automations`)** | `weekly-content-digest` | Weekly Friday `0 18 * * 5` engineering content digest (`owner: xworkmate`, `mode: human-gated`) |
| **3. Task Ingestions (`taskIngestions`)** | `session-evidence-import` | Manual import of local session logs, CLI outputs, and screenshots (`source: Local Workspace / docs`, `triggerType: manual`) |
| **4. Skills (`requiredSkills`)** | — | See Section 5 (`wechat-topic-outline-planner` required; `wechat-draft-writer` and `xhs-tech-cover-design` recommended) |
| **5. MCP Services (`mcpServices`)** | `dsh-workbench-analytics` | Workbench experiment metrics endpoint (`endpoint: dsh-workbench-analytics`, `readOnly: true`) |
| **6. Message Channels (`messageChannels`)** | `dsh-editorial-review` | XWorkmate editorial review session channel (`provider: dsh`, `target: xworkmate-session`) |
| **7. Collaboration Topology (`collaboration`)** | Orchestration & review policy | `Evidence-Miner -> Tech-Writer + Social-Editor -> Fact-Checker (human final review)`; enables `threadIsolation: true` and enforces line-by-line verification of paths and experiment metrics before release. |

---

## 7. Reusable Launch Prompt Templates (EN / ZH)

The template below matches `indie-content-factory` in `CURATED_AGENT_TEAM_SCENARIOS` and can be launched with one click from XWorkmate:

* **English launch prompt (`promptEn`)**:
  > Launch the "Multi-Channel Tech Content Factory" AgentTeams workflow:
  > 1. Evidence-Miner: extract verified facts, metrics, and screenshots from workspace logs and /deja history (zero fabricated claims);
  > 2. Tech-Writer: draft a ~1500-word technical deep-dive with reproducible steps and metrics;
  > 3. Social-Editor: adapt the verified evidence into concise social card posts, each with a single copy-paste executable prompt;
  > 4. Fact-Checker (Human Review Gate): cross-check every metric, path, and link against source evidence before final sign-off.

* **Chinese launch prompt (`promptZh`)** — equivalent structured instructions stored in the catalog for Chinese-locale UI launches:
  1. `Evidence-Miner`: extract 100% verifiable technical details from repo records, `/deja` decision context, and experiment data (never fabricate metrics);
  2. `Tech-Writer`: draft a ~1,500-word architecture/hands-on article covering background, trade-offs, verification numbers, and reproducible code;
  3. `Social-Editor`: adapt the same verified facts into 3 illustrated short posts, each with a single copy-paste executable prompt;
  4. `Fact-Checker` (human review gate): verify every filename, metric, and link before final delivery.

---

## 8. Acceptance Gates and Security Guardrails

1. **Zero-hallucination evidence traceability**: Every performance figure, CLI flag, file path, and architecture claim in the final draft must trace back to an original file, Git commit, or `/deja` record in `evidence-miner`'s evidence list.
2. **Read-only source isolation**: Engineering repositories such as `xworkmate-app` stay `readOnly: true` throughout content mining; writes are permitted only in `docs`.
3. **Sensitive data redaction gate**: Both automated and manual checks must confirm zero local host paths (e.g. user home absolute paths), internal IPs, tokens, cookies, or unredacted screenshots remain before publication.
4. **Human final-review gate (`hasHumanGate: true`)**: Delivery is complete only after a human explicitly approves `fact-checker`'s verification checklist.
