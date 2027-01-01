---
title: "Shipyard Next-Release Target Architecture Whitepaper: Cloud-Neutral Core + Edge Elastic Tiering, Fluxgate API Gateway, and Dual REST/MCP Exposure"
description: "Target architecture and cross-repo TODO list for Shipyard's next phase: adopting the Cloudflare Bindings pattern without vendor lock-in, evolving Fluxgate into a lightweight extensible API Gateway, unifying All-in-One Vhost, All-in-K8s, self-hosted distributed edge, and hybrid-cloud elastic scheduling, and synchronously exposing REST/RPC and MCP Tool Schemas from Core API v1 as the single source of truth."
entity: open-platform
doc_type: whitepaper
lang: en
slug: shipyard-next-core-edge-fluxgate-mcp-whitepaper
status: target-roadmap
updated: 2027-01-01
date: 2026-12-25
category: reference
tags:
- shipyard
- architecture-roadmap
- core-api-v1
- edge-services
- fluxgate
- mcp
- multi-topology
- cloud-neutral
---

# Shipyard Next-Release Target Architecture Whitepaper: Cloud-Neutral Core + Edge Elastic Tiering, Fluxgate API Gateway, and Dual REST/MCP Exposure

**Baseline alignment: [Cloud-Neutral SaaS Platform Architecture and Evolution Whitepaper (`v2026.12.25`)](cloud-neutral-saas-architecture-whitepaper.md) · Status: Next-release target plan and implementation TODO list (`target-roadmap`).**

> **Core Architectural Principle**: Borrow Cloudflare Workers/Pages' **"Web Standard Fetch Handler + Declarative Capability Bindings"** programming model, while **never locking into the Cloudflare vendor runtime**. The exact same `edge-services/` codebase runs unmodified across five topologies—**local dev (`Workshop`), All-in-One Vhost (`Dock`), All-in-K8s (`Fleet`), All-in-Distributed self-hosted edge nodes (`Fleet + Self-Edge`), and Core + Edge hybrid elastic scheduling (`Horizon`)**—via thin entry adapters and `Rigging` binding ports. At the same time, evolve **`Fluxgate` (Rust / Pingora)** into a unified lightweight extensible API Gateway across all topologies, strictly enforcing Core API v1's **single-writer boundary (`single_writer: true`)** and **three-layer call surface isolation**.

---

## 1. Overall Architecture: Thin Control Plane + Cloud-Neutral `core-services` / `edge-services` Tiering

Following the microservices and service-mesh trend toward "slimming down (sidecarless / thin gateway)" and "pragmatism (modular core + lightweight edge units)", Shipyard cleanly converges its runtime plane into two layers: the **core authoritative layer (`core-services/`)** and the **lightweight edge layer (`edge-services/`)**.

```mermaid
flowchart TB
    subgraph Clients["Multi-Client and Agent Entrypoints"]
        Web["Browser / Web / Mobile App"]
        Agent["XWorkMate / IDE / External AI Agent"]
    end

    subgraph Traffic["Unified North-South API Gateway and Traffic Routing (Fluxgate-Centered)"]
        Fluxgate["Fluxgate (Rust / Pingora · ~5.4MiB cold start)<br/>TLS/ACME + Vault · 5s ArcSwap hot reload · Layer 3 block · JWKS verify · multi-tier fallback & quotas"]
        CF_GW["edge-services/gateways/ (optional for managed CF ingress)<br/>frontend-router · edge-gateway"]
    end

    subgraph EdgeLayer["edge-services/ · Cloud-Neutral Lightweight Edge Layer (CF Bindings-inspired · WinterCG)"]
        EApps["apps/<br/>Portal static/SSR · Content static site"]
        EWorkers["workers/<br/>mcp-facade · public-config · distribution"]
        EState["stateful/<br/>task-session · profile-bridge"]
        EShared["shared/<br/>core-v1.gen.ts · core-v1-tools.gen.json · runtime-rigging"]
    end

    subgraph RuntimeAdapters["Pluggable Edge Runtime Substrate (Bindings-inspired, Vendor-Free)"]
        RT_Local["Node 24 / local workerd<br/>(All-in-One Vhost / local)"]
        RT_K8s["Lightweight OCI container / workerd Pod<br/>(All-in-K8s)"]
        RT_SelfEdge["Regional VPS + workerd + Fluxgate<br/>(All-in-Distributed self-hosted edge)"]
        RT_Cloud["Cloudflare Workers & Pages / Cloud Run<br/>(Managed elastic edge)"]
    end

    subgraph CoreLayer["core-services/ · Core Authoritative Layer (Go + PostgreSQL Single Writer)"]
        Accounts["accounts (Core API v1 source of truth)"]
        Billing["billing-service (target entitlement single writer)"]
        Products["xconnect-controller · product core services"]
        PG[("PostgreSQL 18 (RLS Mode 1 · single primary)")]
    end

    Web --> Fluxgate
    Web -.->|"Optional managed CF edge"| CF_GW
    Agent -->|"REST /v1/* or MCP Streamable HTTP"| Fluxgate
    Agent -.->|"Optional managed CF edge"| CF_GW
    CF_GW --> EApps
    CF_GW --> EWorkers
    CF_GW -->|"Origin / fault fallback"| Fluxgate
    Fluxgate -->|"h2c over UDS / local container / remote upstream"| EApps
    Fluxgate -->|"h2c over UDS / native contract translation"| EWorkers
    Fluxgate --> EState
    EWorkers --> EShared
    EdgeLayer -.->|"Inject Rigging Adapter at build/start"| RuntimeAdapters
    Fluxgate -->|"Layer 2 BearerOIDC + W3C TraceContext"| CoreLayer
    EWorkers -->|"Layer 2 /v1/* allowlist only (never /v1/internal/*)"| CoreLayer
    Accounts --> PG
    Billing --> PG
    Products --> PG
```

