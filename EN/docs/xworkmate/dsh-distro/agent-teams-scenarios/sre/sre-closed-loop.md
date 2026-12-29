---
title: "Scenario Whitepaper (sre): Observability-Driven SRE Closed-Loop (sre-closed-loop)"
description: "Technical whitepaper for XWorkmate's 1st curated AgentTeams scenario: coordinates Guance Owl, OTel/Prometheus, and workbench analytics into an Inspector -> Triage -> Fixer -> Gatekeeper 4-Bot closed loop, 7-dimension config, and open-source/free-first dependency list."
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-scenario-sre-sre-closed-loop
status: published
tags:
- xworkmate
- agent-teams
- sre
- observability
- owl
- opentelemetry
- prometheus
- incident-response
- whitepaper
---

# Scenario Whitepaper (`sre`): Observability-Driven SRE Closed-Loop (`sre-closed-loop`)

> [!NOTE]
> This document is the technical implementation whitepaper for **XWorkmate's 1st curated AgentTeams scenario (built into the catalog)** under the **`sre` (SRE Ops)** category.
> The scenario enforces **read-only collection first, isolated `worktree` patching, and mandatory human approval gates on high-risk actions**, with all default required plugins kept **100% open source and free (MIT)**.

---

## 1. Background and Scenario Positioning

Incident triage and remediation normally forces engineers to bounce across five steps — checking dashboards, digging through logs, hunting recent changes, patching code, and verifying rollbacks. Copying context across consoles inflates MTTR and increases the chance of accidental production edits or skipped regression checks under pressure.

`sre-closed-loop` codifies alert handling, root-cause reasoning, and patch delivery into a standard **4-Bot collaborative DAG**:

1. **Read-only telemetry limits blast radius**: Pulls past-30m error rates, P99 latency, and exception logs from Guance Owl (`dsh-connector-owl`) and VictoriaMetrics / Prometheus (`dsh-connector-otel-prom`), aligning baseline variance with `/deja` change history and SLO runbooks.
2. **Evidence-backed root-cause attribution**: Pinpoints suspect source files, recent commits, and blast radius strictly from telemetry evidence rather than guesswork.
3. **Minimal patch in an isolated `worktree`**: Applies the smallest-scope fix inside a dedicated Git `worktree` with unit tests and regression checks, leaving the main branch untouched.
4. **Human gate and post-release patrol**: All main-branch merges, playbook runs, and production rollouts pause at `Gatekeeper` for explicit human approval, followed by a 15-minute automated read-only regression check.

---

## 2. Scenario Metadata (`AgentTeamScenarioTemplate` Contract)

| Field | Distribution Config Value |
| :--- | :--- |
| `id` | `sre-closed-loop` |
| `category` | `sre` (English: `SRE Ops` / Chinese: `SRE 闭环`) |
| `badgeZh` / `badgeEn` | `4-Bot 闭环` / `4-Bot Loop` |
| `titleZh` | `观测驱动 SRE 自动闭环` |
| `titleEn` | `Observability-Driven SRE Closed-Loop` |
| `summaryZh` | Coordinates Guance Owl, OTel/Prometheus, and analytics for anomaly capture, RCA, minimal patching, and gated rollout (Chinese UI copy configured in catalog). |
| `summaryEn` | `Coordinate Owl, OTel/Prometheus, and analytics to triage anomalies, isolate root cause, craft minimal PRs, and gate production rollout.` |
| `deliverableZh` | Root cause report + minimal fix PR + regression verification evidence (Chinese UI copy configured in catalog). |
| `deliverableEn` | `Root Cause Report + Minimal Fix PR + Regression Evidence` |
| `hasHumanGate` | `true` (enforces mandatory human approval gate) |

---

## 3. Multi-Bot Collaboration Topology and Boundaries

