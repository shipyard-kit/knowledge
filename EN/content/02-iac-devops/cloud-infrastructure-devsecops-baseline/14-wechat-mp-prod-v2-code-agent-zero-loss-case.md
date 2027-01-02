---
title: "Production v2 Multi-Point Failure Recovery Retrospective: AI Agent Safeguarding 300 Tenants and 120K Ledger Rows With Zero Data Loss"
description: Facing 7 cascading failures during a production upgrade, immutable artifacts, incremental migrations, and in-memory sandbox verification achieved zero data loss across 300 users, 120 subscriptions, and 120K+ usage ledger rows—executed autonomously by a Code Agent under defined engineering skills and safety guardrails.
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - ai-agents
  - gitops
---
# Production v2 Multi-Point Failure Recovery Retrospective: AI Agent Safeguarding 300 Tenants and 120K Ledger Rows With Zero Data Loss

![AI Code Agent Production Recovery Zero Data Loss Overview](../../../../assets/images/prod-v2-code-agent-recovery-cover.jpg)

> **Overview**: Facing 7 cascading failures during a production upgrade, immutable artifacts, incremental migrations, and in-memory sandbox verification preserved 300 users, 120 subscriptions, and 120K+ usage ledger rows with zero data loss. **The entire recovery was executed autonomously by a Code Agent operating strictly within defined engineering Skills and safety guardrails.**

---

To many engineers, letting an AI touch production feels like "letting a rookie fly a jet"—one slight hiccup and it will hallucinate, run reckless commands, and turn a minor outage into an irreversible data disaster.

Yet during our recent major production upgrade (`PROD V2`), we ran an uncompromising live test:

Confronted with **7 cascading traps—OCI image 404s, PostgreSQL syntax errors, schema audit conflicts, missing permissions on newly created tables, and more**—no human engineer stayed up all night fighting fires at a terminal. **A Code Agent autonomously diagnosed the root causes, submitted PR fixes, ran in-memory sandbox verification, and completed the smooth rollout inside predefined safety guardrails.**

Final scorecard: **300 registered users, 120 active subscription records, and 120K+ usage ledger rows preserved to the exact row, with container restart counts all holding at 0.**

---

### Background and Architecture Foundation: A Classic Full Self-Host Production Stack

Before diving into the postmortem, here is the production baseline (`web-saas-prod-v2`):

* **Control-plane stack**: A classic high-performance modern web stack using **Caddy (reverse proxy / TLS gateway) + Next.js (console frontend) + Node.js / Go (Accounts & Billing core microservices) + PostgreSQL (persistent primary DB)**, deployed fully self-hosted via Docker Compose on a single high-spec cloud host;
* **Declarative ops toolchain**: A four-stage closed-loop release pipeline linking **SSH (maintenance workstation entry) → Playbooks (precise Ansible orchestration / grants) → GitOps (declarative repo pinning immutable tags/digests) → Doco-CD (lightweight host-side CD controller)**.

This design balances extreme cost-efficiency with high throughput, yet makes upgrades perilous: **the host is tightly coupled to the `/data/postgresql` data disk**. If an automation script goes rogue or emits dirty writes, data can be corrupted on the spot.

---

## 1. The Horror Scene: 7 Cascading Deep Traps During the Upgrade

The upgrade goal was crystal clear: evolve the underlying **database schema smoothly from `2026101502` to `2026101703`** while rolling out new Accounts, Billing, and Console releases.

Because compute sits right next to the mounted `/data/postgresql` data volume on a single host, any sloppy automation would be fatal.

Moving from `r1` through `r5`, the system slammed into 7 consecutive brick walls:

1. **Image returned 404**: During build, the underlying Config Digest was written into config instead of the pullable Manifest Digest, so GHCR rejected the pull.
2. **Postgres rejected timeout syntax**: The migrator passed Go-native `5m0s` to PostgreSQL, which the SQL parser rejected outright.
3. **Friendly fire on self-audit**: At startup, Accounts flagged the migrator's own audit table `accounts_controlled_migration_history` as an "unknown rogue business table" and refused to start.
4. **Billing gate lagged behind**: Billing's safety check rigidly expected the old schema version and failed closed upon seeing the new DB schema.
5. **New tables lacked DML grants**: The maintenance role ran the incremental SQL, but the 9 newly created email tables were never granted to the app role—every write crashed.
6. **Accidental touch on legacy environment**: Troubleshooting briefly modified the old PROD `.env.prod`, requiring immediate idempotent rollback.
7. **Composite tag parsing bug**: After recovery, Billing parsed the `:sha-xxx@sha256:xxx` image reference and mistook the digest for the tag.

Under that pressure, a less disciplined engineer might have snapped—running `migrate force`, hacking the DB by hand, or blindly restoring an old backup over live data.

The Code Agent stayed calm. Why?

---

## 2. Why Didn't It Crash? 4 Hardcore Engineering Guardrails Locking the AI In

The AI protected production data not because it was "clever," but because **deterministic rules (Skills & Guardrails) enforced by platform engineering constrained every move**:

### 1. Strict Immutable Artifacts (Three-Way Hash Interlock)
In the final successful `r5` release, code commits, image digests, and GitOps declarations were strictly interlocked:
* **GitOps**: `060dadeca933700254d9...`
* **Accounts image**: pinned to `sha256:6d70a8ff...` (matching source `8c7ecd9c...`)
* **Billing image**: pinned to `sha256:ae7b56e2...` (matching source `8cdd4e95...`)

