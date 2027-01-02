---
title: "OIDC-First Multi-Cloud Unified IAM Architecture & ZITADEL v4 Capacity Baseline Whitepaper"
description: "Captures the live ZITADEL v4 resource baseline on single-node prod-k3s-v6 (2 vCPU / 3.8 GiB RAM), Cloud Run Mode A pre-promotion canary policy, the OIDC-First unified login matrix across self-hosted apps, Cloudflare Zero Trust Access Free, multi-cloud consoles and workloads, the Phase-1 /saml/v2 block boundary, the 3-repo shipyard-platform ownership contract with canonical Vault KV v2 paths, and unified macOS CLI access via a Vault OIDC CLI hub and zero-disk-secret iam-cli wrapper."
entity: open-platform
doc_type: whitepaper
lang: en
slug: oidc-first-multicloud-iam-and-zitadel-capacity-whitepaper
translationKey: oidc-first-multicloud-iam-and-zitadel-capacity-whitepaper
status: published
updated: 2027-01-02
date: 2027-01-02
author: Haitao Pan / XWork Technologies LLC
category: reference
tags:
  - zitadel
  - oidc
  - iam
  - cloudflare-zero-trust
  - cloud-run
  - capacity-planning
  - k3s
  - vault
  - gitops
  - shipyard-platform
  - macos-cli
---

# OIDC-First Multi-Cloud Unified IAM Architecture & ZITADEL v4 Capacity Baseline Whitepaper

> **Author**: Haitao Pan / XWork Technologies LLC  
> **Target Repositories**: `shipyard-platform/gitops`, `shipyard-platform/iac_modules`, `shipyard-platform/playbooks`, `ai-workspace-xstream/XConnect-Gateway`, `shipyard-kit/knowledge`  
> **Core Baseline**: ZITADEL `v4.19.3` (single-node `prod-k3s-v6`, `2 vCPU / 3.8 GiB RAM`), Cloudflare Zero Trust Access Free (≤ 50 users), Cloud Run Mode A (`xworktech-canary`), HashiCorp Vault KV v2

Related documents: [Multi-Cloud Three-Tier Permissions, IAM, Vault, and Shared CMDB Security Whitepaper](multi-cloud-iam-vault-cmdb-security-whitepaper.md), [Shipyard Core + Edge / Fluxgate / MCP Whitepaper](shipyard-next-core-edge-fluxgate-mcp-whitepaper.md), [Feature Environments, Traffic Lanes & Progressive Delivery Whitepaper](feature-environments-traffic-lanes-k3s-whitepaper.md), and [Hybrid Serverless Zero-Cost Failover](hybrid-serverless-zero-cost-failover.md).

---

## Executive Summary

This whitepaper records four authoritative baselines and governance contracts for the production unified identity stack:

1. **Capacity & Resource Consumption Baseline**: ZITADEL v4 runs on single-node `prod-k3s-v6` (`2 vCPU / 3.8 GiB RAM`) at a steady-state footprint of only **`29m CPU / 222Mi RAM`**. Steady state is stable; the primary operational risk is the **upgrade / rolling surge peak**. We mitigate this via **Cloud Run Mode A pre-promotion verification** and an optional future **`-107Mi` Cloudflare Workers/Pages offload** for stateless `zitadel-login`.
2. **OIDC-First Unified Identity Architecture**: Workforce and application logins default to **OIDC Authorization Code + PKCE (`S256`)**; machine, CI, and AI agent workloads default to **OIDC JWT** (Vault JWT auth, GCP WIF, AWS `AssumeRoleWithWebIdentity`, LiteLLM JWT). SAML 2.0, Vault API tokens, and **Passkey + MFA** are used only where vendor plans or capabilities require them. In Phase 1, `prod-iam-hybrid` intentionally blocks `/saml/v2` (`404`) to minimize public attack surface.
3. **`shipyard-platform` Three-Repo Ownership & Vault KV Contract**: Declarative topology (`gitops`), cloud/edge IaC (`iac_modules`), host/Vault runtime execution (`playbooks`), and the pure-stdlib Go binary extension (`XConnect-Gateway`) are strictly separated — ensuring **zero secrets in Git, zero hardcoded environments in execution layers, and end-to-end aligned Vault KV v2 paths**.
4. **Unified macOS CLI Access**: Uses **`vault login -method=oidc` as the local CLI authentication hub**, paired with the non-sensitive wrapper `~/.local/bin/iam-cli` that injects short-lived STS / GCP / Vault KV v2 credentials strictly into ephemeral child process environments for **zero-disk-secret CLI execution**.

