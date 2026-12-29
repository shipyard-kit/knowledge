---
title: K3s Core Infrastructure & Business Observability Whitepaper
description: Collection architecture, labeling taxonomy, acceptance criteria, and production review for cluster infrastructure monitoring, ingress probing, Caddy, and PostgreSQL.
entity: open-platform
doc_type: whitepaper
lang: en
slug: k3s-core-observability-whitepaper
status: published
tags:
- observability
- k3s
- victoriametrics
- grafana
- blackbox
- caddy
- postgresql
- gitops
---

# K3s Core Infrastructure & Business Observability Whitepaper

> Status: Implementation retrospective and target architecture. Runtime evidence is current as of 2026-10-29 15:25 (Asia/Shanghai) and changes with deployments. This document is not a production acceptance certificate.

## 1. Goals and Boundaries

Use cluster infrastructure monitoring to pinpoint resource and workload issues, and three business entry points to answer availability questions: Blackbox checks certificates and ingress endpoints, the Caddy exporter checks ingress request handling, and the PostgreSQL exporter checks the database. Metrics, logs, and traces jointly support troubleshooting, but Pod Running, HTTP 200, or `pg_up=1` alone cannot prove end-to-end business workflow success.

In the self-hosted pipeline, vmagent scrapes metrics and writes them to VictoriaMetrics, Vector collects logs and writes them to VictoriaLogs, traces are written by the active trace collector to VictoriaTraces, and Grafana queries the self-hosted datasources. DataKit is an auxiliary collection and reporting pipeline for the Guance (Observability Cloud) SaaS backend; the self-hosted Victoria stack and the SaaS backend are independent and do not write back to or synchronize with each other. DataKit directly collects the metrics and logs needed by SaaS, while vmagent and Vector serve the self-hosted platform. The two pipelines independently govern sampling scope and overhead; diagrams alone do not confirm that both backends are receiving data.

## 1.1 Application OTLP Signals

Applications running in clusters, on non-cluster hosts, or on edge nodes emit metrics, logs, and traces via OpenTelemetry SDKs, auto-instrumentation, or native capabilities. Which signals are enabled depends on application and collector configuration.

```mermaid
flowchart LR
    A["Apps & Services: Cluster / Host / Edge"] --> SDK["OpenTelemetry SDK or Auto-Instrumentation"]
    SDK --> OTLP["OTLP: Metrics / Logs / Traces"]
    OTLP --> OC["OTel Collector"]
    OTLP -. "SaaS ingestion pending verification" .-> DK["DataKit"]
```

## 1.2 Self-Hosted Victoria Stack and Grafana

```mermaid
flowchart LR
    EXP["Blackbox / Caddy / PostgreSQL & Cluster Base Exporters"] --> VM["vmagent"]
    VM --> MET["VictoriaMetrics"]
    LOG["Host & Container Logs"] --> VEC["Vector"]
    VEC --> VLOG["VictoriaLogs"]
    APP["Application OTLP"] --> OC["OTel Collector"]
    OC -. "Trace ingestion pending verification" .-> TRACE["VictoriaTraces"]
    MET --> G["Self-Hosted Grafana"]
    VLOG --> G
    TRACE --> G
    SRC["Dashboard Definitions in Git"] --> G
```

Cluster metrics are preferentially collected by vmagent; non-cluster and edge nodes choose Vector or vmagent based on actual signals and resource budgets, avoiding duplicate collection into the same self-hosted backend. Vector and OTel configurations and end-to-end health must be verified independently; diagrammed responsibilities do not imply the pipeline is live.

## 1.3 DataKit and Guance Observability SaaS

```mermaid
flowchart LR
    EXP["Blackbox / Caddy / PostgreSQL & Cluster Base Exporters"] -. "Direct metric collection" .-> DK["DataKit"]
    LOG["Host & Container Logs"] -. "Direct log collection" .-> DK
    APP["Application OTLP"] -. "OTLP ingestion pending verification" .-> DK
    DK --> SaaS["Observability SaaS: Metrics / Logs / Traces"]
    SRC["Grafana Dashboard Source in Git"] --> CONV["Import Conversion & Compatibility Check"]
    CONV -. "Import after verification" .-> SaaS
```

DataKit directly collects the signals required by SaaS rather than relaying through vmagent. The self-hosted Victoria data services and SaaS are independent and do not synchronize with each other. Dashboard imports require item-by-item verification of queries, variables, units, and panel compatibility; dashed lines denote reserved or unverified capabilities, not proof of live data ingestion.

## 2. Environments and Labels