### 1.1 Standard Directory and Classification Contract

| Layer | Directory / GitHub Topic | Responsibility | Corresponding Shipyard Components |
| :--- | :--- | :--- | :--- |
| **Core Authoritative Layer** | `core-services/` | Authoritative state, single writer, transactions & heavy compute, Core API v1 source of truth | `accounts`, `billing-service`, `xconnect-controller`, `postgresql` |
| **Edge Apps** | `edge-services/apps/` (`edge-apps`) | Frontend, SSR, static sites, and content delivery | `portal` (public pages/static build), `content-service` (static HTML) |
| **Edge Stateless** | `edge-services/workers/` (`edge-workers`) | Stateless lightweight APIs, BFF, webhooks, distribution redirects, **MCP tool layer** | `mcp-facade` (planned), `portal-public-config`, `distribution`, `marketing-email-service` (lightweight ingress) |
| **Edge Gateways** | `edge-services/gateways/` (`edge-gateways`) | North-south thin gateway, routing dispatch, auth, SEO/headers, blocking `/v1/internal/*` | Self-hosted & hybrid primary base: `Fluxgate` (Rust/Pingora); managed CF first hop: `frontend-router`, `edge-gateway` |
| **Edge Stateful / Async** | `edge-services/stateful/` (`edge-distributed`) | Stateful session coordination, async queue consumers, workflows, scheduled jobs | `task-session-orchestrator`, `xworkmate-profile-bridge`, `xconnect-edge-agent` |
| **Edge Shared Contracts** | `edge-services/shared/` (`edge-shared`) | Cross-runtime types, unified error envelopes, MCP Tool Schema, binding abstraction layer | `core-v1.gen.ts`, `core-v1-tools.gen.json`, `runtime-rigging` |

### 1.2 De-Vendoring Mechanism: `edge-services/shared/runtime-rigging`

Traditional edge code gets locked into Cloudflare because business logic calls vendor-private objects like `env.KV`, `env.HYPERDRIVE`, and `DurableObjectState` directly. Shipyard borrows the declarative-binding idea by defining six abstract capability ports in `edge-services/shared/` grounded in **WinterCG Web Standards**, injecting environment-specific adapters at build or startup time:

| Abstract Port | Business Code Call Pattern | Local / All-in-One Vhost Adapter | All-in-K8s / Self-Hosted Edge Adapter | Cloudflare Managed Edge Adapter |
| :--- | :--- | :--- | :--- | :--- |
| **HTTP Entrypoint** | Standard `(req: Request, env: EdgeEnv) => Promise<Response>` | Node 24 Fetch Adapter / local open-source `workerd` | `workerd` container or Node 24 Distroless Pod | Workers Module Syntax native export |
| **Crypto & Verification** | WebCrypto `crypto.subtle` (offline JWKS verification) | Node 24 / `workerd` native WebCrypto | Native WebCrypto (zero extra CGo/OpenSSL bindings) | Workers native WebCrypto |
| **`KVPort` (cache/config)** | `env.cache.get/put(key, ttl)` | In-process LRU Memory / local SQLite | Valkey / Redis or node-local SQLite | Cloudflare KV / Cache API |
| **`DBPort` (read-only/controlled DB)** | `env.db.connectionString` | Direct local PostgreSQL Unix Socket / TCP | In-cluster PgBouncer / Service DNS | Cloudflare Hyperdrive |
| **`BlobPort` (static & bundles)** | `env.blob.get/head(key)` | Local filesystem directory | MinIO / S3-compatible object storage / static volume | Cloudflare R2 / Pages Assets |
| **`ActorPort` (stateful unit)** | Single-key serialized state machine + SQLite semantics | Local SQLite single-instance process | K8s StatefulSet / PG `pgmq` + Advisory Lock | Cloudflare Durable Objects (SQLite) |

