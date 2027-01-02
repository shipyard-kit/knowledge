---
title: OpenplatForm Delivery Architecture
description: "Purpose: Overall architecture for Open Platform base runtime environments, multi-environment delivery, traffic governance, and observability. Defines cross-repository and cross-environment collaboration boundaries; see the five reference documents at the end for implementation specifics and point-in-time status. Status boundary: This document is a target architecture and release contract, not proof that all components are deployed, reconciled, or accepted."
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# OpenplatForm Delivery Architecture

> **Purpose:** Overall architecture for Open Platform base runtime environments, multi-environment delivery, traffic governance, and observability. This document defines cross-repository and cross-environment collaboration boundaries; specialized implementations and point-in-time status are governed by the five reference documents at the end.
>
> **Status Boundary:** This document is a target architecture and release contract; it does not imply all components are deployed, reconciled, or accepted. GitOps counts are planning baselines, and V6 runtime facts follow the latest records at the top of its status archive. Changes to this document are documentation-only.

> **Current V6 Runtime Status and Cutover Complete (2026-11-06):** Live smooth cutover from Caddy to **Traefik + Flux + Flagger** is complete. The Caddy Deployment has been scaled to 0 and retired from Ingress declarations, with 80/443 traffic fully served by Traefik. PROD-K3S-V6 platform domains (`console.svc.plus`, `accounts.svc.plus`, `billing.svc.plus`, `vault.svc.plus`, `observability.svc.plus`, `xworktech.com`) all serve traffic normally via Traefik IngressRoute and valid certificate chains. Canary progressive delivery is ready (Flagger evaluates analysis using `traefik_service_requests_total` metrics scraped by VictoriaMetrics). Architecture implementation and release drills strictly enforce the security red lines of "zero destructive DB DDL (No DB Change)" and "unified credential injection via Vault / ESO."

## 1. Design Goals and Principles

The platform uses a single declarative delivery model to connect infrastructure, node initialization, cluster configuration, business releases, and runtime observability while preserving environment and service-unit isolation.

- **Declaration-driven:** GitOps provides environments, targets, dependencies, and non-sensitive version references; IaC manages cloud resources, DNS, state, and authoritative CMDB; Playbooks executes host, cluster identity, service, and data operations; Platform-Orchestrator manages inputs, authorization, dispatch, waits, and receipts; Artifacts builds and publishes immutable artifacts.
- **Separation of responsibilities:** Do not duplicate the owner of the same resource or service across repositories; Flux adopts declared resources inside K3s. Orchestrator handoff success does not equal Flux reconciliation or business acceptance success.
- **Independent promotion:** SIT, UAT, and PROD each use isolated targets, credentials, data baselines, and entry gates. Passing one environment never automatically promotes another.
- **Pinned versions:** Every run resolves and records the full commit SHA of each base repository; application images and Charts use verified immutable digests/versions. Updating one service never advances independent GitRepository source pins for other units.
- **Progressive change:** Verify first, then cut over by service unit; keep the original service, data writer, and rollback path intact until the corresponding cutover is separately accepted.

## 2. Base Runtime Environments

### 2.1 Environment Matrix V1.1

The table below gives the Selfhost/K3s target baseline across all three environments. UAT also permits Serverless hosting; that path is delivered by its cloud service and service owners and does not require K3s, Traefik, or Flagger. Actual components and runtime state must be proven by pinned configuration and receipts.

| Layer | SIT | UAT (K3s) | PROD (K3s) |
| --- | --- | --- | --- |
| Kubernetes | K3s | K3s | K3s |
| GitOps | Flux CD | Flux CD | Flux CD |
| Ingress Gateway | Traefik | Traefik | Traefik |
| Feature Lanes | Namespace-per-Feature | Disabled | Disabled |
| Release Control | Flux + CI | Flux + Flagger | Flux + Flagger |
| Release Mode | Feature SIT / Blue-Green | Blue-Green / Canary | Blue-Green / Canary |
| Metrics | vmagent → VictoriaMetrics | Same | Same |
| Logs | Vector → VictoriaLogs | Same | Same |
| Tracing | OTel → VictoriaTraces | Same | Same |
| Visualization | Grafana | Grafana | Grafana |
| External Observability | DataKit | DataKit | DataKit |

The primary observability backend standardizes on Victoria Stack (VictoriaMetrics, VictoriaLogs, VictoriaTraces) and Grafana. DataKit serves as an independent parallel collection and export pipeline to Guance Cloud; deduplicate by target and signal without deploying a second full monitoring storage backend. Flagger is enabled per service fit, driving decisions from verified routing integration and fresh metrics.

