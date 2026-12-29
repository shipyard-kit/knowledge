---
title: App Hub, Cloud Hub, and FinOps Unified Data Model
description: Design draft unifying the entities, labels, reconciliation, and allocation models across the three cloud-neutral views—App Hub, Cloud Hub, and FinOps—using GitOps declarations, Terraform state, and Shared CMDB as the single source of truth.
entity: open-platform
doc_type: reference
lang: en
slug: unified-hub-data-model
status: draft-pending-user-review
date: 2026-10-18
category: design
tags:
- multi-cloud
- cmdb
- app-hub
- cloud-hub
- finops
version: '0.1'
---

# App Hub, Cloud Hub, and FinOps Unified Data Model

**Version: 0.1 Draft · Date: 2026-10-18 · Status: Pending user review; does not represent implemented state.**

## 0. Conclusion

All three views share **one single set of facts**: GitOps declarations (desired state), Terraform state (managed scope), and Shared CMDB observations (live runtime truth) are reconciled three ways into a single resource primary key `canonical_id` and a single tag set `app / env / owner / tier`. Cloud Hub drills down along `provider → account/project → region → network → resource`; App Hub aggregates upward along `app → service → workload → environment`; FinOps allocates account-level billing lines down to `app/env` using the same primary key and labels. Each cloud provider's native App Hub or resource center acts strictly as a **one-way export adapter**, never read back as truth.

More foundation already exists than expected: CMDB PostgreSQL v1 schema (`resources`, `desired_resources`, `resource_relations`, `collection_runs`, etc.) has landed in Playbooks with UAT on-demand ingestion evidence; GitOps has `CMDBCollectionScope` and explicitly marks providers lacking read-only identity as `pending`. What is missing: unified labels (currently only GCP resources carry `owner/workload/environment` labels, and `owner` has a different meaning than in this design), application entities, PoP/quota entities, cost attribution, and a scheduled reconciliation job. Numbers on the `/products/cloud-hub` product page appear to be static data and must not be treated as live measurements until wired to this model.

## 1. Scope and Evidence Boundaries

### 1.1 Scope

| In Scope | Out of Scope / Not Observed |
| --- | --- |
| The four views and vendor matrix on public page `console.svc.plus/products/cloud-hub`; public source code of GitOps/IaC/Playbooks/Toolkit/Observability; 7 knowledge-base whitepapers | Home-Lab; authenticated `/panel/cloud-hub` and `/panel/finops` (**contents not seen; this doc makes no assumptions about their current state**); live state of any real cloud API, Vault, or database |

This is a design draft only: it creates no Vault records, policies, cloud IAM bindings, database objects, or workflows. All YAML and SQL snippets are **drafts** whose paths and fields must pass review before entering their owner repositories.

### 1.2 Evidence Sources and Pinned Revisions

| Source | Version / Timestamp (UTC+8) | Purpose |
| --- | --- | --- |
| Knowledge-base whitepapers (`docs/reference/`, abbreviated below) | Platform whitepaper v1.4 (baseline 2026-10-05) = **[PE]**; 3-tier permissions v1.2 = **[IAM]**; CMDB plan v0.1 = **[CMDB]**; CMDB Vault paths = **[VP]**; orchestrator arch = **[ORC]**; unified IaC Pipeline v0.7 = **[PIPE]**; Global Mesh product whitepaper = **[GM]** | Naming, responsibilities, paths, statuses |
| `ai-workspace-infra/gitops` | `50f9f74e` (2026-10-18 16:08) | `resources/`, `topology/`, `schemas/`, `iac/`, `releases/`, `AGENTS.md`, declaration standards |
| `ai-workspace-infra/playbooks` | `068dd2a2` (2026-10-18 15:09) | `contracts/cmdb-postgresql-v1/migrations/001, 002`, `cmdb-monitoring` Vector templates |
| `ai-workspace-infra/iac_modules` | `4b49911f` (2026-10-18 13:52) | `terraform-hcl-standard/docs/cmdb-observations-contract.md`, `cmdb-inventory-contract.md`, `AGENTS.md` |
| `ai-workspace-infra/platform-ops-toolkit` | `7f6cfff` (2026-10-17 19:40) | `docs/resource-aggregation-model.md`, workflow directory |
| `ai-workspace-infra/observability` | `a69c1024` (2026-10-15 22:48) | README, `docs/zh/architecture.md` |
| `ai-workspace-infra/global-mesh` | `3a9bfae2` (2026-09-14 02:06) | `database/schema.sql`, `scripts/sync_vps_regions.py` |
| `ai-workspace-services/billing-service` (outside original list, but [PE] 11.11 references its `cloud_vendor_costs` and FinOps background job) | `3ec0955b` (2026-10-18 01:20) | `sql/migrations/2026100701_cloud_vendor_costs.up.sql`, `docs/open-platform-finops-control-plane.md`, `docs/unified-billing-finops-architecture.md` |

### 1.3 Notation Conventions

- **Classification**: `Existing` = same-name/same-meaning definition found in whitepapers or repos with citation; `Extended` = definition exists but needs extra fields or scope; `New` = absent from both sources and repos.
- **Implementation Status**: follows [PE] 1.3 evidence levels. `Implemented (UAT)` = live runtime evidence recorded in whitepapers; `Source/CI` = code or contract exists without live acceptance; `Planned` = docs only; `Pending Acceptance` = landed but missing acceptance; `Unverified` = cannot be determined from this review.
- Cited statements use "[Source] section"; repo files use relative paths.

### 1.4 Key Current Findings from This Audit

