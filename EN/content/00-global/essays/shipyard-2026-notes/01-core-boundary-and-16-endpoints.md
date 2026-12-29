---
title: "Shipyard 2026 Architecture Notes (1/4): Converging 925 Routes Down to 16 Core API Contracts"
description: "2026 Notes Part 1: Drawing four layer boundaries with one rule, running a zero-dependency scanner across 925 surfaces to catch 20 drifts, and locking Core API v1 to 4 groups and 16 endpoints enforced by CI guardrails."
entity: open-platform
doc_type: blog
lang: en
slug: shipyard-2026-notes-01-core-boundary-and-16-endpoints
status: published
date: 2026-12-27
updated: 2026-12-27
author: 潘海涛
category: cloud-infrastructure
series: shipyard-2026-notes
weight: 1
cover: /content/00-global/assets/cover-shipyard-surface-inventory.webp
tags:
  - shipyard
  - saas-architecture
  - openapi
  - core-api-v1
  - modularization
---
# Shipyard 2026 Architecture Notes (1/4): Converging 925 Routes Down to 16 Core API Contracts

> **Author**: Haitao Pan  
> **Series**: 2026 Engineering Notes: The Shipyard Cloud-Neutral Whitepaper & Three-Product Lineup (Part 1 of 4) · [Series Guide](README.md)

![Full 925-Surface API Inventory & Disposition Breakdown](../../assets/cover-shipyard-surface-inventory.webp)

2026 is nearly over. Sitting quietly to review a full year of commits, postmortems, and production logs, the strongest feeling wasn't "look how many features we shipped"—it was relief that I stopped near year-end and honestly subtracted.

Over the past two years, I explored multiple products on a single control plane. It began as one connectivity service, then grew to include a team private network, a cross-device AI workspace, and a docs/content site.

By mid-year the pain had become unmistakable. Every time I wanted to test a new direction, the first thing draining energy wasn't the core idea—it was duplicating and editing login, tenancy, subscriptions, navigation, homepages, and permission checks all over again.

Instead of rewriting from zero, I documented every real trade-off as we cleaned things up into the *Cloud-Neutral SaaS Platform Architecture & Evolution Whitepaper* (Shipyard). These four notes are the retrospective ledger I'm bringing into 2027.

Part 1 captures the single most important subtraction of the year.

## Line One on Page One: Never Put Product Names in the Kernel

Among small teams building multi-product SaaS, the mistake I saw most—and nearly fell into myself—is premature microservices.

Processes multiply, network hops grow, small servers run out of RAM fast, and changing a permission rule still forces three or four services to release together.

So I wrote one hard rule on page one of my notebook:

Only rules that remain true after removing *any* single product belong in the shared kernel. The kernel never branches on product names.

Filtering the entire codebase through that lens gradually converged the system into four clean layers:

- **Shared SaaS Kernel (Keel & Deck)**: Backend guards only identity/tenancy, product catalog, provisioning/entitlements, and usage/audit; frontend shell handles only layout, auth gating, host manifest resolution, and plugin rendering.
- **Product Modules**: Each product owns its own semantics for data bundles, network policies, task sessions, and so on.
- **Infrastructure Adapters (Rigging)**: Abstracts DNS, TLS, gateways, OAuth, PostgreSQL, queues, and observability behind swappable ports.
- **Product Profiles (Blueprint)**: Declarative manifests defining which modules, themes, and client entry points each host enables.

In hindsight, it's remarkably plain. Login and billing flows have no business knowing WireGuard fields or LLM model names.

## Before Editing Code, Take an X-Ray of the System

Earlier in the year I finished changes only to discover forgotten legacy entry points afterward—simply because I leaned too much on intuition.

In the second half, I built a zero-dependency scanner covering frontend pages, BFFs, Go backend APIs, edge routes, webhooks, MCP tools, and read-only database contracts.

The day the scan finished, I actually exhaled:

- The core 7-repo baseline totaled **757** surface entries.
- Adding 3 extended interface surfaces pushed the total to **925**.
- On its very first run, the script automatically flagged **20** cross-repo boundary drifts.

What I circled in red ink was where the 295 backend endpoints were headed:

| Disposition | Count | Margin Note |
| --- | --- | --- |
| Converge into Core API v1 | **69** | Truly reusable cross-product contracts |
| Keep inside Product Modules | **71** | Business endpoints belonging to specific products |
| Gradually drain & retire | **144** | Legacy surface left over from earlier phases |
| Health checks & probes | **11** | Runtime observability endpoints |

Seeing that table made everything click: I wasn't staring at an unmanageable monster. I just needed to lock down those 69 genuine core contracts and methodically retire the 144 old baggage endpoints.

## The Tightest Contract Lock of the Year: 4 Groups, 16 Endpoints

![Three-Layer Call Surface Isolation & Strict 4-Group Contract](../../assets/cover-shipyard-core-endpoints.webp)

With the inventory clear, I froze Core API v1 in `shipyard-kit/accounts` using OpenAPI 3.1.0.

The entire core contract keeps only 4 groups and 16 endpoints—not a single extra endpoint gets squeezed in:

1. **Identity & Tenant (6 endpoints)**: JWKS, principal context, tenant list, tenant switch, member list, and S2S introspection.
2. **Catalog (3 endpoints)**: Pure product and capability catalog—zero prices, zero channel SKUs.
3. **Provisioning & Entitlements (4 endpoints)**: Query, check, idempotent grant, and revoke—enforcing monotonically increasing `decision_version`.
4. **Usage & Audit (3 endpoints)**: Batch idempotent usage and audit event reporting preserving source, unit, timestamp, and request ID.

Alongside it sit three iron rules proven repeatedly this year:

Stripe price IDs, Apple product IDs, VPN protocol fields, and LLM model names are strictly banned from Core decision fields.

Three call surfaces stay strictly isolated: same-origin browser calls hit `/api/*`, clients and products hit `/v1/*` (OIDC JWT), and internal services hit `/v1/internal/*`.

Write endpoints mandate idempotency keys and `409` conflict semantics so out-of-order stale events can never overwrite newer revocations.

Most importantly, I stopped trusting "rules written in docs." We embedded the YAML spec straight into a Go contract test wired into CI—try sneaking anything extra into Core and the pipeline blocks you immediately.

## Once the Foundation Quiets Down, All Three Products Get Lighter

Funny enough, the moment the bottom layer shrank to 16 endpoints, the three products sitting above it each snapped into sharp focus:

- **XConnect** can stay peacefully minimal—serving individual connectivity, subscriptions, and remaining bandwidth.
- **XConnect-Zero** can evolve team private networking and policy revocation independently without cluttering consumer UX.
- **XWorkMate / AI Workspace** can confidently adopt new models and knowledge sources, focusing on tasks and citation traceability.

All three share the same Shipyard foundation, yet each can be understood, evolved, and retired on its own.

If you're tidying up your own repos at year-end, resist rushing into next year's feature roadmap. Spend one weekend scanning your entire surface area first—you may discover the real kernel is only a few dozen endpoints too.

Part 2 records what our hardware budget taught me: how static/dynamic separation and instant rollback kept multi-product releases steady all year on a tiny 2-core, 3.8 GiB machine.

---

**Original Notes & Repositories**

- Full Whitepaper (`shipyard-kit/knowledge`): [cloud-neutral-saas-architecture-whitepaper.zh.md](https://github.com/shipyard-kit/knowledge/blob/main/docs/whitepapers/cloud-neutral-saas-architecture-whitepaper.zh.md)
- Open-Source Organization: [github.com/shipyard-kit](https://github.com/shipyard-kit)
- Next: [Everyone Pushed All-In Cloud; I Ran Multi-Product Releases All Year on a 2-Core 3.8 GiB Box](02-hybrid-vps-edge-and-fallback.md)
