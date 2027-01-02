---
title: "AI Aggregator: Full Specification for GitOps Declaration Paths and Vault Credentials"
description: "Status: Normative Baseline. Environments: uat, prod. Unified entrypoint domains: ai.onwalk.net (UAT) / ai.svc.plus (PROD)."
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
# AI Aggregator: Full Specification for GitOps Declaration Paths and Vault Credentials

Status: Normative Baseline  
Environments: `uat`, `prod`  
Unified entrypoint domains: `ai.onwalk.net` (UAT) / `ai.svc.plus` (PROD)

---

## Table of Contents
- [1. Positioning and Two-Plane Mapping Principles](#1-positioning-and-two-plane-mapping-principles)
- [2. Domain Traffic Splitting and Environment Mapping (UAT: ai.onwalk.net / PROD: ai.svc.plus)](#2-domain-traffic-splitting-and-environment-mapping-uat-aionwalknet--prod-aisvcplus)
- [3. Complete GitOps Declaration Paths (Non-Sensitive Desired State)](#3-complete-gitops-declaration-paths-non-sensitive-desired-state)
  - [1. Directory Tree](#1-directory-tree)
  - [2. Core Topology Declaration](#2-core-topology-declaration)
  - [3. Cloudflare Edge Route Declaration](#3-cloudflare-edge-route-declaration)
  - [4. Supabase Database Declaration](#4-supabase-database-declaration)
  - [5. Cloud Run Service Declaration](#5-cloud-run-service-declaration)
- [4. Complete Vault KV v2 Paths and Credential Fields (Sensitive Material)](#4-complete-vault-kv-v2-paths-and-credential-fields-sensitive-material)
  - [1. Vault Directory Tree](#1-vault-directory-tree)
  - [2. Credential Field Specification Table](#2-credential-field-specification-table)
  - [3. Vault Access Policy (ACL Policy) Example](#3-vault-access-policy-acl-policy-example)
- [5. Pluggable New API Placement Switching (VPS vs Cloud Run)](#5-pluggable-new-api-placement-switching-vps-vs-cloud-run)
- [6. CPA + CodeAgent CLI Account Matrix and Lifecycle (1:1:1:1 Isolation)](#6-cpa--codeagent-cli-account-matrix-and-lifecycle-1111-isolation)
- [7. Frontend Token Quota Analytics Dashboard and Direct Supabase Data Flow](#7-frontend-token-quota-analytics-dashboard-and-direct-supabase-data-flow)

---

## 1. Positioning and Two-Plane Mapping Principles

This system consists of two strictly orthogonal, non-negotiable planes:

> [!IMPORTANT]
> **Hard rule: Account matrix metadata lives in GitOps; authentication material lives in Vault!**
> - **GitOps plane**: Declares only node references (`node_ref`), component roles, network topology, listening ports, stable model aliases, and logical Vault references. No token, password, OAuth bundle, or plaintext key may ever enter Git.
> - **Vault plane**: Holds all OAuth credentials, database passwords, gateway secrets, internal communication tokens, and client API keys. Per-instance scoped permissions, ephemeral `tmpfs` staging, and single-writer CAS writebacks.

```
 [ Clients (IDE / SDK / Web) ]
           │
           │ HTTPS: https://ai.svc.plus
           ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────────┐
 │                      Cloudflare Edge Routing Layer (ai.svc.plus)                        │
 │   - Paths / & /dashboard*   ──► Cloudflare Pages (Token Quota Analytics Dashboard SPA)  │
 │   - Paths /v1/*, /v1beta/*  ──► Cloudflare Worker (Edge key precheck, rate limit, route)│
 │   - Path /console/*         ──► Edge Basic Auth guard ──► Admin Console channel         │
 └──────────────────────────────┬─────────────────────────────┬────────────────────────────┘
                                │                             │
                (Mode A: Cloud Run Serverless)  (Mode B: Existing VPS Embedded Caddy)
                                │                             │
                                ▼                             ▼
                ┌──────────────────────────────┐  ┌──────────────────────────────┐
                │ GCP Cloud Run (Serverless)   │  │ VPS: jp-xhttp-contabo:3000   │
                │ New API (Scale-to-Zero)      │  │ New API (systemd loopback)   │
                └───────────────┬──────────────┘  └──────────────┬───────────────┘
                                │                                │
                                ├────────────────────────────────┘
                                │
                                │ WireGuard private encrypted tunnel / host loopback
                                ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────────┐
 │                  VPS Dedicated Account Execution Layer (CPA + CodeAgent CLI)            │
 │   - Instance codex-gpt-01   (:8317) ── tmpfs auth injection ──► OpenAI / Codex account  │
 │   - Instance claude-code-01 (:8318) ── tmpfs auth injection ──► Anthropic / Claude acct │
 │   - Instance grok-01        (:8319) ── tmpfs auth injection ──► xAI / Grok account      │
 └─────────────────────────────────────────────────────────────────────────────────────────┘
                                ▲
                                │ State, quota, and usage time series
 ┌──────────────────────────────┴──────────────────────────────────────────────────────────┐
 │                     Supabase Cloud (Free Tier Managed PostgreSQL)                       │
 │   - Stores New API users, API keys, token quotas, 7d rolling usage, model & cache stats │
 │   - Serves read-only queries directly to the Cloudflare Pages dashboard via RLS + REST  │
 └─────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Domain Traffic Splitting and Environment Mapping (UAT: ai.onwalk.net / PROD: ai.svc.plus)

Unified public traffic converges at `https://ai.svc.plus`, with zero-trust smart routing handled by a Cloudflare edge Worker:

| Matched Path | Rule / Pre-Intercept | Target Upstream Component | Capability |
| :--- | :--- | :--- | :--- |
| **`/`**<br>**`/dashboard*`** | Static asset pass-through, global edge CDN cache | **Cloudflare Pages** | Interactive "Token Quota Analytics" dashboard showing 5h/7d quotas, cache hit rates, and usage bar charts |
| **`/v1/chat/completions`**<br>**`/v1/responses`**<br>**`/v1/messages`**<br>**`/v1beta/*`** | 1. Extract `Authorization: Bearer sk-xxx`<br>2. Edge rate limit (120 RPM)<br>3. Inject CORS headers | **New API Gateway**<br>(GCP Cloud Run or VPS Caddy) | Core AI protocol channel. Preserves native OpenAI / Codex / Claude protocol semantics and performs model alias mapping |
| **`/console*`**<br>**`/admin*`** | **Mandatory Basic Auth prompt**<br>(Direct 401 reject on failure) | **New API Web Console** | Keeps the admin console off direct public exposure with defense in depth |
| **All other unmatched paths** | Default block | Return `404 Not Found` | Minimizes attack surface |

---

## 3. Complete GitOps Declaration Paths (Non-Sensitive Desired State)

### 1. Directory Tree
```text
gitops/
├── resources/
│   └── svc.plus/
│       ├── uat/
│       │   ├── cloudflare/
│       │   │   ├── ai-gateway-dns.yaml       # DNS CNAME record definition
│       │   │   └── ai-gateway-worker.yaml    # Cloudflare Worker routes and Pages binding
│       │   └── supabase/
│       │       └── ai-aggregator-db.yaml     # Supabase project and database connection spec
│       └── prod/
│           ├── cloudflare/...
│           └── supabase/...
├── topology/
│   ├── uat/
│   │   └── selfhost/
│   │       └── ai-aggregator.yaml            # Core topology: deploy mode, node matrix, CPA instances
│   └── prod/
│       └── selfhost/
│           └── ai-aggregator.yaml
└── services/
    └── ai-aggregator/
        └── cloudrun/
            └── service.yaml                  # Container spec when New API runs on Cloud Run
```

### 2. Core Topology Declaration
**File path**: `topology/uat/selfhost/ai-aggregator.yaml`
```yaml
apiVersion: gitops.svc.plus/v1alpha1
kind: PersonalAIAggregator
metadata:
  name: ai-aggregator
  environment: uat
spec:
  enabled: true
  entrypoint:
    domain: ai.svc.plus
    managed_by: cloudflare-worker # cloudflare-worker | caddy
    routing_profile: hybrid-serverless

  # 1. Pluggable New API placement declaration (embedded | cloudrun | standalone)
  new_api:
    deployment_target: embedded # One-field switch to cloudrun
    embedded_config:
      node_ref: jp-xhttp-contabo.svc.plus
      bind_address: 127.0.0.1
      port: 3000
    cloudrun_config:
      service_name: uat-ai-aggregator-gateway
      region: us-central1
      min_instances: 0          # Scale to zero when idle
      max_instances: 2
      concurrency: 80           # 80 concurrent requests per container for cost-efficient SSE
    database_backend: supabase  # State stored in managed Supabase PostgreSQL

  # 2. CPA account execution matrix (strict 1:1:1:1 isolation)
  cpa_instances:
    - id: codex-gpt-01
      provider: openai
      cli: codex
      account_alias: codex-gpt-01
      node_ref: jp-xhttp-contabo.svc.plus
      bind_address: 127.0.0.1
      port: 8317
      auth_secret_ref: vault://kv/uat/ai-aggregator/accounts/codex-gpt-01#oauth_bundle
      channel_token_ref: vault://kv/uat/ai-aggregator/instances/codex-gpt-01#channel_token
      model_aliases:
        codex-main: gpt-5.x-codex
        codex-fast: gpt-5.x-mini

    - id: claude-code-01
      provider: anthropic
      cli: claude-code
      account_alias: claude-code-01
      node_ref: tky-proxy.svc.plus
      bind_address: 127.0.0.1
      port: 8318
      auth_secret_ref: vault://kv/uat/ai-aggregator/accounts/claude-code-01#oauth_bundle
      channel_token_ref: vault://kv/uat/ai-aggregator/instances/claude-code-01#channel_token
      model_aliases:
        claude-main: claude-3-7-sonnet
        claude-fast: claude-3-5-haiku

    - id: grok-01
      provider: xai
      cli: grok
      account_alias: grok-01
      node_ref: tky-proxy.svc.plus
      bind_address: 127.0.0.1
      port: 8319
      auth_secret_ref: vault://kv/uat/ai-aggregator/accounts/grok-01#oauth_bundle
      channel_token_ref: vault://kv/uat/ai-aggregator/instances/grok-01#channel_token
      model_aliases:
        grok-main: grok-3
```

### 3. Cloudflare Edge Route Declaration
**File path**: `resources/svc.plus/uat/cloudflare/ai-gateway-worker.yaml`
```yaml
apiVersion: gitops.svc.plus/v1alpha1
kind: CloudflareGatewayRoute
metadata:
  name: ai-gateway-routes
  environment: uat
spec:
  domain: ai.svc.plus
  dns:
    proxied: true
    type: CNAME
    target: uat-gateway.svc.plus
  routes:
    - pattern: "ai.svc.plus/"
      target: cloudflare_pages
      pages_project: ai-quota-dashboard
    - pattern: "ai.svc.plus/dashboard*"
      target: cloudflare_pages
      pages_project: ai-quota-dashboard
    - pattern: "ai.svc.plus/v1/*"
      target: upstream_gateway
      rate_limit_rpm: 120
    - pattern: "ai.svc.plus/v1beta/*"
      target: upstream_gateway
    - pattern: "ai.svc.plus/console*"
      target: upstream_gateway
      require_basic_auth: true
```

### 4. Supabase Database Declaration
**File path**: `resources/svc.plus/uat/supabase/ai-aggregator-db.yaml`
```yaml
apiVersion: gitops.svc.plus/v1alpha1
kind: SupabaseProjectSpec
metadata:
  name: ai-aggregator-db
  environment: uat
spec:
  project_id: "qwerasdfzxcv"
  region: "us-east-1"
  features:
    pgbouncer_enabled: true
    rls_enabled: true
    auto_schema_migration: true
  credential_ref: vault://kv/uat/ai-aggregator/supabase/project_credentials
  db_connection_ref: vault://kv/uat/ai-aggregator/supabase/database_connection
```

### 5. Cloud Run Service Declaration
**File path**: `services/ai-aggregator/cloudrun/service.yaml`
```yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: uat-ai-aggregator-gateway
  namespace: default
spec:
  template:
    metadata:
      annotations:
        autoscaling.knative.dev/minScale: "0"
        autoscaling.knative.dev/maxScale: "2"
        run.googleapis.com/container-concurrency: "80"
        run.googleapis.com/cpu-throttling: "true" # Billed only during active requests
    spec:
      containers:
        - image: ai-workspace-lab/new-api:pinned-v1.0.0
          resources:
            limits:
              cpu: "1000m"
              memory: "512Mi"
          envFrom:
            - secretRef:
                name: new-api-runtime-secrets
```

---

## 4. Complete Vault KV v2 Paths and Credential Fields (Sensitive Material)

Vault API: `https://vault.svc.plus`  
Mount Path: `kv/` (API prefix `kv/data/...`)

### 1. Vault Directory Tree
```text
kv/data/<env>/ai-aggregator/
├── cloudflare/
│   ├── api_token                   # Cloudflare ops management token
│   └── worker_secrets              # Worker runtime env vars and secrets
├── supabase/
│   ├── project_credentials         # Supabase API URL and API keys
│   └── database_connection         # PostgreSQL DSN and auth parameters
├── gateway/                        # Core New API gateway runtime credentials
│   ├── session_secret
│   ├── crypto_secret
│   ├── bootstrap_admin_password
│   └── master_client_token
├── accounts/                       # Native upstream provider credentials (1:1:1:1 isolated)
│   ├── codex-gpt-01
│   ├── claude-code-01
│   └── grok-01
├── instances/                      # Internal New API -> CPA Bearer tokens
│   ├── codex-gpt-01
│   ├── claude-code-01
│   └── grok-01
└── clients/                        # Per-device issued client API keys
    ├── macbook-dev
    ├── desktop-workstation
    └── opencode-cli
```

### 2. Credential Field Specification Table

| Relative Path | Key (Field Name) | Sensitivity | Contents & Usage |
| :--- | :--- | :--- | :--- |
| **`cloudflare/api_token`** | `token`<br>`account_id` | High | API token used to automate Worker and Pages deployments |
| **`cloudflare/worker_secrets`** | `UPSTREAM_URL`<br>`SHARED_SECRET`<br>`BASIC_AUTH_HASH` | High | Worker env vars: backend New API URL; edge signature key; console Basic Auth password hash |
| **`supabase/project_credentials`** | `supabase_url`<br>`supabase_anon_key`<br>`supabase_service_key` | Critical | `anon_key` injected into Cloudflare Pages frontend for usage reads; `service_key` used by gateway to write audit logs |
| **`supabase/database_connection`** | `connection_string`<br>`direct_url`<br>`db_password` | Critical | `postgresql://postgres:[pwd]@[host]:6543/postgres?pgbouncer=true`, used by New API at startup |
| **`gateway/`** | `session_secret`<br>`crypto_secret`<br>`bootstrap_admin_password` | Critical | Injected into in-memory env vars at boot whether deployed on VPS or Cloud Run |
| **`accounts/<alias>`**<br>*(e.g. `accounts/codex-gpt-01`)* | `oauth_bundle`<br>`refresh_token`<br>`expires_at` | **Highest** | Full native provider JSON auth bundle; single-writer CAS writeback; never share across instances |
| **`instances/<id>`**<br>*(e.g. `instances/codex-gpt-01`)* | `channel_token` | High | Internal Bearer token required when New API calls the corresponding local CPA port (`8317–8319`) |
| **`clients/<device-id>`** | `api_key`<br>`allocated_quota` | High | `sk-device-xxxx` issued to a dev workstation; bound to device quota in New API and individually revocable |

### 3. Vault Access Policy (ACL Policy) Example
Following least privilege, each node and service may read only its own dedicated paths:

```hcl
# Dedicated policy for CPA instance codex-gpt-01
path "kv/data/{{identity.entity.metadata.env}}/ai-aggregator/accounts/codex-gpt-01" {
  capabilities = ["read", "update"] # Allows CAS refresh writeback
}

# Dedicated policy for New API
path "kv/data/{{identity.entity.metadata.env}}/ai-aggregator/gateway" {
  capabilities = ["read"]
}
path "kv/data/{{identity.entity.metadata.env}}/ai-aggregator/supabase/*" {
  capabilities = ["read"]
}
path "kv/data/{{identity.entity.metadata.env}}/ai-aggregator/instances/*" {
  capabilities = ["read"]
}
```

---

## 5. Pluggable New API Placement Switching (VPS vs Cloud Run)

The system supports two deployment modes switchable via a single GitOps declaration field:

| Comparison Dimension | Mode A: Embedded (VPS Host) | Mode B: Cloud Run (Serverless) |
| :--- | :--- | :--- |
| **GitOps switch** | `deployment_target: embedded` | `deployment_target: cloudrun` |
| **Network listener** | Host `127.0.0.1:3000` (internal loopback only) | GCP private endpoint / managed HTTPS |
| **Edge traffic entry** | Cloudflare Worker ──► VPS Caddy (`:443`) | Cloudflare Worker ──► GCP Cloud Run |
| **State database** | Local SQLite or Supabase PostgreSQL | **Mandatory managed Supabase PostgreSQL** |
| **Long-stream billing** | **$0 incremental** (fixed monthly VPS; no long-lived connection penalty) | Relies on concurrency reuse (`concurrency=80`); scales to zero when idle |
| **Operational overhead** | Maintain systemd unit and local dependencies | Zero OS maintenance; automatic horizontal scaling |

---

## 6. CPA + CodeAgent CLI Account Matrix and Lifecycle (1:1:1:1 Isolation)

1. **1:1:1:1 Physical and Logical Isolation**:
   - **1 CPA instance** maps strictly to **1 provider account**, **1 dedicated OS user**, and **1 dedicated Vault secret**.
   - Instance runtime directory: `/run/ai-aggregator/cpa/<id>/auth` (backed by controlled `tmpfs` in-memory filesystem, mode `0700`).
2. **CAS Single-Writer Refresh Mechanism**:
   - Vault Agent does NOT refresh provider OAuth tokens.
   - After an instance refreshes its token locally, a daemon writes the new version back via Vault KV CAS (`check-and-set`).
   - Any CAS version conflict triggers an immediate alert—never overwrite newer state with older state, and never activate the same account concurrently across multiple nodes.

---

## 7. Frontend Token Quota Analytics Dashboard and Direct Supabase Data Flow

For the visual dashboard prototype (local `token_usage_dashboard.html`, not committed to the repo):

1. **Deployment form**: Hosted as a static SPA build on **Cloudflare Pages**, bound to routes `ai.svc.plus/` and `ai.svc.plus/dashboard*`.
2. **Data interaction**:
   - Uses direct Supabase client access (`@supabase/supabase-js`).
   - The frontend holds only the read-only `supabase_anon_key`.
   - Row Level Security (RLS) policies in Supabase PostgreSQL allow anonymous clients to query only read-only usage time-series tables (`token_usage_daily`, `model_distribution`, `cache_metrics`) via scoped keys.
3. **Advantage**: Dashboard read traffic never touches backend New API or CPA nodes, keeping core execution compute clean and isolated.

## Declarative Delivery and Verification Loop

```mermaid
flowchart LR
  Git["Git Declarative Source of Truth"] --> OIDC["Keyless OIDC Pipeline"]
  OIDC --> Infra["IaC / Ansible Infra Orchestration"]
  Infra --> Deploy["GitOps Canary Rollout & Health Gates"]
  Deploy --> Audit["Snapshot Retention & Verifiable Rollback"]
```