1. **CMDB PG v1 schema already exists**: `playbooks/contracts/cmdb-postgresql-v1/migrations/001_initial_schema.sql` defines `collection_runs`, `resources`, `raw_snapshots`, `resource_observations`, `desired_resources`, `resource_relations`, `monitoring_status`, and 6 views, matching [CMDB] 4.1. [CMDB] 12 records that on 2026-10-09 the UAT `cmdb` on the Shared host completed migration, GCP ingestion, and Grafana read-only validation; scheduled collection is **not enabled**.
2. **Precedent for `pending` declarations exists**: `gitops/topology/shared/cmdb/observability-uat.yaml` (`kind: CMDBCollectionScope`) enables GCP compute/cloudrun collectors; `pending_providers` lists aws, linode, ucloud, cloudflare, supabase. **vultr, hetzner, and contabo are not listed.**
3. **Current label state**: only GCP resource declarations carry `labels` with keys `owner` (value `platform-ops-toolkit`, i.e., the managing tool), `workload`, `environment`, and `lifecycle`. Vultr/Akamai declarations use keyless lists `tags: [web-saas, prod, ...]`. `tier` appears only in `GlobalMeshPools.metadata.labels` with value `out-of-band-network`. Monitoring Vector templates apply `instance/job/provider/project_id/logical_project/environment/env/service_domain`—**no `app` label**.
4. **Existing FinOps tag & allocation plan**: in `billing-service`'s `open-platform-finops-control-plane.md`, FINOPS-003 defines `managed_by/repository/service/product/team/environment/cost_center/owner`, and FINOPS-603 defines `Unallocated/Untagged/Unknown Resource/Shared Platform`. That doc itself marks the allocation engine as Phase 2.
5. **Product page data appears static**: default string values in `global-mesh`'s `telemetry_snapshots` table (e.g., `'225.58k'`, `'↗ 26.1%'`) match the live page; `sync_vps_regions.py` hardcodes `sync_time` and counts for hetzner/ucloud/contabo. GitOps PROD `GlobalMeshPools` declares 41 provider-regions, while the page shows 48 PoPs.
6. **Observability stack**: repo README specifies VictoriaMetrics/VictoriaLogs/VictoriaTraces + OpenTelemetry Collector + Grafana, not Prometheus + Loki. The product page describes the Hetzner node as "Telemetry Hub (Loki/Prom)", contradicting the repo (see §6 Q09).

## 2. Unified Entity Model

### 2.1 Entity Relationship Overview

```mermaid
erDiagram
  PROVIDER ||--o{ CLOUD_ACCOUNT : has
  PROVIDER ||--o{ REGION : offers
  REGION ||--o{ POP : hosts
  CLOUD_ACCOUNT ||--o{ QUOTA : limits
  CLOUD_ACCOUNT ||--o{ RESOURCE : owns
  REGION ||--o{ RESOURCE : locates
  RESOURCE ||--o{ RESOURCE_RELATION : links
  RESOURCE ||--o{ RESOURCE_LABEL : carries
  RESOURCE ||--o| DESIRED_RESOURCE : reconciles
  APP ||--o{ APP_SERVICE : contains
  APP_SERVICE ||--o{ APP_WORKLOAD : runs_as
  APP_WORKLOAD ||--o{ WORKLOAD_BINDING : bound_by
  WORKLOAD_BINDING }o--|| RESOURCE : targets
  CLOUD_ACCOUNT ||--o{ COST_LINE_ITEM : bills
  COST_LINE_ITEM ||--o{ COST_ALLOCATION : splits_to
  COST_ALLOCATION }o--o| APP : attributes
  RECONCILE_RUN ||--o{ WORKLOAD_BINDING : produces
  COLLECTION_RUN ||--o{ RESOURCE : observes
```

### 2.2 Entity Inventory

| Entity | View | Key Fields | Primary Key / Relations | Source Classification |
| --- | --- | --- | --- | --- |
| Provider | Cloud Hub | `provider`, `provider_class`, `terraform_tree`, `auth_mode`, `coverage_status` | PK `provider` (normalized lowercase, see §6 Q05) | Extended: [PIPE] 1.2 six-provider table + `iac/capabilities.yaml` |
| CloudAccount | Shared (all 3) | `provider`, `account_ref`, `project_ref`, `scope`, `identity_ref`, `identity_status`, `cost_source` | PK `(provider, account_ref, project_ref)`, matching first 3 cols of CMDB `resources` unique key | Extended: [IAM] 3 `account_ref/project_ref`; [PE] 4.2 |
| Region | Cloud Hub | `provider`, `region_ref`, `country_code` | PK `(provider, region_ref)` | Extended: `collection_runs.region_ref`, `resources.region` |
| PoP | Cloud Hub | `pop_id`, `provider`, `region_ref`, `role`, `source` | PK `pop_id`; FK Region | Extended: `GlobalMeshPools.spec.providers[].regions[]` |
| Network | Cloud Hub | Resource with `resource_kind='network'` | Reuses `resources` + `resource_relations(contains)` | New (kind value) |
| Resource | All 3 | `canonical_id`, `native_resource_id`, `resource_kind`, `scope`, `provider_state`, `lifecycle`, `attributes` | Unique `(provider, account_ref, project_ref, resource_kind, native_resource_id)` | Existing: `001_initial_schema.sql`; [IAM] 10 |
| DesiredResource | Reconcile | `gitops_ref`, `resource_key`, `observed_match` | `UNIQUE (gitops_ref, resource_key)` | Existing: same as above |
| Quota | Cloud Hub | `quota_kind`, `limit_value`, `used_value`, `observed_at` | PK `(account, region_ref, quota_kind, run_id)` | New |
| ResourceLabel | All 3 | `label_key ∈ {app,env,owner,tier}`, `label_value`, `source` | PK `(canonical_id, label_key, source)` | New |
| App | App Hub | `app_key`, `project`, `owner`, `lifecycle` | PK `app_key = <project>/<app>` | New |
| AppService | App Hub | `service_key`, `tier` | PK `<app_key>/<service>` | New |
| AppWorkload | App Hub | `workload_key`, `env`, `runtime_mode`, `gitops_path` | PK `<service_key>@<env>/<workload>` | New; `runtime_mode` reuses [PE] 5.1 mode |
| Environment | App Hub | `shared / sit / uat / prod` (+ CMDB `unknown`) | Enum | Existing: [PE] 4.1; CMDB `scope` CHECK |
| WorkloadBinding | App Hub | `binding_source`, `match_state` | PK `(workload_key, canonical_id)` | New; `match_state` reuses [CMDB] 6 declaration dimension |
| CostLineItem | FinOps | `billed_cost`, `currency`, `charge_period`, `cost_role`, `source` | FK CloudAccount; optional FK Resource | Extended: `cloud_vendor_costs`; FINOPS-501 FOCUS (planned) |
| CostAllocation | FinOps | `bucket`, `app_key`, `env`, `allocated_cost`, `rule_ref` | FK CostLineItem | Extended: FINOPS-601/603 (planned) |
| ReconcileRun | Reconcile | `kind`, `gitops_sha`, `iac_sha`, `toolkit_sha`, `outcome`, `receipt` | PK `run_id` | Extended: [IAM] 10 separate collection vs. ingestion receipts |
| ExportTarget | Output | `adapter`, `target_ref`, `last_export_run` | PK `(adapter, target_ref)` | New |

### 2.3 Primary Keys and Identity Rules

