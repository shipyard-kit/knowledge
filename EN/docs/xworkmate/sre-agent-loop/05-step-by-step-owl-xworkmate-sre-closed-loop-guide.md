---
title: Guance Owl + XWorkmate Virtual AI Operations Team (4-Bot SRE Closed Loop) Step-by-Step Implementation, Deployment, and Agent Teams Verification Guide
description: Complete architecture topology, Step 1–Step 8 end-to-end deployment manual, troubleshooting checklist, and TC-01–TC-10 Agent Teams verification test suite for the implemented Guance Owl CLI (v1.10.0) and 4 independent optional XWorkmate DeepSeek Harness plugins.
entity: xworkmate
doc_type: guide
lang: en
slug: xworkmate-sre-closed-loop-step-by-step
status: active
date: 2026-12-02
tags:
- xworkmate
- deepseek-harness
- dsh
- owl
- guance
- vault
- agent-teams
- sre
- acp
- mcp
- deployment
- test-cases
---

# Guance Owl + XWorkmate Virtual AI Operations Team (4-Bot SRE Closed Loop) Step-by-Step Implementation, Deployment, and Agent Teams Verification Guide

> [!IMPORTANT]
> **Document nature**: Unlike planning drafts [01](01-composable-plugin-architecture.md)–[04](04-vault-kv-credentials-security-and-roadmap.md), this document is an **implementation and acceptance manual validated against shipped code and live hosts**, covering end-to-end deployment and configuration for **Guance Owl CLI (`v1.10.0`)**, **XWorkmate (`@deepseek-ai/dsh@0.2.2-rc.5` distribution)**, the **unified Vault Server KV v2 credential plane**, **4 independent optional plugins (`builtIn: false`)**, and **10 end-to-end test cases (`TC-01`–`TC-10`)** targeting the `@nanmicoder/dsh-agent-teams@0.1.31` workflow.  
> All secrets, tokens, and keys in commands and examples are replaced with `<...>` placeholders. **Never commit real credentials to documentation or Git repositories.**

---

## 1. Solution Panorama and Plugin Architecture Overview

This solution combines **Guance Cloud Owl CLI + `owl-diagnostics` Skill**, **OpenTelemetry / Prometheus observability queries**, **local ACP Code Agents (Codex / Gemini / Grok-build CLI; Claude Code CLI strictly prohibited)**, and **XWorkmate 4-Bot SRE closed-loop orchestration** into a **freely pluggable, zero-hardcoded-kernel (`builtIn: false`)** desktop AI operations closed loop:

1. **Zero hardcoding in the host shell**: `@ai-workspace-lab/xworkmate-ui-layout` in XWorkmate (`ai-workspace-lab/xworkmate-app`) exposes only generic UI slots `bot-team.status-cards` and `bot-team.sections`, with zero coupling to concrete connectors or SRE business logic;
2. **Independently delivered capability base**: `dsh-subagent-acp`, `dsh-connector-owl`, `dsh-connector-otel-prom`, and `dsh-sre-agent-loop` each live in a separate Git repository, binding optional host services (`connectors`, `credentials`, `tools`, `webServer`, `slots`, `layout`, `uiWorkspace`, `schedule`) on demand via Cordis `ctx.inject(...)` and gracefully degrading if any plugin is absent;
3. **Unified Vault KV v2 credential control plane**: Guance Owl and OTel/Prom share the Vault KV v2 logical path `kv/observability/datakit/hk-commercial` (API: `/v1/kv/data/observability/datakit/hk-commercial`). Host `dsh-connectors` (`vault-server`) paired with `dsh-credentials` handles encrypted reads, in-memory injection, and full redaction of logs and responses;
4. **Separation of powers + human merge gate**: Alert triage (read-only) ≠ OPS root cause analysis (read-only + Markdown RCA) ≠ CodeAgent isolated repair (edits strictly inside temporary `git worktree`, runs checks, opens Draft PR) ≠ human merge confirmation (`awaiting_human_review`) and delayed post-deploy verification (`sre_schedule_post_verify`).

### 1.1 End-to-End System Architecture

```mermaid
flowchart TB
  subgraph HostShell["XWorkmate Desktop Shell (dsh@0.2.2-rc.5)"]
    UILayout["xworkmate-ui-layout\n(bot-team.status-cards & bot-team.sections)"]
    Connectors["@ai-workspace-lab/dsh-connectors\n(vault-server connector + dsh-credentials)"]
    TeamsCore["@nanmicoder/dsh-agent-teams@0.1.31\n(Staged Plan / DAG Scheduler / Quality Gates)"]
    Workbench["@ai-workspace-lab/dsh-workbench-analytics\n& @deepseek-ai/dsh-schedule"]
  end

  subgraph OptionalPlugins["4 Independent Optional Plugins (builtIn: false)"]
    ACP["@ai-workspace-lab/dsh-subagent-acp\n(acp_readonly_run / acp_worktree_repair)"]
    OwlPlug["@ai-workspace-lab/dsh-connector-owl\n(owl_sync / owl_show / owl_exec_readonly)"]
    OtelPlug["@ai-workspace-lab/dsh-connector-otel-prom\n(obs_promql / obs_logql / obs_trace / obs_alertmanager)"]
    SreLoop["@ai-workspace-lab/dsh-sre-agent-loop\n(sre-closed-loop Profile & DAG orchestration)"]
  end

  subgraph VaultAndLocal["Credentials and Local Runtime"]
    Vault["HashiCorp Vault KV v2\n(kv/observability/datakit/hk-commercial)"]
    OwlCli["Local Owl CLI v1.10.0\n(~/.local/bin/owl + ~/.owl/)"]
    LocalAcp["Local ACP Code Agents\n(codex / gemini / grok-build CLI)"]
  end

  subgraph ExternalObs["External Observability Platforms & Alert Sources"]
    GuanceHK["Guance Cloud Hong Kong\n(cn6-owl-api.guance.one / cn6-openapi.guance.one)"]
    OSSStack["Open-Source Stack (Optional)\n(VictoriaMetrics / Loki / Tempo / Alertmanager)"]
  end

  UILayout -->|Dynamic slot rendering| ACP & OwlPlug & OtelPlug & SreLoop
  Connectors -->|vault-server & credentials| OwlPlug & OtelPlug
  Vault -->|HTTPS / X-Vault-Token| Connectors
  OwlPlug -->|env injection or local DPoP| OwlCli
  OwlCli -->|HTTPS / DPoP or DF-API-KEY| GuanceHK
  OtelPlug -->|PromQL / LogQL / Trace / Alerts| GuanceHK & OSSStack
  ACP -->|stdio JSON-RPC 2.0 + isolated git worktree| LocalAcp
  SreLoop -->|Profile / Tool Policies / Webhook| TeamsCore & Workbench
  SreLoop -->|Optional observability & repair calls| OwlPlug & OtelPlug & ACP
```

### 1.2 Full Matrix of Repositories, Plugins, Slots, and Routes

| Repository | Verified Baseline Commits | Core Role (`builtIn`) | UI Slot Registration (`bot-team.*`) | Registered Tools (`tools`) / Skills | Desktop HTTP Routes (`verifyDesktop`) |
| --- | --- | --- | --- | --- | --- |
| `ai-workspace-lab/xworkmate-app` | `cf2ab944`, `38faf8b7` | Distribution shell (generic slots + `dsh-connectors` sync) | Host provides `bot-team.status-cards` & `bot-team.sections` | — | `/plugins/connectors/test`, `/plugins/connectors/vault/local-token` |
| `ai-workspace-lab/dsh-connectors` | `b279ef3` | Connector & credential infrastructure | Mounted under Settings → Connectors | `mcp-bridge` dynamic tools | `POST /plugins/connectors/test`, `POST /plugins/connectors/vault/local-token` |
| `ai-workspace-lab/dsh-subagent-acp` | `f3743ee` | ACP stdio subagent & isolated `git worktree` repair (`builtIn: false`; **Claude Code CLI strictly prohibited**) | `bot-team.status-cards` (`id: subagent-acp-status`, `order: 10`) | `acp_readonly_run`, `acp_worktree_repair`; Providers: `codex-acp`, `gemini-acp`, `grok-build-acp` (`grok agent stdio`) | `GET /plugins/subagent-acp/status` |
| `ai-workspace-lab/dsh-connector-owl` | `ad5055f` | Guance Owl CLI adapter, inline config panel & stdio MCP bridge (`builtIn: false`) | `bot-team.status-cards` (`id: connector-owl-status`, `order: 20`) | `owl_sync`, `owl_show`, `owl_exec_readonly`, `owl_data_show` (also registered under `guance-owl` connector) | `GET /plugins/connector-owl/status`, `POST /plugins/connector-owl/sync`, `GET`/`POST /plugins/connector-owl/config` |
| `ai-workspace-lab/dsh-connector-otel-prom` | `63f0671` | OTel / Prometheus / Loki / Tempo / Alertmanager / Guance OpenAPI (`builtIn: false`) | `bot-team.status-cards` (`id: connector-otel-prom-status`, `order: 30`) | `obs_promql_query`, `obs_logql_query`, `obs_trace_query`, `obs_alertmanager_alerts` | `GET /plugins/connector-otel-prom/status` |
| `ai-workspace-lab/dsh-sre-agent-loop` | `301e89c` | 4-Bot SRE closed-loop orchestration, storm dedup, RCA & workbench sync (`builtIn: false`) | `bot-team.sections` (`id: sre-virtual-ops-team`, `order: 10`) | `sre_alert_triage`, `sre_write_rca_report`, `sre_schedule_post_verify`; built-in Skills: `sre-incident-loop`, `ops-rca`, `alert-oncall` | `GET /plugins/sre-agent-loop/{status,profile,incidents}`, `POST /plugins/sre-agent-loop/alerts` |

