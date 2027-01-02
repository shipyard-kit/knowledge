---
title: "Migrating Dashboards: The Hardest Part Is Matching Query Semantics 🧐"
description: "Reusing the same Guance Cloud workspace and IaC pipeline from the previous post. Grafana pulls from VictoriaMetrics (PromQL) and VictoriaLogs (LogsQL), and the first batch only moves 3 dashboards: resource health, API traffic & errors, and k6 load-test latency."
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
---

# Migrating Dashboards: The Hardest Part Is Matching Query Semantics 🧐

![json-to-plan](diagrams/gif/json-to-plan-xhs.gif)

## P1 Background
Reusing the same Guance Cloud workspace and IaC pipeline from the previous post. Grafana pulls from VictoriaMetrics (PromQL) and VictoriaLogs (LogsQL), and the first batch only moves 3 dashboards: resource health, API traffic & errors, and k6 load-test latency.

## P2 Three Semantic Traps ⚠️
① Variables: Guance Cloud view variables only work when referenced in queries; Grafana's `$var` won't map automatically.
② Units & names: Remote Write splits on the first underscore by default, turning `go_memstats_heap_objects` into measurement `go`; set `keep_exist_metric_name = true` to keep original names.
③ Percentiles: Guance Cloud sorts raw points and picks a positional value, while `histogram_quantile` interpolates in buckets—compare P95 over the same window.

## P3 How to Move Them 🏭
Offline convert with `grafanaCovertToGuance` -> AI splits into declarations -> renderer generates HCL -> plan, human review. Apply is blocked in the free workspace [TBD: Test in authorized workspace]. New writes sit behind a toggle, default off.

## P4 How to Roll Back 🔙
Revert config to the previous Git version and re-run plan; data relies on the raw store. Drill duration [TBD: Measured].

## P5 Who It's For 🙋
Anyone with a handful of dashboards willing to verify semantics one by one; if you expect one-click full migration, hold off for now.

[TBD: Measured screenshot]: Put a redacted side-by-side Grafana vs. Guance Cloud screenshot for the same time window here; don't publish without a real screenshot.

Bottom line: Syntax converts; semantics require human verification. Only switch a curve once it matches.

Previous: My low-cost SaaS is assembled, still missing a pair of eyes | Next: Users say it's laggy—which part of the AI-written page is slow?

#Grafana #observability #guancecloud #GitOps #indiedev
