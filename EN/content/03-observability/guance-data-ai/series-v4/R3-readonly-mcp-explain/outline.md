---
title: "R3 | Given Only Read-Only Tools, Can AI Explain Anomalies?"
description: 'Backup outline on whether AI can explain an anomaly from observability data when it is given only read-only tools.'
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
  - mcp
---

# R3 | Given Only Read-Only Tools, Can AI Explain Anomalies?

> Status: Backup outline (no extra episode count; can replace #10) | Template: Hands-on walkthrough | XHS title: AI can look but not touch—is it still useful?

![least-privilege](diagrams/gif/least-privilege-wechat.gif)

## 1. Scenario
You want AI to help inspect alerts, without trusting it to modify configs or code.

## 2. Key Facts
- Least privilege: AI receives only the Query Key; Management API Key and Write Token are stored and authorized separately
- Free Zone Open API is restricted; OWL / MCP are separate entitlements that must be verified individually
- AI produces only explanations and clues—never auto-remediates

## 3. Minimal Practice (AI-Assisted IaC / GitOps / Playbook)
- Read-only tool declarations committed to Git, human reviews PR; Query Key injected at runtime via Vault
- Run AI on one controlled anomaly in UAT and manually verify against raw evidence

## 4. Results and Limitations
- Explanation accuracy and missed items: [TBD: Measured]
- Availability of read-only endpoints in the free workspace: [TBD: Test in authorized workspace]

## 5. Good Fit / Poor Fit
Good fit: Solo-on-call developers wanting a troubleshooting assistant. Poor fit: Expecting AI to auto-remediate production directly.

## Decision Table (Draft)
| Capability | Characteristics | Cost | Objective Evidence | Best For |
| --- | --- | --- | --- | --- |
| Read-only query | Cannot write | Entitlement cost [TBD: Test in authorized workspace] | Three-key separation | Troubleshooting aid |
| Human review | Cross-check evidence | Effort [TBD: Measured] | No auto-fix | All alerts |
| Entitlement check | OWL / MCP | [TBD: Test in authorized workspace] | Separate entitlement | Before onboarding |

## Evidence Required Before Final Draft
- Guance Cloud MCP / OWL docs (pending verification); redacted explanation log from one controlled UAT anomaly
