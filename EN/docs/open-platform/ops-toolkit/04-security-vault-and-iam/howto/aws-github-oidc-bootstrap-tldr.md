---
title: "AWS GitHub OIDC Initial Bootstrap TL;DR"
description: "When repairing AWS GitHub OIDC for the first time, you must distinguish GitOps declarations from temporary AWS control-plane credentials."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
---

# AWS GitHub OIDC Initial Bootstrap TL;DR

## Conclusion

When repairing AWS GitHub OIDC for the first time, you must distinguish GitOps declarations from temporary AWS control-plane credentials:

- GitOps manages non-sensitive AWS account IDs, regions, Role ARNs, OIDC audiences, and GitHub `sub` claims;
- Vault issues short-lived AWS credentials for the bootstrap job;
- AWS root Access Keys must never be stored long-term in Vault KV, GitHub Secrets, or repositories.

The current production OIDC declaration lives in GitOps at:

```text
resources/svc.plus/prod/aws/github-actions-oidc.json
```

This file is the shared configuration source for both `iac_modules` and `platform-ops-toolkit`. It allows:

```text
repo:ai-workspace-infra/platform-ops-toolkit:ref:refs/heads/main
repo:ai-workspace-infra/platform-ops-toolkit:ref:refs/tags/v*
repo:ai-workspace-infra/platform-ops-toolkit:environment:production
```

## Vault: Existing Production KV

Keep the existing infrastructure credentials path:

```text
kv/data/CICD/prod
```

The existing required fields at this path are:

```text
VULTR_API_KEY
TF_STATE_ENDPOINT
TF_STATE_BUCKET
TF_STATE_ACCESS_KEY
TF_STATE_SECRET_KEY
TF_STATE_REGION
SSH_PRIVATE_DEPLOY_KEY_B64
```

`TF_STATE_*` fields are strictly for the Terraform state backend; they are not AWS IAM management credentials and cannot be used to fix the trust policy of `GithubAction_IAC_Deploy_Role`.

## Vault: Current Initial Bootstrap Paths

KV initialization uses the repository's canonical helper; it writes only short-lived bootstrap credentials and does not trigger AWS OIDC Role creation or Terraform apply:

```bash
export AWS_ENVIRONMENT=uat # or prod
export AWS_ACCESS_KEY_ID='短期控制面凭据'
export AWS_SECRET_ACCESS_KEY='短期控制面凭据'
export AWS_SESSION_TOKEN='可选的 STS 会话令牌'
scripts/cloud/bootstrap/aws/bootstrap_aws_auth_kv.sh --write
scripts/cloud/bootstrap/aws/bootstrap_aws_auth_kv.sh --check
```

After writing and confirming the bootstrap workflow is stable, immediately revoke or allow those AWS credentials to expire. The legacy `.github/scripts/aws/` compatibility wrappers have been removed; invoke `scripts/cloud/bootstrap/aws/` directly.

Two production KV v2 paths have been created:

```text
kv/data/CICD/prod/aws-bootstrap
kv/data/CICD/prod/iac_state
```

Their responsibilities must remain separate:

| Path | Purpose | Allowed Fields |
| --- | --- | --- |
| `aws-bootstrap` | One-time AWS control-plane identity | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, optional `AWS_SESSION_TOKEN` |
| `iac_state` | Terraform state backend | `TF_STATE_ENDPOINT`, `TF_STATE_BUCKET`, `TF_STATE_ACCESS_KEY`, `TF_STATE_SECRET_KEY`, `TF_STATE_REGION` |

`iac_state` does not contain the existing Terraform identity state or bootstrap YAML. Therefore, initial OIDC recovery cannot assume a full Terraform identity apply can run safely from an empty state; the recovery pipeline only updates the IAM trust policy generated from the GitOps declaration. Subsequent routine Terraform applies perform drift checks against the existing state.

The initial OIDC recovery pipeline reads only `aws-bootstrap` and not `iac_state`; the latter continues to be consumed by existing IaC/state workflows under least privilege. Neither path may be widened to the general PROD role, UAT role, or ordinary application deployment workflows.

## Vault: Target State

Use the Vault AWS Secrets Engine to issue short-lived credentials instead of KV:

```text
aws/config/root                         # 仅 Vault 管理员配置；流水线不可读取
aws/roles/iac-bootstrap-prod            # 动态 AWS 凭据角色
aws/creds/iac-bootstrap-prod            # bootstrap 作业读取的短期凭据
auth/jwt/role/github-actions-iac-bootstrap-prod
```

The JWT role must bind to GitHub Actions JWT claims, restricted at minimum to:

```yaml
repository: ai-workspace-infra/platform-ops-toolkit
ref: refs/heads/main
audience: vault
```

Dynamic credentials should grant only the AWS IAM permissions required to complete this repair:

```text
iam:GetRole
iam:UpdateAssumeRolePolicy
iam:GetOpenIDConnectProvider
iam:ListOpenIDConnectProviders
iam:CreateOpenIDConnectProvider
iam:AddClientIDToOpenIDConnectProvider
iam:CreateRole
iam:ListAttachedRolePolicies
iam:AttachRolePolicy
```

