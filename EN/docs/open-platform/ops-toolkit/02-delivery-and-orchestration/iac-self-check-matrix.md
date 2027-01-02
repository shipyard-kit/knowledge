---
title: IAC Self-Check Matrix
description: IAC Self Check Matrix is a read-only self-check pipeline for the unified multi-cloud state contract. It covers five Terraform providers — aws-cloud, gcp-cloud, azure-cloud, vultr-vps, and akamai-cloud — and builds a summary matrix from the same registry, IAC module tree, and GitOps declarations
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - gitops
---

# IAC Self-Check Matrix

`IAC Self Check Matrix` is a read-only self-check pipeline for the unified multi-cloud state contract. It covers
the five Terraform providers `aws-cloud`, `gcp-cloud`, `azure-cloud`, `vultr-vps`, and `akamai-cloud`, and generates a
matrix summary from the same registry, IAC module tree, and GitOps declarations.

## Trigger

Run `IAC Self Check Matrix` in GitHub Actions with:

```text
dry_run: true
vault_env_path: uat
project: svc.plus
cloud_providers: aws-cloud,gcp-cloud,azure-cloud,vultr-vps,akamai-cloud
```

`dry_run=false` is rejected by the workflow's prepare job. This workflow does not read Vault,
does not request cloud credentials, does not invoke Terraform, and does not run `apply` or `destroy`, making it safe for verifying
routing and declaration coverage before and after merges.

## Checks Performed

One matrix job runs per provider to check:

- Provisioner, Terraform module tree, GitOps provider, and credential mode in `config/iac_provider_registry.json`;
- Whether `iac_modules/terraform-hcl-standard/<terraform_tree>` contains Terraform files, listing module directories;
- Declaration count, regions, resources, and services in `gitops/resources/<project>/<env>/<gitops_provider>/*.yaml`;
- Five-level state key: `terraform/<env>/platform-ops-toolkit/<provider>/<account>/self-check/terraform.tfstate`.

Providers with no GitOps declarations in the current environment report `WARN`, but do not fail the check as long as
the registry and module tree are intact. Only unregistered providers, `existing` providers, or missing Terraform
module trees cause a failure.

## Summary

Each matrix job uploads a JSON report, and the final `IAC self-check summary` aggregates:

```text
provider | result | Terraform module | account | regions | resources | services
```

The summary describes coverage only — it does not mean cloud resources have been created or modified. Real resource
changes still require an approval-gated deployment workflow running a separate Terraform `plan` / `apply` flow with
that provider's credentials and state backend.
