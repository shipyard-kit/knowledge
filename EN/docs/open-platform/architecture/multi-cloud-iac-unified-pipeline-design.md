---
title: "Six-Cloud Unified IaC Pipeline: Bootstrap, Account, Resources, and Destroy Design"
description: "Defines six-cloud stage contracts, identity bootstrap, self-check, forward/reverse DAGs, state protection, and Selfhost/Serverless invocation boundaries based on an inventory of jobs/steps across nine existing workflows."
entity: open-platform
doc_type: architecture
lang: en
slug: multi-cloud-iac-unified-pipeline-design
status: design-draft
date: 2026-10-10
author: shenlan
category: reference
tags:
- multi-cloud
- iac
- pipeline
- oidc
- gitops
- terraform
version: '0.7'
---

# Six-Cloud Unified IaC Pipeline: Bootstrap, Account, Resources, and Destroy Design

**Version: 0.7 · Inventory Date: 2026-10-07 · PROD Release Rule Revision: 2026-10-10 · Status: Design review draft, not yet implemented.**

This document consolidates resource management for six providers into a single stage contract: `prepare → bootstrap → account → resources → summary`; destruction uses a separate reverse chain. The unified pipeline supports both manual execution and invocation by the Selfhost/Serverless orchestrators. The eight-job main DAG remains unchanged; consolidation is achieved through unified naming, contracts, and reuse rather than merging all identity, provider, and self-check logic into one monolithic workflow. **`platform-ops-toolkit` owns the orchestrators and pipeline; `iac_modules` provides pinned-version resource execution capabilities through `.github/actions`.** GitOps owns target declarations, and Vault provides constrained runtime identities and credentials.

**`iac_modules` is an execution library that depends on declarative GitOps configuration, not a standalone pipeline capable of deploying environments on its own.** It provides reusable actions, Terraform modules, renderers, and execution scripts; the IaC repository source code alone cannot determine deployment targets or execute resource operations. The complete chain is: pinned GitOps declaration → Toolkit validation/orchestration → IaC action execution → resource facts and receipt. Target environment, provider, account, namespace, components, and protection policies must come from verified declarations, and runtime identities must come from Vault/federated authentication.

IaC-related actions are stored uniformly under `iac_modules/.github/actions/`, including target contract validation, self-check, stage execution, authentication, lifecycle, receipt verification, and summary. Toolkit reuses these capabilities through pinned-version `uses` references and continues to own target selection rules, approvals, the DAG, and final release decisions; general-purpose orchestrator functions are not moved out of Toolkit as part of consolidating IaC actions.

v0.7 adds the PROD workload release boundary for workloads hosted on GCP VMs: first create an immutable `v*` release tag; do not trigger the Toolkit deployment pipeline; an authorized operator manually aligns host prerequisites over GCloud SSH, and then GitOps + Doco-CD converge the application. Existing tag-triggered workflows must first be disabled or changed so they do not execute PROD deployments, preventing automatic releases when a tag is created.

This revision did not execute release tagging, GCloud SSH, Doco-CD deployment, or PROD acceptance; it is a design pending implementation. The stage contract and DAG of the six-cloud IaC pipeline do not change because of this manual application release path.

This note preserves the original audit scope of design v0.6; subsequent coding, cleanup, PRs, and pending runtime acceptance are tracked separately in [2026-10-07 Batched Execution Record](../../../../internal/ops/plans/multi-cloud-iac-cleanup-batches-20261007.zh.md).

Related references: [Platform Engineering Whitepaper](../../whitepapers/multi-cloud-platform-engineering-whitepaper.md), [Multi-Cloud Identity Bootstrap and State Contract](../../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/11-cloud-oidc-bootstrap-contract.md), [Reference Index](../../reference/index.md). The applicable dates and management modes of historical documents must be assessed separately; the combined UCloud/ULightHost slot in legacy docs must not be treated as the provider classification for this design.

## 1. Scope and Source Code Evidence

### 1.1 Pinned Baseline

| Source | Revision Read in This Pass | Evidence Scope |
| --- | --- | --- |
| platform-ops-toolkit | `854d125534a3e53d79f6e0cab997654876cc421b` | Nine primary analyzed workflows; Akamai/external adapters; two orchestrators; provider registry, authentication actions, bootstrap and self-check scripts |
| iac_modules | Local `origin/main` snapshot `dedb5598046393172460667a65219081b60c4920` | `AGENTS.md`, unified state contract, module directories; read via `git show` without modifying the older local checkout |
| knowledge | HEAD `109f89c634efab1a46b058e7e3b7300cf613872b`, with existing uncommitted doc edits | Content standards, identity contract, and whitepaper context; only added this document without modifying existing working tree files |

Pinned source code proves that paths and invocation logic exist; it does not prove that cloud identities, Vault permissions, resources, or state are currently available. This pass did not treat the authentication modes listed in the provider registry as having passed live authentication acceptance.

### 1.2 Six Terraform Providers

| Provider | Unified Identifier | GitOps Provider Directory | Terraform Tree | Current Registry Auth Mode |
| --- | --- | --- | --- | --- |
| AWS | `aws-cloud` | `aws` | `aws-cloud` | `aws-oidc` |
| Azure | `azure-cloud` | `azure` | `azure-cloud` | `azure-federated-identity` |
| Vultr | `vultr-vps` | `vultr` | `vultr-vps` | `vault-vultr-token` |
| GCP | `gcp-cloud` | `gcp` | `gcp-cloud` | `gcp-wif-vault` |
| UCloud | `ucloud` | `ucloud` | `ucloud` | `vault-ucloud-api-key` |
| Akamai Cloud | `akamai-cloud` | `akamai` | `akamai-cloud` | `vault-linode-token` |

Unifying providers means unifying parameters, lifecycle, state isolation, and receipts; it does not require every cloud to use OIDC. UCloud, Vultr, and Akamai currently use Vault-managed provider keys/tokens; those paths must not be described as native cloud OIDC federation.

ULightHost is an independent existing-inventory adapter and is not one of these six Terraform providers. It must not enter Terraform create/destroy; Selfhost's existing-host reuse capability does not implicitly change management mode because of this consolidation. Cloudflare's existing DNS owner chain retains its explicit boundary and is not automatically expanded into a seventh full-stack provider.

## 2. Current jobs/steps Statistics

### 2.1 Nine Primary Analyzed Files

Explicit steps are counted by the length of the `jobs.<id>.steps` array in YAML, without expanding composite actions, without double-counting reusable workflow calls in child files, and without subtracting conditionally skipped steps from the static count.

| Workflow | Job Definitions | Explicit Steps | Primary Composition | Current Triggers |
| --- | ---: | ---: | --- | --- |
| `iac-pipeline-multi-cloud-master.yaml` | 8 | 2 | prepare + seven reusable calls | push, dispatch |
| `iac-pipeline-multi-cloud-landingzone-baseline.yaml` | 2 | 12 | landingzone 12 + GCP call | push, PR, dispatch, call |
| `iac-pipeline-multi-cloud-account-matrix.yaml` | 2 | 14 | component matrix 14 + GCP call | push, PR, dispatch, call |
| `iac-pipeline-multi-cloud-resources-matrix.yaml` | 2 | 12 | component matrix 12 + GCP call | push, PR, dispatch, call |
| `aws-oidc-bootstrap.yml` | 1 | 11 | AWS trust recovery and PROD state adoption | dispatch |
| `gcp-oidc-bootstrap.yml` | 1 | 23 | WIF/IAM bootstrap, credential cleanup, runtime record | dispatch |
| `gcp-iac-pipeline.yml` | 1 | 24 | manifest, auth, render, Terraform, verification, and inventory | dispatch, call |
| `ucloud-iac.yml` | 1 | 15 | account binding, render, Terraform, and inventory | dispatch, call |
| `iac-self-check-matrix.yml` | 3 | 11 | prepare 2 + matrix 6 + summary 3 | dispatch, PR, push |
| **Total** | **21** | **124** | **Original 4 files: 14 jobs / 40 steps; 5 added files: 7 jobs / 84 steps** | |