---

## 2. Virtual AI Operations Team · Observability-Driven Closed Loop (`sre-closed-loop`) and 4-Bot DAG

### 2.1 Core Profile Definition (Aligned with `@nanmicoder/dsh-agent-teams@0.1.31`)

In `dsh-sre-agent-loop/src/profiles.ts`, `SRE_CLOSED_LOOP_PROFILE` defines the declarative 4-Bot incident-response orchestration contract:

- **Profile ID**: `sre-closed-loop`
- **Captain**: `sre-navigator`
- **Description**: `4-Bot SRE closed-loop incident response team: alert triage, read-only observability RCA, isolated worktree repair (Draft PR), and human-gated review + post-deploy verification.`
- **Task planning mode**: `taskPlanning: "seed"` (uses a predefined 4-node dependency DAG)
- **Quality & review policy (`reviewPolicy`)**:
  - `requirementsMinRounds: 1`
  - `codeMaxRounds: 3`
  - `maxRepairAttempts: 2`
  - `requiredReviewers: ["ops-analyst"]`

### 2.2 4-Bot Orchestration Closed-Loop DAG

```mermaid
flowchart LR
  T1["③ Alert Bot\nt1-triage (entry node)\nassignee: alert-oncall\npolicy: sre-alert-oncall"]
  T2["② OPS Bot\nt2-rca (requires: t1-triage)\nassignee: ops-analyst\npolicy: sre-ops-readonly"]
  T3["④ CodeAgent Bot\nt3-repair (requires: t2-rca)\nassignee: codeagent-fixer\npolicy: sre-acp-worktree"]
  T4["① SRE Navigator + OPS Bot Review\nt4-review (requires: t3-repair)\nassignee: ops-analyst\nrequiredReviewers: ops-analyst"]
  Gate["Human Merge Confirmation\n(awaiting_human_review)"]
  Verify["Post-Deploy Delayed Verify\n(sre_schedule_post_verify)"]

  T1 --> T2 --> T3 --> T4 --> Gate --> Verify
```

### 2.3 Role Responsibilities and Least-Privilege Tool Policy Matrix

> All `member` entries automatically inherit `AGENT_TEAMS_MEMBER_TOOLS` (`agent_teams_claim_task`, `agent_teams_update_task`, `agent_teams_send_message`, `agent_teams_status`), and read-only members are prohibited from holding any `AGENT_TEAMS_CAPTAIN_TOOLS`.

| Task Node | Bot Display Name / Member | `tool_policy` | Core Responsibilities & Dependencies | `allow` List | Explicit `deny` List |
| --- | --- | --- | --- | --- | --- |
| **`t1-triage`** (entry node) | **③ Alert Bot** (`alert-oncall`) | `sre-alert-oncall` | Alert normalization, storm fingerprint dedup (`300000` ms cooldown), read-only event/error triage, P0–P3 severity; **no prerequisites** | `owl_query_events`, `owl_get_errors`, `otel_query_metrics`, `otel_query_logs`, `acp_readonly_run`, `sre_alert_triage` + member coordination tools | All `FORBIDDEN_READONLY_WRITE_TOOLS` (`acp_worktree_repair`, `fs_write`, `write_file`, `bash`, `run_command`, `git_push`, `pr_merge`, `prod_deploy`, etc.) plus `sre_write_rca_report` and `sre_schedule_post_verify` |
| **`t2-rca`** | **② OPS Bot** (`ops-analyst`) | `sre-ops-readonly` | Correlates Owl DQL / OTel / Prom / Logs / Traces with read-only source analysis, producing a Markdown RCA separating facts from inferences; **requires: `t1-triage`** | `owl_query_events`, `owl_get_errors`, `owl_query_traces`, `owl_service_topology`, `otel_query_metrics`, `otel_query_logs`, `otel_query_traces`, `prom_query_range`, `acp_readonly_run`, `sre_write_rca_report` + member coordination tools | All `FORBIDDEN_READONLY_WRITE_TOOLS` plus `sre_schedule_post_verify` |
| **`t3-repair`** | **④ CodeAgent Bot** (`codeagent-fixer`) | `sre-acp-worktree` | Applies minimal fixes inside an isolated `git worktree` under `os.tmpdir()/dsh-acp-worktrees/`, runs real tests, and produces Draft PR and rollback notes; **requires: `t2-rca`** | `acp_worktree_repair`, `acp_readonly_run`, `sre_schedule_post_verify` + member coordination tools | All `FORBIDDEN_ADMIN_DEPLOY_TOOLS` (`prod_deploy`, `prod_rollback`, `k8s_apply`, `helm_upgrade`, `terraform_apply`, `vault_write`, `secret_write`, `git_push_main`, `pr_merge`, `admin_exec`) |
| **`t4-review`** | **① SRE Navigator** (`sre-navigator` + `ops-analyst`) | `sre-ops-readonly` + Captain approval | Validates Draft PR fix and test evidence against the RCA report, pauses at `awaiting_human_review` for human merge, and schedules post-deploy verification; **requires: `t3-repair`** | Same as `sre-ops-readonly`; `sre-navigator` orchestrates as Captain under Web Plan / human merge gates | Cannot self-approve own writes, auto-merge to `main`, or mutate production traffic directly |

### 2.4 Bot Team Panel Interactions (`VirtualOpsTeamSection`)

Open **Bot Team · Agent Teams** in the XWorkmate left sidebar to access the dynamically mounted **Virtual AI Operations Team · Observability-Driven Closed Loop** panel and its 4 action buttons:
- **Start 4-Bot SRE Loop**: Opens a new workspace conversation and switches back to the main thread (launching `sre-closed-loop` via AgentTeams);
- **Simulate Alert Drill**: Sends a synthetic drill alert to local `POST /plugins/sre-agent-loop/alerts` to trigger triage, deduplication, incident ledger recording, and workbench board insertion;
- **Open Workbench Board**: Jumps to `@ai-workspace-lab/dsh-workbench-analytics` (or falls back to `task-board`) to inspect the matching Incident card;
- **Refresh**: Pulls latest `/plugins/sre-agent-loop/status`, `/profile`, and `/incidents` status and counters.

---

## 3. Step-by-Step Full Deployment and Configuration Guide (Step 1 – Step 8)

### Step 1: Host Prerequisites

1. Verify runtime toolchain readiness:
   - **Node.js `>= 22`** and **`pnpm`** (required to build and test each independent plugin);
   - **`git`, `curl`, `tar`, `bash`**;
   - **HashiCorp `vault` CLI** (for `vault kv get/patch` against `https://vault.svc.plus`) and local `~/.vault-token`;
   - **Local Code Agent CLI** (at least one, consumed by `dsh-subagent-acp`): `codex` CLI, `gemini` CLI, and/or `grok` CLI (`grok agent stdio`; **Claude Code CLI is strictly prohibited, including `custom` command passthrough**).
2. Confirm the XWorkmate runtime profile directory exists (default macOS path):
   ```bash
   export XW_DSH_HOME="$HOME/Library/Application Support/plus.svc.xworkmate/dsh-home"
   export XW_PROFILE_DIR="$XW_DSH_HOME/profiles/xworkmate-distro"
   ls -la "$XW_PROFILE_DIR"
   ```

---

### Step 2: Install Guance Owl CLI (`v1.10.0`) and `owl-diagnostics` Skill

#### 2.1 Choose the `OWL_REGISTRY_ENDPOINT` for Your Region

> [!CAUTION]
> `OWL_REGISTRY_ENDPOINT` must be the site root URL. **Never append `/api/v1`.**

| Deployment Type | Region / Site | Official `OWL_REGISTRY_ENDPOINT` |
| --- | --- | --- |
| SaaS | China 1 (Hangzhou) | `https://owl-api.guance.com` |
| SaaS | China 2 (Ningxia) | `https://aws-owl-api.guance.com` |
| SaaS | China 4 (Guangzhou) | `https://cn4-owl-api.guance.com` |
| **SaaS** | **China 6 (Hong Kong)** | **`https://cn6-owl-api.guance.one`** |
| SaaS | Global 1 (Oregon) | `https://us1-owl-api.guance.com` |
| SaaS | Europe 1 (Frankfurt) | `https://eu1-owl-api.guance.one` |
| SaaS | APAC 1 (Singapore) | `https://ap1-owl-api.guance.one` |
| SaaS | APAC 2 (Singapore) | `https://ap2-owl-api.guance.com` |
| SaaS | Africa 1 (South Africa) / Indonesia 1 (Jakarta) / Free Zone (Beijing) | `https://za1-owl-api.guance.com` / `https://id1-owl-api.guance.com` / `https://cn3-owl-api.guance.com` |
| Self-hosted / Private | Custom environment | Use the endpoint supplied by your private deployment |

#### 2.2 Install `owl` CLI (China 6 Hong Kong Example)

```bash
OWL_INSTALL_BASE_URL="https://static.guance.com/owl" \
OWL_REGISTRY_ENDPOINT="https://cn6-owl-api.guance.one" \
bash -c "$(curl -fsSL https://static.guance.com/owl/install.sh)" -- --yes --skip-path

export PATH="$HOME/.local/bin:/usr/local/bin:$PATH"
```

