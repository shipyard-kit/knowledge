---
title: "AI-SaaS Observability S1 · 09: Multi-Cloud FinOps Architecture with Beakro, OpenCost, and XWorkmate"
description: "Splitting multi-agent operations cleanly across Beakro (24/7 cloud read-only sentinel), OpenCost (compute-storage-separated Home-Lab cost engine + MCP), and XWorkmate / DSH (local code & approval workbench)—validated through a multi-cloud ledger and four real FinOps cases including S3 90.4% Tier1 mis-deletion prevention and CUR 2.0 four-decimal reconciliation."
date: 2026-12-24
author: Haitao Pan
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-09-multicloud-finops.webp
entity: open-platform
doc_type: blog
lang: en
status: published
categories:
  - Workshop
tags:
  - Workshop
  - AI-SaaS Observability S1
  - FinOps
  - OpenCost
  - Beakro
  - XWorkmate
---

## Introduction: Putting Every Tool in Its Rightful Seat

When introducing AI agents to operations, teams often chase one "all-in-one" platform for telemetry, alerting, cost accounting, secrets, code edits, and releases. Real-world engineering quickly establishes cleaner boundaries:

- **Cloud Observability (Beakro / Guance)**: excels at 24/7 second-level sensing across metrics, logs, and events, but should never hold local Git repos, Vault root keys, or production write access;
- **Cost Engine (OpenCost)**: excels at translating resource metrics and cloud bills into standardized cost semantics and MCP tools, without needing to consume production cluster RAM continuously;
- **Local Workbench (XWorkmate / DSH)**: sits next to the developer with Git worktrees and intranet credentials for code edits, unit tests, and human approvals—without trying to replace 24/7 cloud monitoring when a laptop sleeps.

This pattern generalizes to SRE triage, SLO checks, and multi-repo releases. Here we validate it through **multi-cloud FinOps**.

## 1. Seven-Dimension Split: Beakro (Cloud Read-Only) vs. XWorkmate / DSH (Local Execution)

![Seven-dimension collaboration matrix between Beakro and XWorkmate](/content/06-workshops/ai-saas-observability-s1/assets/w09-02-7-dimensions-matrix.png)

| Dimension | Beakro (Cloud 24/7 Read-Only Plane) | XWorkmate / DSH (Local / Intranet Execution Plane) |
| :--- | :--- | :--- |
| **1. Knowledge** | Business definitions, Guance DQL rules, alert SOPs (including FinOps metrics) | Local repo contracts, `AGENTS.md`, cross-session engineering memory |
| **2. Automation** | **24/7 scheduled checks** (SLO, anomalies, daily cost briefs—runs even when Mac sleeps) | Local/intranet regression suites, builds, and sync jobs |
| **3. Triggers** | **Native Guance alerts and monitor events** (second-level) | Escalated Slack engineering tasks and GitHub PR events |
| **4. Skills** | Cloud read-only analysis (metrics / logs / traces / billing attribution) | Local delivery skills (IaC, GitOps, packaging, billing scripts) |
| **5. MCP Servers** | Cloud-reachable read-only MCPs (e.g., controlled `opencost.internal/mcp`) | Local-credential MCPs (Vault, Git, K3s, Athena) |
| **6. Messaging** | 24/7 cloud sentinel in Slack channels (alerts & read-only Q&A) | Local execution proxy via `dsh-im-union` (Socket Mode) for PRs & approvals |
| **7. Agent Loop** | Cloud read-only "alert triage <-> data analysis" | Multi-repo delivery (worktree edits -> tests -> human approval gate) |

![FinOps cross-plane Slack collaboration workflow](/content/06-workshops/ai-saas-observability-s1/assets/w09-03-finops-slack-workflow.png)

![Beakro Bot read-only FinOps Q&A demonstration](/content/06-workshops/ai-saas-observability-s1/assets/w09-09-beakro-bot-demo.png)

## 2. Why OpenCost Sits in the Middle: Compute-Storage Separation + On-Demand Home-Lab + MCP

1. **Lean production + Home-Lab compute**: `prod-k3s-v6` keeps only lightweight ingestion/archival (`obs-ingest.internal` / `obs-archive.internal` 24/7). OpenCost API, UI, and MCP run on a Mac Home-Lab (OrbStack `dev-k3s-v6`), where `archive-sync` replays archived metrics on boot isolated by `k8s_cluster_name`.
2. **Dual-source parity (K8s estimates + AWS CUR 2.0)**: nodes without custom pricing (e.g., UCloud `ulhost`) are explicitly flagged as estimates; AWS CUR 2.0 (Athena `opencost.cur2`) uses least-privilege read-only user `opencost-cloudcost-readonly` with Vault/ESO delivering `cloud-integration.json`.
3. **Standardized OpenCost MCP**: UI/API and MCP endpoints enforce separate BasicAuth credentials via Traefik + Vault, giving `#finops` agents one authoritative API instead of fragile ad-hoc scripts.

## 3. Multi-Cloud Asset Inventory & Cost Breakdown (Ledger v1)