| Layer | Target Components | Responsibility Boundary |
| --- | --- | --- |
| Infrastructure | Multi-cloud IaC, CMDB, DNS, isolated state & storage | Cloud resources, networking, nodes, and authoritative resource facts |
| OS / Runtime | Linux, containerd, K3s | Playbooks initializes hosts and clusters; system admin, business runtime, and audit identities are separated |
| GitOps control plane | Flux CD, Kustomize, HelmRelease | Continuously reconciles declared cluster resources and versions |
| Ingress | Traefik Proxy | Unified HTTP(S) entrypoint for SIT / UAT / PROD; routes to cluster Services |
| Progressive delivery | Flagger (as needed) | Controlled Canary/Blue-Green decisions in UAT/PROD; does not proxy user requests |
| Identity / secrets | Vault, External Secrets Operator, Kubernetes RBAC, TLS | Short-lived identities, least privilege, and controlled Secret sync; GitOps stores only non-sensitive refs |
| Database | PostgreSQL | Per-service credentials and data boundaries; admin, business R/W, and read-only audit permissions separated |
| Main observability | Grafana, VictoriaMetrics, VictoriaLogs, VictoriaTraces | Primary storage, querying, and visualization for metrics, logs, and traces |
| Collection | vmagent, Vector, OpenTelemetry Collector, Guance DataKit | Divided by signal and target; avoid unintentional duplicate collection of the same signal |
| Delivery | GitHub Actions, Platform-Orchestrator, Artifacts | Validates and orchestrates delivery, produces pinned artifacts, aggregates traceable receipts |

Target deployments should separately declare HelmReleases for Traefik, Flagger, Grafana, Victoria Stack, vmagent, Vector, and DataKit, reusing existing service units and Flux hierarchy without building a parallel control plane. Whether components actually exist, Chart capabilities, and effective configuration must be verified against the pinned GitOps commit and runtime evidence.

### 2.2 GitOps Planning Baseline

The existing PROD-K3S-V6 plan calls for **6 GitRepositories, 9 Flux Kustomizations, and 8 HelmReleases**. These are target graph counts, not ready counts for a given run. The historical initial bootstrap receipt was 6/6/7; newly added ESO/TLS prerequisite graphs in the V6 archive must not be conflated with that historical receipt as a single acceptance.

All six sources share the GitOps repository URL but independently pin configuration versions; the root Kustomization uses the stable root name `prod-k3s`, manages only the root graph, and sets `wait: false`. Sub-units reconcile and report health independently in their own namespaces. HelmReleases belong to service units and do not require a 1:1 mapping to top-level Kustomizations.

| Service Unit | Target Responsibility |
| --- | --- |
| `config-prod` | Stable management root, ESO, and cluster prerequisites |
| `vault-prod-config` | Vault, TLS identity, and synchronization |
| `postgresql-prod-config` | PostgreSQL |
| `observability-prod-config` | Grafana, Victoria Stack, and collectors |
| `web-saas-prod-config` | Web SaaS business services |
| `ingress-prod-config` | Traefik and Flagger |

On 2026-11-06, full cutover to Traefik Ingress completed live (80/443 ServiceLB bound to `traefik-ingress`, legacy `caddy-ingress` scaled to 0 and stopped). Full-chain TLS termination uses wildcard `console-tls` and brand certificates synced by Vault + ESO, with internal TLS skip enabled when proxying Vault (`insecureSkipVerify: true` to resolve IP SAN mismatch). Both the Flagger canary controller and VictoriaMetrics metrics pipeline (ClusterIP exposing port 9100 to scrape Traefik status) are ready, establishing a closed loop for Release-Tag-triggered progressive canary delivery and automated health observation for stateless Web SaaS services (`accounts`, `console`).

## 3. Unified Platform Architecture

### Overview

```mermaid
flowchart TB
    GH["GitHub: Feature / PR / main / Release"] --> ORCH["Platform-Orchestrator: Authorization & Orchestration"]
    ORCH --> IAC["IaC: Cloud Resources & CMDB"]
    ORCH --> PB["Playbooks: Host, K3s & Service Ops"]
    GO["GitOps: Target Declarations & Version Pins"] --> FLUX["Flux CD: Continuous Reconciliation"]
    ART["Artifacts: Immutable Images & Charts"] -. Pinned Artifact Refs .-> GO
    IAC --> RUNTIME["SIT / UAT / PROD Runtime Environments"]
    PB --> RUNTIME
    FLUX --> RUNTIME
    RUNTIME --> EDGE["Traefik Unified Entrypoint"] --> APP["Business Services"]
    FLAGGER["Flagger: On-Demand Progressive Delivery"] -. Traffic Decisions .-> EDGE
    APP -. Metrics / Logs / Traces .-> OBS["Grafana + Victoria Stack"]
    APP -. Parallel Collection .-> DK["DataKit → Guance Cloud"]
    OBS -. Release Metrics .-> FLAGGER
```

