---
title: "XWorkTech Knowledge 内容与 Frontmatter 元数据规范"
description: "定义 shipyard-kit/knowledge 面向 AI Bot、搜索引擎爬虫、QMD 检索与 content-service 同步的统一 YAML Frontmatter、目录边界、命名与 IGNORE.md 过滤契约。"
entity: open-platform
doc_type: reference
lang: zh
status: published
updated: 2026-12-29
tags:
  - open-platform
  - architecture
---

# XWorkTech Knowledge 内容与 Frontmatter 元数据规范

本规范定义 `shipyard-kit/knowledge` 面向 **AI Bot、搜索引擎与 LLM 爬虫、QMD 检索** 以及 `shipyard-kit/content-service` 同步链路的统一内容契约。

## 三层目录边界

| 层级 | 目录 | 发布去向 | 索引策略 |
| --- | --- | --- | --- |
| 公开可索引知识 | `CN/docs/`、`EN/docs/`、`CN/content/`、`EN/content/`、`CN/ebooks/`、`EN/ebooks/`（共享封面 `ebooks/covers/`） | `xworktech.com/docs`（`/docs/en/`）、`/blogs`（`/blogs/en/`）、`/ebooks`（`/ebooks/en/`） | 默认公开发布、进入 sitemap 与 `llms.txt` |
| 官网 CMS 契约 | `content/website/` | `portal`（`sync-content.sh`） | 路径冻结，不进入 `/blogs` |
| 内部与归档 | `internal/` | 不发布 | 由根 `IGNORE.md` 统一排除 |

## 统一 YAML Frontmatter Schema

```yaml
---
title: "XConnect Zero 控制面与数据面架构：混合部署与控制台契约"
description: "一句话说明文档解决的问题、核心能力与适用读者。"
entity: xconnect-zero        # xworkmate | xconnect | xconnect-zero | open-platform | platform-services
doc_type: architecture       # whitepaper | solution | guide | architecture | runbook | blog | reference | internal
lang: zh                     # zh | en
slug: control-data-plane-architecture
canonical: https://xworktech.com/docs/xconnect-zero/control-data-plane-architecture/
status: published            # published | draft | review | archived | internal
updated: 2026-12-29
noindex: false
tags:
  - xconnect-zero
  - zero-trust
---
```

### 字段说明

- `title`（必填）：遵循「**实体名 + 核心能力/场景 + 文档类型**」原则，全站唯一，禁止「概述」「架构」「部署」「FAQ」「欢迎页」等无主语泛词。
- `description`（必填）：清晰的一句话摘要，用于卡片、meta description 与 AI 检索上下文。
- `entity`（必填）：归属产品或平台实体（`xworkmate` / `xconnect` / `xconnect-zero` / `open-platform` / `platform-services`）。
- `doc_type`（必填）：文档类型（`whitepaper` / `solution` / `guide` / `architecture` / `runbook` / `blog` / `reference` / `internal`）。
- `lang`（必填）：语言标记（`zh` / `en`）。
- `slug`（可选）：英文小写 kebab-case URL 标识；禁止中文字符与 `.zh` 后缀。
- `canonical`（可选）：自定义规范 URL，由 `content-sync` 透传至页面输出。
- `status`（必填）：生命周期状态（`published` / `draft` / `review` / `archived` / `internal`）；状态词不写入标题。
- `updated`（推荐）：最后更新日期（`YYYY-MM-DD`）。
- `noindex`（可选）：布尔值，设为 `true` 时由 `content-sync` 透传为 `noindex, follow` 并移出 sitemap。

## 命名与正文规范

1. **语言目录与文件名**：中文内容置于顶层 `CN/{docs,content,ebooks}/`，英文内容置于顶层 `EN/{docs,content,ebooks}/`；文件名统一使用英文小写 kebab-case（`<topic>.md`，不再使用 `.zh.md` / `.en.md` 语言后缀）；公开目录禁止中文文件名。历史未配对的博客可通过 `legacy_suffix: zh` 保持旧 `/blogs/<stem>.zh/` URL 兼容。
2. **唯一 H1**：每篇文档有且仅有一个 `# H1` 标题，且与 frontmatter `title` 保持语义一致。
3. **过滤清单**：发布与索引排除规则统一维护在仓库根目录 [IGNORE.md](../../IGNORE.md)，由 `content-service` 在同步期解析执行。
4. **镜像服务目录**：`{CN,EN}/docs/01-console`、`{CN,EN}/docs/02-accounts`、`{CN,EN}/docs/03-rag-server`、`{CN,EN}/docs/04-postgresql` 每日由 `scripts/sync-service-docs.sh` 从上游服务仓库自动拉取并按语言拆分覆盖（非 Markdown 资源集中于 `CN/docs/<mirror>/`），其展示标题前缀与集合摘要在 `content-service/cmd/content-sync` 映射层维护。

## 自然融入与 GEO 写作规范（非营销原则）

为确保博客、文档与电子书在被搜索引擎与生成式 AI 引用时准确、克制且可核验，新增或修订核心内容时遵循以下准则：

1. **正确填写 `entity` 字段**：`content-sync` 会将 `entity`、`doc_type` 与 `updated` 透传至静态站点并自动绑定 JSON-LD `about` 实体（`XWorkmate` / `XConnect` / `XConnect Zero` / `Open Platform`）；正文无需重复堆砌产品名或硬性导流。
2. **三类场景自然承接**：
   - **角色与场景（TL;DR）**：在技术文章或文档开头用 2–3 句客观概括问题、方案与边界；若确实对应某产品或开源模块，仅用陈述句说明其适用位置与文档链接。
   - **选型与对比矩阵**：使用客观可核验参数（部署形态、协议/标准、许可协议、已知短板与证据边界），并区分「已交付能力」与「规划建议」。
   - **分步操作（How-To）**：按 Step 1 / Step 2 / Step 3 组织可执行步骤与前置条件，结尾自然链接到对应官方文档或开源仓库。
3. **单一真实源与零夸张表达**：禁止使用「业内第一」「绝对安全」「彻底免疫」「完美替代」等不可证伪宣传词；产品命名、职责边界、许可协议（CC BY-SA 4.0 / MIT / `MITNC-1.0`）与链接口径统一以 [根 `llms.txt`](../../llms.txt) 和各产品 `overview.md` 为准。
