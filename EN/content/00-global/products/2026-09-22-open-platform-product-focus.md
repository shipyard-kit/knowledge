---
cover: /content/00-global/assets/cover-open-platform-sovereignty.webp
title: 'Product focus: Open Platform keeps control of code, data, and deployment'
description: Open Platform is for developers and platform teams that want to self-host, integrate deeply, or extend the system over time. It emphasizes visible sou…
entity: open-platform
doc_type: blog
lang: en
status: published
date: 2026-09-22 00:00:00+00:00
category: products
tags:
- open-platform
- cloud-neutral
- operations
excerpt: 'The boundary and intended audience for XWork Open Platform: self-hosting, integration, and control.'
categories:
  - Product Updates
---

# Product focus: Open Platform keeps control of code, data, and deployment

Open Platform is for developers and platform teams that want to self-host, integrate deeply, or extend the system over time. It emphasizes visible source, controlled data, reproducible deployment, and clear engineering boundaries between workspace, connectivity, and infrastructure.

## Who it is for

- Teams deploying an AI workspace in their own environment.
- Teams that need to inspect source, data flows, and service boundaries.
- Teams integrating with existing GitOps, networking, and identity systems.

See the [Open Platform product page](https://xworktech.com/products/open-platform) for architecture, source repositories, and release artifacts.

## Delivery & Verification Loop

```mermaid
flowchart LR
  Git["Git Source of Truth"] --> OIDC["OIDC Keyless CI"]
  OIDC --> Infra["IaC & Ansible Provisioning"]
  Infra --> Deploy["GitOps Rollout & Health Gate"]
  Deploy --> Audit["Snapshot & Rollback Readiness"]
```
