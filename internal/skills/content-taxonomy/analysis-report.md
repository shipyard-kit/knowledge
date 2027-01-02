# docs / blogs 文章标签汇总分析与优化建议

- 分析时间：2027-01-02 13:39（北京时间）
- 源仓库：shipyard-kit/knowledge `main`，版本 `00fcd76`（PR #578，13:12 北京时间合入）
- 线上范围：从 https://xworktech.com/docs/ 与 https://xworktech.com/blogs/ 出发递归抓取，覆盖中英文
- 性质：只分析。没有修改线上标签，没有提交，没有部署。
- 脚本：同目录 [analyze_tags.py](analyze_tags.py)。抓取缓存和逐页原始输出不入库。
- 逐页清单和抓取缓存未写入本仓库。

## 一、当前盘点

### 1. 抓取范围

| 项目 | 数量 |
|---|---:|
| 递归抓取到的 URL | 1515 |
| 按 canonical 去重后的页面 | 1480 |
| 重复别名 URL（分页、`/docs` 与 `/docs/`、不带 `.zh` 的旧博客地址、`/reference/index/`） | 35 |
| 返回 200 | 1393（去重后） |
| 返回 404 | 87 |

404 中 53 个是正文里指向源码文件的相对链接（如 `.go`、`.sql`、`.sh`、`.yml`），34 个是页面链接。其中博客有 15 个左右是缺少 `.zh` 后缀、且没有旧地址跳转的系列内链接，例如 `/blogs/03-observability/observability-server-core/`。

去重后的内容页（文章页 + 栏目/章节落地页 + 系列 README 落地页）：

| 站点/语言 | 内容页 | 有标签 | 无标签 | 有标签比例 | 不同标签数 | 有标签页平均标签数 | ≥6 个标签 |
|---|---:|---:|---:|---:|---:|---:|---:|
| docs 中文 | 482 | 134 | 348 | 28% | 25 | 3.81 | 23 |
| docs 英文 | 457 | 134 | 323 | 29% | 25 | 3.81 | 23 |
| blogs 中文 | 155 | 84 | 71 | 54% | 25 | 3.35 | 3 |
| blogs 英文 | 155 | 81 | 74 | 52% | 25 | 3.43 | 3 |

源仓库发布视图（content-sync 生成，已应用 `IGNORE.md`）的结果一致：docs 中英文各 25 个标签，blogs 中英文各 25 个标签。线上页面显示的标签与源 frontmatter 可比对 1226 页，不一致 0 页。

### 2. 标签频率（线上，中文）

- docs：architecture 48，docs 37，xworkmate 35，xconnect 33，operations 30，gitops 28，security 26，observability 24，agent-teams 23，networking 20，ai-collaboration 17，postgresql 17，mcp 17，deepseek-harness 17，ai-workspace 16，multi-cloud 16，cloudflare 15，vault 15，fluxgate 14，website 13，open-platform 13，release 12，performance 10，xconnect-zero 10，k3s 5
- blogs：gitops 20，observability 19，workshop 17，vault 16，networking 15，sre 15，k3s 14，multi-cloud 14，ai-saas-observability 14，security 13，xworkmate 13，xconnect 11，ai-agents 11，zero-trust 11，operations 11，architecture 11，open-platform 10，finops 10，indie-dev 9，ai-gateway 7，postgresql 5，fluxgate 4，mcp 4，cloud-neutral 4，xconnect-zero 3

### 3. 其他统计

- 单例标签：合并后基本消失。只有 blogs 英文的 `xconnect-zero` 仅出现 1 次。
- 近似重复：`ai-saas-observability` 与 `observability`（包含关系，前者 14 篇全部属于工作坊系列，其中 9 篇同时带 `observability`）；`xconnect` 与 `xconnect-zero`（两个不同产品，不应合并）。
- 中英不一致：docs 配对 327 对，不一致 0 对；blogs 配对 155 对，不一致 12 对。其中 3 对是英文版完全没有标签，9 对是两边标签不同。
- docs 与 blogs 重叠：两站合计 34 个不同标签，共有 16 个；仅 docs 9 个（agent-teams、ai-collaboration、ai-workspace、cloudflare、deepseek-harness、docs、performance、release、website）；仅 blogs 9 个（ai-agents、ai-gateway、ai-saas-observability、cloud-neutral、finops、indie-dev、sre、workshop、zero-trust）。
- 每页标签数：docs 有 23 页带 6 个以上标签，最多的一篇白皮书带 15 个；blogs 最多 7 个。

### 4. 标签覆盖的分布

docs 中文各栏目有标签页 / 内容页：

- 覆盖较好：xworkmate 39/41，whitepapers 19/28，reference 14/18，xconnect-zero 14/18，xconnect 12/29
- 几乎没有标签：open-platform 10/151，02-accounts 0/61，04-postgresql 0/59，01-console 0/24，03-rag-server 0/15