| Purpose | environment | Target cluster value | Facts & Discrepancies |
| --- | --- | --- | --- |
| PROD | `prod` | `prod-k3s-v5` | PostgreSQL and manually deployed probes already use the target label; existing node and Caddy metrics still emit `web-saas-k3s-v5`. |
| SIT | `sit` | `dev-k3s-v5` | Actual SIT node name is `dev-k3s-v5`; SIT metrics in the central datasource are not yet verified. |

`environment`, `cluster`, `service`, and `instance` are used for cascading filters and isolation; PostgreSQL's `datname` provides the database level. Node name, Service DNS, machine ID, and cluster label are distinct fields and must not overwrite one another. The production node currently reports hostname `localhost`, which is neither a cluster label nor a service name. Dashboards cascade as datasource → environment → cluster → service → instance → database (when applicable), with both variable queries and panel queries filtered by the same label scope. Historical time series are not rewritten automatically when labels change.

## 3. Cluster Infrastructure Monitoring

On the node side, coverage includes CPU, memory, disk, filesystem, network, and processes; on the Kubernetes side, coverage includes node status, Pod and container status, resource requests/limits, CPU, memory, restarts, and workload readiness. Typical datasources include node-exporter, process-exporter, kube-state-metrics, and kubelet/cAdvisor. `kube_node_info`, `kube_pod_info`, and `container_cpu_usage_seconds_total` are used to confirm collection, labels, and freshness; the presence of container metrics does not imply application business metrics are integrated.

Acceptance checks discovery targets, `up`, latest sample timestamps, and Dashboard variables together; `up=1` indicates only a successful scrape, not service health. Resource metrics must be scoped by environment, cluster, namespace, Pod, and container so similarly named objects across clusters do not collide.

## 4. Three Core Business Monitoring Capabilities

| Capability | Focus Areas | Representative Metrics | Acceptance Requirements |
| --- | --- | --- | --- |
| Blackbox: Certificates & Ingress | DNS/TCP/TLS, certificate expiry, HTTP status and latency | `probe_success`, `probe_http_status_code`, `probe_ssl_earliest_cert_expiry` | Define protocol, path, and expected status per target; keep failed probes failed instead of coercing them to zero or success. |
| Caddy: Ingress Processing | Ingress traffic, status codes, errors, config reloads, and processing latency | `caddy_http_requests_total` and actual exported error/latency metrics | Verify exporter endpoint, labels, and latest samples; separately inspect reverse-proxy upstreams and user paths. |
| PostgreSQL: Database | Instance reachability, connections, TPS, rollbacks, cache, database size, deadlocks, and conflicts | `pg_up`, `pg_stat_database_numbackends`, `pg_stat_database_xact_commit`, `pg_database_size_bytes` | Use a dedicated monitoring account for the exporter; verify login, status metrics, permissions, and sample freshness. |

Blackbox HTTP probes must use health paths and expected status codes confirmed by the service owner. `/` returning 404 indicates only that the root path does not satisfy the current 2xx probe, not that the entire service is unavailable. Certificate expiry metrics must verify targets and thresholds; TCP/TLS probe success is also distinct from PostgreSQL protocol reachability.

Caddy dashboards filter by datasource → environment → cluster → service → instance. Reverse-proxy metrics do not equal internal application success rates; where services expose business metrics, integrate them separately rather than disguising them as Caddy metrics.

The unified PostgreSQL dashboard includes a summary, detailed metrics, and sample distribution heatmaps for connections and database size; these heatmaps are not request-latency distributions. The sum of transaction commits and rollbacks is TPS, not SQL QPS. Database-name scoping applies only to database-level metrics; instance-level metrics such as `pg_up` and bgwriter must not be accidentally filtered out by the database selector. PostgreSQL 17 changed several legacy bgwriter series and checkpointer statistics: the current production exporter does not observe certain legacy metrics or checkpointer series, so panels must display no data rather than fabricating zero. Always verify version, permissions, and metric semantics before adding new collectors.

## 5. 2026-10-29 Runtime Retrospective

The following is a read-only query snapshot from that time and does not represent current live state:

| Item | Observation | Boundary |
| --- | --- | --- |
| PROD Base | `kube_node_info` has data; cluster label is still `web-saas-k3s-v5`. | Does not prove SIT reporting or unified target labels. |
| PROD Caddy | `caddy_http_requests_total` has data; cluster label is still `web-saas-k3s-v5`. | Environment-level dashboards and end-to-end business acceptance are verified separately. |
| PROD PostgreSQL | `pg_up=1` with labels `environment=prod`, `cluster=prod-k3s-v5`, `service=postgresql`; `account` connection and size metrics are present. | Table-level write permission introspection returned no hits; other databases, functions, and real denial tests remain incomplete, so audit isolation cannot be claimed fully passed. |
| PROD Blackbox | Console, Observability, and brand site targets are 1; Accounts `/`, Billing `/`, and PostgreSQL TLS tunnel are currently 0. | Accounts/Billing root paths return 404; health paths need confirmation; TLS tunnel needs separate diagnosis. |
| SIT | Central VictoriaMetrics shows no SIT node metrics; the live SIT Flux root is pinned to an older commit, and monitoring child resources still point to the DataKit subdirectory. | DataKit running and central VictoriaMetrics ingestion are two separate pieces of evidence; feature-environment databases must not be treated as the official SIT database. |
| Flux | `platform-observability-prod` is still managed by `platform-config-prod` at `v2026.10.28.5`; an independent monitoring Source has been created and is Ready. | An independent source existing does not mean the monitoring Kustomization has been handed over or that new dashboards are managed by Flux. |
| Dashboard | The unified PostgreSQL dashboard was previously confirmed present via the Grafana API; the fix for variable escaping causing 422 errors and Chinese descriptions have entered PR review. | Manual import, Grafana rendering acceptance, SIT selection, and ongoing Flux management are verified separately. |

**Follow-up fix record:** At roughly 15:28 the same day, after confirming that Accounts `/healthz` and Billing `/readyz` are the actual probe paths, the vmagent config was updated manually; VictoriaMetrics observed `probe_success=1` for both new targets. Historical series for the old root paths may temporarily remain visible; the PostgreSQL TLS tunnel failure remains pending diagnosis. This path fix has not yet been folded into Flux.

PROD's vmagent, blackbox, postgres-exporter, database account, and new network policies were previously created manually over SSH; they should be brought under reviewed GitOps and credential lifecycle management promptly, with checks to ensure no duplicate scraping. Do not treat manual resources, merged PRs, or Kustomize renders as automated delivery acceptance.

## 6. Security and Networking

System administration, business operations, and audit monitoring remain separated. The exporter uses a dedicated database monitoring account rather than reusing the application account; it is not granted superuser, createdb, createrole, replication, or RLS bypass privileges. Permission acceptance covers `PUBLIC`, role inheritance, other databases, functions, and allow/deny evidence; read-only default transactions do not substitute for permission boundaries. The existing application `app` superuser privilege on V5 is a known temporary exception and does not justify monitoring account reuse.

Monitoring credentials are managed by a controlled secrets system, with GitOps storing references only; passwords, DSNs, and tokens must never be committed to repositories. PostgreSQL NetworkPolicy permits only confirmed exporter identities to access port 5432; exporter metric endpoints are restricted to collectors. Cross-cluster writes must verify TLS, authentication, network policies, queueing, and failure alerting. Existing exceptions such as DataKit privileges and `hostNetwork` require separate review; normal collection alone does not prove compliance with three-role separation.

## 7. Delivery and Acceptance

1. Place exporters, collection configs, credential references, and NetworkPolicies in their respective repositories; hand over ownership of manual resources to prevent duplicate collection or overwrites by legacy Flux roots.
2. Production monitoring uses an independently advanceable Flux source. Diff root renders against inventory to ensure business workloads, Vault, and DataKit are not unexpectedly advanced or deleted; verify monitoring PVCs, capacity, backups, and rollback before upgrades.
3. For SIT, verify the independent collector, protected write endpoint on central VictoriaMetrics, and DataKit's SaaS path; validate actual targets and namespaces, retain `sit/dev-k3s-v5` labels, and do not pass off a feature lane as the official environment.
4. Check `up`, metric values, freshness, labels, and time ranges independently for all four metric groups (cluster, Blackbox, Caddy, PostgreSQL); then open Grafana, select PROD and SIT, and verify cascading selectors and every panel class.
5. Prioritize authorized isolated environments for failure drills and rollbacks; record versions, timestamps, targets, changes, verifications, and rollbacks, and do not run destructive permission-denial tests against production databases.

## 8. References and Delivery Records

- [PostgreSQL Unified Dashboard & PromQL Fixes: Playbooks #853](https://github.com/ai-workspace-infra/playbooks/pull/853); [GitOps #656](https://github.com/ai-workspace-infra/gitops/pull/656).
- [Caddy Dashboard Variables: GitOps #650](https://github.com/ai-workspace-infra/gitops/pull/650).
- [PROD Independent Monitoring Source: GitOps #652](https://github.com/ai-workspace-infra/gitops/pull/652); [Root Handover Override: GitOps #653](https://github.com/ai-workspace-infra/gitops/pull/653). Actual sources and reconciliation states must be verified live.
- [Official PostgreSQL Exporter Mixin (pinned commit)](https://github.com/prometheus-community/postgres_exporter/blob/281cf032091aaaffded97f7df29b8ab29be051bd/postgres_mixin/dashboards/postgres-overview.json); [PostgreSQL 17 Statistics Views](https://www.postgresql.org/docs/17/monitoring-stats.html).
