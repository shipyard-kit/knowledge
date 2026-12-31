# `content-service` 累积阅读量统计交付执行记录（2026-12-31）

- **日期**：2026-12-31
- **目标仓库与分支**：`shipyard-kit/content-service` 分支 `feat/page-view-stats`
- **工作区**：`/Users/shenlan/workspaces/content-service-page-stats`
- **配套白皮书**：
  - 中文：[`CN/docs/whitepapers/content-edge-cumulative-page-views-whitepaper.md`](../../../CN/docs/whitepapers/content-edge-cumulative-page-views-whitepaper.md)
  - 英文：[`EN/docs/whitepapers/content-edge-cumulative-page-views-whitepaper.md`](../../../EN/docs/whitepapers/content-edge-cumulative-page-views-whitepaper.md)
- **安全声明**：本记录仅包含非敏感资源 ID、权限名称、Vault 路径与验证状态；**不包含任何密钥、Vault Token、Cloudflare Token、私钥或原始 Service Account JSON**。

---

## 一、多轨道 Swarm 分工与执行状态

| 轨道（Agent） | 文件 / 资源所有权 | 状态 | 关键交付与发现 |
| --- | --- | --- | --- |
| `ops-creds` | Cloudflare / Vault / GCP / DNS / D1 审计、开通与首次回填（不改业务代码） | 完成（`#42`） | D1 建库并执行迁移、Vault KV 与 OIDC 策略更新、GCP SA 创建入库、`www.xworktech.com` 开启 Proxied、发现 `site_token` vs `site_tag` 差异、GA4 `566401945` Viewer 绑定后完成首次全量回填与 D1 审计 |
| `sync-backend` | `db/migrations/**`、`internal/stats/**`、`cmd/stats-sync/**`、`.github/workflows/sync-page-stats.yml` | 完成（`#16`、`#20`、`#36`） | D1 DDL、四源采集器、按日 `MAX(ga4, cf_rum)` 去重、幂等批量写入、定时工作流、单测、`#20` 规范化一致性修复及 `#36` Cloudflare 30 天留存窗口裁剪 |
| `edge-worker` | `workers/content-edge/**` | 完成 | `CONTENT_STATS_DB` 绑定、`/{docs,blogs,ebooks}/_api/page-stats`、Edge Cache 与降级、`edge_ai_md` / `edge_mcp` 非阻塞计数、38 项单测与 `#19` 一致性修复 |
| `ui-oink` | `sites/**` | 完成 | OINK v1.9.1 `page-end.html`、`page-stats.html`、`page-stats.js`（1,945 B）、`project.css`、blogs/ebooks 首页、PDF 阅读器、`build-pages.sh`、`verify.py` |
| `verifier` | 全仓只读集成与安全审计 | 通过（`#21`） | Go vet/race、Worker typecheck/38 tests、bash/py_compile、敏感信息扫描（28 文件 0 命中）、两处规范化缺陷回归通过 |

---

## 二、已开通的非敏感基础设施与凭据平面清单

### 2.1 Cloudflare 账号、D1、Zone 与 DNS

| 项目 | 非敏感值 / 状态 | 备注 |
| --- | --- | --- |
| `cf_account_id` | `e71be5efb76a6c54f78f008da4404f00` | — |
| Cloudflare API Token（元数据 ID） | `2ae3e7d92055bf98a8f0a4f75fac33ed` | 账号级 Token；`/accounts/{acct}/tokens/verify` 返回 `200 active`（`/user/tokens/verify` 返回 `401` 属账号级预期行为） |
| 已验证 Token 能力 | Zones Read、DNS R/W、Rulesets Read、SSL Settings Read、D1 R/W/Query、Workers Read、Pages Read、RUM Site Info Read、Account Analytics GraphQL、Zone Analytics GraphQL | `rumPageloadEventsAdaptiveGroups` 与 `httpRequestsAdaptiveGroups`（含 `verifiedBotCategory`、`userAgent`）均返回 `200, errors=None` |
| `d1_database_name` | `xworktech-content-stats` | 已应用 `db/migrations/0001_page_stats.sql`（`200 OK`） |
| `d1_database_id` | `e4389049-1f87-411e-83f7-4c2cb434f1d6` | 已核验表 `page_stats_daily`、`page_stats_totals` 及索引 `idx_page_stats_daily_path`、`idx_page_stats_daily_day_utc` |
| `xworktech_zone_id` | `a342f194bf4f598ee62709ea2e4c885d` | `ssl: full`；apex 已为 `proxied=true` |
| `www.xworktech.com` DNS 变更 | 记录 ID `1ad1f2aba8af47a43a3b0d33f66e3f10`（`A 152.32.131.48`） | 预检返回 `308 -> https://xworktech.com/` 后将 `proxied` 从 `false` 调整为 `true`（`200 OK`；经 `1.1.1.1` 与 CF Edge 复核返回 `HTTP/2 308`、`server: cloudflare`）。`selfhost-prod.xworktech.com` 保持 `proxied=false` 未改动 |
| `xworkmate_zone_id` | `be406bf7e094a41e74c31ba53ab4a76e` | `ssl: strict`；`@`、`www`、`console` 均已为 `proxied=true` |

