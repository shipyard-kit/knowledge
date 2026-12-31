---
title: "AI-SaaS Observability S1 · 11: Measuring Real AI Operations ROI with Guance Agent Monitoring and Workbench Analytics"
description: "Starting from a live 11-turn, 41-step, 5.7M-token SRE loop (18% cache hit rate), we design a dual-track observability model pairing Guance Agent Monitoring (cloud GPT traces, OWL, BYOK, source-security review) with XWorkmate's local DSH Workbench Analytics (AGY session ledger & quota circuit breakers)."
date: 2026-12-29
author: Haitao Pan
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-11-agent-token-roi.webp
entity: open-platform
doc_type: blog
lang: en
status: published
categories:
  - Workshop
tags:
  - Workshop
  - AI-SaaS Observability S1
  - Agent Observability
  - Token ROI
  - BYOK
  - XWorkmate
---

## Introduction: Opening the Black Box of AI Operations Spend

A recent multi-bot SRE closed-loop run left us with concrete telemetry: **11 turns, 41 steps, 5.7M tokens consumed, and only an 18% cache hit rate**. It solved the incident, but raised three immediate engineering questions:

1. Were those 5.7M tokens spent on real root-cause analysis or wasted in repetitive tool loops?
2. How do you run routine tasks reliably inside a **~$10/month Google AI Studio budget** without surprise overruns?
3. Who audits the security of AI-generated PRs coming out of isolated worktrees?

There is also a practical coverage gap: **Guance Agent Monitoring natively tracks GPT and OpenAI-compatible models, but does not natively cover AGY (Antigravity)**. Rather than waiting for one platform to cover everything, we split AI observability into a **dual-track complementary architecture**: Guance handles cloud GPT traces, security review, and shared team context, while **XWorkmate + DSH plugins (`@ai-workspace-lab/dsh-workbench-analytics`)** close the local AGY and delivery-ledger gap.

## 1. Dual-Track Split: Cloud Telemetry vs. Local Execution Ledger

| Dimension | Cloud Track: Guance Agent Monitoring + OWL / Obsy | Local Track: XWorkmate + DSH Plugin Ecosystem |
| :--- | :--- | :--- |
| **Model Coverage** | Native **GPT & OpenAI-compatible** models | Covers **AGY (Antigravity)** and local multi-source sessions |
| **Primary Source** | Cloud Session / Trace / Token & tool-call spans | Local `DSH_HOME/sessions/` (`.jsonl` & multi-frame `.v4.jsonl.zstd`) |
| **Key Capabilities** | OWL `Session ID` / `Trace ID` lookup; QueryHub NL external queries; Obsy source-security review Skill | 6-view workbench dashboard, exact token breakdown, `dsh-aistudio-cloud-provider` quota caps, GitHub Projects v2 delivery alignment |
| **Security Boundary** | `none`/`preview` capture; no raw sensitive prompts stored | Host-side GitHub/Vault credential reuse; routes guarded by `webServer.verifyDesktop`; zero frontend token exposure |
| **Core Question Solved** | Live triage collaboration, trace debugging, PR security gate | Exact local unit economics: `Net Tokens / Merged Effective PRs` |

## 2. Local Track: Accurate Token Accounting in Workbench Analytics

`@ai-workspace-lab/dsh-workbench-analytics` (optional standalone plugin, `v0.2.0`) fixes two common distortions—double-counting cached tokens and disconnecting token spend from merged PRs:

1. **Multi-format parsing & exact token math**: aggregates `.jsonl` and `.v4.jsonl.zstd` under `DSH_HOME/sessions/`, separating `uncachedInputTokens`, `cacheReadTokens`, `cacheWriteTokens`, `reasoningTokens`, and `tokensPerSec`. When OpenAI logs include `cached_tokens` inside `prompt_tokens`, it deducts them automatically. All `/plugins/workbench-analytics/*` endpoints require `webServer.verifyDesktop`.
2. **Six views + GitHub Projects v2 alignment**: Overview, Model Analysis, My Todos, Projects, 5-column Task Board, and Inbox—reusing `@ai-workspace-lab/dsh-connectors` GitHub credentials host-side with zero tokens leaked to frontend or cache files.
3. **Multi-account quota protection**: paired with `@haitaopanhq/dsh-aistudio-cloud-provider` (`generativelanguage.googleapis.com/v1beta/openai`), each account enforces independent `RPM`, `RPD`, `TPM`, `TPD`, and `monthlyUsd` caps, blocking locally and rotating to a backup account before budget exhaustion.

## 3. Cloud Track: Three Guance December AI Upgrades

### 1. OWL Session & Trace Lookup

Query complete sessions, tool-call chains, and token usage by `Session ID` or `Trace ID`, and pair with **QueryHub** for cross-source natural-language queries (e.g., investigating legacy `30.75s` Postgres slow SQL). On XWorkmate, `@ai-workspace-lab/dsh-connector-owl` defaults to a 15-tool read-only allowlist with long-lived secrets in Vault KV v2 (`kv/observability/datakit/hk-commercial`), strictly prohibiting storing one-time `OWL_TEMP_CODE` in Vault or local cache.

### 2. BYOK Tiered Model Routing

Combine AIHub and BYOK groups inside the 4-Bot DAG (`t1-triage -> t2-rca -> t3-repair -> t4-review`):

- **Triage / alert dedup (`alert-oncall`)**: lightweight fast models to cut noise cheaply;
- **RCA / code repair (`ops-analyst` / `codeagent-fixer`)**: stronger reasoning models only where needed.

> Note: controlled A/B benchmarks comparing single-model vs. BYOK tiered routing are queued for live sampling (`[pending live validation]`).

### 3. Obsy Agent Teams Shared Threads & Source-Security Review Skill

Run the **Source-Security Review Skill** on PRs produced in isolated worktrees to flag injection, privilege-escalation, or timeout risks before human merge approval (initial production finding distribution and false-positive rate `[pending live validation]`).

## 4. Three Guardrails for Indie Developers

1. **Set capture boundaries first**: enforce `none`/`preview` modes; never log raw prompts, API keys, `OWL_TOKEN`, or Webhook HMAC secrets.
2. **Track unit delivery cost instead of raw token anxiety**: divide net tokens by merged effective PRs and push `cacheReadTokens` hit rate well above 18%.
3. **Embrace dual-track visibility**: monitor GPT natively in Guance and cover AGY locally in XWorkmate + DSH rather than losing half your real spend for a single-pane illusion.