---

## 1. Capacity & Resource Consumption Baseline (ZITADEL v4 on `prod-k3s-v6`)

### 1.1 Live Workload Metrics & Memory Bounds

The production identity control plane runs on single-node `prod-k3s-v6` (`2 vCPU / 3.8 GiB RAM`). Explicit runtime memory limits on both the Go core and the decoupled MIT login UI keep steady-state consumption below 250MiB:

| Workload | Live CPU | Live RAM | Requests (CPU / RAM) | Limits (CPU / RAM) | Runtime Memory Guard |
| --- | --- | --- | --- | --- | --- |
| `zitadel-primary` | `16m` | `115Mi` | `50m / 160Mi` | `500m / 256Mi` | `GOMEMLIMIT=200MiB` |
| `zitadel-login-primary` | `13m` | `107Mi` | `25m / 128Mi` | `300m / 256Mi` | `NODE_OPTIONS=--max-old-space-size=160` |
| **Steady-State Total** | **`29m`** | **`222Mi`** | **`75m / 288Mi`** | **`800m / 512Mi`** | — |

### 1.2 Node Headroom & Upgrade Surge Risk Analysis

| Node Metric | Observed Baseline | Risk Assessment |
| --- | --- | --- |
| CPU Utilization | `820m / 2000m` (`41%`) | Healthy headroom; not the bottleneck |
| RAM Utilization | `2896Mi / ~3.8Gi` (`73%`) | Stable at rest, tight for bursts |
| Available Physical RAM | `~550Mi` | Limited room for concurrent surge pods |
| Swap Utilization | `600Mi / 1.5Gi` | Swap buffer already partially engaged |
| Memory Limits Overcommit | `160%` | Vulnerable during concurrent rollouts / jobs |

**Key Finding**: Single-node `prod-k3s-v6` is **stable in steady state** (`29m CPU / 222Mi RAM` combined). The primary risk is **upgrade and rolling surge peaks**:

- An in-cluster canary or surge Pod adds **`+120~200Mi` RAM**;
- A chart upgrade `setupJob` (DB migration / initialization) can spike up to **`384Mi` RAM**;
- With only `~550Mi` available physical RAM and `160%` memory-limit overcommit, concurrent surge pods plus `setupJob` risk memory thrashing or `OOMKilled` events.

### 1.3 Mitigation & Release Policy

1. **Cloud Run Mode A Pre-Promotion Canary Gate (Primary Policy)**
   - Before promoting immutable image digests to VPS / K3s Pods on `prod-k3s-v6`, offload grayscale/canary verification to **Cloud Run Mode A** (`xworktech-canary`):
     - Scaling bounds: `minScale=0, maxScale=1` (zero idle cost and zero VPS RAM contention);
     - After verification and promotion, enforce **zero residual** across both planes via `verify_canary_cleanup.py`:
       - **K3s / Flagger plane**: every Flagger `Canary` reports `status.phase == "Succeeded"` with `status.canaryWeight == 0`, and its target `Deployment` has `spec.replicas == 0` and `status.readyReplicas == 0`;
       - **Cloud Run plane**: zero managed `canary-*` services (labeled `managed-by=canary-offloader`) remain for the released service/SHA, and zero orphaned services exceed `ttl-expires-at` or the **`90-minute`** hard ceiling (`hard_ceiling_minutes`).
   - Only after Cloud Run Mode A passes cleanly and dual-plane cleanup returns zero residuals may the immutable digest be promoted to `prod-k3s-v6`.

2. **Optional Future Offload: Stateless `zitadel-login` to Cloudflare Edge (`-107Mi`)**
   - `zitadel-login` is a stateless MIT-licensed Next.js application (`apps/login`) communicating strictly over HTTP/OIDC APIs with `zitadel-primary`.
   - If host RAM pressure increases further, offloading `zitadel-login` to **Cloudflare Workers / Pages** via FluxGate `cf_iam_edge` recovers **`~107Mi`** of resident RAM on `prod-k3s-v6` and eliminates its Node.js rolling surge peak.

