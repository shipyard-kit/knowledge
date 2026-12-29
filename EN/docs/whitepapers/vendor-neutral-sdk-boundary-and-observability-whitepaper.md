---
title: Vendor-Neutral SDK Boundary, Unified Observability & Feature Flag Architecture Whitepaper
description: Defines SDK dependency boundaries for business cores, clients, and gateways, explains OpenTelemetry telemetry collection and OpenFeature remote evaluation, and separates verification of field transforms and progressive rollbacks.
entity: open-platform
doc_type: whitepaper
slug: vendor-neutral-sdk-boundary-and-observability-whitepaper
lang: en
date: 2026-12-28T00:00:00+08:00
author: 潘海涛
category: architecture-standard
status: published
updated: 2026-12-28
tags:
  - whitepaper
  - architecture-standard
  - vendor-neutral
  - opentelemetry
  - otlp
  - openfeature
  - ofrep
  - fluxgate
  - observability
  - guance
---

# Vendor-Neutral SDK Boundary, Unified Observability & Feature Flag Architecture Whitepaper

> Sections 2–4 define the general standard. Sections 5–7 preserve project merge records, local verifications, and integration examples as of 2026-12-28. Section 8 lists acceptance steps. Production deployments, live ingestion, and rollback outcomes must each be verified separately per target environment.

---

## 1. Background, Goals, and Scope

### 1.1 Problem Statement

As systems evolve across multiple services, clients, and clouds, importing observability or feature-flag vendor SDKs directly into business applications creates durable architectural risks:

- **Deep core lock-in**: Vendor-specific types, token semantics, and initialization logic permeate business code and shared libraries, making backend swaps or self-hosting prohibitively expensive.
- **Client bloat & silent egress**: Loading vendor SDKs or remote scripts directly inside browser bundles, mobile apps, or desktop clients increases bundle size and startup cost while introducing implicit dependencies and outbound traffic even when disabled or unauthorized.
- **Disabling config ≠ removing dependency**: Turning off a vendor SDK via a runtime flag does not remove it from build outputs, transitive dependency graphs, or SBOMs, nor does it shrink the supply-chain attack surface.
- **Coupled failure domains**: When telemetry export, flag evaluation, navigation redirects, and canary lane selection share one vendor pipeline or release cycle, a single outage entangles business rollbacks.

### 1.2 Core Goals

This whitepaper codifies our cross-repository governance work into a uniform baseline for all core projects:

1. Establish **protocol-first, vendor-neutral** defaults across 13 technical domains.
2. Enforce the hard boundary of **zero vendor SDKs in the core**, plus the sole lawful placement when a vendor SDK is strictly required.
3. Standardize in-process instrumentation, dual build modes (compile-time stripping), and safe runtime degradation contracts.
4. Archive PR merge evidence, Skill specifications, automated artifact verification tooling, and local validation results from this cycle.
5. Using Guance (Observability Cloud) as the example, show how neutral signals, vendor field transforms, and target dashboards are verified independently.

### 1.3 Applicability

This standard applies to the following artifacts across all core projects:

- Business application cores and backend services (e.g., `Accounts`)
- Shared libraries, common SDKs, and code-generated bindings
- Web consoles, frontend static assets, and browser bundles (e.g., `Portal`)
- Mobile and desktop client release packages
- Gateway cores and default build artifacts (including `FluxGate`'s default binary and default container image)

---

## 2. Unified Technical Standards Baseline

Select from the 13 items below according to responsibility. **OTel Collector and FluxGate are the project's chosen implementations** for telemetry processing and traffic governance, respectively. When swapping implementations, open protocols and field semantics on the business side must remain unchanged.

| Technical Domain | Default Standard | Responsibility & Boundary |
| --- | --- | --- |
| Application telemetry | OpenTelemetry SDK | Capture inbound HTTP (e.g., Gin), SQL, outbound HTTP, and async task calls in-process |
| Telemetry transport | [OTLP](https://opentelemetry.io/docs/specs/otlp/) | Uniformly transport metrics, logs, and traces |
| Telemetry semantics | [Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/) | Standardize resource attributes, span names, metric names, and units |
| Context propagation | [W3C Trace Context](https://www.w3.org/TR/trace-context/) | Propagate cross-service trace context via `traceparent` and optional `tracestate` |
| Feature flags | [OpenFeature + OFREP](https://openfeature.dev/specification/appendix-c/) | OpenFeature SDK exposes typed evaluation APIs and defaults; Provider evaluates remotely over OFREP |
| Central telemetry pipeline | OTel Collector | Receive, filter, redact, aggregate, and fan out exports; declare field transforms strictly in vendor branches |
| Proxy & traffic governance | Optional FluxGate plugin | FluxGate handles proxying, scheduling, and canary splits; vendor adapter plugins ship separately and opt-in |
| Metrics compatibility | OpenMetrics | Expose metrics in an open format for Prometheus and compatible scrapers |
| HTTP API | OpenAPI | Describe HTTP paths, operations, requests, and responses for contract verification |
| RPC | gRPC + Protobuf | Define messages/services in Protobuf and execute cross-language RPC with gRPC |
| Async events | CloudEvents | Standardize event envelopes (source, type, ID); propagate trace context per transport binding |
| Identity & auth | OIDC + OAuth 2.0 | OIDC authenticates user identity; OAuth 2.0 bounds delegated access scopes |
| Transport security | TLS / mTLS | TLS encrypts transport and authenticates servers; use mTLS where mutual identity is required |

---

## 3. Unified Reference Architecture & Mandatory Boundaries

### 3.1 Overall Architecture Topology

```mermaid
flowchart TB
    A["Business Application Core"]
    A --> B["OpenTelemetry SDK"]
    A --> C["OpenFeature SDK"]
    B -->|"OTLP"| D["OTel Collector"]
    C -->|"OFREP"| E["FluxGate"]
    D --> F["Neutral Telemetry Storage"]
    D --> G["Optional Vendor Field Transform (Declarative Collector Config)"]
    G --> H["Guance / Other Platforms"]
    E --> I["Traffic Scheduling & Canary Routing"]
    E -.-> J["Optional Vendor Plugin (Standalone Artifact)"]
    J --> K["GFeature / Flagship / Other Backends"]
    I --> L["Stable"]
    I --> M["Canary"]
```

**Telemetry pipeline**: accepts only neutral signals from applications. Collector writes redacted signals to neutral storage and runs [declarative field transforms](https://opentelemetry.io/docs/collector/transforming-telemetry/) on an isolated exporter branch when enabled. Disabling that exporter must leave neutral storage ingesting continuously.

**Flag evaluation & traffic governance**: governed independently by evaluation APIs and routing policies. The OpenFeature SDK issues OFREP evaluation requests through its Provider; Stable and Canary are routing targets. Origins enforce authentication and authorization, while FluxGate may route based on policy-evaluated results. Only when standard protocols cannot satisfy a requirement may a vendor SDK enter via the standalone extension shown as a dashed line.

### 3.2 Five Mandatory Constraints (Non-Waivable)

1. **No vendor SDKs in core paths**: Vendor SDKs are prohibited inside business cores, shared libraries, clients (Web / mobile / desktop), and default FluxGate artifacts. **Transitive dependencies, generated bindings, bundled binaries, external agent injection, dynamic imports, remote script tags, and runtime injection are equivalent to direct imports.** Disabling via config does not count as removing the dependency.
2. **Neutral SDKs must support compile-time stripping and runtime shutoff**: Every supported target platform must provide a documented compile-time option (e.g., a Go build tag) that compiles out the neutral SDK completely behind a no-op interface. When disabled at runtime or when an exporter fails, business behavior and return values must be unaffected, with no fallback to any vendor tracer.
3. **Collector isolates declarative vendor field transforms**: Vendor-specific metric names, attribute mappings, and aggregations must live exclusively in an independently toggled OTel Collector export transform branch defined declaratively — never leaking back into application instrumentation semantics.
4. **The sole lawful home for a vendor SDK is an optional FluxGate extension**: When a real protocol gap forces vendor SDK adoption, it may only be built, versioned, packaged, and released separately as an optional FluxGate extension. Default FluxGate binaries and images must build and run without it. Wrapping "platform adapters," renamed shims, or conditional toggles inside core repositories does not satisfy this rule.
5. **Four independent rollback domains**: Telemetry export, feature-flag evaluation, frontend navigation redirects, and traffic lane selection (Stable / Canary) must each support **independent rollback**. Failure in any one path (e.g., Guance export outage or flag platform timeout) must not block normal operation or rollback of the other three.

```mermaid
flowchart LR
    subgraph RB["Four Independent Rollback Domains"]
        R1["Telemetry Domain<br/>OTLP / Collector Export"]
        R2["Flag Evaluation Domain<br/>OFREP / Default Fallback"]
        R3["Navigation Redirect Domain<br/>Frontend Route Toggle"]
        R4["Lane Selection Domain<br/>Stable / Canary Split"]
    end
    R1 -. "Failure does not block" .-> R2
    R2 -. "Failure does not block" .-> R3
    R3 -. "Failure does not block" .-> R4
```

---

## 4. In-Process Instrumentation, Dual Build Modes & Flag Evaluation

### 4.1 Why In-Process Neutral Instrumentation Remains Mandatory

Proxy layers (like FluxGate) observe only network boundaries and cannot reconstruct in-process function calls, SQL execution, internal retries, or async task context. Business cores therefore retain neutral OpenTelemetry SDK instrumentation covering:

- Web framework request spans (e.g., Gin middleware)
- Database driver spans (e.g., `database/sql`)
- Outbound HTTP calls with W3C Trace Context injection
- Async producer/consumer span links or context propagation

Equivalent principles apply to Node.js / TypeScript, Rust, Python, and other stacks.

### 4.2 Compile-Time Stripping & Runtime Degradation Contract

| Runtime Mode | Build State | Config State | Expected Behavior |
| --- | --- | --- | --- |
| `compile-out` (default / minimal artifact) | OTel SDK excluded (no-op impl) | Any | Dependency graph & binary metadata free of OTel/vendor SDKs; zero export attempts; identical business results |
| `runtime-off` (full artifact, capture off) | OTel SDK included | Disabled | Normal business behavior; no export connections established; no vendor tracer activated |
| `exporter-fail` (unreachable backend) | OTel SDK included | Enabled | Bounded timeouts and dropped exports; never blocks business requests, flag evaluation, or routing |
| `enabled-healthy` (normal operation) | OTel SDK included | Enabled | Continuous parent-child or link context across HTTP / SQL / async tasks; zero secret leakage |

Verify OpenFeature SDK and OFREP Provider separately under both compile-time stripping and runtime shutoff. In both modes, callers must receive strongly typed safe defaults without initiating remote evaluation requests. Disabling telemetry must leave enabled flag evaluations operating normally.

### 4.3 OpenFeature + OFREP Security & Evaluation Standard

- **Protocol, not vendor SDK**: Clients and services use only the OpenFeature client + OFREP Provider with explicit strongly typed defaults.
- **Trusted server-derived identity**: Forbid clients from spoofing or overriding evaluation identity; evaluation context must be derived by a trusted server from the authenticated session.
- **Separate evaluation from authorization**: Feature flags govern visibility and rollout paths only — never replace RBAC, OIDC, or business authorization checks.
- **Least-privilege credentials & bounded timeouts**: Any optional FluxGate vendor extension must be explicitly opted into per route or pool, configured with bounded timeouts, and hold least-privilege credentials strictly off-client.
- **Six-state verification matrix**: Test Provider fallback across all six states: **absent**, **disabled**, **healthy**, **timed-out**, **malformed**, and **unavailable**.

---

## 5. Project PR Merge & Repository Governance Records

The table below preserves the four source changes and `main`-branch verifications recorded in [Whitepaper v1 PR #547](https://github.com/shipyard-kit/knowledge/pull/547).

| Repository & PR | Merge SHA | Core Deliverable | Status |
| --- | --- | --- | --- |
| [Accounts #440](https://github.com/shipyard-kit/accounts/pull/440) | `26c181ea` | Removed `dd-trace-go`; implemented OpenTelemetry dual build modes (on / stripped) | Merged; `AGENTS.md` read back from `main` |
| [Portal #727](https://github.com/shipyard-kit/portal/pull/727) | `704ee0e0` | Removed browser-side GFeature SDK, eliminating client vendor dependency | Merged; `AGENTS.md` read back from `main` |
| [FluxGate #33](https://github.com/shipyard-platform/fluxgate/pull/33) | `cda416cc` | Added optional OFREP canary routing; default build remains neutral | Merged; `AGENTS.md` read back from `main` |
| [Core Skills #91](https://github.com/shipyard-products/xworkspace-core-skills/pull/91) | `fd0f7d0e` | Codified standard, Skill, artifact check script, and OTel Collector transform example | Merged |

> **Note**: The merge SHAs above confirm source integration on `main`, **not that the resulting artifacts have been promoted to or accepted in production**.

---

## 6. Skill Ecosystem, Review Procedure & Local Verification

### 6.1 Codified Assets

- [General SDK Boundary Skill (`vendor-neutral-sdk-boundary/SKILL.md`)](https://github.com/shipyard-products/xworkspace-core-skills/blob/main/skills/engineering-standards/vendor-neutral-sdk-boundary/SKILL.md)
- [Project Constraint Template (`references/vendor-neutral-sdk-boundary.md`)](https://github.com/shipyard-products/xworkspace-core-skills/blob/main/skills/engineering-standards/references/vendor-neutral-sdk-boundary.md)
- [OTel Collector Guance Transform Example (`gfeature-metrics.yaml`)](https://github.com/shipyard-products/xworkspace-core-skills/blob/main/skills/operations-management/unified-observability-architecture/examples/gfeature-metrics.yaml)
- Use this Skill during PR reviews, new dependency audits, and release artifact checks.

### 6.2 Per-Language Dependency & Artifact Inspection

When reviewing suspect dependencies, distinguish "tool/test references and protocol strings" from "real executable dependencies," tracing all the way to the shipped artifact:

- **Go**: Compare `go list -deps` production entrypoints with build tags enabled vs. disabled, and inspect final binary metadata using `go version -m`.
- **Rust**: Compare `cargo tree --locked -e normal,features` for release vs. minimal builds; inspect container layers and dynamic libraries.
- **Web / Node.js**: Inspect production dependency graphs, server bundles, browser chunks, and actual browser network requests (including post-consent lazy-loaded remote script tags).
- **Mobile / Desktop / Managed Runtimes**: Audit resolved release dependencies, native plugins, archive bundles, and process launch flags per target platform.

### 6.3 Automated Go Artifact Checker

The `vendor-neutral-sdk-boundary` Skill ships a Go dual-artifact checker comparing on/off binaries built from the same clean checkout:

```sh
python3 scripts/check_go_builds.py /path/to/otel-on /path/to/otel-off --deny example.org/provider/sdk
```

> **Scope disclaimer**: This script checks Go build metadata, OTel SDK module boundaries, and a known deny-list of vendor prefixes (extensible via repeated `--deny`). It cannot exhaustively detect every vendor, renamed package, external agent injection, or stripped binary, nor prove runtime behavior on its own; missing evidence is treated as failure and requires source plus runtime packet/traffic corroboration.

### 6.4 Archived Local Verification Results (v1)

| Verification Item | Result | Notes |
| --- | --- | --- |
| Skill installation | PASS | `vendor-neutral-sdk-boundary` installed locally |
| Unit tests | PASS (14 tests) | Covered boundary checks and related logic |
| Accounts dual-artifact dependency check | PASS | Verified OTel on vs. stripped dependency boundaries |
| OTel Collector local OTLP transform test | PASS (3 consecutive runs) | Tested local OTLP ingest & declarative transforms on OTel Collector `0.167.0` |

---

## 7. Integration Example & Evidence Scope (Guance)

### 7.1 Verified Metric Transform Capability

Version 1 recorded three local OTLP transform tests on OTel Collector `0.167.0`. The vendor names below belong exclusively to the Guance exporter branch; business instrumentation and neutral storage must retain neutral names:

- `gfeature.evaluations` (evaluation count)
- `gfeature.evaluation.duration` (evaluation latency)
- `gfeature.outcome` (evaluation outcome category)

This example uses `delta` temporality to record per-window increments.

### 7.2 Official Guance Correlation Requirements

Per the [Guance server-side chart documentation](https://docs.guance.com/en/feature-flags/flag-details/), evaluation volume can be aggregated by incremental count. Analyzing business error rates and latency additionally requires walking parent-child links from the `gfeature.evaluate` span in the same trace back to the business ingress span. Evaluation latency and ingress request latency must be verified separately.

Applications emit neutral evaluation spans preserving parent-child links to ingress spans. Collector maps span names and attributes only at the vendor exporter. If ingress spans or trace links are missing, add neutral instrumentation first — never infer call relationships by renaming metrics.

### 7.3 From Local Records to Target Environment Acceptance

| Object | Existing Evidence | Still Required in Target Environment |
| --- | --- | --- |
| Source & artifacts | Merge records in Section 5 | Map running artifact digests to build commits; inspect actually loaded dependencies |
| Services & clients | Accounts dual-build check; Portal browser dependency change | For a single evaluation, verify server counts, outcome categories, and per-flag client latency |
| Collector | Local declarative transform test | Verify running config version and matching sample batches across neutral store and optional exporter |
| Target dashboard | Platform-defined correlation rules | Verify ingested records, evaluation volume, error rate, ingress latency, and linked traces |

## 8. Production Promotion Roadmap & Acceptance Checklist

```mermaid
flowchart LR
    P1["Phase 1: Verify Source & Local Artifacts"]
    P2["Phase 2: Add Metrics & Dimensions<br/>Neutral Eval Metrics & Per-Flag Latency"]
    P3["Phase 3: Deploy Collector Exporter<br/>Enable Declarative Transform Branch"]
    P4["Phase 4: Promote & Accept New Artifacts<br/>Target Dashboards & Independent Rollback Drills"]
    P1 --> P2 --> P3 --> P4
```

### Production Acceptance Gate Checklist

Select one traceable evaluation and record environment, artifact digest, config version, and time window. Cross-check all items below inside that same window; leave items without evidence unchecked.

- [ ] **Artifacts & toggles**. Audit dependency and runtime-load records across business cores, shared libraries, client packages, and default FluxGate artifacts to confirm zero vendor SDKs. Test full build, stripped build, and runtime-off modes for neutral SDKs separately.
- [ ] **Core emits neutral signals only**. Inspect OTLP samples at the Collector ingress. Services and clients record evaluation counts, outcomes, per-flag latency, and evaluation spans linked to ingress spans, excluding vendor fields, secrets, and unbounded dimensions.
- [ ] **Collector transforms**. Compare the same batch in neutral storage vs. the vendor exporter. Vendor fields (e.g., `gfeature.*`) appear only in the latter, with Trace ID, Span ID, and parent-child links intact. Re-check neutral writes after disabling the transform branch.
- [ ] **Target platform**. Verify evaluation results, telemetry ingestion, and chart rendering independently. Check evaluation volume, error rate, and ingress request latency — never assume dashboard ingestion from evaluation success alone.
- [ ] **Independent rollback**. Toggle one domain at a time: disable telemetry export, disable OFREP Provider and verify safe defaults, restore original navigation redirects, and switch the lane back to Stable. Confirm the other three remain independently controllable each time and record recovery results.

---

## 9. Appendix: References & Project `AGENTS.md` Summary

### 9.1 External Open Standards & Official Docs

- [OpenTelemetry OTLP Specification](https://opentelemetry.io/docs/specs/otlp/)
- [OpenTelemetry Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/)
- [W3C Trace Context Specification](https://www.w3.org/TR/trace-context/)
- [OpenFeature OFREP Specification (Appendix C)](https://openfeature.dev/specification/appendix-c/)
- [Guance Official Docs: Feature Flags Details](https://docs.guance.com/en/feature-flags/flag-details/)

### 9.2 Internal Related Docs & PR Baseline

- [Accounts PR #440](https://github.com/shipyard-kit/accounts/pull/440) (`26c181ea`)
- [Portal PR #727](https://github.com/shipyard-kit/portal/pull/727) (`704ee0e0`)
- [FluxGate PR #33](https://github.com/shipyard-platform/fluxgate/pull/33) (`cda416cc`)
- [Core Skills PR #91](https://github.com/shipyard-products/xworkspace-core-skills/pull/91) (`fd0f7d0e`)
- [OpenFeature & OFREP Gateway Whitepaper](openfeature-ofrep-feature-flag-gateway-whitepaper.md) (trusted context, backend routing, and client degradation)
- [K3s Core Infrastructure & Business Observability Whitepaper](k3s-core-observability-whitepaper.md)
- [Feature Environments, Full-Link Traffic Lanes & Progressive Delivery](feature-environments-traffic-lanes-k3s-whitepaper.md)

### 9.3 Minimal `AGENTS.md` Rollout Summary

When adopting into each business repository's `AGENTS.md`, state at least these five points (full template in Core Skills at `references/vendor-neutral-sdk-boundary.md`):

1. **Prohibited dependency boundary**: Explicitly forbid vendor SDKs inside cores, shared libraries, clients, and default gateway artifacts.
2. **Neutral contract & compile flags**: Document the project's OTel / OFREP flag names, build commands, and no-op defaults.
3. **Supported artifact inventory**: List build outputs, container images, and client bundles requiring separate checks.
4. **Required verifications**: Dual-build diff, runtime-off test, six-state Provider fallback, and identity anti-spoofing check.
5. **Independent rollback instructions**: Record separate rollback entrypoints for telemetry, flag evaluation, navigation redirects, and lane selection.
