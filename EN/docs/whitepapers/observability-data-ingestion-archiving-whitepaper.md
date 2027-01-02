---
title: Observability Data Ingestion, Archiving, and Storage-Compute Separation Whitepaper
description: "Version: v1.1 (Official Revision) Date: December 11, 2026 (Initial Release) / 2026-12-14 Revision (Asia/Shanghai) Document Status: Officially Published (consolidates and supersedes the earlier VictoriaStack HK Archiving and Home-Lab Query Draft and VictoriaStack Remote S3 Archive Gateway and Storage..."
entity: open-platform
doc_type: whitepaper
lang: en
status: published
tags:
  - open-platform
  - observability
  - whitepaper
---

# Observability Data Ingestion, Archiving, and Storage-Compute Separation Whitepaper

**Version**: v1.1 (Official Revision)  
**Date**: December 11, 2026 (Initial Release) / 2026-12-14 Revision (Asia/Shanghai)  
**Document Status**: Officially Published (consolidates and supersedes the earlier *VictoriaStack HK Archiving and Home-Lab Query Draft* and *VictoriaStack Remote S3 Archive Gateway and Storage-Compute Separation Plan*); revised 2026-12-14 to align OpenCost deployment boundaries with merged GitOps declarations and Ledger v1
**Scope**: Production telemetry ingestion, Hong Kong node archiving (JuiceFS + AWS S3), Home-Lab / local macOS OrbStack compute & query, and OpenCost cost analysis  

This whitepaper defines an open-source observability solution with read/write separation and storage-compute separation. Its core components include Grafana, VictoriaMetrics, VictoriaLogs, VictoriaTraces, OpenCost, and JuiceFS.

---

## 1. Objectives and Three-Domain Architecture Boundaries

This solution establishes a unified telemetry data pipeline for Metrics, Logs, and Traces, and incorporates cluster cost governance capabilities (OpenCost). Production nodes and clusters continuously push telemetry data to the Hong Kong ingestion gateway, where the Hong Kong node handles authentication, reception, and durable archiving. Home-Lab or local macOS OrbStack starts and stops on demand, backfills archived batches from the last confirmed checkpoint, runs local indexing and querying via VictoriaMetrics, VictoriaLogs, and VictoriaTraces, and exposes unified analytics and cost-visualization consoles through Grafana and OpenCost.

The entire pipeline strictly converges onto the following three domains with non-overlapping responsibilities (the earlier `victoria-archive.svc.plus` has been consolidated into `obs-ingest.svc.plus`, and the former `victoria-data.svc.plus` read-only query endpoint has been merged into `obs-archive.svc.plus`):

| Official Name | Domain | Deployment Location | Responsibilities |
| --- | --- | --- | --- |
| **Observability Ingest** | `obs-ingest.svc.plus` | Hong Kong data-storage ingress point (the only component required to be online 24×7) | **Receive / Write / Archive**: Receives OTLP/HTTP three-signal telemetry over HTTPS + Basic Auth and persists it to Hong Kong archive storage |
| **Observability Archive & Read API** | `obs-archive.svc.plus` | Hong Kong data-storage side / unified private-network read-only aggregation entrypoint | **Read-Only / Query / List / Sync**: Uniformly provides archive batch listing, download, incremental sync, and external read-only telemetry query APIs |
| **Observability Console** | `observability.svc.plus` | Home-Lab / local macOS OrbStack (Flux-managed) | **Console Compute / Analytics**: Hosts the three Victoria engines (VictoriaMetrics / VictoriaLogs / VictoriaTraces), Grafana visualization, and OpenCost cost analysis |

### Availability and Isolation Boundaries

- Only the write gateway `obs-ingest.svc.plus` is required to stay online 24×7; its availability depends on the Hong Kong node's ingress proxy, auth service, receiver, archive mount, and remote AWS S3 object storage.
- `obs-archive.svc.plus` only needs to be available during incremental sync or external read-only query windows. When local OrbStack or Home-Lab is sleeping or powered off, the Hong Kong side continues receiving and archiving production telemetry and catches up on demand after downtime ends.
- Grafana, OpenCost, and local import jobs within the same cluster as the compute console `observability.svc.plus` access the three Victoria engines directly over in-cluster Kubernetes Services without routing through external domains.

