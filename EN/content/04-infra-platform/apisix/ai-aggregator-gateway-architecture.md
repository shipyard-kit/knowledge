---
title: "AI Aggregator Gateway: Selection, Architecture, and Home-Lab Implementation"
description: Current entrypoint and auth design have been updated—read AI Gateway Unified Entrypoint Design and Tasks first. As of 2026-10-04, Home-Lab runs Caddy directly to New API with APISIX/Kong stopped; the APISIX split and dual-key design in this article are historical records.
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
# AI Aggregator Gateway: Selection, Architecture, and Home-Lab Implementation

> Current entrypoint and auth design have been updated—read [AI Gateway Unified Entrypoint: Design and Tasks](ai-gateway-unified-entrypoint.md) first. As of 2026-10-04, Home-Lab runs Caddy directly to New API with APISIX/Kong stopped; the APISIX split and dual-key design in this article are historical records.

Compiled: 2026-10-01. Deployment status reflects the last host verification record in that session; hosts were not reconnected while writing this article. Service uptime and live model inference acceptance are recorded separately.

This document is the unified reading entrypoint for AI Aggregator Gateway, covering Caddy, Kong vs. APISIX selection, multi-tenancy, New API, LiteLLM, the CPA matrix, Google Antigravity / Gemini CLI, Vault, and deployment acceptance. See [CPA OAuth TLDR](ai-aggregator-cpa-oauth-tldr.md) for step-by-step commands, and related docs at the end for historical delivery artifacts.

## Goals and Selection

Provide a single unified AI HTTPS entrypoint for individuals and lean teams serving Codex CLI, Claude Code, Google Gemini CLI, Antigravity, Android Studio, SDKs, and web SaaS apps. Subscription accounts and official APIs sit as parallel upstreams aggregated behind APISIX.

| Component | Responsibility | Runtime |
| --- | --- | --- |
| Caddy | TLS termination, domain binding, reverse proxy | systemd |
| APISIX | Unified auth, IP allowlist, tenant ACL, rate limiting, routing, auditing | Standalone file config, systemd |
| New API | Model catalog, Model Alias, CPA Channels, channel management | systemd, PostgreSQL |
| LiteLLM | Official OpenAI / Anthropic / xAI adapters, Retry, Usage, Cost | systemd, dedicated PostgreSQL DB |
| CLIProxyAPI / CPA | Single-account OAuth, protocol adaptation | Isolated Unix user & systemd unit per instance |
| Vault | Database DSNs, gateway secrets, official Provider API keys | Runtime injection |

APISIX config renders from GitOps YAML/JSON into `apisix.yaml` in Standalone mode—no etcd dependency, and PostgreSQL is not its native config backend. Kong is stopped and disabled.

### Kong vs. APISIX Comparison

We selected APISIX Standalone primarily for file-driven GitOps, dropping gateway config DB dependencies, and exploring multi-model dispatch via open-source `ai-proxy-multi`—not because Kong lacks AI plugins or strictly requires etcd.

| Criterion | Kong | APISIX | Our Assessment |
| --- | --- | --- | --- |
| Config backend | Traditional uses PostgreSQL; DB-less loads YAML/JSON | Classic mode typically uses etcd; Standalone YAML needs no etcd | With file declarations and reconcile deploys, APISIX Standalone fits well; Kong DB-less is also viable |
| PostgreSQL config store | Native Traditional config store managed via Admin API / decK | Not a native config backend | Re-evaluate Kong if PostgreSQL-managed dynamic gateway entities are required |
| General gateway features | Auth, ACL, routing, rate limiting, plugin system | Auth, Consumer permissions, routing, rate limiting, plugin system | Either handles gateway duties; map and test policies individually |
| AI proxy | `ai-proxy` for Provider adaptation; `ai-proxy-advanced` for advanced features | `ai-proxy`, `ai-proxy-multi` | Both have AI plugins; don't select solely on "has AI plugin" |
| AI licensing boundary | `ai-proxy-advanced` is marked AI License Required; don't generalize that label to all Kong features | `ai-proxy-multi` is an Apache APISIX open-source plugin | Personal exploration favors open-source multi-model plugins; verify Kong licensing per plugin/distro/version |
| Dynamic tenant updates | Traditional updates entities via controlled Admin API | Standalone YAML updates by rendering and pushing full declarations | Declarative reconciliation fits now; not equivalent to a DB-driven dynamic control plane |
| Multi-node rate limiting | Depends on plugin, policy, and shared state config | Current `limit-count` local policy tracks state per node only | Horizontal scaling requires shared quota state; copying config won't give global rate limits |
| Ops overhead | Traditional adds gateway DB, migrations, backups; DB-less reduces deps | Standalone shrinks control plane; still needs config rollout, rollback, runtime matching | Based on dependency count here, not unmeasured perf or memory claims |

