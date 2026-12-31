---
title: 内容边缘累积阅读量统计架构白皮书：OINK 统一渲染、Cloudflare D1 日聚合与四源去重
description: 定义 shipyard-kit/content-service 面向 /docs/、/blogs/、/ebooks/（含 PDF 阅读器）的永久累积阅读量统计架构：OINK v1.9.1 统一静态渲染、Fluxgate 路由边界、GA4 与 Cloudflare 四源采集加边缘 AI/MCP 原生计数、31 天留存约束下的 D1 幂等日聚合、按日 MAX(ga4, cf_rum) 人类去重、中英文独立 URL 计数、site_token 与 site_tag 生产踩坑、Vault OIDC 最小权限凭据链路及 VPS Nginx 优雅降级。
entity: open-platform
doc_type: whitepaper
lang: zh
slug: content-edge-cumulative-page-views-whitepaper
translationKey: content-edge-cumulative-page-views-whitepaper
status: published
updated: 2026-12-31
date: 2026-12-31
author: 潘海涛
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

# 内容边缘累积阅读量统计架构白皮书：OINK 统一渲染、Cloudflare D1 日聚合与四源去重

> **作者**：潘海涛  
> **适用仓库**：`shipyard-kit/content-service`、`shipyard-kit/knowledge`  
> **核心目标**：为 `/docs/`、`/blogs/`、`/ebooks/`（含自定义 PDF 阅读器）提供**永久累积、中英文独立计数、零密钥泄露至边缘 Worker、对正文服务零侵入**的两项公开阅读指标：**人类阅读** 与 **AI 与爬虫**。

相关架构基线参见 [Shipyard Core + Edge / Fluxgate / MCP 白皮书](shipyard-next-core-edge-fluxgate-mcp-whitepaper.md)、[厂商中立 SDK 边界、统一可观测性与特性开关架构白皮书](vendor-neutral-sdk-boundary-and-observability-whitepaper.md) 及 [多云 IAM、Vault 与 Shared CMDB 安全白皮书](multi-cloud-iam-vault-cmdb-security-whitepaper.md)。

---

## 1. 背景、设计原则与总体架构

静态内容站点（Hugo + OINK + Cloudflare Pages / Worker）面临三个典型统计痛点：

1. **数据源割裂与口径重叠**：Google Analytics 4（GA4）覆盖 JS 未被拦截的浏览器访问，Cloudflare Web Analytics（RUM）覆盖免 Cookie 的真实页面加载，Cloudflare Zone / AI Crawl Control 覆盖服务端 HTTP 与 AI 爬虫流量，直接相加会导致人类阅读量翻倍。
2. **短期留存限制**：Cloudflare GraphQL Analytics 默认仅保留近 **31 天**细粒度数据，无法直接用于“永久累积阅读量”展示。
3. **安全与降级边界**：GA4 Service Account 私钥绝不能下发至面向公网的 Cloudflare Worker；同时在 VPS Nginx 兜底或 D1 不可用时，页脚统计条必须无感隐藏，绝不能阻断正文访问或产生布局抖动（CLS）。

### 1.1 核心设计原则

- **展示极简**：每个页面页脚仅展示 2 项指标——中文 `人类阅读` / `AI 与爬虫`，英文 `Human readers` / `AI & Crawlers`；细分明细（AI Bot 与普通爬虫、起始统计日期、更新时间）仅放入悬浮 `title` 提示。
- **中英文独立统计**：按规范化 URL 路径独立累计（例如 `/docs/foo/` 与 `/docs/en/foo/`、`/blogs/bar/` 与 `/blogs/en/bar/`、`/ebooks/book/` 与 `/ebooks/en/book/` 互不合并），而 `/<section>/zh/` 会规范化回 `/<section>/`。
- **写路径隔离**：外部重凭据采集（GA4 + Cloudflare GraphQL）收口于 GitHub Actions 定时任务（Vault JWT OIDC）；公网 Worker 仅持有 D1 绑定，执行只读查询与极轻量的原生 AI/MCP 边缘递增写入。
- **单日去重且幂等**：人类阅读量严格按天执行 `MAX(ga4, cf_rum)` 后跨日累加，绝不做 `ga4 + cf_rum` 求和；所有同步写入支持重复回放而不破坏 Worker 实时记录的 `edge_ai_md` / `edge_mcp` 行。

