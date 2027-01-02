---
title: "Argo CD Application and Sync Model: Declarative State, Diff, and Convergence"
description: How does Argo CD take over delivery control?
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - gitops
---

# Argo CD Application and Sync Model: Declarative State, Diff, and Convergence

The core question this article answers:

How does Argo CD "take over delivery control"?

It does not care about Helm, Helmfile, or Chart internals.
It cares about: how state is declared, compared, and converged.

Content distilled into Part 03 from the original draft:
✅ 1. The Basic Model of an Application

The shared structure across all Application examples in the original text:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
spec:
  source:
  destination:
  syncPolicy:
```

In Part 03, this should be abstracted as:

Application ≠ an app

Application = a declaration of desired state

`source` / `destination` / `syncPolicy` are the three pillars of control.

✅ 2. Semantics of `automated sync` / `selfHeal`

From the original text:

```yaml
syncPolicy:
  automated:
    prune: true
    selfHeal: true
```

In Part 03, this is no longer just a "config snippet," but rather:

`automated sync` = continuous reconciliation mechanism

`selfHeal` = the system holds remediation authority

`prune` = resources outside the declaration are treated as anomalies

👉 This article focuses solely on:
"When does Argo CD take action?"

✅ 3. Do NOT Discuss Helm / Helmfile Here

In Part 03:

❌ Do not explain Helm

❌ Do not explain Helmfile

❌ Do not explain Chart sources

Because we have not entered the "rendering layer" yet.

Boundary Summary for Part 03

By the end of this article, readers should understand:

The core of Argo CD is not "deployment"—
it is continuously judging: does reality equal the declaration?

## Declarative Delivery and Verification Loop

```mermaid
flowchart LR
  Git["Git Declarative Source of Truth"] --> OIDC["Keyless OIDC Pipeline"]
  OIDC --> Infra["IaC / Ansible Infra Orchestration"]
  Infra --> Deploy["GitOps Canary Rollout & Health Gates"]
  Deploy --> Audit["Snapshot Retention & Verifiable Rollback"]
```