Never use the AWS root user as a routine pipeline identity. Only for initial recovery with Production environment approval is it permissible to write an MFA-protected, explicitly short-lived break-glass root session to `aws-bootstrap`; that credential may be used only for a single `plan`/`apply` and must be immediately revoked or allowed to expire afterward.

> **Scope Warning**: A root-account session itself cannot be narrowed by an IAM policy. The Action can restrict its usage only through the Vault JWT role's workflow binding, Production approval, explicit `allow_root_break_glass=true` confirmation, an ultra-short session lifetime, and CloudTrail auditing. At runtime it prints a root-principal warning and the fixed API scope of this Action.

The current Action's automated AWS write scope is strictly limited to: creating the GitHub OIDC Provider, ensuring its `sts.amazonaws.com` audience is present, creating the **single designated** `GithubAction_IAC_Deploy_Role`, attaching the existing IaC default AWS managed policy `arn:aws:iam::aws:policy/AdministratorAccess` to that Role, and updating that Role's GitOps trust policy. It does not create custom/inline IAM policies, any other IAM roles, S3 buckets, or S3 state roles. `AdministratorAccess` is a high-privilege production grant: it is restricted to this fixed Role, requires Production environment approval, and must be reviewed with `plan` before running `apply`.

After `apply` successfully creates/updates the AWS resources, it uses the newly created GitHub OIDC Role to read `iac_state`, imports only those three fixed resources into `platform-ops-toolkit/prod/aws-cloud/bootstrap/identity/terraform.tfstate`, and runs `terraform plan -target` to verify zero drift. The import step never runs `terraform apply` or `terraform destroy`. That state key, production bootstrap YAML, and GitOps references are managed by `iac_modules`.

## One-Time Bootstrap Procedure

1. Write the approved short-lived AWS break-glass credentials to `kv/data/CICD/prod/aws-bootstrap`.
2. Run `AWS OIDC Bootstrap Recovery` with `action=plan`. It computes the required changes from the GitOps declaration: creating the missing `token.actions.githubusercontent.com` Provider, adding the `sts.amazonaws.com` audience, creating the missing `GithubAction_IAC_Deploy_Role`, attaching the IaC default `AdministratorAccess`, and updating the Role's trust policy.
3. After reviewing the plan output to confirm it touches only the OIDC Provider, target Role, fixed AWS managed policy, and trust policy, select `action=apply`; if the caller is a root-principal break-glass session, also set `allow_root_break_glass=true`.
4. `apply` automatically imports the Provider, Role, and its `AdministratorAccess` attachment into the single Terraform `bootstrap/identity` state and runs the target drift check; if drift is detected, the Action fails without running Terraform apply.
5. Re-run Selfhost Orchestrator with a new production release tag and verify `AssumeRoleWithWebIdentity` succeeds.
6. End the break-glass session, delete/revoke the temporary root session in `aws-bootstrap`, and preserve Vault/AWS CloudTrail audit records.

## Not Recommended, Short-Term Rescue Option

The currently created KV paths serve as a controlled interim bridge until the Vault AWS Secrets Engine is set up:

```text
kv/data/CICD/prod/aws-bootstrap
kv/data/CICD/prod/iac_state
```

Allowed fields in `aws-bootstrap` are strictly limited to:

```text
AWS_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY
AWS_SESSION_TOKEN             # 可选；使用 STS/IAM Identity Center 临时凭据时必须提供
```

`iac_state` stores only existing infrastructure and Terraform state backend credentials and must not mix in AWS control-plane credentials.

Both paths are granted solely to the bootstrap JWT role with ultra-short TTLs or change windows, and the control-plane credentials in `aws-bootstrap` must be deleted immediately after apply auditing completes. The long-term goal remains replacing them with Vault dynamic AWS credentials.

Before enabling automatic state adoption for the first time, a Vault administrator must run `scripts/create_vault_service_repo_roles.sh` once from merged `main` so the dedicated bootstrap JWT role gains read-only access to `kv/data/CICD/prod/iac_state`. That permission is bound solely to `aws-oidc-bootstrap.yml` on `main` and is not granted to routine production deployment workflows.

## Acceptance Criteria

- GitOps `github-actions-oidc.json` is merged and contains no secrets;
- Bootstrap plan/apply only creates the GitHub OIDC Provider, fills in its audience, creates the target Role, attaches the fixed `AdministratorAccess`, and updates the target Role trust policy;
- The Provider, Role, and policy attachment are automatically imported into Terraform state, and target Terraform plan shows zero drift;
- The AWS Role trust policy contains the three production subjects for `main`, `v*`, and the fixed `production` environment;
- Release pipelines can obtain OIDC credentials;
- No long-lived root Access Key exists in KV, GitHub Secrets, logs, or repositories; the one-time short-lived break-glass session has been revoked or expired after bootstrap.
