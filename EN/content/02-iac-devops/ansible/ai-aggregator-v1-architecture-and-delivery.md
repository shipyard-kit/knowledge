---
title: "Personal AI Aggregator v1: Architecture, Selection, and Delivery Contract"
description: "Updated entrypoint (2026-10-01): AI Aggregator Gateway — APISIX Standalone and Home-Lab Architecture. This article preserves the historical delivery baseline; references to Kong, dual domains, and 'not yet deployed' do not reflect current Home-Lab status. See the new doc for current selection and verified scope."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/02-iac-devops/assets/cover-column.webp
tags:
  - open-platform
  - gitops
  - architecture
---
# Personal AI Aggregator v1: Architecture, Selection, and Delivery Contract

> Updated entrypoint (2026-10-01): [AI Aggregator Gateway: APISIX Standalone and Home-Lab Architecture](../../04-infra-platform/apisix/ai-aggregator-gateway-architecture.md). This article preserves the historical delivery baseline; references to Kong, dual domains, and "not yet deployed" do not represent current Home-Lab state. See the new doc for current selection and verified scope.

Status: v1 implementation baseline; `disabled` by default, with real node deployment, OAuth login, and request acceptance not yet completed.
The only public entrypoint in v1 is Caddy; Cloudflare Worker/Pages, Cloud Run, Bedrock, Vertex AI, and Azure Foundry are all outside the v1 runtime path.

The architecture diagram is maintained separately at: [AI Gateway v1 Architecture Diagram](ai-aggregator-v1-architecture-diagram.md).

## 0. Start With the Diagram: CPA Node = AI Desktop Role + CodeAgent + Single-Account CPA

```mermaid
flowchart LR
    U[Claude Code / Codex CLI / Android Studio / SDK / Web SaaS]
    C[Caddy :443\nTLS + IP Allowlist]
    K[Kong :8000\nJWT/Key Auth + Tenant ACL\nRate Limit + Host Route + Audit]
    N[New API :3000\nCPA Channel / Model Alias / Health]
    L[LiteLLM :4000\nOfficial OpenAI / Anthropic / xAI]
    D1[AI Desktop Role\nCodex CPA + CodeAgent]
    D2[AI Desktop Role\nClaude CPA + CodeAgent]
    D3[AI Desktop Role\nGrok CPA + CodeAgent]
    V[(Vault\nDB/Gateway/Provider Keys Only)]
    P[(PostgreSQL\nSeparate DBs for Kong/New API/LiteLLM)]
    U --> C --> K
    K -->|ai.*| N
    K -->|direct.ai.*| L
    N --> D1
    N --> D2
    N --> D3
    L --> O[Official APIs]
    V -.Runtime Injection.-> K
    V -.Runtime Injection.-> N
    V -.Runtime Injection.-> L
    K --- P
    N --- P
    L --- P
```

The key constraint in this diagram is: `AI Desktop Role` lands strictly on CPA execution nodes—it provides the desktop, browser, CodeAgent Runtime, and basic monitoring, after which the `ai_aggregator_v1` role installs a single-account CPA instance. Gateway nodes do not install CPA/CodeAgent, and CPA nodes do not run Caddy, Kong, New API, or LiteLLM.

## 0.1 Project Task Breakdown and Implementation Plan

| Phase | Task | Primary Location | Exit Criteria |
| :--- | :--- | :--- | :--- |
| A0 | Freeze architecture | `knowledge/.../ai-aggregator-v1-architecture-diagram.zh.md` | Both ingress chains, boundaries, and node roles explicit |
| A1 | Environment declarations | `gitops/topology/uat|prod/selfhost/ai-aggregator.yaml` | UAT/Prod, domains, nodes, CPA matrix, and `desktop_role` pass validation |
| A2 | Node baseline | `playbooks/deploy_ai_desktop.yml` (`ai_desktop_cpa_codeagent=true`) | CPA nodes provisioned with `AI Desktop Role` + `ai_agent_runtime` + `node_exporter` |
| A3 | CPA reconciliation | `playbooks/roles/vhosts/ai_aggregator_v1` | Encrypted local `auth/`, CodeAgent workspace, and CPA systemd unit ready |
| A4 | Gateway reconciliation | Same role | Caddy → Kong → New API/LiteLLM, PostgreSQL, and Vault runtime injection ready |
| A5 | Credential permissions | `platform-ops-toolkit/docs/vault` | Minimal Vault paths and GitHub OIDC env isolation pass |
| A6 | Pipeline | `platform-ops-toolkit/.github/workflows/ai-aggregator-v1.yml` | CPA Desktop baseline runs before CPA stage; UAT/Prod target selectable |
| A7 | UAT verification | `stage → OAuth → validate → activate` | All 4 CPAs manually logged in; protocol/tenant/fault isolation verified |
| A8 | Prod promotion | Protected env + existing persistent nodes | Start disabled; enable traffic only after reconcile and rollback check |

### Runtime Stage Definitions

1. `plan`: Parses GitOps, checks resource contracts, Ansible syntax, and security constraints only; never connects to real nodes.
2. `provision`: Optional for UAT only; creates AWS ARM64 Spot nodes matching the GitOps contract—minimum 2C2G per CPA node, 2C4G recommended.
3. `stage`: Runs `deploy_ai_desktop.yml -e ai_desktop_cpa_codeagent=true -e ai_desktop_remote_enabled=false -e ai_desktop_manage_user=false` first, then `deploy-ai-aggregator-v1.yml`; prepares baselines, dirs, systemd units, routes, and temp credentials without opening public traffic.
4. `OAuth`: Operator enters each of the four CPA AI Desktop sessions and logs into the assigned account; the OAuth bundle stays strictly in that instance's encrypted local `auth/` directory and is never copied to Vault or Git.
5. `validate`: Checks local auth, CPA health, New API channels, Kong tenant tokens, all three protocols, and fault isolation.
6. `activate`: Starts production paths only after manual confirmation of all four OAuth logins and smoke tests; Prod requires environment approval, while UAT resources remain bound to the 60-minute auto-destroy timer.

