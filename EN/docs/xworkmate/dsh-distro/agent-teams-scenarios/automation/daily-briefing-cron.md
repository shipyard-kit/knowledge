---
title: "Scenario Whitepaper (automation): Daily Ops Inspection & Briefing (daily-briefing-cron)"
description: "Technical whitepaper for XWorkmate's 2nd curated AgentTeams scenario: a strictly read-only 3-Bot pipeline (Collector -> Diff-Analyst -> Briefer) scheduled daily at 09:00 to aggregate metrics, alert deltas, and overnight deployment records into a structured health briefing."
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-scenario-automation-daily-briefing-cron
status: published
tags:
- xworkmate
- agent-teams
- automation
- cron
- observability
- daily-briefing
- owl
- slack
- whitepaper
---

# Scenario Whitepaper (`automation`): Daily Ops Inspection & Briefing (`daily-briefing-cron`)

> [!NOTE]
> This document is the technical implementation whitepaper for **XWorkmate's 2nd curated AgentTeams scenario (built into the catalog)** under the **`automation` (Automation)** category.
> The entire workflow uses a **100% read-only (`read-only`)** architecture with zero write permissions to code repositories, and every default and recommended plugin adheres to the **open-source/free-first (MIT)** principle.

---

## 1. Background and Scenario Positioning

The most repetitive chore before daily stand-up for engineering and operations teams is manually checking overnight alerts, service error-rate curves, P99 latency jitter, CI/CD release pipelines, and open action items. Because signals are scattered across observability platforms, Prometheus dashboards, historical chat logs, and Slack channels, slow-burn degradations (such as creeping slow queries, intermittent timeouts, or recurring flakiness) that stay below P1 thresholds are easily missed.

`daily-briefing-cron` turns the morning inspection routine into a **fully read-only 3-Bot scheduled pipeline**:

1. **Silent scheduled collection (`0 9 * * *`)**: Automatically aggregates core service health metrics, new alerts, and overnight build/deployment deltas over the past 24 hours every morning at 09:00.
2. **Baseline variance and historical cross-check**: Compares snapshots against `observability.svc.plus/slo` baseline profiles and `dsh-deja` cross-session memory to surface day-over-day anomalies, slow queries, and recurring flakiness.
3. **Structured briefing delivery**: Emits a standardized Markdown *Daily Service Health Briefing* (RAG red/amber/green summary, top 3 risks, and prioritized next actions), with optional delivery to a team channel via `dsh-slack`.

---

## 2. Scenario Metadata (`AgentTeamScenarioTemplate` Contract)

| Field | Distribution Config Value |
| :--- | :--- |
| `id` | `daily-briefing-cron` |
| `category` | `automation` (English: `Automation` / Chinese: `定时巡检`) |
| `badgeZh` / `badgeEn` | `定时巡检` / `Daily Cron` |
| `titleZh` | `每日值守巡检 & 晨报生成` |
| `titleEn` | `Daily Ops Inspection & Briefing` |
| `summaryZh` | Daily scheduled inspection of error rates, P99 latency, overnight deployments, and open tasks (Chinese UI copy configured in catalog). |
| `summaryEn` | `Inspect error rates, P99 latency, overnight deployments, and open tasks on schedule, then compile a crisp morning briefing.` |
| `deliverableZh` | Daily service health / alert delta / priority action briefing in Markdown (Chinese UI copy configured in catalog). |
| `deliverableEn` | `Daily Health / Alert Delta / Priority Action Briefing (Markdown)` |
| `hasHumanGate` | `false` (strictly read-only inspection end-to-end; no code or infrastructure writes) |

---

## 3. Multi-Bot Collaboration Topology and Boundaries

```mermaid
flowchart LR
    Cron["Cron Trigger (0 9 * * * · Beakro / Poll)"] --> Collector["1. Collector (Metrics · Strictly Read-Only)"]
    Collector --> DiffAnalyst["2. Diff-Analyst (Trends · Strictly Read-Only)"]
    DiffAnalyst --> Briefer["3. Briefer (Summary · Markdown Output)"]
    Briefer -. "Optional delivery via dsh-slack" .-> Channel["Daily Health Briefing (RAG + Top 3 Risks + Priorities)"]
```

### Role Responsibilities and Permission Boundaries