1. Resource identity **recognizes only** CMDB's `canonical_id`, derived by `cmdb_observations_v1.py` from provider/account/project/kind/native ID; names and IPs are never identities ([CMDB] 4.1, [IAM] 10).
2. GitOps `resource_key` follows Toolkit `resource-aggregation-model.md`: `<project>/<env>/<provider>/<declaration>` (e.g., `svc.plus/uat/akamai/open-platform`).
3. App keys use lowercase hyphenated identifiers (per [PE] 8.5.2 item 6). `app` values reuse existing `labels.workload` and `ResourceMatrix.resources[].target_domain` where possible (e.g., `web-saas`, `ai-workspace`, `agent-proxy-jp`; see §6 Q02 on region suffixes).
4. `scope` records actual resource ownership; running collection on Shared never relabels resources as `shared` ([IAM] 3).
5. Resources shared across environments are linked via `resource_relations`, never duplicated ([IAM] 3).

### 2.4 Unified Label Specification (New, Pending Review)

| Label | Meaning | Value Rules | Mapping to Existing Fields |
| --- | --- | --- | --- |
| `app` | Business application (App Hub top level) | `^[a-z0-9-]+$`; must be registered in App catalog | Existing GCP `labels.workload`; VPS `tags[0]` (stability unverified) |
| `env` | Lifecycle scope | `shared / sit / uat / prod`; unresolved resources marked `unknown` by CMDB, never guessed by humans | GCP `labels.environment`; Vector `env`/`environment`; CMDB `scope` |
| `owner` | Responsible team/group (**no personal emails**) | Team identifier, e.g., `platform`, `billing` | **Conflict**: existing `owner: platform-ops-toolkit` denotes the managing tool; recommend moving to `managed_by` (already in FINOPS-003); see §6 Q01 |
| `tier` | App architecture layer | `client / edge / control / compute / data / platform` | Matches the 5-layer product-page model ([GM] Ch. 4) plus Shared platform; conflicts with `GlobalMeshPools`'s `tier: out-of-band-network` (see §6 Q03) |

Rules:

- Labels live in GitOps `labels` (GCP) or provider-adapted equivalents and are pushed by IaC renderers. Where a provider lacks key-value labels, the IaC adapter handles encoding (exact mapping **pending verification**).
- Provider-observed labels write to `resource_labels` with `source=provider_api`; declared labels write with `source=gitops_declared`; mismatches record `drifted`.
- Resources missing `app` or `env` land in "unattributed" (§3.3)—**never guess by name**. Rule-inferred results must be tagged `source=inferred_rule` and displayed separately.
- This table is a draft label spec and does not replace FINOPS-003; reconciling the two key sets is tracked in §6 Q01.

### 2.5 GitOps Draft YAML Examples

Follows `gitops/docs/gitops-declaration-standard.md`: single document, `apiVersion/kind/metadata{name,project,environment}/spec`, YAML only, zero secrets. Proposed location: `topology/shared/hub/` (precedent: `topology/shared/cmdb/`); final path pending §6 Q12.

```yaml
# topology/shared/hub/app-catalog.yaml (draft, new kind)
apiVersion: gitops.svc.plus/v1alpha1
kind: ApplicationCatalog
metadata:
  name: svc-plus-apps
  project: svc.plus
  environment: shared
spec:
  label_keys: [app, env, owner, tier]
  apps:
    - app: web-saas
      owner: platform            # Team identifier, not individual
      lifecycle: persistent
      services:
        - service: console
          tier: edge
        - service: accounts
          tier: control
        - service: billing
          tier: control
        - service: postgresql
          tier: data
      workloads:
        - env: uat
          runtime_mode: selfhost
          resource_refs:
            - resources/<project>/uat/gcp/web-saas.yaml
          compose_ref: compose/web-saas/docker-compose.yml
        - env: prod
          runtime_mode: serverless
          topology_ref: topology/prod/serverless/runtime-topology.yaml
    - app: observability
      owner: platform
      lifecycle: persistent
      services:
        - service: observability-server
          tier: platform
      workloads:
        - env: shared
          runtime_mode: selfhost
          resource_refs:
            - resources/<project>/shared/gcp/<observability-declaration>.yaml
```

```yaml
# topology/shared/hub/provider-accounts.yaml (draft, new kind; IDs use placeholders)
apiVersion: gitops.svc.plus/v1alpha1
kind: ProviderAccountCatalog
metadata:
  name: svc-plus-provider-accounts
  project: svc.plus
  environment: shared
spec:
  providers:
    - provider: gcp
      provider_class: iaas
      terraform_tree: gcp-cloud
      accounts:
        - account_ref: "<gcp-account-ref>"
          project_ref: "<gcp-project-id>"
          scope: prod
          identity_ref: kv/prod/svc.plus/cloud/gcp/<gcp-project-id>/federation/cmdb-readonly
          identity_status: pending_verification
          cost_source: pending
    - provider: hetzner
      provider_class: vps
      terraform_tree: null       # Currently no Terraform tree / identity contract
      accounts: []
      coverage_status: pending
      reason: account-and-readonly-identity-pending
```

```yaml
# Extension snippet for existing resources/<project>/<env>/gcp/*.yaml labels
labels:
  app: web-saas            # Migrated from existing workload
  env: prod                # Migrated from existing environment
  owner: platform          # Redefined as responsible team
  tier: data
  managed_by: platform-ops-toolkit   # Carries legacy owner meaning (pending decision)
  lifecycle: persistent
```

`CMDBCollectionScope` extension points: add `vultr`, `hetzner`, and `contabo` to `pending_providers`; add `quota` and `labels` collector products per provider (new kind capabilities requiring IaC collector support before enabling).

### 2.6 CMDB PostgreSQL Draft Schema (`003_hub_model.sql`)

Additive only, matching `001` conventions: `SET LOCAL ROLE cmdb_owner`, CHECK enums, writer gets SELECT/INSERT/UPDATE on designated tables, reader gets views only, no down migration. Do not commit to `contracts/cmdb-postgresql-v1/migrations/` before review.