```mermaid
flowchart LR
    Inspector["1. Inspector (Telemetry · Strictly Read-Only)"] --> Triage["2. Triage (RCA · Strictly Read-Only)"]
    Triage --> Fixer["3. Fixer (Patch PR · Isolated worktree)"]
    Fixer --> Gatekeeper["4. Gatekeeper (Human Gate · Approval)"]
    Gatekeeper -. "After approval: merge PR / deploy & run 15m regression patrol" .-> Verify["Production Recovery Sign-Off (SLO / Error Budget)"]
```

### Role Responsibilities and Permission Boundaries

| Role ID | Label (EN) | Permission Boundary | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| `inspector` | `Inspector (Telemetry)` | **Strictly read-only** | Collects past-30m error rates, P99 latency, and exception logs via `dsh-connector-owl` and `dsh-connector-otel-prom`, emitting baseline variance reports alongside `dsh-workbench-analytics`. |
| `triage` | `Triage (RCA)` | **Strictly read-only** | Correlates `Inspector` evidence with `observability.svc.plus` runbooks, `gitops` config baselines, and `/deja` history to identify root-cause files, dependency regressions, blast radius, and testable hypotheses. |
| `fixer` | `Fixer (Patch PR)` | **Isolated `worktree` R/W** | Applies minimal fix patches inside an isolated `playbooks` worktree only, runs unit tests and local regression checks, and emits the full diff and test output evidence. |
| `gatekeeper` | `Gatekeeper (Human Gate)` | **Gated by human approval** | Summarizes root cause analysis, test results, rollback steps, and risk tier; pauses for explicit human sign-off before any merge or production rollout, then verifies live recovery. |

> [!IMPORTANT]
> **High-risk write redline**: `Inspector` and `Triage` are strictly read-only. `Fixer` may commit draft changes inside an isolated `worktree` only. PR merges, production playbook executions, and cluster mutations require explicit human release at `Gatekeeper`.

---

## 4. Dependency Bill: Plugins (Open-Source/Free-First)

### 4.1 Core Default Required (`required: true`, 100% Open Source & Free)

| Plugin Name | Role | License & Attribution | Upstream Repository | Cost / Runtime Notes |
| :--- | :--- | :--- | :--- | :--- |
| `@nanmicoder/dsh-agent-teams` | 4-Bot DAG orchestration, role context isolation, and collaboration board | **MIT** · `Copyright (c) 2026 Relakkes (NanmiCoder)` | https://github.com/NanmiCoder/dsh-agent-teams (Distro: https://github.com/ai-workspace-lab/dsh-agent-teams) | Open source and free; bundled with XWorkmate |

### 4.2 Recommended Companion Plugins (Open Source & Free, Enabled per Stack)

| Plugin Name | Role | License & Attribution | Upstream Repository | Notes & Degradation Boundary |
| :--- | :--- | :--- | :--- | :--- |
| `@ai-workspace-lab/dsh-sre-agent-loop` | SRE closed-loop event ingestion, alert-storm deduplication, and RCA archiving | **MIT** · `Copyright (c) 2026 ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-sre-agent-loop | Standalone open-source plugin with `alert-oncall` / `ops-rca` / `sre-incident-loop` |
| `@ai-workspace-lab/dsh-workbench-analytics` | Workbench workload and historical anomaly context analysis | **MIT** · `Copyright (c) 2026 ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-workbench-analytics | Standalone open-source plugin; Host-side read-only aggregation only |
| `@ai-workspace-lab/dsh-connector-owl` | Guance Owl read-only connector (DQL validation + Vault KV v2 cred resolution) | **MIT** · `Copyright (c) 2026 ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-connector-owl | Open source and free; requires read-only workspace creds for Guance, or falls back to PromQL only |
| `@ai-workspace-lab/dsh-connector-otel-prom` | OTel / Prometheus / VictoriaMetrics / Loki / Alertmanager connector | **MIT** · `Copyright (c) 2026 ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-connector-otel-prom | Open source and free; reads read-only query endpoints via Vault KV v2 |
| `dsh-deja` | Cross-session root-cause and debugging memory search (`/deja`) | **MIT** · `Copyright (c) 2026 Vladislav Shulcz` | https://github.com/vshulcz/deja-vu (Distro: https://github.com/ai-workspace-lab/dsh-deja) | Open source and free; bundled with XWorkmate |
| `dsh-slack` | Slack Socket Mode approval alerts and thread mirroring (optional) | **MIT** · `Copyright (c) 2026 STARDUSTLC666` | https://github.com/STARDUSTLC666/dsh-slack | Open source and free; bundled with XWorkmate; falls back to local session board if unset |

