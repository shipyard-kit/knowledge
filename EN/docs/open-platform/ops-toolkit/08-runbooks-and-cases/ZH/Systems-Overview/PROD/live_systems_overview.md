---
title: Production Environment Full Business System Topology Overview (Caddy)
description: "By connecting directly to root@install.svc.plus and reverse-parsing its live /etc/caddy/conf.d/*.caddy configurations alongside our latest architecture plan, production services are grouped into three core domains. All stateful services strictly enforce localhost (127.0.0.1) port binding."
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - architecture
  - runbook
---

# Production Environment Full Business System Topology Overview (Caddy)

By connecting directly to `root@install.svc.plus` and reverse-parsing its live `/etc/caddy/conf.d/*.caddy` configurations alongside our latest architecture plan, production services are grouped into the three core domains below. All stateful services strictly enforce localhost (`127.0.0.1`) port binding and dedicated PostgreSQL databases isolated per account.

## 1. AI Workspace Domain (AI-Workspace)
Focuses on core artificial intelligence and workflow agent services.

| Service | Public Domain | Upstream Target | Notes |
| :--- | :--- | :--- | :--- |
| API Gateway | `apigateway.svc.plus` | `127.0.0.1:9080` | General-purpose API gateway |
| LiteLLM (API) | `api.svc.plus` | `127.0.0.1:4000` | Unified model routing and OpenAI/Anthropic path compatibility layer |
| LiteLLM (UI) | `litellm.svc.plus` | `127.0.0.1:4000` | LiteLLM Admin UI / Dashboard |
| OpenClaw (Bot) | `openclaw.svc.plus` | `127.0.0.1:18789` | OpenClaw chatbot backend (stateless; connects to QMD via API) |
| RAG / QMD | `rag-server.svc.plus`<br>`rag-server-contabo-*.svc.plus` | `127.0.0.1:18084` | Retrieval-augmented engine backend (supports pgvector) |
| XWorkmate Bridge | `xworkmate-bridge.svc.plus` | `127.0.0.1:8787` | Workflow bridge with strict Bearer Token authentication |
| Hermes | `hermes.svc.plus` | `127.0.0.1:18180` | Notification gateway |

### 1.1 Internal Agent Skills and Plugins
Located on the production node under `/opt/agent.svc.plus/skills`, managed centrally by AI Workspace and exposed as built-in skills for agent workflows:

| Skill / Plugin Name | Physical Path | Core Function and Purpose |
| :--- | :--- | :--- |
| **Git Conventional Commits** | `git.conventional-commits.v1.md` | Reviews and automatically generates standardized Git commit messages |
| **Git Commit Check** | `git.commit-check.v1.md` | Pre-commit code quality and compliance scanning skill |
| **Secret Incident Response** | `git.secret-incident-response.v1.md` | Automated incident response and containment strategy for repository credential leaks and high-severity security events |
| **Release Branch Policy** | `release-branch-policy/` | Composite application release pipeline skill including branch protection rules (`apply_ruleset.sh`), automated release manifest generation, and multi-repository sync scripts |

## 2. Web SaaS Domain (Web SaaS)
Covers user-facing frontends, account billing, and acceleration networks.

| Service | Public Domain | Upstream Target | Notes |
| :--- | :--- | :--- | :--- |
| Console | `console.svc.plus` | `127.0.0.1:3000` | AI Workspace main console panel (connects to Accounts, billing, and xworkmate-bridge backends) |
| Accounts | `accounts.svc.plus` | `127.0.0.1:18081` | Unified accounts service |
| Billing | `billing.svc.plus` | *(internal cluster routing)* | Billing ledger service (integrated with frontend) |
| Install Scripts | `install.svc.plus` | `302 Redir -> Github` | Short-link distribution for one-line `curl` installer scripts |
| Ebook | `ebook.svc.plus` | Static files | Modern IT History ebook (`/opt/modern-it-history/current`) |
| Docs | `docs.svc.plus`<br>`docs-contabo-*.svc.plus` | `127.0.0.1:18083` | System documentation |
| JP XHTTP / Xray | `jp-xhttp.svc.plus` | `/dev/shm/xray.sock` | Cross-border network proxy tunnel and acceleration pool |
| ~~Accounts (Preview)~~ | ~~`accounts-preview...`~~ | ~~`127.0.0.1:28081`~~ | ⚠️ **[Scheduled for deprecation]** Test environment service will no longer be started |

## 3. Infrastructure Platform Domain (Open Platform Infra)
Shared infrastructure, identity authentication, and observability clusters supporting upper-layer workloads.

| Service | Public Domain | Upstream Target | Notes |
| :--- | :--- | :--- | :--- |
| Vault | `vault.svc.plus` | `127.0.0.1:8200` | Unified credentials and secrets persistence service (non-dev mode; strict Root control) |
| Zitadel (IAM) | `iam.svc.plus` | `127.0.0.1:19080/19081` | Global IAM single sign-on SSO (API and UI) |
| Gitea | `gitea.svc.plus` | `localhost:3001` | Private Git code hosting platform |
| PostgreSQL Tunnel | `postgresql-contabo...` | Static 200 response | Dedicated proxy entry and TLS network probe (direct public database access is forbidden) |
| ~~Code Server~~ | ~~`observability.../code/`~~ | ~~`127.0.0.1:8443`~~ | ⚠️ **[Scheduled for deprecation]** Browser-based VS Code development environment |
| ~~Jupyter Lab~~ | ~~`observability.../jupyter/`~~ | ~~`127.0.0.1:8888`~~ | ⚠️ **[Scheduled for deprecation]** Data science Jupyter environment |

### 3.1 Observability and Log Monitoring (Observability Stack)
`observability.svc.plus` serves as the global entry point for all monitoring components, routing by path:

| Path Rule | Upstream Target | Component / Purpose |
| :--- | :--- | :--- |
| `/grafana/*` | `127.0.0.1:3000` | Grafana visualization dashboards (also the default redirect from root) |
| `/ingest/metrics/*`<br>`/vmetrics/*` | `127.0.0.1:8428` | VictoriaMetrics (Prometheus metrics ingestion and querying) |
| `/ingest/logs/*`<br>`/vlogs/*` | `127.0.0.1:9428` | VictoriaLogs / Loki (log ingestion and querying) |
| `/ingest/otlp/*`<br>`/vtraces/*` | `127.0.0.1:4318 / 10428` | OpenTelemetry distributed tracing |
| `/vmalert/*` | `127.0.0.1:8880` | VictoriaMetrics Alert evaluation engine |
| `/alertmgr/*` | `127.0.0.1:9059` | Alertmanager alert routing and dispatch |
| `/blackbox/*` | `127.0.0.1:9115` | Blackbox Exporter network probing |
| ~~`/haproxy/pg-meta-1/*`~~ | ~~`10.146.0.6:9101`~~ | ⚠️ **[Scheduled for deprecation]** HAProxy admin console forwarding |
| ~~`/insight/*`~~ | ~~`127.0.0.1:8082`~~ | ⚠️ **[Scheduled for deprecation]** Insight Workbench data analysis console |

## 4. Decommissioned and Cleaned-Up Infrastructure
The following configurations have been completely removed from `/etc/caddy/conf.d/` on the production host:
* `x-cloud-flow.svc.plus` (cloud flow control / orchestration engine)
* `x-ops-agent.svc.plus` (automated operations Agent)
* `x-scope-hub.svc.plus` (resource scope hub)
