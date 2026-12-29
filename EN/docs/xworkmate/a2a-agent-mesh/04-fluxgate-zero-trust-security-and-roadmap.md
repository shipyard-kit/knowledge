---
title: Fluxgate Edge Gateway, Zero-Trust Security Model, and Phased Delivery Roadmap
description: Defines configuration specs for Fluxgate (Rust + Pingora) handling A2A long-lived SSE streams and hybrid routing, accounts.svc.plus JWKS authentication and Vault KV v2 credential contracts, end-to-end OTel observability and dual-layer cost circuit breakers, and the cross-repository delivery roadmap from Step 0 through Phase 2.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-a2a-agent-mesh-04-security-roadmap
status: proposed-not-applied
date: 2026-12-16
tags:
- fluxgate
- zero-trust
- vault
- jwks
- observability
- roadmap
- reference
---

# 04 · Fluxgate Edge Gateway, Zero-Trust Security Model, and Phased Delivery Roadmap

> [!IMPORTANT]
> **Document Status: Draft Plan (`proposed-not-applied`)**. Fluxgate configuration samples, Vault KV v2 logical paths, and the Phase 0–2 cross-repository task matrix in this document are target implementation designs containing no real secrets or internal network addresses; verification stages that have not actually been executed strictly remain unaccepted.

---

## 1. Fluxgate Edge Gateway and Zero-Buffer SSE Configuration Specification

On 1 vCPU / 1 GB RAM edge VPS nodes or K3s hybrid ingress deployments, traditional Go gateways (such as Caddy) are prone to OOM under sustained long-lived streams due to Go runtime memory retention (measured peak RSS reaches 171–248 MiB). By contrast, **Fluxgate** (built on **Rust + Cloudflare Pingora**) uses only ~`5.4 MiB` idle RSS, stays stably in the `34–105 MiB` range under load, and offers features naturally suited to an A2A service mesh:

- **Zero-buffer streaming pipeline**: `message/stream` and `tasks/resubscribe` SSE frames pass directly through without proxy buffering delaying incremental events;
- **Client-disconnect 499 noise reduction**: Maps downstream-disconnect `RST_STREAM` events to clean HTTP 499 responses to avoid false-positive alert storms;
- **Pure-Rust ACME DNS-01 + Vault KV v2 CAS multi-node certificate sharing**: Multi-node edge ingress points synchronize certificates automatically;
- **`--strict-gitops` and `ArcSwap` seamless hot reload**: Non-sensitive declarations ship via GitOps, and hot reloads never drop active SSE streams.

### 1.1 `Fluxgatefile` A2A Ingress Declaration Spec (Draft Example)

```caddyfile
{
    http_port 8080
    grace_period 15s
    metrics 127.0.0.1:9102
    log {
        level INFO
    }

    vault {
        addr env(VAULT_ADDR)
        auth approle
        sync dns kv/data/<env>/fluxgate/dns-tokens 5m
    }
}

a2a.svc.plus {
    tls {
        issuer acme {
            email ops@svc.plus
            ca letsencrypt
        }
        dns cloudflare {vault.dns.cf_api_token}
        renew_before 30d
        storage vault kv/data/<env>/fluxgate/certs
    }

    @health path /healthz /readyz
    handle @health {
        reverse_proxy http://a2a-orchestrator.a2a-mesh.svc.cluster.local:8080
    }

    # Long-lived SSE streams and resubscribes: always route directly to K3s Go Origin, never short-timeout Serverless edge
    @a2a_stream {
        path /a2a/v1/agents/* /a2a/v1/tasks/*
        header Accept *text/event-stream*
    }
    handle @a2a_stream {
        reverse_proxy http://a2a-orchestrator.a2a-mesh.svc.cluster.local:8080
    }

    # Fast discovery and async submissions: edge CF Worker primary + K3s Go Origin fallback
    @a2a_rpc {
        path /.well-known/agents.json /a2a/v1/*
    }
    handle @a2a_rpc {
        hybrid_proxy {
            mode weighted_failover
            sticky_key header(Authorization)
            retry_safe_methods GET HEAD OPTIONS

            upstream cf_edge https://<task-session-orchestrator-edge-host> {
                weight 80
                rewrite_host <task-session-orchestrator-edge-host>
                header_up X-Forwarded-By fluxgate-a2a
                connect_timeout 800ms
                read_timeout 2000ms
                fallback_on_status 429 501 502 503 504 522 524
            }

            upstream go_origin http://a2a-orchestrator.a2a-mesh.svc.cluster.local:8080 {
                weight 20
                role fallback
                connect_timeout 2000ms
                read_timeout 30000ms
            }
        }
    }
}
```

