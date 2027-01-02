---
title: UAT Hybrid Multi-Cloud Resource Reuse and Serial Deployment Plan
description: "Status: Orchestration contract is implemented; actual apply/destroy, resizing existing nodes, data migration, and DNS cutover still require separate approval."
entity: open-platform
doc_type: reference
lang: en
status: published
slug: hybrid-uat-multicloud-resource-reuse
tags:
  - open-platform
  - multi-cloud
  - gitops
---

# UAT Hybrid Multi-Cloud Resource Reuse and Serial Deployment Plan

> 2026-09-30: This document is preserved as a historical plan. The latest target splits the Shared platform out of the Hybrid business matrix, prohibits Web SaaS from reusing the protected Vault node, and defines separate UAT/PROD lifecycles. See [Shared / UAT / PROD Multi-Cloud Environment and Release Pipeline Plan](shared-uat-prod-multicloud-environment-delivery.md); the new target is pending implementation in GitOps/code and does not indicate completion.

> Update (2026-09-29): AI Workspace UAT no longer defaults to reusing `10.79.0.7`. The latest GitOps Hybrid matrix declares an independent GCP Spot 4C8G Terraform namespace; paragraphs below referencing that legacy host are retained strictly as historical context and must not be used as current dispatch inputs. Runtime behavior is governed by the GitOps matrix and `resources/svc.plus/uat/gcp/ai-workspace.yaml`. See the [GCP Spot UAT AI Workspace runbook](gcp-spot-ai-workspace-uat.md) for current operations and acceptance.

Status: Orchestration contract is implemented; actual apply/destroy, resizing existing nodes, data migration, and DNS cutover still require separate approval.

