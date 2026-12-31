---
title: 'Content Edge Cumulative Page Views Architecture Whitepaper: Unified OINK Rendering, Cloudflare D1 Daily Rollup & Four-Source Deduplication'
description: 'Defines the permanent cumulative page-view architecture for shipyard-kit/content-service across /docs/, /blogs/, and /ebooks/ (including the PDF reader): OINK v1.9.1 unified static rendering, Fluxgate route boundaries, four external collectors plus edge-native AI/MCP counters, idempotent D1 daily rollups overcoming Cloudflare''s 31-day retention limit, per-day MAX(ga4, cf_rum) human deduplication, independent CN/EN canonical counting, the site_token vs site_tag discovery, Vault OIDC least-privilege secrets flow, and VPS Nginx graceful degradation.'
entity: open-platform
doc_type: whitepaper
lang: en
slug: content-edge-cumulative-page-views-whitepaper
translationKey: content-edge-cumulative-page-views-whitepaper
status: published
updated: 2026-12-31
date: 2026-12-31
author: Haitao Pan / XWork Technologies LLC
category: reference
tags:
  - content-service
  - cloudflare-d1
  - cloudflare-workers
  - fluxgate
  - oink
  - ga4
  - ai-crawl-control
  - mcp
  - vault-oidc
  - observability
---

# Content Edge Cumulative Page Views Architecture Whitepaper: Unified OINK Rendering, Cloudflare D1 Daily Rollup & Four-Source Deduplication

> **Author**: Haitao Pan / XWork Technologies LLC  
> **Target Repositories**: `shipyard-kit/content-service`, `shipyard-kit/knowledge`  
> **Core Objective**: Provide **permanent, cumulative, language-independent** page-view counters across `/docs/`, `/blogs/`, and `/ebooks/` (including the custom PDF reader) displaying exactly two public metrics—**Human readers** and **AI & Crawlers**—with zero secrets exposed to the edge Worker and zero impact on live content serving.

Related architecture baselines: [Shipyard Core + Edge / Fluxgate / MCP Whitepaper](shipyard-next-core-edge-fluxgate-mcp-whitepaper.md), [Vendor-Neutral SDK Boundary, Unified Observability & Feature Flag Whitepaper](vendor-neutral-sdk-boundary-and-observability-whitepaper.md), and [Multi-Cloud IAM, Vault & Shared CMDB Security Whitepaper](multi-cloud-iam-vault-cmdb-security-whitepaper.md).

---

## 1. Background, Design Principles & Overall Architecture

Static content portals built on Hugo, OINK, and Cloudflare Pages/Workers encounter three recurring analytics pitfalls:

1. **Fragmented & overlapping sources**: Google Analytics 4 (GA4) captures unblocked browser sessions, Cloudflare Web Analytics (RUM) captures cookie-free pageloads, and Cloudflare Zone / AI Crawl Control captures edge HTTP and verified bot traffic. Summing them naively double-counts human readers.
2. **Short retention window**: Cloudflare GraphQL Analytics retains fine-grained data for only **31 days**, which cannot back permanent cumulative totals on its own.
3. **Security & degradation boundaries**: GA4 Service Account private keys must never live inside a public-facing Cloudflare Worker. During VPS Nginx fallback or D1 outages, the footer strip must remain silently hidden without blocking content delivery or triggering layout shift (CLS).

### 1.1 Core Design Principles

- **Minimal two-item display**: Every page footer shows only two counters—`人类阅读` / `AI 与爬虫` in Chinese, `Human readers` / `AI & Crawlers` in English. Detailed breakdowns (AI Bot vs. regular crawler, tracking start date, last updated timestamp) live inside the hover `title` tooltip.
- **Independent CN/EN counting**: Counts are keyed strictly by canonical URL path (e.g., `/docs/foo/` and `/docs/en/foo/`, `/blogs/bar/` and `/blogs/en/bar/`, `/ebooks/book/` and `/ebooks/en/book/` never merge), while `/<section>/zh/` canonicalizes to `/<section>/`.
- **Separated write planes**: Credentialed external collection (GA4 + Cloudflare GraphQL) runs in a scheduled GitHub Actions workflow using Vault JWT OIDC. The public Worker only holds a D1 binding for read queries and lightweight edge-native AI/MCP increments.
- **Per-day deduplication & idempotency**: Human reads take `MAX(ga4, cf_rum)` per UTC day before summing across days—never `ga4 + cf_rum`. Repeated sync runs overwrite only collector rows and always preserve Worker-written `edge_ai_md` / `edge_mcp` records.

