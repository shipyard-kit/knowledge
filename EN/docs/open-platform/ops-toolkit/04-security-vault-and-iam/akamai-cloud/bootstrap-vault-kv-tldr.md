---
title: Akamai Cloud/Linode Vault KV Initialization TL;DR
description: Requires a Vault admin session with write permission to the target KV paths and management permissions for JWT roles/policies, plus a Personal Access Token created in Akamai Cloud/Linode Cloud Manager.
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
---

# Akamai Cloud/Linode Vault KV Initialization TL;DR

## 1. Prerequisites

You need a Vault admin session with write permission to the target KV paths and management permissions for JWT roles/policies, as well as a Personal Access Token created in Akamai Cloud/Linode Cloud Manager.

Required runtime variables:

```bash
export VAULT_ADDR='https://vault.svc.plus'
export VAULT_TOKEN='***'
export LINODE_TOKEN='***'
export AKAMAI_ACCOUNT_UAT='<真实UAT账户名或ID>'
export AKAMAI_ACCOUNT_PROD='<真实PROD账户名或ID>'
```

`AKAMAI_ACCOUNT_UAT` and `AKAMAI_ACCOUNT_PROD` may be set to the same real account value. Do not use `primary`, `default`, or `main`.

## 2. State KV Parameters

The current workflow reads the following fields for each environment:

```bash
export TF_STATE_ENDPOINT='https://s3.example.com'
export TF_STATE_BUCKET='terraform-state'
export TF_STATE_ACCESS_KEY='***'
export TF_STATE_SECRET_KEY='***'
export TF_STATE_REGION='us-east-1'
```

If UAT and PROD use different state backends, set them per environment, for example:

```bash
export TF_STATE_ENDPOINT_UAT='https://s3-uat.example.com'
export TF_STATE_ENDPOINT_PROD='https://s3-prod.example.com'
```

The other fields also support `_UAT` and `_PROD` suffixes. Environment-suffixed variables take precedence over generic ones.

## 3. Initialization

Run from the repository root:

```bash
bash docs/akamai-cloud/init-vault-kv.sh --apply --env all
```

This entry point performs the following steps in order:

```text
写入 kv/CICD/uat/iac_state
写入 kv/CICD/prod/iac_state
创建 UAT/PROD Akamai JWT role 和 read-only policy
写入 kv/CICD/uat/akamai-cloud/<account>
写入 kv/CICD/prod/akamai-cloud/<account>
```

Check-only (no writes):

```bash
bash docs/akamai-cloud/init-vault-kv.sh --check --env all
```

## 4. Expected KV Layout

```text
kv/CICD/uat/akamai-cloud/<account>
└── LINODE_TOKEN

kv/CICD/prod/akamai-cloud/<account>
└── LINODE_TOKEN

kv/CICD/uat/iac_state
├── TF_STATE_ENDPOINT
├── TF_STATE_BUCKET
├── TF_STATE_ACCESS_KEY
├── TF_STATE_SECRET_KEY
└── TF_STATE_REGION

kv/CICD/prod/iac_state
├── TF_STATE_ENDPOINT
├── TF_STATE_BUCKET
├── TF_STATE_ACCESS_KEY
├── TF_STATE_SECRET_KEY
└── TF_STATE_REGION
```

Vault KV v2 CLI paths omit `data`:

```bash
vault kv get -mount=kv CICD/uat/akamai-cloud/<account>
vault kv get -mount=kv CICD/uat/iac_state
```

Policy and API paths include `data`:

```text
kv/data/CICD/uat/akamai-cloud/<account>
kv/data/CICD/uat/iac_state
```

## 5. Downstream Workflow State Key

Once credentials are loaded, the Akamai workflow constructs the state object key using the following pattern:

```text
terraform/<environment>/<project>/akamai-cloud/<account>/<workspace>/terraform.tfstate
```

For example:

```text
terraform/uat/svc.plus/akamai-cloud/acme-account/ai-workspace/terraform.tfstate
```

Do not store `TF_STATE_KEY` separately in Vault, to prevent projects and workspaces from being erroneously reused.

## 6. Acceptance Checks

```bash
bash docs/akamai-cloud/init-vault-kv.sh --check --env all
```

Then run a `plan` in GitHub Actions and verify that:

- `/v4/profile` returns success;
- the UAT role cannot read PROD KV paths;
- the state uses the five-level key and `.tflock`;
- `LINODE_TOKEN` and `TF_STATE_SECRET_KEY` do not appear in logs or artifacts;
- the initial import plan reports `0 to add / 0 to change / 0 to destroy`.
