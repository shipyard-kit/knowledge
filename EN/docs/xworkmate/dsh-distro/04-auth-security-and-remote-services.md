---
title: "XWorkmate DSH Distribution: Unified Auth, Security Guardrails, and Three Independent Remote Service Contracts"
description: Details the accounts.svc.plus login/MFA/profile/sync credential plane, fail-closed security rules, independent deployment specs for bridge/ai-desktop/mausbot remote services, and the dsh-dbot-mausbot integration contract.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-04-auth-security-and-remote-services
status: published
updated: 2026-12-30
tags:
- xworkmate
- accounts
- security
- bridge
- ai-desktop
- mausbot
- xconnect-one
---

# 04. Unified Auth, Security Guardrails, and Three Independent Remote Service Contracts

## 1. `accounts.svc.plus` Unified Authentication and Sync Flow

The distribution completely replaces upstream official DeepSeek login via `@ai-workspace-lab/dsh-xworkmate-account` (explicitly disabling `deepseek-account`, `ui-settings-account`, and `ui-account-notifications` in `cordis.patch.yml`):

> [!NOTE]
> On the Cloud-Web Multi-Tenant edition (`https://xworkmate-cloud.svc.plus/`), the runtime additionally enforces **SSO + RBAC + Vault KV zero-disk-secret injection** and exposes same-origin `/space-proxy/` via `dsh-isolated-workspaces` (covering HTTP + WebSocket `/api/remote.mux`, trailing-slash `302` normalization, stale child cookie `303` reauth, and SHA-256 `scopeKey` isolation).

```mermaid
sequenceDiagram
    participant UI as "Settings Account UI"
    participant Acct as "dsh-xworkmate-account (Host)"
    participant Store as "Encrypted Host Credential Store"
    participant Remote as "accounts.svc.plus"
    participant Bridge as "dsh-bridge-connector"

    UI->>Acct: POST /plugins/svcplus-account/login
    Acct->>Remote: POST /api/auth/login
    alt MFA Required
        Remote-->>Acct: mfa_required + mfaToken
        Acct-->>UI: status=mfa-required (no raw token)
        UI->>Acct: POST /plugins/svcplus-account/mfa (6-digit TOTP)
        Acct->>Remote: POST /api/auth/mfa/verify
    end
    Remote-->>Acct: sessionToken + user profile
    Acct->>Store: Store encrypted sessionToken
    Acct->>Remote: GET /api/auth/xworkmate/profile/sync (Bearer sessionToken)
    Remote-->>Acct: BRIDGE_SERVER_URL / BRIDGE_AUTH_TOKEN / AI_DESKTOP_URL / MAUSBOT_*
    Acct->>Store: Store encrypted BRIDGE_AUTH_TOKEN (or missing-bridge-token)
    Acct-->>Bridge: Emit svcplus-account/state-changed
    Acct-->>UI: Return sanitized PublicState (booleans only)
```

### Mandatory Security Guardrails (Fail-Closed)

1. **Disconnect on sign-out**: On sign-out (`svcplus-account/signed-out`) or session expiry (`401`), immediately clear `sessionToken` and `BRIDGE_AUTH_TOKEN` from memory and managed secure storage and halt all outbound requests. **Never** fall back to a local ACP port (such as `127.0.0.1:3080`) or legacy managed default endpoints.
2. **Disconnect on missing `BRIDGE_AUTH_TOKEN`**: Using a Gateway Profile Token or another service's token in place of the bridge credential is forbidden.
3. **Unified `/acp/rpc` protocol boundary**: After sign-in and `profile/sync`, all remote provider and gateway executions go strictly through the unified managed endpoint `https://bridge.svc.plus/acp/rpc`; concatenating `/acp-server/*` or `/gateway/*` directly is forbidden.
4. **Zero plaintext credentials in the frontend**: The Host route `/plugins/svcplus-account/state` returns sanitized status booleans only (`tokenConfigured: { session, bridge }`). Writing any token to the frontend DOM, `localStorage`, `SharedPreferences`, logs, or exception stack traces is forbidden.
5. **Strict URL trust policy**: Remote endpoints for `accounts.svc.plus` and the `XConnect-One` control plane/gateway require `https://` with no credentials embedded in the URL (`http://127.0.0.1` / `localhost` is allowed only for local loopback debugging).

---

## 2. `XConnect-One` Built-In Zero-Trust Remote Connectivity Plugin

`@ai-workspace-lab/dsh-xconnect-one` integrates `XConnect-One` (WireGuard-over-VLESS/XHTTP TLS) as the distribution's built-in remote connectivity capability:

- **Governance attributes**: `builtIn: true`, `enabled: true` (enabled by default), `userToggleable: true` (can be toggled/restarted anytime), `removable: false` (cannot be uninstalled).
- **Host routes** (all protected by `webServer.verifyDesktop` with credential redaction on error logs):
  - `GET /plugins/xconnect-one/status`
  - `POST /plugins/xconnect-one/toggle`
  - `POST /plugins/xconnect-one/configure`
  - `POST /plugins/xconnect-one/diagnose`
