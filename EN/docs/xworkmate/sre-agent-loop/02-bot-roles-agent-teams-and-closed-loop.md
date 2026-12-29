---
title: 4-Bot Role Contracts, AgentTeams Orchestration, and End-to-End Closed Loop
description: Permission isolation for the 4 Bots (SRE Navigator / OPS / Alert / CodeAgent) built on @nanmicoder/dsh-agent-teams@0.1.31, plus closed-loop integration with the workbench task board, Git, and automated tasks.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-sre-bot-roles-and-closed-loop
status: proposed-not-applied
date: 2026-12-02
tags:
- agent-teams
- sre-bot
- ops-bot
- alert-bot
- codeagent
- task-board
- reference
---

# 02 · 4-Bot Role Contracts, AgentTeams Orchestration, and End-to-End Closed Loop

> [!IMPORTANT]
> **Document status: Planning draft (`proposed-not-applied`)**. The reuse mechanisms for `profiles` / `toolPolicies` / `quality-gates` in `@nanmicoder/dsh-agent-teams@0.1.31` are grounded in inspected source code for that version (`profiles.js`, `tool-policies.js`, `quality-gates.js`, `members.js`), while the `sre-owl-loop` configuration template and cross-system automated transitions remain planned contracts pending implementation.

---

## 1. Underlying AgentTeams Orchestration Primitives

Verified inspection shows `@nanmicoder/dsh-agent-teams@0.1.31` already provides all primitives needed to build a multi-Bot team without reinventing a scheduling framework:

1. **Captain / Member Dual-Layer Persistence Model (`members.js`)**:
   - Members run as persistent subagents across turns and restarts via `provider: 'spawn'`. State is persisted in workspace `.agent-teams/`, coordinating with the Captain `mailbox` via `agent_teams_claim_task`, `agent_teams_update_task`, and `agent_teams_send_message`.
2. **`memberMaxDepth: 0` and `toolPolicies` Permission Boundaries (`tool-policies.js`)**:
   - AgentTeams disables `subagent` and `send_message` (`DEPTH_DENY_TOOLS`) for members by default, and always strips Captain management tools (`agent_teams_create`, `agent_teams_approve`, etc. in `CAPTAIN_TOOL_NAMES`).
   - Deployment owners can declare reusable tool allowlists/denylists per member via `toolPolicies` (the Captain cannot invent policies at runtime; it can only pick existing `tool_policy` IDs).
   - **Key design conclusion**: Because members cannot directly invoke the generic `subagent` tool by default, the standard way to let OPS Bot / CodeAgent Bot safely drive local Codex / Gemini / Grok-build CLIs is to wrap ACP invocations as **Host tools independently authorized via `toolPolicies`** (`acp_readonly_run` and `acp_worktree_repair`), granted to the respective Bots under strict read-only vs. isolated-write policies (while rejecting Claude Code CLI).
3. **Declarative Templates and Quality Gates (`profiles.js` & `quality-gates.js`)**:
   - Supports up to 16 named `profiles` (each with up to 32 dependency-linked seed tasks in a DAG) and built-in `reviewPolicy` (default/configurable `requirementsMinRounds`, `codeMaxRounds`, `maxRepairAttempts`), automatically blocking pseudo-fixes that claim completion without real test runs and triggering `repair` rework or human escalation.

---

## 2. Four-Bot Role and Dual-Channel Division Matrix

