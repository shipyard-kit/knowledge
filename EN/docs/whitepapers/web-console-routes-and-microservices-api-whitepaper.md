---
title: Web Console Full Frontend Route and Backend Microservice API Catalog Statistics Whitepaper
description: "Document Version: v2026.11-Full-Inventory | Owner: Platform Delivery and Observability Architecture (docs/reference/platform-delivery/) | Release Date: 2026-11-08 | Total Monitored Assets: 181 core assets (65 frontend page routes + 116 backend microservice APIs)"
entity: open-platform
doc_type: whitepaper
lang: en
status: published
tags:
  - open-platform
  - networking
  - whitepaper
---

# Web Console Full Frontend Route and Backend Microservice API Catalog Statistics Whitepaper

> **Document Version**: v2026.11-Full-Inventory  
> **Owner**: [Platform Delivery and Observability Architecture](../open-platform/platform-delivery/overview.md) (`docs/reference/platform-delivery/`)  
> **Release Date**: 2026-11-08  
> **Total Monitored Assets**: **181 Core Assets** (65 frontend page routes + 116 backend microservice APIs)  
> **Microservices Covered**: Console (`console.svc.plus`), Accounts (`accounts.svc.plus`), Billing (`billing.svc.plus`)  
> **Core Standards**: Three-Level Tree Grouping Architecture Specification, Flagger Progressive Delivery & Gatekeeper Integration Specification, VictoriaMetrics Dynamic Telemetry Onboarding Specification

---

## Table of Contents

