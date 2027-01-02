---
title: "Same Production Incident: Coding Agent vs. Observability Agent for Indie Developers"
description: "Alternate WeChat title: Giving the same production issue to ChatGPT, Claude Code, and an Observability Agent to investigate separately"
entity: open-platform
doc_type: blog
lang: en
status: planning-evidence-pending
article_no: 3
tags:
  - open-platform
  - agent-teams
  - ai-agents
  - observability
---

# 03 | Same Production Incident: Coding Agent vs. Observability Agent for Indie Developers

**Alternate WeChat Title**: Giving the same production issue to ChatGPT, Claude Code, and an Observability Agent to investigate separately

**Xiaohongshu Cover**: AI can already debug—why add an Observability Agent?

## Topic & Boundaries

When a solo developer maintains a personal SaaS and gets paged, they can point a general AI/coding tool at code, logs, and Grafana—or let Obsy Agent Teams inspect observability data under authorization. This piece compares **information access, evidence, and human effort on the exact same problem**, without assuming either side is more accurate. ChatGPT is a product entrypoint; specific modes with terminal/tool access as well as the versions and integration setups of Codex, Claude Code, and Antigravity must be recorded separately rather than treated as the same product or model. Tools not included in live testing are excluded from any ranking.

Distinguish two scenarios: **daily inspection** checks whether anomalies exist in a given time window; **incident troubleshooting** narrows down likely causes of a known anomaly. If there is only one case, prioritize troubleshooting and leave inspection as a follow-up; do not extrapolate a single investigation into long-term automated inspection effectiveness.

The existing [OPE opener case](../../articles/00-nov-opener-ope-case/article_draft.md) supplies historical material from two pipeline incidents; the Obsy side remains to be tested. Article #03 starts from that case and avoids presenting vendor docs or hypotheses as measured results.

## Minimal Reproducible Case

- Prefer a **controlled slow request in UAT or an existing, authorized historical event**: Entrypoint Worker -> Cloud Run service -> database dependency, with time window, version, and known facts frozen in advance; mark blind spots where a dependency lacks telemetry. Existing production incidents may also be replayed offline using redacted evidence, read-only; never induce production faults for an article.
- At least two groups: Group A, a general Agent querying Grafana/OTel and code through actually available read-only tools; Group B, Obsy Agent Teams using signals actually authorized in the workspace. If a tool is not yet enabled, record it as untested rather than filling in assumptions. Enforce read-only production and database accounts—no changes, restarts, fixes, or notifications.
- Give both groups the same incident description, time window, and equivalent observable information; freeze the data snapshot and query scope, and record toolchain, model, version, prompts, and context. Have each answer independently first, then optionally add complementary info in a second round; avoid unfair advantages from differing permissions, data, or known answers. To compare native integrations, create a separate "default setup" exploratory group rather than mixing it into the fair comparison verdict.
- Prepare a human-verified checklist of facts beforehand, keeping unknowns explicit; cross-check against raw logs, metrics, traces, and deployed versions rather than treating any Agent output as ground truth.

## Observations & Records

| Comparison Axis | Objective Record | Interpretation Boundary |
| --- | --- | --- |
| Ramp-up to investigate | Credential authorization, tool wiring, deployment and config time | Also record Obsy Agent runtime cost and permission setup |
| Accessible data | Scope of code, versions, Grafana/OTel, and Guance Cloud signals | Mark unintegrated signals as invisible; explain data-source coverage separately |
| Analysis process | Queries, evidence links, hypotheses & verification paths, unanswerable gaps | Fluent prose does not equal accurate diagnosis; distinguish correlation from root cause |
| Human effort & time | Time to first evidence, time to verifiable conclusion, human intervention count | Document start/stop rules and data wait times; avoid unbenchmarked claims |
| Cost & risk | Subscription or API pricing basis, Obsy credits, runtime resources, sensitive-data egress | Don't arbitrarily convert subscription vs. API unit prices; mark unavailable data as unknown |
| Findings & combination | Human-verified findings, misdiagnoses, and blind spots | Compare only this case; explore pairing coding Agent + observability tools without assuming it's always better |

## Product Facts & Items to Verify

- Official docs describe [Obsy Agent Teams](https://docs.guance.com/agent-teams/) as a workbench for configuring Agent roles, Skills, MCP, and automated tasks. Its [Agent runtime doc](https://docs.guance.com/agent-teams/runtime/) notes that Agents currently run in self-hosted mode, so do not assume zero deployment or zero maintenance.
- The [Settings Center](https://docs.guance.com/agent-teams/settings-center/) introduces `obs-cli` and `obs-mcp`; connecting a tool does not automatically grant access to all Agents. Whether target workspaces, models, logs, and APIs can be queried depends on workspace entitlements and actual configuration.
- The [Obsy AI Service Agreement](https://docs.guance.com/agreements/obsy-agent-agreement/) states that task execution may consume credits, with regional availability, plans, and permissions governed by the actual service; do not equate the Guance Cloud Free Edition with free Agent Teams.
- Official [A2A docs](https://docs.guance.com/en/agent-teams/a2a/) label collaboration features as Beta and restricted to authorized calls; even if only one Agent is used here, do not claim multi-Agent collaboration has been verified.

## WeChat / XHS Delivery Design

WeChat strictly <=1500 chars, 3-5 body paragraphs, including an architecture decision table: indie developer problem -> fair test boundaries -> one verified finding -> choice and limitations. XHS strictly 600-800 chars, P1-Pn slides, presenting the same case, comparison table, real results, and cost boundaries; without results, keep it as an outline and never fabricate screenshots.

**Minimum evidence package**: case description, read-only permissions and tool list, identical time window & data snapshot, redacted prompts and responses, human verification log, timing and actual cost, observed blind spots, run outputs, and publishable assets. Production-related info requires redaction and authorization before publishing.

## Relationship to Other Articles

#01 covers service selection and onboarding; #02 covers dashboard and semantic reconciliation; #03 is a multi-tool **head-to-head comparison on the same problem**; #10 dives into the **evidence chain and human review** of one anomaly without repeating the benchmark. The original #03 on RUM page experience is preserved as replacement candidate R3.

---

Series navigation: [Season 1 Index](../index.md) · [Quarterly Plan](../quarterly-plan.md) · [OPE Opener Case](../../articles/00-nov-opener-ope-case/article_draft.md) · [Previous: Grafana Dashboard Migration](../02-dashboard-semantic-reconcile/wechat.md) · [Next: Cross-Cloud Trace](../04-login-trace-across-clouds/wechat.md)
