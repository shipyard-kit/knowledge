---
title: Reference Index and PDF Compilation Plan
description: Source index covering multi-cloud whitepapers, overall architecture, disaster recovery, four-repo contracts, shared engineering standards, safe database operations, three-tier permissions, CMDB, AI Workspace, OrbStack validation of 10 core services, performance tuning specs, and acceptance archives.
entity: open-platform
doc_type: reference
lang: en
slug: index
status: published
tags:
- docs
- reference
- multi-cloud
- pdf
---

# Reference Index and PDF Compilation Plan

This page is the editable index of reference materials supporting multi-cloud platform engineering whitepapers, overall architecture reviews, and future PDF compilation. Entries are grouped by topic, prioritizing links to real files in this repository; cross-repository entries use GitHub links pinned to fixed `origin/main` SHAs for source version verification. Implementation-plan entries do not imply that features or runtime acceptance are complete.

GitHub organization entrypoint: [ai-workspace-infra](https://github.com/ai-workspace-infra).

## PDF Compilation Rules

### Chinese Main Volume

The Chinese whitepaper and overall architecture chapters form the main volume in the following order:

1. [Multi-Cloud Platform Engineering Technical White Paper (Chinese)](multi-cloud-platform-engineering-whitepaper.zh.md)
2. [Multi-Cloud Hybrid / Selfhost / Serverless Orchestrator Architecture Plan](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/10-multi-cloud-orchestrator-architecture.md)
3. [Multi-Cloud Identity Bootstrap and State Contract](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/11-cloud-oidc-bootstrap-contract.md)
4. [Cloud OIDC Bootstrap: Operations TLDR](../../content/04-infra-platform/public-cloud-iaas/cloud-oidc-bootstrap-tldr.md)
5. [Platform Operations Center and Daily Snapshot Release Acceptance Architecture](../design/platform-operations-daily-snapshot.md)

The five items above are main-volume body chapters, not substituted by index entries or link lists. The English whitepaper is an independent edition and is not interleaved into the Chinese volume: [Multi-Cloud Platform Engineering Technical White Paper (English)](multi-cloud-platform-engineering-whitepaper.en.md).

### Appendix Sources

Hybrid deployment and DR guides, four-repo contracts, shared engineering standards, and topic indexes serve as appendix sources. Appendices must preserve original titles, languages, and source versions; if an export tool only snapshots links, source files must be fed into the same export input before generating the PDF—printing a page of links must never be claimed as full body content.

### Current Export Capability

This repository currently provides Markdown sources, document directories, and the content-service/Portal rendering pipeline; no dedicated Markdown-to-PDF script, Make target, or registered PDF export command was found during verification. Complete PDF export therefore remains a **pending capability**: tools, fonts, Mermaid/code-block rendering, and compilation order must be registered in a defined export environment before execution. This page prepares source order and version records only—it does not claim a PDF has been generated or that a runnable export command already exists.

## Deployment Profile Topic Archive

- [Proxy Server Three Deployment Profiles and Control-Plane Boundaries](proxy-server-deployment-profiles.md) · [English](../../../EN/docs/reference/proxy-server-deployment-profiles.md): verbatim archive of GitOps PR #428, pinned to `4c965e657441140c65ae50cfaa52b2c2647571f1`; documentation archive only, does not alter the main-volume baseline or represent production acceptance.

## Source Version Records

- **knowledge**: local worktree `feat/ai-gateway-home-lab-practical-doc`, baseline `6765f91b39a3911298c41eb694159ad449710611`; this page and several source files have uncommitted local edits that must be pinned to a commit or snapshot before export.
- **platform-ops-toolkit**: `origin/main@14560c07dd6e57131ce5c34ac9996ee3c73ab86b`.
- **gitops**: `origin/main@f95197ef8e8078748f0b8471f9fe9aabd47cc0b7`.
- **iac_modules**: `origin/main@50ae2e67811cf54acedd47450f96dd02991be6b3`.
- **playbooks**: `origin/main@bde23b1f96668b850e1bcfaac1064bf029e6191a`.
- **xworkspace-core-skills**: `origin/main@0ece30c9aca907323b6bfbdf7d9995afe75d7916`.

## Technical Research Whitepapers

- [Feature Environments, End-to-End Traffic Lanes, and Progressive Delivery for Lightweight Full-Stack Systems](feature-environments-traffic-lanes-k3s-whitepaper.zh.md): environment boundaries × version lanes × release strategies, covering cost, cluster count, and V5 Selfhost evolution; status: research recommendation.

## 1. Whitepapers and Overall Architecture

| # | Title | Language | Source Version | File or Link |
| ---: | --- | --- | --- | --- |
| 1 | Multi-Cloud Platform Engineering Technical White Paper (ZH) | zh | knowledge working tree | [docs/reference/multi-cloud-platform-engineering-whitepaper.zh.md](multi-cloud-platform-engineering-whitepaper.zh.md) |
| 2 | Multi-Cloud Platform Engineering Technical White Paper | en | knowledge working tree | [docs/reference/multi-cloud-platform-engineering-whitepaper.en.md](multi-cloud-platform-engineering-whitepaper.en.md) |
| 3 | Multi-Cloud Hybrid / Selfhost / Serverless Orchestrator Architecture Plan | zh | knowledge working tree | [content/.../10-multi-cloud-orchestrator-architecture.zh.md](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/10-multi-cloud-orchestrator-architecture.md) |
| 4 | Multi-Cloud Identity Bootstrap and State Contract | zh | knowledge working tree | [content/.../11-cloud-oidc-bootstrap-contract.zh.md](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/11-cloud-oidc-bootstrap-contract.md) |
| 5 | Cloud OIDC Bootstrap: Operations TLDR | zh | knowledge working tree | [content/.../cloud-oidc-bootstrap-tldr.zh.md](../../content/04-infra-platform/public-cloud-iaas/cloud-oidc-bootstrap-tldr.md) |
| 6 | Platform Operations Center and Daily Snapshot Release Acceptance Architecture | zh | knowledge working tree | [docs/design/platform-operations-daily-snapshot.zh.md](../design/platform-operations-daily-snapshot.md) |

## 2. Hybrid Deployment, Disaster Recovery, and Runtime

| # | Title | Language | Source Version | File or Link |
| ---: | --- | --- | --- | --- |
| 7 | VPS + Serverless Hybrid Deployment Minimal-Cost Architecture Plan & Implementation Guide (7 Chapters) | zh | knowledge working tree | [docs/zh/hybrid-serverless-architecture-vault-pipeline-plan/README.md](../zh/hybrid-serverless-architecture-vault-pipeline-plan/README.md) |
| 8 | Control-Plane Hybrid Cloud Elastic DR and Zero-Cost Traffic Routing Practice | zh | knowledge working tree | [docs/zh/hybrid-serverless-architecture-and-zero-cost-failover.md](../zh/hybrid-serverless-architecture-and-zero-cost-failover.md) |
| 9 | Full-Stack Three-Tier Fallback Matrix Architecture Design and Engineering Rollout | zh | knowledge working tree | [docs/zh/full-stack-three-tier-fallback-matrix.md](../zh/full-stack-three-tier-fallback-matrix.md) |
| 10 | UAT Serverless Runtime Topology, Routing Contract, and End-to-End Verification Guide | zh | knowledge working tree | [docs/zh/serverless-uat-runtime-topology-and-verification.md](../zh/serverless-uat-runtime-topology-and-verification.md) |
| 11 | Console Frontend Router and Edge Gateway Target Architecture and Implementation Plan | zh | knowledge working tree | [docs/zh/frontend-edge-routing-target-architecture.md](../zh/frontend-edge-routing-target-architecture.md) |

## 3. Four-Repository Contracts

| # | Title | Language | Source Version | File or Link |
| ---: | --- | --- | --- | --- |
| 12 | Multi-cloud account contract | en | platform-ops-toolkit `origin/main@14560c07` | [platform-ops-toolkit/05-cloud-infrastructure-and-iac/multi-cloud-account-contract.md](platform-ops-toolkit/05-cloud-infrastructure-and-iac/multi-cloud-account-contract.md) |
| 13 | Unified Multi-Cloud IaC State Contract | zh | iac_modules `origin/main@50ae2e67` | [iac_modules/docs/howto/unified-iac-state-contract.md](https://github.com/ai-workspace-infra/iac_modules/blob/50ae2e67811cf54acedd47450f96dd02991be6b3/docs/howto/unified-iac-state-contract.md) |
| 14 | Multi-Cloud Multi-Environment Delivery and Release Standard | zh | platform-ops-toolkit `origin/main@14560c07` | [platform-ops-toolkit/01-architecture-and-standards/standards/multi-environment-delivery-and-release-standard.md](platform-ops-toolkit/01-architecture-and-standards/standards/multi-environment-delivery-and-release-standard.md) |
| 15 | Environment Data Operations: Unified Control Plane and Execution Ownership | zh | platform-ops-toolkit `origin/main@14560c07` | [platform-ops-toolkit/03-data-operations-and-migration/environment-data-operations.md](platform-ops-toolkit/03-data-operations-and-migration/environment-data-operations.md) |
| 16 | Standalone UAT / PROD Upgrade Pipeline | zh | platform-ops-toolkit `origin/main@14560c07` | [platform-ops-toolkit/03-data-operations-and-migration/environment-upgrade.md](platform-ops-toolkit/03-data-operations-and-migration/environment-upgrade.md) |
| 17 | Execution Ownership Migration Handoff Snapshot (2026-10-05) | zh | platform-ops-toolkit `origin/main@14560c07` | [platform-ops-toolkit/07-agent-and-execution-ownership/2026-10-05-ownership-migration-handoff.md](platform-ops-toolkit/07-agent-and-execution-ownership/2026-10-05-ownership-migration-handoff.md) |
| 18 | Cloud-Neutral Toolkit GitOps | en | gitops `origin/main@f95197ef` | [gitops/README.md](https://github.com/ai-workspace-infra/gitops/blob/f95197ef8e8078748f0b8471f9fe9aabd47cc0b7/README.md) |
| 19 | scripts/pipeline | en | iac_modules `origin/main@50ae2e67` | [iac_modules/scripts/pipeline/README.md](https://github.com/ai-workspace-infra/iac_modules/blob/50ae2e67811cf54acedd47450f96dd02991be6b3/scripts/pipeline/README.md) |
| 20 | scripts/pipeline | en | playbooks `origin/main@bde23b1f` | [playbooks/scripts/pipeline/README.md](https://github.com/ai-workspace-infra/playbooks/blob/bde23b1f96668b850e1bcfaac1064bf029e6191a/scripts/pipeline/README.md) |
| 21 | Vault authorization declarations | en | platform-ops-toolkit `origin/main@14560c07` | [platform-ops-toolkit/scripts/vault/README.md](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/14560c07dd6e57131ce5c34ac9996ee3c73ab86b/scripts/vault/README.md) |
| 22 | Vault KV v2 contract | en | gitops `origin/main@f95197ef` | [gitops/docs/vault-kv-paths.md](https://github.com/ai-workspace-infra/gitops/blob/f95197ef8e8078748f0b8471f9fe9aabd47cc0b7/docs/vault-kv-paths.md) |

## 4. Shared Engineering Standards

| # | Title | Language | Source Version | File or Link |
| ---: | --- | --- | --- | --- |
| 23 | Project Development Standard | en | xworkspace-core-skills `origin/main@0ece30c9` | [skills/engineering-standards/project-development-standard/SKILL.md](https://github.com/ai-workspace-lab/xworkspace-core-skills/blob/0ece30c9aca907323b6bfbdf7d9995afe75d7916/skills/engineering-standards/project-development-standard/SKILL.md) |
| 24 | Multi-Environment Delivery and Release Standard | en | xworkspace-core-skills `origin/main@0ece30c9` | [skills/engineering-standards/multi-environment-delivery-and-release/SKILL.md](https://github.com/ai-workspace-lab/xworkspace-core-skills/blob/0ece30c9aca907323b6bfbdf7d9995afe75d7916/skills/engineering-standards/multi-environment-delivery-and-release/SKILL.md) |
| 25 | Infrastructure-as-Code (IaC) Specification Guide | zh/en | xworkspace-core-skills `origin/main@0ece30c9` | [skills/engineering-standards/infrastructure-as-code-spec/SKILL.md](https://github.com/ai-workspace-lab/xworkspace-core-skills/blob/0ece30c9aca907323b6bfbdf7d9995afe75d7916/skills/engineering-standards/infrastructure-as-code-spec/SKILL.md) |
| 26 | Config-as-Code (Playbooks) Specification | en | xworkspace-core-skills `origin/main@0ece30c9` | [skills/engineering-standards/config-as-code-spec/SKILL.md](https://github.com/ai-workspace-lab/xworkspace-core-skills/blob/0ece30c9aca907323b6bfbdf7d9995afe75d7916/skills/engineering-standards/config-as-code-spec/SKILL.md) |
| 27 | Execution ownership migration | en | xworkspace-core-skills `origin/main@0ece30c9` | [skills/engineering-standards/execution-ownership-migration/SKILL.md](https://github.com/ai-workspace-lab/xworkspace-core-skills/blob/0ece30c9aca907323b6bfbdf7d9995afe75d7916/skills/engineering-standards/execution-ownership-migration/SKILL.md) |
| 28 | GitOps Canonical Resource Delivery | en | xworkspace-core-skills `origin/main@0ece30c9` | [skills/engineering-standards/gitops-canonical-resource-delivery/SKILL.md](https://github.com/ai-workspace-lab/xworkspace-core-skills/blob/0ece30c9aca907323b6bfbdf7d9995afe75d7916/skills/engineering-standards/gitops-canonical-resource-delivery/SKILL.md) |
| 29 | CI/CD Workflow Specification | en | xworkspace-core-skills `origin/main@0ece30c9` | [skills/engineering-standards/ci-cd-workflow-spec/SKILL.md](https://github.com/ai-workspace-lab/xworkspace-core-skills/blob/0ece30c9aca907323b6bfbdf7d9995afe75d7916/skills/engineering-standards/ci-cd-workflow-spec/SKILL.md) |
| 30 | Zero-Trust Overlay Delivery Standard | en | xworkspace-core-skills `origin/main@0ece30c9` | [skills/engineering-standards/zero-trust-overlay-delivery/SKILL.md](https://github.com/ai-workspace-lab/xworkspace-core-skills/blob/0ece30c9aca907323b6bfbdf7d9995afe75d7916/skills/engineering-standards/zero-trust-overlay-delivery/SKILL.md) |

## 5. Topic Indexes

| # | Title | Language | Source Version | File or Link |
| ---: | --- | --- | --- | --- |
| 31 | Breaking Through Cloud Walls: Unifying Fragmented Heterogeneous Clouds | zh | knowledge working tree | [why-i-built-multi-cloud-iac-mesh-cn.md](../../why-i-built-multi-cloud-iac-mesh-cn.md) |
| 32 | Global Mesh Product Introduction and Cloud-Neutral Modern Architecture Whitepaper | zh | knowledge working tree | [docs/zh/products-global-mesh.md](../zh/products-global-mesh.md) |
| 33 | cloud-infrastructure-devsecops-baseline directory | mixed | knowledge working tree | [content/02-iac-devops/cloud-infrastructure-devsecops-baseline/](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline) |
| 34 | 02-iac-devops directory | mixed | knowledge working tree | [content/02-iac-devops/](../../content/02-iac-devops) |

## 6. Database and Secure Operations

| # | Title | Language | Source Version | File or Link |
| ---: | --- | --- | --- | --- |
| 35 | Supabase Operations Reference: Dedicated Read-Only Role, RLS, and Controlled Connections (ZH) | zh | knowledge working tree | [docs/reference/supabase-operations.zh.md](supabase-operations.md) |
| 36 | Supabase Operations Reference: Dedicated Read-only Role, RLS, and Controlled Connections | en | knowledge working tree | [docs/reference/supabase-operations.en.md](../../../EN/docs/reference/supabase-operations.md) |
| 37 | Platform Ops Toolkit Daily Main Snapshot Implementation Plan | zh | knowledge working tree | [docs/reference/platform-ops-toolkit-daily-main-snapshot-plan.zh.md](platform-ops-toolkit-daily-main-snapshot-plan.zh.md) |
| 38 | Multi-Cloud and Serverless Dynamic CMDB: Standalone PostgreSQL and Grafana Implementation Plan | zh | knowledge working tree · implementation-plan | [docs/reference/multi-cloud-cmdb-postgresql-grafana-plan.zh.md](multi-cloud-cmdb-postgresql-grafana-plan.zh.md) |
| 39 | Multi-Cloud Resource Three-Tier Permissions, IAM & Vault Security Integration, and Shared CMDB Technical Specification Whitepaper | zh | knowledge working tree · v1.2 · cloud/OS/self-hosted 3-layer permissions · proposed-not-applied | [docs/reference/multi-cloud-iam-vault-cmdb-security-whitepaper.zh.md](multi-cloud-iam-vault-cmdb-security-whitepaper.zh.md) |

## 7. AI Workspace, Executors, and Memory

| # | Title | Language | Source Version | File or Link |
| ---: | --- | --- | --- | --- |
| 40 | AI Workspace, XWorkMate Multi-Executor, and Three-Tier Memory Whitepaper Plan (incl. standalone macOS / Home-Lab profiles) | zh | knowledge working tree · review-draft · proposed-not-applied | [docs/reference/ai-workspace-agent-memory-whitepaper-plan.zh.md](ai-workspace-agent-memory-whitepaper-plan.zh.md) |
| 41 | AI Workspace Three Architecture Variant Diagrams and Migration Acceptance Index | zh | knowledge working tree · review-draft · A historical / B transition / C target-pending | [docs/reference/ai-workspace-agent-memory-variants.zh.md](ai-workspace-agent-memory-variants.zh.md) |
| 42 | QMD + PG + Cloud Drive Three-Tier Task Aggregation and Memory System Implementation Specification | zh | knowledge working tree · v1.0-release · approved | [docs/reference/qmd-pg-cloud-drive-three-tier-memory-spec.zh.md](qmd-pg-cloud-drive-three-tier-memory-spec.md) |
| 43 | QMD Monolithic Runtime Engine, Distributed Async Sync, and Progressive Evolution Architecture Specification | zh | knowledge working tree · v1.2-release · approved | [docs/reference/qmd-monolithic-engine-distributed-async-sync-spec.zh.md](qmd-monolithic-engine-distributed-async-sync-spec.md) |
| 51 | Open-Source Autonomous AI Bot, Cloud Desktop, and Three-Tier Memory Self-Host Technical Whitepaper | zh | knowledge working tree · v1.0-release · approved | [docs/reference/ai-bot-desktop-qmd-selfhost-whitepaper.zh.md](ai-bot-desktop-qmd-selfhost-whitepaper.zh.md) |

## 8. Performance Tuning and Capacity Planning

| # | Title | Language | Source Version | File or Link |
| ---: | --- | --- | --- | --- |
| 43 | XWorkTech Performance Tuning Technical Whitepaper and Engineering Specification | zh | knowledge working tree · v1.0 · review-draft · no env change or runtime acceptance executed | [docs/reference/performance-optimization-whitepaper.zh.md](performance-optimization-whitepaper.zh.md) |
| 43 | jp-xconnect Memory and Log Optimization Analysis Report (2026-10-10) | zh | knowledge working tree · reported-results-pending-follow-up | [docs/performance-optimization/jp-xconnect-memory-log-optimization-20261010.zh.md](../performance-optimization/jp-xconnect-memory-log-optimization-20261010.md) |
| 44 | JP XConnect Stability Incremental Configuration Verification Report (2026-10-14) | zh | knowledge working tree · v0.1 · prod-partial-validated | [docs/reference/performance-optimization-jp-xconnect-stability-20261014.zh.md](performance-optimization-jp-xconnect-stability-20261014.zh.md) |
| 45 | XConnect Free Node Large File Upload Benchmarks and Optimization Acceptance (2026-10-18) | zh | knowledge working tree · v1.1 · partial-acceptance · Linux 58/60 & macOS 27/60 | [docs/performance-optimization/xconnect-free-proxy-upload-acceptance-20261018.zh.md](../performance-optimization/xconnect-free-proxy-upload-acceptance-20261018.md) |

### XConnect Zero Control/Data-Plane Decoupling and Hybrid Deployment Plan

| Document | Purpose | Status |
| --- | --- | --- |
| [XConnect Zero Control/Data-Plane Decoupling, Hybrid Deployment, and End-to-End Console Plan](xconnect-zero-control-data-plane/README.md) | Target architecture, responsibility boundaries, and navigation index | Planning draft |
| [Target Architecture, Control/Data-Plane Boundaries, and Agent Proxy Hybrid Deployment Spec](xconnect-zero-control-data-plane/01-architecture-and-hybrid-deployment.md) | Hybrid deployment (shared proxy engine, distinct domain entrypoints, separate Xray backends) and unified auth selection | Planning draft |
| [End-to-End Wire Contracts, Data Model, and Console Alignment Specification](xconnect-zero-control-data-plane/02-wire-contracts-and-apis.md) | Local telemetry/apply contracts, Edge Agent reporting, One login/enroll, and Portal alignment | Planning draft |
| [Follow-Up Task Breakdown and Cross-Repo Parallel Scheduling Matrix](xconnect-zero-control-data-plane/03-task-breakdown-and-roadmap.md) | 16 executable tasks across 5 repos (Task A1–E2 with branches/files/acceptance) and Wave 1–3 parallel schedule | Planning draft |
| [Edge Node 8-Role Responsibility Boundaries, Ownership Matrix, and Orchestration Plan](xconnect-zero-control-data-plane/04-ansible-role-decomposition-and-orchestration.md) | Single responsibilities, resource ownership, contract variables, Proxy/Gateway traffic billing tags, composition scenarios, and migration steps for 8 Ansible roles | Planning draft |
| [Design Whitepaper: FluxGate Extensions, Port 443 SNI Splitting, and REALITY Scheduling in Swarm Mode](xconnect-zero-control-data-plane/12-fluxgate-443-sni-split-swarm-reality-design-whitepaper.zh.md) ([PDF](xconnect-zero-control-data-plane/12-fluxgate-443-sni-split-swarm-reality-design-whitepaper.zh.pdf)) | Primary REALITY and fallback HTTPS/XHTTP sharing port 443; local-first with max 1-hop overflow in swarm mode; FluxGate-only extension; includes 2026-12-12 updates | Design draft (Proposed) |
| [XConnect Release Signing Certificates and Vault Management Whitepaper](xconnect-zero-control-data-plane/13-xconnect-release-signing-vault-whitepaper.zh.md) | Android, Apple, Windows, and Linux release credential paths, permissions, and rotation procedures | Ops reference |

### Multi-Region Client Downloads and Dual-Mirror Distribution Plan (2026-11-23)

| Document | Purpose | Status |
| --- | --- | --- |
| [Multi-Region Client Downloads and Dual-Mirror Distribution Plan Index](client-distribution/README.md) | Locked decision summary, directory navigation, and cross-repo ownership | Planning draft |
| [XConnect Download Page Refinements, Dual-Mirror Distribution, and Vault/GitOps Integration Plan](client-distribution/01-xconnect-download-page-and-dual-mirror-plan.md) | `console.svc.plus/download?product=xconnect` UX/data updates, isomorphic `cn-dl.svc.plus` (OSS) and `dl.svc.plus` (R2) contracts, Vault KV v2 / GitOps templates, and Phase 1–3 task sheets | Planning draft |

### XConnect User Guides and Troubleshooting

| Document | Purpose | Status |
| --- | --- | --- |
| [XConnect User Guides and Troubleshooting](xconnect-guides/README.md) | DNS cache flushing and overseas software installation in CN environments for Windows / macOS / Linux / LoongArch (reserved) / iOS / Android | Ops reference |

### XWorkMate (Out-of-the-Box DeepSeek Harness Distribution) Engineering Reference (2026-12-01)

| Document | Purpose | Status |
| --- | --- | --- |
| [XWorkMate DSH Distribution Architecture Overview and Index](xworkmate-dsh-distro/README.md) | Distribution positioning, zero upstream kernel-patch rule, overall topology, and cross-repo index | Verified baseline |
| [Flutter Thin Shell, Embedded Runtime, and Launcher Architecture](xworkmate-dsh-distro/01-architecture-and-thin-shell.md) | Clean-Cut thin-shell boundary, `DshRuntimeSupervisor`, `host.mjs` user plugin persistence, and `NativeBridge` security contract | Verified baseline |
| [Plugin Tiered Governance, 17 Built-in Curated Extensions, and GitHub Mirror Matrix](xworkmate-dsh-distro/02-plugin-ecosystem-and-mirror-matrix.md) | 5 first-class plugins + 17 built-in extensions + standalone optional `dsh-workbench-analytics`, `ai-workspace-lab` mirror matrix, and `tsdown` contract | Verified baseline |
| [Brand Visuals, Slot System, and UI/UX Design Specification](xworkmate-dsh-distro/03-ui-ux-brand-and-slot-architecture.md) | Worky-Bot branding, DSH 0.2.2-rc.5 slot mapping, homepage deduplication, plugin market merge, and `dsh-better-sidebar` spec | Design & field summary |
| [Unified Auth, Security Red Lines, and Three Standalone Remote Service Contracts](xworkmate-dsh-distro/04-auth-security-and-remote-services.md) | `accounts.svc.plus` login/MFA/Sync, Fail-Closed security rules, independent `bridge`/`ai-desktop`/`mausbot` deploys, and `dsh-dbot-mausbot` contract | Baseline & service contracts |
| [Build Packaging, Automated Acceptance, and Troubleshooting Runbook](xworkmate-dsh-distro/05-build-verification-and-troubleshooting.md) | End-to-end gate commands, 8 live integration pitfalls, and optional plugin install verification | Field-verified |

### XWorkMate Composable SRE / OPS / Alert / CodeAgent Closed-Loop Plugin Plan (2026-12-02)

| Document | Purpose | Status |
| --- | --- | --- |
| [XWorkMate Composable SRE Closed-Loop Plugin Plan Overview](xworkmate-sre-agent-loop/README.md) | Observability-driven 4-Bot closed loop, all-plugin non-bundled principle, open-standards alignment, Vault credential hosting, and topology overview | Planning draft |
| [Composable Plugin Architecture and Decoupled Extension Spec](xworkmate-sre-agent-loop/01-composable-plugin-architecture.md) | 5 independent optional plugins (`builtIn: false`), A–E composition scenarios, Cordis 4.1 `ctx.inject` optional discovery, and `tsdown` bundling contract | Planning draft |
| [4-Bot Role Contracts, AgentTeams Orchestration, and Full Closed Loop](xworkmate-sre-agent-loop/02-bot-roles-agent-teams-and-closed-loop.md) | SRE Lead / OPS / Alert / CodeAgent privilege isolation, AgentTeams `profiles`/`toolPolicies`, 5-column workbench board, Git Forge, and `dsh-schedule` closed loop | Planning draft |
| [Open-Standards Alignment, Owl CLI Reuse, and Local Code Agent ACP Bridge](xworkmate-sre-agent-loop/03-owl-cli-acp-bridge-and-open-standards.md) | MCP / ACP / OTLP / Alertmanager v4 / `SKILL.md` alignment, Guance Owl CLI + `owl-diagnostics` reuse, and Gemini/Codex ACP bridge | Planning draft |
| [Vault KV v2 Credential Governance, Security Red Lines, and Phased Roadmap](xworkmate-sre-agent-loop/04-vault-kv-credentials-security-and-roadmap.md) | Vault Server `kv/<scope>/svc.plus/...` path contract, role-scoped read-only policies, credential sanitization, and Step 0 + Phase 1–4 roadmap | Planning draft |

### Multi-Agent Cross-Language Collaboration Network and A2A Service Mesh Plan (2026-12-16)

| Document | Purpose | Status |
| --- | --- | --- |
| [XWorkMate Multi-Agent Cross-Language Network and Standard A2A Service Mesh Plan Overview](xworkmate-a2a-agent-mesh/README.md) | ADR-001 two-layer decoupling (`DSH + QMD` interaction layer + `A2A + dual-language MCP Bridge` service mesh), 6-dimension comparison matrix (incl. `obsyAgentTeams` boundary), overall architecture & principles | Planning draft |
| [Local Baseline Audit Summary and Technology Selection Rationale](xworkmate-a2a-agent-mesh/00-local-baseline-audit-and-selection.md) | Read-only audit baseline for `obsyAgentTeams` / `dsh` / `qmd` / `Fluxgate` / `task-session-orchestrator` and Why Not Obsy / Why DSH + A2A decision derivation | Verified baseline & plan |
| [A2A Protocol Contracts, Dual-Language MCP Bridge, and QMD Collaboration Sequence](xworkmate-a2a-agent-mesh/01-protocol-contracts-and-dual-mcp-bridge.md) | A2A v1.0/v0.3 `agent-card.json`, task state machine and `input-required` approval payload, Go/TS dual-language Bridge, 6 standard `a2a_*` tool contracts, and QMD sequence | Planning draft |
| [DSH Plugin Integration, Community A2A Evaluation, and DSH Headless Worker Design](xworkmate-a2a-agent-mesh/02-dsh-plugin-integration-and-headless-worker.md) | DSH plugin boundaries, `dsh-connectors` and community A2A/ACP plugin evaluation, Path A/B integration options, and `DSH Headless Worker` security red lines | Planning draft |
| [`task-session-orchestrator` A2A Evolution and Always-On Go SRE Agent Design](xworkmate-a2a-agent-mesh/03-task-session-orchestrator-a2a-evolution.md) | Dual-form Orchestrator incremental DDL and `fencing_token` split-brain prevention, Form B/A routing boundary, and read-only `go-sre-observer` agent design | Planning draft |
| [Fluxgate Edge Gateway, Zero-Trust Security Model, and Phased Rollout Roadmap](xworkmate-a2a-agent-mesh/04-fluxgate-zero-trust-security-and-roadmap.md) | Fluxgate zero-buffer SSE and `hybrid_proxy` config, `accounts.svc.plus` JWKS auth, Vault KV v2 paths, OTel observability, and Step 0–Phase 2 acceptance gates | Planning draft |

### End-to-End Network Performance and Dual-Link Observability (2026-10-23)

| Document | Purpose | Status |
| --- | --- | --- |
| [Client and Proxy Node Deep Implementation Plan](dual-link-client-edge-observability-implementation-plan.zh.md) | Tool selection, collection contracts, tasks, and acceptance | Plan, not deployed |
| [Dual-Link Implementation and Delivery Handoff Handbook](dual-link-observability-handoff-handbook-20261023.md) | Delivery baseline, historical receipts, PR progress, and corrections | Historical evidence separated from plan |
| [Full-Path Network Performance Analysis Whitepaper](network-full-path-performance-whitepaper.zh.md) | TCP/TLS, dual-end retransmits, throughput, and L4/L7 methods | Diagnostic reference |
| [JP Dual-Ingress Diagnostic Measurement Record](network-performance-jp-comparison-20261023.zh.md) | TUN, DNS, TLS, and mtr data with root-cause boundaries | Limited sample, root cause unconfirmed |

## 9. Platform Engineering Single-Host Validation and Local Foundation

| # | Title | Language | Source Version | File or Link |
| ---: | --- | --- | --- | --- |
| 46 | 11 Core Service Categories macOS OrbStack Single-Host Deployment and Health Acceptance Matrix | zh | knowledge working tree · v1.1-release · approved | [docs/reference/platform-core-services-orbstack-acceptance-matrix.zh.md](platform-core-services-orbstack-acceptance-matrix.zh.md) |

## 10. Observability, CMDB, and Infrastructure MCP Gateway

| # | Title | Language | Source Version | File or Link |
| ---: | --- | --- | --- | --- |
| 47 | Infrastructure-MCP-Server Deployment, Centralized Observability, CMDB, and QMD Memory Delivery Specification | zh | knowledge working tree · v1.0-release · approved | [docs/reference/infrastructure-mcp-observability-cmdb-qmd-delivery-spec.zh.md](infrastructure-mcp-observability-cmdb-qmd-delivery-spec.md) |
| 48 | Infrastructure-MCP-Server (mcp.svc.plus) Unified Gateway and Multimodal Agent Onboarding Specification | zh | knowledge working tree · v1.0-release · approved | [docs/reference/infrastructure-mcp-server-unified-gateway-spec.zh.md](infrastructure-mcp-server-unified-gateway-spec.md) |
| 49 | Full-Stack Observability and Agent Node Collection Governance Handoff Report | zh | knowledge working tree · v1.1-release · approved | [docs/reference/platform-delivery/observability/observability-agent-telemetry-handoff.md](platform-delivery/observability/observability-agent-telemetry-handoff.md) |
| 50 | Grafana Progressive Release Matrix Panel De-Mocking and Operations Console Alignment Whitepaper | zh | knowledge working tree · v1.0-release · approved | [docs/reference/platform-delivery/observability/grafana-progressive-release-panel-and-operations-alignment.md](platform-delivery/observability/grafana-progressive-release-panel-and-operations-alignment.md) |

## Usage and Maintenance Constraints

- This index records source entrypoints and does not alter architectural conclusions, permission boundaries, or deployment authorizations of any repository.
- Before export, re-verify pinned SHAs, language versions, image/code-block/Mermaid support, and chapter order; uncommitted working trees must never be declared as published releases.
- Directory entries serve as navigation and do not imply every file beneath them is already included in a PDF; to compile full appendices, explicitly list appendix files and pass them to the export input.
- Do not record non-existent files, unverified commands, credentials, private IPs, or local absolute paths in the public index.
- [Development Environment Toolchain](dev-environment-toolchain.md)
- [Stripe Environment Isolation Plan](stripe-environments.zh.md)
- [Stripe Multi-Entity Hybrid Architecture and Migration Guide (HK + US)](stripe-multi-entity-architecture.md)
- [XConnect Project Documentation Consolidated Index (Architecture / Plans / Requirements / Postmortems / Runbooks)](xconnect-docs/README.md)
- [EXPORTER_NODE_ID Uniqueness Constraint and Billing Ping-Pong Loop Remediation](platform-delivery/observability/2026-11-23-exporter-node-id-uniqueness-and-billing-pingpong.md)
- [XWorkMate Remote Desktop Multi-Tenant Delivery and AI Gateway Archive Record](xworkmate-remote-desktop-multitenant-delivery.md)
- [Unified OpenFeature (OFREP v1) Feature Flag Gateway and Multi-Backend Routing Architecture Whitepaper](../whitepapers/openfeature-ofrep-feature-flag-gateway-whitepaper.md)
