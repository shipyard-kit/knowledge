---
title: Shared / UAT / PROD Multi-Cloud Environment and Release Pipeline Planning
description: "Date: 2026-09-30. Status: Planning and control-plane contract; no resource changes or releases have been executed."
entity: open-platform
doc_type: reference
lang: en
status: published
slug: shared-uat-prod-multicloud-environment-delivery
tags:
  - open-platform
  - multi-cloud
  - gitops
---

# Shared / UAT / PROD Multi-Cloud Environment and Release Pipeline Planning

Date: 2026-09-30. Status: Planning and control-plane contract; no resource changes or releases have been executed.

This document consolidates the latest targets, code inspection findings, and implementation acceptance items; it is not a new runtime matrix. Resource declarations remain authoritative in approved GitOps commits; target tables here cannot substitute for GitOps. Existing local workflow edits are not treated as merged implementations.

Related historical issues: [Epic #838](https://github.com/ai-workspace-infra/platform-ops-toolkit/issues/838), [Resource Provisioning #845](https://github.com/ai-workspace-infra/platform-ops-toolkit/issues/845), [Deployment and Migration #846](https://github.com/ai-workspace-infra/platform-ops-toolkit/issues/846). #838 still describes the legacy six-Akamai namespaces; before implementation, new tasks must be added or split out and linked to this plan—historical acceptance criteria must not be treated as the current multi-cloud target.

This implementation pass covers environment documentation, the Daily Snapshot read-only Shared readiness gate, and its contract tests; it does not execute Terraform `plan/apply/destroy`, state import/removal, Org Policy writes, DNS cutovers, data migrations, or GitHub workflow dispatches.

## 1. Engineering Standards and Responsibility Boundaries

Follows the GitOps single-source-of-truth, IaC/configuration decoupling, immutable release, anti-false-green, and requirement traceability rules in [engineering-standards](https://github.com/ai-workspace-lab/xworkspace-core-skills/tree/26463ee076784d2c6ab39d3c86da5373406b880d/skills/engineering-standards). Parts of that standard's repository map still describe older implementations such as Vultr-only; this plan relies on actual code inspection and does not copy outdated runtime routing.

| Layer | Authoritative Source / Repo | Responsible For | Prohibited |
| --- | --- | --- | --- |
| Requirements | Issue / approval records | Goals, scope, acceptance, and authorization | Silently overriding new requirements with old issues |
| Non-sensitive desired config | `gitops` | Provider, account ref, project, region, sizing, lifecycle, allowlists, service dependencies | Secret values, generated inventories, second environment matrices |
| Sensitive data | Vault KV / dynamic secrets | Provider credentials, SSH material, service credentials | Placing in GitOps, docs, public logs, or dispatch inputs |
| IaC | `iac_modules` | Provider adapters, renderers, backends, cloud resources, runtime outputs | Software deployment, data migration, hand-written host inventories |
| Config delivery | `playbooks` / dedicated service repos | SSH bootstrap, Caddy, runtime, service and monitoring probes, explicit migrations | Taking over Terraform resources or maintaining a second topology |
| Orchestration | `platform-ops-toolkit` | OIDC, approvals, invocations, dependency gates, evidence aggregation | Copying provider modules or app build implementations |
| Artifacts | CI / `artifacts` | Images, packages, digests, provenance | Passing off a rebuilt `main` as an accepted version |

When standards, historical docs, and new requirements conflict, record the discrepancy and update the issue; do not unilaterally adjust environments, permissions, or resources in this pass.

## 2. Environments and Project Identity

| Scope | Platform Domain Space | Actual GCP Project ID | Release Entry / Boundary |
| --- | --- | --- | --- |
| Shared | `svc.plus` | `open-platform-shared-510113` | Independent Open Platform lifecycle; excluded from the Hybrid business matrix |
| UAT | `onwalk.net` | `open-platform-uat` | Daily Snapshot → UAT Hybrid → Selfhost / Serverless |
| PROD | `svc.plus` | `open-platform-prod` | Immutable promotion of successful UAT artifacts → production approval → PROD Hybrid |

`open-platform-shared` is a display name / existing account config identifier, not the actual GCP project ID. `project_id` in declarations, WIF target service accounts, and cloud API queries must explicitly point to `open-platform-shared-510113`.

The logical project in the GitOps path, `state_project` in state, the provider's account identifier, and GCP `project_id` are distinct fields and must not be guessed from domain or display name. Existing `xworktech` and `open-platform-shared` account references must resolve through controlled config to verifiable cloud identities rather than claiming they are actual project IDs. Multiple accounts are resolved row by row and cannot be overridden by a global workflow provider/account.

`xworktech.com` serves only as the homepage/organization identifier, not the default for new platform resource paths or domains. Existing `resources/svc.plus/uat/**` paths require item-by-item migration review; renaming paths alone must not change existing backend identities.

The protected `open-platform-prod/vault-prod-0` is preserved independently: dedicated Vault primary node and `net_security_vault` Gateway; not reused by UAT Web SaaS, not imported into business state, not renamed, and not destroyed.

## 3. Shared: Three Separate States, Independent Service Lifecycles

| Namespace | GitOps Manifest (Current `main`) | Instance | Target Responsibility |
| --- | --- | --- | --- |
| `open-platform-shared-vault` | `resources/svc.plus/shared/gcp/open-platform-shared-vault.yaml` | `vault-shared-0` | Vault; keep old source node, migration requires separate approval |
| `open-platform-shared-observability` | `resources/svc.plus/shared/gcp/open-platform-shared-observability.yaml` | `observability-shared-0` | Observability; verify historical data and Grafana dashboard retention |
| `open-platform-shared-iam` | `resources/svc.plus/shared/gcp/open-platform-shared-iam.yaml` | `iam-shared-0` | IAM / ZITADEL |

All three declarations currently target `open-platform-shared-510113 / asia-east1 / asia-east1-a` and request public IPs. Vault currently uses machine type `e2-highcpu-2`; Observability/IAM use `e2-medium`. Abstract CPU/memory labels do not prove cloud sizing capability; verify shared-core vs. dedicated, actual memory, and available capacity.

Each state key is independent:

```text
terraform/shared/open-platform-shared-510113/gcp-cloud/open-platform-shared/open-platform-shared-vault/terraform.tfstate
terraform/shared/open-platform-shared-510113/gcp-cloud/open-platform-shared/open-platform-shared-observability/terraform.tfstate
terraform/shared/open-platform-shared-510113/gcp-cloud/open-platform-shared/open-platform-shared-iam/terraform.tfstate
```

These are the verified declared keys and do not imply remote state or instance existence was verified in this pass. All three states lock independently; outputs from one resource cannot serve as success evidence for another.

The standalone `open-platform-orchestrator.yml` handles authorized resource provisioning, deployment, upgrades, and migrations; it invokes `vault-server.yml`, `observability-server.yml`, and the corresponding IAM delivery entry point. Ordinary business releases only consume ready services and never call these services' deployment entry points.

Current shared declarations set `xconnect_mode=member / role=one`, joining `net_security_vault: 10.79.0.0/24`; the protected legacy Vault node remains the Gateway. The new shared Vault must not become a second Gateway, and the shared security network must not become the default UAT business network.

## 4. Latest Business Target Matrix (Pending Rollout into GitOps)

`open-platform-shared` is completely excluded from the tables below. Hybrid `all` expands only the approved business declarations for that environment, selecting the provider per row rather than forcing `all` onto one cloud.

### 4.1 UAT

| Order | Namespace | Management Mode | Provider | Sizing / Lifecycle |
| --- | --- | --- | --- | --- |
| 1 | `web-saas` | Persistent host + Serverless | GCP | Dedicated business host; stop/start allowed, destroy forbidden; sizing explicitly declared |
| 2 | `ai-workspace` | Existing Selfhost | GCP/private | Reuses existing host declared in GitOps by default; does not create a Terraform VM; creating a new one requires explicitly enabling a separate IaC workflow |
| 3 | `agent-proxy-jp` | Terraform | AWS Spot | 2C2G, max lease 3600 seconds |
| 4 | `agent-proxy-us` | Terraform | GCP Spot | 2C2G, max runtime 3600 seconds |
| 5 | `agent-proxy-sg` | Terraform | GCP Spot | 2C2G, max runtime 3600 seconds |

Whether UAT TW/PH continue to participate in `all` must be explicitly decided in the new GitOps matrix; the latest UAT list omits them, so they are not appended by default. If added by declaration, they still use the `existing` adapter and do not enter Terraform state.

### 4.2 PROD

| Order | Namespace | Management Mode | Provider | Sizing / Lifecycle |
| --- | --- | --- | --- | --- |
| 1 | `web-saas` | Persistent host + Serverless | GCP | Dedicated business host; stop/start allowed, destroy forbidden |
| 2 | `ai-workspace` | Existing Selfhost | GCP/private | Reuses existing host declared in GitOps by default; does not create a Terraform VM; creating a new one requires explicitly enabling a separate IaC workflow |
| 3 | `agent-proxy-jp` | Terraform | AWS | 2C2G, persistent, destroy forbidden |
| 4 | `agent-proxy-us` | Terraform | GCP | 2C2G, persistent, destroy forbidden |
| 5 | `agent-proxy-sg` | Terraform | Akamai Cloud | 2C2G, persistent, destroy forbidden |
| 6 | `agent-proxy-tw` | existing | Ulighthost | Reused; does not enter Terraform state |
| 7 | `agent-proxy-ph` | existing | Ulighthost | Reused; does not enter Terraform state |

This is the default distribution, not a hardcoded provider allowlist: changing regions, accounts, or providers requires a GitOps PR and compatibility preflight; when an existing resource's identity changes, create a migration plan first rather than changing the provider directly in an old state.

The Web SaaS frontend runs on Cloudflare Pages + Workers (SSR / edge gateway). Default backend is Selfhost-first API + PostgreSQL; Cloud Run is a declared fallback/traffic-splitting target, and Supabase is used according to approved data responsibilities. Workers do not hold PostgreSQL admin credentials directly; write requests must not automatically retry across backends without verified idempotency and single-writer guarantees.

Spot "1 hour" is a runtime cap/lease, not a guarantee of running for a full hour. The current GCP module termination action is `STOP`; stopping is not deletion, and disks and other resources still need separate accounting. AWS's 1h cap must have a verifiable lease/stop or cleanup mechanism rather than relying solely on Spot reclamation. No automatic destroy authorization exists in this pass. Memory data such as QMD must live off the ephemeral root disk with verified recovery.

## 5. Multi-Cloud IaC Renderer: Unified Contract, Provider-Specific Adapters

```text
Environment resource matrix from pinned GitOps commit
  → Validate environment / project / account / namespace / management_mode
  → provider registry (resolved per row; no overriding specific providers)
      ├─ terraform → provider renderer → isolated workdir / backend / plan
      └─ existing  → external resource fact check → inventory / CMDB (no Terraform)
  → Unified CMDB → dynamic inventory → Playbooks domain CD
```

| Registry Provider | GitOps Directory Alias | Current IaC Tree / Renderer | Mode and Public-Network Inspection |
| --- | --- | --- | --- |
| `aws-cloud` | `aws` | `terraform-hcl-standard/aws-cloud/scripts/generate.py` | Terraform; VPC/subnet routing, public IP, SG, instance identity |
| `gcp-cloud` | `gcp` | `terraform-hcl-standard/gcp-cloud/scripts/generate.py` | Terraform; GCP Org Policy, access_config, firewall, OS Login |
| `akamai-cloud` | `akamai` | `terraform-hcl-standard/akamai-cloud/scripts/generate.py` | Terraform / `linode/linode`; actual account, regional sizing, public IP, firewall |
| `vultr-vps` | `vultr` | `terraform-hcl-standard/vultr-vps/scripts/generate.py` | Terraform; plan/region, IP, firewall, in-place resize direction |
| `ucloud` | `ucloud` | `terraform-hcl-standard/ucloud/scripts/generate.py` | Terraform / UHost; bootstrap key-pair/SG outputs, VPC/subnet, EIP association and capacity |
| `ulighthost` | `ulighthost` | No Terraform tree | existing-only; Vault host facts and ownership checks |

The current registry also lists `azure-cloud` as an extension adapter; this pass focuses on the five clouds above. Having a module/registry entry does not mean that cloud has completed acceptance for this release.

In particular, do not carry over the outdated assumption that "UCloud never supports Terraform": current `main` includes a UHost module; Ulighthost and UHost must be kept separate. Even if a provider supports Terraform, an explicit `existing` declaration must never be automatically converted into create/import/apply.

Unified renderer requirements:

1. Explicitly accept `--resources` and `--workdir` and record the input GitOps SHA; fail when declarations are missing instead of falling back to production directories.
2. Normalize different YAML dialects into the same identity object, verifying namespace uniqueness and order.
3. Expand explicit resource blocks via Python/Jinja; modules express only provider resource capabilities and do not carry environment topology.
4. Maintain one-to-one mapping between resource names and state; domain or runtime tag changes must not trigger unintended VM rebuilds.
5. Distinguish `persistent`/`spot`/`existing` explicitly; never send persistent hosts into a default Spot module.
6. Public network capability, deletion protection, and duration limits are provider capabilities—do not invent fake cross-cloud equivalence fields; fail or explicitly state limitations when unsupported.
7. `render` reads no provider private keys and performs no cloud writes; `inventory` merges declarations with the current Terraform outputs and must not use stale IPs.
8. Derived HCL, tfvars, and inventories are not committed to repositories; sensitive plan/state content must not become public artifacts.

State contract:

```text
terraform/<env>/<state-project>/<provider>/<resolved-account>/<namespace>/terraform.tfstate
terraform/<env>/<state-project>/<provider>/<resolved-account>/<namespace>/terraform.tfstate.tflock
```

`state-project` is the validated logical state project; the actual GCP project uses `project_id` separately. All adapters and workflows must use the exact same calculation rule. Currently the GCP renderer supports `spec.state_project`, while the reusable workflow still checks keys by `project_id`; this must be unified first rather than masking the contract conflict by moving S3 keys.

The S3-compatible backend parameter entry stays `TF_STATE_*` in `kv/data/CICD/<env>/iac_state` (bucket, region, endpoint, and required auth fields). Preserve `endpoint` rather than forcing native AWS-only endpoints; verify the target object store supports the locking mechanism, Versioning, and encryption used. Backend credentials and cloud resource provider credentials remain separate, injected at runtime, and never hardcoded in HCL/tfvars.

## 6. Six-Stage Public VM Delivery Chain and Evidence

```text
GitOps allowlist / network intent
  ↓
Multi-cloud IaC renderer
  ↓
Provider policy / network constraints (Org Policy on GCP)
  ↓
Terraform VM public_ip / network & firewall
  ↓
CMDB / inventory
  ↓
Playbook SSH, Caddy, Observability / XConnect verification
```

| Checkpoint | Inputs & Responsible Layer | Required Evidence | Where to Stop on Failure |
| --- | --- | --- | --- |
| GitOps allowlist | Exact project/zone/instance; GitOps | Commit SHA, parsed list, resource uniqueness | Before rendering |
| IaC renderer | Provider schema, mode, backend identity; IaC | Renderer SHA, config identity of generated plan, key/lock scope | Before init/apply |
| GCP Org Policy | `compute.vmExternalIpAccess`; admin seed or single owner state | Effective `allowedValues` on target project compared against declaration | Before VM apply |
| VM public IP & network | Provider outputs, firewall, SSH authorization; IaC | Project/zone/instance ID, state, public/private IP, actual public network config | Before inventory/SSH |
| CMDB/inventory | Current output + non-sensitive static fields; IaC/adapter | Host count, instance ID, target groups, resolved `ansible_host` | Before Playbook |
| Config & services | CMDB + Vault; Playbooks | Actual matched hosts, SSH/sudo, Caddy/TLS, probe ingestion and heartbeats | Before release summary |

### GCP Policy Ownership

`manage_external_ip_policy=false` means an admin bootstrap has already written the policy, routine WIF only reads to verify, and the renderer does not generate a policy resource; in this mode you cannot claim Terraform "applied Org Policy." The Shared Vault declaration currently uses this mode; an "owns policy" comment is not proof of state ownership.

If switched to Terraform management, each project-level constraint may have only one owner state; first verify the exact policy ID, back up the existing spec, check whether any state already owns it, and import under separate approval. Other namespaces only consume it rather than each creating the same policy. Business deployment accounts do not receive org-wide `policyAdmin` just because a lookup failed.

Public-network acceptance must verify the effective allowlist, VM `access_config`/EIP, public routing, firewall, and SSH authorization together; `public_ip: true` or Terraform exiting `0` alone is insufficient. Shared and UAT lists must never be mixed; negative tests must not permit undeclared instances.

### CMDB and Configuration Layer

Unified host records should include environment, provider, actual account/project, namespace, instance ID, public/private IP, `ansible_user`, groups, declaration SHA, and generation timestamp; `existing` records carry external identity/source rather than a fabricated Terraform address.

The current GCP CMDB is a mixed structure containing project metadata, `vault_nodes`, and some top-level host records, while dynamic inventory consumes each entry as a host dict. Normalize at the handoff layer or use an explicit dedicated consumer entry point; never treat every JSON key as an SSH host.

After generating dynamic inventory, verify target count is non-zero and instance IDs match the cloud side before checking SSH/sudo. Validate Caddy configuration before reloading, resolve domains from the current environment declaration, and verify both TLS and edge HTTPS. Monitoring probes default to enabled, but you must verify the configured Observability gateway receives fresh-timestamp metrics/logs from this node; a service being `active` does not prove monitoring ingestion.

XConnect acceptance distinguishes control-plane ACK, specific peer handshake, and private-network ping/HTTP markers. Gateway, CIDR, and One/controller addresses resolve from GitOps and must never hardcode TW/PH in workflows. Revoking connection authorization when a node stops or its lease expires is a separate lifecycle concern.

## 7. Daily Snapshot: Check Shared Readiness Only, Then Release Business Versions

Target entry point: [daily-main-snapshot.yaml](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/workflows/daily-main-snapshot.yaml).

```text
Resolve SHAs across repos → Create immutable daily tag → Verify all required builds/artifacts
  → Vault readiness
  → Observability readiness
  → IAM readiness
  → dispatch UAT Hybrid (pinned GitOps SHA / tag / correlation ID)
  → Wait for Selfhost + Serverless + backend/frontend/monitoring acceptance to all pass
  → Retain UAT evidence
  → Explicitly promote the same artifacts to an official release (production approval)
  → PROD Hybrid → Wait for complete release result
```

Daily's `Vault → Observability → IAM` chain is a serial read-only check, not three infrastructure apply jobs. If any service is unavailable, stop and link to the standalone platform workflow; never automatically install, upgrade, initialize, unseal, restart, restore, migrate, or switch DNS. Builds may run in parallel, but business dispatch must depend on all readiness gates succeeding.

| Service | Read-Only Readiness Standard (Target) | Boundary |
| --- | --- | --- |
| Vault | Healthy TLS; `/v1/sys/health` and allowed standby states match contract; `initialized=true`, `sealed=false`; minimal read-only independent OIDC probe when needed | Does not init/unseal, export KV, or expose admin tokens to deployment accounts |
| Observability | Configured entry point health; Grafana `database=ok`; configured metrics/logs/traces endpoints healthy | Daily does not restore data; fresh probe ingestion is verified in business deployment acceptance |
| IAM | OIDC discovery and health endpoints for the configured issuer succeed and issuer matches; restricted client check when needed | Final readiness path must be confirmed against the current ZITADEL role; do not substitute login page HTTP 200 |

Probe URLs, allowed status codes, timeouts, and certificate requirements go into GitOps shared dependency declarations; read-only auth comes from Vault. UAT explicitly consuming Shared services is an approved dependency, not a fallback to PROD after missing parameters. Missing declarations or outputs must never skip checks and proceed with release.

Ordinary `all/deploy` only deploys and does not automatically migrate data. Migrations are enabled only via explicit operation, task scope, and approval. Serverless must pass the required backend health gates before publishing Cloudflare entry points.

Production promotion must verify the UAT run's actual success outcome, commits across repos for the tag, all artifact digests, GitOps declarations, and rollback points. Production app artifacts must match the UAT-accepted artifacts rather than rebuilding from a moving `main`. Stable tags are never overwritten or deleted; tagging alone cannot masquerade as image/package promotion.

The Daily control plane may create a release from `main`, but PROD child workflows must run inside protected entry points matching the production ref allowlist; dispatching `env=prod` must never let `main` directly obtain production deployment credentials. GitHub Environment approvals, exact Vault workflow/ref/environment bindings, and account permissions operate together.

## 8. Gaps Between Current Code and Target State

Inspection baseline (not live deployment results):

| Repo | Verified Revision | Inspection Scope |
| --- | --- | --- |
| Toolkit | `1ec802018a96e55006e9428ee45669556cfb489a` | Registry, Daily dispatch scripts, Hybrid, GCP reusable pipeline, service verification entry points |
| GitOps | `e505d9e020986c1ba4df8c6ece80bc17f8a596ef` | UAT matrix, UAT GCP manifests, three Shared manifests |
| IaC | `cd34be7a900e025c35fd587e84b78ea9555915ee` | Renderer/templates, GCP VM module, UCloud UHost, provider tree |
| Playbooks | `4c5187f0ae64d49b8cc0004f1e96b91f637fc3c4` | `inventory/terraform_cmdb.py` |

This pass did not verify cloud instances, remote state, or a complete green outcome on the latest Daily run.

| ID | Inspection Finding | Target Fix / Risk |
| --- | --- | --- |
| GAP-01 | Fixed: Daily Snapshot no longer exposes `SHARED_PLATFORM_ACTION` and no longer calls Open Platform deploy | Shared is managed by standalone `open-platform-orchestrator.yml`; Daily runs only read-only Vault → Observability → IAM readiness |
| GAP-02 | GitOps UAT matrix still includes `open-platform`, SG is Akamai, and most business items are ephemeral | Split Shared out, implement latest UAT/PROD default providers and lifecycles; pin identity per row |
| GAP-03 | UAT `web-saas` uses `resources.spot_vms`, and GCP module hardcodes `SPOT` | Build persistent-compute adapter/declaration with independent protection; evaluate existing data first without auto-replacing |
| GAP-04 | GCP renderer supports `state_project`, while pipeline key validation uses only `project_id` | Unify key computation and tests; never move state blindly |
| GAP-05 | GCP renderer/pipeline still carry legacy `xworktech.com` default paths | Make resource input explicitly required, failing when missing with no production fallback |
| GAP-06 | Hybrid inputs and several read paths support only UAT | Support PROD GitOps under production ref/approval constraints; do not merely add a dropdown |
| GAP-07 | PROD dispatch still fans out directly to Serverless and legacy AWS/Akamai Selfhost | Unify through PROD Hybrid consuming the PROD matrix while preserving backend/frontend gates |
| GAP-08 | GCP duration field is optional; AWS 1h and persistent protection were not runtime-verified in this pass | Verify schema, plan, and lease mechanisms separately; never treat labels as protection |
| GAP-09 | Dynamic inventory returns an empty object on missing CMDB, and mixed metadata structure is un-normalized | Strict conversion, target-matching/reachability guard; zero hosts and missing instance IDs must fail |
| GAP-10 | Observability verification script still hardcodes production service domains | Inject endpoints from dependency declarations; verify endpoint health and actual data flow separately |
| GAP-11 | Local unmerged draft exists for serial shared jobs / promotion | Does not count as delivered; review against latest read-only Daily boundary rather than shipping the old draft |
| GAP-12 | #838 still reflects legacy six-Akamai plan | Write back latest targets, protected resources, cross-repo tasks, and falsifiable acceptance before implementing |
| GAP-13 | Implemented: Daily UAT → PROD promotion must consume an accepted UAT manifest and use a dedicated release-authoring role | `resolve-accepted-uat` verifies the original Daily run read-only; `promote-prod` creates an immutable `v*` after `production` Environment approval without rebuilding from source |
| GAP-14 | Implemented: Daily `promote-prod` approval job restored as an explicit protected entry point | Only complete UAT Hybrid success or an accepted `uat_daily_run_id` reaches approval; partial repos or failed/skipped UAT must not promote |
| GAP-15 | Fixed: Hybrid cannot carry `enable_migration`, schema migrations, baseline adoption, or XConnect release overrides, which Daily previously validated and silently dropped | Fail explicitly before UAT dispatch; forwarding requires extending Hybrid → child pipeline inputs and verifying in a live UAT drill, not yet implemented |
| GAP-16 | Implemented: UAT Serverless/Hybrid emits a reviewed promotion manifest forwarded by Daily | `verify-accepted-promotion-manifest.sh` re-verifies the digest against the same UAT Hybrid run before PROD dispatch; PROD does not rebuild from moving `main` |
| GAP-17 | Implemented: Daily's PROD dispatch maintains a separate DNS boundary | `dispatch-prod-combined.sh` dispatches only Serverless/AWS/Akamai legs with `dns_mode=none`; canonical DNS still requires separate approval |

## 9. Incremental Implementation Plan and Merge Order

| Phase | Delivery Scope | Completion Criteria |
| --- | --- | --- |
| P0 Planning | This doc + requirement/issue alignment | Latest matrix, Shared/business boundaries, and prohibited ops are explicit; unknowns listed |
| P1 GitOps | UAT/PROD matrices, dependency readiness, lifecycle/leases, exact allowlists | Schema and snapshot tests pass, zero secrets; path changes do not implicitly swap backends |
| P2 IaC | Multi-cloud adapter contracts, persistent/Spot separation, state and CMDB | Five-cloud render positive/negative tests pass, Terraform validate, zero Terraform ops for `existing` |
| P3 Playbooks | CMDB dynamic inventory, config/probe/XConnect acceptance | `syntax-check`, non-empty target guard, idempotent config and health checks |
| P4 Toolkit | Daily read-only gate, lightweight Hybrid, production promotion | Mock dispatch contract proves zero Shared deploys, no PROD bypass, no skipped false greens |
| P5 UAT Drill | After new execution authorization: `plan` → approved `apply`/`deploy` | Cloud/output/host/data-flow/parent-child run evidence complete; follow-up plan 0/0/0 |
| P6 PROD | Same-artifact promotion, independent approval, and release | PROD ref/OIDC/GitOps consistent; zero deletes of persistent resources; complete rollback path |

## 10. Landing Boundary for This Daily Snapshot Pass

Code changes in this pass decouple Daily Snapshot from Shared platform write operations:

1. After a complete snapshot succeeds, `snapshot-summary` serially runs read-only Vault, Observability, and IAM readiness probes.
2. If any of the three probes fails, UAT Hybrid is not dispatched and PROD release does not run; failure results must remain in workflow logs.
3. UAT Hybrid still uses immutable `daily-build-*` artifacts and releases the business matrix with `target_domains=all / operation=deploy`; ordinary releases trigger neither migrations nor `destroy`.
4. Only after UAT Hybrid succeeds—and production promotion is explicitly enabled and approved by the `production` Environment—is the same artifact promoted to a `v*` release tag and sent to the PROD release entry point.
5. Shared Terraform, service deployment, upgrades, and migrations continue to trigger via the standalone `open-platform-orchestrator.yml`; Daily Snapshot does not create, update, destroy, or migrate Shared resources.

Verification commands:

```text
# Infrastructure, host, database, API, DNS and business checks run from the
# pinned Playbooks role checklist. Toolkit validation covers only secrets and
# immutable TAG/ref rules.
```

These are local contract/mock checks and are not equivalent to real cloud `apply`, DNS cutovers, or business release success; real releases still require a GitHub Actions run on merged `main` as evidence.

Establish requirement traceability and cross-repo compatibility windows first. Merge compatible changes in dependency order: declarations/schema → IaC → Playbooks → Toolkit; if new declarations depend on modules not yet available, merge compatibility support first and enable the declarations afterward—never roll out consumers onto missing contracts.

Each repo gets an independent PR, tests, and merge SHA pointing back to the parent task; merging code does not prove deployment succeeded. This pass commits only control-plane contracts and verification code, triggering no real Terraform, DNS, migration, or destroy.

## 10. Regression Cases and Release Definition of Done

| Case | Method | Pass Criteria |
| --- | --- | --- |
| TC-01 Multi-cloud routing | Offline render / registry tests across five-cloud declarations | namespace/provider/account/workdir match exactly; no global provider override |
| TC-02 existing | `existing` / Ulighthost mock invocation | Zero Terraform init/apply/import/destroy calls; checks external facts only |
| TC-03 key/lock | Compare backend key per layer; controlled concurrent lock test run separately | Five-level identity consistent, each namespace isolated, second job on same key blocked by lock |
| TC-04 policy | Read-only comparison of GCP effective policy | Every required public instance is in the exact list; disallowed instances are not permitted |
| TC-05 Cloud resources | Read API by project/zone/name after `apply` | Instance actually exists, state matches target, public IP matches Terraform output |
| TC-06 CMDB | Compare dynamic inventory list against cloud IDs | Host count/groups/addresses match; mixed metadata, empty output, and stale IPs all fail |
| TC-07 Configuration | Exact inventory ping/sudo, Playbook syntax and config validation | Non-empty target, Caddy config valid before reload, HTTPS/TLS healthy |
| TC-08 Monitoring / network | Check fresh node metric timestamps, logs; specific peer/private HTTP | Evidence for both monitoring ingestion and XConnect data plane, not just `active`/ACK |
| TC-09 Daily read-only | Mock workflow dispatcher / negative permission cases | Vault → Observability → IAM order; any failure blocks Hybrid dispatch; zero platform write calls |
| TC-10 Version promotion | UAT failure/pending, digest mismatch, `main → prod` negative cases | All rejected; only identical artifacts from successful UAT can promote after approval |
| TC-11 Lifecycle | Plan JSON and owner/lease checks | Zero delete/replace on `persistent`; Spot duration/lease effective; protected list excluded from destroy |
| TC-12 Release loop closure | Aggregate parent/child runs, artifact/declaration SHAs, and business health | All required items `success`; `unknown`/`skipped` never pass as accepted; rollback version retained |

Read-only ops verification example (later operators inject target; no secrets):

```bash
: "${GCP_PROJECT_ID:?selected GitOps project_id is required}"
gcloud resource-manager org-policies describe \
  constraints/compute.vmExternalIpAccess \
  --project="$GCP_PROJECT_ID" --effective
gcloud compute instances list --project="$GCP_PROJECT_ID" \
  --format='table(name,zone.basename(),status,machineType.basename(),networkInterfaces[0].networkIP,networkInterfaces[0].accessConfigs[0].natIP)'
```

Health, inventory, and logs collect redacted evidence only; docs reference Vault paths/field names rather than secret values. Because instance lifecycles can change, the code snapshot above cannot substitute for fresh API output at execution time.

Acceptance records include at least: task/PR, repo SHAs, tag/digest, GitOps manifest, environment/provider/account/project, state key, instance ID, inventory artifact, readiness and service/data-flow results, parent/child run URLs, timestamp, and failure/rollback outcome.

Next steps should confirm the P0 doc and target matrix, update the current issues, and advance from P1/P2 contract tests; do not claim from this document alone that Daily is already ready to release UAT/PROD.

## 11. Source Code and Historical Documents

- [Toolkit registry](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/1ec802018a96e55006e9428ee45669556cfb489a/config/iac_provider_registry.json), [UAT dispatch](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/1ec802018a96e55006e9428ee45669556cfb489a/.github/scripts/snapshots/dispatch-uat-combined.sh), [Hybrid](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/1ec802018a96e55006e9428ee45669556cfb489a/.github/workflows/hybrid-orchestrator.yml), [GCP pipeline](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/1ec802018a96e55006e9428ee45669556cfb489a/.github/workflows/gcp-iac-pipeline.yml).
- [GitOps UAT matrix](https://github.com/ai-workspace-infra/gitops/blob/e505d9e020986c1ba4df8c6ece80bc17f8a596ef/topology/uat/hybrid/resource-matrix.json), [Shared declarations directory](https://github.com/ai-workspace-infra/gitops/tree/e505d9e020986c1ba4df8c6ece80bc17f8a596ef/resources/svc.plus/shared/gcp).
- [IaC GCP renderer](https://github.com/ai-workspace-infra/iac_modules/blob/cd34be7a900e025c35fd587e84b78ea9555915ee/terraform-hcl-standard/gcp-cloud/scripts/generate.py), [UCloud UHost module docs](https://github.com/ai-workspace-infra/iac_modules/blob/cd34be7a900e025c35fd587e84b78ea9555915ee/terraform-hcl-standard/ucloud/README.md), [binding AGENTS](https://github.com/ai-workspace-infra/iac_modules/blob/cd34be7a900e025c35fd587e84b78ea9555915ee/terraform-hcl-standard/AGENTS.md).
- [Playbooks inventory](https://github.com/ai-workspace-infra/playbooks/blob/4c5187f0ae64d49b8cc0004f1e96b91f637fc3c4/inventory/terraform_cmdb.py).
- [Daily manual](../daily-snapshot-manual.md), [Legacy UAT Hybrid reuse plan](hybrid-uat-multicloud-resource-reuse.md): when touching auto platform deployment, Vault node reuse, legacy default providers, or promotion behavior, review against the differences in this doc rather than reusing old commands directly.

## 12. Addendum: XConnect Gateway / One Network Planning for Shared / UAT / PROD

This section is an appended plan; the resource matrix, lifecycles, state, Daily responsibilities, and protected nodes above all remain unchanged. This pass does not modify GitOps, create Gateways, re-enroll devices, write routes/ACLs, or rotate credentials. Candidate or pending configs in tables do not imply they are enabled online.

Follows the ownership and acceptance rules in `engineering-standards/zero-trust-overlay-delivery`: GitOps declares network intent, Zero/Accounts manages authorization, signed configs, and leases, Gateway/One enforces the data plane, and Vault provides sensitive material; ACK, handshake, private traffic, and monitoring ingestion are accepted separately.

### 12.1 Re-planned Targets and Existing Declarations

Latest constraint: Shared's existing network ID and `10.79.0.0/24` both stay unchanged. UAT/PROD are re-planned as two separate networks without changing the business resource/provider matrix and without migrating or lending the Shared Gateway to business environments.

| Scope | Network Identity Plan | Overlay CIDR Candidate | Gateway Plan | Status |
| --- | --- | --- | --- | --- |
| Shared | Retain currently registered network ID; do not rename or create a replacement | `10.79.0.0/24` (kept) | Protected `vault-prod-0` kept | Document current state and verify references only; no ID/CIDR migration |
| UAT | Suggested logical ID `net_uat_v2`; confirm concrete controller ID in approved creation output | `10.250.10.0/24` | TW `existing` preferred candidate; use dedicated UAT Gateway if old/new runtime isolation is unsupported | New plan, pending IPAM/routing review and approval |
| PROD | Suggested logical ID `net_prod_v2`; confirm concrete controller ID in approved creation output | `10.250.20.0/24` | Dedicated persistent PROD Gateway; do not reuse Shared/UAT Gateway | New plan, pending IPAM/routing review and approval |

The two candidate networks do not overlap with each other or with the Shared overlay. New logical IDs are chosen to avoid replacing CIDRs directly under legacy `net_uat`/`net_prod` identities; they are not controller network IDs created in this pass.

The previously considered `10.81.0.0/24` overlaps with `10.81.0.0/20` in `resources/xworktech.com/shared/gcp/vault-shared.yaml`, which remains in the repo, so it is dropped for the new PROD plan. `10.240.0.0/16` is also used by global-mesh declarations, so its subnets cannot be used. The new `10.250.*` ranges merely avoid known conflicts in the declarations inspected; they do not prove zero conflict across all clouds, office VPNs, containers, and external routes. Reserve them only after full IPAM and live routing checks pass.

Addressing intent follows the table below; actual `/32` addresses are allocated by Zero/IPAM. Interface masks and routes follow the runtime contract rather than authorizing the whole pool to every One by default:

| Purpose | UAT Candidate Addresses | PROD Candidate Addresses | Allocation Rule |
| --- | --- | --- | --- |
| Gateway | `10.250.10.1` | `10.250.20.1` | Exclusive per network; reserved for persistent Gateway |
| Network infra reserved | `.2`–`.9` | `.2`–`.9` | No auto-configured HA/DNS/proxy; actual infra declared separately |
| Persistent business One | `.10`–`.63` | `.10`–`.63` | Static lease by device identity for Web SaaS / persistent Agent Proxy, etc. |
| Spot / ephemeral One | `.64`–`.199` | `.64`–`.199` | Dynamic lease capped at approved instance duration; reused after reclamation |
| Ops One | `.200`–`.239` | `.200`–`.239` | Explicit authorization and auditing; does not inherit Shared management net rights |
| Expansion reserved | `.240`–`.254` | `.240`–`.254` | Non-allocatable unless declared |

The address pool is purely a plan and does not imply Zero currently supports this pooling policy; confirm allocator, reserved-address, and lease-conflict check capabilities before implementation. `.0`/`.255` are not assigned to hosts.

Inspected legacy declarations remain as a current-state ledger and must not be treated as the new target:

| Network Scope | Network ID / Overlay CIDR | Gateway Ownership | One Enrollment Targets | Current Boundary |
| --- | --- | --- | --- | --- |
| `open-platform-shared` security mgmt net | Docs/boundaries list `net_security_vault / 10.79.0.0/24`; Shared One declares `net_shared_vault / 10.79.0.0/24` | Keeps protected `vault-prod-0`; no auto-migration to `vault-shared-0` | Shared Vault, Observability, IAM, and approved DevSecOps devices | IDs are inconsistent; do not create two networks with the same CIDR or assume the two IDs are implemented aliases |
| UAT business net | `net_uat / 10.77.0.0/24` | Reuses Ulighthost `tw-01`; current endpoint references `tw-xconnect.svc.plus` | UAT Web SaaS, AI Workspace, JP/US/SG; other `existing` nodes join only when explicitly enabled in UAT declarations | Gateway is an external persistent dependency and stays out of business Terraform state; business Spot nodes act as One only |
| PROD business net | One declares `net_prod / 10.78.0.0/24`; boundaries candidate is `net_prod_dedicated / 10.81.0.0/24` | Plans dedicated PROD Gateway, candidate resource `prod-xconnect-gateway-01` | PROD Web SaaS, AI Workspace, JP/US/SG, declared TW/PH `existing` | `pending-prod-gateway`; ID/CIDR, endpoint, and concrete provider are unaligned—not deployable |

The two Shared names in the legacy table are recorded solely as a reference discrepancy; keep the currently registered ID and do not auto-unify, rename, or re-enroll as part of this UAT/PROD re-planning. Old UAT/PROD CIDRs and pending endpoints are likewise not auto-deleted or switched. Final IDs/CIDRs/Gateways for the new plan are written into GitOps for consumers to resolve and must not be duplicated as workflow/playbook defaults.

GCP VPC/subnets and the XConnect overlay are two separate network layers. Shared's current VPC subnets `10.82.0.0/20`, `10.83.0.0/20`, and `10.84.0.0/20` are distinct from Overlay `10.79.0.0/24`. During implementation, check for overlap across all cloud VPCs, containers, office VPNs, and connected networks—not just these three networks.

### 12.2 Control Plane, Gateway, and One Division of Labor

```text
Zero / Accounts (network authorization, device identity, signed config, leases)
  ├─ Shared mgmt domain → protected Vault Gateway → Shared One / DevSecOps One
  ├─ UAT business domain → TW existing Gateway → UAT multi-cloud business One
  └─ PROD business domain → dedicated PROD Gateway → PROD multi-cloud business One

Each business net → explicitly authorized HTTPS / service entry → Shared Vault / IAM / Observability
By default: no UAT ↔ PROD routing, and no full-subnet business net ↔ Shared mgmt net routing
```

Zero does not forward VPN packets; Gateways do not sign their own policies; One nodes cannot self-grant routes or upload device private keys. GitOps stores only network/device identities, roles, address intents, transport profiles, lifecycles, and secret references—never invites, signed runtime configs, or full peer files.

Gateway cloud instance identity, overlay address, transport entry domain, Vault service domain, and controller URL are distinct fields. `vault.svc.plus` is a service entry point, not automatically the Gateway transport host; Shared declarations also mention `vault-xconnect.svc.plus`. Verify DNS resolution, Caddy routes, and the actual host running the Gateway rather than guessing SSH targets or migration sources from a domain name.

### 12.3 Shared: Keep Gateway, Complete Service Ones

1. `vault-prod-0` continues serving as the protected Gateway for `net_security_vault`; business workflows never modify, rename, take over state for, or re-enroll it.
2. The new `vault-shared-0` is a One, not the default successor Gateway. Gateway migration requires separate approval and rollback planning and is not done in this pass.
3. Outputs from the three independent Terraform states (Shared Vault, Observability, IAM) supply host identities; enroll each into the Shared One inventory separately rather than inferring Gateway role from a module named `vault_vm`.
4. The current Shared One file explicitly lists only `vault-shared-0`; Observability/IAM resource declarations request `role=one`, which does not prove controller registration or connected tunnels. Follow-up work must complete device declarations, registration records, and acceptance evidence.
5. Declared Gateway address is `10.79.0.1` and Shared Vault One is `10.79.0.10`; this records existing intent only—new One addresses must be allocated by unified IPAM/Zero rather than guessing suffixes for IAM/Observability.
6. Ops Ones receive SSH, DNS, or admin access only for approved hosts/ports. Ordinary UAT/PROD business Ones do not join the management network and do not automatically gain access to Vault 8200/8201, SSH 22, or management APIs.

The three shared services can be exposed to UAT/PROD via approved service domains/private service entry points with environment-isolated authorization. Being a common dependency does not grant business accounts deployment rights over shared platforms or access to production data.

### 12.4 UAT: New Network, Isolated Gateway, and Business Ones

The UAT new-network candidate is `net_uat_v2 / 10.250.10.0/24`; its Gateway is an independent persistent dependency and must not be cleaned up with Web SaaS/Spot business resources. Reusing the TW host does not permit overwriting its old Gateway: co-hosting the new network on the same machine is valid only if the runtime supports separate identity, interface, state directory, port, and systemd unit; otherwise provision a dedicated UAT Gateway, keep the legacy TW service running, and cut over in an approved window. Concrete provider/account/region/profile and transport endpoint come from GitOps; this section does not force a cloud choice.

If adding a new Terraform Gateway, use an independent namespace `xconnect-gateway-uat` excluded from the existing business `all` resource matrix; an `existing` Gateway keeps external ownership with no business Terraform state. Ordinary `all/deploy` consumes only approved, explicitly enabled, and accepted networks—never auto-creating networks, upgrading TW, or falling back between two CIDRs.

| UAT Node Class | XConnect Role | Enrollment & Lease Requirements |
| --- | --- | --- |
| GCP Web SaaS persistent host | One | Persistent device bound to instance identity; stop/start preserves device, credentials rotate per policy |
| GCP AI Workspace Spot | One | Single-instance/lease identity; lease does not exceed declared runtime cap, max 60 minutes |
| AWS JP, GCP US/SG Spot | One | Distinct identity per region, instance, and environment; never reuse PROD device ID/key |
| Explicitly enabled external node | One or approved Gateway | Host reuse does not equal role reuse; do not also install a One runtime for the same network on the TW Gateway |

Complete cloud resources, CMDB, and minimal bootstrap SSH before joining Zero, pulling and verifying signed config, and starting One; only run business steps requiring internal networking after proving the Gateway peer, private targets, and deployment dependencies are reachable. Do not require the overlay itself to be the sole SSH path before joining; without public bootstrap, require a verified private runner/IAP or other declared path.

On normal Spot expiry, unexpected reclamation, or rebuild, lease reconciliation must revoke old devices/credentials and Gateways must sync to remove old peers; stopping an instance or exiting the One systemd unit alone does not prove authorization was revoked. New instances use fresh enrollment; verify old leases are released before reusing overlay IPs.

### 12.5 PROD: Dedicated Persistent Gateway and Persistent/Spot Ones

The PROD new-network candidate is `net_prod_v2 / 10.250.20.0/24`. Its Gateway does not reuse Shared `vault-prod-0`, does not default to reusing the UAT TW Gateway, and must not sit on a 1h Spot lifecycle. Its provider/account/region/profile, public endpoint, SSH, and transport allowlist must all be declared separately in PROD GitOps.

The current boundaries directory suggests an independent namespace `xconnect-gateway-prod`. If Terraform is selected later, use a separate key:

```text
terraform/prod/<state-project>/<provider>/<resolved-account>/xconnect-gateway-prod/terraform.tfstate
```

This Gateway does not join the existing business `all` resource matrix; business Hybrid checks it only as a readiness dependency. Creation, upgrade, migration, DR, and approved deletion run through separate network lifecycle tasks. This independent-dependency plan is additional planning only and does not add a VM or state in this pass.

PROD Web SaaS and persistent JP/US/SG nodes act as separate Ones; PROD AI Workspace Spot is a time-bounded One; TW/PH `existing` nodes, if serving as PROD Ones, use PROD network/device identities and credentials and stay out of business Terraform state.

Legacy PROD One declarations still contain `required-prod-gateway` and point to the UAT TW transport host, so `blocked-by-prod-gateway` cannot be lifted yet. First complete the dedicated Gateway, Accounts signed config, exact Vault paths, and acceptance in the newly planned network before approving a switch to the new GitOps references; never strip the blocking marker on the old network and keep deploying.

If the same physical TW/PH host serves multiple environments or dual roles, it requires separate device identity, interface, state directory, port, and systemd unit, plus verified multi-network runtime support; existing declarations already flag single-network limitations, so adding a domain alone does not prove isolation. This pass does not assign the same Gateway instance to both UAT and PROD.

### 12.6 Cross-Network Access, DNS, and Transport

- Deny lateral access by default for UAT → PROD, PROD → UAT, and business networks → Shared management network; do not advertise wildcard routes such as `0.0.0.0/0` or the entire `10.79.0.0/24`.
- When business networks access shared Vault, IAM, or Observability, define least privilege by workload identity, environment, service port, and method; prefer explicit HTTPS service entry points, and for private paths separately declare service proxies/controlled routes and return paths rather than substituting full-mesh reachability for service authorization.
- Network reachability never substitutes for Vault JWT/policy, IAM client/tenant, or monitoring write credentials; UAT must not read PROD KV/business data through shared entry points.
- Zero signed policies, Gateway forwarding/firewalls, and target service authentication jointly enforce ACLs; WireGuard `AllowedIPs`/handshakes alone are not evidence of application access control.
- Private DNS, split-horizon zones, resolvers, and addresses are declared per network. The same service domain must never resolve to SSH targets of different environments across networks; test public Caddy entry points and private DNS separately, and do not auto-publish transport domains as service cutovers.
- Current One declarations specify transport `vless-xhttp / TCP 443 / /xconnect`, with UAT/Shared using `caddy-unix-h2c`. Acceptance must support the actual Caddy → h2c/Unix socket entry point rather than erroneously requiring Xray to listen directly on public TLS 443.
- The profiles above must be injected from GitOps; keep public WireGuard UDP entry points closed unless another transport profile is approved. Do not copy ports/paths/hosts from READMEs as script fallbacks.

### 12.7 Declarations, Secrets, and Workflow Handoffs

| Content | Owner / Current Entry | Additional Rules |
| --- | --- | --- |
| Three-net boundaries | `gitops/topology/xconnect/network-boundaries.yaml` | Maintain unique ID/CIDR/Gateway ref per network; record existing conflicts without auto-merging |
| One/transport intent | `gitops/vpn-overlay/{shared,uat,prod}/` | Currently layered files; later derive consumers from one normalized object to prevent dual-write drift |
| Cloud resources & output | `iac_modules` + GitOps resource manifests | Provider-neutral identity and CMDB; never render device private keys or peer secrets |
| Host & service config | Playbooks Gateway / One roles | Idempotent install and signed config application; never create controller networks or sign policies on controller's behalf |
| Enrollment, auth & leases | Zero / Accounts | Environment/tenant/device boundaries, short-lived enrollment creds, revocation evidence |
| Orchestration & summary | Toolkit | Passes the same GitOps SHA, network/device identity, artifact digest, and correlation ID |

The Shared One file currently references sensitive material path `kv/data/CICD/shared/xconnect`. UAT/PROD enrollment, controller service tokens, TLS/transport, and host SSH references should split cleanly by environment and network/device; follow existing controlled Vault contracts when filling final paths/fields rather than fabricating nonexistent secrets in this plan.

Notably, the current UAT boundary's Gateway/One connection record still references `prod/ulighthost-xconnect/*`. That is current state, not approval for a UAT role to read PROD; follow-up work must verify the owner of that shared external host, environment-scoped credentials, and minimal read-only references—or provide an approved restricted connection proxy. Do not grant wildcard PROD permissions to the UAT role to fix read errors, and do not automatically treat migration source `observability.svc.plus` as a new One target.

Enrollment invites, Bearer Tokens, VLESS credentials, and device private keys must not be placed in GitOps, dispatches, artifacts, or docs; device private keys stay in protected device runtime storage and are never uploaded to the control plane. Only path references and field responsibilities are recorded here.

Daily continues to check only Shared Vault → Observability → IAM and does not handle Gateway upgrades. Hybrid business stages run the selected environment's network readiness gate before Selfhost delivers One; Serverless/Cloudflare Workers/Cloud Run do not automatically become Ones by sharing a release—private network access requires independent declarations and network integration.

### 12.8 Network Acceptance and Backlog

| Case | Acceptance Evidence / Conditions That Must Fail |
| --- | --- |
| NET-01 Identity & addressing | Unique network ID per net; zero CIDR overlap with VPC/overlay; no Gateway/One IP collisions; cross-environment device identities unusable across nets |
| NET-02 Gateway protection | Cloud/host identity matches declaration; protected nodes excluded from business mutations; pending PROD Gateway blocks enrollment and deploy |
| NET-03 One enrollment | Short-lived invite/credential scope, right controller/network, signed revision and ACK; wrong environment and expired invites rejected |
| NET-04 Real data plane | Fresh handshake with the exact expected peer, private ping, and bounded HTTP marker; ACK or arbitrary peer handshake alone does not pass |
| NET-05 Access isolation | Approved shared-service access succeeds; UAT → PROD and unauthorized SSH/Vault endpoints/other tenants are denied, distinguishing network vs. app denial causes |
| NET-06 Lease revocation | After Spot expiry/unexpected reclamation: controller revoked, Gateway peer removed, old credential un-reusable—not just cloud VM `STOP` |
| NET-07 DNS / transport | Resolver, TLS, declared XHTTP/Caddy routes, and target services match; zero silent fallback to prod domains/legacy SSH addresses |
| NET-08 Re-run & monitoring | Re-running on same instance does not duplicate enrollment or steal IPs; stop/start recovers; fresh samples tagged by node/network arrive at configured entry point |

Minimum backlog before implementation: read-only check and keep Shared's registered ID/CIDR; review new UAT/PROD candidate ranges and pools; confirm TW old/new runtime isolation capability or dedicated UAT Gateway; declare dedicated PROD Gateway; add Shared Observability/IAM Ones; audit UAT's cross-environment Vault record; define enrollment and revocation separately for `persistent`/`spot`/`existing`. Create or update issues, PRs, and acceptance criteria for all of these while keeping current configs unchanged in this pass.

Cutover between old and new networks runs separately without touching Shared:

1. Read-only inventory of actual network IDs, peers, leases, ACLs, DNS, and references for legacy UAT/PROD; record which old networks are declarative only vs. active.
2. Complete full address-conflict and runtime-capability checks; pin new network/Gateway/One intents and Vault refs via GitOps PR.
3. After approval, create the new networks and isolated Gateways; validate signed config, handshake, ACLs, DNS, shared-service access, and monitoring using test Ones first.
4. Onboard each environment's business Ones in batches, updating explicit active network references; preserve previous config and rollback evidence for every batch rather than letting clients auto-select between old and new networks.
5. Switch devices that do not support dual networks during maintenance windows and verify immediately, rolling back old enrollment/routing on failure; never overwrite two peer sets inside a single-network runtime.
6. After the observation window passes, revoke legacy UAT/PROD enrollments and leases under separate authorization. Deleting old networks/Gateways/state/DNS is a separate scope and never runs automatically alongside this re-planning or business deploys.

This sequence excludes Shared ID/CIDR migration and does not alter the primary Vault node, Shared service entry points, or the Shared Gateway.

Read-only inspection sources from GitOps `e505d9e020986c1ba4df8c6ece80bc17f8a596ef`: [three-net boundaries](https://github.com/ai-workspace-infra/gitops/blob/e505d9e020986c1ba4df8c6ece80bc17f8a596ef/topology/xconnect/network-boundaries.yaml), [Shared One](https://github.com/ai-workspace-infra/gitops/blob/e505d9e020986c1ba4df8c6ece80bc17f8a596ef/vpn-overlay/shared/xconnect-vault-shared.yaml), [UAT One](https://github.com/ai-workspace-infra/gitops/blob/e505d9e020986c1ba4df8c6ece80bc17f8a596ef/vpn-overlay/uat/xconnect-one-nodes.yaml), [PROD One](https://github.com/ai-workspace-infra/gitops/blob/e505d9e020986c1ba4df8c6ece80bc17f8a596ef/vpn-overlay/prod/xconnect-one-nodes.yaml). These are declarative evidence, not proof that live networks are connected.

## 13. 2026-10-01 Release Pipeline Review (Acceptance Incomplete)

This section is a runtime status snapshot; it does not replace the target contract above and does not authorize automatic fixes to Shared services or production DNS cutovers.

| Check Item | Current Evidence | Result / Next Step |
| --- | --- | --- |
| Daily → UAT Hybrid | [Daily #36800539711](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36800539711) (`daily-build-2026.10.01-r1`, Shared readiness passed every time) fixed failures one by one and re-ran failed jobs through attempt 7: GCP OS Login chain passed (`iac_modules#362`, `toolkit#1183/#1184/#1185`, `gitops#365`); Web SaaS full chain passed (`toolkit#1186`, [Selfhost #36805004217](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36805004217)); AI Workspace full chain passed (`playbooks#538`, [Selfhost #36816022356](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36816022356)); Serverless passed and emitted `serverless-artifact-manifest` (`toolkit#1187/#1188`, [Serverless #36814917207](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36814917207)); AWS JP switched to `admin` login and Bootstrap passed (`gitops#366`), but [Selfhost #36816438929](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36816438929) failed installing Caddy due to an expired upstream apt signing key (`EXPKEYSIG 531A6B20FA058A70`) | Not passed. Mitigated per decision: `playbooks#542` removes the Caddy apt repo when the key expires and never disables signature verification; after upstream renews, re-run only failed jobs on `#36800539711`. Do not report UAT passed until all child runs succeed. |
| Shared readiness | Recovered on 2026-09-30: [ZITADEL #36752612194](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36752612194) succeeded with correct HTTPS OIDC discovery issuer on `iam.svc.plus` and healthy API/Login; [Observability #36753310209](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36753310209) succeeded with healthy Grafana and VM/VL/VT HTTPS checks on `observability.svc.plus` (`migration_mode=none`; historical data still on old node). IAM root cause: GitOps passed only `--config`, so `start-from-init` ignored `FirstInstance` (`gitops#363` added `--steps`); the interrupted first instance was backed up and the `zitadel` DB reset after confirmation (`playbooks#534`, `toolkit#1180`, backup at `/var/backups/zitadel/`); Caddy reload failed to take effect due to a lost handler (`playbooks#536`). | Daily remains read-only across all three. Backlog: verify live `zitadel-admin@iam.svc.plus` login with Vault password; persist Login PAT to Vault (requires admin-approved narrow write policy); Observability historical migration requires explicit `migrate` and approval. On 2026-10-01 orchestrator upgrade [#36797906295](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36797906295): all three Terraform states succeeded with zero delete/replace, Vault `node-preflight` succeeded; the ZITADEL child run failed twice on `apt update` in `iam-shared-0`'s `common` role (no error reason printed; `playbooks#537` enabled apt failure output, expired Caddy key most likely, handled by `playbooks#542`). Daily read-only readiness still passed. |
| UAT Hybrid & Shared isolation | Hybrid's ordinary `all/deploy` previously made an extra call to `open-platform` even though the matrix row was tagged `release_scope=shared-infrastructure` | Code in this pass removed the extra call and added a regression assertion: business Hybrid never dispatches that row and rejects it outright if mislabeled as `business`. Still needs verification on merged `main`. |
| Daily waiting for child pipelines | UAT wait used a 60-minute GitHub App token to poll Hybrid status and failed Daily on a single API read error; PROD used `gh run watch`, which exited on API errors | Switched to shared `wait-for-workflow-run.sh`: polls using job `GITHUB_TOKEN`, tolerates transient errors within bounds, accepts only child run `success`, never re-dispatches; covered by `daily_snapshot_run_wait_test.sh`. Still needs live Daily verification on merged `main`. |
| PROD release boundary | Daily only promotes accepted UAT artifacts to `v*` via a dedicated release-authoring role and dispatches PROD from that tag; general production workflows still accept only protected `v*` / `release/v*` refs | Local contract tests cover UAT run, manifest, same-digest promotion, production approval, and `dns_mode=none`; real PROD workflow, GitOps matrix, independent DNS approval, and rollback evidence are still required—do not misreport local passes as live acceptance. |

Passing local Daily gates, production manifests, Shared readiness, and UAT matrix contract tests proves only those code paths; until the live failures and PROD gaps above are resolved, UAT and PROD release acceptance are not marked complete.

### 13.1 2026-10-01 Follow-Up Runtime Checkpoint

- [Hybrid #36809717159](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36809717159)
  failed specifically in the JP child workflow [Selfhost #36812610735](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36812610735):
  CMDB specified `ansible_user=root` for instance `i-0289f628cb875beaf`, and SSH readiness timed out after 600 seconds.
  GitOps [PR #366](https://github.com/ai-workspace-infra/gitops/pull/366) subsequently updated the JP Debian declaration to
  `admin`; do not blame this SSH timeout on GCP OS Login or merely increase the timeout.
- [Hybrid #36813778329](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36813778329)
  was a subsequent live verification run still executing at inspection time; do not re-dispatch or forecast success.
- Hybrid child-workflow waiting switched to the bounded status waiter shared with Daily, polling every 30 seconds by default; transient API
  read errors only retry observation without cancelling or re-dispatching. If multiple candidate runs match, it refuses to pick "latest" as acceptance
  evidence. `hybrid_child_wait_test.py` uses mock APIs to verify recovery, genuine failure stopping, and ambiguity rejection.
- GCP OS Login already has deployment code support, but its shared deploy key currently defaults to a 6h TTL; it does not yet meet the full target of per-job
  ephemeral keys, TTL ≤20m, post-job revocation, and temporary runner `/32` ingress. Do not declare SSH privilege convergence complete on this basis.
  PROD Hybrid and full business artifact digest manifests still need implementation.

### 13.2 PROD Artifact Proof Must Not Be Self-Attested by Callers

Merely validating the passed manifest format and checking that the Hybrid run for `uat_run_id` succeeded cannot prove the digests in the manifest
were actually accepted by that run. A caller could supply another validly formatted digest, source SHA, or
Artifact Registry project while referencing the same successful run.

Daily's PROD dispatch and PROD Serverless's standalone preflight must jointly enforce a read-only proof gate:

1. Fetch the specified UAT Hybrid run from the GitHub API and require `completed/success`.
2. Download `uat-artifact-manifest` from the exact same repository and run.
3. Normalize the downloaded `uat-artifact-manifest.json` and the requested manifest, comparing snapshot, run, and every
   service, image, digest, source repository, and source SHA item by item.
4. If the manifest is missing, expired, fails to download, or differs in any field, fail before dispatching or reading deployment credentials.

`verify-accepted-promotion-manifest.sh` is the shared gate for both entry points;
`prod_same_digest_promotion_test.sh` covers validly formatted substitutions of digest, source SHA, and external project,
missing artifacts, and direct Serverless requests bypassing Daily. Passing mock tests does not mean PROD has been released;
PROD Hybrid, Selfhost artifact proof, independent DNS approval, and live end-to-end acceptance remain incomplete.

### 13.3 2026-10-02 Promotion Entry Point and UAT AMI Drift

- Scheduled [Daily #36923755060](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36923755060)
  failed in the AWS JP child workflow [Selfhost #36924648401](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/36924648401)
  of UAT Hybrid: the Debian "most recent" AMI lookup changed from `ami-09ddc97002eeb7efb` to `ami-01c15b64fa74185e3`,
  causing the plan to replace `i-0289f628cb875beaf` (2 add / 2 destroy), which the UAT apply guard rightly rejected.
  [gitops#369](https://github.com/ai-workspace-infra/gitops/pull/369) pinned that host to its currently running image and required every
  AWS Terraform host routed by UAT Hybrid to pin `ami_id`; otherwise every new upstream image blocks UAT and subsequent promotion.
- Daily now provides a protected `deploy_env=prod` / UAT → PROD promotion entry point; entry point, acceptance run, digest
  manifest, and approval boundaries are covered by the Playbooks role checklist and pinned receipts.
  Real PROD has still not been executed: cross-project AR read-only authorization, PROD AWS login user, PROD Hybrid (GAP-06/07),
  and DNS cutover still require separate approvals.
