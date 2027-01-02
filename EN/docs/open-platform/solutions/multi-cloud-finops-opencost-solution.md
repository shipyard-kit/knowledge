---
title: Open Platform Multi-Cloud FinOps and OpenCost Cost Governance Solution
description: 'Document Type: Implementable Solution | Version: v1.0 | Date: 2026-12-14 (Asia/Shanghai) | Status: Compiled from whitepaper plan, ledger v1, and merged GitOps declarations; plan ≠ reconciled / live data'
entity: open-platform
doc_type: solution
lang: en
status: published
tags:
  - open-platform
  - multi-cloud
  - finops
---

# Multi-Cloud FinOps and OpenCost Solution

> Document Type: Implementable Solution  
> Version: v1.0  
> Date: 2026-12-14 (Asia/Shanghai)  
> Status: Compiled from whitepaper plan, ledger v1, and merged GitOps declarations; **plan ≠ reconciled / live billing output**  
> Related Plan: [Multi-Cloud FinOps & OpenCost Deployment Whitepaper Plan](../../../../internal/ops/platform-delivery/observability/多云FinOps与OpenCost部署白皮书规划.md)  
> Related Ledger: [Multi-Cloud FinOps Unified Resource & Cost Inventory Ledger (v1)](../../../../internal/ops/platform-delivery/observability/多云FinOps统一资源与成本盘点台账-v1.md)  
> Related Observability Solution: [Observability Data Solution](observability-data-solution.md)

This solution describes how to deliver four reconcilable artifacts — "resource ledger + vendor invoices + Kubernetes allocation + variance" — on top of the existing decoupled observability storage/compute architecture, and clarifies where OpenCost should and must not be deployed.

---

## 1. Target Deliverables

Four artifacts that can be presented independently and cross-reconciled:

1. **Cloud Resource Ledger**: vendor + account + region + instance dimensions (see ledger v1)
2. **Raw Vendor Bills**: CUR / invoices / Billing Export, etc., with billing period and currency
3. **Kubernetes Cost Allocation**: OpenCost allocation (by cluster/namespace, etc.)
4. **Bill vs. Allocation Variance**: unallocated, uncovered, and double-counting risks

Rule: unreadable scopes are recorded as "uncovered"; only a successful query returning an empty set is recorded as "0 resources". Never fabricate unit prices or actual paid amounts.

---

## 2. Current Deployment Facts (Declaration Level, 2026-12-13/14)

### 2.1 Production Cluster (`prod-k3s-v6-ulhost`)

