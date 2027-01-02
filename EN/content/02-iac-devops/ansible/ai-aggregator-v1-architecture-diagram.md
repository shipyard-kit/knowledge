---
title: AI Gateway v1 Architecture Diagram
description: This diagram is the topology source of truth for AI Gateway v1. CPA nodes must deploy the desktop baseline via AI Desktop Role, then assemble Agent Runtime, basic monitoring, and a single-account CPA instance.
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - ai-gateway
  - gitops
---
# AI Gateway v1 Architecture Diagram

> This diagram is the topology source of truth for AI Gateway v1. CPA nodes must deploy the desktop baseline via `AI Desktop Role`, then assemble Agent Runtime, basic monitoring, and a single-account CPA instance.

## Runtime Topology

```mermaid
flowchart LR
    client[Claude Code / Codex CLI / Android Studio / SDK / Web SaaS]
    dns[ai.*\n direct.ai.*]
    caddy[Caddy :443\nTLS + IP Allowlist]
    kong[Kong :8000\nJWT/Key Auth\nTenant ACL\nRate Limit\nHost Route\nAudit Metadata]
    newapi[New API :3000\nModel Aliases\nCPA Channel\nAccount Health]
    litellm[LiteLLM :4000\nOfficial API Aggregation\nRetry + Usage/Cost]
    pg[(PostgreSQL\nSeparate DBs for Kong / New API / LiteLLM)]
    vault[(Vault\nDB + Gateway + Provider API Keys\nNo CPA OAuth stored)]
    desktop1[AI Desktop Node\nCPA Codex-01 + CodeAgent\n2C2G / 2C4G]
    desktop2[AI Desktop Node\nCPA Codex-02 + CodeAgent\n2C2G / 2C4G]
    desktop3[AI Desktop Node\nCPA Claude-01 + CodeAgent\n2C2G / 2C4G]
    desktop4[AI Desktop Node\nCPA Grok-01 + CodeAgent\n2C2G / 2C4G]
    upstream1[OpenAI / Codex\nSingle-Account OAuth]
    upstream2[Anthropic / Claude\nSingle-Account OAuth]
    upstream3[xAI / Grok\nSingle-Account OAuth or API]
    desktoprole[AI Desktop Role\nXFCE/XRDP + Agent Runtime\nnode_exporter]

    client --> dns --> caddy --> kong
    kong -->|Host ai.*| newapi
    kong -->|Host direct.ai.*| litellm
    newapi -->|Private Net / CPA Channel| desktop1
    newapi -->|Private Net / CPA Channel| desktop2
    newapi -->|Private Net / CPA Channel| desktop3
    newapi -->|Private Net / CPA Channel| desktop4
    desktop1 --> upstream1
    desktop2 --> upstream1
    desktop3 --> upstream2
    desktop4 --> upstream3
    litellm --> upstream1
    litellm --> upstream2
    litellm --> upstream3
    kong --- pg
    newapi --- pg
    litellm --- pg
    vault -.Runtime Injection.-> kong
    vault -.Runtime Injection.-> newapi
    vault -.Runtime Injection.-> litellm
    desktoprole -.Deploy Baseline.-> desktop1
    desktoprole -.Deploy Baseline.-> desktop2
    desktoprole -.Deploy Baseline.-> desktop3
    desktoprole -.Deploy Baseline.-> desktop4

    classDef public fill:#fff3cd,stroke:#b7791f,color:#111;
    classDef control fill:#e8f0fe,stroke:#4772c2,color:#111;
    classDef private fill:#e6ffed,stroke:#2f855a,color:#111;
    classDef secret fill:#fde8e8,stroke:#c53030,color:#111;
    class client,dns,caddy public;
    class kong,newapi,litellm,pg control;
    class desktop1,desktop2,desktop3,desktop4,upstream1,upstream2,upstream3,desktoprole private;
    class vault secret;
```

## Boundaries and Deployment Model

- Only Caddy `:443` is exposed publicly; Caddy handles TLS and physical source IP allowlisting.
- Kong listens only on loopback and handles tokens, tenant ACLs, rate limiting, Host routing, and audit metadata; it uses PostgreSQL with no etcd deployment.
- `ai.<domain>` routes into New API and reaches private CPA nodes via CPA channels; `direct.ai.<domain>` routes into LiteLLM, connecting directly to official OpenAI, Anthropic, and xAI APIs.
- Each CPA instance binds strictly to a single account; the OAuth bundle stays exclusively inside the node's encrypted local `auth/` directory and never enters Vault, Git, Terraform state, or CI artifacts.
- CPA nodes are provisioned via `deploy_ai_desktop.yml -e ai_desktop_cpa_codeagent=true`, calling the existing `roles/vhosts/ai_desktop` and enabling `roles/ai_agent_runtime` plus `roles/vhosts/node_exporter`.
- UAT uses AWS ARM64 Spot with a 60-minute default; Prod reuses existing persistent nodes. Each CPA node requires at least 2C2G, with 2C4G recommended.

## Delivery Sequence

```text
GitOps Declaration
  → Terraform/CMDB generates nodes
  → deploy_ai_desktop.yml(cpa_codeagent) + AI Desktop Role + Agent Runtime + node_exporter
  → CPA local auth directory init
  → Gateway Vault credential injection
  → Kong / CPA / LiteLLM / New API stage
  → Manual completion of 4 CPA OAuth logins
  → Protocol, tenant, and fault-isolation verification
  → activate
```
