---
title: Platform Delivery and Node Operations Documentation
description: This directory gathers specialized reference documents, cross-component overall architecture, dual-track observability specifications, and generational cluster delivery runbooks. Plans and target diagrams do not indicate implemented code or live acceptance; runtime status follows each document's observed timestamp, GitOps commit hash, and actual cluster receipts.
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - operations
---

# Platform Delivery and Node Operations Documentation

This directory gathers specialized reference documents, cross-component overall architecture, dual-track observability specifications, and generational cluster delivery runbooks. Plans and target diagrams do not indicate implemented code or live acceptance; runtime status follows each document's observed timestamp, GitOps commit hash, and actual cluster receipts.

> [!IMPORTANT]
> **Core Delivery Archives and Whitepapers**:
> - 📋 [**Hand-Off Delivery and Transition Report (Final Complete Edition)**](../../../../internal/ops/platform-delivery/Hand-Off-交付与交接报告-终态完整版.md): Full architecture alignment, SIT and PROD dual-cluster DataKit / VictoriaMetrics remediation receipts, standard dashboard debugging, and heterogeneous time-series mapping.
> - 📘 [**Web Console Frontend Routes and Backend Microservices API Catalog Whitepaper**](../../whitepapers/web-console-routes-and-microservices-api-whitepaper.md): Convergence of 181 monitored assets (65 frontend page routes across 7 categories + 116 backend microservice APIs across 8 categories), three-level tree grouping specification, Flagger progressive delivery and gate integration (0/1/2 state mapping, Billing unconfigured-canary "Not configured" specification, dual-color weighted traffic split bar), and VictoriaMetrics dynamic telemetry integration.

---

## Subdirectory Structure

```
docs/reference/platform-delivery/
├── README.md                                             # 平台交付索引与总体导航
├── Hand-Off-交付与交接报告-终态完整版.md                   # 双集群全量交付与交接总报告
├── Web-Console-前端全量路由与后端微服务-API-目录统计白皮书.md # 181 项全量监控资产、三级树状架构、Flagger金丝雀与动态遥测白皮书
├── architecture/                                         # 基础运行环境、身份契约与统一交付架构
├── observability/                                        # 可观测性、Grafana 面板、观测云双轨与 MetricMap
├── clusters/                                             # 节点与集群环境独立归档
│   ├── prod-k3s-v6/                                      # 生产集群 (PROD-K3S-V6) 专属规划与运行手册
│   └── sit-k3s-v6/                                       # 测试集群 (SIT-K3S-V6) 特性泳道与乐高架构
└── agent-delivery/                                       # AI 协同接力、向量归档与网络边界试点
```

---

## 1. Overall Architecture and Base Contracts (`architecture/`)

| Document | Core Content and Technical Boundaries |
| :--- | :--- |
| [OpenplatForm Delivery Architecture](openplatform-delivery-architecture.md) | Base runtime environment, unified architecture topology diagram, multi-environment release evolution, and security boundaries. |
| [Generic Vault Workload Identity Contract](vault-workload-identity-contract.md) | Identity authentication, Secret declarations, and cross-cluster migration design between external Vault, ESO, and business workloads. |
| [Linux OS Three Operational Identities: Minimal Implementation Draft](../../../../internal/ops/platform-delivery/architecture/Linux-OS三类操作身份-最小实施草案.md) | Three-way separation of duties (`root`, `operator`, `auditor`) ops account permission model and security baseline. |
| [Environment and Business Release Resolution: Minimal Implementation Draft](../../../../internal/ops/platform-delivery/architecture/环境与业务发布解析-最小实施草案.md) | Environment-layering semantics, domain resolution strategy, and business release conventions. |
| [GitHub Actions Pipeline Implementation Draft](../../../../internal/ops/platform-delivery/architecture/GitHub-Actions流水线实施草案.md) | CI/CD pipeline orchestration standards and automated quality gates. |
| [k3s Role Responsibilities and Dependency Matrix](k3s-role-responsibilities-and-dependencies.md) | Ansible k3s role breakdown, input variable definitions, and dependency matrix. |
| [Infrastructure-MCP-Server Unified Gateway and Multimodal Agent Integration Plan](infrastructure-mcp-server-unified-gateway.md) | Infrastructure Model Context Protocol aggregation hub (including `ssh-mcp-server`), `https://mcp.svc.plus` unified entry point, four multimodal agent access modes, and live downstream observability tests. |
| [QMD Monolithic Runtime and Distributed Async Sync Architecture Spec](qmd-monolithic-distributed-async-sync-spec.md) | Establishes QMD's monolithic runtime + distributed async sync principles; defines four progressive tiers: minimal (QMD + SQLite + sync), simple distributed (QMD Hub-Spoke), extended (QMD + PG vector), and enterprise durable storage (QMD + PG vector + external archive Google Drive/S3). |
| [QMD Hub-Spoke Deployment Receipt (2026-11-14)](../../../../internal/ops/platform-delivery/architecture/QMD-Hub-Spoke部署回执-20261114.md) | box Spoke (QMD + SQLite + sync) ↔ sit-k3s-v6 Hub (QMD + PG17/pgvector + Drive archive + Delta Sync API) deployment, verification results, and spec deviations. |
| [QMD Hub Login: `qmd login` Unified Authentication Guide](qmd-hub-login-auth-guide.md) | Interactive / non-interactive (full MFA in one shot) `qmd login` against `qmd.svc.plus` or custom Hubs, reusing `accounts.svc.plus`; commands, exit codes, credential storage, and Hub `whoami` contract. |
| [Multi-Cluster Network Interconnect and Global CIDR Planning Whitepaper](../../whitepapers/multi-cluster-network-global-cidr-whitepaper.md) | `10.0.0.0/8` global multi-cluster CIDR 4D orthogonal allocation matrix, Submariner vs Cilium ClusterMesh vs Kube-OVN (OVN-IC) comparison, and engineered mutual-exclusion + dual-option design in the `k3s-cluster-server` role. |