```mermaid
flowchart LR
    Commit["Merge & Immutable Build\n(Digest Pinned)"] --> Canary["Cloud Run Mode A Pre-Promotion\nxworktech-canary (minScale=0, maxScale=1)"]
    Canary --> Gate["Dual-Plane Cleanup Gate\nverify_canary_cleanup.py\n(Flagger 0 replicas + no stale canary-* svc)"]
    Gate -->|"PASS"| Promote["GitOps Digest Promotion\nprod-k3s-v6 (steady 29m / 222Mi)"]
    Gate -->|"FAIL"| Block["Block Promotion & Reap Canary"]
    Promote -. "Optional Future Offload (-107Mi)" .-> Edge["Cloudflare Workers / Pages\n(FluxGate cf_iam_edge)"]
```

---

## 2. OIDC-First Unified Identity & Centralized Login Architecture

### 2.1 Core Principles

- **Workforce & Application Login**: Default to **OIDC Authorization Code + PKCE (`S256`)**; fall back to SAML 2.0 only where the vendor does not offer OIDC on our tier.
- **Workload / CI / AI Agent Auth**: Default to keyless **OIDC JWT** federation (Vault JWT auth, GCP WIF, AWS `AssumeRoleWithWebIdentity`, LiteLLM JWT); retain least-privilege Vault-managed API tokens only where workload federation is unavailable.
- **No Fragile Proxy Hacks for Plan-Gated Dashboards**: SaaS control planes that gate SSO behind Enterprise plans are explicitly excluded from ZITADEL federation and governed via **Passkey (WebAuthn) + MFA + Vault-escrowed recovery codes** alongside OIDC-backed CI automation.
- **Zero Secrets in Git**: Client secrets, signing keys, PATs, and API tokens live exclusively in HashiCorp Vault.

### 2.2 Full Feasibility & Protocol Matrix

| Layer | Platform / System | Human / App Login Protocol | Workload / CI Auth Protocol | Callback URI / Integration Notes | Phase |
| --- | --- | --- | --- | --- | --- |
| **Self-Hosted** | `accounts.svc.plus` | OIDC (plus Phase-1 external IdP) | — | `https://accounts.svc.plus/api/auth/oauth/zitadel/callback`; as external IdP serves `/.well-known/openid-configuration`, `/oauth/authorize`, `/oauth/token`, `/oauth/userinfo` | Phase 1 |
| **Self-Hosted** | `console.svc.plus` | OIDC (Code + PKCE) | — | `https://console.svc.plus/api/auth/callback/zitadel` | Phase 1 |
| **Self-Hosted** | Grafana (`grafana.svc.plus`) | OIDC Generic OAuth | — | `https://grafana.svc.plus/login/generic_oauth`; role mapping via `urn:zitadel:iam:org:project:roles` | Phase 1 |
| **Self-Hosted** | HashiCorp Vault UI (`vault.svc.plus`) | OIDC (`auth/zitadel-oidc`) | OIDC JWT (`auth/jwt-zitadel`) | UI: `https://vault.svc.plus/ui/vault/auth/zitadel-oidc/oidc/callback`; CLI: `http://localhost:8250/oidc/callback`; role `zitadel-oidc-platform-admin` | Phase 1 |
| **Self-Hosted** | LiteLLM AI Gateway (`ai.svc.plus`) | — | OIDC JWT / PAT | JWKS: `https://iam.svc.plus/oauth/v2/keys`; ZITADEL Action `flattenPlatformClaims` emits `ai_tier`, `quota_bucket`, `roles` | Phase 1 |
| **Self-Hosted** | XWorkmate | OIDC (Code + PKCE) | OIDC JWT / Session | Aligned with the `svc-plus-platform` ZITADEL Project and role claims | Phase 1 |
| **Edge Zero Trust** | Cloudflare Zero Trust Access Free (≤ 50 users) | Generic OIDC IdP | CF Access Service Tokens | Org `curly-haze-db75.cloudflareaccess.com`; callback `https://curly-haze-db75.cloudflareaccess.com/cdn-cgi/access/callback`; protects `xconnect-gw.svc.plus` and similar self-hosted origins | Phase 1 |
| **Multi-Cloud** | Vultr | OIDC SSO | Vault API Token | `https://console.vultr.com/openid/`; API automation stays on Vault API tokens | Phase 2 (human) / Ongoing (API) |
| **Multi-Cloud** | GCP | Workforce OIDC | Workload OIDC (WIF) | Issuer `https://iam.svc.plus`, JWKS `https://iam.svc.plus/oauth/v2/keys` | Phase 2 |
| **Multi-Cloud** | AWS | SAML 2.0 (IAM Identity Center) | Workload OIDC (`AssumeRoleWithWebIdentity`) | Account workforce SSO is SAML-only; workloads authenticate directly via IAM OIDC Provider | Phase 2 (Workload) / Phase 3 (SAML) |
| **Multi-Cloud** | Linode (Akamai) | SAML 2.0 | Vault API Token | Cloud Manager SSO is SAML-only; API calls use Vault-managed tokens | Phase 3 (SAML) / Ongoing (API) |
| **Multi-Cloud** | UCloud Global | SAML 2.0 | Vault API Token | IAM sub-user SSO is SAML 2.0; API calls use Vault-managed tokens | Phase 3 (SAML) / Ongoing (API) |
| **Plan-Gated Exception** | Cloudflare Dashboard (non-Enterprise) | **Passkey + MFA + Vault recovery codes** | Scoped API Token (Vault) | Free/Standard includes Generic OIDC for Zero Trust *Access*, while Dashboard SSO requires Enterprise | Standing policy |
| **Plan-Gated Exception** | GitHub Organization (non-Enterprise) | **Passkey + MFA** | GitHub Actions OIDC JWT | Org SAML/OIDC SSO requires Enterprise Cloud; CI avoids static PATs in favor of OIDC JWT | Standing policy |

