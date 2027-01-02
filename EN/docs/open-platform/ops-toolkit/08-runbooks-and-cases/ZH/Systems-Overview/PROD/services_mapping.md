---
title: Control Plane Node (jp-xhttp-contabo) Service Chain and Proxy Mapping Whitepaper
description: This document provides a global inventory of every gateway proxy layer running on the console.svc.plus (jp-xhttp-contabo) node along with the actual service processes and path bindings behind them, serving as an authoritative reference for troubleshooting, migrations, and log audits.
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - architecture
  - runbook
---

# Control Plane Node (jp-xhttp-contabo) Service Chain and Proxy Mapping Whitepaper

This document provides a global inventory of every gateway proxy layer running on the `console.svc.plus` (`jp-xhttp-contabo`) node along with the actual service processes and path bindings behind them, serving as an authoritative reference for troubleshooting, migrations, and log audits.

---

## 1. Comprehensive Caddy Routing and Upstream Service Mapping

Caddy (`/etc/caddy/conf.d/*.caddy`) acts as the sole global port-443 ingress gateway, handling traffic for numerous subdomains. Below is the complete directory of domain-to-backend mappings:

| Proxy Config File (`*.caddy`) | Public Domain | Backend Upstream | Runtime Type | Actual Process / Container Name |
| :--- | :--- | :--- | :--- | :--- |
| `accounts.svc.plus.caddy` | `accounts.svc.plus` | `127.0.0.1:18081` | Docker | `accounts-managed-prod-contabo` |
| `api.svc.plus.caddy` | `api.svc.plus` | `127.0.0.1:4000` | Systemd | `litellm-proxy.service` |
| `apigateway.svc.plus.caddy` | `apigateway.svc.plus` | `127.0.0.1:9080` | Docker | `svc-ai-gateway` (APISIX) |
| `code.svc.plus.caddy` | `code.svc.plus` | `localhost:3001` | Systemd | `gitea.service` |
| `console.svc.plus.caddy` | `console.svc.plus` | `127.0.0.1:3000` | Docker | `console-c894924-contabo` |
| `docs.svc.plus.caddy` | `docs.svc.plus` | `127.0.0.1:18083` | Docker | `docs-us-xhttp-c75387a` |
| `ebook.svc.plus.caddy` | `ebook.svc.plus` | *(static directory)* | N/A | `/opt/modern-it-history/current` |
| `gitea.svc.plus.caddy` | `gitea.svc.plus` | `localhost:3001` | Systemd | `gitea.service` |
| `hermes.svc.plus.caddy` | `hermes.svc.plus` | `127.0.0.1:18180` | Systemd | `acp-hermes.service` |
| `iam.svc.plus.caddy` | `iam.svc.plus` | `19080` / `19081` | Docker | `zitadel-zitadel-1` |
| `install.svc.plus.caddy` | `install.svc.plus` | *(302 redirect)* | N/A | Githubusercontent Setup Scripts |
| `jp-xhttp.svc.plus.caddy` | `jp-xhttp.svc.plus` | `unix//dev/shm/...` | Systemd | Node Xray/v2ray proxy process |
| `litellm.svc.plus.caddy` | `litellm.svc.plus` | `127.0.0.1:4000` | Systemd | `litellm-proxy.service` |
| `observability.caddy` | `observability.svc.plus` | Multi-port routing | Hybrid | Grafana / VictoriaMetrics / ... |
| `openclaw.svc.plus.caddy` | `openclaw.svc.plus` | `127.0.0.1:18789` | Systemd | `openclaw.service` |
| `postgresql-17...caddy` | `postgresql-17...plus` | TLS Tunnel auth | Docker | `stunnel-client` / `stunnel-server` |
| `rag-server.svc.plus.caddy` | `rag-server.svc.plus` | `127.0.0.1:18084` | Docker | `rag-server-us-xhttp-8ca3e271` |
| `vault.svc.plus.caddy` | `vault.svc.plus` | `127.0.0.1:8200` | Docker | `vault` |
| `xworkmate-bridge.caddy` | `xworkmate-bridge.svc.plus` | `127.0.0.1:8787` | Systemd | `xworkmate-bridge.service` |

---

## 2. Core Infrastructure Paths (Physical Directories and Compose)

For the core services referenced by Caddy above, their underlying orchestration directories or execution paths are mapped below for backup, debugging, and migration:

### 1. Static and Standalone Hosted Services
- **Ebook Aggregator** (`ebook.svc.plus`)
  - Static asset mount: `/opt/modern-it-history/current`

### 2. Containerized Services (Docker Compose)
- **IAM Authentication Center (Zitadel)** (`iam.svc.plus`)
  - Compose directory: `/opt/zitadel`
  - Associated containers: `zitadel-zitadel-1`, `login-external-tls`
- **Vault Credentials Management** (`vault.svc.plus`)
  - Compose directory: `/opt/vault`
  - Associated container: `vault`
- **APISIX Gateway** (`apigateway.svc.plus`)
  - Compose directory: `/opt/svc-ai-gateway`
  - Associated container: `svc-ai-gateway`
- **RAG Inference Service** (`rag-server.svc.plus`)
  - Compose directory: `/opt/cloud-neutral/rag-server/rag-server-us-xhttp-8ca3e271`
  - Associated container: `rag-server-us-xhttp-8ca3e271`
- **Docs Rendering Center** (`docs.svc.plus`)
  - Compose directory: `/opt/cloud-neutral/docs/docs-us-xhttp-c75387a`
  - Associated container: `docs-us-xhttp-c75387a`

### 3. Native Host Services (Systemd Services)
- **Gitea Code Hosting** (`gitea.svc.plus`, `code.svc.plus`)
  - Process unit: `gitea.service`
  - Working directory: `/var/lib/gitea/`
- **LiteLLM Routing Gateway** (`litellm.svc.plus`, `api.svc.plus`)
  - Process unit: `litellm-proxy.service`
  - Working directory: `/home/ubuntu`
- **XWorkmate Bridge** (`xworkmate-bridge.svc.plus`)
  - Process unit: `xworkmate-bridge.service`
  - Working directory: `/opt/cloud-neutral/xworkmate-bridge`
- **Hermes Message Bus** (`hermes.svc.plus`)
  - Process unit: `acp-hermes.service`

---

> [!NOTE]
> Following the principles in `saas_legacy_backup_guide.md`, extract all related host configuration files and orchestration directories above into Vault or a secure repository during migration to avoid plaintext exposure.
