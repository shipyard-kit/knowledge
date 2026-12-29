---
title: Overall Architecture and the Declarative Workspace Specification Contract
description: The four verbs here represent a flow of responsibilities rather than a mandatory linear deployment sequence. Production Workspaces are typically composed by Services orchestrating XConnect capabilities and asking Infra to run them in the target environment.
entity: xworkmate
doc_type: architecture
lang: en
slug: ai-workspace-architecture-vision/02-architecture-and-workspace-spec
status: published
date: 2026-10-06
author: shenlan
category: design
tags:
- ai-workspace
- architecture
- vision
- roadmap
weight: 2
series: ai-workspace-architecture-vision
---

# Overall Architecture and the Declarative Workspace Specification Contract

> This is Part 2 of 5 in the *AI Workspace Top-Level Architecture and Long-Term Project Design* series. See the series guide and table of contents [here](README.md).

## 3. Overall Architecture: Explore → Compose → Connect → Run

The four verbs here represent a flow of responsibilities rather than a mandatory linear deployment sequence. Production Workspaces are typically composed by Services orchestrating XConnect capabilities and asking Infra to run them in the target environment.

```mermaid
flowchart LR
    DISC[Discover] --> RES[Research] --> POC[PoC] --> EVA[Evaluate]
    EVA --> STD[Standardize]
    STD --> PROM[Promote]
    PROM --> MOD[Module Catalog]
    MOD --> COMP[Services Compose]
    COMP --> CON[XConnect Connectors]
    CON --> RUN[Infra Run]
    RUN --> WS[Ready Workspace]
    WS --> OBS[Usage / Observability]
    OBS --> EVA
```

## 4. Workspace Specification: Core Declarative Contract

**Workspace Specification** is the long-term Contract describing the desired state of a Workspace. It expresses identity, capabilities, constraints, permissions, and runtime preferences without exposing installation scripts, cloud vendor APIs, or concrete shell commands.

```yaml
workspace:
  identity: ...
  profile: ...
  compute: ...
  runtime: ...
  ai: ...
  connectors: ...
  tools: ...
  desktop: ...
  storage: ...
  security: ...
  observability: ...
```

Conceptual field model:

| Domain | Intent to Express |
|---|---|
| Identity | owner, workspace identity, members, and principal relationships |
| Profile | selection of a validated default composition |
| Compute | CPU/GPU, memory, architecture, elasticity, and budget constraints |
| Runtime | execution semantics such as container, VM, Sandbox, or Agent runtime |
| AI | Provider, model, capability, routing, fallback, and quotas |
| Connectors | connection targets, auth methods, permission scopes, and health status |
| Tools | CLI, SDK, Browser, MCP tools, and built-in tools |
| Desktop | headless, IceWM, XFCE, or future desktop environments |
| Storage | ephemeral/persistent, object/file/database, backup and retention policies |
| Security | Secrets, networking, isolation, policies, auditing, and trust boundaries |
| Observability | logs, metrics, tracing, cost, events, and alerts |

Long-term requirements for the Contract: versioned, validatable, extensible, explainable, and auditable, supporting mapping from "desired state" to actual state across different Providers and Runtimes.

---

Previous: [Vision and Long-Term Boundaries of the Four Organizations](01-vision-and-org-boundaries.md) · Next: [Two-Tier Lego Model, Three Consumption Interfaces, and Three-Stage Product Evolution](03-lego-model-and-product-evolution.md) · [Back to Series Index](README.md)
