---
title: Akamai Cloud/Linode Vault KV
description: This directory is the operational entry point for Akamai Cloud/Linode IaC initialization. Terraform uses the official linode/linode provider with LINODE_TOKEN as the unified credential field; AKAMAI_API is not used.
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - vault
  - architecture
---

# Akamai Cloud/Linode Vault KV

This directory is the operational entry point for Akamai Cloud/Linode IaC initialization. Terraform uses the official
`linode/linode` provider, and the credential field is standardized on `LINODE_TOKEN`; `AKAMAI_API` is not used.

## Files

- [`bootstrap-vault-kv-tldr.md`](bootstrap-vault-kv-tldr.md): Paths, fields, and shortest execution steps.
- [`uat-prod-bootstrap-runbook.md`](uat-prod-bootstrap-runbook.md): UAT/PROD roles, KV layout, workflows, and troubleshooting procedures.
- [`uat-six-namespace-migration-plan.md`](uat-six-namespace-migration-plan.md): Human- and agent-facing spec for the six UAT namespaces, Phases A–E, migration gates, and repo/project/PR traceability.
- [UAT migration preflight](../howto/akamai-uat-migration-preflight.md): Read-only verification of legacy state, six namespaces, Linode resources, and subsequent state retirement gates.
- [`init-vault-kv.sh`](init-vault-kv.sh): Initializes state KV and invokes the repository's existing Akamai token/OIDC bootstrap scripts.
- `scripts/cloud/bootstrap/Akamai-Cloud/bootstrap_akamai_cloud_kv.sh`: Writes only the Akamai provider token.
- `scripts/cloud/bootstrap/Akamai-Cloud/bootstrap_akamai_oidc_roles.sh`: Creates environment- and account-bound Vault JWT roles and read-only policies.

`scripts/cloud/bootstrap/Akamai-Cloud/` is the sole entry point; legacy `scripts/vault/bootstrap_akamai_*.sh` compatibility wrappers have been removed.

## Path Contract

```text
kv/CICD/<env>/akamai-cloud/<account>
  LINODE_TOKEN

kv/CICD/<env>/iac_state
  TF_STATE_ENDPOINT
  TF_STATE_BUCKET
  TF_STATE_ACCESS_KEY
  TF_STATE_SECRET_KEY
  TF_STATE_REGION
```

`<account>` must be the real Akamai Cloud/Linode account name or ID. Aliases such as `primary`, `default`, and `main` are rejected. `VAULT_TOKEN` and `AKAMAI_ACCOUNT_*` are runtime initialization inputs and are never written to KV.

## Execution

```bash
export VAULT_ADDR='https://vault.svc.plus'
export VAULT_TOKEN='hvs.***'
export LINODE_TOKEN='***'
export AKAMAI_ACCOUNT_UAT='<real-account-name-or-id>'
export AKAMAI_ACCOUNT_PROD='<real-account-name-or-id>'
export TF_STATE_ENDPOINT='https://s3.example.com'
export TF_STATE_BUCKET='terraform-state'
export TF_STATE_ACCESS_KEY='***'
export TF_STATE_SECRET_KEY='***'
export TF_STATE_REGION='us-east-1'

bash docs/akamai-cloud/init-vault-kv.sh --apply --env all
bash docs/akamai-cloud/init-vault-kv.sh --check --env all
```

After completing KV initialization, follow [`uat-prod-bootstrap-runbook.md`](uat-prod-bootstrap-runbook.md) for per-environment `plan` / `apply` workflow parameters and verification steps.

If UAT and PROD share the same physical account, the two `AKAMAI_ACCOUNT_*` values may match; Vault paths and GitHub OIDC roles remain separated by environment.

## Security Boundaries

- Never write tokens to GitHub Secrets, Git, Terraform configs, plan artifacts, or logs.
- `LINODE_TOKEN` is used solely for the `linode/linode` provider.
- State credentials are injected into workflows exclusively from `kv/CICD/<env>/iac_state`.
- State keys are generated from the five-level tuple: environment / project / cloud / account / workspace.
- Current workflows still require `TF_STATE_ACCESS_KEY` and `TF_STATE_SECRET_KEY`; once cut over to AWS OIDC → STS, remove the corresponding KV field reads and policy permissions in lockstep.
