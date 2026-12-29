---
title: "V1→V6 Deployment Architecture Evolution (7/7) · Acceptance Matrix, SRE Rules & Migration Runbook"
description: Objective evidence acceptance matrix, live user confirmation records, seven SRE survival rules, and a reusable 7-phase generational migration runbook.
entity: open-platform
doc_type: blog
lang: en
slug: v1-v6-07-acceptance-matrix-and-runbook
status: published
date: 2026-11-03
category: cloud-infrastructure
tags:
- sre
- runbook
- acceptance-matrix
- golden-rules
- migration
cover: /content/00-global/assets/cover-column.webp
---
# V1→V6 Deployment Architecture Evolution (7/7) · Acceptance Matrix, SRE Rules & Migration Runbook

> **Author**: Haitao Pan / Platform Architecture & DevSecOps Practice Group  
> **Column**: WeChat Series *Racing From V1 to V6* (Part 7 of 7 · Finale)  
> **Key Metrics**: 8 core systems 100% PASS, 4 objective evidence boundaries, 7 SRE survival rules, standardized 7-phase Runbook

---

### Foreword: Respect Objective Reality & Live Evidence

Tech talks love closing on an "All Green" dashboard as if every production launch succeeded effortlessly.

As **pragmatic practitioners**, we know **real industrial systems always carry objective constraints and edges.**

In migrating V5 → V6—carrying 370 active users, 921,430 ledger records, and 42 core tables on a $24/mo 2C4G host—we achieved 100% green acceptance across 8 core systems while faithfully logging every boundary, block, and open item.

This finale shares our **objective acceptance matrix**, the **7 SRE golden rules**, and a reusable **7-phase generational migration Runbook**.

---

### 1. Objective Evidence Acceptance Matrix

![Acceptance Matrix & Objective Evidence Dashboard](assets/acceptance-matrix-dashboard.svg)

Following **read-only-audit-first and objective evidence rules**, we split verification strictly into four honest states—never painting "half tested" as "passed":
- **PASS**: Complete live read-only evidence, sanitized receipts, or two-way closed-loop verification;
- **PARTIAL**: Partially passed with bounded limits (e.g., preview passed without second apply, TCP open without app protocol response);
- **BLOCKED**: Evidence blocked by read-only permission boundaries, network isolation, or external limits—preserved faithfully without escalating privileges blindly;
- **NOT_RUN**: Planned but explicitly skipped in this round (e.g., destructive cable-pull drills).

#### Core Verification Checklist

| Domain | Check Item | Status | Objective Field Evidence & Boundaries |
| :--- | :--- | :---: | :--- |
| **Base OS** | V6 node & Debian 13 | **PASS** | Linux 6.12 kernel, dedicated 100GB disk mounted at `/data`, root and data fully isolated |
| **Cluster Control** | K3s v1.37.1 control plane | **PASS** | Single-node Ready, CoreDNS `10.53.0.10`, Pod CIDR `10.52.0.0/16`, 0 restarts |
| **Edge Ingress** | Caddy Ingress & ServiceLB | **PASS** | External-IP `172.237.24.232`, auto Let's Encrypt TLS, public DoH 200 |
| **Secrets Hub** | Vault Raft state restore | **PASS** | Raft snapshot restored, `post-unseal setup complete`, all 9 SA JWT `SecretStore` synced |
| **Data Core** | PostgreSQL & migration | **PASS** | Single-node StatefulSet on `/data`; 42 tables, 370 users, 921,430 ledger rows committed |
| **Data Catch-up** | Incremental catch-up preview | **PARTIAL** | `catchup-api --preview` showed no PK conflicts; **recorded faithfully: no 2nd apply executed** |
| **Core Services** | Accounts / Console / Billing | **PASS** | Bound to internal ClusterIP, `custom` tier merged, zero cross-gen public leak |
| **Observability** | Datakit SaaS collector | **PASS** | Limit set to 512Mi, zero `OOMKilled`, stable 22h+ at ~180Mi RSS |
| **Visibility** | Edge nodes & UI check | **PASS** | JP Agent syncing 12 clients, US 3-user allowlist; **user UI explicitly confirmed "US appeared"** |
| **Legacy Guard** | V5 delete-lock release | **PASS** | Released safely via Linode CLI while staying running; V6 `cannot_delete` lock remains active |
| **Public Proto** | PostgreSQL public probe | **PARTIAL** | DNS cut over, TCP open, native `pg_isready` unanswered (internal ClusterIP not exposed) |
| **Audit Access** | V5 `auditor` SSH access | **BLOCKED** | `auditor@104.105.141.213` SSH timed out; **followed security policy—no privilege escalation** |

---

### 2. Seven SRE Survival Rules for Pragmatic Architects

Forged across six generations and late-night incidents, here are our **7 SRE survival rules** for resource-constrained production:

![Seven SRE Survival Rules Overview Card](assets/seven-golden-rules-card.svg)

1. **Rule 1: Separation of Powers & Read-Only First**
   - Kill "one root does everything." Split hosts into `admin`, `operator`, and `auditor`; export read-only kubeconfigs; provision `db_readonly` in databases. Audit before changing anything.