The overview diagram shows collaboration across the five repositories, runtime environments, ingress, progressive delivery, and observability. Solid lines indicate delivery/reconciliation flow; dashed lines indicate artifact references, telemetry data, or control decisions. Detail diagrams expand key chains; business HTTP traffic flows through Traefik to Services, Flux is the configuration reconciler, and Flagger is a release controller rather than a request proxy.

### Detail 1: Five-Repository Responsibilities and Delivery Control Chain

```mermaid
flowchart LR
    GH["GitHub Feature / PR / Release"] --> ORCH["Platform-Orchestrator<br/>Inputs, Auth, DAG, Receipts"]
    ORCH --> IAC["IaC<br/>Cloud Resources, DNS, State, CMDB"]
    ORCH --> PB["Playbooks<br/>Host, Identity, K3s, Service & Data Ops"]
    GO["GitOps<br/>Env Targets, Version Pins, Flux Declarations"] --> FLUX["Flux CD<br/>Continuous Reconciliation"]
    ART["Artifacts<br/>Pinned Image / Chart Digests"] -. Immutable Artifact Refs .-> GO
    IAC --> CMDB["Target Resources & CMDB Facts"] --> PB
    FLUX --> K3S["K3s Cluster Resources"]
    PB --> HANDOFF["Host & Flux Handoff Receipts"] --> FLUX
```

IaC owns cloud resources and CMDB, Playbooks owns host, identity, service, and data operations, GitOps declares desired cluster state, and Flux executes continuous reconciliation. Orchestrator handles authorization, dispatch, and verification of owner receipts without duplicating execution logic in the orchestration layer. CI or handoff success cannot substitute for Flux/business runtime acceptance.

### Detail 2: SIT, UAT, and PROD Release and Traffic Chains

```mermaid
flowchart TB
    subgraph SIT["SIT: Feature Isolation"]
      FEATURE["GitHub Feature ID / PR Candidate"] --> FSOURCE["Flux CD"] --> FNS["Feature Namespace"]
      FNS --> TEDGE["Traefik"] --> TE2E["E2E"]
    end
    subgraph UAT["UAT: K3s Path; Serverless Also Supported"]
      UCAND["Frozen Candidate"] --> UFLUX["Flux CD"] --> UFLAG["Flagger (when applicable)"]
      UFLAG --> UEDGE["Traefik"] --> UAPP["Primary / Canary"]
    end
    subgraph PROD["PROD: K3s"]
      RELEASE["Release + Immutable Digest"] --> PFLUX["Flux CD"] --> PFLAG["Flagger (when applicable)"]
      PFLAG --> PEDGE["Traefik"] --> PAPP["Primary / Canary"]
    end
    METRICS["vmagent → VictoriaMetrics"] -. Health / SLO Evaluation .-> UFLAG
    METRICS -. Health / SLO Evaluation .-> PFLAG
    PFLAG -. Ramp or Abort Decision .-> PEDGE
```

SIT deploys an isolated Namespace per Feature ID and runs E2E through Traefik. UAT can use Serverless or K3s; the diagram expands the K3s path. Flagger in UAT/PROD controls progressive rollout based on verified, fresh metrics while live traffic stays on Traefik; Flagger is not enabled for incompatible services.

### Detail 3: Primary Observability and Parallel Collection Chains

```mermaid
flowchart LR
    APP["Nodes / Kubernetes / Traefik / Apps"]
    APP -->|metrics| VMAGENT["vmagent"] --> VM["VictoriaMetrics"]
    APP -->|logs| VECTOR["Vector"] --> VL["VictoriaLogs"]
    APP -->|traces| OTEL["OpenTelemetry Collector"] --> VT["VictoriaTraces"]
    APP -. On-Demand Parallel, Deduped by Signal .-> DK["DataKit"] --> GUANCE["Guance Cloud"]
    VM --> GRAFANA["Grafana"]
    VL --> GRAFANA
    VT --> GRAFANA
    VM -. Release Metric Queries .-> FLAGGER["Flagger"]
```

Victoria Stack is the primary observability storage, with Grafana providing unified querying and visualization. DataKit collects/exports independently to Guance Cloud without forwarding through Grafana and without deploying a second primary store. Define owner, labels, filtering, sampling, and scope before enabling duplicate collection.

## 4. Environment and Release Model

### 4.1 SIT: Feature-Based Isolation

Fixed SIT chain:

`GitHub Feature ID → Flux CD → Feature Namespace → Traefik → E2E`