### 1.2 总体拓扑

```mermaid
flowchart TB
    subgraph Clients["访问端"]
        Human["人类浏览器"]
        Bot["AI Bot / 搜索引擎爬虫"]
        Agent["MCP / Markdown Agent"]
    end

    subgraph Edge["Cloudflare 边缘层 (Proxied DNS)"]
        FG["Fluxgate 网关 (ingress-prod)\n仅转发 /docs* /blogs* /ebooks*"]
        WK["content-edge Worker\n/<section>/_api/page-stats\nAccept: text/markdown · /mcp"]
        Pages["静态站点 (Hugo + OINK v1.9.1)\ndocs · blogs · ebooks · PDF Reader"]
        Cache["Edge Cache"]
    end

    subgraph Storage["永久累积存储"]
        D1[("Cloudflare D1\nxworktech-content-stats\npage_stats_daily + page_stats_totals")]
    end

    subgraph Fallback["兜底源站"]
        Nginx["VPS Nginx 静态回退\n(无 _api/page-stats -> 404 静默隐藏)"]
    end

    subgraph Batch["定时采集控制面 (GitHub Actions + Vault OIDC)"]
        Vault["HashiCorp Vault (vault.svc.plus)\nJWT OIDC 角色最小权限"]
        Sync["cmd/stats-sync (Go)\ncron: 25 */2 * * *"]
        GA4["GA4 Data API v1beta\nProperty 566401945"]
        CFRUM["CF Web Analytics\nrumPageloadEventsAdaptiveGroups"]
        CFZone["CF Zone & AI Crawl Control\nhttpRequestsAdaptiveGroups"]
    end

    Human --> FG
    Bot --> FG
    Agent --> FG
    FG --> WK
    FG -. "故障降级" .-> Nginx
    WK --> Pages
    WK <--> Cache
    WK -->|"只读 totals / waitUntil 写 edge_ai_md, edge_mcp"| D1

    Vault -->|"短期 CF Token 与 GA4 SA JSON"| Sync
    Sync --> GA4
    Sync --> CFRUM
    Sync --> CFZone
    Sync -->|"D1 HTTP API 批量幂等 Upsert"| D1
```

---

## 2. OINK v1.9.1 统一静态渲染层

所有公开内容站点共享 `sites/oink-shared/` 下的模板、脚本与样式，主题版本对齐 `github.com/pgsty/oink@v1.9.1`：

