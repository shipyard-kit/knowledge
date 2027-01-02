---
title: Console Frontend Router and Edge Gateway Target Architecture and Implementation Plan
description: Converge static assets, SSR pages, and API boundaries for console.svc.plus into an independently deployable and verifiable Cloudflare Edge routing architecture.
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Console Frontend Router and Edge Gateway Target Architecture and Implementation Plan

> Status: **Target architecture draft, pending implementation**
>
> Applicable environments: SIT, UAT, PROD (domains, Worker names, and upstreams are rendered per environment by GitOps)
> Factual baseline: [UAT Serverless Runtime Topology, Routing Contract, and End-to-End Verification Guide](serverless-uat-runtime-topology-and-verification.md)

## 1. Decision Summary

Introduce an independent, deployable `frontend-router` Cloudflare Worker as the single frontend entry point for `console.svc.plus`, while retaining `edge-gateway` as the API entry point for `accounts.svc.plus`.

The two components must not be merged:

| Component | Repository | Entry Point | Owns Only | Does Not Own |
| --- | --- | --- | --- | --- |
| Frontend Router | `ai-workspace-services/frontend-router` (to be created) | `console.svc.plus/*` | Static/dynamic split, SSR dispatch, same-origin API proxying | JWT business auth, Cloud Run service classification, database access |
| Edge Gateway | `ai-workspace-services/edge-gateway` (existing) | `accounts.svc.plus/api/*` | API auth, CORS, service classification, Cloud Run failover | Pages static assets, Next.js pages, SSR dispatch |

This converges the frontend dispatch—currently achieved implicitly by `Pages Custom Domain + multiple overlapping Worker routes`—into a single explicit, testable entry point. `frontend-ssr-public`'s current `/*` route will no longer act as a routing-precedence catch-all.

## 2. Target Traffic Topology

```mermaid
flowchart TD
    Browser["Browser"] --> Console["console.svc.plus"]
    Console --> CF["Cloudflare Edge"]
    CF --> FR["frontend-router"]

    FR -->|"/_next/*, /static/*, /assets/*, favicon, etc."| Pages["Cloudflare Pages\nStatic Artifact Origin"]
    FR -->|"/login*, /register*, /email-verification*, /logout*"| SSRAuth["SSR auth"]
    FR -->|"/blogs*, /docs*, /download*"| SSRContent["SSR content"]
    FR -->|"/panel*, /dashboard*"| SSRConsole["SSR console"]
    FR -->|"/ai-workspace*, /cloud_iac*, /editor*, /support*, /xworkmate*"| SSRWorkspace["SSR workspace"]
    FR -->|"Other UI pages"| SSRPublic["SSR public"]

    FR -->|"/api/*: same-origin reverse proxy"| Accounts["accounts.svc.plus/api/*"]
    Accounts --> GAuth["GW auth\n/api/auth/*, /api/v1/auth/*"]
    Accounts --> GAdmin["GW admin\n/api/admin/*"]
    Accounts --> GCore["GW core\nRemaining /api/*"]
    GAuth --> CloudRun["Cloud Run"]
    GAdmin --> CloudRun
    GCore --> CloudRun
```

When `frontend-router` proxies API traffic, it must hit the public `accounts` gateway entry point rather than invoking `GW-core` directly. That keeps Cloudflare route precedence for `/api/auth/*` and `/api/admin/*` governed by the single `edge-gateway` contract, avoiding duplicated API boundary logic in the frontend router.

## 3. Frontend Routing Contract

### 3.1 Router Decision Order

The following order is a strict contract; the first match wins:

| Priority | Request Pattern | Action | Target |
| ---: | --- | --- | --- |
| 1 | `/_next/*`, `/static/*`, `/assets/*`, `/favicon.ico`, `/robots.txt`, `/sitemap.xml`, static media extensions | Preserve method, cache headers, and Range; bypass SSR | Pages artifact origin |
| 2 | `/api/*` | Preserve method, query parameters, `Set-Cookie`, and tracing headers; same-origin proxy | `https://accounts.<env-domain>/api/*` |
| 3 | `/login*`, `/register*`, `/email-verification*`, `/logout*` | Service Binding dispatch | `frontend-ssr-auth-<env>` |
| 4 | `/blogs*`, `/docs*`, `/download*` | Service Binding dispatch | `frontend-ssr-content-<env>` |
| 5 | `/panel*`, `/dashboard*` | Service Binding dispatch | `frontend-ssr-console-<env>` |
| 6 | `/ai-workspace*`, `/cloud_iac*`, `/editor*`, `/support*`, `/xworkmate*` | Service Binding dispatch | `frontend-ssr-workspace-<env>` |
| 7 | Remaining UI pages | Service Binding dispatch | `frontend-ssr-public-<env>` |