A Feature ID ties together Issue/task, PR head and baseline commits, artifact tag and digest, Chart/config versions, and data baseline. After the orchestrator verifies candidate and SIT target, Flux deploys into an isolated Feature Namespace, Traefik provides isolated routing, and E2E validates that candidate. A feature ref or green CI alone does not authorize deployment or constitute acceptance. SIT credentials are isolated from UAT/PROD; Feature cleanup follows resource inventory and retention policy.

### 4.2 UAT: Two Hosting Modes

UAT supports two choices:

1. **Serverless:** Uses UAT-specific identities, networking, secrets, and data baseline, deploying pinned artifacts via respective service owners for acceptance.
2. **K3s:** Uses the unified Traefik entrypoint, Flux CD declarative delivery, and Flagger progressive delivery. Flagger is enabled only when the selected service, metrics, and traffic model fit.

Acceptance runs after pinning both candidate and configuration. UAT success does not imply identical production resources, identities, or data state; compare target deltas, release records, and production gates before promoting.

#### UAT Serverless Credential Paths

The table below lists Vault KV logical paths referenced in existing Serverless delivery docs. Path and field existence, active consumers, and read grants for current identities must be verified separately in Vault; no secret values are included.

| Service | Vault KV Logical Path | Documented Purpose |
| --- | --- | --- |
| Cloudflare | `kv/uat/serverless/cloudflare` | Cloudflare account and API token for edge service delivery |
| GCP Cloud Run | `kv/uat/serverless/gcp` | GCP Workload Identity Provider and deployment Service Account |
| Supabase | `kv/uat/serverless/supabase` | Supabase project identifier and database connection contract |

#### UAT Serverless Integration Relationships and Readiness

GitHub Actions is the unified entrypoint; GitOps pins target configuration for the run; IaC manages GCP/Cloudflare cloud resources and resource receipts; Playbooks/database owners execute explicitly authorized data operations. Each service has a distinct credential chain—authentication success for one never proves the other two are ready.

```mermaid
flowchart LR
  GH["GitHub Actions<br/>Pinned Source & Artifact Versions<br/>id-token: write"] --> VAULT["Vault JWT role<br/>Bound to repo / workflow / environment"]
  GO["Pinned GitOps commit<br/>Targets, projects, regions, domains, WIF subjects"] --> IAC["IaC owner"]
  VAULT -->|WIF provider + Service Account| IAC
  IAC --> GCP["GCP Cloud Run / Artifact Registry"]
  VAULT -->|Scoped Cloudflare API token| CF["Cloudflare owner<br/>Workers / Pages / DNS"]
  VAULT -->|Supabase runtime/data credential refs| DB["Supabase data owner<br/>checkpoint / schema / migration"]
  GH -->|Targets & immutable artifact tags| IAC
  GH -->|Service versions & DNS mode| CF
  GH -->|Explicit operation| DB
```

| Integration | Identity and Config Source | Execution Boundary and Gate Check |
| --- | --- | --- |
| GitHub → Vault | GitHub Actions requests a short-lived OIDC token; Vault JWT role authorizes by exact repository, workflow/ref, and GitHub Environment claims. KV paths are readable only by authorized roles. | Jobs declare only the required `id-token: write`; never pass Vault tokens, Cloudflare tokens, or service credentials as workflow inputs, plaintext variables, or log output. Successful Vault login only proves the GitHub→Vault identity chain works. |
| GitHub/Vault → GCP | GitOps OIDC declaration provides `repository`, `subjects`, pool/provider, audience, project, and state identity. IaC configures GCP Workload Identity Federation from it; runtime reads `GCP_WORKLOAD_IDENTITY_PROVIDER` and `GCP_SERVICE_ACCOUNT_EMAIL` from Vault and exchanges short-lived creds via `google-github-actions/auth`. | Provider attribute condition, service-account IAM binding, and GitOps `repository`/subjects must match exactly; grant only least-privilege permissions in the target project. Never use long-lived Service Account JSON keys. IaC must complete identity preflight and resource receipts before Cloud Run deploys. |
| GitHub/Vault → Cloudflare | `kv/uat/serverless/cloudflare` supplies Cloudflare account ID and API token; the GitHub job reads them via Vault JWT identity and passes them to IaC's Cloudflare provider operation. | Token is scoped to target account/zone and required resource permissions; Workers, Pages, edge gateway, and domain ops are run by respective owners. `dns_mode=none` must perform zero DNS writes; other DNS modes must match environment, target, and authorization. |
| GitHub/Vault → Supabase | `kv/uat/serverless/supabase` holds project identifier and DB connection contract; sensitive connection material is read only at runtime by the database owner. | Explicit `operation` selects checkpoint, init, schema change, or migration. Standard `deploy` never initializes an empty database or migrates automatically; schema/data changes are executed by the database owner with backup, target identity, and reviewed migrations. |