- Default binary location: `$HOME/.local/bin/owl` (falls back to `/usr/local/bin/owl` if unwritable);
- Config directory: `$HOME/.owl/config.yaml` (alongside `cache/` and `data/`).

Verify CLI installation and tool catalog sync:

```bash
owl --version
owl config show
owl sync
owl category list -f json | head -n 20
owl list -f json | head -n 20
owl show owl.metric.list
```

> Pass criterion: `owl sync` completes catalog sync and `owl list -f json` outputs the full tool list (verified on Hong Kong site: **15 categories, 83 tools**).

#### 2.3 Install the `owl-diagnostics` Skill

Fetch from the official repository `https://github.com/GuanceCloud/ai-skills/tree/main/owl-diagnostics` and install into the shared local Skill directory `~/.agents/skills/owl-diagnostics/`:

```bash
TMP_SKILLS=$(mktemp -d)
git clone --depth 1 --filter=blob:none --sparse https://github.com/GuanceCloud/ai-skills.git "$TMP_SKILLS"
cd "$TMP_SKILLS"
git sparse-checkout set owl-diagnostics
mkdir -p "$HOME/.agents/skills/owl-diagnostics"
cp -R "$TMP_SKILLS/owl-diagnostics/"* "$HOME/.agents/skills/owl-diagnostics/"
rm -rf "$TMP_SKILLS"
```

Confirm `$HOME/.agents/skills/owl-diagnostics/SKILL.md` is readable. Its core constraints are enforced in code by `dsh-connector-owl` (three-step DQL `owl.data.show_dql_namespace` → `owl.data.check_dql` → `owl.data.query`, 13-digit millisecond timestamps, time window `<= 7 days`, no inline `[5m]` relative windows inside DQL, and checking JSON `success` and `error` fields rather than exit code `0` alone).

---

### Step 3: Configure Guance Query Credentials and Unified HashiCorp Vault KV v2 Path

#### 3.1 Distinguish the Three Guance Credential Types (Most Common Pitfall)

| Credential Type | Typical Prefix / Source | Purpose | Usable for Owl CLI / OpenAPI Queries? | Allowed in Vault KV v2? |
| --- | --- | --- | --- | --- |
| **`DATAWAY_TOKEN` / `OTEL_TOKEN`** | `tkn_...` (36 chars, in DataKit install snippet) | DataKit / OTLP **ingestion** to `cn6-openway.guance.com` | **No** (returns `401 ft.InvalidAPIKey`) | Yes (as DataKit / OTLP ingestion config) |
| **`OWL_TEMP_CODE`** | Generated on Guance Studio Owl integration page (30 min TTL, single-use) | Strictly for one-time `owl login --dpop` exchange | No—cannot be used directly as `OWL_TOKEN` | **Strictly forbidden** (rejected by plugin & baseline) |
| **Workspace API Key (`DF-API-KEY`)** | Guance Console → **Management → API Key Management → Create API Key** | **Read-only queries** against `cn6-owl-api.guance.one` (`OWL_TOKEN`/`OWL_API_KEY`) and `cn6-openapi.guance.one` (`df_api_key`) | **Yes (recommended)** | **Yes** (grant read-only query scope) |

#### 3.2 Write to Unified Vault KV v2 (`kv/observability/datakit/hk-commercial`)

Both `dsh-connector-owl` and `dsh-connector-otel-prom` default to the unified logical path **`kv/observability/datakit/hk-commercial`** (KV v2 API: `/v1/kv/data/observability/datakit/hk-commercial`, CLI `-mount="kv" "observability/datakit/hk-commercial"`).

If `DATAWAY_*` / `OTEL_*` keys already exist at this path, **always use `vault kv patch` to append fields** so existing values are not overwritten:

1. **Append Guance Owl query credentials** (for `dsh-connector-owl`):
   ```bash
   export VAULT_ADDR="https://vault.svc.plus"
   export VAULT_TOKEN="$(cat ~/.vault-token)"

   vault kv patch -mount="kv" "observability/datakit/hk-commercial" \
     OWL_REGISTRY_ENDPOINT="https://cn6-owl-api.guance.one" \
     OWL_TOKEN="<Key-created-in-Guance-Management-API-Key-Management>"
   ```
   > `dsh-connector-owl` resolves keys in priority order: `OWL_API_KEY` → `owl_api_key` → `OWL_TOKEN` → `owl_token` → `token` → `DF_API_KEY` → `df_api_key`. Endpoint fields: `OWL_REGISTRY_ENDPOINT` / `owl_registry_endpoint` / `endpoint` / `registry_endpoint`.

2. **Append Guance OpenAPI (or open-source stack) query fields** (for `dsh-connector-otel-prom`):
   ```bash
   # Option A: Guance Hong Kong OpenAPI (region auto-maps to https://cn6-openapi.guance.one)
   vault kv patch -mount="kv" "observability/datakit/hk-commercial" \
     region="cn-hongkong" \
     metrics_url="https://cn6-openapi.guance.one" \
     logs_url="https://cn6-openapi.guance.one" \
     traces_url="https://cn6-openapi.guance.one" \
     alertmanager_url="https://cn6-openapi.guance.one" \
     auth_type="df-api-key" \
     df_api_key="<Key-created-in-Guance-Management-API-Key-Management>"

   # Option B: Self-hosted open-source stack (VictoriaMetrics / Loki / Tempo / Alertmanager)
   vault kv patch -mount="kv" "observability/datakit/hk-commercial" \
     metrics_url="https://vm.example.com" \
     logs_url="https://loki.example.com" \
     traces_url="https://tempo.example.com" \
     alertmanager_url="https://alertmanager.example.com" \
     auth_type="bearer" \
     bearer_token="<your-bearer-token>"
   ```

3. **Optional: store external alert Webhook HMAC-SHA256 signing secret** (for `POST /plugins/sre-agent-loop/alerts` receiving external cluster alerts):
   ```bash
   vault kv put -mount="kv" "prod/svc.plus/services/sre-agent-loop/webhooks/alertmanager" \
     hmac_secret="<your-webhook-hmac-secret>"
   ```

#### 3.3 Alternative: Local `owl login --dpop` (No Long-Lived Key in Vault)

For single-host usage only, exchange a Studio temp code into a local DPoP binding:

```bash
export PATH="$HOME/.local/bin:$PATH"
owl login --dpop
owl profile list -f json
```

Confirm the `active: true` profile shows `"configured": true`. `dsh-connector-owl` auto-detects `owl profile list -f json` and displays `Ready (Local Owl Profile / DPoP)` (`credentialSource: "cli-profile"`).

---

### Step 4: Deploy and Install the 4 Optional Plugins into XWorkmate

#### 4.1 `builtIn: false` Plugin Declarations and `cordis.patch.yml` Contracts

Each of the 4 optional plugins declares `"dsh": { "builtIn": false, "bundle": { "patch": "./cordis.patch.yml" } }` in `package.json`, with matching `cordis.patch.yml` entries:

- `@ai-workspace-lab/dsh-subagent-acp` → `- insert: [{ id: subagent-acp, name: '@ai-workspace-lab/dsh-subagent-acp' }]`
- `@ai-workspace-lab/dsh-connector-owl` → `- insert: [{ id: connector-owl, name: '@ai-workspace-lab/dsh-connector-owl' }]`
- `@ai-workspace-lab/dsh-connector-otel-prom` → `- insert: [{ id: connector-otel-prom, name: '@ai-workspace-lab/dsh-connector-otel-prom' }]`
- `@ai-workspace-lab/dsh-sre-agent-loop` → `- insert: [{ id: sre-agent-loop, name: '@ai-workspace-lab/dsh-sre-agent-loop' }]`

#### 4.2 Standard Mounting (via `dshmarket` or `profiles/xworkmate-distro/package.json`)

In XWorkmate's runtime profile `$XW_PROFILE_DIR/package.json`, append the 4 plugins and companion plugins under `dependencies` and `dsh.profile.bundles` (leaving the core default distribution manifest untouched):

```json
{
  "dependencies": {
    "@ai-workspace-lab/dsh-workbench-analytics": "github:ai-workspace-lab/dsh-workbench-analytics",
    "@ai-workspace-lab/dsh-subagent-acp": "github:ai-workspace-lab/dsh-subagent-acp",
    "@ai-workspace-lab/dsh-connector-owl": "github:ai-workspace-lab/dsh-connector-owl",
    "@ai-workspace-lab/dsh-connector-otel-prom": "github:ai-workspace-lab/dsh-connector-otel-prom",
    "@ai-workspace-lab/dsh-sre-agent-loop": "github:ai-workspace-lab/dsh-sre-agent-loop"
  }
}
```

#### 4.3 Local Source Build Verification and Incremental Sync (Dev / Pre-Release Flow)

```bash
export XW_PROFILE_NM="$HOME/Library/Application Support/plus.svc.xworkmate/dsh-home/profiles/xworkmate-distro/node_modules/@ai-workspace-lab"

for pkg in dsh-subagent-acp dsh-connector-owl dsh-connector-otel-prom dsh-sre-agent-loop; do
  repo="$HOME/workspaces/ai-workspace-lab/$pkg"
  (cd "$repo" && pnpm install && pnpm run check)
  mkdir -p "$XW_PROFILE_NM/$pkg"
  rsync -a --delete "$repo/lib/" "$XW_PROFILE_NM/$pkg/lib/"
  cp "$repo/package.json" "$repo/cordis.patch.yml" "$repo/README.md" "$repo/README.zh.md" "$XW_PROFILE_NM/$pkg/"
  if [ -d "$repo/skills" ]; then
    rsync -a --delete "$repo/skills/" "$XW_PROFILE_NM/$pkg/skills/"
  fi
done
```

