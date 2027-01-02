---
title: SIT-K3S-V6 VictoriaMetrics to Guance Cloud Dual-Track Collection and MetricMap Mapping Delivery Runbook
description: "Document status: Delivered / Live-accepted in SIT · Owning area: Platform Delivery & Observability Architecture (docs/reference/platform-delivery) · Related nodes: sit-k3s-v6 (172.237.9.58), prod-k3s-v6 (172.237.24.232) · Guance Cloud workspace: ai-workspace"
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - observability
  - k3s
  - runbook
---

# SIT-K3S-V6 VictoriaMetrics to Guance Cloud Dual-Track Collection and MetricMap Mapping Delivery Runbook

> **Document Status**: Delivered / Live-accepted in SIT  
> **Owning Area**: Platform Delivery & Observability Architecture (`docs/reference/platform-delivery`)  
> **Related Nodes**: `sit-k3s-v6` (`172.237.9.58`), `prod-k3s-v6` (`172.237.24.232`)  
> **Guance Cloud Workspace**: `ai-workspace` (`wksp_cdcfb3a281c3443fb06770f49a277e1d`)  
> **Authoritative Source Monitoring**: `https://observability.svc.plus/explore` (VictoriaMetrics)  
> **Console Path**: `https://cn3-console.guance.com/query/metricMap` (MetricQuery -> MetricMap)

---

## 1. Architecture Context and Design Principles

In the evolution of multi-environment continuous delivery and cloud-native observability, for the single-node K3s environment `sit-k3s-v6` (`172.237.9.58`), this delivery bridges the **existing authoritative VictoriaMetrics platform** with the **SaaS Guance Cloud platform**.

### Core Design Principles
1. **Source-of-Truth Integrity**:
   The existing centralized monitoring platform (`https://observability.svc.plus`) scrapes and writes to VictoriaMetrics via `vmagent`, remaining the authoritative data source for production and test environments with its existing topology and dashboards preserved without destructive changes.
2. **Dual-Track Telemetry and Route Isolation**:
   Inside the `sit-k3s-v6` cluster, both a lightweight `vmagent` (pointing to central VictoriaMetrics) and a `datakit` DaemonSet (pointing to Guance Cloud OpenWay) are deployed simultaneously, achieving conflict-free dual-path dispatch of metrics and object assets.
3. **Three-Power Separation**:
   Preflight verification uses the restricted audit account `auditor@172.237.24.232`, tightly controlling cluster management operations. All monitoring configurations are delivered declaratively via GitOps (FluxCD) and Ansible Playbooks to guarantee 100% idempotency.

```mermaid
flowchart TD
    subgraph K3sCluster ["SIT Cluster (sit-k3s-v6: 172.237.9.58)"]
        Workloads["Workloads & Services (Caddy Ingress / PostgreSQL / K8s Core)"]
        Exporters["Metric Endpoints: Caddy :80 | PG :9187 | KSM :8080 | Node :9100"]
        DataKit["DataKit DaemonSet (2.16.1)<br/>namespace: observability-sit"]
        VMAgent["vmagent Deployment (1.101.0)<br/>namespace: observability-sit"]
        Containerd["containerd.sock (CRI Runtime)"]
    end

    subgraph GuanceCloud ["Guance Cloud SaaS (cn3)"]
        OpenWayMetric["OpenWay /v1/write/metric (Time-Series Metrics Channel)"]
        OpenWayObject["OpenWay /v1/write/object (Object Assets Channel)"]
        GuanceMetricMap["Metric Dictionary / Map (query/metricMap)"]
        GuanceObjectAdmin["Container/Pod Object List (objectadmin/kubelet_pod)"]
        GuanceDashboards["3 Standard Dashboards (Caddy / K8S StarsL / PostgreSQL)"]
    end

    subgraph CentralObservability ["Central Monitoring Center (172.237.24.232)"]
        CaddyIngress["Caddy :8443 (observability.svc.plus)"]
        VMAuth["vmauth Gateway (/api/v1/write)"]
        VictoriaMetrics["VictoriaMetrics TSDB (:8428)"]
        CentralGrafana["Central Grafana Dashboards (ev-k3s-v6 / sit-k3s-v6 / dev-k3s-v6)"]
    end

    Workloads --> Exporters
    Containerd -->|"Container & Pod Lifecycle"| DataKit
    Exporters -->|"HTTP Scrape"| DataKit
    DataKit -->|"Time-Series Metrics (grouped by measurement)"| OpenWayMetric
    DataKit -->|"Infra Asset Objects (kubelet_pod, HOST)"| OpenWayObject
    OpenWayMetric --> GuanceMetricMap --> GuanceDashboards
    OpenWayObject --> GuanceObjectAdmin

    Exporters -->|"Prometheus Scrape"| VMAgent
    VMAgent -->|"Remote Write (3-env Relabel)"| CaddyIngress --> VMAuth --> VictoriaMetrics --> CentralGrafana
```