The current Serverless mainline is organized as `Resolve → IaC → Deploy → Migrate/Configure → Verify`. If the IaC stage fails, Cloud Run, Cloudflare, and Supabase downstream stages must stay unexecuted; never skip IaC or fabricate success receipts to proceed. `Verify` checks real owner receipts and runtime behavior—Resolve/CI passing does not complete service acceptance.

#### UAT Serverless GCP Bootstrap TL;DR

`GCP_WORKLOAD_IDENTITY_PROVIDER` is the full resource name of the Google Workload Identity Provider, not a short name or random token:

```text
projects/<PROJECT_NUMBER>/locations/global/workloadIdentityPools/<POOL_ID>/providers/<PROVIDER_ID>
```

Minimal flow:

1. Create or verify the Workload Identity Pool and OIDC Provider in the target GCP project with issuer `https://token.actions.githubusercontent.com/`; attribute mappings and workflow/repository conditions must match the GitHub Actions workflow. The `repository` and all `subjects` in the GitOps OIDC declaration must point to `ai-workspace-infra/Platform-Orchestrator`, which actually runs the workflow—do not retain legacy `ai-workspace-infra/platform-ops-toolkit` subjects.
2. Confirm the provider state is `ACTIVE` and the deployment Service Account has the minimal required resource permissions.
3. From an up-to-date `main` checkout of Platform-Orchestrator, in a terminal authenticated with `gcloud` and Vault admin access, run:

   ```bash
   export VAULT_ADDR=https://vault.svc.plus
   export PROJECT_ID="open-platform-uat"
   export POOL_ID="github-actions"
   export PROVIDER_ID="github"
   export REPOSITORY="ai-workspace-infra/Platform-Orchestrator"

   bash scripts/vault/bootstrap_shared_gcp_roles.sh --apply --write-runtime --runtime-environment uat
   bash scripts/vault/bootstrap_shared_gcp_roles.sh --check --write-runtime --runtime-environment uat
   ```

   The script automatically fetches the project number and generates the provider resource name and default Service Account. `--apply` updates the listed shared JWT roles/policies and patches the two fields in `kv/uat/serverless/gcp`; the KV record must already exist. `REPOSITORY` is an operator context variable and is not used by the current script to configure GCP trust conditions. Generating the resource name does not prove the provider exists or passes verification.
4. Re-run the UAT Serverless orchestration, confirm IaC owner GCP OIDC authentication succeeds, then verify Cloud Run, Cloudflare, DNS (unchanged if `none`), and runtime owner receipts.

Failure boundary: `invalid_target` usually means the provider does not exist, is disabled, has a wrong project number/pool/provider path, or the Vault KV value is stale. Never substitute Service Account keys, placeholder successes, or green CI for runtime acceptance. Vault tokens, private keys, and real provider values must never be written into Git, docs, or chat logs.

#### UAT Serverless Cloudflare Reservation

Current runtime path:

```text
kv/uat/serverless/cloudflare
```

Used for Cloudflare account, API token, and reviewed edge delivery configuration. Cloudflare Worker, Pages, and DNS operations must be performed by their respective owners; Orchestrator only passes targets, delivery scope, and DNS mode and verifies owner receipts. When `dns_mode=none`, DNS must not be modified. API tokens must never appear in Git, workflow logs, or delivery receipts.

#### UAT Serverless Supabase Reservation

Current runtime path:

```text
kv/uat/serverless/supabase
```

Used for Supabase project identifier, DB connection contract, and controlled database operation inputs. Initialization, schema changes, and migrations must be run by Playbooks/database owners under an explicit `operation`; standard application deploys must never implicitly run data migrations. Source read-only, target write, and admin credentials must be separated; connection strings and passwords are read only at runtime and never written to declarations, logs, or receipts.

The KV v2 API path inserts `data/` after the mount point, e.g. `kv/data/uat/serverless/supabase`; it references the same record as the logical path in the table. Service owners request least privilege per purpose and never write secrets into GitOps, logs, or delivery receipts. Documenting a path does not imply that environment is deployed or accepted.

### 4.3 PROD: Controlled Progressive Delivery

PROD uses `GitHub Release → Flux CD → Flagger (when applicable) → Traefik → Primary / Canary`. Traefik provides the stable entrypoint while Flagger incrementally shifts weights using verified success-rate, latency, and SLO metrics; Blue/Green or Canary is chosen by service risk, routing capability, and rollback characteristics. Automatic rollout is prohibited if metrics are unavailable, stale, or have unverified query semantics.

Release records bind business scope, immutable artifact digest, Chart/config version, source commit, target environment, and candidate fingerprint. Production workflow identities must satisfy Vault OIDC environment authorization; app tags do not alter workflow OIDC refs. Stable versions are append-only and never mutated.

