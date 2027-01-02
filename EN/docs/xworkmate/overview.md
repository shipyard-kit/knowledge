---
title: "XWorkmate Product Documentation Overview: DeepSeek Harness Distribution, Dual Editions, A2A Mesh, and AI Workspace Architecture"
description: Entry point to XWorkmate v1.2.9 product documentation covering the DeepSeek Harness 0.4.0-rc.1 distribution, Local Desktop (28 built-in plugins) and Cloud-Web Multi-Tenant (20 lightweight built-in plugins) editions, dsh-litellm-panel Resource Center, 12 AgentTeams scenario templates, A2A Agent Mesh, and AI Workspace architecture.
entity: xworkmate
doc_type: guide
lang: en
slug: overview
status: published
updated: 2026-12-30
author: Haitao Pan / XWork Technologies LLC
tags:
  - xworkmate
  - deepseek-harness
  - networking
---

# XWorkmate Product Documentation Overview

XWorkmate (`v1.2.9`) is XWorkTech's out-of-the-box DeepSeek Harness (`@deepseek-ai/dsh@0.4.0-rc.1`) AI workspace distribution, built under Apache-2.0 and No-Anthropic compliance. It ships in **two deployment editions** — **Local Desktop** and **Cloud-Web Multi-Tenant** — delivering multi-agent collaboration, isolated workspaces, skill orchestration, and closed-loop engineering workflows.

## Dual Deployment Editions

| Edition | Target Platforms / Entry | Default Built-In Plugins | Key Capabilities & Boundaries |
| :--- | :--- | :---: | :--- |
| **Local Desktop** | macOS, Windows 10/11, Linux (Debian 13 / Ubuntu 26.04 LTS / Fedora 44) | **28** (incl. `dsh-aistudio-cloud-provider`, `dsh-ollama-cloud-provider`, `dsh-nvidia-cloud-provider`, `dsh-daily-backup`; plus optional standalone `dsh-workbench-analytics`) | Flutter thin shell + embedded Node 24 / DSH `0.4.0-rc.1` runtime preserving local CUA, Browser Use, local CLI subagents, and chat import |
| **Cloud-Web Multi-Tenant** | [`https://xworkmate-cloud.svc.plus/`](https://xworkmate-cloud.svc.plus/) (lightweight zero-Docker `cloud-web .tar.gz`) | **20** (lean baseline; strictly excludes local GUI/CUA, host dotfile importers, and Claude subagent) | Tenant/account workspace isolation, SSO + RBAC + Vault KV zero-disk-secret injection, same-origin `/space-proxy/` (HTTP + WebSocket `/api/remote.mux` + per-instance cookie reauth + `scopeKey` SHA-256 isolation), and Cloud-Web-only mobile UI/UX (`html[data-xw-surface="cloud-web"]`) |

## Core Documentation Modules

- **AI Workspace Top-Level Architecture** (`architecture/`): Vision, four-organization boundaries, declarative Workspace Specification contract, two-tier Lego model, and three-stage evolution.
- **DeepSeek Harness Distribution** (`dsh-distro/`): [Distribution Architecture Overview](/docs/en/xworkmate/xworkmate-dsh-distro-readme/), [Plugin Ecosystem & Mirror Matrix](/docs/en/xworkmate/xworkmate-dsh-distro-02-plugin-ecosystem-and-mirror-matrix/) (including `dsh-litellm-panel` and `dsh-isolated-workspaces`), and **12 curated AgentTeams scenario templates** backed by [`shipyard-kit/dsh-workspace-templates`](https://github.com/shipyard-kit/dsh-workspace-templates).
- **A2A Agent Mesh** (`a2a-agent-mesh/`): [Cross-Language Collaboration & A2A Service Mesh Overview](/docs/en/xworkmate/xworkmate-a2a-agent-mesh-readme/) and [DSH `0.4.0-rc.1` Plugin Integration & Headless Worker Design](/docs/en/xworkmate/xworkmate-a2a-agent-mesh-02-dsh-integration/).
- **SRE Agent Loop** (`sre-agent-loop/`): [Composable Plugin Architecture & Loop Overview](/docs/en/xworkmate/xworkmate-sre-agent-loop-readme/), Vault KV credential integration, and Owl diagnostic closed-loop guides.
- **Agent Plugin Center**: [Download Center & Agent Plugin Center Guide](/docs/en/xworkmate/agent-plugin-center/) — introduces the [Official Download Center](https://xworktech.com/download) and the [standalone Agent Plugin Center view](https://xworktech.com/download?product=plugins) across macOS, Linux, Windows, iOS/Android, and Cloud-Web with one-click multi-host installation.
