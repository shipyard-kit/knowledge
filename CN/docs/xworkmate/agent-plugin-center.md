---
title: Agent 插件中心：下载中心、17 个自有 @ai-workspace-lab 插件、7 个推荐社区 DSH 插件与多宿主一键安装指南
description: 介绍 XWorkTech 下载中心 https://xworktech.com/download 与 Agent 插件中心独立视图 https://xworktech.com/download?product=plugins，完整列出 shipyard-products 自有 17 个 @ai-workspace-lab/* 插件与官方 npm 推荐的 7 个社区 DSH 插件，标注 DSH、XWorkmate、AGY (Antigravity)、Codex、GPT Actions、Grok Build 与 QMD 宿主支持，并给出三种一键安装方式与多端客户端系统支持说明。
entity: xworkmate
doc_type: guide
lang: zh
slug: agent-plugin-center
linkTitle: Agent 插件中心
status: published
date: 2026-12-27
updated: 2026-12-30
author: 潘海涛
tags:
- xworkmate
- deepseek-harness
- agent-plugin-center
- plugins
- download
- antigravity
- codex
---


> [!NOTE]
> 本文以 2026-12-27 线上 [下载中心](https://xworktech.com/download) 与 [Agent 插件中心](https://xworktech.com/download?product=plugins) 展示的数据为准。插件版本号会随 npm 发布更新，最新版本、安装命令与宿主接入链接请以插件中心页面为准。

## 一、下载中心与 Agent 插件中心总览

### 1.1 两个入口

| 入口 | 地址 | 内容 |
| --- | --- | --- |
| 官方下载中心 | [https://xworktech.com/download](https://xworktech.com/download) | XConnect-APP、XConnect-One、XWorkmate-APP、Open Platform 多端客户端下载矩阵，页面下方同时展示 **Agent 插件中心** 区块 |
| Agent 插件中心（独立视图） | [https://xworktech.com/download?product=plugins](https://xworktech.com/download?product=plugins) | 只展示插件矩阵：`shipyard-products` 自有 17 个 `@ai-workspace-lab/*` 插件 + 官方 npm 推荐的 7 个社区 DSH 插件 |

插件中心页面说明原文：「覆盖 shipyard-products 自有 @ai-workspace-lab/* 插件与官方 npm 推荐社区 DSH 插件，标注原生 AGY (Antigravity)、Codex、GPT Actions、DSH 与 XWorkmate 支持并支持一键复制安装。」

页面提供两个插件集合页签与四个自有插件分类筛选：

- 集合页签：**自有插件 (shipyard-products · 17)**、**推荐社区 DSH 插件 (官方 npm) 7**。
- 分类筛选：**全部**、**发布与运维**、**多智能体与桥接**、**模型与连接器**、**工作台与同步**。
- 宿主筛选：**全部宿主**、**AGY (Antigravity)**、**Codex (GPT)**、**GPT Actions**、**DSH**、**XWorkmate**、**Grok Build**、**QMD**。

### 1.2 三种一键安装方式

插件中心每个插件卡片都提供可切换、可一键复制的安装命令，共三种方式（以 `<包名>` 代表插件的 npm 包名）：

| 方式 | 命令 | 适用场景 |
| --- | --- | --- |
| `dsh plugin add` | `dsh plugin add <包名>` | 在 DeepSeek Harness（DSH）或 XWorkmate 工作台中安装插件，页面默认展示此方式 |
| `npm i -g` | `npm i -g <包名>` | 通过 npm 全局安装，适合 CLI、MCP 网关等需要在命令行直接调用的包 |
| `npx` | `npx -y <包名>` | 免全局安装，临时拉取并运行 |

### 1.3 多宿主生态支持总览

以下数量为插件中心「支持宿主」筛选器对 **自有插件（17 个）** 的统计：

| 宿主 | 支持的自有插件数 | 代表插件 |
| --- | :---: | --- |
| DSH | 17 | 全部 17 个自有插件 |
| XWorkmate | 17 | 全部 17 个自有插件 |
| AGY (Antigravity) | 6 | 发布编排 4 个包、`dsh-a2a-bridge`、`dsh-chat-import` |
| Codex (GPT) | 6 | 发布编排 4 个包、`dsh-a2a-bridge`、`dsh-chat-import` |
| GPT Actions | 4 | `dsh-release-orchestrator`、`release-orchestrator-core`、`release-orchestrator-mcp`、`release-orchestrator-cli` |
| Grok Build | 3 | `dsh-release-orchestrator`、`release-orchestrator-mcp`、`release-orchestrator-cli` |
| QMD | 2 | `dsh-a2a-bridge`、`dsh-chat-import` |

> [!TIP]
> 「原生宿主支持」以插件中心卡片上的宿主标签为准。例如 `dsh-subagent-antigravity` 是在 DSH 内调用 `agy` CLI 的子代理插件，并非 AGY 宿主插件；`dsh-subagent-acp` 是在 DSH 内经 ACP 调用 Codex / Gemini CLI，并非 Codex 宿主插件。

### 1.4 客户端设备与系统支持

插件中心底部「设备与系统支持说明」：

- **支持设备与形态**：macOS、Linux（Debian 13 / Ubuntu 26.04 LTS / Fedora 44）、Windows 10/11、iOS / Android 与 Cloud-Web 多租户版（[`https://xworkmate-cloud.svc.plus/`](https://xworkmate-cloud.svc.plus/)）。

### 1.5 与 XWorkmate DSH 发行版内置插件的关系

插件中心面向「按需安装」的插件分发；XWorkmate `v1.2.9`（DSH `0.4.0-rc.1`）发行版自身提供双形态内置插件矩阵（本地桌面版 **28** 个内置默认插件 / Cloud-Web 多租户版 **20** 个轻量默认插件，含统一 LiteLLM 资源中心 `dsh-litellm-panel` 与 `dsh-isolated-workspaces`），详见 [XWorkmate DSH 发行版：双形态插件矩阵、LiteLLM 资源中心与 GitHub 仓库索引](/docs/xworkmate/xworkmate-dsh-distro-02-plugin-ecosystem-and-mirror-matrix/)。

## 二、自有插件矩阵（shipyard-products · 17 个 `@ai-workspace-lab/*`）

### 2.1 发布与运维（6）

| 插件 | npm 包名 | 版本 | 支持宿主 | 说明 |
| --- | --- | :---: | --- | --- |
| 多端发布编排插件 | [`@ai-workspace-lab/dsh-release-orchestrator`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-release-orchestrator) | v0.1.0 | DSH、XWorkmate、AGY、Codex、GPT Actions、Grok Build | 面向 macOS、Windows、Linux、iOS 与 Android 五端发布的多宿主编排插件，原生支持 DSH、AGY、Codex、GPT Actions 与 Grok Build。含 AGY Release Ops 侧边栏插件 + Codex 接入 + ChatGPT Actions OpenAPI |
| 发布编排核心引擎 | [`@ai-workspace-lab/release-orchestrator-core`](https://www.npmjs.com/package/@ai-workspace-lab/release-orchestrator-core) | v0.1.0 | DSH、XWorkmate、AGY、Codex、GPT Actions | 零宿主依赖的五端发布编排核心引擎、状态存储与凭据契约库，支撑 AGY、Codex、GPT Actions 与 DSH |
| 发布编排 MCP 网关 | [`@ai-workspace-lab/release-orchestrator-mcp`](https://www.npmjs.com/package/@ai-workspace-lab/release-orchestrator-mcp) | v0.1.0 | DSH、XWorkmate、AGY、Codex、GPT Actions、Grok Build | 面向 AGY、Codex、ChatGPT Custom GPT Actions 与 DSH 的 MCP stdio 服务及 Fail-Closed HTTP/REST 网关 |
| 发布编排 CLI | [`@ai-workspace-lab/release-orchestrator-cli`](https://www.npmjs.com/package/@ai-workspace-lab/release-orchestrator-cli) | v0.1.0 | DSH、XWorkmate、AGY、Codex、GPT Actions、Grok Build | 五端发布编排 CLI（`release-orch`），支持预检、侧边栏 UI 及 AGY / Codex 宿主一键安装（`install-agy` / `install-host`） |
| 发布 Agent 闭环 | [`@ai-workspace-lab/dsh-release-agent-loop`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-release-agent-loop) | v0.1.0 | DSH、XWorkmate | 面向 DSH 与 XWorkmate 的独立多端构建、测试与发布 AgentTeams 闭环插件。内置 3 份 `SKILL.md`，可被 AGY / Codex 复用（无原生 `plugin.json`） |
| SRE 故障闭环插件 | [`@ai-workspace-lab/dsh-sre-agent-loop`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-sre-agent-loop) | v0.1.0 | DSH、XWorkmate | 独立 SRE 故障闭环编排插件，联动 Alertmanager 与可观测性诊断 |

发布编排系列的源码与宿主接入说明集中在 [shipyard-products/dsh-release-orchestrator](https://github.com/shipyard-products/dsh-release-orchestrator)：

- [AGY 原生插件](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/agy-plugin/README.md)
- [Codex 接入](https://github.com/shipyard-products/dsh-release-orchestrator/tree/main/integrations/codex-skill)
- [GPT Actions OpenAPI](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/gpt-actions/openapi.yaml)
- [Grok Build 插件](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/grok-build/plugin.json)

```bash
# DSH / XWorkmate
dsh plugin add @ai-workspace-lab/dsh-release-orchestrator
dsh plugin add @ai-workspace-lab/release-orchestrator-core
dsh plugin add @ai-workspace-lab/release-orchestrator-mcp

# CLI 方式（release-orch）
npm i -g @ai-workspace-lab/release-orchestrator-cli

dsh plugin add @ai-workspace-lab/dsh-release-agent-loop
dsh plugin add @ai-workspace-lab/dsh-sre-agent-loop
```

相关仓库：[dsh-release-agent-loop](https://github.com/shipyard-products/dsh-release-agent-loop)、[dsh-sre-agent-loop](https://github.com/shipyard-products/dsh-sre-agent-loop)。SRE 闭环的设计与实施可参考 [可组合 SRE / OPS 闭环插件总览](/docs/xworkmate/xworkmate-sre-agent-loop-readme/)。

### 2.2 多智能体与桥接（4）

| 插件 | npm 包名 | 版本 | 支持宿主 | 说明 |
| --- | --- | :---: | --- | --- |
| A2A 智能体桥接 | [`@ai-workspace-lab/dsh-a2a-bridge`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-a2a-bridge) | v0.1.0 | DSH、XWorkmate、AGY、Codex、QMD | 跨 DSH、AGY 与 Codex 的原生 A2A 桥接插件，支持 MCP / JSON-RPC 任务委派与结构化交接。原生支持 AGY 插件 + Codex 插件（含 MCP 与 Rules） |
| 多端会话导入导出 | [`@ai-workspace-lab/dsh-chat-import`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-chat-import) | v0.27.0 | DSH、XWorkmate、AGY、Codex、QMD | 原生支持 AGY、Codex 与 DSH 的会话迁移插件，在 25+ 编程助手之间导入/导出完整历史。原生支持 AGY 侧边栏插件 + Codex 插件（已双端安装验证） |
| Antigravity 子代理 | [`@ai-workspace-lab/dsh-subagent-antigravity`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-subagent-antigravity) | v0.1.0 | DSH、XWorkmate | DSH/XWorkmate 子代理接入插件，用于在工作台内调用官方 Antigravity CLI（`agy`）headless 模式。在 DSH 内调用 `agy` CLI（非 AGY 宿主插件） |
| ACP 协议子代理 | [`@ai-workspace-lab/dsh-subagent-acp`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-subagent-acp) | v0.1.0 | DSH、XWorkmate | 独立 ACP（Agent Client Protocol）子代理插件，用于在 DSH/XWorkmate 内调用 Gemini CLI、Codex 等外部代理。在 DSH 内经 ACP 调用 Codex / Gemini CLI（非 Codex 宿主插件） |

原生宿主集成链接：

| 插件 | AGY 原生插件 | Codex 原生插件 | GitHub |
| --- | --- | --- | --- |
| A2A 智能体桥接 | [integrations/antigravity/plugin.json](https://github.com/shipyard-products/dsh-a2a-bridge/blob/main/integrations/antigravity/plugin.json) | [integrations/codex/.codex-plugin/plugin.json](https://github.com/shipyard-products/dsh-a2a-bridge/blob/main/integrations/codex/.codex-plugin/plugin.json) | [shipyard-products/dsh-a2a-bridge](https://github.com/shipyard-products/dsh-a2a-bridge) |
| 多端会话导入导出 | [integrations/antigravity/plugin.json](https://github.com/shipyard-products/dsh-chat-import/blob/main/integrations/antigravity/plugin.json) | [integrations/codex/.codex-plugin/plugin.json](https://github.com/shipyard-products/dsh-chat-import/blob/main/integrations/codex/.codex-plugin/plugin.json) | [shipyard-products/dsh-chat-import](https://github.com/shipyard-products/dsh-chat-import) |

```bash
dsh plugin add @ai-workspace-lab/dsh-a2a-bridge
dsh plugin add @ai-workspace-lab/dsh-chat-import
dsh plugin add @ai-workspace-lab/dsh-subagent-antigravity
dsh plugin add @ai-workspace-lab/dsh-subagent-acp
```

A2A 桥接的协议与集成设计可参考 [多 Agent 跨语言协同与 A2A 服务网格总览](/docs/xworkmate/xworkmate-a2a-agent-mesh-readme/)。

### 2.3 模型与连接器（5）

| 插件 | npm 包名 | 版本 | 支持宿主 | 说明 |
| --- | --- | :---: | --- | --- |
| Google AI Studio 模型接入 | [`@ai-workspace-lab/dsh-aistudio-cloud-provider`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-aistudio-cloud-provider) | v0.1.0 | DSH、XWorkmate | 为 DeepSeek Harness 与 XWorkmate 提供 Google AI Studio 云端模型接入 |
| NVIDIA NIM 模型接入 | [`@ai-workspace-lab/dsh-nvidia-cloud-provider`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-nvidia-cloud-provider) | v0.1.39 | DSH、XWorkmate | 为 DeepSeek Harness 与 XWorkmate 提供 NVIDIA NIM 云端模型接入 |
| 远程 MCP 与云端连接器 | [`@ai-workspace-lab/dsh-connectors`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-connectors) | v0.1.0 | DSH、XWorkmate | 面向远程 MCP 服务、云端与 DevOps 接口的连接器管理插件，支持 OAuth 与令牌鉴权 |
| 观测云 Owl 连接器 | [`@ai-workspace-lab/dsh-connector-owl`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-connector-owl) | v0.1.0 | DSH、XWorkmate | 独立的观测云 Owl 可观测性连接器，支持 Vault KV 凭据读取与诊断查询 |
| OTel / Prometheus 连接器 | [`@ai-workspace-lab/dsh-connector-otel-prom`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-connector-otel-prom) | v0.1.0 | DSH、XWorkmate | 连接 OpenTelemetry、Prometheus、VictoriaMetrics、Loki 与 Alertmanager 的可观测性插件 |

```bash
dsh plugin add @ai-workspace-lab/dsh-aistudio-cloud-provider
dsh plugin add @ai-workspace-lab/dsh-nvidia-cloud-provider
dsh plugin add @ai-workspace-lab/dsh-connectors
dsh plugin add @ai-workspace-lab/dsh-connector-owl
dsh plugin add @ai-workspace-lab/dsh-connector-otel-prom
```

> [!IMPORTANT]
> 模型与连接器插件涉及第三方 API Key、OAuth 令牌或 Vault 凭据。请通过各宿主的安全配置或凭据管理方式提供，不要把密钥写进文档、配置样例或提交到仓库。

### 2.4 工作台与同步（2）

| 插件 | npm 包名 | 版本 | 支持宿主 | 说明 |
| --- | --- | :---: | --- | --- |
| 工作台效能分析看板 | [`@ai-workspace-lab/dsh-workbench-analytics`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-workbench-analytics) | v0.2.0 | DSH、XWorkmate | 独立工作台效能分析看板插件，提供 KPI 概览与 12 个月活跃趋势 |
| 配置快照备份与云同步 | [`@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync`](https://www.npmjs.com/package/@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync) | v0.1.0 | DSH、XWorkmate | 支持配置快照备份、插件清单导入导出、状态回滚与多账号云端同步 |

```bash
dsh plugin add @ai-workspace-lab/dsh-workbench-analytics
dsh plugin add @ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync
```

## 三、推荐社区 DSH 插件（官方 npm · 7 个）

以下 7 个插件来自插件中心「推荐社区 DSH 插件 (官方 npm)」页签，名称、包名、简介、版本与链接均按 2026-12-27 页面数据核对：

| 插件 | npm 包名 | 页面版本 | 支持宿主 | 用途 | 源码 |
| --- | --- | :---: | --- | --- | --- |
| DSH 可视化插件市场 | [`dshmarket`](https://www.npmjs.com/package/dshmarket) | 1.89.1 | DSH、XWorkmate | DeepSeek Harness 内置可视化插件市场，支持浏览、搜索与一键安装社区插件 | [dsh-market/dsh-market](https://github.com/dsh-market/dsh-market) |
| AgentTeams 多智能体协作 | [`@nanmicoder/dsh-agent-teams`](https://www.npmjs.com/package/@nanmicoder/dsh-agent-teams) | 0.1.34 | DSH、XWorkmate | 多智能体团队协作插件，支持队长调度、成员分工、任务依赖与消息协同 | [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) |
| Ollama Cloud 模型接入 | [`@goodandready/dsh-ollama-cloud-provider`](https://www.npmjs.com/package/@goodandready/dsh-ollama-cloud-provider) | 0.1.46 | DSH、XWorkmate | 为 DeepSeek Harness 提供 Ollama Cloud 云端大模型接入 | [GooDAnDReaDY/dsh-ollama-cloud-provider](https://github.com/GooDAnDReaDY/dsh-ollama-cloud-provider) |
| 多列任务看板 UI | [`@linxin666/dsh-client-ui-task-board`](https://www.npmjs.com/package/@linxin666/dsh-client-ui-task-board) | 0.4.40 | DSH、XWorkmate | DSH Web 侧边栏多列任务看板，卡片直接交给真实智能体会话与定时任务执行 | [zhu1090093659/dsh-web](https://github.com/zhu1090093659/dsh-web) |
| DSH 移动端接入插件 | [`dsh-mobile-plugin`](https://www.npmjs.com/package/dsh-mobile-plugin) | 0.5.226 | DSH | 提供 `/api/mobile/v1` 与中继客户端，连接桌面端 DSH 配置与移动伴侣应用 | [WNLUO/dsh-mobile-plugin](https://github.com/WNLUO/dsh-mobile-plugin) |
| 会话级仓库监听代理 | [`dsh-session-superagent`](https://www.npmjs.com/package/dsh-session-superagent) | 2.0.136 | DSH | 监听 GitHub 仓库动态并在有待办事项时自动唤醒 DSH 会话的超级代理 | [MYCF711/dsh-session-superagent](https://github.com/MYCF711/dsh-session-superagent) |
| macOS Computer Use 能力包 | [`@deepseek-ai/dsh-cua-bundle`](https://www.npmjs.com/package/@deepseek-ai/dsh-cua-bundle) | 0.4.0-rc.1（以 npm 实时版本为准） | DSH（仅桌面版） | 官方可选的 macOS Computer Use 与系统权限配置能力包（Cloud-Web 多租户版已禁用） | [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) |

安装命令（页面同样支持切换为 `npm i -g <包名>` 或 `npx -y <包名>`）：

```bash
dsh plugin add dshmarket
dsh plugin add @nanmicoder/dsh-agent-teams
dsh plugin add @goodandready/dsh-ollama-cloud-provider
dsh plugin add @linxin666/dsh-client-ui-task-board
dsh plugin add dsh-mobile-plugin
dsh plugin add dsh-session-superagent
dsh plugin add @deepseek-ai/dsh-cua-bundle
```

## 四、多宿主快速接入指南

### 4.1 DSH / XWorkmate

DSH 与 XWorkmate 支持全部 17 个自有插件，以及社区推荐插件中标注 DSH / XWorkmate 的插件。推荐步骤：

1. 打开 [Agent 插件中心](https://xworktech.com/download?product=plugins)，按分类或宿主筛选插件。
2. 保持安装方式为 `dsh plugin add`，点击复制。
3. 在终端执行复制的命令，例如：

```bash
dsh plugin add @ai-workspace-lab/dsh-connectors
dsh plugin add dshmarket
```

如需命令行工具，可改用 `npm i -g`；只想临时运行可改用 `npx -y`。

### 4.2 AGY (Antigravity)

插件中心标注原生支持 AGY 的自有插件共 6 个：

- 发布编排：`@ai-workspace-lab/dsh-release-orchestrator`、`@ai-workspace-lab/release-orchestrator-core`、`@ai-workspace-lab/release-orchestrator-mcp`、`@ai-workspace-lab/release-orchestrator-cli`。接入说明见 [AGY 原生插件](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/agy-plugin/README.md)；CLI 提供 `install-agy` 一键安装。
- 多智能体与桥接：`@ai-workspace-lab/dsh-a2a-bridge`（[AGY 原生插件](https://github.com/shipyard-products/dsh-a2a-bridge/blob/main/integrations/antigravity/plugin.json)）、`@ai-workspace-lab/dsh-chat-import`（[AGY 原生插件](https://github.com/shipyard-products/dsh-chat-import/blob/main/integrations/antigravity/plugin.json)）。

```bash
npm i -g @ai-workspace-lab/release-orchestrator-cli
```

### 4.3 Codex (GPT)

插件中心标注支持 Codex 的自有插件共 6 个，与 AGY 相同：

- 发布编排 4 个包：接入说明见 [Codex 接入](https://github.com/shipyard-products/dsh-release-orchestrator/tree/main/integrations/codex-skill)；CLI 提供 `install-host` 宿主一键安装。
- `@ai-workspace-lab/dsh-a2a-bridge`：[Codex 原生插件](https://github.com/shipyard-products/dsh-a2a-bridge/blob/main/integrations/codex/.codex-plugin/plugin.json)。
- `@ai-workspace-lab/dsh-chat-import`：[Codex 原生插件](https://github.com/shipyard-products/dsh-chat-import/blob/main/integrations/codex/.codex-plugin/plugin.json)。

`@ai-workspace-lab/dsh-release-agent-loop` 内置 3 份 `SKILL.md`，可被 AGY / Codex 复用，但没有原生 `plugin.json`，因此插件中心未将其计入 AGY / Codex 宿主。

### 4.4 ChatGPT Custom GPT Actions

插件中心标注支持 GPT Actions 的自有插件共 4 个：`dsh-release-orchestrator`、`release-orchestrator-core`、`release-orchestrator-mcp`、`release-orchestrator-cli`。

- OpenAPI 定义：[GPT Actions OpenAPI](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/gpt-actions/openapi.yaml)。
- `release-orchestrator-mcp` 提供面向 ChatGPT Custom GPT Actions 的 MCP stdio 服务及 Fail-Closed HTTP/REST 网关，可作为 Actions 后端。

### 4.5 Grok Build

插件中心标注支持 Grok Build 的自有插件共 3 个：`dsh-release-orchestrator`、`release-orchestrator-mcp`、`release-orchestrator-cli`。插件清单见 [Grok Build 插件](https://github.com/shipyard-products/dsh-release-orchestrator/blob/main/integrations/grok-build/plugin.json)。

### 4.6 QMD

插件中心标注支持 QMD 的自有插件共 2 个：

- `@ai-workspace-lab/dsh-a2a-bridge`：跨宿主 A2A 任务委派与结构化交接。
- `@ai-workspace-lab/dsh-chat-import`：多端会话历史导入导出。

```bash
dsh plugin add @ai-workspace-lab/dsh-a2a-bridge
dsh plugin add @ai-workspace-lab/dsh-chat-import
```

## 五、多端客户端下载与系统支持说明

[官方下载中心](https://xworktech.com/download) 提供以下产品的下载入口。页面支持按网络环境切换中国大陆（阿里云 OSS）或全球 / 海外（Cloudflare R2）镜像，选择免商店直接下载或应用商店渠道，并区分稳定版与最新构建，安装包附带 SHA-256 完整性校验。

| 产品 | 下载中心展示内容（2026-12-27） | CLI 快速安装 |
| --- | --- | --- |
| XConnect-APP | 跨平台安全连接客户端，覆盖 macOS、Windows、Linux、Android、iOS；提供 Microsoft Store、Google Play、TestFlight 等商店渠道入口 | `curl -fsSL https://repo.svc.plus/install.sh \| sh -s -- --product xconnect` |
| XConnect-One | 多平台客户端，提供 Linux、macOS、Windows 安装包 | `curl -fsSL https://repo.svc.plus/install.sh \| sh -s -- --product xconnect-one` |
| XWorkmate-APP | 多平台客户端，提供 Linux、Windows 安装包 | `curl -fsSL https://repo.svc.plus/install.sh \| sh -s -- --product xworkmate` |
| Open Platform | 开源解决方案文档离线安装包 | — |
| Agent 插件中心 | 17 个自有插件与 7 个推荐社区 DSH 插件，[独立视图](https://xworktech.com/download?product=plugins) | 见本文第一、二、三节 |

系统支持：

- **支持设备与形态**：macOS、Linux（Debian 13 / Ubuntu 26.04 LTS / Fedora 44）、Windows 10/11、iOS / Android 与 Cloud-Web 多租户版（[`https://xworkmate-cloud.svc.plus/`](https://xworkmate-cloud.svc.plus/)）。

## 相关文档

- [XWorkmate 产品文档总览](/docs/xworkmate/overview/)
- [XWorkmate DeepSeek Harness 发行版架构总览与文档索引](/docs/xworkmate/xworkmate-dsh-distro-readme/)
- [XWorkmate DSH 发行版：双形态插件矩阵、LiteLLM 资源中心与 GitHub 仓库索引](/docs/xworkmate/xworkmate-dsh-distro-02-plugin-ecosystem-and-mirror-matrix/)
- [多 Agent 跨语言协同与 A2A 服务网格总览](/docs/xworkmate/xworkmate-a2a-agent-mesh-readme/)
- [可组合 SRE / OPS 闭环插件总览](/docs/xworkmate/xworkmate-sre-agent-loop-readme/)