---

## 5. Dependency Bill: Skills (Open-Source/Free-First)

| Skill Name | Required Flag | Role & Responsibilities | License & Attribution | Upstream URL |
| :--- | :---: | :--- | :--- | :--- |
| `owl-diagnostics` | `required: true` | Guance `owl` CLI conventions, DQL namespace validation, and read-only forensic reporting | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills |
| `observability-slo-and-alerting` | Recommended | SLI/SLO error-budget evaluation, alert convergence, and post-release verification | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/operations-management/observability-slo-and-alerting`) |
| `incident-response-and-change-management` | Recommended | Production severity grading, change freezes, mitigation/recovery, and blameless postmortems | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/operations-management/incident-response-and-change-management`) |
| `harness-workflow` | Recommended | Core iterative closed-loop workflow and verification gate standards | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/harness-workflow`) |

---

## 6. Workspace Bindings and 7-Dimension Configuration Contract

### 6.1 Bound Workspaces (`workspaces`)

| Workspace ID | Role Label | Path Hint (`pathHint`) | Isolation Mode (`role`) | Read-Only (`readOnly`) |
| :--- | :--- | :--- | :--- | :---: |
| `observability` | `Observability Repo` | `observability.svc.plus` | `primary` | `true` |
| `gitops` | `GitOps Config Repo` | `gitops` | `reference` | `true` |
| `playbooks` | `Repair Playbooks` | `playbooks` | `worktree` | `false` |

### 6.2 Seven-Dimension Config Details (`CURATED_SCENARIO_CONFIG_DIMENSIONS['sre-closed-loop']`)

| Dimension | Config Item ID | Detailed Contract |
| :--- | :--- | :--- |
| **1. Knowledge Bases (`knowledgeBases`)** | `sre-slo-runbooks` | SLO and incident troubleshooting runbooks (`sourceHint: observability.svc.plus/runbooks`, `scope: shared`, `readOnly: true`) |
| | `deja-sre-history` | `/deja` historical root causes and change records (`sourceHint: dsh-deja`, `scope: local`, `readOnly: false`) |
| **2. Automations (`automations`)** | `sre-post-deploy-verify` | 15-minute post-release regression patrol (`schedule: */15 * * * *`, `owner: xworkmate`, `mode: read-only`) |
| **3. Task Ingestions (`taskIngestions`)** | `owl-incident-alert` | Guance P1/P2 alert aggregation (`source: Beakro / Owl`, `triggerType: alert`, `targetHint: Inspector`) |
| | `alertmanager-webhook` | Alertmanager anomaly event ingestion (`source: VictoriaMetrics / Alertmanager`, `triggerType: webhook`) |
| **4. Skills (`requiredSkills`)** | — | `owl-diagnostics` (required), `observability-slo-and-alerting`, `incident-response-and-change-management`, `harness-workflow` |
| **5. MCP Services (`mcpServices`)** | `dsh-connector-owl` | Guance Owl (`endpoint: https://beakro.guance.com/`, `authRef: Vault KV v2`, `readOnly: true`, `required: true`) |
| | `dsh-connector-otel-prom` | VictoriaMetrics / PromQL (`endpoint: dsh-connector-otel-prom`, `authRef: Vault KV v2`, `readOnly: true`) |
| **6. Message Channels (`messageChannels`)** | `dsh-sre-thread` | XWorkmate session + Slack `#finops` (`provider: slack`, `target: #finops`, `botIdentity: @XWorkmate FinOps`, `mode: Socket Mode (dsh-slack)`, `authRef: DSH_SLACK_TOKEN`) |
| **7. Collaboration Topology (`collaboration`)** | Orchestration & gates | `Inspector (read-only) -> Triage (RCA) -> Fixer (worktree patch) -> Gatekeeper (human approval)`; enables `threadIsolation: true`, `mentionOnly: true`, `maxBotRelays: 4`; rollback and regression evidence require human confirmation before any merge or production deploy. |

