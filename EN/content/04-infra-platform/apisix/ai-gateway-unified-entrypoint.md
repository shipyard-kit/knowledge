---
title: "AI Gateway Unified Entrypoint: Design, Home-Lab Status, and Implementation Tasks"
description: "Updated: 2026-10-04 (Asia/Shanghai). Active Home-Lab configs and systemd state were verified via SSH; no gateway cutover or live model inference was executed."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/04-infra-platform/assets/cover-column.webp
tags:
  - open-platform
  - ai-gateway
  - architecture
---
# AI Gateway Unified Entrypoint: Design, Home-Lab Status, and Implementation Tasks

Updated: 2026-10-04 (Asia/Shanghai). Active Home-Lab configs and systemd state were verified via SSH; no gateway cutover or live model inference was executed.

This document is the source of truth for current entrypoint and auth design. Dual credentials, APISIX injecting a shared New API token, multiple business domains, and APISIX routing directly to LiteLLM from historical docs are no longer the active implementation contract.

## 1. Goals and Final Responsibilities

Clients configure a single HTTPS endpoint, a single New API user API key, and standard model names. New API centrally manages users, plans, quotas, model permissions, and usage logs; subscription accounts connect through CPA, and official APIs connect through LiteLLM.

```mermaid
flowchart TD
    U[OpenCode CLI / App / SDK / IDE]
    C[Caddy: TLS]
    G[Optional APISIX or Kong: Ingress ACL / Anti-Abuse Rate Limit / Audit]
    N[New API: User Auth / Plans / Quota / Model Perms / Usage Ledger]
    P[CPA: Isolated Account OAuth / Protocol Adapter]
    L[LiteLLM: Official API Adapter / Retry / Cost Tracking]
    U --> C
    C -->|direct: active now| N
    C -.->|apisix or kong: pending re-acceptance| G
    G -->|preserve user auth headers| N
    N --> P
    N --> L
```

| Component | Owns | Boundary |
| --- | --- | --- |
| Caddy | HTTPS, cert loading & renewal handoff, reverse proxy | No model routing, no user quota ledger |
| APISIX / Kong | Host/Path ACL, source-IP anti-abuse rate limiting, request ID, auditing | Pass user key through; no second Key Auth directory today |
| New API | User auth, groups/plans, quotas, model permissions, channel selection, usage logs, Web Console | Single authoritative user quota ledger |
| CPA | Subscription account OAuth, upstream protocol adaptation | One account per instance; subscription limits still enforced by Provider |
| LiteLLM | Official Provider adapters, retries, timeouts, upstream usage & cost tracking | No parallel user-facing plan or wallet billing path |

Gateway "auth responsibility" is an extensible boundary. The current minimal setup delegates user auth to New API; design unified gateway auth only when the gateway itself must identify tenants—do not claim tenant identity verification happens at the gateway today.

## 2. Current Measured Home-Lab Status

Node `10.79.0.7`, hostname `xworkmate-bridge.svc.plus`; entrypoint `https://ai-internal.onwalk.net`, reachable over LAN/VPN only.

| Service | Current Status | Notes |
| --- | --- | --- |
| Caddy | active / enabled | Active snippet `/etc/caddy/conf.d/ai-aggregator.caddy` |
| New API | active / enabled | `/api/status` local HTTP 200 |
| LiteLLM | active / enabled | Service healthy; official inference not verified in this pass |
| APISIX | inactive / disabled | Not in the active traffic path |
| Kong | inactive / disabled | Not in the active traffic path |
| cpa-codex-01 | active / enabled | Active unit does not guarantee inference succeeds |
| cpa-codex-02 | active / enabled | Same as above |
| cpa-claude-01 | active / enabled | Same as above |
| cpa-antigravity-01 | active / enabled | Google Antigravity adapter; not equivalent to Gemini CLI login format |

Active entrypoint snippet:

```caddyfile
ai-internal.onwalk.net {
    bind 10.79.0.7
    tls /run/ai-aggregator/tls/fullchain.pem /run/ai-aggregator/tls/privkey.pem
    reverse_proxy 127.0.0.1:3000 {
        flush_interval -1
    }
}
```

Certificates currently load from runtime files—do not describe this as Caddy autonomous auto-issuance. Renewal, Vault injection, permissions, and restart recovery require separate acceptance checks.

Previous port bindings remain unchanged: New API `127.0.0.1:3000`, LiteLLM `127.0.0.1:4000`, CPA `8317-8320`; service states were verified here, so re-check all listening addresses before the next cutover.

## 3. Single-Key Auth Contract

```text
AI_GATEWAY_CLIENT_KEY = current user's New API user API key
```

This is a client env var name—not a global shared identity and not an APISIX bootstrap key. Issue individual, revocable, least-privilege New API tokens per user or client as needed.

```text
Authorization: Bearer <New API user key>
  -> Caddy forwards verbatim
  -> Optional APISIX/Kong forwards verbatim
  -> New API validates token, user status, model permissions, and available quota
```

OpenAI clients use the `/v1` Base URL; Anthropic clients use the root URL calling `/v1/messages` with `x-api-key` and `anthropic-version`. The gateway preserves those headers intact without dropping or rewriting them; Anthropic runtime compatibility must be verified separately.

