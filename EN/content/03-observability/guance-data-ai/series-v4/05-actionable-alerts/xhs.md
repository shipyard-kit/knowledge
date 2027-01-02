---
title: "Too Many Alerts—Can AI Help Filter Them? 🔔"
description: Ask AI to draft alerts from metrics—CPU, memory, disk, error rate, latency, certs, unreachable nodes... each sounds reasonable, together they shred one person's nights.
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
  - sre
---

# Too Many Alerts—Can AI Help Filter Them? 🔔

![alert-as-code](diagrams/gif/alert-as-code-xhs.gif)

## P1 Scenario
Ask AI to draft alerts from metrics—CPU, memory, disk, error rate, latency, certs, unreachable nodes... each sounds reasonable, together they shred one person's nights.

## P2 Filter with 5 Questions 🧾
Q1 How many in Free Edition? Max 10 monitors, threshold detection only.
Q2 How to catch unreachable hosts? Built-in "no data" policy, evaluated before thresholds.
Q3 What gets auto-paused? Grouping by high-cardinality fields like `trace_id` can trigger an alert storm and auto-pause the monitor.
Q4 Do certs & uptime use slots? Move them to synthetics—uses 200K/day quota.
Q5 Worth interrupting me? If you can't write the "first action after firing," demote it to a dashboard.

## P3 Rules as Declarations 🛠️
AI drafts rule declarations with condition, window, and action; human asks "worth waking me up?" per line in the PR. Renderer generates HCL, human reviews plan; free-workspace apply is blocked [TBD: Test in authorized workspace]. Pipeline self-monitoring stays in Grafana.

## P4 Watch Out For 📝
Detection window must be >= evaluation frequency to avoid missed or noisy alerts; consecutive trigger count caps at 10 to suppress transient spikes. Threshold-only means no anomaly detection rules.

## P5 Who It's For 🙋
Solo-on-call SaaS apps with few rules. Teams needing >10 rules or non-threshold detection should evaluate paid plans—cost [TBD: Measured].

[TBD: Measured screenshot]: Put a redacted event screenshot from one alert drill here; don't publish without a real screenshot.

Bottom line: AI writes more, humans delete more; every surviving rule must pass the "woken up at 2 a.m." test. Anything allowed to page you must come with a next step. Slot usage and false positives [TBD: Measured].

Previous: Where did one login request actually go? | Next: AI said "done"—I want to see what it did

#alerting #observability #guancecloud #AI #indiedev