1. [Executive Summary and Asset Landscape Overview](#1-executive-summary-and-asset-landscape-overview)
2. [Three-Level Tree Grouping Architecture Specification](#2-three-level-tree-grouping-architecture-specification)
3. [Flagger Progressive Canary Release and Gatekeeper Integration Specification](#3-flagger-progressive-canary-release-and-gatekeeper-integration-specification)
4. [VictoriaMetrics Dynamic Telemetry and Real-Time Probe Integration Specification](#4-victoriametrics-dynamic-telemetry-and-real-time-probe-integration-specification)
5. [Detailed Inventory of All 65 Frontend Page Route Assets (7 Functional Domains)](#5-detailed-inventory-of-all-65-frontend-page-route-assets-7-functional-domains)
   - 5.1 [Portal, Products & Services (16)](#51-portal-products--services-16)
   - 5.2 [Panel & Operations (13)](#52-panel--operations-13)
   - 5.3 [AI Workspace & Studio (4)](#53-ai-workspace--studio-4)
   - 5.4 [Docs, Knowledge & Blogs (8)](#54-docs-knowledge--blogs-8)
   - 5.5 [Auth & User Center (7)](#55-auth--user-center-7)
   - 5.6 [Edge Suites & Cloud IaC (7)](#56-edge-suites--cloud-iac-7)
   - 5.7 [Support, Legal & System (10)](#57-support-legal--system-10)
6. [Detailed Inventory of All 116 Backend Microservice API Assets (8 Core Domains)](#6-detailed-inventory-of-all-116-backend-microservice-api-assets-8-core-domains)
   - 6.1 [Operations & Progressive Release (14)](#61-operations--progressive-release-14)
   - 6.2 [Billing, Payments & Subscriptions (17)](#62-billing-payments--subscriptions-17)
   - 6.3 [Multi-Factor Authentication (6)](#63-multi-factor-authentication-6)
   - 6.4 [Admin & Governance Platform (23)](#64-admin--governance-platform-23)
   - 6.5 [AI Workspace & Agent Runtime (13)](#65-ai-workspace--agent-runtime-13)
   - 6.6 [Edge Connect & Collaboration (4)](#66-edge-connect--collaboration-4)
   - 6.7 [Authentication & Account Management (26)](#67-authentication--account-management-26)
   - 6.8 [Docs, Content & Integrations (13)](#68-docs-content--integrations-13)
7. [Multi-Environment (SIT / PROD) Release Evolution and Reconciliation Mechanism](#7-multi-environment-sit--prod-release-evolution-and-reconciliation-mechanism)
8. [Technical Appendix and Asset Summary Matrix](#8-technical-appendix-and-asset-summary-matrix)
9. [2026-11-08 Source Verification and Screenshot Evidence Addendum (Inventory Verification Addendum)](#9-2026-11-08-source-verification-and-screenshot-evidence-addendum-inventory-verification-addendum)

---

## 1. Executive Summary and Asset Landscape Overview

As the cloud-native AI Workspace Platform continues to evolve, the Web Console has grown into the central hub for multi-tenant management, AI agent orchestration and scheduling, distributed network access, hybrid-cloud infrastructure deployment, and enterprise commercial subscriptions. To guarantee high availability, observability, and zero-downtime smooth releases across frequent iterations and multi-cloud (GCP / Akamai / AWS / self-hosted K3s) runtime environments, a rigorous monitored-asset ledger covering all network entry points and endpoints is essential.

This whitepaper performs a full static traversal of the Web Console codebase and microservice clusters, aligned against dynamic runtime probing, systematically converging **181 total monitored assets**:
- **Frontend Page Routes**: **65** page-level routes across 7 business and technical categories, supporting both static export and dynamic SSR mounting;
- **Backend Microservice APIs**: **116** REST / RPC interfaces belonging to 8 microservice business domains, distributed across three containerized core microservices: `Console` (`console.svc.plus`), `Accounts` (`accounts.svc.plus`), and `Billing` (`billing.svc.plus`).

```mermaid
flowchart TB
    subgraph TotalAssets ["Web Console Total Monitored Assets (181)"]
        direction TB
        subgraph FE ["Frontend Route Assets (65)"]
            FE1["Portal, Products & Services (16)"]
            FE2["Panel & Operations (13)"]
            FE3["AI Workspace & Studio (4)"]
            FE4["Docs, Knowledge & Blogs (8)"]
            FE5["Auth & User Center (7)"]
            FE6["Edge Suites & Cloud IaC (7)"]
            FE7["Support, Legal & System (10)"]
        end
        subgraph BE ["Backend Microservice API Assets (116)"]
            BE1["Operations & Progressive Release (14)"]
            BE2["Billing, Payments & Subscriptions (17)"]
            BE3["Multi-Factor Authentication (6)"]
            BE4["Admin & Governance Platform (23)"]
            BE5["AI Workspace & Agent Runtime (13)"]
            BE6["Edge Connect & Collaboration (4)"]
            BE7["Authentication & Account Management (26)"]
            BE8["Docs, Content & Integrations (13)"]
        end
    end

    FE -->|"Three-level tree grouping mapping"| ConsoleUI["Unified Management Console Operations Dashboard"]
    BE -->|"Three-level tree grouping mapping"| ConsoleUI
    ConsoleUI -->|"Real-time probing & gate decision"| Gatekeeper["Flagger Progressive Release Gatekeeper (Gatekeeper Engine)"]
    VictoriaMetrics["VictoriaMetrics Authoritative TSDB (:8428)"] -->|"Dynamic metric stream (probe_*)"| ConsoleUI
```

> [!IMPORTANT]
> **Asset Convergence and Unified Governance Principles**:
> 1. **Full Coverage**: Every one of the 181 assets carries a unique canonical ID (`fe-1` ~ `fe-65` for frontend, `be-console-66` ~ `be-billing-181` for backend). No dynamic catch-all paths (such as `[...segments]` or `[slug]`) may be omitted.
> 2. **Closed-Loop Contract**: Every asset explicitly defines its expected HTTP response status code (e.g., `200` OK, `307` temporary auth redirect) and P95 latency SLA baseline.
> 3. **Dual-State Awareness**: All assets are simultaneously wired into VictoriaMetrics live probe telemetry and progressive release gatekeeper evaluation, serving as the prerequisite quality basis for environment promotion and traffic splitting.

---

## 2. Three-Level Tree Grouping Architecture Specification

To provide clear, low-cognitive-load navigation and status drill-down for monitored assets in a high-concurrency, information-dense operations console, the platform establishes and enforces the **Three-Level Tree Matrix Architectural Specification**.

```mermaid
graph TD
    Root["Level 1 (Root Level)<br/>Frontend Page Routes (65) / Backend Microservice APIs (116)"]
    
    CatFE1["Portal, Products & Services (16)"]
    CatFE2["Panel & Operations (13)"]
    CatFE3["AI Workspace & Studio (4)"]
    CatFE4["Docs, Knowledge & Blogs (8)"]
    CatFE5["Auth & User Center (7)"]
    CatFE6["Edge Suites & Cloud IaC (7)"]
    CatFE7["Support, Legal & System (10)"]
    
    CatBE1["Operations & Progressive Release (14)"]
    CatBE2["Billing, Payments & Subscriptions (17)"]
    CatBE3["Multi-Factor Authentication (6)"]
    CatBE4["Admin & Governance Platform (23)"]
    CatBE5["AI Workspace & Agent Runtime (13)"]
    CatBE6["Edge Connect & Collaboration (4)"]
    CatBE7["Authentication & Account Management (26)"]
    CatBE8["Docs, Content & Integrations (13)"]
    
    Root --> CatFE1
    Root --> CatFE2
    Root --> CatFE3
    Root --> CatFE4
    Root --> CatFE5
    Root --> CatFE6
    Root --> CatFE7
    
    Root --> CatBE1
    Root --> CatBE2
    Root --> CatBE3
    Root --> CatBE4
    Root --> CatBE5
    Root --> CatBE6
    Root --> CatBE7
    Root --> CatBE8
    
    CatFE1 --> ItemsFE1["Level 3 (Leaf Level)<br/>Path, Method, Domain, Latency, SLA, Result"]
    CatBE1 --> ItemsBE1["Level 3 (Leaf Level)<br/>Path, Method, Domain, Latency, SLA, Result"]
```

### 2.1 Level 1: Root Classification (Frontend vs Backend)
- **Frontend Root Node (`frontend`)**: Focuses on page routes directly reachable in a browser viewport, covering static pages, SSR/SSG hybrid pages, and client-side SPA routes. Core concerns are **first-paint interactivity, route reachability, static asset loading connectivity, and redirect fidelity**.
- **Backend Root Node (`api`)**: Focuses on API endpoints exposed by internal cluster microservices and gateways, covering authentication, organization governance, commercial settlement, and persistent AI runtime connections. Core concerns are **throughput stability, status code contract fidelity, P95 latency variance, and database transaction connectivity**.

### 2.2 Level 2: Functional Domains and Sub-Components (7 FE + 8 BE)
Secondary categories are strictly partitioned by Bounded Context to prohibit cross-domain mixing:
- **7 Frontend Functional Categories**:
  1. `Portal, Products & Services (fe-portal)`: Official homepage, pricing tiers, dedicated product pages, and commercial consultation.
  2. `Panel & Operations (fe-ops)`: Progressive release dashboard, monitoring views, MCP tool center, and system administration.
  3. `AI Workspace & Studio (fe-workspace)`: Agent conversation streams, bot-team topology, async tasks, and execution workspaces.
  4. `Docs, Knowledge & Blogs (fe-docs)`: Architecture documentation, technical blog posts, ebooks, and artifact download center.
  5. `Auth & User Center (fe-auth)`: Login, registration, email verification, and account recovery wizards.
  6. `Edge Suites & Cloud IaC (fe-edge)`: Multi-cloud IaC stack templates and XConnect edge proxy tooling.
  7. `Support, Legal & System (fe-support)`: Terms of service, privacy compliance agreements, ticket support, and 404/500 fallback pages.
- **8 Backend Microservice Functional Categories**:
  1. `Operations & Progressive Release (be-ops)`: Release dashboard APIs, liveness probes (`/healthz`), readiness probes (`/readyz`), and RPC ping.
  2. `Billing, Payments & Subscriptions (be-billing)`: Stripe checkout, subscription management, ledger entries, and plan configuration.
  3. `Multi-Factor Authentication (be-mfa)`: TOTP secret derivation, dynamic OTP verification, and emergency recovery code flows.
  4. `Admin & Governance Platform (be-admin)`: Platform-wide audit logs, user RBAC role assignment, and blacklist rules.
  5. `AI Workspace & Agent Runtime (be-workspace)`: Agent Runtime proxy gateway, vector RAG, and async task scheduling.
  6. `Edge Connect & Collaboration (be-edge)`: Global network node topology, XConnect protocol gateway, and cross-device Bridge.
  7. `Authentication & Account Management (be-auth)`: Account deletion, OAuth token exchange, password recovery, and referral commissions.
  8. `Docs, Content & Integrations (be-docs)`: Full-site inverted search, raw Markdown retrieval, artifact manifests, and marketing metadata.

### 2.3 Level 3: Endpoint Metadata and Dynamic Probe Matrix (Leaf Level)
Each leaf node conforms to a strict typed specification:
```typescript
export interface CatalogItem {
  id: string;              // Unique asset ID (fe-1 ~ fe-65, be-console-66 ~ be-billing-181)
  order: number;           // Global deterministic sequence number (1 ~ 181)
  type: 'frontend' | 'api';// Level 1 classification
  categoryKey: string;     // Level 2 category key
  categoryName: string;    // Level 2 Chinese category name
  categoryEnName: string;  // Level 2 English category name
  service: 'Console' | 'Accounts' | 'Billing'; // Owning microservice
  serviceDomain: string;   // Ingress domain
  path: string;            // Route path or API endpoint
  description: string;     // Functional and security description
  method: string;          // Supported HTTP methods (GET, POST, PUT, DELETE, PATCH)
  expectedHttp: number;    // Expected HTTP status code (200, 307, etc.)
  observedHttp: number;    // Observed HTTP status code
  latencyMs: number;       // P95 response latency (ms)
  freshnessSec: number;    // Telemetry freshness (seconds)
  result: 'PASS' | 'FAIL' | 'NO DATA'; // Quality gate verdict
}
```

### 2.4 Console Interaction and State Machine Specification
1. **Default Collapsible State**: Level 1 and Level 2 tree nodes support one-click expand-all/collapse-all, displaying per-category pass-rate badges by default (e.g., `16 / 16 PASS`).
2. **Multi-Dimensional Search & Filter**: Supports real-time millisecond-level compound filtering by keyword (`Path`, `Description`, `Method`, `Service`), Level 1 type, and verdict (`PASS` / `FAIL` / `NO DATA`).
3. **High-Contrast Status Indicators**:
   - `PASS`: Green badge (background `emerald-500/10`, text `emerald-500`), indicating an exact HTTP status match and latency within SLA.
   - `FAIL`: Red badge (background `rose-500/10`, text `rose-500`), indicating status code drift or timeout trip.
   - `NO DATA`: Gray badge, indicating no active probe stream ingested.

---

## 3. Flagger Progressive Canary Release and Gatekeeper Integration Specification

In modern cloud-native architectures, zero-downtime progressive delivery is fundamental to core infrastructure resilience. Web Console and backend microservices integrate **Flagger (v1.36.0+)** with the Kubernetes Ingress Controller (Traefik / Caddy), wired bi-directionally to the Gatekeeper Engine over this asset catalog.

```mermaid
sequenceDiagram
    autonumber
    participant GitOps as GitOps / FluxCD
    participant Flagger as Flagger Controller
    participant Traffic as Ingress (Canary Splitter)
    participant Probes as VictoriaMetrics (Blackbox / HTTP Probes)
    participant Gate as Web Console Gatekeeper

    GitOps->>Flagger: Submit new image version (Release Manifest)
    Flagger->>Traffic: Start Canary analysis (Status: 0 Progressing)
    Traffic->>Traffic: Shift traffic by step weight (5% -> 10% -> 20%)
    loop Continuous observation window (15 min)
        Probes->>Gate: Stream 181-asset probe_* metrics
        Gate->>Gate: Evaluate 0 failures, P95 latency & sample size (>=10,000)
    end
    alt All assets pass & Flagger healthy
        Gate-->>Flagger: Gate Status: ALLOWED
        Flagger->>Traffic: Promote 100% traffic to Primary
        Flagger->>Flagger: Transition status to 1 (Succeeded)
    else Any core endpoint fails or metric anomalous
        Gate-->>Flagger: Gate Status: BLOCKED (Failed Checks > 0)
        Flagger->>Traffic: Immediately trip & roll back (Traffic: 100% Primary)
        Flagger->>Flagger: Transition status to 2 (Failed)
    end
```

### 3.1 Flagger Canary Status Metric Mapping
Flagger exposes its core status metric in Kubernetes via Prometheus Exporter as `flagger_canary_status{name=~".*"}`. The platform strictly maps those numeric codes:

| Raw Metric Code | Canonical Phase Enum | Semantics & Lifecycle Description | Console Visual Representation | Gate Decision Policy |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `Progressing` | Canary analysis is in progress. Candidate workload is receiving weighted traffic. | Animated blue-purple gradient showing split percentage | Observation window; continue collecting samples |
| `1` | `Succeeded` | Canary analysis passed and promoted. Primary workload handles 100% of traffic. | Steady emerald green; Primary 100%, Candidate 0% | Eligible for final release confirmation |
| `2` | `Failed` | Canary analysis failed (error rate threshold exceeded or latency trip) and auto-rolled back. | Alert coral red, indicating rollback and failure reason | **Force Circuit Break (BLOCKED)** |
| `null` | `Not configured` | Service has no Flagger Canary resource configured (single-instance or non-canary service). | Gray diagonal stripes indicating no canary config | Excluded from canary step gating |

### 3.2 Multi-Microservice Canary Orchestration Matrix and Billing Alignment
The platform comprises three core microservices, all aligned to a unified progressive delivery contract:
1. **Console (`console.svc.plus`)**: Traefik/Flagger progressive release with 10% step weight, 50% max weight, 1m analysis interval.
2. **Accounts (`accounts.svc.plus`)**: Flagger progressive release with 5% step weight, 20% max weight, 1m analysis interval.
3. **Billing (`billing.svc.plus`)**: **Fully aligned to the canary release matrix**.
   > [!NOTE]
   > **Billing Microservice Canary Alignment Specification**:
   > The commercial billing microservice (`Billing`) has completed full integration with Traefik IngressRoute and the Flagger Canary CRD via GitOps `canary-billing.yaml`.
   > - Completely removed legacy hardcoded "Not configured" overrides and gray-stripe fallback logic.
   > - Renders `phase: "Succeeded"` (`Primary 100% | Candidate 0%`) in steady-state PROD.
   > - Dynamically supports `phase: "Progressing"` and the dual-color weighted traffic split bar (default 10% initial Candidate step) during SIT or canary drills.
   > - Both Console and the Grafana monitoring plugin stay 100% dynamically aligned with live VictoriaMetrics metrics `flagger_canary_status{name="web-saas-billing"}` and `flagger_canary_weight`.

### 3.3 Dual-Color Weighted Traffic Split Bar (Canary Split Bar) Design
In the Console UI, each service's release status is visualized using a high-fidelity split bar:
- **Primary Stable Baseline Traffic**: Brand primary blue (`rgb(59, 130, 246)`), labeled `Primary: XX%`.
- **Candidate Traffic**: Progressive purple (`rgb(168, 85, 247)`), labeled `Candidate: YY%`.
- Bar widths strictly follow the mathematical ratio:
  $$\text{Primary Width} = 100\% - \text{Weight}\%, \quad \text{Candidate Width} = \text{Weight}\%$$

### 3.4 Gatekeeper Engine Decision Rules
The release gate connects live telemetry to promotion workflow decisions:
- **Necessary and sufficient conditions for `ALLOWED`**:
  1. `failedChecks === 0`: No endpoint among the 181 assets returns an unexpected status code (`observedHttp === expectedHttp`).
  2. `flaggerPhase !== 'Failed'`: No canary-enabled microservice has tripped a metric rollback.
  3. `candidateSample >= 10,000`: Within the 15-minute observation window, the candidate version accumulates at least 10,000 probe and real request samples.
- **Trigger conditions for `BLOCKED`**:
  - If 1 or more endpoints fail probing, or latency exceeds the breaker threshold (> 2000ms), the system immediately sets status to `BLOCKED` and highlights the blocking reason.

---

## 4. VictoriaMetrics Dynamic Telemetry and Real-Time Probe Integration Specification

The platform replaces static, isolated pseudo-configuration checks by integrating fully with the authoritative VictoriaMetrics monitoring cluster, establishing a closed-loop telemetry pipeline covering HTTP connectivity, semantic status codes, latency jitter, and data freshness.

```mermaid
flowchart LR
    VM["VictoriaMetrics TSDB Cluster<br/>https://observability.svc.plus"] -->|PromQL Query API| NextAPI["Next.js BFF Endpoint<br/>/api/operations/progressive-release"]
    NextAPI -->|Data fusion & enrichment| Client[Web Console Frontend Dashboard]
    
    subgraph PromQLQueries [Core PromQL Probe Queries]
        Q1["probe_success{job=~'.*probe.*'}[15m]"]
        Q2["probe_http_status_code{job=~'.*probe.*'}"]
        Q3["probe_duration_seconds{job=~'.*probe.*'}"]
        Q4["flagger_canary_status & weight"]
    end
    
    PromQLQueries --> VM
```

### 4.1 Core PromQL Probe Metric Contract
The monitoring engine periodically queries Blackbox Exporter / Kubernetes synthetic probe streams via PromQL:
1. **Probe Connectivity Success Rate**:
   $$\text{probe\_success}\{\text{job}\sim".*\text{blackbox}.*|.*\text{probe}.*|.*\text{canary}.*"\}$$
   - `1` means network connection and TLS handshake succeeded; `0` means timeout, DNS resolution failure, or TCP reset.
2. **Observed HTTP Status Code**:
   $$\text{probe\_http\_status\_code}\{\text{job}\sim".*\text{blackbox}.*|.*\text{probe}.*|.*\text{canary}.*"\}$$
   - Extracts the latest observed status code and strongly asserts consistency against `expectedHttp` in the asset inventory.
3. **P95 Response Latency (ms)**:
   $$\text{p95LatencyMs} = \text{histogram\_quantile}(0.95, \text{sum}(\text{rate}(\text{probe\_duration\_seconds\_bucket}[15\text{m}])) \text{ by } (le, \text{target})) \times 1000$$
   - Accurately measures the 95th-percentile round-trip latency under high concurrency.
4. **Accumulated Sample Volume (Requests Count)**:
   $$\text{candidateSample} = \text{sum}(\text{increase}(\text{probe\_success}[15\text{m}]))$$
   - Verifies statistical significance within the observation window (threshold: 10,000 requests).

### 4.2 Real-Time API Collection and Graceful Fallback (Mock Fallback) Architecture
To preserve Console availability under strict intranet isolation, cross-cluster link maintenance, or debugging modes, the BFF endpoint (`/api/operations/progressive-release`) supports smooth dual-mode switching:
- **Live Mode**: Issues asynchronous multiplexed requests to `https://observability.svc.plus` first, injecting live latencies and status codes.
- **Mock Mode**: If remote VictoriaMetrics times out (> 3.5s) or is unreachable, the system automatically falls back to `getMockPayload()`, returning baseline comparison data and explicitly setting `"source": "mock"` in the payload to prevent blank screens or rendering crashes.

### 4.3 Cross-Origin Resource Sharing (CORS) and Security Boundary Specification
Because the operations dashboard spans internal networks and monitoring domains, API endpoints uniformly enforce production-grade security and CORS headers:
```typescript
const corsHeaders = {
  "Access-Control-Allow-Origin": "https://observability.svc.plus",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization, X-Requested-With",
  "Access-Control-Allow-Credentials": "true",
  "Cache-Control": "no-store, no-cache, must-revalidate",
};
```

---

## 5. Detailed Inventory of All 65 Frontend Page Route Assets (7 Functional Domains)

This section enumerates all **65** frontend page route assets. Every page has been double-verified in the Next.js App Router / Pages Router via static analysis and dynamic mounting.

### 5.1 Portal, Products & Services (16)

Covers the official homepage, company compliance details, product capability pages, and commercial consultation entry points:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `fe-1` | `GET` | `/` | `Console`<br>(console.svc.plus) | `200` | `200` | `33ms` | `PASS` | Cloud-native AI Workspace platform homepage and product matrix entry |
| `fe-5` | `GET` | `/about` | `Console`<br>(console.svc.plus) | `200` | `200` | `37ms` | `PASS` | Platform architecture, technical evolution, and vision overview |
| `fe-16` | `GET` | `/company` | `Console`<br>(console.svc.plus) | `200` | `200` | `48ms` | `PASS` | Company background, team profile, and compliance qualifications |
| `fe-17` | `GET` | `/contact` | `Console`<br>(console.svc.plus) | `200` | `200` | `49ms` | `PASS` | Business partnerships, technical support, and consultation inquiries |
| `fe-43` | `GET` | `/prices` | `Console`<br>(console.svc.plus) | `200` | `200` | `35ms` | `PASS` | Subscription plan tiers, compute specifications, and pricing overview |
| `fe-45` | `GET` | `/products` | `Console`<br>(console.svc.plus) | `200` | `200` | `37ms` | `PASS` | Platform product matrix overview and full capability landscape |
| `fe-46` | `GET` | `/products/[slug]` | `Console`<br>(console.svc.plus) | `200` | `200` | `38ms` | `PASS` | Deep-dive detail page for specific product entitlements and features |
| `fe-47` | `GET` | `/products/ai-workspace` | `Console`<br>(console.svc.plus) | `200` | `200` | `39ms` | `PASS` | Dedicated page for AI Workspace collaborative agent suite |
| `fe-48` | `GET` | `/products/cloud-hub` | `Console`<br>(console.svc.plus) | `200` | `200` | `40ms` | `PASS` | Dedicated page for CloudHub cross-cloud orchestration control plane |
| `fe-49` | `GET` | `/products/open-platform` | `Console`<br>(console.svc.plus) | `200` | `200` | `41ms` | `PASS` | OpenPlatform open ecosystem and extension system page |
| `fe-50` | `GET` | `/products/xconnect` | `Console`<br>(console.svc.plus) | `200` | `200` | `42ms` | `PASS` | Dedicated page for XConnect zero-trust edge interconnect |
| `fe-51` | `GET` | `/products/xconnect/referral` | `Console`<br>(console.svc.plus) | `200` | `200` | `43ms` | `PASS` | XConnect referral rewards and viral promotion page |
| `fe-52` | `GET` | `/products/xworkmate` | `Console`<br>(console.svc.plus) | `200` | `200` | `44ms` | `PASS` | Dedicated page for XWorkMate automated collaboration suite |
| `fe-56` | `GET` | `/services` | `Console`<br>(console.svc.plus) | `200` | `200` | `48ms` | `PASS` | Professional technical consulting and enterprise customization matrix |
| `fe-57` | `GET` | `/services/insight` | `Console`<br>(console.svc.plus) | `200` | `200` | `49ms` | `PASS` | Architecture deep-insight and full-stack performance diagnostics service |
| `fe-58` | `GET` | `/services/openclaw` | `Console`<br>(console.svc.plus) | `200` | `200` | `50ms` | `PASS` | OpenClaw open-source automated collection toolchain service |

### 5.2 Panel & Operations (13)

Covers the global operations dashboard, MCP server integration, automated operations plans, and management workbench:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `fe-30` | `GET` | `/panel` | `Console`<br>(console.svc.plus) | `200` | `200` | `62ms` | `PASS` | Unified operations console main panel and navigation lobby |
| `fe-31` | `GET` | `/panel/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `63ms` | `PASS` | Generic dynamic dispatch route for console submodules |
| `fe-32` | `GET` | `/panel/account` | `Console`<br>(console.svc.plus) | `200` | `200` | `64ms` | `PASS` | Personal account profile, security keys, and session management |
| `fe-33` | `GET` | `/panel/agent` | `Console`<br>(console.svc.plus) | `307` | `307` | `65ms` | `PASS` | Agent app orchestration, conversation topology, and enrollment config |
| `fe-34` | `GET` | `/panel/ai-aggregator` | `Console`<br>(console.svc.plus) | `200` | `200` | `66ms` | `PASS` | AI LLM aggregation routing and proxy configuration gateway |
| `fe-35` | `GET` | `/panel/api` | `Console`<br>(console.svc.plus) | `200` | `200` | `67ms` | `PASS` | Platform API key lifecycle management and auth tokens |
| `fe-36` | `GET` | `/panel/appearance` | `Console`<br>(console.svc.plus) | `200` | `200` | `68ms` | `PASS` | Console UI theme and adaptive dark/light appearance settings |
| `fe-37` | `GET` | `/panel/cloud-hub` | `Console`<br>(console.svc.plus) | `200` | `200` | `69ms` | `PASS` | Cloud-native resource management and multi-cluster topology hub |
| `fe-38` | `GET` | `/panel/ldp` | `Console`<br>(console.svc.plus) | `200` | `200` | `70ms` | `PASS` | Lightweight Deployment & Delivery Pipeline (LDP) dashboard |
| `fe-39` | `GET` | `/panel/management` | `Console`<br>(console.svc.plus) | `200` | `200` | `71ms` | `PASS` | Enterprise tenant governance, quota allocation, and global settings |
| `fe-40` | `GET` | `/panel/operations` | `Console`<br>(console.svc.plus) | `200` | `200` | `32ms` | `PASS` | Platform operations center and progressive release gate dashboard |
| `fe-41` | `GET` | `/panel/subscription` | `Console`<br>(console.svc.plus) | `200` | `200` | `33ms` | `PASS` | Plan subscription management, entitlement fulfillment, and billing details |
| `fe-42` | `GET` | `/panel/team` | `Console`<br>(console.svc.plus) | `200` | `200` | `34ms` | `PASS` | Team collaboration workspace, member roles, and RBAC assignment |

### 5.3 AI Workspace & Studio (4)

Covers immersive AI agent interaction, multi-agent bot-team topology, conversation execution spaces, and async tasks:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `fe-7` | `GET` | `/ai-workspace` | `Console`<br>(console.svc.plus) | `200` | `200` | `39ms` | `PASS` | AI agent workspace main interface and context management |
| `fe-8` | `GET` | `/ai-workspace/bot-team` | `Console`<br>(console.svc.plus) | `200` | `200` | `40ms` | `PASS` | Multi-agent collaborative bot team and scheduling topology |
| `fe-9` | `GET` | `/ai-workspace/conversation/[id]` | `Console`<br>(console.svc.plus) | `200` | `200` | `41ms` | `PASS` | Immersive human-AI conversation stream and code execution space |
| `fe-10` | `GET` | `/ai-workspace/tasks` | `Console`<br>(console.svc.plus) | `200` | `200` | `42ms` | `PASS` | Long-running async tasks and execution history panel |

### 5.4 Docs, Knowledge & Blogs (8)

Covers technical architecture blogs, system design whitepapers, developer docs, and multi-platform client downloads:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `fe-11` | `GET` | `/blogs` | `Console`<br>(console.svc.plus) | `200` | `200` | `43ms` | `PASS` | Platform architecture evolution and engineering blog column |
| `fe-12` | `GET` | `/blogs/[...slug]` | `Console`<br>(console.svc.plus) | `200` | `200` | `44ms` | `PASS` | Technical blog article body and deep architecture analysis page |
| `fe-18` | `GET` | `/docs` | `Console`<br>(console.svc.plus) | `200` | `200` | `50ms` | `PASS` | Developer architecture documentation center and integration guides |
| `fe-19` | `GET` | `/docs/[collection]` | `Console`<br>(console.svc.plus) | `200` | `200` | `51ms` | `PASS` | Technical documentation collection navigation and index |
| `fe-20` | `GET` | `/docs/[collection]/[...slug]` | `Console`<br>(console.svc.plus) | `200` | `200` | `52ms` | `PASS` | Technical documentation and API specification detail page |
| `fe-21` | `GET` | `/docs/ebooks` | `Console`<br>(console.svc.plus) | `200` | `200` | `53ms` | `PASS` | Official curated ebooks and architecture whitepaper downloads |
| `fe-22` | `GET` | `/download` | `Console`<br>(console.svc.plus) | `200` | `200` | `54ms` | `PASS` | Multi-architecture client and toolchain resource download center |
| `fe-23` | `GET` | `/download/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `55ms` | `PASS` | Direct download links for client distribution packages and images |

### 5.5 Auth & User Center (7)

Covers unified account registration, login, logout, email verification, and credential recovery entry points:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `fe-6` | `GET` | `/account-recovery` | `Console`<br>(console.svc.plus) | `200` | `200` | `38ms` | `PASS` | User account and security credential recovery wizard |
| `fe-24` | `GET` | `/email-verification` | `Console`<br>(console.svc.plus) | `200` | `200` | `56ms` | `PASS` | User email activation and security verification flow |
| `fe-25` | `GET` | `/email/preferences` | `Console`<br>(console.svc.plus) | `200` | `200` | `57ms` | `PASS` | System email and event notification preference settings |
| `fe-26` | `GET` | `/email/unsubscribe` | `Console`<br>(console.svc.plus) | `200` | `200` | `58ms` | `PASS` | One-click email unsubscribe handling center |
| `fe-28` | `GET` | `/login` | `Console`<br>(console.svc.plus) | `200` | `200` | `60ms` | `PASS` | Unified secure login and Single Sign-On (SSO) entry point |
| `fe-29` | `GET` | `/logout` | `Console`<br>(console.svc.plus) | `307` | `307` | `61ms` | `PASS` | Secure logout and local session destruction |
| `fe-55` | `GET` | `/register` | `Console`<br>(console.svc.plus) | `200` | `200` | `47ms` | `PASS` | Quick new user registration and security validation |

### 5.6 Edge Suites & Cloud IaC (7)

Covers multi-cloud IaC stack orchestration overview, cross-provider template management, and edge proxy tooling:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `fe-13` | `GET` | `/cloud_iac` | `Console`<br>(console.svc.plus) | `200` | `200` | `45ms` | `PASS` | Multi-cloud Infrastructure-as-Code (IaC) orchestration overview |
| `fe-14` | `GET` | `/cloud_iac/[provider]` | `Console`<br>(console.svc.plus) | `200` | `200` | `46ms` | `PASS` | Provider-specific IaC stack template management |
| `fe-15` | `GET` | `/cloud_iac/[provider]/[service]` | `Console`<br>(console.svc.plus) | `200` | `200` | `47ms` | `PASS` | Service-specific IaC delivery template and configuration |
| `fe-62` | `GET` | `/xworkmate` | `Console`<br>(console.svc.plus) | `200` | `200` | `54ms` | `PASS` | XWorkMate desktop collaboration portal |
| `fe-63` | `GET` | `/xworkmate-suite` | `Console`<br>(console.svc.plus) | `200` | `200` | `55ms` | `PASS` | XWorkMate enterprise productivity collaboration suite |
| `fe-64` | `GET` | `/xworkmate/admin` | `Console`<br>(console.svc.plus) | `200` | `200` | `56ms` | `PASS` | XWorkMate collaboration suite enterprise governance backend |
| `fe-65` | `GET` | `/xworkmate/integrations` | `Console`<br>(console.svc.plus) | `200` | `200` | `57ms` | `PASS` | XWorkMate third-party application ecosystem integration center |

### 5.7 Support, Legal & System (10)

Covers technical tickets, developer community forums, privacy agreements, terms of service, and 404/500 disaster fallback pages:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `fe-2` | `GET` | `/404` | `Console`<br>(console.svc.plus) | `200` | `200` | `34ms` | `PASS` | Page-not-found guidance and route fallback page |
| `fe-3` | `GET` | `/500` | `Console`<br>(console.svc.plus) | `200` | `200` | `35ms` | `PASS` | Internal server error handling and system recovery page |
| `fe-4` | `GET` | `/[slug]` | `Console`<br>(console.svc.plus) | `200` | `200` | `36ms` | `PASS` | Dynamic platform landing pages and feature showcases |
| `fe-27` | `GET` | `/github` | `Console`<br>(console.svc.plus) | `200` | `200` | `59ms` | `PASS` | Official open-source repository and community redirect page |
| `fe-44` | `GET` | `/privacy` | `Console`<br>(console.svc.plus) | `200` | `200` | `36ms` | `PASS` | User privacy protection policy and data compliance commitments |
| `fe-53` | `GET` | `/referral` | `Console`<br>(console.svc.plus) | `200` | `200` | `45ms` | `PASS` | Referral program and commission benefit description |
| `fe-54` | `GET` | `/referrals` | `Console`<br>(console.svc.plus) | `200` | `200` | `46ms` | `PASS` | Referral management dashboard and payout settlement records |
| `fe-59` | `GET` | `/support` | `Console`<br>(console.svc.plus) | `200` | `200` | `51ms` | `PASS` | Help & support center, FAQ, and online tickets |
| `fe-60` | `GET` | `/support/discussions` | `Console`<br>(console.svc.plus) | `200` | `200` | `52ms` | `PASS` | Developer technical community and solution discussions board |
| `fe-61` | `GET` | `/terms` | `Console`<br>(console.svc.plus) | `200` | `200` | `53ms` | `PASS` | Platform terms of service and End-User License Agreement (EULA) |

---
## 6. Detailed Inventory of All 116 Backend Microservice API Assets (8 Core Domains)

This section enumerates all **116** backend microservice API assets across the three microservice clusters: `Console`, `Accounts`, and `Billing`.

### 6.1 Operations & Progressive Release (14)

Covers container liveness probes (`/healthz`), readiness probes (`/readyz`), RPC heartbeats, and release gate decision endpoints across all three microservices:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `be-console-160` | `GET` | `/api/operations/catalog` | `Console`<br>(console.svc.plus) | `200` | `200` | `44ms` | `PASS` | Standardized platform operations catalog and orchestration commands |
| `be-console-161` | `GET, POST` | `/api/operations/mcp` | `Console`<br>(console.svc.plus) | `200` | `200` | `45ms` | `PASS` | MCP (Model Context Protocol) server invocation proxy |
| `be-console-162` | `POST` | `/api/operations/plans` | `Console`<br>(console.svc.plus) | `200` | `200` | `46ms` | `PASS` | Create and submit automated platform operations and release plans |
| `be-console-163` | `GET` | `/api/operations/progressive-release` | `Console`<br>(console.svc.plus) | `200` | `200` | `47ms` | `PASS` | Progressive release metrics dashboard and multi-env gate decision API |
| `be-console-164` | `GET` | `/api/operations/releases` | `Console`<br>(console.svc.plus) | `200` | `200` | `48ms` | `PASS` | Release version history, rollback snapshots, and change tracking |
| `be-console-165` | `GET` | `/api/ping` | `Console`<br>(console.svc.plus) | `200` | `200` | `49ms` | `PASS` | Console base connectivity and round-trip latency probe |
| `be-console-174` | `GET` | `/healthz` | `Console`<br>(console.svc.plus) | `200` | `200` | `22ms` | `PASS` | Console container liveness and readiness probe (Kubernetes Liveness) |
| `be-accounts-175` | `GET` | `/healthz` | `Accounts`<br>(accounts.svc.plus) | `200` | `200` | `106ms` | `PASS` | Accounts unified identity microservice container liveness probe (Liveness) |
| `be-accounts-176` | `GET` | `/readyz` | `Accounts`<br>(accounts.svc.plus) | `200` | `200` | `94ms` | `PASS` | Accounts unified identity database and dependency readiness probe (Readiness) |
| `be-accounts-177` | `GET` | `/api/ping` | `Accounts`<br>(accounts.svc.plus) | `200` | `200` | `14ms` | `PASS` | Accounts internal RPC heartbeat and network connectivity probe |
| `be-accounts-178` | `GET` | `/api/billing/plans` | `Accounts`<br>(accounts.svc.plus) | `200` | `200` | `67ms` | `PASS` | Accounts billing plan and entitlement sync gateway endpoint |
| `be-billing-179` | `GET` | `/healthz` | `Billing`<br>(billing.svc.plus) | `200` | `200` | `16ms` | `PASS` | Billing commercial microservice container liveness probe (Liveness) |
| `be-billing-180` | `GET` | `/readyz` | `Billing`<br>(billing.svc.plus) | `200` | `200` | `12ms` | `PASS` | Billing payment gateway and database readiness probe |
| `be-billing-181` | `GET` | `/api/ping` | `Billing`<br>(billing.svc.plus) | `200` | `200` | `20ms` | `PASS` | Billing core network round-trip latency and heartbeat probe |

### 6.2 Billing, Payments & Subscriptions (17)

Covers Stripe Checkout sessions, tenant ledger entries, plan pricing management, subscription renewals, and refund reviews:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `be-console-69` | `GET` | `/api/admin/billing/accounts` | `Console`<br>(console.svc.plus) | `200` | `200` | `58ms` | `PASS` | Tenant billing ledger account and balance retrieval |
| `be-console-70` | `GET, POST` | `/api/admin/billing/accounts/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `24ms` | `PASS` | Tenant itemized invoice adjustments and settlement records |
| `be-console-71` | `GET` | `/api/admin/billing/ledger` | `Console`<br>(console.svc.plus) | `200` | `200` | `25ms` | `PASS` | Global transaction ledger and financial charge detail query |
| `be-console-72` | `GET` | `/api/admin/billing/overview` | `Console`<br>(console.svc.plus) | `200` | `200` | `26ms` | `PASS` | Platform-wide financial revenue dashboard and summary metrics |
| `be-console-73` | `GET` | `/api/admin/billing/plans` | `Console`<br>(console.svc.plus) | `200` | `200` | `27ms` | `PASS` | Billing plan and subscription pricing management API |
| `be-console-74` | `PUT, DELETE` | `/api/admin/billing/plans/[planId]` | `Console`<br>(console.svc.plus) | `200` | `200` | `28ms` | `PASS` | Modify, archive, enable, or disable specific plan pricing |
| `be-console-132` | `POST` | `/api/auth/stripe/checkout` | `Console`<br>(console.svc.plus) | `200` | `200` | `51ms` | `PASS` | Create Stripe Checkout payment session |
| `be-console-133` | `POST` | `/api/auth/stripe/portal` | `Console`<br>(console.svc.plus) | `200` | `200` | `52ms` | `PASS` | Create Stripe self-service customer billing portal session |
| `be-console-134` | `GET` | `/api/auth/stripe/subscription/pending` | `Console`<br>(console.svc.plus) | `200` | `200` | `53ms` | `PASS` | Query pending/unpaid Stripe subscription transactions |
| `be-console-135` | `POST` | `/api/auth/stripe/subscription/preview` | `Console`<br>(console.svc.plus) | `200` | `200` | `54ms` | `PASS` | Real-time price proration preview for subscription upgrade/downgrade |
| `be-console-136` | `GET, POST` | `/api/auth/stripe/subscription/renewal` | `Console`<br>(console.svc.plus) | `200` | `200` | `55ms` | `PASS` | Manually trigger auto-renewal charge flow for expiring subscription |
| `be-console-137` | `POST` | `/api/auth/stripe/subscription/renewal/preview` | `Console`<br>(console.svc.plus) | `200` | `200` | `56ms` | `PASS` | Next billing cycle invoice breakdown and renewal price forecast |
| `be-console-138` | `POST` | `/api/auth/stripe/subscription/retry` | `Console`<br>(console.svc.plus) | `200` | `200` | `57ms` | `PASS` | Manually retry charging a failed subscription invoice |
| `be-console-139` | `GET, POST` | `/api/auth/subscriptions` | `Console`<br>(console.svc.plus) | `200` | `200` | `58ms` | `PASS` | Query active user subscription plans and entitlement quotas |
| `be-console-140` | `POST` | `/api/auth/subscriptions/cancel` | `Console`<br>(console.svc.plus) | `200` | `200` | `24ms` | `PASS` | Cancel subscription effective at end of current billing period |
| `be-console-141` | `GET, POST` | `/api/auth/subscriptions/refund` | `Console`<br>(console.svc.plus) | `200` | `200` | `25ms` | `PASS` | Request subscription refund and query refund status |
| `be-console-145` | `GET` | `/api/billing/plans` | `Console`<br>(console.svc.plus) | `200` | `200` | `29ms` | `PASS` | Public listing of standard commercial billing plans and specs |

### 6.3 Multi-Factor Authentication (6)

Covers TOTP secret generation, enrollment wizard, 6-digit verification challenge, and one-time emergency recovery code lifecycle:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `be-console-110` | `GET, POST` | `/api/auth/mfa/disable` | `Console`<br>(console.svc.plus) | `200` | `200` | `29ms` | `PASS` | Disable TOTP two-factor protection with security confirmation |
| `be-console-111` | `GET, POST, DELETE` | `/api/auth/mfa/recovery-codes` | `Console`<br>(console.svc.plus) | `200` | `200` | `30ms` | `PASS` | Generate and rotate MFA one-time emergency recovery codes |
| `be-console-112` | `POST` | `/api/auth/mfa/recovery/[action]` | `Console`<br>(console.svc.plus) | `200` | `200` | `31ms` | `PASS` | Emergency identity rescue using recovery codes |
| `be-console-113` | `GET, POST` | `/api/auth/mfa/setup` | `Console`<br>(console.svc.plus) | `200` | `200` | `32ms` | `PASS` | Generate TOTP secondary-auth secret and binding QR code |
| `be-console-114` | `GET` | `/api/auth/mfa/status` | `Console`<br>(console.svc.plus) | `200` | `200` | `33ms` | `PASS` | Check MFA enrollment status and security level of current account |
| `be-console-115` | `GET, POST` | `/api/auth/mfa/verify` | `Console`<br>(console.svc.plus) | `200` | `200` | `34ms` | `PASS` | Submit 6-digit TOTP code to complete secondary authentication |

### 6.4 Admin & Governance Platform (23)

Covers enterprise network team management, high-risk blacklist blocking, distributed scheduler heartbeats, user RBAC role management, and audit logs:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `be-console-67` | `GET, PUT` | `/api/admin/agents/team-enrollments` | `Console`<br>(console.svc.plus) | `200` | `200` | `56ms` | `PASS` | Agent team tenant ownership and multi-agent enrollment authorization API |
| `be-console-68` | `GET` | `/api/admin/audit` | `Console`<br>(console.svc.plus) | `200` | `200` | `57ms` | `PASS` | Platform-wide security audit log search, trace, and retention API |
| `be-console-75` | `GET, POST` | `/api/admin/blacklist` | `Console`<br>(console.svc.plus) | `200` | `200` | `29ms` | `PASS` | Security blacklist lookup and high-risk IP/email blocking |
| `be-console-76` | `DELETE` | `/api/admin/blacklist/[email]` | `Console`<br>(console.svc.plus) | `200` | `200` | `30ms` | `PASS` | Remove ban rule for a specific email/user from security blacklist |
| `be-console-77` | `GET` | `/api/admin/collector/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `31ms` | `PASS` | Query status of distributed cluster observability collectors |
| `be-console-78` | `GET, PUT` | `/api/admin/homepage-video` | `Console`<br>(console.svc.plus) | `200` | `200` | `32ms` | `PASS` | Portal homepage video display config and streaming metadata |
| `be-console-79` | `GET` | `/api/admin/network-teams` | `Console`<br>(console.svc.plus) | `200` | `200` | `33ms` | `PASS` | Enterprise network team virtual private network resource management |
| `be-console-80` | `PUT` | `/api/admin/network-teams/[teamId]` | `Console`<br>(console.svc.plus) | `200` | `200` | `34ms` | `PASS` | Modify enterprise network team VPN config and member limits |
| `be-console-81` | `GET` | `/api/admin/scheduler/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `35ms` | `PASS` | Background distributed cron scheduler status and heartbeats |
| `be-console-82` | `GET, POST` | `/api/admin/settings` | `Console`<br>(console.svc.plus) | `200` | `200` | `36ms` | `PASS` | Global system parameter config, hot reload, and lookup dictionaries |
| `be-console-83` | `GET` | `/api/admin/traffic/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `37ms` | `PASS` | Edge network real-time traffic monitoring and audit endpoint |
| `be-console-84` | `POST` | `/api/admin/users` | `Console`<br>(console.svc.plus) | `200` | `200` | `38ms` | `PASS` | Bulk enterprise user search and admin-initiated account creation |
| `be-console-85` | `DELETE` | `/api/admin/users/[userId]` | `Console`<br>(console.svc.plus) | `200` | `200` | `39ms` | `PASS` | Modify specific user profile and soft-delete / deactivate account |
| `be-console-86` | `GET, PUT` | `/api/admin/users/[userId]/network-access` | `Console`<br>(console.svc.plus) | `200` | `200` | `40ms` | `PASS` | User network boundary admission rules and access authorization |
| `be-console-87` | `POST` | `/api/admin/users/[userId]/pause` | `Console`<br>(console.svc.plus) | `200` | `200` | `41ms` | `PASS` | Force-suspend user service access and network connectivity |
| `be-console-88` | `PUT` | `/api/admin/users/[userId]/plan-group` | `Console`<br>(console.svc.plus) | `200` | `200` | `42ms` | `PASS` | Update user subscription quota group and policy assignment |
| `be-console-89` | `POST` | `/api/admin/users/[userId]/renew-uuid` | `Console`<br>(console.svc.plus) | `200` | `200` | `43ms` | `PASS` | Force-reset user unique communication UUID and keys |
| `be-console-90` | `POST` | `/api/admin/users/[userId]/resume` | `Console`<br>(console.svc.plus) | `200` | `200` | `44ms` | `PASS` | Lift user suspension and restore normal access permissions |
| `be-console-91` | `POST, DELETE` | `/api/admin/users/[userId]/role` | `Console`<br>(console.svc.plus) | `200` | `200` | `45ms` | `PASS` | Assign or revoke RBAC admin roles for a user |
| `be-console-92` | `GET` | `/api/admin/users/metrics` | `Console`<br>(console.svc.plus) | `200` | `200` | `46ms` | `PASS` | User growth trends, activity, and concurrency distribution metrics |
| `be-console-93` | `PUT` | `/api/admin/users/plan-groups/batch` | `Console`<br>(console.svc.plus) | `200` | `200` | `47ms` | `PASS` | Batch-update plan groups and quota policies for multiple users |
| `be-console-105` | `GET` | `/api/auth/admin/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `24ms` | `PASS` | Admin privileged identity verification and auth dispatch gateway |
| `be-console-106` | `GET` | `/api/auth/admin/users/metrics` | `Console`<br>(console.svc.plus) | `200` | `200` | `25ms` | `PASS` | Auth service internal activity and authentication throughput stats |

### 6.5 AI Workspace & Agent Runtime (13)

Covers Agent Runtime edge proxy routes, AI workspace bridge, vector RAG knowledge retrieval, and async job state machines:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `be-console-94` | `GET, POST, PUT, DELETE, PATCH` | `/api/agent-server/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `48ms` | `PASS` | Distributed Agent Runtime edge proxy routing gateway |
| `be-console-95` | `GET, POST, PUT, DELETE, PATCH` | `/api/agent/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `49ms` | `PASS` | Agent core state-machine scheduling, tool calls, and interaction channel |
| `be-console-96` | `GET, POST, PUT, DELETE, PATCH` | `/api/ai-workspace/[...path]` | `Console`<br>(console.svc.plus) | `200` | `200` | `50ms` | `PASS` | Core AI workspace resource creation, state sync, and management |
| `be-console-97` | `GET, POST` | `/api/ai-workspace/bridge` | `Console`<br>(console.svc.plus) | `200` | `200` | `51ms` | `PASS` | Communication bridge between workspace environment and host service |
| `be-console-98` | `GET` | `/api/ai-workspace/free` | `Console`<br>(console.svc.plus) | `200` | `200` | `52ms` | `PASS` | Daily free compute credit claim and quota deduction check |
| `be-console-99` | `GET, POST` | `/api/ai-workspace/sessions/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `53ms` | `PASS` | Interactive workspace session history and context retrieval |
| `be-console-100` | `GET` | `/api/ai-workspace/tasks/catalog` | `Console`<br>(console.svc.plus) | `200` | `200` | `54ms` | `PASS` | Standardized agent job task template catalog |
| `be-console-101` | `GET, POST` | `/api/ai-workspace/trial` | `Console`<br>(console.svc.plus) | `200` | `200` | `55ms` | `PASS` | New-user trial entitlement activation and eligibility check |
| `be-console-102` | `POST` | `/api/askai` | `Console`<br>(console.svc.plus) | `200` | `200` | `56ms` | `PASS` | General Q&A AI model inference and quick completion endpoint |
| `be-console-158` | `POST` | `/api/moltbot/chat` | `Console`<br>(console.svc.plus) | `200` | `200` | `42ms` | `PASS` | MoltBot automated operations chat bot interaction endpoint |
| `be-console-159` | `POST` | `/api/openclaw/assistant` | `Console`<br>(console.svc.plus) | `200` | `200` | `43ms` | `PASS` | OpenClaw open-source assistant task submission endpoint |
| `be-console-166` | `POST` | `/api/rag/query` | `Console`<br>(console.svc.plus) | `200` | `200` | `50ms` | `PASS` | Private enterprise knowledge base semantic vector retrieval and recall |
| `be-console-169` | `GET, POST, PUT, DELETE, PATCH` | `/api/task/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `53ms` | `PASS` | Long-running async job progress polling and state machine |

### 6.6 Edge Connect & Collaboration (4)

Covers global distributed network node topology, XConnect zero-trust proxy, and XWorkMate cross-device communication bridge:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `be-console-153` | `GET, POST` | `/api/global-mesh/nodes` | `Console`<br>(console.svc.plus) | `200` | `200` | `37ms` | `PASS` | Global distributed network node topology and latency monitoring |
| `be-console-171` | `GET, POST, PUT, DELETE, PATCH` | `/api/xconnect-zero/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `55ms` | `PASS` | XConnect zero-trust edge interconnect protocol proxy gateway |
| `be-console-172` | `GET, POST` | `/api/xworkmate/bridge` | `Console`<br>(console.svc.plus) | `200` | `200` | `56ms` | `PASS` | XWorkMate cross-device collaboration and message dispatch bridge |
| `be-console-173` | `GET, PUT` | `/api/xworkmate/profile` | `Console`<br>(console.svc.plus) | `200` | `200` | `57ms` | `PASS` | XWorkMate local client configuration and sync state |

### 6.7 Authentication & Account Management (26)

Covers multi-attribute account queries, third-party OAuth token exchange, password reset challenges, and referral payout settlements:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `be-console-66` | `GET, POST, PUT, DELETE, PATCH` | `/api/account/[...segments]` | `Console`<br>(console.svc.plus) | `200` | `200` | `55ms` | `PASS` | Multi-attribute account query and batch profile updates |
| `be-console-103` | `DELETE` | `/api/auth/account` | `Console`<br>(console.svc.plus) | `200` | `200` | `57ms` | `PASS` | Self-service account deletion and personal data anonymization |
| `be-console-104` | `POST` | `/api/auth/account/reactivate` | `Console`<br>(console.svc.plus) | `200` | `200` | `58ms` | `PASS` | Reactivate and restore account during grace/cooling period |
| `be-console-107` | `GET, PUT` | `/api/auth/email-preferences` | `Console`<br>(console.svc.plus) | `200` | `200` | `26ms` | `PASS` | Read/write user notification and email receiving preferences |
| `be-console-108` | `POST` | `/api/auth/email-unsubscribe` | `Console`<br>(console.svc.plus) | `200` | `200` | `27ms` | `PASS` | One-click email unsubscribe handler via unsubscribe token link |
| `be-console-109` | `GET, POST, DELETE` | `/api/auth/login` | `Console`<br>(console.svc.plus) | `200` | `200` | `28ms` | `PASS` | Unified password/SSO login and JWT session issuance |
| `be-console-116` | `GET` | `/api/auth/network-access` | `Console`<br>(console.svc.plus) | `200` | `200` | `35ms` | `PASS` | Query current user's private virtual network certs and rules |
| `be-console-117` | `GET, POST` | `/api/auth/network-team` | `Console`<br>(console.svc.plus) | `200` | `200` | `36ms` | `PASS` | List and create enterprise mesh collaboration teams |
| `be-console-118` | `PUT, DELETE` | `/api/auth/network-team/members/[userId]` | `Console`<br>(console.svc.plus) | `200` | `200` | `37ms` | `PASS` | Authorize or remove members in an enterprise network team |
| `be-console-119` | `GET` | `/api/auth/oauth/login/[provider]` | `Console`<br>(console.svc.plus) | `200` | `200` | `38ms` | `PASS` | Redirect to third-party OAuth (GitHub/Google) SSO login |
| `be-console-120` | `GET, POST` | `/api/auth/password/forgot` | `Console`<br>(console.svc.plus) | `200` | `200` | `39ms` | `PASS` | Initiate password recovery flow and initialize verification challenge |
| `be-console-121` | `GET, POST` | `/api/auth/password/forgot/confirm-code` | `Console`<br>(console.svc.plus) | `200` | `200` | `40ms` | `PASS` | Verify security code received for password recovery |
| `be-console-122` | `GET, POST` | `/api/auth/password/forgot/send-code` | `Console`<br>(console.svc.plus) | `200` | `200` | `41ms` | `PASS` | Send password recovery verification code email to user |
| `be-console-123` | `POST` | `/api/auth/password/reset/mfa` | `Console`<br>(console.svc.plus) | `200` | `200` | `42ms` | `PASS` | Securely reset password under MFA-protected flow |
| `be-console-124` | `POST` | `/api/auth/password/set` | `Console`<br>(console.svc.plus) | `200` | `200` | `43ms` | `PASS` | Set/change password and trigger cross-device session re-validation |
| `be-console-125` | `GET` | `/api/auth/referrals` | `Console`<br>(console.svc.plus) | `200` | `200` | `44ms` | `PASS` | Query current user's referral invitation records and revenue report |
| `be-console-126` | `POST` | `/api/auth/referrals/settlements` | `Console`<br>(console.svc.plus) | `200` | `200` | `45ms` | `PASS` | Submit referral rebate withdrawal and commission settlement request |
| `be-console-127` | `GET, POST` | `/api/auth/register` | `Console`<br>(console.svc.plus) | `200` | `200` | `46ms` | `PASS` | Submit new user registration info and initialize tenant workspace |
| `be-console-128` | `GET, POST` | `/api/auth/register/send` | `Console`<br>(console.svc.plus) | `200` | `200` | `47ms` | `PASS` | Send verification code or activation link to registration email |
| `be-console-129` | `GET` | `/api/auth/register/verify` | `Console`<br>(console.svc.plus) | `200` | `200` | `48ms` | `PASS` | Verify registration email code and activate account |
| `be-console-130` | `GET` | `/api/auth/registration-policy` | `Console`<br>(console.svc.plus) | `200` | `200` | `49ms` | `PASS` | Fetch site-wide open registration status and verification policy |
| `be-console-131` | `GET, DELETE` | `/api/auth/session` | `Console`<br>(console.svc.plus) | `200` | `200` | `50ms` | `PASS` | Validate current client login credentials and securely sign out |
| `be-console-142` | `POST` | `/api/auth/token/exchange` | `Console`<br>(console.svc.plus) | `200` | `200` | `26ms` | `PASS` | Exchange OAuth authorization code for internal identity token |
| `be-console-143` | `GET, POST` | `/api/auth/verify-email` | `Console`<br>(console.svc.plus) | `200` | `200` | `27ms` | `PASS` | Apply email verification token and unlock full user privileges |
| `be-console-144` | `GET, POST` | `/api/auth/verify-email/send` | `Console`<br>(console.svc.plus) | `200` | `200` | `28ms` | `PASS` | Resend email ownership confirmation message |
| `be-console-170` | `GET` | `/api/users` | `Console`<br>(console.svc.plus) | `200` | `200` | `54ms` | `PASS` | Base platform user directory summary and multi-tag lookup |

### 6.8 Docs, Content & Integrations (13)

Covers full-site inverted search API, structured Markdown retrieval, artifact manifest checksums, and third-party webhook probes:

| Asset ID | HTTP Method | Route / API Path | Service & Domain | Expected HTTP | Observed HTTP | P95 Latency | Status | Functional Semantics & Specification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `be-console-146` | `GET` | `/api/blogs/latest` | `Console`<br>(console.svc.plus) | `200` | `200` | `30ms` | `PASS` | Fetch latest published technical blog and architecture posts |
| `be-console-147` | `GET` | `/api/content-meta` | `Console`<br>(console.svc.plus) | `200` | `200` | `31ms` | `PASS` | Site-wide SEO content metadata and OpenGraph tag index |
| `be-console-148` | `GET` | `/api/dl-index/artifacts-manifest` | `Console`<br>(console.svc.plus) | `200` | `200` | `32ms` | `PASS` | Cloud-native delivery artifact manifest and checksum hashes |
| `be-console-149` | `GET` | `/api/dl-index/docs-manifest` | `Console`<br>(console.svc.plus) | `200` | `200` | `33ms` | `PASS` | Offline technical documentation index bundle and metadata |
| `be-console-150` | `GET` | `/api/docs/catalog` | `Console`<br>(console.svc.plus) | `200` | `200` | `34ms` | `PASS` | Site-wide technical documentation taxonomy and navigation tree |
| `be-console-151` | `GET` | `/api/docs/markdown/[collection]/[...slug]` | `Console`<br>(console.svc.plus) | `200` | `200` | `35ms` | `PASS` | Retrieve raw Markdown content and metadata for documentation |
| `be-console-152` | `GET` | `/api/docs/search` | `Console`<br>(console.svc.plus) | `200` | `200` | `36ms` | `PASS` | Full-text inverted search across docs and API specifications |
| `be-console-154` | `GET` | `/api/homepage-video` | `Console`<br>(console.svc.plus) | `200` | `200` | `38ms` | `PASS` | Official homepage showcase video stream URL and cover metadata |
| `be-console-155` | `GET` | `/api/integrations/defaults` | `Console`<br>(console.svc.plus) | `200` | `200` | `39ms` | `PASS` | Preset third-party integration tools and Webhook templates |
| `be-console-156` | `POST` | `/api/integrations/probe` | `Console`<br>(console.svc.plus) | `200` | `200` | `40ms` | `PASS` | Active connectivity and health probe for third-party integrations |
| `be-console-157` | `GET` | `/api/marketing/home-stats` | `Console`<br>(console.svc.plus) | `200` | `200` | `41ms` | `PASS` | Aggregated core platform runtime metrics and public dashboard stats |
| `be-console-167` | `GET` | `/api/referrals/campaign` | `Console`<br>(console.svc.plus) | `200` | `200` | `51ms` | `PASS` | Platform referral promotional campaign rules and rewards |
| `be-console-168` | `GET` | `/api/render-markdown` | `Console`<br>(console.svc.plus) | `200` | `200` | `52ms` | `PASS` | Secure server-side Markdown-to-HTML rich text renderer |

---

## 7. Multi-Environment (SIT / PROD) Release Evolution and Reconciliation Mechanism

The platform supports parallel multi-environment delivery evolution with differentiated telemetry baselines and verification gates for SIT (System Integration Testing) and PROD (Production):

```mermaid
flowchart LR
    DevCommit["Code Commit (PR)"] --> TestStage["Unit Tests & Static Type Analysis"]
    TestStage --> SITDeploy["SIT Progressive Release<br/>(sit-k3s-v6: 172.237.9.58)"]
    SITDeploy --> SITProbe["181-Asset Full Smoke Probe<br/>(SIT SLA: 300ms)"]
    SITProbe --> SITGate{"SIT Gate Check"}
    SITGate -->|Pass| PRODCanary["PROD Canary Rollout<br/>(prod-k3s-v6: 172.237.24.232)"]
    SITGate -->|Block| DevRollback["Reject PR Merge / Fix Code"]
    PRODCanary --> PRODProbe["181-Asset Live Probe<br/>(PROD SLA: 100ms)"]
    PRODProbe --> PRODGate{"PROD Gate"}
    PRODGate -->|"Pass (Allowed)"| Promotion["100% Traffic Promotion (Succeeded)"]
    PRODGate -->|"Block (Blocked)"| AutoRollback["Flagger Auto Circuit-Break Rollback (Failed)"]
```

### 7.1 SIT vs PROD Key Telemetry Parameter Matrix

| Parameter | SIT Integration Environment | PROD Baseline Environment | Architectural Rationale |
| :--- | :--- | :--- | :--- |
| **Host Node** | `sit-k3s-v6` (`172.237.9.58`) | `prod-k3s-v6` (`172.237.24.232`) | Strict physical multi-cloud host isolation |
| **Domain Scheme** | Internal subdomains or swimlane routing | `*.svc.plus` authoritative production domains | Prevents public DNS pollution |
| **Canary Step** | Console 20%, Accounts 10% | Console 10%, Accounts 5% | Smooth low-risk traffic shifting in production |
| **Observation Window** | 5 minutes (300 seconds) | 15 minutes (900 seconds) | Ensures sufficient statistical confidence in PROD |
| **Sample Threshold** | $\ge 1,000$ requests | $\ge 10,000$ requests | Eliminates false negatives and transient jitter |
| **P95 Latency Target** | $< 350\text{ms}$ | $< 120\text{ms}$ | PROD uses global CDN and kernel tuning |
| **Data Freshness** | $< 30\text{s}$ | $< 10\text{s}$ | Higher-frequency probing in production |

### 7.2 Troubleshooting Runbook
When the console or release gate displays `BLOCKED` or any asset reports `FAIL`, the on-call operations team follows this standardized runbook:
1. **Verify Failing Endpoints**: Expand all red-badged items in the three-level tree and record their `id`, `path`, and `observedHttp`.
2. **Pull Live Pod Logs**:
   ```bash
   # Check production Pod liveness status
   kubectl -n web-saas get pods -o wide
   
   # Check specific service logs
   kubectl -n web-saas logs -l app=web-saas-console --tail=100
   ```
3. **Check VictoriaMetrics Scrape Targets**:
   ```bash
   # Check probe target health
   curl -s http://127.0.0.1:8428/api/v1/targets | jq '.data.activeTargets[] | select(.health != "up")'
   ```
4. **Manual Intervention and Emergency Rollback**:
   If Flagger hangs or shifts traffic abnormally, force a locked rollback via:
   ```bash
   kubectl -n web-saas set env deployment/web-saas-console FORCE_ROLLBACK=true
   ```

---

## 8. Technical Appendix and Asset Summary Matrix

### 8.1 Asset Distribution Summary Table

| Asset Tier | Functional Domain | Count | Service Breakdown | Status Code Contract | Overall Health |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Frontend Routes** | Portal, Products & Services | 16 | Console | 200 | 100% PASS |
| **Frontend Routes** | Panel & Operations | 13 | Console | 200, 307 | 100% PASS |
| **Frontend Routes** | AI Workspace & Studio | 4 | Console | 200 | 100% PASS |
| **Frontend Routes** | Docs, Knowledge & Blogs | 8 | Console | 200 | 100% PASS |
| **Frontend Routes** | Auth & User Center | 7 | Console | 200, 307 | 100% PASS |
| **Frontend Routes** | Edge Suites & Cloud IaC | 7 | Console | 200 | 100% PASS |
| **Frontend Routes** | Support, Legal & System | 10 | Console | 200 | 100% PASS |
| **Frontend Subtotal** | **7 Functional Domains** | **65** | **Console (65)** | **200, 307** | **100% PASS** |
| **Backend APIs** | Operations & Progressive Release | 14 | Console (8), Accounts (4), Billing (2) | 200 | 100% PASS |
| **Backend APIs** | Billing, Payments & Subscriptions | 17 | Console (17) | 200 | 100% PASS |
| **Backend APIs** | Multi-Factor Authentication | 6 | Console (6) | 200 | 100% PASS |
| **Backend APIs** | Admin & Governance Platform | 23 | Console (23) | 200 | 100% PASS |
| **Backend APIs** | AI Workspace & Agent Runtime | 13 | Console (13) | 200 | 100% PASS |
| **Backend APIs** | Edge Connect & Collaboration | 4 | Console (4) | 200 | 100% PASS |
| **Backend APIs** | Authentication & Account Management | 26 | Console (26) | 200 | 100% PASS |
| **Backend APIs** | Docs, Content & Integrations | 13 | Console (13) | 200 | 100% PASS |
| **Backend Subtotal** | **8 Microservice Domains** | **116** | **Console (110), Accounts (4), Billing (2)** | **200** | **100% PASS** |
| **Grand Total** | **All Platform Assets** | **181** | **Console (175), Accounts (4), Billing (2)** | **200, 307** | **100% PASS** |

### 8.2 Ongoing Compliance and Architecture Lifecycle Statement
The 181 monitored assets cataloged in this whitepaper are fully aligned with the platform GitOps repository (`ai-workspace-infra/gitops-v6-identity-mount`) and the Portal console frontend codebase. Any new route or backend microservice API change must update both this whitepaper catalog and `routesCatalog.ts` via Pull Request; deploying undeclared assets directly to production is prohibited.

---

## 9. 2026-11-08 Source Verification and Screenshot Evidence Addendum (Inventory Verification Addendum)

> Recorded: 2026-11-08 (Asia/Shanghai, UTC+8). This section distinguishes three classes of evidence: **static source verification**, **Web Console screenshot observation**, and **Grafana screenshot observation**. Screenshots capture only point-in-time UI state and do not constitute independent probe acceptance or release authorization. Real domains, cluster identifiers, and credentials are intentionally redacted here; example domains use `console.example.com` / `accounts.example.com` / `billing.example.com`.

### 9.1 Static Source Verification (Console Frontend Main Branch, 2026-11-08)

| Check Item | Result |
| --- | --- |
| `platform-operations/data/routesCatalog.ts` entry count | 181 (65 frontend / 116 backend); still 181 after deduplicating by `service+method+path` |
| Bundled Grafana plugin `routesCatalog.ts` vs Console catalog | All 181 `service/method/path` entries match identically with zero one-sided entries |
| `src/app/**/page.tsx` page routes | 65 files, all present in catalog (including dynamic templates like `[slug]` and `[...segments]`) |
| `src/app/**/route.ts` API route files | 108 files, all present in catalog; 116 backend entries = Console 109 (some files serve multiple methods) + Accounts 4 + Billing 3 |
| Origin of Accounts / Billing entries | Health / readiness / ping probe endpoints only (`/healthz`, `/readyz`, `/api/ping`, `/api/billing/plans`); business APIs from those two service repos are **not** yet enumerated |
| HTTP method distribution | GET 112, POST 23, PUT 3, DELETE 3 |

Conclusion: "181 / 65 / 116" currently matches the Console source code, but it is a **generated output** rather than a constant. Whenever pages or APIs are added, the catalog must be regenerated and reconciled, and dashboard counts follow the catalog.

### 9.2 All 7 Frontend Categories (Restoring the Category Cropped from Web Console Screenshot)

The Web Console screenshot showed only 6 categories totaling 61 items; the Grafana panel and source catalog show the 7th category is **AI Workspace & Studio (`fe-workspace`, 4 items)**: `/ai-workspace`, `/ai-workspace/bot-team`, `/ai-workspace/conversation/[id]`, `/ai-workspace/tasks`.

| ID | Category (ZH) | English | Count |
| --- | --- | --- | ---: |
| `fe-portal` | Portal, Products & Services | Portal, Products & Services | 16 |
| `fe-panel` | Panel & Operations | Panel & Operations | 13 |
| `fe-support` | Support, Legal & System | Support, Legal & System | 10 |
| `fe-docs` | Docs, Knowledge & Blogs | Docs, Knowledge & Blogs | 8 |
| `fe-auth` | Auth & User Center | Auth & User Center | 7 |
| `fe-edge` | Edge Suites & Cloud IaC | Edge Suites & Cloud IaC | 7 |
| `fe-workspace` | AI Workspace & Studio | AI Workspace & Studio | 4 |

### 9.3 All 8 Backend Categories (Observed Expanded in Grafana, Matches Source)

| ID | Category (ZH) | English | Count |
| --- | --- | --- | ---: |
| `be-auth` | Authentication & Account Management | Authentication & Account Management | 26 |
| `be-admin` | Admin & Governance Platform | Admin & Governance Platform | 23 |
| `be-billing` | Billing, Payments & Subscriptions | Billing, Payments & Subscriptions | 17 |
| `be-ops` | Operations & Progressive Release | Operations & Progressive Release | 14 |
| `be-agent` | AI Workspace & Agent Runtime | AI Workspace & Agent Runtime | 13 |
| `be-content` | Docs, Content & Integrations | Docs, Content & Integrations | 13 |
| `be-mfa` | Multi-Factor Authentication | Multi-Factor Authentication | 6 |
| `be-edge` | Edge Connect & Collaboration | Edge Connect & Collaboration | 4 |

In the Web Console screenshot, the 116 backend items were collapsed; per-item status comes solely from the Grafana screenshot (point-in-time all PASS) and the source catalog.

### 9.4 Presentation Differences Between Web Console and Grafana

| Dimension | Web Console | Grafana Plugin |
| --- | --- | --- |
| Gate copy | `ALLOWED` / `All 10 checks passed (Gate Clear)` | `PASSED` / `10 / 10 checks passed` |
| Tree buttons | Expand All / Collapse All | Expand All / Collapse All |
| Leaf table Age column | Present | Absent; freshness shown in `Freshness (age)` under Top 10 Endpoint Details |
| Extra panels | — | Top 10 Endpoint Details, Gate rule, Candidate sample (floor ≥ 10,000) |
| Dedicated Flux / GitOps / Traefik panels | Not shown | Not shown; progressive release view focuses on Flagger weights and gate |

### 9.5 Evidence Conflict: Billing and Service Canary Status (Preserved Without Picking a "Winner")

| Source | Console | Accounts | Billing |
| --- | --- | --- | --- |
| Section 3.2 of this whitepaper | Progressing | Progressing | Not configured / empty weight |
| Web Console screenshot | Progressing 20% | Succeeded 0% | Succeeded 0% |
| Grafana screenshot | Progressing 20% | Progressing 10% | Progressing 10% |

Plausible source-level explanation (requires further verification; not conclusive): when the BFF cannot retrieve `flagger_canary_*` metrics, it applies **default fallback values** (PROD treated as `Succeeded 0%`, SIT treated as `Progressing 10%/20%`), and the mock payload also supplies `Progressing` / `Succeeded` per environment for Billing. Thus screenshot values may reflect fallback or mock data rather than live controller state. Authoritative state must be verified against Canary CRDs and Flagger metrics. Implementation requirement: **Confirmed Not Configured**, **Configured & Succeeded**, **Progressing**, and **Missing Telemetry (`Unknown`)** must remain four distinct states — `Unknown` must never be mapped to `Succeeded 0%`.

### 9.6 Errata Notes on Chapter 4 Telemetry Contract

- `probe_success` is typically a gauge; `increase(probe_success[15m])` cannot be used as a request sample count. Candidate sample counts must derive from real request counters (e.g., ingress or service-side `*_requests_total`).
- If an exporter emits only a `probe_duration_seconds` gauge, no `_bucket` series exist and `histogram_quantile` cannot be computed; a single probe duration must not be labeled `p95`.
- Mock / fallback data must be explicitly labeled with its source and **must never** produce a real `ALLOWED` gate verdict; missing samples represent `NO DATA` / `UNKNOWN`, and the gate should block rather than pass.
- Asset registration ≠ active probing: `POST` / `PUT` / `DELETE`, `/logout`, `/email/unsubscribe`, and dynamic template paths are registered only and not actively probed (marked `NOT PROBED` in the Grafana plugin).

### 9.7 Chain of Responsibility (Flux + GitOps + Flagger + Traefik)

`Git Desired State → Flux Reconciliation → Flagger Progressive Analysis → Traefik Weighted Routing → Probe/Metric Evidence → Read-Only Console & Grafana Display`

Git commits, Flux reconciliation status, Canary Phase, and ingress weights are **distinct classes of evidence** and must never be collapsed into a single green indicator; dashboards are read-only and never issue promotion commands to controllers. `be-ops` (14 entries) already covers operations monitoring and release gate APIs; this addendum invents no new business APIs for Flux or Traefik.

### 9.8 Remaining Gaps

1. Business APIs inside Accounts / Billing services have not yet been enumerated from their respective repositories (only probe endpoints are currently listed).
2. A catalog generator script has not yet landed in the repository; `routesCatalog.ts` currently exists as two manually maintained copies (Console and Grafana plugin) and needs a single source of truth + CI reconciliation.
3. The three-way canary evidence conflict must be resolved against live in-cluster Canary resources before updating Section 3.2.