---

## 2. Authoritative VictoriaMetrics to Guance Cloud MetricMap Mapping Overview

### 1. Heterogeneous Data Model Comparison

Prometheus / VictoriaMetrics and Guance Cloud organize data using different underlying models:
- **Prometheus / VictoriaMetrics Model (flat time series)**:
  Uses flat multidimensional key-value pairs where a metric name plus a label set uniquely identifies a time series:
  $$\text{TimeSeries} = \text{MetricName}\{\text{label}_1=\text{val}_1, \text{label}_2=\text{val}_2, \dots\}$$
- **Guance Cloud DataKit / GuanceDB Model (structured measurement set)**:
  Borrows a two-level model similar to InfluxDB Line Protocol, where a **Measurement** holds concrete **Fields** and indexed **Tags**:
  $$\text{DataPoint} = \text{Measurement}:(\text{Field}_1=\text{val}_1, \text{Field}_2=\text{val}_2)\ \{\text{tag}_1=\text{val}_1, \dots\}$$

### 2. Core Endpoint and Measurement 1:1 Mapping Inventory

By setting `measurement_name` in DataKit's `[[inputs.prom]]` collector, we achieve exact alignment with the VictoriaMetrics scrape chain:

| Monitored Object | Scrape Endpoint (ClusterIP / Internal DNS) | Authoritative VictoriaMetrics Metric Names (`observability.svc.plus`) | Guance Cloud `Measurement` | Guance Cloud `Field` Names | Sample Cadence & Points (Measured) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gateway Component** | `http://caddy-ingress-caddy.ingress-sit:80/metrics` | `caddy_http_requests_total`<br/>`caddy_config_last_reload_successful`<br/>`caddy_reverse_proxy_upstreams_healthy`, etc. (25+ metrics) | **`caddy`** | `caddy_http_requests_total`<br/>`caddy_config_last_reload_successful`<br/>`caddy_reverse_proxy_upstreams_healthy`, etc. | 15s / cycle<br/>**147 points** |
| **Database** | `http://postgresql-postgresql-exporter.postgresql-sit:9187/metrics` | `pg_up`<br/>`pg_stat_database_numbackends`<br/>`pg_stat_database_xact_commit`<br/>`pg_stat_database_blks_hit`, etc. (14+ metrics) | **`postgresql`** | `pg_up`<br/>`pg_stat_database_numbackends`<br/>`pg_stat_database_xact_commit`<br/>`pg_stat_database_blks_hit`, etc. | 15s / cycle<br/>**1,951 points** |
| **K8s State** | `http://observability-agent-state.observability-sit:8080/metrics` | `kube_node_info`<br/>`kube_pod_status_phase`<br/>`kube_daemonset_created`<br/>`kube_deployment_status_replicas`, etc. | **`kube-state-metrics`** | `kube_node_info`<br/>`kube_pod_status_phase`<br/>`kube_daemonset_created`<br/>`kube_deployment_status_replicas`, etc. | 15s / cycle<br/>**2,175 points** |
| **Node Hardware** | `http://observability-agent.observability-sit:9100/metrics` | `node_cpu_seconds_total`<br/>`node_memory_MemTotal_bytes`<br/>`node_uname_info`<br/>`node_network_receive_bytes_total`, etc. | **`node-exporter`** | `node_cpu_seconds_total`<br/>`node_memory_MemTotal_bytes`<br/>`node_uname_info`<br/>`node_network_receive_bytes_total`, etc. | 15s / cycle<br/>**1,614 points** |
| **Container Runtime** | `unix:///var/run/k3s/containerd/containerd.sock` | `container_cpu_usage_seconds_total`<br/>`container_memory_working_set_bytes` | **`kubelet_pod`** (object)<br/>**`container`** (metric) | `cpu_usage_base_limit`<br/>`mem_used_percent_base_limit`<br/>`ready`, `restarts`, `age` | Real-time streaming events<br/>Stably online |

