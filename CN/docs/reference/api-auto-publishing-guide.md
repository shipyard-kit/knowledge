---
title: "XWorkmate 内容工厂与 GitHub Actions 多渠道 API 自动发布指南"
description: "说明 XWorkmate indie-content-factory 三阶段采编与人工终审闸门（hasHumanGate: true）如何衔接 Stage 4 GitHub Actions 多渠道 API 自动分发（Dev.to、Hashnode、X、GitHub 与官方 MCP Registry），包含凭据矩阵、Dry-Run 到 Live 操作手册及 dsh-release-orchestrator 可复用工作流契约。"
entity: xworkmate
doc_type: guide
lang: zh
slug: api-auto-publishing-guide
canonical: https://xworktech.com/docs/reference/api-auto-publishing-guide/
status: published
updated: 2026-12-29
tags:
  - xworkmate
  - indie-content-factory
  - github-actions
  - api-syndication
  - mcp-registry
---

# XWorkmate 内容工厂与 GitHub Actions 多渠道 API 自动发布指南

本文档定义 `shipyard-kit/knowledge` 的 **Stage 4 多渠道 API 自动分发链路**，说明 XWorkmate `indie-content-factory` 产出的已审定技术文档如何在不绕过人工终审闸门（`hasHumanGate: true`）的前提下，通过 GitHub Actions 官方 API 与 CLI 集成同步至 5 类外部技术渠道。

---

## 一、四阶段端到端编排：从 `indie-content-factory` 到 Stage 4 API 分发

`indie-content-factory` 负责本地工作区的证据采编、多端成稿与人工核验（Stage 1–3）；外部平台分发作为独立的 **Stage 4** 运行在 GitHub Actions 中（`.github/workflows/syndicate-content.yml`），仅在人工审签合并至主干后通过 `workflow_dispatch` 手动触发。

```mermaid
flowchart LR
    S1["Stage 1: evidence-miner (Read-Only Source Logs & /deja)"]
    S2A["Stage 2: tech-writer (Long-Form Markdown)"]
    S2B["Stage 2: social-editor (Social Copy & Prompts)"]
    S3["Stage 3: fact-checker + hasHumanGate: true"]
    HG{"Human Sign-Off & Merge to main (status: published)"}
    S4["Stage 4: GitHub Actions syndicate-content.yml (workflow_dispatch)"]
    CH["Dev.to / Hashnode / X / GitHub Meta"]

    S1 --> S2A
    S1 --> S2B
    S2A --> S3
    S2B --> S3
    S3 --> HG
    HG --> S4
    S4 --> CH
```

### 1.1 人工闸门不可绕过约束

为确保自动发布不会跳过 Stage 3 的事实核对与脱敏检查，链路实施三层硬门禁：

1. **无自动触发器**：`.github/workflows/syndicate-content.yml` 仅声明 `workflow_dispatch`，不监听 `push` 或 `pull_request` 事件，防止未审定的草稿提交触发外部发布。
2. **Frontmatter 状态代码级拦截**：`scripts/syndicate/common.py` 在构造请求前解析 YAML Frontmatter。若 `status` 属于 `draft`、`planning`、`review-draft`、`internal` 或 `reconstructed-draft-original-transcript-pending`，脚本默认直接拒绝执行（除非命令行显式传入 `--allow-draft`）。
3. **规范 Canonical URL 校验**：所有长文渠道均以 `https://xworktech.com` 对应路径作为规范源（`CN/docs/...` → `/docs/.../`、`EN/docs/...` → `/docs/en/.../`、`CN/content/...` → `/blogs/.../`、`EN/content/...` → `/blogs/en/.../`，优先尊重显式 `canonical` 与 `slug`），并在代码层拒绝携带 UTM 参数的 Canonical URL。

---

## 二、五大官方 API / CLI 渠道矩阵与 GitHub Secrets 清单

### 2.1 渠道能力矩阵

