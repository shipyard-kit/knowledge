---
title: XWorkmate 产品文档总览：DeepSeek Harness 发行版、双形态部署、A2A Mesh 与 AI Workspace 架构
description: XWorkmate v1.2.9 核心产品文档入口，涵盖基于 DeepSeek Harness 0.4.0-rc.1 的本地桌面版（28 个内置默认插件）与 Cloud-Web 多租户版（20 个轻量默认插件）、dsh-litellm-panel 资源中心、12 套 AgentTeams 场景模板、A2A Agent Mesh 与 AI Workspace 架构。
entity: xworkmate
doc_type: guide
lang: zh
slug: overview
status: published
updated: 2026-12-30
author: 潘海涛
tags:
  - xworkmate
  - deepseek-harness
  - networking
---

# XWorkmate 产品文档总览

XWorkmate（`v1.2.9`）是 XWorkTech 推出的开箱即用 DeepSeek Harness（`@deepseek-ai/dsh@0.4.0-rc.1`）AI 工作空间发行版，遵循 Apache-2.0 与 No-Anthropic 合规约束，提供**本地桌面版**与 **Cloud-Web 多租户版**双形态交付，面向个人开发者与工程团队提供多智能体协同、隔离工作空间、技能编排与工程闭环能力。

## 双形态部署一览

| 形态 | 适用环境与访问入口 | 默认内置插件 | 核心能力与边界 |
| :--- | :--- | :---: | :--- |
| **本地桌面版（Desktop）** | macOS、Windows 10/11、Linux（Debian 13 / Ubuntu 26.04 LTS / Fedora 44） | **28**（含 `dsh-aistudio-cloud-provider`、`dsh-ollama-cloud-provider`、`dsh-nvidia-cloud-provider`、`dsh-daily-backup` 等；另配独立可选插件 `dsh-workbench-analytics`） | Flutter 薄壳 + 内嵌 Node 24 / DSH `0.4.0-rc.1` 运行时，保留本地 CUA、Browser Use、本地 CLI 子代理与会话导入 |
| **Cloud-Web 多租户版** | [`https://xworkmate-cloud.svc.plus/`](https://xworkmate-cloud.svc.plus/)（零 Docker 轻量 `cloud-web .tar.gz`） | **20**（轻量精简基线，严格排除本地 GUI/CUA、宿主导入器与 Claude 子代理） | 租户/账号工作区隔离、SSO + RBAC + Vault KV 零落盘凭据注入、同源 `/space-proxy/`（HTTP + WebSocket `/api/remote.mux` + 每实例 Cookie 重鉴权 + `scopeKey` SHA-256 隔离）、Cloud-Web 专属移动端适配（`html[data-xw-surface="cloud-web"]`） |

## 核心文档模块

- **AI Workspace 顶层架构**（`architecture/`）：愿景、四组织边界、Workspace Specification 声明式契约、两级 Lego 模型与三阶段演进。
- **DeepSeek Harness 发行版**（`dsh-distro/`）：[发行版架构总览](/docs/xworkmate/xworkmate-dsh-distro-readme/)、[插件生态与镜像矩阵](/docs/xworkmate/xworkmate-dsh-distro-02-plugin-ecosystem-and-mirror-matrix/)（含 `dsh-litellm-panel` 与 `dsh-isolated-workspaces`）以及基于 [`shipyard-kit/dsh-workspace-templates`](https://github.com/shipyard-kit/dsh-workspace-templates) 单源维护的 **12 套 AgentTeams 场景模板**。
- **A2A Agent Mesh**（`a2a-agent-mesh/`）：[跨语言协同与 A2A 服务网格总览](/docs/xworkmate/xworkmate-a2a-agent-mesh-readme/) 与 [DSH `0.4.0-rc.1` 插件集成与 Headless Worker 设计](/docs/xworkmate/xworkmate-a2a-agent-mesh-02-dsh-integration/)。
- **SRE Agent Loop**（`sre-agent-loop/`）：[可组合插件架构与闭环总览](/docs/xworkmate/xworkmate-sre-agent-loop-readme/)、Vault KV 凭据集成与 Owl 诊断闭环手册。
- **Agent 插件中心**：[下载中心与 Agent 插件中心指南](/docs/xworkmate/agent-plugin-center/)：介绍 [官方下载中心](https://xworktech.com/download) 与 [Agent 插件中心独立视图](https://xworktech.com/download?product=plugins)，支持 macOS、Linux、Windows、iOS/Android 与 Cloud-Web 五大平台生态与多宿主一键安装。
