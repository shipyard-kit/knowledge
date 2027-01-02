---
title: GCP OIDC Bootstrap How-To Guide
description: This guide explains how to prepare the minimal GCP authentication information required by gcp-oidc-bootstrap, store it in Vault KV v2, and run Terraform bootstrap verification. Paths are isolated by environment and GCP account identifier to prevent multiple GCP accounts in the same environment from overwriting each other.
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
---

# GCP OIDC Bootstrap How-To Guide

This guide explains how to prepare the minimal GCP authentication information required by `gcp-oidc-bootstrap`, store it in Vault KV v2, and run Terraform bootstrap verification. Paths are isolated by environment and GCP account identifier to prevent multiple GCP accounts in the same environment from overwriting each other.

## 0. Bootstrap Pre-Checks

First confirm that your local machine has both a Vault write session and GCP ADC. The check commands do not print any secrets:

```bash
if vault token lookup >/dev/null 2>&1; then
  echo "VAULT_SESSION=available"
else
  echo "VAULT_SESSION=unavailable"
fi

if gcloud auth application-default print-access-token >/dev/null 2>&1; then
  echo "GCP_ADC_TOKEN=available"
else
  echo "GCP_ADC_TOKEN=unavailable"
fi
```

If the Vault session is unavailable, complete admin login locally first; keep the admin token only in your local environment:

```bash
export VAULT_ADDR=https://vault.svc.plus
vault login
export VAULT_TOKEN='<管理员token>'
```

If GCP ADC is unavailable, run:

```bash
export VAULT_ADDR='https://vault.svc.plus'
gcloud auth application-default login
```

Do not initialize KV with an empty token or placeholder value; otherwise Terraform bootstrap will fail during the read stage.

## 1. Obtain the GCP Project ID

The project IDs are finalized as follows:

```yaml
UAT:  xwork-open-platform-uat
PROD: xwork-open-platform-prod
```

## 2. Obtain a Short-Lived `GCP_ACCESS_TOKEN`

Use GCP ADC to generate a short-lived OAuth access token (recommended):

```bash
gcloud auth application-default login
gcloud auth application-default print-access-token
```

If using a dedicated bootstrap Service Account, use impersonation:

```bash
gcloud auth application-default print-access-token \
  --impersonate-service-account=<bootstrap-service-account-email>
```

This GCP principal must have permissions to create Workload Identity Pools/Providers, create Service Accounts, modify project and Service Account IAM policies, and enable required APIs. Do not generate or store long-lived Service Account JSON private keys.

## 3. Write to Vault KV v2

First authenticate with a Vault admin session that has write permissions. The script supports either an explicit `VAULT_TOKEN` or reusing the CLI session saved by `vault login`:

```bash
export VAULT_ADDR=https://vault.svc.plus
export VAULT_TOKEN='<管理员token>'
```

Alternatively, omit `VAULT_TOKEN` and run:

```bash
export VAULT_ADDR=https://vault.svc.plus
vault login
```

In this mode, the script uses the Vault CLI session to read and write KV without placing the admin token in an environment variable.

Never commit `VAULT_TOKEN` or `GCP_ACCESS_TOKEN` to Git or send them in chat.

The account identifier uses `spec.gcp_account_id` from the GitOps declaration. Human-readable account names or email-style strings (such as `platform@xworktech.com`) are allowed, but path separators such as `/` are forbidden. The current account is `xworktech`, so the UAT/PROD input paths are:

```text
kv/CICD/uat/gcp-bootstrap/xworktech
kv/CICD/prod/gcp-bootstrap/xworktech
```

For accounts other than `xworktech`, the initialization script requires explicitly passing the matching `GCP_EXPECTED_PROJECT_ID`; without a project mapping, the script refuses to write in order to avoid writing to the wrong Vault path across accounts or environments. For example:

```bash
GCP_ENVIRONMENT=uat \
GCP_ACCOUNT_ID=platform@xworktech.com \
GCP_PROJECT_ID=xwork-open-platform-uat \
GCP_EXPECTED_PROJECT_ID=xwork-open-platform-uat \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh
```

### Writing via Shell Script