| 渠道 | 官方协议 / 端点 | 执行入口 | 默认安全模式 | 关键契约与约束 |
| :--- | :--- | :--- | :--- | :--- |
| **Dev.to** | Forem REST API (`POST https://dev.to/api/articles`) | `scripts/syndicate/publish_devto.py` | 草稿（`published: false`），传 `--publish` 才公开发布 | 自动清洗最多 4 个小写字母数字标签；写入干净 `canonical_url`；支持 `--dry-run` |
| **Hashnode** | Hashnode GraphQL API (`POST https://gql.hashnode.com`) | `scripts/syndicate/publish_hashnode.py` | 草稿（`createDraft`），传 `--publish` 切换 `publishPost` | 写入 `originalArticleURL` 指向干净 Canonical URL；绑定 `$HASHNODE_PUBLICATION_ID`；支持 `--dry-run` |
| **X (Twitter)** | X API v2 (`POST https://api.x.com/2/tweets`) | `scripts/syndicate/publish_x.py` | 仅在显式指定 `x` 渠道且非 dry-run 时发帖 | 支持 OAuth 2.0 User Bearer 或 OAuth 1.0a HMAC-SHA1；按 URL 固定计 23 字符（`t.co`）校验总长 `<= 280`；支持 `--text` 覆盖正文 |
| **GitHub Releases / Discussions / Topics** | GitHub REST (`PUT /repos/{owner}/{repo}/topics`、`POST /repos/{owner}/{repo}/releases`) 与 GraphQL (`createDiscussion`) | `scripts/syndicate/sync_github_meta.py` | 支持 `--dry-run` 预览完整 Payload | `discussion` 按名称解析分类（默认 `Show and tell`）；`release` 可通过 `--ebooks-catalog` 读取 `CN/ebooks/catalog.json` 渲染 SHA-256 校验表 |
| **Official MCP Registry** | `mcp-publisher` CLI + GitHub OIDC (`modelcontextprotocol/registry`) | `.github/workflows/publish-mcp-registry.yml`（可复用） | 始终执行 `mcp-publisher validate`；仅 `dry_run != 'true'` 时执行登录与发布 | 无静态密钥，依赖 OIDC `id-token: write`；版本发布后不可变 |

> [!NOTE]
> 所有 Python 分发脚本均基于 Python 3 标准库实现（无第三方依赖）。当某渠道所需凭据未在仓库 Secrets 中配置时，对应脚本会输出结构化 JSON 摘要并以退出码 `0` 优雅跳过（no-op），不会阻断其他已配置渠道的同步。

### 2.2 GitHub Secrets 与 Workflow Permissions 精确清单

| 凭据 / 权限项 | 配置位置 | 对应渠道 | 必需性与说明 |
| :--- | :--- | :--- | :--- |
| `DEVTO_API_KEY` | Repository / Environment Secrets | Dev.to (`publish_devto.py`) | 请求头 `api-key`；未配置时自动跳过 Dev.to |
| `HASHNODE_TOKEN` | Repository / Environment Secrets | Hashnode (`publish_hashnode.py`) | 请求头 `Authorization: Bearer <token>`；未配置时自动跳过 |
| `HASHNODE_PUBLICATION_ID` | Repository / Environment Secrets | Hashnode (`publish_hashnode.py`) | 目标 Publication ID；与 `HASHNODE_TOKEN` 成对配置 |
| `X_ACCESS_TOKEN` | Repository / Environment Secrets | X (`publish_x.py`) | OAuth 2.0 模式下可单独作为 User Context Bearer（若未设 `X_API_KEY`）；OAuth 1.0a 模式下作为用户访问令牌 |
| `X_BEARER_USER_TOKEN` | Repository / Environment Secrets | X (`publish_x.py`) | 可选；若设置则优先作为 OAuth 2.0 User Context Bearer 使用 |
| `X_API_KEY` / `X_API_SECRET` / `X_ACCESS_TOKEN_SECRET` | Repository / Environment Secrets | X (`publish_x.py`) | OAuth 1.0a HMAC-SHA1 签名所需；与 `X_ACCESS_TOKEN` 组合构成完整四元组 |
| `GITHUB_TOKEN` | GitHub Actions 内置令牌 | GitHub Topics / Discussions / Releases (`sync_github_meta.py`) | 无需手工创建；`syndicate-content.yml` 需声明最小必要权限：`contents: write`（用于 `github_topics`/`github_release`）与 `discussions: write`（用于 `github_discussion`） |
| `id-token: write`（OIDC） | Workflow `permissions` | Official MCP Registry (`publish-mcp-registry.yml`) | 无需静态 Secret；供 `mcp-publisher login github-oidc` 签发短期 OIDC 身份令牌，同时仅需 `contents: read` |