### 2.2 Cloudflare Web Analytics 真实 `site_tag`（关键纠偏）

初始任务简报中的两个 ID 实为 `site_token`，作为 GraphQL `siteTag` 查询时会静默返回 0 行。经 `/rum/site_info/list` 核验后，真实配置如下：

| 站点 | `auto_install` | `site_tag`（已写入工作流） | `site_token` | 7 日冒烟数据 |
| --- | --- | --- | --- | --- |
| `xworktech.com` | `true` | `ce0e67182aaa4fc29e98e32570ad294e` | `cfd8cbf91d9a43dfb4ff560dbda82a4d` | 606 pageloads / 461 visits |
| `xworkmate.com` | `true` | `57d777d5dc18460bb23a6a09ed78aec0` | — | 41 pageloads / 15 visits |
| `xworkmate.svc.plus` | `false` | `576efddbc46d4252b60e7a28eb4fa809` | `74887e4c941547f4a8791f0d8a38ef0f` | 42 pageloads / 28 visits |

### 2.3 GCP / GA4 与 HashiCorp Vault

| 项目 | 非敏感值 / 路径 | 说明 |
| --- | --- | --- |
| `VAULT_ADDR` | `https://vault.svc.plus` | — |
| Cloudflare Vault 路径 | `kv/prod/serverless/cloudflare`（v4） | 键：`CLOUDFLARE_ACCOUNT_ID`、`CLOUDFLARE_API_TOKEN`（工作流读取路径 `kv/data/prod/serverless/cloudflare`） |
| GA4 Vault 路径 | `kv/prod/platform/gcp/ga4-content-stats`（v1） | 键：`ga4_property_id`、`gcp_project_id`、`service_account_email`、`service_account_json`（工作流读取路径 `kv/data/prod/platform/gcp/ga4-content-stats`） |
| Vault Policy 与 JWT Role | `github-actions-content-service-edge-prod` | 新增读取 `kv/{data,metadata}/prod/platform/gcp/ga4-content-stats` 权限；`bound_claims.job_workflow_ref` 新增 `shipyard-kit/content-service/.github/workflows/sync-page-stats.yml@refs/heads/main`（保留原 `deploy-content-edge.yml@refs/heads/main`） |
| GCP 项目 | `xworktech-analytics`（`1075322839786`） | `analyticsadmin.googleapis.com` 与 `analyticsdata.googleapis.com` 已启用 |
| `ga4_property_id` | `566401945` | `xworktech.com` |
| `ga4_service_account_email` | `content-stats-ga4-reader@xworktech-analytics.iam.gserviceaccount.com` | Key ID：`71d6ce029699698789f9c3e5ada358368081a241`；已直写 Vault 并立即删除本地临时密钥文件；SA OAuth JWT 换取 Token 返回 `200 OK`。已通过官方 Google OAuth 2.0 Playground 调用 `POST /v1alpha/properties/566401945/accessBindings`（`HTTP/1.1 200 OK`，规避 GA4 Web UI 校验 bug；已确认 `haitaopan@xworktech.com` 具备 Administrator 权限）完成 `predefinedRoles/viewer` 绑定；7d `runReport` 冒烟返回 `200 OK`、`rowCount: 3924` |

---

## 三、`shipyard-kit/content-service`（`feat/page-view-stats`）文件变更清单

### 3.1 同步后端、Schema 与工作流（`sync-backend`）