---

## 2. Central Monitoring and Observability (`observability/`)

This module covers dual-track metric collection, time-series mapping, dashboard specifications, and tenant isolation between authoritative VictoriaMetrics (`https://observability.svc.plus`) and Guance Cloud.

| Document | Core Content and Technical Boundaries |
| :--- | :--- |
| [**Web Console Frontend Routes and Backend Microservices API Catalog Whitepaper**](../../whitepapers/web-console-routes-and-microservices-api-whitepaper.md) | **[Asset & Release Whitepaper]** Convergence of 181 monitored assets (65 frontend routes across 7 categories + 116 backend APIs across 8 categories), three-level frontend/backend/category/subcomponent tree grouping, Flagger canary delivery and gate integration (0/1/2 mapping, Billing "Not configured" spec, dual-color traffic split bar), and VictoriaMetrics dynamic telemetry integration. |
| [**DataKit Multi-Cloud Observability and OpenTelemetry Data Gateway Whitepaper**](../../whitepapers/datakit-multi-cloud-observability-otel-gateway-whitepaper.md) | **[System Whitepaper]** Strategic positioning of dual-track observability, tight Vault KV v2 convergence under the `observability` category (`observability/datakit/bj-free` vs `observability/datakit/hk-commercial`), Playbook/GitOps dynamic seamless switching contract, live scraping of 4 major Prometheus endpoints, and OpenTelemetry data gateway integration. |
| [**SIT-K3S-V6 VictoriaMetrics to Guance Dual-Pipeline Collection and MetricMap Delivery Runbook**](sit-k3s-v6-victoriametrics-guance-dual-pipeline-runbook.md) | **[Core Delivery]** Authoritative VictoriaMetrics and Guance MetricMap mapping overview, DataKit 4-target scrape specification, idempotent GitOps/Playbook delivery, and free-quota exhaustion (`kodo.beyondDataUsage`) troubleshooting. |
| [**SIT Shared Observability & Dual-Cluster Probe Handoff and PROD Legacy Server Retirement Report**](../../../../internal/ops/platform-delivery/observability/SIT共享观测与双集群探针交接及PROD旧服务端退役验收报告.md) | **[Acceptance Report]** End-to-end handoff acceptance of SIT shared observability server and dual-cluster probes, authoritative DNS cutover, full PROD metric aggregation, Flagger canary auth queries, Grafana credential sync, and lossless retirement of the legacy PROD server. |
| [**Observability Data Ingestion, Archiving, and Compute-Storage Separation Whitepaper**](../../whitepapers/observability-data-ingestion-archiving-whitepaper.md) | **[System Whitepaper]** Formal open-source observability design with read/write and compute-storage separation; 2026-12-14 revision confirms production OpenCost is stopped and Home-Lab `opencost.svc.plus` is the declared hosting plane. |
| [**Multi-Cloud FinOps and OpenCost Deployment Whitepaper Plan**](../../../../internal/ops/platform-delivery/observability/多云FinOps与OpenCost部署白皮书规划.md) | **[Planning Draft v0.2]** Four outputs: ledger / bills / allocation / variance; cross-referenced against GitOps #1154–#1164 declarations and pending acceptance gates. |
| [**Multi-Cloud FinOps Unified Resource and Cost Inventory Ledger (v1)**](../../../../internal/ops/platform-delivery/observability/多云FinOps统一资源与成本盘点台账-v1.md) | **[Read-Only Snapshot]** 2026-12-13 AWS/GCP/Linode/UCloud inventory; no fabricated amounts. |
| [**Observability Data Solution**](../solutions/observability-data-solution.md) | **[Solution]** Implementation path for ingestion, archiving, read-only sync, and on-demand computation. |
| [**Multi-Cloud FinOps and OpenCost Solution**](../solutions/multi-cloud-finops-opencost-solution.md) | **[Solution]** OpenCost deployment boundaries and FinOps release gates. |
| [**Solutions Collection v1.1**](../solutions/solutions-collection-v1-1.md) | **[Collection]** Open Platform solution catalog and status (retains v1.0 baseline). |
| [21 Grafana Dashboard Data-Flow Check and Remediation Acceptance Report](../../../../internal/ops/platform-delivery/observability/21个Grafana面板数据流检查与修复验收报告.md) | Data-flow validation, metric-source inventory, and remediation acceptance receipts across 21 core Grafana dashboards. |
| [Antigravity: 21 Grafana Dashboard Data-Flow Check and Fix Prompt](../../../../internal/ops/platform-delivery/observability/Antigravity-21个Grafana面板数据流检查与修复提示词.md) | Engineering prompt for automated agent remediation and panel-by-panel data-flow verification. |
| [Grafana Standalone PostgreSQL and GitOps Persistence Plan](../../../../internal/ops/platform-delivery/observability/Grafana独立PostgreSQL与GitOps持久化规划.md) | Shared business PostgreSQL instance, isolated `grafana` database, lifecycle, and GitOps persistence configuration. |
| [Grafana Tenant Isolation and Portal Embedding Plan](../../../../internal/ops/platform-delivery/observability/Grafana租户隔离与Portal嵌入规划.md) | Customer org isolation, datasource allowlists, Portal JWT same-origin SSO, and cross-tenant authorization protections. |
| [Grafana Dashboard Loss Troubleshooting and Recovery Plan](../../../../internal/ops/platform-delivery/observability/Grafana面板丢失排查与恢复规划.md) | V5 (21 dashboards) vs V6 diff verification, UID recovery, ConfigMap declarations, and live inspection. |
| [Pro Custom and Grafana Upgrade Full Plan](../../../../internal/ops/platform-delivery/observability/Pro-Custom与Grafana升级完整规划.md) | Dedicated Pro Custom architectural decisions, pinned source evidence, and four-page integration plan. |
| [Pro Custom Dedicated Resource Workbench Plan](../../../../internal/ops/platform-delivery/observability/Pro-Custom专属资源工作台规划.md) | Feature boundaries, entitlement quotas, creation tasks, and Grafana quick entry. |
| [Pro Custom and Grafana Phased Delivery Acceptance Plan](../../../../internal/ops/platform-delivery/observability/Pro-Custom与Grafana分阶段交付验收规划.md) | Phase dependency matrix, acceptance criteria, rollback plans, and phased milestones. |
| [PROD-K3S-V6 ServiceLB, Caddy, and DataKit Remediation Prompt](../../../../internal/ops/platform-delivery/observability/PROD-K3S-V6-ServiceLB-Caddy与Datakit修复提示词.md) | Historical production reference for ServiceLB passthrough, external Caddy entry, and DataKit OOM troubleshooting. |
| [**Full-Stack Observability and Agent Node Collection Governance Hand-Off Report**](../../../../internal/ops/platform-delivery/observability/observability-agent-telemetry-handoff.md) | **[Core Delivery]** `observability.svc.plus` monitoring cluster entry outage RCA, 100% metric/traffic collection matrix across 8 edge agent nodes, unified authoritative Vault paths (`kv/data/CICD/domains/svc.plus` and `kv/data/CICD/observability`), and ops guidance. |
| [**Grafana Progressive Release Matrix Panel De-Mocking and Operations Console Alignment Whitepaper**](grafana-progressive-release-panel-and-operations-alignment.md) | **[Core Delivery]** Full removal of hardcoded mock data from custom plugin `progressive-release-matrix-panel`, formal NO DATA baseline and graceful degradation contract; Next.js Portal dynamic CORS refactor and end-to-end `/api/billing/plans` alignment. |
| [EXPORTER_NODE_ID Uniqueness Constraint and Billing Ping-Pong Incident Remediation](exporter-node-id-uniqueness-and-billing-pingpong.md) | Consolidated from `shipyard-platform/docs`: records mandatory uniqueness constraints in `playbooks#1046` and `xconnect-edge-agent#167` plus troubleshooting remediation. |

