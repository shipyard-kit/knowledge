---
title: Multi-Cloud Hybrid / Selfhost / Serverless Orchestration Architecture Plan
description: "Status: Planning Baseline. Identity and state operational contract: Multi-Cloud Identity Bootstrap and State Contract. Target environment: UAT; SIT and PROD can reuse the same architecture with separate Vault paths, accounts, state prefixes, and release policies. Associated repos: platform-ops-toolkit, gitops, iac_modules."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - multi-cloud
  - gitops
---
# Multi-Cloud Hybrid / Selfhost / Serverless Orchestration Architecture Plan

> Status: Planning Baseline
>
> Identity and state operational contract: [Multi-Cloud Identity Bootstrap and State Contract](11-cloud-oidc-bootstrap-contract.md).
>
> Target environment: UAT; SIT and PROD can reuse the same architecture, but must use separate Vault paths, accounts, state prefixes, and release policies.
>
> Associated repositories:
> [Open Platform Ops Toolkit](https://github.com/ai-workspace-infra/platform-ops-toolkit),
> [gitops](https://github.com/ai-workspace-infra/gitops),
> [iac_modules](https://github.com/ai-workspace-infra/iac_modules).

## 1. Goals and Boundaries

This architecture unifies three deployment capabilities behind a single auditable orchestration entrypoint:

1. **Hybrid Orchestrator**: The unified entrypoint across clouds and runtimes; reads the matrix, builds ordering, dispatches child workflows, and waits for results.
2. **Selfhost Orchestrator**: Owns Terraform VPS provisioning, host bootstrap, Caddy, Docker, monitoring agents, Agent Proxy, and Selfhost workload deployments.
3. **Serverless Orchestrator**: Owns Cloudflare Pages/Workers, Cloud Run, Supabase, and Serverless workload releases.

Here `web-saas` is not an either/or runtime choice: Selfhost hosts the full backend stack and PostgreSQL origin, while Serverless simultaneously hosts Cloud Run, Supabase, and Cloudflare Pages/Workers. Cloudflare Workers acts as the unified SSR/edge gateway, routing traffic to the Selfhost origin by default and offloading to Cloud Run only when health, capacity, or explicit policy allows.

This architecture does not force every resource into Terraform:

- `terraform` resources must have an independent state file and lock scope.
- `existing` / `existing-selfhost` resources are managed solely through CMDB, Vault, and Playbooks—Terraform never creates, adopts, or destroys them.
- Business orchestration must never run `destroy` implicitly.
- The legacy `observability.svc.plus` node is a migration source and recovery boundary; it does not enter new state and must never be destroyed by new orchestration.

## 2. Overall Architecture

```text
GitHub Actions workflow_dispatch
             |
             v
   Hybrid Orchestrator
   (ordering + routing + wait)
       |              |               |
       v              v               v
 Selfhost         Serverless     External Inventory
 Orchestrator     Orchestrator   / Existing Adapter
       |              |               |
       v              v               v
 Terraform +       Pages/Workers  TW/PH Ulighthost
 Playbooks         Cloud Run      existing nodes
       |
       +--> Cloud provider adapters
             AWS / GCP / Azure / Vultr / Akamai / UCloud

 Frontend Ingress: Cloudflare Pages + Workers
                   |
                   v
          SSR / Gateway Routing Layer
            |               |
            v               v
      Selfhost API      Cloud Run API
      + PostgreSQL      (policy-driven fallback/burst)

 UAT private network gate:
 Terraform readiness -> tw-xconnect.svc.plus -> business/existing deployment
```

### 2.1 Responsibility Boundaries

| Layer | Owns | Does Not Own |
|---|---|---|
| GitOps | Cloud vendor, region, account, specs, domains, `existing` facts, and topology declarations | Secrets, Terraform state, ephemeral runtime tokens |
| IaC Modules | Provider tree, backend, resource modules, state key, plan/apply/destroy contracts | Business container migrations and DNS ownership decisions |
| Platform Toolkit | Provider registry, routing, Vault field loading, workflows, approvals, tests, and CMDB output | Converting `existing` hosts directly into Terraform resources |
| Playbooks | Host baseline, Caddy, containers, app services, monitoring agents, and registration actions | Creating Terraform cloud resources |
| Hybrid | Serial orchestration, dependency gates, child workflow result propagation | Implementing Terraform or business deployment logic itself |

## 3. Three Workflow Designs

### 3.1 Hybrid Orchestrator

File: `platform-ops-toolkit/.github/workflows/hybrid-orchestrator.yml`

Hybrid is the sole recommended entrypoint for UAT multi-cloud deployments. Its `target_domains` input exposes only:

```text
all
```

`all` means reading the versioned UAT resource matrix rather than hardcoding logic inside the workflow.

Hybrid must guarantee:

- Accept a unified `operation=plan|apply|deploy|destroy`.
- Require an immutable `deploy_tag` when `operation=deploy`.
- Dispatch child workflows serially according to the matrix and explicit dependencies.
- Wait for each child run to finish; halt all downstream stages immediately on any failure.
- Never read long-lived cloud provider credentials directly.
- Never mix `destroy` into `deploy`.
- Emit each namespace's workflow run, provider, account, state, or `existing` facts.

### 3.2 Selfhost Orchestrator

File: `platform-ops-toolkit/.github/workflows/selfhost-orchestrator.yml`

Selfhost supports fine-grained business domains; current input options are:

```text
all
ai-workspace
web-saas
open-platform
infra-platform
agent-proxy
agent-proxy-jp
agent-proxy-us
agent-proxy-sg
web-saas + agent-proxy
```

Selfhost responsibilities include:

- Terraform `plan`/`apply`/`destroy`.
- Vault loading of provider and state credentials.
- Provider routing across AWS/GCP/Azure/Vultr/Akamai.
- SSH, `sudo`, security baseline, Docker, and Caddy.
- Connecting Monitor Agent to `https://observability.svc.plus/` by default.
- Registering Agent Proxy with the Accounts controller.
- Emitting inventory, CMDB, and deployment summaries.

For `existing-selfhost`, Selfhost must use factual inputs such as `existing_target_host` and must never create or destroy that host during `operation=deploy`.

### 3.3 Serverless Orchestrator

File: `platform-ops-toolkit/.github/workflows/serverless-orchestrator.yml`

Current input options for Serverless:

```text
all
ai-workspace
web-saas
infra-platform
agent-proxy
web-saas + agent-proxy
```

Serverless owns:

- Cloudflare Pages frontend releases.
- Cloudflare Workers edge/gateway routing.
- Cloud Run SSR/API version releases.
- Non-host capabilities such as Supabase schema/catalog.
- `selfhost-first` routing policy: send SSR/API requests to Selfhost API + PostgreSQL first, falling back to Cloud Run only when capacity, health, or explicit policy allows.

Serverless does not provision Akamai, AWS, or GCP VPS instances; VPS resources are managed by the Selfhost/IaC chain.

## 4. Eight-Item UAT Resource Matrix

File: `platform-ops-toolkit/.github/hybrid/uat-resource-matrix.json`

| Order | Namespace | Management Mode | Provider | Target Spec / Location | Lifecycle |
|---:|---|---|---|---|---|
| 1 | `open-platform` | `terraform` | `akamai-cloud` | 2C4G | persistent |
| 2 | `web-saas` | `existing+serverless` | `gcp-cloud` | Reuse existing Vault node 0 for full Selfhost stack + deploy Serverless plane | external |
| 3 | `ai-workspace` | `existing-selfhost` | GCP/private logical identity | 4C8G; reuse `10.79.0.7` | external |
| 4 | `agent-proxy-jp` | `terraform` | `aws-cloud` | AWS JP, 2C2G | ephemeral |
| 5 | `agent-proxy-us` | `terraform` | `gcp-cloud` | GCP US, 2C2G | ephemeral |
| 6 | `agent-proxy-sg` | `terraform` | `akamai-cloud` | Akamai SG, 2C2G | ephemeral |
| 7 | `agent-proxy-tw` | `existing` | `ulighthost` | Reuse TW existing | external |
| 8 | `agent-proxy-ph` | `existing` | `ulighthost` | Reuse PH existing | external |

### 4.1 Business and Infrastructure Ordering

The execution order for `target_domains=all / operation=deploy` is not simply matrix order—it is a two-phase DAG with dependency gates:

```text
Phase 1: Terraform readiness
  open-platform
      -> agent-proxy-jp IaC readiness
      -> agent-proxy-us IaC readiness
      -> agent-proxy-sg IaC readiness

Phase 2: Zero Trust and workloads
  XConnect Zero: tw-xconnect.svc.plus
      -> web-saas Selfhost full-stack origin
      -> web-saas Serverless (Cloud Run + Supabase + Pages/Workers)
      -> ai-workspace existing-selfhost: 10.79.0.7
      -> agent-proxy-jp application
      -> agent-proxy-us application
      -> agent-proxy-sg application
      -> agent-proxy-tw existing
      -> agent-proxy-ph existing
```

Reason: new JP/US/SG nodes must exist first so they can join the cross-region UAT Zero Trust network; only after the XConnect gate succeeds may AI Workspace, Agent Proxy, and `existing` nodes that rely on private connectivity proceed.

## 5. AWS JP Bootstrap Prerequisite

### 5.1 Dependency Chain

```text
Vault KV: kv/data/CICD/uat/aws-bootstrap
              |
              v
aws-oidc-bootstrap.yml (uat + apply)
              |
              v
AWS OIDC provider + GithubAction_IAC_Deploy_Role trust
              |
              v
selfhost-orchestrator / agent-proxy-jp
              |
              v
aws-actions/configure-aws-credentials
```

The JP AWS sub-workflow must not blindly assume `GithubAction_IAC_Deploy_Role` is ready. Before running JP Terraform, confirm:

- AWS account matches the concrete `<aws-account-id>` declared in GitOps.
- OIDC provider is `token.actions.githubusercontent.com`.
- Audience is `sts.amazonaws.com`.
- Role is `GithubAction_IAC_Deploy_Role`.
- UAT trust includes the current workflow's `main` and `environment:uat` subjects.
- Vault holds `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`.
- The AWS bootstrap job succeeded.

Bootstrap workflow:

```text
.github/workflows/aws-oidc-bootstrap.yml
```

Recommended parameters:

```text
action=apply
allow_root_break_glass=false
vault_env_path=uat
```

`allow_root_break_glass=true` is permitted only for explicitly approved short-lived break-glass sessions—never as a routine setting.

### 5.2 Failure Handling

If you hit:

```text
Not authorized to perform sts:AssumeRoleWithWebIdentity
```

Stop downstream Hybrid stages immediately and check:

1. Did AWS bootstrap succeed?
2. Does the GitOps OIDC declaration match the actual Role ARN?
3. Does the IAM trust `sub` cover `main`, `environment:uat`, and the current workflow?
4. Does Vault bootstrap KV contain both AWS keys?
5. Does the GitHub job declare `id-token: write`?

Never bypass OIDC with static AWS access keys, and never copy long-lived AWS credentials into GitHub Secrets.

## 6. XConnect Zero Trust Gate

### 6.1 Gateway

The UAT Gateway uses a configurable reference:

```text
tw-xconnect.svc.plus
```

Pass this value through workflow input `xconnect_gateway_ref`; do not hardcode it in TW/PH jobs or Playbooks. Vault records for Gateways are keyed by exact hostname, for example:

```text
kv/data/uat/ulighthost-xconnect/tw-xconnect.svc.plus
kv/data/uat/ulighthost-xconnect/ph-xconnect.svc.plus
```

### 6.2 Gate Rules

The XConnect workflow may start only when all of these hold:

- `open-platform` succeeded.
- JP/US/SG Terraform readiness all succeeded.
- Terraform did not trigger `destroy`.
- Gateway reference is non-empty and passes Vault/CMDB validation.
- `matrix_node_filter=all`.

Only after XConnect succeeds may orchestration:

- Reuse AI Workspace `10.79.0.7`.
- Deploy JP/US/SG Agent Proxy applications.
- Invoke the TW/PH external inventory adapter.

If XConnect fails, never continue deploying business nodes that depend on the private network.

## 7. State, Inventory, and Secret Contracts

### 7.1 Terraform State

Isolate Terraform state by environment, project, cloud, account, and namespace:

```text
terraform/<env>/<project>/<cloud>/<account>/<namespace>/terraform.tfstate
terraform/<env>/<project>/<cloud>/<account>/<namespace>/terraform.tfstate.tflock
```

UAT examples:

```text
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/open-platform/terraform.tfstate
terraform/uat/svc.plus/aws-cloud/<aws-account-id>/agent-proxy-jp/terraform.tfstate
terraform/uat/svc.plus/gcp-cloud/xworktech/agent-proxy-us/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/agent-proxy-sg/terraform.tfstate
```

Requirements:

- Inject the S3-compatible endpoint from Vault KV.
- Enable bucket versioning, server-side encryption, and `.tflock`.
- Keep static credentials out of backend blocks.
- Track independent `plan`, `apply`, inventory, and CMDB records per namespace.
- `existing` resources never generate Terraform state.

### 7.2 Vault KV

Unified state-parameter entry:

```text
kv/data/CICD/uat/iac_state
```

Field contract:

```text
TF_STATE_ENDPOINT
TF_STATE_BUCKET
TF_STATE_ACCESS_KEY
TF_STATE_SECRET_KEY
TF_STATE_REGION
```

Provider tokens live under provider-specific paths, e.g. Akamai/Linode:

```text
kv/data/CICD/uat/akamai-cloud/manbuzhe2026
  LINODE_TOKEN
```

AWS bootstrap:

```text
kv/data/CICD/uat/aws-bootstrap
  AWS_ACCESS_KEY_ID
  AWS_SECRET_ACCESS_KEY
  AWS_SESSION_TOKEN      # optional
```

Existing node facts:

```text
kv/data/uat/ulighthost-xconnect/tw-xconnect.svc.plus
kv/data/uat/ulighthost-xconnect/ph-xconnect.svc.plus
```

Secrets must never appear in GitOps, Terraform plan artifacts, CMDB, or logs.

## 8. Frontend and Traffic Scheduling

Default ingress:

```text
Cloudflare Pages + Cloudflare Workers
```

Recommended `selfhost-first` policy:

1. Pages serves static frontend assets and SSR entry.
2. Workers performs auth, Host/Tenant checks, rate limiting, and routing decisions.
3. Healthy Selfhost API + PostgreSQL is the primary backend.
4. Forward to Cloud Run only when Selfhost is unavailable, saturated, or policy explicitly asks for Serverless.
5. Cloud Run acts as elastic overflow rather than the default backend for every request.
6. Every routing decision must expose observability metrics and a rollback toggle.

Routing modes:

```text
selfhost-first
selfhost-only
cloud-run-first
cloud-run-only
```

UAT defaults to `selfhost-first` with DNS mode `none`, preventing accidental production traffic switches during validation.

## 9. Unified Deployment Flows

### 9.1 `plan`

```text
Read GitOps matrix
  -> Validate provider registry
  -> Validate account / state key / Vault path
  -> Check AWS bootstrap prerequisite
  -> Terraform init / validate / plan
  -> Serverless plan
  -> Read-only check of existing inventory
```

### 9.2 `deploy`

```text
Confirm operation=deploy, target_domains=all, immutable deploy_tag
  -> AWS bootstrap (JP prerequisite)
  -> open-platform
  -> JP/US/SG Terraform readiness
  -> XConnect Zero: tw-xconnect.svc.plus
  -> web-saas Selfhost full-stack origin
  -> web-saas Serverless (Cloud Run + Supabase + Pages/Workers)
  -> AI Workspace existing-selfhost: 10.79.0.7
  -> JP/US/SG Agent Proxy application
  -> TW/PH existing inventory + Playbook
  -> Monitor Agent / Accounts heartbeat / HTTPS / SSH acceptance
```

### 9.3 `destroy`

`destroy` must be triggered explicitly and separately, scoped strictly to ephemeral Terraform namespaces:

```text
Allowed: agent-proxy-jp / agent-proxy-us / agent-proxy-sg
Allowed with approval: web-saas / ai-workspace
Forbidden: open-platform
Forbidden: legacy observability.svc.plus node
Forbidden: TW/PH Ulighthost existing
```

`target_domains=all / operation=deploy` never executes `destroy`.

## 10. Observability, Acceptance, and Stop-on-Failure Conditions

Every new or reused node deploys Monitor Agent by default, reporting to:

```text
https://observability.svc.plus/
```

Minimum acceptance items:

| Category | Acceptance Criteria |
|---|---|
| IaC | Provider, account, region, specs, and namespace are correct |
| State | Backend key is correct; lock scope covers only the current namespace |
| AWS | OIDC bootstrap succeeded; JP can call `AssumeRoleWithWebIdentity` |
| XConnect | `tw-xconnect.svc.plus` gate passed; cross-region private mesh reachable |
| Host | SSH, `sudo`, Docker, Caddy, and reboot recovery pass |
| Business | Web SaaS, AI Workspace, and Agent Proxy health checks pass |
| Existing | TW/PH read the right Vault paths and create zero Terraform resources |
| Monitoring | Monitor Agent heartbeats arrive cleanly in Observability |
| Accounts | JP/US/SG/TW/PH registration and heartbeats are healthy |
| Security | Zero secrets appear in logs, artifacts, GitOps, or plans |
| Cleanup | No `destroy` ran during deploy; protected nodes remain untouched |

If any prerequisite fails, skip downstream dependent stages and preserve failure context. In particular, never continue regional workload deploys if AWS OIDC or the XConnect gate fails.

## 11. Current Implementation Gaps and Follow-Up Tasks

Target architecture and implementation must stay aligned on:

1. Hybrid exposes only `target_domains=all` (intentional design).
2. Selfhost and Serverless retain fine-grained domains for single-domain reruns.
3. JP AWS must declare `aws-oidc-bootstrap.yml` as an explicit prerequisite.
4. Current `main` routine deploy skips `open-platform` as `shared-infrastructure`; if acceptance requires verifying `open-platform` on every `all/deploy`, update release scope or add an explicit `include_shared_infrastructure=true` input.
5. Missing `AWS_SECRET_ACCESS_KEY` in bootstrap must fail loudly in preflight rather than failing late inside the JP child workflow.
6. Hybrid should verify bootstrap job success before dispatching JP and record the bootstrap run URL in the deployment summary.
7. XConnect gate success evidence should be written to the unified run record alongside Gateway hostname, matrix version, and node list.

## 12. Recommended Implementation Breakdown

### Phase 1: Contracts and Self-Checks

- Lock down the 8-item UAT matrix schema.
- Add provider registry and release scope validation.
- Add contract tests for state keys, Vault paths, AWS bootstrap, and destroy scope.
- Run `plan` / dry-run only; create zero resources.

### Phase 2: Prerequisite Identity and Networking

- Complete UAT AWS OIDC bootstrap.
- Verify JP AWS role trust and Vault bootstrap KV.
- Verify Akamai token, GCP OIDC, and UCloud/Ulighthost `existing` fact loading.
- Trigger XConnect Zero after Terraform readiness completes.

### Phase 3: Business Workloads and Existing Nodes

- Deploy Web SaaS Serverless.
- Verify and reuse AI Workspace `10.79.0.7`.
- Deploy JP/US/SG Agent Proxy apps.
- Integrate TW/PH existing Playbooks.
- Verify Monitor Agent and Accounts heartbeats.

### Phase 4: Release and Rollback

- Use immutable daily build tags only.
- Default `dns_mode=none`.
- Emit inventory, CMDB, and run record per namespace.
- On business failure, roll back business versions only—never touch `open-platform` or the legacy observability node.
- Require explicit per-namespace approval for cleanup; forbid bulk deletion.

## 13. Conclusion

The core idea is not cramming every resource into one giant workflow, but using a single Hybrid entrypoint to compose Terraform, Serverless, Playbooks, and existing inventory into a bounded, dependency-aware, rollback-safe execution graph:

```text
GitOps Declaration
  -> provider/account/state validation
  -> AWS bootstrap & Terraform readiness
  -> XConnect Zero Trust
  -> Selfhost / Serverless / Existing deploy
  -> Monitor Agent + Accounts heartbeat
  -> inventory / CMDB / run record
```

It must simultaneously satisfy: swappable cloud providers, isolated state, Terraform hands off `existing` hosts, explicit AWS JP bootstrap prerequisite, XConnect created after IaC readiness, `selfhost-first` frontend routing by default, and `deploy` never invoking `destroy` implicitly.

## Declarative Delivery and Verification Loop

```mermaid
flowchart LR
  Git["Git Declarative Source of Truth"] --> OIDC["Keyless OIDC Pipeline"]
  OIDC --> Infra["IaC / Ansible Infra Orchestration"]
  Infra --> Deploy["GitOps Canary Rollout & Health Gates"]
  Deploy --> Audit["Snapshot Retention & Verifiable Rollback"]
```
