---
title: XWorkmate DeepSeek Harness 发行版架构总览与文档索引
description: 系统梳理 XWorkmate v1.2.9 基于 DeepSeek Harness (dsh@0.4.0-rc.1) 的双形态发行版架构（本地桌面版 28 个内置默认插件 / Cloud-Web 多租户版 20 个轻量默认插件）、薄壳运行时、dsh-litellm-panel 资源中心、12 套 AgentTeams 场景模板、统一认证与远端服务契约。
entity: xworkmate
doc_type: reference
lang: zh
slug: xworkmate-dsh-distro-readme
status: published
updated: 2026-12-30
author: 潘海涛
tags:
- xworkmate
- deepseek-harness
- frontend
- architecture
- docs
---

# XWorkmate（开箱即用的 DeepSeek Harness 发行版）工程参考与架构总览

> [!NOTE]
> 本目录汇总 **XWorkmate DSH 发行版**（应用版本 `v1.2.9`，内核锁定 `@deepseek-ai/dsh@0.4.0-rc.1`、Cordis `~4.3.0`、Node `v24.20.0`）的架构决策、已验证实现、双形态部署模型、插件治理边界、UI 插槽规范、远端服务契约与构建排障手册。全线遵循 **Apache-2.0 / No-Anthropic** 合规基线，不含任何敏感凭据或本机绝对路径。

---

## 一、产品定位与核心工程原则

`xworkmate-app` 是开箱即用的 **DeepSeek Harness（DSH）发行版**，覆盖 macOS、Windows 10/11、Linux（Debian 13 / Ubuntu 26.04 LTS / Fedora 44）、iOS/Android 客户端协同以及 Cloud-Web 多租户托管形态：

1. **零上游内核补丁（Zero Kernel Patches）**：
   - 上游内核镜像与锁版位于 `@deepseek-ai/dsh@0.4.0-rc.1`（Cordis `~4.3.0`、Node `v24.20.0`）。
   - 所有品牌、布局、登录认证、桥接、多租户隔离、LiteLLM 资源中心与生态扩展均以**标准 DSH 插件 + Cordis Patch 叠加层**交付，严禁修改 `@deepseek-ai/*` 内核源码。