---

## 3. Cluster Environments (`clusters/`)

### 1. Production Cluster (`clusters/prod-k3s-v6/`)
- [PROD-K3S-V6 Modular Delivery and Feature Architecture Plan](../../../../internal/ops/platform-delivery/clusters/prod-k3s-v6/PROD-K3S-V6-模块化交付与特性规划.md) — 8 production single-node HelmReleases, authoritative domain matrix, Vault KV v2 path contracts, end-to-end three-role separation, and 2C4G high-density quota tuning.
- [PROD-K3S-V6 Standalone Node, Cluster Cold-Start Plan, and Deployment Status Archive](../../../../internal/ops/platform-delivery/clusters/prod-k3s-v6/PROD-K3S-V6-规划与部署状态归档.md) — Node specs, persistent volume plan, cluster cold-start, and runtime status baseline archive.
- [PROD-K3S-V6 User Migration Runbook](prod-k3s-v6-user-migration-runbook.md) — One-way production user data migration, DB initialization, and cutover verification.
- [PROD-K3S-V6 Accounts Migration API One-Way Sync Plan](../../../../internal/ops/platform-delivery/clusters/prod-k3s-v6/PROD-K3S-V6-Accounts迁移API单向同步规划.md) — Account-system one-way data sync interface contract and gateway restrictions.
- [PROD-K3S-V6 Host Migration Plan (172.237.24.232 → 103.14.33.60)](../../../../internal/ops/platform-delivery/clusters/prod-k3s-v6/PROD-K3S-V6-主机换机迁移规划-20261115.md) — Same-generation migration P0–P8 phases and release gates, DNS-free `--resolve` acceptance matrix, PostgreSQL/Vault data channel, and P0 live ruling (OS family / capacity failed; data directory downgrade approved).

