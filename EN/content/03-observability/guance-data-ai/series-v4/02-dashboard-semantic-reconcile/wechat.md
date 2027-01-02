---
title: "Indie Developer Observer Program (02/12): AI-Assisted Grafana Dashboard Migration to Guance Cloud with Rollback"
description: "Reusing the same Guance Cloud workspace and IaC pipeline from the previous post. Self-hosted Grafana reads from VictoriaMetrics (PromQL) and VictoriaLogs (LogsQL), and the first batch covers three dashboards: resource health, API traffic & errors, and k6 load-test latency. The hard part isn't syntax—it's semantics: curves that \"look roughly the same\" are the most dangerous..."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/03-observability/assets/cover-column.webp
tags:
  - open-platform
  - observability
  - operations
---

# Indie Developer Observer Program (02/12): AI-Assisted Grafana Dashboard Migration to Guance Cloud with Rollback

## 1. Scenario: Data Is Flowing In, Dashboards Are Still in Grafana

Reusing the same Guance Cloud workspace and IaC pipeline from the previous post. Self-hosted Grafana reads from VictoriaMetrics (PromQL) and VictoriaLogs (LogsQL), and the first batch covers three dashboards: resource health, API traffic & errors, and k6 load-test latency. The hard part isn't syntax—it's semantics: curves that "look roughly the same" are the most dangerous.

## 2. Key Facts: Three Semantic Traps Most Likely to Bite You

- Variables: Guance Cloud view variables only take effect when explicitly referenced in chart queries (such as `host::tag`); Grafana's `$var` won't map automatically.
- Units & metric names: `prom_remote_write` splits at the first underscore by default, turning `go_memstats_heap_objects` into measurement `go` and field `memstats_heap_objects`; set `keep_exist_metric_name = true` to preserve original names. Verify seconds vs. milliseconds and bytes vs. ratios one by one.
- Percentiles: Guance Cloud's FAQ explains P99 by sorting raw data points and taking the value at "count × 99%"; Prometheus `histogram_quantile` interpolates inside buckets. Compare P95 panels over the exact same time window.

![query-traps](diagrams/gif/query-traps-wechat.gif)

## 3. Minimal Practice: JSON -> Declarations -> Plan, Never Touch the Console

1. Convert: The Scenes FAQ provides `grafanaCovertToGuance` (npm package `@cloudcare/guance-front-tools`) for offline conversion. Official docs warn that some advanced Grafana features may not render properly, so AI breaks the output into GitOps declarations and produces a mapping checklist.
2. Render: The `iac_modules` renderer generates HCL for `guance_dashboard`, and a human reviews `terraform plan`. The Free Zone does not support Open API, so apply and Dashboard import are: [TBD: Test in authorized workspace].
3. Compare: New writes sit behind a toggle defaulting to off. Place Grafana and Guance Cloud side by side and inspect the same time window under real requests and k6 load tests.
4. Rollback: Revert config to the previous Git revision and re-run plan; data rollback relies on the raw store, as free-workspace data rotates every 7 days.

![json-to-plan](diagrams/gif/json-to-plan-wechat.gif)

![side-by-side](diagrams/gif/side-by-side-wechat.gif)

## 4. Results and Limitations

Verdicts for the three dashboards (migratable / rewrite / keep for now), variable and unit fixes, P95 same-window variance, and rollback drill duration: [TBD: Measured]. LogsQL has no direct equivalent and must be rewritten in DQL.

![switch-states](diagrams/gif/switch-states-wechat.gif)

## 5. Good Fit / Poor Fit

Good fit: Indie developers with a small number of dashboards willing to verify semantics one by one. Poor fit: Expecting one-click full-library migration, or exceeding the free tier's 10-dashboard cap.

## Decision Table

| Capability | Characteristics | Cost | Objective Evidence | Best For |
| --- | --- | --- | --- | --- |
| grafanaCovertToGuance | Offline conversion, Git-friendly | Fix effort [TBD: Measured] | Scenes FAQ | Simple charts |
| AI split into declarations | Reviewable mapping checklist | Review effort [TBD: Measured] | Advanced feature compatibility note | Dashboards needing rewrite |
| keep_exist_metric_name | Preserves original metric names | 0 CNY | prom_remote_write docs | Reducing rewrites |
| plan / apply | Requires Open API | [TBD: Test in authorized workspace] | Free Edition does not support Open API | Authorized workspaces |
| Toggle + Git rollback | Revert anytime | 0 CNY | GitOps workflow | All migrated dashboards |

References: Guance Cloud *Scenes FAQ*, *Get Started with Dashboards*, *PromQL Query*, *Prometheus Remote Write Collector*, *Plan Comparison*.

Previous: [After Cloudflare + Cloud Run + Supabase, I Added the Guance Cloud Free Zone to My Solo SaaS](../01-free-zone-onboarding/wechat.md) | Next: [Same Production Incident: Coding Agent vs. Observability Agent for Indie Developers](../03-code-agent-vs-obsy-agent-teams/outline.md)
