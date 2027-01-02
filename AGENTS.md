# AGENTS.md — shipyard-kit/knowledge 内容治理规范

本文件约束所有 AI Agent 与人工贡献者对 `shipyard-kit/knowledge` 的目录结构、内容归类与写入更新方式，确保后续写入严格符合当前规划：**`/docs/` 左侧边栏 = `快速入门` + 四大主线（三个产品 / 一套解决方案 / 专栏 · 电子书 / 解决方案合集）**。

- 适用对象：在本仓库新增、修改、移动、删除内容的所有 Agent 与人工。
- 优先级：本文件与 [CN/docs/CONTENT_SCHEMA.md](CN/docs/CONTENT_SCHEMA.md)、[IGNORE.md](IGNORE.md) 共同构成写入契约；三者冲突时，以**更严格**的一条为准，并在 PR 描述中说明冲突。
- 实现依据：路径映射、侧边栏分组、忽略规则与 MCP 工具以 `shipyard-kit/content-service` `main` 的现行代码为准（`cmd/content-sync/docs.go`、`cmd/content-sync/docs_sidebar.go`、`cmd/content-sync/blogs.go`、`internal/content/indexer.go`、`internal/content/ignore.go`、`internal/mcp/`、`docs/MCP_SERVER.md`）。实现变更后应同步修订本文件。
- 本文件位于仓库根目录，`content-sync` 不会把它发布为站点页面（见第七节）。

---

## 一、仓库边界与站点分工

| 仓库 | 职责 | 在本仓库中的对应内容 | 禁止事项 |
| --- | --- | --- | --- |
| `shipyard-kit/knowledge`（本仓库） | 内容源：`/docs/` 文档与解决方案、`/blogs/` 博客与专栏、`/ebooks/` 书目目录与封面、官网 CMS 源数据、内部归档 | 全部 | 不在本仓库写站点构建、侧边栏渲染、301 跳转逻辑 |
| `shipyard-kit/ebooks` | 多章节成书电子书的 Markdown 书稿与 PDF 构建；线上 `/ebooks/` 按 `{CN,EN}/ebooks/catalog.json` 中 `source.commit` 固定的提交读取书稿 | `CN/ebooks/catalog.json`、`EN/ebooks/catalog.json`、`CN/ebooks/README.md`、`EN/ebooks/README.md`、共享根 `ebooks/covers/` | 不把整本书稿复制进 `knowledge`；不擅自改 `catalog.json` 的冻结契约 |
| `shipyard-kit/content-service` | `content-sync` 同步构建 `/docs/`、`/blogs/`、`/ebooks/`；`/docs/` 四大主线侧边栏映射与短标题；边缘 301 重定向（`workers/content-edge/redirects-map.json`、`workers/content-edge/src/redirects.ts`）；MCP Server（边缘只读 `/mcp` + 本机 `content-mcp`） | — | 侧边栏分组、镜像目录展示前缀只在这里维护，不在 `knowledge` 里用目录搬迁去“调整侧边栏” |
| `shipyard-kit/portal` | 产品落地页与官网页面，通过 `sync-content.sh` 读取 `content/website/` | `content/website/` | `content/website/` 目录结构与 `content-manifest.yaml` 冻结，不通过内容写入改动 |

发布链路：`knowledge` 的 `CN/**`、`EN/**`、`ebooks/**` 合入 `main` 后，`Publish Content Release` 工作流向 `content-service` 发送 `content-updated` 事件，由 `Deploy Content Edge` 重建并部署静态站点（`content/website/**` 专供 `portal`，不触发 `content-service`）。

---

## 二、目录结构与 `/docs/` 四大主线映射

### 2.1 仓库真实顶层结构

