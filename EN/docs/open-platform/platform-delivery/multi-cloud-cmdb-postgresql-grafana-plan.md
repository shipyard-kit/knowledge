---
title: "Multi-Cloud and Serverless Dynamic CMDB: Dedicated PostgreSQL and Grafana Rollout Plan"
description: Dynamic collection, dedicated CMDB database, Grafana visualization, monitoring coverage, and phased acceptance plan for GCP, AWS, Linode, UCloud, and Serverless resources.
slug: multi-cloud-cmdb-postgresql-grafana-plan
lang: en
date: 2026-10-08
version: '0.1'
status: published
category: reference
tags:
- multi-cloud
- cmdb
- postgresql
- grafana
- serverless
entity: open-platform
doc_type: reference
---

# Multi-Cloud and Serverless Dynamic CMDB: Dedicated PostgreSQL and Grafana Rollout Plan

## 1. Confirmed Approach and Delivery Boundaries

The CMDB uses a dedicated PostgreSQL database named `cmdb` to store resource facts, observation history, collection receipts, declaration links, and monitoring coverage. Grafana reuses the existing home dashboard `default-home-dashboard`; VictoriaMetrics, VictoriaLogs, and VictoriaTraces handle metrics, logs, and traces respectively.

This document is an implementation plan. Database instance placement, account permissions, cloud API collectors, Grafana datasources and panels, dynamic inventory, probe deployment, and online acceptance must all be completed in subsequent phases. Writing this document does not imply that any of these capabilities are live, nor that previously requested all-host probe deployments are complete.

"Dedicated database" means an independent database, roles, migrations, and backup lifecycle; it may be hosted on an existing PostgreSQL engine. `postgresql.svc.plus` is a candidate endpoint, and the actual engine, environment, network, and capacity must be verified and pinned in the deployment manifest—never inferred from DNS or legacy inventory.

## 2. Initial Scope and Evidence

Below is the session scope from 2026-10-08, to be re-collected before implementation. User-supplied counts are for reconciliation only and cannot be recorded as API-confirmed running resources.

| Category | Initial Count | Evidence and Limitations |
| --- | ---: | --- |
| GCP Compute | 7 | `gcloud compute instances list` returned RUNNING in this session; distributed across `open-platform-prod`, `open-platform-shared`, and `open-platform-shared-510113`, with no replayable collection receipt saved yet |
| AWS Compute | 1 | User-provided; account, region, native instance ID, and state pending API verification |
| Linode / Akamai Compute | 1 | User-provided; account, native instance ID, and state pending API verification |
| UCloud Global Lightweight Host | 2 | User specified 1 in TW and 1 in PH; product API, account, region, and native instance ID pending verification |
| Compute Scope Total | 11 | Initial reconciliation target; preserve discrepancies if more or fewer resources are discovered and let facts drive the count |
| Serverless / Managed Resources | Pending collection | First pass checks Cloud Run, Cloudflare Workers/Pages, and Supabase; distinguish services, revisions, projects, and managed databases |

Both Shared GCP projects had running instances in this observation; identically named resources must preserve their respective project identities. Migration or retirement is a separate change; CMDB never automatically stops or deletes instances on this basis.

The 7 public addresses from the prior static Ansible inventory only had port-reachability evidence and included stale service mappings. They are not the same resource set as the 7 GCP instances here and must not be merged into an official deployment scope. Reconcile the old inventory item by item by native ID, DNS, SSH, and service relationships.

## 3. Architecture and Owner Responsibilities

```mermaid
flowchart TD
  A[Cloud Provider & Serverless APIs] --> C[IaC Provider Collectors]
  G[GitOps Declarations & Account Scope] --> C
  V[Vault Runtime Identities] --> C
  T[Toolkit Scheduling & Receipt Validation] --> C
  C --> R[Sanitized Raw Snapshots & Collection Receipts]
  R --> N[Normalization & Transactional Reconciliation]
  N --> P[(Dedicated PostgreSQL cmdb)]
  P --> Q[Grafana Read-Only Views]
  P --> I[Dynamic Inventory Candidates]
  I --> B[Playbooks Host Probe Deployment & Acceptance]
  P --> E[CMDB Exporter]
  E --> M[VictoriaMetrics]
  B --> M
  B --> L[VictoriaLogs]
  Q --> D[Existing Grafana Home]
  M --> D
  L --> D
  X[VictoriaTraces] --> D
```

