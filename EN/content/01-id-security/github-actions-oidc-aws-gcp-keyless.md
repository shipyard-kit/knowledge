---
title: "Keyless GitHub Actions Access to AWS and GCP via OIDC: Eliminating Long-Lived AK/SK"
description: Long-lived static cloud credentials are one of the most common security risks in CI/CD supply chains. This guide walks through integrating GitHub Actions OIDC federated identity with AWS IAM Roles and GCP Workload Identity Federation for end-to-end keyless deployments.
date: 2026-12-24
author: 潘海涛
cover: /content/01-id-security/assets/cover-github-oidc-aws-gcp.webp
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - OIDC
  - GitHub Actions
  - AWS
  - GCP
  - Zero Trust
---
## Why Must Long-Lived AK/SK Be Eliminated from CI/CD?

In traditional CI/CD setups, teams often store a broadly privileged AWS AccessKey or GCP Service Account JSON key inside GitHub Secrets. This approach has three fundamental flaws:
1. **Never expires**: Unless manually rotated, a leaked key remains valid indefinitely.
2. **Overly broad permissions**: Multiple repositories and branches frequently share the same key, making it impossible to distinguish PR previews from production releases.
3. **Blurry audit trails**: Cloud audit logs only show the same static account, making it hard to trace which specific workflow run triggered a change.

With **OIDC (OpenID Connect) federated identity**, GitHub Actions dynamically issues a short-lived JWT scoped to the repository, branch, environment, and commit SHA on every job run. The cloud provider validates the signature and exchanges it for temporary credentials valid for only tens of minutes—eliminating static keys completely.

## OIDC Keyless Authentication Flow

```mermaid
sequenceDiagram
  participant GHA as GitHub Actions Workflow
  participant OIDC as GitHub OIDC Provider
  participant Cloud as AWS STS / GCP STS
  participant Target as S3 State / Cloud Run / IAM

  GHA->>OIDC: Request job-specific OIDC JWT (repo / ref / env)
  OIDC-->>GHA: Return short-lived signed JWT
  GHA->>Cloud: AssumeRoleWithWebIdentity / ExchangeToken
  Cloud->>Cloud: Validate Trust Policy (exact org/repo and branch match)
  Cloud-->>GHA: Issue temporary credentials (auto-expire in 15–60 min)
  GHA->>Target: Execute Terraform / image push / service deploy
```

## Key AWS vs. GCP Configuration Comparison

| Dimension | AWS IAM OIDC | GCP Workload Identity Federation |
| --- | --- | --- |
| Trusted entity | IAM OIDC Identity Provider (`token.actions.githubusercontent.com`) | Workload Identity Pool + OIDC Provider |
| Least-privilege constraint | Trust Policy restricts `sub: repo:<org>/<repo>:ref:refs/heads/main` | Attribute Condition restricts `assertion.repository_owner` and `assertion.ref` |
| Temporary credential exchange | `aws-actions/configure-aws-credentials` calls STS | `google-github-actions/auth` exchanges for short-lived Access Token |
| One-time bootstrap | Delete root AK/SK immediately after initializing S3 Backend and Role | Revoke static JSON key immediately after initializing WIF Pool and Service Account |

## Engineering Pitfall Checklist

- **Never use wildcard `repo:org/*` for production write permissions**: Split read-only Plan roles from production Apply roles, and bind Apply roles strictly to `environment: production` or a protected main branch.
- **Write bootstrap as auditable, idempotent code**: Immediately verify that old static keys are revoked after initialization, and ensure all subsequent multi-cloud pipelines rely solely on OIDC.

## Further Reading (Solutions & Workshops)

- [GCP Cloud IaC Solution: Bootstrap OIDC and Multi-Cloud Landing Zone Onboarding](/docs/open-platform/solutions/gcp-oidc-bootstrap-solution/)
- [Six-Cloud Unified IaC Pipeline: Bootstrap, Accounts, Resources, and Teardown Design](/docs/open-platform/multi-cloud-iac-unified-pipeline-design/)
- [Workshop 01: Hands-On AWS × GitHub OIDC One-Time Keyless Bootstrap](/blogs/06-workshops/id-security-workshop-01-AWS-Global-Bootstrap-Terraform-Backend-GitHub-OIDC/)