Rollbacks follow change type: stateless, backward-compatible apps can revert to retained artifacts; database schema, data, Vault Raft, and other persistent volume changes require compatible strategies and separate recovery plans. Code rollback does not equal data rollback.

## 5. Traefik, Flagger, and Service Boundaries

- Traefik is the unified cluster ingress for SIT, UAT K3s, and PROD, handling TLS termination (per declared cert scheme), Host/path routing, and Service load balancing; it does not manage cloud DNS, certificate secret sources, or app release versions.
- Flagger controls progressive delivery for supported services by adjusting Canary traffic through declared route integrations and querying metrics; it does not adopt all services or replace Flux desired-state management.
- Traefik and Flagger controllers are managed by the Ingress service unit; business units own their respective Canary/release declarations. Ingress infrastructure upgrades and business release versions are pinned independently.
- Blue-green cutover requires keeping the previous version available and verifying route rollback; Canary abort keeps traffic on the stable version and preserves failure evidence. Single-node resource and capacity constraints may cause restart windows—zero downtime cannot be promised in advance.

## 6. Observability and Collection Deduplication

Primary observability is provided by Grafana with VictoriaMetrics, VictoriaLogs, and VictoriaTraces; Grafana queries primary storage and does not act as a collector. Metrics needed for release decisions flow from vmagent into VictoriaMetrics, where Flagger queries compatible endpoints after verifying data freshness, labels, and metric semantics.

| Signal | Primary Collection Path | Primary Backend | DataKit Parallel Path |
| --- | --- | --- | --- |
| Node, Pod, Traefik, app metrics | vmagent / target exporters | VictoriaMetrics | Enable only when targets and metric scope are explicit |
| Kubernetes and app logs | Vector | VictoriaLogs | Select sources as needed to avoid duplicate full ingestion |
| Application traces | OpenTelemetry Collector | VictoriaTraces | Onboard only after protocol, attributes, and sampling policy are verified |

DataKit connects to Guance Cloud as an independent parallel observability channel—not forwarded by Grafana and requiring no second primary store. Before enabling a second collection path for the same target or signal, define owner, labels, filtering, sampling, retention, and ingestion cost to prevent duplication and high-cardinality blowup. Component protocols, Chart capabilities, and capacity must be verified at pinned versions.

### Agent Proxy Monitoring Auth Bootstrap TL;DR

Vector on Agent Proxy nodes uses `user` and `password` from Vault KV v2 data path `kv/data/CICD/observability` as remote-write monitoring credentials. All Agent Proxies share one Vault AppRole, while each node receives a separate SecretID. That role reads only that business secret path plus self-lookup and self-renewal permissions.

Complete the following steps **before** deploying or updating Agent Proxy Vector collection configs:

1. Pin and review the Platform-Orchestrator version containing the monitoring AppRole bootstrap script, plus the GitOps version containing the corresponding policy and workload identity declarations. Confirm Vault's `approle` auth mount is enabled; the script does not create that mount.
2. From the Platform-Orchestrator checkout, using a short-lived Vault admin session authorized to manage roles and policies, point `GITOPS_ROOT` to the reviewed GitOps checkout:

   ```bash
   export VAULT_ADDR=https://vault.svc.plus
   export GITOPS_ROOT="/path/to/reviewed/gitops"
   # Obtain a short-lived VAULT_TOKEN in a controlled session; never write tokens into docs or shell history.
   : "${VAULT_TOKEN:?Requires an authenticated short-lived Vault admin token}"

   python3 -m pip install -r scripts/vault/requirements.txt
   python3 scripts/vault/bootstrap_agent_proxy_observability_approle.py --apply
   python3 scripts/vault/bootstrap_agent_proxy_observability_approle.py --check
   ```

   `--apply` creates only missing dedicated roles and policies; if existing config diverges from declarations, the script stops for inspection. `--check` verifies roles and policies in Vault without issuing node SecretIDs.
3. Through controlled bootstrap, issue and distribute a unique SecretID and shared RoleID to each node under root-readable `/run/agent-proxy-vector-auth/role-id` and `/run/agent-proxy-vector-auth/secret-id` with mode `0600`. The declared SecretID TTL is currently 24 hours and must be re-injected before expiry and after node reboot; this distribution and refresh mechanism must be in place before enabling the dependent Vector config.
4. Deploy the Playbooks collection role using Terraform CMDB's `agent_proxy` group, setting on the controller side:

   ```bash
   export VAULT_ADDR=https://vault.svc.plus
   export AGENT_PROXY_VECTOR_VAULT_KV_PATH=kv/data/CICD/observability
   ```

   The node's Vault Agent authenticates via AppRole, reads `user` and `password` from KV, and writes them to a restricted `/run` file. Vector reads remote-write auth from that file; Agent refreshes KV every 5 minutes by default, and a scheduled job compares credentials—validating config and restarting Vector on change. Credentials must never appear in command output, logs, or delivery receipts.
