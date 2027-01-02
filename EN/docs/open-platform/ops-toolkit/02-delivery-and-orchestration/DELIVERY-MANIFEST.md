---
title: Domain Delivery Manifest
description: Delivery boundaries across the four business domains. This manifest maps domains to delivery entry points rather than serving as a script dumping ground—selfhost-orchestrator.yml delegates strictly by domain instead of appending steps for individual services.
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - gitops
---

# Domain Delivery Manifest

Delivery boundaries across the four business domains. This manifest is a **mapping from domains to delivery entry points**, not a dumping ground for scripts —
`selfhost-orchestrator.yml` delegates strictly by domain and no longer appends steps for individual services.

> This manifest belongs to this repository, not to the `engineering-standards` skill. The skill retains only
> **business-agnostic** delegation patterns and constraints; which domains exist and which services belong to each are project facts that evolve with the business,
> so putting them in a generic standard would undermine reusability.

## Boundaries

| Stage | Owner | Notes |
|---|---|---|
| Service CI Build | **Each service repository** | Produces versioned artifacts / images |
| Domain Delivery (CD) | **Domain CD workflows in `playbooks`** | Consumes built artifacts and deploys by `deploy_tag` |
| Infrastructure & Orchestration | **`selfhost-orchestrator.yml` in this repo** | provision → CMDB → bootstrap → delegate domain CD → migration → DNS |

`platform-ops-toolkit` **never checks out service repos and never builds service binaries or images**. It only produces and passes through:
environment, CMDB artifact, target hosts, deployment version (`deploy_tag`), and environment-scoped Vault OIDC context.

## The Four Domains

| Domain | Services | CI Build Owner | CD Entry Point | Bootstrap Playbook |
|---|---|---|---|---|
| `web-saas` | Console, Accounts, Billing, Xworkmate Bridge, Caddy, PostgreSQL, PostgreSQL Tunnel | Individual service repos | `web-saas-domain-cd.yaml` | `setup-Doco-CD.yaml` |
| `ai-workspace` | LiteLLM, OpenClaw, QMD, Agent/Model routing | Individual service repos | `ai-workspace-domain-cd.yaml` | `setup-ai-workspace-rootless.yml` |
| `agent-proxy` | Caddy, Xray, Exporter, Vector, agent-svc-plus | Corresponding service repos | `agent-proxy-domain-cd.yaml` | `setup-agent-proxy-domain.yml` |
| `open-platform` | Gitea, Vault, Zitadel, Grafana, VictoriaMetrics, etc. | Corresponding foundation/artifact repos | `open-platform-domain-cd.yaml` | `setup-open-platform-domain.yml` |

All CD entry points live under `ai-workspace-infra/playbooks/.github/workflows/` and share the underlying
`domain-cd.yaml` runtime.

## Deployment Version Convention

CD **never chooses a version at deploy time**; the caller must pass `deploy_tag` explicitly:

| Environment | `deploy_tag` |
|---|---|
| SIT | User-defined (passed explicitly at dispatch) |
| UAT | Immutable snapshot tag passed explicitly by the caller (e.g., `daily-build-2026.07.30-r2`) |
| PROD | Release artifacts strictly from `refs/tags/v*` or `refs/heads/release/v*` |

The PROD source ref is a strict allowlist and must never be widened via `deploy_tag` naming, workflow inputs, or
script inference. `main`, non-`release/v*` branches, `daily-build-*`,
`uat-daily-build-*`, `sit-*`, `snapshot-*`, `prod-*`, and any other tags/branches
are prohibited in PROD. Daily snapshots and UAT snapshots may only be consumed by UAT/SIT.

> The point of this convention is: **PR CI only proves code is deliverable; CD alone changes SIT/UAT/Prod environments**.
> Deploying without an explicit version is equivalent to "deploy whatever is on main right now"—a release that can neither be reproduced nor rolled back precisely.

This defines which tag CD **consumes**. Each service repo's CI Build must **produce** the matching
tag; strict alignment between the two is enforced by [Image Tag Cross-Repo Contract](IMAGE-TAG-CONTRACT.md) —
if even one repo breaks the rule, a single `deploy_tag` resolves only a subset of services while the deployment still reports success.

## Adding a New Domain

1. Add `<domain>-domain-cd.yaml` in the `playbooks` repo, delegating to the shared `domain-cd.yaml`
2. Tag the hosts with that domain's group in `config/resources/<env>/*.yaml`
3. Add a `uses:` delegation job in `selfhost-orchestrator.yml`, reusing the existing conditional pattern
4. Update this manifest

**Do not** append steps for individual services of that domain inside `selfhost-orchestrator.yml`—that is the exact anti-pattern this manifest exists to end.
