---
title: Vision and Long-Term Boundaries of the Four Organizations
description: The core division of labor can be summarized as Lab discovers building blocks → XConnect standardizes connectivity blocks → Infra runs blocks → Services composes them into products.
entity: xworkmate
doc_type: architecture
lang: en
slug: ai-workspace-architecture-vision/01-vision-and-org-boundaries
status: published
date: 2026-10-06
author: shenlan
category: design
tags:
- ai-workspace
- architecture
- vision
- roadmap
weight: 1
series: ai-workspace-architecture-vision
---

# Vision and Long-Term Boundaries of the Four Organizations

> This is Part 1 of 5 in the *AI Workspace Top-Level Architecture and Long-Term Project Design* series. See the series guide and table of contents [here](README.md).

## 1. Vision

**AI Workspace** is a **Composable AI Workspace Platform** built for **Humans & AI Agents**: freely compose **AI, Tools, Data, Connectors, Desktop, Runtime, and Compute** like Lego bricks to assemble ready-to-use workspaces for individuals, developers, or agents in the right environment.

```mermaid
flowchart LR
    H[Humans] --> C[Compose Workspace]
    A[AI Agents] --> C
    C --> W[AI Workspace]
    W --> AI[AI]
    W --> T[Tools]
    W --> D[Data]
    W --> X[Connectors]
    W --> DE[Desktop]
    W --> R[Runtime]
    W --> CO[Compute]
```

### Mission

- Lower the barrier to obtaining a reliable AI working environment.
- Isolate changes across products, connectivity, and infrastructure via stable declarative Contracts.
- Allow the same Workspace intent to run across Cloud, Local, and Edge environments.
- Simultaneously serve individuals, developers, and AI Agents with progressively higher automation.

### Design Principles

1. **Composable**: Capabilities are delivered as composable Modules rather than locked into a monolithic product.
2. **Declarative**: Describe *what is needed*, not *how to install it*.
3. **Portable**: Decouple Workspace from execution location to support Run Anywhere.
4. **Contract-first**: Define capabilities, protocols, permissions, and lifecycles before choosing implementations.
5. **Human and Agent friendly**: GUI, CLI, and API are equally first-class consumption surfaces.
6. **Secure by default**: Identity, permissions, credentials, auditing, and isolation are foundational capabilities.
7. **Observable and reversible**: Changes are traceable, evaluable, and reversible.
8. **Small core, extensible edges**: Keep the core stable while innovation and integrations evolve at the edges.

## 2. Long-Term Boundaries of the Four Organizations

```mermaid
flowchart TB
    AW[AI Workspace Platform]
    L["ai-workspace-lab\nExplore / Innovation & Incubation Plane"]
    S["ai-workspace-services\nCompose / Product & Control Plane"]
    X["ai-workspace-xconnect\nConnect / Integration & Connectivity Plane"]
    I["ai-workspace-infra\nRun / Infrastructure & Delivery Plane"]
    AW --> L
    AW --> S
    AW --> X
    AW --> I
    L -->|Candidate capabilities & standards| X
    L -->|Validated product capabilities| S
    X -->|Consumable connectivity Contracts| S
    S -->|Workspace intent| I
```

| Organization | Verb | Should Do | Should Not Do |
|---|---|---|---|
| `ai-workspace-lab` | **Explore** | Tech radar, research, forks, PoCs, evaluation, standardization, incubation | Must not become a production dependency or promise long-term stable operations |
| `ai-workspace-services` | **Compose** | User products, control plane, Workspace management, Auth, Billing, Onboarding, API, SEO | Must not manage hosts directly or hardcode any connector or cloud vendor into the product core |
| `ai-workspace-xconnect` | **Connect** | AI/Tool/Data/Service Connectors, protocols, Contracts, Adapters, Gateways | Must not own complete product experiences or underlying host lifecycles |
| `ai-workspace-infra` | **Run** | Cloud/Local/Edge execution, delivery, networking, compute, storage, observability | Must not understand Billing, user growth, or product business semantics |

The core division of labor can be summarized as: **Lab discovers building blocks → XConnect standardizes connectivity blocks → Infra runs blocks → Services composes them into products**.

### 2.1 `ai-desktop-lab`: Desktop Experience / Reference Implementation

`ai-desktop-lab` is a Desktop Experience organization collaborating with the four core organizations. It serves as an **experimentation and incubation space for desktop interactions, desktop components, and reference implementations**, rather than a fifth Control Plane. Its public projects include:

- [XLaunch](https://github.com/ai-desktop-lab/XLaunch): AI Launcher / application launch experience across macOS and Linux Desktop.
- [XDock](https://github.com/ai-desktop-lab/XDock): Classic desktop dock experience.
- [xworkmate-remote-desktop](https://github.com/ai-desktop-lab/xworkmate-remote-desktop): Remote Desktop client direction.
- [isobuilder](https://github.com/ai-desktop-lab/isobuilder): Desktop/system image building direction.

Its relationship with the four organizations is as follows:

| Collaborator | `ai-desktop-lab` Provides | `ai-desktop-lab` Does Not Own |
|---|---|---|
| `ai-workspace-lab` | Desktop PoCs, interaction experiments, reference implementations | Direct production stability commitments |
| `ai-workspace-services` | GUI reference experiences, desktop product assets, capability feedback | Auth, Billing, or the Workspace Control Plane |
| `ai-workspace-xconnect` | Desktop-side Connector / Agent / Tool integration requirements | Platform-wide connectivity protocols or Provider Adapters |
| `ai-workspace-infra` | Desktop Image, Remote Desktop, display, and node baseline requirements | The complete Cloud/Local/Edge delivery plane |

Accordingly, outputs from `ai-desktop-lab` enter the four core organizations along the **Discover → Research → PoC → Evaluate → Standardize → Promote** lifecycle: Desktop Modules enter Profiles, interaction capabilities enter Services, connectivity needs enter XConnect, and image/runtime baselines enter Infra. It is a specialized incubation and reference-implementation org for the Desktop domain, not a replacement for the four core organizations.

```mermaid
flowchart LR
    DL["ai-desktop-lab\nDesktop Experience / Reference Implementation"]
    L["ai-workspace-lab\nExplore"]
    S["ai-workspace-services\nCompose"]
    X["ai-workspace-xconnect\nConnect"]
    I["ai-workspace-infra\nRun"]
    DL -->|Desktop PoC / Research| L
    DL -->|GUI / Product feedback| S
    DL -->|Tool / Agent integration needs| X
    DL -->|Image / Remote Desktop baseline| I
```

---

Next: [Overall Architecture and the Declarative Workspace Specification Contract](02-architecture-and-workspace-spec.md) · [Back to Series Index](README.md)
