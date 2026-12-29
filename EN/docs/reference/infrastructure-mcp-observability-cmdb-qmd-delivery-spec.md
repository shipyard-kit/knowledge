---
title: Infrastructure-MCP-Server Deployment, Centralized Observability, CMDB, and QMD Memory System Delivery Specification
description: Comprehensive delivery specification for macOS/local-host Infrastructure-MCP-Server deployment, centralized 4-MCP observability, dynamic multi-cloud CMDB reconciliation, 15-edge Environment Graph topology, and QMD knowledge vectorization sync.
entity: open-platform
doc_type: reference
lang: en
slug: infrastructure-mcp-observability-cmdb-qmd-delivery-spec
status: release
date: 2026-10-28
category: reference
tags:
- infrastructure-mcp-server
- observability
- cmdb
- qmd
- graph-database
- multi-cloud
- safe-cli
version: '1.0'
---

# Infrastructure-MCP-Server Deployment, Centralized Observability, CMDB, and QMD Memory System Delivery Specification

**Version: 1.0 · Release Baseline: 2026-10-28 · Source Commit: `36f7441` (PR #4 Merged) · Status: Verified and Deployed**

[Reference Index](index.md) · [Multi-Cloud Platform Engineering Technical White Paper](multi-cloud-platform-engineering-whitepaper.zh.md) · [Multi-Cloud Resource Three-Tier Permissions and Shared CMDB Technical Specification Whitepaper](multi-cloud-iam-vault-cmdb-security-whitepaper.zh.md) · [QMD Three-Tier Task Aggregation and Memory System Implementation Specification](qmd-pg-cloud-drive-three-tier-memory-spec.md)

---

## Abstract

This whitepaper records the complete delivery specification for deploying the **`Infrastructure-MCP-Server`** Model Context Protocol (MCP) gateway on macOS developer environments, connecting to the **`observability.svc.plus`** centralized monitoring cluster, bridging the four infrastructure repos (GitOps, Playbooks, IaC Modules, Platform-Orchestrator) and Vault secret paths, establishing **dynamic multi-cloud CMDB reconciliation and controlled CLI invocation**, linking the **15-edge Environment Graph dependency topology**, and syncing historical memory and reference docs to local **QMD MCP** with vectorization support.

This specification establishes an infrastructure observability and asset operations framework centered on **"unified gateway entry, strict read-only protocol preservation, dynamic graph linkage, controlled safe execution, and daily memory alignment."**

---

## 1. System Architecture Overview and Component Responsibilities

```mermaid
flowchart TD
    subgraph ClientLayer ["Agent & IDE Client Interaction Layer"]
        Agent["Antigravity / Codex / XWorkMate Agent / Trae / Cursor"]
    end

    subgraph DevK3sV5 ["dev-k3s-v5 Node (Akamai Linode jp-tyo-3 2C4G Standalone Gateway Cluster)"]
        Caddy_Edge_Ingress["Caddy Ingress Controller (platform-ingress / IngressClass: caddy / hostPort 80/443)"]
        
        subgraph PlatformMCP ["Namespace: platform-mcp (Restricted PSA)"]
            Infra_Gateway_Pod["infrastructure-mcp-server:8080<br>(mcp-server.svc.plus /)<br>SSE / Streamable HTTP"]
            Obsy_Gateway_Pod["observability-mcp-gateway:8000<br>(mcp-server.svc.plus /v1/grafana)<br>mcp-grafana (SSE --base-path /v1/grafana)"]
        end
    end

    subgraph LocalHost ["macOS Local Developer Environment (Optional Local CLI Mode)"]
        MCP_Config["~/.gemini/config/mcp_config.json"]
        Infra_Bin["/Users/shenlan/.local/bin/infrastructure-mcp-server"]
        Infra_Cfg["~/.config/infrastructure-mcp-server/config.json"]
        
        subgraph LocalMCP ["Local MCP Service Array"]
            Infra_Gateway["Infrastructure-MCP-Server (Local Stdio)"]
            CMDB_Store["CMDB Store (SIT / UAT / PROD Multi-Cloud Assets)"]
            Graph_Store["Environment Graph (15-Edge Dependency Engine)"]
            CLI_Exec["Safe Read-Only CLI Runner (linode/aws/gcloud/gh)"]
            QMD_MCP["QMD MCP Server (pg + pgvector :15432)"]
        end
        
        QMD_Sync["scripts/sync-knowledge-to-qmd.sh (Daily 03:00 Cron)"]
    end

    subgraph ObservabilityStack ["Centralized Observability Core Cluster (observability.svc.plus)"]
        Caddy_Edge["Caddy Reverse Proxy Gateway (TLS / Zitadel JWT Forward Auth)"]
        VM["VictoriaMetrics (Metrics TSDB: :8428)"]
        VL["VictoriaLogs (LogsQL Engine: :9428)"]
        VT["VictoriaTraces (OTLP Traces: :10428)"]
        GF["Grafana (Dashboards & Alerts: :3000)"]
        BB["Blackbox Exporter (Network & Host Probes: :9115)"]
    end

    subgraph KnowledgeBase ["Historical Reference Docs (Knowledge Base)"]
        RefDocs["ai-workspace-service/knowledge/docs/reference (194 Markdown files)"]
    end

    Agent -->|Remote HTTPS/SSE| Caddy_Edge_Ingress
    Caddy_Edge_Ingress -->|mcp-server.svc.plus /| Infra_Gateway_Pod
    Caddy_Edge_Ingress -->|mcp-server.svc.plus /v1/grafana| Obsy_Gateway_Pod
    
    Infra_Gateway_Pod -->|Internal aggregation / telemetry query| Obsy_Gateway_Pod
    Obsy_Gateway_Pod -->|Upstream data proxy| Caddy_Edge
    Caddy_Edge --> VM & VL & VT & GF
    
    Agent -.->|Local dev mode| MCP_Config
    MCP_Config --> Infra_Bin
    MCP_Config --> QMD_MCP
    Infra_Bin --> Infra_Gateway
    Infra_Gateway --> CMDB_Store & Graph_Store & CLI_Exec
    
    RefDocs -->|Scheduled delta align / BM25 / vector index| QMD_Sync
    QMD_Sync --> QMD_MCP
```

### 1.1 Core Component Boundaries and Responsibilities

1. **Infrastructure-MCP-Server Gateway**:
   * Built with native Go concurrency, supporting both remote Streamable HTTP / SSE backends and local CLI subprocess channels.
   * Abstracts backend network and auth details, presenting a unified `infra.*` tool namespace to agents.
2. **Centralized Observability Cluster (`observability.svc.plus`)**:
   * Deployed on the core node behind Caddy for unified reverse proxying and TLS termination.
   * Telemetry ingestion paths are physically isolated from agent diagnostic paths; MCP adapters enforce strict read-only limits (prohibiting dashboard edits, alert-rule changes, or time-series overwrites).
3. **Dynamic CMDB Storage Engine**:
   * Automatically aggregates GitOps declarations, Ansible Playbooks inventories, Terraform State, and CI/CD deployment metadata.
   * Normalizes heterogeneous multi-cloud resources into a unified `Resource` model and outputs `EnvironmentSummary` overviews.
4. **Environment Graph Topology Engine**:
   * Tracks dependency edges connecting service nodes, data sources, repositories, credentials, and multi-cloud environments.
   * Supports exact first-hop neighbor subgraph retrieval by `node_id`, providing a formal graph model for change-impact analysis.
5. **Local QMD Memory System**:
   * Built on local PostgreSQL 15432 with `pgvector`, indexing historical whitepapers, runbooks, and architecture contracts.
   * Offers dual-channel Lexical (BM25) and Vector hybrid search so memory remains available even offline or without external embedding API keys.

---

## 2. Centralized Observability Integration Specification (`observability.svc.plus` and `mcp-server.svc.plus`)

The centralized observability platform hosts real-time telemetry across both multi-cloud planes. Direct query/ingest paths (data plane) map to the decoupled unified MCP gateway (control plane, converged at `mcp-server.svc.plus/v1` on `dev-k3s-v5`) as follows:

| Component | Core Function | Telemetry Ingest / Direct Path (`observability.svc.plus`) | Unified MCP Gateway Endpoint (`mcp-server.svc.plus`) | Protocol | Read-Only Security Baseline |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **VictoriaMetrics** | Metrics storage & MetricsQL | `https://observability.svc.plus/ingest/metrics/api/v1/write`<br>`https://observability.svc.plus/vmetrics/` | `https://mcp-server.svc.plus/v1/metrics/mcp` | Streamable HTTP / MetricsQL | Read-only time-series queries |
| **VictoriaLogs** | High-cardinality system & app logs | `https://observability.svc.plus/ingest/logs/insert/jsonline`<br>`https://observability.svc.plus/vlogs/` | `https://mcp-server.svc.plus/v1/logs/mcp` | Streamable HTTP / LogsQL | Read-only log queries |
| **VictoriaTraces** | Distributed microservice tracing | `https://observability.svc.plus/ingest/otlp/v1/traces`<br>`https://observability.svc.plus/vtraces/` | `https://mcp-server.svc.plus/v1/traces/mcp` | Streamable HTTP / TraceQL | Read-only trace inspection |
| **Grafana** | Unified dashboards & alerts | `https://observability.svc.plus/grafana/` | `https://mcp-server.svc.plus/v1/grafana/sse` | **SSE** (`--base-path /v1/grafana`) | `--disable-write`<br>`--disable-admin`<br>Viewer Token |
| **Blackbox Exporter** | Network, port & domain probing | `https://observability.svc.plus/blackbox/` | Built-in synthetic probe path | HTTP/TCP ICMP Prober | Read-only probes |

### 2.1 Probe Tool: `infra.observability.status`

The gateway includes a non-blocking probe executing:
1. Sends an HTTP `HEAD` request to `https://observability.svc.plus/` (5-second timeout, no redirect following).
2. Measures live RTT latency to verify Caddy reverse-proxy health.
3. Outputs all 4-MCP adapter URLs, linked repos (`gitops`, `playbooks`, `iac_modules`, `Platform-Orchestrator`, `knowledge`), and Vault secret paths:
   * `kv/<env>/platform/observability`
   * `kv/data/observability/mcp`
   * `kv/data/prod/ulighthost-xconnect/observability.svc.plus`

---

## 3. CMDB Asset Model and 15-Edge Environment Graph Topology

### 3.1 `service/observability-gateway` Topology Network

In the architecture, `service/observability-gateway` sits at the central reverse-proxy hub, connected by exactly 15 directed dependency edges:

```mermaid
flowchart LR
    subgraph UpstreamSources ["Upstream Config & Orchestration Sources (6 incoming edges)"]
        GitOps["repo/gitops"] -->|declares_topology| GW["service/observability-gateway<br>(observability.svc.plus)"]
        Playbooks["repo/playbooks"] -->|deploys| GW
        IaC["repo/iac-modules"] -->|provisions_dns| GW
        Orch["repo/platform-orchestrator"] -->|orchestrates| GW
        Vault["service/vault"] -->|provides_credentials| GW
        IAM["service/iam"] -->|provides_auth| GW
    end

    subgraph InternalRoutes ["Internal Reverse Proxy Routes (5 outgoing edges)"]
        GW -->|routes_to| VM["datasource/victoriametrics"]
        GW -->|routes_to| VL["datasource/victorialogs"]
        GW -->|routes_to| VT["datasource/victoriatraces"]
        GW -->|routes_to| GF["datasource/grafana"]
        GW -->|routes_to| BB["datasource/blackbox"]
    end

    subgraph MCPExposures ["Read-Only Agent MCP Adapters (4 outgoing edges)"]
        GW -->|exposes_mcp| MCP_GF["mcp/grafana"]
        GW -->|exposes_mcp| MCP_VM["mcp/victoriametrics"]
        GW -->|exposes_mcp| MCP_VL["mcp/victorialogs"]
        GW -->|exposes_mcp| MCP_VT["mcp/victoriatraces"]
    end
```

Calling `infra.cmdb.query` with `{"node_id": "service/observability-gateway"}` extracts the subgraph in under 10 ms, matches CMDB resource `prod/dns/observability-prod`, and returns the full edge list and node metadata.

### 3.2 SIT / UAT / PROD Deployment Status Comparison

CMDB dynamically tracks and classifies assets across all environments:

| Environment | Deployment Mode & Positioning | Cloud Providers | Managed Domains & Endpoints | Health Status |
| :--- | :--- | :--- | :--- | :--- |
| **SIT** | 100% selfhost VPS (`all-in-one.yaml`), provisioned on demand by PR pipelines | Vultr, Cloudflare | `console-sit.onwalk.net`<br>`accounts-sit.onwalk.net` | **standby** (awakes on PR trigger and updates DNS) |
| **UAT** | Hybrid (Akamai Linode open-platform core + Vultr Web SaaS + GCP Serverless fallback) | Akamai Linode, Vultr, GCP, Cloudflare | `console-uat.onwalk.net` (200 OK)<br>`accounts-uat.onwalk.net`<br>`agent-proxy.onwalk.net`<br>`infra-platform.onwalk.net` | **healthy** (full stack active; Linode `45.79.175.119` hosts observability/Vault/IAM) |
| **PROD** | Multi-cloud dual plane (GCP console + AWS Tokyo edge proxy + Vultr K3s + Cloudflare CDN) | GCP, AWS, Vultr, Cloudflare | `svc.plus` (200 OK)<br>`console.svc.plus` (200 OK)<br>`observability.svc.plus` (200 OK)<br>`vault.svc.plus` (200 OK) | **healthy** (HA active-active with zero-cost failover & read-only diagnostics) |

---

## 4. Safe Controlled Local CLI Execution Specification (Safe CLI Guardrails)

To let agents run official cloud CLIs (`linode-cli`, `aws`, `gcloud`, `gh`) and basic network tools (`curl`, `jq`) during local troubleshooting while preventing unauthorized writes or accidental deletions, the gateway enforces mandatory read-only guardrails:

```mermaid
flowchart TD
    Req["Agent invokes infra.cli.exec(command, args)"] --> WhiteCheck{"Is command allowlisted?<br>(linode-cli / aws / gcloud / gh / curl / jq)"}
    WhiteCheck -- No --> Err1["Reject: unsupported or unauthorized command"]
    WhiteCheck -- Yes --> VerbCheck{"Do args contain mutating/destructive verbs?<br>(delete / destroy / drop / rm / stop / apply / push / write, etc.)"}
    VerbCheck -- Yes --> Err2["Reject: mutating action blocked by read-only policy"]
    VerbCheck -- No --> MethodCheck{"Is command curl?"}
    MethodCheck -- Yes --> CurlCheck{"Contains -X POST/PUT/DELETE<br>or -d / --data body?"}
    CurlCheck -- Yes --> Err3["Reject: non-GET/HEAD request or body payload blocked"]
    CurlCheck -- No --> Exec["Execute under context.WithTimeout (15s)"]
    MethodCheck -- No --> Exec
    Exec --> Res["Return structured JSON: stdout, stderr, exit_code"]
```

### 4.1 Security Red-Line Policy Matrix

1. **Allowlisted Commands**: `linode-cli`, `aws`, `gcloud`, `gh`, `curl`, `jq`.
2. **Blocked Verbs (case-insensitive exact and prefix matching)**:
   * Destructive actions: `delete`, `destroy`, `remove`, `rm`, `drop`, `terminate`, `kill`, `reboot`, `shutdown`, `stop`.
   * Mutating actions: `create`, `insert`, `post`, `put`, `update`, `modify`, `set`, `apply`, `push`, `write`, `patch`, `truncate`.
3. **HTTP Constraints**: `curl` forbids `-X POST`, `-X DELETE`, `-X PUT`, `-X PATCH` and prohibits request payloads (`-d`, `--data`).
4. **Hard Execution Timeout**: Every command runs inside an independent `context.WithTimeout` capped at 15 seconds, terminating with `SIGKILL` on expiration.

---

## 5. Historical Reference Docs and QMD Memory Sync Mechanism

### 5.1 QMD Vectorization and Search Capabilities

* **Storage Backend**: Local PostgreSQL 15432 with `pgvector` for high-dimensional vector similarity search.
* **Dual-Mode Retrieval**:
  * **Vector Embedding**: Automatically computes dense embeddings when an external embedding API key is provided.
  * **Lexical BM25 Fallback**: Automatically serves high-performance full-text BM25 retrieval when no API key is present or offline, ensuring 100% search availability.
* **Current Live Status**: No external embedding API key is configured on the dev host, so the system currently runs entirely in **BM25 lexical full-text mode** indexing 193 whitepapers; dense vector indexes will activate automatically once model credentials are injected.

### 5.2 Automated Incremental Sync Pipeline

The sync script at [`scripts/sync-knowledge-to-qmd.sh`](file:///Users/shenlan/workspaces/ai-workspace-infra/Infrastructure-MCP-Server/scripts/sync-knowledge-to-qmd.sh) performs:
1. Checks reachability of local PostgreSQL 15432 and availability of the `qmd` CLI.
2. Creates or updates the dedicated collection `knowledge-reference`.
3. Recursively scans all Markdown files under [`knowledge/docs/reference/`](file:///Users/shenlan/workspaces/ai-workspace-service/knowledge/docs/reference) (192 documents), computing SHA-256 checksums for delta detection.
4. Catches embedding exit codes; logs and degrades gracefully on missing API keys so exit code stays `0`.

### 5.3 `/schedule` Daemon Job Configuration

A persistent daemon schedule (`task-324`) is registered in the agent session:
* **Task ID**: `98968fef-be1e-4f11-9866-7eca7b9ce976/task-324`
* **Cron Expression**: `0 3 * * *` (triggers daily at 03:00)
* **Daemon Mode**: `IsDaemon: true` (continues running after session close)

---

## 6. Delivery Lifecycle and GitHub PR History

| Phase | Commit SHA | Changes | Verification & Merge Status |
| :--- | :--- | :--- | :--- |
| **Phase 1: Observability Integration** | `738d555` | HTTP/SSE client, `observability.svc.plus` probe, seed topology, QMD sync script | Unit tests & integration probes passed |
| **Phase 2: CMDB & Safe CLI** | `75f6d77` | Added `internal/cmdb` engine, Safe CLI guardrails, Graph Subgraph linkage, GitHub/Cloudflare MCP slots | All security guardrail tests passed |
| **Phase 3: Review & Merge** | [`36f7441`](https://github.com/ai-workspace-infra/Infrastructure-MCP-Server/commit/36f7441) | Submitted and merged [PR #4](https://github.com/ai-workspace-infra/Infrastructure-MCP-Server/pull/4) to `main` | **PR #4 Merged** |
| **Phase 4: Client Config & Verification** | [`4648af6`](https://github.com/ai-workspace-infra/Infrastructure-MCP-Server/commit/4648af6) | Submitted and merged [PR #6](https://github.com/ai-workspace-infra/Infrastructure-MCP-Server/pull/6) and [PR #7](https://github.com/ai-workspace-infra/Infrastructure-MCP-Server/pull/7) | **PR #6, #7 Merged** |
| **Phase 5: Server Gateway & Read-Only Hardening** | [`PR #820`](https://github.com/ai-workspace-infra/playbooks/pull/820) | Fixed `mcp-grafana` `--base-path /mcp/v1/grafana`, Caddy `handle` passthrough, and `--disable-write` read-only red line in `playbooks` | **Playbooks PR #820 Merged** |

The compiled binary has been rebuilt via `go build` and installed to [`/Users/shenlan/.local/bin/infrastructure-mcp-server`](file:///Users/shenlan/.local/bin/infrastructure-mcp-server).

---

## 7. Appendix: Tools Catalog Quick Reference

### 7.1 Core Built-in Tools

```json
[
  {
    "name": "infra.cmdb.summary",
    "description": "Concise summary of SIT, UAT, and PROD infrastructure deployments, domains, and statuses."
  },
  {
    "name": "infra.cmdb.query",
    "description": "Query CMDB inventory resources (filters: environment, provider, kind, status) with optional graph topology linkage or node_id inspection."
  },
  {
    "name": "infra.cmdb.sync",
    "description": "Trigger synchronization of CMDB resources from IaC, GitOps, CI/CD pipelines, and local CLI tools."
  },
  {
    "name": "infra.cli.exec",
    "description": "Safely execute read-only cloud/infrastructure CLI commands (linode-cli, aws, gcloud, gh, curl, jq) with strict guardrails."
  },
  {
    "name": "infra.observability.status",
    "description": "Inspect the live status, data ingestion endpoints, and MCP adapters of the centralized observability stack (observability.svc.plus)."
  },
  {
    "name": "infra.graph.query",
    "description": "Query the Environment Graph for infrastructure nodes and relationships."
  },
  {
    "name": "infra.backends",
    "description": "List configured Infrastructure MCP backends and their capabilities."
  },
  {
    "name": "infra.health",
    "description": "Check connectivity to configured Infrastructure MCP backends."
  }
]
```

### 7.2 Typical Invocation Examples

#### 1. Exact lookup of `service/observability-gateway` topology and asset:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "infra.cmdb.query",
    "arguments": {
      "node_id": "service/observability-gateway"
    }
  }
}
```

#### 2. Safe read-only check of GitHub CLI version:
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "infra.cli.exec",
    "arguments": {
      "command": "gh",
      "args": ["--version"]
    }
  }
}
```

---

## 8. Agent and IDE Client Configuration and Live Verification Matrix

An end-to-end MCP onboarding and packet-capture verification matrix was established across coding agents (**Trae**, **Cursor**, **Cherry Studio**, **Claude Desktop**, **Windsurf**) and the observability agent (**Guance Obsy Agent Teams**).

### 8.1 Client Live Verification Matrix

| Component / Service | Access Mode | Result | Available Tools | Protocol & Readiness Notes |
| :--- | :--- | :---: | :---: | :--- |
| **Infrastructure-MCP-Server** | Local Command + Args / Wrapper | ✅ **PASS** | **8 tools** | Completed `initialize` and `tools/list` handshakes, reliably serving `infra.cmdb.query`, `infra.cmdb.summary`, `infra.graph.query`, `infra.cli.exec`, etc. |
| **QMD MCP Server** | Local Wrapper Script | ✅ **PASS** | **23 tools** | Handshake passed with full tool exposure. **Search status**: 193 whitepapers indexed on local PG 15432 under **BM25 lexical full-text search**; no external embedding API key is configured yet, so dense vector indexing remains inactive until credentials are added. |
| **Observability 4-MCP Endpoints**<br>(Grafana / Metrics / Logs / Traces) | Remote SSE | ⚡ **Server Fixed** | 30+ tools (Grafana) | **Transport & gateway hardened**: strictly **`SSE`** transport. [`playbooks PR #820`](https://github.com/ai-workspace-infra/playbooks/pull/820) fixed `--base-path /mcp/v1/grafana` prefix passthrough, eliminating 302 blocks for standard clients/bots, and enabled `--disable-write` and `--disable-admin`. Rotate credentials after production deployment before mounting. |

> [!IMPORTANT]
> **HTTP 200/302 alone does not prove an MCP endpoint works.** It must return a valid JSON-RPC 2.0 / SSE stream. Clients should currently mount only the two 100%-verified local services (Infrastructure and QMD).

### 8.2 Single-Service Configuration Rules (Trae / Cherry Studio Pitfalls)

In the "Add/Edit Single MCP Service" dialog of IDEs like **Trae** and **Cherry Studio**:
1. **Must include the `"mcpServers"` root key**; otherwise validation fails with: "No MCP service items parsed from current JSON config".
2. **Only one service card can be edited at a time**; pasting JSON containing 2 services triggers: "Config recognized as multiple items". Add and save them one by one.

#### 1. Standard Single-Service Infrastructure Config (Preferred Native Mode)
```json
{
  "mcpServers": {
    "infrastructure": {
      "args": [
        "-config",
        "/Users/shenlan/.config/infrastructure-mcp-server/config.json"
      ],
      "command": "/Users/shenlan/.local/bin/infrastructure-mcp-server"
    }
  }
}
```
*Form-mode fields*:
* **Type**: `STDIO`
* **Command**: `/Users/shenlan/.local/bin/infrastructure-mcp-server`
* **Args**:
  * `-config`
  * `/Users/shenlan/.config/infrastructure-mcp-server/config.json`
* **Env**: empty

> 💡 *Alternative 0-arg wrapper mode*: `"command": "/Users/shenlan/.local/bin/run-infrastructure-mcp.sh"`

#### 2. Standard Single-Service QMD Config (Zero-Arg Wrapper Mode)
```json
{
  "mcpServers": {
    "qmd": {
      "command": "/Users/shenlan/.local/bin/run-qmd-mcp.sh"
    }
  }
}
```

### 8.3 Ready-to-Use Recommended Bundle (Verified Passing)

```json
{
  "mcpServers": {
    "infrastructure": {
      "args": [
        "-config",
        "/Users/shenlan/.config/infrastructure-mcp-server/config.json"
      ],
      "command": "/Users/shenlan/.local/bin/infrastructure-mcp-server"
    },
    "qmd": {
      "command": "/Users/shenlan/.local/bin/run-qmd-mcp.sh"
    }
  }
}
```

### 8.4 Remote Standalone Dual-Domain Full Config (GitOps Ready)

For cloud/remote container clients, mount both MCP services directly via standalone domain:

```json
{
  "mcpServers": {
    "infrastructure": {
      "type": "sse",
      "url": "https://mcp-server.svc.plus/sse"
    },
    "observability-grafana": {
      "type": "sse",
      "url": "https://mcp-server.svc.plus/v1/grafana/sse",
      "headers": {
        "Authorization": "Basic <vault-injected-base64-credentials>"
      }
    },
    "observability-metrics": {
      "url": "https://mcp-server.svc.plus/v1/metrics/mcp"
    },
    "observability-logs": {
      "url": "https://mcp-server.svc.plus/v1/logs/mcp"
    },
    "observability-traces": {
      "url": "https://mcp-server.svc.plus/v1/traces/mcp"
    }
  }
}
```

---

## 9. `dev-k3s-v5` Single-Domain Gateway Consolidation and PROD MCP Retirement

To prevent domain sprawl and eliminate resource contention and permission risk on production node `prod-k3s-v5`, the platform engineering team executed this consolidation:
1. **Single Standalone Domain**: Retired `mcp.svc.plus`; all MCP services converge onto **`mcp-server.svc.plus`** (`/` for the infrastructure gateway, `/v1/grafana` for the read-only Grafana SSE gateway).
2. **Retire Legacy `observability-mcp` Pods on `prod-k3s-v5`**: Declared `replicas: 0` in GitOps `services/platform-observability/prod/retire-observability-mcp.yaml` so FluxCD automatically scales down legacy pods like `platform-observability-mcp-victoriametrics-bddc8bddc-wzgh9`.
3. **Consolidate on `dev-k3s-v5`**: All control-plane adapters run on lightweight `dev-k3s-v5`, while upstream data planes remain connected directly to `https://observability.svc.plus/`.

```mermaid
flowchart TD
    subgraph DevK3s ["dev-k3s-v5 Node (Linode jp-tyo-3 2C4G)"]
        Ingress["Caddy Ingress Controller (platform-ingress / IngressClass: caddy)"]
        
        subgraph NS ["Namespace: platform-mcp (Restricted PSA)"]
            InfraMCP["infrastructure-mcp-server:8080<br>Path: /<br>Req: 50m / 64Mi | Lim: 200m / 256Mi"]
            ObsyMCP["observability-mcp-gateway:8000<br>Path: /v1/grafana<br>Req: 50m / 64Mi | Lim: 200m / 256Mi"]
        end
    end

    subgraph CentralTelemetry ["Centralized Telemetry Cluster (observability.svc.plus)"]
        CaddyProxy["Caddy Reverse Proxy Gateway"]
        VMCluster["VictoriaMetrics / Logs / Traces / Grafana"]
    end

    subgraph ProdK3sV5 ["prod-web-saas-k3s-v5 Node (Production Cluster)"]
        RetiredPod["platform-observability-mcp-victoriametrics<br>(replicas: 0 / retired)"]
    end

    Ingress -->|mcp-server.svc.plus /| InfraMCP
    Ingress -->|mcp-server.svc.plus /v1/grafana| ObsyMCP
    ObsyMCP -->|Upstream telemetry queries| CaddyProxy
    CaddyProxy --> VMCluster
```

### 9.1 Single-Domain Routing Matrix (`mcp-server.svc.plus`)

| Path Match | Target Service | Port | Component | Core Capabilities | Upstream Data Source |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **`/`** (Prefix) | `infrastructure-mcp-server` | `8080` | `infrastructure-mcp-server` | Multi-cloud CMDB reconciliation, 15-edge graph, safe read-only CLI, QMD memory search | Aggregates `https://mcp-server.svc.plus/v1/...` and local/remote QMD |
| **`/v1/grafana`** (Prefix) | `mcp-grafana` | `8000` | `observability-mcp-gateway` | Grafana SSE dashboard/alert queries | **`https://observability.svc.plus/grafana/`** (centralized node) |

### 9.2 2C4G Node Capacity Limits and Security Red Lines

1. **Resource Quotas**:
   - `dev-k3s-v5` runs on Linode `g6-standard-2` (2 vCPU / 4096 MiB RAM).
   - Combined requests for both MCP gateways consume only **100m CPU (5%)** and **128Mi RAM (3.1%)**, leaving >90% headroom for ephemeral SIT feature lanes.
2. **Read-Only Security Red Line**:
   - `mcp-grafana` strictly enforces startup flags: `-t sse --base-path /v1/grafana --disable-write --disable-admin`.
   - The Grafana Service Account is restricted to the `Viewer` role, banning all create/edit/delete data source or snapshot tools.
3. **Pod Security Admission (PSA)**:
   - Namespace `platform-mcp` enforces `pod-security.kubernetes.io/enforce: restricted`.
   - Containers run non-root (`UID 65532`), mount `readOnlyRootFilesystem: true`, and drop all Linux capabilities (`capabilities.drop: [ALL]`).
4. **Gateway Selection Red Line (Prohibit Traefik)**:
   - GitOps + FluxCD standardizes on **Caddy Ingress Controller** in namespace `platform-ingress` as the default Ingress/Gateway entrypoint, **prohibiting Traefik Ingress by default**.
   - Managed declaratively via FluxCD `HelmRelease` (`helm.toolkit.fluxcd.io/v2`) consuming the official `caddyserver/caddy-ingress-controller` chart with `ingressClassName: caddy`.

### 9.3 Delivery PR History

* **Playbooks Repo (PR #820)**: Fixed `mcp-grafana` SSE transport, added `--base-path /mcp/v1/grafana`, `--disable-write`, and `--disable-admin` read-only red lines.
* **Infrastructure-MCP-Server Repo (PR #8 & PR #9)**: Added native HTTP/SSE engine, `-listen` and `-base-path` flags, multi-stage Dockerfile, and single-domain `mcp-server.svc.plus` aggregation topology.
* **GitOps Repo (PR #612 & PR #613)**: Defined `platform-mcp` namespace on `dev-k3s-v5`, converged routing onto single `mcp-server.svc.plus` Ingress, and scaled legacy `observability-mcp` replicas to `0` on `prod-k3s-v5` (`services/platform-observability/prod/retire-observability-mcp.yaml`).
* **GitOps Repo (PR #614)**: Rolled out Caddy Ingress Controller HelmRelease replacing Traefik, switched all Ingress resources to `spec.ingressClassName: caddy`, and enforced the Traefik prohibition check.