### Actual Execution Relationship of the CPA Node Baseline

```text
deploy_ai_desktop.yml -e ai_desktop_cpa_codeagent=true -e ai_desktop_remote_enabled=false
  └─ roles/vhosts/ai_desktop
       ├─ XFCE/XRDP
       ├─ roles/ai_agent_runtime   → Codex / Claude Code Runtime
       └─ roles/vhosts/node_exporter
  └─ deploy-ai-aggregator-v1.yml
       └─ roles/vhosts/ai_aggregator_v1 → Single-account CPA / local auth / CodeAgent workspace
```

Grok is included in the v1 matrix as a CPA provider/channel; because the existing Agent Runtime does not ship an unvetted Grok CLI npm package, we will not fabricate or auto-install one. Grok CPA account login and adaptation live on the CPA node, and a trusted CLI artifact will be added to its CodeAgent package list once confirmed.

To avoid introducing extra desktop password credentials, the pipeline disables XRDP password login on cloud nodes by default while retaining XFCE, browser, and Agent Runtime baselines; manual OAuth flows run over controlled SSH sessions. If graphical XRDP is later needed, inject the password solely from an encrypted inventory/Vault contract, allow only private network or SSH-tunnel access, and never expose port `3389` publicly.

---

## 1. Goals, Call Paths, and Deployment Modes

### 1. Core Call Paths
```
 [ Clients (IDE / SDK / CLI Tools) ]
           │
           │ HTTPS (:443) / IP Allowlist / Device-Level Key (sk-device-xxx)
           ▼
   [ Caddy Gateway (:443) ]
           │
           │ 127.0.0.1 internal forward (TLS termination + IP allowlist only)
           ▼
  [ Kong (:8000) ] ── (JWT/Key Auth / Tenant ACL / Rate Limit / Audit Metadata)
           ├── [ New API (:3000) ] ── (Model Alias / CPA Channel / PostgreSQL State)
           │
           │ Private net / WireGuard / host loopback (public exposure forbidden)
           ├── CPA Codex logical channels (:8317/:8320) ── Node encrypted auth ──► OpenAI / Codex instances
           ├── CPA Claude Code logical channel (:8318)  ── Node encrypted auth ──► Anthropic / Claude instance
           └── CPA Grok logical channel (:8319)         ── Node encrypted auth ──► xAI / Grok instance

 [ Caddy direct.ai.* ] ──► [ Kong (:8000) ] ──► LiteLLM (:4000) ──► Official OpenAI / Anthropic / xAI APIs
```

These are two parallel aggregation chains: `New API → CPA` serves subscription accounts and CLI/IDE application adapters, while `LiteLLM` serves unified protocol routing and direct calls to official APIs. Kong handles multi-tenant ingress access control only—it does not perform provider aggregation. LiteLLM does not sit in front of CPA, and the two are never chained. Clients choose `ai.*` or `direct.ai.*` as needed, but both must pass through Caddy HTTPS, IP allowlisting, and Kong unified token checks.

External clients see only one of the two controlled endpoints (`https://ai.svc.plus` or `https://direct.ai.svc.plus`) and their issued business key (`sk-client-xxxxxxxx`), with zero visibility into underlying CPA addresses, internal CPA tokens, or OAuth tokens.

### 3. Third-Party Client Onboarding Targets

The v1 Definition of Done includes configurable third-party client onboarding, not merely starting backend processes:

| Client | Recommended Endpoint | Northbound Protocol | Default Path | Notes |
| :--- | :--- | :--- | :--- | :--- |
| Claude Code / Claude SDK | `https://ai.svc.plus` | Anthropic Messages (`/v1/messages`) | Kong → New API → CPA Claude | Use tenant JWT/Key; never place account OAuth on clients |
| Codex CLI / OpenAI SDK | `https://ai.svc.plus/v1` | OpenAI Responses / Chat | Kong → New API → CPA Codex | Use stable alias `codex-main` |
| Android Studio Third-Party Remote Provider | `https://direct.ai.svc.plus/v1` | OpenAI-compatible Chat / Models | Kong → LiteLLM → Official API | Use declared models like `anthropic-api` and refresh model list |
| Other IDEs / SDKs / Web SaaS | `https://direct.ai.svc.plus/v1` or `https://ai.svc.plus/v1` | OpenAI-compatible | Choose parallel path per `client_profile` | Issue device- or app-scoped tokens only |

Claude Code gateway configuration uses `ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN`, supplied from the local keychain or Vault helper—never committed to project files. Android Studio's remote model config requires an HTTPS API endpoint, API key, and model list refresh via `/v1/models`, making Caddy, `/v1/models`, and Bearer token checks all mandatory v1 acceptance items. See [Anthropic LLM gateway configuration](https://docs.anthropic.com/en/docs/claude-code/llm-gateway) and [Android Studio remote model](https://developer.android.com/studio/gemini/use-a-remote-model).

`client_profiles` in GitOps is a non-sensitive onboarding contract; actual tenant/app tokens are managed as Kong Consumers in Kong PostgreSQL—Vault does not store client tokens. Clients must pass the fixed IP allowlist before reaching Kong, and client configs must never include CPA addresses, OAuth tokens, Kong Admin credentials, or DB credentials.

Recommended setup:

```bash
# Claude Code: routes via New API -> CPA Claude; read value from local keychain / Vault helper
export ANTHROPIC_BASE_URL="https://ai.svc.plus"
export ANTHROPIC_AUTH_TOKEN="<client token read from local secure storage>"
claude

# OpenAI-compatible SDK / IDE: routes via New API -> CPA Codex
export OPENAI_BASE_URL="https://ai.svc.plus/v1"
export OPENAI_API_KEY="<client token read from local secure storage>"
```

In Android Studio, go to Tools → AI → Model Providers → Third-Party Remote Provider, set URL to `https://direct.ai.svc.plus/v1`, paste the dedicated Android Studio client token, and click Refresh to verify models such as `anthropic-api`, `openai-api`, or `xai-api` appear. Android Studio Chat and AI Agent are v1 targets; features dependent on proprietary Google/Gemini protocols are not part of the v1 compatibility commitment.

### 2. Two Deployment Modes
- **Mode 1: Standalone**
  - **Best for**: Fresh dedicated nodes or future physical migrations.
  - **Characteristics**: This project owns Caddy directly, binds dedicated public domains, and manages the full systemd stack (New API, LiteLLM, CPA) plus PostgreSQL connections.
- **Mode 2: Embedded in AI Workspace (v1 Default)**
  - **Best for**: Reusing existing hosts (e.g., `jp-xhttp-contabo.svc.plus`).
  - **Characteristics**: **Reuses the host's existing Caddy gateway**, importing both domain routes via `conf.d`; New API and LiteLLM run in parallel on separate ports. New API→CPA serves AI apps while LiteLLM serves direct AI APIs, never chained.

Both modes are delivered from the same GitOps topology model and Ansible Role:
```yaml
spec:
  deployment_mode: embedded # or standalone
  entrypoint:
    domain: ai.svc.plus
    direct_api_domain: direct.ai.svc.plus
    reuse_existing_caddy: true
  upstream:
    app_gateway: new-api
    direct_api: litellm
```

---

## 2. Pure Technical Selection Comparison: Sub2API vs CPA + New API

| Dimension | New API (Standalone) | Sub2API | CPA + New API (3-Piece Stack) |
| :--- | :--- | :--- | :--- |
| **Core positioning** | General LLM API Gateway | Subscription account pool + vertical gateway all-in-one | Account/OAuth adapter + general API Gateway |
| **Architecture paradigm** | Single-layer gateway | **Monolithic All-in-One** | **Decoupled Layers** (Adapter + Gateway) |
| **Network call chain** | Client → New API → Upstream | Client → Sub2API → Upstream (1 fewer hop) | Client → New API → CPA → Upstream |
| **Subscription pooling** | ⭐⭐⭐ (relies on 3rd-party adapters) | ⭐⭐⭐⭐⭐ (core native design) | ⭐⭐⭐⭐ (handled by CPA pool) |
| **Sticky session / 429 routing** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ (native smart scheduling & circuit breaking) | ⭐⭐⭐⭐ (depends on CPA policy) |
| **Multi-provider / API support** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ (arbitrary adapters & commercial APIs) |
| **Native protocol fidelity** | ⭐⭐⭐⭐⭐ (Chat/Responses/Messages) | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ (preserves full upstream semantics) |
| **Ops & fault isolation** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ (single minimal component) | ⭐⭐⭐ (layered debugging requires clear boundaries) |
| **Long-term evolution flexibility** | ⭐⭐⭐⭐ | ⭐⭐⭐ (tightly coupled pool logic) | ⭐⭐⭐⭐⭐ (swap CPA or add official APIs anytime) |

### Decision Criteria
1. **Personal / small-team subscription pooling**: **Sub2API > CPA + New API**. Domain model fits tightly, shorter call chain, minimal ops overhead.
2. **Long-term evolution / unified multi-source AI infra**: **CPA + New API > Sub2API**. Adapter (CPA) and Gateway (New API) decouple cleanly, making it easy to attach self-hosted models, commercial APIs, or alternate adapters later.
3. **Pure commercial API key aggregation/resale**: **New API standalone**—no CPA or Sub2API needed.

---

## 3. Resource Budget and Test Environment Hard Constraints (Spot t4g 1h)

### 1. Hard Constraint for Testing & Validation (AWS Spot t4g 1h)
> [!IMPORTANT]
> **Standard test compute spec: AWS Spot `t4g.medium` (ARM64) with 1-hour lifetime!**
> - **Instance type**: `t4g.small` (2 vCPU / 2 GiB) or `t4g.medium` (2 vCPU / 4 GiB ARM64).
> - **Spot mode**: `spot_instance: true` (one-time ephemeral Spot instance).
> - **Hard lifetime limit**: `max_runtime_minutes: 60`. `user_data` injects an auto-shutdown timer (`sleep 3600 && /sbin/shutdown -h now`) paired with AWS `instance_initiated_shutdown_behavior: terminate` for physical auto-termination—zero risk of forgotten idle charges.
> - **Build arch requirement**: All built artifacts (New API binary, CPA binary) must provide native Linux `arm64` binaries with SHA-256 checksums.

### 2. Production and Long-Running Capacity Planning
| Component | CPU Reserve | RAM Reserve | Disk | Key Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Caddy** | 0.1–0.3 core | 30–80 MB | Minimal | TLS, IP allowlist, and reverse proxy only; tiny overhead |
| **Kong** | 0.2–0.5 core | 150–300 MB | 0.5–2 GB | PostgreSQL-backed multi-tenant auth, ACL, rate limit, audit metadata; no etcd |
| **New API** | 0.5–1 core | 150–400 MB | 1–5 GB | PostgreSQL state DB; DSN injected from Vault |
| **LiteLLM** | 0.5–1 core | 200–600 MB | 1–5 GB | Direct OpenAI/Anthropic/xAI API aggregation; separate DB |
| **Single CPA instance** | 0.3–1 core | 100–300 MB | 100–500 MB | Lightweight protocol adapter; OAuth state kept in encrypted local dir |
| **CodeAgent CLI** | 0.5–2 core | 200–800 MB | 1–5 GB (cache) | Primary runtime consumer (dep resolution, indexing, cache) |
| **OS & log headroom** | 1 core | 1–2 GB | 5–10 GB | OS stability, monitoring probes, and log rotation safety |

