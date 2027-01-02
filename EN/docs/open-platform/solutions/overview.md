---
title: products/solution — Product Solutions
description: Reusable Open Platform solutions and runbooks. The website's Solutions Collection page is driven by the portal's open-platform.json; this directory holds the Knowledge source manifest and solution docs.
entity: open-platform
doc_type: solution
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# products/solution — Product Solutions

Reusable Open Platform solutions and runbooks. The website's Solutions Collection page is driven by the portal's `open-platform.json`; **this directory holds the Knowledge source manifest and solution documents**.

## Collection Versions

| Version | Description |
| --- | --- |
| [Solutions Collection v1.1](solutions-collection-v1-1.md) | **Currently recommended**: includes observability data, FinOps/OpenCost, and existing IaC solutions |
| [Solutions Collection v1.0](solutions-collection-v1-0.md) | Baseline: IaC solutions only + four portal navigation groups |

## Solution Directories

| Directory | Contents |
| --- | --- |
| [open-platform/IAC](./open-platform/IAC/) | GCP OIDC Bootstrap, account transition, XConnect + Vault migration |
| [open-platform/observability](./open-platform/observability/) | Observability data, multi-cloud FinOps and OpenCost |

Convention: solutions describe execution paths; whitepapers and plans describe semantics and goals; ledgers capture a specific read-only snapshot. GitOps merged ≠ runtime accepted.
