---
title: De Facto Standards Alignment, Owl CLI Reuse, and ACP Local Code Agent Bridging
description: Details end-to-end adoption of open de facto standards including MCP, ACP, OTLP/PromQL, Alertmanager v4, and Agent Skills, plus reusing Guance Owl CLI/Skill and bridging local Codex/Gemini/Grok-build CLIs (strictly prohibiting Claude Code CLI).
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-owl-acp-open-standards
status: proposed-not-applied
date: 2026-12-02
tags:
- mcp
- acp
- opentelemetry
- promql
- alertmanager
- owl
- codex-cli
- gemini-cli
- grok-build-cli
- reference
---

# 03 · De Facto Standards Alignment, Owl CLI Reuse, and ACP Local Code Agent Bridging

> [!NOTE]
> This document is a **planning draft (`proposed-not-applied`)**. Command procedures for Guance Owl CLI and the `owl-diagnostics` Skill are verified against official release documentation; the standard MCP/ACP plugin code and adapter bridge remain planned items.

---

## 1. Open De Facto Standards Alignment Matrix

Every layer prioritizes community de facto standards so the same Bot logic and knowledge assets migrate seamlessly across DSH, local terminal CLIs, and self-hosted cloud platforms:

| Layer | Selected De Facto Standard | Why Not a Proprietary Protocol | Implementation in XWorkmate |
|---|---|---|---|
| **Tool protocol** | **MCP** (Model Context Protocol, JSON-RPC 2.0) | Wrap once; reusable by both DSH Host and any MCP-capable local CLI | Reuses the built-in `mcp-bridge` in `@ai-workspace-lab/dsh-connectors`; open-source Prometheus/VM/Grafana MCP and Owl Adapter attach identically |
| **Subagent transport** | **ACP** (Agent Client Protocol, JSON-RPC 2.0 stdio) | Abstracts vendor CLI flags/event streams, avoiding one parser per CLI | `@ai-workspace-lab/dsh-subagent-acp` connects Codex CLI / Gemini CLI / Grok-build CLI (**Claude Code CLI strictly prohibited, including `custom` command passthrough**) |
| **Telemetry & queries** | **OpenTelemetry (OTLP)** + **PromQL** / **LogQL** / **TraceQL** | Compatible with CNCF and the self-hosted `observability.svc.plus` VictoriaMetrics + Vector stack | `@ai-workspace-lab/dsh-connector-otel-prom` queries natively; Owl's `metrics` namespace also supports PromQL |
| **Alert event format** | **Alertmanager Webhook v4** + **CloudEvents 1.0** | Industry-standard webhook payload and envelope fields compatible with Prometheus / vmalert / Grafana | Standard `/plugins/sre-agent-loop/webhook/alerts` endpoint; Guance events enter the same pipeline via lightweight mapping |
| **Runbook & on-call knowledge** | **Agent Skills open specification (`SKILL.md`)** | Plain Markdown + frontmatter, zero runtime lock-in, shared by humans and Agents | Directly reuses `owl-diagnostics/SKILL.md` and custom `sre-incident-loop/SKILL.md` |
| **Code change isolation** | **`git worktree`** + **Git Forge REST/GraphQL** + **Conventional Commits** | Native Git isolation for parallel task edits across GitHub / GitLab / Gitea | Reuses `dsh-connectors` (`github`/`gitlab`/`gitea`) and the `dsh-workbench-analytics` board |
| **Scheduling semantics** | **Standard 5-field Cron / RFC 5545 RRULE / IANA TimeZone** | Persistent across restarts and human-readable | Reuses the standalone left-sidebar `@deepseek-ai/dsh-schedule` (`ctx.schedule`) |

---

## 2. Reusing Guance Owl CLI and the `owl-diagnostics` Skill

### 1. Standard Installation and Authentication Boundaries (Aligned with `owl/skill.md` and Vault Principles)
- **Bootstrap parameters**: `OWL_REGISTRY_ENDPOINT` (Guance central Owl CLI Endpoint, starting with `http://` or `https://`; **must not append `/api/v1`**) and the one-time short-lived credential `OWL_TEMP_CODE`.
- **Key prohibitions**:
  1. `OWL_TEMP_CODE` is only for one-time exchange into a long-lived token during setup; it **must not** be used directly as an API key or stored in long-lived config or Vault.
  2. Never ask the user for or expose plaintext `OWL_TOKEN`; mask API keys and tokens in all outputs, logs, reports, and frontend APIs.
  3. In the desktop pluginization plan, long-lived credentials obtained after exchange should be migrated into **Vault Server KV v2** management (see [04-vault-kv-credentials-security-and-roadmap.md](04-vault-kv-credentials-security-and-roadmap.md)).

### 2. Tool Discovery and Three-Step DQL Rule (Aligned with `owl-diagnostics/SKILL.md`)
`@ai-workspace-lab/dsh-connector-owl` must enforce the official procedures in both code and prompts when executing diagnostic tools:
1. **Catalog sync and introspection (never guess parameters)**: Check the tool catalog before running and execute `owl sync` if needed; inspect any unfamiliar tool via `owl show <tool>` first to obtain its exact schema, preferring read-only tools by default.
2. **Standardized routing across 10 observability domains**:
   - Errors: `owl.errors.list`
   - Logging: `owl.logging.list` → `owl.data.query`
   - Metrics: `owl.metric.list` → `owl.data.query`
   - APM / Traces: `owl.apm.list` → `owl.data.query` (cross-workspace queries within the same org may use `owl.data.same_org.trace.query`)
   - Events: `owl.event.list`
   - RUM / Network / Profiling / Billing: `owl.rum.list`, `owl.network.list`, `owl.profile.list` (+ `owl.profiling.get_summary` / `owl.profiling.parse`), `owl.billing.list`
