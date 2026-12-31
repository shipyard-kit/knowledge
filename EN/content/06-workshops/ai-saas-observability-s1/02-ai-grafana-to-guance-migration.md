---
title: "AI-SaaS Observability S1 · 02: AI-Assisted Grafana Dashboard Migration to Guance with Reversible Rollback"
description: "Migrating production Grafana dashboards to Guance using Vault KV v2 secret isolation, MetricMap translation, and AI-assisted conversion—resolving four code-level query pitfalls and validating <= 0.05% QPS variance under a 30-minute, 2,000-VU k6 load test with 5-minute GitOps rollback."
date: 2026-11-12
author: Haitao Pan
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-02-grafana-migration.webp
entity: open-platform
doc_type: blog
lang: en
status: published
categories:
  - Workshop
tags:
  - Workshop
  - AI-SaaS Observability S1
  - Grafana
  - PromQL
  - Guance
  - Vault
---

## 1. Why Migrate Working Grafana Dashboards to a Unified SaaS?

Cloud providers maintain vast native monitoring suites—AWS CloudWatch, Alibaba Cloud SLS/CMS/ARMS, and more—yet almost all of them still offer Managed Grafana. Two structural facts explain why:

- **Deep Grafana & PromQL muscle memory**: a decade of open-source time-series standards makes forcing teams onto proprietary query languages a high-friction battle;
- **Managed Grafana still leaves data silos intact**: metrics sit in Grafana while logs and distributed traces live elsewhere, forcing engineers to jump across five or six consoles during cross-cloud incidents.

Moving core dashboards to a unified platform like Guance is not about buying another charting UI. It is about unlocking three capabilities that are prohibitively expensive for a small team to self-host:

1. **Turnkey multi-region Synthetic Monitoring** without maintaining global probe nodes;
2. **Automatic cross-signal context correlation** unifying metrics, traces, logs, and Kubernetes entities;
3. **AI Agent Teams for read-only triage**, shifting from manual chart inspection to evidence-backed automated investigation.

The real migration hurdle is legacy dashboard JSON—dozens of production dashboards totaling thousands of lines that take weeks to rebuild manually and easily drift in metric semantics. **The biggest risk in migration is losing reversibility; the hardest part is exact query parity.**

Our design principle is **dual-track reversibility**: keep the self-hosted VictoriaMetrics store untouched, tune on the SIT free tier, and reserve commercial PROD capacity only where SLA demands it—preserving a **5-minute GitOps rollback to native Grafana**.

## 2. Starting with Vault KV v2 Credential Isolation

Preventing cross-environment token leakage is mandatory before automating migration. Both `DataKit Ingestion Token` and `DF-API-KEY` are managed in Vault Server and wired via declarative GitOps toggles using a three-tier DDD naming convention:

```text
kv/data/<category>/<component>/<edition>
```

## 3. Underlying Model Mapping: VictoriaMetrics to Guance MetricMap

Flat open-source time series (`metric_name{labels}`) map onto Guance's structured `Measurement:(Field) {Tags}` schema via DataKit ingestion and aggregation. Before translating dashboard JSON, ensure cAdvisor, Kubelet, and kube-state-metrics scrape blocks align cleanly with MetricMap rules.

## 4. Four Code-Level Migration Pitfalls and Fixes

AI translation handles roughly 80% of standard time-series panels cleanly, but multi-metric joins and grouped tables exposed four non-trivial pitfalls—each fixed and merged in Git:

### 1. Unresolved Title Variables: From Dynamic Interpolation to Semantic Titles

- **Symptom**: when a global filter selected wildcard `*`, Grafana title templates like `【#{Node}】`, `【#{Pod}】`, and `【#{Container}】` failed to evaluate and rendered as raw broken literals.
- **Fix**: removed local variable interpolation in `playbooks/dashboards/guance-cloud/starsl-k8s-dashboard.json`, standardizing on semantic hierarchy titles (Node Resource Overview, Pod Resource Overview, Microservice Container Overview) driven solely by top-level global variables.

### 2. All-Dash (`-`) Table Rows: Composite Primary-Key Label Alignment

- **Symptom**: in the Pod Resource Details table, column 1 displayed timestamps while `CPU%`, `WSS%`, and `Restarts` rendered entirely as `-`.
- **Root Cause & Fix**: sub-queries under `toGroupColumn` had mismatched label sets—cAdvisor emitted `(container, pod, node, namespace)`, whereas kube-state-metrics restart counters lacked `node` and network throughput lacked `container`, breaking hash joins. GitOps PR #803 rewrote the PromQL to converge every sub-query onto the same composite key:

```promql
# Enrich restart counts with the node label via kube_pod_info
sum(
  kube_pod_container_status_restarts_total{...}
  * on(pod, namespace) group_left(node) kube_pod_info{...}
) by (container, pod, node, namespace)
```

### 3. Primary Query Selection: From Fragile Percentages to Guaranteed Core Usage

- **Trap**: using `CPU% = Usage / Limit` (Query A) as the primary table row index caused any container without `resources.limits` to vanish silently from the table.
- **Fix**: bound `mainMeasurementQueryCode` to Query Q (`container_cpu_usage_seconds_total`), guaranteeing 100% enumeration of every running workload container regardless of limit configuration.

### 4. Decoupling Table Chart Type: Removing the Ghost Timestamp Column

- **Fix**: explicitly set `chartType: "table"` and stripped `stackType: "time"`, switching from range series to an Instant Query snapshot and eliminating the stray leading timestamp column.

## 5. Acceptance Testing: 2,000-VU k6 Parity & Reversibility

During acceptance, we ran a **30-minute stepped k6 load test at 2,000 VUs** and compared native Grafana (VictoriaMetrics) against the migrated Guance dashboards side by side:

- **Caddy ingress QPS absolute delta**: `<= 0.05%`;
- **Container P99 CPU throttling curves**: exact overlap;
- **PostgreSQL active connection snapshots**: identical values.

## Appendix: Engineering & Repository References

- **GitOps repo**: `services/sit-k3s-v6/observability-sit/guance-dashboards/starsl-k8s-dashboard.json` (PR #802, PR #803 in `ai-workspace-infra/gitops`)
- **Playbooks repo**: `dashboards/guance-cloud/starsl-k8s-dashboard.json`, `roles/k8s_helm/datakit/templates/values.yaml.j2` (PR #983 DataKit cAdvisor/Kubelet scrape blocks & tests, PR #984 sanitized StarsL K8s dashboard JSON)
- **Knowledge repo**: PR #373 & PR #374 (DataKit cAdvisor & Kubelet scraping specification updates)