Related issues: Epic [platform-ops-toolkit#838](https://github.com/ai-workspace-infra/platform-ops-toolkit/issues/838), infrastructure phase [#845](https://github.com/ai-workspace-infra/platform-ops-toolkit/issues/845), business deployment and migration phase [#846](https://github.com/ai-workspace-infra/platform-ops-toolkit/issues/846). This document describes the Hybrid multi-cloud evolution plan for those tasks; if the legacy six Akamai namespaces in the issue conflict with the eight-item hybrid matrix here, the subsequently approved GitOps profile and corresponding change PR govern without silently overwriting historical state.

## Goals and Entry Point

`hybrid-orchestrator.yml` is the sole top-level orchestrator, adding a `target_domains=all` UAT orchestration entry point; it only orchestrates and invokes `selfhost-orchestrator.yml` and `serverless-orchestrator.yml` without directly rendering Terraform, running Playbooks, or duplicating the two sub-workflows' implementations. Selfhost then routes per the GitOps matrix to each provider's IaC, existing adapter, PostgreSQL backend, and Playbooks; Serverless owns Supabase, Cloud Run, and the Cloudflare frontend. Once `all` is selected, Hybrid waits for each item in the table below sequentially, recording resource provenance, state or existing identity, health checks, and sub-run links. On failure it halts subsequent items without treating already-succeeded items as temporary resources to roll back. `plan` performs only configuration and read-only factual verification; `deploy` invokes the sub-workflows. `deploy` uses a two-stage gate: first complete `open-platform` plus the JP/US/SG Terraform resources, then call the configurable XConnect Zero Gateway once (UAT default `tw-xconnect.svc.plus`); only after XConnect succeeds do Web SaaS, AI Workspace, regional Agent Proxy apps, and TW/PH existing node deployments begin. This ensures `10.79.0.7` existing-selfhost and TW/PH existing nodes never run Playbooks before the UAT zero-trust network is established.

| Order | Business Domain | Target Location & Size | Management Mode | Workload |
| --- | --- | --- | --- | --- |
| 1 | `open-platform` | GCP, 2C4G | Independent GCP Terraform state | Vault, IAM, Observability, and other platform services; verify boundaries with existing shared services first |
| 2 | `web-saas` | GCP, reuses the designated existing Vault node 0, target 2C4G | existing / app deployment; UAT Terraform must not take over shared Vault state | Web SaaS Selfhost backend; also calls Serverless to deploy Supabase, Cloud Run, Cloudflare Pages/Workers |
| 3 | `ai-workspace` | Reuses `10.79.0.7`, logical provider GCP, 4C8G | existing-selfhost; no Terraform state | Deploys AI Workspace suite and monitoring probes after XConnect is connected |
| 4 | `agent-proxy-jp` | AWS JP, 2C2G | Independent AWS Terraform state or verified existing resource | Co-located Gateway, Proxy-Server, CPA |
| 5 | `agent-proxy-us` | GCP US, 2C2G | Independent GCP Terraform state or verified existing resource | Co-located Gateway, Proxy-Server, CPA |
| 6 | `agent-proxy-sg` | Akamai Cloud SG, target 2C2G | Independent Akamai Terraform state | Co-located Gateway, Proxy-Server, CPA |
| 7 | `agent-proxy-tw` | Existing TW node | external inventory + Vault; no Terraform create/destroy | Apply the same application roles to the existing node |
| 8 | `agent-proxy-ph` | Existing PH node | external inventory + Vault; no Terraform create/destroy | Apply the same application roles to the existing node |

The default frontend path is Cloudflare Pages static assets + Cloudflare frontend-router/SSR/edge-gateway Workers. The Worker is the sole public SSR/API gateway and defaults to `selfhost-first` routing: it sends SSR and backend API requests to the Selfhost API first, which accesses PostgreSQL; Cloud Run is a configurable fallback, overflow, or explicitly routed target, not the default primary path. Reuse the existing domains and Cloudflare resources from GitOps `topology/uat/hybrid/runtime-topology.yaml` instead of creating a second frontend entry point. `Cloudpage` here uniformly refers to Cloudflare Pages.

```text
Client
  -> Cloudflare Pages (static frontend)
  -> Cloudflare Worker (SSR + API gateway)
       -> Selfhost API -> PostgreSQL        # Default, low-cost primary path
       -> Cloud Run API                     # Health fallback / overflow / explicit route
```

Workers do not connect to PostgreSQL directly and do not hold database admin credentials. By default, only safe requests (`GET`, `HEAD`, etc.) are allowed to fail over automatically to Cloud Run when Selfhost is unhealthy; write requests stay pinned to the single-writer Selfhost API unless Cloud Run shares the same write contract, idempotency keys, and transaction boundaries and passes dedicated acceptance. This reduces Cloud Run egress/compute cost while preventing split-brain, duplicate submissions, or database divergence during automatic failover.

## Orchestration Contract

1. Hybrid preflight reads a single GitOps UAT resource matrix and validates each item's provider, real account, region, size, `create`/`existing` identity, instance name, state key, app domain, Vault path, and monitoring endpoint. `target_domains=all` fans out serially across that matrix without applying a single `cloud_provider` input to all eight items.
2. Hybrid invokes the Selfhost sub-workflow exactly once per infrastructure or existing-node step. Selfhost routes via the provider registry to Terraform adapters for AWS, GCP, Azure, Vultr, Akamai, or UCloud; `existing` items read only Vault/CMDB facts, and `existing-selfhost` runs Playbooks only against pre-existing hosts. Each newly created resource uses `terraform/uat/<project>/<provider>/<account>/<namespace>/terraform.tfstate`, locked, planned, approved, and applied independently. Reads unified `kv/data/CICD/uat/iac_state`, while provider credentials continue to follow their own Vault/OIDC contracts. Reused Vault node, `10.79.0.7`, and TW/PH existing nodes retain their original state ownership and must never be imported into business namespace state; `ai-workspace` runs only the existing-selfhost Playbook.
3. Business workloads deploy only after base nodes pass SSH, Caddy, runtime, monitoring probe, and CMDB acceptance. The Selfhost workflow receives each item's provider, resource identity, and target host; the three Agent Proxy roles (Gateway, Proxy-Server, CPA) must declare explicit ports, processes, Caddy routes, credentials, and health checks in the playbook to avoid overwriting existing Gateway configs.
4. Web SaaS sequence: Hybrid waits for Selfhost to finish host prep and service deployment → invokes Serverless `web-saas` deploy/verify (Supabase, Cloud Run, Pages/Workers) → verifies Hybrid edge-gateway mode. Hybrid passes only the release version and environment context; Supabase write ownership must align with the existing Hybrid single-writer contract first—the orchestration layer must not silently alter database primary/replica roles.
5. Each Agent Proxy completes Accounts registration, XConnect Gateway/One integration, monitoring heartbeat, and regional domain verification within its regional step. TW/PH run only the external-node job. Step N+1 starts only after step N succeeds; the final summary lists actual execution results, resource IDs, state keys or existing refs, sub-pipeline links, and frontend entry checks for all eight items.
6. Hybrid `plan` inspects all declarations above and the current Cloudflare reuse contract without calling `apply`, app deployment, or DNS updates; `deploy` fans out only after all inputs and resource facts pass verification. Every sub-run must be identifiable by a traceable correlation ID so concurrent Actions runs are never mistaken for this run's output.
7. Hybrid passes the same immutable release version, Git ref, environment, correlation ID, and routing config to both sub-workflows. Sub-workflows must expose stable `workflow_call` inputs/outputs; Hybrid consumes only emitted host lists, origin URLs, deployment status, and health status without reading internal sub-workflow job names.
8. After Serverless publishes Cloudflare Pages/Workers, it writes Selfhost origin and Cloud Run origin into environment bindings or Worker config; hardcoding origins, accounts, or regions in Worker source is prohibited. Default is `routing_mode=selfhost-first`; future explicit choices of `cloud-run-first`, `selfhost-only`, or `cloud-run-only` are allowed, but every choice must appear in the run summary.

## Hybrid Traffic Scheduling Contract

`selfhost-first` aims to keep steady-state traffic on already-paid or low-marginal-cost Selfhost nodes, spilling to Cloud Run only when needed. At minimum, the control plane includes:

- Separate liveness checks (no external dependencies) and readiness checks (verifying DB/critical dependencies) for Selfhost and Cloud Run; Workers fail over strictly based on readiness.
- Short circuit-breaker state, tight timeouts, and bounded retries in Workers. A request selects at most one write origin and never replays a write request to another origin when the response is ambiguous.
- Per-path, per-method, per-tenant, or percentage-based routing overrides; by default both SSR and API target Selfhost, while only explicitly marked async, burst, or isolated workloads target Cloud Run.
- PostgreSQL remains accessed by the Selfhost API. Supabase responsibilities for auth, storage, realtime, or replicas are declared separately from the primary business database; invoking Serverless never implicitly alters primary/replica ownership.
- Pages/Workers deployment failure must not roll back already-provisioned infrastructure; Hybrid halts subsequent steps and surfaces retryable sub-workflow links and the correlation ID.
- The final summary outputs Pages deployment, Worker version, Selfhost origin, Cloud Run origin, effective routing mode, health status, and failover drill results—never credentials.

## Responsibility Boundaries Across the Three Workflows

| Workflow | Owns | Does Not Own |
| --- | --- | --- |
| `hybrid-orchestrator.yml` | External `workflow_dispatch`, reading GitOps release matrix, generating correlation ID, invoking sub-workflows in dependency order, environment approval gates, aggregating results, verifying final routes | Terraform rendering, SSH, Playbooks, container deployment, direct Vault writes, direct app image publishing |
| `selfhost-orchestrator.yml` | Provider registry routing, Terraform or existing adapters, host bootstrap, Selfhost API/PostgreSQL, Agent Proxy, Observability Agent, inventory/CMDB outputs | Cloudflare Pages/Workers, Cloud Run, Supabase releases, global cross-domain orchestration |
| `serverless-orchestrator.yml` | Supabase, Cloud Run, Cloudflare Pages/Workers, edge routing config, Serverless health checks | Provisioning VPS instances, modifying Terraform state, SSH into nodes, taking over Selfhost PostgreSQL lifecycle |

Hybrid should invoke both sub-workflows via reusable workflow calls (`uses: ./.github/workflows/<name>.yml`). Both sub-workflows retain standalone `workflow_dispatch` for single-domain debugging while exposing stable `workflow_call` contracts. Hybrid depends only on versioned inputs and outputs, never on internal job names of the sub-workflows.

## Top-Level Dispatch Contract

Hybrid's human entry point exposes only release intent—operators do not manually assemble eight sets of provider parameters. Providers, accounts, regions, sizes, and resource identities come from the GitOps matrix.

| Input | Default | Rule |
| --- | --- | --- |
| `operation` | `plan` | Phase 1 supports only `plan`, `deploy`, `verify`; `target_domains=all + destroy` is not offered |
| `target_domains` | `all` | `all` runs the fixed eight items in this doc; single-item values support retries and dev verification |
| `vault_env_path` | `uat` | This plan accepts UAT only; non-UAT requires a separate GitOps profile and approval environment |
| `release_tag` | none | Required for `deploy`; passed to both sub-workflows and immutable end-to-end |
| `git_ref` | `main` | Resolution strategy for Toolkit, IaC, GitOps, Playbooks, and app repos must be recorded in the summary |
| `runner` | `ubuntu-latest` | Self-hosted is optional, without changing permissions or state scope |
| `routing_mode` | `selfhost-first` | Options: `selfhost-first`, `selfhost-only`, `cloud-run-first`, `cloud-run-only` |
| `cloud_run_fallback` | `safe-methods` | `safe-methods` allows automatic fallback only for `GET/HEAD/OPTIONS`; may also be set to `disabled` |
| `domain_suffix` | `onwalk.net` | Sets only this run's UAT app domain; never alters provider or state identity |
| `observability_endpoint` | `https://observability.svc.plus` | All new and existing nodes must use the same explicit endpoint |
| `deploy_existing_nodes` | `true` | Permits only app configuration on TW/PH; never allows creating or destroying them |

Hybrid generates `execution_id=<run_id>-<run_attempt>` at start. Every sub-call, CMDB record, Worker version metadata entry, and final summary carries this value to distinguish reruns and concurrent releases.

### Selfhost Sub-Workflow Interface

Each invocation processes exactly one business domain or region; sub-workflows must never re-expand `all` into another implicit matrix internally.

Recommended inputs: `operation`, `environment`, `target_domain`, `provider`, `account`, `region`, `resource_profile`, `management_mode`, `release_tag`, `git_ref`, `execution_id`, `observability_endpoint`.

Recommended outputs:

- `result`: `planned`, `deployed`, `verified`, or `failed`.
- `resource_identity`: cloud resource ID or existing CMDB identity.
- `state_key`: real key for Terraform items; empty for existing items.
- `inventory_ref`: S3 inventory/CMDB reference, never raw SSH credentials.
- `origin_url`: emitted only for Web SaaS, providing the Selfhost API origin for Workers.
- `health_status`: aggregated status of host, application, and Observability Agent.

### Serverless Sub-Workflow Interface

Recommended inputs: `operation`, `environment`, `target_domain=web-saas`, `release_tag`, `git_ref`, `execution_id`, `domain_suffix`, `routing_mode`, `cloud_run_fallback`, `selfhost_origin`, `activate_edge`.

Recommended outputs:

- `pages_deployment_id` and preview URL.
- `worker_version`: version set covering frontend-router, SSR, and edge-gateway.
- `cloud_run_origin` and revision.
- `supabase_status`, without printing database connection strings.
- `edge_status` and active `routing_mode`.

Failure outputs of both sub-workflows must preserve already-created resources and retry metadata; never auto-destroy infrastructure just to make Hybrid look "atomic."

## `target_domains=all` Execution DAG

| Checkpoint | Hybrid Action | Sub-Workflow | Success Output / Gate |
| --- | --- | --- | --- |
| P0 | Parse GitOps, validate account/size/state/Vault metadata, build execution manifest | None | Eight-item manifest complete; no cross-env paths; immutable tag present for `deploy` |
| P1 | Provision `open-platform` | Selfhost | GCP 2C4G resource, monitoring, and platform services healthy; no data migration or DNS cutover in this phase |
| P2 | Provision JP/US/SG Terraform resources | Selfhost | AWS/GCP/Akamai 2C2G hosts pass Terraform readiness; app Playbooks not started yet |
| P3 | XConnect Zero network gate | `xconnect-zero-cloud` | UAT Gateway/One connected via `tw-xconnect.svc.plus`; failure halts subsequent deployments |
| P4 | Deploy Web SaaS Serverless plane | Serverless | Supabase, Cloud Run, Pages/Workers published; Worker receives both origins |
| P5 | Verify `selfhost-first` | Hybrid | Safe read primary path hits Selfhost; falls back to Cloud Run under controlled fault; writes are not replayed |
| P6 | Deploy `ai-workspace` | Selfhost existing-host | `10.79.0.7` reachable via XConnect; no Terraform state created or modified; AI Workspace & monitoring heartbeats OK |
| P7 | Deploy JP/US/SG Agent Proxy apps | Selfhost | Gateway/Proxy-Server/CPA and Accounts heartbeats pass |
| P8 | Configure `agent-proxy-tw`, `agent-proxy-ph` | Selfhost existing adapter | Zero Terraform changes; three roles, Caddy, heartbeats, and monitoring pass |
| P9 | Aggregate and end-to-end verification | Hybrid | Eight-item results, origins, state/CMDB refs, route versions, and failure-recovery pointers complete |

P0–P9 are serial gates. On failure, Hybrid halts at the current checkpoint; reruns perform idempotent plans against the same resource identity and state key without recreating succeeded resources. Single-item retries must cite the original `execution_id` as parent and show the superseding relationship in the final summary.

## GitOps Non-Sensitive Declarative Contract

GitOps is the sole human entry point for resource intent and traffic policy. Express the eight resources in one UAT Hybrid profile; the example below defines only schema structure and does not imply unconfirmed accounts or instance types are approved:

```yaml
environment: uat
project: svc.plus
release:
  target_domains: all
  routing_mode: selfhost-first
  cloud_run_fallback: safe-methods
  frontend: cloudflare-pages-workers
resources:
  - namespace: open-platform
    provider: akamai-cloud
    management_mode: terraform
    account: manbuzhe2026
    profile: 2C4G
  - namespace: web-saas
    provider: gcp-cloud
    management_mode: existing
    account: <confirmed-gcp-project>
    resource_ref: <confirmed-vault-node-0-identity>
    profile: 2C4G
  - namespace: ai-workspace
    provider: gcp-cloud
    management_mode: existing-selfhost
    account: <confirmed-gcp-project>
    existing_host: 10.79.0.7
    xconnect_required: true
    profile: 4C8G
  - namespace: agent-proxy-jp
    provider: aws-cloud
    management_mode: terraform
    account: <confirmed-aws-account-id>
    profile: 2C2G
  - namespace: agent-proxy-us
    provider: gcp-cloud
    management_mode: terraform
    account: <confirmed-gcp-project>
    profile: 2C2G
  - namespace: agent-proxy-sg
    provider: akamai-cloud
    management_mode: terraform
    account: manbuzhe2026
    profile: 2C2G
  - namespace: agent-proxy-tw
    provider: ulighthost
    management_mode: existing
    resource_ref: tw-xconnect.svc.plus
  - namespace: agent-proxy-ph
    provider: ulighthost
    management_mode: existing
    resource_ref: ph-xconnect.svc.plus
```

Tokens, passwords, private keys, database connection strings, and temporary origin credentials are prohibited in declarations. `account` must be the real account name/ID—never an alias like `primary`. The renderer resolves `profile` to the provider's concrete instance type and prints both the abstract profile and concrete model in the plan summary.

## State, Existing, and Destroy Boundaries

Terraform resources follow the five-level hierarchy:

```text
terraform/<env>/<project>/<provider>/<account>/<workspace>/terraform.tfstate
```

In this plan, `workspace` equals namespace. Each Terraform item sees only its own state and `.tflock`; a shared `selfhost` state must never manage all eight multi-cloud items. Reused Web SaaS node, TW, and PH must emit external inventory rather than empty Terraform states.

Protection rules:

- Hybrid does not offer `target_domains=all + destroy`. Destroy must be triggered from Selfhost against a single Terraform namespace with environment approval.
- Resources with `management_mode=existing` reject `apply`, `destroy`, import, and resizing.
- Shared Vault node, legacy Observability node, and external TW/PH nodes never enter this UAT state.
- `open-platform` is treated as long-lived by default; even if future destruction is allowed, it requires independent approval plus prior data backup and service drain.
- Immediately fail on any mismatch among state key, real account, resource ID, and GitOps namespace; never attempt auto-repair or `state rm`.

## Worker Routing Decision Table

| Request Type | Default Origin | Auto-Fallback | Notes |
| --- | --- | --- | --- |
| Static assets | Cloudflare Pages | None | Uses immutable assets and caching; bypasses business origins |
| SSR page reads | Selfhost SSR/API | Cloud Run | Fails over only on timeout, connection failure, or explicit unavailability |
| `GET/HEAD/OPTIONS` API | Selfhost API | Cloud Run | Requires matching API version and compatible read model |
| `POST/PUT/PATCH/DELETE` | Selfhost API | Disabled by default | Never auto-replayed on timeout; clients must use idempotency keys for explicit retries |
| Explicitly tagged burst/async paths | Cloud Run | Per-path config | Allowed only for stateless workloads or those using designed async queues |
| Health checks | Dedicated per-origin endpoints | None | Separate liveness and readiness; never substitute the public homepage |

Worker config includes at least `SELFHOST_ORIGIN`, `CLOUD_RUN_ORIGIN`, `ROUTING_MODE`, `FALLBACK_POLICY`, origin timeout, circuit-breaker window, and release version. Non-sensitive values come from GitOps/deployment outputs; sensitive bindings are retrieved by the Serverless sub-workflow via Vault OIDC. Worker logs must record chosen origin, fallback reason, latency, status code, and `execution_id`, never `Authorization`, `Cookie`, or request bodies.

## Credential and Permission Model

- Hybrid itself needs only minimal permissions to read the repository and request GitHub OIDC; it never reads provider tokens or SSH private keys.
- The Selfhost sub-workflow assumes the matching Vault JWT role per item and reads only `kv/data/CICD/uat/iac_state`, that provider/account credential, and target host connection facts.
- The Serverless sub-workflow reads only UAT Supabase, GCP, and Cloudflare paths; Cloudflare Workers never receive Terraform state or host SSH credentials.
- GitHub environment `uat` handles deploy approvals and concurrency protection; `plan` accesses no write credentials.
- Sub-workflows cannot escalate caller permissions. Required `id-token: write` and provider permissions must be explicitly verified in contract tests.

## Failure, Recovery, and Rollback

1. Infrastructure or host bootstrap failure: preserve state and created resources, print failed namespace; fix and rerun plan/apply for that item only.
2. Selfhost app failure: keep host and previous container version, roll back app tag, do not destroy resources.
3. Cloud Run or Supabase failure: do not activate new Worker routes; keep Selfhost origin independently verifiable.
4. Pages/Worker release failure: roll back to previous Worker version and Pages deployment; do not roll back VPS, databases, or Agent Proxy.
5. Runtime Selfhost origin anomaly: Worker fails over strictly by method policy; write traffic stays single-writer and alerts fire.
6. Regional Agent Proxy failure: halt subsequent regions while keeping already-succeeded regions running; fix, retry the failed region, then run P9 end-to-end verification.
7. Reused AI Workspace host unreachable: rerun the existing-selfhost Playbook; QMD/persistent data must never live solely on local host disk.

All rollbacks center on "restoring the previous working app or edge version," never destroying cloud resources as the default rollback action.

## Observability, Cost, and Release Evidence

- Install the Observability Agent by default on all Selfhost and existing nodes and verify connectivity to `https://observability.svc.plus`; install success alone is not acceptance—heartbeats tagged with namespace/provider/region must arrive.
- Tag Pages, Workers, Cloud Run, and Selfhost API with the same release tag and `execution_id` for cross-edge/origin correlation.
- Emit Worker Selfhost hit rate, Cloud Run fallback rate, fallback reason, P50/P95/P99, 5xx, and write-fallback-refusal counts.
- Configure per-environment request/cost alerts on Cloud Run; alert when fallback rate stays above threshold instead of silently leaving traffic on Cloud Run forever.
- Attach each cloud resource's concrete model, lifecycle, estimated cost tier, and actual routing distribution to the final summary without printing any Vault secret in logs.

## Test and Drill Matrix

| Layer | Required Checks |
| --- | --- |
| Static contract | YAML/schema, eight-item order, real account format, state key, blocked existing actions, `workflow_call` inputs/outputs |
| `plan` | Requests no write credentials, creates no resources, changes no DNS; displays all eight providers/sizes/state or CMDB refs |
| Sub-workflows | Per-provider single-namespace plan; TW/PH via existing adapter only; repeated runs remain idempotent |
| Routing unit tests | `selfhost-first`, all four routing modes, safe-method fallback, no write replay, timeouts, circuit breaking |
| UAT fault injection | Read API falls back to Cloud Run when Selfhost fails; write API fails cleanly; traffic returns to primary on recovery |
| Data contract | PostgreSQL single-writer, Supabase role, schema/version compatibility, backup/restore, idempotency keys |
| Observability | Heartbeats from the six new/reused business nodes plus TW/PH, Worker/Cloud Run trace correlation, log redaction |
| Security | UAT role cannot read prod; existing blocks destroy; Workers hold no DB admin creds; outputs contain no secrets |
| Recovery | Single-item rerun after failure at any of P1–P8; Worker/Pages rollback; Spot node rebuild; final P9 pass |

## Phased Implementation Work Packages

1. **Contract and GitOps**: Submit Hybrid profile schema, eight-item resource declarations, routing policy, and renderer/validator; dry-run only.
2. **Reusable workflows**: Add `workflow_call` inputs/outputs to Selfhost/Serverless while keeping standalone manual entry points; add contract tests.
3. **Selfhost multi-cloud routing**: Invoke Akamai, AWS, GCP, and existing adapters per item, adding target sizes and independent states.
4. **Serverless edge routing**: Implement Pages/Workers publishing, dual-origin bindings, `selfhost-first` policy, and safe-method fallback tests.
5. **Hybrid DAG**: Implement P0–P9 serial invocation, correlation ID, environment approval, fail-stop, single-item recovery, and unified summary.
6. **UAT drill**: Run `plan` first, deploy P1–P8, perform routing fault injection and P9 acceptance; do not promote to PROD until passed.

Each work package lands in its own PR; merging a PR publishes code contracts only and never auto-triggers a real UAT `deploy`. Real deployment must start via manual Hybrid dispatch and UAT environment approval.

## Current Gaps and Rollout Order

The current `.github/workflows/hybrid-orchestrator.yml` only validates Serverless/Hybrid boundaries and updates the three edge-gateway Workers; it does not call Selfhost or Serverless. Selfhost's `all` fans out to a fixed six Akamai namespaces; single-region GCP/AWS Agent Proxies are unsupported by that route. Serverless currently owns Supabase, Cloud Run, Pages, and Workers independently. All of these must change before declaring the hybrid matrix deployable.

- `open-platform`'s UAT target moved to GCP `asia-east1` / 2C4G; actual state, service ownership, and legacy node migration boundaries still need read-only verification.
- `web-saas`'s GCP `vault-node-0` remains a shared existing fact; orchestration calls only Serverless and app deployment without importing or modifying that node's Terraform state.
- `ai-workspace` reuses `10.79.0.7` with size fact 4C8G; it is an existing-selfhost target, creates or modifies no Terraform state, and forbids destroy. Execution requires a runner able to reach the XConnect private network and verified deployment SSH credentials in Vault.
- Provider selection is driven by `config/iac_provider_registry.json` and matrix rows. AWS, GCP, Azure, Vultr, Akamai, and UCloud can act as Terraform providers; hosts not created by IaC use `existing` or `existing-selfhost` and never have their lifecycle adopted simply because `all` appears in the matrix.
- AWS UAT JP currently defaults to `t4g.micro` (2C1G) with no separate `agent-proxy-jp` state; target 2C2G can evaluate `t4g.small`, verifying ARM images for Gateway/Proxy-Server/CPA and whether any existing instance is managed by another state. [AWS T4g specs](https://aws.amazon.com/ec2/instance-types/t4/).
- GCP US's existing `agent-proxy-us-workload.yaml` is `e2-micro` Spot with max one hour; choose a 2C2G machine type, confirm whether Spot continues, and verify target account and network/SSH reachability.
- Akamai SG's existing `agent-proxy-sg.yaml` is `g6-standard-1` (1C2G). Target 2C2G must query the Linode types API and `sg-sin-2` capacity to select a genuinely available plan; do not commit assumed types before confirming. The destroyed legacy SG state cannot be treated as an existing host. [Akamai plan docs](https://techdocs.akamai.com/cloud-computing/docs/how-to-choose-a-compute-instance-plan).
- TW/PH already have Ulighthost external declarations and Vault credential paths; read back instance IDs, SSH access, Caddy entry points, and three-role runtime state from CMDB/Vault. Never trigger Terraform merely because `all` includes both items.
- The existing Hybrid GitOps contract designates Selfhost PostgreSQL as single-writer, Supabase as replica, and Cloud Run failover for safe methods only. To make Supabase the Web SaaS primary DB, update data flow, migration/rollback design, and contract tests first before changing entry points. This plan keeps the existing contract until the business decides otherwise.

Close the following decision gates before writing code:

1. Confirm the real GCP project, instance ID, current state owner, and size of "Vault node 0," and whether it may host UAT Web SaaS; the existing `vault-prod-0 / e2-highcpu-2` cannot be assumed to equal target 2C4G.
2. Confirm Web SaaS data authority remains Selfhost PostgreSQL, and document Supabase's identity, storage, realtime, or replica duties in UAT.
3. Confirm `10.79.0.7` 4C8G sizing, XConnect reachability, disk persistence, and QMD recovery objectives.
4. Confirm real accounts, regions, concrete 2C2G instance types, and independent state keys for AWS JP, GCP US, and Akamai SG.
5. Confirm reuse of existing Cloudflare Pages project, Worker routes, and serverless boundaries without creating duplicate DNS/Worker names.
6. Confirm TW/PH Vault paths and CMDB identities are UAT records, and verify `management_mode=existing` protection rules.

Implementation order: first complete GitOps resource identities and size declarations; then extend per-provider single-namespace IaC/reuse adapters, Selfhost regional routing, and three-role playbooks; next have Hybrid dispatch Selfhost/Serverless in the table order and record sub-run IDs; finally run `plan`, per-item UAT acceptance, Cloudflare entry verification, and rollback drills. Until these gaps are closed, `deploy` should fail explicitly and list what is missing. Selfhost and Serverless remain runnable standalone; Hybrid owns only the unified entry point, dependency ordering, and aggregated summary.

## Acceptance Criteria

- `plan` displays all eight items in order, with provider, account, region, size, create/reuse identity, and state key/CMDB ref, and zero resource changes.
- Each Terraform namespace locks independently with `plan 0 add / 0 change / 0 destroy`; reused Vault, AI Workspace, TW, and PH nodes gain no new UAT state.
- Web SaaS Selfhost and Serverless health checks, Cloudflare Pages static assets, Workers API routes, and Supabase data relationships match the updated single-writer contract.
- Gateway, Proxy-Server, and CPA in JP/US/SG/TW/PH are each healthy with normal Accounts heartbeats and Observability Agent reporting; failure in one region halts subsequent steps.
- The final summary traces all eight sub-pipelines; repeated deployments neither recreate existing resources nor expand Terraform destroy scope.