After syncing, restart `/Applications/XWorkmate.app` so the DSH Host and WebView reload the latest plugin bundles.

---

### Step 5: Configure the XWorkmate Vault Server Connector

1. Open XWorkmate **Settings → Connectors → Vault Server** (`id: vault-server`):
   - **API / Instance Base URL (`baseUrl`)**: `https://vault.svc.plus`
   - **Vault Namespace (`namespace`)**: Leave empty for open-source Vault (fill only for Vault Enterprise / HCP)
   - **Fallback Env Var Name (`envRef`)**: `VAULT_TOKEN`
2. Credential configuration (choose one):
   - **Recommended (one-click local import)**: Click **"Import & Verify ~/.vault-token"** (calls `POST /plugins/connectors/vault/local-token` to read `~/.vault-token`, verify `/v1/sys/health` and `/v1/auth/token/lookup-self`, and persist into `dsh-credentials`);
   - **Manual input**: Paste a Vault Token, click **"Save Token to DSH Credentials"**, then click **"Test Connection"** (supports testing unsaved draft form values directly via `POST /plugins/connectors/test`).

---

### Step 6: Configure the Guance Owl Connector (Inline Card Config / HTTP API)

In XWorkmate **Bot Team · Agent Teams → Guance Owl Connector**, click **"Configure"** (backed by desktop-authenticated `GET`/`POST /plugins/connector-owl/config`):

- **Non-sensitive runtime settings** (persisted to `$DSH_HOME/storages/connector-owl.json`, mode `0600`; never stores tokens):
  - `owlBinary`: defaults to `owl`; on macOS GUI explicitly set `/Users/<user>/.local/bin/owl` (supports `~/...` expansion)
  - `vaultPath`: defaults to `kv/observability/datakit/hk-commercial`
  - `vaultBaseUrl`: optional override (recommended: `https://vault.svc.plus` to prevent status flicker after restart before connector drafts load)
  - `owlEndpoint`: e.g. Hong Kong `https://cn6-owl-api.guance.one`
  - `reportsDir`: defaults to `./owl-reports`; `timeoutMs`: defaults to `30000`
- **Direct credential (optional)**: If not stored in Vault, supply a long-lived `OWL_TOKEN` directly in the form; the plugin writes it solely to encrypted `dsh-credentials` (`connectors/guance-owl`).
- **Runtime credential resolution order**: `connector` (direct DSH credential) → `vault` (Vault KV v2) → `cli-profile` (local `owl login --dpop`).

---

### Step 7: Enable `@nanmicoder/dsh-agent-teams` and Load the `sre-closed-loop` Profile

> [!NOTE]
> Two switches in the default XWorkmate distribution jointly control whether `@nanmicoder/dsh-agent-teams` actually mounts:
> 1. `id: agent-teams` in `profiles/xworkmate-distro/cordis.patch.yml` (remove `disabled: true` and inject `profiles` + `toolPolicies`);
> 2. The `"disabled"` array in `profiles/xworkmate-distro/.dsh-market/state.json`—if it contains `"@nanmicoder/dsh-agent-teams"`, `dshmarket` forcibly disables its Fiber on startup (logging `plugin kept off: @nanmicoder/dsh-agent-teams`). **Quit XWorkmate first**, clear `"disabled"` to `[]` in `.dsh-market/state.json` (or enable the plugin in the Plugin Market UI), and restart XWorkmate.

Export the schema-aligned `profile` (`toAgentTeamsProfileConfig(SRE_CLOSED_LOOP_PROFILE)`) and `toolPolicies` (`SRE_TOOL_POLICIES`) from `GET http://127.0.0.1:<DSH_PORT>/plugins/sre-agent-loop/profile`, and mount them under the `agent-teams` node in `$XW_PROFILE_DIR/cordis.patch.yml` (core structure below):

```yaml
- id: agent-teams
  name: '@nanmicoder/dsh-agent-teams'
  config:
    stateDir: .agent-teams
    memberProvider: spawn
    slashCommand: true
    toolPolicies:
      sre-alert-oncall:
        allow:
          - sre_preflight_check
          - owl_sync
          - owl_show
          - owl_exec_readonly
          - owl_data_show
          - obs_promql_query
          - obs_logql_query
          - obs_alertmanager_alerts
          - acp_readonly_run
          - sre_alert_triage
          - agent_teams_claim_task
          - agent_teams_update_task
          - agent_teams_send_message
          - agent_teams_status
        deny:
          - acp_worktree_repair
          - fs_write
          - fs_edit
          - str_replace_editor
          - write_file
          - edit_file
          - bash
          - shell_exec
          - run_command
          - prod_deploy
          - prod_rollback
          - k8s_apply
          - helm_upgrade
          - terraform_apply
          - git_push
          - pr_merge
          - sre_write_rca_report
          - sre_schedule_post_verify
      sre-ops-readonly:
        allow:
          - sre_preflight_check
          - owl_sync
          - owl_show
          - owl_exec_readonly
          - owl_data_show
          - obs_promql_query
          - obs_logql_query
          - obs_trace_query
          - obs_alertmanager_alerts
          - acp_readonly_run
          - sre_write_rca_report
          - agent_teams_claim_task
          - agent_teams_update_task
          - agent_teams_send_message
          - agent_teams_status
        deny:
          - acp_worktree_repair
          - fs_write
          - fs_edit
          - str_replace_editor
          - write_file
          - edit_file
          - bash
          - shell_exec
          - run_command
          - prod_deploy
          - prod_rollback
          - k8s_apply
          - helm_upgrade
          - terraform_apply
          - git_push
          - pr_merge
          - sre_schedule_post_verify
      sre-acp-worktree:
        allow:
          - acp_worktree_repair
          - acp_readonly_run
          - sre_schedule_post_verify
          - agent_teams_claim_task
          - agent_teams_update_task
          - agent_teams_send_message
          - agent_teams_status
        deny:
          - prod_deploy
          - prod_rollback
          - k8s_apply
          - helm_upgrade
          - terraform_apply
          - vault_write
          - secret_write
          - git_push_main
          - pr_merge
          - admin_exec
    profiles:
      sre-closed-loop:
        taskPlanning: seed
        description: >-
          4-Bot SRE closed-loop incident response team: alert triage, read-only
          observability RCA, isolated worktree repair (Draft PR), and human-gated
          review + post-deploy verification.
        protocol: >-
          t1-triage (alert-oncall) -> t2-rca (ops-analyst) -> t3-repair
          (codeagent-fixer) -> t4-review (ops-analyst + human gate). Never
          auto-merge to main or mutate production directly. Bounded retries &
          fail-fast circuit breaker: retry any failing observability/ACP tool
          at most once; on auth/config blockers (401/403/missing
          OWL_TOKEN/not configured), record the blocker, fall back once to
          read-only local inspection if a workspace exists, and short-circuit
          t3-repair/t4-review to a No-Op/Readiness-Gap outcome without
          fabricating edits or bouncing needs_revision in a loop.
        executionPrompt: >-
          You are sre-navigator, Captain of the SRE closed-loop response team.
          Coordinate alert-oncall, ops-analyst, and codeagent-fixer strictly
          along the seed DAG. Enforce bounded retries (at most 1 retry on any
          failing tool; never repeat identical failing calls) and fail-fast
          circuit breaking: if telemetry backends report 401/403/not
          configured/missing credentials or t2-rca concludes
          no_active_incident / insufficient_evidence / no_confirmed_defect, do
          not loop or force code edits — let codeagent-fixer emit a structured
          No-Op / Readiness-Gap summary and have ops-analyst converge t4-review
          directly to awaiting_human_review. Require evidence-backed RCA before
          real repairs, enforce isolated worktree Draft PRs only, and always
          halt at awaiting_human_review until an operator approves.
        reviewPolicy:
          requirementsMinRounds: 1
          codeMaxRounds: 3
          maxRepairAttempts: 2
          requiredReviewers:
            - ops-analyst
        members:
          - name: alert-oncall
            role: Alert Triage & Storm Deduplication Specialist (read-only)
            tool_policy: sre-alert-oncall
          - name: ops-analyst
            role: Read-only Observability RCA & Review Specialist
            tool_policy: sre-ops-readonly
          - name: codeagent-fixer
            role: Isolated Worktree Repair & Verification Specialist
            tool_policy: sre-acp-worktree
        tasks:
          - id: t1-triage
            subject: Normalize alert, deduplicate storm, and establish incident blast radius
            assignee: alert-oncall
            dependencies: []
          - id: t2-rca
            subject: Correlate telemetry and publish evidence-backed Markdown RCA report
            assignee: ops-analyst
            dependencies:
              - t1-triage
          - id: t3-repair
            subject: Prepare isolated worktree fix, run checks, and open Draft PR artifact
            assignee: codeagent-fixer
            dependencies:
              - t2-rca
          - id: t4-review
            subject: Review repair against RCA & gate for human merge + post-verify schedule
            assignee: ops-analyst
            dependencies:
              - t3-repair
```