| 路径 | 性质 | 公开去向 |
| --- | --- | --- |
| `CN/docs/`、`EN/docs/` | 公开文档与解决方案（中 / 英顶层隔离） | `https://xworktech.com/docs/`、`https://xworktech.com/docs/en/` |
| `CN/content/`、`EN/content/` | 公开博客与专栏（非 Markdown 媒体集中存放在 `CN/content/`，**无顶层 `blogs/`**） | `https://xworktech.com/blogs/`、`https://xworktech.com/blogs/en/` |
| `content/website/` | 官网 CMS 源数据（portal，**根路径冻结**） | 官网 / 产品站，**不进入 `/blogs/`** |
| `CN/ebooks/`、`EN/ebooks/` | 电子书目录 `catalog.json`（含 `lang: zh\|en`）与 `README.md` | `https://xworktech.com/ebooks/`、`https://xworktech.com/ebooks/en/` |
| `ebooks/covers/` | 共享电子书封面（34 张 `.webp`，**根路径共享不复制**） | 由 `{CN,EN}/ebooks/catalog.json` 通过 `covers/<slug>-{light,dark}.webp` 引用 |
| `internal/` | 内部工程、规划、交接、技能、社交短帖与归档（`internal/ops/`、`internal/skills/`、`internal/social/`、`internal/archive/`） | 不发布（`IGNORE.md` 的 `internal/**`） |
| `design/` | 品牌与设计素材 | 不发布（`IGNORE.md` 的 `design/**`） |
| `scripts/` | 同步、PDF、封面等脚本 | 不发布（`IGNORE.md` 的 `scripts/**`） |
| `assets/` | 全局图片素材 | 仅作为被引用的素材 |
| 根目录元文件 | `README.md`、`IGNORE.md`、`INDEX.md`、`llms.txt`、`LICENSE`、`LICENSE-MITNC-1.0`、`AGENTS.md` | 不作为站点页面发布 |

`CN/docs/` 与 `EN/docs/` 下的一级目录（即 `content-sync` 识别的文档集合，不再有根 `docs/`）：

```text
{CN,EN}/docs/
├── get-started/                 快速入门
├── xworkmate/                   三个产品
├── xconnect/
├── xconnect-zero/
├── whitepapers/                 一套解决方案 · 架构白皮书
├── performance-optimization/    一套解决方案 · 性能与压测
├── reference/                   一套解决方案 · 参考与服务
├── core-concepts/
├── integrations/
├── website/
├── design/
├── 01-console/                  服务镜像（只读，sync-service-docs.sh 自动按语言拆分）
├── 02-accounts/                 服务镜像（只读）
├── 03-rag-server/               服务镜像（只读）
├── 04-postgresql/               服务镜像（只读）
├── ai-collaboration-guide/      专栏 / 电子书
├── open-platform/               解决方案合集
│   ├── solutions/
│   ├── architecture/
│   ├── platform-delivery/
│   ├── ops-toolkit/
│   └── app-store-registration/
├── assets/                      文档图片（集中在 CN/docs/assets/）
├── index.md                     中/英文文档中心首页（不被 sync-service-docs.sh 覆盖）
├── navigation.yaml              语言专属导航清单（原 docs/navigation.{zh,en}.yaml）
└── llms.txt  README.md  CONTENT_SCHEMA.md  DOC_COVERAGE.md  (位于 CN/docs/)
```

`{CN,EN}/content/` 下的博客分类目录：`00-global/`、`01-id-security/`、`02-iac-devops/`、`03-observability/`、`04-infra-platform/`、`05-data-ai/`、`06-workshops/`、`07-product-updates/`（产品动态 / Product Updates；以及 `CN/content/llms.txt`）；官网 CMS `content/website/` 保持在仓库根目录且冻结。

### 2.2 `/docs/` 左侧边栏映射（由 `content-service/cmd/content-sync/docs_sidebar.go` 在构建期完成）

侧边栏重组只改变**构建产物**中的目录层级，每个生成页面都带显式 `url`，因此**公开 URL 不变**。不要在 `knowledge` 中新建 `products/`、`solution/`、`columns/`、`solutions/` 这类侧边栏分组目录。