| 组件 / 文件 | 职责与实现要点 |
| --- | --- |
| `sites/oink-shared/layouts/_partials/page-end.html` | 严格对齐 OINK v1.9.1 组合顺序，在 `page-annotation.html` 之后、`pager.html` 之前插入 `page-stats.html`。 |
| `sites/oink-shared/layouts/_partials/page-stats.html` | 通过 `tdOutputFormat` 限制仅在 HTML 输出渲染；带 `d-print-none`；初始状态为 `hidden`；自动从 `/docs/`、`/blogs/`、`/ebooks/` 派生 `data-page-stats-endpoint="/<section>/_api/page-stats"` 与独立的 `data-page-stats-path="{{ .RelPermalink }}"`；输出精确的中英文双语标签。 |
| `sites/oink-shared/assets/js/page-stats.js` | **1,945 字节**（未压缩 `< 2 KB`）原生 Vanilla JS。使用 `IntersectionObserver`（`rootMargin: '240px'`，带不支持时的降级直拉）；用 `Intl.NumberFormat` 格式化数字；仅在 `data.available === true` 时取消 `hidden`；悬浮 `title` 展示 `since`、`updatedAt` 与 AI Bot / 爬虫明细；任何网络或解析异常静默吞掉。 |
| `sites/oink-shared/layouts/_partials/hooks/body-end.html` | 仅在 HTML 输出通过 Hugo 管道 `resources.Get "js/page-stats.js" \| minify \| fingerprint` 加载带指纹脚本。 |
| `sites/oink-shared/assets/css/project.css` | 定义 `.xw-page-stats`，复用 `--blog-rule`、`--blog-muted`（含兜底色）适配明暗双主题，启用 `font-variant-numeric: tabular-nums` 与 `[hidden] { display: none; }`。 |
| `sites/blogs-oink/layouts/blog/home.html`、`sites/ebooks-oink/layouts/book/home.html` | 为非 `_td-content` 首页补齐 `page-stats.html` 渲染入口。 |
| `sites/ebooks-reader/reader.{zh,en}.html`、`reader.css`、`reader.js` | 为自定义 PDF 阅读器挂载中英文页脚条与 `@media print` 隐藏规则；`loadPageStats(slug)` 请求 `/ebooks/_api/page-stats?path=/ebooks/<slug>/` 或 `/ebooks/en/<slug>/`。 |
| `sites/build-pages.sh` | 在构建 `site-blogs` 时同步复制 `oink-shared` 的 `page-stats.js`、`page-end.html`、`page-stats.html` 及 `hooks/body-end.html`。 |
| `sites/verify.py`（`verify_page_stats`） | 构建期断言 `/docs/`、`/blogs/`、`/ebooks/` 均包含 `data-page-stats-path`、`/{prefix}/_api/page-stats` 以及带哈希指纹的 `/js/page-stats.<hash>.js`，并校验阅读器 HTML 标记。 |

---

## 3. Fluxgate 路由边界与 `/<section>/_api/page-stats` API 设计

由于生产 Fluxgate（`ingress-prod`）**仅将 `/docs*`、`/blogs*`、`/ebooks*` 路由至 `content-edge` Worker**，统计读取接口必须挂载于上述三个前缀之下，避免新增全局 `/api/*` 跨服务路由冲突：

- `GET /docs/_api/page-stats?path=<pathname>`
- `GET /blogs/_api/page-stats?path=<pathname>`
- `GET /ebooks/_api/page-stats?path=<pathname>`

同时支持 `HEAD` 与 `OPTIONS`，并在 `workers/content-edge/src/index.ts` 中**先于**静态 Pages 代理与旧版重定向处理器注册。

### 3.1 响应契约

**命中或尚无记录（HTTP 200）**