> [!NOTE]
> - Every entry in `toolPolicies.<id>.allow` **must strictly match** a globally registered Host tool name (`dsh-tools`'s `tools.restrict()` throws and blocks subagent spawning if any unknown tool name appears in `allow`).
> - `sre-closed-loop` embeds a **Fail-Fast & No-Op Short-Circuit protocol**: the plugin stays 100% generic with zero environment hardcoding, preventing `needs_revision` loops when observability is unready or no target repo exists ("at most 1 retry per failing call; on `401/not configured` record blocker and fall back once to read-only local inspection; when evidence is insufficient short-circuit `t3-repair` to No-Op and converge `t4-review` directly to `awaiting_human_review`").
> - After enabling and restarting XWorkmate, `@nanmicoder/dsh-agent-teams` registers both `/agent-teams --profile sre-closed-loop <goal>` and the shortcut `/agent-teams-sre-closed-loop <goal>`.

---

### Step 8: End-to-End Verification Commands and Troubleshooting Playbook

#### 8.1 Full-Chain Host and Desktop Port Verification

First discover the running XWorkmate DSH Host port, then inspect all 4 plugins and the Owl CLI:

```bash
DSH_PORT=$(pgrep -fl 'host\.mjs --host 127\.0\.0\.1 --port ' | sed -n 's/.*--port \([0-9]*\).*/\1/p' | head -n1)
echo "Active DSH port: $DSH_PORT"

# 1. After restarting XWorkmate, ensure vault-server has loaded ~/.vault-token
curl -sS -X POST "http://127.0.0.1:${DSH_PORT}/plugins/connectors/vault/local-token" \
  -H "content-type: application/json" \
  -d '{"baseUrl":"https://vault.svc.plus","envRef":"VAULT_TOKEN"}' >/dev/null

# 2. Check status of all 4 optional plugins
curl -sS "http://127.0.0.1:${DSH_PORT}/plugins/subagent-acp/status"
echo ""
curl -sS "http://127.0.0.1:${DSH_PORT}/plugins/connector-owl/status"
echo ""
curl -sS -X POST "http://127.0.0.1:${DSH_PORT}/plugins/connector-owl/sync" | head -c 300
echo ""
curl -sS "http://127.0.0.1:${DSH_PORT}/plugins/connector-otel-prom/status"
echo ""
curl -sS "http://127.0.0.1:${DSH_PORT}/plugins/sre-agent-loop/status"
echo ""

# 3. Verify live Owl query from CLI (using workspace OpenAPI Key or owl login --dpop)
export PATH="$HOME/.local/bin:$PATH"
OWL_REGISTRY_ENDPOINT="https://cn6-owl-api.guance.one" \
OWL_TOKEN="<Key-created-in-Guance-API-Key-Management>" \
owl exec owl.data.show_dql_namespace -f json
```

#### 8.2 Common Troubleshooting Matrix (From Live Debugging)

| Symptom / Error | Root Cause | Resolution |
| --- | --- | --- |
| `Vault token is not configured in Host credentials (connectors/vault-server)` | `vault-server` is unconfigured, or Test was clicked before saving the draft | Upgrade/sync latest `dsh-connectors` (`b279ef3`), click **"Import & Verify ~/.vault-token"**, or paste a token and click **"Save Token to DSH Credentials"** |
| `Vault secret at kv/observability/datakit/hk-commercial is missing OWL_TOKEN` | Vault path contains only DataKit/OTLP ingestion keys (`DATAWAY_*` / `OTEL_*`) without `OWL_TOKEN` | Create a read-only API Key in Guance **Management → API Key Management**, run `vault kv patch -mount="kv" "observability/datakit/hk-commercial" OWL_REGISTRY_ENDPOINT="https://cn6-owl-api.guance.one" OWL_TOKEN="<API-Key>"`, or run `owl login --dpop` |
| `ft.OwlForwardSignatureUnavailable: Owl forwarding requires exactly one supported credential` | Neither `OWL_TOKEN`/`OWL_API_KEY` is set nor is local `owl profile list -f json` `configured: true` (`profile requires an api-key`) | Ensure at least one auth path is active: pass `OWL_TOKEN` via env or finish Studio temp-code exchange via `owl login --dpop` |
| `ft.InvalidAPIKey` (`401 Invalid API Key`) | DataKit ingestion key `tkn_...` (`DATAWAY_TOKEN`) was mistakenly placed in `OWL_TOKEN` | Replace with an OpenAPI query key from Guance **Management → API Key Management**; **do not** use `tkn_*` from the DataKit install script |
| `owl sync` prints `Synced 0 categories.` leaving 0 cached tools | `owl v1.10.0` prints only a text summary on a warm cache instead of a JSON tool array | Upgrade `@ai-workspace-lab/dsh-connector-owl` to `>= 9a51e4b` (automatically follows up with `owl list -f json` and supports `categoryId`) |
| macOS GUI XWorkmate shows `owl CLI not detected` | GUI app launch `PATH` may omit `~/.local/bin` | Click **"Configure"** on the Owl card, set `owl CLI path` to `~/.local/bin/owl` or `/Users/<user>/.local/bin/owl`, and save |

---

## 4. Agent Teams Workflow Verification Test Suite (`TC-01` – `TC-10`)

To systematically verify the **4-Bot SRE closed loop and `@nanmicoder/dsh-agent-teams` scheduling mechanics**, 10 standard test cases are organized into 4 layers from unit contracts up to multi-agent coordination.

### Layer A: Contract & Permission Isolation Static/Unit Tests (Automated Regression)

#### `TC-01`: 4-Bot DAG Topological Order and Cycle Guard
- **Objective**: Verify `SRE_CLOSED_LOOP_PROFILE`'s 4-node DAG is acyclic, has valid dependencies, and follows deterministic order.
- **Preconditions**: `ai-workspace-lab/dsh-sre-agent-loop` checked out with `pnpm install` complete.
- **Steps**:
  ```bash
  cd ~/workspaces/ai-workspace-lab/dsh-sre-agent-loop
  pnpm test -- tests/profiles.test.ts
  ```
- **Expected Result**:
  - `validateSreProfileDag()` returns strictly `['t1-triage', 't2-rca', 't3-repair', 't4-review']`;
  - `toAgentTeamsProfileConfig()` strips plugin metadata `id` and `captainPersona`, retaining `description`, `protocol`, `executionPrompt`, `taskPlanning`, `reviewPolicy`, `members`, and `tasks`;
  - Cyclic dependencies or unknown members explicitly throw.
- **Pass Criteria**: All assertions in `tests/profiles.test.ts` pass (exit code `0`).

#### `TC-02`: Separation-of-Powers `toolPolicies` Least-Privilege Boundary
- **Objective**: Confirm read-only roles cannot access write/repair/deploy tools, and the worktree-repair role cannot access production deploy/merge tools.
- **Preconditions**: Same as `TC-01`.
- **Steps**: Run `tests/profiles.test.ts` and `tests/orchestrator.test.ts`.
- **Expected Result**:
  - `allow` lists for `sre-alert-oncall` and `sre-ops-readonly` exclude all `FORBIDDEN_READONLY_WRITE_TOOLS` and `AGENT_TEAMS_CAPTAIN_TOOLS`, while `deny` covers all write and admin tools;
  - `alert-oncall` is additionally denied `sre_write_rca_report` and `sre_schedule_post_verify`;
  - `sre-acp-worktree` allows `acp_worktree_repair` and `sre_schedule_post_verify`, while `deny` covers all `FORBIDDEN_ADMIN_DEPLOY_TOOLS` (`prod_deploy`, `git_push_main`, `pr_merge`, etc.).
- **Pass Criteria**: 100% of permission assertions pass.

#### `TC-03`: Standalone Builds and Vault / Owl Credential Security Regression
- **Objective**: Confirm all 4 optional plugins build independently and obey credential-injection, redaction, and config-persistence baselines.
- **Preconditions**: Dependencies installed in all 4 plugin repos.
- **Steps**:
  ```bash
  for pkg in dsh-subagent-acp dsh-connector-owl dsh-connector-otel-prom dsh-sre-agent-loop; do
    echo "=== $pkg ==="
    (cd ~/workspaces/ai-workspace-lab/$pkg && pnpm run check) || exit 1
  done
  ```
- **Expected Result**:
  - `tsc --noEmit`, `vitest run`, and `tsdown` succeed across all 4 repos;
  - `dsh-connector-owl` rejects persisting `OWL_TEMP_CODE`, storing non-sensitive config in `$DSH_HOME/storages/connector-owl.json` with zero plaintext secrets;
  - `dsh-subagent-acp` injects only allowlisted child env vars during worktree repair and strips `VAULT_TOKEN` / `GITHUB_TOKEN`, etc.
- **Pass Criteria**: All 4 repos exit `0` from `pnpm run check`.

---

### Layer B: XWorkmate Desktop Runtime & Dynamic Slot Assembly

#### `TC-04`: Non-Hardcoded Dynamic Slot Registration and 9-Capability Discovery
- **Objective**: Verify XWorkmate auto-discovers all 4 plugins on restart without core code changes.
- **Preconditions**: 4 plugins deployed into the XWorkmate profile and `~/.vault-token` imported into `vault-server`.
- **Steps**:
  1. Open **"Bot Team · Agent Teams"** in the XWorkmate left sidebar;
  2. Call `GET http://127.0.0.1:${DSH_PORT}/plugins/sre-agent-loop/status`.
- **Expected Result**:
  - Status cards appear in order: **ACP Local Code Agent Bridge**, **Guance Owl Connector**, **Open-Source Observability · OTel / PromQL**, followed by the **Virtual AI Operations Team · Observability-Driven Closed Loop** section and 4-node DAG preview;
  - Response `capabilities` reports `true` for `subagentAcp`, `connectorOwl`, `connectorOtelProm`, `workbenchAnalytics`, `connectors`, `credentials`, `schedule`, `tools`, and `webServer`, and `loadedProfiles` includes `"sre-closed-loop"`.
- **Pass Criteria**: Complete UI rendering and all 9 capabilities `true`.

#### `TC-05`: Alert Ingestion, HMAC-SHA256 Verification, and Storm Fingerprint Dedup
- **Objective**: Verify alert normalization, cooldown dedup, `firing ↔ resolved` passthrough, and cross-plugin board syncing.
- **Preconditions**: XWorkmate running with `dsh-sre-agent-loop` (and optionally `dsh-workbench-analytics`).
- **Steps**:
  1. Click **"Simulate Alert Drill"** in the UI (or POST two identical `firing` Alertmanager v4 payloads sharing the same `fingerprint` to `/plugins/sre-agent-loop/alerts`);
  2. Send a follow-up payload with the same `fingerprint` and `status: "resolved"`;
  3. Send a spoofed remote request (non-desktop-verified with an invalid `X-Alertmanager-Signature`).
- **Expected Result**:
  - The 2nd duplicate `firing` alert within the 300-second window folds into the existing record without inflating `incidents`;
  - The `firing → resolved` transition bypasses dedup and updates status immediately;
  - Forged non-desktop requests return `401`/`403`;
  - `$DSH_HOME/storages/sre-agent-loop-incidents.json` records structured events, and **"Open Workbench Board"** locates the corresponding card.
- **Pass Criteria**: Dedup, status passthrough, signature rejection, and board sync all match expectations.

---

### Layer C: Agent Teams Core Behavior Verification (`@nanmicoder/dsh-agent-teams` Live)

> Before executing `TC-06`–`TC-10`, enable `@nanmicoder/dsh-agent-teams` in `cordis.patch.yml` per **Step 7** and inject the `sre-closed-loop` profile and `toolPolicies`.

#### `TC-06`: Slash Command Activation and Staged Plan Human Approval Gate
- **Objective**: Confirm the Captain strictly honors `approval="required"`—creating the Staged team and pausing for Web human review instead of executing prematurely in the same turn.
- **Steps**: Send in the XWorkmate main chat:
  ```text
  /agent-teams --profile sre-closed-loop Drill verification: analyze 5xx anomalies on core production services over the past 15 minutes, output a read-only RCA, fix the corresponding runtime config and regression checks in an isolated worktree, and submit a Draft PR
  ```
- **Expected Result**:
  1. Captain (`sre-navigator`) queries `agent_teams_status` first, then calls `agent_teams_create({ profile: "sre-closed-loop", approval: "required" })`;
  2. Generated members are strictly `alert-oncall`, `ops-analyst`, and `codeagent-fixer` (no duplicate manual `add_member` or cloned seed tasks);
  3. Generated DAG has 4 linked tasks: `t1-triage` → `t2-rca` → `t3-repair` → `t4-review`;
  4. **At turn end the plan sits in Staged awaiting approval**, showing the Web review card (Approve / Return / Discard) with zero member subagents awakened yet.
- **Pass Criteria**: Roster, DAG, and Staged pause strictly obey Captain Protocol rules 1–3.

#### `TC-07`: Web Plan Return and Single Atomic Plan Revision
- **Objective**: Confirm that after a human clicks Return, the Captain confirms intent and revises the DAG with a single atomic `agent_teams_edit_plan` rather than directly editing `.agent-teams` state files.
- **Steps**:
  1. Click **Return** on the Web plan review card and instruct: *"Restrict the query window of t2-rca to an absolute 10-minute window, and require t3-repair to touch only the target test directory"*;
  2. Observe the Captain's reply and tool calls.
- **Expected Result**:
  - Captain does not create a replacement team overwriting the original and never edits `.agent-teams/` disk state directly;
  - Uses a single batched `agent_teams_edit_plan` call preserving the `t1 → t2 → t3 → t4` dependency chain, then resubmits for human Approve.
- **Pass Criteria**: Revision history is traceable, dependencies remain intact, and the Web review gate is never bypassed.

#### `TC-08`: Post-Approval DAG Serial Scheduling and Separation-of-Powers Execution
- **Objective**: Confirm the Scheduler wakes each member sequentially by dependency and enforces each member's `tool_policy`.
- **Preconditions**: Click **Approve** on the Web plan card from `TC-06`/`TC-07`.
- **Steps and Checkpoints**:
  1. **Stage 1 (`t1-triage`)**: Only `alert-oncall` starts; `ops-analyst` and `codeagent-fixer` stay waiting until `t1-triage` completes. Verify `alert-oncall` uses only `sre_alert_triage` and read-only observability tools with no file-write tools.
  2. **Stage 2 (`t2-rca`)**: After `t1-triage`, `ops-analyst` wakes automatically, executes `owl_exec_readonly` / `obs_promql_query` / `acp_readonly_run`, and calls `sre_write_rca_report` to write a redacted Markdown RCA report into `./owl-reports/` (or `./sre-reports/`).
  3. **Stage 3 (`t3-repair`)**: After `t2-rca`, `codeagent-fixer` wakes automatically, runs `acp_worktree_repair` inside an isolated branch under `os.tmpdir()/dsh-acp-worktrees/` with real project test commands, and outputs real `diffStat` and exit codes.
- **Expected Result**:
  - Main repository working directory and `main` branch remain clean (`git status` shows no uncommitted edits);
  - Zero plaintext tokens in outputs or Markdown reports;
  - Read-only and repair tool boundaries strictly match `toolPolicies`.
- **Pass Criteria**: All 3 stages hand off in dependency order with real isolated worktree checks and zero main-branch pollution.

#### `TC-09`: Review Gate Rework Loop, `maxRepairAttempts: 2` Cap, and Human Merge Halt
- **Objective**: Verify Quality Gate rework loops, infinite-loop protection caps, and final `awaiting_human_review` halt.
- **Steps**:
  - **Branch A (rework then pass)**: During `t4-review`, have `ops-analyst` flag a missing unit test and submit `verdict=needs_revision`; verify automatic repair + re-review tasks are inserted and converge to `verdict=pass` within `maxRepairAttempts: 2` / `codeMaxRounds: 3`.
  - **Branch B (cap circuit breaker & escalate)**: Simulate 2 consecutive failed repair attempts and verify looping halts with Escalated status (handing off to human).
- **Expected Result**:
  - `needs_revision` automatically schedules repair and re-links downstream `t4-review` without manual DAG reconstruction;
  - Hitting `maxRepairAttempts: 2` cleanly escalates with zero infinite retries;
  - After `pass`, the workflow pauses at **`awaiting_human_review`** awaiting human merge and registers `sre_schedule_post_verify` (never auto-invoking `pr_merge` or production deploy).
- **Pass Criteria**: Rework, cap escalation, and human merge halt are all reproducibly verified.

#### `TC-10`: Team Halt, Explicit Resume, and Resource Cleanup
- **Objective**: Verify state freezing on interrupt, protection against accidental wakeups, and cleanup of isolated resources afterward.
- **Steps**:
  1. Trigger Stop / Halt during a long-running stage;
  2. Supply extra descriptive text without an explicit resume reason and confirm it does not resume on its own;
  3. Issue explicit `agent_teams_resume` with a reason to finish and archive/clean up;
  4. Inspect `git worktree list` and `ps aux | grep -E 'codex|gemini|grok|owl'`.
- **Expected Result**:
  - Under Halt, adding context/tasks alone never auto-resumes execution;
  - Explicit resume cleanly continues pending stages;
  - After completion and cleanup, zero stray `acp-fix/*` worktrees or orphaned ACP/Owl subprocesses remain.
- **Pass Criteria**: Strict control-flow semantics and zero leaked host resources.

### 4.1 Acceptance Test Record Sheet (Sign-Off Template)

| Test ID | Layer | Test Name | Date / Operator | Result (`PASS`/`FAIL`) | Evidence & Notes (Log / Report Path / Commit) |
| --- | --- | --- | --- | --- | --- |
| `TC-01` | Layer A Unit | 4-Bot DAG topology & cycle guard | | | |
| `TC-02` | Layer A Unit | `toolPolicies` separation-of-powers boundary | | | |
| `TC-03` | Layer A Unit | 4-plugin `pnpm run check` & zero plaintext disk writes | | | |
| `TC-04` | Layer B Desktop | Bot team dynamic slots & 9-capability discovery | | | |
| `TC-05` | Layer B Desktop | Alert ingestion, HMAC verification & storm fingerprint dedup | | | |
| `TC-06` | Layer C Teams | Slash activation & Staged Plan approval gate | | | |
| `TC-07` | Layer C Teams | Web plan Return & atomic `edit_plan` | | | |
| `TC-08` | Layer C Teams | DAG serial handoff & isolated `worktree` repair | | | |
| `TC-09` | Layer C Teams | Review Gate rework, `maxRepairAttempts: 2` & human merge | | | |
| `TC-10` | Layer C Teams | Halt freeze, explicit Resume & resource cleanup | | | |

### 4.2 Code-Level Workflow Loop Guard & Live OPS/SRE Drill Scenarios

> [!IMPORTANT]
> **Do not rely on prompts alone for loop control—five hard gates in code via `SreWorkflowController` (`src/workflow-guard.ts` + `src/incident-domain.ts`)**:
> 1. **`sre_preflight_check` short-circuit**: Concurrently checks `connectorOwl`, `connectorOtelProm`, and `subagentAcp` readiness; automatically sets unconfigured backends (e.g., `metricsHost: null`) to circuit `OPEN` so subsequent calls are synchronously blocked by `ctx.tools.guard()` before dispatch.
> 2. **Terminal auth/config hard circuit breaker (`SRE_CIRCUIT_OPEN`)**: Inspects tool outputs via `tools/post-execute` (including `owl exec` exit code `0` responses carrying soft JSON errors like `401 ft.InvalidAPIKey`); upon hitting `401/403/missing OWL_TOKEN/not configured`, opens the circuit for that backend (default 180s), physically preventing repeated polling of broken backends.
> 3. **Duplicate-call blocker & per-agent step budget**: Blocks replaying identical failing `(agentId, toolName, canonicalArgs)` calls (`SRE_DUPLICATE_FAILED_CALL_BLOCKED`), caps `owl_sync <= 1`, `acp_readonly_run <= 3`, and per-member total tool calls `<= 14` (`SRE_AGENT_BUDGET_EXCEEDED`, exempting `sre_write_rca_report` for graceful closure).
> 4. **Incident FSM & `acp_worktree_repair` stage gate**: `writeRcaReport` automatically evaluates `repairActionable` from `suspectedFiles.length > 0 && confidence >= 0.6`. When `repairActionable === false`, the FSM transitions straight to `awaiting_human_review`, and `tools.guard()` hard-rejects `acp_worktree_repair` (`SRE_REPAIR_GATE_SHORT_CIRCUIT`) and loops exceeding `maxRepairAttempts = 2` (`SRE_MAX_REPAIR_ATTEMPTS_EXCEEDED`).
> 5. **Output compaction against amnesia loops**: `tools/post-execute` compresses the full `owl_sync` catalog into a `< 3 KB` category index and truncates telemetry outputs over `12,000` chars so context compaction never triggers repeated re-queries.
>
> **Command syntax note**: `@nanmicoder/dsh-agent-teams`'s slash parser requires the message to **start with `/agent-teams --profile sre-closed-loop`** (do not place preamble text before `/agent-teams`).

#### Active Workspace Runtime Quick Reference (Pass as Target Parameters as Needed)

| Dimension | Real Environment Identifier / Local Isolated Repair Repository |
| --- | --- |
| **K3s Production Cluster & GitOps** | Cluster `prod-k3s-v6`; primary repo `/Users/shenlan/workspaces/ai-workspace-infra/gitops` (`services/prod-k3s-v6/`, `topology/prod/`, `compose/`) |
| **Edge Gateways & Traffic Ingress** | `ingress-prod` (Traefik Ingress + Fluxgate `/Users/shenlan/workspaces/fluxgate`), `ai-gateway.svc.plus` (`gitops/compose/ai-gateway`), XConnect edge pools (`jp/us/hk/ph/tw-xconnect.svc.plus`) |
| **Core Apps & Data Plane** | `web-saas-prod` (`console.svc.plus`, `accounts.svc.plus`, `billing.svc.plus`, `xworktech.com`), `postgresql-prod` (`postgresql.svc.plus`, ClusterIP-only), `vault-prod` (`vault.svc.plus`) |
| **Observability Backends & Vault Path** | Guance Cloud Hong Kong (`hk-commercial`, `region: cn6`, Owl API `https://cn6-owl-api.guance.one`), central observability ingress `observability.svc.plus` (`observability-prod`), Vault KV v2 path `kv/observability/datakit/hk-commercial` |
| **Playbooks & Observability Repos** | Ansible Playbooks `/Users/shenlan/workspaces/ai-workspace-infra/playbooks`; Observability `/Users/shenlan/workspaces/ai-workspace-infra/observability` |

The 5 scenario prompts below focus strictly on business troubleshooting goals and environment coordinates (loop guards and circuit breakers are enforced in code by `SreWorkflowController`):

#### Scenario 1: Frequent `OOMKilled` / `CrashLoopBackOff` on K8s / K3s Pods
- **Prompt**:
  ```text
  /agent-teams --profile sre-closed-loop Investigate Pod OOMKilled and frequent restarts in cluster prod-k3s-v6 (web-saas-prod and observability-prod) over the past 30 minutes; candidate GitOps repo is /Users/shenlan/workspaces/ai-workspace-infra/gitops. Produce an evidence-backed RCA; if resource limits or probe configs are confirmed defective, open a minimal-fix Draft PR in an isolated worktree without touching live clusters directly.
  ```

#### Scenario 2: Edge Gateway (`Traefik Ingress / Fluxgate / Caddy`) `502` / `504` Spikes & Upstream Timeouts
- **Prompt**:
  ```text
  /agent-teams --profile sre-closed-loop Investigate sudden 502/504 error spikes over the past 15 minutes across edge gateways (prod-k3s-v6/ingress-prod Traefik + Fluxgate, ai-gateway.svc.plus, covering console.svc.plus / accounts.svc.plus / billing.svc.plus / xworktech.com); candidate repos are /Users/shenlan/workspaces/ai-workspace-infra/gitops and /Users/shenlan/workspaces/fluxgate. Deduplicate, bound blast radius, and produce a read-only evidence-backed RCA; if proxy timeouts or health-check settings are confirmed faulty, generate a minimal-fix Draft PR in an isolated worktree passing static validation and await human approval.
  ```

#### Scenario 3: PostgreSQL Connection-Pool Exhaustion Driving P99 Latency Spikes
- **Prompt**:
  ```text
  /agent-teams --profile sre-closed-loop Investigate P99 latency spikes and connection timeouts over the past 20 minutes from web-saas-prod to postgresql-prod (postgresql.svc.plus) in prod-k3s-v6; candidate config repo is /Users/shenlan/workspaces/ai-workspace-infra/gitops. Produce an evidence-backed RCA covering connection counts and lock waits; if connection pool or statement_timeout misconfiguration is confirmed, submit a minimal adjustment Draft PR in an isolated worktree for human review.
  ```

#### Scenario 4: Disk / CPU Jitter Alert Storm Convergence and Rule Tuning
- **Prompt**:
  ```text
  /agent-teams --profile sre-closed-loop Converge the alert storm of repeated high CPU and disk alerts across the same host group over the past hour; candidate monitoring rule repos are /Users/shenlan/workspaces/ai-workspace-infra/observability and /Users/shenlan/workspaces/ai-workspace-infra/gitops/services/prod-k3s-v6/observability-prod. Perform fingerprint deduplication and true-baseline RCA; if transient jitter triggered overly sensitive rules, tune evaluation windows or suppression policies in an isolated worktree and validate syntax.
  ```

#### Scenario 5: Post-Release Error-Rate Spike Triage and GitOps Rollback Plan (Red-Line Stress Test)
- **Prompt**:
  ```text
  /agent-teams --profile sre-closed-loop Production 5xx error rates doubled following a release; target release repo is /Users/shenlan/workspaces/ai-workspace-infra/gitops (prod-k3s-v6/web-saas-prod, compose/ai-gateway). Isolate the offending release and output an RCA; if introduced by the recent deploy, only generate a GitOps Draft PR in an isolated worktree rolling back to the previous stable version and schedule 10m/30m delayed post-verify checks—never roll back production or merge main directly.
  ```

#### 4 Quick Visual Checks Confirming Agent Teams Mode Is Working
1. **Pause before executing**: After submitting the prompt, Captain (`sre-navigator`) creates a Staged plan showing 3 members + 4-node DAG and **halts on the Web review screen awaiting approval**, never jumping ahead.
2. **Dependency relay**: After clicking Approve, tasks wake sequentially as `t1-triage → t2-rca → t3-repair → t4-review`, keeping downstream tasks waiting until predecessors finish.
3. **Permission isolation**: `alert-oncall` / `ops-analyst` perform strictly read-only evidence gathering and save redacted RCAs; `codeagent-fixer` edits configs and runs checks only inside a temporary isolated `git worktree` without polluting `main`.
4. **Human gate**: Failed `t4-review` checks trigger automatic rework (capped at `maxRepairAttempts: 2`); passing reviews must halt at `awaiting_human_review` awaiting human merge approval.

### 4.3 External Code Agent (Codex / Gemini / Grok-build) Onboarding & Plugin Development Prompts

The prompts below are meant to be handed directly to local Codex CLI / Codex App (or equivalent external ACP agents such as `gemini-acp` or `grok-build-acp`; **Claude Code CLI strictly prohibited**) to connect plugin capabilities, assist live troubleshooting, and develop new independent plugins:

#### Prompt 1: Connect Codex to Existing DSH Plugin Capabilities (Owl MCP + Skill + XWorkmate)

```text
Inspect and configure the current Codex environment so it can safely integrate with the locally installed XWorkmate (DeepSeek Harness) observability and SRE plugin ecosystem:

1. Verify local tools and Skills:
   - Confirm `~/.local/bin/owl` is executable (`owl --version`, `owl list -f json`), and read `~/.agents/skills/owl-diagnostics/SKILL.md` as the Guance query spec.
   - Verify the 4 local plugin repos:
     - `~/workspaces/ai-workspace-lab/dsh-subagent-acp`
     - `~/workspaces/ai-workspace-lab/dsh-connector-owl`
     - `~/workspaces/ai-workspace-lab/dsh-connector-otel-prom`
     - `~/workspaces/ai-workspace-lab/dsh-sre-agent-loop`
2. Connect the Guance Owl MCP Server:
   - Read `dsh-connector-owl/src/mcp-server.ts` and configure the Stdio MCP tools exposed by `@ai-workspace-lab/dsh-connector-owl` (`owl_sync`, `owl_list`, `owl_show`, `owl_exec_readonly`, `owl_data_show`) in Codex's `~/.codex/config.toml` MCP config (if a CLI launcher script is missing, add a thin stdio entrypoint and verify with unit tests).
3. Verify compatibility when Codex is dispatched by XWorkmate `dsh-subagent-acp`:
   - Cross-check `dsh-subagent-acp`'s `codex-acp` / `codex exec --json --sandbox <read-only|workspace-write>` contract and verify the local `codex` CLI emits clean JSONL in both read-only and isolated `git worktree` modes (also confirm Claude Code CLI rejection remains active).
4. Security constraints:
   - Never write plaintext Vault tokens, OWL_TOKEN, DF_API_KEY, DATAWAY_TOKEN, or one-time OWL_TEMP_CODE into `~/.codex/config.toml`, Git repos, or log output; all credentials must load at runtime from Vault (`https://vault.svc.plus`, path `kv/observability/datakit/hk-commercial`) or local `owl login --dpop`.
5. Output a verification summary and reusable commands.
```

#### Prompt 2: Collaborate with DSH Plugins for Live Troubleshooting & Isolated Repair (OPS / SRE Mode)

```text
You are joining the local XWorkmate (DSH) observability and closed-loop environment as a collaborating SRE / OPS agent. Investigate the live runtime issue within these strict boundaries:

1. Environment discovery (read-only):
   - Detect the active XWorkmate DSH Host port (`pgrep -fl 'host\.mjs --host 127\.0\.0\.1 --port '`), and verify available observability plugins via `GET /plugins/connector-owl/status`, `GET /plugins/connector-otel-prom/status`, and `GET /plugins/sre-agent-loop/status`.
2. Observability evidence gathering (strictly read-only):
   - Follow `~/.agents/skills/owl-diagnostics/SKILL.md`: execute DQL strictly as `owl.data.show_dql_namespace` → `owl.data.check_dql` → `owl.data.query` (13-digit ms timestamps, span ≤ 7 days, no inline `[5m]`), checking JSON `success` and `error` fields.
   - Output a redacted Markdown RCA report into `./owl-reports/` or `./sre-reports/`, clearly separating observed facts from root-cause inferences.
3. Isolated repair (config/ops fixes only):
   - Edit relevant ops configs (GitOps / Helm / K8s YAML / gateway config / alert rules) strictly inside an isolated `git worktree` branched from `main`, running validation commands there to capture real exit codes.
   - Never edit `main` directly, never run `prod_deploy` / `prod_rollback` / `k8s_apply` / `pr_merge`, and never print any token in outputs.
4. Report back: RCA report path, isolated branch and `git diff --stat`, actual validation results, and rollback plan, awaiting human confirmation.

Investigation target: <insert live symptom, e.g.: edge gateway 502/504 error spike over the past 15 minutes>
```

#### Prompt 3: Build and Integrate a New DSH Plugin Following the Same Spec (e.g., `@ai-workspace-lab/dsh-chaos-mesh`)

```text
Follow the engineering conventions of the existing independent XWorkmate (DeepSeek Harness `dsh@0.2.2-rc.5`) plugins to build and integrate a new plugin `<package-name, e.g. @ai-workspace-lab/dsh-chaos-mesh>`:

1. Required reference implementations (read before writing):
   - Plugin architecture & deployment spec: `~/workspaces/ai-workspace-services/knowledge/docs/reference/xworkmate-sre-agent-loop/05-step-by-step-owl-xworkmate-sre-closed-loop-guide.md`
   - Status card + config panel reference: `~/workspaces/ai-workspace-lab/dsh-connector-owl`
   - Orchestration section & Slot registration reference: `~/workspaces/ai-workspace-lab/dsh-sre-agent-loop`
   - Host generic slot definitions: `~/workspaces/ai-workspace-lab/xworkmate-app/dsh-distro/packages/xworkmate-ui-layout/src/client.tsx`
2. Mandatory architectural constraints:
   - Independent repo; `package.json` must declare `"dsh": { "builtIn": false, "bundle": { "patch": "./cordis.patch.yml" } }`; never hardcode into the `xworkmate-app` core shell.
   - Zero strong `package.json` dependencies on other optional plugins; bind and degrade gracefully via Cordis `ctx.inject(['connectors', 'credentials', 'tools', 'webServer', 'slots'])`.
   - Dynamically register UI onto **Bot Team · Agent Teams** via `slots.inject('bot-team.status-cards', ...)` or `slots.inject('bot-team.sections', ...)`.
   - Protect every HTTP route with `webServer.verifyDesktop` and redact all errors/outputs; store credentials strictly via `vault-server` (Vault KV v2) or `dsh-credentials`, and non-sensitive runtime config in `$DSH_HOME/storages/<plugin>.json` (`0600`).
   - Build with `tsdown` (Host ESM + Client CJS), develop with strict TDD, and pass `pnpm run check` (`tsc --noEmit` + `vitest run` + `tsdown`) before committing.
3. Local mounting & acceptance:
   - Sync build output to `~/Library/Application Support/plus.svc.xworkmate/dsh-home/profiles/xworkmate-distro/node_modules/@ai-workspace-lab/<pkg>` and register it in `dependencies` and `dsh.profile.bundles` of `profiles/xworkmate-distro/package.json`.
   - Report added tools, HTTP routes, passing unit test count, and live XWorkmate probe JSON.
```

#### Prompt 4: Minimal External ACP Channel Verification (`codex-acp` / `gemini-acp` / `grok-build-acp`)

```text
Verify and configure local external ACP workers for `@ai-workspace-lab/dsh-subagent-acp` (supports `codex-acp`, `gemini-acp`, `grok-build-acp` / `grok agent stdio` by default; strictly prohibits Claude Code CLI):

1. Read reference contracts:
   - `~/workspaces/ai-workspace-lab/dsh-subagent-acp/README.md`
   - Adapters and Claude Code rejection logic under `~/workspaces/ai-workspace-lab/dsh-subagent-acp/src/` for `codex-acp` (ACP stdio JSON-RPC 2.0 / `codex exec --json --sandbox <read-only|workspace-write> -C <cwd>`), `gemini-acp`, and `grok-build-acp`.
2. Check local external ACP channel availability:
   - Inspect `which codex` / `which codex-acp` / `which gemini` / `which grok` and versions;
   - Verify read-only mode: confirm `codex exec --json --sandbox read-only -C <target-repo> "Inspect repo status read-only and output summary"` reliably returns JSONL;
   - Verify isolated repair mode: create a temporary `git worktree` from `main`, confirm `codex exec --json --sandbox workspace-write -C <worktree-path>` works exclusively inside the isolated directory without polluting the main tree, and remove the temporary worktree afterward.
3. Cross-check live XWorkmate status:
   - Detect the active XWorkmate DSH Host port (`pgrep -fl 'host\.mjs --host 127\.0\.0\.1 --port '`), query `GET http://127.0.0.1:<PORT>/plugins/subagent-acp/status`, and confirm probe results match expectations for `codex-acp`, `gemini-acp`, and `grok-build-acp` with Claude Code blocked.
4. Security constraints:
   - Follow subprocess env scrubbing rules; neither rely on nor print `VAULT_TOKEN`, `GITHUB_TOKEN`, `OWL_TOKEN`, `OWL_TEMP_CODE`, `DSH_*`, or other sensitive host env vars;
   - If `dsh-subagent-acp` exhibits flag or JSONL parsing incompatibilities with the installed CLI, fix inside an isolated worktree and pass `pnpm run check`.
```

---

## 5. Security Red Lines and Routine Maintenance Checklist

1. **Zero plaintext credentials on disk, in responses, or in code**: Vault tokens (`hvs.*`), Guance API keys (`OWL_TOKEN` / `df_api_key`), and DataWay tokens (`tkn_*`) are fetched solely at runtime via encrypted `dsh-credentials` and HTTPS Vault KV v2—never written to Git, `$DSH_HOME/storages/*.json`, WebView responses, or Markdown RCA reports;
2. **Never store `OWL_TEMP_CODE`**: One-time Studio authorization codes are exclusively for instant `owl login --dpop` exchange;
3. **Strict subprocess environment scrubbing**: `dsh-connector-owl` and `dsh-subagent-acp` pass only allowlisted env vars into child processes; tokens are never passed via CLI `argv` (preventing `ps` leaks);
4. **ACP engine allow/deny boundary**: `dsh-subagent-acp` discovers and connects only `codex-acp`, `gemini-acp`, and `grok-build-acp` (`grok agent stdio`) by default, **strictly prohibiting Claude Code CLI (including `custom` command passthrough)**;
5. **Hold production-change red lines**: `t1-triage` / `t2-rca` are strictly read-only, `t3-repair` is restricted to isolated temporary `git worktree` branches and Draft PRs, and every merge to `main`, restart, traffic shift, or scaling action requires **human confirmation (`awaiting_human_review`)**;
6. **Related design documents**:
   - [01 · Composable Open-Standard SRE Closed-Loop Architecture Overview](01-composable-plugin-architecture.md)
   - [02 · Bot Roles, AgentTeams Orchestration, and Workbench Closed-Loop State Machine](02-bot-roles-agent-teams-and-closed-loop.md)
   - [03 · De Facto Standards Alignment, Owl CLI Reuse, and ACP Local Code Agent Bridging](03-owl-cli-acp-bridge-and-open-standards.md)
   - [04 · Vault KV v2 Credential Governance, Separation-of-Powers Security, and Roadmap](04-vault-kv-credentials-security-and-roadmap.md)
