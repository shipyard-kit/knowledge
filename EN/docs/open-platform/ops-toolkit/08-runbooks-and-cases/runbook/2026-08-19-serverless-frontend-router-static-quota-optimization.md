---
title: "Architecture Case Study: Optimizing Serverless Static Asset Traffic Through Frontend Router Quotas and Multi-Environment CDN Contracts"
description: "In a serverless full-stack edge architecture, binding the entry domain to a Cloudflare Frontend Router (Worker) provides clean unified routing and Service Binding dispatch. However, under default settings, the 20-50 static asset requests accompanying a single page load (/_next/static/*, /static/*, etc.) pass through the Frontend Router Worker."
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - architecture
  - runbook
---

# Architecture Case Study: Optimizing Serverless Static Asset Traffic Through Frontend Router Quotas and Multi-Environment CDN Contracts

## TL;DR

In a serverless full-stack edge architecture, binding the entry domain to a Cloudflare `Frontend Router` (Worker) provides clean unified traffic routing and Service Binding dispatch. However, under default settings, the 20–50 static asset requests accompanying a single page load (`/_next/static/*`, `/static/*`, JS chunks, CSS, images, and fonts) **all pass through the Frontend Router Worker**, exhausting the 100,000 daily free Worker request quota after very few page views (roughly 2,000–3,000 PVs).

By introducing **Next.js `assetPrefix` + a GitOps multi-environment hybrid static CDN contract**, static asset traffic bypasses the Worker 100% and connects directly to Cloudflare Pages' global CDN—eliminating cascading Worker proxy overhead, increasing the effective business capacity of the 100,000 daily quota by **30–50×**, and preserving 100% backward compatibility with local development and Selfhost (VPS) runtimes.

---

## 1. Problem Background and Root-Cause Analysis of Quota Burn

### 1.1 Initial Architecture Topology and Bottleneck
In the initial design, `console-cloudflare-uat.onwalk.net` was bound as a Worker Custom Domain to `frontend-router-uat`:

```text
[ 用户端请求 ] ──► [ Cloudflare Edge (DNS / WAF) ] ──► [ Frontend Router (Worker) ]
                                                                 │
                                       ┌─────────────────────────┼─────────────────────────┐
                                       ▼                         ▼                         ▼
                                5 SSR Workers             fetch(Pages Origin)        3 Edge Gateway
                              (Service Binding)           (子请求代理静态资源)         (API 独立入口)
```

### 1.2 Threefold Amplification Mechanism
1. **All Static Assets Pass Through the Worker (Worker Invocation Burn)**:
   A Worker Custom Domain intercepts all traffic (`/*`) at the top DNS layer. Every HTML document, JS chunk, CSS file, SVG, WebP, and even `favicon.ico` requested during a single page load triggers a Worker invocation (counted as 1 Invocation).
2. **Multi-Layer Worker Cascading and Subrequests (Double Invocations & Subrequests)**:
   When `frontend-router` receives a static path, `src/index.ts` calls `fetch(requestForOrigin(..., env.PAGES_ORIGIN))` to proxy back to Pages, adding edge latency and connection overhead.
3. **Cloudflare Pages' Unlimited Free Quota Is Short-Circuited**:
   Cloudflare Pages natively provides unlimited free requests and global CDN caching. However, because the domain is bound directly to the Worker, static traffic cannot be intercepted and served freely by Pages at the DNS layer.

---

## 2. Multi-Environment Hybrid Static CDN Contract Overview

To balance development/testing agility with production rigor, we adopt a hybrid contract combining **native Pages direct URLs in SIT/UAT + a custom asset domain in PROD**:

```text
                      ┌───────────────────────────────────────────────┐
                      │    GitOps: spec.cloudflare.static_cdn_url     │
                      └──────────────────────┬────────────────────────┘
                                             │
             ┌───────────────────────────────┼───────────────────────────────┐
             ▼                               ▼                               ▼
      【SIT 环境】                    【UAT 环境】                    【PROD 生产环境】
   (模式 A: Pages 原生)            (模式 A: Pages 原生)            (模式 B: 自定义资产域名)
https://ai-workspace-portal-    https://ai-workspace-portal-          https://assets.svc.plus
       sit.pages.dev                   uat.pages.dev                             │
             │                               │                                   ▼
             ▼                               ▼                       Cloudflare Pages Custom Domain
    [零配置/零证书成本]              [零配置/零证书成本]                [品牌域名统一，免 Worker 消耗]
```

### 2.1 Environment Contract Matrix

| Environment | Integration Mode | GitOps Declaration (`static_cdn_url`) | Asset Endpoint | Operations & Certificate Profile |
| :--- | :--- | :--- | :--- | :--- |
| **SIT** | Mode A: Native Pages free domain | `https://ai-workspace-portal-sit.pages.dev` | Cloudflare Pages CDN | Zero DNS maintenance; built-in HTTPS certificate and Anycast CDN |
| **UAT** | Mode A: Native Pages free domain | `https://ai-workspace-portal-uat.pages.dev` | Cloudflare Pages CDN | Zero-config out of the box; eliminates test rate-limiting completely |
| **PROD** | Mode B: Custom asset CNAME domain | `https://assets.svc.plus` | Pages Custom Domain | Unified brand naming; production-grade asset domain separation |