Do not attach ordinary `key-auth` to `Authorization`: it creates duplicate credential sync and can mistakenly treat the whole `Bearer ...` string as a key. Never inject a shared New API user key across all requests—that collapses quota and audit attribution for every user.

The gateway never trusts client-supplied `X-Tenant-ID` or `X-Consumer-*`. Trusted tenant metadata must be generated by a trusted auth component; in this phase New API validation is the authority for user identity.

## 4. Three Switchable Deployment Modes

| mode | Path | Config Backend | Current Acceptance |
| --- | --- | --- | --- |
| direct | Caddy -> New API | Existing Ansible/GitOps | Active on Home-Lab; service & health endpoint pass |
| apisix | Caddy -> APISIX -> New API | Standalone YAML, no etcd | Pending re-render and acceptance under this contract |
| kong | Caddy -> Kong -> New API | Traditional PostgreSQL via Admin API/decK | Pending re-render and acceptance under this contract |

All three modes preserve the same endpoint, user key, paths, and model names. Enable only one ingress governance gateway at a time; never expose gateway admin ports to public or VPN clients. APISIX does not use PostgreSQL as its native config backend, and Kong internal config tables are never edited via raw SQL.

Example declaration contract (design fields—existing roles may not consume all fields yet):

```yaml
entrypoint:
  domain: ai-internal.onwalk.net
  bind_address: 10.79.0.7
gateway:
  mode: direct # direct | apisix | kong
  authentication: new_api_passthrough
  enabled_plugins: [] # render minimal plugin set for chosen adapter
new_api:
  bind_address: 127.0.0.1
  port: 3000
  authoritative_user_ledger: true
```

## 5. Minimal APISIX / Kong Plugin Policy

| Capability | APISIX Candidate | Kong Candidate | Requirement |
| --- | --- | --- | --- |
| Source ACL | `ip-restriction` + route Host/Path | `ip-restriction` + Routes | CIDRs come from GitOps; never label IP allowlists as user-tenant ACLs |
| Request rate | `limit-count` or `limit-req` | `rate-limiting` | Pick one control first; single-node local counts != global quota |
| Concurrency | `limit-conn` (as needed) | Confirm per installed version/plugins | Do not assume adapter parity |
| Request correlation | `request-id` | `correlation-id` | Never include user key; fix strategy for spoofed client IDs |
| Audit | Wire into existing log collector | Wire into existing log collector | Status, path, latency, upstream only; strip sensitive query/headers |
| Monitoring | `prometheus` (when scraped) | `prometheus` (when scraped) | Internal scrape only; don't disable required existing metrics |

Passing auth headers through requires no transformation plugin. Business routes disable `ai-proxy-multi`, AI request rewriting, body transformation, duplicate Key Auth, and debug plugins. Determine the loaded plugin set from real dependencies—never strip required dependencies blindly.

Lua tuning priorities: avoid synchronous Vault/DB reads during request handling; avoid full-body buffering and redundant JSON decode/re-encode; reuse upstream connections; keep SSE unbuffered; collect audit logs asynchronously in batches. Tune workers, shared dicts, connection pools, and timeouts from measured concurrency rather than assuming plugin count guarantees speed.

Trust real client IP headers only from Caddy. Verify forged `X-Forwarded-For` headers cannot bypass rate-limit bucketing; APISIX/Kong bind solely to loopback, using controlled private networking and TLS when crossing nodes.

## 6. Secret, Config, and Data Ownership

- GitOps: domain, `mode`, node, ports, CIDRs, routes, plugin toggles, `secret_ref`; no keys.
- Vault: DB DSNs, server session/crypto secrets, Provider API keys, required gateway admin creds. Retired bootstrap client keys play no role in client auth.
- New API DB: users, plans, quotas, token states, channels, usage logs; verify how the deployed version stores tokens before claiming hash-only storage.
- OpenCode: register user keys via `opencode auth login ai-internal` or the App's local credential UI; config files hold only endpoint, Provider, and models.
- CPA: local restricted OAuth directory—never copied to docs, Git, logs, or CI artifacts. Confirm disk encryption separately.

Confirm OpenCode's credential file/DB location and security properties on the local version. File mode `0600` is access control, not encryption—do not describe file-based storage as macOS Keychain, and shell env vars are not encrypted secret storage either.

## 7. New API Quota and Upstream Boundaries

New API user quota and Provider subscription quota are two independent constraints. If wallet pre-charge fails, check that user, token, plan/group, model pricing, pre-charge token count, and max output tokens; remaining Provider quota doesn't force New API to allow the request.

Never bypass the user ledger by switching gateways or injecting a shared high-quota key. Subscription channels may carry business pricing/plan policies—back up config before editing, and verify usage logs and user isolation afterward. LiteLLM upstream cost tracking reconciles spend without double-charging users.

## 8. Verification Flow and Verdict Table

Verify `direct` first, then `apisix`, then `kong`, reusing the same valid New API user key across modes. Keep the verified Caddy snippet and config check output before switching.