| Bot Role | AgentTeams Role | Dual-Channel Execution Priority (Standard API/MCP vs. Local ACP CLI) | Dedicated `tool_policy` | Strictly Prohibited Actions (Hard Boundaries) |
|---|---|---|---|---|
| **1. SRE Navigator Bot** (`sre-navigator`) | **Captain** (controller & overview) | **Defaults to observability MCP / Owl read-only APIs** for service overviews, SLO burn rates, and recent changes; may invoke `acp_readonly_run` for cross-repo reasoning | Captain tools + `obs_overview` + `board_*` + `git_issue_*` + `schedule_verify` | Must not directly merge to `main` or execute production deploys/restarts without human approval |
| **2. OPS Bot** (`ops-analyst`) | **Member** (root cause analysis specialist) | **Observability queries first (Owl CLI / PromQL MCP), source correlation via ACP read-only CLI**: inspects metrics, logs, errors, traces, and profiling to isolate the service and time window, then uses `acp_readonly_run` (Codex / Gemini / Grok-build read-only) to verify hypotheses against source code and produce a structured `RcaReport` | `sre-ops-readonly` (all read-only observability tools + read-only repo search + `acp_readonly_run`) | **Must not write any code files**, modify monitoring/alert rules, or run state-mutating shell commands |
| **3. Alert Bot** (`alert-oncall`) | **Member + On-Call entry** | **Event-driven + rapid triage**: ingests standard Alertmanager v4 / CloudEvents webhooks or `dsh-schedule`-polled `owl.event.list`; performs fingerprint deduplication and noise suppression, runs read-only pre-checks against `SKILL.md` runbooks, notifies humans on high risk, and wakes the SRE Navigator | `sre-alert-oncall` (alert query/dedup/annotation/ack + read-only diagnostics + notification channels) | Must not silence global alerts without approval, directly restart/scale/roll back production traffic, or edit code |
| **4. CodeAgent Bot** (`codeagent-fixer`) | **Member** (isolated code fixer) | **ACP protocol primary + read-only observability auxiliary**: Host first creates an isolated `git worktree` from `main`, then drives local `codex` / `gemini` / `grok-build` (or compatible `antigravity`; **Claude Code CLI strictly prohibited**) over ACP to apply minimal fixes and run unit tests/lint; allowed to read `./owl-reports/` and read-only observability tools when validating error context | `sre-acp-worktree` (`acp_worktree_repair` + worktree test/lint + open Draft PR + `board_update`) | **Must not push directly to `main`**, touch production Vault secrets, or alter CI release pipeline permissions |

---

## 3. Declarative AgentTeams Profile Draft Template

> The configuration below illustrates how `@ai-workspace-lab/dsh-sre-agent-loop`'s `cordis.patch.yml` / plugin config injects the closed-loop team into `@nanmicoder/dsh-agent-teams`. **It is a draft architectural illustration; exact key names are governed by `@nanmicoder/dsh-agent-teams` `profiles.js` schema validation at implementation time**:

```yaml
# Target architecture planning illustration (not directly runnable accepted config)
toolPolicies:
  sre-alert-oncall:
    allow:
      - obs_events_list
      - obs_errors_list
      - acp_readonly_run
      - sre_alert_triage
  sre-ops-readonly:
    allow:
      - obs_dql_query
      - obs_promql_query
      - obs_logs_query
      - obs_traces_query
      - obs_profile_parse
      - acp_readonly_run
      - sre_write_rca_report
  sre-acp-worktree:
    allow:
      - acp_worktree_repair
      - sre_run_worktree_checks
      - git_forge_create_draft_pr
      - board_task_update

profiles:
  sre-closed-loop:
    description: Observability discovery → On-Call triage → OPS RCA → CodeAgent isolated repair → review & post-deploy verification
    taskPlanning: seed
    reviewPolicy:
      requirementsMinRounds: 1
      codeMaxRounds: 3
      maxRepairAttempts: 2
    members:
      - name: alert-oncall
        role: On-Call alert triage and suppression (Alert Bot)
        tool_policy: sre-alert-oncall
      - name: ops-analyst
        role: Read-only observability and source-correlated RCA (OPS Bot)
        tool_policy: sre-ops-readonly
      - name: codeagent-fixer
        role: Isolated worktree repair and unit testing via local Codex/Gemini/Grok-build CLI (CodeAgent Bot)
        tool_policy: sre-acp-worktree
    tasks:
      - id: t1-triage
        subject: Converge alerts, deduplicate fingerprints, and determine blast radius
        assignee: alert-oncall
      - id: t2-rca
        subject: Fetch metrics/logs/traces/profiling, correlate read-only source, and output RCA report
        assignee: ops-analyst
        dependencies: [t1-triage]
      - id: t3-repair
        subject: Run ACP Code Agent in isolated worktree based on RCA report to fix and verify with tests
        assignee: codeagent-fixer
        dependencies: [t2-rca]
      - id: t4-review
        subject: Verify diff, test exit codes, and rollback plan; create Draft PR / sync workbench board
        assignee: ops-analyst
        dependencies: [t3-repair]
```

---

