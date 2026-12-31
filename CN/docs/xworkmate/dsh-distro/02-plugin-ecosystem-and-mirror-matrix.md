---
title: XWorkmate DSH 发行版：双形态插件矩阵、LiteLLM 资源中心与 GitHub 仓库索引
description: 完整记录 XWorkmate v1.2.9（DSH 0.4.0-rc.1）本地桌面版 28 个内置默认插件与 Cloud-Web 多租户版 20 个轻量默认插件矩阵、dsh-litellm-panel（替代旧版 MCP 管理插件）、12 套 AgentTeams 模板集成与插件开发强契约。
entity: xworkmate
doc_type: reference
lang: zh
slug: xworkmate-dsh-distro-02-plugin-ecosystem-and-mirror-matrix
status: published
updated: 2026-12-31
author: 潘海涛
tags:
- xworkmate
- deepseek-harness
- plugins
- litellm
- ecosystem
- cordis
---

# 02. 双形态插件矩阵、LiteLLM 资源中心与 GitHub 仓库索引

## 一、三层插件治理策略与双形态差异

XWorkmate `v1.2.9`（内核 `@deepseek-ai/dsh@0.4.0-rc.1`、Cordis `~4.3.0`）通过 `dsh-distro/distro.manifest.json`、`dsh-distro/profile/package.json`、`dsh-distro/profile/cordis.patch.cloud-web.yml` 与 `dsh-distro/scripts/verify-distro.mjs` 将插件划分为三层，并在 **Local Desktop** 与 **Cloud-Web Multi-Tenant** 之间严格裁剪边界：

| 层级 | 数量 | 默认启用 | 用户可关闭 | 可卸载删除 | 声明位置 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **L1：发行版核心插件（`distroPlugins`）** | 4 | 是 | 否（发行版核心） | 否 | `distro.manifest.json -> distroPlugins` |
| **L2：内置默认扩展（`defaultPlugins`）** | 24（桌面合计 **28** 项清单条目；Cloud-Web **20** 项轻量基线） | 是（`enabled: true`） | 是（`userToggleable: true`） | 否（`removable: false`） | `distro.manifest.json -> defaultPlugins` |
| **L3：独立可选插件（`optionalPlugins` / 外部仓）** | 按需扩展 | 否（`builtIn: false`） | 是 | 是 | `optionalPlugins` 或独立 `shipyard-products/*` 仓库 |

> [!NOTE]
> `dsh-distro/distro.manifest.json` 中 `@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync` 同时出现在 `distroPlugins` 与 `defaultPlugins`；`cloud-web` 形态在 `editions.cloud-web.excludedBundles` 中排除 8 个本地/模型提供方/Claude 依赖束（并在 `cordis.patch.cloud-web.yml` 中禁用 `ui-cua` 与 `cua-runtime`），形成面向 `https://xworkmate-cloud.svc.plus/` 的轻量 **20** 插件安全基线。

---

## 二、L1：4 个发行版核心插件（`distroPlugins`）