| Owner | Delivery Responsibilities |
| --- | --- |
| GitOps | Account/project/region and product allowlists, environment associations, collection cadence, TTL, versions, and non-sensitive secret refs |
| IaC Modules | Cloud API collectors, native resource normalization, resource reconciliation, CMDB writes, and dynamic inventory output |
| Toolkit / Pipeline | Scheduling, pinned owner SHAs, identity acquisition, input validation, run receipts, failure aggregation, and release gates |
| Playbooks | PostgreSQL engine verification and dedicated DB init, roles/migrations, collector/exporter services, Grafana provisioning, host probes, and backup/restore |
| Observability | Usage docs, installer version links, monitoring metrics and panel semantics; service templates remain owned by Playbooks |
| Knowledge | This plan, interface contracts, phase evidence, and acceptance records |

Scheduled collection must never trigger Terraform apply, DNS changes, or host installation. Probe installation runs via explicit targets and separate deployment executions.

## 4. Dedicated PostgreSQL Database

Database name `cmdb`, schema `cmdb`. SIT, UAT, and PROD each use an explicit database connection target; never reuse the PROD connection by default for testing. Shared resources may enter an environment's observation model, but must preserve `scope=shared` and consumer-environment relationships.

| Role | Login and Purpose | Permissions |
| --- | --- | --- |
| `cmdb_owner` | NOLOGIN, object owner | Owns schema and tables |
| `cmdb_migrator` | Controlled migration identity | Assumes owner privileges during migration runs; not for collector use |
| `cmdb_writer` | Collector runtime identity | SELECT/INSERT/UPDATE on designated tables and required sequence privileges; no DDL, no business DB access |
| `cmdb_reader` | Grafana query identity | SELECT on designated presentation views; no write or owner privileges |
| `cmdb_auditor` | Audit and reporting identity | SELECT on sanitized history and receipt views |

Initialization explicitly runs `init` to create the database/schema/roles; regular deploy/probe runs only check readiness. Configure CONNECT, schema USAGE, default privileges, and connection limits; assess PUBLIC permission adjustments against actual shared-engine consumers to avoid breaking other databases. Access flows over controlled networks, with remote TLS verification and CA configuration declared in the manifest. Passwords and DSNs are injected from Vault and never appear in Git, process arguments, or logs.

### 4.1 Database Tables

| Table | Primary Contents |
| --- | --- |
| `resources` | Resource PK, native ID, product, account, project, region, name, current provider state, last successful observation time, deletion confirmation |
| `resource_observations` | Append-only observation history; run ID, provider timestamp, ingestion timestamp, canonical fields, and sanitized snapshot reference |
| `raw_snapshots` | Field-allowlisted JSONB payload, version, hash, collection scope, and run ID |
| `collection_runs` | Start/end timestamps, owner SHA, account/region/product scope, pagination completion, success/partial/failed status, counts, and sanitized error categories |
| `desired_resources` | GitOps ref, resource key, desired configuration, and explicit link to observed resources |
| `resource_relations` | Service-to-revision, service-to-host, domain-to-service, and Shared resource usage relations; records source and validity window |
| `monitoring_status` | Deployment receipt, probe version, last metric/log timestamps, and acceptance outcome keyed by native resource ID |

Logical unique key: `(provider, account_ref, project_ref, resource_kind, native_resource_id)`. Use a uniform non-null sentinel for `project_ref` where a provider has no project concept so database uniqueness constraints cannot miss duplicates due to NULL. When region scopes the native ID, include region in the canonical ID. Rebuilding a resource creates a new identity; both name and IP are mutable attributes.

`scope` supports `shared/sit/uat/prod/unknown`, with consuming environments tracked separately via relations. Resources with unconfirmed environments remain `unknown` and are displayed without entering automated deployment candidates. Existing aggregation contracts that only accept `sit/uat/prod` must explicitly add `shared` in owner/caller rather than forcing them into `prod`.

### 4.2 Transactions and Retention Policy

Only one writer may commit for a given collection scope; use run ID idempotency and database locks to prevent concurrent overwrites. Validate pagination completeness before committing current state and observation history in a transaction. Older runs must never overwrite newer successful observations. Partial successes may save individual observations, but cannot be used to infer that other resources were deleted.