---

## 2. Overall Architecture and Mandatory Storage Semantics

```text
Production Nodes / K3s Clusters / OTel SDK / Vector Agent
    │
    │ OTLP/HTTP · HTTPS · Basic Auth
    ▼
obs-ingest.svc.plus                         Receive / Write / Archive · Hong Kong (24×7 Online)
    │
    ├─ Fluxgate             TLS and domain ingress (reuses 443 Host/SNI, connects directly to local receiver)
    └─ Victoria Archive     Built-in Basic Auth, per-signal concurrency isolation, archives raw telemetry batches
                 │
                 ▼
            Hong Kong JuiceFS Mount ──→ AWS S3 Object Storage
            (v1.4.2 replaces S3FS · local SQLite metadata)
                 │
                 ▼
obs-archive.svc.plus                        Read-Only / Query / List / Sync (Unified Read-Only Aggregation Entrypoint)
    │ Archive batch listing, download, SHA-256 verified sync
    ├─ Hong Kong Archive → optional historical replay
    ▼
observability.svc.plus                      Console Compute / Analytics · Home-Lab / local macOS OrbStack (Flux-managed)
    ├─ On-demand incremental import / isolated historical replay (writes to local in-cluster Victoria Services)
    ├─ VictoriaMetrics      Metrics storage, indexing, and querying
    ├─ VictoriaLogs         Logs storage, indexing, and querying
    ├─ VictoriaTraces       Traces storage, indexing, and querying
    ├─ Grafana              Unified visualization Console (HelmRelease)
    └─ OpenCost UI          Cluster and resource cost analysis Console (HelmRelease, queries local VictoriaMetrics)
```

### 2.1 Mandatory Storage Semantics

1. **Never mount object storage directly as a Victoria database disk**: The online engines of VictoriaMetrics, VictoriaLogs, and VictoriaTraces all rely on local filesystem directories with full POSIX semantics and their respective indexes. VictoriaStack currently has no native S3 historical query tiering (official object storage support targets backup and restore). Therefore, it is **strictly prohibited** to mount S3FS or raw object storage directly as `-storageDataPath`, and **strictly prohibited** to treat a frontend gateway proxy as an S3 query engine.
2. **Archive storage stores raw batches, not database shards**: What the Hong Kong node persists are **raw telemetry batch objects** carrying protocol metadata, payload length, and SHA-256 checksums. Recent queries are served directly by the three Victoria engines on the compute side's local persistent volumes; historical data beyond online retention is pulled as batches via `obs-archive.svc.plus` and imported or replayed on demand into an isolated recovery instance locally.
3. **Cross-cluster object query boundary**: If future evolution introduces clustered `vmselect` / `vlselect` / `vtselect` reading remote storage nodes directly, filesystem semantics and consistency of upstream storage components must be independently validated and must not be mixed with the current "raw batch archive + on-demand backfill" pipeline.