---

## 3. Benefits and Compatibility Guarantees

### 3.1 Measured Benefits
- **95%–98% Worker quota savings**: A full page load drops from consuming 30–50 Worker requests to **just 1 request** (HTML SSR rendering only).
- **Multiplied request capacity**: The 100,000 daily free quota scales from supporting only ~2,000 PVs to reliably handling **50,000–80,000 real page views**.
- **Lower initial page-load latency**: Static resources are served directly from the nearest Cloudflare Pages CDN node, removing Worker CPU execution and subrequest proxy latency.

### 3.2 Compatibility Guarantees and Graceful Fallback
1. **Zero disruption to Selfhost (VPS) Runtime**:
   When `NEXT_PUBLIC_STATIC_CDN_URL` is unset (local `next dev`, single-host Docker, or the `selfhost-orchestrator.yml` delivery pipeline), `assetPrefix` remains `undefined`, preserving relative paths (`/_next/static/...`) and local Caddy/Docker static mounts unchanged.
2. **Graceful Fallback in Frontend Router**:
   The `isStaticAsset` and `route === 'static'` paths inside `frontend-router` remain fully intact as a safety net so any rare legacy script or direct root-domain static request (such as `/favicon.ico` or `/robots.txt`) is still forwarded correctly.

---

## 3.3 Assets Must Be Published Alongside Pages (2026-08-20 Addendum)

Once `assetPrefix` points to `static_cdn_url`, client chunk URLs for SSR boundaries become `<static_cdn_url>/_edge/<boundary>/_next/...`. Previously, those files existed only inside each boundary Worker's own `.open-next/assets`, while the Pages project contained only `static-dashboard/out`—shipping directly would have returned 404 for every SSR page's chunks on Pages, rendering HTML that never hydrated.

Accordingly, the delivery pipeline was completed with two additions:

1. After deploying each Worker, `deploy_portal_opennext_worker.sh` invokes portal's `scripts/collect-edge-assets.mjs` to export `_edge/<boundary>`, which the orchestrator passes as an artifact to the `static_pages` job; `static_pages` therefore changes to `needs: [preflight, cloudflare_ssr]` (the single deliberate serial step in the orchestration).
2. `deploy_cloudflare_pages.sh` merges every boundary's `_edge/*` into `static-dashboard/out` before publishing; if `static_cdn_url` is declared yet no assets were collected, it fails immediately rather than shipping a "green" deployment where every chunk returns 404.

On the Pages side, `_redirects` is also generated to 302-redirect SSR-only console entry points such as `/login` and `/panel` back to `console_host` (Cloudflare evaluates redirects before static assets, so rules cover only prefixes that can never host static files—never a catch-all `/*`).

---

## 4. Cross-Repository Implementation Checklist and Related PRs

This solution was delivered through three coordinated repositories with minimal code intrusion:

```text
ai-workspace-services/portal (PR #242)
  ├── next.config.mjs                    ── assetPrefix: staticCdnUrl || undefined
  ├── static-dashboard/next.config.mjs   ── assetPrefix: staticCdnUrl || undefined
  └── scripts/build-open-next-boundary   ── 拼接 ${staticCdnUrl}/_edge/${boundary}

ai-workspace-infra/gitops (PR #169)
  ├── topology/sit/serverless/runtime-topology.yaml   ── static_cdn_url: https://ai-workspace-portal-sit.pages.dev
  ├── topology/uat/serverless/runtime-topology.yaml   ── static_cdn_url: https://ai-workspace-portal-uat.pages.dev
  ├── topology/prod/serverless/runtime-topology.yaml  ── static_cdn_url: https://assets.svc.plus
  └── docs/serverless-edge-routing-config.md          ── 契约规范与消费模型文档更新

ai-workspace-infra/platform-ops-toolkit (PR #436)
  ├── scripts/serverless_uat/deploy_portal_opennext_worker.sh ── 提取 static_cdn_url 并注入 NEXT_PUBLIC_STATIC_CDN_URL
  └── scripts/serverless_uat/deploy_cloudflare_pages.sh       ── 提取 static_cdn_url 并注入 NEXT_PUBLIC_STATIC_CDN_URL
```

- **Portal PR**: [ai-workspace-services/portal#242](https://github.com/ai-workspace-services/portal/pull/242)
- **GitOps PR**: [ai-workspace-infra/gitops#169](https://github.com/ai-workspace-infra/gitops/pull/169)
- **Toolkit PR**: [ai-workspace-infra/platform-ops-toolkit#436](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/436)