Initial retention proposal: 30 days for raw snapshots, 90 days for observation history, 180 days for collection and deployment receipts, adjustable for capacity and audit requirements. Current resources and retirement records follow lifecycle retention separately. Snapshots strip passwords, tokens, private keys, environment variable values, startup scripts, and user data that may contain credentials; raw provider responses must never enter the database unfiltered.

Register backups, migration versions, and restore drills independently. Initial target RPO is 24 hours and RTO is 4 hours, subject to validation on the actual engine and backup infrastructure. Pause the writer before restore completes, then verify version, latest run, and read-only queries before resuming collection.

## 5. Provider and Serverless Collection Contract

Each collector receives an allowlist, pagination/timeout parameters, run ID, and a read-only runtime identity, and outputs unified observations, scope completion flags, and receipts. Identities have no permission to start, stop, delete instances, or configure hosts. API failures record `UNKNOWN`/collection error and must never return "succeeded with 0 instances."

| Collector | Scope and Verification Items |
| --- | --- |
| GCP Compute | Explicit project/zone scope and instance IDs; cover both Shared projects; collect all states before counting RUNNING |
| AWS Compute | Account and region allowlist; complete instance and pagination collection; never infer region from local defaults |
| Linode / Akamai | Account, instance ID, region, and native provider state; normalize provider naming while preserving original values |
| UCloud Global | Prioritize verifying the actual lightweight host product, region codes, and available API for TW/PH; do not use UHost API results to prove ULightHost inventory completeness |
| Cloud Run | Service, readiness conditions, revisions, traffic split, scaling config; actual instance count comes only from monitoring observations |
| Cloudflare | Distinguish Workers, Pages projects, deployments, and routes; do not count each route as a standalone service |
| Supabase | Record relationships between projects and managed database services; classify managed databases as `managed_database` to avoid double-counting in serverless service totals |

If UCloud lightweight products lack a usable read-only API, use a controlled external inventory with timestamps and provenance, tagged `source=external_inventory`, verification timestamp, and TTL. Keep the API gap visible and never mark manual entries as provider-API-verified.

Compute counts running instances; Serverless counts services, with revisions/deployments kept for details and history rather than added to host or service totals. Serverless produces no SSH inventory and is monitored via product metrics, log exports, and HTTP probes.

## 6. State Dimensions and Deletion Determination

Use independent state dimensions so a single rolled-up status never conflates cloud, network, and probe facts:

| Dimension | Examples |
| --- | --- |
| provider_state | running / stopped / suspended / ready / failed / unknown; preserve raw provider state alongside |
| freshness | fresh / stale / never_observed |
| health | healthy / degraded / unreachable / unknown, from independent probes |
| declaration | matched / drifted / declared_only / observed_only |
| monitoring | reporting / missing / stale / deployment_failed / not_applicable |
| lifecycle | present / missing_candidate / deletion_confirmed / retired |

A single complete collection missing a resource marks it only as `missing_candidate`. Confirm deletion only after at least 3 consecutive complete, successful runs over more than 15 minutes, combined with a native ID lookup; permission changes, narrowed scope, API timeouts, and pagination failures must never trigger deletion. Manual retirement also requires a lifecycle receipt. Cloud state `stopped`/`suspended` does not imply deletion.

Recommended cadence: collect Compute and Serverless every 5 minutes with a 15-minute freshness TTL; run HTTP/monitoring coverage checks every minute. Calibrate provider rate limits, account scale, and operating cost in UAT. When collection fails, retain `last_known_state` and timestamp, and clearly mark the current view `stale`/`unknown`.

## 7. Grafana Home Integration