| Role ID | Label (EN / Role) | Permission Boundary | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| `collector` | `Collector (Metrics)` | **Strictly read-only** | Aggregates past-24h error rates, P99 latency, new alerts, and overnight build/release pipeline statuses via `dsh-connector-owl` and `dsh-connector-otel-prom`. |
| `diff-analyst` | `Diff-Analyst (Trends)` | **Strictly read-only** | Compares current readings against the previous day's SLI baseline and searches `/deja` history to highlight anomalies, creeping slow queries, and recurring flakiness. |
| `briefer` | `Briefer (Summary)` | **Read-only code + report output** | Compiles the Markdown *Daily Service Health Briefing* containing RAG health status, top 3 focus items, and prioritized actions for the day, delivered locally or to Slack. |

> [!IMPORTANT]
> **Zero-write boundary**: Every workspace bound to this scenario is configured with `readOnly: true`, `automations` runs in `read-only` mode, and `hasHumanGate` is `false`. Even when severe anomalies are detected, they are flagged in the briefing with a recommendation to invoke `sre-closed-loop` — configs are never altered and services are never restarted autonomously.

---

## 4. Dependency Bill: Plugins (Open-Source/Free-First)

### 4.1 Core Default Required (`required: true`, 100% Open Source & Free)

| Plugin Name | Role | License & Attribution | Upstream Repository | Cost / Runtime Notes |
| :--- | :--- | :--- | :--- | :--- |
| `@nanmicoder/dsh-agent-teams` | 3-Bot pipeline orchestration, thread isolation, and role relay control | **MIT** · `Copyright (c) 2026 Relakkes (NanmiCoder)` | https://github.com/NanmiCoder/dsh-agent-teams (Distro: https://github.com/ai-workspace-lab/dsh-agent-teams) | Open source and free; bundled with XWorkmate |

### 4.2 Recommended Companion Plugins (Open Source & Free, Enabled per Source/Channel)

| Plugin Name | Role | License & Attribution | Upstream Repository | Notes & Degradation Boundary |
| :--- | :--- | :--- | :--- | :--- |
| `@ai-workspace-lab/dsh-connector-owl` | Guance Owl read-only collection (events, metrics, log DQL) | **MIT** · `Copyright (c) 2026 ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-connector-owl | Open source and free; reads read-only workspace creds via Vault KV v2 |
| `@ai-workspace-lab/dsh-connector-otel-prom` | OTel / Prometheus / VictoriaMetrics metrics and alert delta queries | **MIT** · `Copyright (c) 2026 ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-connector-otel-prom | Open source and free; provides 24h deltas and P99 aggregations |
| `dsh-deja` | Cross-session context and recurring-flakiness memory search (`/deja`) | **MIT** · `Copyright (c) 2026 Vladislav Shulcz` | https://github.com/vshulcz/deja-vu (Distro: https://github.com/ai-workspace-lab/dsh-deja) | Open source and free; bundled with XWorkmate |
| `dsh-slack` | Slack Socket Mode automatic briefing delivery channel | **MIT** · `Copyright (c) 2026 STARDUSTLC666` | https://github.com/STARDUSTLC666/dsh-slack | Open source and free; bundled with XWorkmate. Outputs local Markdown only when `DSH_SLACK_TOKEN` is unset |

---

## 5. Dependency Bill: Skills (Open-Source/Free-First)