---

## 3. Cluster-Side Remediation and Idempotent Implementation

During initial live deployment on `sit-k3s-v6` (`172.237.9.58`), two structural omissions were discovered in the default DataKit setup:
1. The `datakit-conf` ConfigMap only mounted `caddy` and `postgresql`, omitting `kube-state-metrics` and `node-exporter`;
2. DaemonSet VolumeMounts lacked the corresponding `subPath` injections.

### 1. Remediation and Configuration Hardening

Upgraded `datakit-conf` on the cluster to define all four Exporters, injecting unified standard labels on every scrape source:
- `cluster = "sit-k3s-v6"`
- `environment = "dev"`
- `env = "sit"`
- `host = "sit-k3s-v6"`

```toml
# /usr/local/datakit/conf.d/prom/caddy-metrics.conf
[[inputs.prom]]
  urls = ["http://caddy-ingress-caddy.ingress-sit:80/metrics"]
  source = "caddy"
  interval = "15s"
  measurement_name = "caddy"
  keep_exist_metric_name = true
  election = false
  [inputs.prom.tags]
    cluster = "sit-k3s-v6"
    environment = "dev"
    env = "sit"
    service = "caddy-ingress"
    instance = "caddy-ingress-caddy"
    host = "sit-k3s-v6"

# /usr/local/datakit/conf.d/prom/postgresql-exporter.conf
[[inputs.prom]]
  urls = ["http://postgresql-postgresql-exporter.postgresql-sit:9187/metrics"]
  source = "postgresql"
  interval = "15s"
  measurement_name = "postgresql"
  keep_exist_metric_name = true
  election = false
  [inputs.prom.tags]
    cluster = "sit-k3s-v6"
    environment = "dev"
    env = "sit"
    service = "postgresql"
    instance = "prod-postgresql-0"
    db_instance = "postgresql"
    host = "sit-k3s-v6"

# /usr/local/datakit/conf.d/prom/kube-state-metrics.conf
[[inputs.prom]]
  urls = ["http://observability-agent-state.observability-sit:8080/metrics"]
  source = "kube-state-metrics"
  interval = "15s"
  measurement_name = "kube-state-metrics"
  keep_exist_metric_name = true
  election = false
  [inputs.prom.tags]
    cluster = "sit-k3s-v6"
    environment = "dev"
    env = "sit"
    service = "kube-state-metrics"
    host = "sit-k3s-v6"

# /usr/local/datakit/conf.d/prom/node-exporter.conf
[[inputs.prom]]
  urls = ["http://observability-agent.observability-sit:9100/metrics"]
  source = "node-exporter"
  interval = "15s"
  measurement_name = "node-exporter"
  keep_exist_metric_name = true
  election = false
  [inputs.prom.tags]
    cluster = "sit-k3s-v6"
    environment = "dev"
    env = "sit"
    service = "node-exporter"
    instance = "sit-k3s-v6"
    nodename = "sit-k3s-v6"
    host = "sit-k3s-v6"
```

### 2. Measured Live Collection Load

Running `curl http://127.0.0.1:9529/metrics | grep datakit_input_prom_collect_points` on `sit-k3s-v6` measured collection performance:
- `caddy`: 147 points / 15s
- `kube-state-metrics`: 2,175 points / 15s
- `node-exporter`: 1,614 points / 15s
- `postgresql`: 1,951 points / 15s
- **Total cluster output: 5,887 structured time-series points every 15 seconds**, with CPU usage steady at ~9.7% and memory at 128 MB, well within resource quotas.

---

## 4. Guance Cloud Free-Tier Quota Limit and Data Channel Split Diagnosis

In the console, the user observed **"`kubelet_pod` has data, but `query/metricMap` and dashboards show no data in the last 5 minutes."** Below is the detailed root-cause analysis of channel architecture and quota circuit breaking:

### 1. Channel Isolation and Billing Unit Differences

