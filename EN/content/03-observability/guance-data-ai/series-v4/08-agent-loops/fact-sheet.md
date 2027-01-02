---
title: "Fact sheet | The Agent Didn't Error—Why Won't My Task Finish?"
description: "Fact sheet | The Agent Didn't Error—Why Won't My Task Finish?"
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
---

# Fact sheet | The Agent Didn't Error—Why Won't My Task Finish?

| Item | Content |
| --- | --- |
| Status | Outline \| Template: Incident postmortem |
| Timeframe | Official docs verified: 2026-10-27; Measured window: [TBD: Measured] (fill in start/end dates during testing) |
| Environment / Versions | Long-running Agent tasks; threshold detection rules |
| Data Scope | Repeated tool call and retry metadata; never collect credentials, raw tokens, or full prompts; UAT strictly separated from production, no production data included |
| Evidence Sources | See sources.md; Measured screenshots: [TBD: Measured screenshot] (must be redacted before use) |
| Privacy | Do not collect credentials, raw tokens, full prompts, emails, cookies, or IPs; blur workspace token, URL params, and user IDs in screenshots |
| Partnership Disclosure | Body excludes byline and partnership disclosure line as required; whether this counts as sponsored content and written authorization for commercial use of the free tier (Agreement 4.7): [TBD: Confirm] |
| Entitlements | Free Zone Open API is restricted; a public Terraform Provider does not imply the free workspace has a control-plane API; Copilot, Agent Monitoring, AgentMeter, and OWL/MCP are separate entitlements—verify individually |
| Cost Basis | Counts toward Trace quota and monitor slots |
| Portability | Telemetry arrival does not equal data portability; self-hosted storage remains the source of truth for raw data, declarations stay in Git |
| Length | Default WeChat <=1500 chars, XHS 600-800 chars; final length and layout subject to partner confirmation |

## Post-Publication Feedback (Fill in after publishing)

- Publish date / channel:
- Reader questions and corrections:
- Data updates (replace [TBD: Measured] items with test results):
- Partner feedback:
