---
title: DataKit Multi-Cloud Observability & OpenTelemetry Data Gateway Delivery Whitepaper
description: 'Document version: v2026.11-Final. Owner: Platform Delivery & Observability Architecture (docs/reference/platform-delivery/observability/). Published: 2026-11-06. Scope: Hybrid multi-cloud infrastructure (K8s / K3s single-node & clusters, Serverless Cloud...'
entity: open-platform
doc_type: whitepaper
lang: en
status: published
tags:
  - open-platform
  - multi-cloud
  - observability
  - whitepaper
---

# DataKit Multi-Cloud Observability & OpenTelemetry Data Gateway Delivery Whitepaper

> **Document Version**: v2026.11-Final  
> **Document Owner**: [Platform Delivery & Observability Architecture](../open-platform/platform-delivery/overview.md) (`docs/reference/platform-delivery/observability/`)  
> **Published**: 2026-11-06  
> **Scope**: Hybrid multi-cloud infrastructure (K8s / K3s single-node and clusters, Serverless Cloud Run, multi-cloud edge proxy nodes)  
> **Related Nodes**: `sit-k3s-v6` (`172.237.9.58`), `prod-k3s-v6` (`172.237.24.232`), `observability.svc.plus`

---

## 1. Executive Summary & Dual-Track Strategic Positioning

In multi-cloud delivery for AI Workspaces and modern containerized architectures, relying solely on a single centralized self-hosted monitoring stack or a single commercial SaaS platform leaves glaring gaps: self-hosted stacks deliver 100% data sovereignty and low long-term retention cost, yet impose steep operational overhead for global end-to-end APM, non-intrusive trace diagnostics, and worldwide edge probing; SaaS platforms offer strong analytics, yet face cross-border network jitter, billing quotas, and compliance auditing constraints.

Accordingly, this initiative establishes and deploys a **Dual-Track Observability Architecture**:

```mermaid
flowchart TD
    subgraph MultiCloudWorkloads ["Multi-Cloud Workloads (K3s / Serverless / Edge Nodes)"]
        Workloads["Business Containers / Gateways / Storage (Caddy Ingress, PostgreSQL, K8s Core)"]
        AppOTel["App Runtimes (OpenTelemetry SDK / Tracing / Metrics)"]
        Exporters["Exposed Endpoints (:80/metrics, :9187/metrics, :8080/metrics, :9100/metrics)"]
    end

    subgraph DualTelemetryEngine ["Dual-Track Collection Engine (DaemonSet / Agent)"]
        VMAgent["[Primary Track · Source of Truth] vmagent (v1.101.0)<br/>Self-hosted metric scraping & local buffering"]
        Vector["[Primary Track · Source of Truth] Vector<br/>Full structured log collection & filtering"]
        DataKit["[Secondary Track · Value-Add Cloud] DataKit (v2.16.1)<br/>Prom Scrape + OTel Gateway + Object Host/Pod"]
    end

    subgraph PrivatePlatform ["Self-Hosted Monitoring Platform (https://observability.svc.plus)"]
        CaddyGW["Caddy :8443 (Mutual mTLS / Ingress Auth)"]
        VictoriaMetrics["VictoriaMetrics TSDB Cluster (:8428)<br/>100% raw metric retention & core alerting"]
        VictoriaLogs["VictoriaLogs full log stream search"]
        VictoriaTraces["VictoriaTraces distributed trace retention"]
        Grafana["Unified Grafana Console (21 core business dashboards)"]
    end

    subgraph GuanceCloud ["Guance Cloud SaaS (cn3 / Overseas)"]
        OpenWay["DataWay Gateway (/v1/write/metric, /object, /tracing)"]
        GuanceMetricMap["MetricMap heterogeneous time-series graph"]
        GuanceAPM["Global distributed APM / trace tracking"]
        GuanceDashboards["3 Delivered Dashboards (Caddy / K8S StarsL / PostgreSQL)"]
    end

    Workloads --> Exporters
    AppOTel -->|"OTLP gRPC :4317 / HTTP :4318"| DataKit
    AppOTel -.->|"OTLP / Backup"| VMAgent
    Exporters -->|"Pull :15s"| VMAgent
    Exporters -->|"prom input :15s"| DataKit
    Workloads -->|"containerd.sock"| DataKit

    VMAgent -->|"Remote Write"| CaddyGW --> VictoriaMetrics
    Vector -->|"Structured Logs"| VictoriaLogs
    DataKit -->|"DataWay Protocol (bj-free / hk-commercial)"| OpenWay
    OpenWay --> GuanceMetricMap
    OpenWay --> GuanceAPM
    OpenWay --> GuanceDashboards
    VictoriaMetrics --> Grafana
```

### Dual-Track Roles & Responsibilities

1. **Primary Track (Private Source of Truth)**:
   - **Stack**: VictoriaMetrics + VictoriaLogs + VictoriaTraces + Grafana;
   - **Core responsibilities**: Full infrastructure metrics, network traffic accounting, business capacity sizing, and P0 alerting. Data stays 100% inside controlled VPCs / dedicated nodes with authoritative audit sovereignty.
2. **Secondary Track (SaaS Value-Added Cloud)**:
   - **Stack**: DataKit DaemonSet + Guance Cloud SaaS + OpenTelemetry Gateway;
   - **Core responsibilities**: Frontend RUM (Real User Monitoring), AI toolchain Agent execution loop analysis, global object snapshots (`kubelet_pod` / `HOST`), and dynamic heterogeneous time-series mapping (MetricMap).

---

## 2. Vault KV Credential Consolidation & Two-Edition Design

### 1. Historical Pain Points & Fragmentation Retrospective

Earlier iterations accumulated **7 scattered paths**, introducing severe configuration pollution and maintenance hazards:

```
[Historical Fragmented Paths]
kv/data/datakit/shared/dataway          --> DATAWAY_URL, DATAWAY_TOKEN
kv/data/dataway/otel/shared            --> OTEL_EXPORTER_OTLP_HEADERS, OTEL_TOKEN
kv/data/uat/serverless/observability   --> OTEL_EXPORTER_OTLP_HEADERS, OTEL_TOKEN
kv/data/prod/serverless/observability  --> OTEL_EXPORTER_OTLP_HEADERS
kv/data/datakit/clusters/web-saas-k3s-v5 --> GLOBAL_TAGS
kv/data/datakit/clusters/dev-k3s-v5    --> GLOBAL_TAGS
...
```

- **Problem 1: Non-secret config polluting Vault (`GLOBAL_TAGS` sprawl)**:  
  Storing topology tags like `cluster=web-saas-k3s-v5-prod,env=prod` inside Vault forced a new Vault path for every cluster, causing $O(N)$ path explosion and violating 12-Factor principles and least privilege.
- **Problem 2: Identical tokens duplicated across paths**:  
  `DATAWAY_URL` (embedding `token=tkn_...`) was stored separately from `DATAWAY_TOKEN`; `OTEL_EXPORTER_OTLP_HEADERS` (embedding `X-Token=<OTEL_TOKEN>`) was split from `OTEL_TOKEN`. Key rotations easily caused outages when the raw token changed without updating headers or URLs.
- **Problem 3: Environment binding decoupled from tenant edition**:  
  Naming paths after deployment shapes like `uat/serverless` or `prod/serverless` obscured which underlying Guance Cloud workspace (e.g., Beijing free trial vs. Hong Kong commercial) was targeted.

### 2. Four Governance Principles

1. **Principle 1: Unified domain category namespace**  
   Insert the business domain category **`observability`** between the Vault root and data prefix. Standard naming:  
   `kv/data/<category>/<component>/<edition>` $\rightarrow$ **`kv/data/observability/datakit/{edition}`**.  
   This keeps component names out of the root namespace and aligns with `observability/cmdb-grafana` and `CICD/observability/*` under a single RBAC hierarchy.
2. **Principle 2: Strict secret vs. config separation**  
   Evict `GLOBAL_TAGS` from Vault entirely; declare them in GitOps (HelmRelease `values.datakit.global_tags`) and Ansible Playbooks (`group_vars`/`host_vars`) under Git version control.
3. **Principle 3: Colocated credential node**  
   All ingress credentials for a single Guance Cloud workspace (DataWay endpoint, DataWay token, OTel token, OTel auth header) live together in one Vault KV node to enable atomic rotation.
4. **Principle 4: Edition-driven two-path split**  
   Based on commercial and regional attributes, consolidate strictly into **exactly two authoritative Vault KV v2 paths**:
   - **`kv/data/observability/datakit/bj-free`**: Beijing free workspace (trial tier; Dev, SIT, lightweight edge checks);
   - **`kv/data/observability/datakit/hk-commercial`**: Hong Kong commercial workspace (paid tier; PROD, UAT global APM).

### 3. Final Consolidated Credential Specification

| Vault KV v2 Path | Key | Type | Purpose & Standard Format |
| :--- | :--- | :--- | :--- |
| **`kv/data/observability/datakit/bj-free`**<br/>*(Beijing Free Workspace)* | `DATAWAY_URL` | string | Full DataWay ingestion endpoint:<br/>`https://cn3-openway.guance.com?token=tkn_fffcb87e09694507b31c98b17405cc11` |
| | `DATAWAY_TOKEN` | string | Guance Cloud workspace token:<br/>`tkn_fffcb87e09694507b31c98b17405cc11` |
| | `OTEL_TOKEN` | string | OpenTelemetry core auth token:<br/>`96d584964ba24996abe4aee502bb8856` |
| | `OTEL_EXPORTER_OTLP_HEADERS` | string | Standard OTLP HTTP/gRPC header:<br/>`X-Token=96d584964ba24996abe4aee502bb8856,To-Headless=true` |
| | `OTEL_EXPORTER_OTLP_ENDPOINT`| string | OTel trace ingestion endpoint:<br/>`https://cn3-openway.guance.com/v1/write/tracing` |
| **`kv/data/observability/datakit/hk-commercial`**<br/>*(Hong Kong Commercial Workspace / CN6)* | `DATAWAY_URL` | string | Commercial HA DataWay endpoint (CN6 Hong Kong):<br/>`https://cn6-openway.guance.com?token=tkn_hk_prod_...` |
| | `DATAWAY_TOKEN` | string | Commercial workspace core token:<br/>`tkn_hk_prod_...` |
| | `OTEL_TOKEN` | string | Commercial OpenTelemetry token:<br/>`otel_hk_prod_...` |
| | `OTEL_EXPORTER_OTLP_HEADERS` | string | Commercial OTLP auth header:<br/>`X-Token=otel_hk_prod_...,To-Headless=true` |
| | `OTEL_EXPORTER_OTLP_ENDPOINT`| string | Commercial trace gateway:<br/>`https://cn6-openway.guance.com/v1/write/tracing` |

### 4. Ready-to-Use Credential Entry & Automated Injection Templates

To guarantee 100% accuracy of static protocol fields (ingestion domains, paths, OTel header format), standard templates are provided below. **Operators replace only their dedicated API tokens**; leave all other fields unchanged.

#### 4.1 Vault Web UI JSON Templates

Open the target path in the Vault Web UI, switch to **JSON** edit mode, and paste:

##### (1) Beijing Free Edition (`kv/data/observability/datakit/bj-free`)
> Applies to: DEV, SIT, lightweight edge clusters (Guance Cloud SaaS cn3 node)

```json
{
  "DATAWAY_URL": "https://cn3-openway.guance.com?token=<YOUR_BJ_FREE_DATAWAY_TOKEN>",
  "DATAWAY_TOKEN": "<YOUR_BJ_FREE_DATAWAY_TOKEN>",
  "OTEL_TOKEN": "<YOUR_BJ_FREE_OTEL_TOKEN>",
  "OTEL_EXPORTER_OTLP_HEADERS": "X-Token=<YOUR_BJ_FREE_OTEL_TOKEN>,To-Headless=true",
  "OTEL_EXPORTER_OTLP_ENDPOINT": "https://cn3-openway.guance.com/v1/write/tracing"
}
```

##### (2) Hong Kong Commercial Edition (`kv/data/observability/datakit/hk-commercial`)
> Applies to: UAT, PROD, overseas edge nodes (Guance Cloud CN6 Hong Kong node `cn6-openway.guance.com`)

```json
{
  "DATAWAY_URL": "https://cn6-openway.guance.com?token=<YOUR_HK_COMMERCIAL_DATAWAY_TOKEN>",
  "DATAWAY_TOKEN": "<YOUR_HK_COMMERCIAL_DATAWAY_TOKEN>",
  "OTEL_TOKEN": "<YOUR_HK_COMMERCIAL_OTEL_TOKEN>",
  "OTEL_EXPORTER_OTLP_HEADERS": "X-Token=<YOUR_HK_COMMERCIAL_OTEL_TOKEN>,To-Headless=true",
  "OTEL_EXPORTER_OTLP_ENDPOINT": "https://cn6-openway.guance.com/v1/write/tracing"
}
```

---

#### 4.2 One-Shot Vault CLI Write Script (Recommended: Declare Each Token Once)

During bootstrap or key rotation, inject via Shell script. **Each token variable is declared once; the script automatically assembles `DATAWAY_URL` and `OTEL_EXPORTER_OTLP_HEADERS`**, eliminating copy-paste typos:

```bash
# ==============================================================================
# 1. Write Beijing Free Edition credentials (Dev/SIT)
# ==============================================================================
export BJ_DATAWAY_TOKEN="tkn_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export BJ_OTEL_TOKEN="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

vault kv put kv/observability/datakit/bj-free \
  DATAWAY_TOKEN="${BJ_DATAWAY_TOKEN}" \
  DATAWAY_URL="https://cn3-openway.guance.com?token=${BJ_DATAWAY_TOKEN}" \
  OTEL_TOKEN="${BJ_OTEL_TOKEN}" \
  OTEL_EXPORTER_OTLP_HEADERS="X-Token=${BJ_OTEL_TOKEN},To-Headless=true" \
  OTEL_EXPORTER_OTLP_ENDPOINT="https://cn3-openway.guance.com/v1/write/tracing"

# ==============================================================================
# 2. Write Hong Kong Commercial Edition credentials (PROD/UAT - CN6 Hong Kong)
# ==============================================================================
export HK_DATAWAY_TOKEN="tkn_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export HK_OTEL_TOKEN="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

vault kv put kv/observability/datakit/hk-commercial \
  DATAWAY_TOKEN="${HK_DATAWAY_TOKEN}" \
  DATAWAY_URL="https://cn6-openway.guance.com?token=${HK_DATAWAY_TOKEN}" \
  OTEL_TOKEN="${HK_OTEL_TOKEN}" \
  OTEL_EXPORTER_OTLP_HEADERS="X-Token=${HK_OTEL_TOKEN},To-Headless=true" \
  OTEL_EXPORTER_OTLP_ENDPOINT="https://cn6-openway.guance.com/v1/write/tracing"
```

---

#### 4.3 Vault KV v2 HTTP REST API Template (CI/CD Pipelines & Automation)

For Ansible, Terraform, or CI/CD Job injection, call the Vault HTTP API directly:

```bash
# Example: Write Beijing Free Edition credentials via API
curl --silent --fail \
     --header "X-Vault-Token: ${VAULT_TOKEN}" \
     --request POST \
     --data '{
       "data": {
         "DATAWAY_URL": "https://cn3-openway.guance.com?token=<YOUR_DATAWAY_TOKEN>",
         "DATAWAY_TOKEN": "<YOUR_DATAWAY_TOKEN>",
         "OTEL_TOKEN": "<YOUR_OTEL_TOKEN>",
         "OTEL_EXPORTER_OTLP_HEADERS": "X-Token=<YOUR_OTEL_TOKEN>,To-Headless=true",
         "OTEL_EXPORTER_OTLP_ENDPOINT": "https://cn3-openway.guance.com/v1/write/tracing"
       }
     }' \
     https://vault.svc.plus/v1/kv/data/observability/datakit/bj-free
```

---

## 3. Dynamic Dual-Edition Switching & Full-Chain Orchestration Contract

To enable seamless migration and one-command switching between Beijing Free and Hong Kong Commercial editions, the architecture standardizes a switching contract across **Ansible Playbook**, **FluxCD GitOps**, and **Serverless Runtime**.

```mermaid
flowchart LR
    subgraph Trigger ["Edition Trigger & Input"]
        CLI["Ansible CLI Override<br/>-e datakit_edition=hk-commercial"]
        GitPR["GitOps PR Review<br/>remoteRef.key: observability/datakit/hk-commercial"]
        EnvVar["Serverless TF/Config<br/>EDITION=hk-commercial"]
    end

    subgraph DynamicRouting ["Dynamic Routing Logic"]
        PlaybookLogic{"Ansible Variable Resolution<br/>datakit_edition: 'hk-commercial'<br/>datakit_vault_path: 'observability/datakit/hk-commercial'"}
        ESOEngine{"External Secrets Operator<br/>SecretStore -> Vault KV v2<br/>Fetch key: observability/datakit/hk-commercial"}
        GCPSecret{"Secret Manager Auto-Sync<br/>kv/data/observability/datakit/{edition}"}
    end

    subgraph K8sSecret ["Kubernetes Runtime Secret"]
        K8sSecretTarget["Secret: datakit-dataway-secret<br/>ENV_DATAWAY=...<br/>OTEL_EXPORTER_OTLP_HEADERS=..."]
    end

    subgraph DaemonSets ["Cluster Workloads"]
        DKDaemonSet["DataKit DaemonSet<br/>Hot-reload / Read Secret"]
    end

    CLI --> PlaybookLogic
    PlaybookLogic -->|"Ansible Vault Module"| K8sSecretTarget
    GitPR --> ESOEngine
    ESOEngine -->|"Auto Reconcile (5m)"| K8sSecretTarget
    EnvVar --> GCPSecret --> DKDaemonSet
    K8sSecretTarget --> DKDaemonSet
```

### 1. Ansible Playbook Dynamic Routing Standard

In `ai-workspace-infra/playbooks` under `roles/k8s_helm/datakit/defaults/main.yml`:

```yaml
# Domain category namespace: pinned to observability
datakit_vault_category: "observability"

# Default edition routing: PROD -> hk-commercial; non-prod (dev/sit) -> bj-free
datakit_edition: "{{ 'hk-commercial' if (target_env | default('dev')) == 'prod' else 'bj-free' }}"

# Mapped Vault KV v2 path: observability/datakit/{edition}
datakit_vault_path: "{{ datakit_vault_category }}/datakit/{{ datakit_edition }}"
```

- **Standard execution**:
  - `ansible-playbook -i inventories/sit datakit.yml` automatically reads `kv/data/observability/datakit/bj-free`;
  - `ansible-playbook -i inventories/prod datakit.yml` automatically reads `kv/data/observability/datakit/hk-commercial`.
- **One-command switch & cross-edition testing**:  
  Override the edition directly from the CLI without modifying core playbook tasks:
  ```bash
  # Temporarily attach SIT cluster to Hong Kong Commercial for APM validation
  ansible-playbook -i inventories/sit datakit.yml -e datakit_edition=hk-commercial

  # Quickly fail back production cluster to Beijing Free during an upstream outage
  ansible-playbook -i inventories/prod datakit.yml -e datakit_edition=bj-free
  ```
- **Automated contract test**: Pre-built assertions in `tests/test_datakit_helm_role_contract.py`:
  ```python
  def test_datakit_edition_resolution():
      # SIT / Dev resolves to observability/datakit/bj-free
      assert resolve_vault_path(env="sit") == "observability/datakit/bj-free"
      # PROD resolves to observability/datakit/hk-commercial
      assert resolve_vault_path(env="prod") == "observability/datakit/hk-commercial"
      # Explicit CLI override takes precedence
      assert resolve_vault_path(env="sit", override="hk-commercial") == "observability/datakit/hk-commercial"
  ```