| Item | Fact | Source |
| --- | --- | --- |
| Production OpenCost workloads | **Stopped**: API / MCP / Flagger / short-retention metrics instance removed from Flux inventory; namespace retained | GitOps [#1154](https://github.com/ai-workspace-infra/gitops/pull/1154); `services/prod-k3s-v6-ulhost/opencost/kustomization.yaml` contains only `namespace.yaml` |
| Production observability collection | OTel Collector + cAdvisor/kubelet metrics feed existing authenticated OTLP archive | [#1155](https://github.com/ai-workspace-infra/gitops/pull/1155) |
| Conclusion | **Do not** describe the production OpenCost API as live; re-enabling production OpenCost requires a new explicit approval PR and acceptance |

### 2.2 Home-Lab / macOS OrbStack (`dev-k3s-v6`)

| Item | Fact | Source |
| --- | --- | --- |
| Flux entry | `environments/clusters/dev-k3s-v6` pulls `services/homelab/opencost`, `external-secrets`, `flagger`, `external-dns` | [#1156](https://github.com/ai-workspace-infra/gitops/pull/1156), [#1159](https://github.com/ai-workspace-infra/gitops/pull/1159), `workloads.yaml` |
| OpenCost | Helm chart `opencost` `2.5.36`; `defaultClusterId: prod-k3s-v6-ulhost`; UI + MCP enabled; queries `victoria-metrics.opencost-homelab.svc:8428` | `services/homelab/opencost/opencost.yaml` |
| Metric isolation | Disabled local self-scraping contamination; filters production cluster metrics by `k8s_cluster_name` | [#1162](https://github.com/ai-workspace-infra/gitops/pull/1162) |
| Archive sync | `archive-sync` CronJob with checkpoint / lock / retry | [#1160](https://github.com/ai-workspace-infra/gitops/pull/1160), [#1162](https://github.com/ai-workspace-infra/gitops/pull/1162) |
| Ingress | `https://opencost.svc.plus`: Traefik IngressRoute + Vault TLS + separate BasicAuth for UI/MCP; automated ExternalDNS (Cloudflare) publishing | [#1163](https://github.com/ai-workspace-infra/gitops/pull/1163), [#1164](https://github.com/ai-workspace-infra/gitops/pull/1164) |
| ESO / Flagger | ESO limits raised; Flagger Helm retry and timeout hardened | [#1161](https://github.com/ai-workspace-infra/gitops/pull/1161), [#1160](https://github.com/ai-workspace-infra/gitops/pull/1160) |

> **Declaration vs. Acceptance**: All items above are merged GitOps declarations. This solution does **not** claim Pods are Ready on OrbStack, DNS is globally resolved, BasicAuth login succeeds, or CloudCost returns non-empty billing rows — those remain runtime acceptance items.

### 2.3 Billing and Ledger Baseline

Excerpted from ledger v1 (collected around 2026-12-13 21:16–21:19 Asia/Shanghai); **no new numbers added**:

| Platform | Running Summary | Billing Highlights |
| --- | --- | --- |
| AWS `950604983695` | 2 Lightsail running; 1 EC2 stopped + attached/orphaned EBS | CUR `opencost-cur` `HEALTHY` yet `Executions: []`, Athena 0 rows |
| GCP (4/6 accounts authenticated) | 4 GCE + 4 disks | Has Billing Account; missing BigQuery Billing Export details; 2 GCE instances run inside AI Studio project |
| Akamai/Linode | 0 compute resources | 2026-12 invoice 4.26 USD; Object Storage CLI gap pending check |
| UCloud ulhost | 1× `prod-k3s-v6` node (2 vCPU / 3.83 GiB / 78.58 GiB) | Manual invoice ledger; OpenCost default USD estimates must be flagged `estimated` |
| Cloudflare / Alibaba Cloud / SaaS | Unauthenticated or unreconciled | See ledger gap table |

Home-Lab OpenCost declares `cloudCost.enabled: true`, yet AWS CUR still has zero initial delivery rows: enabling the flag ≠ reconciled billing output. The ledger still requires actual billing rows as the CloudCost gate.

---

## 3. Recommended Target Topology

```text
Multi-cloud inventory read-only identity ──► Ledger v1 (continuously rerun)
Vendor billing read-only identity        ──► CUR / Billing Export / invoice ledger
Prod / edge metrics ──► obs-ingest ──► HK Archive ──► (on-demand) Home-Lab VictoriaMetrics
                                                         │
                                                         ▼
                                               OpenCost (Home-Lab declaration)
                                                 UI/API/MCP @ opencost.svc.plus
                                                 allocation ← K8s metrics
                                                 cloudCost  ← billing source (accepted only once populated)
```

Principles:

1. **Single Cost Computation Backend**: Home-Lab OpenCost is currently the declared backend; production remains stopped to avoid dual backends.
2. **Separate Identities for Inventory, Billing, DNS, and Archive Sync**: Vault paths follow the FinOps plan and ledger §6.2 contract — never mix CF Tokens, CUR roles, and write credentials.
3. **Never Naively Sum VPS Bills with Their K8s Allocations**: list them in separate columns during reconciliation.

---

## 4. Rollout Phases and Release Evidence

| Phase | Action | Gate Evidence (All Required) |
| --- | --- | --- |
| A. Ledger baseline | Periodically rerun read-only inventory; onboard unauthenticated GCP/Cloudflare/Alibaba Cloud accounts | Updated ledger version; distinguishes 0 resources / insufficient permissions / unauthenticated |
| B. Observability metrics readable | Confirm prod cluster node/KSM/cAdvisor metrics reach archive or short-term query store | Instant and range query samples aligned with [#1155](https://github.com/ai-workspace-infra/gitops/pull/1155) |
| C. Home-Lab OpenCost runtime | Flux converges `homelab-opencost`; `opencost.svc.plus` TLS + BasicAuth | Pods Ready; authorized UI loads; `/allocation` and `/mcp` auth boundaries live-tested |
| D. Billing | AWS CUR first delivery >0 rows; GCP Export; UCloud manual invoices | Non-empty Athena/console results; non-empty CloudCost API or explicit documented skip |
| E. Reconciliation | Compare bill, allocation, and uncovered share in same period & currency | Variance table; never treat `estimated` values as actual spend |

If production OpenCost ever needs re-enabling: use a dedicated PR with UI disabled by default, separate permissions for MCP/CloudCost, and a written decommissioning or read-only cutover plan for the Home-Lab backend.

---

## 5. Vault and GitOps Boundaries (No Secrets)

Follows the planned path contract (examples):

```text
kv/prod/platform/finops/aws/inventory-readonly
kv/prod/platform/finops/aws/cloudcost-readonly
kv/prod/platform/finops/gcp/billing-export
kv/prod/platform/finops/linode/readonly
kv/prod/platform/finops/manual-ledger/ucloud
```

Ingress-related paths (referenced in Ingress declarations; **no secret values or roleIds copied here**):

- TLS: `CICD/domains/svc.plus`
- UI/MCP BasicAuth: `prod/services/opencost/homelab-auth`
- ExternalDNS: read-only / scoped Cloudflare token path (`prod/serverless/cloudflare`)

GitOps commits only `ExternalSecret` references and non-sensitive values.

---

## 6. Operations and Troubleshooting Entry Points

| Symptom | Check First |
| --- | --- |
| OpenCost shows no allocation | Whether Home-Lab VictoriaMetrics contains `prod-k3s-v6-ulhost`-labeled metrics; `archive-sync` cursor/lock |
| CloudCost is empty | CUR Execution status, Athena row count, feature flag, and billing identity |
| `opencost.svc.plus` unreachable | ExternalDNS records, Traefik IngressRoute, Vault TLS/BasicAuth `ExternalSecret` |
| ESO / Flagger stalled | Whether [#1161](https://github.com/ai-workspace-infra/gitops/pull/1161) limits and [#1160](https://github.com/ai-workspace-infra/gitops/pull/1160) retries converged |
| Ledger mismatches live state | Rerun read-only collection; check capture timestamp and account auth state |

Runbooks and host-side details stay in [ai-workspace-infra/docs](https://github.com/ai-workspace-infra/docs) and playbooks; this solution does not duplicate passwords or tokens.

---

## 7. Non-Goals

- Never write or echo any Access Key, Token, BasicAuth password, or private key here.
- Never treat Home-Lab declarations as an accepted production cost source of truth.
- Never delete AWS orphaned volumes or stopped instances — the ledger only flags risk; changes require separate authorization.
- Does not cover write-path implementation details for the three observability signals (see the Observability Data Solution).

---

## 8. Reference Links

- knowledge: [PR #466](https://github.com/ai-workspace-services/knowledge/pull/466)–[#469](https://github.com/ai-workspace-services/knowledge/pull/469)
- gitops: [PR #1154](https://github.com/ai-workspace-infra/gitops/pull/1154)–[#1164](https://github.com/ai-workspace-infra/gitops/pull/1164)
- OpenCost declaration directories: `services/homelab/opencost`, `services/homelab/external-dns`, `environments/clusters/dev-k3s-v6`
- Observability whitepaper and ledger: see header links