- `db/migrations/0001_page_stats.sql`：创建 `page_stats_daily`（含 `path`、`day_utc` 索引）与 `page_stats_totals`。
- `internal/stats/types.go`：定义 `ga4`、`cf_rum`、`cf_ai_bot`、`cf_crawler`、`edge_ai_md`、`edge_mcp` 及模型结构体。
- `internal/stats/normalize.go`：规范化路径、CN/EN 独立计数、只读 `redirects-map.json` 归并、`/zh/` 首页收敛、控制字符与 `..` 遍历拒绝、`ClassifyBotCategory`。
- `internal/stats/ga4.go`：GA4 Data API v1beta 采集器（stdlib RS256 JWT + `offset`/`limit` 分页）。
- `internal/stats/cloudflare.go`：CF RUM 与 Zone/AI Crawl Control GraphQL 采集器（含无 `userAgent` 自动回退）；`#36` 新增 `cfMaxRetentionDays = 30` 与 `ClampCloudflareStart(startDate, endDate)`，在 `enumerateDays` 中自动裁剪至 `[max(start, end-29d), end]` 以匹配 Cloudflare 31 天滚动留存窗口。
- `internal/stats/rollup.go`：`ComputeTotals`（按日 `MAX(ga4, cf_rum)` 人类去重、AI+爬虫汇总、最早 `since_date`、明细 JSON）。
- `internal/stats/d1.go`：D1 HTTP API 批量参数化写入（日明细 `<= 18` 行/批、汇总 `<= 12` 行/批、查询 `<= 50` 路径/批），保留 Worker 原生 `edge_ai_md`/`edge_mcp`。
- `internal/stats/stats_test.go`：纯内存 `RoundTripper` 单测（零网络/端口绑定），覆盖规范化、重定向、去重、幂等双跑及 `#36` `TestClampCloudflareRetentionWindow`。
- `cmd/stats-sync/main.go`：CLI（`--backfill-from`、`--days`、`--redirects-map`、`--dry-run`、`--recompute-all`、`--export-snapshot`）；`#36` `collectCloudflare` 调用 `ClampCloudflareStart` 并在触发裁剪时输出日志（GA4 仍保留完整 `startDate..endDate` 区间）。
- `.github/workflows/sync-page-stats.yml`：定时 `25 */2 * * *` + `workflow_dispatch`（`backfill_from`、`recompute_all`、`dry_run`），已接线真实 `d1_database_id`、`CLOUDFLARE_ZONE_IDS`、真实 `CLOUDFLARE_SITE_TAGS` 与 Vault 路径。

### 3.2 Edge Worker（`edge-worker`）

- `workers/content-edge/wrangler.toml`：启用 `[[d1_databases]]`（`binding = "CONTENT_STATS_DB"`、`database_name = "xworktech-content-stats"`、`database_id = "e4389049-1f87-411e-83f7-4c2cb434f1d6"`）。
- `workers/content-edge/src/page-stats.ts`：`normalizeStatsPath`、`handlePageStatsRequest`（缓存、400 校验、D1 未绑定/异常返回 `200 { available: false }` `no-store`）、`recordEdgeAiRead`（`batch` + 顺序 `run()` 回退、异常吞没）。
- `workers/content-edge/src/mcp.ts`：新增可选 `onArticleRead` 钩子。
- `workers/content-edge/src/index.ts`：注册 `GET`/`HEAD`/`OPTIONS` `/{docs,blogs,ebooks}/_api/page-stats`（位于静态/重定向处理之前），并将 `wantsMarkdown` 200 GET（MISS 与 HIT）及 MCP `read_article` 接入 `waitUntil` 写入。
- `workers/content-edge/test/page-stats.test.ts`：Mock D1 全链路单测。

### 3.3 统一渲染 UI（`ui-oink`）

- `sites/oink-shared/layouts/_partials/page-end.html`：对齐缓存 `github.com/pgsty/oink@v1.9.1`。
- `sites/oink-shared/layouts/_partials/page-stats.html`：双语两项统计 HTML 片段（HTML-only、`d-print-none`、默认 `hidden`）。
- `sites/oink-shared/assets/js/page-stats.js`：1,945 字节 Vanilla JS（`IntersectionObserver` + `Intl.NumberFormat` + 静默错误）。
- `sites/oink-shared/layouts/_partials/hooks/body-end.html`：Hugo `minify | fingerprint` 资源注入。
- `sites/oink-shared/assets/css/project.css`：`.xw-page-stats` 明暗主题样式。
- `sites/blogs-oink/layouts/blog/home.html`、`sites/ebooks-oink/layouts/book/home.html`：首页接入 `page-stats.html`。
- `sites/ebooks-reader/reader.zh.html`、`reader.en.html`、`reader.css`、`reader.js`：PDF 阅读器双语页脚条与 `loadPageStats(slug)`。
- `sites/build-pages.sh`：同步复制 `oink-shared` 统计资产至 `site-blogs`。
- `sites/verify.py`：`verify_page_stats` 构建期断言。

---

## 四、验证证据与缺陷闭环