- **Minimum runnable spec (2 vCPU / 4 GB RAM / 40 GB SSD)**: Caddy + New API + 1 CPA instance.
- **Recommended Gateway spec (4 vCPU / 8 GB RAM / 80 GB SSD)**: Caddy + Kong + New API + LiteLLM.
- **Recommended per-CPA node (2 vCPU / 2–4 GB RAM / 40 GB SSD)**: 1 CPA + 1 CodeAgent CLI account instance.
- **Horizontal scaling rule**: Add `+1 vCPU`, `+512 MB–1 GB RAM`, and `+5 GB SSD` for each additional CPA + CLI instance.

---

## 4. Network Convergence and Boundary Hardening

### 1. Host Network Boundary Convergence
Running `ss -lntp` on the host should ideally show **only**:
- `0.0.0.0:22` (controlled SSH ops port)
- `0.0.0.0:443` (Caddy HTTPS — sole public ingress)
- **External listeners strictly forbidden**: `0.0.0.0:3000` (New API) ❌, `0.0.0.0:8317-8319` (CPA) ❌. Must bind strictly to `127.0.0.1` or an encrypted private network.

### 2. Single Responsibility for Caddy and Kong
- **Caddy**: TLS, certificates, physical source IP allowlist, and security headers only; forwards both domains to Kong `127.0.0.1:8000` without maintaining New API/LiteLLM path splitting or validating business tokens.
- **Kong**: JWT/Key Auth, Tenant ACL, request/concurrency rate limits, Host routing, and audit metadata only; Admin API on `127.0.0.1:8001`, closed to the public internet.
- **AI routes**: `ai.* → Kong → New API → CPA`; `direct.ai.* → Kong → LiteLLM → official APIs`.
- **Admin planes**: Caddy never exposes Kong Admin, New API Admin, or LiteLLM Admin; ops access runs via SSH port-forward or local loopback. Kong tenant Consumer/ACL state lives in Kong PostgreSQL, updated by a controlled sync job.
- Caddy enforces the allowlist against the physical peer source IP; client-supplied `X-Forwarded-For` headers are ignored. An empty allowlist blocks deployment outright.

### 3. Disable CPA Management API Completely
- Disable public access to CPA's default `/v0/management` endpoint in config:
  ```yaml
  remote-management:
    allow-remote: false
    secret-key: "" # Empty with no password to close the public management API
  ```
- Account maintenance and OAuth login must run via SSH into the host or temporary port forwarding.

---

## 5. Minimal Multi-Tenant Kong Implementation Design

### 1. Deployment Mode

Kong runs in Traditional DB-backed mode, with PostgreSQL storing only Kong Routes, Services, Consumers, ACLs, and Plugin configs—no etcd, no Kong hybrid control plane, no Kong Manager, and no Redis. Kong Proxy binds `127.0.0.1:8000` and Admin API binds `127.0.0.1:8001`; neither port is open in the public firewall.

The Gateway PostgreSQL cluster maintains separate databases and users:

```text
kong       → Kong routes, Consumers, ACLs, plugin configs
new_api    → New API business state and CPA channels
litellm    → LiteLLM usage, cost, and provider state
```

### 2. Single Responsibility Matrix

| Component | Sole v1 Responsibility | Explicitly Does NOT Do |
| :--- | :--- | :--- |
| Caddy | TLS, certs, physical source IP allowlist, security headers, proxy to Kong | Tokens, tenant routing, model routing, prompt logging |
| Kong | JWT/Key Auth, Tenant ACL, rate limiting, Host routing, audit metadata | CPA OAuth, provider API keys, model cost, CPA scheduling |
| New API | CPA Claude/GPT/Grok aggregation, Model Aliases, CPA Channels, Account Health | Direct official API aggregation |
| LiteLLM | Official OpenAI/Anthropic/xAI API aggregation, retries, usage/cost | Fronting CPA, tenant ingress auth |
| CPA | 1-instance-1-account, local OAuth auth, upstream protocol adapter | Centralized OAuth Vault, public ingress, tenant billing |

### 3. Multi-Tenant Config Boundary

GitOps declares only tenant `tenant_id`, apps, allowed entrypoints, model aliases, rate-limit policy, and enable/disable state; a controlled sync job writes Kong Consumers, ACL memberships, JWT public-key credentials, JWT `jti`, and revocation status into Kong/PostgreSQL. Raw JWT bearer tokens are never stored; raw OAuth tokens and provider API keys never enter Git, Terraform state, systemd units, or CI artifacts.

Kong v1 keeps contracts for both `jwt` and `key-auth`, but enables only one ingress auth mode per environment—defaulting to JWT. Before tenant credentials are synced, authenticated Routes reject requests with no anonymous fallback. Kong AI Proxy is disabled in v1; LiteLLM is the sole official provider aggregator.

### 4. Runtime Routes

```text
ai.<env-domain>          → Kong Host Route → New API → CPA
direct.ai.<env-domain>   → Kong Host Route → LiteLLM → Official APIs
```