### 2.3 Routing Security Note: `/saml/v2` Blocked (`404`) in Phase 1

In the `prod-iam-hybrid` ingress routing contract, Phase 1 **intentionally blocks `/saml/v2` with HTTP `404`**:

1. **Attack-surface discipline**: prevents exposing SAML XML parsing and assertion endpoints before certificate rotation, metadata auditing, and tenant allowlists are finalized;
2. **Zero impact on OIDC-First**: every Phase-1 and Phase-2 integration (self-hosted apps, Cloudflare Zero Trust Access Free, Vault OIDC/JWT, LiteLLM, Vultr OIDC, GCP/AWS Workload OIDC) relies strictly on `/oauth/v2/*` and `/oidc/v1/*`.

SAML 2.0 cloud consoles (AWS IAM Identity Center, Linode Cloud Manager, UCloud Global) wait until `/saml/v2` is explicitly opened in Phase 3.

### 2.4 Three-Phase Rollout Roadmap

```mermaid
flowchart LR
    P1["Phase 1: Pure OIDC Core Loop\n• accounts.svc.plus external IdP\n• console / grafana / vault / LiteLLM\n• Cloudflare Zero Trust Access Free\n• XConnect-Gateway CF Access ext\n• /saml/v2 blocked (404)"]
    P2["Phase 2: Multi-Cloud OIDC & WIF\n• Vultr Workforce OIDC\n• GCP Workforce + Workload OIDC\n• AWS Workload OIDC\n  (AssumeRoleWithWebIdentity)"]
    P3["Phase 3: Optional SAML & Governance\n• Open /saml/v2 on prod-iam-hybrid\n• AWS / Linode / UCloud SAML SSO\n• Ongoing Passkey + Vault/OIDC\n  governance for non-SSO dashboards"]
    P1 --> P2 --> P3
```

- **Phase 1 (Pure OIDC Core Loop)**:
  - Set `DefaultInstance.LoginPolicy.AllowExternalIdp: true` in ZITADEL and bind `accounts.svc.plus` as an external Generic OIDC IdP with fail-closed grayscale gating (`admin@svc.plus`, `@svc.plus`, or internal roles);
  - Connect `accounts`, `console`, `grafana`, `vault` (`auth/zitadel-oidc` + `auth/jwt-zitadel`), and LiteLLM (`ai.svc.plus`);
  - Enable Cloudflare Zero Trust Access Free (`curly-haze-db75.cloudflareaccess.com`) Generic OIDC IdP, plus the `xconnect-gateway-prod` Access app and Service Token;
  - Live smoke-test checks: verify ZITADEL `v4.19.3` accepts `EdDSA` (Ed25519) `id_token` signing against `accounts.svc.plus/.well-known/jwks.json`; if enabling `is_auto_creation=true` without a pre-creation Action, evaluate adding `given_name` / `family_name` claims.