3. **Three-step DQL query workflow**:
   - First run `owl.data.show_dql_namespace` to obtain the exact `dql_namespace` (pass it verbatim; never guess or rewrite);
   - Then run `owl.data.check_dql` to validate syntax;
   - Finally run `owl.data.query` (requires 13-digit millisecond `start_time` / `end_time`, single-query span ≤ 7 days; do not embed relative windows like `[5m]` inside inline DQL that conflict with external absolute windows, except for PromQL).
4. **Two-layer result verification and standard report archival**:
   - `owl.data.query` results are written to local data files and read via `owl data list` / `owl data show <file-id>`. **Never** treat exit code `0` alone as success—always parse the `success` and `error` fields inside the JSON response.
   - All delivered diagnoses must be saved as standard Markdown reports under `./owl-reports/` containing: **absolute time range, data domains and tools used, overall conclusion, evidence summary, speculative items explicitly labeled as "inference", next steps, and gaps**.

### 3. Converging on Open Standards: Owl CLI → Standard MCP Adapter
To avoid writing separate wrappers for every client (DSH / Codex CLI / Gemini CLI / Grok-build CLI), `@ai-workspace-lab/dsh-connector-owl` plans to bundle a lightweight **Stdio MCP Server Adapter**:
- Maps `owl list`, `owl show`, `owl exec` (allowlisted read-only toolset only; write tools disabled by default or gated behind approval), and `owl data show` to standard MCP `tools/list` and `tools/call`.
- When a local `codex`, `gemini`, or `grok-build` CLI launches an investigation via ACP, the Host can inject both this standard MCP endpoint and the `owl-diagnostics` Skill directly into the CLI, allowing different coding engines to share the exact same observability capability.

---

## 3. Bridging Local Code Agents via Standard ACP (Codex / Gemini / Grok-build, etc.)

### 1. Supported Local Engines and Prohibition Boundary
Three engine types are discovered and dispatched by default (all executed via standard subprocesses with credential scrubbing and isolation):
- **Codex CLI** (`codex-acp`): Prefers `codex-acp` (ACP stdio), or automatically adapts to `codex exec --json --sandbox <read-only|workspace-write> -C <cwd> <prompt>` JSONL stream parsing.
- **Gemini CLI** (`gemini-acp`): Connects via `gemini --acp` (ACP stdio) or headless `-p ... -o stream-json`; `readonly` enforces `--approval-mode plan`, while `worktree_repair` uses `--approval-mode auto_edit`.
- **Grok-build CLI** (`grok-build-acp`): Connects via the official `grok agent stdio` command over standard ACP stdio.
- **Antigravity CLI** (`agy`): Registered as a `ctx.subagents` provider (`antigravity`) by the existing built-in extension `@ai-workspace-lab/dsh-subagent-antigravity`; coexists alongside the generic ACP plugin as a backup.
- **Strict Claude Code CLI ban**: `dsh-subagent-acp` explicitly rejects any direct or indirect `claude` / `claude-code` / `@anthropic-ai/claude-code` request (including passthrough via `custom` command arguments).

### 2. `@ai-workspace-lab/dsh-subagent-acp` Protocol Lifecycle and Security Isolation

```mermaid
sequenceDiagram
  participant Host as DSH Host (@ai-workspace-lab/dsh-subagent-acp)
  participant Wt as Isolated git worktree
  participant Cli as Local Code Agent (Codex / Gemini / Grok-build ACP)

  Host->>Host: Scrub env/Vault and inject only minimal vars required by this engine
  alt mode == worktree_repair
    Host->>Wt: git worktree add derives an isolated working directory from main
  end
  Host->>Cli: Spawn subprocess (stdio) and send ACP initialize
  Cli-->>Host: Return capabilities
  Host->>Cli: session/new (bind cwd, read-only/worktree permissions, MCP tools, owl-diagnostics SKILL.md)
  Host->>Cli: session/prompt (pass RcaReport / ./owl-reports/ evidence paths + task contract)
  loop Streaming output and status updates
    Cli-->>Host: session/update (progress / tool call requests / text summary)
  end
  Cli-->>Host: prompt completion receipt
  alt mode == worktree_repair
    Host->>Wt: Host independently runs git diff --stat and repo test/lint commands
    Host-->>Host: Record real commands and exit codes, generating RepairArtifact
  end
```

### 3. Two Strictly Isolated Execution Modes
1. **`readonly` mode (used by SRE Navigator / OPS Bot / Alert Bot)**:
   - Binds ACP `cwd` to a read-only view, with Tool Policy disabling file writes and state-mutating commands; strictly for correlating source code with stack traces/logs, identifying suspect commits, and recommending fixes.
2. **`worktree_repair` mode (used by CodeAgent Bot)**:
   - Host first creates an isolated `git worktree` based on `main`, locking CLI modifications strictly inside that worktree;
   - **Real verification rule**: CodeAgent self-reporting "fixed" does not satisfy completion. **The Host must independently execute the repository's configured test/static-check commands in that worktree and capture exit code 0**, forwarding both the real diff and check results to AgentTeams `quality-gates`.