---

## 三、标准操作手册（SOP）：`workflow_dispatch` Dry-Run → Draft → Live

`.github/workflows/syndicate-content.yml` 提供以下 `workflow_dispatch` 输入参数（所有参数在工作流内部均通过 `env:` 传递，禁止直接拼接 `${{ inputs.* }}` 到 Shell 命令）：

| 输入参数 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `file_path` | `string`（必填） | — | 待分发文档的仓库相对路径，例如 `EN/docs/xworkmate/agent-plugin-center.md` |
| `channels` | `string` | `devto,hashnode` | 逗号分隔渠道列表：`devto`、`hashnode`、`x`、`github_discussion`、`github_topics`、`github_release` |
| `publish_mode` | `choice` | `draft` | `draft`（草稿）或 `live`（公开发布） |
| `dry_run` | `boolean` | `true` | 为 `true` 时不向外部发送写请求，仅校验并输出预览 |
| `x_custom_text` | `string`（可选） | `""` | 自定义 X 推文正文（仍受 280 字符与 `t.co` 计费约束） |
| `github_discussion_category` | `string` | `Show and tell` | 目标 GitHub Discussion 分类名称 |
| `release_tag` | `string`（可选） | `""` | `github_release` 渠道使用的 Tag 名称 |
| `ebooks_catalog` | `string`（可选） | `CN/ebooks/catalog.json` | 用于在 Release Notes 中渲染 SHA-256 校验表的电子书目录文件 |

### Step 1：Dry-Run 预检（`dry_run=true`, `publish_mode=draft`）

确认目标文档已通过 `indie-content-factory` Stage 3 人工终审、`status: published` 且已合并至 `main` 后，先执行无副作用预检：

```bash
gh workflow run syndicate-content.yml \
  --repo shipyard-kit/knowledge \
  --ref main \
  -f file_path=EN/docs/xworkmate/agent-plugin-center.md \
  -f channels=devto,hashnode,x \
  -f publish_mode=draft \
  -f dry_run=true
```

在 GitHub Actions 运行详情页的 **Step Summary（`$GITHUB_STEP_SUMMARY`）** 中核对：
- Frontmatter 状态校验是否通过（未触发草稿拦截）；
- 解析出的 `canonical_url` / `originalArticleURL` 是否指向无 UTM 参数的 `https://xworktech.com/...`；
- Dev.to 标签数量是否 `<= 4` 且为小写字母数字；
- X 推文计入 `t.co`（23 字符）后是否 `<= 280` 字符且无营销夸张表述。

### Step 2：Draft 远端草稿审阅（`dry_run=false`, `publish_mode=draft`）

对支持远端草稿态的长文平台（Dev.to、Hashnode）创建未公开草稿，检查 Markdown 表格、代码块与规范链接渲染效果：

```bash
gh workflow run syndicate-content.yml \
  --repo shipyard-kit/knowledge \
  --ref main \
  -f file_path=EN/docs/xworkmate/agent-plugin-center.md \
  -f channels=devto,hashnode \
  -f publish_mode=draft \
  -f dry_run=false
```

> [!IMPORTANT]
> X 推文与 GitHub Discussions 无平台侧草稿状态；在 Draft 阶段请仅勾选 `devto,hashnode`，待排版核对无误后再在 Live 阶段纳入 `x` 或 `github_discussion`。

### Step 3：Live 正式发布（`dry_run=false`, `publish_mode=live`）

确认草稿无误后，触发正式分发（若同步创建 GitHub Release，同时传入 `release_tag`）：

```bash
gh workflow run syndicate-content.yml \
  --repo shipyard-kit/knowledge \
  --ref main \
  -f file_path=EN/docs/xworkmate/agent-plugin-center.md \
  -f channels=devto,hashnode,x,github_discussion \
  -f publish_mode=live \
  -f dry_run=false
```

发布完成后，留存 `$GITHUB_STEP_SUMMARY` 中的各渠道返回 URL，并抽查外站页面 `<link rel="canonical">` 是否正确回指 `https://xworktech.com`。

---