blogs 中文：06-workshops 17/18，01-id-security 6/7，04-infra-platform 11/17，00-global 31/64，02-iac-devops 10/24，03-observability 5/19。

按文档类型看（docs 中文源文件，有标签 / 总数）：reference 75/146，whitepaper 21/30，architecture 18/47，guide 14/32，runbook 6/41，solution 1/10，没有 frontmatter 的页面 0/155。

### 5. 标签页、搜索索引、sitemap、llms.txt 对照

| 来源 | 结果 |
|---|---|
| 标签页 docs/blogs 中英文 | 四个标签页都是 25 个，与文章页实际显示的标签完全一致，均为 `noindex, follow` |
| offline-search-index | 本次运行时四个索引都是 25 个，逐页与文章页一致。索引响应头为 `public, max-age=86400, s-maxage=86400`。13:17–13:20（北京时间）期间，docs 英文、blogs 中文、blogs 英文的索引仍返回旧的 54 个标签，之后才更新 |
| sitemap | 不含标签页和分类页（这些页是 noindex）。docs 中文 sitemap 列出 3 个跳转提示页，递归抓取没有从站内链接到达；docs 中文有 6 个 noindex 的覆盖率/审计页可访问但不在 sitemap，属于预期 |
| llms.txt | docs/blogs 中英文都没有标签链接，也没有标签索引；链接的是各页的 `.md` 版本，而 `.md` 版本不包含标签 |
| meta keywords | 所有页面都没有 |
| article:tag meta | 26 个内容页与页面显示不一致，全部是显示超过 6 个标签的页面，meta 只输出前 6 个；值是首字母大写形式（如 `Ai-Collaboration`） |
| JSON-LD | 没有 `keywords`；912 个页面有 `about`，值为产品实体（Open Platform、XWorkmate、XConnect、XConnect Zero） |

## 二、对人类阅读的问题

1. **覆盖率低是当前最大问题。** docs 约 72% 的内容页没有标签，blogs 约 46% 没有。读者在标签页里只能看到少数文章，标签导航起不到“按主题找文章”的作用。
2. **`docs` 这个标签没有主题含义。** 它出现在 37 个 docs 页面上，其中不少页面只有这一个标签。读者点进去看到的是“文档”本身，而不是某个主题。
3. **标签维度混杂。** 同一组标签里同时有产品名（xworkmate、xconnect、xconnect-zero、fluxgate）、技术领域（gitops、observability、security）、文档性质（docs、release、architecture）、受众或写作视角（indie-dev）和系列名（workshop、ai-saas-observability）。读者难以判断一个标签代表什么。
4. **部分页面标签过多。** docs 有 23 页超过 6 个标签，一篇白皮书有 15 个。标签变成了关键词堆砌，读者无法看出重点。
5. **显示名称不友好。** 标签徽章按 slug 首字母大写显示，如 `Ai-Collaboration`、`Xconnect-Zero`、`K3s`，英文缩写和产品名的大小写不对。
6. **blogs 中英文标签不一致。** 12 对文章中英文标签不同，切换语言后相关文章推荐会不一样。

## 三、对 SEO、GEO、AEO、爬虫和 AI Bot 的问题

1. **标签页是 noindex，且不在 sitemap 中。** 标签本身不会成为搜索落地页，它的价值在于文章页上的可见标签、站内链接关系和机器可读的主题信号。因此优化重点应放在文章页，而不是标签页数量。
2. **机器可读的标签信号不完整。** JSON-LD 没有 `keywords`，`article:tag` 最多 6 个且大小写与 slug 不同，llms.txt 和页面 `.md` 版本都没有标签。AI Bot 和答案引擎只能从页面可见徽章和站内搜索索引推断主题。
3. **搜索索引可能滞后。** 索引文件名带内容哈希，但响应头允许缓存 24 小时。本次分析开始时，部分索引仍是旧的 54 个标签，而文章页已经是 25 个。站内搜索和依赖索引的 AI 检索在这段时间会给出旧标签。
4. **缺少标签的页面缺少主题锚点。** 对 GEO/AEO 来说，清晰、稳定、数量少的主题词有助于把文章归入同一主题实体。大量无标签页面和含义模糊的 `docs` 标签削弱了这种聚合。
5. **中英文标签不一致会影响跨语言关联。** 同一篇文章的中英文版本标签不同，会让按标签聚合的主题页在两种语言下包含不同文章。
6. **失效内链消耗爬虫预算。** 87 个 404 链接（含缺少 `.zh` 后缀的博客链接和指向源码文件的相对链接）会让爬虫访问无效地址。
7. **重复别名 URL 已有 canonical。** 不带 `.zh` 的旧博客地址、`/reference/index/` 都声明了 canonical，风险较低，但仍会被爬虫抓取。

