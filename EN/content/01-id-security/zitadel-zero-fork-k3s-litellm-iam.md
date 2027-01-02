---
title: "Zero-Fork ZITADEL v4 in Practice: Kernel Trimming, FluxGate Edge Proxy, and LiteLLM Multi-Cloud IAM Guide"
description: Hands-on engineering guide to running zero-fork ZITADEL v4.19.3 within 256MiB memory bounds without AGPL-3.0 contamination, migrating edge routing to FluxGate (Rust/Pingora), federating ZITADEL JWTs with Vault OIDC/STS and LiteLLM Phase 1 multi-cloud model pools, and shipping safely on K3s with Flagger.
date: 2027-01-02
author: Haitao Pan / XWork Technologies LLC
cover: /content/01-id-security/assets/cover-sso-zitadel-keycloak-dex.webp
entity: open-platform
doc_type: blog
lang: en
translationKey: zitadel-zero-fork-k3s-litellm-iam
status: published
tags:
  - ZITADEL
  - FluxGate
  - LiteLLM
  - Vault
  - OIDC
  - K3s
  - Multi-Cloud-IAM
---

# Zero-Fork ZITADEL v4 in Practice: Kernel Trimming, FluxGate Edge Proxy, and LiteLLM Multi-Cloud IAM Guide

In [Cloud-Neutral SSO Selection: ZITADEL, Keycloak, and Dex](/blogs/en/01-id-security/sso-selection-zitadel-keycloak-dex/), we chose **ZITADEL**—a single-binary Go multi-tenant IAM—as our identity foundation. Moving into production raises three concrete engineering questions:

1. How do we avoid **AGPL-3.0** source-disclosure obligations while retaining flexible login UI customization?
2. How do we fit both ZITADEL Core and Login UI within **256MiB each** on 2C4G hosts and compact K3s clusters?
3. How do we connect ZITADEL JWTs directly to **Vault dynamic cloud credentials** and a **LiteLLM multi-cloud model pool** with zero static AK/SK or API keys in Git?

This concise guide summarizes the full [ZITADEL v4 Zero-Fork, FluxGate Edge Proxy, and LiteLLM Multi-Cloud IAM Whitepaper](/docs/whitepapers/zitadel-fluxgate-litellm-multicloud-iam-whitepaper/) into an actionable rollout checklist.

## 1. Zero-Fork Boundary & Memory Convergence

- **Never fork the Go core**: consume immutable upstream `ghcr.io/zitadel/zitadel:v4.19.3` digests directly; keep all customization outside (`config.yaml`, Action JS, FluxGate, Vault).
- **Decoupled MIT `apps/login`**: run `ghcr.io/zitadel/zitadel-login:v4.19.3` as a separate container over standard APIs, optionally offloaded to Cloudflare Pages/Worker.
- **Trimming checklist**: disable `ServicePing`, `Telemetry`, `Quotas.Access`, `Quotas.Execution`, and `LogStore.Execution.Stdout`; set `Projections.RequeueEvery: 5m`, `MaxParallelTriggers: 2`, `AuditLogRetention: 720h`, and cap PostgreSQL pooling at `MaxOpenConns: 8 / MaxIdleConns: 2`.
- **Dual memory bounds**: set `GOMEMLIMIT=200MiB` + `mem_limit: 256m` on `zitadel`, and `NODE_OPTIONS=--max-old-space-size=160` + `NEXT_TELEMETRY_DISABLED=1` + `mem_limit: 256m` on `login`.
- **Runtime resource budget (`iam.svc.plus`)**: K8s steady-state **~250–340 MiB RAM / ~0.03–0.07 vCPU** (aggregate `requests` `75m / 288Mi`, `limits` `800m / 512Mi`); shared PostgreSQL delta **~30–50 MiB RAM**; total steady-state incl. PG delta **~280–390 MiB RAM**; Flagger Canary rollout peak **~650–800 MiB RAM**.

## 2. Switching the Edge Proxy to FluxGate (Rust / Pingora)

Enable FluxGate in Playbooks via `zitadel_edge_proxy: fluxgate` (keeping `caddy` as a one-line rollback toggle) and use three new Caddy-compatible directives:

- `encode zstd gzip`: negotiates compression while automatically skipping streaming SSE, h2c, and gRPC responses.
- `remote_ip 127.0.0.1/8 10.0.0.0/8 100.64.0.0/10`: restricts `/ui/console*`, `/admin/v1*`, `/management/v1*`, `/system/v1*`, and `/zitadel.*` to loopback, VPC, and XConnect overlay networks.
- `reverse_proxy { header_up ... }` + `hybrid_proxy`: proxies `/.well-known/*`, `/oauth/v2/*`, and `/oidc/v1/*` via h2c to `127.0.0.1:19080`; offloads `/ui/v2/login*` to Cloudflare Pages/Worker (`weight 100`) with VPS `127.0.0.1:19081` as fallback; blocks `/saml/v2*`, `/scim/v2*`, `/openapi*`, and `/debug/*` with `404`.

Always run strict offline validation before reloading:

```bash
fluxgate validate --strict-gitops --offline --config /etc/fluxgate/Fluxgatefile
fluxgate reload
```

## 3. ZITADEL → Vault → LiteLLM Keyless Federation

1. **ZITADEL `flattenPlatformClaims` Action**: flattens nested grants and metadata into top-level `actor_type` (`human`/`machine`), `roles`, `ai_tier`, and `quota_bucket` claims.
2. **Vault YAML-only roles (zero `.hcl`/`.json` in Git)**:
   - `zitadel-oidc-platform-admin` (human, TTL `1h/4h`, read-only and no-delete on prod)
   - `zitadel-jwt-multicloud-iam-agent` (machine `ops:agent`, batch TTL `15m/20m`, brokers `aws/sts/multicloud-readonly` and `gcp/token/multicloud-readonly`)
   - `zitadel-jwt-finops-readonly-agent` (machine `finops:readonly`, batch TTL `15m/20m`, brokers `aws/sts/finops-readonly` and `gcp/token/finops-readonly`)
3. **LiteLLM Phase 1 (stateless JWT + multi-cloud pool)**: set `enable_jwt_auth: true`, map `team_id_jwt_field: "ai_tier"`, `end_user_id_jwt_field: "quota_bucket"`, and `user_id_jwt_field: "sub"`. Inject secrets exclusively via ESO from `kv/data/<env>/ai-pool/{runtime,google-ai-pro,codex-enterprise,multicloud}` covering 3x Google AI Pro, Codex Enterprise, AWS Bedrock (STS OIDC), GCP Vertex (WIF), Aliyun DashScope, and DeepSeek.
4. **Consumer cloud accounts**: enforce hardware-backed **Passkey + TOTP** on personal subscriptions lacking enterprise SSO; store recovery codes strictly in encrypted offline vaults and feed only quota-bounded API keys into Vault KV.

## 4. K3s Rollout & Upgrade Checklist

- [ ] Confirm `iam.svc.plus` (`releaseName: zitadel`) runs as an **independent Flux `HelmRelease`** with its own isolated namespace and `GitRepository` decoupled from `vault-prod`, `postgresql-prod`, and `web-saas`, and pass `helm lint` on `standalone/zitadel` `v0.1.0`, `open-platform` `v1.7.0` (`vault-zitadel` `v1.2.0` / `ai-gateway` `v1.1.0`), and official ZITADEL chart `10.5.0`.
- [ ] Validate OIDC login, flattened claims, Vault STS issuance, and LiteLLM `/v1/chat/completions` on `sit-k3s-v6` (`suspend: false`).
- [ ] Keep `prod-k3s-v6` at **`suspend: true`** with `optional: false` secret mounts until SIT clears.
- [ ] Route non-schema patches through Flagger Canary (`traefik-error-rate`); gate any EventStore / PostgreSQL schema upgrade on a backup + isolated restore drill before running `initJob` / `setupJob`.

## Further Reading

- [ZITADEL v4 Zero-Fork, FluxGate Edge Proxy, and LiteLLM Multi-Cloud IAM Whitepaper](/docs/whitepapers/zitadel-fluxgate-litellm-multicloud-iam-whitepaper/)
- [Multi-Cloud Three-Tier Permissions, IAM, Vault, and Shared CMDB Security Whitepaper](/docs/whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper/)
- [Vault Credential Governance and Dynamic Secrets](/blogs/en/01-id-security/vault-credential-governance-dynamic-secrets/)