| 侧边栏位置 | 短标题 | `knowledge` 源目录 / 目标 |
| --- | --- | --- |
| 首页 | `XWorkTech 文档中心` | `docs/index.md` |
| 顶层 | `快速入门` | `docs/get-started/` |
| **三个产品** | `XWorkmate` | `docs/xworkmate/` |
| | `XConnect` | `docs/xconnect/` |
| | `XConnect Zero` | `docs/xconnect-zero/` |
| **一套解决方案** | `架构白皮书` | `docs/whitepapers/` |
| | `性能与压测` | `docs/performance-optimization/` |
| | `参考与服务` › `参考资料` | `docs/reference/` |
| | `参考与服务` › `基础认知` | `docs/core-concepts/` |
| | `参考与服务` › `服务集成` | `docs/integrations/` |
| | `参考与服务` › `公司与合规` | `docs/website/` |
| | `参考与服务` › `架构设计` | `docs/design/` |
| | `参考与服务` › `Console` | `docs/01-console/`（只读镜像） |
| | `参考与服务` › `Accounts` | `docs/02-accounts/`（只读镜像） |
| | `参考与服务` › `RAG Server` | `docs/03-rag-server/`（只读镜像） |
| | `参考与服务` › `PostgreSQL` | `docs/04-postgresql/`（只读镜像） |
| **专栏 / 电子书** | `AI 协作指南` | `docs/ai-collaboration-guide/` |
| | `电子书目录` | 直链 `https://xworktech.com/ebooks/`（构建期生成的跳转条目） |
| **解决方案合集** | `Open Platform` | `docs/open-platform/` |
| | `合集 v1.1` | 跳转到 `/docs/open-platform/solutions/solutions-collection-v1-1/` |
| | `Google 70 条 AI 技巧` | 跳转到 `/docs/open-platform/solutions/google-2026-70-ai-tips-and-prompts/` |

规则：

1. **禁止在 `docs/` 下新建一级目录。** 未列入上表的 `docs/` 一级目录会被自动塞进 `一套解决方案 › 参考与服务`，破坏四大主线。新内容必须放进上表已有的一级目录（或其子目录）。
2. `docs/` 根目录下的单个文件（如 `docs/index.md`、`docs/CONTENT_SCHEMA.md`）不会成为文档集合页面；不要往 `docs/` 根目录新增文章。
3. 侧边栏中的跨页跳转条目（电子书目录、合集 v1.1、Google 70 条 AI 技巧）由 `content-service` 生成；要新增或调整这类条目，改 `content-service`，不改 `knowledge` 目录。
4. `docs/navigation.zh.yaml` / `docs/navigation.en.yaml` 决定页面与集合的排序权重；新增重要文档需要出现在导航中时，用 `update_navigation` 或手工同步这两个文件，且 `href` 必须指向真实存在的公开 URL。

---

## 三、内容类别判定矩阵（写新内容前必看）

| 内容类型 | 应放位置 | 不应放位置 | 说明 |
| --- | --- | --- | --- |
| 入门、快速开始、项目地图、海外 AI 服务使用攻略 | `docs/get-started/` | 产品目录下另起入门页 | `/docs/get-started/overseas-ai-service-access-guide/` 为永久冻结路径，必须保持 HTTP 200 |
| 某一产品的使用、架构、设计文档 | 对应 `docs/xworkmate/`、`docs/xconnect/`、`docs/xconnect-zero/` | `docs/reference/`、博客目录 | 产品文档归产品主线 |
| 架构白皮书、架构评审指南 | `docs/whitepapers/` | `shipyard-kit/ebooks`、博客 | `doc_type: whitepaper` |
| 性能分析、压测报告、优化验收 | `docs/performance-optimization/` | `docs/whitepapers/`（除非是规范型白皮书） | 证据材料放 `docs/performance-optimization/evidence/` |
| 跨产品技术参考、规范、清单 | `docs/reference/` | 新建一级目录 | — |
| 单篇长文 / 专题解决方案 / 解决方案合集 | `docs/open-platform/solutions/` | **不要**为单篇内容新建电子书或独立目录 | 例：`google-2026-70-ai-tips-and-prompts.zh.md` 以单篇解决方案发布，并从电子书目录移除 |
| Open Platform 架构、平台交付、运维工具箱、应用商店注册 | `docs/open-platform/` 下对应子目录（`architecture/`、`platform-delivery/`、`ops-toolkit/`、`app-store-registration/`） | `internal/`（若需公开）或新建一级目录 | 保持现有子目录划分 |
| 《与 AI 协作参考指南》专栏章节 | `docs/ai-collaboration-guide/` | 博客目录 | 中英双语成对维护 |
| 多章节、系统化成书的电子书 | `shipyard-kit/ebooks` 书稿仓库；本仓库只维护 `ebooks/catalog.json` 与 `ebooks/covers/` | `docs/`、`content/` | 新书上架需更新目录与封面，并固定 `source.commit` |
| 工程博客、技术长文、工作坊实录 | `content/<现有分类>/`，并配置 WebP 封面 `cover:` | `docs/`、`content/website/`、新建博客分类 | 分类限 `00-global` … `07-product-updates` 八个现有目录 |
| 官网 / 产品落地页文案 | `content/website/`（冻结，仅在明确要求时修改） | `content/` 其他目录 | 由 portal 消费 |
| 内部规划、评审、交接、验证报告、草稿、社交短帖 | `internal/` 对应子目录 | 任何公开目录 | 受 `IGNORE.md` 约束，不进入公开导航 |
| 设计与品牌素材 | `design/` | `docs/` | 不发布 |
| Console / Accounts / RAG Server / PostgreSQL 服务文档 | 各自上游服务仓库 | `docs/01-console/` 等镜像目录 | 见第四节 |

