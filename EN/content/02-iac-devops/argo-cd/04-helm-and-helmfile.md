---
title: Managing Helm and Helmfile with Argo CD
description: Part 04 of the Argo CD series focuses on a concrete engineering question—once Argo CD takes over state convergence, how is the desired state of Kubernetes applications actually generated?
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - gitops
---

# Managing Helm and Helmfile with Argo CD

## When Helm Alone Is No Longer Enough to Describe System Structure

> This is Part 04 of the Argo CD series, focusing on a very concrete engineering question:  
> **Once Argo CD has taken over "state convergence," how is the desired state of Kubernetes applications actually generated?**

---

## 1. Where This Article Fits in the Series

In the previous article (`03-application-and-sync-model.md`), we established that:

- Argo CD's core responsibility is **continuously judging and converging state**
- It does not care "how state is executed," only "whether state matches"

That naturally leads to the next question:

> **Where do those "desired-state YAML manifests" actually come from?**

Helm and Helmfile are the two key mechanisms Argo CD supports at the "state generation layer."

---

## 2. Helm's Real Role in Argo CD

In the context of Argo CD, Helm is no longer a "deployment tool."

Its role is deliberately compressed down to a single job:

> **Given input parameters, generate a set of declarative Kubernetes resources.**

Argo CD does only two things:

1. Invoke Helm (or Helmfile) to generate manifests  
2. Run diff, sync, and self-heal on the generated output

Understanding this is the prerequisite for drawing clean boundaries between Helm and Helmfile.

---

## 3. Three Helm Usage Modes (Clear Layering)

In real-world engineering, Argo CD manages Helm in three main modes.

---

### 1. Charts in a Helm Repository (Component Level)

This is the most standard and easiest mode to govern.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: mysql
  namespace: argocd
spec:
  project: default
  source:
    chart: mysql
    repoURL: https://charts.onwalk.net
    targetRevision: 9.21.2
    helm:
      releaseName: mysql
  destination:
    server: "https://kubernetes.default.svc"
    namespace: itsm-dev-db
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

Best suited when:

- Charts are treated as "stable artifacts"
- `values` are strictly parameter inputs
- Versions are explicitly pinned via `targetRevision`

This is component-level delivery, ideal for databases, middleware, and foundational services.

### 2. Helm Charts in a Git Repository (Application Level)

When the Helm Chart itself is part of the application codebase, this mode is commonly used.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: redis
  namespace: argocd
spec:
  project: default
  source:
    path: helm/redis
    repoURL: https://github.com/svc-design/gitops.git
    targetRevision: main
  destination:
    server: 'https://kubernetes.default.svc'
    namespace: itsm-dev
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

Best suited when:

- The Chart is tightly coupled to the application lifecycle
- It is not intended as a generic reusable artifact
- Code review and iterative versioning matter most

This is application-level delivery, common for internal services.

### 3. Helmfile (System Level — the Inflection Point)

When a system consists of multiple Charts and environment differences become significant, plain Helm starts to break down:

- `values.yaml` files proliferate
- Relationships between Charts cannot be expressed
- Environment differences devolve into copy-pasted directories

Helmfile exists precisely to solve this class of problems.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: itsm
  namespace: argocd
spec:
  project: default
  source:
    path: helmfiles/itsm
    repoURL: https://github.com/svc-design/gitops.git
    targetRevision: main
  destination:
    server: 'https://kubernetes.default.svc'
    namespace: itsm-dev
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

Here:

- Helmfile describes the system structure
- Charts are simply components within that system
- Environment differences are expressed uniformly via Helmfile environments

This is system-level delivery.

## 4. How Argo CD Integrates Helmfile (CMP Plugin)

Argo CD does not ship built-in Helmfile support; instead it integrates through a **Config Management Plugin (CMP)**.

This design is an intentional boundary choice.

### Helmfile Plugin Configuration Example