### 4.1 审计中发现并修复的双端一致性缺陷（`#18`–`#20`）

1. **`edge-worker`（`#19`）**：`workers/content-edge/src/page-stats.ts` 原先未剥离尾部 `/index.html` / `/index.htm`，导致返回 `/docs/foo/index.html/` 而非 `/docs/foo/`。已在 `validateSingleStatsPath` 修复（大小写不敏感）并在 `test/page-stats.test.ts` 补齐 4 组用例。
2. **`sync-backend`（`#20`）**：`internal/stats/normalize.go` 原先未将 `/<section>/zh/` 收敛到 `/<section>/`，且未拒绝 ASCII 控制字符与 `..` 遍历（含 `%2e%2e`）。已补齐 `canonicalHomeRedirects`、安全拒绝规则与 11 组测试用例。

### 4.2 `verifier` 最终只读验收结果（`#21`）

| 检查项 | 结果 | 关键证据 |
| --- | --- | --- |
| `go vet ./... && go test -race -count=1 ./...` | **PASS** | 全包通过（`docs.svc.plus/internal/stats` 1.205s；`cmd/stats-sync` 无独立测试文件，`go build -o /dev/null ./cmd/stats-sync` OK） |
| Worker `npm run typecheck && npm test`（Node v24.20.0） | **PASS** | `tsc --noEmit` 0 errors；38/38 tests passed（198ms） |
| `bash -n sites/build-pages.sh && py_compile sites/verify.py` | **PASS** | `page-stats.js` 1,945 bytes（`< 2 KB`）；`verify_page_stats` 6 正向 + 1 负向冒烟通过；本机无 `hugo`，已直接对照缓存 `oink@v1.9.1` 核验模板 |
| 配置解析（`wrangler.toml` / `sync-page-stats.yml`） | **PASS** | Python `tomllib` 与 Ruby YAML 校验均合法 |
| 敏感信息扫描 | **PASS** | 28 个新增/修改文件（私钥、GCP SA JSON、AWS/CF/Vault/GitHub/OpenAI Token 模式）：**0 命中** |
| CN/EN 独立计数与双语 2 项展示 | **PASS** | 双端规范化器与 `page-stats.html` / `reader.{zh,en}.html` / `verify.py` 全部对齐 |
| Fluxgate 路由、D1 Schema、去重、幂等与降级 | **PASS** | `d1_database_id`、`CLOUDFLARE_ZONE_IDS`、真实 `site_tag`、Vault 路径全部一致；无孤立临时产物 |

### 4.3 留存窗口裁剪修复（`#36`）

首次回填预检中，`ops-creds`（`#34`）发现 `internal/stats/cloudflare.go` 的 `enumerateDays` 在传入早于 30 天的 `--backfill-from=2025-01-01` 时未按 Cloudflare 31 天留存上限裁剪。`sync-backend`（`#36`）完成如下闭环：

- `internal/stats/cloudflare.go`：新增 `cfMaxRetentionDays = 30` 与 `ClampCloudflareStart(startDate, endDate)`，自动裁剪 `FetchRUM` 与 `FetchZoneBots`。
- `cmd/stats-sync/main.go`：`collectCloudflare` 触发裁剪时记录日志，同时保持 GA4 全量区间不变。
- `internal/stats/stats_test.go`：新增 `TestClampCloudflareRetentionWindow`（验证 `2025-01-01..2026-12-31` 裁剪为 `2026-12-02..2026-12-31` 共 30 天、短区间保持不变、`FetchRUM` 精确发起 30 次日查询）。
- 回归校验：`go vet ./... && go test -race -count=1 ./...` **PASS**（`docs.svc.plus/internal/stats` 1.873s，含 `cmd/stats-sync` 构建 OK）。

### 4.4 首次生产全量回填与 D1 审计结果（`#42`）

**采集执行记录**（目标 D1：`xworktech-content-stats` / `e4389049-1f87-411e-83f7-4c2cb434f1d6`）：

- **GA4 7d 冒烟**：`properties/566401945:runReport` 返回 `200 OK`，`rowCount: 3924`。
- **GA4 全量回填**（`--backfill-from=2025-01-01`）：`rc=0`，同步 `11,452` 条日行 / `3,230` 个唯一路径（`2026-12-20..2026-12-31`）。
- **CF RUM 30d**（`site_tags`: `ce0e67182aaa4fc29e98e32570ad294e,57d777d5dc18460bb23a6a09ed78aec0,576efddbc46d4252b60e7a28eb4fa809`）：`rc=0`，同步 `113` 条日行 / `103` 个唯一路径。
- **CF Zone bots**（`task-152`，`--backfill-from=2025-01-01`，自动裁剪至 `2026-12-02..2026-12-31`，Zones: `a342f194bf4f598ee62709ea2e4c885d,be406bf7e094a41e74c31ba53ab4a76e`）：`rc=0`，同步 `18,143` 条日行 / `3,988` 个唯一路径。

