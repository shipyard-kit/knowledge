---
title: "Scenario Whitepaper (finops): FinOps Multi-Cloud Cost Attribution & Agent Loop (finops-cost-governance)"
description: "Technical whitepaper for XWorkmate's 8th general-purpose AgentTeams scenario: a 4-Bot FinOps loop built on MCP services (OpenCost / Beakro obsyAgentTeams), local CLI tools (vault / aws / kubectl / owl), and ACP multi-agent orchestration, with 7-dimension configuration and an open-source-free-first dependency inventory."
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-scenario-finops-finops-cost-governance
status: published
tags:
- xworkmate
- agent-teams
- finops
- opencost
- aws-cur2
- athena
- vault
- acp
- whitepaper
---

# Scenario Whitepaper (`finops`): FinOps Multi-Cloud Cost Attribution & Agent Loop (`finops-cost-governance`)

> [!NOTE]
> This document is the implementation technical whitepaper for **XWorkmate's 8th general-purpose AgentTeams scenario (built into the catalog)**, under the **`finops`** category.
> The entire scenario revolves around three core pillars: **MCP data plane + local secure CLI execution plane + ACP multi-agent collaboration**, defaulting to the security contract of **read-only data collection first, IaC drafts isolated in `worktree`, and mandatory human approval for lifecycle and PR merges**.

---

## 1. Background & Scenario Positioning

In multi-cloud and hybrid cluster environments (Kubernetes Homelab + AWS + Guance observability), the real difficulty of cost governance is never "pulling a single total bill," but accurately breaking down isolated billing figures into specific Namespaces, workloads, storage snapshots, and idle resources, and turning them into actionable IaC / Lifecycle reclamation PRs:

1. **Fragmented Multi-Source Definitions**: Kubernetes Pod costs live in OpenCost, detailed cloud billing sits in AWS CUR 2.0 / Athena, and budget alerts alongside live resource state reside in Guance observability and `kubectl`.
2. **Sensitive Credentials & Permissions**: Cost reconciliation touches Vault, AWS Billing, K8s clusters, and resource cleanup. CLI calls must guarantee zero plaintext secret leakage, and Agents must never delete disks or modify S3/EBS Lifecycle policies without explicit approval.
3. **Cross-Environment Offline Resilience**: When a local workstation (such as a Mac Home-Lab) goes offline, the cloud observability plane must still preserve read-only billing analysis while explicitly flagging local execution gaps.

`finops-cost-governance` crystallizes this pipeline into a **4-Bot collaborative loop** powered by three technical pillars:

* **Pillar 1 · MCP Data Plane**: Direct connections to OpenCost MCP (`https://opencost.svc.plus/mcp`), Beakro / Guance `obsyAgentTeams` MCP (`https://agent-api.guance.com/mcp`), and Guance Owl / VictoriaMetrics.
* **Pillar 2 · Local CLI Tool Plane**: Secure local shell invocations of `vault`, `aws` (Athena `opencost.cur2`), `kubectl`, and `owl` to verify live resources and snapshot status.
* **Pillar 3 · ACP Multi-Agent Collaboration**: Orchestrates heterogeneous agents such as Antigravity and Claude Code over ACP for multi-cloud cost attribution, ROI ranking, and `iac_modules` draft generation (with optional Slack `#finops` same-channel `@mention` + single-thread audit trail).

---

## 2. Scenario Metadata (`AgentTeamScenarioTemplate` Contract)

