---
title: XWorkmate 产品文档总览：DeepSeek Harness 发行版、A2A Mesh 与 AI Workspace 架构
description: XWorkmate 核心产品文档入口，涵盖 DeepSeek Harness 发行版、A2A Agent Mesh、SRE Agent 闭环以及 AI Workspace 顶层架构设计。
entity: xworkmate
doc_type: guide
lang: zh
slug: overview
status: published
updated: 2026-12-27
---

# XWorkmate 产品文档总览

XWorkmate 是 XWorkTech 推出的 DeepSeek Harness（DSH）AI 工作空间产品，面向个人开发者与工程团队提供多智能体协同、技能编排与工程闭环能力。

## 核心文档模块

- **AI Workspace 顶层架构**（`architecture/`）：愿景、四组织边界、Workspace Specification 声明式契约、两级 Lego 模型与三阶段演进。
- **DeepSeek Harness 发行版**（`dsh-distro/`）：发行版架构总览、安装配置、插件与场景实践。
- **A2A Agent Mesh**（`a2a-agent-mesh/`）：跨智能体通信协议、发现与协作编排。
- **SRE Agent Loop**（`sre-agent-loop/`）：可组合插件架构、Vault KV 集成与自动化运维闭环。
- **Agent 插件中心**：[下载中心与 Agent 插件中心指南](/docs/xworkmate/agent-plugin-center/)：介绍 [官方下载中心](https://xworktech.com/download) 与 [Agent 插件中心独立视图](https://xworktech.com/download?product=plugins)，覆盖 17 个自有 `@ai-workspace-lab/*` 插件与 7 个推荐社区 DSH 插件，以及 DSH、XWorkmate、AGY、Codex、GPT Actions、Grok Build、QMD 多宿主一键安装。