Additionally inspected files: `akamai-cloud-iac.yml` has 1 job / 16 steps, and `external-inventory-state.yml` has 1 job / 7 steps; neither is included in the nine-file total above. Selfhost/Serverless are part of the caller analysis scope and are also excluded from that table.

### 2.2 Steps in the Original Four Files

| Job | Step Sequence |
| --- | --- |
| master.prepare-matrix | Checkout → Parse account/resources components |
| baseline.landingzone | Checkout Toolkit → Checkout IaC → Vault → Environment setup → GCP auth → Init → Plan → Upload Plan → Apply → Verify → SMTP credentials → Notify |
| account.terraform | Checkout Toolkit → Checkout IaC → Vault → Environment setup → GCP auth → AWS config → AWS auth → Backend params → Init → Plan → Apply → Destroy → Skip → Output |
| resources.terraform | Checkout Toolkit → Checkout IaC → Vault → Environment setup → GCP auth → Backend params → Init → Plan → Apply → Destroy → Skip → Output |

Although the GCP auth step sits inside all three general execution jobs, the conditions on those jobs exclude GCP; GCP actually routes through its respective reusable branches into the full-stack workflow. `baseline` declares `deploy_dry_run`, but the current execution steps do not use it to gate changes; `baseline` also has no corresponding Destroy step.

### 2.3 Matrix Expansion Accounting

The original master defaults to `account=[vpc,role]` and `resources=[s3,ec2]`. When all three layers are enabled, the AWS/Azure/Vultr path has 6 execution jobs with steps and 66 step slots: `2 + 12 + 2×14 + 2×12`. Reusable caller nodes and unselected branches are excluded.

The existing self-check defaults to selecting only AWS/GCP/Azure/Vultr/Akamai: expanding to 7 execution jobs and 35 step slots. Adding all six clouds expands it to 8 jobs and 41 slots; that is the projected figure after this design, not the current default behavior. Total step count must also not be treated as runtime duration or acceptance coverage.

## 3. Consolidation Conclusions for the Five Additional Workflows

### 3.1 AWS OIDC Bootstrap: Identity Recovery and Adoption

Currently 11 steps: three checkout/render steps → conditional checkout of identity module → load bootstrap key and optional session token → conditional state loading → reconcile trust → log in with the new OIDC role → conditional Terraform install → conditional adoption.

This workflow supports only `plan`/`apply` and UAT/PROD. GitOps and conditional IaC checkouts still use `main`. The recovery script checks the actual AWS account, trust audience/subjects, and root break-glass; `allow_root_break_glass` must remain a dedicated recovery authorization and must never be enabled by default for ordinary application deployments. PROD apply performs state adoption on three fixed identity resources, and the script contains a fixed account and a separate bootstrap key; UAT does not follow this PROD adoption path.

Integration point: unified `bootstrap` invokes an independent AWS bootstrap module that retains both standalone and reusable execution capability. Ordinary `resources` calls only verify already-established trust and account bindings; only explicit identity reconcile calls load controlled bootstrap credentials. Reconcile, import, and cloud IAM execution move into `iac_modules`; Toolkit retains approval, Vault authorization, and invocation. Supporting a second AWS account requires first expanding environment-level bootstrap declarations and credentials to be account-scoped, not merely adding a matrix row.

### 3.2 GCP OIDC Bootstrap: Establishing WIF and Cleanup

23 steps covering: pinned GitOps/IaC checkout, identity declaration validation, Vault backend and one-time credential, token exchange, project and permission checks, tfvars, Init/Validate, Import, Plan/Apply, outputs, credential cleanup, WIF login, project access and UAT isolation checks, and writing the runtime Vault record.

The contracts to preserve are separation between bootstrap principal and runtime principal, consistency between the GitOps project and actual identity, one-time credential cleanup, and UAT/PROD isolation verification. It currently supports UAT/PROD/shared, not SIT.

