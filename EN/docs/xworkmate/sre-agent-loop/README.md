---
title: XWorkmate Composable SRE / OPS / Alert / CodeAgent Closed-Loop Plugin Plan Overview
description: Overview of the 4-Bot observability-driven R&D and operations closed-loop plan built on open de facto standards, fully independent optional plugins (builtIn false), and Vault Server KV v2 credential management.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-sre-agent-loop-readme
status: proposed-not-applied
date: 2026-12-02
tags:
- xworkmate
- deepseek-harness
- dsh
- agent-teams
- sre
- acp
- mcp
- owl
- vault
- reference
---

# XWorkmate Composable SRE / OPS / Alert / CodeAgent Closed-Loop Plugin Plan Overview

> [!IMPORTANT]
> **Document status: Planning draft (`proposed-not-applied`)**. This directory defines the **target evolution architecture, protocol contracts, Vault KV v2 credential paths, and phased implementation roadmap** built on top of the XWorkmate DSH distribution (`@deepseek-ai/dsh@0.2.2-rc.5`) and existing ecosystem plugins. All new plugin repositories, AgentTeams `profiles` templates, and Vault paths described here are design specifications and **do not represent completed development or production acceptance**. Example configurations contain no real credentials, real tokens, or local machine paths.

---

## 1. Planning Background and Closed-Loop Positioning

Following the completion of the [XWorkmate DeepSeek Harness Distribution Architecture](../dsh-distro/README.md) and the independent optional workbench plugin `@ai-workspace-lab/dsh-workbench-analytics` (including `Workbench -> Task Board` and `Connectors -> GitHub` sync), the next evolutionary goal is to bring the **AI-Native R&D and operations closed loop**—**"observability discovery → triage and localization → parallel remediation → review and release → production runtime → telemetry feedback"**—to XWorkmate via **fully pluginized, freely composable, non-built-in (`"builtIn": false`)** extensions:

1. **① SRE Navigator Bot (`sre-navigator`)**: Responsible for global SLO/alert overviews, incident severity classification and task decomposition (DAG), approval gates, and scheduling automated post-merge verification checks.
2. **② OPS Bot (`ops-analyst`)**: Responsible for read-only observability queries and root cause analysis (RCA), correlating **standard MCP / Guance Owl** with a **standard ACP read-only Code Agent** to produce structured diagnostic reports with time windows and evidence chains.
3. **③ Alert Bot (`alert-oncall`)**: Responsible for on-call alert ingestion, fingerprint deduplication, suppression/noise reduction, Runbook pre-checks, and human-confirmation escalation for high-risk actions.
4. **④ CodeAgent Bot (`codeagent-fixer`)**: Responsible for driving local `codex`, `gemini`, `grok-build` (`grok agent stdio`), or `antigravity` CLI via the **standard ACP protocol** inside an isolated `git worktree` to implement minimal fixes, execute unit tests, and open Draft PRs (**Claude Code CLI is strictly prohibited, including passthrough via `custom` commands**).

---

## 2. Four Core Engineering Principles

### 1. Fully Pluginized, Freely Composable, Never Built In (`builtIn: false`)
- Every new capability is delivered as an independent repository and standalone optional DSH plugin; it is **never added** to `xworkmate-app`'s default `distro.manifest.json` or `profile/package.json`.
- Zero modifications to upstream `@deepseek-ai/dsh*` or `@nanmicoder/dsh-agent-teams` kernels. Strong `package.json` dependencies between plugins are forbidden; all collaboration uses Cordis `ctx.inject([...])` for **optional service discovery and graceful degradation**.

### 2. De Facto Standards First, Zero Vendor Lock-In
- **Tool integration**: **MCP** (Model Context Protocol, JSON-RPC 2.0), aligned with the existing `mcp-bridge` in `@ai-workspace-lab/dsh-connectors`.
- **Local CLI orchestration**: **ACP** (Agent Client Protocol, JSON-RPC 2.0 over stdio)—one protocol adapting Codex CLI (`codex-acp`), Gemini CLI (`gemini-acp`), Grok-build CLI (`grok-build-acp` / `grok agent stdio`), and other local coding agents; **Claude Code CLI is strictly prohibited (including invocation via `custom` commands)**.
- **Observability and alerting**: **OpenTelemetry (OTLP)** semantic conventions, **PromQL / LogQL / TraceQL**, **Prometheus Alertmanager Webhook v4**, and **CloudEvents 1.0**; a thin adapter also seamlessly reuses Guance **Owl CLI** (`owl sync/show/exec`) and the official `owl-diagnostics` Skill.
- **Knowledge and runbooks**: **Agent Skills open specification (`SKILL.md`)**, allowing a single troubleshooting and on-call spec to be consumed by both DSH Bots and local CLIs.
- **Code and scheduling**: **`git worktree`** + standard Git Forge APIs (GitHub / GitLab / Gitea) + **5-field Cron / RFC 5545 RRULE**.

### 3. Unified Credential Management via Vault Server KV v2
- All observability system tokens/API keys (including credentials obtained after Owl CLI exchange), Webhook HMAC secrets, and Git Forge automation credentials are **stored in Vault Server KV v2** (following the platform path convention `kv/<scope>/svc.plus/...`).
- The Host side assigns only minimal read-only policies per Bot role, injecting credentials at runtime via memory or sanitized short-lived environment variables—**never persisted to disk, never returned to the browser, never passed through to untrusted downstream documents, and never committed to Git**.

