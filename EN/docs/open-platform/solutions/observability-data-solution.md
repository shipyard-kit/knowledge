---
title: "Open Platform Observability Data Solution: Metrics, Logs, and Traces Collection Architecture"
description: "Document type: Actionable Solution · Version: v1.0 · Date: 2026-12-14 (Asia/Shanghai) · Status: Compiled from merged declarations and whitepapers; does not imply all runtimes are accepted · Related whitepaper: Observability Data Ingestion, Archival, and Compute-Storage Separation Whitepaper · Related FinOps solution: Multi-Cloud FinOps and OpenCost Solution"
entity: open-platform
doc_type: solution
lang: en
status: published
tags:
  - open-platform
  - observability
  - architecture
---

# Observability Data Solution

> Document type: Actionable Solution  
> Version: v1.0  
> Date: 2026-12-14 (Asia/Shanghai)  
> Status: Compiled from merged declarations and whitepapers; **does not equal** full runtime acceptance  
> Related whitepaper: [Observability Data Ingestion, Archival, and Compute-Storage Separation Whitepaper](../../whitepapers/observability-data-ingestion-archiving-whitepaper.md)  
> Related FinOps solution: [Multi-Cloud FinOps and OpenCost Solution](multi-cloud-finops-opencost-solution.md)

This solution distills the compute-storage separation whitepaper into an executable delivery path: who writes, who stores, who computes, and who accepts. Numbers and deployment facts cite only the whitepaper, merged GitOps PRs, and repository declarations we directly read; unverified runtime states are marked pending acceptance.

---

## 1. Problems and Goals

### 1.1 Problems to Solve

1. Production and edge nodes must continuously report Metrics / Logs / Traces, without mounting object storage directly as a Victoria database disk.
2. Compute/analysis hosts (Home-Lab / macOS OrbStack) may start and stop on demand; the ingest side must keep archiving while compute is offline.
3. Cost analysis (OpenCost) must remain decoupled from telemetry pipelines: short-term queries, archive replay, and billing ingestion are accepted independently.

### 1.2 Solution Goals

| Goal | Acceptance Criterion |
| --- | --- |
| Unified three-signal ingest | Collectors write only to `https://obs-ingest.svc.plus/ingest/otlp` via Basic Auth and OTLP/HTTP |
| Hong Kong 7×24 archival | JuiceFS + AWS S3 store raw batches; persistence completes before sending a success response |
| Unified read-only sync | List / download / SHA-256 verify via `obs-archive.svc.plus`; clients never mount JuiceFS |
| On-demand compute | Home-Lab / OrbStack pulls deltas into local Victoria engines for querying; Grafana renders charts |
| Decoupled cost pipeline | OpenCost uses agreed metric and billing sources; never present plans as reconciled |

---

## 2. Target Architecture (Deployment View)

```text
Edge Vector / Production OTel Collector
        │ OTLP/HTTP + Basic Auth
        ▼
obs-ingest.svc.plus          (Hong Kong · Write Gateway · 7×24)
  Fluxgate :443 Host/SNI
  victoria-archive-otlp
        │ Raw Batches
        ▼
JuiceFS (obs-archive-jfs) → AWS S3
        │
        ▼
obs-archive.svc.plus         (Hong Kong · Read-Only List/Download/Sync)
        │ On-Demand Deltas
        ▼
Home-Lab / OrbStack          (Compute · Can Stop)
  VictoriaMetrics / Logs / Traces
  Grafana @ observability.svc.plus
  OpenCost (see FinOps solution; declared entry opencost.svc.plus)
```

Responsibilities across the three domains do not overlap: `obs-ingest` is write-only, `obs-archive` is read-only, and `observability` serves Console compute. Earlier `victoria-archive.svc.plus` / standalone read-only domains have been consolidated into these boundaries.

---

## 3. Component and Repository Ownership