| Field | Distribution Configuration Value |
| :--- | :--- |
| `id` | `finops-cost-governance` |
| `category` | `finops` (Chinese: `FinOps 成本` / English: `FinOps`) |
| `badgeZh` / `badgeEn` | `FinOps 闭环` / `FinOps Loop` |
| `titleZh` | `FinOps 多云成本归因与协作闭环` |
| `titleEn` | `FinOps Multi-Cloud Cost Attribution & Agent Loop` |
| `summaryZh` | `核心围绕 1) MCP 服务（OpenCost / Beakro obsyAgentTeams）、2) 本地 CLI 工具调用（vault / aws / kubectl / owl）、3) ACP 多 Agent 协同（可选接入 Slack #finops Thread 审批）。` |
| `summaryEn` | `Built on three core pillars: 1) MCP services (OpenCost / Beakro obsyAgentTeams), 2) local CLI tools (vault / aws / kubectl / owl), and 3) ACP multi-agent calls, with Slack #finops channels optional.` |
| `deliverableZh` | `多云成本归因报告 + CUR 2.0 对账单 + IaC/Lifecycle 草案 + 人工审批留痕` |
| `deliverableEn` | `Multi-Cloud Cost Report + CUR 2.0 Reconciliation + IaC/Lifecycle Draft + Approval Log` |
| `hasHumanGate` | `true` (enforces mandatory human approval gate) |

---

## 3. Multi-Bot Collaboration Topology & Authority Boundaries

```mermaid
flowchart LR
    Guance["1. @finops-guance (Guance Billing/Alerts · Cloud 7x24 Read-only)"] --> Agy["2. @finops-agy (OpenCost / Athena / CLI Check)"]
    Agy --> Gpt["3. @finops-gpt (Multi-Cloud Attribution & ROI Decisions)"]
    Gpt --> GrokBuild["4. @finops-grok-build (IaC / Lifecycle Drafts · worktree)"]
    GrokBuild --> Gate["Human Approval Gate (XWorkmate Sign-off / Optional Slack #finops Audit Trail)"]
```

### Role Responsibilities & Operational Boundaries

| Role ID | Chinese / English Name | Permission Boundary | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| `finops-guance` | `@finops-guance (观测云账单/告警)` / `@finops-guance (Owl Telemetry)` | **Cloud strictly read-only** | Monitors Guance budget/billing threshold alerts 7x24, conducts cloud read-only triage via `obsyAgentTeams` MCP and Owl; falls back to cloud-side analysis and flags local execution gaps when the local workstation is offline. |
| `finops-agy` | `@finops-agy (OpenCost / Athena / PR)` / `@finops-agy (OpenCost / CUR2)` | **Read-only collection + billing reconciliation** | Invokes OpenCost MCP and local `vault` / `aws` (Athena `opencost.cur2`) / `kubectl` / `owl` CLIs to reconcile K8s costs, CUR 2.0 billing data, and live snapshot states. |
| `finops-gpt` | `@finops-gpt (多云成本归因与决策)` / `@finops-gpt (Cost Attribution)` | **Read-only analysis + decision recommendations** | Combines `docs/finops/cost-attribution-spec.md` and `/deja` historical optimization records to perform multi-cloud cost allocation, idle-resource detection, and savings ROI ranking. |
| `finops-grok-build` | `@finops-grok-build (IaC / Lifecycle 草案)` / `@finops-grok-build (IaC Drafts)` | **Isolated `worktree` drafts + human gate** | Generates Terraform / Lifecycle reclamation and rightsizing drafts inside an isolated `iac_modules` `worktree` and `gitops`, pausing at the XWorkmate human approval gate before modifying config or merging PRs. |

> [!IMPORTANT]
> **High-Risk Write Operation Red Line**: Every CLI collection command must stay read-only with zero credential echo. Any write action — deleting snapshots, downsizing instances, modifying S3/EBS Lifecycle rules, or merging IaC PRs — must be explicitly approved by a human in XWorkmate (optionally mirrored to a single Slack `#finops` thread). Bots are strictly forbidden from cross-thread execution or self-approval.

---

## 4. Dependency Bill of Materials: Plugins (Open-Source Free First)

### 4.1 Core Default Required (`required: true`, 100% Open-Source Free)

