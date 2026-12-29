---
title: Indie Developer Architecture Review Casebook · 2026
description: Reusable architecture review questions distilled from database selection, certificate recreation, cross-cloud host replacement, single-node load testing, edge routing, cross-client synchronization, and AI tool evolution.
entity: open-platform
doc_type: whitepaper
lang: en
slug: cloud-neutral-well-architected-review-cases-2026
status: review-draft
date: 2026-12-19
category: reference
tags:
- well-architected
- cloud-neutral
- indie-dev
- xconnect
- xworkmate
- finops
---

# Indie Developer Architecture Review Casebook · 2026

These cases provide empirical grounding for the [Cloud-Neutral Well-Architected Review Guide](cloud-neutral-well-architected-review.md). Each entry covers only the environment and observed behavior at that point in time. The sections below separate facts observed at the time, decisions that can be inferred, and verifications to run next. All recommended drills should be executed in an authorized, isolated environment.

## Nine Questions Distilled from a Year of Practice

| Date & Source | What Was Recorded | What to Ask First in the Next Review |
| --- | --- | --- |
| Jan · [Database Evolution Concept](https://github.com/ai-workspace-services/knowledge/blob/7cd7f81fe2cecc83ab5d7301fd516fd4fc38783a/threads/2026-01-23-serverless-db-migration.md) | At the prototype stage, minimizing idle cost took priority, with a later choice between managed and self-hosted. This document recorded the concept without migration benchmarks. | How many engineering hours of migration and maintenance will it take to pay back the fixed cost saved today? First export and import a dataset with its permissions intact. |
| Jul · [Certificate Persistence Postmortem](../open-platform/ops-toolkit/08-runbooks-and-cases/runbook/2026-07-31-web-saas-tls-persistence-deadlock.md) | Rebuilds repeatedly triggered certificate issuance and hit rate limits. Database creation, issuance, persistence, and retrieval also formed circular wait dependencies. | On a second clean rebuild, can the system reuse existing state? Verify with staging/test certificates and record which steps require the external issuer to be online. |
| Sep · [Login & Regional Node Recovery Record](../../../EN/docs/open-platform/ops-toolkit/08-runbooks-and-cases/howto/2026-09-07-prod-login-regional-nodes-recovery.md) | The verifier mixed environment domains, and one regional deployment stalled during connection. The record still listed browser sessions and real traffic pending acceptance. | Which steps were actually executed? Log in against the correct environment, refresh, fetch authorized nodes, and verify one real request along with its metering. |
| Nov · [Production Host Replacement Postmortem](../../../internal/ops/platform-delivery/clusters/prod-k3s-v6/PROD-K3S-V6-换机割接复盘与SOP操作手册-20261116.md) | The recorded planned migration took roughly 72 minutes, covering new environment provisioning, credentials, database, traffic cutover, and old-host retirement. The source host remained reachable during cutover. | If the original host suddenly becomes unreadable, can you still retrieve backups and recovery credentials? Measure preparation effort, user-visible downtime, and data gap separately. |
| Nov · [Low-Memory Node Capacity Test](../xconnect-zero/10-jp-xconnect-02-monolithic-optimization-and-capacity-report.md) | Across two 30-minute load tests, p95 latency was 207.10 ms at 40 virtual users and 4591.57 ms at 500 virtual users. The latter run had an error rate of only 0.33%. | Even when requests succeed, are users already waiting too long? Before scaling up, test intermediate load levels to find where the experience begins to degrade. |
| Dec · [VPS & Edge Traffic Split Review](xconnect-vps-cloudflare-hybrid-whitepaper.md#2026-12-04-线上复核) | Direct tests against Fluxgate with the same `Host` returned 404 for the root path and 200 for the product path. The public ingress also handled path rewriting. | Does the new upstream preserve the path and page semantics of the original entry point? Cut off the cloud upstream and the local gateway separately, then inspect what users receive. |
| Dec · [Web & App Node Sync Postmortem](../../../internal/ops/plans/xconnect-web-app-hk-node-sync-rca-20261205.zh.md) | Under the same plan, both clients displayed different nodes. Requests traversed different implementations, and edge caching could retain stale results for up to one hour. | For the same identity at the same instant, do both clients see identical entitlements and resources? Measure the worst-case propagation delay for both grants and revocations. |
| Dec · [Multi-Cloud Cost Inventory](../../../internal/ops/platform-delivery/observability/多云FinOps统一资源与成本盘点台账-v1.md) | The ledger distinguished empty query results, disabled APIs, insufficient permissions, unauthenticated access, and manual bills. | Which billed items are verified, which are estimates, and which remain unknown? Track zero usage, unreadable sources, and free-tier periods in separate columns. |
| Dec · [XWorkMate Multi-Agent Selection Record](../xworkmate/a2a-agent-mesh/00-local-baseline-audit-and-selection.md) | A read-only investigation mapped session, execution, approval, and collaboration capabilities; the selection remained at the proposal stage. | After swapping executors, does a task preserve its original delegation boundaries, approvals, and result records? Attempt recovery when a tool has executed but its receipt was lost. |

## Worked Example 1 · Can We Commit to 500 Virtual Users?

**The decision at hand** is whether this load test can be written up as a capacity commitment. Only Question 1 of Pillar 04 is evaluated, and evidence is scoped strictly to the node, script, and two load levels tested at the time. Virtual user count is a load-test input and cannot be converted directly into paying user count.

| Acceptance Criterion at the Time | 40 Virtual Users | 500 Virtual Users |
| --- | --- | --- |
| HTTP error rate below 1% | 0.10%, PASS | 0.33%, PASS |
| p95 latency no more than 1500 ms | 207.10 ms, PASS | 4591.57 ms, FAIL |

**Verdict: Not met — hold off on making an experience commitment at this load.** Under high load, p95 latency is roughly 3.06× the target. Without data on how frequently daily traffic reaches this level, the likelihood of online impact remains to be verified. Two data points are also insufficient to pinpoint the bottleneck or extrapolate a safe concurrency ceiling.

The top priority action is to add intermediate load points with the same request mix while collecting end-to-end latency, queueing, connections, and memory metrics. If throttling concurrency restores latency at the cost of widespread rejections, both criteria are still not satisfied simultaneously. Update capacity documentation only after repeatable runs at the target load meet both thresholds.

## Worked Example 2 · With Two Fallback Tiers, Can We Retire the Original Entry Point?

**The decision at hand** is whether the anonymous XConnect homepage could be handed over to the new path at that time. Only Question 1 of Pillar 03 and Question 2 of Pillar 07 are evaluated. Evidence comes from the December 4 review; login, subscription, billing, and APIs continued using the original path.

| Failure Condition | What Could Be Proven at the Time | Next Valid Evidence Required |
| --- | --- | --- |
| Route does not rewrite the root path | Direct tests already showed divergent results; the root path did not meet the normal response requirement. | Verify domain, query parameters, product content, and same-version static assets through the candidate entry point. |
| Cloud timeout or quota exhaustion | Product path 200 covered only the healthy upstream. | Inject failures in isolation, confirm the local Portal responds, and record latency. |
| Fluxgate unavailable | The architecture allowed ingress to bypass directly to Portal, but no live test under this failure existed yet. | Stop the isolated gateway and distinguish expected homepages from assets that should return 404. |
| Entire VPS unavailable | Ingress, gateway, and hot standby shared a single host; both fallback tiers fail together. | Restore in a separate environment and verify whether it can take over ingress, identity, and data when the original host is offline. |

**Verdict: Retain the original entry point and gather evidence first.** Pillar 03 Question 1 is partially verified; Pillar 07 Question 2 is unknown. When comparing costs, record the resident resource footprint of the shared Portal first. Adding an edge path adds version synchronization and failure-drill effort. Provisioning a separate host changes the failure domain, while introducing data synchronization and cutover responsibilities. Reproduce the root-path discrepancy first, fix it, and then verify each fallback layer individually. If the candidate entry point serves the wrong page or mismatched asset versions, halt traffic expansion.

## How to Append the Next Practice Record

Retain the original question, approach, environment, decision, and evidence date. Open a separate re-review record stating which prior judgment the new evidence overturned or reaffirmed. Promote an item to the general checklist only when the same class of issue recurs in a second product, or when a single failure could cause unacceptable loss. Keep the rest as scenario cases so the quick review does not grow longer every year.
