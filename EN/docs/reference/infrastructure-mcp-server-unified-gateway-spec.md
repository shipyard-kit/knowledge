---
title: Infrastructure-MCP-Server (mcp.svc.plus) Unified Gateway and Multimodal Agent Onboarding Specification
description: Documents the implementation and delivery specification for Infrastructure-MCP-Server, the mcp.svc.plus unified gateway, four multimodal agent access modes, and the downstream 4-MCP observability suite.
entity: open-platform
doc_type: reference
lang: en
slug: infrastructure-mcp-server-unified-gateway-spec
status: release
date: 2026-11-10
category: reference
tags:
- infrastructure-mcp-server
- mcp-gateway
- observability
- ssh-mcp-server
- victoriametrics
- victorialogs
- victoriatraces
- grafana
- ai-agents
version: '1.0'
---

# Infrastructure-MCP-Server (mcp.svc.plus) Unified Gateway and Multimodal Agent Onboarding Specification

> **Release Baseline**: 2026-11-10 · **Source Status**: PR #12 (merged to `main`) · **GitOps Commit**: PR #863 (merged)  
> **Service Endpoint**: `https://mcp.svc.plus` · **Aggregation Hub**: Infrastructure MCP Server (including ssh-mcp-server)

---

## 1. Architecture Positioning and Design Goals

To enable multimodal AI agents (including Antigravity, Claude Code, Cursor, XWorkMate, and third-party automation agents) to safely, controllably, and uniformly invoke underlying multi-cloud infrastructure capabilities and end-to-end observability data, this design establishes a unified agent gateway centered on **`Infrastructure-MCP-Server`**.

```mermaid
flowchart TD
    subgraph Agents ["Multimodal AI Agent Fleet"]
        A1["Antigravity Pair-Programmer"]
        A2["Claude Code / Cursor"]
        A3["XWorkMate Autonomous Agents"]
        A4["Third-Party Ops/Release Agents"]
    end

    subgraph AccessModes ["Unified Access Contract (https://mcp.svc.plus)"]
        M1["Mode 1: Web REST API\n(/api/v1/tools, /api/v1/catalog)"]
        M2["Mode 2: MCP Tool Call\n(POST /api/v1/tools/call)"]
        M3["Mode 3: SSE Event Stream\n(/api/v1/events, /sse)"]
        M4["Mode 4: JSON-RPC 2.0 stdio\n(stdin / stdout / SSH)"]
    end

    subgraph Gateway ["Infrastructure MCP Server Aggregation Hub"]
        Auth["Auth & RBAC\n(Vault / API Key)"]
        Router["Tool & Route Dispatcher\n(17 Core Tools)"]
        Guard["Safe Read-Only Guardrail\n(Destructive Command Blocking)"]
    end

    subgraph SubServices ["Downstream Service Matrix & Observability Stack"]
        SSH["ssh-mcp-server\n(Controlled node probing & read-only checks)"]
        VM["mcp-victoriametrics\n(:8428 PromQL/MetricsQL)"]
        VL["mcp-victorialogs\n(:9428 LogsQL high-cardinality logs)"]
        VT["mcp-victoriatraces\n(:10428 Distributed tracing - optional)"]
        GF["mcp-grafana\n(:8000 Dashboards & alert channels)"]
        Blackbox["Blackbox Exporter\n(:9115 HTTP/TCP probes)"]
        CMDB["Shared CMDB & Graph\n(PostgreSQL / 15-edge dependency topology)"]
    end

    Agents --> AccessModes
    AccessModes --> Gateway
    Gateway --> SubServices
```

### Core Design Principles
1. **Unified Entrypoint and Secure Domain Binding**:
   - Official entry FQDN: `https://mcp.svc.plus` (deployed on the SIT-K3S-V6 host `172.237.9.58:443`);
   - The Traefik IngressRoute binds the authoritative Let's Encrypt wildcard certificate `shared-observability-tls` (`*.svc.plus, svc.plus`), providing native valid HTTPS/H2 access;
   - Legacy test domains remain preserved for compatibility: `mcp.sit.onwalk.net`, `mcp-sit.onwalk.net`, `mcp-sit.svc.plus`.
2. **Multi-Downstream Aggregation Without Overlap**:
   - Internally aggregates `ssh-mcp-server`, `mcp-grafana`, `mcp-victoriametrics`, `mcp-victorialogs`, and optionally `mcp-victoriatraces`;
   - Upstream agents only need to connect to one endpoint to invoke metrics, logs, traces, topology, and node diagnostics in a unified view.
3. **Read-Only Safety Guardrails and Controlled Invocation**:
   - Read-only or restricted commands are enforced by default, rejecting destructive operations (such as `rm -rf`, `drop table`, etc.);
   - Credentials are dynamically injected from Vault KV v2 (`kv/data/CICD/observability`) without persisting to disk or leaking.

---

## 2. Four Agent Access Mode Specifications