判定顺序：先判断是否内部材料（是 → `internal/`）；再判断是否成书电子书（是 → `shipyard-kit/ebooks`）；再判断是否博客（是 → `content/` 现有分类）；其余按上表放入 `docs/` 已有一级目录。无法判定时停止写入，在 PR 或任务中说明，不要自创新目录。

---

## 四、只读目录与不可触碰红线

1. **服务镜像目录只读**：`{CN,EN}/docs/01-console/`、`{CN,EN}/docs/02-accounts/`、`{CN,EN}/docs/03-rag-server/`、`{CN,EN}/docs/04-postgresql/` 每日由 `Sync Service Documentation` 工作流（`scripts/sync-service-docs.sh`）从上游服务仓库覆盖同步并按语言自动拆分：
   - `cloud-neutral-toolkit/console.svc.plus` → `{CN,EN}/docs/01-console/`
   - `cloud-neutral-toolkit/accounts.svc.plus` → `{CN,EN}/docs/02-accounts/`
   - `cloud-neutral-toolkit/rag-server.svc.plus` → `{CN,EN}/docs/03-rag-server/`
   - `cloud-neutral-toolkit/postgresql.svc.plus` → `{CN,EN}/docs/04-postgresql/`

   非 Markdown 资源统一放置在 `CN/docs/<mirror>/` 下。脚本**不再**覆盖 `CN/docs/index.md` 或 `EN/docs/index.md`。在这里的手工修改会在下次同步时被覆盖；需要修改时回到对应上游仓库。
2. **尊重 `IGNORE.md`**：`internal/**`、`design/**`、`scripts/**`、`**/sources/**`、`**/*-draft.md`、`**/*template*.md` 等为 `exclude`（完全不发布）；`**/AGENTS.md`、`**/DOC_COVERAGE.md`、`**/COMPLETION_REPORT*.md`、`**/SEO-AUDIT-REPORT*.md`、`**/SEO-WORK-SUMMARY*.md` 为 `noindex`。此外 `content-sync` 内置排除 `docs/` 下名为 `tasks`、`plans`、`issues`、`audits`、`incidents`、`10-tasks-archive` 的目录，以及文件名含 `-xhs` 的文档。不得把内部评审、临时文件、验证报告挪到公开目录以绕过这些规则；不得为发布某文件而删除忽略规则。
3. **冻结路径**：`content/website/` 与 `content/website/content-manifest.yaml` 冻结；`/docs/get-started/overseas-ai-service-access-guide/` 永久冻结。`ebooks/catalog.json` 与 `ebooks/covers/` 契约冻结，仅在电子书上架/下架的明确需求下修改。
4. **许可证声明**：保留 `README.md` 顶部的许可声明（`Apache-2.0 AND LicenseRef-MITNC-1.0 (NO CLAUDE)`）及 `LICENSE`、`LICENSE-MITNC-1.0`，不得删除、改写或移动。
5. **敏感信息**：严禁写入任何密钥、Token、密码、私钥、服务账号 JSON、Cookie、连接串或未脱敏的个人信息、内部主机凭据。示例一律使用占位符。发现已有泄露时不要在公开 PR 中复述原文，应报告给仓库所有者。
6. **不改历史署名**：仓库中存在历史作者 `shenlan` 等署名，除非明确要求，不要批量改写他人历史署名。

---

## 五、Frontmatter、命名、署名与 URL 稳定性规范

### 5.1 Frontmatter

以 [CN/docs/CONTENT_SCHEMA.md](CN/docs/CONTENT_SCHEMA.md) 为准。