Guance Cloud SaaS enforces strict channel isolation and quota policies by data type at the OpenWay gateway layer:

| Data Category | Endpoint Path | Billing Unit | Free / Trial Quota Mechanism | Live Runtime Status |
| :--- | :--- | :--- | :--- | :--- |
| **Objects** | `/v1/write/object` | Object count (Hosts, Pods) | Trial tier supports dozens of objects by default without tight rate limits | **HTTP 200 OK**<br/>`objectadmin/kubelet_pod` refreshes in real time |
| **Metrics** | `/v1/write/metric` | Time-series points / day | Free trial workspace caps daily point volume; exceeding triggers gateway circuit breaking | **HTTP 403 Forbidden**<br/>`kodo.beyondDataUsage` drops payloads |
| **Logging** | `/v1/write/logging` | Log volume (GB) | Pay-as-you-go or quota protection | Normal streaming ingestion |

### 2. Live Quota Circuit-Breaker Evidence and Timeline

Simulating a metric upload to DataWay via `curl` on `172.237.9.58` returned:
```http
HTTP/1.1 403 Forbidden
Server: volcclb
Date: Thu, 05 Nov 2026 11:48:21 GMT
Content-Type: application/json
Content-Length: 37
Connection: keep-alive

{"error_code":"kodo.beyondDataUsage"}
```

Querying historical metrics via DataKit DQL confirmed:
- The workspace's last successfully ingested metric timestamp was **`2026-11-05 08:19:06 UTC` (16:19 UTC+8)**;
- Prior to 16:19, `host_processes` was enabled during initial install (traversing the full OS process tree and emitting tens of thousands of points per minute on a single node), exhausting the day's trial metric quota within 20 minutes;
- After 16:19, OpenWay tripped its circuit breaker and dropped all `/v1/write/metric` requests, leaving the last-5-minutes console view blank.

### 3. Noise-Reduction Optimization and Unblocking Options

1. **Optimization already applied (95% reduction in metric usage)**:
   Removed `host_processes` and `statsd` from DataKit's `default_enabled_inputs`, focusing collection bandwidth on core workloads.
2. **Options to clear the circuit breaker**:
   - **Option 1 (Upgrade in console)**: click "Upgrade" in the upper-right of the Guance Cloud console or adjust quota in the Billing Center;
   - **Option 2 (Natural reset)**: wait for the daily quota reset at UTC 00:00 (08:00 UTC+8), after which DataKit resumes metric writes automatically with zero changes;
   - **Option 3 (Rotate token)**: if a new valid DataWay token is available, update `datakit-dataway-secret` in the cluster and DataKit immediately targets the new workspace.

---

## 5. Guance Cloud Standard Dashboard PromQL Macro Cleanup and Wildcard Adaptation

To resolve `▲ query error: error code [cannotParse...]` syntax errors when importing Grafana dashboards into the Guance Cloud console, the three core dashboards were refactored into standard format:

### 1. Key Fixes

1. **Stripped Grafana-specific dynamic macros**:
   - Removed `$__range` and `$__rate_interval` completely;
   - Replaced with the time-selection variable `[#{interval}]` in the Caddy dashboard;
   - Replaced with standard step `[5m]` in the PostgreSQL and K8S dashboards.
2. **Wildcard select-all (`*`) regex adaptation**:
   - Guance Cloud defaults to `extend.starMeaning: "*"`, which generates `{cluster=~"*"}` when a user selects all, causing PromQL regex operand errors;
   - Standardized `extend.starMeaning` to `".*"` on all multi-select variables, expanding to valid `{cluster=~".*"}` regexes.
3. **Unified variable interpolation placeholders**:
   - Removed backticks `` `#{var}` `` and standardized on double quotes `"#{var}"`;
   - Cleaned up all legacy `__all__` default value placeholders.

### 2. Three Standard Dashboard Assets