| Access Mode | Protocol | Endpoints | Use Cases and Agents |
| :--- | :--- | :--- | :--- |
| **Mode 1: Web REST API** | HTTPS GET/POST | `/api/v1/tools`<br>`/api/v1/catalog`<br>`/api/v1/flagger`<br>`/api/v1/gateway`<br>`/api/v1/cmdb`<br>`/api/v1/telemetry/*` | Rapid integration, monitoring dashboards, lightweight scripts, stateless HTTP clients |
| **Mode 2: MCP Tool Call** | HTTPS POST (JSON-RPC) | `POST /api/v1/tools/call` | Standard MCP clients, AI orchestration platforms natively compatible with MCP |
| **Mode 3: SSE Real-Time Event Stream** | Server-Sent Events | `/api/v1/events`<br>`/sse` | Progressive delivery monitoring, streaming Canary status notifications, alert feeds |
| **Mode 4: Standard stdio Pipe** | JSON-RPC 2.0 (stdin/stdout) | Local binary or `ssh root@observability.svc.plus ...` | Local IDE plugins (Cursor, Antigravity, VSCode) and direct terminal CLI mounting |

---

## 3. Inventory and Capability Matrix of 17 Core Tools

`Infrastructure-MCP-Server` provides 17 atomic tools covering gateways, routing, release gates, CMDB, topology graphs, and the three telemetry pillars:

| Tool Name | Core Function and Capability | Typical Output / Response |
| :--- | :--- | :--- |
| `infra.health` | Checks connectivity and health status of each backend (VM, VL, VT, Grafana, SSH) | `{"status": "healthy", "backends": [...]}` |
| `infra.backends` | Enumerates active underlying observability adapters and connection metadata | Supported list and driver protocols |
| `infra.observability.status` | Checks ingestion endpoints and auth status of the centralized monitoring cluster | Write status, time-series sample count, active scrape targets |
| `infra.metrics.query` | Executes PromQL / MetricsQL queries against time-series metrics | Time-series value sequences, aggregated results |
| `infra.logs.query` | Executes LogsQL queries against high-cardinality structured and unstructured logs | Log streams, timestamps, field filters |
| `infra.traces.query` | Retrieves distributed tracing spans (backed by VictoriaTraces) | TraceID, span durations, and dependency chains |
| `infra.cmdb.query` | Queries infrastructure assets, compute nodes, and microservice inventory | Asset metadata, IPs, specs, host clusters |
| `infra.cmdb.summary` | Retrieves macro statistics for multi-cloud, multi-environment assets (SIT / UAT / PROD) | Aggregate dashboard counts of nodes, services, and containers |
| `infra.cmdb.sync` | Triggers CMDB reconciliation from IaC, GitOps, and cloud platforms | Sync logs and change diffs |
| `infra.graph.query` | Queries Environment Graph subgraphs with 15 dependency edges | Node dependencies and call graph relationships |
| `infra.topology.query` | Queries multi-cluster (PROD-K3S-V6 / SIT-K3S-V6) service topology | Namespace service trees |
| `infra.gateway.query` | Queries gateway (Traefik / Caddy) routing rules and certificate mappings | Domain mappings, route weights, TLS certificate status |
| `infra.domains.query` | Lists full domain mappings, DNS resolution probes, and active port states | External domain matrix, resolved IPs |
| `infra.flagger.query` | Retrieves Flagger Canary rollout progress and metric gate evaluations | Traffic split weights, Canary status, Gate results |
| `infra.catalog.query` | Retrieves entries from the unified three-tier microservice API catalog and contracts | Service names, paths, invocation protocols |
| `infra.cli.exec` | Safely executes read-only cloud platform and infrastructure CLIs (enforced by anti-misoperation allowlist) | Safe stdout / stderr execution receipt |
| `ssh.exec` (ssh-mcp-server) | Performs read-only troubleshooting and status checks across agent nodes via controlled SSH | Live terminal response |

---

## 4. Verification, Acceptance, and Practical Invocation Guide

### 1. External HTTPS Access and Certificate Verification
```bash
curl -I https://mcp.svc.plus/healthz
# Expected: HTTP/2 200 OK, certificate subject *.svc.plus, issued by Let's Encrypt
```

### 2. Mode 1 Web REST API Verification
```bash
# List available tools
curl -s https://mcp.svc.plus/api/v1/tools | jq .

# Query centralized monitoring cluster status
curl -s https://mcp.svc.plus/api/v1/telemetry/status | jq .
```

### 3. Mode 2 Generic MCP Tool Call Verification
```bash
curl -s -X POST https://mcp.svc.plus/api/v1/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "infra.observability.status",
    "arguments": {}
  }' | jq .
```

### 4. Mode 3 SSE Real-Time Event Stream
```bash
curl -N https://mcp.svc.plus/api/v1/events?env=sit
```

### 5. Mode 4 Local/Remote stdio and SSH Mounting
Add the following to the Antigravity or Claude Desktop configuration file:
```json
{
  "mcpServers": {
    "infrastructure-gateway": {
      "command": "ssh",
      "args": [
        "root@observability.svc.plus",
        "kubectl -n platform-mcp-sit exec -i deploy/infrastructure-mcp-server -- /app/infrastructure-mcp-server --stdio"
      ]
    }
  }
}
```

---

## 5. Routine Maintenance and Incident Response Runbook

1. **Pod Health Check**:
   ```bash
   kubectl -n platform-mcp-sit get pods -l app=infrastructure-mcp-server
   kubectl -n platform-mcp-sit logs deploy/infrastructure-mcp-server --tail=100
   ```
2. **Downstream Data Source Troubleshooting**:
   If time-series metrics return empty results, verify connectivity to the VictoriaMetrics endpoint `http://victoria-metrics:8428` and the Ingest Auth password.
3. **Domain Certificate Rotation**:
   Certificates are renewed centrally by cert-manager into Secret `shared-observability-tls`, and Traefik hot-reloads automatically without restarting the service.
