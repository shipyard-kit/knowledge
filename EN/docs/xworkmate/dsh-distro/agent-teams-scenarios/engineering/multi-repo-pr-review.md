---
title: "Scenario Whitepaper (engineering): Multi-Repo PR Review & Security Gate (multi-repo-pr-review)"
description: "Technical whitepaper for XWorkmate's 3rd general-purpose built-in AgentTeams scenario: a 4-Bot parallel read-only review and human merge-approval loop covering cross-repo interface contract alignment, secrets and privilege-escalation security audits, static analysis, and test regression."
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-scenario-engineering-multi-repo-pr-review
status: published
tags:
- xworkmate
- agent-teams
- engineering
- code-review
- multi-repo
- security-gate
- github-mcp
- whitepaper
---

# Scenario Whitepaper (`engineering`): Multi-Repo PR Review & Security Gate (`multi-repo-pr-review`)

> [!NOTE]
> This document is the reference technical whitepaper for **XWorkmate's 3rd general-purpose AgentTeams scenario (implemented and merged in code)**, under the **`engineering`** category.
> The scenario definition originates from a single source of truth in `agent-teams-catalog.ts` and `scenario-config-dimensions.ts`, and all default and extended dependencies use the **MIT open-source free license**.

---

## 1. Background & Scenario Positioning

In a multi-repository architecture that separates microservices, client shells, and plugins (for example, the desktop client main repo `xworkmate-app`, the hosted bridge `xworkmate-bridge`, and the connector core `dsh-connectors`), a single feature delivery frequently spans multiple repositories. Traditional single-repo PR review suffers from three blind spots:

1. **Cross-repo Contract Drift**: After interface fields, RPC payloads, or type definitions change in repo A, repos B/C continue consuming the stale contract; single-repo CI stays green while joint integration immediately breaks.
2. **Missed Security Baselines & Credential Boundaries**: Environment variable pass-through, token persistence to disk, overly permissive static defaults, or unapproved privilege relaxations are scattered across PR diffs and easily missed during manual line-by-line review.
3. **Fragmented Test Regression & Traceability**: Teams lack a unified severity-ranked blocker list (`P0/P1/P2`) and an auditable chain linking Issues to each repo's PRs and verification command outputs.

`multi-repo-pr-review` combines **3 parallel read-only audit tracks + 1 human approval gate (4-Bot DAG)** to align architectural boundaries, security baselines, and test evidence prior to merge, enforcing explicit human confirmation before merging.

---

## 2. Scenario Metadata (`AgentTeamScenarioTemplate` Contract)