全部位于 [`shipyard-products/xworkmate-app`](https://github.com/shipyard-products/xworkmate-app) 的 `dsh-distro/packages/` 下，通过 `workspace:*` 纳入 monorepo：

| 包名 | 职责 | 形态覆盖 |
| :--- | :--- | :---: |
| `@ai-workspace-lab/dsh-xworkmate-account` | `accounts.svc.plus` SSO/RBAC/TOTP MFA 登录、安全凭据存储、`profile/sync` 与 Settings 账号页；禁用上游官方 DeepSeek 登录 | `desktop`、`cloud-web` |
| `@ai-workspace-lab/dsh-bridge-connector` | 严格绑定账号态的统一 `/acp/rpc` 桥接执行器（登出或缺少 `BRIDGE_AUTH_TOKEN` 立即断连） | `desktop`、`cloud-web` |
| `@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync` | 配置快照备份、插件清单导入导出、状态回滚与多账号云端同步 | `desktop`、`cloud-web` |
| `@ai-workspace-lab/xworkmate-ui` | 统一品牌（Worky-Bot SVG + 双主题 Token）、轻量布局导航、首页空态融合与 Cloud-Web 专属移动端适配（`html[data-xw-surface="cloud-web"]`） | `desktop`、`cloud-web` |

---

## 三、L2：24 项内置默认扩展与仓库矩阵（`defaultPlugins`）

所有条目均声明 `builtIn: true, enabled: true, userToggleable: true, removable: false`，零本机 `file:` / `link:` 依赖：

| # | 包名 | 版本 / 来源 | 形态覆盖 | 职责摘要 | Canonical 仓库 |
| ---: | :--- | :--- | :---: | :--- | :--- |
| 1 | `dsh-litellm-panel` | `workspace:*` | `desktop`、`cloud-web` | **LiteLLM 资源中心**：统一收口 Gateway / Models / MCP / Skills / Spend 五大标签；普通租户为 5-tab 只读视图（**替代已下线的旧版 MCP 管理插件**） | [shipyard-products/dsh-litellm-panel](https://github.com/shipyard-products/dsh-litellm-panel) |
| 2 | `dsh-isolated-workspaces` | `workspace:*` | `desktop`、`cloud-web` | 双轨普通共享/完全隔离工作空间、公共资源池、自动预置 **12 套 AgentTeams 模板（`模板 12`）**；Cloud-Web 提供同源 `/space-proxy/`（HTTP + WS `/api/remote.mux` + stale-cookie 重鉴权 + `scopeKey` SHA-256 隔离） | [shipyard-products/dsh-isolated-workspaces](https://github.com/shipyard-products/dsh-isolated-workspaces) |
| 3 | `dsh-daily-backup` | `workspace:*` | `desktop`、`cloud-web` | 租户级每日 R2 备份与回滚同步 | [shipyard-products/dsh-daily-backup](https://github.com/shipyard-products/dsh-daily-backup) |
| 4 | `dsh-butler-memory` | `workspace:*` | `desktop`、`cloud-web` | 租户级命名空间记忆管理 | [shipyard-products/dsh-butler-memory](https://github.com/shipyard-products/dsh-butler-memory) |
| 5 | `@ai-workspace-lab/dsh-cloud-handoff` | `workspace:*` | `desktop`、`cloud-web` | Desktop ↔ Cloud-Web 会话无缝接力与恢复 | [shipyard-products/xworkmate-app](https://github.com/shipyard-products/xworkmate-app) |
| 6 | `@ai-workspace-lab/dsh-connectors` | `workspace:*` | `desktop`、`cloud-web` | 远端 MCP & Cloud/DevOps 连接器与加密凭据库（`ctx.credentials`） | [shipyard-products/dsh-connectors](https://github.com/shipyard-products/dsh-connectors) |
| 7 | `dsh-mobile-plugin` | `workspace:*` | `desktop`、`cloud-web` | `/api/mobile/v1` 移动端伴侣接入与中继 | [ai-workspace-lab/dsh-mobile-plugin](https://github.com/ai-workspace-lab/dsh-mobile-plugin) |
| 8 | `dshmarket` | `1.89.1` (npm) | `desktop`、`cloud-web` | 插件市场（默认合并至「插件」页 `plugins.tab`） | [dsh-market/dsh-market](https://github.com/dsh-market/dsh-market) |
| 9 | `@linxin666/dsh-client-ui-task-board` | `0.4.41` (npm) | `desktop`、`cloud-web` | 多列任务看板、Cron 调度、Permission Gate 与日预算熔断 | [shipyard-products/dsh-client-ui-task-board](https://github.com/shipyard-products/dsh-client-ui-task-board) |
| 10 | `@nanmicoder/dsh-agent-teams` | `0.1.34` (npm) | `desktop`、`cloud-web` | AgentTeams 多智能体协同团队 | [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) |
| 11 | `dsh-better-sidebar` | `0.36.0` (npm) | `desktop`、`cloud-web` | 首选右侧/底部工作台（文件渲染编辑、终端、Git 与子代理） | [ai-workspace-lab/DSH-better-sidebar](https://github.com/ai-workspace-lab/DSH-better-sidebar) |
| 12 | `dsh-deja` | `0.26.3` (npm) | `desktop`、`cloud-web` | 跨会话长期记忆与 `/deja` 上下文恢复 | [ai-workspace-lab/dsh-deja](https://github.com/ai-workspace-lab/dsh-deja) |
| 13 | `dsh-slack` | `0.7.2` (npm) | `desktop`、`cloud-web` | 可选 Slack Thread 审批通知与审计镜像 | [STARDUSTLC666/dsh-slack](https://github.com/STARDUSTLC666/dsh-slack) |
| 14 | `@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync` | `workspace:*` | `desktop`、`cloud-web` | 配置快照备份、插件清单导入导出、回滚与云同步（与 L1 同包登记） | [shipyard-products/dsh-profile-backup-rollback-and-cloud-sync](https://github.com/shipyard-products/dsh-profile-backup-rollback-and-cloud-sync) |
| 15 | `@ai-workspace-lab/dsh-xconnect-one` | `workspace:*` | `desktop` | XConnect-One 零信任内网互联（WireGuard-over-VLESS/XHTTP TLS） | [ai-workspace-xstream/xconnect-one](https://github.com/ai-workspace-xstream/xconnect-one) |
| 16 | `@ai-workspace-lab/dsh-subagent-antigravity` | `workspace:*` | `desktop` | Antigravity CLI（`agy`）无状态一次性子代理适配器 | [shipyard-products/dsh-subagent-antigravity](https://github.com/shipyard-products/dsh-subagent-antigravity) |
| 17 | `@goodandready/dsh-ollama-cloud-provider` | `0.1.46` (npm) | `desktop`（`cloud-web` 排除） | Ollama Cloud 模型接入与额度展示 | [GooDAnDReaDY/dsh-ollama-cloud-provider](https://github.com/GooDAnDReaDY/dsh-ollama-cloud-provider) |
| 18 | `@ai-workspace-lab/dsh-nvidia-cloud-provider` | `workspace:*` | `desktop`（`cloud-web` 排除） | NVIDIA NIM 云模型提供者 | [shipyard-products/dsh-nvidia-cloud-provider](https://github.com/shipyard-products/dsh-nvidia-cloud-provider) |
| 19 | `@ai-workspace-lab/dsh-aistudio-cloud-provider` | `workspace:*` | `desktop`（`cloud-web` 排除） | 合规 Google AI Studio（Gemini API）多账号配额模型提供者 | [shipyard-products/dsh-aistudio-cloud-provider](https://github.com/shipyard-products/dsh-aistudio-cloud-provider) |
| 20 | `dsh-chat-import` | `0.27.3` (npm) | `desktop` | 从 25+ AI 编程工具导入/导出可恢复会话历史 | [shipyard-products/dsh-chat-import](https://github.com/shipyard-products/dsh-chat-import) |
| 21 | `@ai-workspace-lab/dsh-browser-use-bundle` | `workspace:*` | `desktop` | 标准化浏览器操控能力聚合 Bundle | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |
| 22 | `@deepseek-ai/dsh-browser-use` | `0.4.0-rc.1` (npm) | `desktop`（`bundleLayer: false`） | 浏览器操控提供者注册（由 `dsh-browser-use-bundle` 挂载） | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |
| 23 | `@deepseek-ai/dsh-experimental-browser-use-playwright-mcp` | `0.4.0-rc.1` (npm) | `desktop`（`bundleLayer: false`） | 按会话隔离的 Playwright MCP Chromium 工具（由 `dsh-browser-use-bundle` 挂载） | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |
| 24 | `@deepseek-ai/dsh-subagent-claude-code` | `0.4.0-rc.1` (npm) | `desktop`（`cloud-web` **严格禁止**） | 上游可选子代理包；Cloud-Web（`allowClaudeSubagent: false`）、SRE 与 A2A Headless Worker 合规红线严禁启用 Anthropic / Claude Code 通道 | [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) |

> [!IMPORTANT]
> **Cloud-Web `excludedBundles` 与 No-Anthropic 合规**：`cloud-web` 明确排除了 8 个本地/提供方/Claude Bundle，并禁用 `ui-cua`、`cua-runtime`。涉及多租户、SRE 自动闭环与 A2A Headless Worker 的所有场景一律遵循 **Apache-2.0 / No-Anthropic** 合规基线。

---

## 四、`dsh-litellm-panel`：统一 LiteLLM 资源中心

[`dsh-litellm-panel`](https://github.com/shipyard-products/dsh-litellm-panel) 全面取代已退役的旧版 MCP 管理插件，将原分散在 YAML 中的模型网关配置收口至侧边栏单一面板，包含 **5 个标签页**：

1. **LiteLLM（Gateway）**：输入网关 Base URL 与个人 Virtual Key 一键连接；连接后自动收起敏感输入，关闭网关开关即联动停用模型、MCP 与从此处安装的技能。管理员独占 `LITELLM_MASTER_KEY` 与 Salt Key，永不随插件下发。
2. **模型（Models）**：按 Virtual Key 授权列表勾选并写入对话供应商 `litellm`（凭据键名 `DSH_LITELLM_KEY` 写入 DSH 凭据库），属性严格以网关 `model_info` 为准且只读。
3. **MCP**：列出该 Virtual Key 授权的 MCP 服务器，提供「未安装 / 已安装」开关；流量经网关 `/服务器名/mcp` 转发，上游密钥始终留在 LiteLLM 端。
4. **Skill**：支持单开关安装/卸载至 `~/.dsh/skills`（热加载）；本地已有同名技能标为「本机已有」且拒绝覆盖，安装来源仅认网关返回值，严禁客户端任意传 URL。
5. **消耗（Spend）**：默认汇总近一个月当前 Virtual Key 自身的请求数、百万 Token 与金额（按模型分组）。

在 **普通租户（`visibility: tenant-readonly`）** 模式下，面板以 **5-tab 只读视图**展示当前租户获授的网关、模型、MCP、技能与消耗配额，杜绝越权改动全局路由或接触上游密钥。

---

## 五、L3：可选插件（`builtIn: false`）

| 包名 | 用途 | 声明 / 仓库 |
| :--- | :--- | :--- |
| `@ai-workspace-lab/dsh-gfeature-flags` | 面向管理员/运维的特性开关（如 `panel-ai-workspace-cloud-web`、灰度队列） | `distro.manifest.json -> optionalPlugins` |
| `@ai-workspace-lab/dsh-env-sync` | 双向环境感知、Ansible Pull 对齐与 PQC 归档同步 | `distro.manifest.json -> optionalPlugins` |
| `@ai-workspace-lab/dsh-workbench-analytics` | 独立工作台效能分析看板（5 视图 KPI、热力图、最近 TaskThreads） | [shipyard-products/dsh-workbench-analytics](https://github.com/shipyard-products/dsh-workbench-analytics) |
| `@ai-workspace-lab/dsh-a2a-bridge` | 跨 DSH / AGY / Codex 的标准 A2A & MCP 桥接插件 | [shipyard-products/dsh-a2a-bridge](https://github.com/shipyard-products/dsh-a2a-bridge) |
| `@ai-workspace-lab/dsh-subagent-acp` | 经 ACP 调用 Codex / Gemini CLI 的独立子代理（严禁透传 `claude`） | [shipyard-products/dsh-subagent-acp](https://github.com/shipyard-products/dsh-subagent-acp) |

---

## 六、DSH `0.4.0-rc.1` 插件开发强契约

1. **浏览器模块格式（`window.__ModuleLoader__.load`）**：
   - `@deepseek-ai/dsh-client-modules@0.4.0-rc.1` 使用惰性 CJS 模块表加载浏览器代码，必须使用 `tsdown` 输出双目标产物（Node ESM `lib/index.js` + 浏览器 CJS 包装 `lib/client.js`）。
   - `dsh-distro/scripts/verify-distro.mjs` 强制校验每个声明 `dsh.client` 的包包含 `window.__ModuleLoader__.load(`。
2. **SDK 依赖纯净度**：
   - 独立可选插件应将 `@deepseek-ai/dsh*` 放入 `devDependencies` 或 `peerDependencies`，严禁在 `dependencies` 中误锁内核副本或硬编码本地 `file:` / `link:` 路径。
3. **Cordis `~4.3.0` 服务实例化与凭据安全**：
   - 注册 HTTP 路由时必须持有真实 `Service` 实例（禁止将 `ctx.plugin(...)` 返回的 `ForkScope` 强转为服务实例）。
   - 密钥与 OAuth Token 一律走 `ctx.credentials`（或 Cloud-Web Vault KV 零落盘注入），严禁写入 `settings.json` 或回传浏览器。

---

## 七、`awesome-dsh-plugin` 社区商店已收录 17 个插件（2026-12-30）

围绕 XWorkmate / Shipyard 生态打造的 **17 个自维护 DSH 插件**已于 **2026-12-30** 正式完成 [awesome-dsh-plugin](https://awesome-dsh-plugin.com) 社区商店仓库收录，全部仓库统一归入 [`shipyard-products`](https://github.com/shipyard-products)（npm scope 保持 `@ai-workspace-lab`），并提供 GitHub Release 预构建 `.tgz` 包一行安装。

完整安装命令与发布说明请见博客：[2026 收官：围绕 XWorkmate APP 的 17 个 DeepSeek Harness (DSH) 插件全部上架社区商店](/blogs/00-global/essays/2026-12-30-17-dsh-plugins-awesome-dsh-plugin/)。

| 分类 | 已收录插件（版本） |
| :--- | :--- |
| **工作台与界面体验（2）** | `dsh-workbench-analytics` (`v0.2.1`)、`xworkmate-ui` (`v1.2.0`) |
| **云端模型接入（2）** | `dsh-aistudio-cloud-provider` (`v0.1.1`)、`dsh-nvidia-cloud-provider` (`v0.1.40`) |
| **子智能体与协作（2）** | `dsh-subagent-acp` (`v0.1.1`)、`dsh-subagent-antigravity` (`v0.1.1`) |
| **可观测与连接器（3）** | `dsh-connector-otel-prom` (`v0.1.1`)、`dsh-connector-owl` (`v0.1.1`)、`dsh-connectors` (`v0.1.1`) |
| **多端同步与远程连接（4）** | `dsh-bridge-connector` (`v0.1.0`)、`dsh-cloud-handoff` (`v0.1.0`)、`dsh-env-sync` (`v0.1.0`)、`dsh-xconnect-one` (`v0.1.0`) |
| **SRE 闭环、配置备份与发布编排（4）** | `dsh-sre-agent-loop` (`v0.1.1`)、`dsh-profile-backup-rollback-and-cloud-sync` (`v0.1.1`)、`dsh-release-agent-loop` (`v0.1.1`)、`dsh-release-orchestrator#dsh-plugin` (`v0.1.1`) |

> [!NOTE]
> 本地 XWorkmate 桌面端 `dsh-market` 显示的「已安装」总数（例如 29 个）包含上游官方与内置扩展；上述 17 个为本次正式上架 `awesome-dsh-plugin` 的自维护插件清单。
