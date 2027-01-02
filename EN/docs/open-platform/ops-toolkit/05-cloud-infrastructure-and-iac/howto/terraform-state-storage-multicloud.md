---
title: "Multi-Cloud Terraform IaC State Storage Specification"
description: "Bootstrap and subsequent IaC workflows for GCP, AWS, and Azure uniformly use a single organization-level S3-compatible Terraform state service. The Terraform backend does not switch per cloud vendor: the cloud vendor only affects the provider and resources, while state storage remains consistent."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - multi-cloud
  - gitops
---

# Multi-Cloud Terraform IaC State Storage Specification

Bootstrap and subsequent IaC workflows for GCP, AWS, and Azure uniformly use a single organization-level S3-compatible Terraform state service. The Terraform backend does not switch per cloud vendor: the cloud vendor only affects the provider and resources, while state storage remains consistent.

The GCP, AWS, and Azure bootstrap roles are all long-lived cloud control-plane identities. They manage bootstrap and subsequent Landing Zone permissions for their respective clouds; they do not create or delete the state service. Only one state service is configured, and connection details are read per environment from the Vault `CICD/<env>/iac_state` record.

## Vault Contract

Vault uses the KV v2 mount `kv`, and state connection details are stored per environment:

```text
CLI:  vault kv get -mount=kv CICD/<env>/iac_state
API:  /v1/kv/data/CICD/<env>/iac_state
```

Minimal fields:

```text
TF_STATE_ENDPOINT
TF_STATE_BUCKET
TF_STATE_ACCESS_KEY
TF_STATE_SECRET_KEY
TF_STATE_REGION
```

`TF_STATE_SECRET_KEY` and `TF_STATE_ACCESS_KEY` must only be injected into workflows via Vault; they must never be committed to Git, GitHub Variables, or Terraform configuration files.

## State Key Specification

All state object keys follow this format:

```text
terraform/<environment>/<project>/<cloud>/<account>/<workspace>/terraform.tfstate
```

Examples:

```text
terraform/uat/xworktech/gcp-cloud/xworktech/gcp-oidc-bootstrap/terraform.tfstate
terraform/prod/platform-ops-toolkit/aws-cloud/<aws-account>/bootstrap-identity/terraform.tfstate
terraform/uat/platform-ops-toolkit/azure-cloud/<azure-account>/bootstrap-identity/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/<akamai-account>/ai-workspace/terraform.tfstate
```

Where:

- `environment`: `dev`, `sit`, `uat`, `prod`;
- `project`: GitOps project or base domain;
- `cloud`: fixed provider ID, such as `gcp-cloud`, `aws-cloud`, `akamai-cloud`;
- `account`: stable, human-readable identifier for the cloud account, project, or subscription;
- `workspace`: specific Terraform management boundary — shared workspaces are prohibited.

Retention rules for bootstrap roles:

- `github-actions-platform-ops-toolkit-uat-gcp-bootstrap-*` and `-prod-gcp-bootstrap-*` are never deleted;
- `github-actions-platform-ops-toolkit-prod-aws-bootstrap` is never deleted;
- Azure bootstrap roles are likewise retained once onboarded;
- Role permissions may be updated; legacy roles may only be deleted in a separate cleanup change after replacement, migration, and auditing are complete;
- `create_vault_service_repo_roles.sh` deletes only legacy roles explicitly listed in the deprecated allowlist.

A given `(environment, project, cloud, account, workspace)` tuple may have only one canonical key. When migrating legacy state, register both the old key and the new key first — never directly overwrite an unknown object.

## Workflow Conventions

Every workflow executes in the same order:

```text
Vault JWT login
  -> read kv/data/CICD/<env>/iac_state
  -> validate all TF_STATE_* fields
  -> terraform init with S3 backend
  -> terraform plan/apply
```

Standard parameters for the S3 backend:

```text
endpoint
bucket
key
access_key
secret_key
region
skip_credentials_validation=true
skip_metadata_api_check=true
skip_region_validation=true
use_path_style=true
use_lockfile=true
```

The short-lived `GCP_ACCESS_TOKEN` for GCP bootstrap is used solely for the GCP provider; AWS/Azure bootstrap cloud credentials are used solely for their respective providers; none of them can substitute for the state backend's S3-compatible credentials. Conversely, `TF_STATE_*` cannot be used for the GCP provider.

## Isolation and Permissions

Vault roles restrict read scope per environment; the state service side enforces matching bucket/prefix authorization. At minimum, ensure:

- UAT roles cannot read or write the PROD prefix;
- Distinct GCP accounts use distinct `account` segments;
- `bootstrap`, `landingzone`, and resource matrix use distinct `workspace` segments;
- PROD apply still requires protected GitHub Environment approval;
- Versioning and locking are enabled on the state bucket;
- No temporary backend credential files remain after workflow completion.

## Current GCP Bootstrap

GCP OIDC bootstrap uses the environment/account state key from the GitOps declaration, while reading bucket and connection info uniformly from `kv/data/CICD/<env>/iac_state`. The corresponding workflow no longer uses `backend "gcs"`.

## External Providers

Platforms without a Terraform provider such as `ucloud` and `ulighthost` do not create a `tfstate`. They only write the following objects to the same bucket:

```text
inventory/<environment>/<project>/<cloud>/<account>/<workspace>.json
runs/<environment>/<project>/<cloud>/<account>/<workspace>/<run-id>.json
```

GitOps declarations must include `management_mode: existing`, `provisioner: ansible`, and `lifecycle: external`; the external adapter is prohibited from running Terraform or creating/destroying resources.