![Multi-cloud FinOps asset inventory and cost structure](/content/06-workshops/ai-saas-observability-s1/assets/w09-04-multicloud-finops-stats.png)

The ledger explicitly distinguishes five states—`0 resources / insufficient permissions / API disabled / manual invoice / unauthenticated`—never fabricating figures:

### 3.1 Multi-Cloud Coverage

| Provider | Scope | Active / Idle / Orphaned Resources | Billing & Governance Status |
| :--- | :--- | :--- | :--- |
| **AWS** | 1 account, 18 enabled regions | 2 Lightsail running; 1 `stopped` EC2 (8 GiB vol); **1 orphaned 8 GiB `gp3` EBS**; 0 EIP | CUR 2.0 `opencost.cur2` wired to OpenCost |
| **GCP (+ AI Studio)** | 4/6 accounts authenticated, 1 org, 7 projects, 4 billing accounts | 4 GCE VMs + 4 × 10 GiB `pd-balanced` disks; 0 static IPs | Found **2 edge VMs running inside an AI Studio default project**; 2 accounts pending auth |
| **Akamai / Linode** | 1 account | **0 active** instances / volumes / LBs / domains | Oct & Nov invoices $0.00, yet **Dec billed $4.26** (Object Storage check pending) |
| **UCloud (`ulhost`)** | 1 node (`prod-k3s-v6`, 2 vCPU / 3.83 GiB RAM) | 1 production K3s node | No billing API; tracked via manual invoice + OpenCost `estimated` tag |
| **Cloudflare / Alibaba / SaaS** | Pending interactive auth / manual invoice | Pending | Explicitly listed in permission-gap ledger |

### 3.2 AWS Cost Structure (7-Day $8.5788 · MTD $11.6853)

- **7-day OpenCost `/model/cloudCost` ($8.5788 total)**: `AmazonS3` **$8.0500 (93.8%)**, `AmazonEC2` **$0.4542 (5.3%)**, `AmazonLightsail` **$0.0743 (0.9%)**, `PaymentCryptography` **$0.0004 (< 0.1%)**.
- **2026-12 MTD drill-down (Athena `opencost.cur2`, $11.6853 total)**:
  - `AmazonS3` accounted for **70.5% ($8.2344)**; bucket `sit-victoria-archive` alone cost $7.8655, of which **`Requests-Tier1` (PUT/LIST) drove 90.4% ($7.1127)**, `Requests-Tier2` **8.6% ($0.6797)**, and actual storage only **0.9% ($0.0731)**.
  - `AmazonEC2` **28.1% ($3.2871)** (`Usage` $0.9063 + monthly `RIFee` $2.3808); `AmazonLightsail` **1.4% ($0.1634)**.

## 4. Four Live Validation Cases

### Case 1: 7-Day S3 Spike — Blocking a Destructive 24h Bucket TTL

![Case 1: S3 Tier1 request breakdown and mis-deletion prevention](/content/06-workshops/ai-saas-observability-s1/assets/w09-05-case1-s3-tier1.png)

OpenCost flagged S3 at **93.8% ($8.0500)** and Athena traced 90.4% to Tier1 requests rather than storage. Adding a naive `Days=1` lifecycle policy would have been catastrophic: local read-only verification revealed **active JuiceFS chunks co-located in the same bucket** alongside unconsumed `logs`/`traces`. Cloud detection + local audit + human gate prevented data loss.

### Case 2: Zombie & Orphaned Asset Scan

![Case 2: Orphaned EBS volume and Linode billing audit](/content/06-workshops/ai-saas-observability-s1/assets/w09-06-case2-orphaned-ebs.png)

Surfaced an unattached 8 GiB `gp3` EBS volume, a `stopped` `t4g.micro` still holding an 8 GiB volume, and a **$4.26** December charge on a zero-instance Linode account—while confirming 0 orphaned AWS EIPs and 0 GCP static IPs.

### Case 3: GCP Project Boundary Hygiene

![Case 3: Edge VMs co-located inside an AI Studio default project](/content/06-workshops/ai-saas-observability-s1/assets/w09-07-case3-gcp-vm.png)

Project `gen-lang-client-0648439732` carried an AI Studio default prefix yet ran **2 production edge proxy GCE VMs and 2 disks**. Prefix-based chargeback would have misattributed infrastructure spend to the AI API budget.

### Case 4: Exact Dual-Source Reconciliation (Usage vs. RIFee vs. Estimates)

![Case 4: Four-decimal reconciliation between OpenCost and Athena CUR 2.0](/content/06-workshops/ai-saas-observability-s1/assets/w09-08-case4-opencost-vs-athena.png)

Comparing OpenCost `/model/cloudCost` against Athena `opencost.cur2`: `AmazonS3` ($8.2344), `AmazonEC2 Usage` ($0.9063), and `AmazonLightsail` ($0.1634) matched to **four decimal places**; the exact $2.3808 delta equaled monthly `AmazonEC2 RIFee`, while UCloud stayed tagged `estimated`.

## 5. Summary

FinOps is not a single dashboard—it is an engineering system uniting **Tools × Process × People × Cost × Collaboration -> Actionable Insight**: saving real spend without ever risking production data for a few dollars.