### 1.2 Architecture Topology

```mermaid
flowchart TB
    subgraph Clients["Clients"]
        Human["Human Browser"]
        Bot["AI Bot / Search Crawler"]
        Agent["MCP / Markdown Agent"]
    end

    subgraph Edge["Cloudflare Edge (Proxied DNS)"]
        FG["Fluxgate Gateway (ingress-prod)\nRoutes only /docs* /blogs* /ebooks*"]
        WK["content-edge Worker\n/<section>/_api/page-stats\nAccept: text/markdown · /mcp"]
        Pages["Static Sites (Hugo + OINK v1.9.1)\ndocs · blogs · ebooks · PDF Reader"]
        Cache["Edge Cache"]
    end

    subgraph Storage["Durable Cumulative Store"]
        D1[("Cloudflare D1\nxworktech-content-stats\npage_stats_daily + page_stats_totals")]
    end

    subgraph Fallback["Origin Fallback"]
        Nginx["VPS Nginx Static Fallback\n(no _api/page-stats -> 404 silently hidden)"]
    end

    subgraph Batch["Scheduled Collector Control Plane (GitHub Actions + Vault OIDC)"]
        Vault["HashiCorp Vault (vault.svc.plus)\nLeast-Privilege JWT OIDC Role"]
        Sync["cmd/stats-sync (Go)\ncron: 25 */2 * * *"]
        GA4["GA4 Data API v1beta\nProperty 566401945"]
        CFRUM["CF Web Analytics\nrumPageloadEventsAdaptiveGroups"]
        CFZone["CF Zone & AI Crawl Control\nhttpRequestsAdaptiveGroups"]
    end

    Human --> FG
    Bot --> FG
    Agent --> FG
    FG --> WK
    FG -. "Failover" .-> Nginx
    WK --> Pages
    WK <--> Cache
    WK -->|"Read totals / waitUntil edge_ai_md, edge_mcp"| D1

    Vault -->|"Scoped CF Token & GA4 SA JSON"| Sync
    Sync --> GA4
    Sync --> CFRUM
    Sync --> CFZone
    Sync -->|"D1 HTTP API batched idempotent upsert"| D1
```

---

## 2. Unified OINK v1.9.1 Static Rendering Layer

All content sites share templates, scripts, and styles under `sites/oink-shared/`, matched directly against `github.com/pgsty/oink@v1.9.1`:

| Component / File | Responsibility & Implementation Details |
| --- | --- |
| `sites/oink-shared/layouts/_partials/page-end.html` | Matches OINK v1.9.1 composition exactly, inserting `page-stats.html` immediately after `page-annotation.html` and before `pager.html`. |
| `sites/oink-shared/layouts/_partials/page-stats.html` | HTML-only via `tdOutputFormat`; marked `d-print-none`; starts `hidden`; derives `data-page-stats-endpoint="/<section>/_api/page-stats"` and independent `data-page-stats-path="{{ .RelPermalink }}"` for `/docs/`, `/blogs/`, and `/ebooks/`; emits exact bilingual zh/en labels. |
| `sites/oink-shared/assets/js/page-stats.js` | **1,945 bytes** unminified (`< 2 KB`) vanilla JS. Uses `IntersectionObserver` (`rootMargin: '240px'` with fallback), formats counts via `Intl.NumberFormat`, reveals only when `data.available === true`, attaches breakdown/`since`/`updatedAt` tooltips, and swallows errors silently. |
| `sites/oink-shared/layouts/_partials/hooks/body-end.html` | Loads `resources.Get "js/page-stats.js" \| minify \| fingerprint` on HTML output only (excluded from print/markdown outputs). |
| `sites/oink-shared/assets/css/project.css` | Styles `.xw-page-stats` with light/dark `--blog-rule` and `--blog-muted` variables (plus fallbacks), `font-variant-numeric: tabular-nums`, and `[hidden] { display: none; }`. |
| `sites/blogs-oink/layouts/blog/home.html`, `sites/ebooks-oink/layouts/book/home.html` | Wires `page-stats.html` into non-`_td-content` section homepages. |
| `sites/ebooks-reader/reader.{zh,en}.html`, `reader.css`, `reader.js` | Adds bilingual footer bar with `@media print` hiding; `loadPageStats(slug)` fetches `/ebooks/_api/page-stats?path=/ebooks/<slug>/` or `/ebooks/en/<slug>/`. |
| `sites/build-pages.sh` | Copies `page-stats.js`, `page-end.html`, `page-stats.html`, and `hooks/body-end.html` from `oink-shared` into `site-blogs` during build. |
| `sites/verify.py` (`verify_page_stats`) | Asserts `data-page-stats-path`, `/{prefix}/_api/page-stats`, and fingerprinted `/js/page-stats.<hash>.js` across `/docs/`, `/blogs/`, and `/ebooks/`, plus PDF reader markup. |

---

## 3. Fluxgate Route Boundary & `/<section>/_api/page-stats` API Design

Because Fluxgate in `ingress-prod` **only routes `/docs*`, `/blogs*`, and `/ebooks*` to the `content-edge` Worker**, stats endpoints are mounted directly beneath those prefixes instead of introducing a conflicting global `/api/*` route:

- `GET /docs/_api/page-stats?path=<pathname>`
- `GET /blogs/_api/page-stats?path=<pathname>`
- `GET /ebooks/_api/page-stats?path=<pathname>`

`HEAD` and `OPTIONS` are also supported, and routes are registered in `workers/content-edge/src/index.ts` **before** static Pages serving and legacy redirect handlers.

### 3.1 Response Contract

**Hit or not-yet-recorded path (HTTP 200)**

```json
{
  "available": true,
  "path": "/docs/en/whitepapers/content-edge-cumulative-page-views-whitepaper/",
  "human": 1280,
  "aiAndCrawlers": 342,
  "total": 1622,
  "breakdown": {
    "aiBot": 195,
    "crawler": 147
  },
  "since": "2026-12-01",
  "updatedAt": "2026-12-31T06:25:12Z"
}
```

- Missing paths return `available: true` with zeroed counts and a shorter cache TTL so newly published pages update promptly.
- Invalid paths (non-content prefixes, `..` traversal, control characters, static assets, foreign origins, malformed percent-encoding) return **HTTP 400**.
- When `CONTENT_STATS_DB` is unbound or D1 throws, the Worker returns **HTTP 200** `{"available": false}` with `Cache-Control: no-store`. Binding availability is checked **before** Edge Cache lookup so an unbound database never serves stale cached hits.

### 3.2 Caching & CORS Policy

| Case | HTTP Status | `Cache-Control` | Notes |
| --- | --- | --- | --- |
| D1 hit | `200` | `public, max-age=300, s-maxage=900, stale-while-revalidate=3600` | Stored in Cloudflare Edge Cache; `Access-Control-Allow-Origin: *` |
| D1 miss (zeros) | `200` | `public, max-age=60, s-maxage=120, stale-while-revalidate=300` | Short TTL avoids pinning new pages at zero |
| D1 unbound / error | `200` | `no-store` | `available: false`; UI stays `hidden` |
| Invalid `path` | `400` | `no-store` | Rejects non-content probing |

---

## 4. Four External Data Sources & Two Edge-Native Counters

The pipeline combines **four external sources** collected by `cmd/stats-sync` with **two edge-native counters** incremented asynchronously via `waitUntil` in `content-edge`:

| `source` Key | Data Source | Endpoint / Mechanism | Rollup Bucket | Key Details |
| --- | --- | --- | --- | --- |
| `ga4` | Google Analytics 4 | Data API v1beta (`properties/566401945:runReport`) | Human candidate (`MAX` with `cf_rum`) | RS256 Service Account JWT built with Go stdlib `crypto/rsa` + `crypto/sha256` (zero heavy GCP SDK deps); handles `offset`/`limit` pagination |
| `cf_rum` | Cloudflare Web Analytics | GraphQL `rumPageloadEventsAdaptiveGroups` | Human candidate (`MAX` with `ga4`) | Comma-separated multi-`siteTag` queries per day and path; cookie-free coverage for ad-blocked browsers |
| `cf_ai_bot` | Cloudflare Zone Analytics + AI Crawl Control | GraphQL `httpRequestsAdaptiveGroups` (`edgeResponseStatus: 200`) | `ai_bot_total` | Classifies `verifiedBotCategory` (`AI Crawler`, `AI Assistant`, `AI Search`) plus UA fallback for known AI bots |
| `cf_crawler` | Cloudflare Zone Analytics + AI Crawl Control | GraphQL `httpRequestsAdaptiveGroups` (`edgeResponseStatus: 200`) | `crawler_total` | Classifies `Search Engine Crawler`, `Feed Fetcher`, `Page Preview`, `Monitoring & Analytics`, and other verified bots |
| `edge_ai_md` | Worker native Markdown negotiation | `content-edge` `wantsMarkdown` 200 GET (both MISS and HIT) | `ai_bot_total` | Non-blocking `waitUntil` increment with zero external log pipeline overhead |
| `edge_mcp` | Worker native MCP article tool | `content-edge` `mcp.ts` `read_article` success hook (`onArticleRead`) | `ai_bot_total` | Captures exact AI Agent reads served through `/mcp` |

> **Note**: Cloudflare Zone Analytics only observes hostnames behind Orange Cloud (`proxied=true`). Live smoke tests confirmed `httpRequestsAdaptiveGroups` accepts both `verifiedBotCategory` and `userAgent`; the collector retains an automatic fallback query without `userAgent` in case a zone plan rejects that field.

---

## 5. Cloudflare 31-Day Retention Constraint & D1 Idempotent Daily Rollup

Because Cloudflare GraphQL Analytics retains detailed data for only **31 days**, **Cloudflare D1 (`xworktech-content-stats`)** serves as the permanent rollup store with two tables:

```sql
CREATE TABLE IF NOT EXISTS page_stats_daily (
  path TEXT NOT NULL,
  day_utc TEXT NOT NULL,
  source TEXT NOT NULL,
  views INTEGER NOT NULL,
  updated_at TEXT NOT NULL,
  PRIMARY KEY (path, day_utc, source)
);

CREATE INDEX IF NOT EXISTS idx_page_stats_daily_path
  ON page_stats_daily(path);
CREATE INDEX IF NOT EXISTS idx_page_stats_daily_day_utc
  ON page_stats_daily(day_utc);

CREATE TABLE IF NOT EXISTS page_stats_totals (
  path TEXT PRIMARY KEY,
  human_total INTEGER NOT NULL DEFAULT 0,
  bot_total INTEGER NOT NULL DEFAULT 0,
  ai_bot_total INTEGER NOT NULL DEFAULT 0,
  crawler_total INTEGER NOT NULL DEFAULT 0,
  breakdown_json TEXT NOT NULL DEFAULT '{}',
  since_date TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL
);
```

### 5.1 Idempotency & Batching

- **Parameterized batch limits**: To respect D1 HTTP API parameter caps, `internal/stats/d1.go` batches `<= 18` daily rows (90 params), `<= 12` total rows (96 params), and `<= 50` paths per rollup query.
- **Preserving edge-native rows**: Collector upserts (`ON CONFLICT(path, day_utc, source) DO UPDATE`) touch **only** the four external collector sources. Recomputing `page_stats_totals` reads all existing daily rows, preserving Worker-written `edge_ai_md` and `edge_mcp` counts.
- **Schedule & backfill**: `.github/workflows/sync-page-stats.yml` runs every two hours (`cron: "25 */2 * * *"`) with default window `[T-2, T]` (`--days=3`) to absorb timezone skew and GA4 processing latency, and supports `--backfill-from=YYYY-MM-DD`, `--recompute-all`, `--dry-run`, and `--export-snapshot`.
- **Resilient Worker writes**: `recordEdgeAiRead` prefers `db.batch`, falls back to sequential `run()` calls when needed, and swallows all write errors to protect live content serving.

