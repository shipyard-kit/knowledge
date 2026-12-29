---
title: Cloud-Neutral Well-Architected Review Guide · Indie Developer Edition
description: Modeled on the single-host hybrid deployment of prod-k3s-v6, this guide distills a seven-pillar review method from nine 2026 cases to help indie developers decide when to stay put, offload workloads, or scale out.
entity: open-platform
doc_type: whitepaper
lang: en
slug: cloud-neutral-well-architected-review
status: review-draft
updated: 2026-12-19
date: 2026-12-19
category: reference
tags:
- cloud-neutral
- well-architected
- open-platform
- xworkmate
- xconnect
- self-hosting
---

# Cloud-Neutral Well-Architected Review Guide · Indie Developer Edition

**Cloud-Neutral Well-Architected Review · v0.2**

If your model provider stops serving tomorrow, your cloud bill suddenly doubles, or your only server dies, can you restore your users' most important workflow within your budget and time limits?

This guide is built for independent developers and small teams. Pick one real user path at a time, record what has been proven, identify the worst plausible loss, and choose the single highest-value next action. The output is a one-page, reviewable decision. Start from the [One-Page Review Template](#one-page-review-template).

## Anchored on `prod-k3s-v6.svc.plus` as the Archetype

This method starts from a single host already serving multiple products. Treat the deployment shape of `prod-k3s-v6.svc.plus` as the stable baseline. Every review begins with: "What observed problem does this change solve?" When the existing architecture already meets user goals, maintenance time limits, and recovery objectives, **keeping the status quo is a valid architectural decision**.

### Runtime Boundaries of the Archetype

Read-only inspection of the host on 2026-12-19 showed roughly 2 vCPUs and 4 GB RAM, running processes associated with K3s, Traefik, Fluxgate, Next.js, Accounts, Billing, the XConnect controller, PostgreSQL, Vault, External Secrets, Flux controllers, and Flagger. The diagram below summarizes responsibilities by combining the [production deployment archive](../../../internal/ops/platform-delivery/clusters/prod-k3s-v6/PROD-K3S-V6-模块化交付与特性规划.md) with GitOps revision `0941f451`. Observation reached only the host process layer; ready Pod counts, live traffic weights, backup freshness, and long-term availability were not verified.

```mermaid
flowchart TB
    Users["Standalone Product Domains & Platform Root Site"] --> T
    subgraph Single["Single VPS · K3s · Shared Host Failure Domain"]
        T["ServiceLB / Traefik · TLS & Routing"] --> P["Shared Portal · web-saas-console"]
        T -.->|"Selected public reads"| F["Fluxgate"]
        F -.->|"Fallback-configured paths"| P
        P --> A["Accounts · Identity, Sessions & Subscriptions"]
        P --> X["Product Services · XConnect Controller, etc."]
        A --> DB["PostgreSQL · Business State"]
        B["Billing · Metering & Reconciliation"] --> DB
        V["Vault / ESO · Credential Delivery"] -.-> A
        D["Flux / Helm / Flagger"] -.->|"Versions & progressive delivery"| P
        O["Metrics, Logs & Release Observability"] -.-> D
    end
    F -.->|"Optional upstream"| Edge["Pages / Worker"]
    Git["GitOps · Target Versions & Config"] --> D
```

Solid lines denote primary business relationships in the archetype; dashed lines include optional paths and management relationships. The XConnect-specific route declaration rewrites the root path and forwards it to the shared Portal, along with other same-domain paths. The edge branch is enabled selectively by domain and path. A standalone domain does not itself require a dedicated Pod. Services declared with zero replicas must first be started, have required state restored, and pass health verification before serving traffic.

### Reviewing the Host Along One User Path

Take "a user logs in, renews a subscription, and sees updated entitlements in the client" as the path. For each change, inspect only the affected stages and keep one end-to-end record from ingress to user outcome.

| Stage Traversed | Capability Retained by This Archetype | Evidence Required |
| --- | --- | --- |
| Ingress | Traefik handles domains, TLS, and routing. Public traffic can be split selectively. | Target `Host` and actual paths return correct content; the primary site is unaffected; private requests always traverse authorized paths. |
| Business | Multiple sites share Portal; Accounts, Billing, and product services handle their own domains. | Sessions remain valid across login refreshes; payment events take effect once; Web and client read identical entitlements. |
| State | PostgreSQL persists business facts; Vault and ESO deliver credentials. | Recovery materials remain retrievable when the original host is unreachable; post-restore checks cover orders, grants, and revocations; only one writer is active during cutover. |
| Delivery | Versions are declared in GitOps, reconciled by Flux, and progressively rolled out by Flagger where applicable. | Commit, image digest, live running version, rollout result, and user requests can be correlated. Missing metrics must be explained separately. |
| Capacity | One host carries steady-state services, controllers, and temporary rollout replicas simultaneously. | Record resource requests, observed peaks, and rollout surge overhead separately. Confirm recovery remains possible when rollout, backup, and peak traffic overlap. |

### When a Single Host Is Enough

| Option | Conditions to Keep Doing This | Trigger Signals to Change Course |
| --- | --- | --- |
| **Keep single host** | Independent recovery from off-host materials works, RTO/RPO meet commitments, and headroom exists for peak load and rollouts. | Recovery still depends on the failed host, or rollout surges starve critical workflows. Fix recovery prerequisites or free resources first. |
| **Partial offload** | Public content, async jobs, or non-core analytics can be paused, retried, or rebuilt. | Compare user latency, cost, and maintenance hours before and after over the same window. Revert the split if there is no clear gain. |
| **Isolate one workload** | After queueing, limits, and off-peak scheduling, one job still degrades login, payments, or data writes. | Deploy only that executor or store separately, verify isolation gains and new failure points, and leave other components on the original path. |
| **Add an independent failure domain** | A total host-loss drill shows rebuild time or data gap exceeds business commitments. | Identify whether the bottleneck is compute provisioning, data restore, credentials, or ingress. Add off-site replicas, standby hosts, or managed services only for that bottleneck. |

Early development can start with a single application process, one persistent store, repeatable deployment steps, and off-host recovery materials. Introduce the archetype's automation incrementally only once multi-product delivery, credential rotation, or rollback frequency pushes manual upkeep past your time budget. What transfers across projects is each component's responsibility and verification method.

## Three Judgments an Indie Developer Makes First

The [2026 Practice Casebook](cloud-neutral-well-architected-review-cases-2026.md) documents nine recurring questions drawn from selections, incidents, and deliveries. They establish three ordering principles for this method:

1. **Can the user finish the task?** Write one observable outcome first — for example, the same account retrieves authorized nodes on both web and mobile. Code merge, image publish, instance readiness, and API 200 are logged separately; each proves only its own step.
2. **While I am offline, where does the damage stop?** List single points of failure across machines, vendors, and people. Suppose you sleep through the night: check whether retries keep incurring charges, whether expired grants stop automatically, and whether queued tasks duplicate writes. Prioritize failures that stop expanding on their own.
3. **When I return, can I recover or exit on my own?** Retrieve code, data, and deployment permissions first, then measure recovery time, real user downtime, and unrecovered data. One successful second deployment proves portability far better than maintaining an unused backup config.

### Pick the Project Stage Before Choosing Review Depth

| Current Stage | Verify First | Wait for This Signal Before Investing Further |
| --- | --- | --- |
| Personal prototype | First task completion, spend cap, exportable output, ability to shut off external calls. | Add recovery drills and support paths once real users depend on persistent data. |
| Hosting user data | Data isolation, backup/restore, permission revocation, deletion, and export. | Automate the slowest step once a manual restore threatens to exceed your commitment. |
| First paid revenue | Payment confirmation, entitlement activation, duplicate events, refund reconciliation, and one failed-user recovery path. | Isolate queues, connection pools, or instances only when shared contention affects other customers. |
| Multi-product & multi-client | Cross-client consistency under one identity, legacy client compatibility, blast radius of disabling one product. | Extract shared contracts once multiple products duplicate rules. Split services only for distinct capacity or failure boundaries. |

When a project spans multiple stages, merge the applicable questions. Engineering effort scales with risk. A single-host project may validly rely on restoring from backups, provided measured results meet user commitments.

## Define Neutrality and Freedom First

**Neutrality** means comparing managed services, self-hosting, and hybrid deployments under identical user outcomes, costs, and failure conditions. An individual may choose one cloud vendor, one VPS, or one model. To preserve optionality, document the replacement method and its cost first; whether to keep a second environment running continuously depends on downtime loss.

**Freedom** is grounded in the three control rights emphasized by [Open Platform](https://xworktech.com/products/open-platform). Prove each with a small drill.

| Control Right | A Drill One Person Can Complete | Record the Result |
| --- | --- | --- |
| Code | Check out a pinned version, build the components you maintain in a clean environment, or verify published artifacts and swap one external dependency. | Source, licenses, and artifact origin; what you can modify vs. only replace; missing build prerequisites. |
| Data | Export a sample dataset with members, permissions, and history; import it into another instance and sign back in. | Compare records, ownership, and access outcomes; note unexportable fields, egress fees, and duration. |
| Deployment | Using only versioned configs and rebound credentials, run the core workflow in a fresh environment, then roll back to the previous version. | Record manual steps, downtime, external consoles strictly required, and rollback limitations. |

Choosing a managed capability deliberately is completely valid. Write down the maintenance hours it saves and the trigger condition for replacing it. If exit steps exist only on paper, mark the verdict "Unverified."

## Choose Review Scenarios by User Goal

Follow the four entry points on the [XWork Technologies website](https://xworktech.com/). The first three can be used independently. Open Platform aggregates self-hosting, integration, and multi-cloud governance options that can be adopted piecemeal. For other projects, substitute your own entry points in the table below.

| User Goal | Minimum Success Path | Highest-Value Failure Drill |
| --- | --- | --- |
| [Collaborate with XWorkmate](https://xworktech.com/products/xworkmate) | Pick a model, authorize tools, and deliver an output usable back inside the project. | Model times out right after a tool write. On recovery, verify no duplicate writes, double billing, or unauthorized data egress occurred. |
| [Diagnose AI connectivity with XConnect](https://xworktech.com/products/xconnect) | Distinguish local, network-path, and server-side issues, and know the next action. | Make one target unreachable; verify diagnostics for other targets still work and exported reports contain no credentials. |
| [Connect private networks with XConnect Zero](https://xworktech.com/products/xconnect-zero) | One authorized device reaches the specified service; another device is denied. | Take the control plane briefly offline and revoke a member; check when existing grants expire, new grants are denied, and recovery takes effect. |
| [Self-host with Open Platform](https://xworktech.com/products/open-platform) | Restore one full workload in an environment you control, inspect health, and roll back. | Disconnect original managed dependencies in isolation, restore from backup, and verify identity, business data, and access permissions. |

When AI is involved, record dependencies across the four layers from the website: the **Model layer** covers available models, data destinations, and swap constraints; the **Agent layer** covers delegation scope, runtime state, and cancellation; the **Tool layer** covers read/write privileges, external side effects, and retries; the **Platform layer** covers identity, storage, delivery, and cost attribution. Document only components traversed by the task in scope.

## How One Person Runs the Review

### Step 1: Frame the Decision

Write a single actionable question — for example, "With only one VPS, should we add a permanently running standby instance for the public homepage?" List the target user, one success path, and unacceptable losses. Compare the current setup, a minimal change, and one alternative under the same traffic volume and time window.

Set four personal bounds: monthly cash cap (fixed plus usage fees), monthly maintenance hours (upgrades, troubleshooting, backups), Recovery Time Objective (RTO — from outage until users can complete the task again), and Recovery Point Objective (RPO — maximum acceptable data loss window). Set these per workload; leave unknowns blank. State explicitly what happens while you are offline overnight.

#### Compare Money, Time, and Exit Cost Side by Side

Fill out a normal month and a peak/stress month at the same business volume. Draw stress scenarios from real events — exhausted free tiers, model retry storms, or traffic spikes. Mark missing bills as unknown; annotate estimates with unit price, volume, and date.

| Comparison Item | Status Quo | Minimal Change | Alternative |
| --- | --- | --- | --- |
| Monthly cash spend (compute, storage, egress, API, backups) | TBD | TBD | TBD |
| Monthly maintenance hours (upgrades, incidents, manual reconciliation) | TBD | TBD | TBD |
| One-time migration fees, labor hours, and unmigratable data | TBD | TBD | TBD |
| Recovery time and data gap if original host is lost | TBD | TBD | TBD |
| Loss that keeps growing while maintainer is offline | TBD | TBD | TBD |

Eliminate any option that breaches an unacceptable-loss bound first. Then compare cash budget and maintenance hours separately. If an option genuinely saves monthly cash, divide one-time cash cost by monthly net savings to compute payback months. If added maintenance exceeds your personal cap, state which other task you will drop even when cash cost is lower. Without quantifiable gains, record the conditions for staying put and the trigger for re-evaluation.

### Step 2: Lock Scope and Evidence

Sketch `User → Ingress → Identity → Business Logic → Persistence → External Dependencies`. Mark where data mutates, who can retry, and who owns recovery. Keep version, environment, observation date, and guide revision together so later reviews remain comparable.

- **Quick Review (~20 min)**: Answer Question 1 of every pillar and pick the single most relevant scenario. Mark items without time as Unknown.
- **Full Review**: Cover all questions and applicable scenarios below. Recommended before first billing, storage migration, new identity providers, or major architectural changes. Schedule drills separately.
- **Targeted Re-Review**: Re-check only previous risks and adjacent paths touched by a change. State uncovered areas; do not extrapolate product-wide health.

Tag every conclusion as design spec, source/config, runtime record, or failure drill. Source code establishes intended behavior; recovery duration requires actual timing. Reference redacted commits, versions, metric windows, or drill logs. When sharing publicly, keep only conclusions and safe reproduction steps.

#### Read Release Evidence Against the Archetype

| What You Have | What It Confirms | What Remains Unproven |
| --- | --- | --- |
| PR merged, image built | Source and artifact versions are traceable. | Verify the digest referenced by GitOps and the running image version. |
| Flux synced, instance Ready | Declaration applied; instance passed configured probes. | Confirm real traffic on the target domain actually reaches this version. |
| Flagger analysis completed | Configured rollout gates were satisfied for this run. | Check sample size; separate business requests, probes, and missing data — see [progressive delivery observability review](../open-platform/platform-delivery/grafana-progressive-release-panel-and-operations-alignment.md). |
| User sees correct result on Web and App | That identity completed that path once. | Collect separate evidence for revocation, cache expiry, upstream failure, and full host recovery. |

### Step 3: Ask Questions Across Seven Pillars

The first six pillars adapt the [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html); the seventh specifically measures technical optionality for indie developers. Numbering below is local to this guide.

| Pillar | Question 1 | Question 2 | Minimum Evidence |
| --- | --- | --- | --- |
| 01 Operations | Can I correlate one failed request with its exact version? | After a month away, can I deploy and roll back alone from notes? | One change, correlated logs, and rollback result. |
| 02 Security | If I switch accounts, tenants, or devices, is the original resource denied? | After revoking access, what can old sessions, async jobs, and tools still do? | Access-denial and revocation records with effective timestamps. |
| 03 Reliability | If the sole host or a key external service fails, how fast does the core task recover? | After recovery, what was lost and which actions can retries duplicate? | One timed restore, before/after data diff, and duplicate-request test. |
| 04 Performance Efficiency | How long does a user actually wait to complete one task? | Can one heavy job slow down other users' login or checkout? | End-to-end latency, error rate, and queue time over the same load window. |
| 05 Cost | What do normal and spike months cost in cash and maintenance hours? | When free tiers run out or models keep retrying, what stops the bleed? | Bills, usage, hours, spend caps, and triggered behavior. |
| 06 Sustainability | How much compute, transfer, or model invocation does one useful task consume? | After removing idle replicas or wasted retries, do UX and RTO/RPO hold? | Resource comparison for equivalent-quality tasks, including idle time. |
| 07 Neutrality & Freedom | If I leave my current vendor tomorrow, what do I still control? | Can another environment read back data, restore auth, and finish the same task? | Three control-right drills, migration hours, and still-irreplaceable dependencies. |

For SaaS projects, also check [tenant isolation](https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/tenant-isolation.html), [noisy neighbor contention](https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/noisy-neighbor.html), and [cost attribution per tenant](https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/expenditure-awareness.html). When the same user switches between personal and team contexts, data, permissions, and billing ownership must remain unambiguous. See the [Portal & Accounts application example](cloud-neutral-saas-architecture-whitepaper.md#共享-saas-内核的边界).

### Step 4: Rate Risk and Order Actions

Assign one status to every question in scope: **Verified** (direct evidence meets goal), **Partially Verified** (covers only some paths or conditions), **Not Met** (counterexample exists), **Unknown** (key evidence missing), or **N/A** (state rationale). Tally counts per status; the sum must equal the selected questions. List unselected questions separately.

Classify known gaps using the matrix below. Severe impact means data breach, irreversible loss, erroneous billing, or core downtime exceeding RTO. Moderate means partial recoverable interruption. Minor means an easy workaround with no data harm. Base likelihood on incident history, trigger conditions, and existing safeguards. If evidence is insufficient, mark "To Verify" and name the one check that removes uncertainty.

| Impact vs. Likelihood | Low (requires multiple simultaneous conditions) | Medium (normal operations can trigger) | High (common or reliably reproducible) |
| --- | --- | --- | --- |
| Severe | High | High | Critical |
| Moderate | Medium | Medium | High |
| Minor | Low | Low | Medium |

Do not compute a composite average score. One reproducible cross-tenant read cannot be offset by six low risks. Pick one top-priority action at a time, recording expected loss reduction, added cost, verification method, and rollback path if it fails.

| Decision | When to Use |
| --- | --- |
| Pause affected change | A critical risk exists, or a stated unacceptable-loss bound is violated. Shrink blast radius, then re-verify. |
| Gather evidence first | Key conclusions are unknown, especially around recovery, auth, or real billing. Run the cheapest isolated drill first. |
| Proceed with bounded scope | Residual risk is containable within a narrow scope with stop conditions, rollback path, and review date. |
| Keep status quo | Bounds are satisfied, and alternatives cost more in labor or cash than their verifiable gain. Record re-evaluation triggers. |

### Step 5: Make Changes Re-Reviewable

Re-review using the same task, inputs, and metrics. Keep before/after evidence and unresolved items. Conclusions apply only to the recorded version, environment, and scope. Re-select affected questions whenever pricing model, storage engine, model vendor, or permission boundaries change.

## Archetype Review Record · Does XConnect Need a Dedicated Frontend Instance?

**Decision.** Keep the full-featured Portal on the single host with standalone domain routing. Retain the dedicated build option. Re-evaluate a permanently running dedicated instance only if the shared frontend exhibits reproducible contention, independent upgrade needs, or isolation requirements.

| Question Reviewed | Known Evidence | Judgment & Limitations |
| --- | --- | --- |
| 01 Q1 · Correlate request & version | Ingress declarations and rollout controllers are traceable; archives record path comparisons. | Partially Verified. Still need to tie one real business request to its running artifact. |
| 03 Q1 · Recover independently | The [host replacement record](../../../internal/ops/platform-delivery/clusters/prod-k3s-v6/PROD-K3S-V6-换机割接复盘与SOP操作手册-20261116.md) provides phased durations for planned cutover. | Partially Verified. Adding a frontend replica on the same host shares the host failure domain; total host-loss RTO is unknown. |
| 04 Q2 · Resource contention | Archetype capacity is known. Existing [remote-node load tests](../xconnect-zero/10-jp-xconnect-02-monolithic-optimization-and-capacity-report.md) target a different host. | Unknown. Remote throughput cannot be extrapolated to Portal; observe login and subscription latency during rollouts. |
| 05 Q1 · Sustainable cost | Shared setup reuses the existing instance; a dedicated setup adds independent release and upkeep obligations. | Unknown. Missing delta resource usage, bill, and maintenance hours over the same window. |

This targeted re-review covers four questions: two Partially Verified, two Unknown. Retain the current entry point. The primary action is to record schedulable headroom before, during, and after the next normal rollout, alongside login and subscription success rate, p95 latency, and running version. If core UX holds steady, do not split. If sustained interference appears, compare rate limiting, a dedicated instance, and a separate host in isolation. If the goal is surviving host loss, drill off-host recovery first.

## Worked Example · Should XConnect Keep a Second Standby Host?

Numbers below are illustrative only and separate from the live observations above. Assume a cash cap of 150 CNY/month, maintenance cap of 2 hours/month, RTO of 2 hours, and RPO of 15 minutes. Only Pillar 03 Q1 and Pillar 07 Q2 are reviewed. Assume a prior drill confirmed the VPS returns the homepage when the cloud static upstream is disabled.

| Alternative | Assumed Monthly Cash & Labor | Failure Handled | Still Needs Proof |
| --- | --- | --- | --- |
| Keep single VPS with public-page fallback | 80 CNY, 1 hr | Public upstream unavailable | Restore time and data gap after full VPS loss. |
| Add off-site backups & rebuild manifest | 100 CNY, 1.5 hr | Recovery source outside original host | Restore data on a blank host, rebind domain & credentials, complete login and subscription lookup. |
| Add permanent second host | 180 CNY, 3 hr | Shortens some compute provisioning time | Data sync, failover, and failback remain unproven; breaches both budgets. |

**Verdict: Gather evidence first.** Pillar 03 Q1 is Partially Verified; Pillar 07 Q2 is Unknown (2 questions total). Full-host loss has severe impact and unverified likelihood. Run Option 2 once in isolation, timing until a user completes subscription lookup, verifying the latest confirmed transaction and post-restore permissions. If restore exceeds 2 hours or data gap exceeds 15 minutes, identify the slow or lossy step before adding permanent compute. On drill failure, retain the original entry point and writer.

## One-Page Review Template

Copy the template below into your project notes. One row per question; change a prior verdict only when new evidence warrants it.

```markdown
# Project Name & Decision at Hand

- Version, environment, date, reviewer, guide version
- User goal & shortest success path
- Review mode, selected questions, extra scenarios, uncovered scope
- Monthly cash cap, maintenance hours cap, RTO, RPO, unacceptable losses
- Dependency chain, data writers, overnight offline behavior
- Stable baseline, components touched by this change, existing strengths worth keeping
- Final step covered by evidence (declaration / artifact / deploy / runtime / user completed task / failure recovery)

| Question | Status | Evidence & Date | Failure Consequence | Impact & Likelihood | Risk |
| --- | --- | --- | --- | --- | --- |
| 03 Q1 | Unknown | Pending restore drill | TBD | TBD | To Verify |

- Coverage tally (Verified / Partially Verified / Not Met / Unknown / N/A)
- What is portable across code, data, and deployment, and migration duration
- Cash cost and maintenance hours for status quo, minimal change, and alternative
- Decision, rationale, accepted residual risks
- Primary action, owner, done criteria, stop & rollback conditions
- Re-review date or trigger, before/after evidence
```

### Prompt for AI-Assisted Review

> Using Quick Mode of the Cloud-Neutral Well-Architected Review Guide v0.2, focus on the single user path I specify, starting by listing scope and known constraints. Read only authorized materials and distinguish design, source, runtime, and drill evidence. Answer Question 1 for each of the seven pillars. Reference prod-k3s-v6's separation of responsibilities to note what can be reused or omitted. Include a minimal failure walkthrough. Leave unknown data as unknown. Compare status quo, minimal change, and one alternative across cost, maintenance time, and migration effort. Output using the one-page template, specifying conditions for keeping the status quo and the single highest-value first action. Do not modify environments or execute real transactions.