```sql
BEGIN;
SET LOCAL ROLE cmdb_owner;
SET LOCAL search_path = cmdb, pg_catalog;

CREATE TABLE IF NOT EXISTS provider_catalog (
    provider text PRIMARY KEY CHECK (provider ~ '^[a-z0-9-]+$'),
    provider_class text NOT NULL CHECK (provider_class IN
        ('iaas','vps','edge','serverless','managed_database','existing_inventory')),
    terraform_tree text,
    coverage_status text NOT NULL DEFAULT 'pending' CHECK (coverage_status IN
        ('enabled','pending','unsupported','pending_verification')),
    gitops_ref text NOT NULL,
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS cloud_accounts (
    provider text NOT NULL REFERENCES provider_catalog(provider),
    account_ref text NOT NULL,
    project_ref text NOT NULL DEFAULT '',
    scope text NOT NULL CHECK (scope IN ('shared','sit','uat','prod','unknown')),
    identity_ref text,                  -- Logical KV path ref, not a secret
    identity_status text NOT NULL DEFAULT 'pending' CHECK (identity_status IN
        ('verified','pending','unsupported','pending_verification')),
    cost_source text NOT NULL DEFAULT 'pending' CHECK (cost_source IN
        ('billing_api','billing_export','price_book','none','pending')),
    gitops_ref text NOT NULL,
    PRIMARY KEY (provider, account_ref, project_ref)
);

CREATE TABLE IF NOT EXISTS regions (
    provider text NOT NULL REFERENCES provider_catalog(provider),
    region_ref text NOT NULL,
    country_code text,
    source text NOT NULL CHECK (source IN ('provider_api','gitops_declared','external_inventory')),
    PRIMARY KEY (provider, region_ref)
);

CREATE TABLE IF NOT EXISTS pops (
    pop_id text PRIMARY KEY,
    provider text NOT NULL,
    region_ref text NOT NULL,
    role text,
    source text NOT NULL CHECK (source IN ('gitops_declared','provider_api','external_inventory')),
    gitops_ref text,
    FOREIGN KEY (provider, region_ref) REFERENCES regions(provider, region_ref)
);

CREATE TABLE IF NOT EXISTS quotas (
    provider text NOT NULL,
    account_ref text NOT NULL,
    project_ref text NOT NULL DEFAULT '',
    region_ref text NOT NULL DEFAULT '',
    quota_kind text NOT NULL,
    limit_value numeric,
    used_value numeric,
    run_id text NOT NULL REFERENCES collection_runs(run_id),
    observed_at timestamptz NOT NULL,
    PRIMARY KEY (provider, account_ref, project_ref, region_ref, quota_kind, run_id),
    FOREIGN KEY (provider, account_ref, project_ref)
        REFERENCES cloud_accounts(provider, account_ref, project_ref)
);

CREATE TABLE IF NOT EXISTS resource_labels (
    canonical_id text NOT NULL REFERENCES resources(canonical_id),
    label_key text NOT NULL CHECK (label_key IN ('app','env','owner','tier')),
    label_value text NOT NULL CHECK (label_value ~ '^[a-z0-9-]+$'),
    source text NOT NULL CHECK (source IN ('provider_api','gitops_declared','inferred_rule')),
    run_id text NOT NULL,
    observed_at timestamptz NOT NULL,
    PRIMARY KEY (canonical_id, label_key, source)
);

CREATE TABLE IF NOT EXISTS apps (
    app_key text PRIMARY KEY,           -- <project>/<app>
    project text NOT NULL,
    app text NOT NULL,
    owner text NOT NULL,
    lifecycle text NOT NULL,
    gitops_ref text NOT NULL
);

CREATE TABLE IF NOT EXISTS app_services (
    service_key text PRIMARY KEY,       -- <app_key>/<service>
    app_key text NOT NULL REFERENCES apps(app_key),
    service text NOT NULL,
    tier text NOT NULL CHECK (tier IN ('client','edge','control','compute','data','platform'))
);

CREATE TABLE IF NOT EXISTS app_workloads (
    workload_key text PRIMARY KEY,      -- <service_key>@<env>/<workload>
    service_key text NOT NULL REFERENCES app_services(service_key),
    env text NOT NULL CHECK (env IN ('shared','sit','uat','prod')),
    runtime_mode text NOT NULL CHECK (runtime_mode IN ('selfhost','serverless','hybrid','existing')),
    gitops_path text NOT NULL
);

CREATE TABLE IF NOT EXISTS reconcile_runs (
    run_id text PRIMARY KEY,
    kind text NOT NULL CHECK (kind IN ('cloud_hub','app_hub','finops','export')),
    gitops_sha text NOT NULL,
    iac_sha text,
    toolkit_sha text NOT NULL,
    inputs_sha256 text NOT NULL,
    started_at timestamptz NOT NULL,
    completed_at timestamptz,
    outcome text NOT NULL CHECK (outcome IN ('running','success','partial','failed')),
    receipt jsonb NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS workload_bindings (
    workload_key text NOT NULL REFERENCES app_workloads(workload_key),
    canonical_id text NOT NULL REFERENCES resources(canonical_id),
    binding_source text NOT NULL CHECK (binding_source IN ('label_match','gitops_declared','relation')),
    match_state text NOT NULL CHECK (match_state IN ('matched','drifted','declared_only','observed_only')),
    reconcile_run_id text NOT NULL REFERENCES reconcile_runs(run_id),
    PRIMARY KEY (workload_key, canonical_id)
);

-- Coverage status: providers without identity show pending, never zero-resource success
CREATE OR REPLACE VIEW v_cloud_hub_coverage AS
SELECT a.provider, a.account_ref, a.project_ref, a.scope,
       CASE WHEN p.coverage_status <> 'enabled' OR a.identity_status <> 'verified' THEN 'pending'
            WHEN lr.outcome IS NULL THEN 'never_observed'
            WHEN lr.outcome = 'failed' THEN 'failed'
            WHEN lr.outcome = 'partial' OR NOT lr.scope_complete THEN 'partial'
            WHEN lr.completed_at < now() - interval '15 minutes' THEN 'stale'
            ELSE 'complete' END AS coverage,
       lr.completed_at AS last_complete_at
FROM cloud_accounts a
JOIN provider_catalog p USING (provider)
LEFT JOIN LATERAL (
    SELECT outcome, scope_complete, completed_at FROM collection_runs c
    WHERE c.account_ref = a.account_ref AND c.project_ref = a.project_ref
    ORDER BY started_at DESC LIMIT 1) lr ON true;

CREATE OR REPLACE VIEW v_unattributed_resources AS
SELECT r.canonical_id, r.provider, r.account_ref, r.project_ref, r.scope, r.resource_kind,
       CASE WHEN NOT EXISTS (SELECT 1 FROM resource_labels l
                             WHERE l.canonical_id = r.canonical_id AND l.label_key = 'app'
                               AND l.source <> 'inferred_rule') THEN 'untagged'
            ELSE 'unknown_app' END AS reason
FROM resources r
WHERE r.lifecycle = 'present'
  AND NOT EXISTS (SELECT 1 FROM workload_bindings b
                  WHERE b.canonical_id = r.canonical_id AND b.match_state = 'matched');

INSERT INTO schema_migrations (version, description)
VALUES ('003', 'Hub model: providers, accounts, regions, PoPs, quotas, labels, apps, bindings')
ON CONFLICT (version) DO NOTHING;
COMMIT;
```

Grants follow `001`: `cmdb_writer` gets SELECT/INSERT/UPDATE on new tables; `cmdb_reader` reads only `v_cloud_hub_coverage`, `v_unattributed_resources`, and future App/FinOps views; `cmdb_auditor` reads redacted views over `reconcile_runs` ([IAM] 9.4).