Kong Routes match only Host and `/v1` paths; Caddy stops duplicating New API/LiteLLM upstream addresses. Kong Admin API is loopback-only: base Routes/Plugins are reconciled idempotently by Ansible over loopback, while tenant Consumer/ACL/JWT credentials are managed by a separate controlled sync job.

## 6. Multi-Account Pool and Routing Governance Best Practices

### 1. Single-Layer Scheduling Principle (Converged in CPA)
- Each CPA instance binds strictly to one account; horizontal scale uses multiple equivalent CPA channels inside New API.
- New API never puts LiteLLM in front of CPA; direct API calls hit the separate LiteLLM domain.
- Codex uses `8317/8320`, Claude uses `8318`, and Grok uses `8319`; remote addresses are injected from CMDB private-network facts.

### 2. Stable Model Alias Abstraction (Model Mapping)
- Clients never hardcode underlying vendor model IDs—New API maps stable aliases:
  - `codex-main` ──► latest underlying GPT/Codex model
  - `claude-main` ──► latest underlying Claude 3.7 Sonnet
  - `grok-main` ──► latest underlying Grok model
- When upstream models roll over, update only the mapping table in New API / CPA—zero client or IDE changes required.

### 3. Full Preservation of Native Protocols
- **Refuse flattening all traffic into `/v1/chat/completions`**:
  - Keep `/v1/responses` for native OpenAI/Codex reasoning, thinking traces, and advanced tool calls.
  - Keep `/v1/messages` for native Claude context protocols and best client UX.
  - Keep `/v1/models` for client auto-discovery.

### 4. Device-Level API Key Isolation
- Never share a single global Master Key. Issue distinct tokens per `tenant/application/device` in Kong Consumers so a leaked device credential revokes only that Consumer; New API/LiteLLM Master Keys are reserved strictly for internal service-to-service traffic.

---

## 7. Account Matrix and Vault Credential Plane

### 1. Account Matrix (Non-Sensitive Declarations)
| Instance ID | Platform / Account Alias | `node_ref` | Local Port | Database Record |
| :--- | :--- | :--- | :--- | :--- |
| `cpa-codex-01` | OpenAI / Codex CLI (email in GitOps) | UAT: `cpa-codex-01`; Prod: `tky-proxy.svc.plus` | 8317 | `ai_aggregator_accounts` + `ai_aggregator_instances` |
| `cpa-codex-02` | OpenAI / Codex CLI (email in GitOps) | UAT: `cpa-codex-02`; Prod: `tky-proxy.svc.plus` | 8320 | `ai_aggregator_accounts` + `ai_aggregator_instances` |
| `cpa-claude-01` | Anthropic / Claude Code (email in GitOps) | UAT: `cpa-claude-01`; Prod: `tky-proxy.svc.plus` | 8318 | `ai_aggregator_accounts` + `ai_aggregator_instances` |
| `cpa-grok-01` | xAI / Grok CLI (email in GitOps) | UAT: `cpa-grok-01`; Prod: `tky-proxy.svc.plus` | 8319 | `ai_aggregator_accounts` + `ai_aggregator_instances` |

- Strictly enforces the **1:1:1:1 isolation model**: 1 CPA instance ↔ 1 provider account ↔ 1 dedicated Unix user ↔ 1 local encrypted auth directory.

### 2. Vault KV v2 Paths and Content Spec
Vault API: `https://vault.svc.plus` (KV v2 API prefix `kv/data/...`; logical refs omit `data/`)

Only the following paths are permitted in v1:

- `kv/<env>/ai-aggregator/database/new-api`: `dsn`.
- `kv/<env>/ai-aggregator/database/litellm`: `dsn`.
- `kv/<env>/ai-aggregator/database/kong`: `dsn`.
- `kv/<env>/ai-aggregator/gateway/new-api`: `session_secret`, `crypto_secret`, `jwt_private_key`, `jwt_issuer`, `jwt_audience`.
- `kv/<env>/ai-aggregator/gateway/litellm`: `master_key`, `proxy_secret`.
- `kv/<env>/ai-aggregator/litellm/providers/<provider>`: `endpoint`, `api_key` (`openai`, `anthropic`, `xai` only).

`accounts/<id>`, `instances/<id>`, and `clients/<id>` are dynamic logical records in PostgreSQL—not Vault KV paths. The DB holds account email, provider, CLI, node, port, status, model map, Kong Consumer/token hash, JWT `jti`, and revocation state; never plaintext OAuth tokens.

CPA OAuth is never centralized in Vault or a database. An operator completes provider login per CPA node, keeping the OAuth bundle solely in the encrypted local directory `/var/lib/ai-aggregator/cpa/<id>/auth/`. New API signs short-lived, instance-scoped channel JWTs using the Vault-held private key; CPA validates them using only the non-sensitive public key on the node. Zero secrets may enter Git, docs, Terraform state, CI artifacts, Ansible facts, or systemd units.

Recommended minimal schema:

- `ai_aggregator_accounts(id, provider, cli, account_email, status)`.
- `ai_aggregator_instances(id, account_id, node_ref, bind_address, port, jwt_audience, status)`.
- One-to-one binding between `ai_aggregator_instances` and `ai_aggregator_accounts`; one account must never bind to multiple active CPA instances simultaneously.