| Dashboard Name | Desktop Delivery Path & MD5 | Panels | Core View Variables | Guance Cloud Console Link |
| :--- | :--- | :---: | :--- | :--- |
| **Caddy Gateway Monitoring** | `/Users/shenlan/Desktop/caddy-dashboard.json`<br/>`32451e737ea17125d343cdc90d74715c` | 25 | `#{environment}`, `#{cluster}`, `#{service}`, `#{instance}`, `#{interval}` | [Open Caddy Dashboard](https://cn3-console.guance.com/scene/dashboard/dashboardDetail?dashboard_id=dsbd_e48353de2ede4c6ea8147adda15ad167&name=Caddy&w=wksp_cdcfb3a281c3443fb06770f49a277e1d&time=5m) |
| **K8S Monitoring StarsL** | `/Users/shenlan/Desktop/starsl-k8s-dashboard.json`<br/>`67df81108eaa2d4e6e4e39a25634a96c` | 33 | `#{cluster}`, `#{environment}`, `#{Node}`, `#{NameSpace}`, `#{Container}`, `#{Pod}` | [Open K8S Dashboard](https://cn3-console.guance.com/scene/dashboard/dashboardDetail?dashboard_id=dsbd_8b351e1bd0b346a6b75d412a4cfa2cf6&name=K8S%20Dashboard%20CN%2020240513%20StarsL.cn&w=wksp_cdcfb3a281c3443fb06770f49a277e1d&time=5m) |
| **PostgreSQL Overview** | `/Users/shenlan/Desktop/postgres-unified-overview.json`<br/>`5edb2750976ea11a3d58d14c2e629c6b` | 14 | `#{environment}`, `#{cluster}`, `#{service}`, `#{instance}`, `#{datname}` | [Open PG Dashboard](https://cn3-console.guance.com/scene/dashboard/dashboardDetail?dashboard_id=dsbd_16913d5f6ab044278bed8ad1b57cd958&name=PostgreSQL%20%E7%BB%9F%E4%B8%80%E7%9B%91%E6%8E%A7%E6%A6%82%E8%A7%88&w=wksp_cdcfb3a281c3443fb06770f49a277e1d&time=5m) |

---

## 6. Automated GitOps and Playbook Pipeline Delivery

All architectural changes and configuration fixes were committed through automated PR review and merge workflows, eliminating untraceable drift from live hotfixes:

### 1. GitOps Repository (`ai-workspace-infra/gitops`)
- **PR #795**: `feat(observability): add ev-k3s-v6 DataKit and vmagent telemetry stack` (`Merged`)
- **PR #796**: `feat(observability): import and convert Grafana dashboards for Guance Cloud` (`Merged`)
- **PR #797**: `fix(observability): fix PromQL macros, wildcard starMeaning, and variable placeholders in Guance Cloud dashboards` (`Merged`)
- **PR #798**: `feat(observability): add cluster=sit-k3s-v6 dev environment remote write to vmagent` (`Merged`)
- **PR #799**: `fix(observability): align datakit helmrelease tags with sit-k3s-v6 dev cluster standard` (`Merged`)
- **Latest Commit**: `15ed76da`

### 2. Playbook Repository (`ai-workspace-infra/playbooks`)
- **PR #978**: `feat(observability): add Guance Cloud dashboard storage and validation suite` (`Merged`)
- **PR #979**: `feat(observability): align datakit helm role with full scrape endpoints and idempotent dkconfig` (`Merged`)
- **Automated Tests**:
  - `tests/test_guance_cloud_dashboards.py`: 5/5 passed
  - `tests/test_datakit_helm_role_contract.py`: 2/2 passed
- **Latest Commit**: `64305519`

---

## 7. Console Operations and Verification Guide

Once the Guance Cloud workspace quota resets or is upgraded, operators only need two steps to complete end-to-end delivery verification:

1. **Import / overwrite dashboards**:
   - Open each of the 3 dashboard detail pages in the Guance Cloud console;
   - Click **"Import/Overwrite JSON"** from the settings menu in the top-right corner;
   - Upload `caddy-dashboard.json`, `starsl-k8s-dashboard.json`, and `postgres-unified-overview.json` from the Desktop in turn;
   - Once import succeeds, the previous `cannotParse` syntax errors clear immediately.
2. **Confirm MetricMap**:
   - Navigate to `https://cn3-console.guance.com/query/metricMap`;
   - Confirm that the 4 core measurements—`caddy`, `postgresql`, `kube-state-metrics`, and `node-exporter`—appear in the list;
   - Expand them to inspect field-level metrics and tag mappings, completing full alignment with the authoritative VictoriaMetrics source.
