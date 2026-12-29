# IGNORE — 发布与检索过滤规则

本文件是 `shipyard-kit/knowledge` 的统一内容过滤清单，供 `content-service`（`internal/content` 与 `cmd/content-sync`）在构建 `/docs`、`/blogs`、`/ebooks`、sitemap 与 `llms.txt` 时自动解析执行，同时也作为 AI Agent 与贡献者维护公开/内部边界的单一事实源。

公开内容位于顶层 `CN/`（中文）与 `EN/`（英文）目录下（`CN/docs/`、`EN/docs/`、`CN/content/`、`EN/content/`、`CN/ebooks/`、`EN/ebooks/`）；`content/website/`（portal 冻结）与 `ebooks/covers/`（共享封面）保留在仓库根目录。下列 `**/` 模式自动同时覆盖 `CN/` 与 `EN/`。

## 规则语法

- 仅解析带 `ignore-rules:exclude` 或 `ignore-rules:noindex` 标记的代码块。
- 每行一条相对仓库根目录的路径或 glob 模式（统一使用 `/` 分隔）；空行与 `#` 开头的行作为注释忽略。
- 支持前缀目录匹配（以 `/` 或 `/**` 结尾）、`**` 任意层目录匹配、`*` 单段通配与精确路径匹配。
- `exclude`：完全不发布，不进入 `/docs`、`/blogs`、sitemap 或 `llms.txt`。
- `noindex`：保持页面可达（兼容历史内部引用），但输出 `<meta name="robots" content="noindex, follow">` 并移出 sitemap 与 `llms.txt`。

## Exclude（完全不发布、不索引）

```ignore-rules:exclude
# 内部工程、规划、交接、提示词、社交短帖与归档
internal/**
threads/**
design/**
skills/**
scripts/**

# 任务归档、规划蓝图、草稿、模板桩页与来源清单
**/10-tasks-archive/**
**/09-plans-and-blueprints/**
**/sources/**
**/xhs/**
**/*-draft.md
**/article_draft.md
**/wechat-draft.md
**/xhs-draft.md
**/*template*.md
**/assets/README.md
**/assets/readme.md
```

## Noindex（保持可达，不进入 sitemap / llms.txt）

```ignore-rules:noindex
# 仓库内部元文件与审计报告
**/AGENTS.md
**/DOC_COVERAGE.md
**/COMPLETION_REPORT*.md
**/SEO-AUDIT-REPORT*.md
**/SEO-WORK-SUMMARY*.md
```