| 字段 | 要求 | 取值 / 说明 |
| --- | --- | --- |
| `title` | 必填 | 「实体名 + 核心能力/场景 + 文档类型」，避免「概述」「架构」「部署」「FAQ」等无主语泛词 |
| `description` | 必填（schema 推荐，公开内容一律填写） | 一句话摘要，用于卡片、meta description 与 AI 检索 |
| `entity` | `docs/` 必填 | `xworkmate` / `xconnect` / `xconnect-zero` / `open-platform` / `platform-services` |
| `doc_type` | 必填 | `whitepaper` / `solution` / `guide` / `architecture` / `runbook` / `blog` / `reference` / `internal` |
| `lang` | 必填 | `zh` / `en`，与文件名语言后缀一致 |
| `status` | 必填 | `published` / `draft` / `review` / `archived` / `internal`；状态词不写进标题 |
| `slug` | 推荐（需要固定 URL 时必填） | 英文小写 kebab-case，可含子路径（如 `solutions/google-2026-70-ai-tips-and-prompts`）；禁止中文与 `.zh` / `.en` 后缀 |
| `linkTitle` | 可选 | 侧边栏短标题，见 5.2 |
| `canonical` | 可选 | 自定义规范 URL |
| `updated` | 推荐 | `YYYY-MM-DD` |
| `date` | 博客推荐 | 发布日期；博客缺失时 `content-sync` 回退到 Git 历史日期 |
| `author` | 博客推荐 | 见 5.3 |
| `cover` | 博客必配 | WebP 封面，如 `cover: /content/04-infra-platform/assets/cover-fluxgate-443-sni-reality.webp` |
| `tags`、`noindex` | 可选 | `noindex: true` 会输出 `noindex, follow` 并移出 sitemap |

注意：**`docs/` 源文件中的 frontmatter `url` 不会被 `content-sync` 采用**。文档公开 URL 由所在一级目录与 `slug`（缺省时由相对路径推导：去掉 `.zh` / `.en`，`README` / `index` 视为 `overview`）决定，形如 `/docs/<一级目录>/<slug>/`。博客公开 URL 由 `content/` 下的相对路径（去掉扩展名、保留语言后缀与大小写）决定，形如 `/blogs/<相对路径>/`。

### 5.2 `linkTitle` 短标题

- 简短、可读，能独立表达页面主题；构建期的自动短标题以约 30 个半角宽度为预算（中文按 2 计）。
- 不带冗长的服务或产品前缀（如 `Console 控制台：`、`XWorkmate：`），不带开头日期。
- 不含 `✅` 等 emoji、BOM（`U+FEFF`）、零宽字符（`U+200B`–`U+200D`）、反引号。
- 不以「与」「和」「/」「：」等连接符结尾，括号必须成对。
- 同一侧边栏层级下不与兄弟页面重名。
- 不写 `linkTitle` 时由 `content-service` 自动生成；只有自动结果不理想时才显式填写。

### 5.3 作者署名

- 中文内容：`author: 潘海涛`
- 英文内容：`author: Haitao Pan / XWork Technologies LLC`
- 正文中的署名、版权或出处说明使用同样写法。

### 5.4 命名与正文

1. 文件名使用英文小写 kebab-case（`<topic>.md`），中文放入 `CN/`、英文放入 `EN/`，不再使用 `.zh.md` / `.en.md` 后缀；公开目录禁止中文文件名。历史未配对的博客使用 `legacy_suffix: zh` 保持原有 `/blogs/<stem>.zh/` URL。
2. 每篇文档有且仅有一个 `# H1`，与 `title` 语义一致。
3. 双语内容成对维护（`CN/<path>.md` 与 `EN/<path>.md` 共享同一相对路径与 `translationKey`），只改一种语言时在 PR 中说明另一种语言是否需要跟进。
4. 文档图片放在 `CN/docs/assets/` 或所属目录的 `assets/` 下，使用相对路径引用；博客非 Markdown 媒体集中保存在 `CN/content/<category>/...` 避免重复，博客封面使用 WebP。

### 5.5 URL 零断链原则

1. **严禁**直接移动、改名已发布文档，或修改其 `slug`、所在一级目录。
2. 确需调整路径时，必须二选一保证旧 URL 可达：
   - 保持公开 URL 不变：移动文件后设置 `slug`，使推导出的公开 URL 与原来一致（仅当一级目录不变时可行）；
   - 或在 `shipyard-kit/content-service` 同步补充 301：`workers/content-edge/redirects-map.json` 与 `workers/content-edge/src/redirects.ts`，可使用 `content-mcp` 的 `move_article`（默认 `add_redirect: true`）或 `add_redirects`。
