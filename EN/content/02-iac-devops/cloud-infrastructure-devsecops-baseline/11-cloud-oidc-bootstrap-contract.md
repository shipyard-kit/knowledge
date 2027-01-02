---
title: Multi-Cloud Identity Bootstrap and State Contract
description: For operational commands, see Cloud Bootstrap TLDR.
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - multi-cloud
  - gitops
---
# Multi-Cloud Identity Bootstrap and State Contract

> For operational commands, see [Cloud Bootstrap TLDR](../../04-infra-platform/public-cloud-iaas/cloud-oidc-bootstrap-tldr.md).

## Unified Entrypoint

GitOps declares the environment, project, cloud, real account, and workspace; sensitive values are read from Vault KV. Terraform uses a single set of S3-compatible state parameters without committing access keys into GitOps or backend templates:

```text
kv/data/CICD/<env>/iac_state
  TF_STATE_ENDPOINT
  TF_STATE_BUCKET
  TF_STATE_ACCESS_KEY
  TF_STATE_SECRET_KEY
  TF_STATE_REGION

terraform/<env>/<project>/<cloud>/<account>/<workspace>/terraform.tfstate
terraform/<env>/<project>/<cloud>/<account>/<workspace>/terraform.tfstate.tflock
```

`account` is the actual cloud account or project ID—never an alias like `primary`. Here `<workspace>` denotes the resource namespace for state isolation; every namespace has its own independent state file and lock. Provider identity and state credentials are loaded separately; bootstrap credentials exist strictly to establish initial trust and must never substitute for runtime identity. The five-level key layout above is the workload convention; identity bootstrap may use an independent control-plane key.

## Provider Slots

Six provider slots are in scope, with UCloud/Ulighthost sharing one existing resource management group.

| Slot | Runtime Identity / Vault Entry | Current Management Mode | Bootstrap Completion Criteria |
| --- | --- | --- | --- |
| AWS | GitHub OIDC → AWS STS; one-time recovery credentials at `kv/data/CICD/<env>/aws-bootstrap` | Terraform | Trust policy active for the target account; workflow runs `plan` without long-lived access keys |
| GCP | GitHub OIDC → Vault JWT → Google WIF; one-time `GCP_ACCESS_TOKEN` at `kv/data/CICD/<env>/gcp-bootstrap/<account>` | Terraform | WIF, Service Account, project IAM, and Vault runtime record ready; `plan` succeeds |
| Azure | GitHub OIDC → Azure Federated Credential (target design) | Terraform slot reserved | Replace placeholder `client-id`, `tenant-id`, `subscription-id` in workflow and verify federated login before enabling `apply` |
| Akamai Cloud/Linode | GitHub OIDC → Vault JWT → `LINODE_TOKEN` at `kv/data/CICD/<env>/akamai-cloud/<account>` | Terraform | Vault Role bound to repo/workflow/ref/environment; Linode API and `plan` succeed |
| UCloud/Ulighthost | Vault KV + external inventory/Playbook; Ulighthost does not rely on native Terraform OIDC | Reusing `existing` for Hybrid nodes in this round | Host facts, ownership, SSH, and CMDB verified; `existing` declarations must never enter Terraform `apply`/`destroy` |
| Vultr Cloud/VPS | GitHub OIDC → Vault JWT → `VULTR_API_KEY` at `kv/data/CICD/<env>` | Terraform | Independent state, Vault policy, and provider `plan` succeed |

UCloud already has standalone Terraform declarations, credential bootstrap, and IaC workflows—it should not be labeled broadly as "unsupported by Terraform." The `existing` boundary in the table above applies only to nodes deliberately reused in this round, especially Ulighthost; whether Terraform runs is governed by `management_mode` in each GitOps declaration. Moving an existing resource under Terraform management requires updating the declaration explicitly, importing state, and achieving a zero-drift `plan`. Azure currently has an orchestration entrypoint, but its login parameters remain placeholders.

## GCP `open-platform-shared` Special Case

The shared project is separate from `open-platform-uat` and `open-platform-prod`. GitOps declares three independent workspaces for Vault, Observability, and IAM:

```text
terraform/shared/open-platform-shared/gcp-cloud/open-platform-shared/open-platform-shared-vault/terraform.tfstate
terraform/shared/open-platform-shared/gcp-cloud/open-platform-shared/open-platform-shared-observability/terraform.tfstate
terraform/shared/open-platform-shared/gcp-cloud/open-platform-shared/open-platform-shared-iam/terraform.tfstate
```

The OIDC declaration lives at `gitops/resources/svc.plus/shared/gcp/github-actions-oidc-open-platform-shared.yaml`, and its control-plane state key is `platform-ops-toolkit/shared/open-platform-shared/gcp-oidc-bootstrap/terraform.tfstate`—distinct from the three workload states above. One-time inputs sit at `kv/data/CICD/shared/gcp-bootstrap/open-platform-shared`; the runtime record written by the GCP OIDC workflow sits at `kv/data/shared/platform/oidc/open-platform-shared`. Production `vault-prod-0` belongs to the legacy project's migration source; the new shared state must neither import nor modify that host.

## Launch Gates

1. Review GitOps account, workspace, management mode, and region.
2. Separate Bootstrap Role from Runtime Role; scope policies strictly to the target environment and account.
3. Run bootstrap `plan` first, then explicit `apply`; verify runtime OIDC login and state initialization.
4. Check state key, lock, and diff per workspace; require approval before `apply`.
5. `existing` resources emit inventory/CMDB only; explicit state import is mandatory before switching to Terraform management.

Implementation entrypoints: [Toolkit cloud bootstrap](https://github.com/ai-workspace-infra/platform-ops-toolkit/tree/main/scripts/cloud/bootstrap), [GCP OIDC workflow](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/main/.github/workflows/gcp-oidc-bootstrap.yml), [GitOps shared declarations](https://github.com/ai-workspace-infra/gitops/tree/main/resources/svc.plus/shared/gcp).

## Declarative Delivery and Verification Loop

```mermaid
flowchart LR
  Git["Git Declarative Source of Truth"] --> OIDC["Keyless OIDC Pipeline"]
  OIDC --> Infra["IaC / Ansible Infra Orchestration"]
  Infra --> Deploy["GitOps Canary Rollout & Health Gates"]
  Deploy --> Audit["Snapshot Retention & Verifiable Rollback"]
```