Before going live, enforce the offline validation gate:

```bash
fluxgate validate --strict-gitops --offline --config /etc/fluxgate/Fluxgatefile
```

---

## 2. Zero-Trust Authentication, Authorization, and Vault KV v2 Credential Path Contract

### 2.1 `accounts.svc.plus` JWKS Offline Verification and Scope Model

Reusing the existing `accounts.svc.plus/.well-known/jwks.json` (Ed25519 / RS256), every A2A ingress validates short-lived Bearer JWTs and injects `sub` (mapped to `owner_id`) and `roles` / `scopes` into the downstream request context:

| Scope | Permitted Operations | Applicable Principals |
| :--- | :--- | :--- |
| `a2a:discover` | Read `agents.json` and `agent-card.json` | Authenticated IDE Bridge, DSH Host, Peer Agent |
| `a2a:invoke` | Call `message/send`, `message/stream`, `tasks/get`, `tasks/cancel`, `tasks/resubscribe` | Authorized Orchestrator / Bridge / Agent |
| `a2a:approve` | Submit human resumption decisions for `input-required` (still subject to local secondary gate) | Console or controlled CLI sessions initiated by human operators |
| `a2a:admin` | Register / deregister `a2a_agent_cards` | CI / GitOps operations identities only |

### 2.2 Vault KV v2 Logical Paths and Field Contract

Strictly following platform zero-trust red lines ([Multi-Cloud IAM & Vault Security Whitepaper](../../whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper.md)), all sensitive credentials are managed centrally in Vault KV v2 (logical mount `kv`, placeholder environment `<env>` is `sit` / `uat` / `prod`):

| Vault Logical Path | Consumer | Required Fields (Example Key Names; No Plaintext in Repo) | Least-Privilege Policy |
| :--- | :--- | :--- | :--- |
| `kv/<env>/svc.plus/services/a2a-agent-mesh/orchestrator` | `task-session-orchestrator` | `TASK_SCHEDULER_TOKEN`, `DATABASE_URL` | Readable only by Orchestrator Pod/Worker |
| `kv/<env>/svc.plus/services/a2a-agent-mesh/bridge` | `a2a-mcp-bridge-go` | `A2A_CLIENT_JWT_SIGNING_OR_EXCHANGE_CRED`, `MCP_BRIDGE_BEARER_TOKEN` | Readable only by Bridge ServiceAccount |
| `kv/<env>/svc.plus/services/a2a-agent-mesh/go-sre-observer` | `go-sre-observer` | `TASK_SCHEDULER_TOKEN`, `INFRA_MCP_READONLY_TOKEN` | Read-only observability tokens only; no write credentials |
| `kv/<env>/svc.plus/services/a2a-agent-mesh/dsh-headless-worker` | `dsh-headless-worker` | `A2A_WORKER_SERVICE_TOKEN`, `GIT_FORGE_DRAFT_PR_TOKEN` | Read-only plus Draft PR creation only; no `main` merge or production deploy tokens |

### 2.3 Five Core Security Red Lines

1. **Prevent Cross-Boundary Credential Leakage**: All MCP tool outputs, A2A artifacts, DSH Kanban summaries, and `qmd` notes must undergo regex-based sensitive data redaction; never print Bearer tokens, cookies, or private keys in logs.
2. **Prevent Unbounded Multi-Hop Recursion**: A2A tasks carry `hop_depth` (initially `0`), incremented by `1` on each cross-agent delegation. Hard default limit is `max_hop_depth = 3`; exceeding it returns `rejected` immediately.
3. **Dual Gate on Write Operations**: Any repository modification or cluster state change must trigger `input-required` at the A2A layer and pass the local `Permission Gate` at the DSH layer, emitting only a Draft PR from a physically isolated `git worktree`.
4. **Isolated Use of `obsyAgentTeams`**: Never pass production cluster write credentials or unredacted source code to `obsyAgentTeams`; outages in its control plane must not affect the self-hosted primary A2A mesh.
5. **Public Repository Documentation Hygiene**: `knowledge` and public code repositories must never contain private admin ports on real domains, real secrets, tokens, or local absolute directory paths.

