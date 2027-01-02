---
title: Multi-Cloud FinOps Unified Resource and Cost Inventory Ledger (v1)
description: 'First edition of the unified multi-cloud FinOps resource and cost inventory ledger, a billing-readiness baseline built from read-only collection snapshots and observability metrics.'
entity: open-platform
doc_type: reference
lang: en
status: published
slug: multi-cloud-finops-cost-inventory-v1
tags:
  - open-platform
  - multi-cloud
  - finops
---

# Multi-Cloud FinOps Unified Resource and Cost Inventory Ledger (v1)

> [!NOTE]
> This document is the first edition of the unified multi-cloud FinOps resource inventory and billing readiness baseline report, generated from read-only live collection snapshots and observability metrics captured on 2026-12-13. All monetary figures are presented as measured values or explicitly marked estimates; **no unit prices, expiration dates, or subscription fees are fabricated**.

---

## 1. Collection Metadata and Security Audit Statement

### 1.1 Collection Timestamps and Coverage Baseline

| Target | Collection Time (UTC) | Collection Time (Asia/Shanghai) | Read-Only Identity / Data Source | Raw Snapshot File |
| --- | --- | --- | --- | --- |
| **AWS** (`950604983695`) | `2026-12-13T13:17:20Z` | `2026-12-13 21:17:20 +08:00` | `arn:aws:sts::950604983695:assumed-role/finops-inventory-readonly/finops-v1-inventory` (18 enabled Regions) | [aws_inventory.json](file:///Users/shenlan/.gemini/antigravity/brain/7f10796c-57ec-4ff0-974a-ffd9d837c1c7/scratch/aws_inventory.json) |
| **GCP** (4 authenticated accounts) | `2026-12-13T13:16:11Z` | `2026-12-13 21:16:11 +08:00` | `gcloud` read-only sessions: `astral3100@gmail.com`, `haitaopan@xworktech.com`, `haitaopanhq@gmail.com`, `manbuzhe2010@gmail.com` | [gcp_inventory.json](file:///Users/shenlan/.gemini/antigravity/brain/7f10796c-57ec-4ff0-974a-ffd9d837c1c7/scratch/gcp_inventory.json) |
| **Akamai / Linode** | `2026-12-13T13:17:10Z` | `2026-12-13 21:17:10 +08:00` | `linode-cli` authenticated session (`haitaopanhq@gmail.com`) | [linode_inventory.json](file:///Users/shenlan/.gemini/antigravity/brain/7f10796c-57ec-4ff0-974a-ffd9d837c1c7/scratch/linode_inventory.json) |
| **UCloud** (`prod-k3s-v6`) | `2026-12-13T13:19:14Z` | `2026-12-13 21:19:14 +08:00` | VictoriaMetrics read-only metric query (`kube_node_status_capacity{node="prod-k3s-v6"}`) + manual console/invoice ledger baseline | Live read-only query (no persisted credentials) |

### 1.2 Security and Compliance Statement

- **Zero-Change Statement**: The entire collection and documentation process strictly followed a **read-only principle**. No stop, restart, delete, release, or configuration change operations were performed on any cloud account, compute instance, disk, public IP, IAM policy, billing configuration, or Kubernetes cluster.
- **Zero-Leakage and Redaction Rules**:
  - Contains no Access Keys, Secret Keys, API Tokens, OAuth Refresh Tokens, Session Tokens, passwords, certificate private keys, or raw billing line-item dumps.
  - All IPv4 addresses are strictly redacted to `A.B.x.x` format, and IPv6 addresses retain prefixes only (no resources in this batch have publicly exposed IPv6 addresses).
- **Strict Status Semantics**: This ledger distinguishes five conclusion categories and never conflates them:
  1. `0 resources`: Successfully queried via a valid read-only API and confirmed the target resource set is empty.
  2. `API not enabled (SERVICE_DISABLED)`: The target cloud service API is disabled, preventing confirmation of ownership or details via that interface.
  3. `Insufficient permissions (AccessDenied)`: The read-only identity lacks the required Action permission, leaving a verification blind spot.
  4. `manual console/invoice source`: The provider does not support an automated API (e.g., UCloud `ulhost`); maintained via manual console/invoice ledger and not classified as an automated CLI gap.
  5. `Unauthenticated`: Not yet logged in locally to that account or cloud platform; pending future interactive authorization.

---

## 2. Multi-Cloud Overview Summary

| Platform | Auth Status | Coverage Scope | Running Resources | Stopped / Idle Resources | Orphaned Resources | Billing Status | Primary Gaps |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **AWS** (`950604983695`) | Authenticated (STS read-only role) | 18 enabled Regions (EC2 / EBS / EIP / Lightsail) | 2 Lightsail instances | 1 EC2 (`stopped`) + 1 EBS attached to stopped instance (`in-use`) | 1 EBS (`available`, 8 GiB `gp3`); EIP verified as `0 resources` | CUR 2.0 `opencost-cur` status `HEALTHY`, but `Executions: []` and Athena returns `0` rows; OpenCost CloudCost kept `false` | `lightsail:GetBundles` / `GetStaticIps` / `GetDisks` return `AccessDeniedException`; first CUR delivery has not arrived |
| **GCP** (incl. AI Studio) | Partially authenticated (4 / 6 known accounts) | 4 accounts / 1 organization / 7 projects (GCE / Disk / Static IP / Cloud Run / Cloud SQL / Billing) | 4 GCE instances + 4 attached disks (`pd-balanced`, 10 GiB × 4) | 0 | 0 (Static IP / Cloud Run / Cloud SQL all verified as `0 resources`) | 4 open Billing Accounts visible across 3 accounts; `haitaopan@xworktech.com` billing API is `SERVICE_DISABLED`; BigQuery Billing Export not yet connected | `manbuzhe2008@gmail.com` and `manbuzhe2026@gmail.com` not logged in; `gen-lang-client-0648439732` (AI Studio project) hosts 2 GCE instances |
| **Akamai / Linode** | Authenticated (`linode-cli`) | `haitaopanhq@gmail.com` (Linodes / Volumes / NodeBalancers / Domains / Invoices) | 0 (verified `0 resources`) | 0 | 0 (Linodes / Volumes / NodeBalancers / Domains all `0 resources`) | Retrieved 3 recent summary invoices: `2026-10` 0.00 USD, `2026-11` 0.00 USD, `2026-12` 4.26 USD | `linode-cli object-storage buckets-list` returns `Action not found` (CLI gap; Object Storage buckets pending verification) |
| **UCloud** (`ulhost`) | Manual console/invoice source (no automated API) | Single node in `prod-k3s-v6-ulhost` cluster (VictoriaMetrics capacity observation + manual ledger) | 1 K3s host node (`prod-k3s-v6`: 2 vCPU / 3.83 GiB / 78.58 GiB) | 0 | 0 | Keeps OpenCost default USD estimate marked `estimated`; actual paid bills belong in manual ledger | Not an automated CLI gap; instance ID, region, expiration date, billing cycle, and paid amount pending manual entry from console/invoices |
| **Cloudflare** | Unauthenticated | 0 (not collected) | Unknown (unauthenticated) | Unknown (unauthenticated) | Unknown (unauthenticated) | Not connected | Requires `wrangler login` or a least-privilege read-only API Token |
| **Alibaba Cloud** | Unauthenticated | 0 (not collected) | Unknown (unauthenticated) | Unknown (unauthenticated) | Unknown (unauthenticated) | Not connected | Requires `aliyun` CLI read-only RAM credentials |
| **SaaS Vendors** | Manual ledger source | 0 (reconciliation incomplete) | Pending identification | Pending identification | Pending identification | Pending invoice and bank/credit card statement reconciliation | Requires external SaaS subscription audit via invoices/email/SSO |

---

## 3. Unified Resource Inventory (All 15 Handover Fields)

> [!TIP]
> To keep all 15 handover fields complete and readable, the tables below are organized by platform. Every row strictly contains all 15 columns: **Platform, Account/Project, Resource ID, Name, Region, Type & Spec, Runtime State, Redacted Address, Created/Expiration Time, Billing Cycle, Cost & Currency, Tags, Collection Time, Evidence Source, Permission/Info Gaps**.

### 3.1 AWS Resource Inventory (1 EC2 + 2 EBS + 2 Lightsail; remaining 17 Regions and all 18-Region EIPs are `0 resources`)

| Platform | Account/Project | Resource ID | Name | Region | Type & Spec | Runtime State | Redacted Address | Created/Expiration Time | Billing Cycle | Cost & Currency | Tags | Collection Time (UTC) | Evidence Source | Permission/Info Gaps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AWS | `950604983695` | `i-0d975549c4003d0f1` | `tky-proxy.svc.plus` | `ap-northeast-1c` | EC2 / `t4g.micro` | `stopped` | Private `172.31.x.x` (no public IP) | Launched: `2026-11-12T00:33:06Z`; Expires: N/A | On-demand (pending CUR check) | Pending initial CUR delivery (Athena currently 0 rows) | `Name=tky-proxy.svc.plus` | `2026-12-13T13:17:20Z` | `aws ec2 describe-instances` (`aws_inventory.json`) | Missing actual billing lines (CUR `Executions: []`); instance is stopped |
| AWS | `950604983695` | `vol-0d6e6e06b985544d6` | `(no Name tag)` | `ap-northeast-1c` | EBS / `gp3` 8 GiB | `in-use` (attached to stopped instance `i-0d975549c4003d0f1`) | N/A | Created: `2026-09-29T05:29:27Z`; Expires: N/A | Usage-based (GB-month, pending CUR check) | Pending initial CUR delivery | `None` | `2026-12-13T13:17:20Z` | `aws ec2 describe-volumes` (`aws_inventory.json`) | Missing actual billing lines; attached to stopped EC2 and may continue accruing charges; untagged |
| AWS | `950604983695` | `vol-0292843beaa017898` | `(no Name tag)` | `ap-northeast-1a` | EBS / `gp3` 8 GiB | `available` (unattached / orphaned volume) | N/A | Created: `2026-11-11T16:35:00Z`; Expires: N/A | Usage-based (GB-month, pending CUR check) | Pending initial CUR delivery | `None` | `2026-12-13T13:17:20Z` | `aws ec2 describe-volumes` (`aws_inventory.json`) | Missing actual billing lines; orphaned unattached state; untagged |
| AWS | `950604983695` | `0300a55f-6168-4c5c-a9ca-64cdd50a7f75` | `jp-xconnect-01.svc.plus` | `ap-northeast-1a` | Lightsail / `micro_3_0` (Debian, dynamic IP) | `running` | Public `43.207.x.x` / Private `172.26.x.x` | Created: `2026-11-22T14:47:09Z` (`22:47:09` at `+08:00`); Expires: N/A | Lightsail bundle (pending `GetBundles`/CUR check) | Pending `GetBundles` / CUR check (no fabricated unit price) | `None` | `2026-12-13T13:17:20Z` | `aws lightsail get-instances` (`aws_inventory.json`) | `lightsail:GetBundles` / `GetStaticIps` / `GetDisks` return `AccessDeniedException`; untagged |
| AWS | `950604983695` | `d6daf0bd-e953-4217-829c-e4aa22f0495b` | `jp-xconnect-02.svc.plus` | `ap-northeast-1a` | Lightsail / `small_3_0` (Debian, dynamic IP) | `running` | Public `3.113.x.x` / Private `172.26.x.x` | Created: `2026-11-09T00:24:05Z` (`08:24:05` at `+08:00`); Expires: N/A | Lightsail bundle (pending `GetBundles`/CUR check) | Pending `GetBundles` / CUR check (no fabricated unit price) | `None` | `2026-12-13T13:17:20Z` | `aws lightsail get-instances` (`aws_inventory.json`) | `lightsail:GetBundles` / `GetStaticIps` / `GetDisks` return `AccessDeniedException`; untagged |

> Additional note (AWS zero-resource scope verification): EC2, EBS, and Lightsail Instances in the remaining 17 enabled Regions (`ap-east-1`, `ap-northeast-2`, `ap-northeast-3`, `ap-south-1`, `ap-southeast-1`, `ap-southeast-2`, `ca-central-1`, `eu-central-1`, `eu-north-1`, `eu-west-1`, `eu-west-2`, `eu-west-3`, `sa-east-1`, `us-east-1`, `us-east-2`, `us-west-1`, `us-west-2`), as well as EC2 EIPs across all 18 Regions, have all been verified as `0 resources`.

---

### 3.2 GCP Resource Inventory (4 GCE + 4 Persistent Disks; Static IP / Cloud Run / Cloud SQL are all `0 resources`)

| Platform | Account/Project | Resource ID | Name | Region | Type & Spec | Runtime State | Redacted Address | Created/Expiration Time | Billing Cycle | Cost & Currency | Tags | Collection Time (UTC) | Evidence Source | Permission/Info Gaps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GCP | `astral3100@gmail.com` / `project-16efb8c4-6313-4ec4-a2c` | `2319951546038304504` | `us-xconnect-01` | `us-west1-a` | GCE / `e2-custom-medium-1024` | `RUNNING` | Public `34.83.x.x` / Private `10.138.x.x` | Created: `2026-12-07T09:44:58Z` (`01:44:58` at `-08:00`); Expires: N/A | Usage-based (Billing Account `015179-438F3F-D71E2A`) | Pending BigQuery Billing Export / console billing check | `goog-ops-agent-policy=v2-template-1-7-0` | `2026-12-13T13:16:11Z` | `gcloud compute instances list` (`gcp_inventory.json`) | Missing exported actual billing amount; missing business cost-allocation tags (e.g., `service`/`env`) |
| GCP | `astral3100@gmail.com` / `project-16efb8c4-6313-4ec4-a2c` | `9187315020654228467` | `jp-xconnect-03` | `asia-northeast1-a` | GCE / `e2-custom-medium-1024` | `RUNNING` | Public `34.146.x.x` / Private `10.146.x.x` | Created: `2026-12-09T08:11:10Z` (`00:11:10` at `-08:00`); Expires: N/A | Usage-based (Billing Account `015179-438F3F-D71E2A`) | Pending BigQuery Billing Export / console billing check | `role=edge`, `service=xconnect` | `2026-12-13T13:16:11Z` | `gcloud compute instances list` (`gcp_inventory.json`) | Missing exported actual billing amount |
| GCP | `astral3100@gmail.com` / `project-16efb8c4-6313-4ec4-a2c` | `3145255114264755960` | `us-xconnect-01` | `us-west1-a` | Persistent Disk / `pd-balanced` 10 GiB | `READY` (attached to `us-xconnect-01`) | N/A | Created: `2026-12-07T09:44:58Z`; Expires: N/A | Usage-based (GB-month) | Pending BigQuery Billing Export / console billing check | `None` | `2026-12-13T13:16:11Z` | `gcloud compute disks list` (`gcp_inventory.json`) | Missing exported actual billing amount; untagged |
| GCP | `astral3100@gmail.com` / `project-16efb8c4-6313-4ec4-a2c` | `3465059843708335091` | `jp-xconnect-03` | `asia-northeast1-a` | Persistent Disk / `pd-balanced` 10 GiB | `READY` (attached to `jp-xconnect-03`) | N/A | Created: `2026-12-09T08:11:10Z`; Expires: N/A | Usage-based (GB-month) | Pending BigQuery Billing Export / console billing check | `None` | `2026-12-13T13:16:11Z` | `gcloud compute disks list` (`gcp_inventory.json`) | Missing exported actual billing amount; untagged |
| GCP | `manbuzhe2010@gmail.com` / `gen-lang-client-0648439732` | `1247381032633943487` | `jp-xconnect-04` | `asia-northeast1-a` | GCE / `e2-custom-medium-1024` | `RUNNING` | Public `34.84.x.x` / Private `10.146.x.x` | Created: `2026-12-09T16:01:21Z` (`08:01:21` at `-08:00`); Expires: N/A | Usage-based (Billing Account `01528B-E57FBB-CE441D`) | Pending BigQuery Billing Export / console billing check | `None` | `2026-12-13T13:16:11Z` | `gcloud compute instances list` (`gcp_inventory.json`) | Running in an AI Studio default project (mixed project boundary); missing billing export and tags |
| GCP | `manbuzhe2010@gmail.com` / `gen-lang-client-0648439732` | `2967671831621047116` | `jp-xconnect-05` | `asia-northeast1-a` | GCE / `e2-custom-medium-1024` | `RUNNING` | Public `35.243.x.x` / Private `10.146.x.x` | Created: `2026-12-09T10:29:57Z` (`02:29:57` at `-08:00`); Expires: N/A | Usage-based (Billing Account `01528B-E57FBB-CE441D`) | Pending BigQuery Billing Export / console billing check | `None` | `2026-12-13T13:16:11Z` | `gcloud compute instances list` (`gcp_inventory.json`) | Running in an AI Studio default project (mixed project boundary); missing billing export and tags |
| GCP | `manbuzhe2010@gmail.com` / `gen-lang-client-0648439732` | `2722300350000580031` | `jp-xconnect-04` | `asia-northeast1-a` | Persistent Disk / `pd-balanced` 10 GiB | `READY` (attached to `jp-xconnect-04`) | N/A | Created: `2026-12-09T16:01:21Z`; Expires: N/A | Usage-based (GB-month) | Pending BigQuery Billing Export / console billing check | `None` | `2026-12-13T13:16:11Z` | `gcloud compute disks list` (`gcp_inventory.json`) | Missing exported actual billing amount; untagged |
| GCP | `manbuzhe2010@gmail.com` / `gen-lang-client-0648439732` | `878889971261674316` | `jp-xconnect-05` | `asia-northeast1-a` | Persistent Disk / `pd-balanced` 10 GiB | `READY` (attached to `jp-xconnect-05`) | N/A | Created: `2026-12-09T10:29:57Z`; Expires: N/A | Usage-based (GB-month) | Pending BigQuery Billing Export / console billing check | `None` | `2026-12-13T13:16:11Z` | `gcloud compute disks list` (`gcp_inventory.json`) | Missing exported actual billing amount; untagged |

---

### 3.3 Akamai / Linode Resources and Recent Invoice Summary (`0` Active Resources)

| Platform | Account/Project | Resource ID | Name | Region | Type & Spec | Runtime State | Redacted Address | Created/Expiration Time | Billing Cycle | Cost & Currency | Tags | Collection Time (UTC) | Evidence Source | Permission/Info Gaps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Akamai / Linode | `haitaopanhq@gmail.com` | `N/A (0 active resources)` | `Linodes / Volumes / NodeBalancers / Domains` | All regions | Compute / Block Storage / Load Balancer / DNS Domains | `0 resources` (verified empty) | N/A | N/A | Monthly invoice (issued on the 1st of each month) | Recent invoice total: `2026-12-01` 4.26 USD (prior two months 0.00 USD) | N/A | `2026-12-13T13:17:10Z` | `linode-cli` (`linode_inventory.json`) | `linode-cli object-storage buckets-list` returns `Action not found` (CLI gap; Object Storage buckets pending verification) |

**Recent Linode Summary Invoices (summary totals only, no raw line items)**:

| Invoice Number | Issue Time | Label | Subtotal (USD) | Tax (USD) | Total (USD) | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `#32689405` | `2026-10-01T04:54:24` | `Invoice #32689405` | `0.00` | `0.00` | `0.00` | Zero invoice |
| `#32883274` | `2026-11-01T04:49:58` | `Invoice #32883274` | `0.00` | `0.00` | `0.00` | Zero invoice |
| `#33040753` | `2026-12-01T05:48:25` | `Invoice #33040753` | `4.26` | `0.00` | `4.26` | Active instances/volumes/LBs/domains are 0; verify November historical usage and whether any Object Storage buckets remain |

---

### 3.4 UCloud Manual Ledger Baseline Entry (`prod-k3s-v6`)

| Platform | Account/Project | Resource ID | Name | Region | Type & Spec | Runtime State | Redacted Address | Created/Expiration Time | Billing Cycle | Cost & Currency | Tags | Collection Time (UTC) | Evidence Source | Permission/Info Gaps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UCloud (`ulhost`) | `Manual ledger (account ID pending entry)` / Cluster `prod-k3s-v6-ulhost` | `prod-k3s-v6` (K8s node name; UCloud instance ID pending manual entry) | `prod-k3s-v6` | `Pending manual console entry` | `ulhost` / K3s single node (VictoriaMetrics measured capacity: 2 vCPU, 3.83 GiB RAM [`4,116,353,024 B`], 78.58 GiB ephemeral storage [`84,372,418,560 B`], 110 max pods) | `RUNNING` (cluster metrics active) | `Not collected (manual console ledger)` | Created/Expires: `Pending manual console/invoice entry` | `Pending manual console/invoice entry` | **Retains OpenCost default USD estimate (marked `estimated`)**; actual paid amount and currency pending manual invoice entry | `deployment_environment=prod`, `k8s_cluster_name=prod-k3s-v6-ulhost` | `2026-12-13T13:19:14Z` | VictoriaMetrics `kube_node_status_capacity{node="prod-k3s-v6"}` + manual ledger baseline | **`manual console/invoice source`** (UCloud does not support an automated API; not an automated CLI gap; instance ID, region, expiration date, and paid amount pending manual entry) |

---

## 4. Cost Risk List: Stopped Resources, Orphaned Disks, and Unattached IPs

> [!WARNING]
> All risk items below are identified solely from read-only inventory and topology correlation. **Any cleanup, snapshot, release, or deletion action must first be confirmed with billing evidence (initial AWS CUR 2.0 data or cloud console bills) and must never be executed without explicit human authorization.**

| Risk Level | Platform | Resource ID / Scope | Name / Region | Current State | Potential Cost and Governance Risk | Verification and Remediation Prerequisites |
| --- | --- | --- | --- | --- | --- | --- |
| **High (orphaned storage)** | AWS (`950604983695`) | `vol-0292843beaa017898` | `(no Name)` / `ap-northeast-1a` | `available` (8 GiB `gp3`, unattached, created `2026-11-11T16:35:00Z`) | Classic orphaned EBS volume with no attached instance that continues incurring capacity charges; untagged, making ownership hard to trace | Wait for initial CUR 2.0 data or console billing confirmation and verify no data retention is needed before obtaining authorization to snapshot or delete |
| **Medium (volume on stopped instance)** | AWS (`950604983695`) | `vol-0d6e6e06b985544d6` | `(no Name)` / `ap-northeast-1c` | `in-use` (8 GiB `gp3`, created `2026-09-29T05:29:27Z`, attached to `i-0d975549c4003d0f1`) | Although the attached EC2 instance is stopped, the EBS volume continues accruing GB-month storage fees | Evaluate jointly with `i-0d975549c4003d0f1` whether the workload is retired; act only after billing confirmation and authorization |
| **Medium (long-stopped instance)** | AWS (`950604983695`) | `i-0d975549c4003d0f1` | `tky-proxy.svc.plus` / `ap-northeast-1c` | `stopped` (`t4g.micro`, last launched `2026-11-12T00:33:06Z`) | A stopped instance typically incurs no EC2 compute hours, but retains an 8 GiB `gp3` volume accruing charges and risks historical configuration drift | Confirm whether `tky-proxy.svc.plus` has been replaced by Lightsail/GCP `jp-xconnect-*`; do not terminate without authorization |
| **Pending verification (permission blind spot)** | AWS (`950604983695`) | Lightsail Static IPs & Disks (14 supported Regions) | All regions | `AccessDeniedException` | Unattached Lightsail static IPs accrue hourly fees and orphaned Lightsail add-on disks continue billing; the current read-only role cannot inspect them | Add `lightsail:GetStaticIps` and `lightsail:GetDisks` to `finops-inventory-readonly` and re-run the read-only scan |
| **Pending verification (CLI gap)** | Akamai / Linode | Object Storage Buckets | `haitaopanhq@gmail.com` | CLI gap (`Action not found`) | Invoice `#33040753` on `2026-12-01` totals `4.26 USD` while compute/volumes/LBs/domains are all 0; must rule out leftover Object Storage buckets or prior-month usage | Verify Object Storage buckets and December invoice breakdown via the console or an updated CLI / read-only API |
| **Verified zero** | AWS & GCP | AWS EC2 EIP (18 Regions); GCP Static Addresses (7 projects) | Full coverage scope | `0 resources` | Read-only APIs confirmed no unattached EC2 EIPs or reserved GCP static IPs | Continue re-checking during periodic inventories |

---

## 5. Independent Verification Table of GCP and AI Studio Organizations, Projects, and Billing Ownership

> [!IMPORTANT]
> **Key Governance Finding**: **`gen-lang-client-0648439732`** under `manbuzhe2010@gmail.com` is an auto-generated Google AI Studio `gen-lang-client-*` project (display name `Default Gemini Project`), yet it also has `compute.googleapis.com` enabled and actively runs **2 GCE instances (`jp-xconnect-04`, `jp-xconnect-05`) and 2 10 GiB `pd-balanced` disks**. Future cost allocation and project governance must not classify it as a pure AI API project based solely on the `gen-lang-client-*` prefix.

| GCP Account | Auth Status | Organization | Billing Account | Project ID | Project Name | Project Classification | Key Enabled APIs | Active IaaS Resource Summary | Billing / Permission Verification Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `astral3100@gmail.com` | Authenticated | `organizations/556846462145` (`astral3100-org`, `ACTIVE`) | `billingAccounts/0185CE-B66A9E-DC3CB2` (`astral3100@gmail.com`, open) | `gen-lang-client-0794999650` | `Default Gemini Project` | **AI Studio project** (no org parent) | `generativelanguage` | `0 resources` (no GCE/Disk/IP/Run/SQL) | Billing enabled; pure Gemini API usage |
| `astral3100@gmail.com` | Authenticated | `organizations/556846462145` (`astral3100-org`, `ACTIVE`) | `billingAccounts/015179-438F3F-D71E2A` (`我的结算账号`, open) | `project-16efb8c4-6313-4ec4-a2c` | `My First Project` | **GCP infrastructure project** (under org `556846462145`) | `bigquery`, `compute`, `storage` | **2 GCE** (`us-xconnect-01`, `jp-xconnect-03`) + **2 Disks** (10 GiB × 2) | Billing enabled; one of the core edge proxy host projects |
| `haitaopan@xworktech.com` | Authenticated | None | `SERVICE_DISABLED` (unable to list) | `cloudsvcdesign-410805` | `cloudsvcdesign` | **GCP project** (no org parent) | `aiplatform`, `bigquery`, `generativelanguage`, `storage` | `0 resources` (no GCE/Disk/IP/Run/SQL) | **`cloudbilling` API returned `SERVICE_DISABLED`**; billing ownership cannot be verified via CLI |
| `haitaopan@xworktech.com` | Authenticated | None | `SERVICE_DISABLED` (unable to list) | `gen-lang-client-0704501405` | `Generative Language Client` | **AI Studio project** (no org parent) | `generativelanguage` | `0 resources` | **`cloudbilling` API returned `SERVICE_DISABLED`**; billing ownership cannot be verified via CLI |
| `haitaopanhq@gmail.com` | Authenticated | None | `billingAccounts/017E85-6BA479-C7F16F` (`我的结算账号`, open) | `gen-lang-client-0859439666` | `Gemini-` | **AI Studio project** (no org parent) | `generativelanguage` | `0 resources` | Billing enabled; pure Gemini API usage |
| `haitaopanhq@gmail.com` | Authenticated | None | `billingAccounts/017E85-6BA479-C7F16F` (`我的结算账号`, open) | `xworktech-prod` | `xworktech-prod` | **GCP infrastructure project** (no org parent) | `bigquery`, `storage` | `0 resources` (no GCE/Disk/IP/Run/SQL; GCS/BQ holdings pending billing check) | Billing enabled; shares the same Billing Account as `gen-lang-client-0859439666` |
| `manbuzhe2010@gmail.com` | Authenticated | None | `billingAccounts/01528B-E57FBB-CE441D` (`My Billing Account`, open) | `gen-lang-client-0648439732` | `Default Gemini Project` | **AI Studio project (mixed with GCE infrastructure)** | `compute`, `generativelanguage` | **2 GCE** (`jp-xconnect-04`, `jp-xconnect-05`) + **2 Disks** (10 GiB × 2) | Billing enabled; **AI Studio project hosts infrastructure VMs—cost allocation boundary must be flagged** |
| `manbuzhe2008@gmail.com` | **Unauthenticated** | Unknown | Unknown | Pending login | Pending login | Pending verification | Pending verification | Pending verification (not `0 resources`) | Not yet logged in locally via `gcloud` |
| `manbuzhe2026@gmail.com` | **Unauthenticated** | Unknown | Unknown | Pending login | Pending login | Pending verification | Pending verification | Pending verification (not `0 resources`) | Not yet logged in locally via `gcloud` |

---

## 6. AWS CUR 2.0 / CloudCost Readiness and Vault FinOps Path Plan

### 6.1 AWS CUR 2.0 and OpenCost CloudCost Readiness Check

| Component / Check Item | Identifier / Target | Current Status | Verification Details |
| --- | --- | --- | --- |
| **AWS CUR 2.0 Export** | `opencost-cur` | `HEALTHY` (awaiting first delivery) | Created `2026-12-13T11:25:45Z` (`19:25:45 Asia/Shanghai`); `Executions: []` (first billing delivery batch not yet generated) |
| **CUR S3 Bucket** | `opencost-cur-950604983695-us-east-1` | Ready (no billing data yet) | Currently contains only the 4-byte delivery validation test object; no Parquet billing files yet |
| **Glue Catalog Table** | `opencost.cur2` | `HEALTHY` | Configured with Partition Projection (`2026-01,NOW`); metadata schema is healthy |
| **Athena Query (inventory role)** | `finops-inventory-readonly` | Reachable / `0` rows | Read-only SQL query runs cleanly; returns `0` rows because no CUR batch exists in S3 yet |
| **Athena Query (CloudCost dedicated role)** | `opencost-cloudcost-readonly` | Reachable / isolated / `0` rows | Athena read-only query returns `0` rows; least-privilege isolation verified (explicit deny test for `ec2:DescribeInstances` passed) |
| **OpenCost CloudCost Toggle** | `cloudCost.enabled` | **`false` (kept disabled)** | Per established gate, keep disabled until initial AWS CUR 2.0 data lands and Athena returns `> 0` rows; `prod-k3s-v6` (UCloud) continues using default USD estimates marked `estimated` |

### 6.2 Vault FinOps Path Plan (Path Contract Only, Zero Credential Values)

Paths are standardized under Vault KV v2 prefix `kv/prod/platform/finops/...`, following **least privilege, dedicated read-only roles, STS/OIDC first, and audit isolation**:

```text
kv/prod/platform/finops/
├── aws/
│   ├── cloudcost-readonly      # OpenCost CloudCost 专用只读配置（角色 ARN、Athena workgroup/db/table、S3 桶坐标）
│   └── inventory-readonly      # 全区 FinOps 只读盘点元数据（角色 ARN、扫描 Region 列表）
├── gcp/
│   └── billing-export          # GCP BigQuery Billing Export 只读 SA 配置与 Billing Account / Project 映射
├── linode/
│   └── readonly                # Akamai/Linode 最小只读 PAT（account/linodes/volumes/object_storage:read_only）
├── cloudflare/
│   └── readonly                # Cloudflare 只读 API Token（Account Billing / Zones / Workers / R2 Read）
├── aliyun/
│   └── readonly                # 阿里云最小只读 RAM 凭据（ECS/OSS/BSS 只读）
├── manual-ledger/
│   └── ucloud                  # UCloud 手工台账索引与发票元信息（不含控制台密码）
└── saas/
    └── registry                # 外部 SaaS 订阅台账元数据与续费提醒配置
```

> Security constraint: Never store root account keys, administrator AK/SK pairs, or cloud console login passwords under these paths. Every automated pipeline or OpenCost component may bind only to the least-privilege read-only Vault policy for its required subpath.

---

## 7. Uncovered Platforms, Permission Gaps, and Next-Step Interactive Auth Guide

| Priority | Platform / Scope | Gap Type | Specific Gap Description | Next Actionable Step (Human Interaction / Least Privilege) |
| --- | --- | --- | --- | --- |
| **P0** | **AWS CUR 2.0 / CloudCost** | Asynchronous data wait | `opencost-cur` was created at `2026-12-13T11:25:45Z` with no initial delivery batch yet (`Executions: []`) | Wait for the first AWS delivery (typically 8–24 hours), re-verify with `opencost-cloudcost-readonly` that Athena `opencost.cur2` returns `> 0` rows, then enable OpenCost CloudCost after approval |
| **P1** | **AWS Lightsail** | Permission gap (`AccessDenied`) | `finops-inventory-readonly` lacks `lightsail:GetBundles`, `lightsail:GetStaticIps`, and `lightsail:GetDisks` | Append only those 3 read-only Actions to `finops-inventory-readonly` and re-run inventory to capture bundle specs/reference pricing and check for unattached static IPs or orphaned add-on disks |
| **P1** | **Missing GCP accounts** | Unauthenticated | `manbuzhe2008@gmail.com` and `manbuzhe2026@gmail.com` are not authenticated locally | Run `gcloud auth login` for each account with read-only access and re-run the multi-account inventory script for the v2 ledger |
| **P1** | **GCP `haitaopan@xworktech.com`** | `API not enabled (SERVICE_DISABLED)` | `cloudbilling.googleapis.com` is disabled, blocking CLI verification of billing bindings for `cloudsvcdesign-410805` and `gen-lang-client-0704501405` | Check billing bindings in the GCP Console, or enable `cloudbilling.googleapis.com` as needed and re-check; plan enabling BigQuery Billing Export on open Billing Accounts |
| **P1** | **UCloud (`prod-k3s-v6`)** | `manual console/invoice source` | UCloud does not support an automated API (not a CLI gap); currently missing instance ID, region, expiration date, billing cycle, and paid amount | Manually enter `prod-k3s-v6` baseline ledger fields from the UCloud console and historical invoices; retain OpenCost default USD estimates marked `estimated` |
| **P2** | **Cloudflare** | Unauthenticated | Cloudflare account is not yet connected; domains, Workers/Pages, R2, Zero Trust, and subscriptions are uninventoried | Run interactive `wrangler login`, or issue a `Read`-only API Token scoped to Account/Billing/Zones/Workers/R2 and store it at `kv/prod/platform/finops/cloudflare/readonly` |
| **P2** | **Alibaba Cloud** | Unauthenticated | `aliyun` CLI read-only credentials are not configured locally | Create a dedicated read-only RAM role/user (`ReadOnlyAccess` and `AliyunBSSReadOnlyAccess` only), configure `aliyun configure`, and add full-region resources and billing to the inventory |
| **P2** | **Akamai / Linode Object Storage** | CLI gap | Local `linode-cli object-storage buckets-list` returns `Action not found`; invoice `#33040753` on `2026-12-01` is `4.26 USD` | Upgrade `linode-cli` or query read-only API `GET /v4/object-storage/buckets` / the console to check for leftover buckets and verify the `#33040753` invoice breakdown |
| **P2** | **SaaS Vendors** | Manual ledger gap | External SaaS tools (code hosting, domain registrars, AI subscriptions, email/monitoring services, etc.) lack a unified cloud API | Cross-check the last 3 months of corporate/personal credit card statements, email invoice searches (`Invoice`/`Receipt`/`Renewal`), and DNS/SSO rosters; record all 15 handover fields in `manual-ledger / saas` with renewal cycles and expiration dates |

---

## 8. Related Solutions and Revision Notes (2026-12-14)

> This section does not alter any resource counts, amounts, or collection timestamps above; it only adds cross-links and deployment boundary clarifications.

- **Ledger Nature**: This document is a 2026-12-13 read-only snapshot baseline, not a live CMDB.
- **OpenCost Boundary**: Production OpenCost workloads have been stopped by GitOps [#1154](https://github.com/ai-workspace-infra/gitops/pull/1154); Home-Lab OpenCost / `opencost.svc.plus` is the **declared** target surface in [#1156](https://github.com/ai-workspace-infra/gitops/pull/1156)–[#1164](https://github.com/ai-workspace-infra/gitops/pull/1164). While CUR still lacks its first data delivery, CloudCost must not be treated as reconciled.
- **Actionable Solutions**: [Multi-Cloud FinOps and OpenCost Solution](../../../../products/solution/open-platform/observability/多云FinOps与OpenCost解决方案.md) · [Observability Data Solution](../../../../products/solution/open-platform/observability/可观测数据解决方案.md)
- **Solutions Collection**: [v1.0 Baseline](../../../../products/solution/解决方案合集-v1.0.md) · [v1.1 (current round)](../../../../products/solution/解决方案合集-v1.1.md)
- **Original Plan**: [Multi-Cloud FinOps and OpenCost Deployment Whitepaper Plan](./多云FinOps与OpenCost部署白皮书规划.md)
- **Observability Whitepaper**: [Observability Data Ingestion, Archiving, and Storage-Compute Separation Whitepaper](./可观测数据接入归档与存算分离白皮书.md)
