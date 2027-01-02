---
title: "Fact sheet | AI-Assisted Grafana Dashboard Migration: From JSON to Guance Cloud Config with Rollback"
description: "Fact sheet | AI-Assisted Grafana Dashboard Migration: From JSON to Guance Cloud Config with Rollback"
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
---

# Fact sheet | AI-Assisted Grafana Dashboard Migration: From JSON to Guance Cloud Config with Rollback

| Item | Content |
| --- | --- |
| Status | Full draft \| Template: Hands-on walkthrough |
| Timeframe | Official docs verified: 2026-10-27; Measured window: [TBD: Measured] (fill in start/end dates during testing) |
| Environment / Versions | Self-hosted Grafana + VictoriaMetrics + VictoriaLogs; grafanaCovertToGuance version [TBD: Measured]; reusing workspace from #01 |
| Data Scope | 3 dashboards: resource health, API traffic & errors, k6 load-test latency; historical data not migrated; UAT strictly separated from production, no production data included |
| Evidence Sources | See sources.md; Measured screenshots: [TBD: Measured screenshot] (must be redacted before use) |
| Privacy | Do not collect credentials, raw tokens, full prompts, emails, cookies, or IPs; blur workspace token, URL params, and user IDs in screenshots |
| Partnership Disclosure | Body excludes byline and partnership disclosure line as required; whether this counts as sponsored content and written authorization for commercial use of the free tier (Agreement 4.7): [TBD: Confirm] |
| Entitlements | Free Zone Open API is restricted; a public Terraform Provider does not imply the free workspace has a control-plane API; Copilot, Agent Monitoring, AgentMeter, and OWL/MCP are separate entitlements—verify individually |
| Cost Basis | Quota consumption during dual-write [TBD: Measured]; remediation effort recorded |
| Portability | Telemetry arrival does not equal data portability; self-hosted storage remains the source of truth for raw data, declarations stay in Git |
| Length | Default WeChat <=1500 chars, XHS 600-800 chars; final length and layout subject to partner confirmation |

## Post-Publication Feedback (Fill in after publishing)

- Publish date / channel:
- Reader questions and corrections:
- Data updates (replace [TBD: Measured] items with test results):
- Partner feedback:
