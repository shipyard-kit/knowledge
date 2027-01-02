---
title: "ZITADEL v4 Zero-Fork Kernel, FluxGate Edge Proxy, and LiteLLM Multi-Cloud IAM Architecture Whitepaper"
description: Cloud-neutral unified identity, edge proxy, and AI gateway architecture for self-hosted and K3s hybrid deployments, covering ZITADEL v4.19.3 zero-fork and AGPL-3.0 licensing, kernel trimming and 256MiB memory bounds, FluxGate (Rust/Pingora) edge offload and CIDR access control, Helm/Flux/Flagger progressive delivery with DB upgrade guardrails, ZITADEL→Vault→LiteLLM JWT federation, and the 3-layer Identity/Secrets/CMDB security boundary.
entity: open-platform
doc_type: whitepaper
lang: en
slug: zitadel-fluxgate-litellm-multicloud-iam-whitepaper
translationKey: zitadel-fluxgate-litellm-multicloud-iam-whitepaper
status: published
updated: 2027-01-02
date: 2027-01-02
author: Haitao Pan / XWork Technologies LLC
category: reference
tags:
  - zitadel
  - agpl-3.0
  - fluxgate
  - pingora
  - litellm
  - vault
  - oidc
  - jwt
  - k3s
  - flagger
  - multi-cloud-iam
---

# ZITADEL v4 Zero-Fork Kernel, FluxGate Edge Proxy, and LiteLLM Multi-Cloud IAM Architecture Whitepaper

> **Author**: Haitao Pan / XWork Technologies LLC  
> **Target Repositories**: `fluxgate`, `playbooks`, `gitops`, `artifacts` (`open-platform` Helm Chart), `knowledge`  
> **Baseline Versions**: ZITADEL `v4.19.3` (official Helm chart `10.5.0`), LiteLLM `main-v1.65.0-stable`, FluxGate (Rust / Pingora), `open-platform` chart `v1.7.0` (`vault-zitadel` `v1.2.0` / `ai-gateway` `v1.1.0`), and standalone chart `standalone/zitadel` `v0.1.0` (independent `iam.svc.plus` `HelmRelease`)

Related documents: [Multi-Cloud Three-Tier Permissions, IAM, Vault, and Shared CMDB Security Whitepaper](multi-cloud-iam-vault-cmdb-security-whitepaper.md), [Shipyard Core + Edge / Fluxgate / MCP Whitepaper](shipyard-next-core-edge-fluxgate-mcp-whitepaper.md), and [ZITADEL Zero-Fork & LiteLLM IAM Guide](/blogs/en/01-id-security/zitadel-zero-fork-k3s-litellm-iam/).

---

## Summary and End-to-End Topology

When operating multi-product SaaS platforms, autonomous agents, and multi-cloud AI model pools side by side, the identity control plane must satisfy four hard constraints simultaneously: **zero copyleft license contamination**, **predictable memory footprints on 2C4G / lightweight K3s hosts**, **minimal public attack surface with edge offloading**, and **keyless multi-cloud federation with zero static AK/SK credentials**.

This whitepaper defines an end-to-end architecture spanning the edge to the AI inference gateway: **zero-fork ZITADEL v4.19.3** acts as the unified human/machine identity provider; **FluxGate (Rust/Pingora)** handles TLS, compression, `remote_ip` CIDR gating, and Cloudflare Pages/Worker frontend offloading; **HashiCorp Vault** brokers short-lived AWS STS / GCP WIF credentials via OIDC/JWT federation; and stateless JWTs drive **LiteLLM Phase 1** across a multi-cloud model pool.

```mermaid
flowchart TB
    subgraph Clients["Callers"]
        Human["Human Admin / Developer\n(Passkey / TOTP)"]
        Machine["Automation Agent / FinOps\n(ZITADEL Machine JWT)"]
        AIClient["AI Client / Workspace\n(/v1/* Bearer JWT)"]
    end

    subgraph Edge["FluxGate Edge Layer (Rust / Pingora)"]
        FG["FluxGate\nencode zstd gzip · remote_ip · header_up"]
        CF["CF Pages / Worker\n(Pure-frontend Login UI offload, weight 100)"]
        VPS["VPS Fallback Origin\n127.0.0.1:19081 (role fallback)"]
    end

    subgraph IAM["Identity Layer (ZITADEL v4.19.3 Zero-Fork)"]
        ZCore["zitadel-core (h2c :8080 / :19080)\nGOMEMLIMIT=200MiB · mem_limit 256m"]
        ZLogin["zitadel-login (MIT apps/login)\nNODE_OPTIONS=160MB · mem_limit 256m"]
        ZAction["Action: flattenPlatformClaims\nactor_type · roles · ai_tier · quota_bucket"]
        ZCore --> ZAction
    end

    subgraph Secrets["Secrets Layer (HashiCorp Vault)"]
        VAuth["OIDC / JWT Auth Roles\nzitadel-oidc-platform-admin\nzitadel-jwt-multicloud-iam-agent\nzitadel-jwt-finops-readonly-agent"]
        VKV["KV v2 Store\nkv/data/{sit,prod}/iam/runtime\nkv/data/{sit,prod}/ai-pool/*"]
        VBroker["Dynamic Credential Brokers\nAWS STS / GCP Token"]
        ESO["External Secrets Operator\n(K8s Workload Identity)"]
    end

    subgraph AIGW["AI Gateway Layer (LiteLLM Phase 1)"]
        LLM["LiteLLM :4000\nenable_jwt_auth: true\nleast-busy + cooldown"]
        Pool["Multi-Cloud Model Pool\n3x Google AI Pro · Codex Enterprise\nAWS Bedrock · GCP Vertex · Aliyun · DeepSeek"]
        LLM --> Pool
    end

    subgraph CMDB["Asset & Desired-State Layer"]
        GitOps["GitOps YAML Single Source of Truth\nFlux · HelmRelease · Flagger Canary\nShared CMDB Reconciliation"]
    end

    Human --> FG
    Machine --> FG
    AIClient --> FG
    FG -->|"@login_static / @login_app"| CF
    FG -. "fallback" .-> VPS
    FG -->|"@oidc_public (h2c)"| ZCore
    FG -->|"@admin_allowed (remote_ip)"| ZCore
    FG -->|"/v1/*"| LLM

    ZCore -->|"JWT / JWKS"| VAuth
    ZCore -->|"JWKS /oauth/v2/keys"| LLM
    VAuth --> VKV
    VAuth --> VBroker
    VKV --> ESO
    ESO --> ZCore
    ESO --> LLM
    GitOps -. "declarative governance & audit" .-> IAM
    GitOps -. "declarative governance & audit" .-> Secrets
    GitOps -. "declarative governance & audit" .-> AIGW
```

---

## 1. ZITADEL v4 Source-Level & AGPL-3.0 Licensing Analysis

### 1.1 Why Zero-Fork Plus Decoupled MIT `apps/login`

ZITADEL v4 core (`ghcr.io/zitadel/zitadel`) is licensed under **AGPL-3.0**. Under Section 13, anyone who modifies an AGPL-3.0 work and exposes it to users over a network must make the Corresponding Source of the modified version available to those users.

Crucially, ZITADEL v4 separates its end-user login UI (`apps/login`, published as `ghcr.io/zitadel/zitadel-login`, a Next.js application) into a standalone container licensed under **MIT**, communicating with the core strictly over documented Session / OIDC HTTP APIs.

| Strategy | Core Modification | Copyleft Risk | Upgrade & Security Overhead | Decision |
| --- | --- | --- | --- | --- |
| Fork Go core (`fork`) | Modifies EventStore / API / Console source | **High**: triggers AGPL-3.0 §13 source disclosure obligations | High: merge conflicts on every v4.x security release | **Forbidden** |
| Zero-fork upstream binary + `config.yaml` trimming | Unmodified upstream digest only | **Minimal**: proprietary services integrate only via standard OIDC/JWT/gRPC | Low: immutable digest bumps track upstream directly | **Adopted** |
| Standalone `apps/login` (MIT) | Custom login UX isolated in a separate container or offloaded to CF Pages | **None**: decoupled MIT frontend calls core APIs | Low: independent scaling and edge offload | **Adopted** |

### 1.2 Immutable Upstream Image Baselines

Both SIT and PROD pin immutable GHCR digests (public container digests, not secrets):

| Component | Repository & Digest |
| --- | --- |
| ZITADEL Core | `ghcr.io/zitadel/zitadel:v4.19.3@sha256:d8430210beea5319bce553a0e6ff77167e30633535c3e072938c6b675f3c115e` |
| ZITADEL Login v2 | `ghcr.io/zitadel/zitadel-login:v4.19.3@sha256:f4fb0eb8acb474e8abba0698dfb69b8b67e0856f5cda9e787c2c67b8205976f3` |
| LiteLLM Phase 1 | `ghcr.io/berriai/litellm:main-v1.65.0-stable@sha256:d781cd3d736b1bd34f9964ebc491a9f91fb8fa140f35d4e6b4176c19dd2b306b` |

All platform customization—claim flattening (`flattenPlatformClaims`), edge routing, Vault policy binding, and Helm delivery—remains strictly **outside** the ZITADEL core source tree.

---

## 2. `config.yaml` Kernel Trimming & Container Memory Bounds

Out of the box, ZITADEL assumes enterprise cluster headroom with telemetry, quota metering, aggressive projection requeuing, and wider PostgreSQL connection pools. On 2C4G hosts or compact K3s clusters, those defaults induce needless GC churn and database connection pressure.

### 2.1 Zero-Fork `config.yaml` Trimming Matrix

These exact values are synchronized across `playbooks/roles/docker/zitadel/templates/config.yaml.j2`, `gitops/services/{sit,prod}-k3s-v6/iam-{sit,prod}/helmrelease.yaml`, and `artifacts/oci/charts/open-platform/charts/vault-zitadel`:

| Config Key | Value | Engineering Rationale |
| --- | --- | --- |
| `ServicePing.Enabled` | `false` | Disables periodic outbound telemetry pings |
| `Telemetry.Enabled` | `false` | Disables built-in telemetry export in favor of unified platform observability |
| `Quotas.Access.Enabled` | `false` | Removes core access-quota writes; AI quotas are enforced in LiteLLM |
| `Quotas.Execution.Enabled` | `false` | Removes Action execution-quota writes, lowering EventStore/PG amplification |
| `LogStore.Execution.Stdout.Enabled` | `false` | Suppresses verbose Action execution stdout logging |
| `Projections.RequeueEvery` | `5m` | Reduces idle background projection polling |
| `Projections.MaxParallelTriggers` | `2` | Caps concurrent projection triggers to prevent cold-start memory spikes |
| `DefaultInstance.Limits.AuditLogRetention` | `720h` | Retains 30 days of in-DB audit logs (long-term archiving lives in observability storage) |
| `Database.Postgres.MaxOpenConns` | `8` | Bounds peak connections on shared PostgreSQL instances |
| `Database.Postgres.MaxIdleConns` | `2` | Keeps idle backend process memory minimal |
| `Database.Postgres.MaxConnLifetime` | `30m` | Recycles connections to prevent stale sockets and fragmentation |
| `Database.Postgres.MaxConnIdleTime` | `2m` | Promptly releases unused connections |

### 2.2 Compose & K3s Memory Hard Bounds

Pairing **language-runtime soft limits** with **cgroup hard limits** avoids abrupt OOMKills under memory pressure:

| Runtime | Container | Runtime Soft Limit | Container / Pod Bounds |
| --- | --- | --- | --- |
| Docker Compose (`compose/zitadel/docker-compose.yml`) | `zitadel` | `GOMEMLIMIT=200MiB` | `mem_limit: 256m`, `memswap_limit: 256m` |
| Docker Compose (`compose/zitadel/docker-compose.yml`) | `login` | `NODE_OPTIONS=--max-old-space-size=160`, `NEXT_TELEMETRY_DISABLED=1` | `mem_limit: 256m`, `memswap_limit: 256m` |
| K3s (`HelmRelease`) | `zitadel` | `GOMEMLIMIT=200MiB` | requests `50m / 160Mi`, limits `500m / 256Mi` |
| K3s (`HelmRelease`) | `login` | `NODE_OPTIONS=--max-old-space-size=160`, `NEXT_TELEMETRY_DISABLED=1` | requests `25m / 128Mi`, limits `300m / 256Mi` |

### 2.3 Trimmed `iam.svc.plus` Runtime Resource Budget

With the trimmed `config.yaml` and container bounds above, the dual-container `iam.svc.plus` footprint on shared K3s clusters is budgeted as follows:

| Metric | Budget Range | Breakdown |
| --- | --- | --- |
| K8s Pod steady-state memory | **~250–340 MiB RAM** | Combined steady-state RSS for `zitadel-core` + `zitadel-login` |
| K8s Pod steady-state CPU | **~0.03–0.07 vCPU** | `RequeueEvery: 5m` and `MaxParallelTriggers: 2` remove idle polling |
| Aggregate K8s `requests` | **`75m / 288Mi`** | `zitadel` (`50m / 160Mi`) + `login` (`25m / 128Mi`) |
| Aggregate K8s `limits` | **`800m / 512Mi`** | `zitadel` (`500m / 256Mi`) + `login` (`300m / 256Mi`) |
| Shared PostgreSQL delta | **~30–50 MiB RAM** | `MaxOpenConns: 8`, `MaxIdleConns: 2`, `AuditLogRetention: 720h` |
| **Total steady-state (incl. PG delta)** | **~280–390 MiB RAM** | Well suited for 2C4G hosts and compact K3s clusters |
| **Flagger Canary rollout peak** | **~650–800 MiB RAM** | Concurrent old/new pod sets plus transient `initJob`/`setupJob` |

> [!TIP]
> `GOMEMLIMIT=200MiB` leaves ~56MiB for Go non-heap overhead, gRPC/h2c buffers, and stacks, while `--max-old-space-size=160` leaves ~96MiB for V8 code space and RSS variance. Locking `memswap_limit` to `mem_limit` (`256m`) eliminates silent swap thrashing.

---

## 3. FluxGate (Rust / Pingora) Edge Architecture

FluxGate replaces Caddy as the default edge proxy (`zitadel_edge_proxy: fluxgate`, preserving the `caddy` toggle for rollback safety).

### 3.1 Three Caddy-Compatible Directives Added to FluxGate

Implemented across `src/config/{ast,parser,validate}.rs` and `src/proxy/{route,service}.rs`:

1. **`encode zstd gzip` (site- and handle-level compression)**: negotiates Zstd/Gzip based on `Accept-Encoding`, automatically skipping streaming SSE, h2c, and gRPC responses, and failing fast on unknown encodings during validation.
2. **`remote_ip <ip_or_cidr...>` named matcher**: supports both block (`@admin_allowed { remote_ip 127.0.0.1/8 10.0.0.0/8 100.64.0.0/10 ::1 }`) and inline (`@name remote_ip 100.64.0.0/10`) forms using pure-std `IpAddr` bitwise CIDR matching against Pingora's `session.client_addr()`, with file+line validation errors on invalid inputs.
3. **`reverse_proxy { header_up <Name> <Value> }` and bare `respond <status>`**: expands `{host}` dynamically and resolves `{vault.alias.key}` via `SecretStore` while enforcing `--strict-gitops` against plaintext secrets.

### 3.2 Route Tiering, Frontend Offload & Attack-Surface Reduction

| Matcher / Paths | Upstream & Strategy | Security / Cost Outcome |
| --- | --- | --- |
| `@blocked`: `/saml/v2*`, `/scim/v2*`, `/openapi*`, `/debug/*` | `respond "Not Found" 404` | Drops unused legacy protocols and debug endpoints |
| `@login_static` / `@login_app`: `/ui/v2/login*` | Optional `hybrid_proxy`: Cloudflare Pages/Worker (`weight 100`) → K3s (`weight 0`) → VPS `127.0.0.1:19081` / `iam-vps-fallback.svc.plus` (`role fallback`) | Offloads pure-frontend static assets and login UI to free edge capacity |
| `@oidc_public`: `/.well-known/*`, `/oauth/v2/*`, `/oidc/v1/*` | `127.0.0.1:19080` (`versions h2c 2`, `header_up Host {host}` / `X-Forwarded-Proto https`), edge-cached JWKS/Discovery | Exposes only standard OIDC discovery, token, and key endpoints publicly |
| `@admin_allowed`: `/ui/console*`, `/admin/v1*`, `/management/v1*`, `/system/v1*`, `/zitadel.*` | Restricted to `remote_ip 127.0.0.1/8 10.0.0.0/8 100.64.0.0/10` (loopback, VPC, WireGuard/XConnect overlay) | Hides admin UI and gRPC management APIs from the public internet |
| Default fallback | VPS template `respond "Forbidden" 403`; PROD ingress `respond "Not Found" 404` | Default-deny posture |

On `ai.svc.plus`, only `/v1/*` routes to `ai-gateway-litellm.ai-gateway-prod.svc.cluster.local:4000`; everything else returns `404`.

### 3.3 Validation & Zero-Downtime Reload

After rendering `/etc/fluxgate/conf.d/{{ zitadel_domain }}.conf`, Playbooks gates reloads behind strict offline validation:

```bash
fluxgate validate --strict-gitops --offline --config /etc/fluxgate/Fluxgatefile
fluxgate reload
```

---

## 4. K3s Flux + Helm + Flagger Delivery & DB Upgrade Guardrails

### 4.1 Independent `HelmRelease` Boundary & Chart Matrix

To prevent upgrade coupling between identity, secrets, databases, and web apps, **`iam.svc.plus` (`releaseName: zitadel`) runs as an independent Flux `HelmRelease`** with its own isolated namespace (`iam-sit` / `iam-prod`), its own `GitRepository` source, and an independent upgrade/rollback lifecycle decoupled from `vault-prod`, `postgresql-prod`, and `web-saas`.

Generic chart defaults live in `artifacts`—both the umbrella chart (`open-platform` `v1.7.0`) and the standalone unbundled chart (`standalone/zitadel` `v0.1.0`)—with zero production hostnames or secrets:

| Layer | Chart / Version | Key Controls |
| --- | --- | --- |
| `artifacts` Umbrella Chart | `open-platform` `v1.7.0` | Composes `vault-zitadel` and `ai-gateway` |
| `artifacts` Standalone Chart | `standalone/zitadel` `v0.1.0` (`appVersion: 4.19.3`) | **Zero Vault / zero PG bundling**: pure zero-fork ZITADEL v4 + MIT `zitadel-login` + `h2c` + Flagger `replicaCount: 0` + ESO secret refs |
| Subchart: `vault-zitadel` | `v1.2.0` (`appVersion: 4.19.3`) | `vault.enabled: true`, `zitadel.enabled: false`, `zitadelLogin.enabled: false`, `replicaCount: 0` friendly, `h2c` service, trimmed `configmapConfig` |
| Subchart: `ai-gateway` | `v1.1.0` (`appVersion: 1.65.0`) | `newApi.enabled: true`, `litellm.enabled: true`, no hardcoded `masterKey`, `existingSecret` + `envFrom`, `jwtAuth` / `routerSettings` / `modelList` |
| GitOps Independent IAM Release | Official `zitadel` `10.5.0` (independent `HelmRelease`) | Isolated namespace & `GitRepository`, decoupled from `vault-prod`/`postgresql-prod`/`web-saas`; `postgresql.enabled: false`, `ingress.enabled: false`, `replicaCount: 0`, Traefik `h2c` annotations, `initJob` / `setupJob` / `cleanupJob` |

Environment rollout posture:

| Environment | Namespaces | Flux Gate | Secret Mount | Ingress & Guardrails |
| --- | --- | --- | --- | --- |
| `sit-k3s-v6` | `iam-sit`, `ai-gateway-sit` | **`suspend: false`** (`wait: false`) | LiteLLM `optional: true` (bootstrap friendly) | `iam-sit.svc.plus`, `ai-sit.svc.plus` (`shared-observability-tls`) |
| `prod-k3s-v6` | `iam-prod`, `ai-gateway-prod` | **`suspend: true`** (held until SIT passes) | LiteLLM `optional: false` (fail closed) | `iam.svc.plus`, `ai.svc.plus` (`console-tls` + `TraefikService/fluxgate-ai-gateway-failover`); `/ui*`, `/team*`, `/key*` behind `ipAllowList` (`100.64.0.0/10`, `10.42.0.0/16`) |

### 4.2 Flagger Canary vs. DB-Class Upgrade Guardrails

Every release is classified before rollout:

1. **Config / Login UI / Patch Release (no SQL schema change)**: managed by Flagger `Canary` (`provider: traefik`) with `MetricTemplate` `traefik-error-rate`. Health webhooks verify ZITADEL `/debug/ready` & `/debug/healthz`, Login UI `/ui/v2/login/healthy`, and LiteLLM `/health/liveliness` & `/health/readiness`.
2. **DB-Class Release (EventStore or PostgreSQL schema change)**: **must never shift automatically via Canary alone**. Required sequence:
   - Full backup of the target `zitadel` PostgreSQL database;
   - Isolated restore drill verification;
   - Reviewed execution of `initJob` / `setupJob` under the dedicated `zitadel_admin` PostgreSQL role;
   - Projection and `/debug/ready` verification before serving runtime traffic via the least-privilege `zitadel_runtime` role.

---

## 5. ZITADEL → Vault → LiteLLM Phase 1 JWT & Multi-Cloud IAM Federation

### 5.1 `flattenPlatformClaims` Action Contract

Because Vault JWT/OIDC roles and LiteLLM `litellm_jwtauth` expect flat top-level claims rather than ZITADEL's nested `urn:zitadel:iam:org:project:roles` map, an external ZITADEL Action (`flattenPlatformClaims`) projects four flat claims onto each issued token:

```javascript
// ZITADEL Action: flattenPlatformClaims (Complement Token -> Pre Access Token creation)
function flattenPlatformClaims(ctx, api) {
  const grants = ctx.v1.user.grants;
  const roles = [];
  if (grants && grants.grants) {
    for (const g of grants.grants) {
      if (g.roles) {
        for (const r of g.roles) {
          if (roles.indexOf(r) === -1) roles.push(r);
        }
      }
    }
  }
  const actorType = ctx.v1.user.machine ? "machine" : "human";
  const metadata = ctx.v1.user.getMetadata();
  const metaMap = {};
  if (metadata && metadata.metadata) {
    for (const m of metadata.metadata) {
      metaMap[m.key] = m.value;
    }
  }
  api.v1.claims.setClaim("actor_type", actorType);
  api.v1.claims.setClaim("roles", roles.join(","));
  api.v1.claims.setClaim("ai_tier", metaMap["ai_tier"] || "free");
  api.v1.claims.setClaim("quota_bucket", metaMap["quota_bucket"] || ctx.v1.user.id);
}
```

### 5.2 Vault OIDC / JWT Federation Role Matrix

`gitops/security/vault/` is **strictly YAML-only** (zero `.hcl` or `.json` committed); Toolkit renders Vault API payloads at apply time. Human and machine roles are strictly separated via `actor_type` and `roles`:

| Vault Role (`security/vault/roles/`) | Type / Audience | Bound Claims | TTL / Token Type | Policy & Effective Scope |
| --- | --- | --- | --- | --- |
| `zitadel-oidc-platform-admin` | `oidc` / `vault-ui` | `actor_type=human`, `roles=platform:admin` | `1h` / max `4h` | `zitadel-platform-admin-ui`: R/W `kv/data/sit/*`, **read-only** `kv/data/prod/*`, **no delete on prod data/metadata** |
| `zitadel-jwt-multicloud-iam-agent` | `jwt` / `vault-multicloud-iam` | `actor_type=machine`, `roles=ops:agent` | `15m` / max `20m` (`batch`) | `zitadel-multicloud-iam-federation`: `aws/sts/multicloud-readonly`, `gcp/token/multicloud-readonly`, `kv/data/prod/ai-pool/multicloud-readonly` |
| `zitadel-jwt-finops-readonly-agent` | `jwt` / `vault-finops` | `actor_type=machine`, `roles=finops:readonly` | `15m` / max `20m` (`batch`) | `zitadel-finops-readonly-agent`: `aws/sts/finops-readonly`, `gcp/token/finops-readonly`, `kv/data/prod/finops/readonly` |

Cluster workload sync uses dedicated Kubernetes ESO identities: `{sit,prod}-k3s-v6-iam-runtime-reader`, `{sit,prod}-k3s-v6-ai-gateway-runtime-reader` (plus `sit-k3s-v6-contabo-vps-*` overlay identities).

### 5.3 LiteLLM Phase 1 JWT Auth & Routing Configuration

LiteLLM validates ZITADEL tokens locally against JWKS (`JWT_PUBLIC_KEY_URL`: `https://iam-sit.svc.plus/oauth/v2/keys` in SIT, `https://iam.svc.plus/oauth/v2/keys` in PROD; `JWT_AUDIENCE: ai-gateway`), avoiding per-request userinfo round trips:

```yaml
general_settings:
  enable_jwt_auth: true
litellm_jwtauth:
  team_id_jwt_field: "ai_tier"
  end_user_id_jwt_field: "quota_bucket"
  user_id_jwt_field: "sub"
  oidc_userinfo_enabled: false
  enforce_scope_based_access: false
  allowed_routes:
    - "/v1/chat/completions"
    - "/v1/responses"
    - "/v1/models"
    - "/v1/embeddings"
router_settings:
  routing_strategy: "least-busy"
  num_retries: 2
  cooldown_time: 60
  enable_pre_call_checks: true
```

### 5.4 Multi-Cloud AI Pool & Vault KV Reference Table (Keys Only)

> [!IMPORTANT]
> Only Vault KV v2 paths and key names appear below—never plaintext secret values. Every entry in LiteLLM `model_list` binds exclusively via `os.environ/*`.

| Pool / Model Alias | Upstream Auth Mechanism | Vault KV v2 Path | Key Names / Env Vars |
| --- | --- | --- | --- |
| LiteLLM Runtime | Master key, salt, DB URL | `kv/data/<env>/ai-pool/runtime` | `LITELLM_MASTER_KEY`, `LITELLM_SALT_KEY`, `DATABASE_URL` |
| `gemini-pro-pool` (3x) | 3 isolated Google AI Pro keys | `kv/data/<env>/ai-pool/google-ai-pro` | `GOOGLE_AI_PRO_KEY_01`, `GOOGLE_AI_PRO_KEY_02`, `GOOGLE_AI_PRO_KEY_03` |
| `codex-enterprise` | Enterprise API key | `kv/data/<env>/ai-pool/codex-enterprise` | `CODEX_ENTERPRISE_API_KEY` |
| `bedrock-claude-sonnet` | **AWS STS OIDC Federation** (zero static AK/SK) | `kv/data/<env>/ai-pool/multicloud` | `AWS_BEDROCK_ROLE_ARN` |
| `vertex-gemini-pro` | **GCP WIF Federation** (zero SA JSON) | `kv/data/<env>/ai-pool/multicloud` | `GCP_VERTEX_PROJECT`, `GCP_VERTEX_LOCATION` |
| `aliyun-qwen-max` | API key | `kv/data/<env>/ai-pool/multicloud` | `ALIYUN_DASHSCOPE_API_KEY` |
| `deepseek-chat` | API key | `kv/data/<env>/ai-pool/multicloud` | `DEEPSEEK_API_KEY` |
| ZITADEL IAM Runtime | Encryption key & dual PG roles | `kv/data/<env>/iam/runtime` | `ZITADEL_MASTERKEY`, `ZITADEL_PG_PASSWORD`, `ZITADEL_PG_ADMIN_PASSWORD`, `ZITADEL_LOGIN_SESSION_COOKIE_SECRET` |

---

## 6. Three-Layer Security Boundary: Identity / Secrets / Asset CMDB

Collapsing identity, secrets, and asset inventory into one tool creates blast-radius coupling. This architecture enforces three non-overlapping planes:

| Layer | Authoritative System | Core Question | Allowed State | Forbidden State |
| --- | --- | --- | --- | --- |
| **Layer 1: Identity & AuthZ** | **ZITADEL v4.19.3** | Who is calling (`human`/`machine`), with what `roles` and `ai_tier`? | Users, machine accounts, orgs, Passkeys, TOTP, OIDC clients, Action JS | Long-lived cloud AK/SK, DB passwords, LLM API keys, infra topology |
| **Layer 2: Secrets & Credential Broker** | **HashiCorp Vault** | Which secret or short-lived cloud token may this principal access right now? | KV v2 values, encryption salts, STS/WIF role config, audit logs | Duplicated org directories, unapproved permanent admin keys |
| **Layer 3: Asset & Desired-State CMDB** | **GitOps + Shared CMDB** | Which namespaces, digests, routes, and authorization declarations exist, and have they drifted? | Pure YAML topologies, `HelmRelease`, `VaultACLPolicy`/`VaultJWTAuthRole` metadata, read-only inventory | Plaintext secrets, generated `.hcl`/`.json`, session cookies, recovery codes |

### 6.1 Personal Consumer Cloud Account Guardrails (Passkey + TOTP)

For consumer-tier cloud accounts that lack enterprise SAML/OIDC federation (e.g., personal Google AI Pro subscriptions, personal cloud consoles, Apple ID, personal GitHub accounts):

1. Enforce hardware-backed **Passkey (WebAuthn)** as primary authentication plus **TOTP** fallback (never SMS-only MFA).
2. Store recovery codes strictly inside an encrypted personal/offline vault—never in GitOps repos or shared notes.
3. Expose only quota-bounded API keys into `kv/data/<env>/ai-pool/*` for LiteLLM consumption via Vault + ESO. Downstream callers hold only short-lived ZITADEL JWTs and never touch the underlying consumer account credentials.

---

## 7. Cross-Repository Verification Checklist

1. **FluxGate validation**: run `fluxgate validate --strict-gitops --offline` against `examples/conf.d/zitadel-iam.conf`, rendered Playbooks configs, and the extracted PROD `fluxgate-helmrelease.yaml` config.
2. **Playbooks contracts**: verify all trimmed `config.yaml.j2` keys and `zitadel-site.fluxgate.conf.j2` rendering while keeping the `zitadel_edge_proxy: caddy` rollback toggle intact.
3. **Artifacts chart checks**: verify `helm lint` and `helm template` across `vault-zitadel` (`1.2.0`), `ai-gateway` (`1.1.0`), and umbrella `open-platform` (`1.7.0`) with zero production hostnames or hardcoded secrets.
4. **GitOps isolation checks**: confirm zero `.hcl`/`.json` files under `security/vault/`, zero cross-environment secret path leaks, and `suspend: true` on `prod-k3s-v6` until SIT passes.
5. **DB upgrade gate**: record a PostgreSQL backup and isolated restore drill before enabling PROD or executing any EventStore schema upgrade.