## 四、建议的标签词表与合并规则

### 1. 原则

- 标签只表达“主题”，并且分为三类：**产品**、**技术领域**、**内容形态**。栏目归属继续由 blogs 已有的 `categories` 承担，不重复做标签。
- docs 与 blogs 共用一套英文小写 kebab-case 词表，中英文文章使用完全相同的标签。
- 每篇文章建议 2–4 个标签：通常 1 个产品标签 + 1–3 个技术领域标签；内容形态标签可选，最多 1 个。
- 不追求继续减少标签总数。当前 25 + 25 已经比较收敛，下一步重点是**补齐覆盖**、**统一维度**和**统一中英文**。

### 2. 建议词表（两站共用，约 30 个）

| 类别 | 标签 |
|---|---|
| 产品 | `xworkmate`、`xconnect`、`xconnect-zero`、`open-platform`、`ai-workspace`、`fluxgate` |
| 技术领域 | `architecture`、`gitops`、`observability`、`security`、`zero-trust`、`networking`、`multi-cloud`、`cloud-neutral`、`cloudflare`、`k3s`、`vault`、`postgresql`、`mcp`、`agent-teams`、`ai-agents`、`ai-gateway`、`ai-collaboration`、`deepseek-harness`、`sre`、`finops`、`performance` |
| 内容形态 | `workshop`、`whitepaper`、`runbook` |

### 3. 合并与调整规则

| 现有标签 | 建议 | 理由 |
|---|---|---|
| `docs` | 停止作为主题标签；按页面内容改为主题标签，或直接去掉 | 没有主题含义，37 个页面受影响 |
| `website` | 并入 `architecture` 或按内容改为具体主题 | 含义模糊 |
| `release` | 如表示发布流程，并入 `gitops` 或 `operations` 对应主题；不建议保留为标签 | 属于过程描述 |
| `operations` | 保留，但只用于真正讲运维流程的文章 | 目前偏泛 |
| `ai-saas-observability` | 保留为系列标签，或改为 `workshop` + `observability` | 与 `observability` 高度重叠，但代表一个系列 |
| `indie-dev` | 可保留为受众标签，或并入相关主题 | 属于视角而非主题 |
| `xconnect` / `xconnect-zero` | 都保留 | 两个不同产品 |
| blogs 中的 `cloudflare` 类技术名 | 统一使用两站共用词表 | 避免同主题在两站使用不同标签 |

### 4. 补齐覆盖

- 优先给 docs 的 open-platform、02-accounts、04-postgresql、01-console、03-rag-server 补标签。可以先按目录和 `entity` 字段给出候选：例如 02-accounts → `security`，04-postgresql → `postgresql`，再人工确认。
- blogs 优先补 03-observability、02-iac-devops、00-global。
- 没有 frontmatter 的历史页面需要先补 frontmatter 才能加标签，建议单独评估，不在本次范围内。

### 5. 机器可读信号

- 在 JSON-LD 的 `TechArticle` / `BlogPosting` 中输出 `keywords`，值与页面显示标签一致。
- `article:tag` 输出全部标签，并使用与 slug 一致的写法或规范显示名。
- 在 llms.txt 或页面 `.md` 版本中加入标签，方便 AI Bot 读取。
- 将搜索索引的缓存时间缩短，或在发布后主动刷新，避免索引长时间保留旧标签。
- 给标签设置规范显示名（如 `XConnect Zero`、`K3s`、`AI Collaboration`），替代按 slug 首字母大写。

### 6. 链接质量

- 修复缺少 `.zh` 后缀且返回 404 的博客内链，或为旧地址加跳转。
- 把指向源码文件的相对链接改为代码仓库链接或纯文本。

## 五、不建议做的事

- 不要为了归类而移动文章目录或修改文章 URL。blogs 已经支持按 `categories` 渲染专栏，例如「产品动态」。
- 不要继续大幅压缩标签数量。标签过少会失去区分度。
- 不要把标签页改成 index 来做 SEO 落地页。标签页内容薄，容易形成低质量页面。
- 不要在中文文章使用中文标签、英文文章使用英文标签。两站两语应共用同一套英文标签。
- 不要用标签代替栏目分类，也不要给同一维度重复打多个近义标签。
- 不要在本次分析后直接批量改标签。建议先确认词表和合并规则，再单独提交变更。

## 后续落地

本报告记录的是 2027-01-02 13:39（北京时间）的只读分析。之后的批量调整在不改正文、不改目录的前提下，按本目录词表整理了公开 docs 与 blogs 中已有 frontmatter 的 `tags`，并只修正缺失、损坏或不能概括主题的 `description`。已有的 `categories`（「工作坊」/ `Workshop`、「产品动态」/ `Product Updates`）保持不变。只读镜像目录和没有 frontmatter 的历史页面未改。
