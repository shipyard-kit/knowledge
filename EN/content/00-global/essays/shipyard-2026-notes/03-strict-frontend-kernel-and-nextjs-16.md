---
title: "Shipyard 2026 Architecture Notes (3/4): Strict Next.js 16 Frontend Kernel & Docker Containerization Postmortem"
description: "2026 Notes Part 3: Field report from closing portal#696/#697/#698—stripping hardcoded sidebar logic, landing Git/JSON HomepageManifest with VPS fallback, and two real Next.js 16 boundary bugs."
entity: open-platform
doc_type: blog
lang: en
slug: shipyard-2026-notes-03-strict-frontend-kernel-and-nextjs-16
status: published
date: 2026-12-27
updated: 2026-12-27
author: 潘海涛
category: cloud-infrastructure
series: shipyard-2026-notes
weight: 3
cover: /content/00-global/assets/cover-shipyard-frontend-kernel.webp
tags:
  - shipyard
  - nextjs
  - frontend-architecture
  - rsc
  - homepage-manifest
  - plugin-system
---
# Shipyard 2026 Architecture Notes (3/4): Strict Next.js 16 Frontend Kernel & Docker Containerization Postmortem

> **Author**: Haitao Pan  
> **Series**: 2026 Engineering Notes: The Shipyard Cloud-Neutral Whitepaper & Three-Product Lineup (Part 3 of 4) · [Series Guide](README.md)

![Strict Frontend Kernel, HomepageManifest & VPS Fallback Architecture](../../assets/cover-shipyard-frontend-kernel.webp)

After backend boundaries stabilized, I finally worked up the nerve to clean a full year of frontend debt inside the Portal repo.

Opening the files honestly stung a bit.

`PanelSidebarContent.tsx` was stuffed with special cases keyed on feature names: which item slots after which, which group collapses by default, which toggle reads which env var, and which footer button appears to whom—all welded directly into the shell.

The homepage was even worse: `GuidedHomeSections.tsx` had ballooned to 1,029 lines mixing product tracks, architecture layers, copy, FAQs, and JSON-LD in one file, while `surface-manifests.ts`—meant to distinguish brands by host—sat unused on the shelf.

On December 27, 2026, three small PRs (`portal#696`, `#697`, `#698`) wrapped up that year of frontend hardcoding. Here's the recap plus two Next.js 16 traps worth tattooing on a notebook.

## Page One: Emptying the Sidebar Shell Into a Pure Renderer

In `portal#696`, I broke the bloated `user-center` monolith into 6 cohesive domain plugins: `workspace`, `productivity`, `subscription`, `accounts`, `preferences`, and `ops`.

Then the kernel defined five declarative slots:

- `sidebarSections`: declares group titles, bilingual labels, ordering, and default collapsed state.
- `sidebarItems`: registers menu entries independently from core routing contracts (for instance, moving the hardcoded gateway group back into the `xconnect-zero` plugin).
- `sidebarFooterActions`: declares footer actions by priority, host allowlist, and permission.
- `subNav`: declares secondary trees and sync events—subscription submenus are no longer hardcoded in the shell.
- `activeMatch`: explicitly picks exact vs. prefix matching, fixing the old bug where child routes wrongly highlighted parent menus.

Feature flags also switched to a generic declaration: `featureToggle: { category, feature, envVar }`. The loader no longer knows business names like `ai-aggregator`—it simply evaluates priority.

Verification felt wonderfully therapeutic. Legacy hardcoded keywords dropped to zero inside the kernel and shell. All 33 registered routes lined up with capability manifests, and 200 unit test files (1,170 cases) passed on the first run.

## Page Two: Skipping a Self-Hosted CMS in Favor of Git + JSON Homepages

When refactoring the homepage next, I briefly debated embedding Payload, Strapi, or a drag-and-drop visual builder.