---

## 7. Reusable Launch Prompt Templates (EN / ZH)

The template below matches `sre-closed-loop` in `CURATED_AGENT_TEAM_SCENARIOS` and can be copied directly or launched with one click in XWorkmate Bot Teams:

* **English launch prompt (`promptEn`)**:
  > Act as AgentTeams Captain and launch the "SRE 4-Bot Closed-Loop" DAG:
  > 1. **Inspector (read-only)**: gather recent 30m error rates, P99 latency, and logs via `dsh-connector-owl` and `dsh-connector-otel-prom`, plus baseline variance from `dsh-workbench-analytics`;
  > 2. **Triage (read-only)**: pinpoint root cause files, commit regressions, and blast radius from Inspector evidence;
  > 3. **Fixer (isolated worktree)**: apply the minimal fix and run unit + regression tests;
  > 4. **Gatekeeper (Human Approval Gate)**: summarize verification results and rollback steps, pause for explicit human approval before any merge or production rollout, then verify recovery.

* **Chinese launch prompt (`promptZh`)** — equivalent structured instructions stored in the catalog for Chinese-locale UI launches:
  1. **Inspector (read-only)**: pull recent 30m error rates, P99 latency, and exception logs via `dsh-connector-owl` and `dsh-connector-otel-prom`, outputting baseline variance with `dsh-workbench-analytics`;
  2. **Triage (read-only)**: isolate root-cause files, dependency changes, and blast radius with a verifiable hypothesis list;
  3. **Fixer (worktree-isolated)**: apply the minimal fix in a separate worktree and add unit + regression verification;
  4. **Gatekeeper (human approval gate)**: summarize test outputs, rollback steps, and risk tier, pause for explicit confirmation before merging or deploying, then verify recovery.

---

## 8. Acceptance Gates and Security Guardrails

### 8.1 Acceptance Gates

1. **Read-only collection checks**: Before running `owl` DQL queries, `Inspector` and `Triage` must execute `owl.data.show_dql_namespace` and `owl.data.check_dql`, verifying the time window and `success` field rather than inferring success from shell exit code `0`.
2. **Isolated patch gate**: `Fixer`'s changes must stay inside the `playbooks` isolated `worktree`, accompanied by real test command output and minimal diff — never editing read-only reference repos `observability.svc.plus` or `gitops`.
3. **Post-release regression gate**: After human approval, trigger `sre-post-deploy-verify` (`*/15 * * * *` read-only patrol) and confirm error rates and P99 latency return to baseline before closing the incident.

### 8.2 Security Guardrails

* **Zero plaintext credentials**: `Vault KV v2` and `DSH_SLACK_TOKEN` are injected solely via host-managed credentials. Never echo secrets or Bearer tokens in session output, RCA reports, or commits.
* **Fail-closed approval boundary**: Without explicit human confirmation, never auto-merge PRs, push production tags, or dispatch cluster mutation commands. Slack channels mirror status only and cannot bypass the local XWorkmate approval gate.
* **Relay-depth runaway protection**: `threadIsolation: true`, `mentionOnly: true`, and `maxBotRelays: 4` prevent infinite `@mention` loops and alert storms among bots.
