---
title: Cloud Infrastructure DevSecOps Baseline Methodology
description: Modern cloud systems far exceed the boundary of any single security tool. True security is never a passive patch like adding a few scan rules or one more firewall—it is an invisible thread running through the entire infrastructure lifecycle, from the moment IaC is written to dynamic credential issuance, proxied ops access, and automated logging.
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - gitops
---

# Cloud Infrastructure DevSecOps Baseline Methodology

Modern cloud systems far exceed the boundary of any single security tool. True security is never a passive patch like "adding a few scan rules" or "deploying one more firewall"—it is an **invisible thread running through the entire infrastructure lifecycle**: from the moment IaC is written, to dynamic credential issuance, proxied operational access, and automated collection of every log...

**Security must happen naturally, rather than relying on human memory and habits.**

That is the essence of DevSecOps:

> **Make security the default behavior of the system, not a deliberate action of humans.**

---

## The Minimal Closed Security Loop for DevSecOps

Distill security capabilities into core pillars that are **cross-cloud, self-hostable, and reproducible**, forming a complete DevSecOps loop:

```text
IaC → Identity → Credentials → Ops Access → Audit → Continuous Verification
```

The goal is a security system that:

- Does not depend on any single cloud vendor's proprietary features
- Is portable across environments
- Applies uniformly across AWS, GCP, Alibaba Cloud, VPS, and on-prem IDC.

---

## 🅐 IaC Security: Security Starts in Config, Not After an Incident

Almost every cloud security incident—from publicly exposed S3 buckets to misconfigured CIDRs and overly permissive security groups—is fundamentally a **configuration accident**.

That tells us:

> **IaC security is not about inspection—it is about reasonability.**

Three practices must therefore be **mandatory**:

### 1. Static Scanning (`tflint` / `tfsec` / `checkov`)

Stop configuration files from "quietly rotting" by catching early:

- Missing encryption  
- Exposed ports  
- Unbounded resources  
- High-risk defaults  

### 2. Terraform Plan Audits

A Plan is a **mathematical proof** of the target state.

Only this workflow keeps infrastructure evolution transparent:

```text
Plan → Review → Apply
```

### 3. GitHub Environments + Branch Protection

- Block direct pushes to `main`
- Require approvals for all environments
- Ensure Plans are reviewable

This turns "major accidents" into **structurally impossible events**.

> **IaC is the starting point of the entire security chain; no downstream control can compensate for an inherently broken configuration.**

---

## 🅑 Identity: The Root of Security Belongs to the Enterprise, Not the Cloud Vendor

If each cloud maintains its own identity system, you can never achieve:

- Cross-cloud auditing  
- Unified permission governance  

Follow one core principle:

> **The organization/operator owns the IdP; cloud vendors act only as downstream consumers.**

### Downstream Identity Mapping

- AWS: IAM Identity Center  
- GCP: Cloud Identity  
- Alibaba Cloud: RAM  
- Self-hosted / VPS / IDC: Directly use the organization's IdP  

### Recommended Self-Hosted IdPs

- Keycloak  
- Zitadel  
- Authentik  

This ensures:

> **"Who is accessing the system" has a single source of truth across multiple clouds.**

---

## 🅒 Credentials: Every Permission Is Ephemeral, Keys Never Touch Disk

Long-lived AccessKeys are the biggest toxin in cloud environments:

- Easy to leak  
- Hard to revoke  
- Impossible to trace precisely  

**Every credential must be short-lived, auto-rotated, and revocable.**

### Recommended Practices by Environment

- AWS: STS AssumeRole  
- GCP: Workload Identity Federation  
- Alibaba Cloud: RAM + STS AssumeRole  
- Self-hosted / VPS / IDC:
  - Vault Dynamic Secrets  
  - SPIFFE / SPIRE  
  - JWT STS  

> **Short-lived credentials are a pivotal step from ad-hoc security to engineered security.**

---

## 🅓 Ops Access: Zero SSH, Taking Humans Out of Production

SSH, port 22, and synced private keys represent the **biggest security blind spot** in modern systems.

True DevSecOps demands:

> **Human host access must pass through a controlled proxy, and every action must be auditable.**

### Practical Solutions

- AWS: SSM Session Manager  
- GCP: IAP + OS Login  
- Alibaba Cloud: Cloud Assistant / Bastion Host  
- Self-hosted / VPS / IDC:
  - Teleport  
  - WireGuard  
  - Audited Bastion  

