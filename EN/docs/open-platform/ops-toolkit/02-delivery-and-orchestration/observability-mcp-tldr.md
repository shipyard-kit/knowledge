---
title: Observability MCP TL;DR
description: observability.svc.plus provides read-only MCP adapters for Grafana and Victoria data components. When a release fails, query live runtime evidence directly rather than guessing host state from dashboard screenshots or GitHub Actions logs alone.
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - observability
  - mcp
  - gitops
---

# Observability MCP TL;DR

## Purpose

`observability.svc.plus` provides read-only MCP adapters for Grafana and Victoria data components.
When a release fails, query live runtime evidence directly instead of speculating about host state
from dashboard screenshots or GitHub Actions logs alone.

These adapters cannot deploy, restart, edit dashboards, or modify alert rules.

## One-Time Codex Setup

All 4 observability MCPs are mounted under `mcp.svc.plus` (`platform-mcp` chart), and every route requires Bearer `MCP_SERVICE_TOKEN`; the legacy `observability.svc.plus/mcp/*` endpoints have been retired.

Run this in a terminal with access to your Codex config directory, then open a new Codex session to refresh the tool list:

```bash
codex mcp add observability-grafana \
  --url https://mcp.svc.plus/v1/grafana/mcp \
  --bearer-token-env-var MCP_SERVICE_TOKEN

codex mcp add observability-metrics \
  --url https://mcp.svc.plus/v1/metrics/mcp \
  --bearer-token-env-var MCP_SERVICE_TOKEN

codex mcp add observability-logs \
  --url https://mcp.svc.plus/v1/logs/mcp \
  --bearer-token-env-var MCP_SERVICE_TOKEN

codex mcp add observability-traces \
  --url https://mcp.svc.plus/v1/traces/mcp \
  --bearer-token-env-var MCP_SERVICE_TOKEN
```

Verify registration without printing credentials:

```bash
codex mcp list
```

If the gateway later enables MCP authentication, set the required token as an environment variable and pass
`--bearer-token-env-var`; never embed credentials inside command URLs or commit them to the repository.

## Scope of Each MCP

| MCP | Purpose | Release Diagnosis Example |
| --- | --- | --- |
| Grafana | Data sources, dashboards, alert status, panel rendering | Is the UAT host still being scraped, and are any availability alerts firing? |
| VictoriaMetrics | Time-series metrics | Is `45.77.128.182:443` listening, and are node or Docker metrics unhealthy? |
| VictoriaLogs | Host, container, and service logs | Did Caddy/Docker report port-binding failures, restarts, image pull errors, or Compose convergence issues? |
| VictoriaTraces | Cross-service distributed traces | Where did the request from Agent Proxy to Accounts Controller fail? |

## UAT Troubleshooting Order

When Web SaaS and Agent Proxy behave abnormally, query in this order:

1. **Metrics:** Check host reachability, Docker/container metrics, and port probes for Web SaaS `45.77.128.182` and Agent Proxy `167.179.105.137`.
2. **Logs:** Inspect `web-saas-caddy`, Doco-CD, Docker daemon, and `agent-svc-plus` logs within the same time window.
3. **Traces:** When Agent Proxy fails to generate an Xray runtime config, trace its call chain to Accounts Controller.
4. **Grafana:** Summarize the final timeline and alert status externally using the corresponding dashboard panels.

Known failure signature:

```text
web-saas-caddy is running
but Docker publishes no 80/tcp or 443/tcp host port
=> 45.77.128.182:443 connection refused
=> Agent Proxy cannot call Accounts and cannot generate Xray configuration
```

A container reporting `running` is not sufficient evidence. Before cutting over DNS, confirm both container status and host port publication/listening state.

## Security Boundaries

- Keep all MCP adapters read-only.
- Never paste Vault, GitHub, Cloudflare, or Grafana credentials into prompts, URLs, or repository files.
- MCP observations inform release decisions; actual changes must still go through standard GitOps Pull Requests.
