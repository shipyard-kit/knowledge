---
title: "Cloud OIDC Bootstrap: Operations TLDR"
description: See the Multi-Cloud Identity Bootstrap and State Contract for cross-cloud identity and state contracts. Run the following commands from the platform-ops-toolkit repo root. Never write tokens, ADC files, or Vault Secrets into Git, Issues, logs, or chat.
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/04-infra-platform/assets/cover-column.webp
tags:
  - open-platform
  - security
  - architecture
---
# Cloud OIDC Bootstrap: Operations TLDR

> See [Multi-Cloud Identity Bootstrap and State Contract](../../02-iac-devops/cloud-infrastructure-devsecops-baseline/11-cloud-oidc-bootstrap-contract.md) for cross-cloud identity and state contracts. Run the following commands from the `Open Platform Ops Toolkit` repository root. Never write tokens, ADC files, or Vault Secrets into Git, Issues, logs, or chat.

## 1. GCP shared Project: Local ADC -> Vault -> GitHub OIDC

`gcloud auth login` and ADC are distinct local credentials. In the browser, select an account with access to `open-platform-shared`; the verification command checks only the exit code and prints no token.

```bash
cd ~/workspaces/ai-workspace-infra/platform-ops-toolkit
export VAULT_ADDR='https://vault.svc.plus'
gcloud auth application-default login
gcloud auth application-default print-access-token >/dev/null
```

Verify your local Vault login first, then use the input-validated script to write a one-time short-lived credential. The Google identity running this script must also hold permissions to create WIF, Service Accounts, and project IAM bindings in the target project. The script halts if ADC is expired and never writes an empty token into KV; do not combine unchecked `export GCP_ACCESS_TOKEN="$(gcloud ...)"` with `vault kv put`.

```bash
vault token lookup >/dev/null
GCP_ENVIRONMENT=shared \
GCP_ACCOUNT_ID=open-platform-shared \
GCP_PROJECT_ID=open-platform-shared \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh

GCP_BOOTSTRAP_ACTION=check \
GCP_ENVIRONMENT=shared \
GCP_ACCOUNT_ID=open-platform-shared \
GCP_PROJECT_ID=open-platform-shared \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh
```

The Vault Bootstrap Role and Runtime Role are two separate roles. On initial setup, an authenticated Vault administrator runs:

```bash
bash scripts/create_vault_service_repo_roles.sh --apply \
  --role github-actions-platform-ops-toolkit-shared-gcp-bootstrap-open-platform-shared
bash scripts/create_vault_service_repo_roles.sh --apply \
  --role github-actions-platform-ops-toolkit-shared-gcp-oidc-open-platform-shared
```

Run promptly once both roles and the short-lived credential are ready; execute `plan` first, verify the workflow's planned changes, then execute `apply`. If the short-lived token expires, re-run the KV script above instead of reusing an old value.

```bash
gh workflow run gcp-oidc-bootstrap.yml \
  --repo ai-workspace-infra/platform-ops-toolkit --ref main \
  -f environment=shared -f action=plan \
  -f gcp_oidc_manifest=resources/svc.plus/shared/gcp/github-actions-oidc-open-platform-shared.yaml

gh workflow run gcp-oidc-bootstrap.yml \
  --repo ai-workspace-infra/platform-ops-toolkit --ref main \
  -f environment=shared -f action=apply \
  -f gcp_oidc_manifest=resources/svc.plus/shared/gcp/github-actions-oidc-open-platform-shared.yaml
```

Only run the UAT Daily Snapshot after confirming Bootstrap `apply` succeeded, the runtime Vault record exists, and GCP WIF login works. OIDC Bootstrap uses an isolated control-plane state; Daily Snapshot processes three workload states in order (`Vault -> Observability -> IAM`), then dispatches UAT Hybrid. The default shared action is `apply`, which may create real cloud resources.

```bash
gh workflow run daily-main-snapshot.yaml \
  --repo ai-workspace-infra/platform-ops-toolkit --ref main \
  -f deploy_env=uat
```

## 2. Quick Reference for Other Clouds

| Cloud | Bootstrap Entrypoint | Current Notes |
| --- | --- | --- |
| AWS | `scripts/cloud/bootstrap/aws/`, `aws-oidc-bootstrap.yml`; one-time `kv/CICD/<env>/aws-bootstrap` | Daily runs use GitHub OIDC -> STS; bootstrap/recovery supports temporary STS sessions without requiring root credentials |
| Azure | `azure/login@v2` in `selfhost-orchestrator.yml` | Current ID is a placeholder; create a Federated Credential and update config before claiming readiness |
| Akamai Cloud/Linode | `scripts/cloud/bootstrap/Akamai-Cloud/`; `kv/CICD/<env>/akamai-cloud/<real-account>` | Provider uses `LINODE_TOKEN`; GitHub OIDC authenticates to Vault—not native Linode OIDC |
| UCloud/Ulighthost | GitOps `existing` declarations, Vault host facts, external inventory/Playbook | Existing nodes like Ulighthost reused in this round skip Terraform; UCloud has separate Terraform declarations/workflows routed by `management_mode` |
| Vultr Cloud/VPS | `scripts/cloud/bootstrap/vultr-VPS/`; `VULTR_API_KEY` in `kv/CICD/<env>` | Vault JWT supplies the runtime token, separated from state credentials in `kv/CICD/<env>/iac_state` |

All Terraform clouds share the `TF_STATE_*` fields in `kv/data/CICD/<env>/iac_state` and the five-level key `terraform/<env>/<project>/<cloud>/<account>/<workspace>/terraform.tfstate`. Always supply the real account name or ID—never a `primary` placeholder.

References: [Google Local ADC Setup](https://docs.cloud.google.com/docs/authentication/set-up-adc-local-dev-environment), [Toolkit bootstrap directory](https://github.com/ai-workspace-infra/platform-ops-toolkit/tree/main/scripts/cloud/bootstrap).

## Declarative Delivery and Verification Loop

```mermaid
flowchart LR
  Git["Git Declarative Source of Truth"] --> OIDC["Keyless OIDC Pipeline"]
  OIDC --> Infra["IaC / Ansible Infrastructure Orchestration"]
  Infra --> Deploy["GitOps Canary Rollout & Health Gates"]
  Deploy --> Audit["Snapshot Retention & Verifiable Rollback"]
```