FinOps tables (`cost_line_items`, `cost_allocations`) await database placement decision (§6 Q07); key fields are:

- `cost_line_items`: `provider, account_ref, project_ref, charge_period_start/end, service_name, sku, native_resource_id NULL, region, billed_cost numeric(20,6), effective_cost numeric(20,6), currency, cost_role ∈ {authoritative, adjustment, estimated}, source ∈ {billing_api, billing_export, price_book}, source_run_id, tags jsonb`. Cost roles reference FINOPS-601; amounts use `numeric`, not `cloud_vendor_costs.cost_amount`'s `DOUBLE PRECISION` (see Q08).
- `cost_allocations`: `line_id, bucket ∈ {attributed, untagged, unknown_resource, shared_platform, unallocated, pending_provider}, app_key NULL, env NULL, allocated_cost, rule_ref, reconcile_run_id`. First five buckets align with FINOPS-603; `pending_provider` is new to distinguish "no identity/billing source" from "known zero."

## 3. Three Views

### 3.1 Cloud Hub

**Questions answered**: Which providers/accounts/regions hold our resources? Is each scope's collection complete and fresh? How much quota remains? What is each PoP's measured state? Which providers remain `pending`?

**Data sources**:

| Layer | Source | Status |
| --- | --- | --- |
| Provider/account catalog | GitOps `ProviderAccountCatalog` (new) + `iac/capabilities.yaml` + `CMDBCollectionScope` | First is new; latter two exist |
| Region/network/resource | CMDB `resources`, emitted by IaC collector via `cmdb.observations.v1`, ingested by Playbooks `render_ingest_sql.py` | GCP compute/cloudrun implemented (UAT on-demand); others planned |
| Terraform managed scope | IaC `cmdb.json` (`cmdb.v1`) + state key ([PE] 5.3) | Exists; never reads tfstate directly |
| Existing nodes | `external_inventory` ([CMDB] 5, ULightHost) | Contract exists |
| Quotas | Provider quota APIs | New; collector not implemented |
| PoP declarations | `topology/<env>/selfhost/global-mesh-pools.yaml` | Declarations exist (PROD 41 / UAT 17 regions) |
| PoP measurements | Observability: Blackbox Exporter probes into VictoriaMetrics | Prober exists; PoP targets & `app` label are new |

**Computation / reconciliation logic**:

1. Coverage status follows `v_cloud_hub_coverage`: disabled provider or unverified identity → `pending`; failed/partial latest run → shown as-is; complete run older than freshness TTL ([CMDB] 6: 15 min) → `stale`.
2. Counts include only `lifecycle='present'` resources (`002` already enforces this in `v_provider_summary`). Compute counts instances; Serverless counts services, excluding revisions ([CMDB] 5).
3. Deletions follow `missing_candidate → deletion_confirmed` only ([CMDB] 6); reconciliation jobs never delete directly.
4. Three-way diff: present in GitOps, `cmdb.json`/state, and provider observation → `matched`; declaration only → `declared_only`; observation only → `observed_only`; mismatched attributes → `drifted` ([CMDB] 6, written back to `desired_resources.observed_match`).
5. "Last sync" shows `max(collection_runs.completed_at)` per provider, never a single global timestamp.

**Mapping to existing product page modules**:

| Product Page Module | Mapping | Gap |
| --- | --- | --- |
| VPS capability & AZ matrix (Linode/Hetzner/UCloud/Contabo/Vultr × 7 dims) | `provider_catalog` + capability declarations (static desired layer) | Scores currently come from `global-mesh` `node_capabilities` defaults, not observations; must be labeled "declared/marketing data" |
| VPS compute PoP map | `pops` + probe metrics | 48 vs. 41 unresolved; Hetzner/Contabo/Vultr lack identity → should show `pending` |
| SaaS zero-trust mesh | `resource_relations` (mesh peer) + `vpn-overlay/` declarations | Relation collection is new |
| "Last synced 2026-09-14 16:30" | Replace with per-provider `last_complete_at` | Current value comes from static data (§1.4 item 5) |

### 3.2 App Hub

**Questions answered**: Which services/workloads compose an app? Which cloud resources run each env? Do declarations match reality? What is the health status? Which resources belong to no app?

**Data sources**: GitOps `ApplicationCatalog` (new), `labels` in `resources/`, `topology/<env>/<mode>/runtime-topology.yaml` (EdgeRoutingConfig), `compose/` + `.doco-cd.*.yml` (actual active deploy path; `services/` is the inactive K8s/Flux track per `services/README.md`), `releases/` (SelfhostRelease), CMDB `resources`/`resource_labels`/`resource_relations`, and Observability metrics.

**Computation / reconciliation logic**:

1. Binding precedence: `gitops_declared` (`resource_refs` → `resource_key → desired_resources.canonical_id`) > `label_match` (observed `app`+`env` matching a unique workload) > `relation` (inherited via `resource_relations`, e.g., disk → VM).
2. Conflicting declared vs. label bindings mark `drifted` without auto-mutating either side.
3. Health is never computed inside CMDB. Observability aggregates by `app`/`env` labels (requires adding `app` to Vector templates—new), and CMDB stores only `monitoring_status` (existing table). Container `running` does not count as healthy ([PE] 6.1).
4. Serverless workloads use product metrics and health receipts—never fire "missing host probe" alerts ([CMDB] 8).
5. Mixed environments are reported faithfully rather than "corrected" to declarations. For example, [PE] 11.9 (2026-10-14) notes the `web-saas-uat` host reading `.env.prod`: App Hub should flag such workloads `drifted`.

**Mapping to existing product page modules**: The five layers of "Application Architecture Topology" (client–edge–control–compute–data) map to `tier`, nodes are `app_services`, and edges come from `resource_relations` and EdgeRoutingConfig upstreams. "Engineering Lifecycle" maps to `releases/` + Toolkit receipts; this model supplies only correlation keys (`app_key`, tag/digest, run ID) without rebuilding release evidence chains ([PE] 10.1).

### 3.3 FinOps

**Questions answered**: How much did each account spend this period? How much attributes to `app/env`? How much is unattributed and why? Which providers lack billing sources (`pending`)?

**Data sources**:

| Source | Applicable Providers | Status |
| --- | --- | --- |
| `billing-service` `cloud_vendor_costs` + `FinOpsSyncer` (AWS CostExplorer / GCP BigQuery / Azure Consumption) | AWS/GCP/Azure | Source/CI (doc notes 3-cloud credential wiring unverified, "may not yet pull live data"); SQL passed PG17 check ([PE] 11.11), not yet run in PROD |
| Price Book (monthly rent / bandwidth / IPv4) | Contabo/Vultr and VPS without billing APIs | Planned (FINOPS-304) |
| Cloud billing exports (resource-level line items) | AWS/GCP | Planned (FINOPS-401~403 evolution) |
| Cloudflare / Supabase usage | Workers/Pages, Supabase orgs | New; quota rules per [PE] 7.2.2 |

