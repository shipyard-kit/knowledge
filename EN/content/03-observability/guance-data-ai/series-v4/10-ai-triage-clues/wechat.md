---
title: "Indie Developer Observer Program (10/12): AI-Automated Alert Triage and Clue Aggregation from Observability Data"
description: 'Outline for episode 10 of the Indie Developer Observer Program: AI-assisted alert triage and clue aggregation from observability data.'
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/03-observability/assets/cover-column.webp
tags:
  - open-platform
  - observability
  - sre
---

# Indie Developer Observer Program (10/12): AI-Automated Alert Triage and Clue Aggregation from Observability Data

> Status: Outline (evidence pending, not ready for final draft) | Template: Q&A breakdown

## 1. Scenario

When an alert fires after midnight, one person has to verify whether it's real and dig through metrics, logs, and traces—with no on-call team to hand off to.

## 2. Key Facts

- Q: What can AI do? Query metrics, logs, and traces with read-only permissions and output a clue checklist with evidence links.
- Q: Which tools? Obsy Copilot (already referenced on the Dashboards getting-started page) or a read-only MCP; Copilot and OWL/MCP are separate entitlements that must be verified individually.
- Q: What must it NOT do? No auto-remediation; never grant write or admin permissions.

![ai-triage](diagrams/gif/ai-triage-wechat.gif)

## 3. Minimal Practice (AI-Assisted IaC / GitOps / Playbook)

- Read-only Query Key is injected by Vault, authorized separately from Write Token and Management Key
- AI outputs a clue checklist: symptom, correlated signals, hypotheses, evidence links
- Human decides the remediation

![evidence-chain](diagrams/gif/evidence-chain-wechat.gif)

## 4. Results and Limitations

- Clue checklist accuracy and time saved: [TBD: Measured]
- Copilot / MCP availability in the current workspace: [TBD: Test in authorized workspace]

![least-privilege](diagrams/gif/least-privilege-wechat.gif)

## 5. Good Fit / Poor Fit

Good fit: Solo-on-call SaaS builders who want to narrow down scope quickly. Poor fit: Expecting AI to auto-remediate production issues directly.

## Decision Table (Draft)

| Capability | Characteristics | Cost | Objective Evidence | Best For |
| --- | --- | --- | --- | --- |
| Obsy Copilot | Natural-language analysis | [TBD: Test in authorized workspace] | Dashboards getting-started page | Clue gathering |
| Read-only MCP | Least privilege | [TBD: Test in authorized workspace] | OWL/MCP is a separate entitlement | Custom Agents |
| Human remediation | No auto-fix | 0 CNY | Series hard rule | All alerts |

## Evidence Required Before Final Draft

- Obsy Copilot and MCP entitlement docs (verify)
- Redacted screenshot of one AI clue checklist for an alert

Previous: [Ship Right After AI Edits the Code? I Check the Release with Observability Data](../09-release-before-after/wechat.md) | Next: [When Self-Hosted Monitoring Dies, Who Alerts Me?](../11-who-monitors-monitoring/wechat.md)