Then I checked the budget math on my notepad. Our main cluster only has 2 vCPU and 3.8 GiB RAM—running a 300–600 MB CMS just to tweak a few homepage sentences occasionally felt wildly overkill.

After comparing three options, I picked the route that fit 2026 best: **Git/JSON `HomepageManifest` + Section Registry + Cloudflare Pages SSG**.

- **Zero added VPS memory**: Builds straight into static HTML with inline structured JSON-LD (`Organization`, `WebSite`, `ItemList`, `FAQPage`)—zero SEO or AEO compromise.
- **5-second native rollback**: Homepage layout is just JSON inside Git; if an edit goes sideways, `git revert` or switch deployments with zero code-vs-DB skew.
- **100% VPS self-hosted fallback**: `templates/home/brand.json` and `xconnect.json` bundle via static ES modules with zero Edge KV or external CMS dependency. Unplug Cloudflare completely and Next.js standalone on the VPS still renders the homepage cleanly.

In `portal#697`, the old 1,029-line `GuidedHomeSections.tsx` split into 6 atomic sections: `hero.orbit`, `goal.finder`, `architecture.layers`, `product.catalog`, `verify.strip`, and `faq.hairline`.

One frontend repo swaps configs via `surface-manifests.ts` to render the full brand site on `xworktech.com` and the restrained connectivity homepage on `xconnect.svc.plus`.

If non-engineers eventually need to edit copy or templates exceed 5–10 variants, we can layer Git-backed Keystatic or adapt those exact same sections for open-source `@puckeditor/core`. The best money-saving rule I learned all year: ship the smallest working pattern first—stop prepaying for imagined scale.

## Page Three: Two Next.js 16 Traps Caught on the Final Day

In `portal#698`, we cleaned out leftover static-export `404`/`500` pages, pure redirect stubs, and one broken child link.

Before merging, two traps taught me real lessons worth keeping verbatim:

**Trap 1: RSC client-boundary leak.**

Right after `portal#697` went up, `tsc --noEmit`, unit tests, and `--webpack` static build all turned green. Yet inside the Docker SSR container smoke test, the homepage crashed on boot complaining the server tried calling client function `extractGoalFinderItemIds()`.

Root cause was tiny: server loader `templates.ts` accidentally imported a pure helper from a component file carrying `"use client"`. Moving that pure function into a shared module without `"use client"` fixed it immediately.

Hard-earned rule: whenever touching SSR entry paths, never trust unit tests and static bundling alone—**Docker SSR smoke tests are a hard gate.**

**Trap 2: Invalid export from App Router `route.ts`.**

An older endpoint `src/app/api/ops/ai-bot-policy/baseline/route.ts` exported helper `parseRobotsBaseline` purely for unit-test convenience. Type checks and unit tests stayed green until full `next build` route validation blew up. Extracting the helper into `src/lib/aiBotPolicyBaseline.ts` cleared the full build cleanly.

Once all three PRs merged, the directory tree finally felt like a huge chunk of 2026 debt had been paid off.

Part 4 zooms out past code and frameworks—using one ordinary task ("drafting a team weekly report") to talk about **XWorkMate** and why I want **Open Platform** to remain a set of open solutions anyone can detach and take away.

---

**Original Notes & PR History**

- Whitepaper sections on Frontend Kernel & `HomepageManifest`: [cloud-neutral-saas-architecture-whitepaper.zh.md](https://github.com/shipyard-kit/knowledge/blob/main/docs/whitepapers/cloud-neutral-saas-architecture-whitepaper.zh.md)
- Merged PRs: [`portal#696`](https://github.com/shipyard-kit/portal/pull/696), [`portal#697`](https://github.com/shipyard-kit/portal/pull/697), [`portal#698`](https://github.com/shipyard-kit/portal/pull/698)
- Previous: [Everyone Pushed All-In Cloud](02-hybrid-vps-edge-and-fallback.md) · Next: [Stop Building a Mega-Platform—Open Platform & XWorkMate](04-open-platform-and-xworkmate.md)