---

## 2. `Fluxgate` (Rust / Pingora) Evolution Roadmap: Cloud-Neutral Lightweight Extensible API Gateway

Rather than making self-hosted nodes rely on memory-heavy Go GC reverse proxies or bulky traditional API gateway clusters, Shipyard evolves [`shipyard-platform/fluxgate`](https://github.com/shipyard-platform/fluxgate) (~`5.4 MiB` cold start, native Caddyfile-compatible declarative DSL, lock-free `ArcSwap` hot reload, zeroized Vault KV v2 sync, pure-Rust ACME DNS-01 cert issuance, ordered multi-tier fallback chains, and UTC `daily_budget` quota control) into the **unified lightweight extensible API Gateway** spanning all five deployment topologies.

### 2.1 Gateway Responsibility Convergence: "Same Contract, Dual Engines" for Managed and Self-Hosted Edges

* **Self-hosted and hybrid base (sole gateway on All-in-One Vhost / K8s / `1C1G` self-hosted edge nodes)**: `Fluxgate` directly handles **TLS termination + API Gateway policy governance + local `h2c over UDS` (Unix Domain Socket) edge-service mounting** in one process, eliminating multi-layer proxy nesting overhead.
* **Managed CF ingress (optional external acceleration)**: When Cloudflare is enabled, `edge-services/gateways/` (`frontend-router` / `edge-gateway`) enforces the isomorphic boundary contract and falls back/origins to `Fluxgate` on quota exhaustion or upstream errors.

### 2.2 `Fluxgate` Extensible Plugin Pipeline Plan (Based on Pingora `ProxyHttp` Phase Hooks)

While keeping core resident memory `<15 MiB` with zero GC pauses, expand API Gateway governance in four phases via compile-time Rust trait modules (and optionally restricted Wasm filters later):

| Phase | Plugin / Filter Module | Declarative `Fluxgatefile` Capability | Architectural Problem Solved |
| :--- | :--- | :--- | :--- |
| **Ready (`v0.2.x`)** | `tls_acme` + `vault` + `hybrid_tier` + `canary` | ACME DNS-01 + Vault CAS multi-node cert sharing, multi-tier ordered fallback chain, UTC `daily_budget`, header/cookie canary routing, `h2c` over UDS | `1C1G` edge nodes handle TLS ingress and CF / Cloud Run / self-hosted multi-tier elastic routing with zero OOM |
| **G1 · Boundary & Auth** | `surface_guard` + `oidc_jwks` | Declaratively block external access to `/v1/internal/*` and `/v1/introspect`; Rust-native offline-cached `/.well-known/jwks.json` verification of Layer 2 `BearerOIDC` | Pushes three-layer surface isolation and auth down to the gateway, rejecting unauthorized requests in microseconds without burning backend/edge compute |
| **G2 · Tenant Rate Limit & Envelope** | `rate_limit` + `error_envelope` | Lock-free token-bucket rate limiting by IP / `tenant_id` / route prefix; automatically wrap gateway `401/403/429/502/503/504` responses in the Core API v1 **unified JSON error envelope** | Isolates multi-tenant "noisy neighbors" and prevents default HTML/plaintext gateway errors from breaking client and Agent parsers |
| **G3 · End-to-End Telemetry** | `otel_trace` (controlled sampling) | Generate/propagate `X-Request-Id` and W3C `traceparent` / `baggage`, exporting OTLP via a bounded async queue (supports `OTEL_SDK_DISABLED` bypass) | Completes first-hop distributed tracing from north-south ingress gateway to `accounts`, `billing-service`, and product control planes |
| **G4 · Native Contract Gateway** | `openapi_mcp_bridge` | Loads `core-v1-tools.gen.json` produced by `cmd/corev1gen` directly: on ultra-small nodes, `Fluxgate` natively translates `POST /mcp` (`tools/list`, `tools/call`) into `/v1/*` requests without running Node/`workerd` | Turns `core-v1-tools.gen.json` into a true cross-engine contract: TS `mcp-facade` runs on managed edges, while constrained self-hosted nodes mount over UDS or use native `Fluxgate` translation |

---

## 3. Five-Topology Elastic Deployment Matrix

The exact same `core-services/` + `edge-services/` artifacts switch declaratively via GitOps `RuntimeSelection`, `EdgeRoutingConfig`, and Shipyard `Voyage` Profiles with zero business-code changes:

| Target Topology | `Voyage` Profile | `core-services/` Runtime | `edge-services/` Runtime | Gateway & Traffic Routing | Best Fit & Core Elastic Benefit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **0. Local Dev** | `Workshop` | Local Go process / Compose + local PG | Local `node` / `workerd` hot-reload process | Direct or local `Fluxgate` | **Offline dev with zero cloud accounts**; single command runs Web, Core API v1, and `mcp-facade` together. |
| **1. All-in-One Vhost** | `Dock` | Single VPS (Docker Compose / systemd) running Go services + PG | **Co-located lightweight** `edge-services` (mounted behind `Fluxgate` via **`h2c` over UDS**, or a lightweight single process) | **Single-process `Fluxgate`** (ACME TLS + API Gateway + local UDS routing; no outer Caddy/Nginx needed) | **Ultra-low-cost single-host closure** (`1C1G`/`2C4G` VPS runs complete SaaS + static docs + MCP with zero OOM), fully removing external CDN lock-in. |
| **2. All-in-K8s** | `Fleet` | K3s/K8s Deployment + PG primary (or managed PG) | **In-cluster K8s Deployment** (`workerd` / Node 24 Distroless Pod, HPA-scalable) | K8s Gateway API / Traefik + **`Fluxgate` API Gateway layer** + Flagger Canary | **Pure cloud-neutral standard container delivery**; fits private deployments, air-gapped intranets, or portable managed K8s migrations. |
| **3. All-in-Distributed (Self-Hosted Edge)** | `Fleet + Self-Edge` | Central primary-AZ K3s/VPS (strict PG single writer) | **Multi-region self-hosted lightweight edge VPSes** (regional nodes running `Fluxgate` + local UDS `edge-services`) | GeoDNS / Anycast → regional **`Fluxgate`** (Vault CAS shared certs, local static cache, JWKS verification, MCP aggregation; writes traverse encrypted channel back to center) | **Self-hosted global edge network**; keeps equivalent edge offloading with `<50 MiB` gateway memory per node without relying on third-party serverless CDNs. |
| **4. `core` + `edge` Hybrid Elastic Scheduling** | `Horizon` | Self-hosted VPS/K3s (sole primary writer) + Cloud Run on-demand canary/burst read-only offload | **Cloudflare Workers/Pages + self-hosted `Fluxgate` edge nodes active-active** (VPS retains cold/warm fallback) | `EdgeRoutingConfig` + **`Fluxgate` ordered multi-tier fallback chain** (`5s` ArcSwap hot reload, UTC `daily_budget` enforcement, auto-failover restricted to safe methods) | **Recommended high-elasticity production mode**: leverages low-cost global edge compute normally, falls back seamlessly to self-hosted nodes in milliseconds on quota exhaustion or edge jitter, and **never creates dual writes**. |

> **Cross-Topology Invariant (Single-Writer & Safe Failover)**: Regardless of distributed or hybrid topology, all write paths covering entitlement grants/revocations, tenant switching, order posting, and membership changes are always pinned to the sole current writer (`single_writer: true`). Automatic failover in `Fluxgate` and `edge-gateway` applies only to safe read-only methods (`GET`, `HEAD`, `OPTIONS`, and `:check` explicitly marked stateless and side-effect-free).

---

## 4. Core API v1 Dual Exposure Contract: `REST/RPC + MCP/Tool Schema`

To avoid hand-writing and maintaining two parallel interface definitions across multiple Go services and edge nodes, Shipyard treats `shipyard-kit/accounts/api/openapi/core-v1.yaml` (OpenAPI 3.1.0, 4 groups, 16 endpoints) as the **single contract source of truth**, automatically projecting agent-facing MCP Tool Schemas from it.

### 4.1 OpenAPI `x-mcp` Extension Specification

Every HTTP Operation in `core-v1.yaml` explicitly declares `x-mcp` metadata (missing or over-privileged declarations are rejected at compile time by the generator):

```yaml
x-mcp:
  expose: true                        # Whether to export into sdk/mcp/core-v1-tools.gen.json
  tool: core_check_tenant_entitlement # Stable global tool name (snake_case, core_ prefix prevents collisions)
  layer: client                       # Only layer: client (Layer 2 /v1/*) may be exposed
  mode: readonly                      # readonly | write_confirm
  annotations:                        # Aligned with MCP spec ToolAnnotations
    readOnlyHint: true
    destructiveHint: false
    idempotentHint: true
    openWorldHint: false
```

### 4.2 Exposure and Block Matrix for All 16 Core API v1 Endpoints

The initial release strictly enforces the boundary of "exposing only Layer 2 side-effect-free read-only queries and admission checks, completely blocking Layer 1 Cookie BFF, credential re-issuance, and Layer 3 single-writer endpoints", exposing **9 standard MCP Tools** and explicitly blocking **7 sensitive/internal endpoints**:

| Group | `operationId` | HTTP Path | `x-mcp.expose` | MCP Tool Name / Architectural Block Reason |
| :--- | :--- | :--- | :---: | :--- |
| **Identity & Tenant** | `getJWKS` | `GET /.well-known/jwks.json` | `false` | Low-level public key discovery endpoint used by gateways and `mcp-facade` for offline verification; not a business tool |
| | `getPrincipal` | `GET /v1/principal` | **`true`** | `core_get_principal` (read-only: resolves principal, active tenant, roles, and scopes bound to the current token) |
| | `listTenants` | `GET /v1/tenants` | **`true`** | `core_list_tenants` (read-only: cursor-paginated list of tenants accessible to the current principal) |
| | `switchTenant` | `POST /v1/tenants/{id}/switch` | `false` | **Blocked**: Involves session/token re-issuance; agents must not switch credential scopes autonomously |
| | `listTenantMembers` | `GET /v1/tenants/{id}/members` | **`true`** | `core_list_tenant_members` (read-only: cursor-paginated members and roles for the specified tenant) |
| | `introspectToken` | `POST /v1/introspect` | `false` | **Blocked**: Layer 3 Internal S2S token introspection endpoint |
| **Catalog** | `listCatalogProducts` | `GET /v1/catalog/products` | **`true`** | `core_list_catalog_products` (read-only: pure product capability catalog; must never contain prices or channel SKUs) |
| | `getCatalogProduct` | `GET /v1/catalog/products/{product_id}` | **`true`** | `core_get_catalog_product` (read-only: queries capability set, dependency graph, and compatibility range of a single product) |
| | `listCatalogCapabilities` | `GET /v1/catalog/capabilities` | **`true`** | `core_list_catalog_capabilities` (read-only: queries the platform registry of atomic capabilities) |
| **Provisioning & Entitlements** | `getTenantEntitlements` | `GET /v1/tenants/{tid}/entitlements` | **`true`** | `core_get_tenant_entitlements` (read-only: queries tenant product provisioning state, allowed actions, and quotas) |
| | `checkTenantEntitlement` | `POST /v1/tenants/{tid}/entitlements:check` | **`true`** | `core_check_tenant_entitlement` (**side-effect-free admission check**: although `POST`, the spec guarantees no state mutation and no billing side effect) |
| | `grantEntitlement` | `POST /v1/internal/entitlements/grants` | `false` | **Blocked**: Layer 3 single-writer entitlement grant endpoint |
| | `revokeEntitlement` | `POST /v1/internal/entitlements/revocations` | `false` | **Blocked**: Layer 3 single-writer entitlement revocation endpoint |
| **Usage & Audit** | `ingestUsageEvents` | `POST /v1/internal/usage/events` | `false` | **Blocked**: Layer 3 internal metering event batch ingestion |
| | `recordAuditEvent` | `POST /v1/internal/audit/events` | `false` | **Blocked**: Layer 3 internal audit event write |
| | `listTenantAuditEvents` | `GET /v1/tenants/{tid}/audit-events` | **`true`** | `core_list_tenant_audit_events` (read-only: cursor-paginated search of tenant-scoped redacted audit events) |

> **Product and Ecosystem Extension Toolsets (outside Core API v1 kernel, composed via plugin manifests)**:
> - **Static knowledge & content (`content-service` / `knowledge`)**: `docs_search`, `docs_read` (reads static index or object storage directly);
> - **Multi-platform software distribution (`distribution`)**: `distribution_get_latest`, `distribution_get_install_cmd`;
> - **Read-only observability & DBA diagnostics (`postgresql` / `opencost` / `observability`)**: reuses `dba_ro` read-only diagnostic and cost-query tools;
> - **Application tasks & connectivity (`task-session-orchestrator` / `xconnect-controller`)**: prioritize status queries and connectivity diagnostics; any mutating action must require `write_confirm` human confirmation and an `Idempotency-Key`.

### 4.3 `cmd/corev1gen` Zero-Dependency Generator Extension and Red-Line Gates

Alongside the existing Go (`pkg/corev1types/types.gen.go`) and TypeScript (`sdk/typescript/core-v1.gen.ts`) outputs of `shipyard-kit/accounts/cmd/corev1gen`, add `-mcp-out sdk/mcp/core-v1-tools.gen.json` (wired into the `--check` CI gate):

1. **Deterministic dual-view manifest**:
   * `tools[]`: Standard MCP `tools/list` response structure (`name`, `description`, `inputSchema`, `annotations`), automatically expanding `#/components/parameters/*` and `#/components/schemas/*` into self-contained JSON Schemas;
   * `httpBindings`: `{ operationId, method, pathTemplate, pathParams[], queryParams[], hasBody }` declaration per tool, enabling both `mcp-facade` and `Fluxgate` to forward purely via config with **zero hardcoded routes**.
2. **Compile-time fail-closed red-line validation**:
   * Reject generation with an error if any path matching `/v1/internal/*`, `/.well-known/*`, `/v1/introspect`, or `/switch` sets `x-mcp.expose: true`;
   * Reject with an error if `x-mcp.expose: true` lacks a `BearerOIDC` security requirement, or if its schema contains core-forbidden fields such as `stripe_price_id` or `apple_product_id`;
   * Require every Operation in `core-v1.yaml` to contain an explicit `x-mcp` block so newly added endpoints can never silently bypass review.

### 4.4 `edge-services/workers/mcp-facade` Portable Three-Target Skeleton

A stateless MCP Streamable HTTP (`POST /mcp`) thin adapter implemented 100% with Web Standards:

```text
edge-services/
├── shared/
│   └── core-v1-mcp/                  # References sdk/mcp/core-v1-tools.gen.json and unified error envelope types
└── workers/
    └── mcp-facade/
        ├── package.json              # Zero hard vendor runtime dependencies
        ├── tsconfig.json
        ├── wrangler.jsonc            # [Target 1] Cloudflare Workers deployment config
        ├── workerd.capnp             # [Target 2] Self-hosted edge node / local open-source workerd config
        ├── Dockerfile                # [Target 3] All-in-One Vhost / K8s / Cloud Run (Node 24 Distroless)
        ├── src/
        │   ├── app.ts                # Web Standard core: createMcpFacadeHandler(manifests[]) -> fetch(req, env)
        │   ├── mcp-protocol.ts       # JSON-RPC 2.0: initialize / ping / tools/list / tools/call
        │   ├── auth-jwks.ts          # Offline JWKS verification via WebCrypto crypto.subtle + ETag/TTL cache
        │   ├── proxy-executor.ts     # Builds upstream /v1/* requests from httpBindings, forwards Bearer + W3C TraceContext
        │   ├── guardrails.ts         # Hard-blocks /v1/internal/*, validates params, enforces timeouts, maps unified error envelope
        │   ├── rigging.ts            # EdgeEnv port definitions (CORE_API_ORIGIN, JWKS_URL, optional KVPort cache)
        │   └── entries/
        │       ├── cloudflare.ts     # CF Worker thin entrypoint
        │       └── node.ts           # Node 24 thin entrypoint (supports both TCP port and Unix Domain Socket mount behind Fluxgate)
        └── test/
            └── mcp-facade.test.ts    # Covers 401 reject, tools/list, tools/call passthrough, Layer 3 block, Trace propagation
```

* **Zero privileged credentials at the edge (Zero S2S Secret at Edge)**: `mcp-facade` holds no `ServiceToken` or database credentials; it enforces caller `Authorization: Bearer <OIDC_JWT>` and forwards it verbatim to `CORE_API_ORIGIN`, ensuring backend tenant auth and PostgreSQL RLS apply 100% to the real principal.
* **End-to-end trace stitching**: Automatically extracts or generates `X-Request-Id` and W3C `traceparent` / `baggage` and forwards them to backend services, integrating seamlessly with the platform OpenTelemetry trace topology.

---

## 5. Next-Release Phased Implementation Roadmap and Cross-Repo TODO List

> **Default Engineering Decision Baseline**:
> - **D1 (initial `mcp-facade` repo placement)**: Default to `shipyard-kit/accounts/edge-services/workers/mcp-facade/`, referencing `sdk/mcp/core-v1-tools.gen.json` in the same repo so the SaaS kernel template works out of the box and CI `corev1gen --check` has zero cross-repo version drift; extract a standalone `edge-shared` package only after multi-repo sharing matures.
> - **D2 (initial MCP tool scope)**: Lock to the **9 Core API v1 Layer 2 read-only / side-effect-free tools** listed above (including `POST /v1/tenants/{tid}/entitlements:check`).

### Phase 1 · Core API v1 `x-mcp` Contract Source of Truth and Generator Gates (Owner: `shipyard-kit/accounts`)

- [x] **P1.1 Add `x-mcp` annotations to all 16 `core-v1.yaml` endpoints** (merged in [`accounts#432`](https://github.com/shipyard-kit/accounts/pull/432), `1ac0ec8`): marked the 9 Layer 2 read-only/check operations with `expose: true` and `ToolAnnotations`, and explicitly marked the 7 key-discovery/token-reissue/Layer 3 operations with `expose: false` and a `reason`.
- [x] **P1.2 Extend `cmd/corev1gen` to emit `sdk/mcp/core-v1-tools.gen.json`** (merged in [`accounts#432`](https://github.com/shipyard-kit/accounts/pull/432), `1ac0ec8`): added `cmd/corev1gen/mcp.go` and `-mcp-out` defaulting to `sdk/mcp/core-v1-tools.gen.json` (482 lines, `schemaVersion: "1.0.0"`), supporting `$ref` expansion and deterministically sorted `tools[]` / `httpBindings`, integrated into `corev1gen --check`.
- [x] **P1.3 Compile-time security gate unit tests** (merged in [`accounts#432`](https://github.com/shipyard-kit/accounts/pull/432), `1ac0ec8`): added 11 negative gate assertions in `cmd/corev1gen/main_test.go` (covering unauthorized exposure of `/v1/internal/*` and `*/switch`, missing `x-mcp`, missing `BearerOIDC`, forbidden commercial fields, and field conflicts); CI 9/9 green.

### Phase 2 · Cloud-Neutral `edge-services` Runtime Ports and Three-Target `mcp-facade` (Owner: `shipyard-kit/accounts` & `shipyard-kit/portal`)

- [x] **P2.1 Deliver `edge-services/workers/mcp-facade` core and three thin entrypoints** (merged in [`accounts#433`](https://github.com/shipyard-kit/accounts/pull/433), `99fe828`): vendor-free Web Standards `src/` core (16 files, zero `cloudflare:*` imports, zero runtime npm deps, zero resident S2S credentials, importing `sdk/mcp/core-v1-tools.gen.json` directly), complete with Cloudflare Workers (`cloudflare.ts` + `wrangler.jsonc`), Node 24 TCP / Fluxgate Unix Domain Socket + `Dockerfile` (env vars `CORE_API_BASE_URL` / `UNIX_SOCKET`), and `workerd.capnp`.
- [x] **P2.2 Add cross-runtime automated tests** (merged in [`accounts#433`](https://github.com/shipyard-kit/accounts/pull/433), `99fe828`): Node `v24.20.0` native `node:test` + `node:assert/strict` (`7/7` passing), covering `/healthz`, unauthorized/expired/bad-sig `401` envelopes, `initialize`/`ping`/`tools/list` (exact 9 tools), ES256 key rotation with `KVPort` ETag caching, `tools/call` GET/POST with Bearer + TraceContext propagation, `/v1/internal/*` and `/switch` hard blocks (`403`), and live `node.ts` TCP/UDS startup; CI all green.
- [x] **P2.3 Wire into weekly surface inventory and drift auditing (`shipyard-kit/portal` & `shipyard-kit/.github`)** (scanner and unit tests merged in [`portal#689`](https://github.com/shipyard-kit/portal/pull/689), `1415b1a4`): extended `scripts/discover-surface-inventory.mjs` to scan `core-v1-tools.gen.json` and `mcp-facade` entrypoints, adding `mcp_layer_violation`, `mcp_openapi_drift`, and `mcp_forbidden_field` drift checks (`16/16` unit tests green, 0 drift measured against `accounts` `99fe828`, CI `31/31` passing).
- [ ] **P2.4 Extend read-only manifests for static content and distribution (`content-service` & `distribution`)**: provide `docs_search`/`docs_read` and `distribution_get_latest` tool packs following the same `*-tools.gen.json` spec for profile-based composition inside `mcp-facade`.

### Phase 3 · `Fluxgate` Lightweight Extensible API Gateway Evolution (Owner: `shipyard-platform/fluxgate`)

- [x] **P3.1 Ship `G1` boundary guard and offline JWKS auth modules (`surface_guard` + `oidc_jwks`)** (merged in [`fluxgate#28`](https://github.com/shipyard-platform/fluxgate/pull/28), `c963687`): declarative `Fluxgatefile` interception of `/v1/internal/*` and `/v1/introspect` (`403` unified envelope) and `ArcSwap`-cached offline JWKS RS256/ES256 verification (`401` unified envelope, `Zeroizing` zero-log), `cargo test` `70/70` + dual-arch CI green.
- [x] **P3.2 Ship `G2` lock-free tenant rate limiting and unified error envelope (`rate_limit` + `error_envelope`)** (merged in [`fluxgate#29`](https://github.com/shipyard-platform/fluxgate/pull/29), `676f8d7`): sharded fixed-point token bucket (bounded cardinality via `max_entries`, keyed on verified `VerifiedClaims`, `429` + `Retry-After`) and unified Core API v1 JSON error envelope rewriting (passing through valid JSON), zero new Cargo dependencies.
- [x] **P3.3 Ship `G3` controlled OTLP tracing (`otel_trace`)** (merged in [`fluxgate#29`](https://github.com/shipyard-platform/fluxgate/pull/29), `676f8d7`): declarative `otel_trace` supporting `sample_ratio`/`exclude_prefix`/`OTEL_SDK_DISABLED=true`, enabling bounded `BatchSpanProcessor` (`2048`/`512`/`5s`) behind the `apm` Cargo feature, while always guaranteeing first-hop W3C `traceparent`/`baggage`/`X-Request-Id` propagation (`82/82` default + `83/83` `--features apm` + dual-arch CI green).
- [ ] **P3.4 Explore `G4` native OpenAPI-MCP contract translation module (`openapi_mcp_bridge`)**: load `core-v1-tools.gen.json` directly in `Fluxgate` for zero-external-runtime `POST /mcp` → `/v1/*` translation serving ultra-constrained `1C1G` nodes.

### Phase 4 · Five-Topology One-Click Assembly and Failover Drills (Owner: `shipyard-platform/gitops` & `playbooks` & `shipyard-kit/.github`)

- [x] **P4.1 `Dock` (All-in-One Vhost) single-host template acceptance** (merged in [`shipyard-kit/.github#88`](https://github.com/shipyard-kit/.github/pull/88), `3060e71`): `templates/dock-all-in-one-vhost/` delivers PG18 + `accounts` + UDS-mounted `mcp-facade` (HTTP/1.1 `unix//run/shipyard-edge/mcp-facade.sock`) + single-ingress `Fluxgate` Compose and `systemd/` units; offline validation and `fluxgate validate --strict-gitops --offline` all pass.
- [ ] **P4.2 `Fleet` (All-in-K8s) containerized edge orchestration**: optional secretless `mcpFacade` `/mcp` probe template has been added to `shipyard-kit/.github` `templates/flagger/six-chain-canary-checks.yaml`; Helm / GitOps manifest integration and live drill for `mcp-facade` remain to be completed.
- [ ] **P4.3 `Fleet + Self-Edge` (self-hosted distributed edge nodes) drill**: verify local static caching, offline JWKS verification, and MCP read aggregation on regional edge VPSes using `Fluxgate` + Vault CAS shared certs + local UDS `edge-services`, confirming writes strictly origin back to the central single writer.
- [ ] **P4.4 `Horizon` (Core + Edge hybrid elastic scheduling) active-active drill**: verify zero-dual-write seamless failover across Cloudflare / self-hosted edge / core cluster using `RuntimeSelection`, `EdgeRoutingConfig`, and `Fluxgate` ordered multi-tier fallback chains (including UTC `daily_budget` quota-threshold simulation and injected upstream faults).

---

## 6. AI Agent Engineering Loop and Offline Static Gates

For multi-agent collaboration and solo high-leverage delivery, Shipyard consolidates orchestration, memory, live UI verification, and safety gates into a minimal reusable loop:

| Layer | Component / Mechanism | Responsibility & Guardrails |
| --- | --- | --- |
| **Plugin runtime core** | `DSH` (Cordis plugins) | Hosts tool integrations, workspace context, and lifecycle hooks as composable plugins rather than hardcoding product logic into the core. |
| **Cross-agent delegation** | `dsh-a2a-bridge` (A2A RPC, read-only default) | Handles live turn-level delegation and peer review; defaults to `sandbox: "read-only"` unless writes are explicitly approved and binds loopback `127.0.0.1` by default. |
| **Shared task board & memory** | `QMD` | Stores durable cross-agent task ownership (`task_claim`/`task_handoff`/`task_note`) and long-term memory outside single-conversation context. |
| **Live authenticated UI checks** | `cua-driver` | Prefers native desktop `cua-driver` to preserve real logged-in browser state over headless browser subagents; states the exact verification boundary honestly when no live session is available and corroborates via authorized server telemetry. |
| **3-tier offline static CLI gates** | Dependency / security / contract scanners + isolated backup drills | Runs dependency reachability, security policy checks (e.g., `opengrep`, `check_sql_migration_safety.py`, `fluxgate validate --strict-gitops --offline`), and same-version DB backup restore + allow/deny permission matrix verification before cutovers, avoiding heavy always-on scanning clusters. |

---

## Related Documents

- [Cloud-Neutral SaaS Platform Architecture and Evolution Whitepaper (`v2026.12.25` Baseline)](cloud-neutral-saas-architecture-whitepaper.md)
- [Full Route, SSR, and Backend API Dynamic Inventory](../reference/core-api-v1-surface-inventory.md)
- [XConnect Self-Hosted and Cloudflare Hybrid Routing Whitepaper](xconnect-vps-cloudflare-hybrid-whitepaper.md)
- [Feature Environments, Full-Chain Traffic Lanes, and Progressive Delivery for Lightweight Full-Stack Systems](feature-environments-traffic-lanes-k3s-whitepaper.md)
