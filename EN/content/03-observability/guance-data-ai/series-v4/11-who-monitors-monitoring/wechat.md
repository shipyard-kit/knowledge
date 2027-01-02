---
title: "Indie Developer Observer Program (11/12): High-Availability Mutual Monitoring and External Synthetic Checks"
description: You assume self-hosted Grafana alerts will page you when things break—in reality, they can share the same failure domain as the service they monitor. Once the host, network, or entrypoint drops, service and alerts go silent together. Self-hosted Blackbox Exporter probes too, yet it runs inside the same environment.
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/03-observability/assets/cover-column.webp
tags:
  - open-platform
  - observability
---

# Indie Developer Observer Program (11/12): High-Availability Mutual Monitoring and External Synthetic Checks

## 1. Scenario: You Thought the Alert Would Fire—It Died Too

You assume self-hosted Grafana alerts will page you when things break—in reality, they can share the same failure domain as the service they monitor. Once the host, network, or entrypoint drops, service and alerts go silent together. Self-hosted Blackbox Exporter probes too, yet it runs inside the same environment.

## 2. Key Facts: Independent Failure Domains and Real Synthetic Tiers

External synthetic checks originate from platform nodes and do not share a failure domain with your self-hosted stack. Three misconceptions need correcting:

- Myth 1—synthetics are just blackbox hosted elsewhere: 1 / 5 / 15-minute HTTP synthetic intervals are restricted to Commercial plans and above; the remaining options are 30 minutes, 1 / 6 / 12 / 24 hours, and custom crontab. Overseas nodes are also Commercial-only. The free tier runs at most once every 30 minutes, so detection latency can approach a full cycle.
- Myth 2—HTTP 200 means healthy: default mode evaluates combinations of status code, response time, and headers; business error codes require script mode with a Pipeline parsing the response body and setting custom `is_failed`.
- Myth 3—synthetics never touch sensitive data: tasks can carry headers, cookies, and auth; enable "do not save response content" to keep response bodies out of stored results.

SSL synthetic checks judge certificate days remaining, with an officially recommended interval of 1 hour or longer.

![failure-domain](diagrams/gif/failure-domain-wechat.gif)

![frequency-tiers](diagrams/gif/frequency-tiers-wechat.gif)

## 3. Minimal Practice: Stage One Controlled Fault in UAT

AI drafts synthetic task declarations probing both the UAT service entrypoint and the self-hosted monitoring entrypoint, with assertion criteria and intervals; a human reviews the PR and plan. Whether the Provider covers synthetic tasks and whether free workspaces can apply: [TBD: Test in authorized workspace]. Then stop the service once in UAT via Playbook—never touching production—and watch whether external synthetics or self-hosted alerts detect it first.

![probe-split](diagrams/gif/probe-split-wechat.gif)

![check-modes](diagrams/gif/check-modes-wechat.gif)

## 4. Results and Limitations

Detection latency for synthetic checks, whether self-hosted alerts went silent, and any differences in verdict: [TBD: Measured]. With limited intervals and nodes, the free tier is a backstop, not minute-level monitoring; actual selectable SSL intervals on the free tier: [TBD: Measured].

## 5. Good Fit / Poor Fit

Good fit: Solo SaaS apps with a single self-hosted monitoring stack and no on-call team, adding an independent external vantage point. Poor fit: Services requiring minute-level external probing or overseas nodes—evaluate Commercial plans.

## Decision Table

| Capability | Characteristics | Cost | Objective Evidence | Best For |
| --- | --- | --- | --- | --- |
| Blackbox Exporter | Custom interval | Self-hosted ops [TBD: Measured] | Existing collector stack | Internal probes |
| Free HTTP synthetics | Min 30 min, China nodes | Counts toward 200K/day | HTTP synthetic docs | Independent backstop |
| Commercial HTTP synthetics | From 1 min, overseas nodes | Pay-as-you-go [TBD: Measured] | HTTP synthetic docs | Minute-level external probes |
| SSL synthetics | Cert days remaining | Counts toward 200K/day | SSL synthetic docs | Certificate expiry |
| Script mode | Pipeline assertions | Authoring effort [TBD: Measured] | HTTP synthetic docs | Business error codes |

References: Guance Cloud *HTTP Synthetic Tests*, *SSL Synthetic Tests*, *Plan Comparison*.

Previous: [Alert at 2 A.M.? Let AI Gather Troubleshooting Clues First](../10-ai-triage-clues/wechat.md) | Next: [After Running a Solo SaaS with AI for a Quarter, Will I Keep Using Observability SaaS?](../12-season-review-exit/wechat.md)