2. **双形态部署矩阵（Local Desktop vs Cloud-Web Multi-Tenant）**：
   - **本地桌面版（`desktop`）**：Flutter 薄壳 + 内嵌 DSH Node 运行时，覆盖 macOS、Windows 10/11、Debian 13 / Ubuntu 26.04 LTS / Fedora 44；内置 **28** 个默认插件（含 `dsh-aistudio-cloud-provider`、`dsh-ollama-cloud-provider`、`dsh-nvidia-cloud-provider`、`dsh-daily-backup`、`dsh-litellm-panel`、`dsh-isolated-workspaces`、`dsh-butler-memory`、`dsh-cloud-handoff` 等），并支持按需安装独立可选插件（如 `dsh-workbench-analytics`）。
   - **Cloud-Web 多租户版（`cloud-web`）**：部署于 [`https://xworkmate-cloud.svc.plus/`](https://xworkmate-cloud.svc.plus/)（零 Docker 轻量 `cloud-web .tar.gz` 产物）；通过 `editions.cloud-web.excludedBundles` 与 `cordis.patch.cloud-web.yml` 精简为 **20** 个轻量默认插件，禁用 `ui-cua`、`cua-runtime` 与宿主文件导入器，严格执行 **No Claude**（排除 `@deepseek-ai/dsh-subagent-claude-code`）。
   - Cloud-Web 安全与体验特性：租户/账号级工作空间隔离、**SSO + RBAC + Vault KV 零落盘凭据注入**、同源 `/space-proxy/` 反向代理（HTTP + WebSocket `/api/remote.mux` + **每实例 stale-cookie 重鉴权与尾斜杠归一化** + **`scopeKey` SHA-256 隔离**），以及仅在 Cloud-Web 生效的移动端自适应界面（`html[data-xw-surface="cloud-web"]`）。
3. **三层插件治理与统一资源中心**：
   - **L1 发行版核心插件（`distroPlugins` · 4）**：`@ai-workspace-lab/dsh-xworkmate-account`、`@ai-workspace-lab/dsh-bridge-connector`、`@ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync`、`@ai-workspace-lab/xworkmate-ui`。
   - **L2 内置默认扩展（`defaultPlugins` · 24）**：覆盖 `dsh-litellm-panel`（统一 Gateway / Models / MCP / Skills / Spend 资源中心，替代已下线的旧版 MCP 管理插件）、`dsh-isolated-workspaces`（双轨共享/隔离工作空间与资源池）、`dsh-daily-backup`、`dsh-butler-memory`、`@ai-workspace-lab/dsh-cloud-handoff`、`@ai-workspace-lab/dsh-connectors`、`@nanmicoder/dsh-agent-teams`、`@linxin666/dsh-client-ui-task-board`、`dsh-mobile-plugin`、`dsh-slack`、`dsh-deja`、`dsh-better-sidebar`、`dshmarket` 等。
   - **L3 可选独立插件（`builtIn: false`）**：如 `@ai-workspace-lab/dsh-gfeature-flags`、`@ai-workspace-lab/dsh-env-sync`、`@ai-workspace-lab/dsh-workbench-analytics`、`@ai-workspace-lab/dsh-a2a-bridge` 与 `@ai-workspace-lab/dsh-subagent-acp`，按需安装与卸载，不污染发行版核心基线。
4. **12 套精选 AgentTeams 场景模板单源化**：
   - 所有模板统一以 [`https://github.com/shipyard-kit/dsh-workspace-templates`](https://github.com/shipyard-kit/dsh-workspace-templates) 为 Single Source of Truth（支持无损 JSON / YAML / MD 导出与导入），自动预置到 `dsh-isolated-workspaces`（`模板 12`），支持从 Bot 团队一键创建隔离工作空间。

---

## 二、总体架构拓扑

```mermaid
flowchart TB
    subgraph Clients["五端用户入口"]
        Desktop["本地桌面版 Flutter 薄壳 (macOS / Windows 10/11 / Linux)"]
        Mobile["移动端伴侣 (iOS / Android · HTTPS 远端接入)"]
        CloudBrowser["Cloud-Web 浏览器 (桌面 / 移动端 html[data-xw-surface='cloud-web'])"]
    end

    subgraph DesktopRT["Local Desktop DSH Runtime (Node 24 + dsh 0.4.0-rc.1)"]
        DCore["28 Built-in Default Plugins + Local CUA / Browser Use / Importers"]
    end

    subgraph CloudRT["Cloud-Web Multi-Tenant Runtime (xworkmate-cloud.svc.plus · Zero-Docker .tar.gz)"]
        Proxy["Same-Origin /space-proxy/ (HTTP + WS /api/remote.mux + Cookie Reauth + scopeKey SHA-256)"]
        CCore["20 Lightweight Built-in Plugins (No-Claude · Enforced Tenant Root)"]
        Proxy --> CCore
    end

    subgraph Remote["*.svc.plus 独立控制面与远端服务"]
        Accounts["accounts.svc.plus (SSO / RBAC / MFA / Profile Sync / XConnect-One)"]
        Vault["HashiCorp Vault KV v2 (零落盘凭据注入)"]
        BridgeSvc["bridge.svc.plus (xworkmate-bridge: /acp/rpc)"]
        DesktopSvc["ai-desktop.svc.plus (xworkmate-remote-desktop)"]
        LiteLLM["LiteLLM Gateway (Virtual Keys · Models / MCP / Skills / Spend)"]
        Templates["shipyard-kit/dsh-workspace-templates (12 Curated Scenarios SSOT)"]
    end

    Desktop --> DCore
    Mobile -->|"HTTPS + Bearer"| Proxy
    CloudBrowser -->|"SSO Cookie / RBAC"| Proxy

    DCore -->|"HTTPS"| Accounts
    DCore -->|"Unified /acp/rpc"| BridgeSvc
    DCore -->|"ds-harness-remote"| DesktopSvc
    CCore -->|"SSO + RBAC"| Accounts
    CCore -. "Zero-disk secret injection" .-> Vault
    DCore --> LiteLLM
    CCore --> LiteLLM
    Templates -. "Auto-seeded 模板 12" .-> DCore
    Templates -. "Auto-seeded 模板 12" .-> CCore
```

---

## 三、文档目录导航

| 章节 | 文件 | 核心内容 |
| :--- | :--- | :--- |
| 01 | [01-architecture-and-thin-shell.md](01-architecture-and-thin-shell.md) | Flutter 薄壳架构、嵌入式 Node/DSH `0.4.0-rc.1` 监督器、`followRedirects = false` 就绪探测、Token 脱敏、`host.mjs` 用户插件持久化与 NativeBridge 安全边界 |
| 02 | [02-plugin-ecosystem-and-mirror-matrix.md](02-plugin-ecosystem-and-mirror-matrix.md) | 桌面版 28 个内置默认插件 / Cloud-Web 20 个轻量默认插件矩阵、`dsh-litellm-panel` 资源中心、`dsh-isolated-workspaces` 模板 12、`shipyard-products/*` 仓库清单与 DSH `0.4.0-rc.1` 插件构建契约 |
| 03 | [03-ui-ux-brand-and-slot-architecture.md](03-ui-ux-brand-and-slot-architecture.md) | XWorkmate 品牌（Worky-Bot SVG + 双主题色板）、DSH `0.4.0-rc.1` 插槽映射、Cloud-Web 专属移动端自适应（`html[data-xw-surface="cloud-web"]`）与 `dsh-better-sidebar` 职责边界 |
| 04 | [04-auth-security-and-remote-services.md](04-auth-security-and-remote-services.md) | `accounts.svc.plus` SSO/RBAC/MFA/Sync 链路、Vault KV 零落盘凭据注入、Fail-Closed 红线、同源 `/space-proxy/` 安全隔离与三大独立远端服务契约 |
| 05 | [05-build-verification-and-troubleshooting.md](05-build-verification-and-troubleshooting.md) | DSH `0.4.0-rc.1` 发行版构建、Cloud-Web `.tar.gz` 打包验收、自动化门禁与避坑实录 |
| 06 | [agent-teams-scenarios/README.md](agent-teams-scenarios/README.md) | **12 套精选 AgentTeams 场景模板**总表、单源仓库 `shipyard-kit/dsh-workspace-templates`（JSON/YAML/MD 无损导入导出）与开源免费优先依赖治理 |
| 07 | [agent-teams-scenarios/growth/web-growth-seo-ads-loop.md](agent-teams-scenarios/growth/web-growth-seo-ads-loop.md) | 第 9 场景白皮书（`growth`）：官网增长、多域 SEO/AEO/GEO、投放合规归因与 GitOps Canary 交付闭环 |
| 08 | [08-litellm-vault-account-unification.md](08-litellm-vault-account-unification.md) | `dsh-litellm-panel` × Vault KV × `dsh-xworkmate-account` 架构诊断、One Account · Run Anywhere 安全方案、3 云供应商内置聚合与阶段 1+2 实施验收记录 |

---

## 四、核心代码仓库索引

| 仓库 | 角色 | 地址 |
| :--- | :--- | :--- |
| `xworkmate-app` | XWorkmate DSH `0.4.0-rc.1` 发行版主仓（Flutter 薄壳 + `dsh-distro/` + Cloud-Web 打包 + `deploy/svc-plus/`） | https://github.com/shipyard-products/xworkmate-app |
| `dsh-workspace-templates` | **12 套 AgentTeams 场景模板单源仓库**（JSON / YAML / MD + `catalog.json` + SHA-256 校验） | https://github.com/shipyard-kit/dsh-workspace-templates |
| `dsh-litellm-panel` | LiteLLM 资源中心插件（Gateway / Models / MCP / Skills / Spend，支持普通租户 5 标签只读视图） | https://github.com/shipyard-products/dsh-litellm-panel |
| `dsh-isolated-workspaces` | 双轨共享/隔离工作空间、公共资源池与 `/space-proxy/` 同源多租户代理 | https://github.com/shipyard-products/dsh-isolated-workspaces |
| `dsh-daily-backup` | 租户级每日 R2 备份与回滚同步插件 | https://github.com/shipyard-products/dsh-daily-backup |
| `dsh-butler-memory` | 租户级命名空间记忆管理插件 | https://github.com/shipyard-products/dsh-butler-memory |
| `dsh-workbench-analytics` | 独立可选工作台效能分析看板插件（`builtIn: false`） | https://github.com/shipyard-products/dsh-workbench-analytics |
| `dsh-a2a-bridge` | 跨 DSH / AGY / Codex 的独立 A2A & MCP 桥接插件 | https://github.com/shipyard-products/dsh-a2a-bridge |
| `xworkmate-bridge` | `bridge.svc.plus` 远端 ACP 桥接控制面 | https://github.com/shipyard-products/xworkmate-bridge |
| `xworkmate-remote-desktop` | `ai-desktop.svc.plus` 远端桌面与 CUA 执行节点 | https://github.com/shipyard-products/xworkmate-remote-desktop |
