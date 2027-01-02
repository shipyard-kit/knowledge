---
title: Unified Multi-Cloud IaC State Verification Cases
description: This document is the post-merge acceptance checklist for iac_modules and platform-ops-toolkit. Tests are split into two layers — "code contract tests requiring no cloud account" and "integration tests requiring Vault, object storage, and cloud accounts"
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - multi-cloud
  - gitops
---

# Unified Multi-Cloud IaC State Verification Cases

This document is the post-merge acceptance checklist for `iac_modules` and `platform-ops-toolkit`.
Tests are split into two layers: "code contract tests requiring no cloud account" and "integration
tests requiring Vault, object storage, and cloud accounts."

## Common Prerequisites

Confirm that all Terraform state parameters come exclusively from environment-scoped Vault KV:

```text
kv/data/CICD/<env>/iac_state
```

Required fields:

```text
TF_STATE_ENDPOINT
TF_STATE_BUCKET
TF_STATE_ACCESS_KEY
TF_STATE_SECRET_KEY
TF_STATE_REGION
```

Unified state key:

```text
terraform/<env>/<project>/<cloud>/<account>/<workspace>/terraform.tfstate
```

Never write real tokens, Access Keys, or Secret Keys into command lines, GitHub Variables, GitOps
YAML, tfvars, plan artifacts, or test logs.

## Automated Contract Cases

Run from the root of `platform-ops-toolkit`:

```bash
python3 scripts/tests/test_iac_state_contract.py
bash ../iac_modules/scripts/pipeline/tests/action_runner_iac_dispatch_test.sh
bash scripts/tests/control_plane/xconnect_cloud_lab_vault_role_contract_test.sh
```

Acceptance results:

| Case | What Is Verified | Expected |
| --- | --- | --- |
| TC-01 | Registry contains AWS/GCP/Azure/Vultr/Akamai/UCloud/Ulighthost | 7 providers, accurately classified |
| TC-02 | Terraform providers generate a five-level state key | Includes env/project/cloud/account/workspace |
| TC-03 | `akamai-cloud` routes to `linode/linode` | Reads `LINODE_TOKEN`, not Cloudflare token |
| TC-04 | ULightHost adapter | `provisioner=existing`, no Terraform tree/state |
| TC-04a | UCloud UHost adapter | `provisioner=terraform`, tree is `ucloud`, generates five-level state key |
| TC-05 | Existing inventory redaction | Tokens/passwords/private keys never appear in JSON |
| TC-06 | GCP/AWS/Vultr/Akamai workflows | `TF_STATE_*` read only from `<env>/iac_state` |
| TC-07 | Backend lock | Backend declaration includes `use_lockfile=true` |
| TC-08 | Workflow gating | Runs automatically on PRs; failure blocks the verification gate |

## Terraform Local Verification

Run from the root of `iac_modules` using fixtures without connecting to live cloud accounts:

```bash
python3 -m unittest terraform-hcl-standard/akamai-cloud/tests/test_generate.py
terraform -chdir=terraform-hcl-standard/akamai-cloud/envs/uat fmt -check -recursive
terraform -chdir=terraform-hcl-standard/akamai-cloud/envs/uat init -backend=false
terraform -chdir=terraform-hcl-standard/akamai-cloud/envs/uat validate
```

Repeat `fmt -check`, `init -backend=false`, and `validate` for GCP/AWS/Azure/Vultr root modules.
`init -backend=false` only validates configuration; it does not access the state bucket or create
cloud resources.

## Vault Policy Isolation Verification

Run using a read-only policy auditor identity:

```bash
export VAULT_ADDR=https://vault.svc.plus
./scripts/vault/vault_layout_verify.py
```

Expected:

- `sit` can read only `kv/data/CICD/sit`, `kv/data/CICD/sit/iac_state`, and corresponding `ucloud/*`;
- `uat` can read only `kv/data/CICD/uat`, `kv/data/CICD/uat/iac_state`, and corresponding `ucloud/*`;
- `prod` can read only `kv/data/CICD/prod`, `kv/data/CICD/prod/iac_state`, and corresponding `ucloud/*`;
- No cross-environment state paths, `kv/data/CICD/*` wildcards, or write permissions exist.

