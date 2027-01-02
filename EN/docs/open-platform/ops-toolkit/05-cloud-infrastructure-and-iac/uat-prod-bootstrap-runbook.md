---
title: Akamai Cloud/Linode UAT and PROD Bootstrap Runbook
description: This document is the operational entry point for UAT/PROD. Sensitive values are read only from local environment variables or a Vault admin session and must never be written to GitOps, GitHub Actions inputs, documentation, Terraform files, or logs.
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - gitops
  - runbook
---

# Akamai Cloud/Linode UAT and PROD Bootstrap Runbook

This document is the operational entry point for UAT/PROD. Sensitive values are read only from local environment variables or a Vault admin session and must never be written to GitOps, GitHub Actions inputs, documentation, Terraform files, or logs.

## Target Matrix

| Environment | Terraform / Akamai Cloud | Existing / Ulighthost |
|---|---|---|
| UAT | JP, US, SG | TW |
| PROD | JP, US, SG | PH, TW |

Akamai Terraform provisions 3 `g6-standard-1` nodes per environment:

```text
JP  -> jp-tyo-3
US  -> us-lax
SG  -> sg-sin-2
```

Taiwan and the Philippines enter only the external inventory / Ansible Agent Proxy matrix; Terraform never creates, destroys, or applies them.

The legacy AWS JP node retains the `tky-proxy.svc.plus` entry point; it does not conflict with the new `jp-xconnect.svc.plus`.

## Daily Snapshot / Agent Proxy Routing

After `Daily Main Snapshot` completes the application snapshot, it dispatches `selfhost-orchestrator.yml` according to the matrix below:

| Environment | Cloud Agent Proxy leg | Existing Agent Proxy leg |
|---|---|---|
| UAT | `akamai-cloud`, JP/US/SG, reads Akamai state | `ulighthost`, TW |
| PROD | Existing `aws-cloud` nodes + `akamai-cloud` JP/US/SG | `ulighthost`, PH, TW |

The PROD AWS leg uses the existing AWS state with `include_external_agent_proxy=false`, so it does not redeploy PH/TW on the AWS leg; the Akamai leg uses `include_external_agent_proxy=true`, so it continues deploying the PH/TW existing nodes declared in GitOps. AWS SPOT is not part of this default matrix and is not created by Daily Snapshot. The Akamai leg uses its state solely for `init`, `validate`, `inventory`, and Ansible deployment, pinned to:

```text
terraform/<env>/svc.plus/akamai-cloud/<account>/xconnect/terraform.tfstate
```

The daily snapshot script waits for the corresponding selfhost workflows to finish; AWS and Akamai use distinct workflow concurrency groups so the two PROD legs never cancel or overwrite each other.

## 1. Initialize UAT/PROD KV and OIDC Roles

Use a Vault admin session with write permissions to the target KV paths and management permissions for JWT roles/policies. Do not use any old token that has appeared in chat, logs, or screenshots.

```bash
export VAULT_ADDR='https://vault.svc.plus'
export VAULT_TOKEN='<新的 Vault 管理员 Token>'
export LINODE_TOKEN='<Akamai Cloud/Linode Personal Access Token>'
export AKAMAI_ACCOUNT_UAT='<真实账户名或ID>'
export AKAMAI_ACCOUNT_PROD='<真实账户名或ID>'

export TF_STATE_ENDPOINT='<S3-compatible endpoint>'
export TF_STATE_BUCKET='<state bucket>'
export TF_STATE_ACCESS_KEY='<state access key>'
export TF_STATE_SECRET_KEY='<state secret key>'
export TF_STATE_REGION='<state region>'

bash docs/akamai-cloud/init-vault-kv.sh --apply --env all
bash docs/akamai-cloud/init-vault-kv.sh --check --env all
```

## 2. Repair a Missing PROD Role

If the workflow fails with:

```text
role "github-actions-platform-ops-toolkit-prod-akamai-oidc-bootstrap-<account>" could not be found
```

Re-create only the PROD OIDC Role/Policy:

```bash
export VAULT_ADDR='https://vault.svc.plus'
export VAULT_TOKEN='<新的 Vault 管理员 Token>'
export AKAMAI_ACCOUNT_PROD='<真实账户名或ID>'

bash scripts/cloud/bootstrap/Akamai-Cloud/bootstrap_akamai_oidc_roles.sh --apply --env prod
```

Verify the Role and both PROD KV paths:

```bash
vault read auth/jwt/role/github-actions-platform-ops-toolkit-prod-akamai-oidc-bootstrap-<account>
vault kv get -mount=kv CICD/prod/akamai-cloud/<account>
vault kv get -mount=kv CICD/prod/iac_state
```

The provider KV must contain `LINODE_TOKEN`; the state KV must contain:

```text
TF_STATE_ENDPOINT
TF_STATE_BUCKET
TF_STATE_ACCESS_KEY
TF_STATE_SECRET_KEY
TF_STATE_REGION
```

## 3. Run the UAT Workflow

Run UAT `apply` first, sourcing declarations from GitOps `main`:

```bash
gh workflow run akamai-cloud-iac.yml \
  --repo ai-workspace-infra/platform-ops-toolkit --ref main \
  -f deploy_action=apply -f vault_env_path=uat \
  -f project=svc.plus -f account='<真实账户名或ID>' \
  -f workspace=xconnect \
  -f resource_manifest=resources/svc.plus/uat/akamai/xconnect.yaml \
  -f gitops_repo_name=ai-workspace-infra/gitops -f gitops_repo_ref=main -f iac_ref=main
```

Success criteria: Linode `/v4/profile` check passes, Terraform `plan`/`apply` succeeds, and the CMDB output contains the three nodes `jpn-tky`, `us-ca`, and `sg`.

## 4. Run the PROD Workflow

Only after confirming the PROD Role, PROD provider KV, and PROD state KV all exist, run:

```bash
gh workflow run akamai-cloud-iac.yml \
  --repo ai-workspace-infra/platform-ops-toolkit --ref main \
  -f deploy_action=apply -f vault_env_path=prod \
  -f project=svc.plus -f account='<真实账户名或ID>' \
  -f workspace=xconnect \
  -f resource_manifest=resources/svc.plus/prod/akamai/xconnect.yaml \
  -f gitops_repo_name=ai-workspace-infra/gitops -f gitops_repo_ref=main -f iac_ref=main
```

The PROD state key must be:

```text
terraform/prod/svc.plus/akamai-cloud/<account>/xconnect/terraform.tfstate
```

## 5. Verification and Security Checks

- UAT can read only `kv/data/CICD/uat/...`; PROD can read only `kv/data/CICD/prod/...`;
- Each Akamai environment creates only the three nodes JP, US, and SG;
- TW/PH are managed via external inventory / Ansible and generate no Terraform state;
- State keys follow the five-level `environment/project/cloud/account/workspace` hierarchy;
- Tokens, state secrets, and Vault tokens never appear in logs or artifacts;
- The legacy AWS JP `tky-proxy.svc.plus` CNAME remains intact.

Do not run Terraform `apply`, `destroy`, or automated provisioning against `ulighthost` resources.
