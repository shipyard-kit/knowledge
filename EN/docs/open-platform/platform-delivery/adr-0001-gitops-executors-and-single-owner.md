---
title: "ADR-0001: Three GitOps Executors and Single Configuration Owner"
description: "Infrastructure spans three runtime planes: host OS, Docker Compose, and K3s/Kubernetes. Previously, the same configuration could be modified from multiple places (for example, host firewall rules written manually during provisioning with no repository source), making drift hard to detect and audit."
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - gitops
---

# ADR-0001: Three GitOps Executors and Single Configuration Owner

- Status: Accepted (2026-11-13)
- Scope: All ai-workspace-infra environments (SIT / UAT / PROD), rolled out first on new and replacement hosts
- Related: [SIT-K3S-V6 Host Replacement Checklist](../../../../internal/ops/platform-delivery/clusters/sit-k3s-v6/SIT-K3S-V6-换机执行清单.md), [Linux OS Three Operational Identities](../../../../internal/ops/platform-delivery/architecture/Linux-OS三类操作身份-最小实施草案.md), [K3s Role Responsibilities and Dependency Matrix](k3s-role-responsibilities-and-dependencies.md)

## Context

Infrastructure spans three runtime planes: host OS, Docker Compose, and K3s/Kubernetes. Previously, the same configuration could be modified from multiple places (for example, host firewall rules written manually during provisioning with no repository source), making drift hard to detect and audit.

## Decision

What we unify is the **GitOps governance standard**, not requiring the three tools to have identical capabilities:

> Git defines desired state → Executors reconcile → Observability observes → Audit tracks.

### 1. Three-Layer Executor Responsibilities

| Executor | Managed Target | Core Responsibilities |
| --- | --- | --- |
| Ansible Pull | Linux / VPS / Bare Metal | OS, SSH, Firewall, systemd, packages, host configuration, and host-level settings required for K3s installation |
| Doco CD | Docker / Docker Compose | Compose stacks, container services, image versions, environment configuration |
| Flux CD | K3s / Kubernetes | Helm Charts, Kustomize, K8s workloads, Operators |

No overlap: Ansible does not deploy container applications; Doco CD does not manage host OS configuration; Flux does not directly manage bare-metal OS.

### 2. Single Configuration Owner

| Management Layer | Single Configuration Owner |
| --- | --- |
| Host OS | Ansible Pull |
| Docker Compose | Doco CD |
| Kubernetes / Helm | Flux CD |
| Secrets | Vault / SOPS, adapted per environment |
| Metrics / Logs | vmagent / Vector |
| Infrastructure Provisioning | OpenTofu / Terraform |

**A single resource may have only one declarative configuration owner.** For example, on a K3s node, Ansible Pull owns the host OS and K3s installation (including `config.yaml`, sudoers, OS accounts, and host firewall), while Flux CD owns in-cluster resources; the two must never modify the same configuration.

### 3. Convergence Capability Boundaries (No Forced Parity)

- Ansible Pull: runs Playbooks periodically and can remediate host configuration drift.
- Doco CD: drives Compose / Swarm deployments from Git changes (polling or Webhook); it is not equivalent to a full runtime reconciliation controller.
- Flux CD: continuously reconciles declarative resources via Kubernetes controllers.

## Consequences and Constraints

- Hosts must not retain manual configuration without a repository source; any discovered drift is logged as a follow-up item and brought under the corresponding executor.
- doco-cd itself is installed by Ansible (a playbooks role, standalone Docker Compose), while the Compose applications it deploys are converged by Doco CD.
- Helm Charts are maintained solely in `ai-workspace-infra/artifacts` (`oci/charts`) and referenced by Flux; playbooks contains no Chart code.
- Architecture shape: GitOps Governance → three executors (Host / Compose / Kubernetes) → Central Observability & Audit, with no additional unified controller introduced.

## Implementation Records

- 2026-11-13 sit-k3s-v6: operator passwordless sudo and OS identities were delivered by Ansible via `vhosts/common` (playbooks#1013, #1014); Flux manages only in-cluster resources.
- 2026-11-13 sit-k3s-v6: manual firewall `sit-k3s-guard` was discovered (violating this ADR); Pod CIDR interfaces were temporarily permitted, pending migration into the playbooks firewall role with rules declared in GitOps.