| Skill Name | Required Flag | Role & Responsibilities | License & Attribution | Upstream URL |
| :--- | :---: | :--- | :--- | :--- |
| `owl-diagnostics` | `required: true` | Guance `owl` CLI conventions, DQL time-window checks, and read-only namespace verification | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills |
| `observability-slo-and-alerting` | Recommended | Core service SLI baseline comparison, error-budget burn, and alert tiering | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/operations-management/observability-slo-and-alerting`) |
| `automation` | Recommended | Idempotent cron scheduling, incremental-window deduplication, and briefing format contract | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills |

---

## 6. Workspace Bindings and 7-Dimension Configuration Contract

### 6.1 Bound Workspaces (`workspaces`)

| Workspace ID | Role Label | Path Hint (`pathHint`) | Isolation Mode (`role`) | Read-Only (`readOnly`) |
| :--- | :--- | :--- | :--- | :---: |
| `observability` | Observability Repo | `observability.svc.plus` | `primary` | `true` |
| `xworkmate-app` | XWorkmate App | `xworkmate-app` | `reference` | `true` |

### 6.2 Seven-Dimension Config Details (`CURATED_SCENARIO_CONFIG_DIMENSIONS['daily-briefing-cron']`)

| Dimension | Config Item ID | Detailed Contract |
| :--- | :--- | :--- |
| **1. Knowledge Bases (`knowledgeBases`)** | `daily-baseline-kpis` | Core service SLI baseline archive (`sourceHint: observability.svc.plus/slo`, `scope: cloud`, `readOnly: true`) |
| **2. Automations (`automations`)** | `daily-0900-briefing` | Daily 09:00 service health morning briefing (`schedule: 0 9 * * *`, `owner: beakro`, `mode: read-only`) |
| **3. Task Ingestions (`taskIngestions`)** | `overnight-deploy-poll` | Overnight deployment and alert delta polling (`source: Beakro + dsh-deja`, `triggerType: poll`) |
| **4. Skills (`requiredSkills`)** | — | `owl-diagnostics` (required), `observability-slo-and-alerting`, `automation` |
| **5. MCP Services (`mcpServices`)** | `dsh-connector-owl` | Guance Owl (`endpoint: https://beakro.guance.com/`, `authRef: Vault KV v2`, `readOnly: true`, `required: true`) |
| | `dsh-connector-otel-prom` | OTel / Prometheus (`endpoint: dsh-connector-otel-prom`, `authRef: Vault KV v2`, `readOnly: true`) |
| **6. Message Channels (`messageChannels`)** | `slack-ops-briefing` | Slack `#finops` briefing channel (`provider: slack`, `target: #finops`, `botIdentity: @XWorkmate FinOps`, `mode: Socket Mode (dsh-slack)`, `authRef: DSH_SLACK_TOKEN`) |
| **7. Collaboration Topology (`collaboration`)** | Orchestration & relay policy | `Collector -> Diff-Analyst -> Briefer (end-to-end read-only inspection)`; enables `threadIsolation: true`, `mentionOnly: false`, `maxBotRelays: 2`. |

---

## 7. Reusable Launch Prompt Templates (EN / ZH)

The template below matches `daily-briefing-cron` in `CURATED_AGENT_TEAM_SCENARIOS` and can be copied directly or launched with one click in XWorkmate Bot Teams:

* **English launch prompt (`promptEn`)**:
  > Launch the "Daily Ops Inspection & Briefing" AgentTeams workflow (read-only):
  > 1. **Collector**: aggregate 24h service health metrics, new alerts, and overnight deployment status;
  > 2. **Diff-Analyst**: compare against yesterday baseline and `/deja` history to surface anomalies and recurring flakiness;
  > 3. **Briefer**: produce a structured Markdown Morning Briefing with RAG health status, top 3 risks, and prioritized next actions.

* **Chinese launch prompt (`promptZh`)** — equivalent structured instructions stored in the catalog for Chinese-locale UI launches:
  1. **Collector**: aggregate past-24h core service health metrics, new alerts, and build/release pipeline statuses;
  2. **Diff-Analyst**: compare against the previous day's baseline and `/deja` history to flag anomalies, slow queries, and recurring flakiness;
  3. **Briefer**: output a Markdown *Daily Service Health Briefing* (RAG summary, top 3 items to watch, and recommended priorities for the day).

---

## 8. Acceptance Gates and Security Guardrails

### 8.1 Acceptance Gates

1. **Metric window and baseline consistency**: `Collector` must explicitly print the start/end timestamps (default last 24h), and `Diff-Analyst` must supply the matching prior-day baseline so no unanchored numbers appear.
2. **Briefing structural completeness**: `Briefer`'s Markdown output must consistently include (a) RAG Health Overview, (b) Top 3 Risks & Trend Evidence, and (c) Prioritized Actions for Today — explicitly marking `All Green` when healthy rather than fabricating alerts.
3. **Cross-channel degradation check**: If `dsh-slack` is unconfigured or a remote MCP is temporarily unreachable, the briefing must still complete inside the current session and clearly list any missing data sources instead of failing silently.

### 8.2 Security Guardrails

* **Strict read-only invariant**: All workspaces (`observability`, `xworkmate-app`) and MCP services stay `readOnly: true`. Unattended scheduled jobs are forbidden from editing code, rolling back deployments, or altering alert thresholds.
* **Bounded relay depth**: `threadIsolation: true` and `maxBotRelays: 2` guarantee the linear 3-Bot handoff terminates within a fixed step count.
* **Credential redaction**: `Vault KV v2` and `DSH_SLACK_TOKEN` are managed exclusively by the host credential store. Briefing bodies and Slack notifications must never embed raw cookies, tokens, or internal credentials from log snippets.
