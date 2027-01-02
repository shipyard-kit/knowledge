---
title: Season 1 Plan (v4)
description: "Status notes: Full draft = drafted from verified official docs, live metrics still marked [TBD: Measured]; Outline = key evidence not yet ready, keeping outline and fact sheet until evidence arrives. Backup topics add no extra episodes: R1 / R2 can replace #08, R3 can replace #03. Original R3 read-only MCP outline stays as reference for #03 / #10 without adding..."
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
---

# Season 1 Plan (v4)

## Seasonal Arc

- Month 1 · Get Connected (01-04): On a low-cost Cloudflare + Cloud Run + Supabase stack, use AI-assisted IaC to connect the Guance Cloud Free Zone, migrate dashboards, compare Agent troubleshooting paths, and wire up one login trace.
- Month 2 · Understand AI (05-08): Which alerts deserve to interrupt you; what Codex did, what tokens actually bought, and why an Agent spins silently.
- Month 3 · Hold Steady & Exit Cleanly (09-12): Before/after release comparisons, AI clue gathering, external synthetic backstops, quarter-end ledger reconciliation, and an exit drill.

## 12 Articles + Backups

| # | Title | Template | Status | Evidence Dependencies | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| 01 | After Cloudflare + Cloud Run + Supabase, I Added the Guance Cloud Free Zone to My Solo SaaS | Cost ledger | Full draft | First UAT data arrival screenshot; quota share | Written commercial auth [TBD: Confirm]; free-workspace apply blocked [TBD: Test in authorized workspace] |
| 02 | AI-Assisted Grafana Dashboard Migration: From JSON to Guance Cloud Config with Rollback | Hands-on walkthrough | Full draft | Same-window screenshots for 3 dashboards; conversion fix log | Remote Write `keep_exist_metric_name`; dual-write toggle defaults off |
| 03 | Same Production Incident: Coding Agent vs. Observability Agent for Indie Developers | Comparison & selection | [Outline](03-code-agent-vs-obsy-agent-teams/outline.md) | OPE historical incident, same-problem evidence & timing; Obsy pending test | Equivalent evidence & read-only access; UAT drill or authorized historical event; Agent entitlement & credits pending confirm |
| 04 | How Many Clouds Does One Login Request Cross? Connecting It with Trace | Incident postmortem | Full draft | Workers trace context forwarding check; Trace waterfall | OTel SDK wired; Write Token injected via Vault |
| 05 | How Can AI-Generated Alerts Actually Deserve to Interrupt Me? | Q&A breakdown | Full draft | Alert drill event screenshot; slot usage | <=10 monitors, threshold detection only |
| 06 | How Many Tools Did One Codex Task Actually Call? | Hands-on walkthrough | Outline | Agent Monitoring docs + Codex integration check; execution chain screenshot | Agent Monitoring separate entitlement; no credentials or full prompts |
| 07 | After Tokens Are Spent, How Do You Know They Paid Off in Delivery? | Cost ledger | Outline | AgentMeter entitlement check; one week of token & delivery logs | Don't convert flat subscriptions to API unit prices; real workspace costs |
| 08 | The Agent Didn't Error—Why Won't My Task Finish? | Incident postmortem | Outline | Controlled Agent loop repro; threshold rule behavior | No credentials or full prompts |
| 09 | Ship Right After AI Edits the Code? I Check the Release with Observability Data | Comparison & selection | Outline | Equal pre/post release data; `revision` / `release_tag` link | Release tags & revision included in telemetry fields |
| 10 | Alert at 2 A.M.? Let AI Gather Troubleshooting Clues First | Q&A breakdown | Outline | Copilot / OWL / MCP entitlement checks; one alert clue log | AI read-only, no auto-fix; Query Key authorized separately |
| 11 | When Self-Hosted Monitoring Dies, Who Alerts Me? | Myth-busting | Full draft | Controlled UAT fault drill; free-tier synthetic intervals | Controlled fault in UAT only—never touch production |
| 12 | After Running a Solo SaaS with AI for a Quarter, Will I Keep Using Observability SaaS? | Comparison & selection | Full draft | Quarterly ledger; exit drill record | Telemetry arrival != data portability; workspace non-deletable |
| R1 | Platform-Switch Drill: Can One OTel Stream Feed Both Self-Hosted and Guance Cloud? | Hands-on walkthrough | Backup outline (replaces #08) | UAT dual-target reconciliation | UAT only; verify entitlements individually |
| R2 | Slow AI Calls: Is It the Model or the Tool? | Q&A breakdown | Backup outline (replaces #08) | Agent Monitoring verification; segmented latency | UAT only; verify entitlements individually |
| R3 | When an AI-Generated Page Feels Laggy After Launch, I Check User Experience Before CPU | Myth-busting | [Backup outline (replaces #03)](03-rum-ai-page-slow/wechat.md) | RUM docs & UAT page sessions | RUM in UAT only; field allowlist |

Status legend: Full draft = drafted from verified official docs, with live measurements still marked `[TBD: Measured]`; Outline = key evidence not yet ready, keeping outline and fact sheet until evidence arrives. Backup topics add no extra episodes: R1 / R2 can replace #08, R3 can replace #03. The original R3 read-only MCP outline stays as reference for #03 / #10 with no added deliverable.

## Season-Wide Prerequisites

- All onboarding uses AI-assisted IaC / GitOps / Playbook: AI drafts, humans review PR and plan; first enablement confirmed manually; no console-clicking steps.
- Free Zone Open API is restricted; a public Terraform Provider does not imply the free workspace has a control-plane API, so all applies stay marked `[TBD: Test in authorized workspace]`.
- The Free Edition subscription agreement requires written authorization for commercial use; authorization status is `[TBD: Confirm]`.
- Copilot, Agent Teams, Agent Monitoring, AgentMeter, and OWL / MCP are separate entitlements—verify individually.
- Log costs from actual workspaces; state assumptions for any estimate.
- Keep UAT strictly separated from production; #11's controlled fault runs only in UAT, never production.
- Telemetry arrival does not equal data portability; self-hosted storage remains the source of truth for raw data.
- #08 collects neither credentials nor full sensitive prompts; #10 performs no auto-remediation.
- Store and authorize Management API Key, Query Key, and Write Token separately, injected at runtime via Vault—never in Git or CI logs.

## Length & Publishing

Default WeChat <=1500 chars, XHS 600-800 chars; partners may adjust length and layout. Re-verify official pages listed in `sources.md` 48 hours before each publication, and record corrections in the feedback section of `fact-sheet.md` afterward.
