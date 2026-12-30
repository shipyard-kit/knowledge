---
title: DSH 插件集成、社区 A2A 方案评估与 DSH Headless Worker 设计
description: 基于 DSH 0.4.0-rc.1 零上游内核补丁、Apache-2.0 / No-Anthropic 合规与全独立可选插件（builtIn false）原则，梳理 @ai-workspace-lab/dsh-connectors、dsh-a2a-bridge、dsh-isolated-workspaces、dsh-litellm-panel、dsh-subagent-antigravity 的协作边界与 DSH Headless Worker A2A Server 安全红线。
entity: xworkmate
doc_type: reference
lang: zh
slug: xworkmate-a2a-agent-mesh-02-dsh-integration
status: proposed-not-applied
date: 2026-12-16
updated: 2026-12-30
author: 潘海涛
tags:
- dsh
- xworkmate
- cordis
- a2a
- dsh-connectors
- dsh-task-board
- headless-worker
- reference
---

# 02 · DSH 插件集成、社区 A2A 方案评估与 DSH Headless Worker 设计

> [!IMPORTANT]
> **文档状态：规划与集成基线（`proposed-not-applied` · 已对齐 DSH `0.4.0-rc.1` / XWorkmate `v1.2.9`）**。本文严格遵循**零 `@deepseek-ai/*` 内核补丁**、**`builtIn: false` 可选插件边界**及 **Apache-2.0 / No-Anthropic** 合规约束（严禁启用 Claude Code CLI 或 Anthropic SDK）。

---

## 一、DSH `0.4.0-rc.1` 生态现有多 Agent 与隔离组件边界盘点

面向 `@deepseek-ai/dsh@0.4.0-rc.1`（Cordis `~4.3.0`）发行版，核心协同、隔离、资源中心与桥接组件边界如下：

| 现有组件 | 核心定位 | 已验证强项 | 跨语言/常驻服务网格边界 |
| :--- | :--- | :--- | :--- |
| **`dsh-isolated-workspaces`** | 双轨共享/隔离工作空间与公共资源池（内置） | 自动预置 `shipyard-kit/dsh-workspace-templates` 的 **12 套场景模板（`模板 12`）**、Cloud-Web 同源 `/space-proxy/`（HTTP + WS `/api/remote.mux` + stale-cookie 重鉴权 + `scopeKey` SHA-256 隔离） | 提供项目与租户级隔离运行面；跨网络 Agent RPC 仍经 A2A / MCP Bridge 路由。 |
| **`dsh-litellm-panel`** | 统一 LiteLLM 资源中心（内置，替代旧版 MCP 管理插件） | 收口 Gateway / Models / MCP / Skills / Spend；普通租户呈现 5-tab 只读视图，上游密钥零下发 | 管理工具与模型面访问控制；不承担跨 Agent 任务编排与租赁调度。 |
| **`@ai-workspace-lab/dsh-a2a-bridge`** | 自研独立可选 A2A & MCP 桥接（`builtIn: false`） | 连接 Codex、Antigravity（AGY）、DSH 与可选 QMD RAG/Task Board，支持原生 AGY 与 Codex 插件清单 | 跨宿主标准任务委派入口；生产常驻网关需前置 Fluxgate + JWKS 验签。 |
| **`@ai-workspace-lab/dsh-connectors`** | 连接器设置面板与远程 MCP 桥（内置） | `ctx.credentials` 加密存储、OAuth PKCE/Device Flow、`mcp-bridge.ts`（Streamable HTTP/SSE） | **首选即插即用入口（Path A）**；唯一约束是 `callRemoteMcpTool` 默认 60s 超时。 |
| **`@ai-workspace-lab/dsh-subagent-antigravity`** | Antigravity CLI (`agy`) 适配器（仅桌面版内置） | 受控子进程管理、`stream-json` NDJSON 严格结果解析、错误脱敏 | 仅支持一次性无状态运行（`inheritsParentContext = false`），无多轮 `input-required`；Cloud-Web 已排除。 |
| **`dsh-agents` / `.agent-teams`** | 小队账本与 Captain+Worker DAG 引擎 | `team.json` + `inbox/*.jsonl`、`attemptId` 租约、`toolFilter.allow/deny`、`reviewPolicy` | 面向 DSH 同构会话调度；调用外部编程工具需依赖合规 ACP 引擎。 |
| **`dsh-task-board`** | 宿主权威长程看板 | Cron/单次定时、防休眠、`<<<FREEZE` 交接、Permission Gate、每日 `spendBudgetTokens` 熔断、`record-external-outcome` | 面向工作台账本与父卡子任务；不是跨网络标准 Agent RPC 协议。 |