3. 不要依赖源文件 frontmatter `url` 来保留旧地址（见 5.1）。
4. 调整后用 `list_redirects` / `resolve_redirect` 核对旧路径，并检查站内链接是否仍指向有效页面。

### 5.6 元文件联动

新增或调整重要文档、专栏、解决方案、电子书时，同步检查并按需更新：

- `INDEX.md`（全量公开内容清单）
- `llms.txt`、`docs/llms.txt`、`content/llms.txt`
- `README.md` 的主线速览（**不得触碰顶部许可证声明**）
- `docs/navigation.zh.yaml` / `docs/navigation.en.yaml`

只做局部修订、不影响目录与入口的改动，无需改动这些元文件。

---

## 六、标准写入与发布工作流

### 6.1 推荐：本机带认证的 `content-mcp`

`content-service` 的 `cmd/content-mcp` 可在本机以 `stdio` 或 Streamable HTTP（默认 `127.0.0.1:8788`，写操作需 `Authorization: Bearer <MCP_WRITE_TOKEN>`）运行，挂载本地 `knowledge` 与可选的 `content-service` 工作区。边缘 `https://xworktech.com/mcp` 只读，不提供写工具。

| 类别 | 工具 | 用途 |
| --- | --- | --- |
| 规划与只读 | `list_content_tree` | 列出 `docs/`、`content/`、`ebooks/` 的结构、忽略状态与公开 URL |
| | `search_content` | 按关键词、`section`、`entity`、`doc_type`、`tag`、`lang` 检索 |
| | `read_article` | 读取原文、frontmatter、忽略状态与 schema 报告 |
| | `plan_content_change` | 写入前校验路径冲突、301 冲突、`IGNORE.md` 命中、schema 合规与推荐导航归属 |
| | `get_navigation` | 读取 `docs/navigation.{zh,en}.yaml` |
| | `list_redirects` | 查询 301 重定向 |
| | `get_ignore_rules` | 读取 `IGNORE.md` 规则 |
| 写入 | `create_article` | 新建文章（仅限 `docs/`、`content/`、`ebooks/`；拒绝 `content/website/` 与 `IGNORE.md` 排除路径） |
| | `update_article` | 更新正文或元数据（`replace_body` / `replace_all` / `patch_section` / `append` / `frontmatter_patch`） |
| | `update_metadata` | 单篇或批量修改 `title`、`linkTitle`、`description` 等，不改正文 |
| 目录与发布 | `move_article` | 移动/重命名并追加 301（仍须遵守 5.5） |
| | `update_navigation` | 调整导航分组与条目 |
| | `add_redirects` | 批量新增 301 |
| | `update_ignore_rules` | 增删 `IGNORE.md` 规则（仅在明确要求时） |
| | `git_prepare_change` | 需 `--enable-git`；本地建分支与提交，绝不自动 push |

习惯要求：

1. 写入前先调用 `plan_content_change` 或 `read_article` 确认归属与现状。
2. 所有写工具**先以 `dry_run: true` 预览 diff 与校验结果**，确认无误后再以 `dry_run: false` 落盘。
3. `content-mcp` 不会阻止写入服务镜像目录，也不会替你判断四大主线归属；这两点由执行者按本文件自行把关。
4. 没有可用的 `content-mcp` 时，直接编辑文件并执行同样的校验。

### 6.2 Git 分支与 PR

1. 从最新 `main` 新建分支（如 `docs/<topic>`），不要在 `main` 上直接提交。
2. 提交信息使用清晰的 Conventional Commits 风格（如 `docs(whitepaper): ...`）。
3. 推送分支并创建 PR，PR 描述写明：内容类别判定结果、目标目录、是否影响公开 URL、元文件是否联动、自检清单结果。
4. **严禁直接 push 或 force push `main`**，严禁改写已发布历史。是否合并由仓库所有者决定。

### 6.3 发布生效

1. `knowledge` 的 PR 合并到 `main` 且改动涉及 `CN/**`、`EN/**`、`ebooks/**` 时，`Publish Content Release` 会向 `content-service` 发送 `content-updated`，触发 `Deploy Content Edge`。
2. 若需要立即生效而自动触发未发生（例如只改了其他路径、dispatch token 未配置或触发失败），在 `shipyard-kit/content-service` 手动触发 `Deploy Content Edge` 工作流（`workflow_dispatch`）。
3. 涉及路径变更的 301 必须随 `content-service` 一起部署后才生效。
4. 部署后抽查目标页面返回 200、侧边栏归属正确、旧 URL（如有）301 到新 URL。