Target home dashboard: [Existing Observability Home](https://observability.svc.plus/grafana/d/default-home-dashboard/home). This plan uses the user-supplied UID as the integration target; live dashboard JSON, permissions, and provisioning source have not yet been read and verified.

Add PostgreSQL datasource UID `cmdb_postgres` via a pinned version of Playbooks, using `cmdb_reader` and sanitized presentation views; provision the datasource only after the schema, read-only views, and connection grants are deployed. Grafana SQL queries must be read-only with timeouts and reasonable row limits.

Recommended views: `v_resource_current`, `v_provider_summary`, `v_collection_health`, `v_monitoring_coverage`, `v_serverless_current`, and `v_resource_history`. Current resource views return the latest valid observation; history views honor Grafana's time range so the home dashboard's "last 1 hour" filter does not accidentally hide stale resources last observed outside the window.

| Panel | Datasource | Display |
| --- | --- | --- |
| Compute / Serverless / Managed Database Overview | PostgreSQL | Separate counts per type, running/ready counts, unknown/stale counts |
| Provider / Scope / Region Distribution | PostgreSQL | GCP, AWS, Linode, UCloud TW/PH; Shared broken out separately |
| Resource Details | PostgreSQL | ID, environment ownership, product, IP/URL, status, source, last_seen, declaration drift |
| Collection Health and Data Freshness | PostgreSQL + VictoriaMetrics | Success, partial, failed, scope completion, last success, and lag |
| Compute Monitoring Coverage | PostgreSQL + VictoriaMetrics | Running hosts, accepted probes, latest metric/log timestamps, coverage gaps |
| Serverless Services and Revisions | PostgreSQL | Ready state, revision, traffic, URL, config, and observation time |
| CPU/Memory, Logs, and Traces | Existing monitoring datasources | Existing runtime observability linked back to resource details |

Preserve existing variable contracts (`environment`, `DS_METRICS`, `DS_LOGS`, `DS_TRACES`, `target_instance`, `alert_state`) and add `provider`/`region`/`resource_kind`/`resource_status`. Explicitly design `shared` and `unknown` options and verify existing panel behavior. Join on canonical resource ID while remaining compatible with existing `instance` label mappings—never join two Shared projects by name alone.

The CMDB exporter emits low-cardinality metrics such as `cmdb_resources{provider,scope,kind,state}`, `cmdb_collection_last_success_timestamp_seconds{collector,account_ref}`, `cmdb_collection_run_success`, and `cmdb_monitoring_coverage_ratio`. The exporter itself is monitored via `up`; resource runtime status and probe reporting status are tracked separately. Keep IPs, arbitrary tags, error details, and full JSON inside PostgreSQL detail tables.

## 8. Dynamic Inventory and Probe Coverage

Dynamic inventory is a candidate output for deployment inputs; formal deployment also binds allowed scope, database snapshot/run ID, owner SHA, and unique host identity. Candidate criteria: `kind=compute`, `provider_state=running`, `freshness=fresh`, confirmed environment, and explicit SSH address/user/auth ref.

Export non-secret inventory from CMDB facts, then perform read-only verification of SSH authentication and reviewed `known_hosts` with `StrictHostKeyChecking=yes`—never auto-accept new fingerprints. Vault refs may be passed as references; token, password, and private key values must never be written into inventory.

The probe execution entrypoint is Playbooks `deploy_observability_agent.yml`. First verify OS/Python, existing exporters/Vector, existing Billing/Xray collection, and config backups before deploying in batches. Never overwrite an existing Vector Billing fan-out configuration with standalone installer defaults. Vault monitoring auth, cloud read-only auth, and database writer/reader identities each use their own authorization contract.

Verify each host sequentially for service state, local metrics, authenticated writes, and two consecutive recent collection cycles of new metrics and logs on the central backend, writing results to `monitoring_status` keyed by resource ID, version, and run ID. Service start or a single HTTP acceptance constitutes only intermediate evidence. Serverless `monitoring_status` uses product collection/health-check receipts and does not alert as "missing host probe."

## 9. Phased Rollout and Acceptance

| Phase | Deliverables | Completion Criteria |
| --- | --- | --- |
| P0 Resource Contract & Discovery | Identity reconciliation for 11 candidates, Serverless inventory, Shared/env mapping, PG engine/placement, live Grafana JSON and version | Every identity and source is auditable; gaps documented; backup of original home dashboard saved |
| P1 Dedicated Database | GitOps DB manifest, Playbooks init/migration, permissions and sanitized views, backup config | UAT dedicated DB ready; reader write fails, writer DDL fails, cross-DB isolation verified; backup/restore passed |
| P2 Provider Collectors | IaC collectors, snapshot normalization, Toolkit scheduling and receipts | Full-state GCP collection; AWS/Linode/TW/PH native identities confirmed; pagination, 403, rate limits, partial failure, and repeat runs verified |
| P3 Serverless & Reconciliation | Cloud Run/Cloudflare/Supabase adapters, desired links, deletion/TTL state | Service counts exclude revisions; API failure never becomes zero inventory; old run never overwrites new run; no Shared mis-classification |
| P4 Grafana & Exporter | PG datasource, view queries, new home panels, collection health alerts | Authenticated UI usable; current/history query semantics correct; no datasource errors; counts match API reconciliation for the same run |
| P5 Host Monitoring Coverage | Controlled dynamic inventory, batched probes, acceptance receipts | All 11 candidates verified for actual scope; two consecutive reporting cycles; failures retain exact targets and receipts |
| P6 PROD Release | PR, main, immutable tag, environment deployment and evidence pack | Promoted via protected workflow after full UAT acceptance; live owner/caller SHAs and evidence recorded |

Proposed scheduling DAG: `validate-scope` → parallel `collect-provider` → `normalize-and-commit` → `verify-receipt` → `publish-inventory-and-summary`. Failed provider scopes retain failure receipts without blocking commits for other verified scopes; the overall run is marked `partial`, and deployments consume only designated fresh, successful scopes. Grafana/exporter continuously read PG, while probe deployment runs as a separately authorized job.

### 9.1 Required Verification Scenarios

- Identically named hosts across projects/accounts are never merged; IP changes, rebuilds, and dual Shared projects preserve correct identity.
- Multi-page APIs, empty-but-complete responses, 403, timeouts, rate limits, narrowed scope, and partial successes all yield distinct receipts.
- Consecutive deletion-candidate confirmation, TTL expiration, old run replay, duplicate runs, and concurrent writers never corrupt current facts.
- Suspected secret fields in raw payloads are stripped; logs and receipts contain no DSNs, tokens, or user data.
- Grafana reader cannot write tables or read secrets; after database restore, collectors recover with consistent migration versions.
- Existing Billing/Xray probe configs are preserved; failed deployment receipts can never be recorded as `reporting`.

## 10. Rollback and Open Verification Items

Pause scheduled collection first and retain last-known-good state alongside failure receipts. Roll back applications to the previous immutable version; prefer forward fixes for databases and plan destructive schema changes separately. Roll back Grafana datasources/panels using P0 backups and probe configs using pre-deployment backups, verifying all rollback outcomes live.

Items to verify before implementation: actual PG engine and runtime environment; read-only identities per account/region; UCloud lightweight product API; Serverless provider scope; Shared environment contract extension; live Grafana provisioning owner; CMDB database grant/backup resources; existing probe and Vector configs. Tokens injected into a user's terminal do not mean the agent tool shell inherits them—verify via an available controlled identity channel during implementation without extracting secrets from terminal history or output.

## 11. Related Materials

- [Multi-Cloud Platform Engineering Technical Whitepaper](multi-cloud-platform-engineering-whitepaper.zh.md): Four-repo responsibilities, Shared lifecycle, and Vault path migration.
- [Toolkit Daily Main Snapshot Implementation Plan](platform-ops-toolkit-daily-main-snapshot-plan.zh.md): Caller layer, snapshots, and evidence boundaries.
- [Platform Operations Center and Daily Snapshot Release Acceptance Architecture](../design/platform-operations-daily-snapshot.zh.md): Linking resources and release status.
- [Supabase Operations Reference](supabase-operations.zh.md): Controlled read/write identities for the managed database.

Source semantics references: Toolkit `docs/resource-aggregation-model.md` (desired/observed separation), Playbooks `deploy_observability_agent.yml` (collection entrypoint), Observability `docs/zh/architecture.md` (data pipeline and pinned Playbooks consumption). Only local source was checked here; implementation receipts must separately record live commit SHAs and deployment environments.

## 12. Implementation Progress (2026-10-09)

The Shared dedicated UAT `cmdb` database has completed explicit migration, live GCP Compute/Cloud Run snapshot ingestion, idempotent replay, reader write denial, writer DDL denial, and read-only verification of 6 Grafana panels. Current results show 7 running instances, 1 suspended instance, and 4 Ready Cloud Run services; one Cloud Run scope retains an API 403 failure receipt. On-demand snapshots do not imply scheduled collection is enabled.

For full targets, owner commits, run IDs, backups, and open items, see [Shared UAT Evidence](cmdb-shared-uat-evidence-20261009.zh.md); for identity paths and permission proposals, see [Vault KV Path Plan](cmdb-vault-paths.zh.md). Per user instruction, bootstrap scripts are not completed here; Vault provisioning, read-only identity grants, remaining providers, probe deployment, and restore drills remain pending.