### 2. Testing Cluster (`clusters/sit-k3s-v6/`)
- [SIT-K3S-V6 Modular Delivery and Feature Lane Plan](../../../../internal/ops/platform-delivery/clusters/sit-k3s-v6/SIT-K3S-V6-模块化交付与特性泳道规划.md) — Modular Lego delivery system without a local Vault server, supporting continuous Feature $\rightarrow$ SIT feature-lane verification.
- [SIT-K3S-V6 Host Migration Execution Checklist](../../../../internal/ops/platform-delivery/clusters/sit-k3s-v6/SIT-K3S-V6-换机执行清单.md) — Target host, Vault identity, Playbooks sequence, k3s bootstrap status, plus itemized status for Flux, service acceptance, and DNS cutover.
- [SIT-K3S-V6 Host Migration, Redeployment, and DNS Cutover Runbook](sit-k3s-v6-host-migration-and-dns-cutover-runbook.md) — Covers SSH preflight, Playbooks bootstrap, Flux takeover, empty-environment acceptance, and DNS rollback.

---

## 4. AI Collaboration and Edge Pilots (`agent-delivery/`)

- [XConnect Agent Config Convergence and Free Temporary Allowlist Plan](../../../../internal/ops/platform-delivery/agent-delivery/XConnect-Agent配置收敛与Free临时白名单规划.md) — Three-repo implementation scope, zero SQL schema changes, five-field compatibility, five-node-class acceptance, and rollback.
- [Local QMD Cross-Code-App Relay and Knowledge Vector Archiving](local-qmd-cross-agent-relay-and-vector-archive.md) — Local task-state persistence, cross-session agent handoff, Ollama vector computation, and archiving acceptance.
- [XConnect Japan HAProxy Pilot Planning Draft](../../../../internal/ops/platform-delivery/agent-delivery/XConnect-日本HAProxy试点规划草稿.md) — Draft reverse-proxy and connection optimization plan for edge nodes.

## Architecture Decision Records (ADRs)

- [ADR-0001: Three GitOps Executor Types and Single Configuration Owner](adr-0001-gitops-executors-and-single-owner.md)
