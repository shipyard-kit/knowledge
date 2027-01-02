---
title: "Multi-Cloud Multi-Environment Docker + GitOps + Vault Automated Delivery Practices"
description: As modern applications grow across multi-cloud architectures, managing release workflows efficiently and securely across **multiple environments (UAT, Prod, etc.)** becomes a major challenge. In a recent engineering refactor, we built a highly automated, security-hardened delivery system powered by GitHub Actions.
entity: open-platform
doc_type: reference
lang: en
status: published
slug: 2026-07-30-tech-sharing-multi-cloud-gitops
tags:
  - open-platform
  - multi-cloud
  - gitops
---

# Multi-Cloud Multi-Environment Docker + GitOps + Vault Automated Delivery Practices

As modern applications grow across multi-cloud architectures, managing release workflows efficiently and securely across **multiple environments (UAT, Prod, etc.)** becomes a major challenge. In a recent engineering refactor, we built a highly automated, security-hardened delivery system powered by GitHub Actions.

This article walks through the 4 most representative core pipelines under `.github/workflows` in our repository, dissecting how **Docker + GitOps + HashiCorp Vault** combine into a smooth multi-cloud delivery experience.

---

## 🎯 Core Architecture and Design Principles

Our goal is to eliminate "manual ops" and "black-box environments" by enforcing three principles:
1. **Single Source of Truth**: Following GitOps, every application version and dependency running in an environment must be declared 100% in Git.
2. **Zero Trust & Centralized Secrets**: Abandon static long-lived tokens; distribute short-lived dynamic credentials via HashiCorp Vault and OIDC.
3. **Immutable Infrastructure**: Use Docker tags to guarantee that the exact same artifacts flow across every cloud environment.

---

## 🧠 Deep Dive into Core Workflows

### 1. `auto-gitops-tags-update`: The Hub for GitOps State Write-Back
> **Pain point**: Traditional CI builds and pushes an image to a registry, then directly calls server APIs to trigger updates—leaving the Git repository unaware of what version is actually running and making rollbacks hard.

This workflow embodies pure GitOps:
- **Mechanism**: After a new application image is built, the pipeline never connects directly to production servers. Instead, it automatically commits an update to the infrastructure repository config (e.g., via kustomize or a YAML parser, replacing the Image Tag in the environment manifest with the newly built immutable tag).
- **Benefit**: Every version upgrade is a standard Git commit. Who upgraded which environment to which version and when is completely transparent, and even rollback is simply `git revert`—truly achieving **state in Git, deployment by pull**.

### 2. `daily-main-snapshot.yaml`: A Solid Baseline Artifact Foundation
> **Pain point**: Without systematic periodic integration, merged branches accumulate hidden conflicts, and neglected code breaks builds on release eve.

- **Mechanism**: Runs automatically every midnight, pulls the latest code from main, executes full integration tests, and forcibly builds a batch of immutable Docker tags named `snapshot-YYYYMMDD`.
- **Benefit**: Provides stable "snapshots" ready to pull for multi-cloud environments at any time. Whether spinning up temporary load-test environments, bisecting historical issues, or promoting downstream to UAT, teams can pin an exact Daily Snapshot Tag and ensure every cloud node pulls byte-for-byte identical artifacts.

### 3. `cron-rotate-domain-tls-certs.yaml`: Zero-Trust Architecture in Practice
> **Pain point**: Managing HTTPS certificates on gateway nodes across multiple clouds is a nightmare. Manual issuance and copying not only invites outage-causing expirations but also exposes sensitive key material in transit.