### 3. Credential Isolation and Dynamic JWT Constraints
1. **Least privilege**: Kong reads only its env's `database/kong`; New API reads `database/new-api` and `gateway/new-api`; LiteLLM reads `database/litellm`, `gateway/litellm`, and `litellm/providers/*`; CPA requires zero Vault read access.
2. **Runtime storage**: Ephemeral Gateway secrets reside strictly in `/run/ai-aggregator/` `tmpfs`; CPA OAuth sits in node-encrypted `/var/lib/ai-aggregator/cpa/<id>/auth/`, owned by the CPA user, mode `0700`.
3. **Dynamic JWT**: New API signs short-lived JWTs with the Vault private key; CPA verifies `issuer`, instance-level `audience`, `exp`, and `jti` via the public key—expired, wrong-instance, and replayed tokens must be rejected.
4. **OAuth lifecycle**: When a UAT Spot node terminates, its OAuth dies with it; persistent Prod nodes restore from encrypted local disk on reboot. Node loss or revoked refresh tokens require manual re-login.
5. **New API DB audit**: Audit whether the pinned fork stores keys in plaintext; do not blindly claim zero plaintext persistence.

> **Implementation gate**: The pinned CLIProxyAPI sample config currently exposes only `auth-dir`, `api-keys`, and the remote-management toggle—no verified native inbound JWT validation config. Therefore Ansible `activate` hard-fails if a CPA node lacks an audited `cpa-jwt-auth-gate` binary or launch command; without it, the rendered systemd unit uses a failing placeholder command and refuses to launch an unauthenticated CPA. Once a compatible build or auth-gate lands, add tests for wrong `aud`, expired JWT, wrong instance ID, and `jti` replay.

---

## 8. Four-Repository Collaboration and Delivery Pipeline

### 1. Repository Ownership and Sources of Truth
| Repository | Key Path | Core Responsibility |
| :--- | :--- | :--- |
| **knowledge** | `content/02-iac-devops/ansible/ai-aggregator-v1-architecture-and-delivery.zh.md` | Source of truth for ADRs and runbooks |
| **gitops** | `topology/<env>/selfhost/ai-aggregator.yaml` | Non-sensitive desired state (`enabled: false` by default, empty allowlist fails safe) |
| **playbooks** | `deploy-ai-aggregator-v1.yml` / `roles/vhosts/ai_aggregator_v1` | Idempotent Ansible reconciliation, systemd/Caddy templates, and preflight checks |
| **Open Platform Ops Toolkit** | `.github/workflows/ai-aggregator-v1.yml`, `validate_ai_aggregator_manifest.py` | Static validation, OIDC exchange, end-to-end checks, and cutover orchestration |

### 2. Delivery Lifecycle Stages
```
[ 1. PR Static Checks ] ──► [ 2. Plan ] ──► [ 3. Preflight Probes ] ──► [ 4. Build Artifact Check ]
        │
        ▼
[ 5. Stage Secretless Render ] ──► [ 6. Bootstrap Temp Auth Inject ] ──► [ 7. Activate Services ]
        │
        ▼
[ 8. Verify E2E Acceptance ] ──► [ 9. Cutover Traffic ] ──► [ 10. Rollback Plan ]
```

- **Stage fail-safes**: Block Stage outright if GitOps is disabled (`enabled: false`), IP allowlist is empty, artifacts lack SHA-256 checksums, or New API launch command is not pinned to loopback.
- **Activate sequence**: Gateway Vault secrets staged to `tmpfs` ──► Kong PostgreSQL migration & boot ──► Reconcile Kong Host Routes/auth/rate-limit plugins ──► CPA local auth ready & boot ──► LiteLLM boot ──► New API boot bound to `127.0.0.1` ──► `caddy validate` pass & reload.

### 3. How GitOps Declares and Consumes Resources

`spec.infrastructure` is the resource-usage contract separating service declarations from resource declarations:

| Env | GitOps Provider / Provisioner | Resource Source | Lifecycle | Downstream Consumption |
| :--- | :--- | :--- | :--- | :--- |
| UAT | `aws` / `terraform` | `iac_modules/terraform-hcl-standard/aws-cloud/config/resources/uat/ai-aggregator.yaml` | AWS ARM64 Spot, 60 min | Terraform emits `cmdb_runtime`, renders inventory, Ansible connects & deploys |
| Prod | `existing` / `ansible` | Existing CMDB/inventory & persistent vhost/CPA nodes | Persistent, excluded from Terraform | Ansible reconciles by `inventory_host`; never creates, replaces, or destroys nodes |

Each UAT `nodes[].resource_ref` maps to an explicit host in the resource contract; the pipeline reads `resource_contract.path`, renders Terraform, and writes non-sensitive facts (such as private IPs) into ephemeral CMDB/inventory. Prod `resource_ref` entries point at existing CMDB nodes—GitOps declares roles, bindings, and service configs without owning node lifecycle. Vultr/GCP contracts remain declaration hooks for future adapters and are not auto-applied in v1.

---

## 9. Acceptance Matrix and Troubleshooting Checklist

| Check | Pass Criteria | Verification Method |
| :--- | :--- | :--- |
| **Static checks** | YAML/schema, Ansible syntax, template rendering, and systemd/Caddy configs pass | Toolkit validator & `ansible-playbook --syntax-check` |
| **Network boundary** | Direct public access to `:3000` (New API) or `:8317–8319` (CPA) times out/refuses; host listens only on 22/80/443 | `ss -lntp` listener check |
| **IP allowlist** | Non-allowlisted IP hitting Caddy `:443` gets `403 Forbidden`; spoofed `X-Forwarded-For` ignored | `curl` from non-allowlisted IP |
| **Admin isolation** | Kong Admin, New API Admin, and LiteLLM Admin never exposed via public Caddy; reachable only via SSH forward or loopback | Check public routes & `127.0.0.1:8001` |
| **Token auth** | Missing or wrong Bearer token from allowlisted IP returns `401 Unauthorized`; valid token succeeds | `curl` with/without Bearer |
| **Models & protocols** | `/v1/models` matches GitOps declaration; `/v1/responses` and `/v1/messages` SSE streaming & tool calling work | Live streaming client test |
| **Third-party clients** | Claude Code completes a Messages call; Android Studio refreshes `/v1/models` and runs Chat/Agent; OpenAI-compatible SDK runs Chat/Responses | Verify using matching `client_profiles` and Kong Consumer tokens |
| **Single-layer scheduling** | Concurrent requests rotate across CPA accounts while New API sees one channel with zero scheduler conflicts | Inspect New API channel logs |
| **Fault isolation** | Stopping one CPA (`systemctl stop cliproxyapi-cpa-codex-01.service`) affects only that model channel; other CPAs & LiteLLM stay healthy | Controlled systemd stop drill |
| **Credential persistence** | Zero plaintext tokens or OAuth credentials on `/var/lib`, systemd units, env files, or logs | Disk and file `grep` scan |
| **One-click rollback** | Rollback shifts client traffic swiftly back to the original LiteLLM path with consistent versions and data | Verify client fallback to LiteLLM |

