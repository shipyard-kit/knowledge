---
title: Three-Organization Repository Classification and Migration Inventory
description: Inventory fetched from the GitHub API on 2026-12-21. Current public repository snapshot covering five legacy organizations plus the new Products organization (110 repositories total). Target classifications are preliminary recommendations to be finalized after verifying code and release dependencies item by item.
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - operations
---

# Three-Organization Repository Classification and Migration Inventory

Inventory fetched from the GitHub API on 2026-12-21. This is a snapshot of public repositories across five legacy organizations plus the newly created Products organization, totaling 110 repositories. Target classifications are preliminary recommendations to be confirmed after checking code and release dependencies item by item.

Candidate ownership counts: Shipyard 12, Products 73, Infra 17, Pending Confirmation 8.

GitHub repository URLs belong to their organization. Each org organizes repositories via Topics, README navigation, and Teams. Every repository is migrated individually after verifying Actions, OIDC, secrets, images, Releases, and external callers. Whether forks should be transferred, archived, or kept requires separate review.

## Recommended Organizations and Product Catalogs

| Target Organization | Logical Catalog | Coverage Scope |
| --- | --- | --- |
| Shipyard · shipyard-kit | Core, Portal, app plugins, content & community | Identity & billing, product portal, content, and version distribution. Core stabilizes contracts first; services retain existing write boundaries. |
| Products · shipyard-products | XConnect, XWorkMate, Agentic Desktop, product ecosystem | First three clients, product control planes, Agent apps, and their plugins. Forks clearly label upstream sources. |
| Infra · ai-workspace-infra | GitOps, IaC, Playbooks, Observability, gateways | Existing infrastructure org continues owning infra; Fluxgate is a candidate to move here. |

Logical catalogs are presented via org homepages, repository Topics, and Teams as needed. Each repository remains independent with its own branches, Issues, Releases, Actions, and permissions.

## Phased Migration and Acceptance

| Batch | Representative Repositories | Gate Criteria |
| --- | --- | --- |
| 0 · Baseline | All repositories | Record repo ID, source/target org, default branch, fork upstream, visibility, Releases, secret names, Actions, and external consumers. |
| 1 · XConnect One | shipyard-products/xconnect-one | Transferred. New OIDC login, R2, and OSS paths verified. Distribution notification secret path missing; actual notifications pending verification. |
| 2 · XConnect App | ai-workspace-xstream/xconnect-app | Migrate one at a time. First verify Vault OIDC, Apple/Android/Windows signing, stores, distribution, workflow calls, and secret scopes. |
| 3 · XWorkMate App | ai-workspace-lab/xworkmate-app | Apply the same verification to platform matrices, version distribution, and org-level Actions dependencies. |
| 4 · Other Product Services | Control planes, Bridge, task orchestrator, desktop projects & plugins | Batch by call chain and data ownership; check for same-name collisions in the target org before transfer. |
| 5 · Infra & Forks | Fluxgate, observability components, upstream forks | Check images, dependency pins, upstream sync, and deployment refs; choose migrate, retain, or archive per repo. |
| 6 · Navigation Consolidation | Org homepages, docs, release catalog | Update homepages, logos, docs, and indexes after repo migrations pass acceptance; resolve name collisions item by item. |

The initial GitHub API inventory reflects only public repositories visible to the caller. Private repos, org-level secrets, app installations, protection rules, and external system references require elevated permissions to audit. Because the current CLI returned 403 listing legacy org-level Actions secrets, do not assume dependencies are empty.

## Full Repository Inventory

### Shipyard

