---
title: Vault KV v2 Credential Governance, Security Red Lines, and Phased Implementation Roadmap
description: Defines Vault Server KV v2 credential path conventions, least-privilege policies, runtime security boundaries, and phased acceptance plans for the SRE 4-Bot closed-loop plugin extensions.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-sre-vault-kv-and-roadmap
status: proposed-not-applied
date: 2026-12-02
tags:
- vault
- kv-v2
- security
- least-privilege
- owl
- roadmap
- reference
---

# 04 · Vault KV v2 Credential Governance, Security Red Lines, and Phased Implementation Roadmap

> [!IMPORTANT]
> **Document status: Planning draft (`proposed-not-applied`)**. This document follows the Vault KV v2 naming conventions in [CMDB Multi-Cloud Collection and Database Vault Path Plan](../../../../internal/ops/plans/cmdb-vault-paths.zh.md) and [Multi-Cloud Resource Three-Tier Permissions and Vault Security Integration Whitepaper](../../whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper.md). It declares path contracts, field schemas, and authorization boundaries and **does not create real Vault entries, policies, or roles**.

---

## 1. Vault Server KV v2 Credential Storage Specification

All external integration credentials (Guance Owl, Prometheus/VictoriaMetrics/Alertmanager, Webhook HMAC, GitHub/GitLab automation tokens) are **consolidated into Vault Server KV v2**, eliminating scattered storage across repository `.env` files, `localStorage`, or plaintext plugin config files.

### 1. Logical Paths and Field Contracts (`kv/<scope>/svc.plus/...`)

> Note: The table below lists KV v2 **logical paths**. Reading over the Vault HTTP API requires inserting `/data/` after the mount (`kv`) (e.g., `kv/data/observability/datakit/hk-commercial`), and listing metadata uses `/metadata/`. Only administrators or rotation workflows hold write and list permissions.

| Purpose | Logical KV v2 Path | Field Contract & Security Constraints |
|---|---|---|
| **Guance Owl CLI exchanged credentials** | `kv/observability/datakit/<workspace>` (default `hk-commercial`; scoped: `kv/<scope>/observability/datakit/<workspace>`) | `OWL_REGISTRY_ENDPOINT`, `OWL_TOKEN` (plus shared observability fields such as `DATAWAY_URL`, `OTEL_EXPORTER_OTLP_ENDPOINT`); **never store one-time `OWL_TEMP_CODE`**—only post-exchange long-lived credentials; read-only scope preferred by default |
| **Observability (VictoriaMetrics / Prom / Loki / Tempo / Guance Cloud)** | `kv/observability/datakit/<binding>` (default `hk-commercial`, e.g., `-mount="kv" "observability/datakit/hk-commercial"`) | `region`, `metrics_url`, `logs_url`, `traces_url`, `alertmanager_url`, `auth_type` (`none` \| `bearer` \| `basic` \| `df-api-key` \| `api-key`), `df_api_key` / `bearer_token`, `username`, `password`, and DataKit/OTLP reporting fields `DATAWAY_*` / `OTEL_EXPORTER_OTLP_*` (grant `read` query scope only) |
| **Standard alert Webhook signing secrets** | `kv/<scope>/svc.plus/services/sre-agent-loop/webhooks/<source>` | `source` (`alertmanager` / `owl`), `hmac_secret`, `allowed_issuers`, `rotated_at`; consumed by Host webhook verification |
| **Git Forge automation credentials (GitHub / GitLab / Gitea)** | `kv/<scope>/svc.plus/services/sre-agent-loop/integrations/git/<forge>/<org>` | `api_base_url`, `token` / GitHub App Installation private key reference, `allowed_repos`; restricted to `issues` read/write and opening `pull_requests` (Draft PR); **forbid `repo:admin` and direct pushes to protected branches** |
| **Optional ACP local CLI API keys (when not using local OAuth)** | `kv/<scope>/svc.plus/services/sre-agent-loop/integrations/acp/<engine>` | `engine` (`codex` / `gemini` / `grok-build`), `env_vars` (restricted API key map); prefer existing local logged-in CLI sessions (no static keys); **Claude Code CLI strictly prohibited** |