**Computation / reconciliation logic**:

1. Billing rows attach first to CloudAccount (`provider, account_ref, project_ref`); unmatched accounts enter `unknown_resource` rather than being dropped.
2. Rows carrying `native_resource_id` resolve `canonical_id` via `resources`, then map to `app/env` via `workload_bindings(matched)` or `resource_labels(app, env)` → `attributed`.
3. Existing resources lacking `app` label → `untagged`; Shared platform resources (observability, vault) → `shared_platform` (secondary allocation deferred, FINOPS-602); account/service-level lines without resource ID → `unallocated`.
4. Providers lacking identity or billing source → `pending_provider`; amount displays "unknown", **never 0**.
5. Total cost sums `authoritative + adjustment` only; `allocated` is never double-counted; `estimated` is comparison-only (FINOPS-601).
6. Free-tier allowances and shared quotas are accounted per billing account/org ([PE] 7.2.2), never multiplied per environment.

**Mapping to existing product page modules**: Public pages have no FinOps module; [GM] 3.2's "FinOps Hybrid Multi-Cloud Cost Reconciliation" table is an estimate, not billing data. `/panel/finops` was not inspected and is unmapped.

### 3.4 Three-Tier Permissions Across All Three Views

Following [IAM] 2.1/2.4 (`reader`/`operator`/`admin`), authorized separately across layers with zero inheritance:

| Capability | reader | operator | admin |
| --- | --- | --- | --- |
| Read-only across all 3 views (redacted PROD fields) | Yes (via `cmdb_reader` views) | Yes | Yes |
| Edit GitOps catalogs / labels | No | PR review only (no direct CMDB writes) | PR review only |
| Trigger reconcile / export jobs | No | Yes (allowlisted Toolkit entrypoints only) | Yes |
| Maintain allocation rules / Price Book | No | No | Yes (versioned, approval required, FINOPS-1203 audit) |
| View raw billing line items | No (aggregates only by default) | Scoped by account | Yes |

Collectors combine cloud-account `reader` with specialized CMDB-service `operator` (`cmdb_writer`)—never OS `operator` ([IAM] 2.4). Export adapters require write permissions on target cloud App Hubs and must use separate write identities, **never reusing** collector read-only identities (see Q10).

### 3.5 Unified Status Semantics (Consistent Across All Three Views)

| Status | Meaning | Display |
| --- | --- | --- |
| `pending` | No verified read-only identity or data source | Gray with `reason`; counts and costs show "unknown", never 0 |
| `failed` / `partial` | Latest collection or reconciliation failed/incomplete | Keep last good observation and badge clearly |
| `stale` | Exceeds freshness TTL | Display normally with stale badge |
| `complete` | Full scope, fresh data | Normal display |
| Implemented / Planned / Pending Acceptance | Delivery status of the feature itself ([PE] 1.3) | Shown separately in footer or feature matrix, never mixed with resource state |

## 4. Reconciliation and Sync Pipeline

```mermaid
flowchart LR
  subgraph SRC[Fact Inputs]
    G[GitOps pinned SHA<br/>catalog / resources / topology / labels]
    S[IaC cmdb.json<br/>Terraform managed scope]
    P[Provider read-only API<br/>cmdb.observations.v1]
    X[external_inventory<br/>with TTL]
    B[Billing API / export / Price Book]
    M[Observability metrics<br/>aggregated by app/env]
  end
  G --> R[Toolkit reconcile job<br/>pinned owner SHA]
  S --> R
  P --> I[Playbooks ingest<br/>render_ingest_sql.py] --> DB[(Shared CMDB<br/>schema cmdb)]
  X --> I
  R --> DB
  B --> F[Cost attribution<br/>placement TBD] --> DB
  M -.Health summary.-> DB
  DB --> V1[Cloud Hub view]
  DB --> V2[App Hub view]
  DB --> V3[FinOps view]
  DB --> E[Export adapter<br/>one-way export]
  E --> GA[Cloud-native App Hub / Resource Center]
  GA --- NB[Read-back as truth forbidden]
```

```mermaid
sequenceDiagram
  participant T as Toolkit reconcile job
  participant G as GitOps@SHA
  participant C as CMDB (cmdb_writer)
  participant O as Export adapter
  T->>G: Read catalog / resources / labels (fail if missing)
  T->>C: Read latest complete collection_runs & resources
  T->>T: Compute desired↔observed↔state matches & bindings
  T->>C: Tx write reconcile_runs / workload_bindings / desired_resources.observed_match
  T->>C: Write cost allocations (if stage enabled)
  T-->>T: Emit redacted receipt (SHA, input hash, counts)
  O->>C: Read matched bindings only
  O->>O: Render target cloud App Hub structure (no secrets)
  O-->>C: Write export receipt (success/fail); no resource fact write-back
```

Reconciliation rules:

1. **Pinned inputs**: GitOps/IaC/Playbooks/Toolkit all use fixed SHAs; missing declarations, SHA mismatches, or input-overridden targets fail closed ([PIPE] 4.1, [PE] 2 rule 6).
2. **Complete scopes only**: reconciliation consumes only `scope_complete = true` runs; partial/failed scopes retain old bindings marked `stale` ([CMDB] 4.2).
3. **Idempotent**: replaying identical `inputs_sha256` yields identical output; older runs never overwrite newer runs ([CMDB] 4.2, [IAM] 10).
4. **One-way**: export adapters only read CMDB; manual changes inside cloud-native App Hubs never flow back and will be overwritten or flagged as conflict on next export (semantics TBD).
5. **Zero side effects**: reconcile jobs never run Terraform apply, DNS, SSH, or probe installs, and never load backend credentials ([IAM] 4.2).
6. **Separate receipts**: collection, ingestion, reconciliation, and export receipts stay distinct, linked via correlation ID ([IAM] 10).
7. **Scheduling**: add a new Toolkit workflow or append `reconcile → export` to [CMDB] 9's proposed DAG `validate-scope → collect → normalize-and-commit → verify-receipt → publish`; Toolkit currently has **no** reconciliation or collection entrypoint (new).

## 5. Master Cross-Reference Table