| Current Repository | Default Branch | Type | Status | Summary |
| --- | --- | --- | --- | --- |
| [shipyard-kit/accounts](https://github.com/shipyard-kit/accounts) | main | own | Active | Production-ready Account Service: Auth, MFA, and Agent Coordination. Core backbone of the svc.plus e |
| [shipyard-kit/billing-service](https://github.com/shipyard-kit/billing-service) | main | own | Active | TBD |
| [shipyard-kit/content-service](https://github.com/shipyard-kit/content-service) | main | own | Active | TBD |
| [shipyard-kit/distribution](https://github.com/shipyard-kit/distribution) | main | own | Active | Unified multi-platform, multi-OS package repository engine for repo.svc.plus and cn-repo.svc.plus |
| [shipyard-kit/ebooks](https://github.com/shipyard-kit/ebooks) | main | own | Active | XWork e-books: Markdown sources + build scripts, CI-built PDFs |
| [shipyard-kit/edge-gateway](https://github.com/shipyard-kit/edge-gateway) | main | own | Active | TBD |
| [shipyard-kit/frontend-router](https://github.com/shipyard-kit/frontend-router) | main | own | Active | TBD |
| [shipyard-kit/knowledge](https://github.com/shipyard-kit/knowledge) | main | own | Active | Cloud-native application workshop content repository for engineering consulting, long-form tech articles, essays, and Workshop docs. |
| [shipyard-kit/marketing-email-service](https://github.com/shipyard-kit/marketing-email-service) | main | own | Active | Standalone Go marketing, onboarding, and preference email microservice (VPS/K3s only) |
| [shipyard-kit/portal](https://github.com/shipyard-kit/portal) | main | own | Active | The Open Cloud Control Panel for the Cloud Neutral Toolkit. Build "escape pods" to save your infrast |
| [shipyard-kit/portal-public-config](https://github.com/shipyard-kit/portal-public-config) | main | own | Active | Dual-form public portal configuration microservice (Cloudflare Worker primary + Go cold-standby fall |
| [shipyard-kit/postgresql](https://github.com/shipyard-kit/postgresql) | main | fork | Active | Production-ready PostgreSQL with vector search, Chinese tokenization, and message queue.  High-perfo |

### Products

| Current Repository | Default Branch | Type | Status | Summary |
| --- | --- | --- | --- | --- |
| [ai-desktop-lab/XDock](https://github.com/ai-desktop-lab/XDock) | main | own | Active | Independent classic desktop dock for macOS 26+ and Linux GNOME, KDE Plasma, Xfce and DDE. Design sta |
| [ai-desktop-lab/XLaunch](https://github.com/ai-desktop-lab/XLaunch) | main | own | Active | Classic amber AI launcher for macOS 26+ and Linux GNOME, KDE Plasma, Xfce and DDE. Cross-desktop cor |
| [ai-desktop-lab/cua](https://github.com/ai-desktop-lab/cua) | main | fork | Active | Scale computer-use 2.0 with open-source drivers, cross-OS sandboxes, and benchmarks for training, ev |
| [ai-desktop-lab/ego-lite](https://github.com/ai-desktop-lab/ego-lite) | main | fork | Active | The fastest browser for AI agents to run browser automation, built for sharing your logged-in browse |
| [ai-desktop-lab/grok-build-desktop](https://github.com/ai-desktop-lab/grok-build-desktop) | main | fork | Active | Grok Build Desktop — a native desktop client for the official Grok Build CLI. Claude-Desktop-style c |
| [ai-desktop-lab/grok-build-vscode](https://github.com/ai-desktop-lab/grok-build-vscode) | main | fork | Active | Grok Build Desktop (Windows, macOS) + GUI for Grok Build CLI (Grok 4.7; extensions for VS Code, Curs |
| [ai-desktop-lab/isobuilder](https://github.com/ai-desktop-lab/isobuilder) | master | own | Active | TBD |
| [ai-desktop-lab/magpie](https://github.com/ai-desktop-lab/magpie) | main | fork | Active | Pool every plan you pay for — Claude, ChatGPT, Copilot, GLM Coding Plan, Kimi Code and more — and us |
| [ai-desktop-lab/orca](https://github.com/ai-desktop-lab/orca) | main | fork | Active | Orca lets you run a fleet of bots with your own subscription (e.g. Claude Code, Grok, Agy, Codex). A |
| [ai-desktop-lab/xworkmate-remote-desktop](https://github.com/ai-desktop-lab/xworkmate-remote-desktop) | main | own | Active | TBD |
| [ai-workspace-lab/CLIProxyAPI](https://github.com/ai-workspace-lab/CLIProxyAPI) | main | fork | Active | Wrap Antigravity, ChatGPT Codex, Claude Code, Grok Build as an OpenAI/Gemini/Claude/Codex compatible |
| [ai-workspace-lab/DSH-better-sidebar](https://github.com/ai-workspace-lab/DSH-better-sidebar) | main | fork | Active | Open sidebar foundation supporting third-party sidebar page extensions, with built-in file editor/terminal/side chat/Git/subagent pages |
| [ai-workspace-lab/DeepSeek-Bot](https://github.com/ai-workspace-lab/DeepSeek-Bot) | main | fork | Active | A team of long-lived bots for DeepSeek Harness, with main bots, bot-to-bot messages and group chats. |
| [ai-workspace-lab/OpenMausBot](https://github.com/ai-workspace-lab/OpenMausBot) | main | fork | Active | Open-source Grok Bot alternative with a virtual machine that bots can use |
| [ai-workspace-lab/X-Memory-Hub](https://github.com/ai-workspace-lab/X-Memory-Hub) | main | own | Active | Memory Hub: A local-first shared memory hub for OpenClaw, Codex, Claude Code, OpenCode, and AI Works |
| [ai-workspace-lab/agent-browser](https://github.com/ai-workspace-lab/agent-browser) | main | fork | Active | Browser automation CLI for AI agents |
| [ai-workspace-lab/ai-aggregator](https://github.com/ai-workspace-lab/ai-aggregator) | main | own | Active | AI Aggregator deployment entrypoints, gateway modes, and acceptance runbooks |
| [ai-workspace-lab/ai-desktop](https://github.com/ai-workspace-lab/ai-desktop) | main | own | Active | TBD |
| [ai-workspace-lab/antigravity-codex-theme](https://github.com/ai-workspace-lab/antigravity-codex-theme) | main | fork | Active | Google Antigravity desktop enhancement plugin: Codex day/night themes, custom local fonts, 5h/7d model quotas, local usage analytics, sidebar activity view, 2,100+ Chinese UI & context-menu translations, real-time session status & usage |
| [ai-workspace-lab/awesome-dsh-plugin](https://github.com/ai-workspace-lab/awesome-dsh-plugin) | main | fork | Active | A curated list of plugins for DeepSeek Harness (dsh) · Curated DeepSeek Harness plugin directory |
| [ai-workspace-lab/cyber-wuxia-chronicles](https://github.com/ai-workspace-lab/cyber-wuxia-chronicles) | main | own | Active | A playable Web 3D cyber-wuxia chronicle adapted from public Git history. |
| [ai-workspace-lab/deepseek-harness](https://github.com/ai-workspace-lab/deepseek-harness) | master | fork | Active | DeepSeek Harness: Everything is a Plugin. |
| [ai-workspace-lab/ds-harness-remote](https://github.com/ai-workspace-lab/ds-harness-remote) | main | fork | Active | Remote access solution built on the DeepSeek Harness plugin system via low-latency, E2E-encrypted P2P networking, supporting PC, mobile, and Web access to local DSH, CodeX, Cursor |
| [ai-workspace-lab/dsh-Go](https://github.com/ai-workspace-lab/dsh-Go) | main | fork | Active | dsh-go — DeepSeek Harness in your pocket: runs natively on mobile and remotely controls your computer. |
| [ai-workspace-lab/dsh-a2a-bridge](https://github.com/ai-workspace-lab/dsh-a2a-bridge) | main | own | Active | Standalone MCP & A2A (Agent-to-Agent) bridge connecting Codex, Antigravity (AGY), DeepSeek Harness ( |
| [ai-workspace-lab/dsh-agent-teams](https://github.com/ai-workspace-lab/dsh-agent-teams) | main | fork | Active | Agent Teams multi-agent collaboration plugin for DeepSeek Harness supporting task assignment, parallel execution, member messaging, and team collaboration. |
| [ai-workspace-lab/dsh-aistudio-cloud-provider](https://github.com/ai-workspace-lab/dsh-aistudio-cloud-provider) | main | own | Active | Compliant Google AI Studio (Gemini API) cloud provider plugin for DeepSeek Harness with matrix accou |
| [ai-workspace-lab/dsh-chat-import](https://github.com/ai-workspace-lab/dsh-chat-import) | main | fork | Active | Import conversation history from 25+ AI coding agents into DeepSeek Harness as resumable sessions —  |
| [ai-workspace-lab/dsh-client-ui-task-board](https://github.com/ai-workspace-lab/dsh-client-ui-task-board) | main | own | Active | DeepSeek Harness task board plugin (@linxin666/dsh-client-ui-task-board), mirrored from zhu109009365 |
| [ai-workspace-lab/dsh-connector-otel-prom](https://github.com/ai-workspace-lab/dsh-connector-otel-prom) | main | own | Active | TBD |
| [ai-workspace-lab/dsh-connector-owl](https://github.com/ai-workspace-lab/dsh-connector-owl) | main | own | Active | TBD |
| [ai-workspace-lab/dsh-connectors](https://github.com/ai-workspace-lab/dsh-connectors) | main | own | Active | connectors plugin for DeepSeek Harness (dsh). |
| [ai-workspace-lab/dsh-deja](https://github.com/ai-workspace-lab/dsh-deja) | main | fork | Active | Claude Code, Codex & Cursor memory — local MCP memory, session history search & coding agent handoff |
| [ai-workspace-lab/dsh-import-newapi](https://github.com/ai-workspace-lab/dsh-import-newapi) | main | fork | Active | Import the copied connection information from the new API site with a single click |
| [ai-workspace-lab/dsh-market](https://github.com/ai-workspace-lab/dsh-market) | main | fork | Active | The plugin market inside DeepSeek Harness — browse, search, one-click install · Visual DSH plugin marketplace |
| [ai-workspace-lab/dsh-mobile-plugin](https://github.com/ai-workspace-lab/dsh-mobile-plugin) | main | fork | Active | AI-HUB for DeepSeek Harness: iOS/Android client with mobile API (/api/mobile/v1), outbound relay tun |
| [ai-workspace-lab/dsh-nvidia-cloud-provider](https://github.com/ai-workspace-lab/dsh-nvidia-cloud-provider) | main | fork | Active | NVIDIA NIM cloud provider plugin for DeepSeek Harness (dsh). |
| [ai-workspace-lab/dsh-ollama-cloud-provider](https://github.com/ai-workspace-lab/dsh-ollama-cloud-provider) | main | fork | Active | Ollama Cloud LLM provider plugin for DeepSeek Harness (dsh). |
| [ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync](https://github.com/ai-workspace-lab/dsh-profile-backup-rollback-and-cloud-sync) | main | own | Active | XWorkMate DSH plugin for profile snapshot backup, plugin list/version import-export, state rollback, |
| [ai-workspace-lab/dsh-session-superagent](https://github.com/ai-workspace-lab/dsh-session-superagent) | main | fork | Active | DSH session-level superagent: watches a GitHub repository and wakes the session on changes. Credentials never enter the model; outputs are uniformly redacted. |
| [ai-workspace-lab/dsh-sre-agent-loop](https://github.com/ai-workspace-lab/dsh-sre-agent-loop) | main | own | Active | TBD |
| [ai-workspace-lab/dsh-subagent-acp](https://github.com/ai-workspace-lab/dsh-subagent-acp) | main | own | Active | TBD |
| [ai-workspace-lab/dsh-subagent-antigravity](https://github.com/ai-workspace-lab/dsh-subagent-antigravity) | main | own | Active | One-shot Google Antigravity subagent provider for DeepSeek Harness (dsh) |
| [ai-workspace-lab/dsh-workbench-analytics](https://github.com/ai-workspace-lab/dsh-workbench-analytics) | main | own | Active | Optional standalone Workbench Analytics Dashboard plugin for DeepSeek Harness (dsh) and XWorkMate |
| [ai-workspace-lab/homebrew-tap](https://github.com/ai-workspace-lab/homebrew-tap) | main | own | Active | TBD |
| [ai-workspace-lab/litellm](https://github.com/ai-workspace-lab/litellm) | litellm_internal_staging | fork | Active | Python SDK, Proxy Server (AI Gateway) to call 100+ LLM APIs in OpenAI (or native) format, with cost  |
| [ai-workspace-lab/new-api](https://github.com/ai-workspace-lab/new-api) | main | fork | Active | A unified AI model hub for aggregation & distribution. It supports cross-converting various LLMs int |
| [ai-workspace-lab/openclaw-multi-session-plugins](https://github.com/ai-workspace-lab/openclaw-multi-session-plugins) | main | own | Active | OpenClaw logical isolation support for multi-session plugin runtimes. |
| [ai-workspace-lab/opencode](https://github.com/ai-workspace-lab/opencode) | dev | fork | Active | The open source coding agent. |
| [ai-workspace-lab/postgresql.svc.plus](https://github.com/ai-workspace-lab/postgresql.svc.plus) | main | fork | Active | Production-ready PostgreSQL with vector search, Chinese tokenization, and message queue.  High-perfo |
| [ai-workspace-lab/qmd](https://github.com/ai-workspace-lab/qmd) | main | fork | Active | mini cli search engine for your docs, knowledge bases, meeting notes, whatever. Tracking current sot |
| [ai-workspace-lab/scoop-bucket](https://github.com/ai-workspace-lab/scoop-bucket) | main | own | Active | Official Scoop bucket for svc.plus / ai-workspace-lab applications (XConnect, XWorkMate) |
| [ai-workspace-lab/xworkmate-app](https://github.com/ai-workspace-lab/xworkmate-app) | main | own | Active | XWorkMate is a Flutter-based AI workspace shell for running assistant threads, local or remote gatew |
| [ai-workspace-lab/xworkmate-bridge](https://github.com/ai-workspace-lab/xworkmate-bridge) | main | own | Active | Unified ACP bridge for XWorkMate. Exposes one APP-facing endpoint and routes requests to Codex, Open |
| [ai-workspace-lab/xworkspace-console](https://github.com/ai-workspace-lab/xworkspace-console) | main | own | Active | TBD |
| [ai-workspace-lab/xworkspace-core-skills](https://github.com/ai-workspace-lab/xworkspace-core-skills) | main | own | Active | Production-grade engineering standards and skills aggregator for AI Workspaces such as XWorkMate / OpenClaw / Codex (covering engineering, ops, dev standards, binding engines, and upstream multimodal & marketplace skills). |
| [ai-workspace-xstream/Hey](https://github.com/ai-workspace-xstream/Hey) | main | fork | Active | A native network tunnel and protocol debugging client for HarmonyOS NEXT. Bring your own server. |
| [ai-workspace-xstream/Xray-core](https://github.com/ai-workspace-xstream/Xray-core) | main | fork | Active | Xray, Penetrates Everything. Also the best v2ray-core. Where the magic happens. An open platform for |
| [ai-workspace-xstream/Xray-examples](https://github.com/ai-workspace-xstream/Xray-examples) | main | fork | Active | Some examples of uses for Xray-core. |
| [ai-workspace-xstream/apisix](https://github.com/ai-workspace-xstream/apisix) | master | fork | Active | The Cloud-Native API Gateway and AI Gateway |
| [ai-workspace-xstream/demo-repository](https://github.com/ai-workspace-xstream/demo-repository) | main | own | Active | A code repository designed to show the best GitHub has to offer. |
| [ai-workspace-xstream/gately](https://github.com/ai-workspace-xstream/gately) | main | fork | Active | Open-source, auditable network gateway for homelabs, NAS and servers: DDNS, STUN traversal, port for |
| [ai-workspace-xstream/haproxy](https://github.com/ai-workspace-xstream/haproxy) | master | fork | Active | HAProxy Load Balancer's development branch (mirror of git.haproxy.org) |
| [ai-workspace-xstream/libXray](https://github.com/ai-workspace-xstream/libXray) | main | fork | Active | Xray-core wrapper, support all platforms. |
| [ai-workspace-xstream/xconnect-app](https://github.com/ai-workspace-xstream/xconnect-app) | main | own | Active | XConnect — An open-source AI Connectivity Accelerator for users worldwide. Supports iOS / Android / macOS |
| [ai-workspace-xstream/xconnect-edge-agent](https://github.com/ai-workspace-xstream/xconnect-edge-agent) | main | own | Active | TBD |
| [ai-workspace-xstream/xconnect-gateway](https://github.com/ai-workspace-xstream/xconnect-gateway) | main | own | Active | Independent XConnect Zero-managed Linux relay runtime |
| [ai-workspace-xstream/xconnect-proxy](https://github.com/ai-workspace-xstream/xconnect-proxy) | main | own | Active | TBD |
| [shipyard-kit/ai-aggregator-gateway](https://github.com/shipyard-kit/ai-aggregator-gateway) | main | own | Active | AI Aggregator Gateway contracts, adapters, and Home-Lab deployment bundle |
| [shipyard-kit/task-session-orchestrator](https://github.com/shipyard-kit/task-session-orchestrator) | main | own | Active | Dual-form task-session orchestrator (Cloudflare Worker + SQLite Durable Objects primary, Go origin c |
| [shipyard-kit/xconnect-controller](https://github.com/shipyard-kit/xconnect-controller) | main | own | Active | TBD |
| [shipyard-kit/xworkmate-profile-bridge](https://github.com/shipyard-kit/xworkmate-profile-bridge) | main | own | Active | Dual-form XWorkMate profile and bridge credential microservice (Cloudflare Worker + SQLite Durable O |
| [shipyard-products/xconnect-one](https://github.com/shipyard-products/xconnect-one) | main | own | Active | Independent XConnect One CLI: signed configuration sync and private VPN runtime; optional XConnect A |

### Infra

| Current Repository | Default Branch | Type | Status | Summary |
| --- | --- | --- | --- | --- |
| [ai-workspace-infra/Infrastructure-MCP-Server](https://github.com/ai-workspace-infra/Infrastructure-MCP-Server) | main | own | Active | TBD |
| [ai-workspace-infra/VictoriaLogs](https://github.com/ai-workspace-infra/VictoriaLogs) | master | fork | Active | Fast and easy to use database for logs, which can efficiently handle terabytes of logs |
| [ai-workspace-infra/VictoriaMetrics](https://github.com/ai-workspace-infra/VictoriaMetrics) | master | fork | Active | VictoriaMetrics: fast, cost-effective monitoring solution and time series database |
| [ai-workspace-infra/VictoriaStack](https://github.com/ai-workspace-infra/VictoriaStack) | main | fork | Active | This repo contains documentation and configuration examples for VictoriaStack |
| [ai-workspace-infra/VictoriaTraces](https://github.com/ai-workspace-infra/VictoriaTraces) | master | fork | Active | Fast and easy to use database for traces, which can efficiently handle terabytes of trace spans. |
| [ai-workspace-infra/artifacts](https://github.com/ai-workspace-infra/artifacts) | main | own | Active | TBD |
| [ai-workspace-infra/diagram-generator](https://github.com/ai-workspace-infra/diagram-generator) | main | own | Active | TBD |
| [ai-workspace-infra/gitops](https://github.com/ai-workspace-infra/gitops) | main | own | Active | TBD |
| [ai-workspace-infra/global-mesh](https://github.com/ai-workspace-infra/global-mesh) | main | own | Active | TBD |
| [ai-workspace-infra/iac_modules](https://github.com/ai-workspace-infra/iac_modules) | main | own | Active | An all-in-one DevOps toolkit for multi-cloud and hybrid infrastructure. Centered on declarative GitOps configuration, covering infrastructure provisioning, Kubernetes resources, config automation, app build management, and monitoring/ops optimization. |
| [ai-workspace-infra/observability](https://github.com/ai-workspace-infra/observability) | main | own | Active | End-to-end observability solution leveraging OpenTelemetry agents for unified data collection, integ |
| [ai-workspace-infra/observability-auth-proxy](https://github.com/ai-workspace-infra/observability-auth-proxy) | main | own | Active | Lightweight Traefik ForwardAuth proxy for Grafana SSO integration with accounts.svc.plus |
| [ai-workspace-infra/orchestrator](https://github.com/ai-workspace-infra/orchestrator) | main | own | Active | AI-driven migration automation |
| [ai-workspace-infra/playbooks](https://github.com/ai-workspace-infra/playbooks) | main | own | Active | TBD |
| [ai-workspace-infra/postgresql.svc.plus](https://github.com/ai-workspace-infra/postgresql.svc.plus) | main | own | Active | Production-ready PostgreSQL with vector search, Chinese tokenization, and message queue.  High-perfo |
| [ai-workspace-infra/process-exporter](https://github.com/ai-workspace-infra/process-exporter) | master | fork | Active | Prometheus exporter that mines /proc to report on selected processes  |
| [ai-workspace-xstream/fluxgate](https://github.com/ai-workspace-xstream/fluxgate) | main | own | Active | Fluxgate — Lightweight reverse proxy built with Rust + Pingora |

### Pending Confirmation

| Current Repository | Default Branch | Type | Status | Summary |
| --- | --- | --- | --- | --- |
| [ai-desktop-lab/.github](https://github.com/ai-desktop-lab/.github) | main | own | Active | Organization profile and global configuration for ai-desktop-lab |
| [ai-workspace-infra/.github](https://github.com/ai-workspace-infra/.github) | main | own | Active | TBD |
| [ai-workspace-infra/docs](https://github.com/ai-workspace-infra/docs) | main | own | Active | TBD |
| [ai-workspace-lab/.github](https://github.com/ai-workspace-lab/.github) | main | own | Active | TBD |
| [ai-workspace-lab/docs](https://github.com/ai-workspace-lab/docs) | main | own | Active | TBD |
| [ai-workspace-xstream/.github](https://github.com/ai-workspace-xstream/.github) | main | own | Active | TBD |
| [ai-workspace-xstream/docs](https://github.com/ai-workspace-xstream/docs) | feature/user-quickstart-wizard-runbook | own | Active | TBD |
| [shipyard-kit/.github](https://github.com/shipyard-kit/.github) | main | own | Active | TBD |

## Naming Conflicts and Migration Order

- Legacy organizations all have independent org homepage `.github` repos. Target orgs already have homepages, so they cannot be transferred with the same name; manually merge content and confirm retention policy.
- Multiple orgs contain identically named repos such as `docs` and `postgresql.svc.plus`. Verify content, upstream, release consumers, and target naming before transfer—never overwrite automatically.
- Batch 1 covers `xconnect-one`, `xconnect-app`, and `xworkmate-app`. Verify release pipelines before transferring the next item.
- Batch 2 groups product services, plugins, infrastructure, and third-party forks, evaluating identity and release chains per repository.
- GitHub Apps, Actions org secrets, environments, and external OIDC bindings from legacy orgs must be re-verified under the new ownership. Public repository inventories do not include unauthorized private assets.
