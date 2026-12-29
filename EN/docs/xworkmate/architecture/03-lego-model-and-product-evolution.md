---
title: Two-Tier Lego Model, Three Consumption Interfaces, and Three-Stage Product Evolution
description: ai-desktop-lab serves as a reference implementation source for Desktop Modules and Profiles—XLaunch/XDock as desktop interaction Modules, Remote Desktop as a Desktop Access Module, and isobuilder as an Image/Delivery Tooling Module.
entity: xworkmate
doc_type: architecture
lang: en
slug: ai-workspace-architecture-vision/03-lego-model-and-product-evolution
status: published
date: 2026-10-06
author: shenlan
category: design
tags:
- ai-workspace
- architecture
- vision
- roadmap
weight: 3
series: ai-workspace-architecture-vision
---

# Two-Tier Lego Model, Three Consumption Interfaces, and Three-Stage Product Evolution

> This is Part 3 of 5 in the *AI Workspace Top-Level Architecture and Long-Term Project Design* series. See the series guide and table of contents [here](README.md).

## 5. Two-Tier Lego Model: Module and Profile

### Module

A **Module** is the smallest reusable capability unit—for example, an AI Provider, MCP Connector, CLI tool, desktop environment, Runtime, Storage backend, or Security Policy. A Module should declare capability description, version, dependencies, input configuration, permission requirements, compatibility, health checks, and upgrade/rollback semantics.

### Profile

A **Profile** is a validated combination of Modules offering safe defaults for a clearly defined scenario. A Profile is not a locked bundle; users remain free to replace or extend Modules inside it.

| Reference Profile | Target Scenario | Typical Composition |
|---|---|---|
| **CLI Only** | Automation, low resources, remote development | CLI tools + Runtime + API/SSH + Storage |
| **Tiny Desktop** | Lightweight interaction, constrained hardware | IceWM + Terminal + Browser/CLI + Runtime |
| **Standard Desktop** | Daily development and multi-tool collaboration | XFCE + Terminal + Browser + Editors + Runtime |

`ai-desktop-lab` serves as a reference implementation source for Desktop Modules and Profiles: XLaunch/XDock belong to desktop interaction Modules, Remote Desktop belongs to the Desktop Access Module, and isobuilder belongs to the Image/Delivery Tooling Module. Promotion into a production Profile still requires Lab evaluation, Services UX acceptance, and Infra compatibility verification.

```mermaid
flowchart TB
    P[Profile]
    P --> M1[AI Module]
    P --> M2[Tool Module]
    P --> M3[Runtime Module]
    P --> M4[Desktop Module]
    P --> M5[Security Module]
    M1 & M2 & M3 & M4 & M5 --> SPEC[Workspace Specification]
```

## 6. Three Consumption Interfaces and User Principals

| Interface | Primary Principal | Core Value |
|---|---|---|
| **GUI** | Human | Browse, select, configure, observe, and manage Workspaces |
| **CLI** | Developer / Power User | Quickly create, connect, diagnose, script, and develop locally |
| **API** | AI Agent / Automation / Developer | Declare intent, request capabilities, execute changes, and read status |

All three must share the same Domain Model and Contract so that GUI, CLI, and API never diverge into three inconsistent products.

## 7. Three-Stage Product Evolution

1. **AI Workspace for Me**: First solve personal reliability, everyday AI tooling, connector management, cost visibility, and portability.
2. **AI Workspace for Developers**: Provide reproducible Profiles, Workspace Specifications, CLI/API tooling, team collaboration, and extension mechanisms.
3. **AI Workspace for Agents**: Enable agents to discover capabilities, plan compositions, request permissions, provision Workspaces, run tasks, and optimize continuously.

```mermaid
flowchart LR
    M["For Me\nPersonal Workspace"] --> D["For Developers\nComposable & Reproducible"]
    D --> A["For Agents\nDiscover, Compose, Run, Govern"]
```

---

Previous: [Overall Architecture and the Declarative Workspace Specification Contract](02-architecture-and-workspace-spec.md) · Next: [Services Layer, Lab Lifecycle, XConnect, and Infra](04-services-lab-xconnect-infra.md) · [Back to Series Index](README.md)
