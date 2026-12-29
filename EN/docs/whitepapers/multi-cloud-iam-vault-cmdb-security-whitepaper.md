---
title: Multi-Cloud Resource Three-Tier Permissions, IAM and Vault Security Integration, and Shared CMDB Technical Specification Whitepaper
description: "reader/operator/admin permission contracts, IaC/Vault integration, Shared CMDB, and implementation acceptance specifications for every resource, service, and initialized OS, PostgreSQL, and Supabase user."
entity: open-platform
doc_type: whitepaper
lang: en
slug: multi-cloud-iam-vault-cmdb-security-whitepaper
status: active-with-implementation
date: 2026-10-28
category: reference
tags:
- multi-cloud
- iam
- vault
- least-privilege
- cmdb
- postgresql
- gitops
version: '1.3'
---

# Multi-Cloud Resource Three-Tier Permissions, IAM and Vault Security Integration, and Shared CMDB Technical Specification Whitepaper

Version: 1.3 · Planning baseline: 2026-10-10 · Implementation update: 2026-10-28 (Infrastructure-MCP-Server CMDB dynamic reconciliation, read-only CLI guardrails, and 15-edge dependency graph topology integration merged via PR #4) · Status: Core modules implemented and archived.

1.2 Supplement: Splits the three-tier permission model into three independent authorization layers—cloud account, host OS, and self-hosted service. Each layer is initialized and accepted separately without automatic inheritance.
1.3 Supplement: Dynamic CMDB reconciliation and the read-only `reader` policy are implemented via the Go-native Infrastructure-MCP-Server gateway, enabling dynamic multi-cloud asset aggregation across SIT/UAT/PROD, retrieval of the 15-edge `service/observability-gateway` dependency topology, and controlled execution of safe CLI tools. See [Infrastructure-MCP-Server Deployment, Centralized Observability, CMDB, and QMD Memory System End-to-End Delivery Specification](../reference/infrastructure-mcp-observability-cmdb-qmd-delivery-spec.md).

[Reference Index](../reference/index.md) · [Platform Engineering Whitepaper](multi-cloud-platform-engineering-whitepaper.md) · [Original CMDB Implementation Plan](../../../internal/ops/plans/multi-cloud-cmdb-postgresql-grafana-plan.zh.md)

## Executive Summary

The platform standardizes on a lightweight three-tier permission model: read-only `reader`, business operations `operator`, and administrator `admin`. Every resource or service must carry a three-tier permission contract, an explicit identity binding, and verifiable authorization boundaries. The three tiers represent capability levels—they do not require mechanically creating three static users per resource, nor do they allow all three tiers to share a single administrator credential.

Both the CMDB collector and the standalone PostgreSQL database `cmdb` run on the Shared host and observe the full inventory across Shared, UAT, and PROD. Source resource scope, collector execution scope, and database storage scope are recorded separately. IaC manages cloud identities and resource facts; Vault controls runtime secret access; Playbooks manage hosts, services, and databases; Toolkit/Pipeline handles authorized orchestration and evidence gates.

Three-tier permissions must be established during initialization rather than bolting on a `reader` user after deployment: cloud-account IAM, host OS authorization, self-hosted service control/data planes, database SQL roles, and Supabase application users/API policies are implemented separately. A role name in one layer never substitutes for capability verification in another.

This document defines the target specification and implementation plan. Authoring it does not create accounts, cloud IAM, Vault records, policies, roles, or bootstrap scripts, nor does it execute deployments, migrations, or live verification. Existing modules can be partially reused, but gaps remain in dedicated identities, field adapters, collection entrypoints, other provider adapters, and live acceptance.

## 1. Scope, Normative Levels, and Evidence Boundaries

### 1.1 Scope

Covers GCP, AWS, Linode/Akamai, UCloud, and serverless/managed resources such as Cloudflare and Supabase. Applies to cloud APIs, hosts, databases, application services, Observability, and related delivery workflows. Newly onboarded providers must implement the same permission and evidence contracts.

In this document, "must / prohibited" denotes target mandatory requirements; "recommended" denotes default choices adjustable via review; "pending verification" denotes items that cannot be shipped to production as-is. Planned component names, path templates, and contract examples do not imply executable implementations or valid credentials already exist.

### 1.2 Source Code Baseline

IaC reuse evaluation uses `iac_modules` at `origin/main@4dab50df81eceb58b4b31b46a2ba7404d70ad6cf` as its source baseline. Collection, authentication, publishing, and module evidence appear as pinned commit links in Section 13. Source presence proves only that an implementation can be inspected—not that the corresponding IAM/Vault configuration has been applied.

Earlier Shared-host Compute query `403` errors, database file credentials, and partial GCP ingestion results belong to [2026-10-09 historical evidence](../../../internal/ops/plans/cmdb-shared-uat-evidence-20261009.zh.md) and are not live state re-verified by this document. Host counts (GCP 7, AWS 1, Linode 1, UCloud TW/PH 1 each) are the initial reconciliation baseline, not a real-time inventory or completeness proof.

### 1.3 Relationship to Earlier Documents

| Earlier Statement | Current Target Convention | Migration Constraint |
| --- | --- | --- |
| Database connection and secret paths belong to UAT | Both CMDB execution and storage belong to Shared | Do not rebuild the DB, rewrite historical observations, or delete old credentials merely due to path renaming |
| `open-platform-shared` may alias another project | `open-platform-shared` and `open-platform-shared-510113` are two distinct native project IDs | Declare, authorize, collect, and reconcile separately |
| UAT collector aggregates PROD | Shared collector observes Shared/UAT/PROD | Cross-scope read-only auth does not grant cross-scope operator or admin privileges |
| Legacy deploy identity fields and legacy KV root path | New consumers adapt to this whitepaper's contract | Keep explicit compatibility contracts until legacy callers migrate; never silently fall back |

This section updates only the preferred interpretation of the target design and does not retroactively certify deployment status from older docs. The original plan, [Vault path plan](../../../internal/ops/plans/cmdb-vault-paths.zh.md), and historical evidence retain their applicable dates; subsequent code changes must align item by item.

## 2. Three-Tier Permissions per Resource and Service

### 2.1 Unified Capability Matrix

| Capability | `reader`: Read-Only | `operator`: Business Operations | `admin`: Administrator |
| --- | --- | --- | --- |
| View status, inventory, analytics, and logs within authorized scope | Allowed, sensitive fields restricted | Allowed | Allowed |
| Restart services, deploy, and routine config changes | Prohibited | Explicit resource and action allowlist only | Allowed, still subject to change gates |
| Business data writes | Prohibited | Scoped by table, API, or business responsibility | Scoped to target service admin duties |
| Read secrets | Prohibited by default | Exact records required to run only | No bulk reads by default; scoped to admin task |
| Create users, assign permissions, modify trust relationships | Prohibited | Prohibited | Allowed within authorized resource boundary |
| Resource destruction, DB wipe, major network/lifecycle changes | Prohibited | Prohibited by default | Allowed after approval, backup, and target confirmation |
| Modify own permissions or approve own elevation | Prohibited | Prohibited | Must not bypass independent approval |
| Delete independent audit evidence or disable platform auditing | Prohibited | Prohibited | Routine resource admins must not control independent audit storage |

`admin` denotes the highest management capability within the target resource/service, and does not automatically imply org root, cloud-account Administrator, or Vault root. Org-level IAM, cross-project grants, and platform audit controls belong to a separate administrative boundary.

`operator` does not equal "all non-admin privileges": deployment, restarts, business writes, etc. must be broken down finely to prevent indirect escalation via arbitrary scripts, instance identity replacement, secret injection, general sudo, or role passing/impersonation. Release permissions capable of executing new code or choosing a runtime identity must be reviewed separately.

### 2.2 Identity and Role Binding

1. Humans use named individual identities/groups; workloads use dedicated service accounts, roles, or API principals. Sharing admin accounts is prohibited.
2. Bind roles separately per provider, native account, scope, resource, or service. The same principal may be a `reader` on cloud APIs and a writer-type `operator` on specific CMDB tables.
3. Routine human and service identities carry no standing `admin` privileges; administrative actions use protected workflows and bounded sessions. Human privileged access should require MFA, approval, expiration, and auditing.
4. `auditor`, `backup`, and `migrator` are specialized duties, not forced into three login users: `auditor` is a read-only specialization, `backup` separates reviewed read/restore rights, and `migrator` is a protected administrative duty.
5. Break-glass emergency identities are registered, escrowed, drilled, and audited separately—never used as a fallback when a normal business flow lacks permissions.

### 2.3 Handling Inconsistent Product Capabilities

Every resource must define a three-tier target contract, but products may not natively support three-tier granular authorization. Record `supported`, `constrained`, `unsupported`, or `pending_verification`, along with scope, effective permissions, and compensating controls. Using a write token named `reader` to masquerade as read-only is prohibited; application proxies or workflow gates must not be represented as having eliminated underlying credential permissions.

Providers where a safe `reader` cannot be established do not enable standing API collection; an external inventory with provenance, timestamp, and TTL may be evaluated while keeping the API/permission gap documented.

### 2.4 Three Independent Authorization Layers

Platform permissions split into "Cloud Account Layer → OS Layer → Self-Hosted Service Layer." `reader / operator / admin` in the three layers share names but denote distinct boundaries with zero cross-layer inheritance: a cloud-account `operator` does not automatically gain a host shell, an OS `admin` does not automatically gain cloud IAM, and a self-hosted service `admin` does not automatically gain PostgreSQL, host, or cloud-account admin privileges.

| Layer | `reader`: Read-Only | `operator`: Business Operations | `admin`: Administrator |
| --- | --- | --- | --- |
| Cloud Account Layer | Read accounts/projects, resource lists, status, config summaries, and permitted audit/monitoring data; no create, modify, delete, start/stop, deploy, or IAM changes | Routine business actions on explicit resources/services only (e.g., deploy approved version, scale, restart designated service, update business config); no IAM/trust changes, billing ownership, or cross-scope grants | Manage resource lifecycle, networking, IAM, federation, keys, and policies within the approved account/project boundary; high-risk deletion, cross-account grants, and org-level actions still require independent approval |
| Host OS Layer | Restricted queries, redacted status/logs, and read-only diagnostics; no file writes, config edits, service control, sudo, Docker socket, networking, or user/key management | Operate approved business services, working directories, and controlled commands only; no general root, arbitrary sudo, package/network/user management, or escalation via writable scripts | Manage target host OS, packages, networking, users, services, files, and security policies; use named/temporary elevation with auditable sessions and changes |
| Self-Hosted Service Layer | View service status, business analytics, non-sensitive config, and permitted logs; no business writes, deploys, restarts, key management, or permission management | Routine business actions defined by the service, scoped data writes, approved deploy/rollback; no permission-model edits, unrelated secret reads, arbitrary code execution, or cross-tenant actions | Manage service config, versions, tenant/business permissions, data lifecycle, and controlled recovery; does not automatically hold underlying OS, cloud-account, or Vault root |

Cloud vendor "Viewer/Editor/Owner", Linux UID/GID/sudo, application RBAC, database ACLs, and Supabase Data API/RLS are distinct mechanisms. During implementation, translate the three-tier contract into each layer's real policy/grant/ACL and record `capability_status`; creating identically named users or groups alone is insufficient.

Cross-layer access uses the minimum combination: for example, the CMDB collector can be a cloud-account `reader` + self-hosted CMDB service `operator`, while still not an OS `operator`; Playbooks probe deployment may require exact OS `operator` without cloud-account `admin`; Grafana is a self-hosted service `reader` + PostgreSQL `reader` with no cloud-account identity. If any layer lacks capability, the task must fail or stay blocked rather than escalating to a higher layer.

Every resource/service declaration must include `cloud_access_profile`, `os_access_profile`, and `service_access_profile`; mark inapplicable layers `not_applicable` with a reason. Three-tier initialization receipts separately record cloud principal/role, OS user/group, service principal/role, effective policy digest, test timestamp, and owner version.

## 3. Shared Execution, Shared Storage, Full-Scope Observation

| Dimension | Contract Field | Target |
| --- | --- | --- |
| Collector runtime ownership | `execution_scope` | `shared` |
| CMDB database ownership | `storage_scope` | `shared` |
| Observed resource scopes | `observed_scopes` | `[shared, uat, prod]` |
| Individual resource provenance | existing observations `scope` | Retain the resource's actual ownership; do not rewrite to `shared` during aggregation |
| Cloud account identity | `account_ref`, `project_ref` | Native AWS account ID, GCP project ID, etc. |

The logical project is fixed to `svc.plus` and must never substitute for a cloud vendor's native account/project. Unconfirmed ownership uses `unknown`; resources shared across environments are modeled through relationship tables rather than duplicated as separate resources per environment.

The initial Shared placement targets `observability-shared-0` in `open-platform-shared`; re-verify native host ID, zone, capacity, and running services during implementation. Do not merge it with Observability instances in the other Shared project by name or domain.

A "standalone `cmdb` database" must have its own database/schema, roles, migrations, connection limits, backups, and restore lifecycle. Sharing a host with Observability does not provide failure-domain isolation; set collector concurrency, connection pools, disk/CPU/memory budgets, and database network restrictions, and assess shared host-root compromise risk.

Verification may run in UAT or an isolated drill, but that must never rewrite the target database's `storage_scope` to `uat`. Full-scope observation likewise does not authorize deploying agents to all hosts.

## 4. Owner Split and Two Execution Chains

| Layer | Owner Responsibilities | Must Not Own |
| --- | --- | --- |
| GitOps | Non-secret resource/identity bindings, three-tier permissions, scopes, versions, schedules, Vault references | Secret values, fabricating runtime facts |
| IaC Modules | Cloud IAM/federated trust, provider collectors, normalization, and resource-fact contracts | Host installs, DB engine deployment, SQL migrations |
| Playbooks | Host/service auth, Vault Agent config, PostgreSQL, migrations, ingestion execution, backup/restore, Grafana, scheduled collection services | Bypassing cloud admin auth, auto-deploying across the entire inventory |
| Toolkit/Pipeline | Action selection, approvals, identity selection, pinned-SHA dispatch, receipts, and gates | Duplicating a cloud/host executor; Pipeline is not a new resource owner |
| Vault Admin Boundary | Auth roles/policies, secret issuance, rotation, and revocation | Using KV names in place of real IAM or database permissions |

### 4.1 Authorization Provisioning Chain

GitOps declaration → contract validation → IaC render/plan → management approval → incremental IAM apply → exact identity and permission verification → redacted receipt.

The existing `bootstrap → account → resources → summary` flow can host authorization provisioning; routine CMDB changes must not implicitly trigger bootstrap. Cloud trust/IAM belongs to IaC, Vault roles/policies are applied through an independent protected admin workflow, and database permissions belong to Playbooks.

### 4.2 Routine Collection Chain

Scope check → collector identity resolution/verification → parallel read-only provider APIs → redacted observations/receipts → validation and idempotent ingestion → Grafana/coverage report.

Collection entrypoints forbid Terraform apply/destroy, bootstrap reconcile, DNS writes, instance start/stop, SSH, and probe installation. They do not load Terraform backend credentials. Cloud `reader` and minimal DB `writer` are authorized separately; discovering resources never grants management permissions.

## 5. Existing IaC Module Reuse and Change Inventory

| Existing Component | Source Behavior | Target Change |
| --- | --- | --- |
| GCP `modules/iam` | Independent `google_project_iam_member` grants | Reuse incremental grants; add explicit `reader/operator/admin` policy bindings |
| GCP `modules/identity` | Deployer SA, GitHub WIF, fixed Run/Artifact Registry admin rights | Do not use deployer for `reader`; add parameterized dedicated workload identity while preserving legacy module compatibility |
| AWS `modules/iam` | Role, passed trust, managed policy attachments | Reuse role skeleton; declare dedicated `reader/operator/admin` policies and add custom policy support at the owner if missing |
| AWS bootstrap identity | Deploy role attaches `AdministratorAccess` | Never use for CMDB collection; never infer read-only from role names |
| `unified/auth.py` | Reads legacy fields, unconditionally reads state, CI JWT login | Extract core helpers and add a collection resolver; do not reuse the full deployment resolver directly |
| GCP runtime identity check | Deploy UAT path asserts no access to PROD | Add a verifier for Shared full-scope collection while keeping existing deployment isolation checks |
| `publish-runtime` | Bootstrap-only, fixed legacy paths/fields | Do not use for new CMDB path publishing; add no Vault writer in this phase |
| `cmdb_collect_scope.py` | GCP Compute/Cloud Run, metadata/gcloud, ignores `identity_ref` | Integrate auth method, expected principal, `identity_ref`, and other adapters |
| Existing observations & receipts | Native identity, success/partial/fail, scope completeness | Reuse and version-extend with permission-contract and collection-scope evidence |

Planned new logical components—`ResourceAccessContract`, `CMDBIdentityBinding`, `cmdb_identity_resolver`, and `iac-cmdb-collect`—are proposed interfaces, not existing directories or commands.

New envs must obey repository rules: GitOps YAML is the human entrypoint, Python/Jinja2 expands explicit Terraform blocks, and envs use no HCL loops. Grant keys should be derived from stable role/principal/resource identifiers so reordering declaration lists never revokes or recreates existing bindings.

WIF pools/providers, OIDC providers, and state each have a single owner; new CMDB identities may reference reviewed trust resources, but must never duplicate identically named objects, take over existing state directly, or broaden legacy deployment trust. Reuse, import, and migration each require separate plans.

## 6. Versioned Non-Secret Declaration Contract

Every resource/service permission contract must include:

| Field Group | Required Information |
| --- | --- |
| Target identity | Logical project, scope, provider, native account/project, stable resource/service ID |
| Three-tier permissions | `reader/operator/admin` capabilities, explicit prohibitions, provider policy mapping, native support level |
| Principal binding | Workforce/workload type, expected principal, purpose, auth method, exact `identity_ref` |
| Execution constraints | Allowed actions, account/region scope, approvals, TTL/session duration, owner/version |
| Vault location | `vault_cluster_ref`, auth mount/role reference; never infer cluster from KV scope alone |
| Verification | Positive/negative tests, authorization evidence, exception expiry, rollback criteria |

Collection scopes must additionally include resource kind, region strategy, pagination, timeouts, concurrency, freshness, expected scope catalogue, writer reference, and schedule toggle.

`identity_ref` uniformly uses a logical KV path converted to an API path once by the dedicated resolver—forbidding double `/data/` insertion, arbitrary path overrides, or silent fallback to legacy/admin identities. `cloud_audience` and `vault_audience` are kept separate; the legacy `audience` field may only be interpreted inside explicitly versioned adapters.

Non-secret declarations describe config and authorization only—never passwords, tokens, STS credentials, or service-account private keys. Placeholder accounts, regions, and principals in examples must be verified via declarations and APIs, never treated as valid defaults.

## 7. Vault Paths, Fields, and Least-Privilege Access Specification

### 7.1 Path Rules

Use `kv/<scope>/<project>/<category>/.../<record>`, with logical project `svc.plus`. `scope` indicates record ownership, not caller runtime environment. Cloud resource records are separated by source scope and native account/project; CMDB database records belong to `shared`.

The logical KV v2 path `kv/shared/svc.plus/services/observability/database/cmdb/reader` maps to the read API path `kv/data/shared/svc.plus/services/observability/database/cmdb/reader`. Metadata uses `/metadata/`; standing consumers receive no `list` permission by default.

`cmdb-readonly` is a purpose record mapped to `access_profile=reader`. Operator and admin purposes must be declared, bound, and authorized independently; copying one token into three differently named records does not constitute privilege separation. Federation bindings are non-secret metadata that may retain Vault contract references; issuer/trust/permission declarations remain managed by GitOps/IaC.

### 7.2 Cloud Identity Paths and Fields

| Purpose | Logical Path | Field Contract & Constraints |
| --- | --- | --- |
| GCP read-only federation | `kv/<scope>/svc.plus/cloud/gcp/<project-id>/federation/cmdb-readonly` | `project_id`, `service_account_email`, `workload_identity_provider`, `cloud_audience`; WIF fields required only for federation; no private keys/access tokens |
| AWS read-only federation | `kv/<scope>/svc.plus/cloud/aws/<12-digit-account-id>/federation/cmdb-readonly` | `account_id`, `role_arn`, `cloud_audience`; require `audience` only when OIDC is actually used; Vault AssumeRole adds exact issuance ref |
| Linode API | `kv/<scope>/svc.plus/cloud/linode/<account-id>/api/cmdb-readonly` | `account_id`, `token`; account ID mapping and read capability must be live-verified |
| UCloud lightweight product API | `kv/<scope>/svc.plus/cloud/ucloud/<project-id>/api/cmdb-readonly` | `project_id`, `public_key`, `private_key`; never reuse a write key whose read-only status is unverified |
| Cloudflare API | `kv/<scope>/svc.plus/cloud/cloudflare/<account-id>/api/cmdb-readonly` | `account_id`, `api_token`; scoped to target account and required product read rights |
| Supabase Management API | `kv/<scope>/svc.plus/cloud/supabase/<organization-id>/api/cmdb-readonly` | `organization_id`, `management_token`; verify product auth capability; never substitute the DB `service_role` key |

GCP must separately declare `open-platform-shared`, `open-platform-shared-510113`, the confirmed UAT project, and `open-platform-prod`. Until a UAT project ID is confirmed, leave it `pending` rather than guessing. Native UCloud TW/PH region codes and product endpoints belong in GitOps, verified against live API contracts.

GCE metadata mode obtains project, expected SA, and allowed scope from workload binding declarations; never fabricate a WIF provider merely to satisfy federation fields. Cross-scope authorization permits only verified exact `reader` capabilities.

### 7.3 Database and Service Paths

| Purpose | Logical Path | Fields / Permissions |
| --- | --- | --- |
| CMDB migration | `kv/shared/svc.plus/services/observability/database/cmdb/migrator` | `host`, `port`, `database`, `username`, `password`, `sslmode`, `ca_ref`; protected migration workflow only |
| CMDB write | `kv/shared/svc.plus/services/observability/database/cmdb/writer` | Same connection fields; SELECT/INSERT/UPDATE on designated tables and required sequences |
| Grafana query | `kv/shared/svc.plus/services/observability/database/cmdb/reader` | Same connection fields; read-only redacted views |
| Audit query | `kv/shared/svc.plus/services/observability/database/cmdb/auditor` | Same connection fields; restricted history and receipt views |
| Backup read | `kv/shared/svc.plus/services/observability/database/cmdb/backup` | Same connection fields; reviewed by DB owner, never reuses `migrator` |
| Monitoring auth | `kv/<scope>/svc.plus/services/observability/integrations/remote-write/<binding>` | `metrics_username`, `metrics_password`, `logs_username`, `logs_password`; consumer field adapter, endpoint in GitOps |
| Exact SSH | `kv/<scope>/svc.plus/hosts/<provider-native-node-ref>/ssh/<user>` | `private_key` if needed, reviewed `known_hosts`; prefer OS Login on GCP; use stable safe encoding for node ref |

General services may declare `services/<service>/access/<reader|operator|admin>` purpose records, though static secret storage is not mandatory: dynamic identities store only necessary references without meaningless static passwords. Account bindings and group memberships are never implicitly driven by secret values.

Host initialization declares named users/workloads, UID/GID, three-tier group mappings, login method, allowed services, and SSH references in GitOps; never store a shared root password in KV as a three-tier identity. PostgreSQL/Supabase SQL login material follows `kv/<scope>/svc.plus/services/<service>/database/<database-binding>/<principal>`, where `database-binding` uniquely maps provider/project, actual database, and target endpoint; even when separate Supabase projects all name their database `postgres`, they must never share one binding. Capability groups are `NOLOGIN` with no password records; each `LOGIN` principal is delivered independently, and the three tiers must never share one DSN.

### 7.4 Consumer ACLs

| Consumer | Minimal Material | Must Not Receive |
| --- | --- | --- |
| Collector | Exact identity records for confirmed providers, CMDB `writer`; exact issuance endpoint right when using dynamic creds | `migrator`/`admin`, Terraform state, SSH, remote-write, cross-env wildcard read/list |
| Grafana | CMDB `reader` | `writer`/`migrator`, cloud tokens, all Vault secrets |
| Audit jobs | `auditor` | Business data writes, deleting independent audit evidence |
| Migration workflow | `migrator`, scoped to target and window | Standing distribution to collector or Grafana |
| Backup jobs | `backup` and exact backup destination capability | Standing restore / DB-wipe rights |
| Probe deployment | Exact SSH and corresponding remote-write binding | Reusing the full CMDB collector identity set |

Prohibit `kv/data/*`, the entire `shared/*` subtree, and cross-environment wildcard reads. Admin write/rotation identities are separate; standing consumers never alter authorization or rotate other principals' credentials. Self-token/lease renewal and cleanup are scoped individually by auth mechanism and never confer global revocation rights.

## 8. Runtime Authentication and Credential Delivery

### 8.1 GitHub Actions

CI obtains separate JWTs for Vault and for cloud vendors; never mix audiences. Vault JWT roles bind the actual repository, protected workflow, and ref/environment; cloud trust validates the corresponding issuer, audience, and subject/allowed claims. Never accept every repository or workflow solely because the issuer is GitHub. [Vault JWT Auth Rules](https://developer.hashicorp.com/vault/docs/auth/jwt).

CI uses short-lived `reader/operator/admin` sessions matched to the target capability; collection paths hold no state/backend permissions. Legacy `deploy_service_account`, `gcp_workload_identity_provider`, and `gcp_oidc_audience` fields are converted by explicitly versioned legacy adapters rather than mixing deployment semantics into the new contract.

### 8.2 Shared Host

GCP APIs prefer the attached runtime SA; if impersonation is needed, authorize only the exact target SA and review its effective capabilities. Never grant project-wide arbitrary SA impersonation just to run `reader` queries.

Vault access may use GCE instance-identity JWTs with GCP auth constrained by project, SA, zone, labels, etc.; metadata OAuth access tokens and Vault login JWTs are not the same credential. Vault server-side cloud permissions used to verify instances must also be reviewed independently. [Vault GCP Auth](https://developer.hashicorp.com/vault/docs/auth/gcp).

Workloads on the same host may share metadata identity. Review container/process isolation, metadata access, credential mounts, UID/GID, and allowed egress; a root-owned `0600` file alone does not prove identity isolation between services.

On the Shared host, AWS cannot rely on GitHub Actions OIDC runtime. Evaluate short-lived Vault AssumeRole; IaC creates the target role/policy/trust, and the Vault issuer must hold a real AWS identity with exact `AssumeRole` rights. `role_arn` in KV cannot issue credentials by itself. That issuer configuration is separate future authorization work not created by this document. [Vault AWS Secrets Engine](https://developer.hashicorp.com/vault/docs/secrets/aws).

### 8.3 Delivery and Rotation

Prefer short-lived credentials, on-demand issuance, and controlled file delivery. Use a dedicated UID or root-owned `0600` files inside restricted parent directories; never loosen permissions to world-readable for non-root consumers. Short-lived environment injection is limited to necessary processes and lifetimes.

Never print JWTs, tokens, DSNs, passwords, or private keys; never dump secrets via `env`/`set`, and never put secrets in CLI arguments, inventories, Git, public receipts, or build artifacts. Neither env injection nor `sensitive` flags replace leakage review.

Secrets must not persist in Terraform state via ordinary data/resource/output blocks; `sensitive` hides display output but values may still live in state/plan. Verify Terraform/provider version support before relying on ephemeral/write-only features—do not assume the current toolchain supports them. [Terraform Sensitive Data Guide](https://developer.hashicorp.com/terraform/language/manage-sensitive-data).

Rotation must verify consumer reload, connection recovery, and retirement of old material; re-fetch expired short-lived leases instead of caching indefinitely. Expired or revoked credentials must never be restored from old files to recover a service.

#### Independent Authorization and Updates for Feature SIT Lane Credentials

Each release pipeline must separately define the identity and purpose for target discovery, DNS publishing, and image pulls, read from the corresponding environment's Vault record via a restricted OIDC identity in a protected workflow. Workflows may read only the records they need; runtime identities cannot rotate credentials, read other environments, or alter grants. Production general-admin tokens must never be copied into SIT for convenience, nor may scopes be widened to pass a gate.

| Purpose | Least-Privilege Contract | Verification Focus |
| --- | --- | --- |
| Akamai / Linode target discovery | `linodes:read_only` | Verify actual scope and expiration at the provider; confirm read-only identity discovers targets without instance modification rights |
| Cloudflare lane DNS | Zone Read, DNS Read, and DNS Write for the target zone only | Verify effective policy, target zone, and expiration; DNS edits run through controlled release flows with saved receipts |
| GitHub Container Registry | Dedicated classic PAT with `read:packages` only | Verify token scope, username, and read grant on required images; valid scope does not guarantee every image is accessible |

When updating, the credential owner issues a new token with an explicit expiration, verifies actual permissions at the provider first, and an authorized admin writes it to the exact environment Vault record without terminal echo. Never put tokens in Git, shell history, logs, or release evidence. After submission, verify expected-workflow reads succeed, wrong workflow/ref/environment and sibling-record reads fail, and target discovery, DNS, and image pulls succeed; record owner, consumer, permissions, expiry, verification result, and revocation procedure. Once consumers use the new credential, revoke the old one via a controlled flow; expired or invalid old credentials are not reliable fallbacks.

Helper write scripts verify only the checks they explicitly implement. A GitHub scope check cannot substitute for an image-pull test; real Linode and Cloudflare policies must be verified separately with the provider. Token issuance or Vault write success likewise does not prove SIT deployment or business acceptance.

### 8.4 Initializing Three-Tier Capabilities for Host OS Users

Every newly provisioned, reinstalled, or adopted host must declare OS `reader/operator/admin` capability groups bound to named login users or dedicated workload users. Group names may carry a service/node prefix; three shared login accounts are not required. Audit existing cloud-image default users, OS Login, and other `sudoers` sources together—not only newly created users.

| OS Capability | `reader`: Read-Only | `operator`: Business Operations | `admin`: Administrator |
| --- | --- | --- | --- |
| Status & logs | Exact status queries and redacted logs; no full journal/process env exposure | Troubleshooting material for target business services | Full diagnostics within admin scope while still protecting secrets |
| Login method | Restricted query entrypoint for strict read-only; `nologin` if login unnecessary | Named login or restricted operational entrypoint; no root login | Named login with approved temporary elevation; break-glass root escrowed separately |
| Files & config | Cannot modify business files, service configs, credentials, users/keys, or grants | Designated business working dirs and approved configs only; no arbitrary system writes | Target host system and service administration under protected change control |
| Service control | No restart/reload/start/stop, deploy, or signals | Approved services and actions only | Manage host services and lifecycle |
| `sudo` / runtime identity | No general `sudo` or privileged groups | Exact action wrapper/`RunAs`; no arbitrary `sudo`, shell, interpreter, or editor | Root privileges on demand for admin tasks; must not claim ordinary file ACLs still constrain it |
| System & accounts | No package install, network edits, or account/group/key management | Same prohibitions; no general Docker socket or other escalation paths | Package, network, user, group, and security configuration management |

An ordinary Linux user without `sudo` is not strictly read-only: it can still write to `home`/`tmp`, run code, or modify writable files. If a `reader` contract requires query-only access, use a query entrypoint without general shell/SFTP upload and restrict forwarding, PTY, user `rc`, and other session channels; users needing a writable analysis workspace must be registered as a restricted-analysis exception, not labeled strict OS `reader`.

Restricted SSH entrypoints may evaluate `Match`/`ForceCommand` while explicitly disabling unnecessary TCP/agent/socket/X11 forwarding, user `rc`, and PTY. `ForceCommand` alone does not disable forwarding; verify rules against the actual OpenSSH version and OS Login compatibility. [OpenSSH sshd_config](https://man.openbsd.org/sshd_config).

`reader` query tools must have no pager/editor/shell escapes and must not return secrets or arbitrary file contents. Privileged `operator` wrappers, their parent directories, units, dependent scripts, and privileged `EnvironmentFile`s must not be writable by `operator`; strictly validate arguments and service names without executing user-interpolated shell commands. If business config can load code or change execution identity, move it behind an independent controlled release rather than leaving a writable escalation path.

Initialization is executed by Playbooks: first inventory image users, UID/GID, groups, and effective `sudo`/SSH config, halting on declaration conflicts; then create capability groups/named bindings, service system users, directory ACLs, and exact actions; validate syntax, test logins plus positive/negative cases; finally retire redundant default privileges safely. Never delete the sole working admin identity before verifying the new one. Change receipts record user/group/action and source digests without private keys, passwords, or full sensitive logs.

OS three-tier roles never automatically grant cloud IAM, Vault, or PostgreSQL admin rights. Application processes use dedicated service UIDs with no interactive login by default; inspect process env, file mounts, metadata, and DB sockets for cross-layer escalation paths.

## 9. PostgreSQL, Supabase Initialization, and Grafana Permission Mapping

### 9.1 General PostgreSQL User/Role Initialization

Every new database or service schema initialization must declare `<service>_reader`, `<service>_operator`, and `<service>_admin` capability groups plus dedicated `LOGIN` principals; capability groups should be `NOLOGIN`, and the object owner should be a separate `NOLOGIN` role. Include service/binding context in role names so separate databases do not confuse identically named roles.

| SQL Capability Group | Allowed | Prohibited / Isolated |
| --- | --- | --- |
| `reader` | `CONNECT` on target DB, required schema `USAGE`, `SELECT` on approved tables/columns or redacted views | DML, DDL, sequence `nextval`/`setval`, role admin, RLS bypass, writable functions/program entrypoints |
| `operator` | `reader` rights plus `INSERT`/`UPDATE` on designated tables and required sequences; `DELETE` only if separately approved | No `DELETE`/`TRUNCATE` by default, no ownership, DDL, `GRANT OPTION`, role admin, `REPLICATION`/`BYPASSRLS` |
| `admin` | Manage target objects, migrations, grants, and recovery within protected sessions per explicit owner/admin delegation | No cluster-wide `SUPERUSER`/`CREATEDB`/`CREATEROLE` by default; document managed-product unsupported rights |

Verify `reader`/`operator` login identities carry `NOSUPERUSER`, `NOCREATEDB`, `NOCREATEROLE`, `NOREPLICATION`, and `NOBYPASSRLS`; audit all memberships and `SET ROLE` paths so they cannot inherit or switch into `admin`/owner. `NOINHERIT` alone does not prove escalation prevention. PostgreSQL roles are cluster-level objects—`CREATEROLE`/`CREATEDB` are not scoped to one database; role creation/delegation is executed by a protected platform admin identity, never delegated to ordinary business `admin`. [PostgreSQL CREATE ROLE](https://www.postgresql.org/docs/current/sql-createrole.html).

Grants must cover databases, schemas, tables/columns, views, sequences, functions, and object ownership; audit `PUBLIC`, `TEMP`/`CREATE`, writable schemas/`search_path`, and `SECURITY DEFINER`. Analyze impact before modifying `PUBLIC` privileges on shared production clusters so other services do not break. `reader` may set default read-only transactions as a safeguard against mistakes, but the real boundary comes from ACL/RLS—not `default_transaction_read_only` alone. [Transaction Defaults](https://www.postgresql.org/docs/current/runtime-config-client.html#GUC-DEFAULT-TRANSACTION-READ-ONLY).

Grant existing objects explicitly and set default privileges for the actual creator of future objects; if migrations use another creator role, cover its rules too. Default privileges do not retroactively grant existing objects; never run unverified `ALL TABLES` across an entire business DB. [ALTER DEFAULT PRIVILEGES](https://www.postgresql.org/docs/current/sql-alterdefaultprivileges.html).

Database `admin` object ownership can bypass RLS; classify cross-tenant reads as an administrative risk rather than claiming owners stay restricted like business users. `reader`/`operator` must never hold ownership, `BYPASSRLS`, server file read/write, or program-execution roles; connections, role memberships, query timeouts, and effective grants all enter acceptance. [PostgreSQL RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html).

### 9.2 Supabase User and Role Initialization

Supabase must likewise satisfy the three-tier target contract while separating the following layers—never treating `admin` in one layer as `admin` in another:

| Layer | Three-Tier Implementation and Boundary |
| --- | --- |
| Direct DB connection | Create dedicated SQL capability groups and `LOGIN` principals per Section 9.1; verify effective `current_user`/`session_user` across direct/session/transaction poolers |
| App users & Data API | Server-trusted membership maps each Auth user to `reader/operator/admin`, combined with SQL grants, RLS, and controlled backend APIs; do not create a DB login per Auth user |
| Project/Org control plane | Use product-supported member roles and Management API identities, verified separately; app `admin` does not automatically gain Dashboard, SQL Editor, org, or platform admin rights |

Approved grants/RLS must ship alongside business data objects: `reader` reads approved data only, `operator` writes only designated business records without crossing tenants, and app `admin` tenant/service scope must be explicit. Built-in Supabase roles (`anon`/`authenticated`/`service_role`) do not map 1:1 to these three tiers; initialization must never rename, hijack, or bulk-reset platform roles or managed schemas such as `auth`/`storage`. [Supabase Postgres Roles](https://supabase.com/docs/guides/database/postgres/roles).

`service_role` and secret API keys backed by it bypass RLS and must never serve as ordinary `reader`/`operator` credentials or client-facing app `admin` identities. App roles must come from server-trusted authorization records/claims—never user-editable metadata; views, functions/RPCs, and other exposed endpoints must also enforce row/column boundaries. [Supabase RLS](https://supabase.com/docs/guides/database/postgres/row-level-security).

Managed Supabase `admin` holds only product-allowed project/DB management rights, not true cluster superuser, host OS root, or unrestricted platform control. For self-hosted Supabase, initialize host OS per Section 8.4 and DB per Section 9.1 separately; preserve required internal product identities without handing their logins to routine business users. [Supabase Superuser Limitations](https://supabase.com/docs/guides/database/postgres/roles-superuser).

### 9.3 Initialization Sequence and Release Gates

1. Pin the target host/database/Supabase project, version, owner, service schema, and all existing identities. Halt on role-name collisions, unknown memberships/grants, or unclear managed-product capabilities rather than forcibly adopting them.
2. Explicitly create the three-tier capability groups/roles and named/workload bindings; keep owner/migration/restore identities separate, deliver distinct runtime credentials, and never generate shared default passwords.
3. Initialize OS ACL/SSH/exact `sudo` actions; DB ACL/default privileges/RLS, network access, and TLS; and Supabase API grants, trusted app memberships, and control-plane auth—verifying each layer separately.
4. Execute allow/deny tests using real identities for each tier; never test `reader`/`operator` with `admin` credentials. For destructive negative cases in production, rely on policy evaluation, isolated drills, or approved side-effect-free checks.
5. Emit redacted initialization receipts bound to native host ID, database/project, principal, version, effective permission digest, and test results. Only when all three-tier contracts pass (or carry explicit unapproved exceptions) may normal service deployment proceed.
6. Subsequent deploys/probes only verify readiness—they never implicitly create users, backfill permissions, or reset passwords. Re-verify existing and new objects plus three-tier rights after restores, image rebuilds, schema migrations, and role rotations; retire expired `admin` sessions and live connections via lifecycle controls.

Playbooks owns OS and self-managed PostgreSQL/Supabase internal initialization and migrations; matching IaC adapters manage supported control-plane identities/roles on managed products. Do not hand OS user initialization or managed platform role edits to Terraform merely because a module is named `database provision`.

### 9.4 Specialized CMDB Roles and Grafana

| Database Principal | Permission Tier | Constraints |
| --- | --- | --- |
| `cmdb_reader` | `reader` | `CONNECT`, required schema `USAGE`, `SELECT` on redacted views; no writes, DDL, or role admin |
| `cmdb_auditor` | `reader` specialization | Authorized history/collection-receipt views; does not grant raw sensitive fields |
| `cmdb_writer` | `operator` specialization | `SELECT`/`INSERT`/`UPDATE` on designated tables and required sequences; no DDL, `DELETE`, role admin, or cross-DB access |
| `cmdb_migrator` | `admin` specialization | Target-schema migrations during protected windows; no cluster superuser by default |
| `cmdb_owner` | Object ownership | `NOLOGIN`; never used as a standing client |
| `cmdb_backup` | Independent backup duty | Reviewed read and tool/object rights; restores use a separate protected identity |

All three layers—Vault ACL, network access, and PostgreSQL `GRANT`—must pass. Inspect `PUBLIC`/default privileges, owner inheritance, `SECURITY DEFINER`, views, and future-object rights; a single rejected `UPDATE` does not prove complete isolation.

Remote DB connections enforce TLS, CA, and hostname verification; `ca_ref` must resolve to an actual trusted CA—never claim TLS is complete merely because the field is populated. Private Docker networking and remote TLS publishing are accepted separately; never expose port `5432` to the public internet.

Phase 1 may use exact KV static credentials provided there is a single secret source of truth and a rotation workflow. Later evaluate the PostgreSQL secrets engine for dynamic `writer` and static `reader` roles; fetch dynamic credentials from `database/creds/<role>` without copying them back to KV. Verify Grafana datasource updates and connection recovery on static-role rotation; note rootless static rotation is an Enterprise feature and cannot be assumed available. [Vault PostgreSQL Plugin](https://developer.hashicorp.com/vault/docs/secrets/databases/postgresql).

The existing Grafana homepage `default-home-dashboard` is the target display entrypoint, surfacing resource source scope/provider/region, collection health, and freshness. Grafana app-side `viewer`/`editor`/`admin` roles and PG `reader` are independent authorization layers—editing dashboards never grants DB `writer`.

## 10. Full-Scope Resource Collection, Normalization, and Auditing

"Full-scope" means complete coverage across registered orgs/accounts × Shared/UAT/PROD × products/resource kinds × regional/global scopes—not merely counting currently `RUNNING` hosts. Account and region discovery require authorized configuration; API visibility does not equal full organizational asset scope.

| Provider | Initial Capabilities & Future Scope |
| --- | --- |
| GCP | Compute (all states), Cloud Run; disks, networking, managed DBs onboarded per product capability matrix |
| AWS | EC2 with regional pagination; other services onboarded per adapter and exact permissions |
| Linode | Instances, account, and regions; other products onboarded per capability matrix |
| UCloud | TW/PH lightweight products first; UHost queries cannot prove lightweight-product completeness |
| Cloudflare | Workers/Pages services and deployment relationships; routes/revisions not double-counted as services |
| Supabase | Organization/project and managed DB relationships; avoid duplicate counting |

Every scope must record `enabled`, `supported`, `expected catalogue`, actual account/project, region, pagination completion, timestamp, success/partial/fail status, counts, and redacted errors. Platform-wide full coverage may only be claimed when every target scope succeeds; `unsupported`/`pending` entries remain in the coverage report and must never be dropped from the denominator.

Reuse `cmdb.observations.v1` and the native unique key `(provider, account_ref, project_ref, resource_kind, native_resource_id)`. Retain original provider state, scope, source, `observed_at`, and owner SHA; IPs and names are not resource identities.

Raw snapshots must pass a field allowlist redactor—never store full provider responses, env-var values, user data, startup scripts, or secrets. Scan free text as well as sensitive keys; public evidence contains only minimal verification facts, and PROD asset details are handled as controlled data.

`403`, disabled APIs, rate limits, and network/pagination failures record `unknown`/`partial`—never successful zero-resource results—retaining the last successful observation. Mark resources retired only when full scope collection and independent deletion confirmation both satisfy the contract. Ingestion uses idempotent run IDs, transactions/locks, content hashes, and timestamp ordering guards.

Collection receipts and DB ingestion receipts are stored separately, linked by shared run/correlation ID, GitOps SHA, IaC SHA, Playbooks SHA, target/scope, input hash, and migration version. Scheduled host runs also generate unique run IDs rather than faking GitHub run/attempt numbers.

Target bindings, live verification, exceptions, and last-test timestamps for three-tier permissions belong in non-secret authorization audit records separating `desired` from `observed`. Permission drift only alerts—`reader` never auto-remediates IAM. Audit retention and cleanup require independent approval and cannot be freely deleted by resource admins.

## 11. Implementation Batches, Migration, and Rollback

| Phase | Deliverables | Release Gate |
| --- | --- | --- |
| P0 Contract | Three-tier capability matrix, Shared architecture, native accounts, KV field versions, product coverage list | Zero unknown default accounts, zero secret values; differences from older targets logged |
| P1 IaC Owner | Cloud-account three-tier profiles, incremental IAM, dedicated workload identity, collection resolver/verifier, standalone collect entrypoint | Offline pos/neg tests, render/validate/plan; zero existing resource replace/destroy, zero deploy-admin fallback |
| P2 Independent Auth | Approved cloud IAM and Vault auth/ACL/credential delivery | Exact principal/path works, wrong principal rejected; this document does not authorize execution of this phase |
| P3 Shared GCP Closure | OS three-tier init, GCP collector, self-hosted Observability/CMDB service three-tier, Playbooks ingest, PG three-tier/specialized, Grafana query | Four identity-init gates (cloud/OS/service/DB), same-run native ID/count reconciliation, replay & role boundaries pass |
| P4 Multi-Cloud Coverage | AWS/Linode/UCloud/Cloudflare/Supabase adapters | Pagination/region/product permissions and identity verified; unsupported items reported transparently |
| P5 Always-On Enablement | Agent, scheduled collection service, resource budgets, freshness alerts, backup/restore | Credential expiry/rotation, fault isolation, continuous collection, and isolated restore drill pass |
| P6 Three-Tier Rollout | Cloud accounts, host OS, PostgreSQL/Supabase, and self-hosted service contracts with named/workload bindings | Three-tier acceptance and drift audits pass after init and recovery; gaps stay blocked |

Progress via owner implementation → pinned-SHA caller → contract/live verification → retiring legacy copies. This document neither creates nor completes bootstrap scripts; future Vault admin applications require separate scoping and authorization and must never be triggered implicitly by routine collection.

### 11.1 Migrating Legacy UAT Paths

1. Pin the actual Shared host, database/volume, connecting users, consumers, and old/new reference inventory.
2. Prepare Shared references and least-privilege grants in a protected admin flow; inspect new consumers only and never copy passwords into docs/PRs.
3. Back up and verify new `reader`/`writer`; cut over at pinned versions while recording datasource UIDs and scheduled job references.
4. Verify permissions, data, and connection recovery; rotate or retire legacy credentials. Rollbacks may use only still-valid, reviewed material.
5. Approve cleanup of legacy records, policies, or executors separately; never destroy databases, rebuild volumes, or rewrite historical source scopes merely because paths were renamed.

### 11.2 Non-Disruptive Verification Principles

Verify offline contracts, incremental plans, and isolated targets first; online read-only identities use approved calls such as `list`/`get`. Test negative privilege cases via policy simulation, contract tests, and isolated drills—never real restarts/deletes on production instances. Cross-environment collection never auto-enables production APIs, modifies production networking, or broadens admin grants.

Before Shared onboarding, confirm health, backups, resource budgets, and rollback for co-located host services. DB migrations, agent configs, and reloads run exclusively through exact-target workflows. Schema drills must never pollute production business databases.

## 12. Acceptance Criteria and Open Items

| Acceptance Item | Must Prove |
| --- | --- |
| `reader` | Reads authorized scope; cannot write, restart, deploy, edit IAM, or read unrelated secrets |
| `operator` | Approved routine actions succeed; role/pass/identity swap, permission admin, and unrelated data access are denied |
| `admin` | Scoped to explicit target management only; approval/TTL/audit enforced; no implicit elevation in normal flows |
| Cloud account layer | `reader/operator/admin` pass resource read, scoped business op, and target-account admin tests respectively; IAM/cross-account/org boundaries verified separately |
| OS initialization | `reader` has no general write/control entrypoint; `operator` gets exact service actions only; no unreviewed escalation via sudo/groups/sockets/units/metadata; retire old entrypoints only after verifying new ones |
| Self-hosted service layer | `reader` queries/analyzes with no writes; `operator` gets business allowlist only; `admin` manages service without OS/cloud/Vault root; cross-tenant and arbitrary-code paths denied |
| PostgreSQL initialization | Real tier identities connect properly; `reader` DML/sequence mutations denied; `operator` DDL/role admin/`SET ROLE` escalation denied; default privileges on new objects and post-restore ACLs verified |
| Supabase initialization | SQL, Auth/Data API, and control-plane roles verified separately; `reader` writes and `operator` cross-tenant access denied; app `admin` holds no `service_role`/client secret and gains no org admin automatically |
| Federation / Vault | Wrong issuer/audience/repo/workflow/ref/principal/account rejected; claims match accurately |
| Shared architecture | `execution_scope` and `storage_scope` are both `shared`; source scopes preserved; the two Shared projects are not merged |
| Cloud / DB separation | Collector holds cloud `reader` + minimal `writer`; Grafana holds no `writer`; `migrator` is not standing |
| Coverage completeness | All registered scope/product/region outcomes verifiable; fail/pending never turns into zero inventory |
| Data security | Snapshots and receipts redacted; stale runs cannot overwrite newer runs; replayed mutations rejected or handled per contract |
| Continuous operation | Short-lived credential refresh, expiry rejection, post-rotation recovery, concurrency/rate-limit/DB-failure handling controlled |
| Recovery | Isolated restore drill, version check, last-valid run and query recovery pass with zero impact on business DBs |

The source baseline includes partial GCP collection and the observations contract; still pending are Shared declaration/DB-reference alignment, real `identity_ref` consumption, three-layer initialization across cloud/OS/PostgreSQL/Supabase/self-hosted services, live Vault grants, other provider adapters, full-scope collection, and continuous-operation acceptance. No actual users or roles were created or verified here.

Every completed item must record exact PR/commit, environment, target, run, and evidence—clearly distinguishing design, static checks, CI, merge, deploy, and live acceptance. This document cannot serve as evidence that "permissions are applied," "full inventory is collected," or "11 probes are deployed."

### 12.4 2026-10-28 Implementation Progress: Infrastructure-MCP-Server CMDB and Read-Only Security Gateway

On 2026-10-28, the team completed the dynamic CMDB reconciliation engine, safe controlled CLI driver, and centralized observability gateway in `ai-workspace-infra/Infrastructure-MCP-Server`, merged into `main` via GitHub [PR #4](https://github.com/ai-workspace-infra/Infrastructure-MCP-Server/pull/4) (commit baseline `36f7441`):

1. **CMDB dynamic reconciliation & multi-cloud asset convergence**:
   * Implemented the three core asset tools: `infra.cmdb.summary`, `infra.cmdb.query`, and `infra.cmdb.sync`.
   * Established standardized `Resource`, `ServiceStatus`, and `EnvironmentSummary` data models supporting automated reconciliation across SIT (100% selfhost standby), UAT (Akamai Linode `45.79.175.119` + Vultr `167.179.105.137` + GCP Serverless hybrid), and PROD (GCP `34.81.174.112` + AWS Tokyo `43.207.194.92` + Vultr K3s + Cloudflare Edge).
2. **Read-only tier implementation (Safe CLI Guardrails)**:
   * Implemented controlled cloud/ops tool invocation via `infra.cli.exec` with an explicit command allowlist (`linode-cli`, `aws`, `gcloud`, `gh`, `curl`, `jq`).
   * Strictly enforces the read-only `reader` boundary, hard-blocking mutating verbs such as `delete`, `destroy`, `drop`, `rm`, `create`, `apply`, `push`, `write`, and any non-GET/HEAD `curl` action.
3. **Environment Graph 15-edge dependency topology integration**:
   * Supports calling `infra.cmdb.query` with `node_id: "service/observability-gateway"` to extract the 1-hop subgraph—precisely mapping 6 upstream orchestration/credential edges and 9 downstream telemetry/MCP exposure edges.
   * See [Infrastructure-MCP-Server Deployment, Centralized Observability, CMDB, and QMD Memory System End-to-End Delivery Specification](../reference/infrastructure-mcp-observability-cmdb-qmd-delivery-spec.md).

## 13. Sources and Maintenance

### 13.1 Pinned Source Evidence

- [GCP IAM incremental member module](https://github.com/ai-workspace-infra/iac_modules/blob/4dab50df81eceb58b4b31b46a2ba7404d70ad6cf/terraform-hcl-standard/gcp-cloud/modules/iam/main.tf).
- [GCP deployment identity and fixed admin rights](https://github.com/ai-workspace-infra/iac_modules/blob/4dab50df81eceb58b4b31b46a2ba7404d70ad6cf/terraform-hcl-standard/gcp-cloud/modules/identity/main.tf).
- [AWS IAM role module](https://github.com/ai-workspace-infra/iac_modules/blob/4dab50df81eceb58b4b31b46a2ba7404d70ad6cf/terraform-hcl-standard/aws-cloud/modules/iam/main.tf), [AWS bootstrap deployment identity](https://github.com/ai-workspace-infra/iac_modules/blob/4dab50df81eceb58b4b31b46a2ba7404d70ad6cf/terraform-hcl-standard/aws-cloud/bootstrap/identity/main.tf).
- [Existing deploy auth and UAT/PROD checks](https://github.com/ai-workspace-infra/iac_modules/blob/4dab50df81eceb58b4b31b46a2ba7404d70ad6cf/scripts/pipeline/unified/auth.py), [bootstrap-only publish entrypoint](https://github.com/ai-workspace-infra/iac_modules/blob/4dab50df81eceb58b4b31b46a2ba7404d70ad6cf/scripts/pipeline/unified_cli.py).
- [GCP scope collector](https://github.com/ai-workspace-infra/iac_modules/blob/4dab50df81eceb58b4b31b46a2ba7404d70ad6cf/terraform-hcl-standard/scripts/cmdb_collect_scope.py), [GCP token retrieval](https://github.com/ai-workspace-infra/iac_modules/blob/4dab50df81eceb58b4b31b46a2ba7404d70ad6cf/terraform-hcl-standard/scripts/cmdb_collect_gcp.py).
- [`observations.v1` contract](https://github.com/ai-workspace-infra/iac_modules/blob/4dab50df81eceb58b4b31b46a2ba7404d70ad6cf/terraform-hcl-standard/scripts/cmdb_observations_v1.py), [IaC env rendering constraints](https://github.com/ai-workspace-infra/iac_modules/blob/4dab50df81eceb58b4b31b46a2ba7404d70ad6cf/terraform-hcl-standard/AGENTS.md).

### 13.2 Related Plans

- [Multi-Cloud Platform Engineering Technical Whitepaper](multi-cloud-platform-engineering-whitepaper.md): this spec adopts its `scope/project/category` path convention; does not imply legacy consumers have migrated.
- [CMDB Implementation Plan](../../../internal/ops/plans/multi-cloud-cmdb-postgresql-grafana-plan.zh.md), [Legacy Vault Path Plan](../../../internal/ops/plans/cmdb-vault-paths.zh.md): architecture and path conflicts follow Section 1.3; historical baselines retained.
- [Multi-Cloud IaC Owner/Caller Migration Log](../../../internal/ops/plans/multi-cloud-iac-cleanup-batches-20261007.zh.md): reuses ownership, pinned versions, and receipts; its read-only dry-run does not serve as live acceptance for this spec.
- [Shared Historical Verification Record](../../../internal/ops/plans/cmdb-shared-uat-evidence-20261009.zh.md): UAT naming in the historical record is not the target ownership of this `storage_scope`.
- [Supabase Dedicated Read-Only Role, RLS, and Controlled Connection Reference](../reference/supabase-operations.md): historical specialization for a read-only source account does not mean all PostgreSQL/Supabase users have completed three-tier initialization.

Official references were checked as of 2026-10-10; verify actual Vault, Terraform/provider, cloud API versions, and licenses before implementation. Spec changes must synchronize GitOps schemas, IaC/Playbooks consumers, Toolkit gates, and verification evidence, and re-review least-privilege boundaries.
