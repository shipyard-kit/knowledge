---
title: Feature Environments, Full-Link Traffic Lanes & Progressive Delivery for Lightweight Full-Stack Systems
description: Targeted at Next.js, Go, PostgreSQL, and K3s All-in-One, comparing environment boundaries, SIT/UAT acceptance, feature lanes, rolling updates, blue-green, and canary combinations, costs, and evolution paths.
entity: open-platform
doc_type: whitepaper
lang: en
slug: feature-environments-traffic-lanes-k3s-whitepaper
status: research-proposal
date: 2026-10-26 00:00:00+08:00
author: shenlan
category: technical-research
tags:
- technical-research
- whitepaper
- kubernetes
- preview-environments
- progressive-delivery
---

# Feature Environments, Full-Link Traffic Lanes & Progressive Delivery for Lightweight Full-Stack Systems

> Technical research and architectural recommendations compiled on 2026-10-26 (Asia/Shanghai). Covers terminology, Kubernetes implementation, trade-offs among the three approaches, Selfhost fit, traffic-tagging cost, cluster count, and technology selection. No deployments, route modifications, or production re-acceptances were executed; this document does not supersede current release policy.

## 1. Background and Recommendations

The system under study is a lightweight stack composed of a Next.js frontend, Go services, and PostgreSQL. Historical deployment records describe a V5 K3s All-in-One setup consolidating Web-SaaS, database, Vault Server, and Grafana/observability onto a single 2C4G VPS to minimize resident costs. That context comes from prior records rather than a live inspection; previously incomplete acceptances remain governed by their respective receipts.

We recommend starting with a "stable production control plane + dedicated non-production base platform + on-demand feature environments," reusing Helm, Flux, and existing ingress controllers. Establish isolated call chains and data isolation first; consider shared baselines and full-link header tagging only after measured benefits justify the cost.

Core division of labor: **Lanes handle parallel development verification; SIT/UAT handle tiered acceptance; rolling updates deliver compatible, accepted releases.** Blue-green and canary are selected based on release risk and resource budget; generation rebuilds continue using dedicated candidate and data-handover procedures.

## 2. Three Orthogonal Dimensions

| Dimension | Question Answered | Implementation Examples |
| --- | --- | --- |
| Environment boundary | How far are data, permissions, resources, and blast radius isolated? | Prod/non-prod clusters, networks, Vault identities, DB roles |
| Version organization | How do multiple features coexist and get selected? | PR Preview, Feature Environment, shared baseline + feature lanes |
| Release strategy | How is a selected version replaced and ramped? | RollingUpdate, blue-green, canary |

SIT verifies service integration; UAT verifies business acceptance. Both may execute inside designated lanes or in dedicated persistent environments — they are not release strategies. Rolling updates likewise do not provide feature-identity-based version selection.

Traditionally, multiple features merge and queue into fixed SIT/UAT environments. Feature environments shift isolated verification left (pre-merge), yet combined candidates must still be tested together: "each PR passing individually" does not imply the combination passes.

**Current gates must be distinguished from target design.** Existing collaboration standards enforce PR→SIT, merge→UAT, and stable release tag→PROD, with Vault/OIDC bound to workflow, ref, and environment. As an interim step, PR lanes can sit inside the existing SIT boundary while merged changes continue through existing UAT. Shifting UAT left into the same PR lane is a target design requiring review and coordinated CI, environment-protection, and identity-policy updates — PR identities must never be granted production capabilities.

## 3. Terminology and Deployment Patterns

- **Feature Environment**: A runtime environment organized per feature.
- **PR Preview / Review Apps**: Preview deployments created automatically per PR.
- **Traffic Tagging / Lane**: Selecting service versions based on a trusted request marker.
- **Full-Link Tagging**: Propagating the marker across inter-service calls to select matching versions at every hop; async paths require separate design.
- **Feature Flag**: Runtime control of feature visibility; composable with the above, though it alone does not provide pre-merge deployment or data isolation.