- `<scope>` is strictly isolated by environment: `dev`, `uat`, `shared`, `prod`. By default, UAT/desktop plugins may read only their matching environment or explicitly granted `readonly` records; **cross-environment reuse and wildcard grants like `kv/data/*` or `shared/*` are prohibited**.

---

## 2. Vault Integration Chain for Desktop and Remote Execution

```mermaid
flowchart LR
  User["Engineer / DSH Desktop"] -->|"OAuth / X-Vault-Token (short-lived)"| VaultConn["dsh-connectors · vault-server"]
  CI["CI / Server Bot (OIDC JWT)"] -->|"Vault OIDC / JWT Role"| VaultSrv["Vault Server (KV v2)"]
  VaultConn -->|"Host reads kv/data/<scope>/svc.plus/... into memory"| HostCache["Host Controlled Memory Session\n(never enters browser / localStorage / disk cache)"]
  VaultSrv --> VaultConn
  VaultSrv --> CI
  HostCache -->|Trim to least-privilege per role| OwlAdapter["dsh-connector-owl / otel-prom"]
  HostCache -->|Inject single-call env + scrub immediately| AcpSpawn["dsh-subagent-acp (git worktree)"]
  HostCache -->|"Pass Issue/PR API Header only"| GitSync["dsh-workbench-analytics / GitHub"]
```

### 5 Hard Rules for Runtime Credential Delivery
1. **Desktop connector reuses `dsh-connectors`'s `vault-server`**:
   - Users configure `baseUrl` (HTTPS) and `namespace` once in XWorkmate **Settings → Connectors → Vault Server** and authenticate via a short-lived token / OIDC; the connector session credential is managed by Host `@deepseek-ai/dsh-credentials`.
   - `dsh-connector-owl`, `dsh-connector-otel-prom`, and `dsh-sre-agent-loop` subsequently fetch exact `kv/data/...` records live or cache them briefly in **Host memory**—single source of truth in Vault, zero plaintext persisted locally.
2. **Never pass tokens in CLI arguments or config profiles**:
   - Passing `--token <secret>` via argv is strictly forbidden to prevent exposure in `ps`, shell history, audit logs, or `owl bug-report`. Deliver credentials to child processes only via controlled process `env` or `0600` temporary credential files deleted immediately after use.
3. **Mandatory credential scrubbing**:
   - When `dsh-subagent-acp` spawns `codex` / `gemini` / `grok-build` CLI, the Host constructs an allowlisted child environment: keeping only the auth variables required by that CLI while **stripping `VAULT_TOKEN`, other environments' monitoring write keys, Git admin tokens, and cloud account credentials** to prevent accidental reads or exfiltration during debugging or testing.
4. **Zero leaks in frontend and caches**:
   - All `/plugins/*` HTTP routes return only redacted metadata (`vaultPath`, `configured: true`, `login`, `lastSyncAtMs`), never sending tokens into WebView DOM.
   - `DSH_HOME/storages/workbench-analytics-github.json`, `workbench-analytics-board.json`, and `./owl-reports/*.md` must contain no tokens, endpoint secret query parameters, or internal auth headers.
5. **Automatic redaction in errors and logs**:
   - All exception stacks, HTTP errors, and output strings must undergo regex and known-secret string redaction before surfacing to AgentTeams or the workbench (reusing the proven `redactSecret` pattern from `dsh-workbench-analytics`).

---

## 3. Agent / Vault Policy Least-Privilege Matrix

| Policy / Bot Identity | Allowed Vault KV v2 Read Path Prefixes | Prohibited Credentials | Companion Host `tool_policy` Constraint |
|---|---|---|---|
| **`sre-alert-oncall`** (Alert Bot) | `kv/data/<scope>/svc.plus/services/sre-agent-loop/webhooks/*`<br>`kv/data/observability/datakit/*` (read-only query subset) | Git PR write tokens, ACP write permissions, any deployment/database write credentials | Triage, alert queries, and low-risk read-only checks only |
| **`ops-analyst`** (OPS Bot) | `kv/data/observability/datakit/*` (read-only view) | Git write tokens, webhook secrets, cloud control-plane write keys | `sre-ops-readonly` disables all code-writing tools |
| **`codeagent-fixer`** (CodeAgent Bot) | **Git Draft PR token only (called on behalf of the agent by the Host during PR creation, never exposed to the CLI process)**; local CLI uses its own auth | All observability write credentials, `VAULT_TOKEN`, any PROD business secrets | CLI is locked inside an isolated `git worktree`; direct push to `main` forbidden |
| **Credential rotation admin (Human / Bootstrap Job)** | Create/update permissions on corresponding `/data/` and `/metadata/` paths | — | Persistent Bots and plugins **never hold** Vault write/delete permissions |