`/api/*` must be handled before all SSR fallbacks. Portal currently contains a number of `src/app/api/**/route.ts` BFF handlers; prior to target implementation, each one must be migrated, retained, or deprecated so that no API path is claimed as finally owned by both Portal BFF and Edge Gateway.

### 3.2 Pages and Custom Domains

In the target state, `frontend-router` owns the Cloudflare Worker Custom Domain for `console.<env-domain>`; Pages becomes a static artifact origin rather than the domain owner. The router reads the Pages project origin from environment configuration, for example:

```text
PAGES_ORIGIN=https://ai-workspace-portal-uat.pages.dev
```

The router forwards static requests to this origin while preserving Cloudflare cache semantics. Before cutover, verify that the Pages origin does not redirect back to the custom domain, which would cause a redirect loop.

### 3.3 Sessions and Cookies

Same-origin API proxying makes the browser treat responses as coming from `console.svc.plus`. Therefore, verify across both Accounts and Gateway that:

- Session cookie `Domain`, `Path`, `Secure`, `HttpOnly`, and `SameSite` follow a unified environment contract;
- Accessing `accounts.svc.plus` directly vs. proxying through `console.svc.plus/api/*` does not create two mutually unrecognized sessions;
- `Set-Cookie` headers are never merged, stripped, or cached by the Router or Gateway.

Once same-origin proxying is in place, routine Console API calls from the browser no longer require cross-origin CORS. Direct third-party access to `accounts.svc.plus` remains protected by Edge Gateway's Origin allowlist and credentials policy; `Access-Control-Allow-Origin: *` must never be combined with credentialed requests.

## 4. Edge Gateway Completions

The existing three Workers represent the right sharding; do not introduce `GW-4` or split Gateways per Cloud Run service:

| Gateway | Route | Upstream Responsibility | Required Contract Completion |
| --- | --- | --- | --- |
| `GW-auth` | `/api/auth/*`, `/api/v1/auth/*` | Accounts Cloud Run | GitOps routes must cover v1 paths already supported in code, or remove legacy v1 support in lockstep |
| `GW-admin` | `/api/admin/*` | Accounts Cloud Run | Define explicit admin JWT/RBAC failure responses and audit headers |
| `GW-core` | Remaining `/api/*` | Accounts, Content, Billing Cloud Run | Replace the implicit "unmatched defaults to Accounts" rule with an explicit service-route matrix |

Recommended GitOps service-classification shape below. Concrete business paths must only be populated after verifying each service's OpenAPI/route definitions—never guess from names:

```yaml
spec:
  serverless:
    edge_gateway:
      boundaries:
        - id: auth
          routes: [/api/auth/*, /api/v1/auth/*]
        - id: admin
          routes: [/api/admin/*]
        - id: core
          routes: [/api/*]
      service_routes:
        content: [/api/v1/blogs/*, /api/v1/docs/*, /api/v1/home/*, /api/v1/products/*, /api/v1/website/*]
        billing: [/api/billing/*, /api/v1/billing/*]
        accounts: [] # Final explicit list; keep only an audited fallback
```

## 5. GitOps and Deployment Boundaries

GitOps is the single declarative source of truth for names, domains, paths, Service Bindings, and upstreams; a workflow's `operation` input only selects deploy, migrate, or init actions and must not carry long-term topology semantics.

The current 9 edge boundaries must expand to 10: Pages × 1, Frontend Router × 1, SSR × 5, API Gateway × 3. Add the following logical fields so deployment scripts render them into Worker bindings and routes:

```yaml
spec:
  serverless:
    frontend_router:
      worker_name: frontend-router-uat
      host: console-cloudflare-uat.onwalk.net
      pages_origin: https://ai-workspace-portal-uat.pages.dev
      api_origin: https://accounts-cloudflare-uat.onwalk.net
      static_prefixes: [/_next/*, /static/*, /assets/*]
      bindings:
        auth: frontend-ssr-auth-uat
        content: frontend-ssr-content-uat
        console: frontend-ssr-console-uat
        workspace: frontend-ssr-workspace-uat
        public: frontend-ssr-public-uat
```

Existing SSR route suffixes will gradually move from public Cloudflare Worker routes into the Router's internal matching table, avoiding binding both `/*` and more specific paths on the same Console host. During migration, Pages and `frontend-router` must not compete for the same Custom Domain.

## 6. Phased Implementation Plan

### Phase 0: Contract and Inventory