```json
{
  "available": true,
  "path": "/docs/whitepapers/content-edge-cumulative-page-views-whitepaper/",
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

- 记录不存在时仍返回 `available: true` 及全 `0` 计数，并采用短缓存以便新页面尽快更新。
- 路径非法（非内容前缀、含 `..` 遍历、控制字符、静态资源后缀、非同源完整 URL、畸形百分号编码）返回 **HTTP 400**。
- 当 `CONTENT_STATS_DB` 未绑定或 D1 查询抛错时返回 **HTTP 200** `{"available": false}` 与 `Cache-Control: no-store`，且**在查询 Edge Cache 之前**检查 D1 绑定可用性，防止无库环境返回陈旧缓存。

### 3.2 缓存与跨域策略

| 场景 | HTTP 状态 | `Cache-Control` | 说明 |
| --- | --- | --- | --- |
| D1 命中记录 | `200` | `public, max-age=300, s-maxage=900, stale-while-revalidate=3600` | 写入 Cloudflare Edge Cache，附 `Access-Control-Allow-Origin: *` |
| D1 无记录（返回 0） | `200` | `public, max-age=60, s-maxage=120, stale-while-revalidate=300` | 避免冷门或新发页面长时间缓存 0 值 |
| D1 未绑定或异常 | `200` | `no-store` | `available: false`，前端保持 `hidden` |
| 非法 `path` 参数 | `400` | `no-store` | 拒绝非内容路径探测 |

---

## 4. 四大外部数据源与两个边缘原生计数器

本方案融合 **4 个外部统计源**（由 Go 定时采集器 `cmd/stats-sync` 拉取）与 **2 个边缘原生计数器**（由 `content-edge` Worker 通过 `waitUntil` 异步写入）：

| `source` 常量 | 数据源 | 采集方式 / 接口 | 归类指标 | 关键特性 |
| --- | --- | --- | --- | --- |
| `ga4` | Google Analytics 4 | Data API v1beta（`properties/566401945:runReport`） | 人类候选值（与 `cf_rum` 取日最大值） | Go 标准库 `crypto/rsa` + `crypto/sha256` 签发 RS256 Service Account JWT，零重型 GCP SDK 依赖；支持 `offset`/`limit` 分页 |
| `cf_rum` | Cloudflare Web Analytics | GraphQL `rumPageloadEventsAdaptiveGroups` | 人类候选值（与 `ga4` 取日最大值） | 支持多 `siteTag` 逗号分隔、按日按路径拉取；无 Cookie，可覆盖广告拦截用户 |
| `cf_ai_bot` | Cloudflare Zone Analytics + AI Crawl Control | GraphQL `httpRequestsAdaptiveGroups`（`edgeResponseStatus: 200`） | `ai_bot_total` | 读取 `verifiedBotCategory`（`AI Crawler`、`AI Assistant`、`AI Search`）及已知 AI Bot `userAgent` 兜底识别 |
| `cf_crawler` | Cloudflare Zone Analytics + AI Crawl Control | GraphQL `httpRequestsAdaptiveGroups`（`edgeResponseStatus: 200`） | `crawler_total` | 归类 `Search Engine Crawler`、`Feed Fetcher`、`Page Preview`、`Monitoring & Analytics` 等其他已验证爬虫 |
| `edge_ai_md` | Worker 原生 Markdown 内容协商 | `content-edge` `wantsMarkdown` 200 GET（MISS 与 HIT 均计） | `ai_bot_total` | 边缘 `waitUntil` 非阻塞递增，无需额外日志管道 |
| `edge_mcp` | Worker 原生 MCP 读文章工具 | `content-edge` `mcp.ts` `read_article` 成功回调（`onArticleRead`） | `ai_bot_total` | 精确捕捉 AI Agent 通过 `/mcp` 消费文章的次数 |

> **说明**：Cloudflare Zone Analytics 仅统计**开启 Orange Cloud（`proxied=true`）**的域名流量；`httpRequestsAdaptiveGroups` 当前实测同时支持 `verifiedBotCategory` 与 `userAgent` 字段，代码仍保留计划不支持 `userAgent` 时的自动降级查询。

---

## 5. Cloudflare 31 天留存约束与 D1 幂等日聚合

由于 Cloudflare GraphQL Analytics 细粒度数据仅保留 **31 天**，系统将 **Cloudflare D1（`xworktech-content-stats`）** 作为永久累积事实库，拆分日明细表与汇总宽表：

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

### 5.1 幂等写入与并发保护

- **按参数上限分批写入**：Cloudflare D1 HTTP API 单条查询存在绑定参数数量限制，`internal/stats/d1.go` 按 `<= 18` 行/批写入 `page_stats_daily`（90 个参数）、`<= 12` 行/批写入 `page_stats_totals`（96 个参数）、`<= 50` 路径/批回查日明细。
- **严禁覆盖边缘原生源**：同步器执行 `ON CONFLICT(path, day_utc, source) DO UPDATE SET views = excluded.views, updated_at = excluded.updated_at` 时**仅写入四个外部采集源**；重算 `page_stats_totals` 时会读取 D1 中已有的全部 `source` 行，从而完整保留 Worker 实时写入的 `edge_ai_md` 与 `edge_mcp`。
- **增量窗口与回填**：GitHub Actions 默认每 2 小时执行一次（`cron: "25 */2 * * *"`），增量窗口为 `[T-2, T]`（`--days=3`），覆盖时区差异与 GA4 延迟；同时支持 `--backfill-from=YYYY-MM-DD`、`--recompute-all`、`--dry-run` 与 `--export-snapshot`。
- **Worker 非阻塞写入**：`recordEdgeAiRead` 优先使用 `db.batch`，若运行环境不支持则回退为顺序 `run()`，并吞掉全部异常，确保不影响实时内容返回。

---

## 6. 按日 `MAX(ga4, cf_rum)` 人类去重模型

同一人类读者访问页面时，往往同时触发 GA4 JavaScript 上报与 Cloudflare Web Analytics RUM 信标。**绝对不能将 `ga4` 与 `cf_rum` 直接相加**，否则会造成接近 2 倍的系统性虚高。

统一汇总公式（`internal/stats/rollup.go` `ComputeTotals`）：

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

同时记录 `since_date`（该路径出现非零统计的最早 UTC 日期）与 JSON 格式明细 `breakdown_json`。

### 6.1 示例对比

| UTC 日期 | `ga4` | `cf_rum` | 错误做法（相加） | 正确做法（`MAX`） | 原因说明 |
| --- | ---: | ---: | ---: | ---: | --- |
| `2026-12-28` | 42 | 50 | 92 | **50** | 8 位访客拦截了 GA4 但被 CF RUM 捕获 |
| `2026-12-29` | 61 | 55 | 116 | **61** | GA4 包含单页跳转或未上报 RUM 的会话 |
| **合计** | 103 | 105 | 208（虚高 87%） | **111** | 按日取较大值，既去重又补盲 |

---

## 7. 关键生产发现：Cloudflare Web Analytics 的 `site_token` 与 `site_tag`

在生产 GraphQL 冒烟验证中发现一个极易导致“HTTP 200 但静默返回 0 行”的陷阱：

- **JS Beacon / 控制台展示值**通常是 **`site_token`**；
- **GraphQL `rumPageloadEventsAdaptiveGroups`** 过滤参数 `siteTag` 必须传入 **`site_tag`**；
- 若误将 `site_token` 当作 `siteTag` 传入，API 不会报错，而是静默返回空数组（0 行）。

必须通过 Cloudflare API `/accounts/{accountId}/rum/site_info/list` 获取真实 `site_tag`：

| 站点 | `auto_install` | `site_tag`（GraphQL 必用） | `site_token`（仅信标使用） | 7 日验证量级 |
| --- | --- | --- | --- | --- |
| `xworktech.com` | `true` | `ce0e67182aaa4fc29e98e32570ad294e` | `cfd8cbf91d9a43dfb4ff560dbda82a4d` | 606 pageloads / 461 visits |
| `xworkmate.com` | `true` | `57d777d5dc18460bb23a6a09ed78aec0` | — | 41 pageloads / 15 visits |
| `xworkmate.svc.plus` | `false` | `576efddbc46d4252b60e7a28eb4fa809` | `74887e4c941547f4a8791f0d8a38ef0f` | 42 pageloads / 28 visits |

---

## 8. 中英文独立规范化 URL 与双端一致性

Go 同步器（`internal/stats/normalize.go`）与 Edge Worker（`workers/content-edge/src/page-stats.ts`）必须对同一原始路径输出**逐字节一致**的规范路径，否则会出现写入键与读取键错位：

1. **剥离查询串与锚点**：去除 `?query` 与 `#fragment`；Worker 允许同源完整 URL 并拒绝外源 URL。
2. **安全校验**：解码 UTF-8，拒绝畸形百分号编码、ASCII 控制字符（`< 0x20` 或 `0x7f`）及 `..` 目录遍历（含编码后的 `%2e%2e`）。
3. **冗余清理与后缀处理**：折叠重复斜杠，大小写不敏感地剥离尾部 `/index.html` 与 `/index.htm`，强制 HTML 路由保留尾斜杠 `/`。
4. **默认语言规范化与双语隔离**：将 `/docs/zh/`、`/blogs/zh/`、`/ebooks/zh/`（及无尾斜杠形式）收敛到 `/docs/`、`/blogs/`、`/ebooks/`；严格保留 `/docs/en/`、`/blogs/en/`、`/ebooks/en/` 与中文路径完全独立。
5. **前缀与静态资源过滤**：仅放行 `/docs/`、`/blogs/`、`/ebooks/`，拒绝 `/_api/` 及 `.css`、`.js`、`.png`、`.svg`、`.json`、`.xml`、`.woff2`、`.pdf`、`.webp`、`.ico`、`.txt`、`.md` 等静态资源。
6. **历史 301 重定向归并**：读取只读清单 `workers/content-edge/redirects-map.json`（含环路检测与 UTF-8 编码别名兼容），将旧 URL 历史流量折算进现行规范路径。

