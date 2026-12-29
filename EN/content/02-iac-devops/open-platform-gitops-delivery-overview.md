---
title: "Open Platform GitOps Delivery Architecture Overview: Terraform, Ansible, and k3s Working Together"
description: How Open Platform integrates Terraform/OpenTofu infrastructure provisioning, Ansible host and cluster bootstrapping, and Argo CD/GitOps continuous delivery into a loosely coupled, auditable, rebuildable cloud-neutral delivery chain.
date: 2026-12-26
author: 潘海涛
cover: /content/02-iac-devops/assets/cover-open-platform-gitops-overview.webp
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - GitOps
  - Terraform
  - Ansible
  - k3s
  - Open Platform
---
## Why Decouple Infrastructure, Node Configuration, and Application Delivery?

In lean operations teams, the two most common failure modes are: relying entirely on manual SSH and ad-hoc scripts (unreproducible on a fresh machine), or cramming every layer into a single tool (e.g., managing container app configs in Terraform, or using Ansible as a continuous release engine), which leads to drift and painful rollbacks.

In Open Platform, each layer has crisp ownership boundaries: **Terraform / OpenTofu manages cloud resources and network topology, Ansible manages host baselines and k3s/edge role orchestration, and GitOps (Argo CD / Helm) continuously reconciles in-cluster applications**. Every layer shares the same keyless OIDC authentication and Vault secrets source of truth.

## Three-Layer Declarative Delivery Pipeline

```mermaid
flowchart LR
  Git["Git Repos (Infra / Roles / Manifests)"] --> OIDC["GitHub Actions OIDC<br/>Short-Lived Federated Credentials"]
  OIDC --> TF["L1 Terraform / OpenTofu<br/>VPC / DNS / S3 State / Cloud Hosts"]
  TF --> ANS["L2 Ansible Roles<br/>Host Baseline / k3s / Vault / Edge Nodes"]
  ANS --> ARGO["L3 GitOps (Argo CD / Helm)<br/>Continuous App Reconciliation & Canary Rollouts"]
  Vault["HashiCorp Vault KV v2"] -.-> ANS
  Vault -.-> ARGO
```

| Delivery Layer | Core Tools | Scope | State & Rollback Mechanism |
| --- | --- | --- | --- |
| **L1 Infrastructure** | Terraform / OpenTofu | Multi-cloud account bootstrap, VPC, security groups, object storage, DNS, and managed resources | Unified S3 Remote State + State Lock, gated by PR Plan review |
| **L2 Host & Cluster Base** | Ansible | OS hardening, WireGuard/Overlay, k3s control plane, edge nodes, and database baseline | Idempotent Roles + grouped Inventory; fresh hosts bootstrap from scratch |
| **L3 App Continuous Delivery** | Argo CD / Helm / Flagger | Microservice deploys, config rendering, progressive canary rollouts, and auto-rollback | Git main branch as single declared truth; health probe failures auto-revert |

## Four Hard Constraints for Engineering Delivery

1. **No production hotfixes bypassing Git**: After any emergency recovery, write the change back to declarative config the same working day to prevent drift.
2. **Decouple infrastructure and application repositories**: Connect infra orchestration repos and app repos through explicit contracts (OIDC Roles, Vault paths, standard image tags).
3. **Built-in cold-start rebuild capability**: Every core environment (UAT / SIT / PROD) must be rebuildable from scratch with data restore following a standard runbook.
4. **Verification first**: Require static validation, Plan Diff review, and smoke probes before merging pipelines.

## Further Reading (Architecture Docs & Whitepapers)

- [Open Platform Delivery Architecture Overview](/docs/open-platform/platform-delivery/openplatform-delivery-architecture/)
- [Multi-Cloud Platform Engineering Technical Whitepaper](/docs/whitepapers/multi-cloud-platform-engineering-whitepaper/)
- [Open Platform Deployment and Runbook Guide](/docs/open-platform/ops-toolkit/02-delivery-and-orchestration/prod-selfhost-mainline-status/)
- [XConnect GitOps + Flagger Canary Release Checkpoints Whitepaper](/docs/xconnect/docs/runbooks/2026-12-24-xconnect-gitops-flagger-canary-api-checkpoints/)