| Layer | Component | Repo / Path | Responsibility |
| --- | --- | --- | --- |
| Write Receiver | `victoria-archive-otlp` | [VictoriaStack `deployment/victoria-archive`](https://github.com/ai-workspace-infra/VictoriaStack/tree/main/deployment/victoria-archive) | Basic Auth, per-signal concurrency isolation, batch framing, SHA-256 |
| Ingress | Fluxgate site config | playbooks + node `/etc/fluxgate` | 443 Host/SNI reverse proxy to local receiver |
| Host Collection | Vector + `vector-otlp` | [playbooks](https://github.com/ai-workspace-infra/playbooks) | Edge node metrics/logs OTLP reporting; billing traffic uses separate `billing.svc.plus` |
| Cluster Collection | OTel Collector | GitOps `services/prod-k3s-v6-ulhost/observability-prod/` | Replaces legacy vmagent; scrapes cluster metrics and sends OTLP; cAdvisor/kubelet metrics archived via existing pipeline (GitOps [#1155](https://github.com/ai-workspace-infra/gitops/pull/1155)) |
| Archive Storage | JuiceFS v1.4.2 | Hong Kong node + AWS S3 prefix `obs-archive-jfs/` | POSIX semantics; local SQLite metadata; writeback disabled |
| Compute Declarations | Grafana / Victoria / OpenCost | GitOps `services/homelab/*`, `environments/clusters/dev-k3s-v6` | Managed by Flux; OpenCost details in the FinOps solution |
| Credentials | Vault KV + ESO | Vault path contract | Separate write/read-only/DNS/TLS identities; zero plaintext Secrets in Git |

---

## 4. Done / In Progress / Not Done (Declaration Level)

> The table below distinguishes "GitOps/host declaration merged" from "end-to-end runtime accepted." Items without standalone runtime receipts are marked pending acceptance.

| Capability | Declaration Status | Notes |
| --- | --- | --- |
| `obs-ingest.svc.plus` write gateway | Marked landed in whitepaper | Fluxgate proxies directly to built-in Basic Auth receiver; vmauth dual-stack retired |
| 7 edge nodes Vector OTLP | Marked landed in whitepaper | `hk-01`, `jp-01..05`, `us-01`; billing pipeline isolated |
| Production OTel Collector | Marked landed in whitepaper | Observability declarations for `prod-k3s-v6` / `prod-k3s-v6-ulhost` |
| Production cAdvisor archived via existing collector | GitOps [#1155](https://github.com/ai-workspace-infra/gitops/pull/1155) merged | Read-only SA scrapes kubelet metrics and ships through existing authenticated OTLP archive |
| JuiceFS replacing S3FS | Marked landed in whitepaper | `obs-archive-jfs`; s3fs/tmpfs retired |
| Hong Kong archive read API | Whitepaper: archive read live, prod query pending | List/download available; short-term production VM query still pending acceptance |
| Home-Lab delta import / isolated historical replay | Pending / partial declarations | OpenCost has archive-sync declarations ([#1160](https://github.com/ai-workspace-infra/gitops/pull/1160), [#1162](https://github.com/ai-workspace-infra/gitops/pull/1162)); full three-signal Grafana backfill not closed |
| Grafana 23 panels end-to-end | Pending acceptance | Needs backfill followed by rendering against UID/datasource baseline |
| In-cluster prod OpenCost workload | Stopped by GitOps [#1154](https://github.com/ai-workspace-infra/gitops/pull/1154) | Production `opencost` kustomization retains only namespace; do not claim prod API is live |
| Home-Lab OpenCost + `opencost.svc.plus` | GitOps [#1156](https://github.com/ai-workspace-infra/gitops/pull/1156)–[#1164](https://github.com/ai-workspace-infra/gitops/pull/1164) merged | Declarations include Ingress/TLS/BasicAuth/ExternalDNS; **runtime connectivity and CUR/CloudCost output still pending acceptance** |

---

## 5. Rollout Steps (Execution Order)

### 5.1 Write and Archive (Hong Kong)

1. Confirm Fluxgate site config includes `obs-ingest.svc.plus`, run `fluxgate validate --strict-gitops --offline`, and hot-reload.
2. Confirm `victoria-archive-otlp` runs non-root with credentials from Vault `kv/prod/services/observability/obs-ingest-writer` (`username`/`password` only).
3. Confirm JuiceFS mount is healthy, SQLite metadata is backed up daily, and no telemetry falls back to the root disk.
4. Probe each signal write path with an authorized collector identity; confirm anonymous requests are rejected (expected 401).

### 5.2 Collection Convergence

1. Edge: Vector → `vector-otlp` → ingest; inspect queue backlog, retries, and drops.
2. Production: OTel Collector scrapes agreed exporters; confirm cAdvisor/kubelet metrics enter the archive chain.
3. Billing snapshots continue to use `billing.svc.plus`, never mixed into observability ingest.

### 5.3 Read-Only Sync and Compute

1. List batches and sample-download via `obs-archive.svc.plus`, verifying content length and SHA-256.
2. After Home-Lab / OrbStack starts, resume per-signal delta imports into local Victoria.
3. Bind Grafana to same-cluster Service datasources; route historical windows to an isolated instance so daily UIDs stay clean.

### 5.4 Cost Analysis (Delegated to FinOps Solution)

See [Multi-Cloud FinOps and OpenCost Solution](multi-cloud-finops-opencost-solution.md) for OpenCost, CUR, ledgers, and `opencost.svc.plus` release details. This solution requires only that observability archiving and cost computation share collection facts while keeping billing permissions and acceptance gates independent.

---

## 6. Acceptance Checklist

- [ ] Anonymous requests to `obs-ingest` return 401; authorized writes across all three signals persist successfully
- [ ] No telemetry falls back to the Hong Kong root disk; JuiceFS and S3 prefix objects correspond to batches
- [ ] `obs-archive` supports paginated listing without exposing in-flight temporary objects
- [ ] Sampled batch download length and SHA-256 match
- [ ] Backfill after a Home-Lab downtime window queries samples by **original event timestamp**
- [ ] Grafana renders existing Dashboard UIDs / datasource UIDs
- [ ] Production OpenCost workload remains stopped (unless authorized by a new explicit PR)
- [ ] After Home-Lab OpenCost declarations converge, run separate UI/API/MCP runtime acceptance

---

## 7. Risks and Non-Goals

| Risk / Non-Goal | Handling |
| --- | --- |
| Using S3/S3FS as `-storageDataPath` | Prohibited; use raw batch archive + local engines only |
| Treating plans as live | "Landed" in docs refers only to whitepapers/merged declarations; runtime needs separate receipts |
| Mixing write and read-only credentials | Separate Vault paths and identities |
| Out of scope for this solution | Multi-cloud bill reconciliation, initial CUR data, SaaS subscription ledger (see FinOps solution) |

---

## 8. References and Cross-Links

- Whitepaper: [Observability Data Ingestion, Archival, and Compute-Storage Separation Whitepaper](../../whitepapers/observability-data-ingestion-archiving-whitepaper.md)
- FinOps Plan: [Multi-Cloud FinOps and OpenCost Deployment Whitepaper Plan](../../../../internal/ops/platform-delivery/observability/多云FinOps与OpenCost部署白皮书规划.md)
- Ledger v1: [Multi-Cloud FinOps Unified Resource and Cost Inventory Ledger v1](../../../../internal/ops/platform-delivery/observability/多云FinOps统一资源与成本盘点台账-v1.md)
- GitOps: [#1154](https://github.com/ai-workspace-infra/gitops/pull/1154)–[#1164](https://github.com/ai-workspace-infra/gitops/pull/1164)
- knowledge doc PRs: [#466](https://github.com/ai-workspace-services/knowledge/pull/466)–[#469](https://github.com/ai-workspace-services/knowledge/pull/469)
- VictoriaStack: [deployment/victoria-archive](https://github.com/ai-workspace-infra/VictoriaStack/tree/main/deployment/victoria-archive)
- Ops docs repo: [ai-workspace-infra/docs](https://github.com/ai-workspace-infra/docs)