See Kong's [Deployment Topologies](https://developer.konghq.com/gateway/deployment-topologies/), [AI Proxy](https://developer.konghq.com/plugins/ai-proxy/), and [AI Proxy Advanced](https://developer.konghq.com/plugins/ai-proxy-advanced/). See APISIX's [Deployment Modes](https://apisix.apache.org/docs/apisix/deployment-modes/) and [ai-proxy-multi](https://apisix.apache.org/docs/apisix/plugins/ai-proxy-multi/). Docs verified 2026-10-01.

Selection tradeoffs remain: APISIX runs on a pinned 3.16.0 source build and standalone runtime, so plugin schemas, dependencies, and protocol support must follow that build's source and live tests rather than latest docs. Home-Lab already hit Lua library, shared-dict, and worker config permission issues—the pinned version matrix and installer must be hardened.

Re-evaluate Kong Traditional when frequent dynamic tenant CRUD, a DB-authoritative control plane, existing Kong integrations, or commercial support are needed; similarly weigh extra dependencies if adopting APISIX's dynamic control plane. Both adapters share the business contract, though plugin, state, and update semantics aren't guaranteed identical. Never run two gateways concurrently in front of the same entrypoint.

## Architecture and Entrypoint

```mermaid
flowchart TD
    U[Codex CLI / Claude Code / Gemini CLI / Antigravity / IDE / SDK]
    C[Caddy HTTPS :443]
    A[APISIX :9080<br/>Auth / ACL / Allowlist / Rate Limit / Routing / Audit]
    N[New API :3000<br/>Catalog / Alias / CPA Channels]
    L[LiteLLM :4000<br/>Official API / Retry / Usage / Cost]
    P[CPA Single-Account Matrix]
    S[Codex / Claude / Antigravity Subscriptions]
    O[OpenAI / Anthropic / xAI Official APIs]
    U --> C --> A
    A --> N --> P --> S
    A --> L --> O
```

The unified private entrypoint is `https://ai-internal.onwalk.net`. Caddy forwards solely to APISIX; IP allowlisting, auth, and business routing live in APISIX. New API and LiteLLM sit side by side—LiteLLM does not front CPA.

| Path | Upstream | Status & Purpose |
| --- | --- | --- |
| `/v1/chat/completions` | New API | CPA OpenAI Chat-compatible route; live call pending |
| `/v1/responses` | New API | Codex Responses route; live call pending |
| `/v1/messages` | New API | Claude Messages route; live call pending |
| `/v1/models` | New API | Model catalog |
| `/litellm/*` | LiteLLM | Reserved path stripping the `/litellm/` prefix |
| `/official/v1/chat/completions` | AI plugin or LiteLLM | TBD; each route must pick exactly one handler |
| Admin UI and admin APIs | Separate restricted route | Browser auth flow pending |

`ai-proxy-multi` is loaded, yet official Provider keys are not injected and official routes lack live verification. Pick explicitly between calling Providers via the plugin vs. LiteLLM to avoid duplicate scheduling, retries, and usage accounting.

## Authentication and Multi-Tenancy

Currently APISIX validates gateway credentials via the `apikey` header, strips it, and forwards; New API's upstream `Authorization` remains separate. Passing APISIX auth does not automatically satisfy New API authorization.

The final client contract must choose either separate client-provided gateway and app credentials, or APISIX injecting scoped upstream credentials per tenant. Finalize that before onboarding third-party apps that can't attach custom headers.

GitOps stores tenant ID, allowed routes, model scopes, rate limits, and enabled state—never secret values. Only a personal Consumer baseline exists today; full cross-tenant denial, rate-limit, and audit acceptance remain pending.

Real client IP trusts forwarded headers only from loopback Caddy. APISIX restores client IP via OpenResty real-IP config before running IP allowlisting; neither APISIX nor business backends listen publicly.

The admin console is also behind Key Auth today, so opening it directly in a browser may return `401`. Define a dedicated browser-friendly admin auth flow.

## CPA Account Matrix and Auth Storage

| Instance | Provider | CPA Login Flag | Account Identifier |
| --- | --- | --- | --- |
| `cpa-codex-01` | Codex | `--codex-device-login` | `<codex-account-1-email>` |
| `cpa-codex-02` | Codex | `--codex-device-login` | `<codex-account-2-email>` |
| `cpa-claude-01` | Claude | `--claude-login` | `<personal-account-email>` |
| `cpa-antigravity-01` | Antigravity | `--antigravity-login` | `<personal-account-email>` |
| `cpa-grok-01` | xAI / Grok | `--xai-login` | Not yet deployed |

Each instance owns an isolated Unix user, port, config, auth directory, and New API Channel. OAuth bundles stay exclusively in the node's local encrypted `/var/lib/ai-aggregator/cpa/<instance-id>/auth/` directory (mode `0700`)—never in Git, Vault, plaintext DB, Terraform state, CI artifacts, or logs.

Auth formats between standalone CodeAgent CLIs and CPA aren't guaranteed to match. The aggregator uses CPA's own login flow to produce credentials. CPA + CodeAgent nodes use the `ai_desktop` role baseline (2C4G recommended; verify 2C2G minimum under real load). Gateway capacity needs separate load testing—don't treat CPA node specs as full gateway sizing.

### Google: Antigravity / Gemini CLI

Both Antigravity and Gemini CLI sit under Google in the account matrix while tracking login status separately. The AI Desktop baseline ships Gemini CLI; Antigravity currently runs only the CPA adapter without the full desktop app. `cpa-antigravity-01` OAuth does not count as logging in Gemini CLI.

Standalone Gemini CLI login, config, and state belong to the node user; CPA Antigravity OAuth belongs to that instance's encrypted auth directory. Never treat `~/.gemini/config/config.json` as complete credentials or bulk-copy `.gemini/` into CPA or Git.

To add a Gemini CPA upstream, verify Gemini login support in the deployed CPA build first, then add a dedicated instance, account declaration, private port, model mapping, and Channel. Verified `--help` flags today include `--antigravity-login` with no separate Gemini login flag.

Routing Gemini CLI through the unified gateway requires separate verification of supported Providers, base URLs, auth headers, and protocols. OpenAI Chat/Responses and Claude Messages compatibility do not automatically cover Gemini's native protocol; the client must support a compatible Provider or we must add a tested Gemini adapter. Official Google Gemini API support is a future extension; current official Providers remain OpenAI, Anthropic, and xAI.

### Four-Platform OAuth Operations TLDR

| Platform | Login Entrypoint | Instance & Conditions |
| --- | --- | --- |
| OpenAI | CPA `--codex-device-login --no-browser` | Two Codex instances each run device login; verify email in browser |
| Anthropic | CPA `--claude-login --no-browser` | Claude instance; follow terminal prompts for auth & callback |
| xAI | CPA `--xai-login --no-browser` | Grok instance not deployed yet; provision GitOps, user, config, encrypted dir, and unit first |
| Google: Antigravity / Gemini CLI | CPA `--antigravity-login --no-browser`; Gemini CLI uses its own login flow | Google CPA currently uses Antigravity adapter; verify both logins separately |

Standard flow: check instance user & encrypted auth dir -> interactive login -> localhost callback tunnel if needed -> verify service active -> verify model & live inference -> activate Channel.

Perform manual logins interactively over SSH one by one:

See [CPA OAuth Operations TLDR](ai-aggregator-cpa-oauth-tldr.md) for per-platform preflight checks, callback tunnels, and post-login verification. Four instances today include two Codex; Grok still requires separate deployment.

Always `cd` into a working directory accessible to the instance user before invoking `runuser`; running from `/root` triggers Go's `stat .: permission denied`.

```bash
ssh -t root@10.79.0.7

runuser -u cpa-codex-01 -- /opt/ai-aggregator/cliproxyapi \
  --config /run/ai-aggregator/cpa-codex-01.yaml --codex-device-login --no-browser
runuser -u cpa-codex-02 -- /opt/ai-aggregator/cliproxyapi \
  --config /run/ai-aggregator/cpa-codex-02.yaml --codex-device-login --no-browser
runuser -u cpa-claude-01 -- /opt/ai-aggregator/cliproxyapi \
  --config /run/ai-aggregator/cpa-claude-01.yaml --claude-login --no-browser
runuser -u cpa-antigravity-01 -- /opt/ai-aggregator/cliproxyapi \
  --config /run/ai-aggregator/cpa-antigravity-01.yaml --antigravity-login --no-browser
```

Run this only after Grok is deployed:

```bash
runuser -u cpa-grok-01 -- /opt/ai-aggregator/cliproxyapi \
  --config /run/ai-aggregator/cpa-grok-01.yaml --xai-login --no-browser
```

Flags match the deployed CPA `--help`. Operators verify the matrix account in the browser; never paste device codes or auth URLs into logs or chat. When a localhost callback is needed, forward the exact port from your Mac:

```bash
ssh -N -L <port>:127.0.0.1:<port> root@10.79.0.7
```

Existing auth files, active services, and readable catalogs do not equal working inference—activate a Channel only after live inference passes.

## Vault and Persistence Contract

GitOps uses these logical paths; KV v2 API inserts `data/` after `kv/`, e.g. `/v1/kv/data/uat/ai-aggregator/database/new-api`.

```text
kv/<env>/ai-aggregator/database/new-api
kv/<env>/ai-aggregator/database/litellm
kv/<env>/ai-aggregator/gateway/caddy
kv/<env>/ai-aggregator/gateway/apisix
kv/<env>/ai-aggregator/gateway/new-api
kv/<env>/ai-aggregator/gateway/litellm
kv/<env>/ai-aggregator/litellm/providers/openai
kv/<env>/ai-aggregator/litellm/providers/anthropic
kv/<env>/ai-aggregator/litellm/providers/xai
```

Database paths store DSNs; Gateway paths hold runtime secrets and TLS refs; Provider paths hold endpoints and API keys. UAT and Prod are authorized separately; services read only their own paths. Runtime secret files live in `/run/ai-aggregator/` with strict permissions.

Legacy `accounts/*`, `instances/*`, `clients/*`, `cpa/*`, and `database/backup` are retired. Database backup credentials follow the existing DB infrastructure contract.

Home-Lab client credentials migrated to `kv/uat/ai-aggregator/gateway/apisix#bootstrap_client_key`. Historical `gateway/kong` records remain temporarily but are no longer a client credential source; never write values into GitOps.

## Repository Handoffs and Deployment Flow

| Project | Responsibility |
| --- | --- |
| `gateway` | Shared contracts, config renderers, adapters, and AI profiles |
| `gitops` | Environments, nodes, domains, matrices, tenants, routes, versions, lifecycle |
| `playbooks` | Installation, systemd, Vault injection, permissions, config rollout |
| `Open Platform Ops Toolkit` | Validation, deployment, verification, and environment promotion |
| `knowledge` | Architecture and implementation documentation |
| `edge-gateway` | Original Cloudflare Worker / Web SaaS functionality |

Ansible entrypoint is `deploy_ai_aggregator.yaml`, main role `roles/vhosts/ai_aggregator_v1`. The CPA baseline uses `deploy_ai_desktop.yml`.

```text
GitOps validate -> stage -> Vault inject / PostgreSQL check
  -> Start CPA / LiteLLM / New API / APISIX
  -> Caddy validate / reload
  -> Manual OAuth -> Protocol / live inference smoke test -> Activate Channel
```

Home-Lab is currently a persistent node deployment; AWS/GCP Spot UAT can be selected via env declaration with TTL—don't apply ephemeral cloud lifecycle rules to Home-Lab. Prod promotion runs separately.

## Existing Evidence and Acceptance Boundaries

The last node inspection confirmed Caddy, APISIX, New API, LiteLLM, and four CPA services active; Kong disabled with nothing listening on `8000/8001`. APISIX, New API, and LiteLLM bind solely to `127.0.0.1:9080/3000/4000`.

Caddy validate and reload passed; unauthenticated HTTPS returned `401`; valid Bearer or `x-api-key` catalog queries returned `200`. That proves entrypoint auth and catalog connectivity only—live inference, streaming, and end-to-end SDK acceptance remain open. Active config uses only `ai-internal.onwalk.net`; `direct-ai.onwalk.net` appears only in old backups.

Caddy currently serves an existing cert injected from Vault; automated issuance isn't wired yet. A LAN IP change previously broke reload and was fixed; pull addresses from inventory going forward rather than hardcoding DHCP IPs.

APISIX fixes included matching Runtime Lua libs, granting workers read access to non-sensitive config, enabling shared dicts required by Prometheus, and configuring real client IP restoration. Converge node-specific scripts back into the Ansible role for reproducible rebuilds.

Remaining acceptance steps in order:

1. Converge GitOps, Ansible role, Vault paths, and docs; verify restart recovery.
2. Complete manual OAuth for all four CPAs, run live inference per channel, and enable them.
3. Inject official Provider keys; verify LiteLLM and chosen AI plugin routes.
4. Verify OpenAI Chat, Responses, Claude Messages, streaming, tool calls, and error formats.
5. Verify Codex CLI, Claude Code, Gemini CLI, Antigravity, Android Studio, SDKs, and web SaaS integration; log Google client logins and gateway protocol compatibility separately.
6. Verify cross-tenant denial, rate limiting, auditing, single-CPA fault isolation, and parallel upstream isolation.
7. Verify config rollback and PostgreSQL backup/restore (excluding OAuth bundles and runtime secrets).

Upgrades use pinned versions and checksums: back up non-sensitive configs and DB first, then verify in UAT. Rollback must consider binary version, DB migration compatibility, and APISIX config together; if Caddy reload fails, restore disk config and confirm the previous runtime config stays live.

## Related Docs

- [CPA Manual OAuth TLDR: OpenAI / Anthropic / xAI / Google](ai-aggregator-cpa-oauth-tldr.md): instance checks, per-platform login, callback tunnels, service recovery, and channel acceptance.
- [APISIX Directory Index](./README.md): platform doc navigation.
- [Ansible Historical Delivery Baseline](../../02-iac-devops/ansible/ai-aggregator-v1-architecture-and-delivery.md)
- [Historical Architecture Diagram](../../02-iac-devops/ansible/ai-aggregator-v1-architecture-diagram.md)
- [Vault and GitOps Specification](../../02-iac-devops/ansible/ai-aggregator-vault-and-gitops-specification.md)

The historical docs above reference Kong, dual domains, or outdated state; this document governs current Home-Lab selection, while live GitOps and host state remain authoritative.

## Final Integration & Verification TLDR

After completing OAuth, follow [AI Aggregator Gateway Integration and Verification TLDR](ai-aggregator-client-acceptance-tldr.md) for unified token, OpenAI/Anthropic SDK, model catalog, streaming, and IDE/Agent acceptance. Clients pass `AI_GATEWAY_CLIENT_KEY`; APISIX authenticates and injects the separate internal New API token without requiring custom SDK auth headers.

On 2026-10-01 internal auth was fixed: Bearer and `x-api-key` catalog queries both returned `200`, and four New API channels were enabled. Live inference remains incomplete: Claude returned upstream `403`, Google failed, and GPT had no passing evidence yet. Latest snapshots and runnable commands live in the TLDR above—do not equate visible catalogs with working inference.
