---
title: "Shipyard 2026 Architecture Notes (2/4): Stable Multi-Product Operations on a 2C4G Host + Edge Hybrid"
description: "2026 Notes Part 2: Holding static/dynamic separation on a 2 vCPU / 3.8 GiB primary cluster with the 5.4 MiB Rust gateway Fluxgate, ephemeral Cloud Run Mode A previews, and pinning SMTP firmly to the VPS."
entity: xconnect
doc_type: blog
lang: en
slug: shipyard-2026-notes-02-hybrid-vps-edge-and-fallback
status: published
date: 2026-12-27
updated: 2026-12-27
author: 潘海涛
category: cloud-infrastructure
series: shipyard-2026-notes
weight: 2
cover: /content/00-global/assets/cover-shipyard-hybrid-vps.webp
tags:
  - shipyard
  - fluxgate
  - cloudflare-pages
  - cloud-run
  - vps
  - xconnect
  - xconnect-zero
---
# Shipyard 2026 Architecture Notes (2/4): Stable Multi-Product Operations on a 2C4G Host + Edge Hybrid

> **Author**: Haitao Pan  
> **Series**: 2026 Engineering Notes: The Shipyard Cloud-Neutral Whitepaper & Three-Product Lineup (Part 2 of 4) · [Series Guide](README.md)

![Shipyard 2026 Hybrid Delivery & Small-Host Steady State](../../assets/cover-shipyard-hybrid-vps.webp)

Flipping back through 2026 ops logs, there's one pair of numbers I love keeping pinned in my notebook as a reminder.

Throughout the year, our primary production cluster `prod-k3s-v6` stayed at **2 vCPU and 3.8 GiB RAM**. Running the database, console, accounts, billing, proxy control plane, gateway, and collectors left only a few hundred megabytes free most days.

Tight resources actually force better decisions. They made me ask three questions all year long: which traffic should never touch the VPS, what must never leave the VPS, and when the cloud edge hiccups, can you fall back to origin in seconds?

## Lesson One: The Edge Can Be Fast, Provided You Survive Turning It Off

Plenty of peers talked about going 100% Serverless in 2026. My own experiments left me a bit more conservative. Cloudflare Pages and lightweight Workers are great—yet in my notes, they only offload anonymous, replay-safe public traffic and never become the single source of truth.

Our three static offloads split cleanly:

- Main brand site and marketing product pages → Cloudflare Pages (`ai-workspace-portal-prod`).
- Standalone product landing pages → `xconnect-product-pages`.
- Docs, blogs, and ebooks → `content-service-edge` and `xworktech-content-pages`.

The payoff was concrete: the 3.8 GiB VPS spent zero extra megabytes on static rendering while visitors got global edge speed.

Yet one redline never broke all year: **anything involving identity, primary database writes, or SMTP transactional email stays pinned to the VPS.**

Signup codes, email verification, password resets, mail preferences, and unsubscribes—I'll happily trade a few dozen milliseconds rather than gamble on edge-runtime compatibility. The moment a user doesn't receive a verification code, a blazing-fast homepage means nothing.

## Lesson Two: A 5.4 MiB Rust Thin Gateway as the Master Switch

Keeping both cloud edge and local origin alive calls for a tiny, obedient traffic valve in between.

In 2026 we built **Fluxgate** in Rust and Pingora. Cold-start memory sits around **5.4 MiB**, with 5-second hot reloads for route weights.

During normal operation, public static routes point to Cloudflare Pages. Whenever an edge rule misfires, cache misbehaves, or we want to verify origin directly, flipping upstream weights back to 0 and 100 smoothly returns traffic to `web-saas-console` on the VPS within seconds.

Having the confidence to snap back to origin anytime feels far more reassuring than chasing trendy architecture diagrams.

## Lesson Three: Shipping Canaries With Only a Few Hundred MB Free

Deploying on a tiny box fails fastest when old container, new container, and probes pile up in memory simultaneously.

In the second half of the year we settled on a workflow the whitepaper calls **Cloud Run Mode A Elastic Pre-Promotion Offload**:

1. Every new image pins an immutable SHA digest—`latest` is banned year-round.
2. Spin up a pay-per-use temporary Cloud Run preview (`min=0, max=1`) to run read-only probes validating boot, routing, and health checks.
3. The instant probes pass, **destroy** the preview instance immediately and confirm zero leftovers by script.
4. Only then return to the 3.8 GiB VPS to run a single-service serial Flagger Canary, scaling canary replicas straight back to 0 afterward.

Two real gotchas worth noting so nobody else steps in them:

Cloud Run's outer gateway intercepts `/healthz` and returns 404—probe `/api/ping` for health instead.

Also, when verifying local VPS fallback, never test solely from your own laptop running a proxy—SNI can quietly detour requests through Cloudflare, creating a false sense that you verified origin. SSH into the VPS and run `curl --resolve <domain>:443:127.0.0.1` for real proof.

## Those Fallback Notes Quietly Carried Two Connectivity Products

Looking back, both connectivity products ran calmly largely thanks to that "plan the exit first" habit.

First is consumer-facing **XConnect** (`xconnect.svc.plus`), trimmed to a tight Allowlist so mobile visitors immediately see downloads, subscriptions, and remaining bandwidth. Even if the public routing layer hiccups, falling back to the VPS still lets users sign in, check quota, and renew.

Second is team-oriented **XConnect-Zero**, pulled in only when teams need private docs and internal resources.

All year it defended one principle: **network reachability does not equal business authorization.** Even when the tunnel is open, the document service independently checks permissions; once an admin revokes network access, queued jobs may never bypass policy to auto-retry.

Looking back at that 2-core, 3.8 GiB box at year-end, I'm genuinely grateful for it. Without a tight budget, I probably wouldn't have forced out so many frugal, rock-solid fallbacks in 2026.

Part 3 steps back into frontend code: declarative plugin sidebars, Git/JSON homepage templates, and two Next.js 16 traps that nearly blocked launch.

---

**Original Notes & Live Sites**

- Full Whitepaper (with deployment topology inventory & Fluxgate rules): [cloud-neutral-saas-architecture-whitepaper.zh.md](https://github.com/shipyard-kit/knowledge/blob/main/docs/whitepapers/cloud-neutral-saas-architecture-whitepaper.zh.md)
- XConnect Standalone Product Site: [xconnect.svc.plus](https://xconnect.svc.plus)
- Previous: [Scanning 925 Endpoints Left Me Speechless](01-core-boundary-and-16-endpoints.md) · Next: [Unit Tests & Builds Were Green, Then Docker Exploded—Two Next.js 16 Lessons](03-strict-frontend-kernel-and-nextjs-16.md)
