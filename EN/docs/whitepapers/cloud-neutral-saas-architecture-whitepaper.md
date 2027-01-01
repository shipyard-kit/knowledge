---
title: Cloud-Neutral SaaS Platform Architecture and Evolution Whitepaper
description: Drawing on the AWS SaaS Lens, explains how a shared control plane, composable product modules, and tiered tenant isolation support XConnect, XConnect-Zero, and XWorkMate, detailing the decision rationale for provisioning, metering, migration, and scaling.
entity: open-platform
doc_type: whitepaper
lang: en
slug: cloud-neutral-saas-architecture-whitepaper
status: published-baseline
updated: 2027-01-01
date: 2026-12-04
category: reference
tags:
- portal
- accounts
- billing
- content-service
- distribution
- xconnect
- xconnect-zero
- xworkmate
- ai-workspace
- fluxgate
- opentelemetry
- core-api-v1
- postgresql-18
- cloud-run
- surface-manifest
- frontend-kernel
- homepage-manifest
- rls
- static-analysis
- architecture-governance
---

# Cloud-Neutral SaaS Platform Architecture and Evolution Whitepaper

**2026-12-25 (Baseline `v2026.12.25`) · Complete technology stack, target architecture, multi-form deployment, and Core API v1 implementation whitepaper.**

The goal is to enable an individual or small team to operate multiple product sites and multi-platform apps with a single set of control services. The architecture evolves around **shared SaaS kernel + product modules + infrastructure adapters + product Profiles**. We first validate subscriptions and delivery with XConnect, then validate network authorization with XConnect-Zero, and finally validate how different products collaborate to complete tasks with XWorkMate / AI Workspace.