References: [VictoriaStack Storage](https://docs.victoriametrics.com/victoriastack/quick-start/#retention-and-storage) · [VictoriaMetrics Cluster](https://docs.victoriametrics.com/victoriametrics/cluster-victoriametrics/#architecture-overview) · [VictoriaLogs Cluster](https://docs.victoriametrics.com/victorialogs/cluster/#architecture) · [VictoriaTraces Storage](https://docs.victoriametrics.com/victoriatraces/#storage) · [S3FS Limitations](https://github.com/s3fs-fuse/s3fs-fuse#limitations) · [JuiceFS Storage Architecture](https://juicefs.com/docs/community/architecture/)

---

## 3. Hong Kong Observability Data Gateway (`obs-ingest.svc.plus`)

### 3.1 Ingestion Protocol and Ingress Routing

All collectors across the fleet are configured with a unified standard OTLP/HTTP write endpoint:

```ini
OTEL_EXPORTER_OTLP_ENDPOINT=https://obs-ingest.svc.plus/ingest/otlp
OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
```

| Signal Type | Write Path | Processing Notes |
| --- | --- | --- |
| Metrics | `/ingest/otlp/v1/metrics` | Standard OTLP/HTTP protobuf (gzip supported) |
| Logs | `/ingest/otlp/v1/logs` | Standard OTLP/HTTP protobuf (gzip supported) |
| Traces | `/ingest/otlp/v1/traces` | Standard OTLP/HTTP protobuf (gzip supported) |

The ingress forwarding and authentication path has converged to a minimal single-hop structure:

1. **Fluxgate (443 multiplexing and Host/SNI routing)**: Included into `/etc/fluxgate/Fluxgatefile` via `/etc/fluxgate/conf.d/obs-ingest.svc.plus.conf`. Before rollout it is validated with `fluxgate validate --strict-gitops --offline` and hot-reloaded via `SIGHUP`, reverse-proxying directly to local loopback `127.0.0.1:18438` (the standalone `vmauth` intermediate hop and legacy `victoria-archive*` dual stack have been retired).
2. **Victoria Archive (built-in Basic Auth + ingest archiving)**: `obs-ingest-receiver` (`victoria-archive-otlp -auth-config`) loads encrypted credentials directly via systemd `LoadCredentialEncrypted`, performs constant-time Basic Auth verification and `/ingest/...` path normalization in memory, and runs as the non-root `victoria-archive` user for a minimal attack surface and very low memory footprint (~15 MiB RSS).
3. **Write credentials**: Production write credentials are centrally managed in Vault KV:
   ```text
   kv/prod/services/observability/obs-ingest-writer
   ```
   Only `username` and `password` are delivered to authorized collector workloads at runtime; reusing global or system-admin credentials is strictly prohibited.

### 3.2 Node and Cluster Collection Convergence

- **Edge nodes (unified Vector collection)**: Seven online edge nodes (`hk-01`, `jp-01..05`, `us-01`; decommissioned offline nodes such as PH are excluded from the baseline) run local Vector to collect host, process, proxy, and log sources, routing by responsibility:
  - Monitoring metrics and logs pass through the local OTLP conversion chain (`vector-otlp`, with `batch` aggregation and a bounded persistent queue) and are sent via OTLP/HTTP to `https://obs-ingest.svc.plus/ingest/otlp`;
  - Business billing traffic snapshots travel over an independent path to `https://billing.svc.plus/v1/ingest/snapshots`, isolated from observability monitoring telemetry.
- **Production K3s cluster (unified OTel Collector reporting)**: Inside `prod-k3s-v6`, `observability-otel-collector` has replaced the legacy `observability-agent-vmagent`. It uses the `prometheus` receiver to scrape `traefik`, `node-exporter`, `process-exporter`, `kube-state-metrics`, and `postgres-exporter` metrics, aggregates traces reported by business apps via OTel SDKs, and sends everything over OTLP/HTTP to `obs-ingest.svc.plus`.

### 3.3 Batch Format, Concurrency Isolation, and Acknowledgment Semantics

Victoria Archive encapsulates raw requests by signal and UTC receipt time into immutable batch objects (e.g., `<signal>/YYYY/MM/DD/HH/<receipt-time>-<random-ID>.batch`). Each batch contains at least:

- Signal type, receipt timestamp (UTC), and original protocol path;
- Non-sensitive request headers required for replay (strictly stripping inbound authorization headers);
- Raw request body, byte length, and SHA-256 checksum;
- A unique batch identifier for deduplication and checkpoint tracking.

The receiver isolates concurrent write slots across the three signal types (`metrics`, `logs`, `traces`), caches hourly directories, and enforces bounded wait timeouts so a single high-volume signal cannot block or starve the others. Unsupported formats, oversized payloads, unavailable storage, or concurrency saturation explicitly return retryable or rejection status codes. **A success response must never be returned before storage write, flush, and close complete**, and **falling back to the Hong Kong host root disk when storage is unavailable is strictly prohibited**.

---

## 4. Hong Kong Archive Storage (JuiceFS Replacing S3FS) and Unified Read-Only Entrypoint (`obs-archive.svc.plus`)

### 4.1 Retired Transitional Storage (S3FS) and Reasons for Removal

Early versions of the Hong Kong archive receiver temporarily mounted AWS S3 via S3FS (`sit-victoria-archive` / `ap-northeast-1` / `/srv/victoria_archive`, paired with a 160 MiB `/run/victoria_archive_cache` `tmpfs`) as transitional storage.

**Why S3FS had to be replaced**: S3FS does not provide full POSIX filesystem semantics (limitations in atomic `rename`, concurrent directory read/write consistency, random writes, file locking, and metadata semantics). Under high-concurrency multi-signal batch writes and directory listing, it easily suffers performance degradation or metadata inconsistencies. Its resident process and FUSE page cache footprint were also excessive (measured up to 321.9 MiB RSS plus hundreds of MiB of page cache), making it unsuitable for long-term production archiving. The cutover to JuiceFS is complete, and the `s3fs` mount, `/run/victoria_archive_cache` `tmpfs`, and related legacy scripts have been **officially decommissioned and removed**.

### 4.2 JuiceFS Replacing S3FS Over AWS S3 (Live)

The Hong Kong node runs a dedicated JuiceFS `v1.4.2` filesystem (volume name `obs-archive-jfs`, S3 prefix `s3://sit-victoria-archive/obs-archive-jfs/`), fully replacing S3FS as the full-POSIX filesystem layer over AWS S3. JuiceFS stores metadata in local Hong Kong SQLite (`/var/lib/victoria-archive-jfs/meta.db`), uses an independent STS `credential_process` granting immutable read/write permissions only under the `obs-archive-jfs/` prefix (no `DeleteObject`), and stores sliced object data chunks in AWS S3:

```text
Victoria Archive
    │
    ▼
JuiceFS Mount Directory (Full POSIX semantics, replacing S3FS)
    ├─ Metadata: Local HK SQLite (periodic consistent backups)
    ├─ Data cache: Memory (does not touch system root disk)
    └─ Object data: Dedicated AWS S3 bucket or prefix
```

Initial controlled validation parameters:

```text
--cache-dir=memory
--cache-size=64
--buffer-size=64
```

- JuiceFS `writeback` is disabled to ensure data is genuinely persisted before returning success, and periodic consistent snapshot backups and restore drills are established for local SQLite metadata.
- Memory cache, read/write buffers, FUSE, and kernel page cache together determine node RSS consumption, which must be measured under real full-volume write traffic.
- **Phased cutover strategy**: Old and new storage object namespaces and S3 prefixes are managed independently. After sequentially passing mount-failure protection, data writes, S3 read-back, network-disconnect recovery, host reboot, and SQLite metadata recovery drills, Victoria Archive was cut over to JuiceFS and S3FS was retired.

### 4.3 Unified Read-Only, Query, List, and Sync Entrypoint (`obs-archive.svc.plus`)

`obs-archive.svc.plus` serves as the unified read-only entrypoint across the entire pipeline, providing four capabilities to Home-Lab incremental import jobs and external read-only callers: "read-only, query, list, and sync":

- **List completed batches by signal**: Supports pagination and cursor-based resumption, strictly isolates in-flight temporary objects so incomplete batches are never exposed to readers, and supports rediscovery of late-arriving batches and recovery after brief interruptions.
- **Download by batch with integrity verification**: Returns byte length, SHA-256, and required protocol metadata for client-side verification on download.
- **Archive reading and historical replay**: The Hong Kong private-network entrypoint provides archive listing and download. Short-term metric queries for production OpenCost are served by VictoriaMetrics inside the production cluster.
- **No client-side JuiceFS mount required**: Legacy S3FS transitional data can be read via an authorized read-only identity. After JuiceFS replaced S3FS, the underlying S3 bucket stores JuiceFS data chunks that require JuiceFS metadata to reconstruct files; therefore `obs-archive.svc.plus` on the Hong Kong side reads complete batches directly from JuiceFS and serves downloads, so local and Home-Lab clients **do not need to mount JuiceFS**.

---

## 5. Home-Lab / Local OrbStack Compute Analytics and Cost Governance (`observability.svc.plus`)

### 5.1 On-Demand Incremental Import and Isolated Historical Replay

After Home-Lab or local macOS OrbStack starts the analytics stack, import jobs pull incremental archive batches since the last confirmed watermark via `obs-archive.svc.plus`, grouped by signal (Metrics / Logs / Traces):

```text
List incremental batches → Download batch → Verify length & SHA-256 → Write to local Victoria engine → Advance persistent watermark
```

- **Idempotency and timestamp fidelity**: Persist import progress per signal and advance the watermark only after the local Victoria engine confirms the write. Record imported batch IDs to prevent duplicate pollution on retries, and strictly preserve original telemetry observation timestamps—never overwriting event time with import time.
- **Isolated historical time-window replay**: When querying historical data older than local online retention, an isolated recovery workflow downloads, verifies, and replays the specified window's objects into a local isolated Victoria instance bound to a dedicated historical datasource UID with volume caps and automatic expiration cleanup, keeping daily production dashboards unaffected.

### 5.2 Compute Querying, Grafana Baseline, and OpenCost Cost Analysis

| Component | Role | Responsibilities |
| --- | --- | --- |
| **VictoriaMetrics** | Core metrics engine | Metric storage, PromQL indexing, and high-concurrency querying (this section's config applies to optional Home-Lab Grafana) |
| **VictoriaLogs** | Core logs engine | Log storage, LogsQL indexing, and search (paired with the `victoriametrics-logs-datasource` plugin) |
| **VictoriaTraces** | Core traces engine | Trace storage, indexing, and Jaeger/Tempo-compatible querying |
| **Grafana** | Unified visualization Console | Dashboard display, three-signal correlated drill-down, and alert analysis (primary `observability.svc.plus` entrypoint) |
| **OpenCost** | Cluster & resource cost engine & UI | The production API computes resource costs from Hong Kong VictoriaMetrics Kubernetes metrics; the Mac UI calls the production API |

#### Datasource and Dashboard Baseline Alignment

| Signal | Online Datasource (in-cluster Service) | Isolated Historical Replay Datasource |
| --- | --- | --- |
| Metrics | Local VictoriaMetrics Prometheus-compatible query endpoint (`http://observability-observability-stack-victoria-metrics:8428`) | Local isolated recovery instance (independent UID) |
| Logs | Local VictoriaLogs query endpoint (`http://observability-observability-stack-victoria-logs:9428`) | Local isolated recovery instance (independent UID) |
| Traces | Local VictoriaTraces Jaeger-compatible endpoint (`http://observability-observability-stack-victoria-traces:10428/select/jaeger`) | Local isolated recovery instance (independent UID) |

Migration and reconstruction must preserve the UIDs, folder structure, template variables, panel queries, and datasource UID baseline of all **23 core Grafana Dashboards**.

### 5.3 Client Deployment Topologies (macOS OrbStack and Home-Lab WSL2/K3s)

#### 1. OpenCost Deployment Boundary (Aligned 2026-12-14 with GitOps Declarations)

> **Declaration ≠ runtime acceptance**. The statuses below come from merged GitOps PRs and do not imply connectivity or billing-output acceptance has completed on OrbStack or production.

- **OpenCost workloads in the production cluster (`prod-k3s-v6-ulhost`) are stopped**: GitOps [PR #1154](https://github.com/ai-workspace-infra/gitops/pull/1154) removed the production OpenCost API, MCP, Flagger, and short-retention metrics instance from Flux inventory; `services/prod-k3s-v6-ulhost/opencost/kustomization.yaml` retains only the namespace. **Do not describe the production OpenCost API as live.**
- **Home-Lab / macOS OrbStack (`dev-k3s-v6`) is the current declared host for OpenCost**: After GitOps [PR #1156](https://github.com/ai-workspace-infra/gitops/pull/1156)–[#1164](https://github.com/ai-workspace-infra/gitops/pull/1164) merged, `services/homelab/opencost` declares the OpenCost HelmRelease (chart `2.5.36`, `defaultClusterId: prod-k3s-v6-ulhost`), co-located namespace VictoriaMetrics, `archive-sync`, Vault/ESO, and the `https://opencost.svc.plus` Traefik Ingress (TLS + separate UI/MCP BasicAuth) plus Cloudflare ExternalDNS. Metrics isolate production cluster data by `k8s_cluster_name` so self-scraped local OrbStack metrics are not mixed in ([#1162](https://github.com/ai-workspace-infra/gitops/pull/1162)).
- **Production observability collection remains active**: cAdvisor/kubelet metrics still flow through the existing OTel Collector authenticated OTLP archive pipeline ([#1155](https://github.com/ai-workspace-infra/gitops/pull/1155)), decoupled from whether OpenCost workloads are running.
- **Billing gate remains open**: Ledger v1 records AWS CUR `opencost-cur` as `HEALTHY` but with `Executions: []` and `0` Athena rows. Enabling the CloudCost flag in Home-Lab declarations **does not** mean reconciled cost numbers are being produced; do not report CloudCost as accepted until real billing rows exist.
- **Implementable solutions**: [Observability Data Solution](../open-platform/solutions/observability-data-solution.md) · [Multi-Cloud FinOps and OpenCost Solution](../open-platform/solutions/multi-cloud-finops-opencost-solution.md) · [Solutions Collection v1.1](../open-platform/solutions/solutions-collection-v1-1.md)

#### 2. Always-On Home-Lab Node (Windows WSL2 / K3s + XConnect-One Private Network, Optional Extension)

When an always-on desktop or workstation acts as the Home-Lab compute node, a single-node K3s cluster can run in WSL2 (recommended ≥ 4 vCPU / 6 GiB verified by measured capacity acceptance), reusing the same GitOps directory structure, resolving `observability.svc.plus` and `obs-archive.svc.plus` over XConnect-One private DNS, and forwarding host port 443 traffic to WSL2 Ingress/Traefik. Before going live, this topology must separately verify One private-network connectivity, Vault/ESO credential sync, and measured RSS memory headroom under full load.

---

## 6. Reliability, Identity Permissions, and Security Governance

### 6.1 Identity Isolation and Credential Constraints

- **Three-way separation of duties and least privilege**: System administration identities (ops configuration and disaster recovery), non-root runtime workload identities (`victoria-archive`, OTel/Vector, Grafana/OpenCost), and independent audit/read-only identities are strictly isolated.
- **Read/write credential separation**: Write credentials for `obs-ingest.svc.plus` grant access only to the ingestion gateway path; read-only sync and query credentials for `obs-archive.svc.plus` must not hold write or delete permissions; S3 archive policies must never grant `DeleteObject` to workload identities.
- **Zero plaintext in Git**: Vault policies are scoped by path and action. No passwords, API keys, TLS private keys, or plaintext `kind: Secret` manifests may be committed to Git, static `Fluxgate` config, or container logs.

### 6.2 Disconnect Resilience and Key Observability Metrics

Production collectors enable bounded persistent queues to absorb transient network jitter or gateway maintenance; Home-Lab import jobs persistently record unfinished checkpoints and automatically resume after recovery. Daily operations and acceptance focus on these key metrics:

1. Pending queue backlog, retry counts, and drop counts for edge Vector / cluster OTel Collector;
2. Per-signal write success rate, `503` concurrency-saturation rejection rate, and flush latency on the Hong Kong gateway `obs-ingest.svc.plus`;
3. Hong Kong node root-disk utilization (verifying zero telemetry fallback to root disk), JuiceFS mount health, and SQLite metadata consistent-backup status;
4. Home-Lab / OrbStack pending batch backlog count, oldest unimported timestamp, import failure count, and latest queryable data watermark.

---

## 7. Delivery Ownership, Acceptance Gates, and Implementation Evolution

### 7.1 Repository and Component Delivery Ownership

| Repository / Team | Delivery Responsibilities |
| --- | --- |
| **VictoriaStack** | OTLP archive receiver (per-signal concurrency isolation and directory caching), batch format, SHA-256 verification, historical replay tools, and `obs-archive.svc.plus` read-only sync/listing APIs |
| **Playbooks** | Hong Kong node and edge host service deployment, Fluxgate config, unified Vector collection chain, JuiceFS mount, and `ansible-pull` configuration convergence |
| **GitOps** | Cluster declarations for `prod-k3s-v6`, `homelab-orbstack`, etc., HelmReleases (three Victoria engines, Grafana, OpenCost), datasource baselines, and Vault/ESO identity references |
| **Vault** | Write/read-only credential paths, policy boundaries, and OIDC / AppRole authorization |
| **Infrastructure / DNS / IaC** | Three-domain DNS (`obs-ingest` / `obs-archive` / `observability`), AWS S3 bucket and lifecycle, TLS certificates, and network policies |

### 7.2 Phased Implementation Status and Acceptance Gates

| Phase | Status | Acceptance Target |
| --- | --- | --- |
| **1. Data Ingestion Gateway (`obs-ingest.svc.plus`)** | **Implemented** | Fluxgate 443 connects directly to `victoria-archive-otlp` with built-in Basic Auth (`vmauth` and legacy dual stack removed); per-signal concurrency isolation and hourly directory cache are running |
| **2. Node & Cluster Collection Convergence** | **Implemented** | 7 online edge nodes (`hk-01`, `jp-01..05`, `us-01`) run Vector + `vector-otlp` batch reporting with zero errors; `prod-k3s-v6` uses `observability-otel-collector` instead of `vmagent` for unified OTLP reporting (billing remains on an independent path) |
| **3. Home-Lab OpenCost (`opencost.svc.plus`)** | **GitOps declarations merged; runtime pending acceptance** | [#1156](https://github.com/ai-workspace-infra/gitops/pull/1156)–[#1164](https://github.com/ai-workspace-infra/gitops/pull/1164) declare UI/API/MCP, Ingress/TLS/BasicAuth, and ExternalDNS; production OpenCost workloads were stopped by [#1154](https://github.com/ai-workspace-infra/gitops/pull/1154). Connectivity, authentication, and CUR/CloudCost output still await runtime acceptance |
| **4. JuiceFS Replacing S3FS Archive** | **Implemented** | Hong Kong node switched to JuiceFS `v1.4.2` (`obs-archive-jfs`, SQLite metadata + daily `juicefs dump` backup + AWS S3 `obs-archive-jfs/`); real-time three-signal batch writes are healthy; `s3fs` and `tmpfs` have been removed |
| **5. Hong Kong Archive Read & Production Metric Query** | **Archive read live; production query pending acceptance** | Hong Kong provides batch listing and download; a standalone production VictoriaMetrics instance provides short-term querying |
| **6. On-Demand Incremental Import & Isolated Historical Replay** | **Pending implementation** | Hong Kong continues archiving while local/Home-Lab is powered off; on startup it automatically resumes and backfills from checkpoint preserving original timestamps; supports isolated historical-window replay |
| **7. End-to-End Acceptance of 23 Grafana Dashboards** | **Pending acceptance** | After three-signal backfill from archive, verify end-to-end rendering across all 23 existing Dashboard UIDs and datasource UIDs, closing the loop together with the OpenCost cost views |

### 7.3 Related Delivery Records and References

- **Knowledge Base and Whitepapers (`ai-workspace-services/knowledge`)**:
  - Repository home: [ai-workspace-services/knowledge](https://github.com/ai-workspace-services/knowledge)
  - [Observability Data Ingestion, Archiving, and Storage-Compute Separation Whitepaper](observability-data-ingestion-archiving-whitepaper.md)
  - [Multi-Cloud FinOps and OpenCost Deployment Whitepaper Plan](../../../internal/ops/platform-delivery/observability/多云FinOps与OpenCost部署白皮书规划.md)
  - [Multi-Cloud FinOps Unified Resource and Cost Inventory Ledger (v1)](../../../internal/ops/platform-delivery/observability/多云FinOps统一资源与成本盘点台账-v1.md) (live read-only baselines across all AWS regions, Akamai/Linode, and 4 GCP/AI Studio accounts, manual UCloud ledger items, and permission/billing gaps)
  - [SIT-K3S-V6 Host Migration and DNS Cutover Runbook](../open-platform/platform-delivery/sit-k3s-v6-host-migration-and-dns-cutover-runbook.md)
  - [Grafana Missing Dashboard Investigation and Recovery Plan](../../../internal/ops/platform-delivery/observability/Grafana面板丢失排查与恢复规划.md)
  - Related documentation PRs: [PR #466](https://github.com/ai-workspace-services/knowledge/pull/466) · [PR #467](https://github.com/ai-workspace-services/knowledge/pull/467) · [PR #468](https://github.com/ai-workspace-services/knowledge/pull/468) · [PR #469](https://github.com/ai-workspace-services/knowledge/pull/469)

- **GitOps Declarations and Deployment Configs (`ai-workspace-infra/gitops`)**:
  - Repository home: [ai-workspace-infra/gitops](https://github.com/ai-workspace-infra/gitops) · [Flux Environment Entrypoint Guide (`README.md`)](https://github.com/ai-workspace-infra/gitops/blob/main/README.md)
  - Home-Lab (`dev-k3s-v6`) declaration directories: [Flux Entrypoint](https://github.com/ai-workspace-infra/gitops/tree/main/environments/clusters/dev-k3s-v6) · [OpenCost](https://github.com/ai-workspace-infra/gitops/tree/main/services/homelab/opencost) · [ExternalDNS](https://github.com/ai-workspace-infra/gitops/tree/main/services/homelab/external-dns) · [Flagger](https://github.com/ai-workspace-infra/gitops/tree/main/services/homelab/flagger) · [External Secrets](https://github.com/ai-workspace-infra/gitops/tree/main/services/homelab/external-secrets)
  - Production cAdvisor collection declaration: [services/prod-k3s-v6-ulhost/observability-prod/otel-collector.yaml](https://github.com/ai-workspace-infra/gitops/blob/main/services/prod-k3s-v6-ulhost/observability-prod/otel-collector.yaml)
  - Archiving and dual-track observability PRs: [PR #1095](https://github.com/ai-workspace-infra/gitops/pull/1095) · [PR #1097](https://github.com/ai-workspace-infra/gitops/pull/1097) · [PR #1098](https://github.com/ai-workspace-infra/gitops/pull/1098) · [PR #1121](https://github.com/ai-workspace-infra/gitops/pull/1121) · [PR #1126](https://github.com/ai-workspace-infra/gitops/pull/1126) · [PR #1136](https://github.com/ai-workspace-infra/gitops/pull/1136)
  - Home-Lab OpenCost, archive hardening, and `opencost.svc.plus` release PRs: [PR #1154](https://github.com/ai-workspace-infra/gitops/pull/1154) · [PR #1155](https://github.com/ai-workspace-infra/gitops/pull/1155) · [PR #1156](https://github.com/ai-workspace-infra/gitops/pull/1156) · [PR #1157](https://github.com/ai-workspace-infra/gitops/pull/1157) · [PR #1158](https://github.com/ai-workspace-infra/gitops/pull/1158) · [PR #1159](https://github.com/ai-workspace-infra/gitops/pull/1159) · [PR #1160](https://github.com/ai-workspace-infra/gitops/pull/1160) · [PR #1161](https://github.com/ai-workspace-infra/gitops/pull/1161) · [PR #1162](https://github.com/ai-workspace-infra/gitops/pull/1162) · [PR #1163](https://github.com/ai-workspace-infra/gitops/pull/1163) · [PR #1164](https://github.com/ai-workspace-infra/gitops/pull/1164)

- **Related Infrastructure and Operations Repositories**:
  - Hong Kong archive receiver source (`VictoriaStack`): [deployment/victoria-archive](https://github.com/ai-workspace-infra/VictoriaStack/tree/main/deployment/victoria-archive) · [PR #1](https://github.com/ai-workspace-infra/VictoriaStack/pull/1) · [PR #5](https://github.com/ai-workspace-infra/VictoriaStack/pull/5) · [PR #6](https://github.com/ai-workspace-infra/VictoriaStack/pull/6) · [PR #7](https://github.com/ai-workspace-infra/VictoriaStack/pull/7)
  - Host and edge collection configs (`playbooks`): [ai-workspace-infra/playbooks](https://github.com/ai-workspace-infra/playbooks) · [PR #1094](https://github.com/ai-workspace-infra/playbooks/pull/1094) · [PR #1095](https://github.com/ai-workspace-infra/playbooks/pull/1095) · [PR #1096](https://github.com/ai-workspace-infra/playbooks/pull/1096)
  - Operations Runbook documentation (`docs`): [ai-workspace-infra/docs](https://github.com/ai-workspace-infra/docs)