**`page_stats_daily` 分源审计（共 `29,708` 行 / `4,009` 规范化路径）**：

| `source` | 行数 | 累计 `views` | 日期范围（UTC） |
| --- | ---: | ---: | --- |
| `ga4` | `11,452` | `13,020` | `2026-12-20..2026-12-31` |
| `cf_rum` | `113` | `205` | `2026-12-26..2026-12-31` |
| `cf_ai_bot` | `9,293` | `14,138` | `2026-12-05..2026-12-31` |
| `cf_crawler` | `8,850` | `15,102` | `2026-12-15..2026-12-31` |

**`page_stats_totals` 汇总核验（共 `4,009` 条路径，`min_since: 2026-12-05`，`max_updated: 2026-12-31T09:03:11Z`）**：

- `sum_human`: **`13,194`**（按日 `MAX(ga4, cf_rum)` 去重已验证：`13,020 <= 13,194 < 13,020 + 205 = 13,225`）
- `sum_ai_bot`: **`14,138`**（与 `cf_ai_bot` 精确一致）
- `sum_crawler`: **`15,102`**（与 `cf_crawler` 精确一致）
- `sum_bot`: **`29,240`**（`14,138 + 15,102`）

**Top 5 规范化路径（按 `human_total + bot_total` 排序）**：

| 排名 | 规范化路径 | `human_total` | `bot_total`（`ai` / `crawler`） | 合计 |
| ---: | --- | ---: | ---: | ---: |
| 1 | `/blogs/02-iac-devops/cloud-infrastructure-devsecops-baseline/README/` | `139` | `182`（`77` / `105`） | `321` |
| 2 | `/docs/` | `64` | `149`（`67` / `82`） | `213` |
| 3 | `/blogs/` | `84` | `101`（`64` / `37`） | `185` |
| 4 | `/blogs/00-global/` | `84` | `93`（`50` / `43`） | `177` |
| 5 | `/blogs/03-observability/` | `91` | `77`（`32` / `45`） | `168` |

**中英文独立计数核验**：

| 中文路径 | 中文统计（`human` / `bot`：`ai` / `crawler`） | 英文路径 | 英文统计（`human` / `bot`：`ai` / `crawler`） |
| --- | --- | --- | --- |
| `/blogs/` | `84` / `101`（`64` / `37`） | `/blogs/en/` | `13` / `22`（`3` / `19`） |
| `/docs/` | `64` / `149`（`67` / `82`） | `/docs/en/` | `8` / `19`（`8` / `11`） |
| `/ebooks/` | `52` / `37`（`16` / `21`） | `/ebooks/en/` | `7` / `13`（`5` / `8`） |

---

## 五、收尾与上线步骤

已完成（不再阻塞）：
- [x] **GA4 Property `566401945` Viewer 绑定**：已确认 `haitaopan@xworktech.com` 为 Administrator，因 GA4 Web UI 校验 bug，改用官方 Google OAuth 2.0 Playground 调用 `POST /v1alpha/properties/566401945/accessBindings`（`HTTP/1.1 200 OK`）完成 `content-stats-ga4-reader@xworktech-analytics.iam.gserviceaccount.com` → `predefinedRoles/viewer` 绑定。
- [x] **首次生产全量回填与 D1 审计**：`29,708` 日明细行与 `4,009` 条汇总记录已落库并通过去重与双语独立性校验（详见 4.4）。

待执行：
1. **提交、推送并发起 PR**：
   - `shipyard-kit/content-service`（分支 `feat/page-view-stats`）
   - `shipyard-kit/knowledge`（分支 `docs/content-page-views-whitepaper`）
2. **合入 PR 并部署边缘与静态站点**：部署 `content-edge` Worker（带 `CONTENT_STATS_DB` 绑定）与 `docs` / `blogs` / `ebooks` / PDF 阅读器静态构建产物。
3. **线上端到端验收**：抽检 `/docs/`、`/docs/en/`、`/blogs/`、`/blogs/en/`、`/ebooks/` 与 PDF 阅读器页脚双指标展示、悬浮明细、`Accept: text/markdown` / MCP `read_article` 实时递增、回退场景无感隐藏，并确认 `sync-page-stats.yml` 定时任务首轮自动调度全绿。