If `403` is returned, the live role does not yet carry the newly added policy from the repository;
this is not a reason to fall back to the legacy `kv/data/CICD/<env>` state fields. Deploy the
policy first, then re-run verification.

## Akamai Cloud/Linode Integration Verification

Manually run `Akamai Cloud IaC` in GitHub Actions, starting with `plan`:

1. `vault_env_path=uat`, `project=svc.plus`, `account=<real Akamai account name or ID>`,
   `workspace=ai-workspace`.
2. Confirm the Vault role binds repository, `job_workflow_ref`, ref, and environment.
3. Confirm the workflow successfully calls `/v4/profile` and logs only verification success without printing the token.
4. Confirm initialization uses:

   ```text
   terraform/uat/svc.plus/akamai-cloud/<account>/ai-workspace/terraform.tfstate
   ```

5. Confirm plan artifacts, logs, and GitHub Actions summaries do not contain `LINODE_TOKEN` or
   `TF_STATE_SECRET_KEY`.
6. Once the UAT plan shows no unexpected drift, run `apply` under GitHub Environment approval.

When configuring Akamai accounts for the first time, run as a Vault administrator:

```bash
export VAULT_ADDR=https://vault.svc.plus
export VAULT_TOKEN='hvs.***'
export AKAMAI_ACCOUNT_UAT='<concrete-uat-account>'
export AKAMAI_ACCOUNT_PROD='<concrete-prod-account>'
bash scripts/cloud/bootstrap/Akamai-Cloud/bootstrap_akamai_oidc_roles.sh --apply --env all
export LINODE_TOKEN='...'
bash scripts/cloud/bootstrap/Akamai-Cloud/bootstrap_akamai_cloud_kv.sh --apply --env all
```

`LINODE_TOKEN` is written only to `kv/CICD/<env>/akamai-cloud/<account>`; S3-compatible state
parameters are written separately to `kv/CICD/<env>/iac_state`. `primary`, `default`, and `main`
are rejected by the script.

## S3-Compatible Lockfile Concurrency Verification

Using a test-environment state key, launch two identical plan/apply jobs:

1. Job A starts a Terraform operation on the five-level key and holds the state lock;
2. Job B starts with the exact same key;
3. Job B must wait or fail with a state lock conflict—it must not overwrite Job A;
4. After Job A finishes, verify `.tflock` is released and inspect state bucket versioning.

Never inject faults against production resources; use only an empty test workspace or a designated
UAT resource group.

## ULightHost Existing Provider Verification

Run:

```bash
python3 scripts/iac/resolve_iac_contract.py \
  --environment uat --project svc.plus --provider ulighthost \
  --account primary --workspace platform
```

Expected: `provisioner=existing`, empty `terraform_tree`, and empty `state_key`. Next, run the
external inventory workflow and confirm it produces only:

```text
inventory/uat/svc.plus/ulighthost/primary/platform.json
runs/uat/svc.plus/ulighthost/primary/platform/<run-id>.json
```

Logs must not show Terraform `init`, `plan`, `apply`, or `destroy`.

UCloud UHost uses the Terraform workflow and canonical state key:

```text
terraform/uat/svc.plus/ucloud/<project-id>/platform/terraform.tfstate
```

Its provider credentials come from `kv/data/CICD/uat/ucloud/<project-id>`; it must not be sent to
the external inventory workflow.

## Migration Acceptance

Every legacy state migration must preserve the old object version and record:

```text
old key -> canonical key
```

After migration, execute in order:

```bash
terraform init -migrate-state
terraform validate
terraform plan
```

Terraform plan should show `0 to add, 0 to change, 0 to destroy`. Only after sustained stability
is verified should you clean up old backend configurations or legacy state objects.