---

## 七、`AGENTS.md` 与发布边界

- `content-sync` 构建 `/docs/` 时只遍历 `docs/` 下的一级**子目录**，构建 `/blogs/` 时只遍历 `content/`，构建 `/ebooks/` 时读取 `ebooks/catalog.json` 与固定提交的 `shipyard-kit/ebooks`。仓库根目录的 `AGENTS.md` 不在任何扫描范围内，不会被发布为站点页面。
- `IGNORE.md` 的 `noindex` 规则已包含 `**/AGENTS.md`，`content-sync` 也将名为 `AGENTS` 的文档页标记为 `noindex`，作为额外兜底。
- `content-mcp` 的文章写入只允许 `docs/`、`content/`、`ebooks/`，根目录 `AGENTS.md` 通过 Git 分支与 PR 维护。

---


## 分类词表、双语标签与 PR 检查

后续写入 docs、blogs、ebooks 时，先读 [internal/skills/content-taxonomy/SKILL.md](internal/skills/content-taxonomy/SKILL.md)。词表以 [internal/skills/content-taxonomy/vocabulary.yaml](internal/skills/content-taxonomy/vocabulary.yaml) 为准。 标签现状与优化依据见 [internal/skills/content-taxonomy/analysis-report.md](internal/skills/content-taxonomy/analysis-report.md)。

1. 中文内容在 `CN/`，英文内容在 `EN/`。同一篇的中英文使用相同相对路径，标签使用同一套英文小写 slug。
2. 产品或服务标签只使用：`xworkmate`、`xconnect`、`xconnect-zero`、`open-platform`、`ai-workspace`、`fluxgate`。
3. 每篇文章只属于一个分类。博客专栏只使用现有八个目录：`00-global` 全局观察、`01-id-security` 身份与安全、`02-iac-devops` IaC 与 DevOps、`03-observability` 可观测性、`04-infra-platform` 基础设施与平台、`05-data-ai` 数据与 AI、`06-workshops` 工作坊、`07-product-updates` 产品动态。目录决定分类，不再用 `categories` 跨专栏重复归类。
4. 技术领域与内容形态标签见词表。每篇建议 2 到 5 个标签，上限 6 个。不要新写入 `docs`、`website`、`release`、`indie-dev`、`ai-saas-observability`。
5. 电子书目录契约保持冻结。中英文 `catalog.json` 的 `slug` 必须一致，不要为了分类去改目录字段。
6. 提交前运行 `python3 scripts/check_content_taxonomy.py --base origin/main`。Pull Request 由 `.github/workflows/content-taxonomy-check.yml` 做同样检查。

## 八、提交前自检清单（Checklist）

- [ ] 已按第三节判定内容类别，目标位于第二节列出的已有目录，未在 `docs/` 下新建一级目录，未新建博客分类。
- [ ] 未修改 `docs/01-console/`、`docs/02-accounts/`、`docs/03-rag-server/`、`docs/04-postgresql/`、`content/website/` 等只读或冻结路径。
- [ ] 内部草稿、评审、验证报告位于 `internal/` 或符合 `IGNORE.md`，没有进入公开导航。
- [ ] 分类、标签与双语符合「分类词表、双语标签与 PR 检查」，并已运行 `python3 scripts/check_content_taxonomy.py --base origin/main`。
- [ ] Frontmatter 满足第五节：`title`、`description`、`entity`、`doc_type`、`lang`、`status` 齐全；`linkTitle` 简短且无 emoji、BOM、零宽字符；署名符合 5.3；博客配有 WebP `cover`。
- [ ] 文件名为英文小写 kebab-case 加语言后缀，正文只有一个 H1。
- [ ] 没有移动、改名已发布文档或改变其 `slug`；如有，已保持公开 URL 或在 `content-service` 补充 301。
- [ ] 新增重要内容时已检查 `INDEX.md`、`llms.txt`、导航 YAML；`README.md` 顶部许可证声明未改动。
- [ ] 全文不含密钥、Token、密码、私钥或未脱敏敏感信息；改动在特性分支上通过 PR 提交，未直接或 force push `main`。