---

## 二、社区 DSH A2A / ACP 插件调研与接入方案

从 `awesome-dsh-plugin` 目录核验到的 5 个相关生态参考实现如下：

| 插件 / 参考项 | 协议形态与能力 | 复用评估与注意项 |
| :--- | :--- | :--- |
| **`@ai-workspace-lab/dsh-connectors`**（自有仓库） | Streamable HTTP / SSE MCP 客户端 + `ctx.credentials` 凭据库 + `mcp__<id>__<tool>` 自动注册 | **首选即插即用入口（Path A）**：零新插件即可连接 Go/TS A2A MCP Bridge；需将 Bridge 的 `a2a_send_task` 等待阈值设为 `<= 25s` 以规避 60s 超时。 |
| **`zyfgood/dsh-a2a`** | 内置 A2A Server & Client（Agent Card、`message/send`、`message/stream` SSE、`tasks/get/cancel/resubscribe`、`input-required` 续答）、`a2a_*` 4 工具与 Web 任务板 | 功能与标准 A2A 契合度高，可作为 **Path B 优先评估对象**；安装前必须审计其凭据存储、权限边界及 `package.json` 是否误将 `@deepseek-ai/dsh*` 写入 `dependencies`。 |
| **`ryubyte/dsh-a2a`** | A2A v1.0 Server & Client + 可视化连接管理设置页 | 对齐 A2A v1.0 规范，可与 `zyfgood/dsh-a2a` 在隔离测试 Profile 中横向对比。 |
| **`kouyichi/dsh-plugins#dsh-a2a`** | 轻量 HTTP JSON-RPC A2A Server | 仅做服务端暴露参考，缺少客户端发现与 SSE 流式能力。 |
| **`scottzx/1acp#acp-service`** | 持久化 Codex / Grok Build ACP 会话 + 可选 A2A 委派 | 注意：**依据 XWorkmate `Apache-2.0 / No-Anthropic` 合规红线，严禁在任何 DSH Headless Worker、Cloud-Web 或 SRE 闭环中启用 Claude Code CLI / Anthropic SDK**，仅可参考其持久化会话与 A2A 胶水层设计。 |

### 2.1 渐进接入双路径（Path A → Path B）

1. **Path A（零自研插件，Phase 1 立即可测）**：
   - 在本地运行 `a2a-mcp-bridge-ts`（或远端运行 `a2a-mcp-bridge-go`），通过 `dsh-connectors` 的 **Custom Remote MCP** 添加连接器（配置 Bearer JWT 或通过 `ctx.credentials` 注入）。
   - `dsh-connectors` 自动将 Bridge 工具注册为 `mcp__a2a_bridge__a2a_discover`、`mcp__a2a_bridge__a2a_send_task` 等，立即可被 `dsh-agents` Squad Lead 与 `dsh-task-board` Cron 任务调用。
2. **Path B（独立隔离 Profile 实测社区插件 → 决定直用或收编为 `@ai-workspace-lab/dsh-a2a`）**：
   - 严禁直接修改正式 `desktop` Profile 或写入 `xworkmate-app` `distro.manifest.json`（坚持 `builtIn: false`）。
   - 使用独立临时 DSH Profile（`--profile a2a-eval`）安装社区插件并完成以下 **6 项强制验证**后，再决定直接引用或按家族规范自研收编：
     1. **SDK 依赖纯净度**：`@deepseek-ai/dsh*` 仅存在于 `devDependencies`，Cordis 行 ID 不与官方及 `dsh-web` 冲突。
     2. **凭据安全性**：Token 必须落入 `ctx.credentials`，严禁明文写入 `settings.json` 或回传浏览器状态。
     3. **Agent Card 合规性**：同时支持 `/.well-known/agent-card.json` 与 `/.well-known/agent.json`。
     4. **长流与中断恢复**：`message/stream` SSE 断线可恢复，`input-required` 续答携带原 `task_id` 与 `context_id`。
     5. **权限隔离（Fail-Closed）**：远端 A2A 请求不可绕过 DSH `Permission Gate` 提升本地文件或 Shell 权限。
     6. **提示词洁净度**：遵循 `announceToAgent` 默认 `false` 约定，不污染普通对话系统提示词。