5. Using the real node identity, verify that the target path read succeeds and adjacent secret reads are denied; then verify Vault Agent and Vector service health, the remote-write receiver, and fresh metrics in Grafana. Role existence or script `--check` passing does not replace live collection acceptance.

The bootstrap script, GitOps declarations, and Playbooks role remain pending coordinated changes; merging, role creation, SecretID distribution, and live node acceptance must each be verified separately—never assume they are active solely from this document.

## 7. Identity, Secrets, Networking, and Data Protection

| Control Domain | Responsibility Boundary | Minimum Acceptance Criteria |
| --- | --- | --- |
| Linux / Host Identity | Separate admin, day-to-day operator, and audit identities; business processes run under dedicated non-root service accounts | Live login and permission verification; auditor reads authorized state and is denied write/escalation/admin-secret reads |
| Vault / ESO | Vault manages short-lived identities and policies; ESO syncs needed Secrets per env and service; GitOps stores only non-sensitive refs | Verify repo/workflow/ref, role, path, and ServiceAccount; authorized paths allowed, adjacent paths denied; no secrets in logs or receipts |
| Kubernetes / Flux | Flux reconciles from GitOps declarations; cluster operator and auditor use separate RBAC | Check allow/deny under real identities; auditor has no write, exec, Secret read, or escalation rights; record source and live versions |
| PostgreSQL | Separate admin/DDL, per-service business DML, and read-only audit | Business creds access only needed schemas/objects; audit uses authorized views and verifies write denial; migrations separately verify backup/restore |
| Network / TLS | IaC owns cloud networking and DNS; Traefik owns explicitly approved business entrypoints; certs delivered via controlled identity and sync | Verify Host/path, TLS/SNI, cert chain, and rollback route; cluster API, database, and admin planes are not publicly exposed |
| state / Persistent Data | IaC state, data disks, PVCs, and DB data managed separately per target; change owners keep recovery paths | Verify resource/volume identity, active writer, backups, and restore; never format, overwrite, rebuild, or switch writer ownership before verification |

The table summarizes cross-layer controls; detailed identity configs, K3s roles, and V6 runtime evidence live in the five reference documents below.

- **Three-power separation:** System admin identity handles required administration and recovery, never routine business processes; each service uses an independent least-privilege identity moving toward rootless; audit identity is strictly read-only via system permissions, never proven by script convention or admin impersonation.
- **Secrets:** Vault and ESO deliver Secrets via short-lived, scoped identities. GitOps holds non-sensitive references; workflows, logs, artifacts, and receipts contain no secret values. SIT/UAT/PROD Vault roles, paths, Kubernetes service accounts, and certs are isolated per environment.
- **Cluster access:** Kubernetes root/operator/auditor and Linux OS users are distinct authorization planes. Verify RBAC allow and deny per resource and verb; auditor may never exec, write resources, read Secrets, or escalate.
- **Database:** Separate PostgreSQL admin/DDL, business DML, and audit read identities; business identities access only required schemas/objects, and audit prefers authorized views. Application connections must never use database superuser rights.
- **Networking:** Cluster API, database, and Vault admin planes stay on controlled management/cluster networks; never expose admin ports or databases for acceptance convenience. Traefik exposes only explicitly approved business entrypoints.
- **Stateful data:** Preserve boundaries for independent IaC state, node data disks, and PVCs. Before changing or migrating, verify actual writer, backup/restore, volume identity, and rollback scope; never fix reconciliation failures by rebuilding, formatting, or overwriting unverified persistent data.

## 8. Resource Capacity and Single-Node Boundaries

The 2 vCPU / 4 GB spec in the V6 archive is the chosen candidate sizing; **full-stack capacity acceptance is not yet complete**. Pod requests/limits, K3s control-plane reservations, image pull and rolling-upgrade peaks, PostgreSQL connections and memory, monitoring retention, log growth, disk space/inode, and backup/restore headroom must all be assessed together. Stop at the corresponding gate and file a separate sizing review if capacity falls short; this document does not authorize scaling automatically.

A single-node failure impacts the entire cluster; a dedicated data disk or single-replica Vault does not constitute high availability. Delivery methods and recovery objectives must reflect this constraint.

## 9. Acceptance, Rollback, and Promotion Gates