This is the deepest integration of **Vault** in the entire system. The pipeline completely automates issuance and rotation of wildcard ACME certificates (e.g., 90-day Let's Encrypt certs):
- **Seamless JWT Auth**: Eliminates plaintext Vault tokens. GitHub Actions uses its native OIDC identity to request authorization from Vault; Vault verifies the request comes from a trusted repository and trusted branch (strictly restricted to `main`) and issues a short-lived scoped token.
- **Automated Rotation & Secure Storage**: Inside an isolated container, the pipeline calls the Cloudflare DNS API to verify domain ownership and issue the new certificate, then immediately runs `vault kv put kv/CICD/domains/...` to store it in Vault.
- **Benefit**: CI runners leave no trace and never touch live edge gateways. Every multi-cloud gateway node simply watches its Vault certificate path and hot-reloads the new cert within seconds.

### 4. `platform-ops.yaml`: Multi-Cloud Orchestration Brain
> **Pain point**: How do you flexibly coordinate infrastructure scheduling across cloud providers, DNS traffic cutovers, and consistent bring-up of multiple components?

This is the main entry point and bus of our architecture—a highly modular, parameterized orchestrator.

![GitHub Actions - platform-ops topology](../assets/platform-ops-workflow.png)

- **Mechanism**: Rather than compiling business code, it chains deployment actions across multiple environment topologies to perform "ops-grade tasks." For example, reacting to upstream build artifacts or GitOps tag updates, it deploys remote host probes (Deploy Monitor Agent), executes database migration scripts (Database Init), and shifts DNS traffic weights precisely (Switch DNS).
- **Security Gating**: Strict **gating** checks are enforced here. Custom validators forbid unaudited inline Shell code inside `run:` steps; all logic must live in tracked, reviewed repository scripts to prevent supply-chain poisoning.

### 5. From IaC to Monitoring: Unified All-in-One Distribution
Through `platform-ops.yaml`, we not only automate upper-layer service releases but also bring **observability agent** distribution into the exact same lifecycle.

![UAT Unified Console Overview](../assets/uat-console.png)

Combining Ansible Playbooks with GitHub Actions matrix concurrency, whenever a new node joins or an environment is initialized, the pipeline automatically deploys Node Exporter, Process Exporter, and the log collection pipeline.

````carousel
![Node Exporter global resource overview](../assets/node-exporter.png)
<!-- slide -->
![Process Exporter process treemap topology](../assets/process-exporter-treemap.png)
<!-- slide -->
![Process-level fine-grained memory and CPU time-series metrics](../assets/process-exporter-metrics.png)
````

This "same-source delivery" strategy guarantees: **wherever business services run, monitoring coverage follows**, eliminating blind spots caused by topology drift.

---

## 🔮 Future Roadmap

Thanks to the highly pluggable design of `platform-ops.yaml`, we can rapidly extend it with more advanced operational capabilities:
1. **Smooth Multi-Cloud Traffic Migration**: Pair cross-cloud node orchestration with weighted DNS canarying for seamless, hot migrations between cloud providers.
2. **Automated Pre-Release Load Testing**: Hook K6 or JMeter into pre-production pipeline stages using ephemeral load-generator nodes for continuous performance baselining.
3. **Automated Cross-Region DR Drills**: Leverage Vault's active/standby isolation to periodically simulate cross-region data and traffic failovers via GitHub Actions.
4. **Chaos Engineering**: Introduce Chaos Mesh or Gremlin during off-peak windows to inject network latency, pod crashes, and similar faults into test networks (or isolated prod zones), verifying self-healing against our existing monitoring probes.

## 🛡️ Core Lesson: Securely Fusing Vault and CI

Our biggest takeaway from this effort is **stripping out GitHub Secrets and going all-in on Vault OIDC**:
1. **Unified Lifecycle**: Sensitive environment configs (database passwords, DNS tokens, cloud provider credentials) are no longer scattered across GitHub Settings; everything is audited and rotated centrally in Vault.
2. **Fine-Grained Blast-Radius Control**: For example, the certificate rotation job receives a Vault token scoped exclusively to `kv/CICD/domains`, and the token expires the moment the job ends. Even a log leak cannot be exploited.

## 💡 Closing Thoughts & Open-Source Ecosystem

Achieving this frictionless "flow" didn't happen overnight. **Supporting it behind the scenes is our highly decoupled, modular infrastructure ecosystem** (under the `ai-workspace-infra` organization):

- **[platform-ops-toolkit](https://github.com/ai-workspace-infra/platform-ops-toolkit)**: The AI-driven core brain for migration and platform operations.
- **[gitops](https://github.com/ai-workspace-infra/gitops)** / **[playbooks](https://github.com/ai-workspace-infra/playbooks)** / **[iac_modules](https://github.com/ai-workspace-infra/iac_modules)**: The "troika" that cleanly separates environment manifests, configuration management (Ansible), and multi-cloud infrastructure (Terraform/Pulumi) from business code.
- **[observability.svc.plus](https://github.com/ai-workspace-infra/observability.svc.plus)**: End-to-end observability integrating OpenTelemetry, Prometheus, and Loki.
- **[postgresql.svc.plus](https://github.com/ai-workspace-infra/postgresql.svc.plus)**: Production-grade database component featuring vector search, tokenization, high availability, and secure TLS tunneling.
- Plus **artifacts** for artifact distribution, **diagram-generator** for topology diagrams, and more...

This **"small, cohesive, loosely coupled"** multi-repo strategy lets our platform ops pipeline compose IaC, foundational components, and application code like building blocks.

---

## 🤖 AI Enablement: Exponential Velocity Gains

Under traditional software engineering estimates, planning, writing, and debugging a **10+ repository infrastructure pipeline spanning Ansible, Terraform, GitHub Actions, Vault, TLS, and OpenTelemetry** would take a senior DevOps engineer at least **2 to 3 months** full-time.

Yet in this refactor, **through deep pair-programming with AI agents (Agentic Coding)**:
- Architectural modeling and IaC modular refactoring
- Hardening and debugging automated pipelines (such as TLS rotation and Vault zero-trust integration)
- Authoring and strictly testing complex Bash/Python gating scripts

**The total development time to hit the entire milestone dropped to just a few weeks—or even days!** AI agents didn't just shoulder tedious YAML authoring and syntax fixing; when confronted with thorny CI/CD issues (cross-cloud OIDC auth failures, directory traversal permissions, etc.), they autonomously analyzed logs, traced call chains, and delivered PR-ready fixes.

This **Docker (runtime) + GitOps (state) + Vault (security) + GitHub Actions (orchestration) + AI Agent (engineering brain)** stack let us leave the fragility of manual ops behind and turn multi-cloud operations into an automated symphony.