1. Build a path ownership table for Portal's `src/app/api/**/route.ts`: `Edge Gateway`, `Portal BFF`, or `Delete/Migrate`.
2. Build the `service_routes` inventory from Accounts, Content, and Billing OpenAPI specs and actual route tables.
3. Update the GitOps schema, `validate_cloudflare_boundaries.py`, and cross-environment topology, upgrading validation from 9 to 10 boundaries.
4. Define the end-to-end header contract for cookie domain, CORS allowlist, `X-Request-ID`, `X-Forwarded-*`, and `X-Edge-*`.

**Exit criteria**: No unowned `/api/*` paths remain; every static, page, and API path has exactly one final owner.

### Phase 1: Create Frontend Router

1. Create `ai-workspace-services/frontend-router` using Cloudflare Workers + TypeScript + Wrangler.
2. Implement a pure Web API router with zero heavy runtime dependencies, matching in the exact order defined in Section 3.
3. Configure Service Bindings for the 5 SSR Workers; proxy static requests via `PAGES_ORIGIN` and API requests via `API_ORIGIN`.
4. Implement header sanitization, request ID pass-through, multi-value `Set-Cookie` preservation, `OPTIONS` handling, and static asset `Cache-Control` preservation.
5. Add table-driven unit tests and `wrangler dev` integration tests; workflows must call repo scripts only, with no inline scripts.

**Exit criteria**: Tests prove each path hits only its intended binding/origin, and `/api/auth/*` traverses the Accounts host to `GW-auth`.

### Phase 2: Converge Gateway Contracts

1. Add the GitOps-rendered service-route matrix and test coverage to `edge-gateway`.
2. Align auth deployment routes with `/api/v1/auth/*` support.
3. Replace credentialed CORS wildcard behavior with an exact Origin allowlist.
4. Add consistent `X-Edge-Boundary`, `X-Upstream-Route`, and request ID observability fields across all three Gateways.

**Exit criteria**: Content, Billing, and Accounts routing and failover are all verifiable via contract tests and UAT probes.

### Phase 3: UAT Canary and Domain Cutover

1. Deploy `frontend-router-uat` first to a temporary host (e.g., `console-router-uat.onwalk.net`) without touching the existing Console Custom Domain.
2. Use synthetic probes to verify static caching, the five SSR shards, login callbacks, same-origin `/api/*`, Cloud Run failover, and cookie continuity.
3. Inside a change window, switch the Custom Domain owner for `console-cloudflare-uat.onwalk.net` from Pages to Router; keep Pages strictly as a project origin.
4. Rollback strategy: restore the Pages Custom Domain and retain the previous Router Worker version; never roll back or reuse immutable snapshot tags.

**Exit criteria**: All public UAT probes pass with zero login loops, asset 404s, API CORS errors, or split cookies.

### Phase 4: Production Promotion

1. Follow the established Git event routing: PR → SIT, `main`/`release/*` → UAT, version tag → PROD.
2. Each environment uses isolated hosts, Pages origins, Gateway origins, Vault roles, and Worker binding names.
3. After release, run unified Readiness checks covering DNS, Custom Domain, Pages, 5 SSR Workers, 3 Gateways, Cloud Run, Supabase, and public CORS/API probes.

## 7. Acceptance Matrix

| Scenario | Expected Evidence |
| --- | --- |
| Static JS/CSS/images | 200; served from Pages; does not hit SSR; cache headers preserved |
| `/login` | 200; hits `SSR-auth` |
| `/blogs/example` | 200; hits `SSR-content` |
| `/panel` | Hits `SSR-console` when signed in; follows login redirect contract when signed out |
| `/ai-workspace` | 200; hits `SSR-workspace` |
| `/`, `/about`, `/products/*` | 200; hits `SSR-public` |
| `/api/auth/login` | Console Router same-origin proxy → Accounts host → `GW-auth` → Accounts Cloud Run |
| `/api/admin/*` | Console Router same-origin proxy → `GW-admin`; unauthorized requests yield auditable 401/403 |
| Content/Billing API | `GW-core` routes to the corresponding Cloud Run with accurate `X-Upstream-Route` |
| Cookie round-trip | Login, refresh, and logout behave consistently across expected scopes on Console and Accounts hosts |

## 8. Non-Goals

- Do not place Cloud Run business logic, Supabase credentials, or database access inside any Router.
- Do not add separate Gateway Workers for Accounts, Content, and Billing; service classification belongs to `GW-core`.
- Do not let the GitHub Actions `operation` input define Router paths or environment topology.
- Do not delete Pages, SSR Workers, or existing Gateways before cutover; every migration requires a verifiable UAT canary and rollback path.