- **Phase 2 (Multi-Cloud OIDC & Workload Federation)**:
  - Onboard Vultr console OIDC SSO (`https://console.vultr.com/openid/`);
  - Configure GCP Workforce and Workload Identity Federation (keyless automation);
  - Configure AWS IAM OIDC Identity Provider with `sts:AssumeRoleWithWebIdentity` trust policies.
- **Phase 3 (Optional SAML 2.0 & Standing Governance)**:
  - Explicitly open `/saml/v2` on `prod-iam-hybrid` once SAML audit and certificate management are complete;
  - Onboard AWS IAM Identity Center, Linode (Akamai), and UCloud Global SAML 2.0 workforce consoles;
  - Maintain Passkey + MFA + Vault recovery codes + GitHub Actions OIDC JWT governance for non-Enterprise dashboards.

---

## 3. `shipyard-platform` Three-Repo Governance & Vault KV Path Contract

All OIDC-First IAM and Cloudflare Zero Trust Access configurations enforce strict ownership separation across repositories — plaintext topology, IaC, host runtime execution, and binary capabilities never leak across boundaries.

### 3.1 Four-Repository Ownership Matrix

| Repository | Authoritative Responsibility | Key Paths / Modules | Forbidden Practices |
| --- | --- | --- | --- |
| `shipyard-platform/gitops` | Plaintext desired declarations and non-sensitive Vault KV path references only | `resources/svc.plus/prod/iam/identity-integrations.yaml`<br>`resources/svc.plus/prod/cloudflare/zero-trust-access.yaml`<br>`security/vault/roles/*.yaml` | No secrets, tokens, private keys, or Terraform/Ansible execution code |
| `shipyard-platform/iac_modules` | Reusable cloud/edge Terraform/OpenTofu modules (Cloudflare Zero Trust Access Free Generic OIDC IdP, Access Apps, Policies, Service Tokens) | `terraform-hcl-standard/modules/cloudflare-zero-trust-access-oidc/` (`cloudflare ~> 5.0`)<br>`scripts/pipeline/cloudflare-zero-trust-access.py` (offline validator & non-sensitive tfvars export) | No hardcoded envs, domains, account IDs, or default secrets; secret outputs isolated as `sensitive = true` |
| `shipyard-platform/playbooks` | Host/runtime execution and Vault auth mount/role reconciliation | `deploy_xconnect_gateway.yml` / `roles/vhosts/xconnect_gateway/` (`0600` `cf-access.env`, `no_log: true`, never touches `state.json`)<br>`roles/vhosts/vault_config_executor/` (`oidc_jwt_auth` for `zitadel-oidc` / `jwt-zitadel`)<br>`roles/vhosts/vault_zitadel_bootstrap/files/setup-vault-zitadel.sh` | No hardcoded prod domains or Vault paths in defaults; no inline plaintext secrets or stdout leakage |
| `ai-workspace-xstream/XConnect-Gateway` | Pure Go stdlib binary extension (`go.mod` unchanged) | `internal/cfaccess` (HTTPS-only outbound Service Token `WrapRoundTripper` that strips headers on HTTP downgrade or cross-host redirect; inbound RS256 JWKS middleware with fail-closed `401`)<br>`internal/gateway`, `internal/relay/http.go`, `cmd/xconnect-gateway` | No hardcoded domains/accounts/secrets; never persist `CF-Access-Client-Secret` in `state.json` |

### 3.2 Canonical Vault KV v2 Paths (Paths & Key Names Only — Zero Values)

| Consumer | Vault KV v2 Path (`kv/data/...`) | Expected Secret Keys (never committed) | Aligned Repos |
| --- | --- | --- | --- |
| Cloudflare Zero Trust Access Generic OIDC IdP (`iam.svc.plus`) | `kv/data/iam/prod/cloudflare-access/workforce` | `client_id`, `client_secret` | `gitops`, `iac_modules` |
| XConnect-Gateway Cloudflare Access Service Token | `kv/data/prod/xconnect-gateway/cf-access` | `CF_ACCESS_CLIENT_ID`, `CF_ACCESS_CLIENT_SECRET` | `gitops`, `iac_modules`, `playbooks`, `XConnect-Gateway` |
| Vault Workforce OIDC (`auth/zitadel-oidc`) | `kv/data/iam/prod/vault/workforce/workforce` | `client_id`, `client_secret` | `gitops`, `playbooks` |
| ZITADEL Runtime Core Secrets | `kv/data/prod/iam/runtime` | Read at runtime via ESO / Ansible only (no plaintext values in Git) | `gitops`, `playbooks` |

