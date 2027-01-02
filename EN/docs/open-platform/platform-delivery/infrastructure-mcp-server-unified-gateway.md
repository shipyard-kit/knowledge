---
title: Infrastructure-MCP-Server (mcp.svc.plus) Unified Entrypoint and Multimodal Agent Onboarding Plan
description: 'Release baseline: 2026-11-10 · Source status: PR #12 (merged to main) · GitOps commit: PR #863 (merged) · Service endpoint: https://mcp.svc.plus · Aggregation hub: Infrastructure MCP Server (including ssh-mcp-server)'
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - ai-agents
  - mcp
---

# Infrastructure-MCP-Server (mcp.svc.plus) Unified Entrypoint and Multimodal Agent Onboarding Plan

> **Release Baseline**: 2026-11-10 · **Source Status**: PR #12 (merged to `main`) · **GitOps Commit**: PR #863 (merged)  
> **Service Endpoint**: `https://mcp.svc.plus` · **Aggregation Hub**: Infrastructure MCP Server (including ssh-mcp-server)

---

## 1. Architecture Goals and Infrastructure Hub

1. **Unified Entrypoint and Domain Binding**:
   - Entry FQDN: `https://mcp.svc.plus` (SIT-K3S-V6 host `172.237.9.58:443`)
   - Traefik IngressRoute binds the authoritative Let's Encrypt certificate `shared-observability-tls` (`*.svc.plus, svc.plus`), providing standard HTTPS/H2 access without skipping certificate verification.
   - Backward compatibility is preserved for `mcp.sit.onwalk.net` and `mcp-sit.onwalk.net`.
2. **Unified Aggregation Hub (Unified MCP Gateway)**:
   - Connects upstream directly to agents (Claude, Cursor, Antigravity, Third-Party AI Agent Teams).
   - Cascades and aggregates downstream:
     - `ssh-mcp-server` (controlled SSH node operations channel)
     - `mcp-grafana` (`:8000/v1/grafana/sse` dashboards and alerting channel)
     - `mcp-victoriametrics` (`:8428` metrics TSDB)
     - `mcp-victorialogs` (`:9428` high-cardinality logs)
     - `mcp-victoriatraces` (`:10428` distributed traces - optional)
     - `Blackbox` probing (`:9115` HTTP/TCP liveness probes)
3. **Full Support for Four Agent / Client Access Modes**:
   - **Mode 1: Web REST API** (`/api/v1/tools`, `/api/v1/catalog`, `/api/v1/flagger`, `/api/v1/gateway`, `/api/v1/cmdb`, `/api/v1/graph`, `/api/v1/telemetry/*`, `/api/v1/domains`)
   - **Mode 2: MCP Generic Tool Call Interface** (`POST /api/v1/tools/call`)
   - **Mode 3: SSE Real-Time Event Streaming** (`/api/v1/events` and standard MCP `/sse`)
   - **Mode 4: Standard JSON-RPC 2.0 stdio Pipe** (standard stdin/stdout)
4. **Full-Dimension Resource and Telemetry Query Capabilities**:
   - `catalog`: unified three-tier routing and microservice API catalog
   - `flagger`: progressive delivery status, traffic split weights, Canary state, and gate evaluation
   - `gateway`: gateway (Traefik/Caddy) route mappings, TLS certificates, and domain status
   - `cmdb`: infrastructure assets, compute nodes, and service inventory
   - `graph`: environment dependency topology graph and connected subgraphs
   - `Resource topology`: multi-cluster (PROD-K3S-V6 / SIT-K3S-V6) and service topology
   - `Domain API endpoints`: full domain mappings, route probes, and observability metrics
   - `Metrics`: direct VictoriaMetrics PromQL/MetricsQL queries
   - `Logs`: direct VictoriaLogs LogsQL queries
   - `Traces`: direct VictoriaTraces span queries

---

## 2. Implementation and Verification Status (All Completed)

1. [x] **`Infrastructure-MCP-Server` Code Extension (PR #12 merged to main)**:
   - Expanded the built-in toolset to 17 tools: `infra.gateway.query`, `infra.domains.query`, `infra.topology.query`, `infra.metrics.query`, `infra.logs.query`, `infra.traces.query`;
   - Extended REST routes: `/api/v1/gateway`, `/api/v1/domains`, `/api/v1/graph`, `/api/v1/topology`, `/api/v1/telemetry/metrics`, `/api/v1/telemetry/logs`, `/api/v1/telemetry/traces`;
   - Extended SSE event streaming to push `flagger_status`, `gateway_status`, and `telemetry_ping`;
   - Upgraded the metadata card description to clearly document all 4 access modes;
   - Unit tests `go test -v ./...` passed 100%.
2. [x] **GitOps Configuration Update (PR #863 merged to main)**:
   - Configured `sit-mcp-svc-plus-routes` in `services/sit-k3s-v6/ingress-sit/traefik-routes.yaml`, matching `Host(mcp.svc.plus) || Host(mcp-sit.svc.plus)` and binding the Let's Encrypt certificate `shared-observability-tls`;
   - Updated the `deployment-infrastructure-mcp.yaml` image to `v0.3.0-sit`;
   - Preserved backward compatibility for `mcp.sit.onwalk.net`.
3. [x] **Build, Packaging, and Cluster Rollout**:
   - Successfully imported image `ghcr.io/ai-workspace-infra/infrastructure-mcp-server:v0.3.0-sit` into SIT containerd;
   - Pod `infrastructure-mcp-server-c6ff78cd-knpf4` is `1/1 Running` in the `platform-mcp-sit` namespace.
4. [x] **Live External Domain Verification (`https://mcp.svc.plus`)**:
   - TLS certificate validation passed (issued by Let's Encrypt, CN=svc.plus, SAN includes `*.svc.plus`);
   - Mode 1 Web REST API verified;
   - Mode 2 MCP Tool Call (`POST /api/v1/tools/call`) verified;
   - Mode 3 SSE event stream (`/api/v1/events?env=sit`) verified;
   - Mode 4 standard JSON-RPC 2.0 stdio pipe verified.
5. [x] **Environment Cleanup**:
   - All temporary image archives and build directories under `/tmp` on the host have been cleaned up.