| Pattern | Structure | Advantages | Cost & Fit |
| --- | --- | --- | --- |
| Full preview | Deploy full app stack and isolated deps per feature | Explicit paths; easy-to-verify isolation | Higher replication cost; fits small service counts and large changes |
| Shared baseline + delta lane | Deploy only changed services; reuse non-prod baseline for the rest | Fewer duplicated app replicas | Complex propagation, routing, and data context; fits many parallel services |
| Hybrid | Delta lanes for routine changes, full environments for major ones | Allocates cost by risk | Requires clear selection criteria and lifecycle rules |

A Namespace is not a complete security boundary; pair it with RBAC, NetworkPolicy, resource quotas, and dedicated credentials. Full preview also does not require replicating Vault or the entire observability stack per lane.

## 4. Recommended Topology and Cluster Count

```mermaid
flowchart TB
  PR["Feature PR / Multi-Repo Changes"] --> CI["CI Tests & Immutable Images"]
  CI --> G["GitOps Pinned Version Manifest"]
  G --> N["Dedicated Non-Prod K3s"]
  N --> A["PR A Namespace: Next.js + Go + Test DB"]
  N --> B["PR B Namespace: Next.js + Go + Test DB"]
  A --> V["SIT Checks / Business Acceptance"]
  B --> V
  V --> C["Combined Candidate Verification & Existing UAT Gate"]
  C --> R["Stable Release Artifacts & Prod Approval"]
  R --> P["Production K3s: Stable Apps + PG + Vault + Observability"]
```

Full-link traffic tagging can technically run within a single cluster; neither multiple clusters nor one cluster per lane are required. For this scenario, one production cluster plus one on-demand non-production cluster primarily isolates faults and permissions. Two clusters colocated on the same physical host do not isolate host failure or resource contention.

| Option | Cost Characteristics | Verdict |
| --- | --- | --- |
| Single cluster, multiple Namespaces | One fewer control plane; shared resources | Acceptable for controlled experiments; prod and test share a failure domain |
| Prod + non-prod (two clusters) | Adds non-prod node, storage, and upkeep | Recommended target; non-prod can be single-node and on-demand |
| One cluster per lane | Duplicated control planes and management overhead | Unnecessary for normal features; reserve for cluster-level tests |
| Temporary candidate cluster for upgrades | Extra cost only during drill windows | Ideal for generation, DB, and infrastructure upgrades |

Stacking multiple preview stacks and a service mesh permanently on the current 2C4G production All-in-One host is not recommended. Single-node keeps costs low but is not HA; extra replicas, PDBs, or rolling strategies cannot eliminate whole-host failure.

## 5. Phase-1 Stack Selection for Next.js + Go + PG