---

## 6. Per-Day `MAX(ga4, cf_rum)` Human Deduplication

A single human visit typically fires both the GA4 JavaScript tag and the Cloudflare Web Analytics beacon. **Never sum `ga4` and `cf_rum`**, or human totals will be systematically inflated up to ~2×.

Authoritative rollup formulas (`internal/stats/rollup.go`, `ComputeTotals`):

$$
\text{human\_total}(p) = \sum_{d \in \text{days}(p)} \max\big(\text{views}(p, d, \text{ga4}),\; \text{views}(p, d, \text{cf\_rum})\big)
$$

$$
\text{ai\_bot\_total}(p) = \sum_{d \in \text{days}(p)} \Big(\text{views}(p, d, \text{cf\_ai\_bot}) + \text{views}(p, d, \text{edge\_ai\_md}) + \text{views}(p, d, \text{edge\_mcp})\Big)
$$

$$
\text{crawler\_total}(p) = \sum_{d \in \text{days}(p)} \text{views}(p, d, \text{cf\_crawler})
$$

$$
\text{bot\_total}(p) = \text{ai\_bot\_total}(p) + \text{crawler\_total}(p)
$$

The rollup also persists `since_date` (earliest UTC day with non-zero counts) and `breakdown_json`.

### 6.1 Worked Example

| UTC Day | `ga4` | `cf_rum` | Wrong (Sum) | Correct (`MAX`) | Explanation |
| --- | ---: | ---: | ---: | ---: | --- |
| `2026-12-28` | 42 | 50 | 92 | **50** | 8 readers blocked GA4 but were captured by CF RUM |
| `2026-12-29` | 61 | 55 | 116 | **61** | GA4 captured sessions missed by the RUM beacon |
| **Total** | 103 | 105 | 208 (+87% error) | **111** | Daily max deduplicates overlap while filling blind spots |

---

## 7. Critical Production Discovery: `site_token` vs. `site_tag`

Live GraphQL smoke testing caught a subtle silent-failure trap in Cloudflare Web Analytics:

- The JS beacon / dashboard commonly exposes **`site_token`**;
- GraphQL **`rumPageloadEventsAdaptiveGroups`** filters by **`siteTag` (`site_tag`)**;
- Passing a `site_token` as `siteTag` returns **HTTP 200 with 0 rows and no error**.

Authoritative `site_tag` values must be queried from `/accounts/{accountId}/rum/site_info/list`:

| Site | `auto_install` | `site_tag` (Required for GraphQL) | `site_token` (Beacon Only) | 7-Day Smoke Test |
| --- | --- | --- | --- | --- |
| `xworktech.com` | `true` | `ce0e67182aaa4fc29e98e32570ad294e` | `cfd8cbf91d9a43dfb4ff560dbda82a4d` | 606 pageloads / 461 visits |
| `xworkmate.com` | `true` | `57d777d5dc18460bb23a6a09ed78aec0` | — | 41 pageloads / 15 visits |
| `xworkmate.svc.plus` | `false` | `576efddbc46d4252b60e7a28eb4fa809` | `74887e4c941547f4a8791f0d8a38ef0f` | 42 pageloads / 28 visits |

---

## 8. Independent CN/EN Canonical Paths & Dual-End Parity

Both the Go collector (`internal/stats/normalize.go`) and the Edge Worker (`workers/content-edge/src/page-stats.ts`) must normalize raw paths identically so written keys and queried keys always align:

1. **Strip query & fragment**: Remove `?query` and `#fragment`; the Worker accepts same-origin full URLs and rejects foreign origins.
2. **Input hardening**: Decode UTF-8 and reject malformed percent-encoding, ASCII control characters (`< 0x20` or `0x7f`), and `..` traversal segments (including `%2e%2e`).
3. **Slash & index cleanup**: Collapse repeated slashes, strip trailing `/index.html` and `/index.htm` case-insensitively, and enforce a trailing `/` on HTML routes.
4. **Default-language canonicalization & isolation**: Fold `/docs/zh/`, `/blogs/zh/`, and `/ebooks/zh/` (with or without trailing slash) to `/docs/`, `/blogs/`, and `/ebooks/`, while keeping `/docs/en/`, `/blogs/en/`, and `/ebooks/en/` strictly separate.
5. **Allowlist & asset filtering**: Restrict to `/docs/`, `/blogs/`, and `/ebooks/`, excluding `/_api/` and static extensions (`.css`, `.js`, `.png`, `.svg`, `.json`, `.xml`, `.woff2`, `.pdf`, `.webp`, `.ico`, `.txt`, `.md`, etc.).
6. **Legacy redirect folding**: Resolve legacy aliases via read-only `workers/content-edge/redirects-map.json` (with cycle guard and percent-encoded UTF-8 alias matching) so historical views fold into the current canonical URL.

### 8.1 Two-Item Bilingual Display Contract

| Language | Item 1 (`data-stat="human"`) | Item 2 (`data-stat="bot"`) | Default `title` Tooltip |
| --- | --- | --- | --- |
| Chinese (`zh`) | `人类阅读` | `AI 与爬虫` | `累积阅读（中英文页面独立统计）` |
| English (`en`) | `Human readers` | `AI & Crawlers` | `Cumulative views (counted per language page)` |

---

## 9. Vault OIDC Least-Privilege Secrets Flow & Graceful Degradation

### 9.1 Strict Credential Separation

- **Zero external secrets in the public Worker**: `content-edge` binds only `CONTENT_STATS_DB` (Cloudflare D1) and never holds GA4 Service Account keys, Cloudflare API tokens, or Vault tokens.
- **GitHub Actions Vault JWT OIDC**: `.github/workflows/sync-page-stats.yml` authenticates via role `github-actions-content-service-edge-prod` (`bound_claims.job_workflow_ref` scoped to `shipyard-kit/content-service/.github/workflows/sync-page-stats.yml@refs/heads/main`) to read:
  - `kv/data/prod/serverless/cloudflare` (`CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`; account-owned token verified via `/accounts/{acct}/tokens/verify`)
  - `kv/data/prod/platform/gcp/ga4-content-stats` (`ga4_property_id`, `gcp_project_id`, `service_account_email`, `service_account_json`)
- **Strict failure propagation**: No silent false-greens—if GA4 returns `403 PERMISSION_DENIED`, the scheduled workflow fails loudly until the Viewer binding is fixed.

### 9.2 VPS Nginx & Error Graceful Degradation

During VPS Nginx fallback (where `/<section>/_api/page-stats` returns `404`), D1 misconfiguration, or transient outages:

1. The Worker returns `200 { available: false }` (`Cache-Control: no-store`) and swallows write failures so HTML, Markdown, and MCP delivery remain unaffected.
2. The footer bar renders with `hidden` by default and stays hidden unless `data.available === true`—producing zero console errors and zero CLS flicker.

---

## 10. Operational Runbook Summary

1. **Prerequisite — GA4 Viewer Grant**: Bind `content-stats-ga4-reader@xworktech-analytics.iam.gserviceaccount.com` as **Viewer** on GA4 Property `566401945` (Admin UI or `gcloud` with `analytics.edit` scope).
2. **Initial Backfill**: Once granted, dispatch `sync-page-stats.yml` with `backfill_from` (e.g., `2026-12-01`) to populate durable history.
3. **Steady-State Operations**: Monitor the bi-hourly scheduled run (`25 */2 * * *`); use `--recompute-all` after redirect-map changes to recalculate `page_stats_totals` without losing accumulated daily rows.