### 2. FluxCD GitOps Declarative Hot-Switch Standard

In each cluster's GitOps manifest (e.g., `services/prod-k3s-v6/observability-prod/datakit-vault-secret.yaml`), define mappings through External Secrets Operator (ESO):

```yaml
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: datakit-dataway-secret
  namespace: observability-prod
spec:
  refreshInterval: 5m
  secretStoreRef:
    kind: SecretStore
    name: datakit-dataway-reader
  target:
    name: datakit-dataway-secret
    creationPolicy: Owner
    deletionPolicy: Retain
  data:
  - secretKey: ENV_DATAWAY
    remoteRef:
      key: observability/datakit/hk-commercial       # <--- Primary switch: observability/datakit/bj-free <-> observability/datakit/hk-commercial
      property: DATAWAY_URL
  - secretKey: OTEL_EXPORTER_OTLP_HEADERS
    remoteRef:
      key: observability/datakit/hk-commercial
      property: OTEL_EXPORTER_OTLP_HEADERS
  - secretKey: OTEL_EXPORTER_OTLP_ENDPOINT
    remoteRef:
      key: observability/datakit/hk-commercial
      property: OTEL_EXPORTER_OTLP_ENDPOINT
```

- **Non-disruptive hot-switch flow**:
  1. Engineer opens a GitOps PR updating `remoteRef.key` to the target edition path;
  2. After merge to `main`, Flux reconciles the change automatically;
  3. ESO SecretStore updates `datakit-dataway-secret` in-place within 5 minutes;
  4. DataKit detects refreshed credentials and re-establishes the DataWay TLS connection — **zero downtime, no manual Pod restart required**.

---

## 4. DataKit Cluster Collection Topology & Core Scrape Targets

Validated on `sit-k3s-v6` (`172.237.9.58`) and `prod-k3s-v6` (`172.237.24.232`), the DataKit DaemonSet uses its embedded `prom` input plugin to scrape the cluster's core metric endpoints.

### 1. Core Scrape Target Configuration Matrix

To preserve Prometheus-compatible metric names in Guance Cloud, always set `keep_exist_metric_name = true`:

| Target System | Internal Endpoint | Plugin | Measurement | Interval | Observed Samples / Cycle | Representative Metrics |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Caddy Ingress** | `http://caddy-ingress-caddy.ingress-prod:80/metrics` | `prom` | `caddy` | 15s | **~484 pts** | `caddy_http_requests_total`, `caddy_http_request_duration_seconds` |
| **PostgreSQL** | `http://postgresql-postgresql-exporter.postgresql-prod:9187/metrics` | `prom` | `postgresql` | 15s | **~2,822 pts** | `pg_stat_database_xact_commit`, `pg_stat_database_numbackends` |
| **Kube-State-Metrics** | `http://observability-agent-state.observability-prod:8080/metrics` | `prom` | `kube-state-metrics`| 15s | **~2,380 pts** | `kube_pod_status_phase`, `kube_node_status_condition` (`job="kube-state-metrics"`) |
| **Node-Exporter** | `http://observability-agent.observability-prod:9100/metrics` | `prom` | `node-exporter` | 15s | **~1,715 pts** | `node_cpu_seconds_total`, `node_memory_MemAvailable_bytes` (`job="node-exporter"`) |
| **cAdvisor (container hardware)** | `https://127.0.0.1:10250/metrics/cadvisor` | `prom` | `cadvisor` | 15s | **~7,250 pts** | `container_cpu_usage_seconds_total`, `container_memory_working_set_bytes` (`job="cadvisor"`) |
| **Kubelet (volumes/runtime)** | `https://127.0.0.1:10250/metrics` | `prom` | `kubelet` | 15s | **~850 pts** | `kubelet_volume_stats_used_bytes`, `kubelet_volume_stats_available_bytes` (`job="kubelet"`) |
| **CRI Container Objects** | `unix:///var/run/k3s/containerd/containerd.sock` | `container` | `kubelet_pod` (object) | 60s | All Pod objects | Container startup state, host CPU/memory overhead |