### 8.1 前端双语显示规范

| 语言 | 展示项 1（`data-stat="human"`） | 展示项 2（`data-stat="bot"`） | 默认 `title` 提示 |
| --- | --- | --- | --- |
| 中文（`zh`） | `人类阅读` | `AI 与爬虫` | `累积阅读（中英文页面独立统计）` |
| 英文（`en`） | `Human readers` | `AI & Crawlers` | `Cumulative views (counted per language page)` |

---

## 9. Vault OIDC 最小权限凭据链路与优雅降级

### 9.1 凭据隔离边界

- **Edge Worker 零外部密钥**：`content-edge` Worker 仅绑定 `CONTENT_STATS_DB`（Cloudflare D1），绝不接触 GA4 Service Account 私钥、Cloudflare API Token 或 Vault Token。
- **GitHub Actions Vault JWT OIDC**：`.github/workflows/sync-page-stats.yml` 通过角色 `github-actions-content-service-edge-prod`（`bound_claims.job_workflow_ref` 精确绑定 `shipyard-kit/content-service/.github/workflows/sync-page-stats.yml@refs/heads/main`）动态读取两处 KV v2 路径：
  - `kv/data/prod/serverless/cloudflare`（`CLOUDFLARE_ACCOUNT_ID`、`CLOUDFLARE_API_TOKEN`，账号级 Token 通过 `/accounts/{acct}/tokens/verify` 校验）
  - `kv/data/prod/platform/gcp/ga4-content-stats`（`ga4_property_id`、`gcp_project_id`、`service_account_email`、`service_account_json`）
