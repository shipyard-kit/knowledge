---
title: Platform Ops Toolkit Reference Documentation Index
description: Centralized index of 183 multi-cloud platform engineering, orchestration delivery, security, and data operations reference documents migrated from platform-ops-toolkit to the knowledge repository.
entity: open-platform
doc_type: reference
lang: en
slug: platform-ops-toolkit
status: published
tags:
- docs
- reference
- platform-ops-toolkit
- devops
- iac
---

# Platform Ops Toolkit Reference Documentation Index

This documentation directory centrally archives all operations and engineering reference documents from [platform-ops-toolkit](https://github.com/ai-workspace-infra/platform-ops-toolkit) (183 documents in total). They are organized into 10 core topic directories and 1 static assets directory covering multi-cloud platform engineering, security standards, pipeline delivery, and historical audits.

## Table of Contents

- [01. Architecture & Standards](#01-architecture-and-standards): Core platform service unit boundaries, multi-environment delivery engineering standards, domain and asset specifications, and top-level architectural models.
- [02. Delivery & Orchestration](#02-delivery-and-orchestration): Serverless and Selfhost multi-environment orchestration matrices, Daily Snapshot automation, GitOps routing, and delivery manifest contracts.
- [03. Data Operations & Migration](#03-data-operations-and-migration): Supabase / PostgreSQL data snapshots and incremental migrations, UAT upgrade evidence audits, Stripe catalog alignment, and bilingual disaster recovery plans.
- [04. Security, Vault & IAM](#04-security-vault-and-iam): HashiCorp Vault tiered secret model, multi-cloud OIDC identity federation bootstrap, access control policies (HCL), and emergency unseal procedures.
- [05. Cloud Infrastructure & IaC](#05-cloud-infrastructure-and-iac): Multi-cloud account contracts, Terraform state storage and orphan-lock remediation, and Akamai / UCloud node orchestration and configuration.
- [06. Network & XConnect](#06-network-and-xconnect): XConnect zero-trust network boundaries, overlay networking principles, high-availability gateway transport, and end-to-end observability.
- [07. Agent & Execution Ownership](#07-agent-and-execution-ownership): Four-repository responsibility boundaries (Toolkit / Playbooks / IaC / GitOps), ownership scanner contracts, and handoff records.
- [08. Runbooks & Cases](#08-runbooks-and-cases): Production/UAT troubleshooting, TLS deadlock remediation, end-to-end drill runbooks, and bilingual disaster recovery records.
- [09. Plans & Blueprints](#09-plans-and-blueprints): AI Aggregator gateway planning, console evolution plans, and multi-environment resource reuse blueprints.
- [10. Historical Tasks Archive](#10-tasks-archive): Phased delivery records, troubleshooting logs, secret remediation ledgers, and daily work plans from 2026-07 to 2026-10.
- [11. Visual Assets & Monitoring Topologies (Assets)](#assets): Grafana monitoring dashboard screenshots, Process Exporter resource treemaps, UAT console UI captures, and workflow diagrams.

---

## <a id="01-architecture-and-standards"></a>01. Architecture & Standards

> Core platform service unit boundaries, multi-environment delivery engineering standards, domain and asset specifications, and top-level architectural models.

| File | Title / Description | Format / Size |
| :--- | :--- | :--- |
| [README.md](01-architecture-and-standards/README.md) | Site Migration Toolkit: AI-driven automated site-level migration and disaster recovery solution | `MD` (8 KB) |
| [akamai-cloud/README.md](01-architecture-and-standards/akamai-cloud/README.md) | Akamai Cloud/Linode Vault KV | `MD` (3 KB) |
| [dev-tools-setup.md](01-architecture-and-standards/dev-tools-setup.md) | Development Tools Setup | `MD` (4 KB) |
| [domains/README.md](../../../../EN/docs/open-platform/ops-toolkit/01-architecture-and-standards/domains/README.md) | Domain delivery model | `MD` (1 KB) |
| [domains/action-runner/README.md](01-architecture-and-standards/domains/action-runner/README.md) | Action Runner deployment prerequisites | `MD` (3 KB) |
| [domains/agent-proxy/README.md](01-architecture-and-standards/domains/agent-proxy/README.md) | Acceleration proxy and gateway domain (Domain: agent-proxy) | `MD` (1 KB) |
| [domains/ai-workspace/README.md](01-architecture-and-standards/domains/ai-workspace/README.md) | AI Workspace core business domain (Domain: ai-workspace) | `MD` (2 KB) |
| [domains/open-platform/README.md](01-architecture-and-standards/domains/open-platform/README.md) | Open platform and infrastructure domain (Domain: open-platform) | `MD` (3 KB) |
| [domains/web-saas/README.md](01-architecture-and-standards/domains/web-saas/README.md) | Web SaaS services and ingress domain (Domain: web-saas) | `MD` (14 KB) |
| [multi-environment-delivery-and-release-standard.md](../../../../EN/docs/open-platform/ops-toolkit/01-architecture-and-standards/multi-environment-delivery-and-release-standard.md) | Multi-cloud, multi-environment delivery and release standard | `MD` (12 KB) |
| [open-platform-observability-migration.md](../../../../EN/docs/open-platform/ops-toolkit/01-architecture-and-standards/open-platform-observability-migration.md) | Open Platform Observability migration plan | `MD` (11 KB) |
| [open-platform-service-units.md](../../../../EN/docs/open-platform/ops-toolkit/01-architecture-and-standards/open-platform-service-units.md) | Open Platform service units | `MD` (3 KB) |
| [public-website-review-and-homepage-standard.md](01-architecture-and-standards/public-website-review-and-homepage-standard.md) | Public homepage and app store review standard | `MD` (9 KB) |
| [resource-aggregation-model.md](01-architecture-and-standards/resource-aggregation-model.md) | UAT / PROD resource aggregation contract | `MD` (3 KB) |

## <a id="02-delivery-and-orchestration"></a>02. Delivery & Orchestration

> Serverless and Selfhost multi-environment orchestration matrices, Daily Snapshot automation, GitOps routing, and delivery manifest contracts.

| File | Title / Description | Format / Size |
| :--- | :--- | :--- |
| [DELIVERY-MANIFEST.md](02-delivery-and-orchestration/DELIVERY-MANIFEST.md) | Domain Delivery Manifest | `MD` (4 KB) |
| [IMAGE-TAG-CONTRACT.md](02-delivery-and-orchestration/IMAGE-TAG-CONTRACT.md) | Cross-repository Image Tag Contract | `MD` (4 KB) |
| [control-plane-owner-cleanup.md](../../../../internal/ops/platform-ops-toolkit/02-delivery-and-orchestration/control-plane-owner-cleanup.md) | YAML/Shell control plane cleanup review status | `MD` (6 KB) |
| [daily-snapshot-manual.md](02-delivery-and-orchestration/daily-snapshot-manual.md) | Daily Snapshot manual execution guide | `MD` (8 KB) |
| [gitops-serverless-routing.md](../../../../EN/docs/open-platform/ops-toolkit/02-delivery-and-orchestration/gitops-serverless-routing.md) | GitOps serverless routing backend | `MD` (2 KB) |
| [iac-self-check-matrix.md](02-delivery-and-orchestration/iac-self-check-matrix.md) | IaC self-check matrix | `MD` (2 KB) |
| [iam-integration-testing.md](02-delivery-and-orchestration/iam-integration-testing.md) | iam.svc.plus automated testing and manual acceptance | `MD` (11 KB) |
| [observability-mcp-tldr.md](02-delivery-and-orchestration/observability-mcp-tldr.md) | Observability MCP TL;DR | `MD` (3 KB) |
| [owner-followup-20261007.zh.md](../../../../internal/ops/platform-ops-toolkit/02-delivery-and-orchestration/owner-followup-20261007.zh.md) | Toolkit script cleanup and owner handoff record | `MD` (6 KB) |
| [prod-selfhost-acceptance.md](../../../../internal/ops/platform-ops-toolkit/02-delivery-and-orchestration/prod-selfhost-acceptance.md) | PROD Selfhost acceptance | `MD` (2 KB) |
| [prod-selfhost-mainline-status.md](02-delivery-and-orchestration/prod-selfhost-mainline-status.md) | PROD Selfhost mainline delivery status (2026-10-07) | `MD` (29 KB) |
| [serverless-orchestrator-matrix.md](02-delivery-and-orchestration/serverless-orchestrator-matrix.md) | Serverless Orchestrator matrix deployment | `MD` (17 KB) |
| [uat-akamai-selfhost-profile.md](../../../../EN/docs/open-platform/ops-toolkit/02-delivery-and-orchestration/uat-akamai-selfhost-profile.md) | UAT Akamai Cloud Selfhost Profile | `MD` (3 KB) |
| [uat-dynamic-region-delivery.md](../../../../EN/docs/open-platform/ops-toolkit/02-delivery-and-orchestration/uat-dynamic-region-delivery.md) | UAT dynamic regional-entry delivery | `MD` (2 KB) |
| [unified-iac-state-validation.md](02-delivery-and-orchestration/unified-iac-state-validation.md) | Unified multi-cloud IaC state validation cases | `MD` (6 KB) |
| [web-saas/remodeling.md](../../../../EN/docs/open-platform/ops-toolkit/02-delivery-and-orchestration/web-saas/remodeling.md) | Unify Web SaaS Deployment into Docker Compose and Helm Chart | `MD` (2 KB) |

## <a id="03-data-operations-and-migration"></a>03. Data Operations & Migration

> Supabase / PostgreSQL data snapshots and incremental migrations, UAT upgrade evidence audits, Stripe catalog alignment, and bilingual disaster recovery plans.

| File | Title / Description | Format / Size |
| :--- | :--- | :--- |
| [EN/BackUP/postgresql_disaster_recovery.md](../../../../EN/docs/open-platform/ops-toolkit/03-data-operations-and-migration/EN/BackUP/postgresql_disaster_recovery.md) | Unified Database Backup & DR Plan (PostgreSQL) | `MD` (4 KB) |
| [ZH/BackUP/postgresql_disaster_recovery.md](03-data-operations-and-migration/ZH/BackUP/postgresql_disaster_recovery.md) | Unified database backup and DR plan (PostgreSQL, ZH) | `MD` (5 KB) |
| [accounts-bridge-credential-pepper-tldr.zh-CN.md](03-data-operations-and-migration/accounts-bridge-credential-pepper-tldr.md) | Accounts Bridge Credential Pepper: TL;DR | `MD` (3 KB) |
| [accounts_prod_to_uat_migration_guide.md](03-data-operations-and-migration/accounts_prod_to_uat_migration_guide.md) | PROD-to-UAT Accounts one-way incremental migration plan and runbook | `MD` (13 KB) |
| [akamai-cloud/uat-six-namespace-migration-plan.md](../../../../internal/ops/platform-ops-toolkit/03-data-operations-and-migration/akamai-cloud/uat-six-namespace-migration-plan.md) | Akamai Cloud UAT six-namespace migration plan | `MD` (14 KB) |
| [core_delivery_overview_and_observability_guide.md](03-data-operations-and-migration/core_delivery_overview_and_observability_guide.md) | Core delivery overview and observability integration guide | `MD` (32 KB) |
| [environment-data-operations.md](03-data-operations-and-migration/environment-data-operations.md) | Environment data operations: unified control plane and execution ownership | `MD` (11 KB) |
| [environment-upgrade.md](03-data-operations-and-migration/environment-upgrade.md) | Independent UAT / PROD upgrade pipeline | `MD` (12 KB) |
| [gitops_data_migration_and_pipeline_trigger_plan.md](../../../../internal/ops/platform-ops-toolkit/03-data-operations-and-migration/gitops_data_migration_and_pipeline_trigger_plan.md) | GitOps data migration topology and pipeline trigger optimization plan (Implementation Plan) | `MD` (6 KB) |
| [howto/akamai-uat-migration-preflight.md](../../../../EN/docs/open-platform/ops-toolkit/03-data-operations-and-migration/howto/akamai-uat-migration-preflight.md) | Akamai UAT migration preflight | `MD` (7 KB) |
| [howto/stripe-billing-catalog-tldr.md](03-data-operations-and-migration/howto/stripe-billing-catalog-tldr.md) | Stripe billing catalog initialization TL;DR | `MD` (3 KB) |
| [howto/supabase-postgres-observability.md](../../../../EN/docs/open-platform/ops-toolkit/03-data-operations-and-migration/howto/supabase-postgres-observability.md) | Supabase PostgreSQL → Observability | `MD` (3 KB) |
| [howto/uat-split-selfhost-migration.md](../../../../EN/docs/open-platform/ops-toolkit/03-data-operations-and-migration/howto/uat-split-selfhost-migration.md) | UAT split Selfhost deployment and migration runbook | `MD` (6 KB) |
| [release_tag_database_checkpoint_and_upgrade_plan.md](../../../../internal/ops/platform-ops-toolkit/03-data-operations-and-migration/release_tag_database_checkpoint_and_upgrade_plan.md) | Architecture plan: Release Tag-based atomic database upgrade and backup/rollback system (Supabase & VPS PostgreSQL) | `MD` (9 KB) |
| [supabase_cloud_one_way_migration.md](03-data-operations-and-migration/supabase_cloud_one_way_migration.md) | VPS data migration mode | `MD` (6 KB) |
| [uat-schema-repair-2026-10-04.md](../../../../EN/docs/open-platform/ops-toolkit/03-data-operations-and-migration/uat-schema-repair-2026-10-04.md) | UAT Accounts schema repair — 2026-10-04 | `MD` (5 KB) |
| [uat-upgrade-promotion-evidence-2026-10-04.md](../../../../internal/ops/platform-ops-toolkit/03-data-operations-and-migration/uat-upgrade-promotion-evidence-2026-10-04.md) | UAT legacy upgrade acceptance and PROD promotion evidence | `MD` (9 KB) |

## <a id="04-security-vault-and-iam"></a>04. Security, Vault & IAM

> HashiCorp Vault tiered secret model, multi-cloud OIDC identity federation bootstrap, access control policies (HCL), and emergency unseal procedures.

| File | Title / Description | Format / Size |
| :--- | :--- | :--- |
| [2026-09-27-gcp-vault-migration-implementation-record-zh.md](04-security-vault-and-iam/2026-09-27-gcp-vault-migration-implementation-record.md) | GCP Vault migration and resource reconciliation implementation record | `MD` (6 KB) |
| [ZH/BackUP/vault_disaster_recovery.md](04-security-vault-and-iam/ZH/BackUP/vault_disaster_recovery.md) | Unified Vault data backup and DR plan | `MD` (6 KB) |
| [ZH/BackUP/vault_oidc_policy_troubleshooting.md](04-security-vault-and-iam/ZH/BackUP/vault_oidc_policy_troubleshooting.md) | Vault OIDC policy configuration and 403 Forbidden troubleshooting guide | `MD` (5 KB) |
| [ZH/Systems-Overview/PROD/oidc_cloud_integration.md](04-security-vault-and-iam/ZH/Systems-Overview/PROD/oidc_cloud_integration.md) | Multi-cloud CI/CD OIDC secretless authentication guide | `MD` (6 KB) |
| [ai-aggregator-v1-caddy-policy.hcl](04-security-vault-and-iam/ai-aggregator-v1-caddy-policy.hcl) | ai-aggregator-v1-caddy-policy.hcl | `HCL` (1 KB) |
| [ai-aggregator-v1-litellm-policy.hcl](04-security-vault-and-iam/ai-aggregator-v1-litellm-policy.hcl) | ai-aggregator-v1-litellm-policy.hcl | `HCL` (1 KB) |
| [ai-aggregator-v1-minimal-kv.md](../../../../EN/docs/open-platform/ops-toolkit/04-security-vault-and-iam/ai-aggregator-v1-minimal-kv.md) | AI Aggregator v1 minimal Vault KV contract | `MD` (2 KB) |
| [ai-aggregator-v1-new-api-policy.hcl](04-security-vault-and-iam/ai-aggregator-v1-new-api-policy.hcl) | ai-aggregator-v1-new-api-policy.hcl | `HCL` (1 KB) |
| [ai-aggregator-v1-policy.hcl](04-security-vault-and-iam/ai-aggregator-v1-policy.hcl) | ai-aggregator-v1-policy.hcl | `HCL` (1 KB) |
| [akamai-cloud/bootstrap-vault-kv-tldr.md](04-security-vault-and-iam/akamai-cloud/bootstrap-vault-kv-tldr.md) | Akamai Cloud/Linode Vault KV initialization TL;DR | `MD` (3 KB) |
| [akamai-cloud/init-vault-kv.sh](04-security-vault-and-iam/akamai-cloud/init-vault-kv.sh) | init-vault-kv.sh | `SH` (5 KB) |
| [architecture/node-deployment-oidc.md](../../../../EN/docs/open-platform/ops-toolkit/04-security-vault-and-iam/architecture/node-deployment-oidc.md) | Provider-neutral OIDC and node deployment | `MD` (9 KB) |
| [data_migration/uat-readiness-vault-audit-2026-10-04.md](../../../../internal/ops/platform-ops-toolkit/04-security-vault-and-iam/data_migration/uat-readiness-vault-audit-2026-10-04.md) | UAT legacy upgrade and Vault cleanup: real incremental evidence | `MD` (8 KB) |
| [howto/GCP-OIDC-Bootstrap-howto.md](04-security-vault-and-iam/howto/GCP-OIDC-Bootstrap-howto.md) | GCP OIDC Bootstrap operation guide | `MD` (21 KB) |
| [howto/GCP-OIDC-Bootstrap-test-cases.md](04-security-vault-and-iam/howto/GCP-OIDC-Bootstrap-test-cases.md) | GCP OIDC Bootstrap verification test cases | `MD` (11 KB) |
| [howto/Vault-Server-Migration.md](../../../../EN/docs/open-platform/ops-toolkit/04-security-vault-and-iam/howto/Vault-Server-Migration.md) | Migrate vault.svc.plus to a new Raft cluster | `MD` (6 KB) |
| [howto/Vault-Shared-GCP-OIDC-Setup.md](../../../../EN/docs/open-platform/ops-toolkit/04-security-vault-and-iam/howto/Vault-Shared-GCP-OIDC-Setup.md) | Shared Vault GCP OIDC prerequisites | `MD` (16 KB) |
| [howto/XConnect-Vault-Migration-Deployment-Scale-Rollback.zh-CN.md](04-security-vault-and-iam/howto/XConnect-Vault-Migration-Deployment-Scale-Rollback.md) | XConnect + Vault migration, deployment, scaling, and rollback runbook | `MD` (20 KB) |
| [howto/aws-github-oidc-bootstrap-tldr.md](04-security-vault-and-iam/howto/aws-github-oidc-bootstrap-tldr.md) | AWS GitHub OIDC initial bootstrap TL;DR | `MD` (8 KB) |
| [howto/gcp-oidc-bootstrap-vault-kv.md](04-security-vault-and-iam/howto/gcp-oidc-bootstrap-vault-kv.md) | Vault KV layout plan for GCP Terraform bootstrap | `MD` (5 KB) |
| [howto/supabase-account-vault-init-tldr.md](04-security-vault-and-iam/howto/supabase-account-vault-init-tldr.md) | Supabase debug environment Vault initialization TL;DR | `MD` (3 KB) |
| [howto/supabase-account-vault-init.md](04-security-vault-and-iam/howto/supabase-account-vault-init.md) | Supabase Account DB initialization | `MD` (3 KB) |
| [howto/ucloud-vault-kv.md](../../../../EN/docs/open-platform/ops-toolkit/04-security-vault-and-iam/howto/ucloud-vault-kv.md) | UCloud provider credentials in Vault | `MD` (2 KB) |
| [howto/vault-migrate-cicd-details-tldr.md](04-security-vault-and-iam/howto/vault-migrate-cicd-details-tldr.md) | Vault CI/CD credentials migration TL;DR | `MD` (3 KB) |
| [howto/zitadel-server.md](04-security-vault-and-iam/howto/zitadel-server.md) | Standalone Shared ZITADEL deployment | `MD` (5 KB) |
| [kv_layout_and_migration.md](04-security-vault-and-iam/kv_layout_and_migration.md) | Vault KV layout audit and migration plan | `MD` (12 KB) |
| [kv_tier_model.md](04-security-vault-and-iam/kv_tier_model.md) | Vault KV three-tier model (specification) | `MD` (6 KB) |
| [manual-unseal.md](../../../../EN/docs/open-platform/ops-toolkit/04-security-vault-and-iam/manual-unseal.md) | Manually unseal shared Vault cluster nodes | `MD` (3 KB) |
| [multi-cloud-shared-iac-pipeline.md](../../../../EN/docs/open-platform/ops-toolkit/04-security-vault-and-iam/multi-cloud-shared-iac-pipeline.md) | Provider-neutral shared Vault IaC pipeline design | `MD` (6 KB) |
| [vault-server-goals.md](../../../../EN/docs/open-platform/ops-toolkit/04-security-vault-and-iam/vault-server-goals.md) | Vault Server goals | `MD` (5 KB) |
| [vault_authentication_and_policy_isolation.md](04-security-vault-and-iam/vault_authentication_and_policy_isolation.md) | Vault Authentication and Policy Isolation | `MD` (9 KB) |

## <a id="05-cloud-infrastructure-and-iac"></a>05. Cloud Infrastructure & IaC

> Multi-cloud account contracts, Terraform state storage and orphan-lock remediation, and Akamai / UCloud node orchestration and configuration.

| File | Title / Description | Format / Size |
| :--- | :--- | :--- |
| [cleanup-batches-20261007.md](../../../../internal/ops/platform-ops-toolkit/05-cloud-infrastructure-and-iac/cleanup-batches-20261007.md) | IaC owner cleanup batches and handoff record | `MD` (7 KB) |
| [howto/terraform-state-storage-multicloud.md](05-cloud-infrastructure-and-iac/howto/terraform-state-storage-multicloud.md) | Multi-cloud Terraform IaC state storage specification | `MD` (4 KB) |
| [issue/2026-08-06-terraform-state-orphan-deadlock.md](05-cloud-infrastructure-and-iac/issue/2026-08-06-terraform-state-orphan-deadlock.md) | Case study: Orphan instance in Terraform state permanently deadlocking provisioning (2026-08-06) | `MD` (17 KB) |
| [multi-cloud-account-contract.md](../../../../EN/docs/open-platform/ops-toolkit/05-cloud-infrastructure-and-iac/multi-cloud-account-contract.md) | Multi-cloud account contract | `MD` (6 KB) |
| [resize-instance.md](../../../../EN/docs/open-platform/ops-toolkit/05-cloud-infrastructure-and-iac/resize-instance.md) | Resize Instance Workflow | `MD` (2 KB) |
| [uat-prod-bootstrap-runbook.md](05-cloud-infrastructure-and-iac/uat-prod-bootstrap-runbook.md) | Akamai Cloud/Linode UAT and PROD Bootstrap Runbook | `MD` (5 KB) |
| [unified-pipeline-v06-implementation.md](05-cloud-infrastructure-and-iac/unified-pipeline-v06-implementation.md) | Multi-cloud IaC pipeline v0.6 implementation and verification | `MD` (6 KB) |

## <a id="06-network-and-xconnect"></a>06. Network & XConnect

> XConnect zero-trust network boundaries, overlay networking principles, high-availability gateway transport, and end-to-end observability.

| File | Title / Description | Format / Size |
| :--- | :--- | :--- |
| [XConnect-Zero-Network-Bootstrap.md](../../../../EN/docs/open-platform/ops-toolkit/06-network-and-xconnect/XConnect-Zero-Network-Bootstrap.md) | XConnect Zero network bootstrap workflow | `MD` (4 KB) |
| [xconnect-cloud-lab.md](../../../../EN/docs/open-platform/ops-toolkit/06-network-and-xconnect/xconnect-cloud-lab.md) | Formal XConnect UAT integration validation | `MD` (11 KB) |
| [xconnect-gateway-public-transport.md](06-network-and-xconnect/xconnect-gateway-public-transport.md) | XConnect Gateway secure public transport ingress | `MD` (2 KB) |
| [xconnect-observability.md](../../../../EN/docs/open-platform/ops-toolkit/06-network-and-xconnect/xconnect-observability.md) | XConnect Gateway and One observability | `MD` (1 KB) |
| [xconnect-one-network-principles.zh-CN.md](06-network-and-xconnect/xconnect-one-network-principles.md) | XConnect One network design principles | `MD` (3 KB) |
| [xconnect-persistent-gateway-uat.md](../../../../EN/docs/open-platform/ops-toolkit/06-network-and-xconnect/xconnect-persistent-gateway-uat.md) | UAT persistent XConnect Gateway | `MD` (3 KB) |
| [xconnect-three-network-boundaries.zh.md](06-network-and-xconnect/xconnect-three-network-boundaries.md) | XConnect Zero three network boundaries | `MD` (3 KB) |
| [xconnect-uat-overlay-reset.md](../../../../EN/docs/open-platform/ops-toolkit/06-network-and-xconnect/xconnect-uat-overlay-reset.md) | UAT XConnect overlay reset and address/key policy | `MD` (8 KB) |
| [xconnect-zero-one-gateway-plan.md](../../../../internal/ops/platform-ops-toolkit/06-network-and-xconnect/xconnect-zero-one-gateway-plan.md) | XConnect Zero / Gateway / One phase-1 closed-loop plan and implementation record | `MD` (25 KB) |

## <a id="07-agent-and-execution-ownership"></a>07. Agent & Execution Ownership

> Four-repository responsibility boundaries (Toolkit / Playbooks / IaC / GitOps), ownership scanner contracts, and handoff records.

| File | Title / Description | Format / Size |
| :--- | :--- | :--- |
| [2026-10-04-execution-ownership-migration-handoff.md](../../../../internal/ops/platform-ops-toolkit/07-agent-and-execution-ownership/2026-10-04-execution-ownership-migration-handoff.md) | Toolkit execution ownership migration handoff and assessment (updated 2026-10-05) | `MD` (32 KB) |
| [2026-10-04-observability-local-health-migration.md](07-agent-and-execution-ownership/2026-10-04-observability-local-health-migration.md) | P0a: Observability local Grafana health-check ownership migration | `MD` (3 KB) |
| [2026-10-05-next-execution-batches-contract.md](07-agent-and-execution-ownership/2026-10-05-next-execution-batches-contract.md) | Draft contract for next execution ownership migration batches (P3 / P4 / horizontal convergence) | `MD` (14 KB) |
| [2026-10-05-ownership-migration-handoff.md](../../../../internal/ops/platform-ops-toolkit/07-agent-and-execution-ownership/2026-10-05-ownership-migration-handoff.md) | Execution ownership migration handoff snapshot (2026-10-05) | `MD` (12 KB) |
| [2026-10-05-ownership-scanner-contract.md](07-agent-and-execution-ownership/2026-10-05-ownership-scanner-contract.md) | Toolkit ownership scanner behavior contract (2026-10-05) | `MD` (4 KB) |
| [2026-10-06-uat-web-saas-close-loop.md](../../../../EN/docs/open-platform/ops-toolkit/07-agent-and-execution-ownership/2026-10-06-uat-web-saas-close-loop.md) | UAT Web SaaS empty-host acceptance closure | `MD` (4 KB) |
| [2026-10-07-xconnect-host-owner-cutover.md](../../../../EN/docs/open-platform/ops-toolkit/07-agent-and-execution-ownership/2026-10-07-xconnect-host-owner-cutover.md) | XConnect host owner cutover gate (2026-10-07) | `MD` (3 KB) |
| [uat-feature-release-and-schema-upgrade.md](07-agent-and-execution-ownership/uat-feature-release-and-schema-upgrade.md) | UAT feature acceptance and in-place schema upgrade workflow | `MD` (5 KB) |
| [workflow-dispatch-catalog.md](07-agent-and-execution-ownership/workflow-dispatch-catalog.md) | Agent workflow_dispatch catalog | `MD` (14 KB) |
| [xworkmate-openclaw-uat-automation.md](07-agent-and-execution-ownership/xworkmate-openclaw-uat-automation.md) | XWorkMate / OpenClaw UAT automation boundaries | `MD` (3 KB) |

## <a id="08-runbooks-and-cases"></a>08. Runbooks & Cases

> Production/UAT troubleshooting, TLS deadlock remediation, end-to-end drill runbooks, and bilingual disaster recovery records.

| File | Title / Description | Format / Size |
| :--- | :--- | :--- |
| [EN/BackUP/backup_dr_plan.md](../../../../internal/ops/platform-ops-toolkit/08-runbooks-and-cases/EN/BackUP/backup_dr_plan.md) | Full-Site Unified Backup & DR Plan | `MD` (1 KB) |
| [EN/Systems-Overview/PROD/live_systems_overview.md](../../../../EN/docs/open-platform/ops-toolkit/08-runbooks-and-cases/EN/Systems-Overview/PROD/live_systems_overview.md) | Live Environment Business Systems Topology Overview (Caddy) | `MD` (6 KB) |
| [ZH/BackUP/Site-Migration/implementation_plan.md](../../../../internal/ops/platform-ops-toolkit/08-runbooks-and-cases/ZH/BackUP/Site-Migration/implementation_plan.md) | Full-site one-way data-flow migration and environment replication plan (Implementation Plan) | `MD` (4 KB) |
| [ZH/BackUP/Site-Migration/walkthrough.md](08-runbooks-and-cases/ZH/BackUP/Site-Migration/walkthrough.md) | Site migration and data synchronization implementation summary (Walkthrough) | `MD` (4 KB) |
| [ZH/Systems-Overview/PROD/live_systems_overview.md](08-runbooks-and-cases/ZH/Systems-Overview/PROD/live_systems_overview.md) | Live environment business systems topology overview (Caddy, ZH) | `MD` (6 KB) |
| [ZH/Systems-Overview/PROD/orchestrator_api_design.md](08-runbooks-and-cases/ZH/Systems-Overview/PROD/orchestrator_api_design.md) | Orchestrator API Design (backend scheduling API design) | `MD` (5 KB) |
| [ZH/Systems-Overview/PROD/saas_legacy_backup_guide.md](08-runbooks-and-cases/ZH/Systems-Overview/PROD/saas_legacy_backup_guide.md) | Web SaaS Legacy environment chain resources and backup guide | `MD` (3 KB) |
| [ZH/Systems-Overview/PROD/services_mapping.md](08-runbooks-and-cases/ZH/Systems-Overview/PROD/services_mapping.md) | Control plane node (jp-xhttp-contabo) service chain and proxy mapping whitepaper | `MD` (4 KB) |
| [ZH/security_architecture_matrix.md](08-runbooks-and-cases/ZH/security_architecture_matrix.md) | Full-site service architecture and security baseline matrix (Security & Architecture Matrix) | `MD` (8 KB) |
| [howto/2026-09-07-prod-login-regional-nodes-recovery.md](../../../../EN/docs/open-platform/ops-toolkit/08-runbooks-and-cases/howto/2026-09-07-prod-login-regional-nodes-recovery.md) | PROD login and regional node recovery — 2026-09-07 | `MD` (5 KB) |
| [runbook/2026-07-31-web-saas-tls-persistence-deadlock.md](08-runbooks-and-cases/runbook/2026-07-31-web-saas-tls-persistence-deadlock.md) | Case study: web-saas wildcard certificates were never actually reused (2026-07-28 ~ 2026-07-31) | `MD` (17 KB) |
| [runbook/2026-08-19-serverless-frontend-router-static-quota-optimization.md](08-runbooks-and-cases/runbook/2026-08-19-serverless-frontend-router-static-quota-optimization.md) | Architecture case: Serverless frontend static assets hitting Frontend Router quota optimization and multi-environment CDN contract | `MD` (9 KB) |

## <a id="09-plans-and-blueprints"></a>09. Plans & Blueprints

> AI Aggregator gateway planning, console evolution plans, and multi-environment resource reuse blueprints.

| File | Title / Description | Format / Size |
| :--- | :--- | :--- |
| [ai-aggregator-provider-matrix.md](../../../../internal/ops/platform-ops-toolkit/09-plans-and-blueprints/ai-aggregator-provider-matrix.md) | AI Aggregator v1 provider matrix | `MD` (3 KB) |
| [ai-aggregator-v1-cross-repo-delivery.md](../../../../internal/ops/platform-ops-toolkit/09-plans-and-blueprints/ai-aggregator-v1-cross-repo-delivery.md) | AI Aggregator v1 Cross-Repository Delivery | `MD` (3 KB) |
| [gcp-spot-ai-workspace-uat.md](../../../../internal/ops/platform-ops-toolkit/09-plans-and-blueprints/gcp-spot-ai-workspace-uat.md) | AI Workspace UAT: Existing Selfhost default path | `MD` (2 KB) |
| [hybrid-uat-multicloud-resource-reuse.md](../../../../internal/ops/platform-ops-toolkit/09-plans-and-blueprints/hybrid-uat-multicloud-resource-reuse.md) | UAT Hybrid multi-cloud resource reuse and serial deployment plan | `MD` (29 KB) |
| [release-status-console.md](../../../../internal/ops/platform-ops-toolkit/09-plans-and-blueprints/release-status-console.md) | Release status console contract | `MD` (5 KB) |
| [shared-uat-prod-multicloud-environment-delivery.md](../../../../internal/ops/platform-ops-toolkit/09-plans-and-blueprints/shared-uat-prod-multicloud-environment-delivery.md) | Shared / UAT / PROD multi-cloud environment and release pipeline plan | `MD` (57 KB) |

## <a id="10-tasks-archive"></a>10. Historical Tasks Archive

> Phased delivery records, troubleshooting logs, secret remediation ledgers, and daily work plans from 2026-07 to 2026-10.

| File | Title / Description | Format / Size |
| :--- | :--- | :--- |
| [2026-07-23-uat-web-saas-deploy-unblocking.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-23-uat-web-saas-deploy-unblocking.md) | UAT web-saas deployment unblocking — layer-by-layer log | `MD` (6 KB) |
| [2026-07-24-populate-web-saas-vault-secrets.sh](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-24-populate-web-saas-vault-secrets.sh) | 2026-07-24-populate-web-saas-vault-secrets.sh | `SH` (3 KB) |
| [2026-07-24-secret-leak-ledger.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-24-secret-leak-ledger.md) | Secret leak ledger (2026-07-24) | `MD` (3 KB) |
| [2026-07-24-web-saas-uat-session-summary.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-24-web-saas-uat-session-summary.md) | web-saas UAT enablement — session summary (2026-07-24) | `MD` (8 KB) |
| [2026-07-25-delivery-chain-workplan.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-25-delivery-chain-workplan.md) | Delivery chain workplan: CI convergence → compose completion → UAT end-to-end | `MD` (16 KB) |
| [2026-07-25-service-repo-ci-only-migration.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-25-service-repo-ci-only-migration.md) | Task plan: converge service repositories to CI-only (handoff doc) | `MD` (10 KB) |
| [2026-07-26-ci-debugging-subagents-compose-and-uat-end-to-end.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-26-ci-debugging-subagents-compose-and-uat-end-to-end.md) | Task 4 detailed plan: CI subagent debugging + four-domain compose completion + UAT end-to-end run | `MD` (16 KB) |
| [2026-07-26-console-build-and-prod-leak-audit.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-26-console-build-and-prod-leak-audit.md) | console build unblocking + PROD direct-connection audit — notes | `MD` (4 KB) |
| [2026-07-26-gitops-compose-domain-migration-plan.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-26-gitops-compose-domain-migration-plan.md) | Task 2 detailed plan: migrating `ai-workspace` / `agent-proxy` / `open-platform` to compose + Doco-CD | `MD` (7 KB) |
| [2026-07-26-single-tag-environment-replica.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-26-single-tag-environment-replica.md) | Spinning up SIT / UAT / PROD environment replicas from a single tag | `MD` (5 KB) |
| [2026-07-29-daily-snapshot-immutable-tag-and-latest-success.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-29-daily-snapshot-immutable-tag-and-latest-success.md) | Daily Snapshot: immutable tag and latest successful snapshot | `MD` (6 KB) |
| [2026-07-29-domain-wildcard-tls-reuse.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-29-domain-wildcard-tls-reuse.md) | DNS-01 wildcard TLS reuse for Caddy and stunnel | `MD` (4 KB) |
| [2026-07-29-observability-agent-deployment.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-29-observability-agent-deployment.md) | Monitoring Agent automated deployment delivery report | `MD` (2 KB) |
| [2026-07-29-rotate-domain-tls-certs.sh](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-29-rotate-domain-tls-certs.sh) | 2026-07-29-rotate-domain-tls-certs.sh | `SH` (6 KB) |
| [2026-07-30-multi-resource-vps-end-to-end-verification-summary.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-30-multi-resource-vps-end-to-end-verification-summary.md) | 2026-07-30 standalone VPS multi-domain composition (web-saas + agent-proxy) end-to-end verification and architecture optimization summary | `MD` (4 KB) |
| [2026-07-30-tech-sharing-multi-cloud-gitops-linkedin.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-30-tech-sharing-multi-cloud-gitops-linkedin.md) | 🚀 Elevating Multi-Cloud Delivery: Our Journey with Docker, GitOps, Vault, and GitHub Actions | `MD` (9 KB) |
| [2026-07-30-tech-sharing-multi-cloud-gitops.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-30-tech-sharing-multi-cloud-gitops.md) | 🚀 Multi-cloud, multi-environment Docker + GitOps + Vault automation engineering practices | `MD` (10 KB) |
| [2026-07-30-verify-vault-tls-cert.sh](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-30-verify-vault-tls-cert.sh) | 2026-07-30-verify-vault-tls-cert.sh | `SH` (2 KB) |
| [2026-07-31-upload-vault-tls-cert.sh](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-07-31-upload-vault-tls-cert.sh) | 2026-07-31-upload-vault-tls-cert.sh | `SH` (10 KB) |
| [2026-08-01-uat-probes-production-endpoints.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-01-uat-probes-production-endpoints.md) | UAT `web-saas + agent-proxy` robustness deployment acceptance test cases | `MD` (8 KB) |
| [2026-08-02-billing-caddy-cross-node-ingress.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-02-billing-caddy-cross-node-ingress.md) | Billing Caddy cross-node ingress delivery record | `MD` (2 KB) |
| [2026-08-02-uat-agent-proxy-r3-debug.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-02-uat-agent-proxy-r3-debug.md) | UAT agent-proxy r3 / r4 chain debugging record | `MD` (8 KB) |
| [2026-08-02-uat-only-dns-auto-update-audit.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-02-uat-only-dns-auto-update-audit.md) | UAT-only DNS auto-update audit and implementation record | `MD` (3 KB) |
| [2026-08-02-uat-r2-xray-billing-observability-change-log.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-02-uat-r2-xray-billing-observability-change-log.md) | UAT r2: Xray → Exporter → Billing → PostgreSQL → Accounts → Portal change log | `MD` (10 KB) |
| [2026-08-02-uat-r6-chain-closeout.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-02-uat-r6-chain-closeout.md) | UAT r6: Xray billing and real-time monitoring chain closeout record | `MD` (6 KB) |
| [2026-08-02-uat-snapshot-deploy-progress.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-02-uat-snapshot-deploy-progress.md) | UAT snapshot deployment and statistics chain progress (2026-08-02) | `MD` (6 KB) |
| [2026-08-02-uat-xray-billing-fanout-r5-rerun.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-02-uat-xray-billing-fanout-r5-rerun.md) | UAT r5: Xray → Exporter → Vector → Billing closed-loop rerun | `MD` (2 KB) |
| [2026-08-02-uat-xray-billing-observability-chain-audit.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-02-uat-xray-billing-observability-chain-audit.md) | UAT dual Xray chains segmented audit and acceptance checklist | `MD` (5 KB) |
| [2026-08-03-local-ansible-hvac.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-03-local-ansible-hvac.md) | 2026-08-03 UAT Agent Proxy Gate: local Ansible hvac dependency | `MD` (1 KB) |
| [2026-08-03-readonly-sources-web-saas-migration-plan.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-03-readonly-sources-web-saas-migration-plan.md) | Web SaaS read-only Source → Target one-way migration plan | `MD` (9 KB) |
| [2026-08-03-uat-bootstrap-runtime.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-03-uat-bootstrap-runtime.md) | UAT Bootstrap / Gate runtime issues log | `MD` (1 KB) |
| [2026-08-03-uat-destroy-redeploy-routing-fix.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-03-uat-destroy-redeploy-routing-fix.md) | UAT destroy/redeploy routing fix — 2026-08-03 | `MD` (3 KB) |
| [2026-08-03-uat-r6-final-handoff.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-03-uat-r6-final-handoff.md) | UAT r6 deployment and pipeline handoff | `MD` (23 KB) |
| [2026-08-03-uat-r7-chain-findings.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-03-uat-r7-chain-findings.md) | UAT r7: billing chain field audit and two root-cause fixes | `MD` (7 KB) |
| [2026-08-11-github-actions-observability-plan.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-11-github-actions-observability-plan.md) | GitHub Actions CI/CD observability draft plan | `MD` (13 KB) |
| [2026-08-15-github-actions-composite-actions-refactor.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-15-github-actions-composite-actions-refactor.md) | GitHub Actions Composite Actions and Vault SMTP migration | `MD` (4 KB) |
| [2026-08-19-cloudflare-uat-login-path-repair.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-19-cloudflare-uat-login-path-repair.md) | Cloudflare UAT login path fix (cross-boundary navigation + CORS 403 + gateway allowlist + error code mapping) | `MD` (11 KB) |
| [2026-08-21-uat-serverless-billing-dynamic-routing-case.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-08-21-uat-serverless-billing-dynamic-routing-case.md) | UAT Serverless Billing dynamic entry verification case | `MD` (8 KB) |
| [2026-09-04-prod-agent-proxy-debug-runbook.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/2026-09-04-prod-agent-proxy-debug-runbook.md) | PROD Agent Proxy debugging and acceptance runbook | `MD` (15 KB) |
| [handover_dns_switch_debugging.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/handover_dns_switch_debugging.md) | Handover: CD Pipeline & DNS Switch Debugging | `MD` (7 KB) |
| [migrate_multi_cloud_oidc_and_cleanup_pipeline.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/migrate_multi_cloud_oidc_and_cleanup_pipeline.md) | Migrate Multi-Cloud Auth to OIDC and Cleanup Pipeline Dependencies | `MD` (3 KB) |
| [project_planning_and_progress.md](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/project_planning_and_progress.md) | Platform Operations Toolkit (SVC.plus) - Project planning and progress | `MD` (5 KB) |
| [tag-ai-workspace-mains.sh](../../../../internal/ops/platform-ops-toolkit/10-tasks-archive/tag-ai-workspace-mains.sh) | tag-ai-workspace-mains.sh | `SH` (12 KB) |

## <a id="assets"></a>11. Visual Assets & Monitoring Topologies (Assets)

> Grafana monitoring dashboard screenshots, Process Exporter resource treemaps, UAT console UI captures, and workflow diagrams.

| File | Title / Description | Format / Size |
| :--- | :--- | :--- |
| [node-exporter.png](assets/node-exporter.png) | node-exporter.png | `PNG` (250 KB) |
| [plans/homepage/homepage-01.png](assets/plans/homepage/homepage-01.png) | homepage-01.png | `PNG` (1173 KB) |
| [plans/homepage/homepage-02.png](assets/plans/homepage/homepage-02.png) | homepage-02.png | `PNG` (1190 KB) |
| [plans/homepage/homepage-03.png](assets/plans/homepage/homepage-03.png) | homepage-03.png | `PNG` (1196 KB) |
| [plans/open-platform/homepage-overview.png](assets/plans/open-platform/homepage-overview.png) | homepage-overview.png | `PNG` (1252 KB) |
| [plans/open-platform/panel.png](assets/plans/open-platform/panel.png) | panel.png | `PNG` (1235 KB) |
| [plans/open-platform/price.png](assets/plans/open-platform/price.png) | price.png | `PNG` (1169 KB) |
| [plans/open-platform/product.png](assets/plans/open-platform/product.png) | product.png | `PNG` (1198 KB) |
| [plans/open-platform/serivces-01.png](assets/plans/open-platform/serivces-01.png) | serivces-01.png | `PNG` (1257 KB) |
| [plans/xstream-platform/homepage-overview.png](assets/plans/xstream-platform/homepage-overview.png) | homepage-overview.png | `PNG` (1252 KB) |
| [plans/xstream-platform/panel.png](assets/plans/xstream-platform/panel.png) | panel.png | `PNG` (1235 KB) |
| [plans/xstream-platform/price.png](assets/plans/xstream-platform/price.png) | price.png | `PNG` (1169 KB) |
| [plans/xstream-platform/product.png](assets/plans/xstream-platform/product.png) | product.png | `PNG` (1198 KB) |
| [plans/xstream-platform/serivces-01.png](assets/plans/xstream-platform/serivces-01.png) | serivces-01.png | `PNG` (1257 KB) |
| [platform-ops-workflow.png](assets/platform-ops-workflow.png) | platform-ops-workflow.png | `PNG` (98 KB) |
| [process-exporter-metrics.png](assets/process-exporter-metrics.png) | process-exporter-metrics.png | `PNG` (159 KB) |
| [process-exporter-treemap.png](assets/process-exporter-treemap.png) | process-exporter-treemap.png | `PNG` (101 KB) |
| [uat-console.png](assets/uat-console.png) | uat-console.png | `PNG` (339 KB) |