> **Observed production throughput**: On `prod-k3s-v6`, a single DataKit node stably scrapes and uploads **7,401 metric points** per 15-second cycle while consuming under 0.15 CPU cores and roughly 180 MB RAM.

### 2. Quota Protection & Blowout Guardrails

Under the free tier (`bj-free`) and tight quota budgets, enforce two mandatory safeguards to prevent `kodo.beyondDataUsage` throttling:
1. **Disable high-cardinality process scraping**: Never enable `host_processes` in `default_enabled_inputs`, as short-lived processes on multi-container nodes instantly emit tens of thousands of series;
2. **Read-only container socket mount**: Mount the K3s containerd socket strictly read-only into the DataKit DaemonSet:
   ```yaml
   volumeMounts:
   - name: containerd-sock
     mountPath: /var/run/k3s/containerd/containerd.sock
     readOnly: true
   ```

---

## 5. OpenTelemetry Data Gateway Integration Standard

For cross-cloud Serverless workloads (e.g., GCP Cloud Run) and distributed clients, DataKit acts as the local or edge OpenTelemetry data gateway.

### 1. Protocol Channels & Ports

| Protocol | Port | Payload Format | Notes & Guidance |
| :--- | :--- | :--- | :--- |
| **OTLP / gRPC** | `:4317` | Protobuf | **Recommended default.** Highest performance with full-duplex streaming and persistent connections. |
| **OTLP / HTTP** | `:4318` | `application/x-protobuf` | For short-lived Serverless containers unable to hold persistent gRPC connections. *(Note: DataKit HTTP supports protobuf only, not raw JSON.)* |
| **DataWay HTTP** | `:9528` | Native DataWay API | Local DataKit ingestion proxy endpoint. |

### 2. OTel Header Authentication Standard

Applications or Collectors forwarding traces upstream must attach the Vault-injected authentication header:

```http
OTEL_EXPORTER_OTLP_HEADERS="X-Token=<OTEL_TOKEN>,To-Headless=true"
```

- **`X-Token`**: Workspace-specific OpenTelemetry token (validated strictly against `OTEL_TOKEN` in Vault);
- **`To-Headless=true`**: Signals upstream gateways to accept headless/passthrough writes, avoiding complex preflight negotiation and cutting latency.

---

## 6. Guance Cloud Dashboards & Asset Lifecycle

### 1. Dedicated Dashboard Directory & Desktop Deliverables

All Guance Cloud dashboard templates are version-controlled under `dashboards/guance-cloud/` in `ai-workspace-infra/playbooks`, with matching JSON deliverables exported for operator workstations:

| Dashboard Name | Repository Source Path | Desktop Deliverable Path | Guance Measurement |
| :--- | :--- | :--- | :--- |
| **Caddy Ingress Overview** | `dashboards/guance-cloud/caddy-dashboard.json` | `/Users/shenlan/Desktop/caddy-dashboard.json` | `caddy` |
| **Kubernetes StarsL Global Overview** | `dashboards/guance-cloud/starsl-k8s-dashboard.json` | `/Users/shenlan/Desktop/starsl-k8s-dashboard.json` | `kube-state-metrics`, `node-exporter`, `cadvisor`, `kubelet` |
| **PostgreSQL Unified Database Overview** | `dashboards/guance-cloud/postgres-unified-overview.json` | `/Users/shenlan/Desktop/postgres-unified-overview.json` | `postgresql` |

### 2. Dashboard Metadata Annotation Standard

Every exported and tracked dashboard JSON must include a standard `description` field stating project ownership and read-only constraints:

```json
{
  "dashboard": {
    "title": "Caddy Ingress 综合监控 (Guance Cloud)",
    "description": "专属于 dashboards/guance-cloud/ 目录的观测云 Caddy 监控面板，源自 playbooks 仓库统一纳管",
    "tags": ["caddy", "ingress", "guance-cloud"]
  }
}
```

### 3. K8S Dashboard Dynamic Variables & Grouped Table Rendering Baseline