**Current gap: the Import step has no action condition, so the `plan` path may still execute `terraform import` and mutate remote state.** The current bootstrap plan must not be described as strictly read-only. The target design moves adoption/import into a separate maintenance operation; ordinary plans only report objects pending adoption and must not automatically import, migrate-state, run refresh-only apply, or write Vault business records. The [official Terraform import documentation](https://developer.hashicorp.com/terraform/cli/commands/import) explicitly states that import adds objects to state.

Currently cleanup runs before new WIF verification and runtime record persistence, and some failures emit only warnings. The target receipt must separately record identity readiness, cloud credential revocation, Vault credential removal, and runtime metadata publication. On the normal path, verify a usable runtime identity before cleanup; on failure teardown, still independently run scheduled credential cleanup rather than extending bootstrap credential lifetime by default due to runtime verification failure. Partial completion must report failure along with the non-sensitive identifiers needed for manual recovery.

Integration point: the GCP adapter of unified `bootstrap`; provider execution for WIF/IAM/Terraform and credential lifecycle belongs to `iac_modules`, while Vault role/authorization and controlled non-secret record publication continue to hand off through the Toolkit control-plane contract. Existing control-plane state keys remain separately compatible and must not be swapped directly onto the workload key format.

### 3.3 GCP IaC Pipeline: Splitting the Full-Stack Executor

24 steps break down into 9 steps for declaration/identity/render, 2 for backend, 1 for Validate, 3 for conditional adoption, 3 for Plan/Apply/Destroy, 3 for resource verification, and 3 for inventory generation/publication/attachment.

Reusable capabilities: environment/account/project checks, manifest-derived state, WIF login, applying a saved plan, persistent host/data disk protection, VM status verification, and CMDB output. Existing `shared` and `web-saas` destroy restrictions must be preserved.

Networks, shared org policies, IAM, VMs, and disks from the full stack cannot be mechanically run once in each of the three stages. First build a unique ownership table mapping resource identity/address → stage → state, then split the adapters. State adoption, legacy backend migration, and privileged policy import move into an explicit maintenance workflow and do not occur automatically during routine `resources` apply. Backend migration parameters on the `plan` path must also be rejected or report-only, never triggering implicit migration through an Init branch.

Integration point: authentication trust is established in `bootstrap`; account-level networking/shared permissions belong in `account`; workload VMs, disks, and independent namespace resources belong in `resources`. Inventory continues to be produced by `iac_modules` rather than manually writing cloud facts back into GitOps.

### 3.4 UCloud IaC: Resource Execution and Prerequisite Resource References

15 steps: three checkout steps → state contract → account/workspace validation → Vault → credential binding → Terraform setup → manifest → render → backend → Validate/Plan → Apply/Destroy → inventory → write inventory/run record.

The existing workflow already reads UCloud credentials per environment/account and checks `UCLOUD_PROJECT_ID == account`; it also requires `UCLOUD_SECURITY_GROUP_ID` and `UCLOUD_KEY_PAIR_ID`. The corresponding credential helper only writes/checks credentials; its comment mentions that a separate bootstrap job supplies those two resource IDs, but that comment does not prove its caller, state owner, or live acceptance is complete.

Integration point: credential references and usability checks belong in `bootstrap`; shared security groups/key pairs, if managed by this target, belong in `account`; UHost and similar compute belong in `resources`. Non-sensitive resource IDs should progressively hand off via validated account receipts or declarative references instead of treating "an ID exists in the secret record" as proof of resource ownership. API keys remain in Vault and are never written to public receipts.

Currently, `apply` recomputes after `plan` instead of saving and consuming the same plan; inventory/run JSON also lacks unified parent run, owner SHA, checksum, and convergence fields. The target adapter fills in these contracts while keeping the UCloud API key mode and without fabricating OIDC capability.

### 3.5 IaC Self-check: Static Gate and Standalone CI

The current self-check does not authenticate to Vault, does not run `terraform plan`, and does not call cloud APIs. It checks registry/module-tree/manifest coverage, generates provider JSON/Markdown, and uploads a summary.

Source code gaps to fix:

- The workflow default string omits UCloud in both `dispatch` and the `prepare` fallback; empty input is also overwritten by the fallback, so it does not implement the documented "empty means full registry" behavior.
- The script uses cross-provider environment default accounts, with SIT/PROD defaulting to `primary`; the reported state project uses the script constant `STATE_PROJECT`, which does not represent the actual target parsed from the manifest.
- Some gaps such as missing manifests are marked `WARN` and may exit `0`; `aggregate` ignores corrupt JSON and has no expected-target set, so an empty report can also succeed.
- Checkouts do not pin IaC/GitOps SHAs; the summary proves neither six-cloud runtime availability nor identity/region isolation.

Integration point: extract a credential-free shared static checker and wrap it as `iac_modules/.github/actions/iac-self-check/`, reused inside `prepare` of the unified pipeline; keep `iac-self-check-matrix.yml` as standalone PR/push static CI and extend it with `dispatch`/`workflow_call` to absorb the standalone operation entry points of `gcp-iac-pipeline.yml` and `ucloud-iac.yml`. The target positioning of this file is "six-cloud matrix self-check and standalone operation entry point": `check` is the default, while explicit `plan`/`apply`/`destroy` delegate to the unified `master`, with concrete execution still handled by the IaC owner.

Routine `master.prepare` calls only the shared static checker and does not call back into this matrix workflow, avoiding a `matrix → master → matrix` cycle. Standalone coverage reports may keep `WARN`, but execution gates must fail on missing declarations, missing adapters, or account mismatches for selected targets.

Target entry point modes and jobs:

| Trigger / Operation | Path | Constraints |
| --- | --- | --- |
| PR / push | prepare → self-check → summary | Forced `check`; no Vault/cloud auth or resource writes |
| dispatch / call + check | prepare → self-check → summary | Reuses the checker with static CI; reports provider coverage |
| dispatch / call + plan/apply/destroy | prepare → execute-iac → summary | Requires `target_manifest` and pinned refs; `execute-iac` calls `master` and consumes its receipt |

This matrix entry point is planned with four jobs: `prepare`, `self-check`, `execute-iac`, and `summary`; it does not change the eight jobs in `master`. `self-check` and `execute-iac` are mutually exclusive, and `summary` verifies the selected path while recording the unselected path as `not_selected`. Operation-level approvals, forward/reverse DAGs, state protection, and provider execution all reuse `master`/owner; the matrix entry point does not duplicate that logic. The current source still has only three static jobs and has not yet implemented this extension.

Dedicated maintenance parameters from the legacy GCP pipeline such as state migration/adoption do not automatically enter this general operation entry point; they should move into the controlled maintenance module. The legacy GCP/UCloud workflow files remain only as transitional forwarders and can be retired after callers and UAT are complete; existing protection rules, environment limits, and resource verifications stay with the owner.

## 4. Target Layering and Ownership

### 4.1 Three-Repository Hard Contract

| Repository | Owned Contents | Handoff Mechanism |
| --- | --- | --- |
| gitops | Declarative config: targets, accounts, regions, components, stage dependencies, protection policies, and non-sensitive references | Manifest/config at a pinned `gitops_sha`, preserving source path and digest |
| platform-ops-toolkit | Orchestrators/pipelines, target selection, validation, runners, approvals, ordering, and final results | Passes validated GitOps config and pinned IaC version to the corresponding action |
| iac_modules | IaC target validation/self-check/execution/evidence actions, Terraform modules, renderers, provider/state/inventory execution scripts | Must consume GitOps config and the Toolkit invocation contract, returning verification results, resource facts, and receipts |

The `target-contract` received by an IaC action is a controlled derivative of GitOps configuration; it must preserve `gitops_sha`, source path, and manifest digest, and verify consistency across environment/provider/account/workspace. Toolkit inputs select the operation and target; they cannot override the target identity in the declaration and continue executing.

If the GitOps checkout, pinned SHA, applicable declaration, or required config is missing, execution must stop before any cloud/state mutation; it must not fall back to sample configs in the IaC repo, default accounts, or tfvars generated by a previous run. Generated backends, Terraform roots, tfvars, and inventories are derived artifacts of the current run and must not become a second target configuration bypassing GitOps. Legacy paths such as the current AWS bootstrap reading local environment configs from the IaC repo must first be inventoried and migrated to declarative ownership; turning them into actions does not automatically make them compliant with this contract.

### 4.2 Stage Responsibilities

| Stage | Managed Objects | Default Behavior | Excluded Contents |
| --- | --- | --- | --- |
| prepare | Targets, versions, capabilities, dependencies, static self-check | Credential-free validation and matrix generation | Cloud writes, state adoption |
| bootstrap | Federated trust, deployment identities, organization/LandingZone base controls | Ordinary callers verify existing foundation; only explicit standalone requests reconcile | Creating unready Vault/backend infrastructure needed to support its own run; apps, DB initialization |
| account | Account-level shared networks, subnets, common roles/policies, declaratively controlled access resources | Executes per account/component | Workload-exclusive roles and resources must not be doubly managed |
| resources | Namespace/workload VMs, disks, storage, LBs, etc. | Manages per declaration and outputs resource facts | SSH/Ansible, service installation, data migration, business health acceptance |
| summary | Stage receipts, target coverage, plan changes, and final status | Aggregates, verifies, fails closed | Substituting a green workflow for business acceptance |

Resources in LandingZone are assigned to `bootstrap` or `account` based on their actual role; a legacy full LandingZone executor cannot be retained while `account` manages the same VPC/IAM. Workload-exclusive identities may also belong in `resources`—what matters is a globally unique resource/state owner.

Initial Vault trust and a usable backend are prerequisite management foundations. When onboarding for the first time without runtime OIDC, use a dedicated, short-lived, reviewed bootstrap path; the pipeline must not create a circular dependency of "logging in with an identity yet to be created" or "writing the backend to a backend not yet created." Shared backends use an independent management lifecycle and cannot be targeted for destruction by ordinary resource chains.

## 5. Forward, Destroy, and Static-Check DAGs

The unified entry point defines eight jobs. The six execution stages invoke the same `iac-pipeline-multi-cloud-stages.yaml` reusable orchestration module via matrix. That file contains three jobs—`bootstrap`/`account`/`resources`—and each invocation selects one via `stage`. The three jobs run on Toolkit runners and call pinned-version `iac_modules` composite actions via step-level `uses`; execution code remains maintained by `iac_modules`, with no delivery workflows added inside `iac_modules`. `prepare` and `summary` are Toolkit control-plane jobs. The destroy branch reuses the same file and actions with `action=destroy`; three separate Terraform destroy implementations are not duplicated.

```mermaid
flowchart LR
  P[prepare] --> B[bootstrap]
  B --> A[account]
  A --> R[resources]
  R --> S[summary]
  P --> DR[destroy-resources]
  DR --> DA[destroy-account]
  DA --> DB[destroy-bootstrap]
  DB --> S
  P -. static check .-> S
```

| Job | Execution Condition | Dependencies and Artifacts |
| --- | --- | --- |
| prepare | All operations | Pinned SHAs; target and dependency sets; capability/protection validation; layered matrix; static report |
| bootstrap | `plan`/`apply` with this layer selected | Bootstrap plan/readiness or reconcile receipt |
| account | `plan`/`apply` with this layer selected | `prepare` succeeded; `bootstrap` succeeded or verified; account receipt |
| resources | `plan`/`apply` with this layer selected | All required foundational dependencies verified; plan/inventory/CMDB/receipt |
| destroy-resources | `destroy` with this layer selected | Destroy plan, target ownership, protection validation; cleanup verification receipt |
| destroy-account | `destroy` with this layer selected | Downstream cleaned up with no external references; account cleanup receipt |
| destroy-bootstrap | `destroy` with this layer selected | Account cleanup verified; only foundation objects owned by the target and permitted for deletion |
| summary | Best-effort after request completes | Directly depends on `prepare` and all six stages; decides from combined `needs` and expected receipts |

1. Only one path runs per invocation: forward, destroy, or static check; unselected paths are marked `not_selected`.
2. A `skipped` state caused by an upstream failure is `blocked` and must not be treated as disabled by the user or `not_applicable`. `resources` verifies all required `bootstrap`/`account` dependencies, fixing the current master behavior that accepts only `account` being skipped and can bypass a `baseline` failure.
3. Matrices use `fail-fast: false` to collect results. The initial version uses a stage barrier: if any required target in one layer fails, the next layer stops; it does not claim the matrix chains targets one-to-one automatically. Later iterations may group by independent dependency closure for higher concurrency.
4. If `prepare` fails, `summary` still records `needs` results; incomplete receipts cannot pass release gating. If an entire run is force-cancelled, teardown jobs are not guaranteed to execute; callers must treat cancelled runs or missing summaries as failures and schedule target state reconciliation.
5. Static `check` runs only `prepare`/`summary`, with no credentials, Init, cloud APIs, or state writes.
6. If `account`/`resources` planning on a brand-new environment depends on upstream IDs not yet created, mark it `blocked_by_unprovisioned_dependency`; do not fabricate IDs or claim a complete plan passed. After layered apply, re-plan the next layer and record the actual prerequisite receipt consumed.

### 5.1 Destroy Protection

Full destroy means the declaratively destroyable dependency closure of the selected target—not the entire cloud account. Protected/shared/external objects, standalone persistent data volumes, shared management networks, execution identities, backends, and state evidence must not be automatically deleted alongside an application stack.

Each layer first generates a destroy plan, verifies the resource set, deletes/replacements, dependency references, and environment approvals, and then executes the reviewed plan; the previous layer is only permitted after downstream cleanup and factual verification succeed. `stage_scope=resources` destroys only target resources; even `all` cannot bypass shared/protected policies. Failures, timeouts, or cancellations may leave partial mutations, so target state and receipts must be reconciled before retrying.

Normal destruction keeps management identities, locks, and backends available until final verification and evidence publication complete. Deliberately retiring management identities/backends is a separate lifecycle operation; this pipeline provides no path to unregister itself automatically as part of business stack destruction.

## 6. Unified Inputs, Outputs, and Receipts

### 6.1 Entry Points

Keep `iac-pipeline-multi-cloud-master.yaml` as the unified aggregation entry point declaring both `workflow_dispatch` and `workflow_call`. Merge `bootstrap`/`account`/`resources` orchestration into one `stages` module; AWS/GCP identity bootstrap wrappers remain in Toolkit, while IaC owner provider actions are maintained independently. Standalone resource operation entry points from `gcp-iac-pipeline.yml` and `ucloud-iac.yml` merge into `iac-self-check-matrix.yml`, which reuses `master`. The `LEGACY` marker identifies old names, duplicate implementations, or legacy execution ownership—an owner action is not marked for deletion merely because it exists standalone.

| Input | Target Rule |
| --- | --- |
| action | `check / plan / apply / destroy`; `check` is added for static validation, `plan` is default |
| environment | `sit / uat / prod / shared`; stop if the provider/stage does not support that environment, never fall back to UAT |
| target_manifest | Must reference targets/config within the pinned GitOps SHA; single target references one resource manifest, multi-target defines six fields row by row; missing declarations must not execute |
| gitops_ref, iac_ref | Resolved to pinned full SHAs; execution stages are forbidden from checking out `main` again; owner actions and module versions bind to the same `iac_sha` by default |
| stage_scope | `all / bootstrap / account / resources`; standalone runs may explicitly choose `all`, orchestrators default to `resources` |
| bootstrap_mode | `verify / reconcile`, default `verify`; `reconcile` requires explicit `bootstrap` scope and corresponding authorization |
| github_environment | Determined by controlled environment mapping; callers cannot arbitrarily select broader-privilege Environments |
| correlation_id | Root-run correlation value; provider targets are determined by declarations and cannot be overridden via this value |

Legacy parameters such as `deploy_action`, `vault_env_path`, `state_account`, and `resource_manifest` are normalized in a compatibility layer. When both old and new parameters are provided and disagree, fail instead of masking the conflict with precedence rules. Adoption, state migration, and root break-glass belong to dedicated maintenance entry points and are never implicitly enabled during ordinary deploy/upgrade operations.

### 6.2 Outputs

`workflow_call` outputs are generated uniformly by the `summary` job: `result`, `gitops_sha`, `iac_sha`, `receipt_artifact_id`, `receipt_sha256`, `inventory_artifact_id`, and `deploy_matrix`. Large matrices/inventories hand off via artifacts; only compact JSON belongs in outputs.

Each target/stage receipt records at least: `schema_version`, `correlation_id`, caller run ID/attempt, Toolkit workflow ref/SHA, target ID, environment/project/provider/account/workspace, stage/action, requested/resolved refs, owner action path and code SHA, manifest digest, state key, plan digest, change statistics, stage outcome, skip reason, verification outcome, and inventory digest. `bootstrap` adds runtime identity readiness and credential cleanup status; `destroy` adds target cleanup verification.

Different operations are distinctly marked `static_checked`, `planned`, `applied_verified`, and `destroyed_verified`, rather than uniformly labeled `deployed`. Read-only prerequisite checks use `verified_existing`, and inapplicable objects use `not_applicable`; non-executable items or missing evidence use `failed`/`blocked`.

Credentials, access tokens, sessions, raw tfstate, and unredacted Terraform output must not enter public receipts/summaries. Terraform plans may contain sensitive values, so full plans are stored only in controlled execution artifacts; public Markdown lists only redacted change counts. Credentials are loaded inside each execution job under its own permissions; passing an upstream job's token as a cross-job output is prohibited.

### 6.3 Matrices and Run Context

Each matrix branch uploads a unique receipt tied to target/stage/run-attempt; downstream reads evidence according to the dependency set from `prepare`. `summary` checks each item against the `expected-target` set and rejects empty reports, duplicate targets, corrupt JSON, reports from previous runs, or "found only successful branches."

A single output of a matrix reusable workflow must not be treated as the aggregate of all targets; GitHub documentation notes that output takes the value from the last successfully completed branch that set it. Aggregation is performed over the artifact collection, after which `summary` exports the unified outputs. ([GitHub reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows).)

### 6.4 GCP PROD Release Tag and GitOps/Doco-CD Release

This section defines the release path for PROD workloads hosted on GCP VMs and takes precedence over generic pipeline auto-trigger rules for that target. Production releases must use immutable `vMAJOR.MINOR.PATCH` release tags; `main`, `release/v*` branches, and daily/UAT tags are not accepted as production release identities.

1. Select the exact commit and artifact digest from reviewed source/artifacts that have passed required UAT acceptance. An authorized releaser creates a new `v*` tag and confirms that the tag does not already exist or already points to the same reviewed commit; published tags must never be moved, overwritten, or deleted. Record the commit and artifact digest for the tag. A tag is a release identity and does not imply deployment authorization.
2. Before creating the tag, confirm that pushing the tag will not trigger automatic PROD deployments in Selfhost, Serverless, or IaC. If existing `v*` push triggers can still mutate production, disable those deployment jobs/rules or convert them to check-only first; do not bypass this boundary using `workflow_dispatch`, reusable entry points, or `release/v*` branches.
3. An authorized operator manually aligns host prerequisites over GCloud SSH on the verified GCP project, zone, and instance—such as host baseline, Doco-CD runtime, and GitOps read configuration. Record operator identity, timestamp, project/zone/instance, approved command list, and exit results. Scope is limited to host prerequisites and the Doco-CD agent; do not directly replace app images, run Compose deployments, or mutate business data in the SSH session.
4. Commit the PROD desired state in GitOps referencing this immutable `v*` artifact and verified digest; confirm the Doco-CD PROD target points to the expected GitOps repository/ref, stack, and service set. Doco-CD is the sole convergence path for the application. Verify that the target Doco-CD has pulled this GitOps commit and that running container image digests match the declaration, then verify health per that service's acceptance contract.
5. Record the release tag/source commit, artifact digest, GitOps commit, Doco-CD target, GCP instance identity, manual SSH change ticket, convergence result, health evidence, and rollback tag. Rollbacks use a new GitOps commit pointing to a previously reviewed immutable tag/digest, converged by Doco-CD; never move an old tag.

This workflow does not invoke the unified IaC master, Selfhost/Serverless PROD deployment workflows, or other deployment pipelines. If underlying cloud resources need creation, replacement, or destruction, conduct a separate infrastructure change review; manual host alignment under this section does not authorize Terraform, state, or shared infrastructure changes. Toolkit may validate source/manifest/tag rules and evidence formats, but must not put SSH or Doco-CD execution implementations inside Toolkit workflows.

**Implementation Gate:** Current general delivery standards and `v*` push workflows still describe PROD pipeline paths and have not yet been verified or updated per this section. Allowlists, Vault roles, tag triggers, and manual change records must be updated first; prove with a no-change check that tag pushes run validation only. Until those changes are complete, do not create tags intended for PROD release.

## 7. State, Authentication, and Version Compatibility

### 7.1 State Is Not Automatically Migrated by Workflow Consolidation

Workloads retain their existing canonical keys:

```text
terraform/<environment>/<project>/<provider>/<account>/<workspace>/terraform.tfstate
terraform/<environment>/<project>/<provider>/<account>/<workspace>/terraform.tfstate.tflock
```

`workspace` is a resource state namespace, not an unconfigured Terraform CLI workspace. Newly created stages may declare separate `bootstrap-identity`, `account-network`, and similar namespaces; existing resources keep their original keys until a formal migration is completed.

The GCP bootstrap resolver currently accepts the standalone `platform-ops-toolkit/<environment>/<account>/gcp-oidc-bootstrap/terraform.tfstate` format, with special cases for shared projects. AWS PROD adoption uses the standalone `platform-ops-toolkit/prod/aws-cloud/bootstrap/identity/terraform.tfstate`. These are `LEGACY` compatibility keys; they cannot be switched directly to the workload format and initialized as an empty state.

Before splitting state, build a complete mapping of address / resource ID / old state / new state / stage, verifying unique ownership and cross-layer references. The IaC owner executes the reviewed migration under lock protection, preserving controlled backups and rollback evidence, and requires a subsequent plan with zero unexpected creates/deletes/replaces. Never use `-target` as a substitute for splitting stage/state ownership.

### 7.2 Provider Authentication and Backend Authentication Are Separate

AWS uses GitHub OIDC → STS; GCP separately uses GitHub JWT → Vault to read restricted metadata/state credentials, and GitHub OIDC → Google STS/WIF to obtain cloud runtime identity. Vault is not an automatic replacement token issuer for Google STS. Other providers use federated identity or Vault keys/tokens according to their real adapters.

Current `kv/CICD/...` and some `kv/<env>/platform/oidc/...` paths are registered as `LEGACY` consumer paths. The `kv/<scope>/<project>/<category>/.../<record>` format in the whitepaper is a target plan and is not migrated in this documentation task. Switching requires updating consumers, JWT roles/policies, rotation/rollback, and real UAT together—not just changing path strings.

Each target validates the declared identity against the actually authenticated identity: AWS account; GCP account/project; Azure tenant/subscription/client; UCloud project; Vultr/Akamai account ownership. Checking only that a secret is non-empty is insufficient. Multi-account readiness for each provider must be accepted separately; listing six clouds in the registry does not mean all six can safely run `apply`.

### 7.3 Toolkit Workflows Invoke IaC Actions

`master → stages` is a same-repo job-level reusable workflow call in Toolkit; `stages → IaC Modules` is a step-level composite action call. The former controls jobs/DAG, while the latter reuses execution steps on the same runner. ([GitHub reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows), [Composite action official docs](https://docs.github.com/en/actions/tutorials/create-actions/create-a-composite-action).)

By default, first check out `ai-workspace-infra/iac_modules@iac_sha` to the fixed path `iac_modules`, verify the actual SHA, and then invoke `./iac_modules/.github/actions/iac-bootstrap`, `iac-account`, and `iac-resources`. This ensures actions, provider adapters, and Terraform modules use the same pinned version. Alternatively, a reviewed full SHA reference such as `ai-workspace-infra/iac_modules/.github/actions/iac-bootstrap@<fixed-sha>` can be used directly; the direct-reference approach must still explicitly specify module source location, version, and repository access permissions.

The same execution job must also check out GitOps at the pinned `gitops_sha` into `gitops-root` and pass the explicit manifest/config path to the IaC action. Directly referencing a remote action fetches only execution code; it does not automatically supply deployment declarations, credentials, or targets. The action must validate the configuration source provided by the caller and must never track GitOps `main` on its own to pick targets.

`uses` paths/refs must not contain dynamic expressions. If `iac_ref` needs to be selected per request, use "pinned SHA checkout + fixed local action path" rather than concatenating `@${{ inputs.iac_ref }}`. Nested owner actions use the same checked-out repo path, and scripts locate files via `github.action_path` or an explicitly validated `iac-root` instead of assuming the runner's current directory is the IaC repository. ([GitHub workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).)

Runners, Environment approvals, permissions, concurrency, and failure teardown are declared on Toolkit `stages` jobs; composite actions do not hold these job-level controls. Root callers provide the necessary `contents`/`id-token`/evidence read permissions, and nested workflows do not escalate privileges. The actual OIDC/JWT workflow identity remains the Toolkit execution workflow—sourcing an IaC action from another repository does not change `job_workflow_ref` into the IaC workflow. Vault/cloud trust verifies Toolkit workflow ref/SHA, repository, subject, audience, ref, and Environment; the receipt separately records the IaC action SHA.

All three `stages` jobs share the same controlled template: check out pinned source → call the corresponding IaC stage action → `always` call the IaC cleanup/receipt action → upload evidence. A failing action keeps the job failed; cleanup, verification, and evidence failures are reported separately, and `continue-on-error` is never used to turn mutating operations green. Force-cancellation can interrupt teardown, so actual target state must still be reconciled.

The three IaC stage actions share an input contract: `action`, `provider`, `target-contract-file`, `iac-root`, `gitops-root`, `gitops-sha`, `manifest-path`, `manifest-digest`, `correlation-id`, and `receipt-path`; `stage` is explicit from the action entry point. Outputs are `receipt-path`, `plan-digest`, `inventory-path`, and stage verification status; credentials are never public action outputs. Schema, GitOps config source, target identity, source SHA, and operation capability are validated both before invocation and inside the owner. Toolkit only forwards validated contracts and paths; provider/Terraform commands remain inside IaC owner actions/scripts.

Each job checks out and authenticates independently and must not rely on another job's local files or `GITHUB_ENV`. Concurrency locks are bound by Toolkit to target/state, avoiding self-blocking when parent and reusable child share the same exclusive group; state-mutating jobs do not enable `cancel-in-progress`, and Terraform backend locking stays enabled.

## 8. Selfhost / Serverless Caller Integration

### 8.1 Selfhost

Currently `provision` simultaneously handles routing, authentication, Terraform, resource verification, inventory, and deploy matrix construction, exposing outputs such as `resource_file/state_key/terraform_workspace/account/hosts_*` downstream.

Target chain: `resolve-targets → unified IaC → verify-receipt / normalize-inventory → Playbooks deploy → application acceptance`. Target resolution keeps profile, concrete account, namespace, pinned refs, and operation choice; cloud execution moves out of `provision` into the IaC owner, and the consumer layer only verifies receipts and builds the business deployment matrix. A transitional compatibility action maps existing outputs to avoid changing every downstream job at once.

| Selfhost Operation | IaC Behavior |
| --- | --- |
| plan | Resource `plan` for selected targets; does not deploy applications |
| infra | `apply` for explicit scope; initial full onboarding may authorize `all` |
| deploy / deploy+init / deploy+migrate | If original routing declares `run_infrastructure`, calls `resources` apply; otherwise verifies existing resources without creating new state |
| migrate / native-* / existing-host | Preserves existing boundaries; does not implicitly create or destroy cloud resources because of the unified entry point |
| destroy | Calls explicit destroy scope after handing off business cleanup gates; defaults to `resources` without expanding to shared account foundations |

Database initialization authorization for `deploy+init` is unrelated to IaC `bootstrap`. `existing-host`/ULightHost continues through the `existing` adapter; never convert them into Terraform targets merely for matrix output convenience.

### 8.2 Serverless

Currently `preflight` pins the GitOps topology revision, followed by existing Cloud Run/Cloudflare application, schema/data, and domain operations. The `cloud_provider` input is described as the associated hybrid-environment cloud; its options and dispatch validation omit UCloud, and it does not mean Cloud Run runs on the selected provider.

Target flow: after `preflight`, resolve the actual IaC target manifest, invoke unified IaC, verify the receipt, and then proceed to application jobs that depend on infrastructure. Ordinary deployments default to `resources`; schema/data-only operations do not trigger cloud resource mutations. If an environment forbids `destroy` (currently PROD), the caller must preserve that restriction rather than bypassing it because the generic pipeline supports `destroy`.

When adding UCloud input/validation, preserve the "associated cloud" semantics; let the manifest determine actual providers and resources instead of reusing one `cloud_provider` field to cover all serverless infrastructure. The existing pinned-SHA Cloudflare DNS owner invocation keeps its independent stage and responsibility so the same domain is not published again inside unified `resources`. Service releases, initialization, and data migrations do not count as IaC acceptance.

### 8.3 Consistency Between Both Entry Points

Standalone `dispatch` and `workflow_call` produce identical execution plans, state identities, and receipts for the same target/refs/action/scope. A caller output reporting `success` is insufficient to pass gating: it must match the current run/attempt, manifest/refs, targets, and inventory digest. On invocation failure, cancellation, or missing evidence, downstream jobs depending on infrastructure deployment stop.

## 9. Naming Standards, Module Layout, and High Reuse

### 9.1 Stable DAG and Module Division

The eight main job IDs are fixed as `prepare/bootstrap/account/resources/destroy-resources/destroy-account/destroy-bootstrap/summary`. Inside the unified `stages` module, three job IDs are fixed: `bootstrap/account/resources`; provider/component matrices are managed by the Toolkit pipeline, and IaC actions select adapter code from explicit inputs. These child jobs do not change the eight job definitions of the main DAG and must not be miscounted as eight total execution jobs.

The core execution invocation has three layers: `Toolkit master workflow → Toolkit stages workflow → IaC Modules stage action`. Selfhost/Serverless call `master`; the consolidated standalone matrix entry point uses the same core via `iac-self-check-matrix.yml → master`. AWS/GCP OIDC bootstrap retains dedicated Toolkit identity entry points and calls the same owner action; provider adapters are maintained independently in `iac_modules`. Static checks reuse the shared checker; `master` does not call the matrix entry point.

The internal interface of `stages` is `stage=bootstrap|account|resources`, `action=plan|apply|destroy`, and standard target/refs/correlation parameters. Each invocation runs only the selected job, marking the other two `not_selected`. No fixed `bootstrap → account → resources` `needs` chain is created inside `stages`; stage ordering and prerequisite validation are managed uniformly by `master` so standalone `resources` invocations are not blocked by skipped unselected jobs.

| Master Job | Invoked File | stage | action |
| --- | --- | --- | --- |
| bootstrap | `iac-pipeline-multi-cloud-stages.yaml` | bootstrap | plan / apply |
| account | same as above | account | plan / apply |
| resources | same as above | resources | plan / apply |
| destroy-resources | same as above | resources | destroy |
| destroy-account | same as above | account | destroy |
| destroy-bootstrap | same as above | bootstrap | destroy |

`master` validates `stage`/`action` capability and dependencies in `prepare`, and `summary` verifies against expected receipts that the selected job actually completed; invalid input or all three jobs skipped cannot succeed. Running a single layer standalone still goes through `master`'s `workflow_dispatch` with `stage_scope`, preserving `prepare`, approvals, and `summary`.

### 9.2 Naming Rules

| Object | Standard | Examples and Boundaries |
| --- | --- | --- |
| Aggregation entry point | `iac-pipeline-multi-cloud-master.yaml` | Keeps existing filename; workflow name is `Multi-cloud IaC Pipeline` |
| Layered orchestration module | `iac-pipeline-multi-cloud-stages.yaml` | Same file contains `bootstrap`/`account`/`resources` jobs; `stage` picks the job, `action` picks the operation |
| IaC layered action | `.github/actions/iac-<stage>/action.yml` | `iac-bootstrap`/`account`/`resources`; validated `provider` input selects independent adapter code |
| Provider owner action | `.github/actions/iac-<provider>-<stage>/action.yml` | `iac-gcp-cloud-bootstrap`, `iac-ucloud-resources`; create separate actions only for genuine differences, never empty shells |
| Dedicated maintenance action | `.github/actions/iac-maintenance/action.yml` | Explicit `operation`/`provider`; controlled Toolkit wrapper holds approvals, action runs adoption/state migration/recovery |
| Matrix self-check & standalone op entry | `iac-self-check-matrix.yml` | Keeps user-specified filename; workflow name is `Multi-cloud IaC Matrix`; `check` default, explicit resource ops call `master` |
| IaC validation & evidence actions | `iac-targets / iac-self-check / iac-receipt-verify / iac-summary` | All located in `iac_modules/.github/actions`; Toolkit calls them and retains final gating rules |
| IaC owner actions | `iac-terraform-lifecycle / iac-receipt / auth-<provider>` | Shared lifecycle and evidence; provider auth differences remain independent without a single giant all-cloud action |
| Run name and artifacts | `<provider> / <stage> / <action> / <target-id>` | Artifacts also bind `run-attempt`; never overwrite matrix siblings with one fixed name |

New workflows use `.yaml` uniformly; existing `.yml` files evolve incrementally via compatibility wrappers rather than breaking callers solely for extension consistency. `account`/`resources` matrices are an implementation strategy, not lifecycle names, so the unified `stages` module name drops `matrix`; original filenames may remain as compatibility entry points. Within `bootstrap`, use component names when distinguishing identity vs. LandingZone so the two names are not treated as two separate resource owners.

### 9.3 Proposed Layout

The files below are proposed additions or refactor targets and do not represent implementations currently available for use:

```text
platform-ops-toolkit/
  .github/workflows/iac-pipeline-multi-cloud-master.yaml   # dispatch + call; 8 jobs
  .github/workflows/iac-pipeline-multi-cloud-stages.yaml   # bootstrap/account/resources three jobs
  .github/workflows/iac-self-check-matrix.yml             # static CI + provider standalone ops; calls master
  .github/workflows/aws-oidc-bootstrap.yml                # compatibility wrapper preserving original name; no duplicate execution
  .github/workflows/gcp-oidc-bootstrap.yml                # compatibility wrapper preserving original name

iac_modules/
  .github/actions/iac-targets/action.yml                 # GitOps target contract, capability, and matrix validation
  .github/actions/iac-self-check/action.yml              # credential-free IaC static self-check
  .github/actions/iac-receipt-verify/action.yml           # exact target/version/run evidence verification
  .github/actions/iac-summary/action.yml                 # IaC result aggregation and redacted summary
  .github/actions/iac-bootstrap/action.yml               # six-cloud bootstrap execution/adapter entry point
  .github/actions/iac-account/action.yml                 # six-cloud account execution/adapter entry point
  .github/actions/iac-resources/action.yml               # six-cloud resources execution/adapter entry point
  .github/actions/iac-aws-cloud-bootstrap/action.yml      # AWS identity-specific implementation
  .github/actions/iac-gcp-cloud-bootstrap/action.yml      # GCP WIF/IAM-specific implementation
  .github/actions/iac-<provider>-<stage>/action.yml       # other genuine provider/stage differences
  .github/actions/iac-maintenance/action.yml             # controlled maintenance, not run during deploy
  .github/actions/iac-terraform-lifecycle/action.yml      # shared Init/Validate/Plan/Apply/Destroy
  .github/actions/iac-receipt/action.yml                  # shared execution evidence output
  .github/actions/iac-cleanup/action.yml                  # cleanup of credentials and temporary runtime material
  .github/actions/auth-<provider>/action.yml              # independent provider auth implementation
  scripts/pipeline/...                                  # provider/stage execution implementations
  terraform-hcl-standard/...                             # Terraform modules and renderers
```

Before adding a new action, search existing capabilities and reuse the same contract instead of creating duplicate implementations. IaC-specific `action.yml` files, target/config validation, self-checks, evidence tools, execution scripts, renderers, and Terraform modules all belong to `iac_modules`; Toolkit does not keep a second copy of IaC actions. Toolkit owns all delivery workflows, runners, approvals, and orchestration, and applies final release gating rules inside workflows. IaC summary/verify actions return verification outcomes; they do not authorize new targets, approve changes, or alter stage ordering on Toolkit's behalf. `iac_modules` actions expose no `workflow_dispatch`/`workflow_call`, spawn no extra jobs, and do not hold standalone pipelines.

Every IaC action/script in the layout above depends on GitOps config and the invocation context supplied by Toolkit; the layout does not imply that checking out `iac_modules` alone allows standalone `plan`/`apply`/`destroy`. Repo maintainers can validate modules and contracts, but environment resource execution must traverse the full declaration, identity, approval, and evidence chain.

The current Toolkit `AGENTS.md` describes handoff/reuse in terms of pinned-SHA owner workflows and Toolkit control-plane composites; during implementation it should be updated per this design to support pinned-SHA IaC owner actions and document where IaC-specific validation/evidence actions live, so scanners and contract tests verify repository ownership and invocation evidence. This adjustment stems from the explicit architectural requirement of this pass; general orchestrators remain in Toolkit.

### 9.4 Reuse Rules

1. Forward and reverse jobs call the same `stages` file, reusing its three jobs via `stage`/`action`; the module explicitly verifies operation capability and protection policies, while the main DAG manages ordering.
2. The six clouds share schema, target/state validation, plan execution contract, receipt, and inventory handoffs; provider differences in authentication, renderers, resource verification, and protection remain independent.
3. Standalone GCP/UCloud resource operations invoke `master` from the matrix entry point and flow through the same owner; no second copy of Terraform/cloud API implementation is retained. Separate authorizations for OIDC recovery and maintenance remain isolated.
4. The `self-check`, `targets`, `summary`, and `receipt-verify` actions in `iac_modules` are reused across `master.prepare`/`summary`, the matrix entry point, and callers, pinned to the same `iac_sha`. `master` does not depend on the matrix workflow, avoiding invocation cycles.
5. Do not pre-generate eighteen empty provider-stage modules. Implement real owners based on capability; `not_applicable` is expressed via reviewed capability declarations and the unified receipt mechanism, while `unsupported` must block the selected operation.

### 9.5 Evolution Mapping of Existing Entry Points

| Existing Entry Point | Consolidation Target | Evolution / Retirement Gate |
| --- | --- | --- |
| master | Sole general entry point; add `call`, forward/reverse DAG, `summary` | Six-cloud capabilities and caller contracts pass |
| landingzone / account / resources (3 files) | Merge into the three jobs of the unified `stages` file; retain original names as compatibility wrappers | No duplicate state owners; all old callers migrated; disable unused duplicate triggers after UAT |
| AWS/GCP OIDC bootstrap | Toolkit standalone/call wrapper + IaC bootstrap/maintenance actions | Complete evidence for runtime trust, identity isolation, cleanup, and adoption; standalone entry points may remain long-term |
| gcp-iac / ucloud-iac | Merge standalone entry points into `iac-self-check-matrix`; move execution to IaC provider actions | Old callers migrated; protection and inventory/receipt contracts pass; retire old wrappers after UAT |
| akamai-cloud-iac | Keep transitional Toolkit wrapper reusing IaC Akamai action and shared lifecycle | Original protection logic preserved; does not expand current GCP/UCloud merge scope |
| self-check | Shared static checker + PR/push CI + dispatch/call resource operation entry point | Four-job branch verification, six-cloud coverage, pinned refs, negative tests for missing reports; static path never enters execution branch |

## 10. Implementation Sequence and Acceptance

| Phase | Work | Exit Criteria |
| --- | --- | --- |
| P0 Contracts | Hard GitOps config dependency, target schema, stage capability, unique resource ownership, state mapping, receipt and permission claims | Stops on missing declarations; per-item six-cloud capability table; no implicit renaming of existing state; original protection policies traceable |
| P1 Self-check | Add UCloud, remove cross-cloud default accounts, strict execution gates and report completeness | Six-cloud positive cases plus negative cases for missing declaration, corrupt report, and account mismatch pass |
| P2 Owner | IaC target/self-check/evidence and stage/provider/maintenance actions; shared lifecycle; migrate auth and cloud execution; explicit read-only plan | Unified IaC action ownership and pinned-SHA handoff, saved-plan execution, protection/locks, isolated adoption, and receipt contract pass |
| P3 Unified Entry | Toolkit eight-job main DAG, three-job `stages` module and owner action calls, dispatch/call, skip reason, summary | Toolkit approvals/permissions/runners effective; forward/destroy/static paths and failure propagation pass |
| P4 Callers | Selfhost compatibility outputs; Serverless target integration and UCloud validation; merge standalone GCP/UCloud into matrix entry | Does not alter business operation authorization; different entry points yield identical target contracts; no matrix/master call cycle |
| P5 UAT | Verify concrete environment/account/workspace per provider | Pinned owner/caller SHAs, plan, execution and result receipts; live cloud/state/inventory reconciliation |
| P6 Cleanup | Disable unused duplicate triggers, remove legacy execution copies; retain useful standalone wrappers | All consumers migrated and rollback window closed; static scanners must not substitute for UAT |

Required acceptance cases:

1. For each of the six clouds, perform target selection, account identity binding, and isolated state `plan`; block before any resource operation if GitOps config is missing, SHA/digest mismatches, or inputs attempt to override target identity; unready Azure/other adapters are properly blocked—presence in the registry must not substitute for readiness.
2. Static `check` performs zero auth/cloud API/state writes; `plan` performs zero imports, backend migrations, or business metadata writes. When initial foundations are unready, accurately report `blocked` instead of fabricating a complete plan.
3. `resources`-only validates existing `bootstrap`/`account`; missing, stale, or mismatched prerequisite evidence blocks; `not_applicable` carries a capability contract and reason.
4. `bootstrap`/`account` failures, single-target matrix failures, or upstream cancellations are never masked by downstream `skipped`; missing, corrupt, duplicate, or stale reports must fail `summary`.
5. Forward `apply` consumes the reviewed saved plan; stop on unauthorized deletion or replacement of persistent hosts/data volumes.
6. Destruction runs in reverse order with per-layer verification; external references and shared/protected identities/networks/backends block deletion; after failure, reconcile target state before retrying.
7. Controlled AWS recovery never enables root break-glass by default; UAT never consumes PROD adoption; GCP runtime usability and cleanup gather separate evidence, and UAT/PROD isolation is verified via actual permissions.
8. Prerequisite UCloud security groups/key pairs have explicit owner/refs; provider credentials and state credentials are separated, checking more than non-empty keys.
9. `master` standalone, matrix standalone entry, Selfhost, and Serverless produce identical refs/state/receipts for identical target inputs; matrix PR/push/`check` never enters execution branches; no matrix/master call cycle; `existing`, `native`, and schema/data-only operations never implicitly run IaC.
10. Application acceptance for both callers completes independently; an IaC run returning `success` does not automatically qualify for production promotion. PROD continues to follow immutable releases, verified UAT evidence, and protected approval boundaries.

## 11. Pinned Source Code Links and Official Semantics

All source code links in this section are pinned to the revision audited in this pass; `main` links are not used as evidence of this pass's logic.

| Source | Link |
| --- | --- |
| Master | [iac-pipeline-multi-cloud-master.yaml](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/workflows/iac-pipeline-multi-cloud-master.yaml) |
| Baseline | [iac-pipeline-multi-cloud-landingzone-baseline.yaml](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/workflows/iac-pipeline-multi-cloud-landingzone-baseline.yaml) |
| Account | [iac-pipeline-multi-cloud-account-matrix.yaml](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/workflows/iac-pipeline-multi-cloud-account-matrix.yaml) |
| Resources | [iac-pipeline-multi-cloud-resources-matrix.yaml](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/workflows/iac-pipeline-multi-cloud-resources-matrix.yaml) |
| AWS bootstrap | [aws-oidc-bootstrap.yml](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/workflows/aws-oidc-bootstrap.yml) |
| GCP bootstrap | [gcp-oidc-bootstrap.yml](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/workflows/gcp-oidc-bootstrap.yml) |
| GCP resource pipeline | [gcp-iac-pipeline.yml](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/workflows/gcp-iac-pipeline.yml) |
| UCloud | [ucloud-iac.yml](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/workflows/ucloud-iac.yml) |
| Self-check workflow / implementation | [iac-self-check-matrix.yml](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/workflows/iac-self-check-matrix.yml) · [platform-ops_iac-self-check.py](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/scripts/platform-ops/observe/platform-ops_iac-self-check.py) |
| Provider registry | [iac_provider_registry.json](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/config/iac_provider_registry.json) |
| Account contract | [multi-cloud-account-contract.md](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/docs/iac/multi-cloud-account-contract.md) |
| Bootstrap scripts | [scripts/cloud/bootstrap](https://github.com/ai-workspace-infra/platform-ops-toolkit/tree/854d125534a3e53d79f6e0cab997654876cc421b/scripts/cloud/bootstrap) |
| Selfhost caller | [selfhost-orchestrator.yml](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/workflows/selfhost-orchestrator.yml) |
| Serverless caller | [serverless-orchestrator.yml](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/.github/workflows/serverless-orchestrator.yml) |
| Toolkit ownership | [AGENTS.md](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/854d125534a3e53d79f6e0cab997654876cc421b/AGENTS.md) |
| IaC state / ownership | [unified-iac-state-contract.md](https://github.com/ai-workspace-infra/iac_modules/blob/dedb5598046393172460667a65219081b60c4920/docs/howto/unified-iac-state-contract.md) · [AGENTS.md](https://github.com/ai-workspace-infra/iac_modules/blob/dedb5598046393172460667a65219081b60c4920/AGENTS.md) |

Official documentation verification date: 2026-10-07: [Reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows), [Composite actions](https://docs.github.com/en/actions/tutorials/create-actions/create-a-composite-action), [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [Terraform import](https://developer.hashicorp.com/terraform/cli/commands/import). These references verify invocation and state semantics and cannot substitute for runtime acceptance of specific provider adapters.
