---
title: XConnect VPS and Cloudflare Hybrid Traffic Routing Whitepaper
description: Using XConnect as an example, describes VPS ingress, public traffic offloading, full-featured Portal fallback, and GitOps delivery.
entity: xconnect
doc_type: whitepaper
lang: en
slug: xconnect-vps-cloudflare-hybrid-whitepaper
status: review-draft
date: 2026-12-03
category: reference
tags:
- xconnect
- fluxgate
- cloudflare
- gitops
- networking
version: '0.1'
---

# XConnect VPS and Cloudflare Hybrid Traffic Routing Whitepaper

## Purpose and Scope

Using `xconnect.svc.plus` as an example, offload public stateless requests to Cloudflare Pages or Workers while retaining the full-featured Portal on the VPS. Accounts, subscriptions, payments, and database interactions remain handled by the existing services. `console.svc.plus` is the main platform site; XConnect is an independent product domain.

## Target Topology

```text
Browser → xconnect.svc.plus → VPS Traefik
  ├─ Accounts, login, subscriptions, payments, and APIs → web-saas-console → Accounts / Billing
  └─ Explicitly matched public GET / HEAD → VPS Fluxgate
       ├─ Static homepage and matched static assets → Cloudflare Pages
       ├─ Public paths requiring dynamic rendering → public SSR Worker
       └─ Cloud upstream failure → VPS web-saas-console
           Traefik falls back to the VPS Portal if Fluxgate fails
```

Domain ingress is located on the VPS. `frontend-router` is retained as a path dispatch component for other deployment topologies; XConnect's target chain uses Fluxgate to reach cloud upstreams directly. The full-featured Portal on the VPS remains resident to serve both the main site and XConnect. `/panel`, `/panel/subscription`, login, payment callbacks, and state-mutating APIs are excluded from public traffic offloading.

## Routing and Asset Contract

The VPS internally rewrites the homepage path `/` to `/products/xconnect`. The Pages artifact serves the same path without a trailing slash so redirects do not change the URL shown to users. HTML, CSS, JS, fonts, and images for static pages should be verified as a single release version; route only assets confirmed to belong to the page to Pages so files referenced by the main site and user center are not misrouted. Retries and fallbacks for read-only requests are restricted to safely replayable methods; responses that have already started streaming to the client must not be replayed.

## Two-Layer Fallback

1. Fluxgate detects connection errors, timeouts, quota limits, and agreed error status codes from Pages or Workers, and falls back to the VPS Portal when replayability conditions are met.
2. Traefik falls back to the Portal service when Fluxgate is unavailable or returns a configured gateway error.

Fallback behavior should be verified using isolated candidate routes with injected faults covering homepage content, static assets, query parameters, and `Host` preservation. When a single VPS host is unavailable, neither fallback layer can provide availability; cross-host disaster recovery is a separate workstream.

## Delivery and Identity

The Portal builds the public homepage, and site copy comes from a pinned Knowledge commit. Pages build artifacts and their source commit should be recorded; account credentials are injected only at runtime via Vault and never committed to Git. GitOps stores environment routes, non-sensitive references, and versions, and Flux reconciles the target state. The Fluxgate image is produced by its service repository CI and pinned by digest. Vault roles and policies are applied through a controlled execution entrypoint.

## Current Status and Evidence (2026-12-03)

- The self-hosted Portal already serves the product domain; the homepage and unauthenticated user-center redirects have previously passed public-internet verification.
- Independent Pages has been published, and `/products/xconnect` previously returned `200` and contained the specified Knowledge guide link.
- Fluxgate status-code and upstream-error fallback code has been merged, but production image, timeout, and error-response fallback still need item-by-item live verification.
- After GitOps #1069 was merged, the homepage returned `404` during Flux reconciliation. That change was reverted via #1074; convergence of the revert and the root cause of the failure still need verification. PR merge, Pod Ready, or config presence must never be treated as traffic acceptance.
- The standalone three-page image and Helm Chart remain optional alternatives; the current goal is a shared full-featured Portal without deploying an independent resident product Pod.

### 2026-12-04 Live Re-check

- For `xconnect.svc.plus`, the homepage, user center, and subscription page are routed directly from Traefik to the VPS Portal. Traefik rewrites the homepage to `/products/xconnect`. Live testing confirmed the main site `console.svc.plus` homepage hits Pages via Fluxgate.
- Testing Fluxgate directly on the VPS with `Host: xconnect.svc.plus`: `/` returned `404`, while `/products/xconnect` returned `200` and hit `xconnect_pages`. This pinpointed a rule gap when the root path is handed directly to Fluxgate. If public path offloading is enabled, homepage rewriting must be preserved, and Traefik fallback when Fluxgate returns `404` must be verified in isolation.
- Traefik has Prometheus metrics enabled. Tracing configuration for Fluxgate and Portal/Accounts/Billing is disabled, and DataKit has no ready collection endpoint. Initial APM will use OpenTelemetry SDK/OTLP in SIT.

## Acceptance Sequence

First verify all three pages on mobile and desktop, real authenticated sessions, and subscription/payment callbacks. Next verify the standalone Pages homepage and all of its assets. Then verify normal Fluxgate offloading, cloud-failure fallback, and Traefik-to-Portal secondary fallback on isolated routes. Only when production public paths have an actual offloading need should gradual enablement be scheduled alongside main-site regression checks. Separately record request timestamp, entrypoint, version, upstream, status code, asset completeness, and fallback result. Use isolated verification routes for fault injection.

## References

- [Cloud-Neutral SaaS Platform Architecture and Evolution Whitepaper](cloud-neutral-saas-architecture-whitepaper.md)
## Acceptance Sequence

First verify all three pages on mobile and desktop, real authenticated sessions, and subscription/payment callbacks. Next verify the standalone Pages homepage and all of its assets. Then verify normal Fluxgate offloading, cloud-failure fallback, and Traefik-to-Portal secondary fallback on isolated routes, and finally open up production public paths gradually while running main-site regression checks. Separately record request timestamp, entrypoint, version, upstream, status code, asset completeness, and fallback result; do not use production business write operations for fault injection.

## References

- [Production Hybrid Topology](https://github.com/ai-workspace-infra/gitops/blob/main/topology/prod/hybrid/runtime-topology.yaml)
- [XConnect Routing PR #1069](https://github.com/ai-workspace-infra/gitops/pull/1069)
- [Homepage Recovery PR #1074](https://github.com/ai-workspace-infra/gitops/pull/1074)
- [Fluxgate Fallback Fix #14](https://github.com/ai-workspace-xstream/fluxgate/pull/14)
- [Standalone Pages Artifact #577](https://github.com/ai-workspace-services/portal/pull/577)
