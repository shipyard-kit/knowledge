---
title: GCP OIDC Bootstrap Verification Test Cases
description: "This runbook verifies the full chain: GitOps declaration -> Vault bootstrap JWT role -> short-lived GCP OAuth token -> Terraform creates WIF -> GitHub Actions JWT + Google STS/WIF -> GCP IaC."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
---

# GCP OIDC Bootstrap Verification Test Cases

This runbook verifies the full chain: GitOps declaration → Vault bootstrap JWT role → short-lived GCP OAuth token → Terraform creates WIF → GitHub Actions JWT + Google STS/WIF → GCP IaC.

All commands should be executed from the `platform-ops-toolkit` repository root. None of the commands print secrets; do not copy `GCP_ACCESS_TOKEN`, Vault tokens, or state access keys into logs, Issues, or chat.

## Test Prerequisites

Confirm that `main` is synced across all three repositories and prepare:

```bash
export GCP_ACCOUNT_ID=xworktech
export GCP_ENVIRONMENT=uat
export GCP_PROJECT_ID=xwork-open-platform-uat
export GITOPS_REPO=ai-workspace-infra/gitops
```

Minimal Vault KV v2 records:

```text
kv/CICD/uat/gcp-bootstrap/xworktech
  GCP_ACCESS_TOKEN
  GCP_PROJECT_ID

kv/CICD/uat/iac_state
  TF_STATE_ENDPOINT
  TF_STATE_BUCKET
  TF_STATE_ACCESS_KEY
  TF_STATE_SECRET_KEY
  TF_STATE_REGION
```

After bootstrap `apply` succeeds, the runtime identity record must exist:

```text
kv/uat/platform/oidc/xworktech
  gcp_workload_identity_provider
  gcp_oidc_audience
  deploy_service_account
  project_id
```

## Test Case Matrix

| ID | Test Case | Verification Method | Pass Criteria |
| --- | --- | --- | --- |
| TC-01 | Static contract | Run contract test | Outputs `PASS` |
| TC-02 | Input boundaries | Pass invalid environment/action/manifest | Fails before Terraform |
| TC-03 | Vault isolation | Inspect role, policy, and KV paths | UAT cannot read PROD, and vice versa |
| TC-04 | Bootstrap plan | Workflow `action=plan` | Runs preflight/plan only; no apply |
| TC-05 | Bootstrap permission preflight | Run plan with missing GCP IAM permissions | Clearly lists missing permissions; does not modify GCP |
| TC-06 | Bootstrap apply | UAT `action=apply` | Creates WIF/SA and writes runtime KV |
| TC-07 | GCP runtime OIDC | GCP IaC `deploy_action=plan` | Authenticates via Vault JWT + Google STS; does not read bootstrap token |
| TC-08 | GCP resource apply | UAT `deploy_action=apply` | Creates/updates UAT resources using the WIF SA |
| TC-09 | State isolation | Inspect init key | environment/project/cloud/account/workspace are all present |
| TC-10 | AWS regression | Inspect AWS files and existing workflows | No diff in AWS bootstrap/IaC; existing tests pass |

## TC-01: Static Contract and Terraform Checks

```bash
python3 -m unittest scripts/tests/test_iac_state_contract.py

git -C ../oidc-iac-WC diff --name-only origin/main...HEAD \
  | grep -E '^terraform-hcl-standard/aws-cloud/' && exit 1 || true
```

Expected: contract tests and Python tests pass; the `iac_modules` change set contains no modifications under `terraform-hcl-standard/aws-cloud/`.

## TC-02: Input and Declaration Boundaries

Normal UAT run:

```bash
gh workflow run gcp-oidc-bootstrap.yml --ref main \
  -f environment=uat -f action=plan
```

Normal GCP IaC run:

```bash
gh workflow run gcp-iac-pipeline.yml --ref main \
  -f deploy_action=plan \
  -f vault_env_path=uat \
  -f gcp_account_id=xworktech \
  -f gcp_resource_manifest=resources/xworktech.com/uat/gcp/open-platform-uat.yaml \
  -f gitops_repo_name=https://github.com/ai-workspace-infra/gitops.git \
  -f gitops_repo_ref=main
```

Negative check using a temporary workflow dispatch:

```bash
gh workflow run gcp-iac-pipeline.yml --ref main \
  -f deploy_action=plan -f vault_env_path=uat \
  -f gcp_account_id=xworktech \
  -f gcp_resource_manifest=resources/xworktech.com/prod/gcp/open-platform-prod.yaml
```

