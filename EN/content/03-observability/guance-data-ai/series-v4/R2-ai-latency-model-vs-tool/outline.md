---
title: "R2 | Slow AI Calls: Is It the Model or the Tool?"
description: 'Backup outline on telling whether a slow AI call comes from the model or from a tool, using observability data to locate the cause.'
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
---

# R2 | Slow AI Calls: Is It the Model or the Tool?

> Status: Backup outline (no extra episode count; can replace #08) | Template: Q&A breakdown | XHS title: AI is slow—don't rush to blame the model

![agent-chain](diagrams/gif/agent-chain-wechat.gif)

## 1. Scenario
One AI task runs much slower than usual; the knee-jerk reaction is "the model got slow"—but where's the evidence?

## 2. Key Facts (Q&A Breakdown)
- Q1 Where is it slow? Split one task into three spans: model call, tool call, and waiting
- Q2 Where does the data go? Plan Comparison page: Agent Monitoring shares the 20,000 Traces/day quota with APM
- Q3 What can be collected? Only tool name, latency, and status—never credentials, raw tokens, or full prompts
- Q4 Available on the free tier? Agent Monitoring is a separate entitlement and must be verified individually

## 3. Minimal Practice (AI-Assisted IaC / GitOps / Playbook)
- AI drafts instrumentation and Collector filtering declarations; human reviews PR
- Playbook deploys; Vault injects the write token; toggle defaults to off

## 4. Results and Limitations
- Share of time in model vs. tool segments: [TBD: Measured]
- Agent Monitoring availability in the free workspace: [TBD: Test in authorized workspace]

## 5. Good Fit / Poor Fit
Good fit: Developers whose AI workflows involve heavy tool calling. Poor fit: Chat-only interfaces with no instrumentation hooks.

## Decision Table (Draft)
| Capability | Characteristics | Cost | Objective Evidence | Best For |
| --- | --- | --- | --- | --- |
| Segmented spans | Model / tool / wait | Counts toward Trace quota | Plan comparison page | Slow-task triage |
| Pre-collection filter | Metadata only | 0 CNY | No platform redaction on free tier | All Agent data |
| Entitlement check | Verify item by item | [TBD: Test in authorized workspace] | Separate entitlement | Before onboarding |

## Evidence Required Before Final Draft
- Guance Cloud Agent Monitoring docs (pending verification); redacted segmented screenshot of one slow task