## 4. Closed-Loop Integration with AgentTeams, Workbench Board, Git, and Automated Tasks

### 1. End-to-End Sequence Diagram (Event Trigger → Repair → Post-Deploy Verification)

```mermaid
sequenceDiagram
  autonumber
  participant Obs as Observability Source (Owl / Alertmanager)
  participant Sched as Automated Tasks (dsh-schedule)
  participant Alert as ③ Alert Bot
  participant SRE as ① SRE Navigator (Captain)
  participant OPS as ② OPS Bot
  participant Code as ④ CodeAgent Bot (ACP)
  participant Board as Workbench · Task Board & GitHub
  participant Human as Engineer (Human Gate)

  Obs->>Alert: Webhook push or periodic patrol pulls alerts
  Alert->>Alert: Fingerprint dedup / suppression check / severity (P0-P3)
  Alert->>Board: Write low-priority backlog card, or escalate high-priority directly
  Alert->>SRE: Escalate P0/P1 IncidentBrief
  SRE->>Board: Create "To Do" board card + GitHub Incident Issue
  SRE->>OPS: Assign RCA task (t2-rca)
  OPS->>Obs: Query Metrics / Logs / Traces / Errors over absolute time window
  OPS->>Code: Call Codex/Gemini/Grok-build read-only via acp_readonly_run to inspect source
  OPS-->>SRE: Submit structured RcaReport (with ./owl-reports/ evidence)
  SRE->>Board: Move card to "In Progress" and dispatch t3-repair
  Code->>Code: Host creates isolated git worktree and injects RcaReport + Skill
  Code->>Code: ACP drives Codex/Gemini/Grok-build fix + independently captures test/lint exit codes
  Code->>Board: Push fix branch and open GitHub Draft PR
  OPS-->>SRE: quality-gates verifies evidence and rollback plan
  SRE->>Human: Request human review of Draft PR and execute rollout
  Human-->>Board: Review, merge PR, and trigger deployment
  SRE->>Sched: Schedule one-shot delayed verification job (after 600s / 1800s)
  Sched->>Obs: Automatically re-check error rate / latency / SLO metrics
  alt Metrics recovered
    Sched->>Board: Move card to "Done" + close/comment on GitHub Issue
  else Metrics unrecovered or degraded
    Sched->>Board: Move card to "Failed" + trigger rollback alert
  end
```

### 2. Workbench 5-Column Board (`dsh-workbench-analytics`) State Mapping

Reuses the deployed 5-column board model (`backlog` / `todo` / `in_progress` / `done` / `failed`) without creating a second board UI:

```mermaid
stateDiagram-v2
  [*] --> backlog: Alert Bot detects P2/P3 latent risk
  [*] --> todo: P0/P1 Incident filed or synced from GitHub Issue
  backlog --> todo: Manual or rule-based escalation / link Issue
  todo --> in_progress: SRE Navigator launches AgentTeams closed loop
  in_progress --> done: Human merges Draft PR + delayed verification passes
  in_progress --> failed: Exceeded maxRepairAttempts / CI failure / verification regression
  failed --> todo: Human adds context and retriggers next loop
```

### 3. Portable Standardized Data Contracts (Vendor-Decoupled)

| Contract Model | Core Fields (JSON / Frontmatter) | Producer → Consumer |
|---|---|---|
| **`AlertEvent`** | `id`, `fingerprint`, `source('alertmanager' \| 'owl' \| 'manual')`, `severity('P0'..'P3')`, `service`, `startsAt`, `labels`, `annotations`, `generatorUrl` | Observability connector / Webhook → Alert Bot → SRE Navigator |
| **`RcaReport`** | `incidentId`, `timeRange{startMs, endMs}`, `toolsUsed[]`, `rootCause`, `confidence`, `evidenceSummary[]`, `inferences[]`, `suspectedFiles[]`, `rollbackPlan`, `reportPath` | OPS Bot → SRE Navigator / CodeAgent Bot / GitHub Issue comment |
| **`RepairArtifact`** | `incidentId`, `engine('codex-acp' \| 'gemini-acp' \| 'grok-build-acp' \| 'antigravity')`, `worktreePath`, `branch`, `diffStat`, `checks[{command, exitCode, summary}]`, `prUrl` | CodeAgent Bot → quality-gates / human review / workbench board card |