## 四、官方 MCP Registry 发布契约（`shipyard-products/dsh-release-orchestrator`）

`shipyard-kit/knowledge/.github/workflows/publish-mcp-registry.yml` 提供支持 `workflow_call` 与 `workflow_dispatch` 的可复用工作流，用于将 MCP Server 发布至官方 Model Context Protocol Registry。以下为 `shipyard-products/dsh-release-orchestrator`（npm 包 `@ai-workspace-lab/release-orchestrator-mcp`）的即用调用配置与 `server.json` 契约。

### 4.1 调用方工作流（可直接粘贴至目标仓库）

在 `shipyard-products/dsh-release-orchestrator` 中创建 `.github/workflows/publish-mcp-registry.yml`：

```yaml
name: Publish MCP Server to Official Registry

on:
  workflow_dispatch:
    inputs:
      dry_run:
        description: "Validate server.json only without publishing"
        type: boolean
        default: true
      mcp_publisher_version:
        description: "Pinned mcp-publisher release tag"
        type: string
        default: "v1.3.8"
  push:
    tags:
      - "v*.*.*"

permissions:
  id-token: write
  contents: read

jobs:
  publish-mcp-registry:
    uses: shipyard-kit/knowledge/.github/workflows/publish-mcp-registry.yml@main
    with:
      server_json_path: "server.json"
      mcp_publisher_version: ${{ inputs.mcp_publisher_version || 'v1.3.8' }}
      dry_run: ${{ github.event_name == 'workflow_dispatch' && inputs.dry_run || false }}
```

### 4.2 `server.json` 契约模板

在 `shipyard-products/dsh-release-orchestrator` 根目录维护 `server.json`（版本号需与已发布的 npm 包版本严格一致）：

```json
{
  "$schema": "https://static.modelcontextprotocol.io/schemas/2025-10-17/server.schema.json",
  "name": "io.github.shipyard-products/release-orchestrator-mcp",
  "description": "MCP stdio server and fail-closed HTTP gateway for multi-platform release orchestration.",
  "repository": {
    "url": "https://github.com/shipyard-products/dsh-release-orchestrator",
    "source": "github"
  },
  "version": "0.1.0",
  "packages": [
    {
      "registryType": "npm",
      "identifier": "@ai-workspace-lab/release-orchestrator-mcp",
      "version": "0.1.0",
      "transport": {
        "type": "stdio"
      }
    }
  ]
}
```

### 4.3 发布前强制核验清单

执行 `dry_run: false` 正式发布前，必须逐项确认以下三点：

1. **npm `mcpName` 归属权校验**：官方 MCP Registry 在接收发布请求时会校验 npm 包归属。`@ai-workspace-lab/release-orchestrator-mcp` 对应版本必须**先发布至 npm**，且其 `package.json` 中必须包含与 `server.json` 完全一致的 `"mcpName"` 字段：
   ```json
   "mcpName": "io.github.shipyard-products/release-orchestrator-mcp"
   ```
2. **注册表版本不可变性**：官方 MCP Registry 中的已发布版本是**不可变（immutable）**的，不支持覆盖或原地撤回同一版本号。任何元数据或构建修正都必须先递增 `package.json` 与 `server.json` 的语义化版本号，重新发布 npm 后再触发 Registry 发布。
3. **`MITNC-1.0` 许可协议一致性核验**：发布前以 `shipyard-products/dsh-release-orchestrator` 仓库根目录实际 `LICENSE` 文件为准，确认 `package.json` 中的 `license` 字段使用合规的 SPDX 表达式（例如 `LicenseRef-MITNC-1.0`，或作为附加条款时使用 `<主协议> AND LicenseRef-MITNC-1.0`），避免写入非标准裸字符串或与仓库实际授权冲突的标识。

---

## 五、相关文档

- [场景白皮书（content）：技术内容多端创作工厂（indie-content-factory）](/docs/xworkmate/xworkmate-dsh-distro-scenario-content-indie-content-factory/)
- [Agent 插件中心：17 个自有 @ai-workspace-lab 插件与多宿主安装指南](/docs/xworkmate/agent-plugin-center/)
- [XWorkTech Knowledge 内容与 Frontmatter 元数据规范](/docs/reference/content-schema/)