With an Access Proxy:

> "A human entering a server" stops being a black box and becomes an event record with identity, timestamp, and context.

---

## 🅔 Audit: Unified Logs + OTel Is the True Cornerstone of Multi-Cloud Security

Every cloud uses a different log schema. Without normalization:

> **Cross-cloud events can never be correlated.**

CloudNeutral uses **OpenTelemetry (OTel)** as the minimal common abstraction layer:

- AWS: CloudTrail → S3 → OTel Collector  
- GCP: Audit Logs → GCS → OTel Collector  
- Alibaba Cloud: ActionTrail → OSS → OTel Collector  
- Self-hosted / VPS / IDC: Vector / OTel → S3 / MinIO  

> Cloud logs are only **signal sources**; the real audit system must belong to the organization.

---

## 🅕 Continuous Verification: Every Config Must Be Scannable, Auditable, and Explainable

IaC security is driven entirely by **open-source tooling**:

- `tflint`  
- `tfsec`  
- `checkov`  
- `OPA / Conftest`  
- Terraform Plan audits  

This means:

> **IaC security is inherently portable.**

Whether running on AWS, GCP, or Alibaba Cloud, the underlying toolchain remains identical.

---

## Why This Is the "Minimal Yet Complete" DevSecOps Model

These capabilities satisfy two requirements simultaneously:

1. **Consistent implementation across clouds**
2. **Full reproducibility in self-hosted IDC / VPS environments**

The security chain closes as:

```text
IaC → Identity → Credentials → Ops Access → Audit → Continuous Verification
```

The outcomes are immediate:

- Security is free from cloud vendor lock-in  
- Cloud migration becomes routine  
- VPS / IDC is no longer a weak link  
- Any single cloud outage allows seamless failover  
- DevSecOps is enforced by structure rather than human memory  

That is the core ethos of **Cloud-Neutral**:

> **Security is a capability reproducible in any environment, not an exclusive feature of a specific cloud vendor.**

---

## Cross-Cloud / Self-Hosted Capability Comparison Table

| Capability | Cross-Cloud? | Reproducible Self-Hosted? | Why It Matters |
|---|---|---|---|
| Unified IdP | ✔ | ✔ | The "root" of the DevSecOps permission tree |
| Ephemeral credentials | ✔ | ✔ | Keys stay off disk; static keys eventually leak |
| Zero SSH | ✔ | ✔ | Eliminates the largest opaque entry point |
| Unified log format | ✔ | ✔ | Enables cross-cloud audit, forensics, and correlation |
| Scannable / auditable / verifiable IaC | ✔ | ✔ | IaC is where incidents most often originate |

---

## Further Reading (Series Topics)

- Goodbye AccessKey: Keyless CI/CD with GitHub Actions OIDC
- Artifact Security in DevSecOps: Why Vulnerability Scanning Must Move Left into CI
- Goodbye AccessKey: Keyless Runtime Permissions on EC2 / k3s with kube2iam  
- Goodbye AccessKey: Pod-Level Keyless Runtime Permissions with EKS OIDC / IRSA  
- When Delivery Is Already Secure: DevSecOps Must Sink Deeper  
- CloudNeutral Multi-Cloud IaC in Practice: Managing Cloud Resources Safely and Sensibly

## Generational Upgrade Evidence Navigation

This article continues to serve as the DevSecOps methodology; for concrete deployment/migration phases, treat the org-level [Selfhost Control Plane Deployment and Core Data Migration Whitepaper](https://github.com/ai-workspace-services/.github/blob/main/docs/control-plane-deployment-and-migration.zh.md) as the single procedural entrypoint. For runtime baselines, deployment receipts, historical incidents, restore drills, and real regression cases across V2→V3, V3→V4, and V4→V5, see [V4→V5 Baseline and Upgrade Retrospective](17-prod-v4-v5-baseline-and-upgrade-retrospective.md); that index links to round-by-round facts without duplicating procedures or acting as a config source.

## Declarative Delivery and Verification Loop

```mermaid
flowchart LR
  Git["Git Declarative Source of Truth"] --> OIDC["Keyless OIDC Pipeline"]
  OIDC --> Infra["IaC / Ansible Infra Orchestration"]
  Infra --> Deploy["GitOps Canary Rollout & Health Gates"]
  Deploy --> Audit["Snapshot Retention & Verifiable Rollback"]
```