- **Default control plane**: `https://accounts.svc.plus`; the gateway URL is configurable with HTTPS validation. If the `xconnect-one` CLI is not installed on the host machine, the plugin degrades gracefully with a hint instead of blocking app startup.

---

## 3. Three Independent Remote Service Deployment Architectures (`deploy/svc-plus/`)

The `xworkmate-app` repository maintains three completely decoupled remote service deployment bundles (each independently owns `docker-compose.yml`, `Caddyfile`, and `k8s/{deployment,service,ingress,externalsecret,kustomization}.yaml` for independent release, scaling, and rollback):

| Service | Domain | Upstream Repo | Core Responsibility | Container Port | Auth Model |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Bridge** | `bridge.svc.plus` | `xworkmate-bridge` | Client-facing unified ACP WebSocket/JSON-RPC control plane (`/acp`, `/acp/rpc`), stateless Accounts session proxy, and QMD context proxy | `8787/tcp` | `Authorization: Bearer <BRIDGE_AUTH_TOKEN>`, introspected via `accounts.svc.plus/api/internal/bridge/credentials/introspect` |
| **AI Desktop** | `ai-desktop.svc.plus` | `xworkmate-remote-desktop` | Xvfb + GStreamer H.264 WebRTC remote desktop and CUA control API (`/api/v1/desktop/*`, `/api/v1/devices/register`) | `8090/tcp` + `50000-50050/udp` | Browser sessions support `xc_session` cookie; Agent/CUA APIs **enforce Bearer Token** (cookie-only requests rejected); DNS must bypass proxies that block UDP |
| **MausBot** | `mausbot.svc.plus` | `OpenMausBot` | Multi-bot group chat, `@mention` turn scheduling, and human-approval pause backend | `3100/tcp` (internal) | Edge Caddy/Traefik `forward_auth` validates `accounts.svc.plus` session or Bearer, strips forged `X-Account-*` headers, and injects trusted identity plus internal proxy secret |

### HashiCorp Vault KV v2 Credential Path Convention (ESO)

Following `prod-k3s-v6`'s Vault OIDC/JWT convention (`https://vault.svc.plus`), all manifests reference `ExternalSecret` only, with zero hardcoded secrets:

- `kv/data/CICD/domains/svc.plus` -> `tls_fullchain_pem_b64`, `tls_key_pem_b64`
- `kv/data/prod/xworkmate/bridge` -> `BRIDGE_ACCOUNTS_SERVICE_TOKEN`, `INTERNAL_SERVICE_TOKEN`, `BRIDGE_QMD_INGEST_TOKEN`, `BRIDGE_QMD_MCP_TOKEN`
- `kv/data/prod/xworkmate/ai-desktop` -> `XRD_TOKEN`, `XRD_ICE_SERVERS`
- `kv/data/prod/xworkmate/mausbot` -> `MAUSBOT_INTERNAL_API_TOKEN`, `OPENAI_API_KEY`, `MAUSBOT_SESSION_SIGNING_SECRET`

> [!IMPORTANT]
> The deployment manifests for the three remote services are currently at **validated delivery baseline (Compose / Kustomize / YAML syntax verified)**. Production rollout changes must be executed independently through the ops approval workflow and must never be triggered as a side effect of the client release pipeline.

---

## 4. `@ai-workspace-lab/dsh-dbot-mausbot` Integration Contract Summary

For future **Bot Team** scenarios connecting to `mausbot.svc.plus` via `dsh-dbot` (see `dsh-distro/docs/dsh-dbot-mausbot-contract.md` in `xworkmate-app`):

1. **State machine**: `SIGNED_OUT_LOCKED` -> `AUTHENTICATING` -> `CONNECTED` <-> `DEGRADED_RECONNECTING`; any `401/403` or explicit sign-out immediately transitions back to `SIGNED_OUT_LOCKED` and purges in-memory caches and pending approval cards.
2. **Transport protocol**: Primary channel is `wss://mausbot.svc.plus/ws` (`Authorization: Bearer` during Upgrade handshake; tokens in URL query strings are forbidden). During reconnection, degrade to idempotent HTTP POST (with UUID v4 `clientRequestId`) and replay incremental events via `after_seq`.
3. **`@mention` loop guardrails**: Bots cannot self-mention to trigger recursion; turn hops are hard-capped by `hopCount < maxHops` (default `<= 4`); supports `[PASS]` silent yield and immediate `/stop` interruption.
4. **Human-in-the-loop (HITL) approval safety invariants**: `POST /api/v1/approvals/{approvalId}/answer` strictly validates the owning user and forbids bot self-approval; `scope: "session"` is prohibited for `critical` risk or read-only rooms; approval cards never echo plaintext secrets; timeouts or sign-outs automatically cancel fail-closed.