The following configuration demonstrates the complete way to enable the Helmfile plugin in Argo CD:

```yaml
repoServer:
  extraContainers:
    - name: helmfile
      image: ghcr.io/helmfile/helmfile:v0.157.0
      command: ["/var/run/argocd/argocd-cmp-server"]
      env:
        - name: HELM_CACHE_HOME
          value: /tmp/helm/cache
        - name: HELM_CONFIG_HOME
          value: /tmp/helm/config
        - name: HELMFILE_CACHE_HOME
          value: /tmp/helmfile/cache
        - name: HELMFILE_TEMPDIR
          value: /tmp/helmfile/tmp
      securityContext:
        runAsNonRoot: true
        runAsUser: 999
      volumeMounts:
        - mountPath: /var/run/argocd
          name: var-files
        - mountPath: /home/argocd/cmp-server/plugins
          name: plugins
        - mountPath: /home/argocd/cmp-server/config/plugin.yaml
          subPath: helmfile.yaml
          name: argocd-cmp-cm
        - mountPath: /tmp
          name: helmfile-tmp
  volumes:
    - name: argocd-cmp-cm
      configMap:
        name: argocd-cmp-cm
    - name: helmfile-tmp
      emptyDir: {}
configs:
  cmp:
    create: true
    plugins:
      helmfile:
        allowConcurrency: true
        discover:
          fileName: helmfile.yaml
        generate:
          command:
            - bash
            - "-c"
            - |
              if [[ -v ENV_NAME ]]; then
                helmfile -n "$ARGOCD_APP_NAMESPACE" -e $ENV_NAME template --include-crds -q
              elif [[ -v ARGOCD_ENV_ENV_NAME ]]; then
                helmfile -n "$ARGOCD_APP_NAMESPACE" -e "$ARGOCD_ENV_ENV_NAME" template --include-crds -q
              else
                helmfile -n "$ARGOCD_APP_NAMESPACE" template --include-crds -q
              fi
        lockRepo: false
```

Key takeaways:

- Argo CD only invokes the plugin to generate manifests
- Helmfile semantics are preserved intact
- Control remains centralized in Argo CD's diff / sync loop

## 5. Relationship Between Auto-Sync and Helm / Helmfile

In all three modes above, automated sync is typically enabled:

```yaml
syncPolicy:
  automated:
    prune: true
    selfHeal: true
```

This means:

- Helm / Helmfile is only responsible for "generating desired state"
- Argo CD is responsible for "keeping actual state aligned"

If you want manual control over release pacing, disable it explicitly:

```yaml
syncPolicy: {}
```

Whether auto-sync is enabled is not a Helm / Helmfile question—it is a release policy question, covered in later chapters.

## 6. Summary: Clear Separation of Responsibilities

At this point we can state a clear engineering judgment:

- **Helm**: renders a component
- **Helmfile**: renders a system
- **Argo CD**: continuously converges the rendered output

When all three stick to their respective roles, GitOps does not degenerate into an automated YAML runner.

## References

- Argo CD Official Documentation: https://argo-cd.readthedocs.io/en/stable/
- Getting Started with Argo CD: https://argo-cd.readthedocs.io/en/stable/getting_started/
- Deploying Helm Charts using Argo CD and Helmfile: https://christianhuth.de/deploying-helm-charts-using-argocd-and-helmfile/

---

### Closing Note

**Not a single line** of the original content was dropped—  
it simply evolved from a "working tutorial" into:

> **The Helm / Helmfile installment of the Argo CD series.**

## Declarative Delivery and Verification Loop

```mermaid
flowchart LR
  Git["Git Declarative Source of Truth"] --> OIDC["Keyless OIDC Pipeline"]
  OIDC --> Infra["IaC / Ansible Infra Orchestration"]
  Infra --> Deploy["GitOps Canary Rollout & Health Gates"]
  Deploy --> Audit["Snapshot Retention & Verifiable Rollback"]
```