---

## 10. Backups and Implementation Status

1. **Database backups**: New API and LiteLLM use separate PostgreSQL DBs and users; capture consistent backups before upgrades, encrypt streams directly using Vault-stored backup keys, and upload to controlled storage—never write plaintext SQL dumps.
2. **OAuth credential backups**: Never enter Vault. Prod nodes rely on disk encryption; never archive `auth/` into CI artifacts or routine backups. Node loss requires manual OAuth recovery.
3. **Current implementation status**:
   - Completed: Four-repo v1 docs, GitOps UAT/Prod declarations, Ansible systemd/Caddy/Vault-inject role, AWS Spot render contract, AWS/Vultr/GCP provider contracts, manifest validator, and UAT pipeline skeleton.
   - Pending: Merge changes across repos, configure GitHub OIDC/Vault roles & AWS role, populate fixed SSH/API allowlists, pin and publish New API/CPA/LiteLLM artifacts, install and audit CPA JWT auth-gate, deploy real nodes, complete manual OAuth logins, create New API channels, and execute full smoke tests.

---

## 11. Future Cloud-Native and Serverless Evolution (Non-v1 Runtime Path)

This section documents future evolution options only. Cloudflare Worker/Pages, GCP Cloud Run, and Supabase are not part of v1 and must not replace v1's Caddy, persistent host processes, or PostgreSQL constraints.

When scaling beyond a single VPS, the guiding principle is: **move everything except CPA onto Serverless cloud-native infrastructure; keep CPA on dedicated VPS execution nodes.**

### 1. Modern Split Topology
```
                                     [ User Clients (IDE / Web / Developers) ]
                                                    │
                                                    │ HTTPS
                                                    ▼
                     ┌─────────────────────────────────────────────────────────────┐
                     │                 Cloudflare Edge Hosting Layer               │
                     │  - Cloudflare Pages: Hosts "Token Quota Analytics" Web UI   │
                     │  - Cloudflare Workers: Edge API gateway, precheck, cache    │
                     └──────────────────────────────┬──────────────────────────────┘
                                                    │ mTLS / Internal Signature
                                                    ▼
                     ┌─────────────────────────────────────────────────────────────┐
                     │              GCP Cloud Run (Serverless Gateway)             │
                     │  - Runs New API (containerized), scale-to-zero enabled      │
                     │  - Stable model alias map (codex-main, claude-main, grok)   │
                     │  - Native protocol proxy (/v1/responses, /messages, /chat)  │
                     │  - Secrets: GCP Secret Manager / Vault                      │
                     └───────────────┬─────────────────────────────┬───────────────┘
                                     │                             │
                                     │ PostgreSQL pool             │ WireGuard / encrypted tunnel
                                     ▼                             ▼
   ┌───────────────────────────────────────────────┐     ┌─────────────────────────────────────┐
   │         Supabase Cloud (Free Tier)            │     │     Dedicated VPS Exec Node (CPA)   │
   │  - Managed PostgreSQL (replaces local SQLite) │     │  - Must stay resident on VPS        │
   │  - Token quotas, 7d rolling & cache metrics   │     │  - 1:1:1:1 isolation (1 acct/inst)  │
   │  - Row Level Security (RLS) & REST API        │     │  - Encrypted local auth + dyn JWT   │
   │  - Direct read queries for Cloudflare Pages   │     │  - Private bind only; zero exposure │
   └───────────────────────────────────────────────┘     └─────────────────────────────────────┘
```

### 2. Component Positioning and Advantages
1. **Frontend display: Cloudflare Pages**
   - Hosts the interactive "Token Quota Analytics" console as a static SPA.
   - Global edge CDN delivery, instant loads, attack-resilient, zero server maintenance.
2. **Edge scheduling & protection: Cloudflare Workers**
   - Handles unified ingress auth and request forwarding.
   - Pre-validates client API key formats, enforces rate limiting, and handles CORS automatically.
3. **Core gateway layer: GCP Cloud Run**
   - Runs containerized New API instead of a manually maintained VPS process.
   - Autoscaling with scale-to-zero—zero compute charges during idle overnight windows.
   - Native Google Secret Manager integration with managed HA HTTPS endpoints.
4. **Unified state & database: Supabase Cloud (Free Tier)**
   - Provides 500 MB free managed PostgreSQL with PgBouncer pooling, eliminating local SQLite locking and single-node limits.
   - Built-in RLS and auto-generated REST APIs let the frontend pull token usage reports securely.
5. **Account execution layer: Dedicated VPS / Spot instances for CPA**
   - Upstream provider (OpenAI/Claude/Grok) OAuth login, refresh handshakes, and CLI processes require native networking and persistent processes.
   - Acts purely as a private upstream adapter, completely invisible to the public internet.

---

## 12. v1 Factual Model and Future Evolution Boundaries

