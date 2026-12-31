---
title: "AI-SaaS Observability S1 · 07: Building a Production SRE Loop with DeepSeek Harness, Owl, and ACP"
description: "Wiring Guance Owl (83 read-only owl_* tools) and open-source telemetry backends into XWorkmate (DeepSeek Harness) via pluggable connectors, orchestrating a 4-Bot DAG over standard ACP JSON-RPC 2.0 from 7-hour APM triage to isolated worktree PR (accounts#359) and Flagger canary rollout."
date: 2026-12-12
author: Haitao Pan
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-07-owl-acp-sre-loop.webp
entity: open-platform
doc_type: blog
lang: en
status: published
categories:
  - Workshop
tags:
  - Workshop
  - AI-SaaS Observability S1
  - DeepSeek Harness
  - Agent Teams
  - ACP
  - SRE
---

## 1. From a 15-Minute Illusion to a 7-Hour Truth: Guance Owl & Multi-Source Connectors

Dual-mode OpenTelemetry and DDTrace instrumentation solves data collection, but copying trace IDs, error logs, and time windows into an LLM by hand remains slow during tail-latency incidents.

On top of XWorkmate (built on DeepSeek Harness `dsh`), we abstracted telemetry collection into two dynamically discovered Cordis read-only connectors so the workbench stays decoupled from any single vendor:

- **Guance Owl connector (`dsh-connector-owl`)**: pulls credentials strictly from Vault KV v2 (`kv/observability/datakit/hk-commercial`) with zero plaintext tokens on disk, syncing and caching **83 read-only `owl_*` diagnostic tools** from `cn6-owl-api.guance.one` with circuit-breaker protection on auth failures.
- **Open-source observability connector (`dsh-connector-otel-prom`)**: exposes `obs_promql_query`, `obs_logql_query`, `obs_trace_query`, and `obs_alertmanager_alerts` with per-channel graceful degradation.

![Guance APM 7-hour overview](/content/06-workshops/ai-saas-observability-s1/assets/w07-02-guance-apm-7h-overview.jpg)

Extending the APM window from a calm 15 minutes to a **7-hour window (2026-12-03 00:45–08:15 UTC+8)** surfaced two hidden production defects immediately:

1. **100% 503 with a log blind spot**: `GET /api/referrals/campaign` returned **503 on all 258 requests** alongside **11,452 error spans** and **2,048 failed requests**, yet platform error logs showed **0**.
2. **Tail-latency aggregate SQL**: `GET /api/account/usage/summary` (760 calls) hit **30.75 s P99**, paired nearly 1:1 with two slow aggregate SQL queries (**17.99 s** and **13.21 s P99**).

## 2. Orchestrating a 4-Bot Team via AgentTeams & Standard ACP

Instead of one monolithic prompt, `dsh-sre-agent-loop` and `dsh-subagent-acp` split responsibilities across a 4-Bot DAG:

![Bot team plugin status cards in XWorkmate](/content/06-workshops/ai-saas-observability-s1/assets/w07-05-xworkmate-plugins-cards.jpg)

- **Declarative DAG (`dsh-sre-agent-loop`)**: `--profile sre-closed-loop` chains `t1-triage` (alert dedup) -> `t2-rca` (read-only root-cause report) -> `t3-repair` (isolated worktree fix) -> `t4-review` (human approval gate), polled silently every 5 seconds.
- **Zero-API-Key External ACP (`dsh-subagent-acp`)**: standardizes on ACP JSON-RPC 2.0 (`initialize` -> non-API-key `authenticate` -> `session/new` -> `session/set_mode`), reusing local logins for `antigravity-acp` (`agy 1.5.22`), `codex-acp`, `grok-build-acp`, and `gemini-acp`—enforcing sandboxed `plan` mode during read-only triage and switching to `accept-edits` only for repair.

![4-Bot SRE closed-loop DAG and active incident queue](/content/06-workshops/ai-saas-observability-s1/assets/w07-06-xworkmate-sre-dag-and-incidents.jpg)

Live incident stress testing also uncovered and drove fixes for 4 Harness bugs: removing unregistered tool names from `toolPolicies` (fixing a 0ms `tools.restrict()` deadlock), repairing `codex-acp` path routing and stdio auth stalls, isolating single-engine failures with circuit breakers, and adding `dsh-compaction-resilient` to prevent `MODEL_SWITCH_COMPACTION_FAILED` deadlocks when switching to smaller-context models.

## 3. End-to-End Delivery: Triage, Fix PR, and Progressive Rollout

For `GET /api/referrals/campaign`, the loop enforced three guardrails—no new product features, never mask 5xx as 200, and never push directly to `main`:

![Antigravity ACP isolated worktree repair workflow](/content/06-workshops/ai-saas-observability-s1/assets/w07-08-agent-teams-task-tree-agy.jpg)

1. **Read-only verification**: `t2` cross-checked Go source against read-only `curl` responses (`HTTP 503 campaign_unavailable`); `antigravity-acp` inspected an isolated `git worktree` and found `api/referral_campaign.go` swallowing both missing config rows and real DB errors into one generic 503 with zero structured logging and no query timeout on `GetReferralCampaign`.
2. **Minimal fix & CI gate**: added `classifyReferralCampaignError` across 5 error classes (`config_missing`, `db_timeout`, `context_canceled`, `store_unavailable`, `db_error`), logged structured `slog.ErrorContext` with `trace_id`/`span_id`, and added a 3-second `context.WithTimeout` plus regression tests. Merged as `accounts#359` after `go build`, `go test`, and all 9 GitHub CI checks passed.
3. **GitOps canary & DBA handoff**: rolled out via `gitops#1079` using FluxCD + Flagger on `prod-k3s-v6`. `/api/ping` moved 100% to `sha-1914ccdf`, `/api/referrals/campaign` preserved honest 503 semantics with traceable structured logs, and the RCA handed production seed-row and `SELECT` permission verification on `public.referral_campaign_revisions` to the DBA.

![PR #359 review and verification loop](/content/06-workshops/ai-saas-observability-s1/assets/w07-10-xworkmate-rca-and-pr359-check.jpg)

## Summary

Observability makes failures visible; AgentTeams backed by standardized ACP protocols, isolated worktrees, and human approval gates turns visibility into auditable, reversible production delivery.