When rendering Kubernetes dashboards in the Guance Cloud SaaS console, enforce these rendering and aggregation standards:

1. **Static group and chart titles (avoid raw `#{Var}` placeholders)**:  
   When users select `*` (wildcard default) in global console filters, template interpolations like `【#{Node}】`, `【#{Pod}】`, `【#{Container}】`, or `#{NameSpace}：` fail to evaluate and leak literally into the UI. Fix group names to clean business semantics (`Node Resource Overview`, `Pod Resource Overview`, `Microservice (Container) Resource Overview`) and simplify chart titles accordingly.

2. **Strict PromQL grouping consistency for grouped tables**:  
   When a table component uses `toGroupColumn` to join multiple metrics, every participating query (CPU usage, memory WSS/RSS, restarts, uptime, network throughput, etc.) must end with the exact same grouping labels: `by (container, pod, node, namespace)`. Where native labels diverge from cAdvisor (e.g., `kube_pod_container_status_restarts_total` or `time() - kube_pod_created`), enrich node labels via `* on(pod, namespace) group_left(node) kube_pod_info` and wrap with `sum(...) by (...)` to prevent rows from collapsing to dashes `-`.

3. **`mainMeasurementQueryCode` selection**:  
   Never assign a ratio formula depending on resource limits (e.g., `CPU%` = CPU used / CPU limit) as `mainMeasurementQueryCode`; otherwise Pods lacking `resources.limits` vanish from the row index. Always pick a metric with 100% live series coverage (e.g., Query Q `container_cpu_usage_seconds_total` cores used) as the row driver.

4. **Decouple chart type from time axis**:  
   Explicitly set `chartType: "table"` on grouped tables and remove redundant `stackType: "time"` so the time axis never overrides the grouping columns with spurious timestamps in column one.

---

## 7. Three-Role Separation & Operational Security Baseline

To safeguard multi-cloud observability infrastructure, apply three-role separation end to end:

```mermaid
flowchart TD
    subgraph ThreePowers ["Three-Role Operational Model"]
        RootUser["root (Bootstrap / Low-Level Init)<br/>Mounts kernel/CRI sockets & sets up connectivity"]
        OperatorUser["operator (Routine Delivery & Orchestration)<br/>Opens GitOps PRs, runs idempotent Playbooks"]
        AuditorUser["auditor (Security & Read-Only Audit)<br/>Strict read-only RBAC [get, list, watch]"]
    end

    subgraph SecurityBoundary ["Security Audit Baseline"]
        NoSecretOnDisk["No secrets on disk (In-Memory Only)"]
        NoSecretInGit["Never commit secrets to Git"]
        MaskedOutput["Terminal receipts show redacted digests only (SHA256 / mask)"]
    end

    RootUser --> SecurityBoundary
    OperatorUser --> SecurityBoundary
    AuditorUser --> SecurityBoundary
```

1. **Restricted auditor verification**: Run `kubectl auth can-i --list` as `auditor@172.237.24.232` to verify zero `create/update/delete` privileges in the workspace, guaranteeing **zero destructive capability** for third-party audits.
2. **Credential red lines**:
   - Never commit real tokens to Git (always inject dynamically via ExternalSecret / Vault);
   - Never print full `DATAWAY_URL` or `OTEL_TOKEN` values in CI/CD logs;
   - Print only hashes or masked prefixes during deployment checks (e.g., `tkn_fffcb8...`).

---

## 8. Summary & Next Steps

This whitepaper standardizes the dual-track operation of authoritative self-hosted VictoriaMetrics alongside Guance Cloud SaaS by:
1. **Consolidating Vault KV paths to `bj-free` and `hk-commercial`**, eliminating redundant tokens and non-secret configuration sprawl;
2. **Exposing dynamic one-command switching in Playbooks and GitOps**, delivering resilient failover and smooth upgrades across hybrid clouds;
3. **Locking down the core Prometheus scrape targets (Caddy, PostgreSQL, KSM, Node)** for seamless mapping between heterogeneous metric sets and standard dashboards.