---

## 4. High-Risk Operation Safeguards and Circuit Breakers

1. **Human-in-the-loop gates for high-risk actions**:
   - CodeAgent opens **Draft PRs** only. Any merge to `main`, CI/CD rollout trigger, K8s scaling/restart, or broad alert silence **blocks awaiting human approval** by default.
2. **Alert storm suppression and loop circuit breakers**:
   - Cooldown-based deduplication keyed by `fingerprint` (Monitor ID + Service + Env) prevents the same outage from spawning duplicate AgentTeams runs.
   - `quality-gates` enforces `maxRepairAttempts: 2`, alongside hard timeouts and output size caps on every `owl` query and ACP CLI execution. Exceeding limits immediately marks the workbench board card **`Failed` (`failed`)** and escalates to a human.

---

## 5. Phased Implementation Roadmap and Acceptance Criteria

| Phase | Scope & Deliverables | Key Acceptance Gates | Status |
|---|---|---|---|
| **Step 0: Vault paths ready & local Owl verified** | ① Create dev/test read-only paths in Vault KV v2 per this spec;<br>② Obtain real `OWL_REGISTRY_ENDPOINT` and one-time `OWL_TEMP_CODE`, install per `owl/skill.md`, and verify `owl sync/list/show`;<br>③ Import `owl-diagnostics/SKILL.md` | `owl --help`, `owl config show` (no plaintext token output), `owl sync`, `owl category list`, and `owl show` all pass; Vault `kv/data/...` readable | Pending |
| **Phase 1: `@ai-workspace-lab/dsh-subagent-acp`** | Independent optional plugin repo; standard ACP JSON-RPC stdio client bridging local `codex` / `gemini` / `grok-build` CLIs (Claude Code CLI strictly prohibited), supporting `readonly` & `worktree_repair` modes + credential scrubbing + unit tests | Vitest + `tsc` + `tsdown` green; real-repo verification of read-only analysis and isolated `git worktree` repair with Host-captured test exit codes | Pending start |
| **Phase 2: `@ai-workspace-lab/dsh-connector-owl` & `dsh-connector-otel-prom`** | Two mutually independent observability connector plugins both reading credentials from Vault `kv/data/...`; Owl plugin includes read-only toolset + Stdio MCP adapter; OTel/Prom plugin connects VictoriaMetrics/Alertmanager | Mock tests + live integration against `vault-server` connector pass; zero plaintext credentials persisted or leaked to WebView | Pending start |
| **Phase 3: `@ai-workspace-lab/dsh-sre-agent-loop`** | 4-Bot AgentTeams `profiles` + `toolPolicies` + `quality-gates` + standard Alertmanager v4 / CloudEvents entrypoint + `SKILL.md` Runbook orchestration | Fault-injection drill completes `Alert triage → OPS writes ./owl-reports/ RCA → CodeAgent worktree repair → SRE reviews Draft PR` | Pending start |
| **Phase 4: End-to-end integration with workbench, Git, and automated tasks** | Incrementally extend `dsh-workbench-analytics` (`owl-incident` board source and observability insight cards) + `dsh-schedule` 10m/30m delayed post-deploy verification | After merging the fix PR, the scheduled job re-queries metrics and automatically moves the board card to `Done` while updating the GitHub Issue | Pending start |

---

## Related Documents

- [Series Overview README](README.md)
- [01 · Composable Plugin Architecture and Decoupled Extension Specification](01-composable-plugin-architecture.md)
- [02 · 4-Bot Role Contracts, AgentTeams Orchestration, and End-to-End Closed Loop](02-bot-roles-agent-teams-and-closed-loop.md)
- [03 · De Facto Standards Alignment, Owl CLI Reuse, and ACP Local Code Agent Bridging](03-owl-cli-acp-bridge-and-open-standards.md)
- [CMDB Multi-Cloud Collection and Database Vault Path Plan](../../../../internal/ops/plans/cmdb-vault-paths.zh.md)