### 4. Separation of Powers and Human Approval Gates for High-Risk Actions
- **Read-only diagnosis (OPS Bot) ≠ on-call triage (Alert Bot) ≠ isolated remediation (CodeAgent Bot) ≠ release & merge (human review)**.
- Production restarts, traffic shifting, scaling, broad alert silences, and merges to `main` are all strictly gated behind human confirmation; CodeAgent opens Draft PRs only by default.

---

## 3. End-to-End Closed-Loop Topology

```mermaid
flowchart TB
  subgraph Triggers["1. Standard Trigger Entrypoints"]
    AlertIn["Alertmanager v4 / CloudEvents Webhook"]
    OwlPoll["Owl Event Polling (owl.event.list)"]
    SchedIn["Automated Tasks (dsh-schedule Cron / RRULE)"]
  end

  subgraph VaultPlane["2. Vault Server KV v2 Credential Control Plane"]
    VaultKV["Vault KV v2\n(kv/<scope>/svc.plus/services/sre-agent-loop/...)"]
    HostCred["DSH Host Credentials & Scrubber"]
  end

  subgraph Caps["3. Composable Capability Base Plugins (builtIn: false)"]
    OwlPlug["@ai-workspace-lab/dsh-connector-owl\n(Owl CLI + owl-diagnostics + MCP bridge)"]
    PromPlug["@ai-workspace-lab/dsh-connector-otel-prom\n(Prometheus / VictoriaMetrics / Loki / Tempo)"]
    AcpPlug["@ai-workspace-lab/dsh-subagent-acp\n(ACP stdio: Codex / Gemini / Grok-build CLI)"]
  end

  subgraph TeamLoop["4. AgentTeams 4-Bot Orchestration Plugin (@ai-workspace-lab/dsh-sre-agent-loop)"]
    SRE["① SRE Navigator Bot (Captain)"]
    Alert["③ Alert Bot (On-Call)"]
    OPS["② OPS Bot (Read-Only RCA)"]
    Code["④ CodeAgent Bot (worktree repair)"]
  end

  subgraph WorkSurface["5. Workbench · Git Forge · Verification Loop"]
    Board["@ai-workspace-lab/dsh-workbench-analytics\n(5-column Task Board · Evidence Archive)"]
    GitForge["@ai-workspace-lab/dsh-connectors\n(GitHub / GitLab / Gitea Issue & Draft PR)"]
  end

  VaultKV -->|Least-privilege read-only per role| HostCred
  HostCred --> OwlPlug & PromPlug & GitForge

  AlertIn & OwlPoll --> Alert
  SchedIn --> SRE
  Alert -->|Converge & escalate Incident| SRE
  SRE -->|Dispatch diagnosis| OPS
  SRE -->|Dispatch repair| Code

  OPS & Alert <-->|Read-only MCP / Owl| OwlPlug & PromPlug
  OPS <-->|ACP read-only analysis| AcpPlug
  Code <-->|ACP worktree write + tests| AcpPlug

  SRE <-->|Sync Incident cards| Board
  SRE & Code <-->|Issue ↔ Draft PR| GitForge
  GitForge -.->|Schedule delayed verify after merge| SchedIn
```

---

## 4. Document Navigation

| Document | Core Content | Status |
|---|---|---|
| [01-composable-plugin-architecture.md](01-composable-plugin-architecture.md) | Lego-style composable plugin matrix (`builtIn: false`), A/B/C/D typical combination scenarios, Cordis 4.1 zero-hard-dependency service discovery contracts, and `tsdown` delivery standards | Planning draft |
| [02-bot-roles-agent-teams-and-closed-loop.md](02-bot-roles-agent-teams-and-closed-loop.md) | Responsibilities of the 4 Bots, dual-channel execution strategy, `@nanmicoder/dsh-agent-teams` `profiles`/`toolPolicies`/`quality-gates` orchestration model, closed-loop state machine with the 5-column workbench board / GitHub / `dsh-schedule`, and standard data contracts | Planning draft |
| [03-owl-cli-acp-bridge-and-open-standards.md](03-owl-cli-acp-bridge-and-open-standards.md) | Open de facto standards selection matrix, Guance Owl CLI + `owl-diagnostics` Skill reuse procedures, and standard ACP bridge design for local Codex / Gemini / Grok-build CLIs (including the strict ban on Claude Code CLI) | Planning draft |
| [04-vault-kv-credentials-security-and-roadmap.md](04-vault-kv-credentials-security-and-roadmap.md) | Vault Server KV v2 path and field contracts based on `cmdb-vault-paths`, least-privilege policies, runtime credential delivery rules, security red lines, and Step 0 + Phase 1–4 implementation roadmap | Planning draft |
| [05-step-by-step-owl-xworkmate-sre-closed-loop-guide.md](05-step-by-step-owl-xworkmate-sre-closed-loop-guide.md) | Step-by-step deployment and configuration manual for Guance Owl CLI (`v1.10.0`) + 4 independent optional XWorkmate plugins, troubleshooting guide, and Agent Teams (`TC-01`–`TC-10`) verification test suite | Implemented guide |

---

## 5. Related Baseline Documents

- [XWorkmate DSH Distribution Engineering Reference Overview](../dsh-distro/README.md)
- [CMDB Multi-Cloud Collection and Database Vault Path Plan](../../../../internal/ops/plans/cmdb-vault-paths.zh.md)
- [Multi-Cloud Resource Three-Tier Permissions, IAM, Vault Security Integration, and Shared CMDB Technical Specification Whitepaper](../../whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper.md)
- [Infrastructure-MCP-Server Deployment, Centralized Observability, CMDB, and QMD Memory System Delivery Panoramic Technical Specification](../../reference/infrastructure-mcp-observability-cmdb-qmd-delivery-spec.md)