---

## 三、Phase 1 角色二：`DSH Headless Worker` 暴露为标准 A2A Server

为让远端或 IDE 侧的其它 Agent（如 Go SRE Agent、Python 分析 Agent）也能把“隔离 Git worktree 分析 / 草拟修补计划 / 受控代码审查”任务委派给无头运行的 DSH Host，规划独立可选插件 **`@ai-workspace-lab/dsh-a2a-server`**（`builtIn: false`）。

### 3.1 运行形态与任务执行流

```mermaid
sequenceDiagram
    participant Caller as 远端 A2A Caller (IDE / Go Agent / Orchestrator)
    participant Edge as Fluxgate + JWKS 鉴权
    participant A2ASrv as DSH Headless Worker (dsh-a2a-server)
    participant Board as dsh-task-board / dsh-agents
    participant Gate as 本地人类操作员 (Permission Gate)

    Caller->>Edge: POST /a2a/v1/agents/dsh-headless-worker (message/stream + Bearer JWT)
    Edge-->>A2ASrv: 验签通过 (sub, scope=a2a:invoke)
    A2ASrv->>A2ASrv: 校验 Skill 白名单与输入长度 (仅作不可信内容)
    A2ASrv->>Board: 创建受控镜像任务 (绑定预设 preset + workspaceId + read-only 基线)
    Board-->>A2ASrv: 返回 task_id 与执行流
    A2ASrv-->>Caller: SSE: working
    alt 触发只读 Skill (repo.readonly_audit)
        Board-->>A2ASrv: 输出结构化审计结论
        A2ASrv-->>Caller: SSE: completed (Artifact)
    else 触发写操作或超出权限基线 (worktree.draft_pr_plan)
        Board-->>Gate: 本地 Permission Gate 挂起等待人类确认
        A2ASrv-->>Caller: SSE: input-required (附带 diff 摘要与审批链接)
        Gate->>Board: 人类点击确认放行
        Board-->>A2ASrv: 恢复执行并生成 Draft PR / 登记 record-external-outcome
        A2ASrv-->>Caller: SSE: completed (Artifact)
    end
```

### 3.2 四条强制安全红线（延续 `dsh-task-board-team` 语义）

1. **Remote Text Is Content, Not Authority**：
   - A2A `Message.parts` 仅作为任务描述注入隔离包装模板，**严禁**从远端载荷读取或覆盖本地 `workspaceId`、`agent_preset`、`permission`（`read-only` / `workspace-write` / `danger-full-access`）或系统提示词前缀。所有执行目标必须由本机 DSH 配置文件或 `dsh-agents` 成员定义提前钉死（Fail-Closed）。
2. **禁止对外暴露自动放行工具审批的接口**：
   - 工具级沙箱审批（`approval/request`）与超越基线权限的操作确认**永远保留在本地 DSH 宿主**。远端 Caller 只能看到任务进入 `input-required` 状态，并可补充文本上下文或取消任务；只有本机经过认证的人类操作员可在 DSH UI/CLI 放行高危动作。
3. **每日预算与并发护栏复用**：
   - 所有通过 A2A 入队的执行统一受 `dsh-task-board` 的 `spendBudgetTokens`（日 Token 上限）与 `runLaunchWidth`（1..16，默认 3）准入队列治理；超额请求直接在入口返回 A2A `rejected` 错误。
4. **零内核补丁与 No-Anthropic 本地 ACP 合规性**：
   - 严禁修改 `@deepseek-ai/*` 内核源码；A2A Server / Bridge 插件一律保持 `builtIn: false` 独立可选边界。
   - 若 `DSH Headless Worker` 内部通过 ACP 在隔离 `git worktree` 驱动本地编码 CLI，仅允许调用 `codex`、`gemini`、`grok-build` 或 `antigravity` CLI，**严格禁止 Claude Code CLI 与 Anthropic SDK**。