2. **Rule 2: Decouple Storage From Compute**
   - Never place stateful data on OS root. Mount a dedicated block disk at `/data` and point K3s `local-path` to `/data/k3s-storage`. Even if the OS dies or reinstalls, data stays untouched.
3. **Rule 3: GitOps Single Source of Truth**
   - Ban live `kubectl edit` and ad-hoc patches. Every change enters Git via PR, clears CI, merges to main, and reconciles via FluxCD. Undocumented live edits are future outages in disguise.
4. **Rule 4: Lightweight & Cloud-Neutral—Refuse Bloat**
   - Study cutting-edge frameworks deeply, yet never chase hype. On 2C4G, refuse 3 GB+ self-hosted monitoring stacks—use Datakit + external SaaS observability at ~180Mi. Practicality always beats fashion.
5. **Rule 5: Snapshot & Transaction Safeguards**
   - For 920k-row migrations, enforce "pre-snapshot, freeze writers, verify transactions." On client timeout, never blindly retry—read back `state=applied` first. Data has no undo button.
6. **Rule 6: Pragmatic Restraint & Practicality**
   - Say "no" to over-design. Faced with single-node resource matching, skip bloated multi-virtual-node scheduling clusters and reuse clean single-node `custom` tier support. Minimal code wins.
7. **Rule 7: Objective Evidence & Respect Reality**
   - `PASS` means `PASS`; `PARTIAL` and `BLOCKED` are facts. Never dress up reports or hide open items—keep deep humility before production.

---

### 3. Reusable 7-Phase Generational Migration Runbook

#### Phase 1: Preparation & Baseline Freeze
- Verify `auditor` connectivity on source and target;
- Create encrypted local workspace (`0700`) at `~/.local/share/generation-migration/backups/`;
- Freeze source schema ensuring all 42 `identity-billing-v1` tables report `dirty=false`.

#### Phase 2: Base Host & K3s Cluster Bring-Up
- Format 100GB block volume and persist mount at `/data`;
- Run Ansible to initialize three-role OS accounts;
- Boot K3s with non-overlapping CIDRs (Pod `10.52.0.0/16`, Service `10.53.0.0/16`), **keeping ServiceLB enabled**;
- Establish temporary WireGuard P2P migration tunnel (`10.254.250.0/30`).

#### Phase 3: Vault Full State Migration & Identity Checks
- Stream source Raft snapshot into memory and verify SHA-256;
- Capture rollback snapshot on target, trigger async restore, watch logs for `post-unseal setup complete`;
- Verify Kubernetes `ServiceAccount` TokenRequest + Vault JWT auth until all 9 `SecretStore` objects report `SecretSynced`.

#### Phase 4: One-Way PostgreSQL Migration & Transaction Check
- Deploy dedicated `accounts-migration-listener`;
- Pause background writers on target and take encrypted cold backup;
- Run `migratectl transfer-api --apply` across 42 tables, verifying 370 users and 921,430 ledger rows committed;
- Run `catchup-api --preview` to evaluate incremental delta.

#### Phase 5: Service Reconciliation & Gateway Routing
- Pin immutable Commit SHAs and OCI digests in GitOps;
- Flux reconciles workloads with Console auth explicitly bound to internal ClusterIP;
- Mount Caddy Ingress ConfigMap with hash-triggered rolling reload;
- Set Datakit memory limits to `128/512Mi` to avoid `OOMKilled`.

#### Phase 6: Canonical DNS Cutover & Edge Recovery
- Save DNS rollback baseline map;
- Update 7 core canonical A/CNAME records via Cloudflare API to V6 public IP;
- Confirm JP Agent resumes 12-client sync and US Agent receives its 3-user allowlist.

#### Phase 7: User Acceptance, Delete Locks & Retirement
- Ask business users to verify live UI and record confirmation ("US appeared");
- Enable cloud `cannot_delete` lock on V6;
- Under explicit authorization, lift V5's delete lock while keeping it running;
- Hold a **14-day observation window** before final resource decommissioning.

---

### Epilogue: To Every Engineer Exploring Resource Boundaries

From V1 to V6, one small 2C4G host weathered traffic growth, midnight landmines, and 920k production ledger entries.

This isn't merely a migration story—it is a win for **pragmatic engineering**:
- **Study frontier frameworks deeply, never follow blindly**;
- **Amid endless design options, place safety, stability, and practicality first.**

May these notes and runbook serve as solid guardrails for your own systems. No matter how tight the budget or resources, clear engineering discipline builds unshakable cloud-native foundations in small spaces!

---

> **Full Series Recap**:
> - [01: Selection Philosophy & V1–V2 Origins](01-selection-philosophy-and-v1-v2.md)
> - [02: Cross-Host DR & V3–V4 Exploration](02-cross-host-dr-and-v3-v4.md)
> - [03: Extreme Cost Reduction & V5 All-In](03-extreme-cost-reduction-v5.md)
> - [04: Production Finality—V6's Four Pillars](04-v6-production-finality-four-pillars.md)
> - [05: Zero Secret Leaks & the 920k-Row Data Migration](05-vault-restore-and-92w-data-migration.md)
> - [06: 72-Hour Defusal Log & 9 Troubleshooting Battles](06-72h-nine-battles-postmortem.md)
> - [07: Objective Acceptance Matrix, 7 Golden Rules & Runbook](07-acceptance-matrix-and-runbook.md)
