---
title: "Vault KV Planning for GCP Terraform Bootstrap"
description: "This document records the minimal GCP Auth contract required by gcp-oidc-bootstrap.yml. Vault uses the KV v2 mount kv; therefore CLI logical paths omit data/, while HTTP API calls and policies use the full kv/data/ path."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - gitops
  - vault
  - security
---

# Vault KV Planning for GCP Terraform Bootstrap

This document records the minimal GCP Auth contract required by `gcp-oidc-bootstrap.yml`. Vault uses the KV v2 mount `kv`; therefore CLI logical paths omit `data/`, while HTTP API calls and policies use the full `kv/data/` path.

## Bootstrap Inputs

Each environment and GCP account uses an isolated path; `<gcp_account_id>` is a stable, human-readable account identifier from the GitOps declaration (email-style such as `platform@xworktech.com` is permitted, but path separators such as `/` are forbidden):

```text
kv/CICD/uat/gcp-bootstrap/<gcp_account_id>
kv/CICD/prod/gcp-bootstrap/<gcp_account_id>
```

The corresponding HTTP/API paths are:

```text
kv/data/CICD/uat/gcp-bootstrap/<gcp_account_id>
kv/data/CICD/prod/gcp-bootstrap/<gcp_account_id>
```

The minimal fields are:

| Field | Sensitive | Purpose | Lifecycle |
| --- | --- | --- | --- |
| `GCP_ACCESS_TOKEN` | Yes | Short-lived OAuth access token for the Terraform provider | Valid only during the bootstrap workflow run; TTL ≤ 1 hour; Vault JWT role defaults to 20 minutes |
| `GCP_PROJECT_ID` | No | Cross-checked against the GitOps declaration to prevent the token from targeting the wrong project | May be stored long-term, but must match the fixed environment mapping |

The GCP principal associated with `GCP_ACCESS_TOKEN` must hold only the minimal permissions required for bootstrap — at minimum: reading the target project, enabling required APIs, creating/managing Service Accounts, creating/managing Workload Identity Pools/Providers, and updating IAM policies on the target project and Service Account. Permission grants are managed in GCP IAM; role lists and tokens are never committed to Git.

Terraform state does not use the GCS backend. All environments uniformly use the existing S3-compatible state backend; workflows read the following fields from the root `CICD` path:

```text
kv/CICD
```

```text
TF_STATE_ENDPOINT
TF_STATE_BUCKET
TF_STATE_ACCESS_KEY
TF_STATE_SECRET_KEY
TF_STATE_REGION
```

The HTTP API path is `kv/data/CICD`. The state object key remains fixed per environment and account by the GitOps declaration, for example `platform-ops-toolkit/uat/xworktech/gcp-oidc-bootstrap/terraform.tfstate`, preventing different environments from sharing state.

The bootstrap workflow does not need — and is prohibited from reading — the following fields:

```text
credentials.json
private_key
client_secret
refresh_token
GOOGLE_APPLICATION_CREDENTIALS
```

Accordingly, no long-lived GCP Service Account JSON key is generated or stored. If the token is missing, expired, or has a mismatched project ID, the workflow must fail without falling back to local ADC or long-lived keys.

## Bootstrap Outputs

After `apply` succeeds, the workflow uses the Vault bootstrap role to write the non-secret runtime identity to an environment-specific path:

```text
kv/uat/platform/oidc/<gcp_account_id>
kv/prod/platform/oidc/<gcp_account_id>
```

Field contract:

| Field | Source | Purpose |
| --- | --- | --- |
| `gcp_workload_identity_provider` | Terraform output `workload_identity_provider` | Provider resource name for `google-github-actions/auth` |
| `deploy_service_account` | Terraform output `service_account_email` | Environment-specific deploy Service Account used by GitHub Actions |
| `gcp_oidc_audience` | Audience in the GitOps declaration | Audience used when Google STS exchanges the GitHub OIDC token |
| `project_id` | GitOps declaration | Runtime project selection and auditing |

These values are not credentials, yet they remain isolated by environment and must not be written to `kv/shared`. Workflows must never print Vault responses or tokens to logs.

Runtime GCP IaC workflows use read-only JWT roles:

```text
github-actions-platform-ops-toolkit-uat-gcp-oidc-<gcp_account_id>
github-actions-platform-ops-toolkit-prod-gcp-oidc-<gcp_account_id>
```

These roles read only their own environment's `platform/oidc/<gcp_account_id>` and cannot read the bootstrap access token; Google authentication is performed by `google-github-actions/auth@v2` via Google STS/WIF.

## Policy and Role Boundaries

Corresponding Vault policies/roles:

```text
github-actions-platform-ops-toolkit-uat-gcp-bootstrap-<gcp_account_id>
github-actions-platform-ops-toolkit-prod-gcp-bootstrap-<gcp_account_id>
```

The UAT role can only:

- Read shared Terraform state connection details at `kv/data/CICD`;
- Read `kv/data/CICD/uat/gcp-bootstrap/<gcp_account_id>`;
- Read and update `kv/data/uat/platform/oidc/<gcp_account_id>`.

The PROD role can only:

- Read shared Terraform state connection details at `kv/data/CICD`;
- Read `kv/data/CICD/prod/gcp-bootstrap/<gcp_account_id>`;
- Read and update `kv/data/prod/platform/oidc/<gcp_account_id>`.

Both roles are bound to:

```text
repository = ai-workspace-infra/platform-ops-toolkit
job_workflow_ref = .../.github/workflows/gcp-oidc-bootstrap.yml@*
ref = refs/heads/main
environment = <uat|prod>
```

The PROD GitHub Environment must have approval protection enabled. The UAT role must not read PROD paths, and the PROD role must not read UAT paths. GCP bootstrap roles are long-lived declared objects; role orchestration scripts must not delete them and should only overwrite the same-named role/policy on updates.

## Write and Rotation Flow

```text
Vault JWT login
  -> read kv/CICD/<env>/gcp-bootstrap/<gcp_account_id>
  -> Terraform plan/apply with short-lived GCP_ACCESS_TOKEN
  -> read Terraform outputs
  -> write kv/<env>/platform/oidc/<gcp_account_id>
```

`GCP_ACCESS_TOKEN` is supplied by an external, controlled short-lived token issuance process; this workflow does not create long-lived keys. Rotating the token only requires updating the bootstrap input path — no changes to GitOps declarations or Terraform state are needed. Whenever the provider resource name or deploy Service Account changes, rerun the workflow and verify the downstream Vault policies and GitHub Environment for the corresponding environment.