| # | Item | Class | Source | Status |
| --- | --- | --- | --- | --- |
| 1 | Four-repo ownership and "GitOps declarations / IaC state / CMDB facts" split | Existing | [PE] 3.1, 3.3 | Contract exists |
| 2 | Desired vs. observed layering (`declared_only` never displays `running`) | Existing | [CMDB] 6; Toolkit `docs/resource-aggregation-model.md` | Source/docs |
| 3 | CMDB PG schema `cmdb` (`resources`, `observations`, `runs`, `relations`, `desired`, `monitoring`) | Existing | [CMDB] 4.1; `playbooks/contracts/cmdb-postgresql-v1/001, 002` | Implemented (UAT on-demand, [CMDB] 12); cron disabled |
| 4 | Resource unique key `(provider, account_ref, project_ref, resource_kind, native_resource_id)` | Existing | [CMDB] 4.1; [IAM] 10 | Implemented (schema) |
| 5 | `cmdb.observations.v1` envelope & GCP collector | Existing | [IAM] 5, 13.1; `iac_modules/.../cmdb-observations-contract.md` | Source; GCP implemented (UAT on-demand) |
| 6 | Six status dimensions (`provider_state` / `freshness` / `health` / `declaration` / `monitoring` / `lifecycle`) | Existing | [CMDB] 6 | Partially in schema; `health` pending |
| 7 | Providers lacking identity remain `pending` (not zero-resource success) | Existing | [VP] end; [IAM] 10; `CMDBCollectionScope.pending_providers` | In declarations; view unimplemented |
| 8 | Three-tier permissions (`reader`/`operator`/`admin`) across 3 layers | Existing | [IAM] 2.1, 2.4 | Planned (proposed-not-applied) |
| 9 | CMDB DB principals (`reader`/`writer`/`migrator`/`auditor`/`backup`) | Existing | [IAM] 9.4; [CMDB] 4; `001` GRANT | Implemented (schema grants); Vault live pending |
| 10 | CMDB Vault path `kv/<scope>/svc.plus/services/observability/database/cmdb/<principal>` | Existing | [VP]; [IAM] 7.3 | Planned; scope conflict (Q04) |
| 11 | Cloud read-only identity path `kv/<scope>/svc.plus/cloud/<provider>/<account>/{federation,api}/cmdb-readonly` | Existing | [VP]; [IAM] 7.2 | Planned |
| 12 | Terraform state key dimensions | Existing | [PE] 5.3; [PIPE] 7.1 | Contract exists |
| 13 | `cmdb.json` (`cmdb.v1`) as IaC → Playbooks resource truth | Existing | [PE] 5.2; `iac_modules/.../cmdb-inventory-contract.md` | Implemented ([PE] 11.11 PROD CMDB published) |
| 14 | `existing` / `external_inventory` with TTL | Existing | [PE] 5.4; [CMDB] 5 | Contract exists |
| 15 | Grafana `cmdb_postgres` datasource & read-only views | Existing | [CMDB] 7; Playbooks README | Implemented (UAT 6 panels); PROD pending |
| 16 | Provider catalog (`provider_catalog`) | Extended | [PIPE] 1.2; `gitops/iac/capabilities.yaml` | Planned |
| 17 | CloudAccount catalog + `identity_status` + `cost_source` | Extended | [PE] 4.2; [IAM] 3 | Planned |
| 18 | Region entity | Extended | `collection_runs.region_ref`, `resources.region` | Planned |
| 19 | PoP entity (from `GlobalMeshPools` declarations) | Extended | `topology/*/selfhost/global-mesh-pools.yaml`; [GM] Ch. 1–2 | Declarations exist; measurements unverified |
| 20 | Network as `resource_kind` + `contains` relation | New | — | Planned |
| 21 | Quota entity and collection | New | — | Planned |
| 22 | Unified labels `app/env/owner/tier` | New | Partial keys exist: GCP `labels.workload/environment/owner`; FINOPS-003 | Planned; conflicts with existing keys (Q01–Q03) |
| 23 | `resource_labels` table (observed vs. declared) | New | — | Planned |
| 24 | App / Service / Workload entities & `ApplicationCatalog` kind | New | Candidate names from `ResourceMatrix.target_domain`, [PE] 7.2.1 (`accounts`/`billing`/`console`) | Planned |
| 25 | `WorkloadBinding` and `match_state` | Extended | [CMDB] 6 declaration dim; `desired_resources.observed_match` | Planned |
| 26 | `resource_relations` carrying topology/mesh edges | Extended | [CMDB] 4.1 | Schema exists; relation collection pending |
| 27 | Reconcile job (Toolkit scheduled) & `reconcile_runs` | Extended | [CMDB] 9 proposed DAG; [IAM] 4.2, 10 | Planned; no Toolkit entrypoint yet |
| 28 | Export adapter (one-way to cloud-native App Hub / Resource Center) | New | — | Planned |
| 29 | Observability health aggregation by `app` label | Extended | [CMDB] 7 low-cardinality exporter metrics; Vector already emits `env`/`provider` | Planned (`app` label not yet injected) |
| 30 | Cost facts table | Extended | `billing-service` `cloud_vendor_costs`; [PE] 11.11 Billing #44; FINOPS-501 | Source/CI; not yet executed in PROD |
| 31 | Cost allocation to `app/env` and buckets | Extended | FINOPS-601/602/603 (`billing-service` docs) | Planned (Phase 2) |
| 32 | `pending_provider` cost bucket (distinct from 0) | New | Derived from [VP] pending principle | Planned |
| 33 | Price Book as VPS cost source | Extended | FINOPS-304 | Planned |
| 34 | Free-tier & shared metering rules | Existing | [PE] 7.2.2 | Doc baseline (verified 2026-10-06) |
| 35 | Hybrid/Selfhost/Serverless mode as workload `runtime_mode` | Existing | [PE] 5.1; [ORC] 1 | Contract exists |
| 36 | Include Hetzner/Contabo/Vultr in Cloud Hub coverage (`pending`) | New | Listed on product page; absent from `CMDBCollectionScope` | Unverified |
| 37 | Replace product page "last synced" with per-provider `last_complete_at` | New | — | Planned |

**Count**: 37 items total—17 existing, 11 extended, 9 new. "Existing" means cited in sources, not necessarily implemented; see the Status column.

## 6. Whitepaper Conflicts and Open Decisions