[Shipyard Community Edition](#shipyard-community-edition) organizes this architecture into a reusable multi-tenant site-building template.

**The core decision** is to let multiple products reuse one set of tenant and entitlement rules while each owns its business data and execution processes. A new product first integrates with the [four contract categories](#the-kernel-fixes-only-four-contract-categories) and selects an [isolation model](#shared-first-choosing-isolation-strength-by-capability) as needed. Phase 1 reuses existing processes and repositories; the actual cost of onboarding products drives the next split.

## An Open AI Workspace

Users can submit a task from any device, choose approved models, Agents, tools, and data, and later check progress, take over, or retrieve results from another device. **AI Workspace organizes the user's work, XWorkMate provides the interaction and execution entry point, XConnect provides on-demand connectivity, and Open Platform gathers reusable open solutions.** Individuals can use only the connectivity service or use only the workspace to work with public materials. XConnect-Zero is introduced under resource policies only when private resources are involved.

Take "generating a weekly report from team materials" as an example: the user selects the scope of materials on desktop, the Agent retrieves allowed content through read-only tools, the model drafts the report based on the snippets approved for transmission, and the user reviews citations and saves the report on mobile. Publishing to an external system is a separate action requiring separate write authorization. The user should be able to inspect the delegator, read scope, execution logs, and attribution of results and costs.

| Role in the Workspace | Responsibility in the Weekly Report Task | Independently Replaceable or Revocable Part |
| --- | --- | --- |
| **XWorkMate** | Displays tasks, sources, progress, and deliverables, supporting cross-device handoff. | Reuses the workspace, session, and run identifiers when switching clients. |
| **XConnect / XConnect-Zero** | Provides on-demand connectivity and access paths to private resources. | Even after network reachability is established, the data service must still verify document permissions. Once network access is revoked, the task must not retry to bypass policy. |
| **Open Platform Open Solutions** | Provides the reference architecture, connector contracts, deployment guides, and acceptance criteria for the weekly report solution. | Teams can replace models, data sources, or deployment environments while preserving provenance and audit records. |
| **Models** | Generates drafts within the data scope and budget allowed by the task. | Fallback models must also satisfy data-handling constraints; if they cannot, the user decides whether to narrow the scope. |
| **Agents** | Plans steps, saves execution progress, and handles cancellation and resumption. | Constrained by the delegated scope; on resumption, re-verifies authorization and skips external writes that have already completed. |
| **Tools and Data Sources** | Searches, cites, saves, or publishes. Data sources hold original access rights; the workspace records cited versions and result attribution. | Reading, modifying, and external publishing are authorized separately. Removing a connector stops new invocations and handles existing copies per retention policy. |

**Openness progresses in three steps.** First, web and native clients use the same set of versioned interfaces. Next, first-party products compose capabilities through public contracts. Finally, an external read-only connector validates onboarding, quotas, revocation, and uninstallation. Only when external developers genuinely need independent publishing are the verified interfaces packaged as an SDK. The shared kernel can always complete login, subscription, and product management in environments where AI modules are disabled.

## Product, Technology, Ecosystem, Extensions, and Open Source

These five dimensions are used to evaluate whether a new capability is worth maintaining long term. Taking the team weekly report as an example: users purchase or enable the workspace, developers connect data sources, and operators select a self-hosted option. All three parties can upgrade or exit independently, provided data, authorization, and version boundaries are clear.

### Product · Let Each Product Do One Thing Independently

Individual users obtain a client and establish connections through XConnect. Team administrators manage private networks through XConnect-Zero. Knowledge workers complete and deliver tasks in XWorkMate / AI Workspace. Each product should have its own first-run experience, support entry point, and exit path. Dependencies, pricing, and authorization scopes are explained only when a task genuinely depends on another capability.

Track first-connection success rate, first controlled-network access success rate, and first cross-device task delivery rate separately. For combined experiences, additionally measure the time from authorizing a data source to producing a verifiable report. Record the failing step first before deciding whether to improve a single product or inter-product collaboration.

### Technology · Make the Same Business Capabilities Portable

Use a Rust proxy, Next.js / TypeScript, Go API, and PostgreSQL as the self-hosted baseline. Product Profiles select modules, and environment configuration binds infrastructure. Every solution must state the minimum required processes, which state must be persisted, and which external services can be swapped. Prioritize letting a single host carry the core flow, then adopt K3s, edge offloading, or standalone services based on traffic and isolation needs.

Measure portability with relocation drills. Have another maintainer restore the same product's configuration and data in a new environment, verify accounts, entitlements, resource permissions, and deliverables, and record recovery time, manual steps, and services still tied to the original environment. For secrets, rebind credential references in the target environment.

### Ecosystem · Open Platform Is a Collection of Open Solutions

**Open Platform is a collection of open Solutions aimed at self-hosted users, developers, and integration teams.** It combines product modules, infrastructure adapters, models, Agents, tools, data, and third-party extension contracts into reproducible practices. In the current plan, the solution collection does not have its own separate Product Profile, account system, or subscription. A solution may use a single product or connect multiple products with a team's existing systems.

| Candidate Solution | Who Uses It and How It Composes | How to Accept and Exit |
| --- | --- | --- |
| [Self-Hosted and Hybrid Delivery](xconnect-vps-cloudflare-hybrid-whitepaper.md) | Small teams deploy product sites with Portal, Accounts, and PostgreSQL, adding Fluxgate and public edge caching as needed. | With edge offloading turned off, login, subscriptions, and the homepage still work, and data can be restored to another environment. |
| [Team Private Network Access](../xconnect-zero/README.md) | Administrators combine an existing identity provider, XConnect-Zero, and internal data services, controlling network membership and document access separately. | New members can access only approved resources. After removal from the group, verify both network and data permissions are revoked. |
| [Cross-Device AI Knowledge Collaboration](../../../internal/ops/plans/ai-workspace-agent-memory-variants.zh.md) | Integration teams connect user-chosen models, read-only data connectors, and a weekly report Agent to XWorkMate. Private data uses controlled networking on demand. | Users can trace citations, hand off tasks, and export reports. After swapping models or removing connectors, saved artifacts remain readable per permissions. |

Each solution is delivered with a versioned specification listing applicable scenarios, maintainers, dependency versions, sample configurations, deployment cost, data flows, acceptance steps, and exit procedures. Knowledge maintains the solution catalog and links implementation repositories. Product teams are responsible for interface compatibility, while integrators handle reproduction and support for specific combinations. Mark a solution as verified only after another team reproduces it independently. Versions left unmaintained for an extended period must note an end-of-support date and migration path.

### Extensions · Stabilize Contracts First, Then Open Third-Party Access

A Product Profile answers which features a user can enter; an extension contract defines how a capability plugs in; a solution explains how multiple capabilities compose. For example, the same read-only data connector can serve both weekly reports and knowledge search, with each solution declaring its own data scope and authorizations never inherited across workspaces.

1. **In-repo reuse**. Register one data source via the existing registry, defining a stable ID, inputs and outputs, permissions, error semantics, and compatible versions. Validate with a second implementation whether consumers can switch without modifying business flows.
2. **Independent integration**. Provide minimal examples, mock data, and contract tests. External maintainers should be able to independently install, authorize, upgrade, roll back, and uninstall. Adding write permissions requires re-authorization.
3. **Open publishing on demand**. Evaluate an SDK and extension directory only after multiple actively maintained implementations exist. The directory discloses source, permissions, compatibility range, and maintenance status. Restrict resources and credential scopes for extensions that run independently; on deactivation, revoke tokens, stop tasks, and document data disposition.

### Open Source · Clarify Reusable Scope and Maintenance Responsibility

Open solutions must separately clarify usage terms for source code, sample configs, documentation, models, and third-party assets. Using the **`shipyard-kit` 15 active repositories (0 archived)** audited on **2026-12-25** as the baseline, all active repositories have unified primary and supplemental license declarations (specific release packages must still be checked against their bundled dependencies).

| Audit Result (Rechecked 2026-12-25) | Affected Repositories and Notes |
| --- | --- |
| **14 active repositories use Apache-2.0 as primary license at repo root** | `portal`, `accounts`, `knowledge`, `content-service`, `postgresql`, `.github`, `edge-gateway`, `frontend-router`, `billing-service`, `distribution`, `marketing-email-service`, `portal-public-config`, `scoop-bucket`, `homebrew-tap`. Among them, `postgresql`'s `README.md` and root `LICENSE` are aligned to Apache-2.0; `shipyard-platform/postgresql.svc.plus` is archived. |
| **1 active repository licenses content and code separately** | `ebooks` retains [CC BY-SA 4.0](https://github.com/shipyard-kit/ebooks/blob/main/LICENSE) for content and [MIT](https://github.com/shipyard-kit/ebooks/blob/main/LICENSE-code) for code. Label them separately when citing in solutions. |
| **Active repositories uniformly add supplemental `LICENSE-MITNC-1.0`** | All 14 active repositories from the 2026-12-23 batch added root `LICENSE-MITNC-1.0` (NO CLAUDE License / `MITNC-1.0`, referencing [the-shop/mitnc](https://github.com/the-shop/mitnc), SPDX identifier: `Apache-2.0 AND LicenseRef-MITNC-1.0`; `ebooks` appends it on top of its existing dual license). The supplemental license **applies only to Shipyard original and modified portions**, preserving all upstream and third-party copyright notices intact. |
| **`frontend-router` is currently an active repository** | [`frontend-router`](https://github.com/shipyard-kit/frontend-router) is currently `isArchived: false` (`pushedAt: 2026-12-25`), serving as the **Cloudflare Worker edge router** handling `www.svc.plus` and Console SSR boundary dispatch ([`#1`](https://github.com/shipyard-kit/frontend-router/pull/1)); the VPS-side Rust/Pingora gateway is handled by [`shipyard-platform/fluxgate`](https://github.com/shipyard-platform/fluxgate). |
| **Weekly read-only static audit coverage** | [`shipyard-kit/.github`](https://github.com/shipyard-kit/.github) centrally maintains `reusable-static-audit.yml`; all 14 active repositories audited on 2026-12-23 have rolled out staggered weekly read-only `.github/workflows/weekly-static-audit.yml` (analyze-only, `contents: read`, no automatic code modification). |

Prioritize runnable standalone examples, interface specifications, compatibility matrices, and contribution guides. External contributors can start by reproducing solutions, fixing documentation, or submitting adapters. Maintainers own reviews, vulnerability reporting channels, releases, and deprecation notices. Measure openness by whether an external team can independently deploy, upgrade, and migrate out. Managed services may charge for operations, backup/recovery, and technical support under separate commercial terms.

## Boundaries of the Shared SaaS Kernel

Adopts the AWS [SaaS control plane vs. application plane](https://docs.aws.amazon.com/whitepapers/latest/saas-architecture-fundamentals/control-plane-vs.-application-plane.html) split. The control plane manages which capabilities a tenant can use, who pays, and how capabilities are provisioned and revoked. The application plane executes connectivity, network management, and AI tasks. The two collaborate through stable identity, entitlement, and event contracts. The following is the target design for the existing stack; concrete implementations converge incrementally as products validate them.

### One Control Plane, Multiple Product Runtimes

```mermaid
flowchart TB
    Admin["Platform Ops / Tenant Admin"] --> Lifecycle
    Profile["Product Profile & Deployment Bindings"] --> Registry
    subgraph Control["Shared Control Plane"]
        Registry["Product & Capability Catalog"]
        Identity["Identity, Tenant & Membership"]
        Lifecycle["Provisioning, Change, Suspension & Exit"]
        Rights["Entitlement Versions & Usage Rules"]
        Registry --> Lifecycle
        Identity --> Lifecycle
        Lifecycle --> Rights
    end
    Commerce["Billing Module · Orders & Payment Facts"] -->|Confirm or Revoke| Rights
    Rights -->|Scoped Auth with Version & TTL| Guard
    Client["Portal / Multi-platform App"] -->|Business Request| Guard
    subgraph Apps["Product Application Plane"]
        Guard["Each Service Checks Principal, Tenant & Resource Permissions"]
        Guard --> Connect["XConnect · Connectivity"]
        Guard --> Zero["Zero · Network & Policy"]
        Guard --> Work["Workspace · Tasks & Tools"]
    end
    Connect --> Events["Tenant-Attributed Usage & Execution Records"]
    Zero --> Events
    Work --> Events
    Events -->|Metering & Reconciliation| Commerce
    Events -->|Provisioning Result| Lifecycle
```

The boundaries in the diagram represent logical responsibilities. Phase 1 implements them using Portal's registry and same-origin BFF, Accounts' Go modules, existing business services, and PostgreSQL. Authorization checks execute inside each service, and events can initially be delivered via transactional records and background jobs. Connection forwarding, model inference, and large file downloads do not need to call the central control plane per request.

### The Kernel Fixes Only Four Contract Categories

| Contract | Behavior Guaranteed by the Kernel | Decided by External Modules |
| --- | --- | --- |
| **Identity & Tenant** | Establishes the calling principal, current tenant, membership, delegation scope, and expiration. Re-authorizes upon tenant switch. | Login adapters verify external identity; products define resource roles such as network admin or workspace editor. |
| **Product & Capability Catalog** | Registers products, capabilities, dependencies, and API versions using stable IDs. Checks dependencies and conflicts before activation and rolls back by version. | Profiles select pages and capabilities; environments select domains and providers. Open Platform maintains solution specs for combinations. |
| **Provisioning & Entitlements** | Records a tenant's provisioning status for a product, returning allowed actions, quotas, expiration, source, and decision version. | Billing confirms payment facts; products handle resource preparation and resource-level authorization. Free, self-hosted, or admin grants can also supply entitlements. |
| **Usage & Audit** | Retains tenant, product, source, event ID, timestamp, unit, and correlation request ID, supporting deduplication, traceability, and correction. | Products define traffic, device, or model usage; billing sets pricing; telemetry adapters emit metrics and traces. |

Before promoting a new capability into the kernel, validate its semantics with two products. If a decision must inspect a Stripe price ID, network protocol, or model name, keep that rule in the corresponding module. The minimum deliverable for a new product is one Profile, a set of business APIs and permissions, provisioning and exit handlers, usage definitions, and a compatibility test suite—without modifying shared login or other products' business flows.

### Core API v1: Four Strict Endpoint Groups and Data Contracts

To eliminate contract drift across evolving services, the Keel shared kernel narrows down to four strict **Core API v1** resource boundaries. Any capability outside these four contract groups remains in the product application plane (`xconnect-controller`, `task-session-orchestrator`, `ai-aggregator-gateway`, `content-service`, `distribution`) or commercial settlement adapters.

#### 1. Identity & Tenant (Write Owner: `shipyard-kit/accounts`)

| Endpoint | Call Layer | Core Request / Response Contract | Key Invariant |
| --- | --- | --- | --- |
| `GET /.well-known/jwks.json` | Public / Client | Standard JWK Set public keys | Supports multi-key rotation (`kid`) for offline signature verification by services and gateways |
| `GET /v1/principal` | Client / Product | `{ subject_id, tenant_id, roles, scopes, delegation, expires_at }` | Returns only the principal and tenant view bound to the current token; forbids overriding principal via query params |
| `GET /v1/tenants` | Client / Product | Cursor-paginated `{ items[], next_cursor, has_more }` | Lists only tenants where the current principal holds active membership |
| `POST /v1/tenants/{id}/switch` | Client / Product | `Idempotency-Key` required; returns reissued context and credentials | **Tenant switching must reissue tokens or re-authorize**: the server verifies membership and issues a new `tenant_id`-scoped credential; clients may never switch effective tenant via headers alone |
| `GET /v1/tenants/{id}/members` | Client / Product | Cursor-paginated tenant members and core roles | Checks caller read permission within `{id}`; cross-tenant queries are rejected immediately |
| `POST /v1/introspect` | Internal S2S | Validates token liveness and revocation status; returns `{ active, subject_id, tenant_id, roles, scopes, delegation, expires_at }` | Used on sensitive paths requiring revocation immediacy tighter than the JWKS cache window |

#### 2. Catalog (Control-Plane Product and Capability Directory)

| Endpoint | Call Layer | Core Response Fields | Boundary Constraint |
| --- | --- | --- | --- |
| `GET /v1/catalog/products` | Client / Product | Cursor-paginated `{ items[{ product_id, api_version, compatibility_range, capability_ids[], status }] }` | **Pure capability catalog**: must never contain price amounts, billing periods, `stripe_price_id`, or channel SKUs |
| `GET /v1/catalog/products/{product_id}` | Client / Product | Returns a single product's stable `product_id`, capability set, dependency graph (`dependencies[]`, `conflicts[]`), and compatibility range | Supports Profile assembly validation and version compatibility checks |
| `GET /v1/catalog/capabilities` | Client / Product | Cursor-paginated registered stable `capability_id`, dependency graph, `api_version`, and `compatibility_range` | Provides a single capability dictionary for plugin manifests and extension admission |

#### 3. Provisioning & Entitlements (Interim Writer: `accounts` → Target Single Writer: `billing-service`)

| Endpoint | Call Layer | Core Contract & Behavior | Write & Consistency Rule |
| --- | --- | --- | --- |
| `GET /v1/tenants/{tid}/entitlements?product_id=` | Client / Product | Returns `{ status, allowed_actions[], quotas{}, valid_until, source, decision_version }` | Tenant scope must be explicit when `product_id` is omitted; unknown quotas must never default to `0` |
| `POST /v1/tenants/{tid}/entitlements:check` | Client / Product | Performs admission check by tenant, product, action, and resource context; returns unified entitlement decision object | Evaluation only—no billing side effects; follows `valid_until` during offline/failover windows |
| `POST /v1/internal/entitlements/grants` | Internal S2S | `Idempotency-Key` required; accepts explicit `tenant_id`, `product_id`, `source`, and grant definition; returns latest `decision_version` | Strictly monotonically increasing `decision_version`; `accounts` is the sole writer prior to reconciliation cutover, transferring single-writer ownership to `billing-service` afterward |
| `POST /v1/internal/entitlements/revocations` | Internal S2S | `Idempotency-Key` required; advances status by `tenant_id`, `product_id`, and revocation reason; returns higher `decision_version` | **Late events must never overwrite a newer revocation decision**; revocation immediately blocks new authorizations and sensitive writes |

> **Single-writer evolution verification (based on latest `origin/main` codebase)**: [`shipyard-kit/accounts/docs/architecture/single-writer-boundary.md`](https://github.com/shipyard-kit/accounts/blob/main/docs/architecture/single-writer-boundary.md) has been merged as the authoritative boundary document (with [`accounts#429`](https://github.com/shipyard-kit/accounts/pull/429) completing all 10 legacy agent-server gated route tests and dependency graph). Current production single-writer guards and progressive retirement mechanisms live in:
> 1. `accounts/api/api.go`: `WithDBHealth` (enforcing single-primary probe, forbidding in-process dual writes/auto-failover) and 4 existing gating options: `WithDisableLegacyAgentServerRoutes`, `WithDisableLegacyMarketingEmailRoutes`, `WithDisableLegacyTaskSessionRoutes`, and `WithDisableLegacyBillingRoutes` (legacy Overlay HTTP routes and their toggle were removed and transferred to `xconnect-controller`);
> 2. `accounts/api/entitlements.go` and `accounts/docs/architecture/tenant-subscription-billing.md` (documenting the phased single-writer handoff strategy from `accounts` to `billing-service`);
> 3. `gitops/topology/{sit,uat,prod}/hybrid/runtime-topology.yaml` (declaring `runtime.data.migration.single_writer: true` and `edge_gateway.defaults.failover_methods: [GET, HEAD, OPTIONS]`, ensuring edge failover never creates a second writer).

#### 4. Usage & Audit (Metering Ingestion and Audit Traceability)

| Endpoint | Call Layer | Mandatory Fields & Contract | Behavioral Requirement |
| --- | --- | --- | --- |
| `POST /v1/internal/usage/events` | Internal S2S | Batch ingestion of usage events; each item requires `event_id`, `tenant_id`, `product_id`, `actor_id`, `source`, `unit`, `quantity`, `occurred_at`, `request_id`; `Idempotency-Key` header required | Idempotent deduplication by `(tenant_id, product_id, event_id)`; partial failures must return per-item distinguishable statuses—never silently swallow the whole batch |
| `POST /v1/internal/audit/events` | Internal S2S | Single or controlled write of audit records; requires `event_id`, `tenant_id`, `product_id`, `actor_id`, `source`, `occurred_at`, `request_id`; `Idempotency-Key` header required | Write operations involving money, entitlements, and membership changes must guarantee audit recording on the critical path or via transactional outbox (see `accounts/api/audit.go`) |
| `GET /v1/tenants/{tid}/audit-events` | Client / Product | Supports filtering by time/product/actor using `cursor` + `limit` cursor pagination | Strictly enforces tenant access boundaries; audit query APIs must never expose unmasked credentials or internal secret references |

### Hard Boundary Exclusions and Cross-Contract Cross-Cutting Standards

1. **Business fields barred from core decisions**: No Core API v1 endpoint, schema, or decision logic may **ever** depend on `stripe_price_id`, `apple_product_id`, WireGuard protocol fields, or LLM model names (e.g., `gpt-*`, `claude-*`) to make control-plane decisions. Payment channel mapping stays in `billing-service` / Remit; tunnel parameters stay in `xconnect-controller`; model selection stays in `ai-aggregator-gateway` / AI Workspace.
2. **3-Layer Call-Surface Isolation**:
   - **Layer 1 · Browser / BFF (`/api/*`)**: Strictly for same-origin browser requests using `HttpOnly` session cookies + CSRF validation. Portal's same-origin BFF (e.g., `PORTAL_BFF_*` paths defined in `portal/scripts/ssr-bff-boundaries.mjs` and Cloudflare Worker-side `frontend-router/src/routes.ts`, corresponding to `fluxgate` on VPS) translates cookies into server-side context and never sends S2S credentials to the browser.
   - **Layer 2 · Client / Product (`/v1/*`)**: For desktop/mobile apps and first-party product backends; uniformly uses OIDC Bearer JWT verified via `GET /.well-known/jwks.json` (calling `POST /v1/introspect` on demand).
   - **Layer 3 · Internal S2S (`/v1/internal/*`)**: Strictly for in-cluster or controlled service-to-service calls; enforces Service Token / mTLS authentication, explicit `tenant_id` context, and `Idempotency-Key`. Edge gateways (`frontend-router` / `fluxgate`) explicitly block direct external browser access.
3. **Unified Error Envelope**: All Core API v1 4xx/5xx responses converge to a single JSON structure (replacing scattered `{ error, message }` objects or plain-text `http.Error` responses across repos):

```json
{
  "error": {
    "code": "entitlement_insufficient",
    "message": "tenant lacks active entitlement for requested action",
    "retryable": false,
    "request_id": "req_01J...",
    "details": {}
  }
}
```

4. **Mandatory Idempotency and Cursor Pagination**:
   - All write endpoints (including `POST /v1/tenants/{id}/switch` and all `/v1/internal/*` write endpoints) require the `Idempotency-Key` header, persisted and deduplicated by `(tenant_id, operation, idempotency_key)`. Reusing the same key with a different request body digest must return `409 Conflict` (`retryable: false`); silent overwrites are forbidden.
   - All list endpoints use opaque cursor pagination parameters `cursor` + `limit` (with a platform cap, e.g., default 50, max 200), returning `{ items, next_cursor, has_more }`. Drift-prone `offset` pagination is forbidden.

### P0–P2 Phased Convergence Blueprint and Implementation Status (2026-12-25 Baseline)

> **Current rollout progress (2026-12-25)**: P0 contract freeze, Go/TS type generation, P1 dual-side recursive validation and shadow tests, and P2 persistent tables, `CoreV1Store` implementations, and feature gating are all merged to `main`. `prod-k3s-v6` (PG 18.7 `account` DB) has completed `billing-service` `core_v1_*` table creation and `accounts` 12/12 production blueprint table RLS Mode 1 policy alignment, awaiting read-only shadow reconciliation and single-writer cutover:

| Phase | Core Goal and Deliverables | 2026-12-25 Status & Exit / Rollback Gates |
| --- | --- | --- |
| **P0 · Contract Freeze & Type Generation** | Freeze the authoritative **OpenAPI 3.1.0** specification (4 groups, 16 endpoints) in `shipyard-kit/accounts/api/openapi/core-v1.yaml` as the single source of truth for `accounts`, `billing-service`, `portal`, and product clients; add pure-Go zero-dependency generator `cmd/corev1gen` (outputs `pkg/corev1types/types.gen.go` and `sdk/typescript/core-v1.gen.ts`). | **Completed**: [`accounts#417`](https://github.com/shipyard-kit/accounts/pull/417), [`accounts#419`](https://github.com/shipyard-kit/accounts/pull/419). Verified absence of excluded fields like `stripe_price_id`; generator supports `--check` zero-drift verification. |
| **P1 · Contract Tests & Shadow Validation** | Embed read-only `core-v1.yaml` in `accounts` and `billing-service`; implement recursive OpenAPI 3.1 validation, idempotent `409 Conflict`, `207` partial batch failure, and strictly monotonic `decision_version` (including `expected_min_decision_version == 0` overwrite guard) tests. | **Completed**: [`accounts#418`](https://github.com/shipyard-kit/accounts/pull/418), [`accounts#420`](https://github.com/shipyard-kit/accounts/pull/420), [`billing-service#76`](https://github.com/shipyard-kit/billing-service/pull/76), [`billing-service#77`](https://github.com/shipyard-kit/billing-service/pull/77). Existing single writer remains unchanged. |
| **P2 · Persistence, Gating & Legacy Route Cutover** | 1) `accounts`: landed `2026122302` persistent tables, `CoreV1Store` (`*memoryStore` + `*postgresStore`), 7 real Core API v1 handlers, and `ACCOUNTS_ENABLE_LEGACY_BILLING_ROUTES` (default `true`);<br/>2) `billing-service`: landed `2026122301_core_v1_tables.up.sql` (created in `prod-k3s-v6` PG 18.7), `PostgresCoreV1Store` (code default `CORE_V1_POSTGRES_ENABLED=false`), and read-only preflight validator (`scripts/verify-core-v1-schema.py`);<br/>3) Enforce Core API v1 for newly onboarded capabilities and retire legacy routes individually via toggles and `EdgeRoutingConfig`. | **`CORE_V1_POSTGRES_ENABLED: "true"` enabled in production; awaiting shadow reconciliation & cutover**: [`accounts#420`](https://github.com/shipyard-kit/accounts/pull/420), [`billing-service#77`](https://github.com/shipyard-kit/billing-service/pull/77), [`#81`](https://github.com/shipyard-kit/billing-service/pull/81), [`#82`](https://github.com/shipyard-kit/billing-service/pull/82), [`gitops#1310`](https://github.com/shipyard-platform/gitops/pull/1310). `prod-k3s-v6` `web-saas-billing` has `CORE_V1_POSTGRES_ENABLED: "true"` with `/readyz` returning `200`; legacy route toggles will be disabled after read-only shadow reconciliation and Stripe/IAP replay verification. |

### Thin Control Plane + Core/Edge Cloud-Neutral Layering + Dual REST/MCP Exposure (PRs Awaiting Merge)

Around the next-release target (see [Shipyard Next-Release Target Whitepaper](shipyard-next-core-edge-fluxgate-mcp-whitepaper.md)), two linked PRs have been opened for Core API v1 **REST/MCP single-source dual exposure** and the **vendor-neutral `edge-services` portable adapter layer** (both currently **PR opened / awaiting merge**, not yet merged to `main` or deployed to production):

| Implementation Slice | Linked PR & Branch (Status) | Key Implementation & Boundary Convergence | Local Verification Evidence (Non-Production) |
| --- | --- | --- | --- |
| **Core API v1 `x-mcp` Source of Truth & Generator Gate** | [`accounts#432`](https://github.com/shipyard-kit/accounts/pull/432) (`feature/core-v1-x-mcp-codegen` → `main`, **PR awaiting merge**) | Added explicit `x-mcp` metadata to all 16 endpoints in `api/openapi/core-v1.yaml` (**9 exposed Layer 2 read-only / side-effect-free tools**, including `core_check_tenant_entitlement`; **7 explicitly blocked endpoints** `getJWKS`, `switchTenant`, `introspectToken`, `grantEntitlement`, `revokeEntitlement`, `ingestUsageEvents`, `recordAuditEvent` marked `expose: false` with `reason`); extended zero-dependency `cmd/corev1gen` (`-mcp-out sdk/mcp/core-v1-tools.gen.json`, included in `--check` drift detection) with fail-closed compile-time gates (missing `x-mcp`, unauthorized exposure of `/v1/internal/*`, `/.well-known/*`, `/v1/introspect`, `*/switch`, missing `BearerOIDC`, banned commercial fields, and field collisions all fail immediately). | `go run ./cmd/corev1gen`, `go run ./cmd/corev1gen --check`, and `go vet ./cmd/corev1gen/... ./pkg/corev1types/...` all `exit 0`; `go test -v ./cmd/corev1gen/... ./pkg/corev1types/...` and `go test ./api/... -run 'TestCoreOpenAPI\|TestCoreV1'` passed (note: `go test -short ./...` only has an unrelated historical failure in `account/cmd/overlayctl`). |
| **Cloud-Neutral Tri-Runtime `mcp-facade` Edge Adapter** | [`accounts#433`](https://github.com/shipyard-kit/accounts/pull/433) (`feature/edge-mcp-facade` stacked on `#432`, **PR awaiting merge**, depends on `#432` merging first) | Added `edge-services/workers/mcp-facade/` (16 files, pure Web Standards core, zero `cloudflare:*` imports, zero runtime npm dependencies, zero resident S2S `ServiceToken`), directly referencing `sdk/mcp/core-v1-tools.gen.json` (no fixture copy), adapting **3 deployment runtimes** via thin entrypoints: Cloudflare Workers (`src/entries/cloudflare.ts` + `wrangler.jsonc`), self-hosted `workerd` (`workerd.capnp`), and Node 24 TCP / **Fluxgate Unix Domain Socket** / Distroless container (`src/entries/node.ts` + `Dockerfile`); enforces offline WebCrypto JWKS verification, Bearer and W3C `traceparent`/`baggage`/`X-Request-Id` forwarding, unified error envelope, and Layer 3 hard blocking. | Node `v24.20.0` `npm test` (`node --test ./test/*.test.ts`) passed `7/7` (`163.09ms`); `wrangler deploy --dry-run` bundled cleanly (`52.11 KiB / gzip: 11.79 KiB`); standalone Node 24 `UNIX_SOCKET` smoke test verified `/healthz` returned `200` (`tools: 9`) and `SIGTERM` cleaned up the socket gracefully; zero `cloudflare:*` imports check passed for core modules. |

### Full-Stack Route, SSR, and Backend API Dynamic Inventory

Previously, `portal/src/modules/extensions/builtin/platform-operations/data/routesCatalog.ts` maintained a hardcoded static list of 181 routes (`RAW_ROUTES_CATALOG`), which could not reflect new endpoints across repositories, `.well-known/*` protocol entries, Feature Flag pruning status, or configuration drift between Cloudflare Worker and GitOps topology.

To solve this, we added a zero-external-dependency dynamic inventory tool in `shipyard-kit/portal`: **`scripts/discover-surface-inventory.mjs`** (with unit tests `scripts/discover-surface-inventory.test.mjs` and package script `yarn discover:surfaces`):

1. **Read-only authoritative baseline scan (`--git-ref origin/main`)**: Reads `origin/main` Git trees across local repos directly, recording exact `ref`, `commit`, and `sourceType` per scanned repo (preventing uncommitted drafts or stale branches from polluting findings).
2. **Reuses and cross-checks Portal boundary sources of truth**: Reuses `scripts/ssr-boundary-routes.mjs`, `scripts/ssr-bff-boundaries.mjs`, `config/cloudflare-boundaries.json`, `config/feature_flags.yaml`, `src/config/feature-toggles.json`, `src/config/capabilities.generated.ts`, `src/modules/extensions/builtin/**/index.ts`, and `src/middleware.ts`, scanning all `src/app/**/page.tsx` and `src/app/**/route.ts` files (including all `.well-known/*`, `/agent-markdown`, `/auth.md`, `/robots.txt`, and BFF `/api/*`).
3. **Cross-backend, edge, and observability parsing**:
   - `accounts` (`api/*.go`): Parses nested Gin route groups, cross-function prefix propagation (distinguishing `/api/admin/*` vs. `/api/auth/admin/*`), auth middleware, and `!h.disableLegacy*` toggle guards;
   - `billing-service` (`internal/httpapi/*.go`) and `content-service` (`internal/http/routes.go`): Parses `http.ServeMux` public pages and token-protected endpoints;
   - `frontend-router` (`src/routes.ts`): Parses static assets, edge dispatch prefixes, and `PORTAL_BFF_*` precedence rules;
   - `observability` (`grafana/plugins/xconnect-user-diagnostics-app`) and `gitops` (`services/platform-observability/prod/imported-grafana/source-grafana-general-0.yaml` and `topology/{sit,uat,prod}/{hybrid,selfhost,serverless}/runtime-topology.yaml`): Extracts Grafana diagnostic plugin page/resource routes (`/a/aiworkspace-xconnectuserdiagnostics-app`, `/api/plugins/aiworkspace-xconnectuserdiagnostics-app/resources/connections/search`, downstream `/api/observability/internal/xconnect/identity`), progressive rollout dashboards, and `EdgeRoutingConfig` boundary declarations.
4. **Core API v1 mapping and boundary drift detection (`boundaryDrifts[]`)**: Maps every record to its call layer (`surfaceLayer`), SSR boundary (`ssrBoundary`), auth mode (`authMode`), Core API v1 group (`coreV1Group`), and disposition (`converge_to_core_v1` / `keep_bff_facade` / `keep_product_owned` / `legacy_cutover_retire` / `keep_edge_or_static` / `observability_probe`), automatically comparing prefix drift across `portal/config/cloudflare-boundaries.json`, `frontend-router/src/routes.ts`, and `gitops` `EdgeRoutingConfig`.

For full scan details and per-route Core API v1 disposition mappings, see the standalone inventory document: **[Dynamic Inventory of Routes, SSR, and Backend APIs](../reference/core-api-v1-surface-inventory.md)**.

#### Historical Baseline v1.0 Inventory Summary (7 Repos `origin/main`, 757 Entries, 2026-12-23; Current Schema `1.1.0` Has 925 Entries / 20 Drifts)

The figures below were generated live by `scripts/discover-surface-inventory.mjs --git-ref origin/main` in `shipyard-kit/portal` (commit `010308c5a599b1ddbdfb8ccd3f8f50601f4a1c3b`) scanning all 7 upstream repos (`missingSources = 0`, `nonMainSources = 0`). Details in [Dynamic Inventory of Routes, SSR, and Backend APIs](../reference/core-api-v1-surface-inventory.md):

| Dimension | Category | Count | Notes |
| --- | --- | ---: | --- |
| **By Repo (`byRepo`)** | `portal` / `accounts` / `gitops` / `frontend-router` / `content-service` / `billing-service` / `observability` | **757** | `portal` 326 · `accounts` 266 · `gitops` 88 · `frontend-router` 44 · `content-service` 21 · `billing-service` 8 · `observability` 4 |
| **By Surface Layer (`bySurfaceLayer`)** | `Client/Product /v1/*` | 251 | Backend business and product API endpoints |
| | `Browser/BFF /api/*` | 210 | Portal same-origin BFF routes and operations endpoints |
| | `Edge/Router` | 141 | `frontend-router`, `.well-known/*`, and GitOps edge boundaries |
| | `Frontend SSR` | 104 | Portal App Router pages and protocol doc routes (`/agent-markdown`, etc.) |
| | `Internal S2S /v1/internal/*` | 31 | Internal Service Token / mTLS endpoints only |
| | `Observability/Plugin` | 20 | Grafana diagnostic plugin and imported dashboard probes |
| **By Core v1 Group (`byCoreV1Group`)** | `Identity & Tenant` / `Catalog` / `Provisioning & Entitlements` / `Usage & Audit` | 236 | `Identity & Tenant` 120 · `Provisioning & Entitlements` 91 · `Usage & Audit` 19 · `Catalog` 6 |
| | `Out-of-Scope/Static` / `Product-Owned` / `Legacy Cutover` | 521 | `Out-of-Scope/Static` 255 · `Product-Owned` 163 · `Legacy Cutover` 103 |
| **By Disposition (`byDisposition`)** | `converge_to_core_v1` | 69 | Included in P0 `core-v1.yaml` and P1 contract/shadow validation targets |
| | `legacy_cutover_retire` | 163 | Progressively cut over and retired in P2 via `accounts` Feature Flags and `EdgeRoutingConfig` |
| | `keep_bff_facade` / `keep_product_owned` / `keep_edge_or_static` / `observability_probe` | 525 | `keep_edge_or_static` 232 · `keep_bff_facade` 188 · `keep_product_owned` 71 · `observability_probe` 34 |

**Detected cross-repository boundary drifts and evolution (v1.0 → Schema `1.1.0`)**:
1. `portal_bff_missing_in_frontend_router` (3 items, `auth` boundary): `/api/auth/password/forgot`, `/api/auth/password/forgot/confirm-code`, and `/api/auth/password/forgot/send-code` are already routed via the `/api/auth/*` wildcard rule to `edge-gateway-auth-{sit,uat,prod}` (to be explicitly listed in `frontend-router` as needed).
2. `ssr_prefix_missing_in_gitops_topology` (9 items, `console` boundary): The `/referrals*` drift was resolved in [`shipyard-platform/gitops#1277`](https://github.com/shipyard-platform/gitops/pull/1277) across all 9 `runtime-topology.yaml` files.
3. **Schema `1.1.0` expansion and weekly automation (2026-12-23)**: The scanner was upgraded to Schema `1.1.0` ([`portal#670`](https://github.com/shipyard-kit/portal/pull/670), [`#672`](https://github.com/shipyard-kit/portal/pull/672), covering **`925` surface entries / `20` drifts**, adding webhooks/async callbacks, 5 standalone backend and edge services including `fluxgate`, plus MCP/client protocol/DB internal contracts), and wired into the weekly read-only inspection pipeline `weekly-surface-audit.yml` ([`.github#73`](https://github.com/shipyard-kit/.github/pull/73), [`#75`](https://github.com/shipyard-kit/.github/pull/75)).

### Dependency Direction Between Keel and Plugins

Keel depends solely on the contracts above. All replaceable implementations plug in via plugins. Deck provides the UI, Crew provides account and session implementations, Ledger provides commercial rules, Passbook stores entitlement records, and product plugins execute resource provisioning. Rigging connects external systems. Blueprint and Voyage provide product and environment composition configs respectively. Applications assemble implementations from manifests at startup; Core must never directly import product packages or channel SDKs.

A plugin can be a required dependency of a Profile. If a required provider is missing, refuse to activate that combination and keep the previous valid version. If identity or entitlements cannot be verified at runtime, reject new authorizations. Failure of optional Beacon only delays conversion analytics. Plugins declare required permissions; the host grants the minimal scope per deployment policy, and the server checks tenant and resource on every call. In-process registration applies only to reviewed trusted code; external code requires separate isolation and restricted credentials.

### Plugin Onboarding for AI-Assisted Development

The goal is that when a developer describes a capability to Codex, AGY, or another assistant, the assistant can discover interfaces from the repo, generate minimal changes, verify locally, and explain how to disable it. **Vibe Coding is not "wishful-thinking coding"**—all AI-assisted generation and multi-repo evolution must pass the [Code Analysis, Code Quality, and Architecture Constraints Workflow](#code-analysis-code-quality-and-architecture-constraints-workflow) below. The following outlines the proposed development contract.

| Material in Plugin Directory | What the Assistant Does With It | Automated Acceptance |
| --- | --- | --- |
| AGENTS.md plus a minimal example | Reads allowed directories, forbidden actions, local run and check commands, and follows the same-language sample. | Changes default strictly to the plugin directory, tests, and explicitly selected Profile. |
| plugin.yaml and JSON Schema | Declares stable ID, version, compatibility range, required and provided capabilities, permissions, and config references. | Duplicate IDs, missing dependencies, cycles, over-privileged scopes, or incompatibilities fail with field paths and fix hints. |
| OpenAPI or Event Schema with sanitized samples | Generates types and test doubles covering normal, failure, replay, and legacy-version inputs. | CI verifies contract compatibility; errors return stable error codes and retryable flags. |
| Local tests and deactivation guide | Runs Workshop with mock providers; submits change scope, permission diff, test results, and rollback steps. | After disabling, routes, consumers, and cron jobs exit cleanly, and other products' tests still pass. |

Take "adding a local first-activation analytics plugin for XConnect" as the first exercise. The assistant reads sanitized event samples and records first activation locally by tenant, product, principal, and event type. Separate acceptance cases cover duplicate events, repeat connections by the same user, same-named users in different tenants, missing permissions, and deactivation—using local mock data only. If a required interface is missing, submit a contract diff for review instead of automatically expanding permissions or reading business tables directly.

Extract one plugin at a time: first add contract tests for legacy behavior, then wrap the existing implementation, and use shadow validation to compare reads or mock outputs only. After limited rollout, monitor error rate, latency, cross-tenant rejections, and duplicate side effects. On anomalies, switch back to the old implementation and replay committed events under their original idempotency keys. Storage migrations require separate review for recovery and single-writer cutover. When onboarding the second product, record how many shared files changed and which permissions were added to guide simplification.

### How One User Uses Products Across Three Tenants

Suppose a user personally subscribes to XConnect while also serving as a Zero admin for Team A and a workspace member for Team B. Login establishes user identity; the domain only helps choose the product entry point. The server determines the current tenant from verified membership, then checks product entitlements, target resource ownership, and the specific action. A tenant ID passed by the client expresses selection intent only.

| Current Scope | Allowed Actions | Must Reject or Isolate |
| --- | --- | --- |
| Personal | View personal connection quota, renew, and download configs. | Personal purchases never grant team network admin rights; team usage is not billed to personal invoices. |
| Team A | Publish Zero policies according to network role. | Even with knowledge of Team B's task ID, cannot read its materials or invoke its tools. |
| Team B | Generate weekly reports using Team B's authorized models and data. | After leaving the team, queued tasks re-verify delegation before running. Incurred costs stay with the original billing entity. |

The [Accounts tenant model](https://github.com/shipyard-kit/accounts/blob/a051fdd353229a8d3cb0f86218704dc67b1bfa19/internal/model/xworkmate_tenant.go) already models tenants, domains, and memberships. [Existing entitlement sync logic](https://github.com/shipyard-kit/accounts/blob/a051fdd353229a8d3cb0f86218704dc67b1bfa19/api/entitlements.go) still has paths that write billing config by user ID. We recommend creating an explicit personal tenant mapping for existing individual subscriptions while preserving original account and order IDs. Tenants represent resource boundaries; billing accounts represent payment liability. They link via subscription items—historical order ownership must never be inferred from the team a user most recently signed into.

First compute old and new entitlements in parallel on identical inputs, logging diffs only while keeping the original writer. Orders with ambiguous ownership are flagged for manual review. Once renewals, refunds, arrears, and team exits reconcile cleanly, switch the single writer per tenant and product. Before rolling back, verify whether the old path can recognize newly added entitlements and revoked records. [Tenant and Subscription Design](../02-accounts/architecture/tenant-subscription-billing.md)

### How Provisioning, Changes, and Revocations Converge

A single provisioning flow can span the payment channel, control plane, and product service. Track payment status, desired entitlement, and resource readiness separately. When payment succeeds but the network is not yet ready, Portal displays "Paid, provisioning" along with a status query link.

1. **Confirm source**. Payment notifications, trials, or admin grants carry a unique source identifier. Duplicate notifications return the existing result; late events cannot overwrite newer revocation decisions.
2. **Allocate resources**. Save desired state and outbox events in the same transaction. Products execute idempotently by tenant, product, resource, and operation ID, reporting back the applied version. Failures retry from the incomplete step.
3. **Reconcile diffs**. Compare desired version against applied version. Persistent failures preserve the original order, escalate for manual review or policy-based compensation, and avoid prompting the user to pay again. Canceling one product reclaims only its resources.
4. **Handle offline state**. Existing sessions continue only within the TTL of already-verified authorizations. New authorizations and sensitive writes are denied or paused when unverifiable. Each product defines its maximum offline window and revocation SLA; on recovery, synchronize revocations before resuming tasks.

### Shared First: Choosing Isolation Strength by Capability

Referencing the AWS SaaS Lens [Pool, Bridge, and Silo models](https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/silo-pool-and-bridge-models.html). Isolation decisions are made per tenant and per capability. Separate domains, separate frontend images, and separate data stores are three independent deployment choices.

| Model | Usage in This Architecture | Selection Criteria |
| --- | --- | --- |
| **Shared Pool** | Shares Portal, Go services, and PostgreSQL. Queries, unique constraints, object paths, caches, and queue consumers all enforce tenant scope. | Default for small teams. First prove cross-tenant denial, single-tenant export, and per-tenant rate limiting work. |
| **Hybrid Bridge** | Keeps unified identity and ops portals; assigns dedicated execution queues to specific workspaces or moves a tenant's data into a dedicated database. | Used when rate-limited shared pools still impact other users, or when a data class needs independent recovery and retention policies. |
| **Dedicated Silo** | Deploys isolated app and storage instances for a specific tenant while reusing the same artifacts, control contracts, and upgrade pipelines. | Used when explicit isolation needs justify extra cost and the team can rehearse upgrades, recovery, and migration out. |

[Tenant isolation](https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/tenant-isolation.html) must cover every step after a request leaves the API. Shared tables key records by tenant and resource together, layering database row-level security (RLS) where appropriate. Background jobs recover tenant scope from trusted job records and re-verify permissions on retry and replay. Public shares, search indexes, and cache hits enforce the same ownership check. Cross-tenant operations require separate authorization and record scope and reason.

For [shared resource contention (noisy neighbors)](https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/noisy-neighbor.html), first reserve connection and concurrency budgets for login, payment confirmation, and revocation processing, then limit per-tenant AI parallel tasks, network polling, and retries. During validation, have Team A continuously submit long jobs while observing Team B's login latency, payment confirmation time, and queue wait duration. If targets are still breached, isolate the contending executor or storage first.

## Target Architecture

### Shipyard Logical Architecture Diagram

```mermaid
flowchart TB
    Products["Product Entries · XConnect / XConnect Zero / XWorkmate / Custom"]
    Blueprint["Blueprint · Product Profiles & Composition"]
    Deck["Deck · Portal / Pages / Nav / BFF"]
    Keel["Keel · Shared SaaS Core<br/>Identity & Tenant · Catalog · Provisioning & Entitlements · Usage & Audit"]
    App["Business Plugins<br/>Crew · Ledger · Passbook · Logbook · Cargo · Beacon"]
    Product["Product Services<br/>XConnect / Zero / AI Workspace"]
    Rigging["Rigging · Infrastructure Adapters<br/>Fluxgate · Breakwater · Hold · Signal · Remit · Lookout"]
    Voyage["Voyage · Deployment Profiles<br/>Workshop · Dock · Fleet · Horizon"]
    Products --> Deck
    Blueprint -.selects.-> Deck
    Blueprint -.selects.-> App
    Deck --> Keel
    App -->|follows contracts| Keel
    Product -->|follows contracts| Keel
    App --> Rigging
    Product --> Rigging
    Voyage -.binds env.-> Rigging
```

### Shipyard Technology Stack Layers

```mermaid
flowchart TB
    Experience["Product Experience · Next.js / TypeScript / Node.js<br/>Product Sites · User Center · Same-Origin BFF"]
    Core["Shared Contracts & Business · Go API<br/>Identity & Tenant · Entitlements · Audit · Billing"]
    Product["Product Plugins · XConnect / Zero / XWorkmate<br/>Business APIs · AI Tools & Tasks"]
    Entry["Entry & Edge · Traefik / Caddy / HAProxy<br/>VPS Fluxgate · Rust / Pingora"]
    Edge["Optional Public Capability · Cloudflare Pages / Worker<br/>Public Anonymous Requests"]
    Data["Data & Delivery · PostgreSQL / Cache / Queue<br/>Vault / ESO · Backup & Recovery"]
    Deploy["Runtime & Release · Docker Compose / K3s / Kubernetes<br/>GitOps / FluxCD / Flagger"]
    Observe["Observability · OpenTelemetry / OTLP<br/>Grafana / VictoriaMetrics"]
    Entry --> Experience
    Entry -.public offload.-> Edge
    Edge -.fallback to origin.-> Experience
    Experience --> Core
    Experience --> Product
    Product --> Core
    Core --> Data
    Product --> Data
    Deploy -.delivers.-> Experience
    Deploy -.delivers.-> Core
    Observe -.observes.-> Core
```

[Design Source Files and Logos](../../../design/shipyard/README.md)

### Shipyard Components vs. Technology Stack Mapping

The left side shows the community component tree; the right side shows the technical capabilities at the same layer. Blueprint selects products, Deck composes pages, Keel supplies shared business capabilities, Rigging connects external services, and Voyage selects the deployment model.

```text
Shipyard                   Cloud-Neutral SaaS Target Technical Architecture
├── Blueprint              Product Profiles
│   ├── XConnect           XConnect
│   ├── XConnect Zero      XConnect Zero
│   ├── XWorkmate          XWorkmate / AI Workspace
│   └── Your Product       Custom Product
│
├── Deck                   Portal · Next.js / TypeScript
│   ├── Product Site       Homepage, Landing Pages, SEO
│   ├── User Center        Sign-up, Login, Account & Subscriptions
│   ├── Workspace          Teams & Collaboration Spaces
│   └── Site Admin         Admin Console, Themes & Navigation
│
├── Keel                   Shared SaaS Core · Go
│   ├── Identity & Tenant  Principals, Memberships & Delegation Scopes
│   ├── Catalog            Registration, Dependencies & Version Compatibility
│   ├── Entitlements       Provisioning State, Authorization & Quota Boundaries
│   └── Usage & Audit      Events, Deduplication & Traceability
│
├── First-Party Plugins    Installed per Product Profile
│   ├── Crew               Accounts · Identity, Tenants, Permissions
│   ├── Ledger             Billing · Orders, Payments, Subscriptions
│   ├── Passbook           Entitlements · Rights & Usage
│   ├── Logbook            Content · Documentation & Guides
│   ├── Cargo              Distribution · Downloads & Release Delivery
│   └── Beacon             Growth · Campaigns, Attribution, Conversion
│
├── Rigging                Infrastructure Adapters
│   ├── Fluxgate           Fluxgate · Rust Hybrid Gateway
│   ├── Breakwater         DNS / TLS / CDN / WAF
│   ├── Hold               PostgreSQL / Cache / Queue
│   ├── Signal             OAuth / OIDC
│   ├── Remit              Payment · Payment Channels
│   └── Lookout            OpenTelemetry / Grafana
│
└── Voyage                 Deployment Profiles
    ├── Workshop           Local Development
    ├── Dock               Single VPS / Docker Compose
    ├── Fleet              K3s / Kubernetes
    └── Horizon            Hybrid Cloud / Edge
```

Take a subscription as an example: Deck displays plans, Ledger creates the order, and Remit integrates with the payment channel. After Ledger confirms receipt of payment, Passbook updates entitlements and Beacon records the paid conversion. See [Shipyard Community Edition](#shipyard-community-edition) for each component's responsibilities and deployment acceptance criteria.

### Product Entry Points and Service Call Relationships

From the user's perspective, AI Workspace organizes distributed capabilities into one completable task. From the deployment perspective, products collaborate through shared contracts. Open Platform solutions explain how to assemble the components in the diagram, while actual requests go directly to the selected services. XConnect login, subscriptions, and connectivity do not need to pass through the workspace or model gateway.

```mermaid
flowchart TB
    Console["console.svc.plus · Platform Aggregation & Admin"]
    XConnect["xconnect.svc.plus · Product Site"]
    Future["Future Product Entries · XConnect-Zero / XWorkMate"]
    Console --> DNS["DNS · Records, Targets, TTL"]
    XConnect --> DNS
    Future --> DNS
    DNS --> Entry["TLS & Proxy Entry · K3s Traefik / Optional Caddy or HAProxy for Standalone"]
    Entry -->|App paths, incl. account & payment| Portal["VPS Full-Featured Portal · Pages, Nav, Same-Origin BFF"]
    Entry -->|Optional anonymous public paths| Fluxgate["VPS Fluxgate · Routing, Upstreams & Observability"]
    Fluxgate --> Pages["Cloudflare Pages · Prerendered & Static Assets"]
    Fluxgate --> Worker["Public SSR Worker · On Demand"]
    Fluxgate -->|Cloud upstream failover| Portal
    Entry -.->|Direct bypass if Fluxgate fails| Portal
    Native["Mobile & Desktop Apps"] --> API["Product & Shared Service APIs"]
    Portal --> API
    API --> Accounts["Accounts · Users, Identity Bindings, Sessions, Permissions"]
    API --> Billing["Billing · Target Billing, Payment & Entitlements Boundary"]
    API --> Content["Content Service · Content Read, Index & Render"]
    API --> Dist["Distribution · Release Catalog & Download Channels"]
    API --> Product["XConnect / XConnect-Zero · Connectivity & Private Network"]
    API --> Workspace["AI Workspace · Sessions & Tasks"]
    Workspace --> Integrations["Models, Agents, Tools & Data Sources per Solution"]
    Workspace -.->|On-demand private resource access| Product
    Knowledge["Knowledge · Content Source"] --> Content
    Release["Client Release CI · Signed Artifacts & Release Matrix"] --> Dist
```

PostgreSQL, scoped SQLite, caches, queues, OAuth/OIDC, and OpenTelemetry underpin the respective services. GitOps declares target environments and versions, IaC reconciles resources such as DNS, and Vault plus External Secrets Operator (ESO) deliver credentials and certificates along deployment boundaries. The service relationships in the diagram represent target contracts; implementation status is grounded in the source and deployment evidence at the end.

## Modern SaaS Core Technology Stack

![Portal and Accounts layered target architecture diagram: product domains, edge entry and two-tier fallback, shared APIs and services, content and delivery foundation](../reference/assets/portal-accounts/target-architecture-layered.png)

A Rust proxy, Next.js frontend, Go API Server, and PostgreSQL form the minimum deployable service. A single product site reuses these four layers while optionally adding Billing, Content Service, Distribution, or product APIs. Service boundaries are driven by business data ownership, authorization, and deployment requirements. New features start as modules inside existing services and split into microservices only when independent scaling, fault isolation, or release cadence justifies it.

| Layer | Core Technology & Responsibilities (2026-12-25 Baseline) | Further Reading |
| --- | --- | --- |
| **Proxy & Gateway** | **Rust + Pingora (Fluxgate)** handles VPS-side request routing, controlled traffic splitting, `5s` ArcSwap hot reload, upstream failover, and telemetry; [`shipyard-kit/frontend-router`](https://github.com/shipyard-kit/frontend-router) (active CF Worker) handles `www.svc.plus` and Console SSR boundary edge dispatch. K3s Traefik continues to handle external ingress and TLS termination; Caddy and HAProxy remain available for other topologies. | [Fluxgate Source](https://github.com/shipyard-platform/fluxgate) · [XConnect Hybrid Routing Whitepaper](xconnect-vps-cloudflare-hybrid-whitepaper.md) |
| **Frontend & BFF** | **Next.js / Node 24 / TypeScript (Portal)** provides product UI, SSR, routing, and same-origin browser BFF. Multi-entry differences are consolidated into declarative **`src/config/surface-manifests.ts`** ([`portal#679`](https://github.com/shipyard-kit/portal/pull/679), unifying branding, sidebar allowlists, app-store-review-neutral `storeReviewSafe`, trial banners, and maintenance degradation); `xconnect.svc.plus/panel` retains only four entries: Overview / Subscription Plans / Identity Plane / Personalization ([`portal#676`](https://github.com/shipyard-kit/portal/pull/676)). | [Frontend Split Deployment](../01-console/zh/deployment/frontend-split.md) · [Next.js Self-Hosting](https://nextjs.org/docs/app/guides/self-hosting) |
| **Backend API** | **Go 1.24+ API Server**: `accounts` uses Gin for identity, tenants, sessions, and MFA; `billing-service`, `content-service`, and `distribution` use Go stdlib HTTP under their own contracts. The core control plane converges to **Core API v1** (4 groups, 16 endpoints, OpenAPI 3.1.0 + zero-dependency `cmd/corev1gen` generating Go/TS types). | [Accounts Architecture Overview](../02-accounts/architecture/overview.md) · [Tenant Subscriptions & Billing](../02-accounts/architecture/tenant-subscription-billing.md) |
| **Authoritative Data** | **PostgreSQL 18.7** (rolling support for three major generations PG 17/18/19: `knowledge#509`, `postgresql#17/#18/#19`), with built-in `pg_stat_statements`, `pgcrypto`, `pgmq`, `vector`, and Chinese tokenization; paired with read-only DBA MCP, encrypted S3+Vault backups, three-role separation (`migrator` / `app_rw` / `dba_ro`), 15-table RLS Mode 1 explicit policy blueprint and migration (`accounts#427/#428`), and `ControlledMigrate` single-transaction safety gate (forbidding `CONCURRENTLY`). | [PostgreSQL Architecture](../04-postgresql/architecture/overview.md) · [PostgreSQL Documentation](https://www.postgresql.org/docs/current/) |
| **Containers, Delivery & Quality Governance** | Applications ship as immutable GHCR OCI digests, mirrored by **`shipyard-kit/distribution`** to GCP Artifact Registry (`asia-northeast1-docker.pkg.dev/xworktech-canary/serverless/<svc>`, [`distribution#10`](https://github.com/shipyard-kit/distribution/pull/10), [`#11`](https://github.com/shipyard-kit/distribution/pull/11)). `prod-k3s-v6` runs **K3s `v1.37.1+k3s1`** + Helm + FluxCD + Flagger Canary (12 secretless probes across 6 core chains, [`gitops#1284`](https://github.com/shipyard-platform/gitops/pull/1284) / [`.github#79`](https://github.com/shipyard-kit/.github/pull/79)); paired with **Cloud Run Mode A pre-promotion smoke & load-test offloading** (default delete-after-probe + `*/15` orphan reaper, [`.github#80`](https://github.com/shipyard-kit/.github/pull/80), [`#84`](https://github.com/shipyard-kit/.github/pull/84), [`#85`](https://github.com/shipyard-kit/.github/pull/85), [`billing-service#83`](https://github.com/shipyard-kit/billing-service/pull/83), [`#84`](https://github.com/shipyard-kit/billing-service/pull/84)) plus weekly static analysis, surface inventory, and Edge/SEO/AI-Bot governance pipelines ([`.github#73`](https://github.com/shipyard-kit/.github/pull/73), [`#75`](https://github.com/shipyard-kit/.github/pull/75), [`#78`](https://github.com/shipyard-kit/.github/pull/78)). | [K3s Feature Environments & Progressive Delivery](feature-environments-traffic-lanes-k3s-whitepaper.md) · [Static Analysis & Arch Governance Whitepaper](../xworkmate/dsh-distro/agent-teams-scenarios/engineering/static-analysis-arch-governance.md) · [PG DBA Audit Matrix](../xworkmate/dsh-distro/agent-teams-scenarios/data/pg-dba-audit-optimization.md) · [Six-Chain Canary Checkpoints](../xconnect/docs/runbooks/2026-12-24-xconnect-gitops-flagger-canary-api-checkpoints.md) · [Cloud Run Offloading Whitepaper](../xconnect/docs/runbooks/2026-12-25-flux-canary-cloudrun-offloading.md) |

### Cloud-Native, Containerized, and Hybrid Deployment

| Deployment Form | Runtime Model | Acceptance Focus |
| --- | --- | --- |
| **Local / Single-Host Dev** | Run Portal, Go API, and PostgreSQL as local processes or containers, enabling verified adapters as needed. | Real pages, API contracts, and database migrations can be verified independently. |
| **VPS / K3s Self-Hosted** | Traefik terminates ingress; VPS keeps a full-featured Portal; Go services and PostgreSQL communicate privately. Images are pinned by digest, Helm declares ports, probes, resources, and dependencies, and stateful data lives on persistent storage. | Verify container readiness, graceful shutdown, database recovery, and canary rollback. Single-host deployment retains host-level fault boundaries. |
| **VPS + Cloud Edge Hybrid** | Public stateless traffic can route by path through VPS Fluxgate to Pages or on-demand SSR Workers. Accounts, subscriptions, payments, and business APIs stay self-hosted; full-featured Portal provides local fallback for public requests. | Verify page/asset version alignment, two-tier fallback, and write paths separately; cloud components can be disabled independently. |
| **Elastic Canary Offloading (Cloud Run Mode A)** | Prior to promoting on `prod-k3s-v6` (`2 vCPU / 3.8Gi RAM`), `shipyard-kit/distribution` syncs immutable images to GCP Artifact Registry and spins up ephemeral `canary-<svc>-<sha>` Cloud Run instances (`minScale=0`, `maxScale=1`, `DB_MAX_OPEN_CONNS=2`) to run side-effect-free six-chain probes, auto-reclaimed after default `30m` (`15–60m`) plus `*/15` orphan reaper (`90m` hard cap). | Zero production DB dual-write risk, removes in-cluster surge Pod memory spikes, zero `:latest` refs, zero orphaned instances. [Offloading Whitepaper](../xconnect/docs/runbooks/2026-12-25-flux-canary-cloudrun-offloading.md) |

All four deployment forms share the same Product Profiles and application contracts. Environment configuration selects ingress, service URLs, credential references, and active components. Routine delivery first verifies image and API compatibility, then checks Flux, Flagger, and core traffic metrics, and finally verifies user journeys such as login, subscription, or download. Data migrations add compatibility windows, backup/restore verification, and single-writer validation. [Web SaaS K3s Acceptance Reference](../../../internal/ops/plans/kubernetes-uat-gitops-web-saas-k3s-v5-acceptance.zh.md) · [XConnect Distribution](../../../internal/ops/client-distribution/README.md)

> **Next-Release Target Plan (Vendor-Neutral Five Topologies + Extensible `Fluxgate` API Gateway + Dual REST/MCP Core API v1)**: For the blueprint covering vendor-neutral `core-services/` and `edge-services/` across **five seamlessly switchable topologies—local dev (`Workshop`), All-in-One Vhost (`Dock`), All-in-K8s (`Fleet`), All-in-Distributed Self-Edge (`Fleet + Self-Edge`), and hybrid elastic scheduling (`Horizon`)**—evolving `Fluxgate` (Rust / Pingora) into a lightweight extensible API Gateway, and generating MCP Tool Schemas from `core-v1.yaml` + `cmd/corev1gen`, see the **[Shipyard Next-Release Target Whitepaper and TODO Checklist](shipyard-next-core-edge-fluxgate-mcp-whitepaper.md)**.

## Shipyard Community Edition

The project and open-source organization uniformly use **Shipyard**. The community edition, **Shipyard Community Edition** (abbreviated **Shipyard CE**), is a cloud-neutral, multi-tenant SaaS site-building template for independent developers. Developers reuse one account, team, and billing suite to configure independent sites, client entry points, and delivery workflows for each product.

### Community Component Codenames

Codenames are used in community docs, architecture diagrams, and discussions. On first mention, use "Codename (Capability Name)". Code, APIs, audit logs, deployments, and alerts reference stable technical identifiers. The table below describes logical boundaries; multiple modules may be served by a single process.

| Community Codename | Capability Name | Responsibility |
| --- | --- | --- |
| **Blueprint** | Product Profiles | Declares each product's pages, theme, clients, and capability dependencies. |
| **Deck** | Portal · Next.js / TypeScript | Composes product sites, signup flows, user center, team admin, and same-origin BFF. |
| **Keel** | Shared SaaS Core · Go | Enforces the four contracts: identity & tenant, catalog, provisioning & entitlements, and usage & audit. |
| **Crew** | Accounts | Manages accounts, identity bindings, tenants, team members, and permissions. |
| **Ledger** | Billing | Manages plans, prices, orders, subscriptions, payments, refunds, and reconciliation. |
| **Passbook** | Entitlements | Records available entitlements, quotas, usage, and active versions per principal and product. |
| **Logbook** | Content | Reads, indexes, and renders product docs and tutorials from Knowledge. |
| **Cargo** | Distribution | Manages client versions, channels, installers, and checksums. |
| **Beacon** | Growth | Links campaign sources, signups, first activation, paid conversions, and referrals. |
| **Rigging** | Infrastructure Adapters | Binds application interfaces to environment-specific providers. |
| **Voyage** | Deployment Profiles | Specifies where components run, their dependencies, and recovery procedures. |

In a team purchase: Deck lets the user select the team, Crew verifies purchase permission, Ledger confirms payment, and Passbook updates the team's product quota. The product service provisions resources accordingly. Beacon tracks conversion asynchronously. The user then reads guides via Logbook and downloads the client via Cargo.

### Rigging Adapters and Voyage Deployment Presets

| Rigging Codename | Adapter Scope |
| --- | --- |
| **Fluxgate** | Rust gateway on VPS selecting public upstreams and handling failover. |
| **Breakwater** | Declaration, delivery, and reconciliation of DNS, TLS, CDN, and WAF. |
| **Hold** | Adapter suite for PostgreSQL, cache, and queue, each preserving its transaction, invalidation, and delivery semantics. |
| **Signal** | OAuth and OIDC external identity provider integration; Crew owns internal account binding. |
| **Remit** | Payment channel integration, submitting verified channel events to Ledger. |
| **Lookout** | OpenTelemetry telemetry, metrics, traces, and Grafana dashboards. |

| Voyage Codename | Deployment Preset | Primary Acceptance Test |
| --- | --- | --- |
| **Workshop** | Local Development | Run signup through provisioning with test identity and mock payment. |
| **Dock** | Single VPS / Docker Compose | Deploy on a blank host and restore business data. |
| **Fleet** | K3s / Kubernetes | Execute progressive rollout and rollback via GitOps. |
| **Horizon** | Hybrid Cloud / Edge | Layer public traffic offloading atop Dock or Fleet, testing upstream and gateway failures separately. |

For example, XConnect uses Workshop locally, selects Fleet when moving to K3s, and overlays Horizon when enabling edge offloading. All three environments share the exact same XConnect Blueprint. The [XConnect Profile example](#xconnect-profile-example) still uses technical identifiers like `ProductProfile`, `ProductDeployment`, and `accounts`.

## Reusable Multi-Tenant SaaS Site-Building Template

The template's first user is an independent developer preparing to launch a second product. Using XConnect as the reference, it packages the configuration, pages, and acceptance tests required from acquisition, signup, activation, subscription, and payment through renewal. What follows is a design proposal; current domain ingress and evolution follow the active GitOps topology and [XConnect Hybrid Routing Whitepaper](xconnect-vps-cloudflare-hybrid-whitepaper.md).

### What Problems Four Reference Designs Solve

| Reference | Mechanism & Trade-offs | How We Adopt It |
| --- | --- | --- |
| [Nextacular](https://github.com/nextacular/nextacular) | Bundles login, workspaces, teams, billing, and custom domains in one starter project. Forking starts fast, but maintaining multiple copies amplifies upgrade costs. | Reuse the full user journey. New products submit a Profile, business implementation, and test samples referencing the same shared module version. Template upgrades become a compatibility check. |
| [Payload Plugins](https://payloadcms.com/docs/plugins/overview) | Plugins accept config and return extended config. Composition is cheap, but multiple plugins modifying the same field depend on ordering. | Portal merges pages, navigation, BFF, and assets at build time. Orders by dependency, fails the build on cycles, same-domain path collisions, or missing interfaces, and emits a diffable manifest. |
| [Medusa Modules](https://docs.medusajs.com/learn/fundamentals/modules) & [Workflows](https://docs.medusajs.com/learn/fundamentals/workflows) | Modules own business data; workflows coordinate cross-module steps and compensations. Once external funds settle, database rollbacks cannot reverse the charge. | Persist payment confirmation, entitlement creation, and resource provisioning separately. Compensate per failed step; payment refunds follow an independent auditable business flow. |
| [WordPress Hooks](https://developer.wordpress.org/plugins/hooks/) | Filters return transformed values; Actions react to events. More extension points raise compatibility and execution-order debugging costs. | Allow pure functions to tweak navigation and display fields. Email and growth analytics subscribe to committed versioned events. Authorization, pricing, and accounting change only via explicit APIs of their owning services. |

Phase 1 permits in-repo registration only. Each extension declares a stable ID, interface version, dependencies, read/write scope, owner, and deactivation method. Builds lock versions, and upgrades re-run contract tests against old Profiles. Process boundaries are added only when third-party code needs isolation or truly independent upgrades.

### New Product Delivery Package

| Input | Owner | Deliverable & Check |
| --- | --- | --- |
| Product Profile | Portal & product team | Declares pages, nav, locales, clients, activation event, capability IDs, and plan catalog refs. Generates reachable page and API manifests for guest, personal, and team views. |
| Tenant & role fixtures | Accounts | Same user in a personal space and two organizations. Validates invitations, switching, billing admin, regular member, revocation, and transfer of last owner. |
| Commercial catalog | Current billing writer; target Billing | One trial plan, one paid plan, and a test channel. Binds price version, currency, interval, entitlement unit, renewal, and refund rules. Orders store immutable snapshots. |
| Domain & deployment binding | GitOps & ingress ops | Specifies public site, console, certificate ref, redirect allowlist, upstreams, and fallback. Isolated environments use test merchants and dedicated domains. |
| Growth & acceptance assets | Ops & product team | One campaign-tagged link per channel, landing page copy, one test order, one refund, and the expected event sequence. |

Product domains select the experience; tenants determine resource ownership. Custom customer domains require ownership verification and unique binding, activated only once certificates are ready. Unbinding removes routes, clears caches, and revokes redirect allowlists before permitting re-verification. Unknown `Host` headers are rejected. After login, Accounts re-verifies membership. Legacy network team IDs must verify ownership before mapping to tenants.

### Reference Journey from Acquisition to Payment

1. **Discovery**. WeChat Official Account, Xiaohongshu, and X point to the same product page using distinct campaign IDs. Sources and creatives are logged per the [growth scenario](../xworkmate/dsh-distro/agent-teams-scenarios/growth/web-growth-seo-ads-loop.md). Fluxgate handles only anonymous reads approved for offloading; public caches store generic pages only, while personalized attribution runs through private APIs.
2. **Sign-up**. Under the four-domain target, product sites delegate sign-up to Console. A short-lived, single-use random reference restores product, campaign, and allowed return path. The server redeems and binds the registration outcome. If expired or missing, sign-up still succeeds with source recorded as unknown. Team invitations and ad attribution are stored separately. (UX alignment note: the plan keeping XConnect auth and user center on `xconnect.svc.plus`, keeping `console.svc.plus` as a neutral lobby, and sharing one Portal and `accounts` BFF underneath is detailed in [XConnect & Console Auth Domain Continuity and Post-Signup UX Plan](../../../internal/ops/plans/xconnect-console-auth-domain-ux-plan.zh.md)—no new backend service or Core API v1 changes.)
3. **Scope selection**. Accounts returns available personal and team spaces. Portal displays paying entity and beneficiary space. Switching spaces re-fetches pricing and authorization; existing orders remain bound to the entity active at creation. Personal purchases may proceed straight to checkout.
4. **Activation & subscription**. Trial users may use before upgrading; paywall-first products record activation after provisioning. XConnect counts the first successful connection, Zero counts the first device joining under policy, and XWorkmate counts the first successfully completed task. Download clicks count download intent only.
5. **Payment & provisioning**. The server creates orders by tenant, product, and price version; retries reuse the checkout request ID. Channel webhooks verify signatures and match merchant, amount, currency, and order. Deduplicate by channel, merchant, and event ID, with unique constraints on transaction ID and order fulfillment actions. Accounting and outbox events commit in the same transaction. Products provision idempotently by entitlement version; return pages show pending confirmation, paid awaiting provisioning, or active.
6. **Renewal & referral**. Channel settlement reports reconcile gross receipts, fees, refunds, and net payouts line by line. Renewals are tracked separately. Voluntary user shares generate a new referral ID while preserving original acquisition attribution. Purchases succeed even if growth analytics is down; events backfill by event ID once recovered.

For v1, we recommend last-touch non-direct attribution within seven days before sign-up for personal acquisition, frozen upon registration. Team purchases track organization acquisition separately; member invite clicks do not overwrite org attribution. Measure 30-day first-paid conversion rate per signup cohort (denominator: new registered entities; numerator: deduplicated entities completing a first valid payment). Channel CAC divides corresponding spend by new paying entities, marked N/A when conversions are zero. Track refunds, unknown-source share, and payment-to-provisioning latency separately. Windows are pilot parameters.

### Release Gates Mapped to the Existing Roadmap

| Phase | Minimum Experiment | Failure Response |
| --- | --- | --- |
| 0–1 | Pin the XConnect build manifest, test public-site-to-Console state handoff per channel, and simulate cloud timeouts and gateway failures. | Roll back ingress config; retain direct signup and VPS service paths. |
| 2 | Operate a personal order and a team trial with the same account; replay invites and revoke membership. | Pause team pilot on any cross-tenant read or stale permission; restore original principal mapping. |
| 3 | Execute initial payment, renewal, and refund on a test merchant; simulate webhook-before-return, duplicates, out-of-order delivery, and provisioning timeout. | Reconcile diffs against channel transaction query and local ledger. Retry provisioning only when already paid; reject older entitlement versions overwriting newer state. Drain in-flight events and reconcile before cutting over writers. |
| 4 | Disconnect growth analytics; verify purchases complete and events replay. Correlate traces by order and verify public cache isolation. | Disable faulty subscribers and retain pending records. |
| 5–6 | Zero validates team and device policies; XWorkmate validates workspaces and usage-based billing. Record shared code changes, effort, and upgrade cost per onboarding. | Keep single-product rules in product modules; promote to stable interfaces only after validation by two products. |

The template is considered complete when a blank environment using a new Profile, test merchant, and domain binding completes the first org signup, invite, purchase, provisioning, revocation, and channel reconciliation—and passes the same suite again after upgrading shared modules.

## Composition Model

### Shared SaaS Kernel, Product Modules, Infrastructure Adapters, and Product Profiles

Take "creating a private network" as an example. Portal loads Zero pages per the Profile. Accounts verifies user identity, the entitlement API determines whether the tenant can use Zero, and the controller checks the user's role in the target network. The storage adapter writes policies to the database specified by the deployment environment. In the target design, network policies are interpreted by the controller.

| Component | External Commitment | Where to Place a Change |
| --- | --- | --- |
| **Shared SaaS Kernel** | Portal provides page registration, nav, session wiring, and same-origin proxying. Accounts provides stable account, tenant, identity, and permission semantics. Both agree on product IDs, entitlement decisions, and audit context. | Only rules that still hold when any single product is removed enter the kernel. The kernel defines interfaces and attaches billing, content, download, and email services as needed. |
| **Product Modules** | Declare pages, BFF, business APIs, resource permissions, and data owners. Products define concepts like traffic packs, network members, and task runs themselves. | Adding network policies changes only the Zero module and controller. Adding models changes only the workspace module and its model provider. Shared login never needs to understand either. |
| **Infrastructure Adapters** | Integrate DNS, TLS, gateways, OAuth, databases, queues, and telemetry under caller-defined contracts, specifying transaction, retry, and failure semantics. | Re-run the same contract suite when swapping providers. Deployment validation must reject combinations whose storage or messaging semantics fall short. |
| **Product Profiles** | Declare product ID, enabled modules, required and optional capabilities, theme, and client entries. Builds list pages, APIs, and static assets accordingly. | Domains, upstream addresses, credential refs, and runtime forms are bound by deployment config. Resource access is always adjudicated server-side per request. |

The dependency direction is: product modules call shared contracts, adapters implement contracts, and startup or build time selects implementations. Register inside Portal and Accounts repositories first. Extract shared interfaces only when two products reuse a capability with identical semantics. Split into separate processes only when independent scaling, fault isolation, or independent release requires it.

### Organization Repositories and Ownership

[`shipyard-kit`](https://github.com/shipyard-kit) currently houses Shipyard's core technical implementations and open-source baseline (**15 active repositories / 0 archived**). Edge gateway `fluxgate`, cluster GitOps declarations, and ops orchestration live under `shipyard-platform`; runtime services and clients such as `xconnect-controller`, `xconnect-app`, `xworkmate-app`, and `task-session-orchestrator` live under `shipyard-products`. The table below reflects the audit as of **2026-12-25 (baseline `v2026.12.25`)**; detailed PR logs appear in "Implementation and Historical Runtime Evidence" at the end.

| Shipyard | Repository | Current Responsibilities & 2026-12-25 Convergence Status |
| --- | --- | --- |
| Deck | [`portal`](https://github.com/shipyard-kit/portal) | Product sites, console, same-origin BFF proxy; landed dynamic surface inventory Schema `1.1.0` ([#670](https://github.com/shipyard-kit/portal/pull/670), [#672](https://github.com/shipyard-kit/portal/pull/672)), declarative `surface-manifests.ts` ([#679](https://github.com/shipyard-kit/portal/pull/679)), and zero-hardcoding Guance RUM + `@cloudcare/gfeature-web` / OFREP sidecar layer ([#684](https://github.com/shipyard-kit/portal/pull/684), disabled by default with zero requests). |
| Deck | [`portal-public-config`](https://github.com/shipyard-kit/portal-public-config) | Public config and overview fallback; added Apache-2.0 + `MITNC-1.0` and weekly static audit. |
| Crew | [`accounts`](https://github.com/shipyard-kit/accounts) | Login, tenants, sessions, MFA, RBAC; **still the sole production writer for Stripe/Apple IAP and entitlements**; landed Core API v1 OpenAPI 3.1.0 and Go/TS codegen, frozen SQL baseline, `internal/overlay` slimming, `CONCURRENTLY` gate, `2026122501` Mode 1 RLS migration, plus 10 legacy agent-server gated route tests and `single-writer-boundary.md` dependency graph ([#429](https://github.com/shipyard-kit/accounts/pull/429)). |
| Ledger | [`billing-service`](https://github.com/shipyard-kit/billing-service) | Usage snapshots, per-minute increments, and idempotent ledgering; landed Core API v1 P1/P2, `PostgresCoreV1Store` (`prod-k3s-v6` enabled `CORE_V1_POSTGRES_ENABLED: "true"` via [`gitops#1310`](https://github.com/shipyard-platform/gitops/pull/1310)), `2026122301` validator, AR `serverless/` alignment, and native `BILLING_INGEST_MODE=disabled` ([#84](https://github.com/shipyard-kit/billing-service/pull/84)). |
| Beacon | [`marketing-email-service`](https://github.com/shipyard-kit/marketing-email-service) | Marketing email, onboarding sequences, and preference management; added Apache-2.0 + `MITNC-1.0` and weekly static audit. |
| Logbook | [`knowledge`](https://github.com/shipyard-kit/knowledge) | Content source, architecture whitepapers, and guides; archived Core API v1 inventory, PG DBA matrix, six-chain Canary checkpoints, and Cloud Run Mode A live acceptance and cleanup whitepaper ([#516](https://github.com/shipyard-kit/knowledge/pull/516), [#517](https://github.com/shipyard-kit/knowledge/pull/517)). |
| Logbook | [`content-service`](https://github.com/shipyard-kit/content-service) | Slimmed to a GitOps-event-triggered static HTML builder and Cloudflare Worker/Pages delivery layer retaining `/docs/`, `/blogs/`, `/ebooks/` (removed `/docs/ebooks*`); always-on `web-saas-content` service retired. |
| Logbook | [`ebooks`](https://github.com/shipyard-kit/ebooks) | E-book sources and builds (CC BY-SA 4.0 content / MIT code + `MITNC-1.0`); onboarded to weekly static audit. |
| Cargo | [`distribution`](https://github.com/shipyard-kit/distribution) | Multi-platform package catalog and **unified container image distribution**; configured `catalog/canary-images.yaml` and GHCR → GCP Artifact Registry `xworktech-canary/serverless` mirroring workflow ([#10](https://github.com/shipyard-kit/distribution/pull/10), [#11](https://github.com/shipyard-kit/distribution/pull/11)). |
| Cargo | [`scoop-bucket`](https://github.com/shipyard-kit/scoop-bucket) / [`homebrew-tap`](https://github.com/shipyard-kit/homebrew-tap) | Windows Scoop and macOS Homebrew distribution manifests; both added Apache-2.0 + `MITNC-1.0` and weekly static audit. |
| Rigging | [`frontend-router`](https://github.com/shipyard-kit/frontend-router) | **Active (`isArchived: false`)**: Cloudflare Worker edge router handling `www.svc.plus` (`/robots.txt`, `/llms.txt`, `/.well-known/*` forwarding and legacy 307 redirects) plus Console SSR boundary dispatch ([#1](https://github.com/shipyard-kit/frontend-router/pull/1)); VPS-side Rust/Pingora gateway handled by [`shipyard-platform/fluxgate`](https://github.com/shipyard-platform/fluxgate). |
| Rigging | [`edge-gateway`](https://github.com/shipyard-kit/edge-gateway) | Edge API gateway; added `MITNC-1.0` and weekly static audit. |
| Hold | [`postgresql`](https://github.com/shipyard-kit/postgresql) | Single source of truth for rolling three-generation PostgreSQL (17/18/19) runtimes and extensions; added read-only DBA MCP, encrypted S3+Vault backups, and PG 17.12 → PG 18.7 blue/green cutover runbook ([#17](https://github.com/shipyard-kit/postgresql/pull/17)–[#19](https://github.com/shipyard-kit/postgresql/pull/19)). |
| Community | [`.github`](https://github.com/shipyard-kit/.github) | Org profile, release snapshots (latest [`v2026.12.25`](https://github.com/shipyard-kit/.github/releases/tag/v2026.12.25)), weekly static/surface/SEO audits, six-chain Canary templates, and Cloud Run Mode A offloading plus dual-plane cleanup validation ([#80](https://github.com/shipyard-kit/.github/pull/80), [#84](https://github.com/shipyard-kit/.github/pull/84), [#85](https://github.com/shipyard-kit/.github/pull/85)). |

**Extraction order for Keel**. First lock down Accounts' payment/provisioning behavior and `billing-service`'s usage writes via [XConnect First Subscription Acceptance](../xconnect/first-subscription.md). Ledger payment confirmation and Passbook entitlement writes remain in Accounts (`billing_*.go` / `entitlements.go` are currently the sole production writers, pending shadow reconciliation, webhook replay, and rollback drills). Extract shared contracts only after Zero validates a second entitlement unit. Validate Beacon with local mock events first; `marketing-email-service` handles message delivery only.

**Change entry points for AI assistants**. Check Deck (`portal`) for UI changes; check `accounts` for settlement and entitlements (see [`shipyard-kit/accounts/docs/architecture/single-writer-boundary.md`](https://github.com/shipyard-kit/accounts/blob/main/docs/architecture/single-writer-boundary.md)); check `billing-service` for usage discrepancies; check `content-service`, `frontend-router` (CF Worker), and `fluxgate` (VPS) for content rendering and edge dispatch. For XConnect control plane or task sessions, `accounts` has removed legacy Overlay HTTP routes (owned by `xconnect-controller`), and Task-Session routes are gated via `ACCOUNTS_ENABLE_LEGACY_TASK_SESSION_ROUTES`. Blueprint and Voyage ship via product configs and environment declarations.

Plans to return Accounts to a lean core and split non-core services into dual-form deployments (Worker vs. Go; planning docs owned by `shipyard-platform/gitops` / platform delivery directory) are evaluated per service. Scale-to-zero Go services incur cold-start time, and Durable Objects state does not automatically appear in PostgreSQL. Before enabling fallback for any stateful service, prove data recoverability and single-writer ownership at every moment. Two-tier public page fallback applies strictly to safely replayable requests.

### Lessons from WordPress Core and DeepSeek Harness

WordPress Core, themes, and plugins established a long-lived extensibility pattern. Core provides public APIs and lifecycle; themes define presentation; plugins hook in through pre-declared extension points. Actions run side effects at defined points; Filters transform data. The same separation fits SaaS product sites: Accounts provides stable account and session contracts, Portal provides the app shell and page registration, product themes handle layout and branding, and billing, content, downloads, and AI expose explicit integration interfaces. [WordPress Plugin Basics](https://developer.wordpress.org/plugins/plugin-basics/) · [WordPress Hooks](https://developer.wordpress.org/plugins/hooks/) · [WordPress Themes](https://developer.wordpress.org/themes/getting-started/what-is-a-theme/)

DeepSeek Harness uses Cordis to compose ordered bundles under named Profiles. Configuration targets components by stable ID; components register services, typed events, and runtime effects torn down on unload. Its swappable capabilities clearly separate interface definition, provider, and consumer. Mapped to this architecture, Profiles pick modules and adapters, consumers depend only on explicit contracts, and CI outputs the final enabled module, dependency, and entrypoint manifest for independent verification and traceability. [DeepSeek Harness Architecture](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/architecture.md)

| Borrowed Concept | Landing Point in Portal & Accounts |
| --- | --- |
| **Core vs. theme separation** | Core keeps account ID, session, and permission semantics stable. Switching product themes alters frontend presentation only; product ownership and data access remain server-adjudicated. |
| **Explicit extension points** | Use typed registration to declare pages, navigation, or adapters. Payment, entitlement, and account writes are executed by the owning service via versioned APIs or events. |
| **Provider/consumer separation** | For instance, Accounts defines the login contract, GitHub and Google supply implementations, and Portal and native apps consume available methods and login results returned by Accounts. |
| **Verifiable composition** | Each Product Profile resolves into an effective manifest. Pre-activation checks dependencies and versions; deactivation checks that entries and jobs exit cleanly, while persisted data follows the module's retention or migration policy. |

Phase 1 reuses Portal's TypeScript registry and Accounts' Go interfaces, with modules built and deployed alongside the app. Prioritize validating registration, swapping, deactivation, and rollback. Evaluate separate processes and plugin SDKs—defining version compatibility, capability grants, and resource isolation—only when real needs arise for third-party extensions, independent upgrades, or fault isolation.

### Product Profiles, Deployment Configs, and User Entitlements

| Config or Decision | Scope | Owner |
| --- | --- | --- |
| **Product Profile** | Pages, navigation, theme, client entries, required shared capabilities, and allowed login methods. | Product maintainers select modules. The same Profile works in local, SIT, and prod. |
| **Deployment Config** | Domains, DNS/TLS, proxy entry, service URLs, storage, runtime flags, credential refs, and artifact versions. | GitOps. One environment can host multiple products using either shared or dedicated Portal images. |
| **Permissions & Entitlements** | Whether an account or tenant can access a resource, plus plan, quota, expiration, and feature grants. | Enforced server-side by Accounts, Billing, and product services within their boundaries. Pages and nav render from those results. |

A module manifest defines at minimum a stable ID, contract version, maintainer, dependencies, entrypoints, and required permissions. Stateful modules additionally declare migrations, post-deactivation data retention, and rollback conditions. Entrypoints cover pages, BFF routes, assets, event consumers, and cron jobs. Phase 1 has CI generate a reviewable manifest checking missing required dependencies, route collisions, and incompatible runtime configs. Build artifacts attach Profile, source commit, and dependency versions; deployments reference matching image digests.

## Module Responsibilities and Extension Boundaries

| Capability | Target Ownership & Boundary | Phase 1 Approach |
| --- | --- | --- |
| **Frontend** | Portal provides layout, pages, navigation, access conditions, and same-origin browser BFF; product modules declare pages, assets, and API dependencies. | Reuse `DashboardExtension`, build manifests, and existing routes; emit an inspectable XConnect dependency manifest. |
| **Accounts & Auth** | Accounts manages users, external identity bindings, sessions, MFA, suspension, and audits, exposing one consistent identity contract to Web and App. | Preserve account IDs, permissions, and subscription ownership; inventory login, signup, session, and logout endpoints. |
| **OAuth / OIDC** | Accounts integrates GitHub OAuth, Google OIDC, and additional issuers, mapping external identities to internal accounts. Issuing standard OIDC externally is a separate contract. | Consolidate existing `OAuthProvider`, login method discovery, initiation, callback, and binding; verify the two current IdPs first. |
| **Billing & Payments** | Billing is the target billing boundary managing plans, prices, orders, payment events, subscriptions, and entitlements. Stripe and other gateways attach via adapters. | Inventory current APIs, tables, and event writers across Accounts and Billing; establish authoritative source item by item. |
| **Content System** | Knowledge owns content sources and localized versions; Content Service syncs, indexes, renders, and serves; Portal presents. | Validate version, ETag, cache invalidation, and previous-snapshot rollback with one XConnect guide or install doc. |
| **Download Distribution** | Client CI publishes artifacts and matrices; Distribution owns the published catalog; GitOps declares store channels; Portal displays. | Verify regional parity, version, arch, channel, checksums, and legacy entrypoints with XConnect. |
| **DNS / TLS** | GitOps declares domains, targets, and certificate refs; IaC reconciles DNS; issuance, delivery, and consumption are managed separately. | Verify domain ownership, authoritative resolution, TTL, cert renewal, and legacy target availability. |
| **Proxy Entry** | Declares Host, Path, priority, TLS termination point, upstream, and fallback. | Keep existing Traefik on K3s; select Caddy or HAProxy for standalone deployments as needed. |
| **Fluxgate** | VPS gateway forwards public requests under explicit rules and logs upstream and failure reasons. | Verify current config and code; validate Pages, on-demand Worker, and VPS fallback with an isolated Host. |
| **APM** | Propagates Trace Context uniformly, preferring OpenTelemetry and OTLP. | Connect one read-only request end-to-end in SIT; other SDKs are opt-in via build tags. |
| **Cache** | Anonymous public content, rebuildable business read caches, and identity state each use separate policies. | Trial one public read cache first for keys, TTL, invalidation, and degradation. Account and billing responses stay private. |
| **Queue** | Defines enqueue, claim, lease, ack, retry, idempotency, and backlog metrics per business job. | Wrap existing email tasks first. Task sessions and billing events retain their respective delivery semantics. |
| **Database** | Use cases depend on small repository interfaces and explicit transactions; modules declare supported storage capabilities. | PostgreSQL remains production backing for accounts and billing. SQLite starts in dev or verified single-host modules. |

## Frontend Page Kernel Boundaries, Historical Static Page Convergence, and Configurable Homepage Architecture

Centered on `shipyard-kit/portal` (baseline `origin/main` `1eebcb73`, 1,221 files: 72 `page.tsx`, 133 `/api/**/route.ts`, 9 `/.well-known/**/route.ts`) and the VPS + Cloudflare hybrid delivery reality in [Deployment Topology Full Inventory](#deployment-topology-full-inventory-2026-12-25), Deck (`portal`) converges onto: **a minimal strict page kernel + declarative plugin/navigation contracts + phased legacy static page retirement + a configurable `HomepageManifest` homepage template system**.

> **Core constraint**: "Only rules that remain true when any single product is removed belong in the kernel; the kernel never branches on hardcoded product names." This section defines target boundaries, retirement lists, and template contracts guiding incremental PR convergence; it does not actively delete valid production routes or alter the existing red line pinning SMTP/email flows to VPS Go.

### Strict Frontend Page Kernel Boundaries (Deck / Portal)

| Ownership Layer | Allowed or Required Responsibilities | Typical Implementation / Constraints |
| --- | --- | --- |
| **Frontend Page Kernel (MUST stay in Kernel)** | App / Panel shell, auth/session/RBAC gate (`resolveAccess`), Host → brand/allowlist/toggle resolution (`surface-manifests.ts`), extension/plugin registry & loader (incl. generic `FeatureToggleBinding` resolution and dependency/conflict checks), declarative slot renderers (sidebar / header / footer / breadcrumb), theme & i18n runtime, error/loading/404 boundaries, same-origin BFF proxy hooks. | `src/app/layout.tsx`, `src/app/panel/layout.tsx`, `src/app/panel/loading.tsx`, `src/app/not-found.tsx`, `src/app/panel/[...segments]/page.tsx`, `src/middleware.ts` (policy-driven), `src/config/surface-manifests.ts`, `src/modules/extensions/{types,loader,index,sidebar}.ts`, `PanelSidebarContent.tsx`, `Breadcrumbs.tsx` (pure registry-driven). |
| **Plugins / Config / Edge Pages / VPS Go (MUST live outside Kernel)** | Business routes and subtrees, product-specific copy/icons/labels, capability toggle bindings and footer CTA declarations, static marketing and product showcase pages (CF Pages), static route/API catalogs (replaced by dynamic inventory/runtime discovery instead of large committed TS constants), **SMTP and email transport (always pinned to VPS Go; never moved to edge)**. | `src/modules/extensions/builtin/**` (domain plugins), `templates/home/*.json` (homepage templates), `ai-workspace-portal-prod` / `xconnect-product-pages` / `xworktech-content-pages` (CF Pages), `marketing-email-service` / `accounts` (VPS Go). |

**Declarative sidebar and extension plugin pattern** (replacing hardcoded shell branches):

- **Zero product-name/feature-ID branches in kernel**: Shell components `PanelSidebarContent.tsx` and `loader.ts` no longer recognize specific feature IDs such as `gateway`, `ai-aggregator`, `ops-accounts`, `platform-operations`, `infra`, or `SUBSCRIPTION_SECTIONS`; everything is driven by plugin declarations.
- **Five declarative slot fields**:
  1. `sidebarSections`: Explicitly declares group metadata (`id`, `order`, `collapsible`, `defaultExpanded`, `icon`, `ariaId`, bilingual `labels`/`descriptions`), decoupling ordering from route registration order (e.g., `workspace:0` → `admin:9` → `productivity:11` → `management:21` → `platform-operations:24` → `preferences:30` → `infra:100`).
  2. `sidebarItems`: Supports declarative menu items independent of core route contracts (e.g., `xconnect-zero` moves the formerly hardcoded `/panel/gateway` into `sidebarItems` with `insertAfter: "agents"`, `order: 9.5`, and `guard: { requireLogin: true, roles: ["admin", "operator"] }`, preserving the single-route contract of `portal.builtin.xconnect_zero`).
  3. `sidebarFooterActions`: Declares footer CTAs by `priority`, `surfaceItemId`, and `guard` (e.g., `ops` declares `footer-account-triage`, `subscription` declares `footer-subscription`; under the `xconnect.svc.plus` allowlist, even admins converge to "Subscription Plans").
  4. `subNav`: Declares secondary nav subtrees, `queryParam`, `defaultKey`, `matchParams` (compat for `?view=records`), `hideWhenCollapsed`, and `syncEvent` (preserving the `xconnect:subscription-section-change` event contract).
  5. `activeMatch`: Explicitly declares `"exact" | "startsWith"` (eliminating historical hacks like `/panel/operations` falsely highlighting on `/panel/operations/releases`).
- **Generic toggle resolution and domain plugin split**: Turns toggles such as `ai-aggregator` into declarative `featureToggle: { category, feature, envVar }`, evaluated uniformly by the kernel with precedence `envVar > feature-toggles.json`. The refactor splits `builtin/user-center/index.ts` from a monolith into 6 cohesive domain plugins (`workspace`, `productivity`, `subscription`, `accounts`, `preferences`, `ops`), preserving full parity with the 4-module, 33/33 route contract in `capabilities.generated.ts` (`user_center` 22, `infra` 5, `xconnect_zero` 1, `platform_operations` 5).
- **Label precedence and bilingual consistency**: Preserves plugin-declared `labels: { zh, en }` / i18n lookup priority to prevent drift against generated manifests (e.g., `agents` showing "Regional Entry Pool" vs. "Agent Groups", `apis` showing "Connectors" vs. "API Integrations", `ops-tracing` showing "Tracing Hot Toggle" vs. "Trace Debugging").

### Legacy Static Page Retirement and Kernel Convergence Roadmap (Phase A / B / C)

Combined with the active edge offload topology in `fluxgate-helmrelease.yaml`, first delineate **already-offloaded routes** and the **VPS-pinned do-not-delete / do-not-edge list**, then proceed in three phases:

- **Already served by edge (no need to maintain duplicate marketing copies in VPS kernel)**:
  - CF Pages `ai-workspace-portal-prod` (weight 100, VPS fallback weight 0): serves `xworktech.com` main site `/`, `/en`, `/about`, `/company`, `/contact`, `/prices`, `/privacy`, `/terms`, `/services`, `/support*`, `/xworkmate-suite`, `/referral`, `/products*` (incl. `xconnect`, `xconnect-zero`, `xworkmate`, `open-platform`, `ai-workspace`, `cloud-hub`), `/xconnect`, `/xscopehub`, `/xcloudflow`, `/global-mesh`, `/favicon.ico`, `/_next/static/*`, plus `console.svc.plus/favicon.ico`.
  - CF Pages `xconnect-product-pages`: serves `xconnect.svc.plus` `/products/xconnect` and `/_next/static/*`.
  - CF Worker `content-service-edge` → `xworktech-content-pages` (fallback VPS `content-static`): serves `console.svc.plus` and `xworktech.com` `/docs*`, `/blogs*`, `/blog*`, `/ebooks*`.
  - CF Worker `portal-public-config-edge`: serves `/api/internal/public-overview` and `/api/internal/sandbox/guest`.
- **DO NOT DELETE / DO NOT MOVE TO EDGE (VPS Go-pinned SMTP & email flows)**:
  - BFF / API routes: `src/app/api/auth/register/send/route.ts`, `src/app/api/auth/verify-email/send/route.ts`, `src/app/api/auth/verify-email/route.ts`, `src/app/api/auth/register/verify/route.ts`, `src/app/api/auth/password/forgot/send-code/route.ts`, `src/app/api/auth/email-preferences/route.ts`, `src/app/api/auth/email-unsubscribe/route.ts` (proxied via `src/server/account/emailPreferencesProxy.ts` to `${ACCOUNT_API_BASE}`).
  - Corresponding pages and admin UI: `src/app/(auth)/email-verification/page.tsx`, `src/app/(auth)/account-recovery/page.tsx`, `src/app/email/{preferences,unsubscribe}/page.tsx`, and `builtin/user-center/management/components/Email*.tsx` (Portal source contains zero SMTP transport logic—strictly same-origin proxying and UI).

| Phase | Target Objects & Current Evidence | Risk | Action |
| --- | --- | --- | --- |
| **Phase A · Immediate Low-Risk Cleanup** | `src/app/404/page.tsx` (20L), `src/app/500/page.tsx` (19L) legacy static-export pages (referenced only by `routesCatalog.ts`; live site uses `not-found.tsx`) | Low | Delete legacy static pages, keep `src/app/not-found.tsx` (add `error.tsx` / `global-error.tsx` as needed). |
| **Phase A · Pure Redirect Convergence** | `src/app/docs/ebooks/page.tsx` (5L → `/ebooks`), `src/app/panel/api/page.tsx` (7L → `/panel/connector`), `src/app/panel/ops/crawler-protection/page.tsx` (5L → `/panel/ops/ai-bot-policy`), `src/app/services/insight/page.tsx` (5L), `src/app/services/openclaw/page.tsx` (5L), `src/app/github/page.tsx` (16L) | Low | Clean references (incl. legacy path checks in `OpsAccountTriage.tsx`, `DocsFooterLinks.tsx`, and `COMPANY_GITHUB_URL`), move to edge/Nginx 301, then delete Next.js routes. |
| **Phase A · Stubs & Stale Config** | `builtin/user-center/routes/ldp.tsx` (35L "Coming soon" stub, disabled by default and linking 5 dead sub-routes `/panel/ldp/{users,services,config,status,consent}`); `builtin/infra/routes/placeholder.tsx` (5 routes sharing a static stub; `getWorkspaceKind()` misses `/settings`); `config/feature_flags.yaml` (still lists deleted `/editor*` paths) | Low–Med | Confirm removal from `xconnect` allowlist before removing `ldp` plugin; fix or collapse `infra` placeholder; prune stale entries in `feature_flags.yaml` or generate from `feature-toggles.json`. |
| **Phase B · Edge Offload & Large Static Asset Extraction** | Marketing/doc routes already served by CF Pages; `builtin/platform-operations/data/routesCatalog.ts` (3,285L static route/API table); `cloud-hub` marketing showcase (3,844 LOC, imported across boundaries via `builtin/user-center/index.ts` `/panel/cloud-hub` and `/products/cloud-hub`); hardcoded JSON copy (`operations.json`, `global-mesh.json`) | Med | Replace static route table with `discover-surface-inventory.mjs` / runtime discovery; move `cloud-hub` out of console extensions to an external link or CF Pages; consolidate copy into plugin `labels` and config sources. |
| **Phase B · Config-Driven Routes/Nav/Brand & Sidecar Cleanup** | `src/middleware.ts` (`productHostRoutes`, `NOINDEX_PATH_PREFIXES`, etc.); `next.config.mjs` (`publicHtmlSources`, `CORS_ALLOWED_ORIGINS`); `seoHostPolicy.ts`, `publicEntry.ts`, `consoleNavigation.ts`, `agentReadiness.ts`, `company.ts` (101L); `MarketingNav.tsx` (501L), `Footer.tsx` (236L), `Breadcrumbs.tsx` (166L); `panel/management/page.tsx` (hard redirect on `?tab=agents`), `panel/gateway/page.tsx` (direct import bypassing `resolveExtensionRouteComponent`); `src/app/xworkmate/**`, `src/app/ai-workspace/**`, and legacy-named APIs (`moltbot/chat`, `openclaw/assistant`, `askai`, `rag/query`) | Med | Incrementally read from `surface-manifests.ts` and registry metadata; switch `panel/gateway/page.tsx` to the extension resolver; audit ownership of `moltbot`/`openclaw` APIs and plan standalone plugin boundaries. |
| **Phase C · Minimal Strict Frontend Kernel (Target)** | Retain only 7 core capabilities: App/Panel shell and `[...segments]` catch-all, Auth/Session/RBAC gate, Host/Surface manifest resolution, extension registry and generic loader, declarative layout slots, theme/i18n/error handling/protocol endpoints (`/.well-known/**`, `robots.txt`, `sitemap.xml`, `auth.md`), same-origin BFF and **VPS-pinned SMTP/email routes**. | Long-term | Adding or retiring products happens strictly via plugin registrations and config manifests—zero changes to kernel shell code. |

### Configurable Homepage Templating and Plugin Architecture (Option A · Git/JSON `HomepageManifest`)

#### 1. Current Pain Points and Refactoring Motivation

The current homepage path `src/app/page.tsx` / `src/app/en/page.tsx` → `HomePageView.tsx` (20L) → `GuidedHomeSections.tsx` (**1,029L**) suffers from four coupling issues:

1. **Hardcoded monolith**: Hero, product orbit, goal finder (`#finder`), architecture layers (`#architecture`), product cards (`#products`), compliance verification strip, FAQ, and inline `FAQPage` JSON-LD are all inlined in `GuidedHomeSections.tsx`.
2. **Dead legacy config and dual-source drift**: `src/data/content/home-marketing.ts` (981L) coexists with the main component; `src/data/content/homepage.json` (63L, still carrying stale product names `XCloudFlow` / `XScopeHub` / `XStream`) has zero runtime rendering references in `src/` (only `AiBotPolicyCenter.tsx:291` reads the key name `raw.homepage.jsonLdTypes`).
3. **Brand/Surface disconnect**: `surface-manifests.ts` already distinguishes 5 Surfaces, yet `HomePageView.tsx` does not wire into it and always renders the default homepage and `COMPANY_BRAND_NAME`; `layout.tsx`, `en/page.tsx`, and `seoJsonLd.ts` (`switch (profile)`) retain hardcoded SEO/product branches.
4. **Static-mode degradation**: `parseHomeQuery.ts` hardcodes a 4-product ID allowlist, forcing static export to fall back to client-side `useSearchParams`.

#### 2. Three Technical Options Compared (Respecting `prod-k3s-v6` 2 vCPU / 3.8Gi RAM Budget)

| Dimension | **Option A (Selected): Git/JSON `HomepageManifest` + Section Registry + CF Pages SSG + VPS Self-Hosted Fallback** | Option B: Headless CMS (Payload / Keystatic / Sanity) + ISR / Rebuild | Option C: Visual Drag-and-Drop (`@puckeditor/core` / Builder.io) in `/panel` |
| --- | --- | --- | --- |
| **Engineering complexity** | **Low** (pure TS/JSON + Zod or lightweight validator; completely reuses `surface-manifests` and extension plugin mental model) | Med–High (requires schema sync, webhooks, Draft Mode, auth, and API layer) | High (editor UI, state persistence, asset upload, permission review, layout guards) |
| **VPS memory overhead** | **0 MB added** (pure static output pushed to CF Pages; VPS fallback reuses existing Next.js process) | Sanity SaaS=0; Keystatic=0 (Git-backed); **self-hosted Payload needs +300–600 MB+ RAM**, squeezing `prod-k3s-v6`'s 3.8Gi budget | `@puckeditor/core` loads in admin only; runtime render ≈0; still needs storage and build triggers |
| **SEO / AEO / JSON-LD** | **Optimal** (full SSR/SSG HTML at build time + declarative `jsonLdExtractor` emitting `Organization`/`WebSite`/`ItemList`/`FAQPage` JSON-LD with ultra-low TTFB) | Good (ISR/rebuilds keep static HTML, but preview and prod schemas must stay aligned) | Good–Optimal (relies on server JSON render; arbitrary HTML/styles risk breaking semantics) |
| **5-second rollback** | **Native** (one-click CF Pages rollback or `git revert`, zero state drift) | Med (code and content versions diverge; managed DB needs separate data rollback) | Med–Weak (needs custom snapshot version table, approval, and rebuild trigger) |
| **Ops & vendor lock-in** | **Lowest** (Git single source of truth; AI Agents can directly open PRs to edit templates) | Sanity adds SaaS lock-in; Strapi/Payload expand ops surface | Builder.io/Plasmic add commercial lock-in; Puck (MIT) avoids lock-in but requires ongoing schema upkeep |

#### 3. Declarative Contract Sketch and VPS Self-Hosted Fallback Principle

Reuses the same "**kernel render pipeline + declarative manifest + component registry**" design as sidebar extensions:

```ts
export interface LocalizedText { zh: string; en: string }

export interface SectionVisibility {
  hosts?: readonly string[];
  locales?: readonly ('zh' | 'en')[];
  featureToggle?: { category: string; feature: string; envVar?: string };
}

export interface HomepageSectionInstance {
  id: string;
  type: string;                    // e.g. 'hero.orbit' | 'product.catalog'
  version?: string;
  enabled: boolean;
  visibility?: SectionVisibility;
  props: Record<string, unknown>;
  slotOverrides?: Record<string, unknown>;
}

export interface HomepageManifest {
  templateId: string;
  surfaceKey: string;              // maps to surfaceKey in surface-manifests.ts
  version: string;
  themeTokens?: Record<string, string>;
  seo?: Record<string, unknown>;
  sections: HomepageSectionInstance[];
}

export interface HomepageSectionDefinition<TProps = Record<string, unknown>> {
  type: string;
  version?: string;
  supportsStaticExport: boolean;   // compatibility flag for CF Pages static export & VPS fallback
  Component: React.ComponentType<{ props: TProps; locale: 'zh' | 'en' }>;
  jsonLdExtractor?: (props: TProps, locale: 'zh' | 'en') => Record<string, unknown> | null;
}

export function defineHomepageSection<TProps>(
  def: HomepageSectionDefinition<TProps>,
): HomepageSectionDefinition<TProps> {
  return def;
}
```

- **`PageTemplateRenderer` kernel responsibility**: Only executes `resolveSurfaceManifest(host)` → match `HomepageManifest` → filter `enabled` and `visibility` (reusing generic toggle evaluation) → look up registry and render atomic sections → aggregate each section's `jsonLdExtractor` into inline `<script type="application/ld+json">`. **Zero `xworkmate` / `xconnect` / `open-platform` branches in the kernel.**
- **VPS self-hosted fallback principle (hard requirement)**: All Git JSON templates (`templates/home/*.json`) must be statically imported with the code and bundled into Next.js SSR / standalone artifacts; **a self-hosted VPS instance completely detached from CF Pages, Edge KV, and any external CMS must still render all homepages 100% independently** (safely falling back to `brand.json` when request header `Host` is absent during static builds).

#### 4. Phased Evolution Path and Four Red Lines

| Phase | Core Deliverables | Entry Criteria / Constraints |
| --- | --- | --- |
| **Phase 1 (Current / Next PR)** | Ship `HomepageManifest` schema & validator, `defineHomepageSection` registry, and `PageTemplateRenderer`; decompose `GuidedHomeSections.tsx` into 6 atomic sections (`hero.orbit`, `goal.finder`, `architecture.layers`, `product.catalog`, `verify.strip`, `faq.hairline`); extract Git JSON templates `templates/home/brand.json` and `templates/home/xconnect.json`; wire `HomePageView` to `resolveSurfaceManifest`; decouple `AiBotPolicyCenter.tsx` from `raw.homepage.jsonLdTypes` and delete zero-runtime-reference stale `src/data/content/homepage.json`. | Zero regressions in visuals, bilingual copy, anchors, or JSON-LD; both static export and VPS standalone start independently with zero external deps; no heavy CMS dependencies. |
| **Phase 2 (Lightweight Editing on Demand)** | If non-engineering ops need to edit copy or toggle sections, prefer **Keystatic (Git-backed)** or a minimal JSON/form editor inside `/panel` + PR/CF Pages Webhook preview; or use **CF Worker + Edge KV** solely to override `enabled` / `visibility` / experiment copy (never replacing the base static HTML). | Do not self-host heavy Payload / Strapi on `prod-k3s-v6` (2 vCPU / 3.8Gi RAM). |
| **Phase 3 (Optional Visual Composition)** | Once marketing landing page cadence rises past 5–10 templates, adapt the same registered `defineHomepageSection` set to **`@puckeditor/core`** (MIT, formerly `@measured/puck`), emitting the same `HomepageManifest` JSON through **PR → CI Zod validation → CF Pages deploy**. | Git JSON remains the single source of truth; zero SaaS vendor lock-in. |

**Four non-negotiable architectural red lines**:

1. **No SEO / AEO regression**: All visible copy and JSON-LD (`Organization`, `WebSite`, `ItemList`, `FAQPage`) must be emitted in full inside the initial SSR / SSG HTML response—never fetched solely client-side.
2. **CF Pages static speed + VPS self-hosted fallback**: `ai-workspace-portal-prod`, `xconnect-product-pages`, and `xworktech-content-pages` remain static artifacts with zero VPS runtime overhead; every new homepage section must declare `supportsStaticExport: true`, and all templates bundle into the image to guarantee offline/self-hosted VPS fallback.
3. **SMTP pinned to VPS**: No template, renderer, or edge offloading change may touch or proxy `/api/auth/{register/send,verify-email*,password/forgot/send-code,email-*}`.
4. **Zero product branches in kernel**: When collaborating with `surface-manifests`, `PageTemplateRenderer` recognizes only `surfaceKey`, `type`, and `visibility`; removing any single product config leaves the kernel compiling and running cleanly.

#### 5. Field-Validated Red Lines and Merged Baseline (2026-12-27)

Following end-to-end CI / Docker SSR verification of the frontend kernel convergence, `HomepageManifest` Phase 1, and Phase A cleanup, two Next.js 16 hard red lines were added and the authoritative baseline merged to `main` was locked:

- **Next.js 16 SSR / RSC boundary red line**: Pure helper functions called by Server Components (e.g., `page.tsx`, `templates.ts`, and other server-render paths—such as parsers, validators, or JSON-LD extractors) **must never** be exported from UI files marked `"use client"`. Unit tests and `--webpack` static builds cannot catch this class of runtime RSC violation; **Docker SSR smoke validation is mandatory before merging** (caught and closed in CI for [`portal#697`](https://github.com/shipyard-kit/portal/pull/697)).
- **App Router `route.ts` pure export constraint**: `src/app/**/route.ts` may export only valid HTTP method handlers and Next.js Route config fields (such as `dynamic`)—**never** helper functions or parsers (such as `parseRobotsBaseline`). Sink shared helpers into `src/lib/*` so `next build` route type validation passes cleanly on the first run.

| Repository / PR | Merge Commit (`main`) | Verified Convergence Scope |
| --- | --- | --- |
| [`shipyard-kit/portal#696`](https://github.com/shipyard-kit/portal/pull/696) | `bc53323cd04a1ffbb15af5b54659ef04453bc013` | Declarative sidebar pluginization & kernel convergence (`builtin/user-center` split into 6 domain plugins, zero feature-ID branches in shell components, SMTP paths untouched). |
| [`shipyard-kit/portal#697`](https://github.com/shipyard-kit/portal/pull/697) | `37d036a49eac71d0aaff40662448a2fbba685004` | `HomepageManifest` Phase 1 (6 atomic sections + Git JSON templates + `surface-manifests` wiring + VPS standalone SSR fallback + stale `homepage.json` removed). |
| [`shipyard-kit/portal#698`](https://github.com/shipyard-kit/portal/pull/698) | `600848b03276cd5e03662a6a405e1865bc61f70c` | `route.ts` pure-export fix (extracted `src/lib/aiBotPolicyBaseline.ts`) + Phase A dead-page & pure-redirect cleanup; full `next build` (Turbopack / Webpack) and 18/18 CI checks green. |
| [`shipyard-kit/knowledge#531`](https://github.com/shipyard-kit/knowledge/pull/531) | `a2ba7e32f3cda07e7ad5ba23721e1e5d8d52ddfd` | Initial merge of the frontend kernel boundaries, Phase A/B/C roadmap, and `HomepageManifest` sections into this whitepaper. |

> **Authoritative document path notice**: `docs/reference/cloud-neutral-saas-architecture-whitepaper.zh.md` is the sole authoritative baseline document; the historical local copy `docs/reference/portal-accounts-modularization-plan.zh.md` has been renamed and retired—always base future reviews and edits on this file.

## How Three Products Validate the Shared Boundaries

Keep `console.svc.plus` as the platform aggregation and admin entry point. XConnect validates the standalone product site first, XConnect-Zero validates permission and fault isolation within the same product family, and XWorkMate / AI Workspace validates cross-business reuse. The latter two reuse existing entry points initially; separate domains and deployment timing are decided by user entry needs, release cadence, and capacity. Product IDs in the table below are planning names.

| Product Profile | Job to Be Done | Product-Owned State | Experience When Optional Capabilities Fail |
| --- | --- | --- | --- |
| XConnect · `xconnect` | Get client, subscribe, check remaining traffic, configure connection | Plan-to-access mappings, connection configs, and usage display rules | Public offload failures fall back to VPS. If the catalog is unavailable, keep accounts and subscriptions running and mark download info temporarily unavailable. |
| XConnect-Zero · `xconnect-zero` | Create private networks, invite members, enroll devices, publish access policies | Networks, memberships, devices, policy versions, and revocation logs | During control-plane outages, authorized connections keep running under the last valid policy within its TTL. Pause new grants, deny on expiry per policy, and sync revocations first on recovery. |
| XWorkMate / AI Workspace · `xworkmate` | Enter workspace on web or client, choose models, start tasks, view results | Workspace members, settings, credential refs, sessions, run logs, and usage attribution | When a model provider is unavailable, keep history accessible. When run outcome is unknown, query status first to avoid duplicate tool calls or double billing. |

### Minimal Product Site for XConnect

The standalone site `xconnect.svc.plus` prioritizes mobile UX while keeping the existing desktop layout. The homepage directs users to download, the user center shows plan, remaining traffic, and expiration date, and the subscription page handles plan selection, renewals, and pending orders.

Centered on the product homepage, user center, and subscription page, validate shared services with one complete download, login, purchase, and connection flow. The [current build manifest](https://github.com/shipyard-kit/portal/blob/fe60f1bb1f437b110300fe60b8f550a432a353e5/config/feature_flags.yaml) lists `api/xconnect-zero/[...segments]`, while the page list omits Zero admin pages and does not list a standalone download page. Trace first whether the onboarding module depends on that proxy and confirm which entry serves downloads. Adjust the build manifest only after confirming consumers and replacements. Verify page visibility, build-time inclusion, and server-side authorization separately. For post-signup `/register/complete` UX fixes and `xconnect.svc.plus` / `console.svc.plus` domain separation details, see [XConnect & Console Auth Domain Continuity and Post-Signup UX Plan (UX-Only)](../../../internal/ops/plans/xconnect-console-auth-domain-ux-plan.zh.md).

### Network Boundaries of XConnect-Zero

The [Portal extension](https://github.com/shipyard-kit/portal/blob/fe60f1bb1f437b110300fe60b8f550a432a353e5/src/modules/extensions/builtin/xconnect-zero/index.ts) already registers `/panel/xconnect-zero` and declares `xconnect.zero.read`. The [same-origin proxy](https://github.com/shipyard-kit/portal/blob/fe60f1bb1f437b110300fe60b8f550a432a353e5/src/app/api/xconnect-zero/%5B...segments%5D/route.ts) routes to `/api/overlay/v1` per config. Accounts has removed `/api/overlay/v1` HTTP routes (historical commit [`53680807`](https://github.com/shipyard-kit/accounts/blob/5368080794728c8ab14a9d26685c76cdbe04bd54/api/overlay_v1.go) kept for reference; cleaned up in `accounts#414`), now exclusively owned by [xconnect-controller](https://github.com/shipyard-kit/xconnect-controller/blob/512bd4e4d65ec733552026616360e3cd865a743a/internal/httpapi/router.go). Migration units should be granular per method, resource, and background job, tracking active upstream, DB writer, and legacy client versions.

First run read-only comparisons of existing policies in the controller, checking network ownership, versions, signatures, and device ack records. Next pick one pilot network, disable legacy writes and background reconciliation, and switch policy publishing. If rolling back after cutover, verify the latest version and revocation records first; pause writes and restore data if legacy code cannot understand newer versions. Confirm that a user with a standard connectivity plan still cannot manage unjoined networks, and removing a member expires old authorizations within the agreed window. [Controller Split and Persistence Plan](../xconnect-zero/11-xconnect-controller-accounts-split-and-persistence-plan.md)

### Workspace Boundaries of XWorkMate and AI Workspace

Phase 1 plans both as multiple entry points of one product, keeping [`/xworkmate`](https://github.com/shipyard-kit/portal/blob/fe60f1bb1f437b110300fe60b8f550a432a353e5/src/app/xworkmate/page.tsx), [`/ai-workspace`](https://github.com/shipyard-kit/portal/blob/fe60f1bb1f437b110300fe60b8f550a432a353e5/src/app/ai-workspace/page.tsx), and native apps. Split into two Profiles only when paying entities, data isolation, or release cycles diverge substantially. Personal workspace preferences are user data, separate from build-time Product Profiles.

- **Identity & credentials**. The [personal profile proxy](https://github.com/shipyard-kit/portal/blob/fe60f1bb1f437b110300fe60b8f550a432a353e5/src/app/api/xworkmate/profile/route.ts) currently calls the Accounts API. Before attaching a standalone profile service, verify tenant ownership, credential references, rotation, and revocation. Product manifests declare capabilities only; client and model requests never carry admin credentials.
- **Sessions & execution**. The [session proxy](https://github.com/shipyard-kit/portal/blob/fe60f1bb1f437b110300fe60b8f550a432a353e5/src/app/api/ai-workspace/sessions/%5B...segments%5D/route.ts) resolves the signed-in user's Bridge first, then accesses its namespace or session APIs. Both [Accounts task code](https://github.com/shipyard-kit/accounts/blob/5368080794728c8ab14a9d26685c76cdbe04bd54/api/task_sessions_v1.go) and the standalone orchestrator repo hold related logic. Trace create, claim, cancel, and result replay end-to-end to determine who persists each step, guaranteeing exactly one active executor per run.
- **Models & cost**. The workspace enforces member and tool permissions; model adapters choose upstreams. Tie quota reservations, actual consumption, and settlement to tenant, workspace, run, and call IDs. Validate cross-tenant rejection, reconnects, duplicate callbacks, and late results after cancellation separately. [AI Workspace Multi-Executor and Memory Plan](../../../internal/ops/plans/ai-workspace-agent-memory-variants.zh.md)

### Unified Entitlement Semantics with Distinct Metering

One account may purchase multiple products. The server evaluates access based on account, tenant, product, action, and target resource, returning allow/deny, reason, expiration, and policy version. A purchase changes only that product's entitlements. Network membership, workspace roles, and tool permissions remain enforced by product services. When entitlements are temporarily unreachable, new grants and paid actions stay pending; existing access honors explicit expiration.

| Business Fact | Recommended Source of Truth | Cross-Product Shared Constraint |
| --- | --- | --- |
| Accounts & Tenants | Accounts owns principals, sessions, and tenant relationships. Products own resource-level roles. | Preserve original account IDs; external identity binding and migration must never alter original order ownership. |
| Orders, Payments & Entitlements | Keep existing writer per transaction while clarifying billing boundaries step by step. Products consume confirmed entitlement versions. | Orders reference product and price version. Payment notifications are replayable; refunds and revocations trace back to original transactions. |
| Usage & Cost | XConnect reports traffic. Zero may evaluate seats or devices. Workspace separates model usage, tool fees, and task execution costs. | Raw facts carry source, event ID, unit, time window, and correction rationale. Unify idempotency and reconciliation; price and settle per product. |

Seats, devices, and model usage are metering candidates only. Products may be priced independently or bundled; bundles decompose into independently revocable entitlements. Billing tracks supplier cost, customer consumption, and promotional credits separately.

## XConnect Profile Example

The example below expresses the target contract. A Product Profile describes user-facing capabilities; deployment config binds concrete services. Download capability in the example may be served by a separate content entry. Current dedicated builds continue to use `build_profiles.xconnect` in Portal.

```yaml
# Product Profile
apiVersion: saas.svc.plus/v1alpha1
kind: ProductProfile
metadata:
  id: xconnect
spec:
  frontend:
    theme: xconnect
    modules: [product-home, user-center, subscription, onboarding, download]
  capabilities:
    accounts: required
    billing: required
    content: optional
    distribution: required
  identity:
    providers: [password, github, google]
```

```yaml
# Deployment binding; logical references resolved by GitOps in target env
apiVersion: saas.svc.plus/v1alpha1
kind: ProductDeployment
metadata:
  id: xconnect-prod
spec:
  profileRef: xconnect
  host: xconnect.svc.plus
  entry:
    provider: traefik
    certificateRef: xconnect-site
  services:
    portalRef: portal-vps
    accountsRef: accounts
    billingRef: billing
  publicRouting:
    gateway: fluxgate
    enabled: false
    fallbackRef: portal-vps
```

- The product experience centers on `/`, `/panel`, and `/panel/subscription`. `/panel` hosts the subscription summary and progressive onboarding module. Login, verification, logout, download, payment return, and required BFF routes and assets belong to the same interactive dependency manifest. Capabilities may be served by the current artifact or explicitly point to their owning entry.
- Retain both the generic Portal build and the existing XConnect-dedicated build option. The `feature_flags.yaml` allowlist prunes route entries and public assets, while runtime path toggles live in `feature-toggles.json`. Transitive dependencies of shared components can still enter the bundle. Verify menus, direct access, server-side authorization, and final built artifacts separately. [Portal Feature & Build Manifest](https://github.com/shipyard-kit/portal/blob/fe60f1bb1f437b110300fe60b8f550a432a353e5/config/feature_flags.yaml) · [Dedicated Build Guide](https://github.com/shipyard-kit/portal/blob/fe60f1bb1f437b110300fe60b8f550a432a353e5/docs/usage/xconnect-console-build-profile.md)
- Record entry, target, owning module, and deployment form for every interaction. Smoke-test download, GitHub/Google login, and payment return on both generic and dedicated images. Disabled pages obey routing policy; resource/API permissions are adjudicated server-side.

## Accounts, Login Methods, and Product Entitlements

Internal `account_id` stays constant with the account. OIDC identities use `issuer` plus `sub`; GitHub uses provider plus stable user ID. Email serves contact and verification; linking an existing account goes through authenticated binding or explicit migration. Accounts owns session and identity lifecycle; product services enforce authorization by user, tenant, product, and permission scope.

Start with the existing `OAuthProvider` adapter boundary. Login transactions enforce short-lived single-use `state`, initiating-session binding, PKCE, and redirect allowlists. OIDC callbacks verify ID Token signature, issuer, audience, timestamps, and sent `nonce`. Test browser and app login, duplicate callbacks, legacy account linking, MFA, suspension, and existing entitlements per platform. If Accounts later acts as a standard OIDC issuer, separately validate discovery, authorization, token, client registration policies, and key rotation. [Accounts OAuth Implementation](https://github.com/shipyard-kit/accounts/blob/120d9c53203b3f45f256758ee3dd9a4f9ddc32c1/internal/auth/oauth.go) · [OAuth Security BCP RFC 9700](https://www.rfc-editor.org/rfc/rfc9700) · [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html)

## Billing and Payments

Separate payment channels from business state. Channel adapters handle checkout initiation, signed events, and queries. Billing updates subscriptions and entitlements from orders and confirmed payment events; Portal handles checkout entry, return, and status display; product services consume traceable entitlement decisions. Return URLs resume page flow and poll status—business confirmation always comes from the server.

Accounts source already contains plan, subscription, and Billing routes and storage. First inventory existing APIs, stores, writers, and downstream consumers for plans, prices, orders, renewals, refunds, subscriptions, entitlements, and usage, then confirm migration order item by item. Every business fact has exactly one authoritative writer per phase. Prior to cutover, verify renewals, refunds, out-of-order and duplicate webhooks, entitlement compensation, and reconciliation—legacy account plans, quotas, and expirations must match. [Accounts Billing API](https://github.com/shipyard-kit/accounts/blob/120d9c53203b3f45f256758ee3dd9a4f9ddc32c1/api/billing_plans.go) · [Billing Service](https://github.com/shipyard-kit/billing-service)

**Unified trial and cross-platform receipt binding baseline (2026-12-25)**: All non-subscription trials and Apple IAP Sandbox trials converge to the atomic **`3 days OR 5.00 GB`** cutoff rule (whichever hits first zeroes traffic and pauses provisioning; subscribing restores access: [`billing-service#79`](https://github.com/shipyard-kit/billing-service/pull/79), [`#80`](https://github.com/shipyard-kit/billing-service/pull/80), [`accounts#425`](https://github.com/shipyard-kit/accounts/pull/425), [`#426`](https://github.com/shipyard-kit/accounts/pull/426), [`portal#675`](https://github.com/shipyard-kit/portal/pull/675), [`#678`](https://github.com/shipyard-kit/portal/pull/678)). None of the three app stores (Apple StoreKit 2 `appAccountToken` / Google Play / Microsoft Store) nor web Stripe act as the business primary key; all bind to the stable `user.ID` in `accounts.svc.plus` for cross-platform login entitlement sync. The client app keeps a minimal email-login + custom-import entry ([`xconnect-app#412`](https://github.com/shipyard-products/xconnect-app/pull/412), [`#413`](https://github.com/shipyard-products/xconnect-app/pull/413), tag `v1.2.1-45`).

## DNS, TLS, Proxy Entry, and Fluxgate

Every domain maps to a reviewable GitOps declaration listing records and TTL, ingress adapter, certificate ref, Host/Path, upstream, timeouts, and fallback. IaC reconciles DNS records. Certificate issuers manage renewal, Vault/ESO delivers per declaration, and proxies load certs and terminate TLS. For TLS passthrough, declare downstream termination points and HTTP route ownership. Accept item by item across authoritative resolution, client resolution, SNI/SAN, cert rotation, route precedence, and target service. K3s keeps `traefik-ingress`. Standalone VPS setups may pick Caddy for HTTPS and reverse proxy, or HAProxy for L4, passthrough, and regional entry.

XConnect login, accounts, subscriptions, billing, payment returns, and business APIs traverse **VPS Traefik → full-featured Portal → backend**. VPS keeps a full-featured `web-saas-console` running permanently, serving both platform traffic and local warm standby. Explicitly allowlisted anonymous public requests (by Host and Path) may offload via **VPS Traefik → VPS Fluxgate → Cloudflare Pages / Worker**. All APISIX DB/API/UI/Env hard contracts have been completely removed; VPS-side gateway duties run on `shipyard-platform/fluxgate`, while `shipyard-kit/frontend-router` stays active as the Cloudflare Worker dispatching `www.svc.plus` and Console SSR edge boundaries.

Public traffic offloading is limited to safely replayable `GET/HEAD` requests, verifying homepage HTML and assets against the same version. XConnect `/` rewrites internally to `/products/xconnect` under existing rules; both offloading and origin fallback validate Host and path. Load and directly test Fluxgate config first before enabling Traefik public path matching. In isolated environments, test both Fluxgate falling back locally on cloud upstream timeout/error/rate-limit, and Traefik bypassing straight to Portal when Fluxgate is unavailable. The agreed `404` fallback applies strictly to confirmed existing homepage paths; genuinely missing resources return `404`. Once response streaming begins, fail the active request cleanly. Single-VPS host failure requires a separate cross-host recovery plan. [XConnect VPS & Cloudflare Hybrid Routing Whitepaper](xconnect-vps-cloudflare-hybrid-whitepaper.md)

As Fluxgate evolves toward a lightweight Service Mesh Gateway, validate service discovery, health-aware routing, and observability on one internal service call first, then incrementally introduce workload identity, mTLS, and service access policies. Verify availability of each feature in the target version, then benchmark CPU, memory, p95/p99 latency, and failure behavior.

**Full-domain SEO/GEO and AI Bot governance baseline (2026-12-25)**: All domains declare unified `robots.txt` and `Content-Signal` policies, explicitly block all 4 Anthropic crawlers (`ClaudeBot`, `Claude-SearchBot`, `Claude-User`, `Claude-Agent`), prohibit listing `308`/`404`/`500` URLs in `sitemap.xml`, and enforce `X-Robots-Tag: noindex, nofollow` on `accounts.svc.plus` ([`portal#677`](https://github.com/shipyard-kit/portal/pull/677), [`gitops#1292`](https://github.com/shipyard-platform/gitops/pull/1292), [`#1293`](https://github.com/shipyard-platform/gitops/pull/1293)). Policy manifest `edge-seo-policy.yaml`, zero-dependency read-only scanner `audit_edge_seo.py`, and weekly template are consolidated in [`shipyard-kit/.github#78`](https://github.com/shipyard-kit/.github/pull/78).

## Databases, Caches, and Queues

| Capability | Contract & Phase 1 Acceptance |
| --- | --- |
| **PostgreSQL** | Production `prod-k3s-v6` completed **PG 17.12 → 18.7 blue/green cutover** ([`gitops#1291`](https://github.com/shipyard-platform/gitops/pull/1291), [`#1294`](https://github.com/shipyard-platform/gitops/pull/1294), [`postgresql#19`](https://github.com/shipyard-kit/postgresql/pull/19)); CI aligns to the rolling three-generation PG 17/18/19 matrix ([`postgresql#18`](https://github.com/shipyard-kit/postgresql/pull/18)). `accounts` froze historical migrations `<=2026122301` and blocks `CONCURRENTLY` inside single-transaction `ControlledMigrate` via `scripts/check_sql_migration_safety.py` ([`accounts#427`](https://github.com/shipyard-kit/accounts/pull/427)); `2026122501` added Mode 1 RLS explicit policies to 12/12 production blueprint tables (`accounts_migration` / `operator`, [`accounts#428`](https://github.com/shipyard-kit/accounts/pull/428)); `billing-service` `2026122301` created 4 `core_v1_*` tables (8 indexes) in production, and `prod-k3s-v6` enabled `CORE_V1_POSTGRES_ENABLED: "true"` via [`gitops#1310`](https://github.com/shipyard-platform/gitops/pull/1310) (legacy route toggles remain open until shadow reconciliation and replay tests pass). |
| **SQLite** | Enable per module allowlist for local or single-host persistence. Verify concurrent writes, file permissions, migrations, backup/restore, and restarts. Accounts starts with PostgreSQL and in-memory implementations; replacing production identity or billing storage requires separate validation. [Accounts Store Implementation](https://github.com/shipyard-kit/accounts/blob/120d9c53203b3f45f256758ee3dd9a4f9ddc32c1/internal/store/postgres.go) · [SQLite WAL](https://www.sqlite.org/wal.html) |
| **Cache** | Isolate public content by product, language, and version with explicit TTL, invalidation, and degradation rules. Start with one rebuildable in-app read cache that falls back to the authoritative source on miss/failure. Add shared caching only for cross-replica needs. Session/identity state follows its own persistence and revocation rules; account, subscription, and billing responses enforce private caching headers. |
| **Queue** | Extract the email job interface first atop database leases; verify claim, lease-expiry reclaim, idempotency, backoff, failure visibility, and backlog metrics. Task sessions stay on the PostgreSQL claim path. Billing's PGMQ and similar implementations verify transactions and delivery separately; consumers must tolerate duplicate delivery and recover misses via reconciliation. [Task Session Store](https://github.com/shipyard-kit/accounts/blob/120d9c53203b3f45f256758ee3dd9a4f9ddc32c1/internal/tasksession/postgres_store.go) · [Billing Event Store](https://github.com/shipyard-kit/accounts/blob/120d9c53203b3f45f256758ee3dd9a4f9ddc32c1/internal/store/billing_postgres.go) |

### PostgreSQL 18.7 Three-Role Least-Privilege Isolation and External Schema Management Proof (2026-12-31 / 2027-01-01)

To eliminate shared superuser runtime credentials and startup auto-DDL privilege creep, `prod-k3s-v6` cut `accounts` over to the least-privilege non-owner role `accounts_runtime` and restored the MFA recovery review queue:

- **Three-role separation & grant matrix**: [`playbooks#1137`](https://github.com/shipyard-platform/playbooks/pull/1137) (`roles/k8s_helm/accounts_database_identity`) separates `admin` / `runtime` / `auditor` across 55 non-RLS tables, 12 RLS tables (statement-specific permissive policies), 3 sequences, and 9 required public routines (plus 3 optional trigger routines), hardening `auditor` read-only boundaries **without rotating** the shared `auditor` password consumed by other services.
- **Fail-closed external schema management**: [`accounts#448`](https://github.com/shipyard-kit/accounts/pull/448) adds `ACCOUNTS_SCHEMA_MANAGED=true` to explicitly skip all 5 startup DDL hooks (`AutoMigrate`, `applyRBACSchema`, `applyBillingSchema`, `tasksession.ApplyPostgresSchema`, `EnsureBillingEventQueue`) with audit logs; [`accounts#447`](https://github.com/shipyard-kit/accounts/pull/447) packages guarded `sql/repairs/mfa-reset-requests.sql` into `/app/sql/repairs` inside the immutable image; [`accounts#449`](https://github.com/shipyard-kit/accounts/pull/449) fixes 3 date-coupled referral test fixtures only.
- **Shared Vault decoupling & canary cutover**: [`gitops#1403`](https://github.com/shipyard-platform/gitops/pull/1403) provisions dedicated Vault policy/JWT role `prod-k3s-v6-accounts-db-reader`, KV v2 path `kv/data/prod/services/web-saas-prod/prod-k3s-v6/accounts-db`, and `ExternalSecret/accounts-service-db-runtime`, switching **only** `accounts.workload` to `accounts_runtime` while leaving `billing` and `xconnect-controller` legacy secrets untouched and healthy.
- **Isolated restore drill, one-shot repair Job & live verification**: Frozen prod backup `pg_all_databases_20261231_110001.sql.gz` passed isolated restore in the exact PG 18.7 image (`RESTORE_RC=0`) and live TCP/TLS `sslmode=require` checks (**52/52 PASS**, `secret_leaked=False`). [`gitops#1404`](https://github.com/shipyard-platform/gitops/pull/1404) then ran `backoffLimit: 0` Job `accounts-mfa-reset-requests-repair-20261231` creating `public.mfa_reset_requests` (RLS enabled with `mfa_reset_runtime` policy; `accounts_runtime` has `SELECT/INSERT/UPDATE` and no `DELETE`; `auditor` has no `SELECT`). Live Root session `GET /api/auth/admin/mfa-recovery` returned **HTTP 200** (`3.39ms` / `11.95ms`, zero `42P01`/`42501`/`50x` since boot); unauthenticated probe returned `401`.

## APM, Delivery, and Observability

Ingress, gateways, Portal, and services propagate W3C Trace Context uniformly, preferring OpenTelemetry SDK and OTLP. Build artifacts declare compiled-in SDKs, allowing build tags to select alternative adapters or disable the SDK. Runtime config independently controls enablement, endpoint, and sampling. Accounts already provides OTLP and `no_apm` build boundaries as a starting point. [Accounts OTel Implementation](https://github.com/shipyard-kit/accounts/blob/120d9c53203b3f45f256758ee3dd9a4f9ddc32c1/internal/observability/otel.go) · [W3C Trace Context](https://www.w3.org/TR/trace-context/) · [OTLP](https://opentelemetry.io/docs/specs/otlp/)

In SIT, wire one read-only request across Traefik, Portal, and Accounts first, then cover Pages hits, cloud upstream errors, and fallbacks. Log stable route templates, upstream, fallback reason, service version, and latency. Use bounded queues and export timeouts, strip cookies, credentials, and payment payloads, and verify services keep handling requests when the collector is down. CI publishes traceable immutable artifacts, GitOps references their versions, and Flux syncs before Flagger rolls out progressively. Track deployment state, health/core API metrics, and real business acceptance separately. Routes and images roll back via prior declarations; data changes follow their own recovery plans.

- **Elastic rollout full cleanup and Guance sidecar validation**: Mode A Cloud Run offloading enables `cleanup_after_probe: true` + `verify_canary_cleanup.py` dual-plane verification (Cloud Run service deletion/absence + K3s Flagger `Succeeded` / `canaryWeight=0` / target `replicas=0`). Frontend Guance validation uses a zero-hardcoding sidecar layer (off by default with zero requests, supporting Public OpenWay + OFREP / `@cloudcare/gfeature-web` fail-open bridge wrapped in `<EmailPrivacyBoundary>`). See [Flux / Flagger Canary External Elastic Offloading and Cleanup Whitepaper](../xconnect/docs/runbooks/2026-12-25-flux-canary-cloudrun-offloading.md).
- **Core API Option A Guance integration and trace-chaining root causes (2026-12-25)**: [`gitops#1315`](https://github.com/shipyard-platform/gitops/pull/1315) and [`gitops#1317`](https://github.com/shipyard-platform/gitops/pull/1317) dual-write from `prod-k3s-v6` via `observability-otel-collector` (`otel/opentelemetry-collector-contrib:0.114.0`, `74Mi/192Mi`) to self-hosted `obs-ingest.svc.plus` and Guance (`cn6-openway.guance.com/v1/write/tracing?token=...`) with configurable `0.1` sampling and health-probe filtering (`/healthz`, `/readyz`, `/api/ping`, `/livez`). Production topology review flagged two remaining root causes: `xconnect-controller` defaults to `GO_BUILD_TAGS="no_apm"` (no compiled-in OTel SDK); `accounts` and `billing-service` lack `otel.SetTextMapPropagator(TraceContext, Baggage)` and `accounts`' outbound client is not wrapped in `otelhttp.NewTransport`.

## Deployment Topology Full Inventory (2026-12-25)

> Read-only snapshot grounded in `shipyard-platform/gitops` (`services/prod-k3s-v6/`, `services/prod-k3s-v6-ulhost/`, `topology/prod/selfhost/`, `vpn-overlay/prod/`), `portal`, and Worker repository declarations—contains zero credentials, tokens, UUIDs, or private keys.

### VPS Core Services (`prod-k3s-v6` + `prod-k3s-v6-ulhost` Overlay)

| Category | Namespace | Service / Workload | Replicas / Mode | Resource Req → Lim | Key Domains / Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Core Business** | `web-saas-prod` | `web-saas-console` | Flagger-managed (declared `replicas: 0`) | `100m/256Mi` → `500m/512Mi` | `console.svc.plus`, `xconnect.svc.plus`, `www.svc.plus`, `xworktech.com`, `xworkmate.svc.plus`, `xconnect-zero.svc.plus`, `openplatform.svc.plus` |
| **Core Business** | `web-saas-prod` | `web-saas-accounts` | Flagger-managed (declared `replicas: 0`) | `100m/192Mi` → `500m/512Mi` | `accounts.svc.plus`, `accounts-selfhost-prod-v6.svc.plus` |
| **Core Business** | `web-saas-prod` | `web-saas-billing` | Flagger-managed (`CORE_V1_POSTGRES_ENABLED=true`) | `25m/96Mi` → `100m/128Mi` | `billing.svc.plus`, `billing-selfhost-prod-v6.svc.plus` |
| **Proxy Control Plane** | `web-saas-prod` | `web-saas-xconnect-controller` | Flagger-managed (declared `replicas: 0`) | `50m/128Mi` → `500m/256Mi` | Mounted on `accounts.svc.plus`: `/api/overlay/v1*`, `/api/agent-server/v1*`, `/api/auth/sync/*`, `/api/internal/nodes*` |
| **Release / Tunnel** | `web-saas-prod` | `web-saas-flagger`, `flagger-loadtester`, `cloudflared-pg-tunnel` | Active | `32Mi` → `96–128Mi` each | Canary orchestration, six-chain probes, Hyperdrive private PG tunnel (`pg-xconnect-prod.svc.plus`) |
| **Cold Standby** | `web-saas-prod` | `content-static`, `web-saas-portal-public-config`, `web-saas-task-session-orchestrator`, `web-saas-xworkmate-profile-bridge` | Cold standby `replicas: 0` | `16–48Mi` → `32–128Mi` | Fallback origins for matching CF Workers (Fluxgate routed) |
| **Database** | `postgresql-prod` | `postgresql-pg18` (primary) + `postgresql-daily-backup` CronJob | `replicas: 1` (20Gi `local-path`) | `200m/320Mi` → `300m/512Mi` | Legacy PG17 (`postgresql-postgresql`) scaled to `replicas: 0`; retains `postgres_exporter` |
| **Gateway / Secrets** | `ingress-prod` / `vault-prod` / `external-secrets` | `traefik-ingress`, `fluxgate` (`sha-220de1e`), `vault` (`1.21.4`), `external-secrets` (`v2.14.0`) | Active (`replicas: 1`) | `fluxgate 24→64Mi`, `traefik 96→256Mi`, `vault 256→384Mi` | Full-site TLS ingress, 5s ArcSwap hot-reload hybrid routing (`fluxgate` currently `OTEL_SDK_DISABLED=true`), Vault/ESO secret sync |
| **Observability (`ulhost` overlay)** | `observability-prod` | `observability-agent` v1.3.0 (`otelcol-contrib:0.114.0` + `node`/`process`/`ksm`) | Active (`datakit` `replicas: 0`; self-hosted full stack `suspend: true`) | `otelcol 64→192Mi` (`74Mi` actual) | Dual-writes `obs-ingest.svc.plus/ingest/otlp` + Guance `cn6-openway.guance.com` |
| **Cost** | `opencost` | `opencost` (Chart `2.5.36`, MCP `:8081`) | Active | `64Mi` → `256Mi` | Cluster cost estimation (`ui: false`) |

### Lightweight Edge Services (Cloudflare Workers and Pages)

> Unifies the former "edge microservices" term under **lightweight edge services**, organized into five standard `edge-services/` directories and GitHub Topics taxonomy (all participating repos add the umbrella topic `edge-services`; hybrid repos keep their backend duties while stacking matching `edge-*` topics):

```text
edge-services/
├── apps/          # edge-apps: edge frontends / full-stack apps (Pages, Next.js/OpenNext, static sites)
├── workers/       # edge-workers: stateless pure Workers (lightweight APIs, BFF, webhooks, transforms)
├── gateways/      # edge-gateways: traffic gateways / edge middleware (routing, auth, rewrites, WAF/rate limit, SEO/headers)
├── distributed/   # edge-distributed: stateful / async distributed units (Durable Objects, Queues, Workflows, Cron)
└── shared/        # edge-shared: cross-edge shared packages (types, utils, auth SDK, response envelope; no standalone repo yet)
```

#### Stateless / Stateful Edge Workers (Runtime and Template Inventory)

| Worker Name | Category (Topic) | Domain / Served Routes | Bindings | Status |
| :--- | :--- | :--- | :--- | :--- |
| `xconnect-controller-edge` | `workers/` (`edge-workers`) | `accounts.svc.plus`: `/api/agent-server/v1/*`, `/api/overlay/v1/*`, `/api/auth/sync/*` (`weight 100`, `daily_budget 25000`) | Hyperdrive + KV (`XCONNECT_CACHE_KV`) | **Active** (SSE/heartbeats pinned to VPS Go) |
| `portal-public-config-edge` | `workers/` (`edge-workers`) | `/api/internal/public-overview`, `/api/internal/sandbox/guest` (`weight 100`, `daily_budget 85000`) | None (vars only) | **Active** (VPS cold standby) |
| `content-service-edge` | `workers/` (`edge-workers`) | `xworktech.com` & `console.svc.plus`: `/docs*`, `/blogs*`, `/blog*`, `/ebooks*` | vars → `xworktech-content-pages` | **Active** (Tier 1) |
| `marketing-email-edge` | `workers/` (`edge-workers`) | Email prefs/unsubscribe, lightweight admin CRUD, single-user onboarding enqueue (bulk jobs hit VPS Go) | Hyperdrive (template `worker/wrangler.toml.example`) | **Dual-form / Standby** (VPS/K3s primary) |
| `svc-plus-distribution-worker` | `workers/` (`edge-workers`) | `repo.svc.plus` / `dl.svc.plus` installer redirects and npm proxy | R2 (`REPO_BUCKET`, `workers-go` Wasm) | **Active / GitOps-managed** |
| `xconnect-edge-agent-edge` | `workers/` (`edge-workers`) | `/api/agent-server/v1/*` edge forwarding | vars → `CONTROLLER_BASE_URL` | **Template / Standby** |
| `frontend-router` | `gateways/` (`edge-gateways`) | `www.svc.plus` (dynamic `/robots.txt`, `/llms.txt`, `/.well-known/*`, legacy redirects) & Console SSR boundary dispatch | GitOps runtime-injected | **Active** |
| `edge-gateway` (incl. `auth`/`core`/`admin`) | `gateways/` (`edge-gateways`) | Edge API gateway (JWT verification, CORS, failover) | GitOps runtime-injected | **Active / GitOps-managed** |
| `task-session-orchestrator-edge` | `distributed/` (`edge-distributed`) | `/api/task-sessions*`, `/api/v1/{namespaces,sessions}*`, `/api/internal/task-scheduler/*` | Durable Object (`TaskSessionDO`, SQLite) | **Active** (VPS cold standby) |
| `xworkmate-profile-bridge-edge` | `distributed/` (`edge-distributed`) | `/api/auth/xworkmate/*`, `/api/internal/bridge/credentials/introspect` | Durable Object (`XWorkmateProfileDO`, SQLite) | **Active** (VPS cold standby) |
| `hk-xhttp-svc-plus` | `distributed/` (`edge-distributed`) | CF Containers edge proxy node / experiment | DO (`AgentRuntimeContainer`) + Container (`max_instances: 3`) | **Template / Standby** |

#### Edge Static Frontend / Content Pages (3 Projects)

| Pages Project | Category (Topic) | Domain | Purpose & Status |
| :--- | :--- | :--- | :--- |
| `ai-workspace-portal-prod` | `apps/` (`edge-apps`) | `ai-workspace-portal-prod.pages.dev` | 25 pure-static `xworktech.com` routes + `/_next/static/*` + `console.svc.plus/favicon.ico` (**Active**) |
| `xconnect-product-pages` | `apps/` (`edge-apps`) | `xconnect-product-pages.pages.dev` | `xconnect.svc.plus` `/products/xconnect` & `/_next/static/*` (**Active**) |
| `xworktech-content-pages` | `apps/` (`edge-apps`) | `xworktech-content-pages.pages.dev` | Content site Tier 2 direct static fallback (**Fallback**) |

#### Edge-Layer Repository GitHub Topics Ledger (Applied 2026-12-25)

| Repository | Form | Applied Topics (`edge-*`) | Config Evidence (Source Verified) |
| :--- | :--- | :--- | :--- |
| `shipyard-kit/portal` | Hybrid (Node/VPS default + OpenNext/Pages) | `edge-services`, `edge-apps` | `open-next.config.ts`, `wrangler.worker.jsonc`, `config/cloudflare-boundaries.json`, `static-dashboard/` |
| `shipyard-kit/frontend-router` | Pure CF Worker | `edge-services`, `edge-gateways` | `wrangler.toml`, `src/index.ts` (boundary dispatch, `/robots.txt`, `/llms.txt`, `/.well-known/*`, `Link` discovery headers) |
| `shipyard-kit/edge-gateway` | Pure CF Worker | `edge-services`, `edge-gateways` | `wrangler.toml`, `wrangler.{auth,core,admin}.toml`, `src/gateway.ts` (API routing, JWT verification, CORS, failover) |
| `shipyard-kit/content-service` | Hybrid (static build/Pages + CF Worker proxy) | `edge-services`, `edge-workers`, `edge-apps` | `workers/content-edge/wrangler.toml` (`CONTENT_PAGES_ORIGIN` → `xworktech-content-pages.pages.dev`) |
| `shipyard-kit/portal-public-config` | Hybrid (CF Worker primary + Go cold standby) | `edge-services`, `edge-workers` | `workers/portal-public-config-edge/wrangler.toml` (stateless Worker, vars only) |
| `shipyard-kit/marketing-email-service` | Hybrid (Go VPS/K3s + CF Worker dual-form) | `edge-services`, `edge-workers` | `worker/wrangler.toml.example` (Hyperdrive + offline JWKS; bulk and SMTP stay on VPS Go) |
| `shipyard-kit/distribution` | Hybrid (multi-platform package engine + Go Wasm Worker) | `edge-services`, `edge-workers` | `deploy/cloudflare/wrangler.toml` (`workers-go` Wasm + R2 `REPO_BUCKET`) |
| `shipyard-products/xconnect-controller` | Hybrid (Go VPS + CF Worker) | `edge-services`, `edge-workers` | `workers/xconnect-controller-edge/wrangler.toml` (Hyperdrive + KV `XCONNECT_CACHE_KV` + offline JWKS) |
| `shipyard-products/task-session-orchestrator` | Hybrid (Go cold standby + CF Worker DO) | `edge-services`, `edge-distributed` | `workers/task-session-orchestrator-edge/wrangler.toml` (`TaskSessionDO` SQLite DO) |
| `shipyard-products/xworkmate-profile-bridge` | Hybrid (Go cold standby + CF Worker DO) | `edge-services`, `edge-distributed` | `workers/xworkmate-profile-bridge-edge/wrangler.toml` (`XWorkmateProfileDO` SQLite DO) |
| `shipyard-products/xconnect-edge-agent` | Hybrid (Agent + CF Worker + CF Container DO) | `edge-services`, `edge-workers`, `edge-distributed` | `deploy/cloudflare/workers/wrangler.toml`, `deploy/cloudflare/containers/wrangler.toml` (`AgentRuntimeContainer` DO) |

> Note: `edge-shared` currently has no standalone repository; it will be activated when extracting cross-Worker shared JWKS verification, unified response envelopes, and type packages.

### Proxy Nodes (XConnect Edge / Gateway / Overlay)

| Layer / Source File | Node / Domain | Role & Engine | Observability / Management Status |
| :--- | :--- | :--- | :--- |
| **Regional Proxy Pools & Edge Nodes** (`xconnect-regional-pools.yaml`) | `jp-01` (`jp-xconnect-01.svc.plus`, pool entry `jp-xconnect.svc.plus`), `jp-02` (`jp-xconnect-02.svc.plus`) | `haproxy` + `xray_xhttp` | Managed by `terraform_cmdb`; declares `vector` (`72M/128M`) + `journald` reporting |
| **Virtual Entry Physical Mapping** (`xconnect-regional-pools.yaml`) | `jp-03` / `jp-04` / `jp-05` (`jp-xconnect-0{3,4,5}.svc.plus`) | Fluxgate mapping (`jp05` pinned to `0.2.2` + advanced VLESS Profile) | Delivered via ESO `jp05-profiles-reader` |
| **Standalone Edge Nodes** (`xconnect-regional-pools.yaml`) | `ph-surfercloud-01` (`ph-xconnect.svc.plus`), `tw-01` (`tw-xconnect.svc.plus`) | `xray_xhttp` standalone nodes | Managed by Vault |
| **Fixed Egress Nodes** (`ulighthost-xconnect.yaml`, 1C1G/30Mbps) | `JP-XConnect.svc.plus`, `US-XConnect.svc.plus`, `HK-XConnect.svc.plus`, `PH-XConnect.svc.plus` | `standalone` (`weight: 100`) | APM not declared in file; Vault-managed credentials |
| **XConnect-One / Overlay** (`xconnect-one-nodes.yaml`) | Fixed `jp-xconnect-prod`, `ph-xconnect-prod`; dynamic `xconnect-zero-cloud-spot` (60m lease) | `vless-xhttp` (`10.78.0.0/24`), status `pending-prod-gateway` | Fixed nodes both marked `observability: required` |
| **Global Mesh Backbone Plan** (`global-mesh-pools.yaml`) | 38 regional POPs across 5 providers (`linode` / `hetzner` / `ucloud` / `contabo` / `vultr`) | WireGuard-mTLS overlay (`10.240.0.0/16`) | Planned |

## Code Analysis, Code Quality, and Architecture Constraints Workflow

> **Core philosophy: Vibe Coding is not "wishful-thinking coding"—all AI-assisted development and multi-repository evolution must rest on machine-verifiable engineering quality constraints.**

Shipyard commits to **pure open-source CLIs + GitHub Actions, zero always-on analysis servers** (no heavy commercial analysis platforms consuming production/homelab RAM), strictly enforcing **read-only defaults, 40-char SHA pinning, anti-false-green checks, and human approval gates**.

### Three-Tier Responsibility Matrix (Decoupled, Non-Blocking Where Appropriate)

| Tier | Trigger & Blocking Policy | Target Time / Permissions | Core Open-Source CLI Toolchain (Full Stack) |
| :--- | :--- | :--- | :--- |
| **1. PR Code Quality Hard Gate** | `pull_request` (**Blocking hard failure**) | ≤ 3–5 min; `contents: read` | `tsc --noEmit`, `eslint`, `vitest run` / `node --test`; `go vet ./...`, `go test -race ./...`; `gitleaks`, `actionlint`; `kubeconform` (incl. Flux CRDs); `yamllint`, `ansible-lint`, `tofu fmt/validate`, `ls-lint` |
| **2. PR Architecture Constraint Ratchet** | `pull_request` (**Blocking new/incremental violations**; backlog only shrinks) | ≤ 2 min; `contents: read` | `dependency-cruiser` incremental (forbids cycles & reverse cross-layer imports); `golangci-lint` (`depguard`, `errorlint`, `bodyclose` + `--new-from-rev=origin/main`); `Opengrep` diff mode (forbids legacy org names & digestless `:latest`); `Squawk` + `SQLFluff` (freezes `<= 2026122301` historical migrations; blocks only incremental migrations & single-tx `CONCURRENTLY`); `Checkov` / `Trivy`, `Conftest` (OPA/Rego directory red lines), `flux-local test` |
| **3. Weekly Cleanup Inspection & Hotspot Ranking** | `schedule` + `workflow_dispatch` (**Non-blocking; never blocks dev PRs**) | ≤ 15 min; `contents: read` + `issues: write` (DB read-only inspection uses separate least-privilege read-only cred) | `Knip` (unused files/exports/deps), `deadcode` (covering prod entries and `-test`), `golangci-lint` (`unused`/`unparam`/`ineffassign`/`gocognit`/`nestif`), `jscpd` (`>= 10`-line duplicate blocks), `KubeLinter`, 90-day `git log` change hotspots (Churn × complexity/duplication intersection), and read-only PostgreSQL DBA health snapshot (`idx_scan = 0` unused indexes, bloat, lock waits; zero business row data emitted), rolled up into one recurring weekly Issue per repo |

- **Human approval gates**: Promoting rules from advisory to blocking, large code-deletion PRs, and risky DB cleanup (`DROP INDEX CONCURRENTLY` / `VACUUM` / parameter tuning) all require human approval.

### Three-Phase Incremental Rollout

1. **Phase 1 · Immediate code deletion**: Wire `Knip` + `deadcode` + `Opengrep` (first 5–10 general/legacy rules); backfill missing `gitleaks` / `go vet` / `actionlint`.
2. **Phase 2 · Guided refactoring**: Add `jscpd` + `dependency-cruiser` + `golangci-lint` (`gocognit` / `nestif` / `depguard`), combining 90-day churn hotspots to focus high-value modules.
3. **Phase 3 · Infra & DB debt convergence**: Add `Squawk` / `SQLFluff`, `KubeLinter` / `flux-local`, `ansible-lint` / `tflint` / `Checkov` / `Trivy`, and `ls-lint` / `Conftest` across GitOps and infra repos, paired with rolling three-generation (PG 17/18/19) read-only DBA checks.

### Authoritative Docs and Reusable Workflows

- **Static analysis & architecture governance whitepaper**: [static-analysis-arch-governance.md](../xworkmate/dsh-distro/agent-teams-scenarios/engineering/static-analysis-arch-governance.md) (4-Bot loop, three-tier matrix, and pure open-source toolchain details)
- **Agent Teams scenario catalog**: [agent-teams-scenarios/README.md](../xworkmate/dsh-distro/agent-teams-scenarios/README.md)
- **PostgreSQL DBA audit & optimization scenario**: [pg-dba-audit-optimization.md](../xworkmate/dsh-distro/agent-teams-scenarios/data/pg-dba-audit-optimization.md) (rolling PG 17/18/19, read-only `postgres-mcp` / `PgHero` / `pgBadger` / `PEV2` / `Squawk`)
- **Org-level reusable workflow source of truth (`shipyard-kit/.github`)**: [`reusable-static-audit.yml`](https://github.com/shipyard-kit/.github/blob/main/.github/workflows/reusable-static-audit.yml) · [`weekly-static-audit.yml`](https://github.com/shipyard-kit/.github/blob/main/.github/workflows/weekly-static-audit.yml)

## Content, Downloads, Multi-Platform Apps, and AI Capabilities

| Capability | Release & Acceptance |
| --- | --- |
| **Content** | Commits to Knowledge trigger Content Service via GitOps event (`content-updated`) to render Markdown into static HTML pages deployed to Cloudflare Worker/Pages; `/docs/`, `/blogs/`, and `/ebooks/` are served statically (removed `/docs/ebooks*`); `web-saas-content` is retired and `xworktech.com` is the primary content/marketing entry. [Knowledge](https://github.com/shipyard-kit/knowledge) · [Content Service](https://github.com/shipyard-kit/content-service) |
| **Downloads** | XConnect CI generates signed artifacts, `release-matrix.json`, and checksums, syncing to global R2 and mainland China OSS. Distribution verifies version, platform, package path, and availability across both mirrors before updating regional catalogs. Portal picks the matrix from the published catalog, displaying latest build, latest published stable, and store links. Historical versions link to GitHub Releases. When stable entries are missing, the page explicitly marks unavailable. Store status and channel links ship via GitOps. [Distribution Workflow](https://github.com/shipyard-kit/distribution/blob/b7197381aac24c1428f1786902d04a9c0eed0083/.github/workflows/xconnect-catalog-refresh.yml) · [Download Page](https://xconnect.svc.plus/download?product=xconnect) · [Dual-Mirror Client Distribution Plan](../../../internal/ops/client-distribution/README.md) |
| **Multi-Platform Apps** | Web, desktop, and mobile apps reuse account, product, and entitlement APIs, render native UIs, and provide platform-specific release channels and login callbacks. Profiles declare client entries and supported platforms. The server checks caller, product, and account permissions; legacy clients remain usable during compatibility windows. |
| **AI Capabilities** | AI Workspace, models, and tool entries install per Profile, connecting via product APIs or dedicated services. Modules declare required permissions, model/tool capabilities, quotas, and audit events. Outages degrade independently while accounts, payments, and downloads continue unaffected. |

## Progressive Implementation Sequence

Complete [XConnect personal first subscription & provisioning](../xconnect/first-subscription.md) first to verify existing accounts, payments, entitlements, and live connectivity. Then verify cross-tenant paths: a user with an existing personal subscription joins a team, continues renewing personally, and provisions Zero inside the team scope. Simulate one duplicate payment webhook, one provisioning timeout, and one member revocation. Preserve old order links and prove the two scopes do not interfere before expanding to workspaces and third-party extensions.

Phase 1 keeps Portal and Accounts release units intact. Document first how current requests determine principal, order, and resource ownership, then let one product capability consume versioned entitlements. If ambiguous order ownership, duplicate ledgering, or revocation lag beyond agreed SLAs appear, pause pilot expansion and preserve diff logs and the original writer.

| Phase | Minimum Deliverable | Acceptance Criteria |
| --- | --- | --- |
| **0 · Baseline Inventory** | Inventory entries, data owners, and deployment deps across Portal, Accounts, Billing, Content Service, and Distribution. | Pin source and config commits; document actual call chains, runtime evidence, and open verification items. |
| **1 · XConnect Dependency Manifest** | Map the three core pages, onboarding, downloads, login, logout, and payment returns; generate BFF and asset dependency manifest (incl. R1/R2 domain continuity and `/register/complete` UX convergence from [XConnect & Console UX Plan](../../../internal/ops/plans/xconnect-console-auth-domain-ux-plan.zh.md)). | Both generic and dedicated builds pass route, permission, and E2E interaction checks on mobile and desktop. |
| **2 · Identity Contract Convergence** | Unify discovery, callbacks, and linking for GitHub and Google; establish personal and team tenant mappings. | Verify legacy accounts, state/PKCE, duplicate callbacks, suspension, and MFA. Personal orders and permissions stay properly scoped after switching teams. |
| **3 · Billing, Content & Downloads** | Clarify business facts written by Accounts vs. Billing; compare old and new entitlements per tenant; lock content and catalog contracts. | Payments and provisioning are queryable separately; replays never double-charge. Dual-mirror versions trace cleanly; content and distribution roll back cleanly. |
| **4 · Infrastructure Adapters** | Test Traefik + VPS Fluxgate, OTel traces, and email queue interfaces in isolation. | Evidence covers two-tier fallback, genuine `404`, trace correlation, resource overhead, and queue idempotency. |
| **5a · XConnect-Zero** | Reuse identity and entitlements; pilot control-plane cutover on one network. | Standard plans cannot manage networks. Policy versions, revocation SLAs, and recovery paths all verify cleanly. |
| **5b · XWorkMate / AI Workspace** | Attach one read-only data source per the Open Platform knowledge collaboration solution; finish a weekly report task cross-device. | Single task is traceable, cancelable, and resumable; revoked access stops further reads; retries never double-charge. |
| **6 · Scale on Demand** | Evaluate SQLite, a second DNS provider, shared cache, standalone plugin processes, or Mesh. | Validate compatibility, performance, failures, and rollback per item. Complete recovery and consistency checks before switching any data writer. |

Handle dead functions and stale modules as small standalone tasks per phase. Re-run TypeScript static dependency and Go reachability scans on the current commit, cross-checking Next.js file routes, dynamic imports, build tags, callbacks, Profiles, GitOps refs, and runtime evidence. Clean up individually only after confirming zero consumers; capability pruning stays in build configs. Historical scans are candidate indexes only.

## Long-Term Evolution and Split Decisions

Use a three-year planning window, adjusting pace from validation results. A product can have its own entry point and release manifest while sharing runtime instances. Once a service deploys independently, it incurs version compatibility, DB recovery, alerting, and ongoing maintenance costs. Individuals and small teams should minimize always-on components.

| Horizon | Core Decisions & Deliverables | Gate to Next Phase |
| --- | --- | --- |
| **Near-Term · 0–6 Months** | Establish baseline with XConnect. List modules, routes, data writers, deps, and rollbacks per user path. Platform and product sites share full-featured Portal. | Record login, subscription, and download success rates, key API latency, resident resources, and change effort per onboarding. Ability to disable public offloading independently and restore self-hosted service. |
| **Mid-Term · 6–18 Months** | Validate per-product authorization and control-plane isolation with Zero. Validate long tasks, credentials, and model costs with Workspace. Trial shared contracts in both products. | Ability to disable Zero admin or AI tasks independently while accounts and other products stay online. One policy revocation and one task retry trace end-to-end; accounting matches before and after migration. |
| **Long-Term · 18–36 Months** | Lock multi-product-verified identity, entitlement, catalog, observability, and delivery contracts. Package themes, product modules, env bindings, and acceptance tests into a reusable SaaS template. | Rehearse onboarding and retiring a blank product without touching shared login, main payment flows, or existing products—revoking routes, stopping tasks, exporting data, and preserving ledger records. |
| **Continuous Evaluation** | Adopt third-party SDKs, standalone processes, multi-region data, or Mesh based on concrete need. | Every expansion has clear consumers, owner, cost budget, and exit plan. Keep reusing existing modules whenever they suffice. |

### Open Solutions Evolution Sequence

Near term: package the self-hosted solution as a reproducible reference release and verify example and dependency license scopes. Mid term: invite independent integrators to reproduce the private network and AI collaboration solutions with different IdPs and data sources, logging required core edits, upgrade failures, and support effort. Long term: maintain a versioned catalog driven by reuse so verified solutions can be independently adopted, modified, and exited. Every release clearly separates reference designs, reproduced combinations, and actively maintained versions.

### Architectural Decisions Before Each Expansion

Individual developers can use the single-page template in the [Cloud-Neutral Architecture Review Guide](cloud-neutral-well-architected-review.md). Pick one user journey, record cash and maintenance-hour caps, and verify optionality with code, data, and deployment migration drills.

Translate the [AWS Well-Architected six pillars](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html) into questions a small team can check continuously. Compare before and after under identical traffic and time windows, recording baseline, expected gain, owner, and rollback conditions.

| Dimension | Decision to Make | Verifiable Evidence |
| --- | --- | --- |
| Operational Excellence | When one tenant's provisioning fails, can you locate and recover it individually? | Trace from order to entitlement version and resource state; replay triggers zero duplicate provisioning or charges. |
| Security | After switching tenants, revoking members, or replaying tasks, can old grants still reach data? | Cross-tenant denial logs spanning APIs, caches, async jobs, exports, and tool calls. |
| Reliability | During an outage, how much downtime and data loss are tolerable? | Separate RTO/RPO targets for billing, network policies, and workspaces; rehearse full-host and single-tenant data recovery. |
| Performance Efficiency | Which workloads are affected by one tenant's traffic spike? | Compare other tenants' p95 latency, error rate, pool wait time, and job backlog on critical requests. |
| Cost Optimization | As usage grows, which product or tenant drives the cost increase? | Sum direct costs, allocate shared costs by explainable traffic, runtime, or storage share, list unallocated spend separately, and reconcile against vendor bills. |
| Sustainability | Can the same outcome be delivered with fewer resources? | Track model calls per successful report, bytes transferred per policy sync, and idle instance duration alongside quality and availability. |

Following the SaaS Lens [tenant cost attribution](https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/expenditure-awareness.html) guidance, keep operational cost, customer pricing, and available quotas accounted separately. Phase 1 records tenant-level usage via business events while aggregating monitoring metrics by product, tier, and resource pool—avoiding placing every tenant ID in high-cardinality metric labels.

### Which Signals Warrant Architectural Change

| Observed Signal | Priority Action | When to Stop Expanding Scope |
| --- | --- | --- |
| Every added product edits shared login or nav branches | Diff all three products; extract repeated, stable parts into registration interfaces and leave the rest in product modules. | New products onboard by declaring entries and permissions; core no longer branches on product names. |
| Network polling or long AI jobs degrade login & payments | Isolate concurrency, queues, connection pools, and resource budgets first, then evaluate separate deployment and scaling. | Core requests meet SLOs under the same load and extra splitting costs more to maintain than it saves. |
| Multiple candidate services exist for the same data | Build a read/write inventory, compare reads first, then switch the single writer per tenant or resource. | Keep the original writer whenever version compatibility, reconciliation parity, or fault recovery cannot be proved. |
| Cloud edge cost, error rate, or ops burden rises | Compare upstream cost, hit rate, fallback success rate, and VPS headroom over the same traffic window. | Allow products to run VPS-only when public offloading delivers no measurable gain. |

### Contract Upgrades and Product Retirement

Add compatible fields to shared interfaces first, then migrate consumers. Version matrices cover mobile, desktop, web, background jobs, and payment webhooks. Set compatibility windows from live active versions and remove legacy interfaces only after old requests and queued events finish draining. Periodically review product onboarding lead time, shared-kernel edits, cross-product incidents, cost per active tenant, and recovery drill results against the XConnect baseline.

When retiring a product, halt new purchases and grants first, handle renewals, refunds, and in-flight jobs, then revoke product credentials and routes. Export, retain, or purge product data per policy while preserving identities and mandatory ledger records depended on by other products. Rehearse with an account subscribed to two products to confirm retiring one leaves login and the other product fully functional.

## Implementation and Historical Runtime Evidence

| Evidence | Scope |
| --- | --- |
| **Portal `9381b831`** | Has extension registry, runtime feature toggles, and XConnect dedicated build. Full three-page dependency graph and cross-product composition still require acceptance. [Extension Contract](https://github.com/shipyard-kit/portal/blob/9381b8312c7bc49a66d3370fe6d01289fe894dee/src/modules/extensions/types.ts) · [Build Profile](https://github.com/shipyard-kit/portal/blob/9381b8312c7bc49a66d3370fe6d01289fe894dee/docs/usage/xconnect-console-build-profile.md) |
| **Accounts `120d9c53`** | Has GitHub/Google adapters, Google ID Token validation, PostgreSQL store, and OTLP tracing. Identity callbacks and linking contracts continue to be verified along real user flows. [Source Baseline](https://github.com/shipyard-kit/accounts/tree/120d9c53203b3f45f256758ee3dd9a4f9ddc32c1) |
| **2026-12-04 · Edge routing check** | At the time, XConnect traversed Traefik directly to shared Portal while the main homepage hit Pages. Direct Fluxgate probe of XConnect `/` returned `404`, and `/products/xconnect` hit Pages. Traefik metrics were enabled; app tracing was not. Highlights the need for separate runtime evidence for homepage rewrites and fallbacks. [Point-in-Time Check](xconnect-vps-cloudflare-hybrid-whitepaper.md#2026-12-04-线上复核) |
| **2026-12-05 · Distribution & Portal release** | XConnect 1.1.3 built and synced to both mirrors; after Distribution refreshed regional catalogs, GitOps and Flagger rolled out Portal and the public download page showed the build. Recorded as a single chain-verification event; consult the live catalog for current version. [Client Pipeline](https://github.com/ai-workspace-xstream/xconnect-app/actions/runs/47499204959) · [Catalog Refresh](https://github.com/ai-workspace-lab/distribution/actions/runs/47502209642) · [GitOps #1089](https://github.com/ai-workspace-infra/gitops/pull/1089) |
| **2026-12-22 ~ 2026-12-23 · Static content, licensing baseline, APISIX removal & single-writer convergence** | `content-service` slimmed to pure static HTML + CF Worker/Pages delivery and retired `web-saas-content` ([knowledge#500](https://github.com/shipyard-kit/knowledge/pull/500), [content-service#59](https://github.com/shipyard-kit/content-service/pull/59), [#60](https://github.com/shipyard-kit/content-service/pull/60), [#61](https://github.com/shipyard-kit/content-service/pull/61), [gitops#1264](https://github.com/shipyard-platform/gitops/pull/1264), [#1265](https://github.com/shipyard-platform/gitops/pull/1265), [#1266](https://github.com/shipyard-platform/gitops/pull/1266)); `frontend-router` previously slated for archival was reactivated as the CF Worker edge router (rechecked 2026-12-25 `isArchived: false`, [#1](https://github.com/shipyard-kit/frontend-router/pull/1)); 14/14 active repos added root `LICENSE` (Apache-2.0; `ebooks` retains dual license) + `LICENSE-MITNC-1.0` + `weekly-static-audit.yml` ([postgresql#16](https://github.com/shipyard-kit/postgresql/pull/16), [distribution#7](https://github.com/shipyard-kit/distribution/pull/7), [billing-service#72](https://github.com/shipyard-kit/billing-service/pull/72), [marketing-email-service#7](https://github.com/shipyard-kit/marketing-email-service/pull/7), [portal-public-config#3](https://github.com/shipyard-kit/portal-public-config/pull/3), [edge-gateway#31](https://github.com/shipyard-kit/edge-gateway/pull/31), [ebooks#18](https://github.com/shipyard-kit/ebooks/pull/18), [scoop-bucket#1](https://github.com/shipyard-kit/scoop-bucket/pull/1), [homebrew-tap#1](https://github.com/shipyard-kit/homebrew-tap/pull/1), [.github#69](https://github.com/shipyard-kit/.github/pull/69), [content-service#62](https://github.com/shipyard-kit/content-service/pull/62), [accounts#411](https://github.com/shipyard-kit/accounts/pull/411), [portal#661](https://github.com/shipyard-kit/portal/pull/661)); APISIX contract fields removed completely ([accounts#413](https://github.com/shipyard-kit/accounts/pull/413), [portal#663](https://github.com/shipyard-kit/portal/pull/663)); legacy Overlay HTTP routes removed with Task-Session gating and single-writer boundary doc ([accounts#414](https://github.com/shipyard-kit/accounts/pull/414)). |
| **2026-12-23 · Core API v1 convergence plan & full inventory baseline** | Grounded in 8 repos' true `origin/main` (`knowledge` `27f83d60`, `portal` `e6b61a33`, `accounts` `247736c8`, `billing-service` `33c98e54`, `content-service` `ce0b490d`, `frontend-router` `0501491a`, `observability` `a69c1024`, `gitops` `78075834`), locking Core API v1 four contract groups, 3-layer isolation, P0–P2 evolution, and dynamic inventory. [Full Dynamic Inventory](../reference/core-api-v1-surface-inventory.md) |
| **2026-12-23 ~ 2026-12-24 · Core API v1 P0–P2, PG 18.7 blue/green & unified 3-day/5GB trial** | Published org snapshots `v2026.12.23-core-v1-p0`, `v2026.12.23-core-r1`, and bilingual `v2026.12.24-core-r2`; merged `accounts#417–#426` (OpenAPI 3.1.0, Go/TS codegen, frozen SQL baseline, net deletion of `8,042` lines in `internal/overlay` lowering `deadcode_funcs` from `202` to `66`, 30s read cache, 3-day/5GB trial), `billing-service#76–#80`, `portal#670–#678`, `content-service#66`, `postgresql#17–#19`, `gitops#1277–#1295`, `xconnect-app#412/#413` (`v1.2.1-45`); completed `prod-k3s-v6` PG 17.12 → PG 18.7 blue/green cutover (134s error-free recovery, 14/14 table row counts matched). |
| **2026-12-25 · `v2026.12.25` org snapshot, Surface Manifest, PG CoreV1/RLS & Cloud Run Mode A offloading** | Published [`v2026.12.25`](https://github.com/shipyard-kit/.github/releases/tag/v2026.12.25) and merged [`.github#78`](https://github.com/shipyard-kit/.github/pull/78), [`#79`](https://github.com/shipyard-kit/.github/pull/79), [`#80`](https://github.com/shipyard-kit/.github/pull/80), [`portal#679`](https://github.com/shipyard-kit/portal/pull/679) (declarative `surface-manifests.ts`), [`billing-service#81`](https://github.com/shipyard-kit/billing-service/pull/81), [`#82`](https://github.com/shipyard-kit/billing-service/pull/82), [`#83`](https://github.com/shipyard-kit/billing-service/pull/83), [`accounts#427`](https://github.com/shipyard-kit/accounts/pull/427), [`#428`](https://github.com/shipyard-kit/accounts/pull/428), [`distribution#10`](https://github.com/shipyard-kit/distribution/pull/10), [`knowledge#512`](https://github.com/shipyard-kit/knowledge/pull/512), [`gitops#1300`](https://github.com/shipyard-platform/gitops/pull/1300), and [`playbooks#1116`](https://github.com/shipyard-platform/playbooks/pull/1116). Verified live on `prod-k3s-v6`: 4 `core_v1_*` tables / 8 indexes created, `schema_migrations = 2026122501` (`dirty=f`), 12/12 blueprint tables at `rls=t, force_rls=f, policy_count=2`, both large tables `ANALYZE`d with `blocked_locks=0`, 4/4 Flagger Canaries `Succeeded`. |
| **2026-12-25 (evening closeout) · Elastic canary live verification, zero-hardcoded Guance sidecar & CoreV1/legacy route convergence** | Merged [`billing-service#84`](https://github.com/shipyard-kit/billing-service/pull/84) (native `BILLING_INGEST_MODE=disabled` and removed `:latest`), [`.github#84`](https://github.com/shipyard-kit/.github/pull/84), [`#85`](https://github.com/shipyard-kit/.github/pull/85) (default `cleanup_after_probe: true`, `verify_canary_cleanup.py`, aligned `xworktech-canary` & `/healthz` + `?sslmode=disable` gotchas), [`portal#684`](https://github.com/shipyard-kit/portal/pull/684) (zero-hardcoded Guance RUM + `@cloudcare/gfeature-web` / OFREP sidecar, off by default with zero requests), [`distribution#11`](https://github.com/shipyard-kit/distribution/pull/11), [`gitops#1305`](https://github.com/shipyard-platform/gitops/pull/1305), [`#1306`](https://github.com/shipyard-platform/gitops/pull/1306), [`#1307`](https://github.com/shipyard-platform/gitops/pull/1307), [`knowledge#516`](https://github.com/shipyard-kit/knowledge/pull/516), [`#517`](https://github.com/shipyard-kit/knowledge/pull/517), and [`xworkspace-core-skills#90`](https://github.com/shipyard-products/xworkspace-core-skills/pull/90). Configured GCP `astral3100-org` (`556846462145`) / `xworktech-canary` (`799190557803`) WIF and AR `serverless` (`haitaopan@xworktech.com` holds `roles/viewer` only), ran full `canary-billing-a3870b1b` deploy → `/api/ping` 200 → immediate destroy `VERIFIED_ABSENT` loop; subsequently closed via Swarm A+B [`gitops#1310`](https://github.com/shipyard-platform/gitops/pull/1310) (`prod-k3s-v6` live `web-saas-billing` enabled `CORE_V1_POSTGRES_ENABLED: "true"`, Canary `Succeeded` / `weight=0` / `replicas=0`, `/readyz` & `/api/ping` both `200`) and [`accounts#429`](https://github.com/shipyard-kit/accounts/pull/429) (10 legacy agent-server gated route 404 tests, `ACCOUNTS_ENABLE_LEGACY_AGENT_SERVER_ROUTES=false` startup compat test, and dependency graph doc; CI 9/9 green). |
| **2026-12-27 · XWorkmate Remote Desktop multi-tenant delivery & AI Gateway archive** | Completed pure-systemd (zero Docker) `xworkmate-remote-desktop.svc.plus` 7-service topology, JuiceFS R2, `litellm-rs` (No Claude policy), 5 forked DSH plugins, Vault KV v2 contracts, `portal#710` (BFF `/api/ops/ai-gateway`), and `gitops#1340` (`BRIDGE_CREDENTIAL_TOKEN_PEPPER` live; legacy `public.bridge_credentials` DB migration remaining). Full archive: [XWorkmate Remote Desktop Multi-Tenant Delivery & AI Gateway Archive](../reference/xworkmate-remote-desktop-multitenant-delivery.md). |
| **2026-12-28 · Unified OpenFeature (OFREP v1) Feature Flag Gateway & Multi-Backend Routing Whitepaper** | Published [Unified OpenFeature (OFREP v1) Feature Flag Gateway & Multi-Backend Routing Architecture Whitepaper](openfeature-ofrep-feature-flag-gateway-whitepaper.md), defining the public zero-third-party-SDK/Token OFREP v1 Facade gateway, single-source `flags.schema.yaml`, three-backend adapters (`SelfHosted` / `Cloudflare Flagship` / `Guance GFeature`), Web/Flutter client reference implementations, and 11-item acceptance matrix (linked [`gitops#1350`](https://github.com/shipyard-platform/gitops/pull/1350), [`#1353`](https://github.com/shipyard-platform/gitops/pull/1353), [`portal#716`](https://github.com/shipyard-kit/portal/pull/716), [`#717`](https://github.com/shipyard-kit/portal/pull/717), [`#720`](https://github.com/shipyard-kit/portal/pull/720), [`frontend-router#3`](https://github.com/shipyard-kit/frontend-router/pull/3), [`playbooks#1122`](https://github.com/shipyard-platform/playbooks/pull/1122)). |
| **2026-12-31 ~ 2027-01-01 · Beacon restrained placements & PG 18.7 least-privilege DB isolation closeout** | Merged Beacon / House Ad PR chain ([`gitops#1406`](https://github.com/shipyard-platform/gitops/pull/1406), [`accounts#450`](https://github.com/shipyard-kit/accounts/pull/450), [`content-service#92`](https://github.com/shipyard-kit/content-service/pull/92), [`#94`](https://github.com/shipyard-kit/content-service/pull/94), [`portal#748`](https://github.com/shipyard-kit/portal/pull/748), [`gitops#1407`](https://github.com/shipyard-platform/gitops/pull/1407), [`#1408`](https://github.com/shipyard-platform/gitops/pull/1408)) and Accounts DB isolation / MFA queue recovery PR chain ([`playbooks#1137`](https://github.com/shipyard-platform/playbooks/pull/1137), [`accounts#447`](https://github.com/shipyard-kit/accounts/pull/447), [`#448`](https://github.com/shipyard-kit/accounts/pull/448), [`#449`](https://github.com/shipyard-kit/accounts/pull/449), [`gitops#1403`](https://github.com/shipyard-platform/gitops/pull/1403), [`#1404`](https://github.com/shipyard-platform/gitops/pull/1404)), completing PG 18.7 isolated backup restore (`RESTORE_RC=0`), TCP/TLS 52/52 checks, and Root `GET /api/auth/admin/mfa-recovery` HTTP 200 verification. |

## Content-Led Growth (`Beacon`) and Unified Cross-Site Session

As technical docs and content sites compound organic traffic, `Beacon` (content-led growth) ships under the core principles of zero distraction, first-party products by default, and instant rollback:

| Dimension | Production Contract & Guardrails |
| --- | --- |
| **Default mode & rotation** | Defaults to `house` mode promoting first-party products only (`XWorkmate APP`, `XConnect APP`, `XConnect One/Zero` rotated randomly without changing HTML/CSS layout); config supports live `killSwitch` and `holdoutPercent` toggles (adjusted live from `100` to `0`). |
| **Slot allowlist & zero-noise rule** | Enabled exclusively on desktop right-sidebar slots of `/blogs/*` detail and `/ebooks/*` chapter pages; `/docs/` stays **100% ad-free** (`/docs/_api/ads-config` returns `404`). Cards include an `×` dismiss button setting a 24-hour cooldown cookie (`xw_ad_dismissed_until`). |
| **Zero-PII cross-site session** | `/`, `/docs/`, `/blogs/`, and `/ebooks/` share nav session state and a zero-PII signed first-party `xw_ad_tier` cookie; signing secret `AD_TIER_SIGNING_SECRET` lives in Vault KV v2 `kv/prod/services/ads/runtime/ad-tier-signing` delivered via dedicated `ExternalSecret/portal-ads-handoff-secrets` (never bundled into shared secrets). |
| **Anonymous safety & redirect validation** | `GET /api/public/ads-config` uses `ETag` + `s-maxage=300` (0 SQL); `GET /api/auth/ad-tier` returns guest-safely (0 `401` log noise); `ad-tier-handoff` strictly validates same-origin `return_to` allowlists. |

Verified PR chain: [`gitops#1406`](https://github.com/shipyard-platform/gitops/pull/1406), [`accounts#450`](https://github.com/shipyard-kit/accounts/pull/450), [`content-service#92`](https://github.com/shipyard-kit/content-service/pull/92) (and 3-card random rotation [`#94`](https://github.com/shipyard-kit/content-service/pull/94)), [`portal#748`](https://github.com/shipyard-kit/portal/pull/748), [`gitops#1407`](https://github.com/shipyard-platform/gitops/pull/1407), [`gitops#1408`](https://github.com/shipyard-platform/gitops/pull/1408).

## Appendix: 2027 Indie Developer Content Sovereignty and Multi-Platform Distribution Matrix

To reduce platform moderation risk and account-age/karma gating, Shipyard's 2027 publishing strategy treats the independent site as the canonical source and social platforms as distribution channels:

| Tier | Site / Platform | Role & Operating Discipline |
| --- | --- | --- |
| **Canonical home base** | `xworktech.com` (`/docs/`, `/blogs/`, `/ebooks/`, RSS) | Single long-term content source compounding SEO / GEO / RSS (~1-year organic horizon); all content originates in Git Markdown and builds via static pipelines. |
| **Primary overseas distribution** | `X` / `GitHub` | `X` serves as the primary overseas channel (no karma/age gating, no reliance on paid Reddit Premium); `GitHub` hosts release notes, discussions, and structured GEO specs. |
| **Primary domestic distribution** | `WeChat` / `Zhihu` / `V2EX` | WeChat carries long-form essays; Zhihu carries Q&A technical retrospectives; V2EX keeps posts tight (1 redacted image + 600–1,000 words + 1 genuine question) and avoids repeat edits. |
| **Retired in 2027** | Xiaohongshu | Retired starting 2027; no new `xhs/` folders or covers generated. |
| **Dual archive & redaction rules** | `自媒体/` + `自媒体文案备份/` + `INDEX.md` | Every release copies to both archive roots and appends to `INDEX.md`; `generate_geo_kit.py` produces redacted GEO kits; zero secrets, tokens, emails, raw IPv4s, or restricted vendor wording. |