| Field | Contract Configuration Value |
| :--- | :--- |
| `id` | `multi-repo-pr-review` |
| `category` | `engineering` (Chinese: `工程协同` / English: `Engineering`) |
| `badgeZh` / `badgeEn` | `多仓评审` / `Multi-Repo PR` |
| `titleZh` | `多仓 PR 联合评审 & 安全门禁` |
| `titleEn` | `Multi-Repo PR Review & Security Gate` |
| `summaryZh` | `并行评审关联仓库代码变更、依赖契约与安全红线，输出分级风险单并在合并前触发人工确认。` |
| `summaryEn` | `Review cross-repo diffs, contract alignment, and security baselines in parallel, producing severity-ranked findings before merge approval.` |
| `deliverableZh` | `分级风险清单 (P0/P1/P2) + 安全基线检查单 + 可合并结论` |
| `deliverableEn` | `Severity Findings (P0/P1/P2) + Security Checklist + Merge Verdict` |
| `hasHumanGate` | `true` (enforces mandatory pre-merge human approval gate) |
| `source` | `curated` (Built-in curated scenario #3) |

---

## 3. Multi-Bot Collaboration Topology & Authority Boundaries

```mermaid
flowchart LR
    Trigger["GitHub PR Diff / Local Changes Trigger"] --> Diff["1. diff-reviewer (Arch Review · Read-only)"]
    Trigger --> Sec["2. sec-auditor (Security Audit · Read-only)"]
    Trigger --> Test["3. test-verifier (Test Regression · Read-only)"]
    Diff --> Gate["4. release-gate (Human Gate · Aggregate P0/P1/P2)"]
    Sec --> Gate
    Test --> Gate
    Gate -. "Execute Merge After Human Confirmation" .-> Merge["Safe Multi-Repo PR Merge to Main"]
```

### Role Responsibilities & Operational Boundaries

| Role ID | Chinese / English Label | Permission Boundary | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| `diff-reviewer` | `Diff-Reviewer (架构评审)` / `Diff-Reviewer (Arch)` | **Strictly read-only** | Inspect module boundaries, RPC/API contract compatibility, backward-compatibility convergence, and dead or duplicate logic across the primary and referenced repositories. |
| `sec-auditor` | `Sec-Auditor (安全审计)` / `Sec-Auditor (Security)` | **Strictly read-only** | Audit secret/token injection boundaries, static config defaults, authentication/authorization flows, least-privilege compliance, and potential privilege-escalation risks. |
| `test-verifier` | `Test-Verifier (测试回归)` / `Test-Verifier (Tests)` | **Read-only code + execute tests** | Run static analysis (`typecheck` / `lint`), critical unit tests, and integration test suites; capture real command output and flag coverage gaps. |
| `release-gate` | `Release-Gate (人工放行)` / `Release-Gate (Human Gate)` | **Human approval gate** | Aggregate findings from the three upstream tracks into a `P0` (merge blocker) / `P1` (recommended fix) / `P2` (improvement) security checklist and merge verdict; merging is strictly prohibited before explicit human sign-off. |

> [!IMPORTANT]
> **Read-Only Review & Gate Discipline**: All workspaces bound to this scenario are configured with `readOnly: true`. The 3 upstream audit Bots must never modify source code or push commits remotely; any PR merge may only execute after explicit human confirmation at `Release-Gate`.

---

## 4. Plugin & Skills Dependency Inventory (Open-Source Free First)

### 4.1 Plugin Dependencies

| Plugin Name | Flag | Role | License & Copyright | Upstream / Mirror Repository | Cost Notes |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `@nanmicoder/dsh-agent-teams` | `required: true` | 4-Bot orchestration and parallel collaboration panel | **MIT** · `Copyright (c) 2026 程序员阿江 (Relakkes)` | https://github.com/NanmiCoder/dsh-agent-teams (Distro: https://github.com/ai-workspace-lab/dsh-agent-teams) | Open-source free, built into XWorkmate |
| `@ai-workspace-lab/dsh-connectors` | Recommended | GitHub PR / CI status and remote MCP connector | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-connectors | Open-source free, built into XWorkmate |
| `dsh-deja` | Recommended | Cross-session retrieval of past review decisions, pitfall patterns, and team conventions | **MIT** · `Copyright (c) 2026 Vladislav Shulcz` | https://github.com/vshulcz/deja-vu (Distro: https://github.com/ai-workspace-lab/dsh-deja) | Open-source free, built into XWorkmate |

### 4.2 Required Skills

| Skill Name | Flag | Core Constraints | License & Copyright | Upstream Archive Location |
| :--- | :---: | :--- | :--- | :--- |
| `project-development-standard` | `required: true` | Branch naming, PR target branch, dirty worktree handling, cross-repo coordination, and tagging standards | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/project-development-standard`) |
| `ai-agent-collaboration-standard` | `required: true` | Human-agent collaboration discipline for repo discovery, permission boundaries, PR/deploy, and destructive operations | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/ai-agent-collaboration-standard`) |
| `issue-pr-traceability-standard` | Recommended | Bidirectional Issue -> Branch -> Commit -> PR -> CI traceability chain and cross-repo fan-out constraints | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/issue-pr-traceability-standard`) |

---

## 5. Workspace Bindings & 7-Dimension Scenario Configuration Contract

### 5.1 Bound Workspaces (`workspaces`)

| Workspace ID | Chinese / English Label | Path Hint (`pathHint`) | Role (`role`) | Read-Only (`readOnly`) |
| :--- | :--- | :--- | :--- | :---: |
| `xworkmate-app` | XWorkmate 主仓 / XWorkmate App | `xworkmate-app` | `primary` | `true` |
| `xworkmate-bridge` | Bridge 网关仓 / Bridge Repo | `xworkmate-bridge` | `reference` | `true` |
| `dsh-connectors` | 连接器核心仓 / Connectors Repo | `dsh-connectors` | `reference` | `true` |

### 5.2 7-Dimension Scenario Configuration Details (`CURATED_SCENARIO_CONFIG_DIMENSIONS['multi-repo-pr-review']`)

| Dimension | Config Item ID | Contract Details |
| :--- | :--- | :--- |
| **1. Knowledge Bases (`knowledgeBases`)** | `repo-agents-standards` | Multi-repo `AGENTS.md` and security baselines (`sourceHint: xworkmate-app/AGENTS.md`, `scope: local`, `readOnly: true`) |
| **2. Automations (`automations`)** | `pr-gate-audit` | Manually triggered pre-merge PR review (`schedule: manual`, `owner: xworkmate`, `mode: human-gated`) |
| **3. Task Ingestions (`taskIngestions`)** | `github-pr-events` | GitHub PR diff and CI status ingestion (`source: dsh-connectors (GitHub)`, `triggerType: manual`) |
| **4. Skills (`requiredSkills`)** | — | `project-development-standard` (required), `ai-agent-collaboration-standard` (required), `issue-pr-traceability-standard` (recommended) |
| **5. MCP Services (`mcpServices`)** | `github-mcp` | GitHub MCP (`endpoint: https://api.githubcopilot.com/mcp/`, `authRef: GITHUB_TOKEN / OIDC`, `readOnly: true`, `required: true`) |
| **6. Message Channels (`messageChannels`)** | `dsh-pr-review-thread` | XWorkmate PR review session (`provider: dsh`, `target: xworkmate-session`, `mode: Local / Bridge /acp/rpc`) |
| **7. Collaboration Topology (`collaboration`)** | Orchestration & Gate Policy | Topology: `Diff-Reviewer + Sec-Auditor + Test-Verifier -> Release-Gate (Human Gate)`; `threadIsolation: true`, `maxBotRelays: 3`; Approval gate: `Human sign-off after P0/P1 security and regression checks are green` |