- **失败严格传播（禁止假绿）**：当 GA4 返回 `403 PERMISSION_DENIED` 等错误时，`sync-page-stats.yml` 直接失败告警，绝不静默跳过。

### 9.2 VPS Nginx 与异常优雅降级

当站点流量回退至 VPS Nginx（无 `/<section>/_api/page-stats` 路由返回 `404`）、D1 绑定缺失或网络抖动时：

1. Worker 侧返回 `200 { available: false }`（`no-store`），异步写入异常全部吞掉，**正文 HTML / Markdown / MCP 响应不受任何影响**。
2. 前端统计条初始带 `hidden` 属性，仅在响应体满足 `available === true` 时显示；遇到 `404`、非 `2xx` 或 `available: false` 时维持隐藏，**零控制台报错、零 CLS 布局跳动**。

---

## 10. 上线前置与运维操作速查

1. **首次开通前必须完成 GA4 只读授权**：为 GA4 Property `566401945` 授予 `content-stats-ga4-reader@xworktech-analytics.iam.gserviceaccount.com` **Viewer** 角色（Admin UI 或带 `analytics.edit` scope 的 CLI）。
2. **首次历史回填**：授权生效后手动触发 `sync-page-stats.yml`（`workflow_dispatch`），指定 `backfill_from`（如 `2026-12-01`）完成首次幂等回填。
3. **日常巡检**：关注 `sync-page-stats.yml` 每 2 小时调度结果；如调整重定向映射或统计口径，可用 `--recompute-all` 仅重算 `page_stats_totals`，完整保留已累积的日明细。