The cloud-native topology below is strictly a future split reference; the factual v1 topology remains `Caddy → New API → CPA` and `Caddy → LiteLLM`, with Caddy as the sole public HTTPS entrypoint.

The AI aggregator establishes a strict two-plane decoupling between the Credential Plane (Vault) and Declarative Plane (GitOps), paired at runtime with an Edge Routing Engine and an Account Execution Engine.

### 1. Overall Architecture Topology
```
                                     [ User Clients (IDE / Web / Developers) ]
                                                    │
                                                    │ HTTPS: https://ai.svc.plus
                                                    ▼
                     ┌─────────────────────────────────────────────────────────────┐
                     │                 Cloudflare Edge Routing Engine              │
                     │  - Cloudflare Pages: Hosts "Token Quota Analytics" Web UI   │
                     │  - Cloudflare Workers: Edge API gateway, precheck, cache    │
                     └──────────────────────────────┬──────────────────────────────┘
                                                    │ mTLS / Internal Signature
                                                    ▼
                     ┌─────────────────────────────────────────────────────────────┐
                     │              GCP Cloud Run (Serverless Gateway)             │
                     │  - Runs New API (containerized), scale-to-zero enabled      │
                     │  - Stable model alias map (codex-main, claude-main, grok)   │
                     │  - Native protocol proxy (/v1/responses, /messages, /chat)  │
                     │  - Secrets: GCP Secret Manager / Vault                      │
                     └───────────────┬─────────────────────────────┬───────────────┘
                                     │                             │
                                     │ PostgreSQL pool             │ WireGuard / encrypted tunnel
                                     ▼                             ▼
   ┌───────────────────────────────────────────────┐     ┌─────────────────────────────────────┐
   │         Supabase Cloud (Free Tier)            │     │   VPS Account Exec Engine (CPA)     │
   │  - Managed PostgreSQL (replaces local SQLite) │     │  - Must stay resident on VPS        │
   │  - Token quotas, 7d rolling & cache metrics   │     │  - 1:1:1:1 isolation (1 acct/inst)  │
   │  - Row Level Security (RLS) & REST API        │     │  - Encrypted local auth + dyn JWT   │
   │  - Direct read queries for Cloudflare Pages   │     │  - Private bind only; zero exposure │
   └───────────────────────────────────────────────┘     └─────────────────────────────────────┘
```

### 2. Two-Plane Responsibility Matrix
| Plane | Repo / Infra | Core Responsibility | Absolute Security Redline |
| :--- | :--- | :--- | :--- |
| **Declarative Plane**<br>(GitOps Plane) | `gitops/` repo | Desired topology state, `node_ref`, listening ports, stable model maps, domain route rules, artifact checksums | **No token, password, OAuth bundle, or private key may ever enter Git!** Not even in UAT. |
| **Credential Plane** | `https://vault.svc.plus` + CPA encrypted local dir | Vault stores only Gateway/DB/official Provider API credentials; each CPA node holds its own OAuth locally | **Vault never stores CPA OAuth or client tokens; Gateway secrets live only in `/run` `tmpfs`; CPA auth dirs are per-instance isolated and encrypted.** |

### 3. Dual-Engine Mapping and Data Flow
- **Engine 1: Edge Routing Engine**
  - Composed of **Cloudflare Pages + Cloudflare Workers + GCP Cloud Run / VPS Caddy**.
  - Responsibility: domain binding (`ai.svc.plus`), static asset delivery, client API key format checks, rate limiting, abuse defense, and model alias routing.
  - Data flow: Worker forwards API traffic losslessly to New API while the static dashboard queries Supabase directly using a read-only anon key for usage charts.
- **Engine 2: Account Execution Engine**
  - Composed of **CLIProxyAPI (CPA) instances + CodeAgent CLI on VPS hosts**.
  - Responsibility: low-level protocol adapter and account pool manager for OpenAI/Codex, Anthropic/Claude, and xAI/Grok.
  - Data flow: CPA reads credentials from its node-encrypted `auth/` dir and talks to upstream providers; New API signs short-lived instance-scoped JWTs with the Vault private key, verified by CPA via public key only, completely hidden on the private network with zero public admin ports.

---

## 13. Delivery Loop and Current Status

Fixed delivery order:

1. Commit doc/config changes across `knowledge`, `gitops`, `playbooks`, Terraform contracts, and `toolkit` first.
2. Run YAML, Vault ref, CPA matrix, Terraform, Ansible, Caddy template, and secret scans during PR checks.
3. After merge, auto-create AWS ARM64 Spot UAT only when `AI_AGGREGATOR_UAT_ENABLED=true` is explicitly set and AWS/Vault/OIDC vars are configured.
4. UAT uses local Terraform state and runs `destroy` on pipeline completion or failure; instances also self-terminate within 60 minutes.
5. CPA OAuth login must be performed manually; confirm local encrypted auth, New API channels, and protocol smoke tests before enabling providers—no Vault writebacks.
6. Prod runs only via manual Ansible trigger in a protected environment against existing persistent nodes—never Terraform create, replace, or destroy.

Current local implementation status:

- Completed: non-sensitive contracts across all four repos, systemd/Caddy/Vault-inject templates, single-account CPA matrix, AWS Spot UAT contract, Vultr/GCP adapter contracts, manifest validator, and pipeline skeleton.
- Not yet claimed complete: green remote PR/CI, live UAT creation, Vault role setup, artifact SHA-256 pinning, private-mesh connectivity, OAuth logins, New API channel init, protocol checks, and backup/restore acceptance.
- On failure: preserve the previous Caddy config first; roll back by restoring the prior template and channel declarations, running `caddy validate`, reloading, and switching ingress back to the original LiteLLM upstream if needed.