| Plugin Name | Role | License & Copyright | Upstream Repository | Cost / Runtime Notes |
| :--- | :--- | :--- | :--- | :--- |
| `@nanmicoder/dsh-agent-teams` | 4-Bot collaborative orchestration, thread isolation, and relay limit control | **MIT** · `Copyright (c) 2026 程序员阿江 (Relakkes)` | https://github.com/NanmiCoder/dsh-agent-teams (Distro: https://github.com/ai-workspace-lab/dsh-agent-teams) | Open-source free, built into XWorkmate |
| `@ai-workspace-lab/dsh-connectors` | Core MCP connectors (OpenCost / Beakro / Vault / Cloud) | **MIT** · `Copyright (c) 2026 ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-connectors | Open-source free, built into XWorkmate |
| `@ai-workspace-lab/dsh-subagent-antigravity` | ACP subagent scheduler (integrates with `agy` CLI) | **MIT** · `Copyright (c) 2026 ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-subagent-antigravity | Open-source free, built into XWorkmate |
| `@ai-workspace-lab/dsh-connector-owl` | Guance Owl read-only connector and Vault KV v2 integration | **MIT** · `Copyright (c) 2026 ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-connector-owl | Open-source free, handles Guance billing and monitoring evidence |

### 4.2 Recommended Companion Plugins (Open-Source Free, Enable on Demand)

| Plugin Name | Role | License & Copyright | Upstream Repository | Notes & Fallback Boundary |
| :--- | :--- | :--- | :--- | :--- |
| `@deepseek-ai/dsh-subagent-claude-code` | Upstream optional subagent extension (Desktop evaluation only) | **MIT** · `Copyright (c) 2026 DeepSeek` | https://github.com/deepseek-ai/deepseek-harness | **Strictly excluded** on Cloud-Web Multi-Tenant and No-Anthropic compliant deployments; prefer `dsh-subagent-antigravity` or `dsh-litellm-panel` |
| `@ai-workspace-lab/dsh-connector-otel-prom` | VictoriaMetrics / PromQL resource utilization verification | **MIT** · `Copyright (c) 2026 ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-connector-otel-prom | Open-source free, verifies actual CPU/memory watermarks and idleness criteria |
| `dsh-slack` | Slack `#finops` same-channel `@mention` alerts and approval mirror (optional) | **MIT** · `Copyright (c) 2026 STARDUSTLC666` | https://github.com/STARDUSTLC666/dsh-slack | Open-source free, built into XWorkmate; when unconfigured, the loop runs entirely inside the local XWorkmate workbench |

---

## 5. Dependency Bill of Materials: Skills (Open-Source Free First)

| Skill Name | Required Flag | Role & Responsibilities | License & Copyright | Upstream URL |
| :--- | :---: | :--- | :--- | :--- |
| `aws-billing-and-cost-management` | `required: true` | AWS bill analysis, CUR/Athena queries, Savings Plans / Compute Optimizer recommendations | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills |
| `capacity-cost-and-resource-lifecycle` | `required: true` | Capacity assessment, cost ownership, snapshot/reserved IP management, and safe resource retirement standards | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/operations-management/capacity-cost-and-resource-lifecycle`) |
| `owl-diagnostics` | Recommended | Guance `owl` CLI standards and read-only DQL query guardrails | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills |
| `secrets-identity-and-access-governance` | Recommended | Vault policies, least-privilege OIDC, zero-plaintext credentials, and isolation boundary governance | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/operations-management/secrets-identity-and-access-governance`) |

---

## 6. Workspace Bindings & 7-Dimension Scenario Configuration Contract

### 6.1 Bound Workspaces (`workspaces`)

| Workspace ID | Role Label | Path Hint (`pathHint`) | Isolation Mode (`role`) | Read-Only (`readOnly`) |
| :--- | :--- | :--- | :--- | :---: |
| `gitops` | GitOps 声明仓 / GitOps Declarations | `gitops` | `primary` | `false` |
| `iac-modules` | IaC / Lifecycle 模块 / IaC / Lifecycle Modules | `iac_modules` | `worktree` | `false` |
| `observability` | 观测与成本规则仓 / Observability & Cost Rules | `observability.svc.plus` | `reference` | `true` |

### 6.2 7-Dimension Configuration Details (`CURATED_SCENARIO_CONFIG_DIMENSIONS['finops-cost-governance']`)