For the overall responsibilities of the Rust proxy, Next.js/Node.js frontend, Go API, and PostgreSQL — plus their relationship to Product Profiles and VPS hybrid deployments — see the [Cloud-Neutral SaaS Platform Architecture & Evolution Whitepaper](cloud-neutral-saas-architecture-whitepaper.md#现代-saas-核心技术栈).

| Layer | Phase-1 Choice | Trigger to Evolve Later |
| --- | --- | --- |
| Artifacts | Build OCI images separately for Next.js and Go, pinned by digest | Multi-repo unified release manifest |
| Deployment | Reuse Helm with per-lane values | Restrict overridable keys; block arbitrary cluster-scoped resources |
| GitOps | Reuse Flux and existing declaration entry points | Auto-generate lane declarations behind identity & config validation |
| Ingress | Reuse installed controller with preview-specific hostnames | Evaluate Gateway API implementations when concrete needs arise |
| Internal calls | Explicit Kubernetes Service addresses | Evaluate L7 tagging when call chains grow complex |
| PG | Dedicated non-prod PG with per-lane database + role | Separate instance for PG version/extension/restore testing |
| Secrets | Dedicated test identity synced via ESO/existing mechanism | Zero access to prod secrets; evaluate shared Vault blast radius separately |
| Testing | Go tests, API contract/integration tests, Playwright | Reuse existing acceptance cases scoped by change |
| Rollout | Native Deployment RollingUpdate | Evaluate Argo Rollouts + gateway integration for fine-grained traffic splits |

```text
pr-123.preview.example.com
  → Next.js-pr123
  → same-origin /api or server-side proxy
  → Go-pr123
  → PG database_pr123 (dedicated role)
```

Next.js reads runtime config on the server side; keep browser calls on same-origin APIs wherever possible. `NEXT_PUBLIC_*` variables are inlined at build time — do not assume changing env vars at deploy time rewrites baked browser URLs. Static server prerendering can likewise bake values in; verify along the actual rendering path. Running multiple versions simultaneously also requires checking static assets, Server Actions, and session compatibility rather than health endpoints alone. See the [Next.js environment variables guide](https://nextjs.org/docs/app/guides/environment-variables).

Database/schema naming alone is not complete authorization: restrict each lane role strictly to its own database and audit `PUBLIC`, `CONNECT`, and object privileges. Shared PG still shares CPU, I/O, connections, and instance failure domain. Use synthetic or redacted data; guard test payments, refunds, notifications, webhooks, and production collector consumers with sandboxes and egress controls.

## 6. Requirements for Full-Link Traffic Tagging

At ingress, derive `x-feature-lane` from an authenticated test identity or authorized hostname, stripping or overwriting untrusted external headers with the same name. A lane tag is never an authorization credential.

Gateway API `HTTPRoute` can route by hostname, header, and path, but requires an implementing controller — installing CRDs alone creates no data plane. See [HTTP routing](https://gateway-api.sigs.k8s.io/guides/user-guides/http-routing/).

With Istio or another L7 proxy/routing layer internally, Go and Next.js must still propagate allowlisted context headers on outbound HTTP/gRPC calls; proxies do not automatically copy inbound headers onto newly created outbound requests. Shared baseline intermediate services must propagate context as well. See [Istio request routing](https://istio.io/latest/docs/tasks/traffic-management/request-routing/).

```text
Non-prod baseline: Console-base → Accounts-base → Billing-base
billing lane:      Console-base → Accounts-feature → Billing-feature
```

Define two explicit behaviors: when a service has no declared feature version, use baseline per manifest; when a declared feature version fails, fail loudly rather than silently falling back to baseline and producing a false pass.

Database writes from shared services need a separate design: a baseline service with a static connection pool cannot route writes to per-lane databases from a header alone. Initially, replicate stateful write services alongside their dependency closure; if multi-tenant data routing is introduced later, audit pooling, transactions, tenant auth, and data invariants.

Async messages must carry lane attributes and use isolated queues/topics or controlled dispatch — sharing a consumer group does not isolate traffic. Explicitly toggle cron jobs per lane. Caches, object storage, idempotency keys, and sessions also require isolation. Emit lane, version, and commit in logs/traces; avoid unbounded PR labels in metrics to prevent high cardinality, and clean up telemetry config upon teardown.

Istio offers Sidecar or Ambient modes. Ambient's L4 ztunnel cannot perform HTTP header routing; L7 capabilities require a waypoint proxy. See the [official Waypoint documentation](https://istio.io/latest/docs/ambient/usage/waypoint/).

## 7. Cost Model and Selection Criteria

Full-link tagging primarily adds routing infrastructure, app propagation, data isolation, and operational overhead. It may reduce duplicated app replicas, but does not automatically shrink database, recovery, or external side-effect isolation costs.

| Cost Category | Isolated Preview Stack | Shared Baseline + Full-Link Tagging |
| --- | --- | --- |
| App replicas | Replicate required call chain per lane | Replicate changed services + required write deps |
| Routing platform | Ingress and fixed Service addresses | Adds mesh/proxy or application routing layer |
| Engineering effort | Env parameterization, isolated data, lifecycle | Plus propagation, async dispatch, shared-service context |
| Operations | Quotas, cleanup, dependency versions | Plus mesh upgrades, rule conflicts, hop-by-hop debugging |
| Verification | Functional & integration tests | Plus negative tests for cross-lane leaks, dropped tags, fallback |

Estimation formulas:

```text
Monthly delta cost = node/storage/egress/backup fees + engineering & ops labor
Preview resources  = base platform + active lanes × per-lane app/data delta + rollout surge
Tagging benefit    = avoided duplicate deploy cost − added proxy, refactor & upkeep cost
```

On-demand start/stop does not stop all charges: disks, snapshots, reserved IPs, and load balancers may continue billing per cloud provider rules. This study does not verify pricing and omits unverified monthly fees or person-day estimates.

The retained Istio 1.24 benchmark notes that at 1,000 HTTP req/s with 1 KB payloads, a two-thread Sidecar uses roughly 0.20 vCPU and 60 MB RAM; that is a specific benchmark, not low-traffic usage or a sizing recommendation. See the [official performance guide](https://istio.io/latest/docs/ops/deployment/performance-and-scalability/). Purely as arithmetic, 10 such proxies total ~600 MB RAM before counting the control plane, ingress, or app replicas — unsuitable for blindly sizing a 2C4G host.

Before committing, measure four states: bare baseline, one full preview, two parallel previews, and a mesh PoC. Track peak RAM, CPU, PG connections/I/O, disk growth, latency, spin-up/teardown time, and debugging labor. Upgrade to shared tagging only once avoided duplication exceeds ongoing added cost.

## 8. Placing Rolling, Blue-Green, and Canary

| Strategy | Strengths | Constraints | Usage Here |
| --- | --- | --- | --- |
| RollingUpdate | Incremental replacement; reuses capacity | Old/new coexist briefly; cannot target specific users | Default for compatible stateless services |
| Blue-Green | Cut ingress after new env is ready; old app stays intact | Double app footprint; DB changes do not revert with routing | Use when capacity and clean switchover warrant |
| Canary | Gradual ramp by user/ratio watching business metrics | Needs routing + meaningful sample size; higher control complexity | Introduce once fine-grained ramping is required |
| Independent generation candidate | Verifies bootstrap, migration, and recovery | Temporary extra resources + data handover cost | Vn→Vnext, major PG upgrades, full host replacements |

Kubernetes RollingUpdate tunes `maxSurge` and `maxUnavailable`, paired with readiness probes, graceful shutdown, and connection draining. On 2C4G, verify extra Pods can actually schedule; a single replica with zero headroom cannot guarantee zero downtime. See [Kubernetes rolling updates](https://kubernetes.io/docs/tasks/run-application/update-deployment-rolling/).

Evolve PG schemas via expand → compatible app deploy → backfill/transform → contract. Run migrations as controlled standalone Jobs with locks, retries, and version checks. Gate Accounts/Billing consumers, cron jobs, and writers independently. Application rollback does not roll back data; once the target produces new writes, DNS cannot simply flip back to the old database.

## 9. Relationship to V4→V5 and Existing Acceptance

Routine feature lanes, rolling updates on existing environments, and clean generation rebuilds are three distinct risk tracks. Generation upgrades continue pinning artifacts, validating fresh installs, reconciling migrations, running isolated restores, verifying repeat deploys, and observing stability; writer handover follows existing approval boundaries.

| Target | Reused Check Scope |
| --- | --- |
| Console changes | Pages, sessions, APIs, and relevant business reconciliation |
| Accounts/Billing changes | Auth, quotas, billing, ingest→store→API→UI, and idempotency |
| Combined candidate | Multi-feature composition, protocol/schema compatibility, pinned regression |
| Shared deploy/restore logic | Fresh install, idempotency, restore, and impacted dependencies |
| Generation candidate | All applicable checks, single-writer handover, and post-cutover acceptance |

Keep statuses strictly `PASS`/`FAIL`/`BLOCKED`/`NOT_RUN`; document rationale for N/A. Bind every run to `run_id`, image digest, script SHA, schema, data snapshot boundary, exit code, and redacted evidence. Existing 23-group checks serve as a test catalog; never report partial execution as passing all 23 groups.

Related authoritative records:

- [V5 K3s Runtime Snapshot & Status](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/records/prod-v5-k3s-20261025/prod-v5-vps-to-k3s-runtime-and-acceptance-20261025.zh.md)
- [23-Group Deployment & Migration Acceptance Template](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/records/prod-v5-k3s-20261025/deployment-migration-acceptance-checklist.template.zh.md)
- [GitHub/Vault Identity Policy Matrix](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/records/prod-v5-k3s-20261025/github-vault-role-policy-matrix-20261025.zh.md)
- [Cross-Generation Deployment & Regression Evidence Index](../../content/02-iac-devops/cloud-infrastructure-devsecops-baseline/records/generation-deployment-evidence-index-20261025.zh.md)

The links above point to existing records; this document does not update their historical acceptance statuses.

## 10. Delivery Ownership and Declarative Contract

| Owner | Responsibilities |
| --- | --- |
| App Repos / Artifacts | Business code, tests, immutable images, and Chart artifacts |
| GitOps | Lane targets, versions, dependencies, and non-sensitive refs |
| IaC | Cloud resources, DNS, CMDB, and state identity |
| Playbooks | Host/K3s config, DB permissions, backup & restore execution |
| Toolkit | Orchestration, authorization, check selection, receipts, and gates |

Conceptual manifest illustration (**not an existing schema or directly applyable resource**):

```yaml
lane: billing-pr-123
baselineRelease: accepted-release-id
artifacts:
  console: console-image-digest
  accounts: accounts-image-digest
  billing: billing-image-digest
dataProfile: isolated-test
externalEffects: sandbox
owner: feature-owner
expiresAt: approved-expiry
```

Real implementations must add source repo/PR/SHA, config version, schema, resource budget, dependency closure, seed data, evidence, and cleanup policy. Lifecycle spans request → authorize → build → deploy → verify → pin candidate → close → reclaim; PR reopen, concurrent updates, and expiry cleanup must be idempotent. Delete only resources owned by the lane and approved for cleanup, preserving required evidence and restore points.

Separate identities for system administration, business runtime, and read-only audit. Run app processes as non-root; runtime accounts never inherit cluster-admin or DB superuser; audit accounts cannot read secrets, exec, or escalate via alternate APIs. Record non-root business containers separately from rootless container runtimes.

## 11. Evolution Roadmap and Open Verifications

| Phase | Deliverable Goal | Entry Criteria for Next Phase |
| --- | --- | --- |
| A: Single full preview | One Namespace, isolated apps/test DB, preview domain, SIT receipt | Repeatable create/destroy; resource and business isolation pass |
| B: Multi-lane automation | Cross-repo manifests, quotas, TTL, combined candidate & existing UAT | Sustained parallel demand backed by cost samples |
| C: Shared delta lanes | Mesh/routing PoC, propagation, data and async isolation | Savings exceed added upkeep; zero cross-lane leaks |
| D: Prod progressive rollout | Canary or blue-green with business metric gates | Capacity headroom, valid observability, drilled rollback |

- [ ] Inventory existing Charts, ingress controllers, Flux, identity gates, and all writers.
- [ ] Measure production baseline and isolated non-prod preview capacity to set concurrency caps.
- [ ] Verify cross-lane PG access denial, secret-read denial, and NetworkPolicies.
- [ ] Verify auth callbacks, cookies, Next.js multi-version assets, and business reconciliation.
- [ ] Verify queues, jobs, caches, idempotency keys, and external side-effect isolation.
- [ ] Verify concurrent PR updates, failure retries, expiry, and teardown.
- [ ] Pin combined candidates, verify merged artifacts, and promote only compliant stable releases to prod.
- [ ] Separately review gate changes implied by decoupling physical SIT/UAT environments.
- [ ] If running a tagging PoC, test spoofed headers, dropped propagation, fallback masking, and cross-lane write denial.

All items above are follow-up research actions, not completed work. Prioritize A/B first; adopt C/D only when demand and evidence justify them, keeping generation upgrades on their own independent acceptance track.

## 12. Feature-Level Isolated Deployment: Confirmed Target Flow

This cycle confirms the following target design: **One non-prod K3s → one Namespace per feature → multi-repo PR pinned manifest → isolated test DB → pin candidate after SIT for UAT → merge to `main` after combined verification → reclaim feature environment.** This is a design decision for feature lanes; workflows are not yet implemented and do not automatically modify existing CI/Vault gates.

The feature is the lifecycle unit. Multiple PRs share one feature ID, Namespace, preview domain, and candidate manifest — closing one PR must not prematurely tear down the whole lane. Distinct features deploy separate replicas even when modifying the same service.

```text
Feature: billing-refund
Domain:  billing-refund.preview.example.com
Linked:  Console / Accounts / Billing PRs
                  │
          CI builds pinned images
                  │
     Generate candidate manifest revision-3
                  │
         Non-prod K3s Namespace
         feature-billing-refund
                  │
    SIT: contract / integration / regression
                  │
       Pin candidate, promote to UAT
                  │
    UAT: login / business flow / reconciliation
                  │
   Check combined candidate against latest main
                  │
          Merge PRs after acceptance
                  │
  Verify merge output & archive acceptance evidence
                  │
    Reclaim feature route & test data resources
                  │
          Delete feature Namespace
```

### 12.1 Associations and State

| Object | Example / Constraint |
| --- | --- |
| Feature identity | `billing-refund`, unified across repos, validated naming |
| Namespace | `feature-billing-refund`, all workload resources labeled with feature owner |
| Domain | `billing-refund.preview.example.com` (example only); DNS/TLS/route ownership recorded |
| PR set | Explicit repo, PR number, head SHA, and required-member flag |
| Candidate | `revision-3`, pinning full image digests, Chart/config versions, and data baseline |
| Database | Dedicated test database and role created/reclaimed via authorized workflow |
| Acceptance | SIT/UAT results bound to identical candidate fingerprint with `run_id` and evidence index |
| Lifecycle | create → SIT → candidate freeze → UAT → combined verify → merge → archive → reclaim |

After SIT passes, the exact same candidate enters UAT — never rebuild from a floating branch. Any change to participating PR commits, deploy configs, or seed baselines produces a new revision and reruns impacted checks; stale receipts cannot certify a new candidate.

Combined verification pins every PR alongside target `main` SHAs. Re-run whenever target branches advance, PRs merge piecemeal, or conflicts occur; multi-repo merges are non-atomic, so merge order and compatibility windows must be declared. If merge outputs produce different artifacts, run targeted regression before teardown.

### 12.2 Progressive Delivery Inside the Feature Namespace

Routine SIT iterations default to RollingUpdate. When old/new coexistence or cutover behavior needs testing, deploy `stable`/`candidate` workload pairs inside the same feature Namespace, route candidates via the preview ingress, and flip after acceptance. Initially use a dedicated candidate hostname or authorized testers without requiring automated percentage splits or a service mesh.

If `stable` and `candidate` share one test database, verify schema and protocol compatibility first; switching between separate test databases requires explicitly reconciling data differences. Feature switches and teardowns never touch production routes, databases, or writers.

### 12.3 Reclaim Contract

"Destroy Namespace after merge" must be implemented as a controlled feature-level reclaim workflow, not an unconditional hook on any single PR close event:

1. Confirm all required PRs are merged, merge results verified, and active validations complete; cancelled features use a separate cancel state.
2. Archive the pinned manifest, acceptance receipts, and required recovery artifacts to durable storage outside the Namespace with a retention period.
3. Pause or remove the lane's GitOps target first so Flux does not recreate resources after deletion; define Helm/Flux uninstall, prune, and retain policies explicitly.
4. Stop consumers and cron jobs, drain controlled test work, and revoke external ingress and lane credentials.
5. Reclaim test databases/roles, object prefixes, queues, and exclusive DNS records strictly by owner; never delete shared wildcard DNS, shared PG instances, Vault, or observability infrastructure.
6. Handle PVCs/snapshots per retention policy before deleting the Namespace. Namespace deletion does not guarantee PV, cloud disk, or external database cleanup; audit storage reclaim policies and final billed resources.
7. Emit a reclaim receipt; partial failures remain retryable rather than marked complete, and never force-delete finalizers to bypass resource cleanup.

TTL identifies and reclaims expired environments. Active UAT or investigation-pinned lanes must be protected by leases/retention flags; reopening a PR requires a fresh candidate and explicit data seeding rather than assuming prior resources survive.

### 12.4 Phase-1 Implementation Boundary

Phase 1 reuses K3s, Helm, Flux, existing ingress, and non-prod PG, adding only feature manifests, feature-parameterized deployments, SIT/UAT candidate state, and reclaim orchestration. GitOps stores non-sensitive declarations; Toolkit validates PR sets, candidate fingerprints, and authorization; database and infra actions stay with existing execution owners. PR builds never receive production credentials.

This pattern delivers full isolated call chains to solve pre-merge verification first. Evaluate hop-by-hop tagging over a shared baseline only if real future demand warrants reducing duplicated services; do not make a service mesh a Phase-1 dependency.
