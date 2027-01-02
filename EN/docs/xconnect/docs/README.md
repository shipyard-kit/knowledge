---
title: XConnect Project Documentation Consolidated Index (Architecture / Plans / Requirements / Incidents / Runbooks)
description: 'XConnect Project Documentation Consolidated Index (Architecture / Plans / Requirements / Incidents / Runbooks)'
entity: xconnect
doc_type: reference
lang: en
status: published
date: 2026-12-23
category: reference
tags:
- xconnect
- docs
- operations
---


[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](../../../LICENSE)
[![Addendum: NO CLAUDE (MITNC-1.0)](https://img.shields.io/badge/Addendum-NO%20CLAUDE%20(MITNC--1.0)-red.svg)](../../../LICENSE-MITNC-1.0)

> This directory is consolidated from `shipyard-products/xconnect-docs` (combining the `feature/user-quickstart-wizard-runbook`, `main`, and `docs/xconnect-adaptive-mesh-20261003` branches with no missing documents). For end-user client installation and DNS repair guides, see [xconnect-guides/](../guides/README.md); for XConnect Zero control/data plane whitepapers, see [xconnect-zero-control-data-plane/](../../xconnect-zero/README.md).

## Architecture Design (`architecture/`)

- [XConnect Distributed One and Multi-Region Gateway Adaptive Network Architecture Design](architecture/xconnect-adaptive-mesh-relay-design.md) (from branch `docs/xconnect-adaptive-mesh-20261003`)

## Product Plans & Tasks (`plans/` · `tasks/`)

- [XConnect One: Productization Plan for One-Command Gateway Connection](plans/2026-09-09-xconnect-one-connect-gateway.md)
- [XConnect Adaptive Mesh and Multi-Region VLESS Relay Implementation Plan](tasks/xconnect-adaptive-mesh/implementation-plan.md) (from branch `docs/xconnect-adaptive-mesh-20261003`)

## Requirements (`requirements/`)

- [Next-Version Account Suspension and Proxy UUID Management Requirements](requirements/2026-07-05-account-suspension-and-proxy-uuid.md)

## Runbooks (`runbooks/`)

- [Wizard-Based Acceleration Node and Client Setup Guide for End Users](runbooks/2026-08-14-quick-start-wizard-for-users.md)
- [XConnect Zero Cloud: Self-Hosted Gateway / One Onboarding TL;DR](runbooks/2026-09-09-xconnect-zero-cloud-tldr.md)
- [XConnect / Proxy-Server Deployment Routes Overview](runbooks/2026-10-03-xconnect-deployment-routes.md)
- [XConnect GitOps + Flagger Canary Promotion Core API Checkpoints Whitepaper](runbooks/2026-12-24-xconnect-gitops-flagger-canary-api-checkpoints.md)
- [Flux / Flagger Canary External Elastic Offloading Whitepaper (Cloud Run + 15–60 min TTL Auto-Cleanup)](runbooks/2026-12-25-flux-canary-cloudrun-offloading.md)
- [Mode A Cloud Run Ephemeral Canary & 1-Hour Hard-Ceiling Cleanup Spec](runbooks/2027-01-02-mode-a-cloudrun-canary-1h-cleanup.md)

## Incidents & Historical Snapshots (`incidents/`)

- [svc-plus-20260705-repair-snapshot Environment Notes](incidents/2026-07-05-svc-plus-repair-snapshot.md)
- [2026-11-23 Postmortem: Duplicate EXPORTER_NODE_ID Causing Edge Checkpoint Ping-Pong Loop and Inflated Billing](incidents/2026-11-23-duplicate-exporter-node-id-billing-pingpong.md) (for the infrastructure-side runbook, see [platform-delivery/observability/2026-11-23-exporter-node-id-uniqueness-and-billing-pingpong.md](../../open-platform/platform-delivery/exporter-node-id-uniqueness-and-billing-pingpong.md))

## License

- Primary License: [Apache-2.0](../../../../LICENSE)
- Addendum: [NO CLAUDE License (`MITNC-1.0`)](../../../../LICENSE-MITNC-1.0) (source: <https://github.com/the-shop/mitnc>)