| ID | Issue | Conflicting Sources | Recommendation / Owner |
| --- | --- | --- | --- |
| Q01 | **`owner` semantics & label key set conflict**: GitOps sets `owner: platform-ops-toolkit` (tool); FINOPS-003 defines 8 keys (`team/product/service/cost_center/managed_by`); group aligned on 4 keys | `resources/**/gcp/*.yaml`; `billing-service` FINOPS-003 | User decision: redefine `owner` as responsible team, move old value to `managed_by`; decide whether FINOPS-003 converges to `app/env/owner/tier` + optional `cost_center` |
| Q02 | `app` granularity: should `agent-proxy-jp/us/sg` be workloads of one app or three apps? | `ResourceMatrix`, `labels.workload` | Recommend `app=agent-proxy`, with region in workload; needs user confirmation |
| Q03 | `tier` enum conflicts with `tier: out-of-band-network` | `GlobalMeshPools.metadata.labels` | Recommend renaming legacy value to `network_role` or another key |
| Q04 | **CMDB storage scope**: `CMDBCollectionScope` and [VP] use `environment: uat` / `kv/uat/...`; [IAM] 1.3/7.3 targets `storage_scope: shared` / `kv/shared/...` | [VP] vs. [IAM] | Follow [IAM] 1.3 targeting `shared`; migrate per [IAM] 11.1; new tables colocate in the same DB |
| Q05 | Unnormalized provider names: `gcp`/`gcp-cloud`, `akamai`/`akamai-cloud`/`linode`, `ucloud`/`ucloud-global`/`ulighthost`/`surfercloud`, `vultr`/`vultr-vps` coexist | GitOps paths, registry, CMDB, IAM schema | Maintain a provider alias map (registry owner: Toolkit/IaC) |
| Q06 | Inconsistent env enums: Toolkit allows `sit/uat/prod`; CMDB adds `shared/unknown`; IAM schema allows `sit/uat/prod`; GitOps has `dev` paths | `resource-aggregation-model.md`, `001`, `schemas/iam-integration.schema.yaml`, `resources/*/dev/` | Explicitly add `shared` per [CMDB] 4.1; decide whether to include `dev` |
| Q07 | **Cost facts placement**: `billing-service`'s `cloud_vendor_costs` sits in the business DB (PROD data plane, part of 53-table contract); this plan requires unified reconciliation in Shared CMDB | [PE] 11.11; `billing-service` NATIVE_FINOPS | Option A: keep cost facts in Billing, sync aggregates to CMDB; Option B: separate cost DB on Shared. Needs user + Billing owner decision |
| Q08 | `cloud_vendor_costs.cost_amount` uses `DOUBLE PRECISION`; `account_id` mixes AWS account/GCP project/Azure sub; secret path `kv/billing-service` violates [PE] 8.5 `kv/<scope>/<project>/<category>` | `billing-service` SQL, FINOPS-1201 | New tables use `numeric` and separate columns; migrate Vault path per 8.5 under separate review |
| Q09 | Observability stack wording mismatch: task brief says OTel + Prometheus + Loki; repo uses Victoria* + OTel Collector; product page says "Loki/Prom" | observability README vs. product page | Repo is authoritative; correct product page copy (pending user approval) |
| Q10 | Export adapters require cloud write access, conflicting with collector's read-only principle | [IAM] 4.2, 7.4 | Create distinct export-operator identities and Vault paths, reviewed per cloud; decide if Phase 1 includes export |
| Q11 | Product page 48 PoPs, 5 vendors, and traffic numbers are static defaults; GitOps PROD declares 41 regions; `global-mesh` maintains a second Supabase schema (`vps_providers/mesh_nodes`) | `global-mesh` `database/schema.sql`, `sync_vps_regions.py` | Switch product page to CMDB views; demote `global-mesh` tables to cache or retire (needs user decision) |
| Q12 | Directory for new kinds: `topology/shared/hub/` or elsewhere? `services/` is the inactive K8s/Flux track, so App Hub should source from `compose/` + Doco-CD | `gitops/services/README.md`; [PE] 5.1 describes `services/` as active config | GitOps owner decides; align [PE] 5.1 wording |
| Q13 | [PE] 7.1 and [ORC] reference `resource-matrix.json`, whereas the repo migrated to `topology/uat/hybrid/resource-matrix.yaml` and `AGENTS.md` bans JSON | [PE] 7.1 vs. `gitops/AGENTS.md` | Correct in next whitepaper revision |
| Q14 | Hetzner/Contabo sit outside the 6 Terraform providers; neither they nor Vultr appear in `CMDBCollectionScope` `pending_providers` | [PIPE] 1.2; `CMDBCollectionScope` | Register as `pending` first; decide `external_inventory` vs. Price Book |
| Q15 | Secondary allocation rules for Shared platform costs (observability/vault/CI) | FINOPS-602 | Show `shared_platform` bucket without secondary allocation in Phase 1 |
| Q16 | Current capabilities of `/panel/cloud-hub` and `/panel/finops` unknown | Requires login | User to supply screenshots or notes before mapping |

## 7. Phased Implementation Plan

| Phase | Deliverable | Gate Criteria | Owner |
| --- | --- | --- | --- |
| H0 Spec Review | Resolutions for this doc + Q01–Q06, Q12; label spec v1; provider alias map; env enum | User sign-off; zero account IDs or secrets in docs | User, GitOps |
| H1 Schema & Labels | GitOps: YAML schemas for `ApplicationCatalog`/`ProviderAccountCatalog` (+ validation); migrate GCP labels (`workload → app`, `environment → env`, `owner → managed_by` + new `owner`); add vultr/hetzner/contabo to `CMDBCollectionScope` `pending_providers` | YAML & contract checks pass; terraform plan confirms 0 destroy/replace ([PE] 12.3 stop condition) | GitOps → IaC renderer |
| H2 CMDB 003 Migration | `003_hub_model.sql` + views + grants; rehearse on UAT/isolated DB | `reader` write denied, `writer` DDL denied, idempotent replay ([CMDB] 9.1); backup verified restorable | Playbooks |
| H3 Cloud Hub Loop | GCP label & quota collection; `v_cloud_hub_coverage`; switch product page to read-only view API; display `pending` honestly | Same-run API counts match views; pending providers never show 0 | IaC, Playbooks, Console owner |
| H4 App Hub Loop | Toolkit reconcile job; `workload_bindings`; add `app` label to Vector templates; topology view | Every desired/observed drift carries status; health comes from Observability, never inferred by CMDB | Toolkit, Playbooks, Observability |
| H5 FinOps Loop | Finalize Q07 placement; ingest GCP/AWS lines into `cost_line_items`; attribution buckets; Price Book | Totals match invoices; `pending_provider` separated; allocations never double-count | Billing owner, Toolkit |
| H6 Export Adapter (Optional) | One-way export to one target cloud App Hub | Separate write identity; export receipt; zero read-back | IaC (cloud writes), Toolkit (orchestration) |
| H7 Multi-Cloud Coverage | AWS/Linode/UCloud/Cloudflare/Supabase/Vultr adapters ([IAM] 11 P4) | Verify each provider identity individually; report unsupported fields honestly | IaC |

Execution order follows [PE] 12.2: owner lands first → caller switches → UAT verifies → legacy path retired → docs merged. Never advance without a receipt. Modify zero cloud resources before H1; label static product-page numbers as "demo data" prior to H3 (pending user confirmation).