Use the repository script to uniformly validate the environment, account identifier, and project ID, and write through the KV v2 HTTP API. The script prefers `GCP_ACCESS_TOKEN`; when unset, it automatically invokes ADC to obtain a short-lived token:

`open-platform-shared` is the logical account used by Vault/GitHub Actions, and its actual GCP `project_id` is `open-platform-shared-510113`. Refresh your local ADC login first so the script can acquire a short-lived token; if ADC fails, the script stops instead of writing empty fields to Vault.

```bash
gcloud auth application-default login
GCP_ENVIRONMENT=shared \
GCP_ACCOUNT_ID=open-platform-shared \
GCP_PROJECT_ID=open-platform-shared-510113 \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh

GCP_BOOTSTRAP_ACTION=check \
GCP_ENVIRONMENT=shared \
GCP_ACCOUNT_ID=open-platform-shared \
GCP_PROJECT_ID=open-platform-shared-510113 \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh
```

```bash
export VAULT_ADDR=https://vault.svc.plus
export VAULT_TOKEN='<管理员token>'

GCP_ENVIRONMENT=uat \
GCP_ACCOUNT_ID=xworktech \
GCP_PROJECT_ID=xwork-open-platform-uat \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh

GCP_ENVIRONMENT=prod \
GCP_ACCOUNT_ID=xworktech \
GCP_PROJECT_ID=xwork-open-platform-prod \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh
```

If the token was already generated by an external controlled process, pass it explicitly so it is not recorded in script arguments or Git:

```bash
GCP_ACCESS_TOKEN="$(gcloud auth application-default print-access-token)" \
GCP_ENVIRONMENT=uat \
GCP_ACCOUNT_ID=xworktech \
GCP_PROJECT_ID=xwork-open-platform-uat \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh
```

### One-Time Admin SA Key (`--auth-json`)