```bash
dig +short ai-internal.onwalk.net
ssh root@10.79.0.7 'systemctl is-active caddy ai-aggregator-new-api ai-aggregator-litellm'
curl --noproxy '*' --connect-timeout 5 --max-time 15 \
  --fail-with-body https://ai-internal.onwalk.net/api/status
```

Prompt silently for the user key in local zsh, then query the catalog. Never use `curl -v` or `set -x`:

```zsh
read -r -s 'AI_GATEWAY_CLIENT_KEY?New API user key: '
printf '\n'
export AI_GATEWAY_CLIENT_KEY
curl --noproxy '*' --http1.1 --fail-with-body --max-time 30 \
  -H "Authorization: Bearer ${AI_GATEWAY_CLIENT_KEY}" \
  https://ai-internal.onwalk.net/v1/models
unset AI_GATEWAY_CLIENT_KEY
```

The interactive snippet keeps literal keys out of history, though the curl auth header may briefly appear in process arguments. For strict environments, read via SDK from a restricted secret store or pass headers via curl stdin config.

```bash
opencode auth list
opencode models
opencode run --model ai-internal/gpt-5.6-luna 'Reply exactly: hello'
```

`opencode models` shows the client's configured catalog, not a remotely verified list. Test `/v1/models`, Chat, Responses, and Messages separately—adding SSE, tool calls, error formatting, cancellation, and timeouts for each protocol. Test image models with image endpoints rather than judging everything by Chat `hello`.

| Result | Interpretation & Next Step |
| --- | --- |
| Homepage or `/api/status` 200 | Web/health path works; does not prove inference succeeds |
| Unauthenticated `/v1/models` 401 | User auth properly rejects missing credentials |
| Valid key `/v1/models` 200 | Token & catalog access work; inference still needed |
| `Invalid token` | Check New API user key, enabled/expiry state, and OpenCode Provider creds |
| Insufficient pre-charge quota | Check New API user ledger and pricing—not CPA OAuth |
| `auth_unavailable` / Provider 401 | Check matching CPA account and OAuth state |
| 429 | Distinguish gateway rate limit, New API limit, and Provider quota |
| 502/504/empty response | Check Caddy, chosen gateway, New API, and upstream layer by layer using request ID |

Test valid, missing, and invalid keys per mode, confirming quota attribution stays on the same user. Ingress plugins must never swallow New API auth errors, rewrite them to success, or bypass permissions. Capture total latency, TTFT, p50/p95, CPU/RAM, and concurrency using identical requests and upstreams, isolating added gateway overhead.

## 9. Project Tasks and Release Loop

| Phase | Task | Exit Criterion | Current Status |
| --- | --- | --- | --- |
| D0 | Lock `direct` baseline | Active Caddy route, service state, health endpoint verified | Passed here; inference retest pending |
| D1 | User key & OpenCode fix | Minimal requests succeed in new CLI & App sessions | Open; previously `Invalid token` |
| D2 | User & channel testing | Valid/invalid key, quota attribution, CPA/official routes pass | Pending |
| G1 | Define 3 modes in GitOps | Schema validation, mutual-exclusion constraint, zero secrets | Verify/implement |
| G2 | Adapt playbooks | direct/APISIX/Kong pass auth headers with minimal plugin sets | Verify/implement |
| G3 | UAT gateway cutover | Candidate config checks, port probes, protocol & rate-limit tests pass | Pending |
| O1 | Audit & perf verification | No secret log leaks, healthy SSE, comparable latency data | Pending |
| R1 | Release & rollback | PR -> main -> pinned version -> deploy -> live acceptance | Docs update only |

Repo boundaries: shared `gateway` owns contracts & adapters; `gitops` picks env and `mode`; `playbooks` installs services & renders configs; `Open Platform Ops Toolkit` runs checks/deploys; `knowledge` keeps designs & acceptance records.

Cutover flow: prep candidate gateway and check loopback health -> validate candidate config -> validate Caddy -> reload -> catalog & minimal inference -> protocol acceptance. On failure, restore the verified `direct` snippet, validate, reload, and stop the candidate gateway. Evaluate Kong DB migrations and version rollbacks separately—don't equate Caddy rollback with DB rollback.

Verify the New API Web Console, static assets, login, and session APIs independently without forcing SDK Key Auth onto browser admin pages. Keep the entrypoint VPN-only with New API login and RBAC enforced.

## 10. Related Materials and Historical State

- [Selection, Architecture, and Home-Lab Implementation (historical architecture & CPA ops)](ai-aggregator-gateway-architecture.md)
- [Integration and Verification TLDR (historical tests; this doc governs auth)](ai-aggregator-client-acceptance-tldr.md)
- [CPA OAuth Operations TLDR](ai-aggregator-cpa-oauth-tldr.md)
- [OpenCode CLI and App Integration Log](../../00-global/essays/ai-aggregator-gateway/06-opencode-cli-and-desktop-integration.md)

The historical script `scripts/ai-gateway-internal-verify.sh` defaults to reading APISIX's runtime client-key and sending both `apikey` and `Bearer`; do not reuse that credential source in `direct` mode. Future script updates should take an explicit user key matching this contract; the script was not modified here.