---

## 6. Reusable Bilingual Launch Prompt Templates

* **Chinese Launch Template (`promptZh`)**:
  > 请启动「多仓 PR 联合评审 & 安全门禁」AgentTeams 团队：
  > 1. Diff-Reviewer：检查当前工作区及关联仓库变更的模块边界、接口契约兼容性与死代码/重复逻辑；
  > 2. Sec-Auditor：核对密钥/Token 边界、权限控制、配置默认值与潜在越权风险；
  > 3. Test-Verifier：运行静态分析与关键测试套件并核实覆盖率缺口；
  > 4. Release-Gate（人工放行）：按 P0/P1/P2 汇总阻塞项与验证命令结果，等待人工确认后才执行合并操作。

* **English Launch Template (`promptEn`)**:
  > Launch the "Multi-Repo PR Review & Security Gate" AgentTeams workflow:
  > 1. Diff-Reviewer: inspect architecture boundaries, contract compatibility, and dead/duplicate code across touched repos;
  > 2. Sec-Auditor: verify credential handling, auth boundaries, permissions, and config safety;
  > 3. Test-Verifier: run static analysis and targeted test suites and identify coverage gaps;
  > 4. Release-Gate (Human Approval): summarize P0/P1/P2 findings and verification output, requiring human sign-off before merge.

---

## 7. Acceptance Gates & Security Red Lines

1. **Zero Auto-Merge Red Line**: `hasHumanGate: true` is mandatory. Whenever any open `P0` blocker, failing test, or unverified change exists, `Release-Gate` must output "Block Merge", and bypassing confirmation to invoke `gh pr merge` directly is strictly forbidden.
2. **Read-Only Workspace & Isolation Guarantee**: Both primary and reference repositories remain `readOnly: true` throughout the review phase, and `maxBotRelays` is capped at `3` to prevent infinite Bot relay loops or accidental edits to uncommitted changes.
3. **Verifiable Credentials & Evidence**: GitHub MCP fetches PR diffs and CI status strictly with `readOnly: true`, with auth credentials injected exclusively via `GITHUB_TOKEN / OIDC`. All file paths, test command outputs, and coverage findings cited in reports must come from actual tool executions in the current run — no guessing or redaction omissions.