Expected: when manifest environment and `vault_env_path` mismatch, the workflow fails before Terraform runs; `gcp_resource_manifest` must not bypass validation via `..`, absolute paths, or paths outside `resources/<namespace>/<env>/gcp/`.

## TC-03: Vault Role, Policy, and KV Isolation

```bash
for env in uat prod; do
  role="github-actions-platform-ops-toolkit-${env}-gcp-oidc-xworktech"
  vault read -format=json "auth/jwt/role/${role}" | \
    jq -e --arg role "${role}" \
      '.data.token_type == "batch" and .data.token_ttl == 1200 and \
       (.data.token_policies | index($role) != null)' >/dev/null
  vault policy read "${role}" | grep -Fq "kv/data/${env}/platform/oidc/xworktech"
  vault policy read "${role}" | grep -Fq 'kv/data/CICD'
done
```

Cannot read the other environment:

```bash
vault read -format=json auth/jwt/role/github-actions-platform-ops-toolkit-uat-gcp-oidc-xworktech \
  | jq -e '.data.bound_claims.ref | index("refs/tags/v*") == null' >/dev/null
```

## TC-04/TC-05: Bootstrap Plan and Permission Preflight

```bash
gh workflow run gcp-oidc-bootstrap.yml --ref main \
  -f environment=uat -f action=plan
run_id="$(gh run list --workflow gcp-oidc-bootstrap.yml --limit 1 --json databaseId \
  --jq '.[0].databaseId')"
gh run watch "${run_id}" --exit-status
```

Expected:

- Vault reads `CICD/uat/gcp-bootstrap/xworktech` successfully;
- `testIamPermissions` checks only Service Account, project IAM, and Service Usage permissions on the project resource, proceeding to Terraform only after the check succeeds;
- Workload Identity Pool/Provider creation permissions are IAM API resource operations and cannot be authoritatively pre-checked on the project resource against a non-existent pool; they are validated by Terraform `apply` calling the IAM API;
- no `terraform apply` runs during the `plan` stage;
- when project-level permissions are insufficient, missing permissions such as `iam.serviceAccounts.create` and `resourcemanager.projects.setIamPolicy` are listed and the job fails;
- no GCP resources are created or modified when permission preflight fails.

## TC-06: Bootstrap Apply and Runtime KV

After confirming an external admin has granted the required permissions to the bootstrap principal:

```bash
gh workflow run gcp-oidc-bootstrap.yml --ref main \
  -f environment=uat -f action=apply
run_id="$(gh run list --workflow gcp-oidc-bootstrap.yml --limit 1 --json databaseId \
  --jq '.[0].databaseId')"
gh run watch "${run_id}" --exit-status

vault kv get -mount=kv -format=json uat/platform/oidc/xworktech | \
  jq -e '.data.data | \
    has("gcp_workload_identity_provider") and \
    has("gcp_oidc_audience") and \
    has("deploy_service_account") and \
    .project_id == "xwork-open-platform-uat"' >/dev/null
echo "UAT runtime OIDC record: OK"
```

Expected: the WIF provider and deploy Service Account from Terraform outputs match the runtime KV record; no JSON private key appears in KV.

## TC-07/TC-08: Run GCP IaC with Runtime OIDC

Plan first, then apply:

```bash
gh workflow run gcp-iac-pipeline.yml --ref main \
  -f deploy_action=plan -f vault_env_path=uat \
  -f gcp_account_id=xworktech
plan_run="$(gh run list --workflow gcp-iac-pipeline.yml --limit 1 --json databaseId \
  --jq '.[0].databaseId')"
gh run watch "${plan_run}" --exit-status

gh workflow run gcp-iac-pipeline.yml --ref main \
  -f deploy_action=apply -f vault_env_path=uat \
  -f gcp_account_id=xworktech
apply_run="$(gh run list --workflow gcp-iac-pipeline.yml --limit 1 --json databaseId \
  --jq '.[0].databaseId')"
gh run watch "${apply_run}" --exit-status
```

Expected logs include Google WIF/STS authentication and target project verification; the runtime workflow does not read `GCP_ACCESS_TOKEN` from `CICD/uat/gcp-bootstrap/xworktech`, does not generate `credentials.json`, and can execute:

```text
gcloud projects describe xwork-open-platform-uat
```

## TC-09: Terraform State Isolation