| Stage | Gate Evidence | Failure Handling |
| --- | --- | --- |
| Candidate freeze | Feature/release links, full source SHAs, artifact/Chart digests, config pins, data baseline, and env target | Recompute fingerprint and re-verify impacted items whenever candidate changes |
| Infra & handoff | Unique IaC/CMDB target, verified state identity, host/cluster identity receipts, Flux handoff receipt | Stop at failing owner; never infer workload readiness from handoff |
| GitOps reconciliation | Conditions and live revisions of specified sources, Kustomizations, and HelmReleases | Fix the failing service unit; preserve source pins on other units |
| Release health | Traefik routes/TLS, service health, metric freshness, log/trace paths, Flagger evaluation | Abort canary, stay on stable version, inspect observability gaps |
| Business acceptance | E2E/API/business flows, permission allow/deny, regression, and recovery evidence | Record not-run/failed; never mark CI or read-only checks as passed |
| Env promotion | Pinned UAT candidate acceptance, PROD identity/release record/rollback readiness, explicit approval | Never auto-advance to the next environment |

Receipts distinguish `success`, `failed`, `expected_skip`, `not_run`, and `missing`, linked to environment, target, pinned SHA, artifact digest, workflow ref, owner, and run ID. Record no secrets. Runtime evidence must carry a verification timestamp; merge, green CI, GitOps update, and controller Ready each cannot substitute for end-to-end business acceptance.

## 10. Incremental Migration from V6 to Target Architecture

Current V6 reality follows the latest entries in the [PROD-K3S-V6 Status Archive](PROD-K3S-V6-规划与部署状态归档.md). Migrate by service owner and unit—do not rebuild the entire cluster or switch all writers simultaneously.

1. **Establish a pinned baseline:** Pin GitOps SHA, current pins of all six sources, service objects, PVC/data disk identities, IaC state, and active writers; capture read-only current state and recovery evidence.
2. **Fix blocking units:** Address actual errors item by item under Vault, PostgreSQL, Observability, Ingress, and business owners; verify one change per unit before proceeding. Keep existing K3s/Flux and Bound PVCs—never clean up or rebuild due to deploy failures.
3. **Observability first:** Verify existing Observability releases without reinstalling duplicates. Check Grafana/Victoria components, vmagent/Vector/DataKit inputs/outputs, resource budgets, and persistence one by one before tuning separate HelmReleases.
4. **Ingress migration:** Before migrating V6 routes from Caddy to Traefik, verify TLS Secrets, Host/path, cross-namespace backends, health checks, and rollback routes. Validate Traefik first on a V6-specific domain/isolated entrypoint, then cut over service by service; expand only after SNI, cert chains, API/E2E, and rollback paths pass.
5. **Flagger validation:** Enable only for suitable stateless services; validate metrics, route weight shifting, auto-abort, and rollback to stable first. Review stateful services separately.
6. **Promotion and cutover:** Keep original services and writers available. Each service independently finishes candidate release, business regression, data consistency, and recovery acceptance; DNS, traffic, and writer cutovers each follow their own owner and explicit authorization.
7. **Exit criteria:** Target version remains stable across a fixed observation window with receipts tied to exact versions and identities; unfinished items are clearly marked unaccepted. Retire old services or writers only after the user explicitly confirms final cutover with recovery evidence complete.

This migration roadmap is a documentation plan and triggers no cluster, DNS, database, or production changes.

## 11. Specialized Reference Documents

The five documents below are the authoritative sources for implementation details and point-in-time evidence in this directory. This overview cites only their boundaries and conclusions without duplicating pipeline, identity, K3s role, release-resolution, or node-deployment details.

1. [Environment and Business Release Resolution: Minimal Draft](../../../../internal/ops/platform-delivery/architecture/环境与业务发布解析-最小实施草案.md) — Five-repo responsibilities, candidate/tag vs. environment, Vault OIDC, target/state resolution, and release acceptance gaps.
2. [GitHub Actions Pipeline Implementation Draft](../../../../internal/ops/platform-delivery/architecture/GitHub-Actions流水线实施草案.md) — Orchestration responsibilities, workflow DAG, owner-call migration, per-target receipts, and CI boundaries.
3. [Linux OS Three Operational Identities: Minimal Draft](../../../../internal/ops/platform-delivery/architecture/Linux-OS三类操作身份-最小实施草案.md) — Linux admin, runtime operator, and audit identities plus OS acceptance constraints.
4. [K3s Role Responsibilities and Dependency Matrix](k3s-role-responsibilities-and-dependencies.md) — K3s bootstrap, Flux handoff, RBAC, role owners, and current acceptance gaps.
5. [PROD-K3S-V6 Dedicated Node, Cluster Cold-Start Plan, and Deployment Status Archive](PROD-K3S-V6-规划与部署状态归档.md) — V6 node, capacity, target GitOps graph, and latest deployment status.