> **Note**: `resources/svc.plus/prod/iam/identity-integrations.yaml` lists logical secret refs (such as `kv/iam/prod/vault/workforce/workforce` and `kv/iam/prod/cloudflare-access/workforce/workforce`), while Terraform KV v2 lookups, ESO, and Ansible (`vault_config_executor` / `cf_access.yml`) consistently read from KV v2 data-plane paths under `kv/data/...`. Actual secret values exist solely inside Vault and are never placed in Git commits, PR bodies, Ansible stdout, or knowledge docs.

### 3.3 Follow-Up Rollout Items (Non-Blocking)

1. **`web-saas-prod` env & feature-flag wiring**: wire `ZITADEL_*`, `FLAGD_OFREP_URL`, and `OIDC_PROVIDER_*` into `gitops/services/prod-k3s-v6/web-saas-prod/` and migrate the flag backend setting when ready.
2. **ZITADEL Generic OIDC live smoke test**: confirm `v4.19.3` accepts `EdDSA` `id_token` signing from `accounts.svc.plus`, and check `given_name`/`family_name` claim handling if `is_auto_creation=true` is enabled.
3. **PROD Grafana & Vault ESO alignment**: align Grafana `root_url` (`https://grafana.svc.plus/login/generic_oauth`) and declare the `prod-k3s-v6-web-saas-secrets-reader` and `prod-k3s-v6-grafana-admin-reader` policies in `security/vault/`.
4. **Live control-plane steps**: create ZITADEL Console apps and the `flattenPlatformClaims` Action, seed the Vault KV v2 keys above, then run `iac_modules` and `playbooks` reconciliation.

---

## 4. Unified macOS CLI Access Planning & Practice

For operator and developer macOS workstations, CLI authentication consolidates behind a **Vault OIDC CLI hub**, eliminating long-lived plaintext tokens and static credentials in `~/.zshrc`, `~/.aws/credentials`, `.env` files, or local scripts.

### 4.1 Architecture: `vault login -method=oidc` Hub + `iam-cli` Zero-Disk-Secret Execution

```mermaid
flowchart LR
    Dev["macOS Developer / Operator"] --> Login["iam-cli login\nvault login -method=oidc\n-path=zitadel-oidc role=zitadel-oidc-platform-admin\n(callback http://localhost:8250/oidc/callback)"]
    Login --> IdP["ZITADEL (https://iam.svc.plus)\nOIDC Code + PKCE"]
    IdP --> Vault["HashiCorp Vault\n(https://vault.svc.plus)"]
    Vault --> Exec["iam-cli exec <provider> -- <cmd...>\nEphemeral child-process env injection only\n(zero disk write · no secret echo)"]
    Exec --> CLIs["Target CLI Execution\nvault / gcloud / aws / kubectl / terraform\ncf / wrangler / gh / linode-cli / vultr-cli / ucloud"]
    Dev --> CFLogin["iam-cli cf-login <hostname>\ncloudflared access login https://<hostname>"]
    CFLogin --> CFAccess["Cloudflare Zero Trust Access Free\ncurly-haze-db75.cloudflareaccess.com"]
```

- **Wrapper entry point**: Ansible renders the non-sensitive executable `~/.local/bin/iam-cli` (`0755`) exposing four standard subcommands:
  - `iam-cli login`: runs `vault login -method=oidc -path=<mount> role=<role>` via `http://localhost:8250/oidc/callback`;
  - `iam-cli exec <provider> -- <cmd...>`: fetches short-lived Vault STS / GCP tokens or KV v2 credentials strictly into the **ephemeral child process environment** for `<cmd...>`, never writing secrets to `~/.zshrc`, `~/.aws/credentials`, or disk and never echoing secret values;
  - `iam-cli cf-login <hostname>`: runs `cloudflared access login https://<hostname>` backed by Cloudflare Zero Trust Access Free and the ZITADEL Generic OIDC IdP;
  - `iam-cli status`: checks installed CLI availability and Vault token TTL without printing token values.