During initialization, a one-time Service Account key can also be used instead of a short-lived token (per Epic #804 "Credential Layering Convention"). Run locally by a project Owner; the script will:

1. Check `iam.disableServiceAccountKeyCreation`; if enforced by the organization default, it fails immediately and prints the temporary project-level exception and restore commands.
2. Create or re-enable `gcp-bootstrap-<env>` Service Account, granting only `roles/iam.workloadIdentityPoolAdmin`, `roles/iam.serviceAccountAdmin`, `roles/resourcemanager.projectIamAdmin`, and `roles/serviceusage.serviceUsageAdmin` (never Owner/Editor).
3. Generate the key in a temporary directory under `umask 077`, validate `type/project_id/client_email`, write it to Vault, and immediately delete the local file.
4. Retain only one bootstrap credential format in Vault: `GCP_AUTH_JSON`, `GCP_PROJECT_ID`, `GCP_BOOTSTRAP_SERVICE_ACCOUNT`, and `GCP_AUTH_KEY_ID` (any existing `GCP_ACCESS_TOKEN` is replaced).

```bash
export VAULT_ADDR=https://vault.svc.plus   # 且已 vault login 或设置 VAULT_TOKEN
gcloud config set account <项目 Owner>

GCP_ENVIRONMENT=uat GCP_ACCOUNT_ID=xworktech GCP_PROJECT_ID=xwork-open-platform-uat \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh --auth-json

# 不暴露内容地检查
GCP_BOOTSTRAP_ACTION=check GCP_ENVIRONMENT=uat GCP_ACCOUNT_ID=xworktech \
GCP_PROJECT_ID=xwork-open-platform-uat bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh --auth-json
```

After writing, trigger the **GCP OIDC Bootstrap** workflow normally (`environment=uat`, `action=apply`). The workflow automatically detects that Vault holds `GCP_AUTH_JSON`, exchanges it in memory for a short-lived access token (`google-github-actions/auth@v2`, `create_credentials_file: false`, never written to disk), uses that token to create the WIF Pool/Provider/deploy SA, and—**after `apply` succeeds and before running subsequent verification steps**—automatically revokes that bootstrap credential within the same job: deleting the key, disabling `gcp-bootstrap-<env>`, explicitly revoking the exchanged access token, destroying all historical versions of that Vault path, and writing back only `GCP_PROJECT_ID`. All subsequent steps (WIF self-check, UAT/PROD isolation check, writing runtime OIDC records) use only the newly created runtime WIF identity and no longer depend on this one-time credential.

**Prerequisite: Vault Policy write permissions must be enabled first.** This automatic revocation requires the workflow's JWT role to have `create`/`update` on `kv/data/CICD/<env>/gcp-bootstrap/xworktech` and `delete` on `kv/metadata/CICD/<env>/gcp-bootstrap/xworktech` (historically this role only had `read`, since the workflow previously only read and never wrote). The policy declaration has been updated in `scripts/vault/policies/github-actions-platform-ops-toolkit-<env>-gcp-bootstrap-xworktech.hcl`. After merging, a Vault admin must sync it once with an admin token:

```bash
export VAULT_ADDR=https://vault.svc.plus
bash scripts/create_vault_service_repo_roles.sh --apply --env uat
bash scripts/create_vault_service_repo_roles.sh --apply --env prod
```

If you run `--auth-json` bootstrap before syncing this policy, the GCP-side key deletion and SA disabling will still succeed (they call the GCP API directly using the exchanged access token and do not depend on this policy), but the Vault-side cleanup will fail and emit a `::warning::` in the workflow logs instructing you to run the manual fallback command below:

```bash
GCP_BOOTSTRAP_ACTION=revoke GCP_ENVIRONMENT=uat GCP_ACCOUNT_ID=xworktech \
GCP_PROJECT_ID=xwork-open-platform-uat bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh

# 若为签发 key 临时放开了组织策略，恢复组织默认
gcloud org-policies delete iam.disableServiceAccountKeyCreation --project=xwork-open-platform-uat
```

Routine IaC pipelines never read `kv/CICD/<env>/gcp-bootstrap/...`; they only use GitHub OIDC -> Vault JWT role -> Google WIF (see Section 6.9).

The KV v2 CLI logical path is `kv/CICD/...`; HTTP API and Vault policy paths include `/data/`. See the [official Vault KV v2 documentation](https://developer.hashicorp.com/vault/docs/secrets/kv/kv-v2).

The corresponding PROD HTTP endpoint is:

```text
${VAULT_ADDR}/v1/kv/data/CICD/prod/gcp-bootstrap/<gcp_account_id>
```

Since the current account identifier is `xworktech`, the actual path is:

```text
${VAULT_ADDR}/v1/kv/data/CICD/prod/gcp-bootstrap/xworktech
```

## 4. Verification Without Exposing Secrets

Verify only the fields and project ID without printing the access token:

```bash
GCP_ENVIRONMENT=uat \
GCP_ACCOUNT_ID=xworktech \
GCP_PROJECT_ID=xwork-open-platform-uat \
GCP_BOOTSTRAP_ACTION=check \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh

GCP_ENVIRONMENT=prod \
GCP_ACCOUNT_ID=xworktech \
GCP_PROJECT_ID=xwork-open-platform-prod \
GCP_BOOTSTRAP_ACTION=check \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh
```

## 5. Verify Terraform Bootstrap

Run in GitHub Actions:

```text
Workflow:   GCP OIDC Bootstrap
environment: uat
action:      plan
```

After confirming the plan looks good with no unexpected changes, run:

```text
environment: uat
action:      apply
```

Once UAT is verified, repeat for PROD. PROD must pass protected GitHub Environment approval. The workflow verifies the target project, the created WIF provider, and the deploy Service Account, and confirms that the UAT identity cannot access the PROD project.

`GCP_ACCESS_TOKEN` is strictly a bootstrap input, not a long-lived credential. After `apply` completes, delete or immediately rotate the token at the corresponding account path in KV. Tokens or private keys must never appear in Terraform state, GitOps YAML, or documentation. When onboarding a new GCP account, add a dedicated `gcp_account_id`, KV path, Vault role/policy, and Terraform state prefix rather than reusing an existing account path. Email-style accounts are preserved verbatim in Vault/GCS isolation paths for human readability.

## 6. Full UAT Verification Workflow

The following procedure confirms that after bootstrap completes, GitHub Actions can assume the newly created GCP Workload Identity Federation identity via GitHub OIDC. All commands are scoped to UAT; do not change `environment` to `prod`, and do not run the PROD workflow during UAT verification.

### 6.1 Fix ADC Authentication and Write a Short-Lived Token

If you encounter `Reauthentication required`, `invalid_scope`, or token refresh failures, re-establish ADC:

```bash
gcloud auth application-default login
```

Then immediately generate a short-lived token and write it to the UAT account path:

```bash
export VAULT_ADDR=https://vault.svc.plus
vault login

GCP_ACCESS_TOKEN="$(gcloud auth application-default print-access-token)"
test -n "${GCP_ACCESS_TOKEN}"

vault kv put -mount=kv CICD/uat/gcp-bootstrap/xworktech \
  GCP_ACCESS_TOKEN="${GCP_ACCESS_TOKEN}" \
  GCP_PROJECT_ID=xwork-open-platform-uat

unset GCP_ACCESS_TOKEN
```

You can also use the repository script:

```bash
GCP_ENVIRONMENT=uat \
GCP_ACCOUNT_ID=xworktech \
GCP_PROJECT_ID=xwork-open-platform-uat \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh
```

### 6.2 Check Vault Fields Without Exposing the Token

```bash
vault kv get -mount=kv -format=json CICD/uat/gcp-bootstrap/xworktech |
  jq -e '.data.data |
    (.GCP_ACCESS_TOKEN | type == "string" and length > 0) and
    (.GCP_PROJECT_ID | type == "string" and . == "xwork-open-platform-uat")' >/dev/null &&
  echo "UAT GCP bootstrap secret: OK"
```

Seeing `UAT GCP bootstrap secret: OK` confirms the fields are present; never record the raw output of `vault kv get` in terminal transcripts or CI logs.

### 6.3 Run UAT Plan

Manually dispatch in GitHub Actions:

```text
Workflow:   GCP OIDC Bootstrap
environment: uat
action:      plan
```

Success criteria: GitOps declaration validation, Vault JWT login, project ID cross-check, and Terraform `init`, `fmt-check`, `validate`, and `plan` all pass; the `apply`, WIF smoke test, and runtime output write steps must be skipped.

### 6.4 Run UAT Apply and Verify OIDC

Once the plan matches expectations, run:

```text
Workflow:   GCP OIDC Bootstrap
environment: uat
action:      apply
```

Success criteria:

- UAT Workload Identity Pool/Provider created or reused successfully;
- `github-actions-uat` Service Account created or reused successfully;
- `google-github-actions/auth@v2` authenticates successfully using the new identity;
- `gcloud projects describe xwork-open-platform-uat` succeeds;
- the negative check denying the UAT identity access to `xwork-open-platform-prod` passes;
- provider and Service Account outputs are written to `kv/uat/platform/oidc/xworktech`.

Inspect run status and failed logs:

```bash
gh run list --repo ai-workspace-infra/platform-ops-toolkit \
  --workflow 'GCP OIDC Bootstrap' --branch main --limit 1

gh run view <RUN_ID> --repo ai-workspace-infra/platform-ops-toolkit --log-failed
```

### 6.5 Common Failure Troubleshooting

| Error | Remediation |
| --- | --- |
| `403 Forbidden` (Vault) | Confirm the UAT role has been written and is named `github-actions-platform-ops-toolkit-uat-gcp-bootstrap-xworktech`. |
| `401 Invalid Credentials` (Terraform/GCP) | `GCP_ACCESS_TOKEN` in Vault has expired or is invalid; re-run Section 6.1. |
| `invalid_scope` (gcloud ADC) | Run `gcloud auth application-default login`, regenerate the token, and overwrite the KV entry. |
| `404` (Vault KV) | CLI uses `CICD/uat/gcp-bootstrap/xworktech`; only HTTP API paths include `/data/`. |

If UAT `apply` fails during the Terraform stage, subsequent OIDC login and smoke tests have not executed yet; resolve the bootstrap token, permissions, or API issue first, then re-run UAT `apply`. Production changes must be planned separately and approved via a protected GitHub Environment.

### 6.6 Minimum Required GCP Permissions for the Bootstrap Principal

The principal backing `GCP_ACCESS_TOKEN` must already hold bootstrap permissions on the UAT project. The current Terraform identity module requires at least these roles:

    roles/iam.workloadIdentityPoolAdmin
    roles/iam.serviceAccountAdmin
    roles/resourcemanager.projectIamAdmin
    roles/serviceusage.serviceUsageAdmin

By default, the bootstrap Service Account only holds identity and IAM administration responsibilities and is not automatically granted workload infrastructure roles such as `roles/storage.admin` or `roles/compute.admin`; those permissions should be granted individually to the downstream runtime deploy Service Account as needed. Permissions must be granted to the principal that generates `GCP_ACCESS_TOKEN`, not merely to the `github-actions-uat` account being created.

The actual result of this UAT apply was:

    iam.workloadIdentityPools.create denied
    iam.serviceAccounts.create is required

This indicates that the Vault token was read successfully and the OAuth token was accepted by GCP, but the bootstrap principal lacked sufficient permissions; Terraform did not finish creating WIF, so subsequent GitHub OIDC login and resource-creation checks did not run. After granting the missing permissions, re-run Section 6.4, and only then validate downstream Cloud Run or other UAT resources.

### 6.7 Manual Permission Grant for First-Time Bootstrap

On the first run, Terraform cannot grant permissions to its own access token. An existing UAT project administrator must pre-grant the following roles to the principal generating `GCP_ACCESS_TOKEN`:

    roles/iam.workloadIdentityPoolAdmin
    roles/iam.serviceAccountAdmin
    roles/resourcemanager.projectIamAdmin
    roles/serviceusage.serviceUsageAdmin

For example, set `GCP_BOOTSTRAP_MEMBER` to the actual principal (`user:` email or `serviceAccount:` email) and run:

    export GCP_BOOTSTRAP_MEMBER="user:admin@example.com"
    export GCP_PROJECT_ID=xwork-open-platform-uat

    for role in \
      roles/iam.workloadIdentityPoolAdmin \
      roles/iam.serviceAccountAdmin \
      roles/resourcemanager.projectIamAdmin \
      roles/serviceusage.serviceUsageAdmin; do
      gcloud projects add-iam-policy-binding "${GCP_PROJECT_ID}" \
        --member="${GCP_BOOTSTRAP_MEMBER}" \
        --role="${role}"
    done

Do not write this admin principal into Vault bootstrap KV; Vault should store only the short-lived `GCP_ACCESS_TOKEN` and `GCP_PROJECT_ID`. Once permissions are granted, re-run UAT `plan`/`apply` following Sections 6.3 and 6.4.

### 6.8 Do Not Substitute `credentials.json` for the Bootstrap Token

Writing a temporary, highly privileged `credentials.json` into `CICD/uat/gcp-bootstrap/xworktech` or any other KV path is discouraged. That file typically contains a GCP Service Account private key; Vault KV v2 stores versioned static data and does not automatically purge secrets when the Vault login token TTL expires. Even after `GCP_ACCESS_TOKEN` expires, the old string may persist in KV, and a Service Account private key is never automatically revoked in GCP when a KV TTL expires.

Keep only the following minimal fields in bootstrap KV:

    GCP_ACCESS_TOKEN=<short-lived OAuth access token, recommended TTL <= 1 hour>
    GCP_PROJECT_ID=xwork-open-platform-uat

If you must write via the HTTP API, send only these fields—not a JSON private key file:

    {"data":{"GCP_ACCESS_TOKEN":"<short-lived-oauth-token>","GCP_PROJECT_ID":"xwork-open-platform-uat"}}

Immediately after bootstrap `apply` succeeds, delete or overwrite the one-time token and retain the Vault audit log:

    vault kv patch -mount=kv CICD/uat/gcp-bootstrap/xworktech GCP_ACCESS_TOKEN="REVOKED"

Then have an administrator confirm on the GCP side that the token is invalidated. Never print access tokens, private keys, or the full `credentials.json` into shell history, GitHub Actions logs, or Git repositories.

Normal Terraform and deployment pipelines must use GitHub OIDC -> Workload Identity Federation -> environment-specific Service Account, without long-lived Service Account keys. Only in explicit break-glass scenarios are restricted, auditable, expiring temporary credentials permitted; immediately after completing the operation, disable/delete those credentials and re-run the OIDC smoke test.

### 6.9 Switch to the GCP OIDC JWT Role After Bootstrap

Once bootstrap `apply` succeeds, downstream GCP IaC workflows no longer read `GCP_ACCESS_TOKEN` from `CICD/<environment>/gcp-bootstrap/<gcp_account_id>`. Instead, they use the following environment and account inputs to retrieve runtime identity metadata:

    Vault JWT role: github-actions-platform-ops-toolkit-<environment>-gcp-oidc-<gcp_account_id>
    Vault KV path:  <environment>/platform/oidc/<gcp_account_id>

The runtime KV entry stores only non-secret identity metadata:

    gcp_workload_identity_provider
    gcp_oidc_audience
    deploy_service_account
    project_id

The authentication chain is:

    GitHub Actions OIDC JWT
      -> Vault JWT auth role (20-minute batch token, read-only on runtime path)
      -> Google STS/WIF
      -> environment-specific deploy Service Account

This mirrors AWS `AssumeRoleWithWebIdentity`: the Vault JWT role handles short-lived read authorization, and Google STS/WIF exchanges the GitHub OIDC identity for short-lived GCP credentials. In the LandingZone, Account, and Resources workflows, `cloud_provider`, `vault_env_path`, and `gcp_account_id` are all input parameters; this chain is activated only when `gcp-cloud` is selected, leaving AWS paths unchanged.

The runtime role allows only the declared workflows and environment refs: `main`/`uat-*` for UAT, and `release/v*`/`v*` for PROD. The WIF provider also derives its subject condition from the GitOps `subjects` list, preventing other repositories, environments, or branches from reusing the Service Account.

### 6.10 Run GCP Landing Zone / Resources via Parameters

For the full verification test cases, see [`GCP-OIDC-Bootstrap-test-cases.md`](GCP-OIDC-Bootstrap-test-cases.md).

GCP does not use the AWS `component/<name>` directory convention. The single entry point for GCP platform IaC is:

    iac_modules/terraform-hcl-standard/gcp-cloud/envs/<environment>

GitOps manifests declare the project, network, Artifact Registry, Cloud Run, and Vault nodes; the workflow renders the manifest, injects the runtime WIF identity, and uses the organization's unified S3-compatible Terraform state. The multi-cloud master routes by `cloud_provider`, so selecting GCP does not invoke the AWS LandingZone/Resources matrix.

Manual dispatch example:

    gh workflow run gcp-iac-pipeline.yml \
      --ref main \
      -f deploy_action=plan \
      -f vault_env_path=uat \
      -f gcp_account_id=xworktech \
      -f gitops_repo_name=https://github.com/ai-workspace-infra/gitops.git \
      -f gitops_repo_ref=main

To target a different GCP account or resource manifest, change only the input parameters; do not hardcode projects, Service Accounts, WIF providers, or state keys in the workflow. `gcp_resource_manifest` must reside under `resources/<namespace>/<environment>/gcp/`, and `global.environment`, `project_id`, and organization ID inside the manifest are validated prior to Terraform execution.

Execution order:

    gcp-oidc-bootstrap.yml (apply)
      -> gcp-iac-pipeline.yml (plan)
      -> gcp-iac-pipeline.yml (apply, UAT)
      -> gcp-iac-pipeline.yml (apply, PROD, protected environment approval)

The GCP runtime workflow reads only non-secret OIDC outputs and unified state settings through the Vault JWT role; it never reads the bootstrap access token and never generates `credentials.json`. State keys are isolated by `environment/account/cloud workspace`, for example:

    platform-ops-toolkit/uat/xworktech/gcp-platform/terraform.tfstate
    platform-ops-toolkit/prod/xworktech/gcp-platform/terraform.tfstate
