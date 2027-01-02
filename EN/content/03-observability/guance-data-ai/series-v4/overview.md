---
title: "Indie Developer Observer Program: AI × Observability SaaS Season 1 (v4)"
description: "Season theme: How AI helps a solo SaaS get built, understood, and kept running. 12 core articles plus R1-R3 backup topics (no extra episode count)."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/03-observability/assets/cover-column.webp
tags:
  - open-platform
  - observability
---

# Indie Developer Observer Program: AI × Observability SaaS Season 1 (v4)

Season theme: How AI helps a solo SaaS get built, understood, and kept running. 12 core articles plus R1-R3 backup topics (no extra episode count).

WeChat structure: one real scenario -> one key concept -> minimal practice -> results & limitations -> good fit / poor fit + decision table. XHS structure: one tension-driven title, one architecture/flow diagram, one redacted measured screenshot (`[TBD: Measured screenshot]` placeholder—never fabricated), one conclusion. Default lengths: WeChat <=1500 chars, XHS 600-800 chars, final length subject to partner confirmation.

Each article directory contains: `wechat.md`, `xhs.md`, `fact-sheet.md`, `sources.md`, and `diagrams/` (`.dot` sources, `.gif` animations). Character counts measure visible non-whitespace characters (excluding image lines, URLs, and Markdown syntax).

## Core 12 Articles

| # | WeChat Title | XHS Title | Template | Phase | Status | WeChat Chars | XHS Chars | GIFs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | [After Cloudflare + Cloud Run + Supabase, I Added the Guance Cloud Free Zone to My Solo SaaS](01-free-zone-onboarding/wechat.md) | [My low-cost SaaS is assembled, still missing a pair of eyes](01-free-zone-onboarding/xhs.md) | Cost ledger | Month 1 · Get Connected | Full draft | 1330 | 637 | 4 |
| 02 | [AI-Assisted Grafana Dashboard Migration: From JSON to Guance Cloud Config with Rollback](02-dashboard-semantic-reconcile/wechat.md) | [Migrating dashboards—the hardest part is matching query semantics](02-dashboard-semantic-reconcile/xhs.md) | Hands-on walkthrough | Month 1 · Get Connected | Full draft | 1378 | 630 | 4 |
| 03 | [Same Production Incident: Coding Agent vs. Observability Agent for Indie Developers](03-code-agent-vs-obsy-agent-teams/outline.md) | AI can already debug—why add an Observability Agent? | Comparison & selection | Month 1 · Get Connected | Outline, pending test | — | — | — |
| 04 | [How Many Clouds Does One Login Request Cross? Connecting It with Trace](04-login-trace-across-clouds/wechat.md) | [Where did one login request actually go?](04-login-trace-across-clouds/xhs.md) | Incident postmortem | Month 1 · Get Connected | Full draft | 1169 | 647 | 4 |
| 05 | [How Can AI-Generated Alerts Actually Deserve to Interrupt Me?](05-actionable-alerts/wechat.md) | [Too many alerts—can AI help filter them?](05-actionable-alerts/xhs.md) | Q&A breakdown | Month 2 · Understand AI | Full draft | 963 | 635 | 3 |
| 06 | [How Many Tools Did One Codex Task Actually Call?](06-codex-tool-calls/wechat.md) | [AI said "done"—I want to see what it did](06-codex-tool-calls/xhs.md) | Hands-on walkthrough | Month 2 · Understand AI | Outline | 709 | 256 | 3 |
| 07 | [After Tokens Are Spent, How Do You Know They Paid Off in Delivery?](07-token-to-delivery/wechat.md) | [Spending more tokens doesn't mean getting more done](07-token-to-delivery/xhs.md) | Cost ledger | Month 2 · Understand AI | Outline | 670 | 226 | 3 |
| 08 | [The Agent Didn't Error—Why Won't My Task Finish?](08-agent-loops/wechat.md) | [AI didn't crash, it's just spinning in circles](08-agent-loops/xhs.md) | Incident postmortem | Month 2 · Understand AI | Outline | 629 | 229 | 3 |
| 09 | [Ship Right After AI Edits the Code? I Check the Release with Observability Data](09-release-before-after/wechat.md) | [AI finished coding—how do you confirm nothing regressed?](09-release-before-after/xhs.md) | Comparison & selection | Month 3 · Hold Steady & Exit Cleanly | Outline | 617 | 244 | 3 |
| 10 | [Alert at 2 A.M.? Let AI Gather Troubleshooting Clues First](10-ai-triage-clues/wechat.md) | [No on-call team—what does AI check first?](10-ai-triage-clues/xhs.md) | Q&A breakdown | Month 3 · Hold Steady & Exit Cleanly | Outline | 650 | 215 | 3 |
| 11 | [When Self-Hosted Monitoring Dies, Who Alerts Me?](11-who-monitors-monitoring/wechat.md) | [When monitoring breaks, who monitors the monitor?](11-who-monitors-monitoring/xhs.md) | Myth-busting | Month 3 · Hold Steady & Exit Cleanly | Full draft | 1058 | 626 | 4 |
| 12 | [After Running a Solo SaaS with AI for a Quarter, Will I Keep Using Observability SaaS?](12-season-review-exit/wechat.md) | [AI, monitoring, bills: was this quarter worth it?](12-season-review-exit/xhs.md) | Comparison & selection | Month 3 · Hold Steady & Exit Cleanly | Full draft | 929 | 612 | 4 |

## Backup Topics

| # | Title | Template | Usage | Status | Outline Chars |
| --- | --- | --- | --- | --- | --- |
| R1 | [Platform-Switch Drill: Can One OTel Stream Feed Both Self-Hosted and Guance Cloud?](R1-otel-dual-target-portability/outline.md) | Hands-on walkthrough | Replaces #08 | Backup outline | 757 |
| R2 | [Slow AI Calls: Is It the Model or the Tool?](R2-ai-latency-model-vs-tool/outline.md) | Q&A breakdown | Replaces #08 | Backup outline | 600 |
| R3 | [When an AI-Generated Page Feels Laggy After Launch, I Check User Experience Before CPU](03-rum-ai-page-slow/wechat.md) | Myth-busting | Replaces #03 | Backup outline, original preserved | 693 |

Reading order is 01 -> 12; #03 is a new outline and is not counted as a full draft before live testing. The original R3 [Read-only MCP outline](R3-readonly-mcp-explain/outline.md) remains available as reference for #03 / #10 and does not count toward the three seasonal backups. See [quarterly-plan.md](quarterly-plan.md) for the quarterly schedule.

Reference materials: `OPE Opener Case (PR #250)` (archived to internal audit log) · `#01 New draft & material verification` (archived to internal audit log)

## Observability Closed-Loop Flow

```mermaid
flowchart LR
  App["Business Services & AI Agents"] --> Pipe["OTel / Vector Collection & Scrubbing Pipeline"]
  Pipe --> Store["Unified Metrics / Logs / Traces Storage"]
  Store --> View["Aligned Dashboards & Actionable Alerts"]
  Store --> MCP["Read-Only Observability Evidence & Continuous Review"]
```