### 4.2 macOS Workstation CLI Inventory & Per-CLI Auth Matrix

**Installed (observed baseline)**: `vault`, `gcloud`, `aws`, `gh`, `kubectl`, `helm`, `flux`, `terraform`, `ansible`, `wrangler`, `cf`, `linode-cli`  
**Optional (installable via Homebrew)**: `cloudflared`, `vultr-cli`, `ucloud`

| CLI Tool | Host Status | Auth Mode | Credential / Session Source (Zero Secrets in Git) | Notes |
| --- | --- | --- | --- | --- |
| `vault` | Installed | OIDC CLI login (auth hub) | `https://vault.svc.plus` (`auth/zitadel-oidc`, role `zitadel-oidc-platform-admin`) | Callback `http://localhost:8250/oidc/callback` |
| `gcloud` | Installed | Workforce OIDC / short-lived Vault token | `iam-cli exec gcloud -- ...` (WIF or Vault GCP secrets token) | Aligns with Phase-2 GCP WIF |
| `aws` | Installed | Vault STS / OIDC federation | `iam-cli exec aws -- ...` (ephemeral `AWS_ACCESS_KEY_ID`/`SECRET`/`SESSION_TOKEN`) | No static `~/.aws/credentials` |
| `cf` / `wrangler` | Installed | Scoped Vault API token | `iam-cli exec cloudflare -- ...` (`kv/data/CICD/prod/cloudflare`) | Ephemeral child-process env only |
| `cloudflared` | Optional (Brew) | Cloudflare Zero Trust Access OIDC | `iam-cli cf-login <hostname>` (`curly-haze-db75.cloudflareaccess.com`) | Pairs with CLI-compatible Access app flags in `iac_modules` |
| `gh` | Installed | Passkey + MFA (human) / OIDC (CI) | Local keychain session or `iam-cli exec`; CI uses GitHub Actions OIDC JWT | No fragile proxy hacks on non-Enterprise plans |
| `kubectl` / `helm` / `flux` | Installed | OIDC / short-lived kubeconfig or Zero Trust entry | Operated with short-lived Vault-backed credentials | No cluster credentials in Git |
| `linode-cli` | Installed | Vault API token | `iam-cli exec linode -- ...` (`kv/data/CICD/prod/akamai-cloud/linode`) | Console SSO waits for Phase-3 SAML |
| `vultr-cli` | Optional (Brew) | Vault API token | `iam-cli exec vultr -- ...` (`kv/data/CICD/prod/vultr`) | Console SSO moves to Phase-2 OIDC |
| `ucloud` | Optional (Brew) | Vault API token | `iam-cli exec ucloud -- ...` (`kv/data/CICD/prod/ucloud/project`) | Console SSO waits for Phase-3 SAML |
| `terraform` | Installed | Vault dynamic / ephemeral env | `iam-cli exec <cloud> -- terraform ...` | Never put credentials in `.tfvars` or state |
| `ansible` | Installed | Runtime Vault lookup (`no_log: true`) | Fetches from Vault KV v2 at runtime, renders `0600` target files | Never print secrets to stdout |

### 4.3 `shipyard-platform` Three-Repo Ownership Mapping (macOS CLI Increment)

| Repository | macOS CLI Responsibility | Key Artifacts | Ownership Boundary |
| --- | --- | --- | --- |
| `shipyard-platform/gitops` | Plaintext CLI profile declarations & Vault KV/STS path refs | `resources/svc.plus/prod/iam/macos-cli-profiles.yaml`, `docs/iam-oidc-unification.md` (Section 9) | Zero secrets, zero execution scripts |
| `shipyard-platform/iac_modules` | Cloudflare Zero Trust Access Terraform compatibility for `cloudflared access login` | `terraform-hcl-standard/modules/cloudflare-zero-trust-access-oidc/` (`auto_redirect_to_identity`, `session_duration`, `app_launcher_visible`) | Zero hardcoded prod domains/account IDs/secrets |
| `shipyard-platform/playbooks` | macOS workstation bootstrap & `~/.local/bin/iam-cli` wrapper rendering | `bootstrap_macos_iam_cli.yml`, `roles/workstation/macos_iam_cli/` | No prod domains/Vault paths in defaults; zero secrets written to disk |
