---
title: UAT / PROD resource aggregation contract
description: Resource aggregation must distinguish between "desired configuration" and "observed runtime facts." GitOps files describe desired topology; they cannot serve as a CMDB of live cloud resources, nor can they alone mark a resource as healthy, active, or deployed
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# UAT / PROD resource aggregation contract

Resource aggregation must distinguish between "desired configuration" and "observed runtime facts."
GitOps files describe desired topology; they cannot serve as a CMDB of live cloud resources, nor can
they alone mark a resource as `healthy`, `active`, or `deployed`.

## Two Data Layers

| Data Layer | Authoritative Source | Allowed to Express | Not Allowed to Express |
| --- | --- | --- | --- |
| Desired state | GitOps declarations, workflow inputs, release tags | Desired provider, environment, region, plan, service domain, state namespace | Current instance ID, current public IP, current runtime status, live traffic |
| Observed state | Provider APIs, Cloudflare API, Cloud Run API, Supabase API, DNS queries, health checks, workflow run/CMDB artifacts | Actual resource ID/IP, status, version, last observed timestamp, health check result, traffic | Inferring from GitOps declarations that a resource has been created or is still running |

Aggregation pages and the CMDB use only Observed state as the source of runtime status. Desired
state is displayed as a separate `declared` layer linked by resource primary key; when no matching
observation record exists, the status must be `declared_only`, never `running`.

## Environment Isolation

Every record must carry `environment`, allowing only `sit`, `uat`, or `prod`. Same-named resources,
tags, workflow runs, IPs, and DNS records across UAT and PROD must never be merged. Each observation
record must contain at minimum:

```json
{
  "environment": "uat",
  "provider": "akamai-cloud",
  "resource_key": "svc.plus/uat/akamai/open-platform",
  "observed_at": "2026-09-27T00:00:00Z",
  "status": "running",
  "instance_id": "106021732",
  "public_ip": "45.79.175.119",
  "source": "akamai-api"
}
```

`instance_id`, `public_ip`, and `observed_at` must come only from provider APIs or CMDB artifacts
produced by deployment runs; they must not be written back as desired values in GitOps.
`service_domains` in GitOps is used solely to correlate DNS and health-check targets.

## Current UAT Alignment Baseline

- Akamai Cloud: observe all six namespaces from provider API / Terraform state first; GitOps
  `resources/svc.plus/uat/akamai/*.yaml` serves strictly as desired configuration.
- GCP, AWS, Cloudflare, Cloud Run, Supabase: display as `declared_only` until the corresponding
  provider syncer writes timestamped observation records.
- `observability.svc.plus`, `vault.svc.plus`: record DNS, HTTPS health checks, and target-node
  CMDB separately.
- `jp-xhttp-contabo.svc.plus`: retain as a migration source / legacy record; allow marking it as
  `retired` only after old node configuration is removed, a continuous observation window shows zero
  traffic, and the DNS cleanup step succeeds.

## Status Calculation

Recommended status precedence:

1. `retired`: migration cleanup is complete and DNS deletion is confirmed.
2. `running` / `degraded` / `stopped`: recent Observed state exists.
3. `declared_only`: only GitOps declarations exist, with no recent observation record.
4. `unknown`: neither declaration nor observation exists, or data is stale.

The GitHub Actions `daily-snapshot-summary-<environment>` artifact serves only as a release
pipeline observation record and cannot replace the provider CMDB. Environment overview pages must
display desired ref, observed source, and `observed_at` together to avoid mistaking "declared in
GitOps" for "actively running in the cloud."