---

## 3. End-to-End Observability and Dual-Layer Circuit Breaking

### 3.1 OpenTelemetry Trace Propagation

Propagate W3C `traceparent` and Baggage uniformly from desktop IDE / DSH into the backend service mesh:

- **Standard Span Attributes**: `a2a.task_id`, `a2a.context_id`, `a2a.agent_id`, `a2a.skill_id`, `a2a.hop_depth`, `dsh.card_id`, `mcp.tool_name`.
- **Telemetry Destination**: Reported uniformly to `observability.svc.plus` (VictoriaMetrics metrics + VictoriaLogs structured logs + VictoriaTraces distributed traces + Grafana unified alerting dashboards).

### 3.2 Dual-Layer Cost and Loop Circuit Breaking

- **Mesh Control-Plane Circuit Breaker (Orchestrator / Bridge / Agent)**:
  - `max_hop_depth <= 3` prevents cyclic agent-to-agent delegation deadlocks;
  - `max_consecutive_tool_errors = 2` prevents runaway retries on invalid arguments or auth errors from burning tokens;
  - Default `lease_seconds = 60` plus monotonic `fencing_token` prevents zombie workers from executing duplicate work.
- **Workbench Budget Circuit Breaker (`dsh-task-board`)**:
  - The local ledger strictly enforces `spendBudgetTokens` (daily token consumption cap) and `runLaunchWidth` (max concurrent sessions), failing closed before enqueueing once thresholds are reached.

---

## 4. Phased Implementation and Cross-Repository Acceptance Roadmap

Advance across three phases — "document contracts first → local POC integration second → self-hosted production hardening third". Each repository opens its own branch and PR; cross-repo out-of-scope edits or claiming acceptance without running actual verification are prohibited:

| Phase | Goal & Scope | Repositories / Deliverables | Exact Verification Commands & Acceptance Gate |
| :--- | :--- | :--- | :--- |
| **Step 0: Architecture Freeze** *(this doc series)* | Freeze ADR-001 selection, Agent Card / MCP Bridge contracts, Orchestrator incremental DDL, and security red lines | `ai-workspace-services/knowledge` (`docs/reference/xworkmate-a2a-agent-mesh/*`) | `git diff --check` zero warnings; all relative links valid; zero secrets or local path leaks; PR merged into `main` |
| **Phase 1A: Dual-Language Bridge + First Go Agent POC** | Implement `go-sre-observer` (read-only against `Infrastructure-MCP-Server`) and `a2a-mcp-bridge-go` / `a2a-mcp-bridge-ts`; extend `task-session-orchestrator` with incremental DDL and baseline A2A routes | `task-session-orchestrator`; new or selected Go/TS A2A Bridge repos | `go test -race ./...`; TS `vitest run` / `tsc --noEmit`; verify cross-language discovery of `agent-card.json`, SSE `message/stream`, and >25s async `a2a_get_task` continuation |
| **Phase 1B: Local DSH Integration & Headless Worker** | Connect Bridge via `dsh-connectors` first (Path A); evaluate `zyfgood/dsh-a2a` / `ryubyte/dsh-a2a` in an isolated Profile (Path B); verify `DSH Headless Worker` `input-required` and `qmd` handoff | `dsh-connectors`; isolated DSH Profile config; optional `@ai-workspace-lab/dsh-a2a-server` | `npm run check` / `pnpm test`; all 6 security and lifecycle tests pass in isolated Profile; confirm `input-required` integrates with local `Permission Gate` without leakage |
| **Phase 2: Self-Hosted Production Hardening** | Deploy Fluxgate A2A ingress, configure `accounts.svc.plus` JWKS offline verification, land Vault KV v2 credentials & ExternalSecrets, wire OTel traces to `observability.svc.plus`, enable Form B/A routing split | `gitops` (K3s HelmRelease / Fluxgatefile); `playbooks` (Vault / edge nodes); `fluxgate` | `fluxgate validate --strict-gitops --offline` passes; K3s `kubectl` health & non-root securityContext check; 1 GB VPS SSE long-stream RSS stability test; fault drill confirming `fencing_token` rejects stale worker writes |