UAT and PROD must use distinct canonical keys:

```text
platform-ops-toolkit/uat/xworktech/gcp-oidc-bootstrap/terraform.tfstate
platform-ops-toolkit/prod/xworktech/gcp-oidc-bootstrap/terraform.tfstate
terraform/uat/xwork-open-platform-uat/gcp-cloud/xworktech/platform/terraform.tfstate
terraform/prod/xwork-open-platform-prod/gcp-cloud/xworktech/platform/terraform.tfstate
terraform/uat/xwork-open-platform-uat/gcp-cloud/xworktech/spot-validation-uat/terraform.tfstate
```

Verify that the workflow uses the `environment/project/cloud/account/workspace` hierarchy and enables `use_path_style=true` and `use_lockfile=true`. GCS backends and shared workspaces must not be used.

## TC-10: PROD and AWS Regression

PROD permits only release branches/tags and must hit a GitHub protected Environment:

```bash
# Use an approved release/v* branch or v* tag; PROD role rejects main.
: "${PROD_REF:?set PROD_REF to an approved release/v* branch or v* tag}"
gh workflow run gcp-iac-pipeline.yml --ref "${PROD_REF}" \
  -f deploy_action=apply -f vault_env_path=prod \
  -f gcp_account_id=xworktech
```

Expected: the workflow waits for approval in the `prod` Environment and does not run Terraform `apply` prior to approval.

At minimum, run the following AWS regression check:

```bash
if git diff --quiet origin/main...HEAD -- \
  .github/workflows/aws-oidc-bootstrap.yml \
  terraform-hcl-standard/aws-cloud; then
  echo "AWS bootstrap/IAC unchanged"
else
  echo "AWS bootstrap/IAC changed unexpectedly" >&2
  exit 1
fi
# Provider and host readiness checks are owned by the pinned IaC/Playbooks
# workflows; this repository does not run business or infrastructure checks.
```

AWS bootstrap/IaC must not be altered by GCP changes. If real AWS chain verification is needed, use the existing AWS OIDC workflow and its own test cases; never reuse GCP tokens or Vault roles for AWS.

## 2026-09-22 Real UAT E2E Evidence

- Bootstrap apply: [run 35686936941](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/35686936941) successfully created the WIF Pool, GitHub provider, `github-actions-uat` Service Account, and IAM bindings, and passed the smoke test using the new WIF identity.
- The bootstrap credential was immediately revoked and its Vault version history destroyed; `kv/CICD/uat/gcp-bootstrap/xworktech` retains only `GCP_PROJECT_ID=xwork-open-platform-uat`.
- Runtime KV `kv/uat/platform/oidc/xworktech` contains only `gcp_workload_identity_provider`, `gcp_oidc_audience`, `deploy_service_account`, and `project_id`, with no token, JSON key, or private key.
- Runtime Spot apply: [run 35690778118](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/35690778118) ran end-to-end using GitHub OIDC → Vault JWT role → Google WIF; instance `oidc-spot-validation-uat` was created in `asia-east1-a` and verified as `SPOT`.
- The Spot module sets `max_run_duration=3600` and `instance_termination_action=DELETE`, ensuring the validation instance runs for at most one hour; its dedicated state workspace is `spot-validation-uat`.

This live execution uncovered and resolved three issues that static tests had missed:

1. Bootstrap had not enabled `cloudresourcemanager.googleapis.com`, preventing the new WIF identity from running the project smoke test (iac_modules #326).
2. The Vault runtime role misspelled `gcp-iac-pipeline.yml` as `.yaml`, causing the JWT `job_workflow_ref` claim to be rejected (platform-ops-toolkit #892).
3. The Spot module combined `provisioning_model=SPOT` with `preemptible=false`; it has been updated to consistent Spot scheduling with a native one-hour lifetime (iac_modules #327, platform-ops-toolkit #893).

## Troubleshooting

- Vault 404: verify the KV v2 mount, `CICD/<env>/...` path, and `/data/` path in the policy.
- GCP 403: do not self-grant permissions inside the workflow; have an external GCP admin grant permissions to the bootstrap principal, then re-run TC-04.
- Missing runtime KV: bootstrap `apply` has not succeeded yet; complete TC-06 first.
- State initialization failure: inspect only the five fields under `CICD/<env>/iac_state`; do not treat a GCP OAuth token as state credentials.
- PROD did not wait for approval: verify the job's `environment.name` is `prod` and check the repository's protected Environment rules.
