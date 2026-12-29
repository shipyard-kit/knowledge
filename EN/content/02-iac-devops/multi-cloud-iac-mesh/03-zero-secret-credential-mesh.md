---
title: The Zero-Secret Credential Brokerage Mesh
description: Storing long-lived cloud API keys (AK/SK) in repositories or CI/CD runners is an unacceptable security posture. We deploy a dynamic credenti…
entity: open-platform
doc_type: blog
lang: en
slug: multi-cloud-iac-mesh-03-zero-secret-credential-mesh
status: published
date: 2026-10-06
author: shenlan
category: iac-devops
tags:
- multi-cloud
- iac
- terraform
- vault
- finops
- global-mesh
weight: 3
series: multi-cloud-iac-mesh
cover: /content/02-iac-devops/assets/cover-column.webp
---

# The Zero-Secret Credential Brokerage Mesh

> This is Part 3 of 5 in the series “Tearing Down Cloud Walls: Unifying Heterogeneous Multi-Cloud with IaC and Global Mesh”. See the [series index](../../../../CN/content/02-iac-devops/multi-cloud-iac-mesh/README.md) for the reading order.

## 3. Zero-Secret Credential Brokerage Mesh

Storing long-lived cloud API keys (AK/SK) in repositories or CI/CD runners is an unacceptable security posture. We deploy a dynamic credential brokerage model anchored on GitHub Actions OIDC and HashiCorp Vault:

```text
GitHub Actions Runner (id-token: write)
    │
    ├── [Channel 1: S3 State Access]
    │    └── GitHub OIDC ──> AWS STS (AssumeRole) ──> Scoped S3 Read/Write Token
    │
    ├── [Channel 2: Tier-2 Cloud Token Exchange]
    │    └── GitHub OIDC ──> HashiCorp Vault (JWT Auth)
    │         ├── Read kv/data/CICD/<env>/akamai-cloud/primary ──> Inject LINODE_TOKEN
    │         └── Read kv/data/CICD/<env>/vultr-vps/primary ──> Inject VULTR_API_KEY
    │
    └── [Channel 3: Direct Tier-1 Cloud Federation]
         ├── GCP: Workload Identity Federation (WIF)
         └── Azure: Federated Identity Credentials
```

### 3.1 HashiCorp Vault Least-Privilege Policy

Vault grants time-bound, read-only leases scoped to specific environments and roles:

```hcl
# Vault Access Policy: Read-only access for UAT Akamai Cloud
path "kv/data/CICD/uat/akamai-cloud/primary" {
  capabilities = ["read"]
}

path "kv/metadata/CICD/uat/akamai-cloud/primary" {
  capabilities = ["read"]
}
```

GitHub Actions workflows bind strictly to repository, environment, and ref constraints:

```yaml
# .github/workflows/deploy-akamai.yml
jobs:
  provision:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write # Required for short-lived OIDC exchange
    steps:
      - name: Retrieve Vault Secrets
        uses: hashicorp/vault-action@v3
        with:
          url: https://vault.infra.internal:8200
          role: github-actions-platform-ops-toolkit-uat-akamai-oidc-bootstrap-primary
          method: jwt
          secrets: |
            kv/data/CICD/uat/akamai-cloud/primary LINODE_TOKEN | TF_VAR_linode_token
```

Sensitive tokens exist solely in runner memory and are never persisted to disk or logged.

---

Previous: [A Centralized IaC State Control Plane on AWS S3](02-unified-iac-state-on-s3.md) · Next: [Global Mesh Ingress Hardening and Cross-Repository Orchestration](04-global-mesh-and-cross-repo-orchestration.md) · [Back to series index](../../../../CN/content/02-iac-devops/multi-cloud-iac-mesh/README.md)

## Architecture Overview

```mermaid
flowchart LR
  Client["Multi-Platform Clients"] --> Edge["Edge / Gateway Router"]
  Edge --> Mesh["Zero-Trust Overlay Mesh"]
  Control["Self-Hosted Control Plane"] -. "Policy & Identity" .-> Edge
  Control -. "Topology Sync" .-> Mesh
```