| Dimension | Config Item ID | Detailed Contract |
| :--- | :--- | :--- |
| **1. Knowledge Bases (`knowledgeBases`)** | `finops-cost-spec` | FinOps cost definitions and allocation spec (`sourceHint: docs/finops/cost-attribution-spec.md`, `scope: shared`, `readOnly: true`) |
| | `aws-cur2-schema` | AWS CUR 2.0 / Athena schema handbook (`sourceHint: opencost.cur2`, `scope: cloud`, `readOnly: true`) |
| | `deja-finops-memory` | `/deja` historical cost optimization and approval decision store (`sourceHint: dsh-deja`, `scope: local`, `readOnly: false`) |
| **2. Automations (`automations`)** | `finops-daily-patrol` | Daily multi-cloud cost and billing anomaly patrol (`schedule: 0 9 * * *`, `owner: beakro`, `mode: read-only`) |
| | `finops-weekly-idle-audit` | Weekly idle resource & snapshot cleanup drafts (`schedule: 0 10 * * 1`, `owner: xworkmate`, `mode: human-gated`) |
| **3. Task Ingestions (`taskIngestions`)** | `guance-billing-alert` | Guance billing/budget threshold alert (`source: Beakro / Guance`, `triggerType: alert`, `targetHint: @finops-guance`) |
| | `slack-finops-mention` | Slack `#finops` `@mention` thread trigger (`source: dsh-slack Socket Mode`, `triggerType: mention`, `targetHint: #finops`) |
| | `opencost-anomaly-delta` | OpenCost day-over-day cost spike event (`source: opencost.svc.plus`, `triggerType: poll`) |
| **4. Skills (`requiredSkills`)** | — | `aws-billing-and-cost-management` (required), `capacity-cost-and-resource-lifecycle` (required), `owl-diagnostics`, `secrets-identity-and-access-governance` |
| **5. MCP Services (`mcpServices`)** | `opencost-homelab` | OpenCost Homelab MCP (`endpoint: https://opencost.svc.plus/mcp`, `authRef: Vault BasicAuth`, `readOnly: true`, `required: true`) |
| | `obsy-agent-teams` | Beakro / Guance obsyAgentTeams MCP (`endpoint: https://agent-api.guance.com/mcp`, `authRef: Vault Bearer (Guance Workspace ID)`, `readOnly: true`, `required: true`) |
| | `dsh-connector-owl` | Guance Owl MCP (`endpoint: https://beakro.guance.com/`, `authRef: Vault KV v2`, `readOnly: true`, `required: true`) |
| | `dsh-connector-otel-prom` | VictoriaMetrics / PromQL MCP (`endpoint: dsh-connector-otel-prom`, `authRef: Vault KV v2`, `readOnly: true`) |
| | `aws-athena-cur2` | AWS Athena (`endpoint: athena://opencost.cur2`, `authRef: AWS OIDC ReadOnly`, `readOnly: true`) |
| | `vault-server` | HashiCorp Vault credential plane (`endpoint: https://vault.svc.plus`, `authRef: VAULT_TOKEN`, `readOnly: true`, `required: true`) |
| **6. Message Channels (`messageChannels`)** | `slack-finops-guance` / `slack-finops-agy` / `slack-finops-gpt` / `slack-finops-grok-build` | 4 Bots optionally share `#finops` (`Beakro` / `Socket Mode (dsh-slack)` / injected via separate Bot Apps; hosted in local XWorkmate sessions when Slack is unconfigured) |
| **7. Collaboration Topology (`collaboration`)** | Orchestration, Loop Guard & Offline Fallback | `threadIsolation: true`, `mentionOnly: true`, `maxBotRelays: 3`; all write operations require human approval via Slack `#finops` thread or local XWorkmate confirmation; when the local workstation is offline, Beakro keeps cloud read-only analysis active and explicitly flags the local CLI execution gap. |

---

## 7. Reusable Bilingual Launch Prompt Templates

The templates below align with the `finops-cost-governance` definition in `CURATED_AGENT_TEAM_SCENARIOS` and can be copied directly or launched with one click through the XWorkmate Bot team:

* **Chinese Launch Template (`promptZh`)**:
  > 请作为 AgentTeams Captain 启动「FinOps 多云成本归因与协作闭环」（三大核心：MCP + 本地 CLI + ACP 多智能体；Slack 频道为可选项，默认严格只读采集、写操作人工闸门）：
  > 1. **MCP 数据面（`@finops-guance` / `@finops-agy`）**：优先调用 OpenCost MCP（`https://opencost.svc.plus/mcp`）与 Beakro obsyAgentTeams MCP（`https://agent-api.guance.com/mcp`）拉取 K8s 成本、观测云告警与账单口径；
  > 2. **本地 CLI 工具调用**：通过本地 bash/zsh 调用 `vault`、`aws`（Athena `opencost.cur2`）、`kubectl`、`owl` 等 CLI 核对实机资源与快照状态，严禁打印明文凭据；
  > 3. **ACP 调用其他 Agent（`@finops-gpt` / `@finops-grok-build`）**：通过 ACP 协同 Antigravity / Codex / Claude Code 完成多云成本归因、ROI 排序与 IaC/Lifecycle 草案生成；
  > 4. **人工审批闸门（Slack 可选）**：所有修改 Lifecycle / 合 PR 的写操作先在 XWorkmate 发起人工确认（若已配置 `dsh-slack` 可选同步至 `#finops` 单 Thread 留痕）。

* **English Launch Template (`promptEn`)**:
  > Act as AgentTeams Captain and launch the "FinOps Multi-Cloud Cost Attribution & Agent Loop" (3 core pillars: MCP + Local CLI + ACP Multi-Agent; Slack channels optional, read-only first, human-gated writes):
  > 1. **MCP Data Plane (`@finops-guance` / `@finops-agy`)**: query OpenCost MCP (`https://opencost.svc.plus/mcp`) and Beakro obsyAgentTeams MCP (`https://agent-api.guance.com/mcp`) for K8s cost, alerts, and billing telemetry;
  > 2. **Local CLI Execution**: invoke local `vault`, `aws` (Athena `opencost.cur2`), `kubectl`, and `owl` CLIs cleanly in shell without echoing plaintext secrets;
  > 3. **ACP Multi-Agent Calls (`@finops-gpt` / `@finops-grok-build`)**: orchestrate Antigravity / Codex / Claude Code over ACP for multi-cloud attribution, savings ranking, and IaC/Lifecycle drafts;
  > 4. **Human Gate (Slack optional)**: wait for explicit XWorkmate human confirmation before any PR/lifecycle write (optionally mirror to Slack `#finops` when `dsh-slack` is configured).

---

## 8. Acceptance Gates & Security Red Lines

### 8.1 Acceptance Gates

1. **Three-Pillar Data Consistency**: Every multi-cloud cost attribution report must explicitly record the OpenCost MCP definition, AWS CUR 2.0 / Athena reconciliation results, and the timestamp of local `kubectl`/`owl` live checks, separating out unallocated items or sync lag whenever discrepancies occur.
2. **Draft Isolation & Rollbackability**: IaC / Lifecycle change drafts generated by `finops-grok-build` must reside in an isolated `iac_modules` `worktree` or unmerged PR, accompanied by estimated monthly savings and rollback commands.
3. **Explicit Offline Fallback Notice**: Whenever the local shell environment or `opencost-homelab` is unreachable, `@finops-guance` maintains cloud-side read-only billing analysis and marks "Local CLI verification not executed" at the top of the report.

### 8.2 Security Red Lines

* **Zero Plaintext Credentials via Vault / OIDC**: When invoking `vault`, `aws`, `kubectl`, or `owl`, printing `VAULT_TOKEN`, BasicAuth passwords, or cloud credentials to stdout, Markdown reports, or Slack threads is strictly prohibited.
* **All MCPs Read-Only by Default**: `opencost-homelab`, `obsy-agent-teams`, `dsh-connector-owl`, `dsh-connector-otel-prom`, `aws-athena-cur2`, and `vault-server` are all wired with `readOnly: true`. Destroying resources directly via MCP is forbidden.
* **Slack Loop Guard & Single-Thread Approval Boundary**: When multiple Bots share `#finops`, enforce `mentionOnly: true`, `threadIsolation: true`, and `maxBotRelays: 3`. Every Lifecycle modification or PR merge must route back to the XWorkmate human approval gate before execution.
