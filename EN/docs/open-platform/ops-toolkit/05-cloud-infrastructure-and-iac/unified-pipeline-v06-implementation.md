---
title: "Multi-Cloud IaC Pipeline v0.6 Implementation and Verification"
description: "The design document was merged via knowledge PR #130. This change implements the contracts, owner actions, unified orchestration, and caller integrations; live Vault/cloud/state UAT has not yet been performed, and legacy execution copies have not been removed."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - multi-cloud
  - gitops
---

# Multi-Cloud IaC Pipeline v0.6 Implementation and Verification

The design document was merged via `knowledge` PR #130. This change implements the contracts, owner actions, unified orchestration, and caller integrations; live Vault/cloud/state UAT has not yet been performed, and legacy execution copies have not been removed.

## Entry Points

`iac-pipeline-multi-cloud-master.yaml` supports both dispatch and call with eight fixed jobs: `prepare`, `bootstrap`, `account`, `resources`, `destroy-resources`, `destroy-account`, `destroy-bootstrap`, and `summary`. Forward order is `bootstrap → account → resources`; destroy order is `resources → account → bootstrap`. Failure or cancellation of any selected stage must block progression; unselected paths record `not_selected`.

`iac-pipeline-multi-cloud-stages.yaml` has only three reusable jobs (`bootstrap`, `account`, `resources`) with no fixed internal `needs`. The master assigns stage/action to each of the six execution slots and passes pinned GitOps/IaC SHAs, the contract digest, and prerequisite evidence. Per-stage runners and protected environments belong to Toolkit; IaC-specific actions are invoked locally from the same pinned IaC checkout. Both the namespace identity digest and the Terraform backend lock prevent concurrent state writes.

`iac-self-check-matrix.yml` has four jobs: `prepare`, `self-check`, `execute-iac`, and `summary`. It is the sole entry point for IaC PR/push static events, covering `main`, `release/**`, `terraform-hcl-standard/**`, and all `iac-*` workflow changes; `check` only reports six-cloud coverage statically without logging into Vault. Explicit `plan`/`apply`/`destroy` calls `master`, and `master` never calls the matrix entry point. The terminal `summary` verifies the current run's report/receipt and never masks failures behind `skipped`.

Runs require `environment` and the GitOps `target_manifest`. `stage_scope` defaults to `resources`; all three layers require explicit `all`; `bootstrap_mode` defaults to `verify`, and `reconcile` requires explicit `bootstrap`/`all`. GitOps/IaC revisions may be supplied, but the entry point resolves them once and pins full SHAs; all subsequent authentication, modules, and evidence use those two SHAs.

Legacy baseline/account/resources names remain strictly as compatibility wrappers with only `workflow_dispatch`/`workflow_call`; they no longer listen to PR/push individually or invoke static gates redundantly. Standalone GCP/UCloud/Akamai resource entry points forward to the matrix; original AWS/GCP OIDC names retain identity-recovery authorization. Legacy parameters only validate identity or map targets and cannot override GitOps; component selection, implicit adoption, state migration, and cross-cloud default accounts no longer authorize deployments.

## First Batch of Cleanup and Retained Items

After switching to the unified owner/caller model, `terraform-command`, `setup-iac-env`, legacy `platform-ops_iac-self-check.py`, and `cmdb-ssh-login.sh` inside Toolkit — which had no active callers, recovery duties, or UAT gates — were deleted. Static self-checks are provided by `.github/actions/iac-self-check` from the pinned IaC owner ref; stage execution continues to be owned by pinned IaC actions, leaving no Terraform or SSH implementation inside Toolkit.

Toolkit's `scripts/cloud/bootstrap/aws/reconcile_github_oidc_trust.sh` and `adopt_github_oidc_terraform_state.sh` are temporarily retained and marked for retirement. Pinned IaC owner SHA `be8456282f7495e098170e0894e742605a94dae6` already provides replacement invocations via the `iac-aws-cloud-bootstrap` and `iac-maintenance` actions respectively, but the replacement scripts are not byte-equivalent copies: owner `reconcile` adds temporary session credential restrictions, and owner `adoption` drops the three Terraform target limits. Before deletion, behavioral equivalence or explicit acceptance of differences must be confirmed item by item, exact caller convergence must be completed, and a UAT receipt plus convergence result must be recorded for the same environment/account/state; layout tests and static references alone do not constitute retirement evidence.

## Callers and Safeguards

Selfhost runs as `resolve-targets → master resources → provision receipt/inventory verification → existing Playbooks`. Existing-host/native/data operations are preserved; non-manual events do not initiate resource or application changes. After sanitizing the new owner inventory, the existing flat CMDB, `inventory.ini`, and deployment matrix are restored; application credential preparation continues using the original Vault authorization. If GitOps lacks a unique reviewed target, execution is explicitly blocked.

Serverless resolves the actual target from `topology.spec.iac.target_manifest`, allowing application deployment to proceed only after resource receipt verification succeeds. `cloud_provider` adds `ucloud`, still denoting the associated cloud rather than authorizing runtime migration. Current declarations only verify shared GCP network/Artifact Registry; Cloud Run and Cloudflare DNS/application owners keep their original boundaries, and schema/data-only runs do not automatically invoke IaC.

Destroy is permitted only for states authorized by declaration, exclusively owned by a single target, and free of external references; shared identity/network/backend/persistent volumes cannot be deleted via the resource pipeline. Current GitOps Akamai targets retain only existing state, and destroy is not yet enabled. GCP identity state retains its legacy key and is not co-managed with workload/account state.

Vault role source adds the exact reusable stages `job_workflow_ref`, carrying over only the existing `main`/`release`/`tag` ref scope of that role while keeping all other claims and policies unchanged. Before go-live, these role sources must be applied in a controlled manner; a Git commit does not prove they are active in live Vault.

## Capabilities and Release Gates

All six clouds use unified contracts and independent authentication; Azure renderer, unsplit standalone account states, and resources lacking real GitOps targets/auth/state are explicitly `unsupported`/`blocked`. There is no default target that allows deploy simply by existing in a registry. Static success, verifying existing shared resources, actual Terraform apply, and application acceptance are distinct pieces of evidence.

Owner and GitOps PRs should merge first, followed by the Toolkit PR pinning their references. Preserve immutable owner/caller SHAs and verify `plan`, cloud identity, unchanged state names, failure propagation, cleanup, inventory, and application consumption in UAT for each concrete environment/account/workspace. PROD continues passing through existing protected environments and immutable release boundaries. Until this evidence is complete, do not delete legacy source code or claim six-cloud runtime acceptance is finished.

Offline verification covered owner failure contracts and actions dependency/script parsing, Toolkit DAG/caller regressions, `actionlint`, workflow gate/reference/repo-ownership scans, and private-directory rendering/fmt for six existing Akamai manifests. No Terraform `init`/`plan`/`apply`/`destroy` or cloud/Vault writes were executed.