**The host pulls only pinned `sha256` digests—floating `latest` tags are strictly forbidden.** Even if the controller retried frantically, the Agent could never deploy unverified code.

### 2. Rehearse in an In-Memory (`tmpfs`) Sandbox Before Touching Production
This was the single strongest safeguard for zero data loss. Rather than testing against production, the Agent spun up a **PostgreSQL container running on ephemeral RAM disk with no external ports and no production mounts**:
1. Restored the SHA-256-verified old production backup into the RAM sandbox, reconstructing all 300 users, 120 subscriptions, and 120K ledger rows;
2. Extracted key tables (users, ledger, billing, etc.) and computed a **stable deterministic hash fingerprint** to compare against production;
3. Printed only a single boolean to stdout: `Equal: True` (zero plaintext user data logged, preventing leaks);
4. Verified the patched migration binary in the sandbox—confirming the 5-minute timeout fix and idempotent skips across all three SQL steps—then destroyed the sandbox immediately.

### 3. Controlled Incremental State Machine — Never "Flip the Table"
Upgrades strictly followed expand → switch → contract:
* `2026101502` → `2026101701` (SQL checksum matched)
* `2026101701` → `2026101702` (SQL checksum matched)
* `2026101702` → `2026101703` (SQL checksum matched, `dirty=false`)

**Iron rule: never reset tables, never truncate data, never force-clear `dirty` state.** Any failed check trips the circuit breaker immediately; fixes must move forward-only with zero destructive rollbacks.

### 4. Least-Privilege Ansible Grants
For failure #5 (missing grants on new tables), the Playbook was strictly scoped to grant `SELECT/INSERT/UPDATE/DELETE` only on the 9 audited new email tables. It never altered table ownership, role privileges, or global default privileges—keeping blast radius minimal.

---

## 3. Clean Victory: Zero-Disruption Hot Swap and Full Baseline Freeze

Once the Code Agent landed every code and permission fix and triggered the final `r5` reconciliation, everything snapped into place:

* **Surgical single-service swap**: Doco-CD replaced only the Billing container; Accounts, Console, and PostgreSQL never moved;
* **Zero downtime, zero jitter**: Restart counts across all 4 core services stayed pinned at **0**;
* **Seamless data continuity**: The usage ledger resumed ticking cleanly from 120,019 rows to 120,700+, with Free-plan 5 GiB quotas and monthly consumption completely intact.

Once production recovered, the team and Agent agreed: **immediately enter Feature Freeze and perform a complete state inventory**:
* Catalog all domains, routes, and pinned OCI digests;
* Document Vault KV secret path manifests (paths and versions only—never plaintext secrets);
* Produce `0700/0600`-protected full database and Vault snapshots to lock in the golden baseline for future cross-host drills (such as the V3 host).

---

## 4. Toward Standardization: From "One-Off Self-Healing" to Reusable DR and A/B Rolling Updates

Many teams declare victory as soon as production stops burning. After completing recovery, this Code Agent went one step further: **turning the rescued golden state into reusable engineering assets—without adding features, restarting production, or mutating live data.**

Within the next 13 minutes, the Agent committed immutable deliverables on an isolated branch (`feat/web-saas-cold-dr-recovery-20261018`):

1. **Archived Technical Whitepaper**:
   Authored and archived the *PROD V2 Cold Backup / DR / Cross-Host Recovery Whitepaper* (zero secret leakage), codifying domain routing, immutable digests, Vault path manifests, schema checksums, and fingerprint checks.
2. **Generalized Ansible Cold Recovery Role (`web_saas_cold_recovery`)**:
   Distilled the manual and sandbox rehearsal steps into reusable IaC (`web-saas-cold-recovery.yml`). Supports `v2`, `v3`, and future `vN` variants (`service_variant`) with controlled snapshot export, cross-host transfer, sandbox restore, and receipt consistency self-checks.
3. **Architecture Roadmap: Moving From Heavy SIT/UAT/PROD Toward Single-Host A/B Safe Rolling Updates**:
   Traditional setups rely on heavyweight SIT → UAT → PROD stacks that cost more and drift easily.
   With cold backup and cross-variant recovery ready, we are now piloting a **single-host / cross-host A/B rolling blue-green model**:
   * **Shadow instance in parallel**: Bring up the target version (e.g., `web-saas-prod-v3` as Track B) alongside the live `v2` instance (Track A);
   * **Zero-downtime data pre-warming**: Use `web_saas_cold_recovery` to automate snapshot loading, incremental migration rehearsals, and boolean stable-hash fingerprint verification;
   * **Instant Caddy cutover and lossless rollback**: Adjust Caddy reverse-proxy weights/ports to cut A/B traffic seamlessly—and snap back to Track A in milliseconds on any anomaly, ending nerve-wracking in-place upgrades.

---

## 5. Reflection: What Kind of Platform Engineering Does the AI Era Demand?

This tense yet clean recovery offers two sharp reminders for teams adopting AI agents:

1. **Never let AI "run naked" in production**: AI power comes not from giving it broad freedom to improvise, but from using mature platform engineering standards (immutable artifacts, preflight gates, state machines) to keep every action inside safe bounds.
2. **A system that converges safely is the real win**: Having no outages is luck; catching faults layer by layer and letting an Agent open fix PRs and converge safely is true architectural resilience.

When platform engineering guardrails are rock solid, **AI agents stop being mere demo toys—they become the most tireless, disciplined SRE teammates on your production floor.**
