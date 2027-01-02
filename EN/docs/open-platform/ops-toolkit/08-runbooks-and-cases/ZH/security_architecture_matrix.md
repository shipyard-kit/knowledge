---
title: Full-Site Service Architecture and Security Baseline Matrix
description: Built on Vault production security baseline standards, detailing the end-to-end request paths (from Caddy ingress onward), deployment modes, and underlying dependencies of core microservices in each domain — strictly enforcing "same instance, separate database, separate user" least-privilege isolation for PostgreSQL
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - security
  - architecture
  - runbook
---

# Full-Site Service Architecture and Security Baseline Matrix

Built on Vault production security baseline standards, this document details the **end-to-end request paths (from Caddy ingress onward)**, **deployment modes**, and **underlying dependencies** of core microservices in each domain. For databases in particular, it strictly enforces the least-privilege isolation policy of "same instance, separate database, separate user".

## 1. AI Workspace Domain (Core AI Business)

### 1.1 LiteLLM (Unified LLM Router)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | `api.svc.plus`, `litellm.svc.plus` |
| **Local Listen Port** | `127.0.0.1:4000` |
| **Playbook Deployment Mode** | `vhosts` (native systemd daemon) |
| **IaC Resources Required** | DNS A records (`api`, `litellm`) |
| **Storage Dependencies** | Redis hot cache, local `litellm-config.yaml` |
| **Dedicated Database** | `litellm` |
| **Dedicated User** | `litellm_user` |
| **Connection String Reference** | `postgres://litellm_user:${LITELLM_PG_PASSWORD}@postgresql-ai-workspace.onwalk.net:15432/litellm?sslmode=disable` |

### 1.2 OpenClaw (Bot Proxy Backend)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | `openclaw.svc.plus` |
| **Local Listen Port** | `127.0.0.1:18789` |
| **Playbook Deployment Mode** | `vhosts` |
| **IaC Resources Required** | DNS A record (`openclaw`) |
| **Storage Dependencies** | `openclaw workdir` (model files and cache volume mounts) |
| **Dedicated Database** | *N/A* |
| **Dedicated User** | *N/A* |
| **Connection String Reference** | (no dedicated DB; connects to QMD/RAG services over API) |

### 1.3 RAG / QMD (Retrieval-Augmented Generation Engine)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | Internal API calls |
| **Local Listen Port** | Dynamically assigned |
| **Playbook Deployment Mode** | `vhosts` / `docker` |
| **IaC Resources Required** | Internal service-mesh routing |
| **Storage Dependencies** | PostgreSQL (`pgvector` extension enabled), local document-chunk volume |
| **Dedicated Database** | `rag` |
| **Dedicated User** | `rag_user` |
| **Connection String Reference** | `postgres://rag_user:${RAG_PG_PASSWORD}@postgresql-ai-workspace.onwalk.net:15432/rag?sslmode=disable` |

### 1.4 Account (Unified Account Service)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | `accounts.svc.plus` |
| **Local Listen Port** | Internal RPC port |
| **Playbook Deployment Mode** | `vhosts` |
| **IaC Resources Required** | DNS A record (`accounts`) |
| **Storage Dependencies** | Stateless |
| **Dedicated Database** | `account` |
| **Dedicated User** | `account_user` |
| **Connection String Reference** | `postgres://account_user:${ACCOUNT_PG_PASSWORD}@postgresql-ai-workspace.onwalk.net:15432/account?sslmode=disable` |

### 1.5 PostgreSQL (AI Workspace Core Database)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | *Internal network only; no public HTTP exposure* |
| **Local Listen Port** | `127.0.0.1:15432` / internal network |
| **Playbook Deployment Mode** | `postgres-standalone` (shares host resources with primary services) |
| **IaC Resources Required** | DNS alias (`postgresql-ai-workspace.onwalk.net`), backups enabled |
| **Storage Dependencies** | `PGDATA` directory and automated daily cloud backups |
| **Dedicated Databases** | `account`, `litellm`, `openclaw`, `qmd`, `rag`, `notification`, `scheduler`, `audit`, `artifact` |
| **Dedicated Users** | `account_user`, `litellm_user`, `rag_user` |

---

## 2. Open Platform Infra Domain (Infrastructure Platform)

### 2.1 Vault (Unified Secrets & Configuration Center)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | `vault.svc.plus` |
| **Local Listen Port** | `127.0.0.1:8200` |
| **Playbook Deployment Mode** | `vhosts` (Standalone systemd) |
| **IaC Resources Required** | DNS A record (`vault`) |
| **Storage Dependencies** | PostgreSQL as the sole stateful dependency |
| **Dedicated Database** | `vault_storage` |
| **Dedicated User** | `vault_storage` |
| **Connection String Reference** | `postgres://vault_storage:${VAULT_PG_PASSWORD}@postgresql-platform.onwalk.net:15432/vault_storage?sslmode=disable` |

### 2.2 Zitadel (Global SSO / IAM)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | `iam.svc.plus` |
| **Local Listen Port** | Container internal mapping |
| **Playbook Deployment Mode** | `docker` |
| **IaC Resources Required** | DNS A record (`iam`) |
| **Storage Dependencies** | Mounted MachineKey master key (encrypts/decrypts user data) |
| **Dedicated Database** | `zitadel` |
| **Dedicated User** | `zitadel_user` |
| **Connection String Reference** | `postgres://zitadel_user:${ZITADEL_PG_PASSWORD}@postgresql-platform.onwalk.net:15432/zitadel?sslmode=disable` |

### 2.3 Gitea (Private Code Hosting)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | `gitea.svc.plus` |
| **Local Listen Port** | `127.0.0.1:3001` |
| **Playbook Deployment Mode** | `vhosts` |
| **IaC Resources Required** | DNS A record (`gitea`), dedicated large cloud disk |
| **Storage Dependencies** | `/var/lib/gitea/data` (bare Git repos and LFS attachments) |
| **Dedicated Database** | `gitea` |
| **Dedicated User** | `gitea_user` |
| **Connection String Reference** | `postgres://gitea_user:${GITEA_PG_PASSWORD}@postgresql-platform.onwalk.net:15432/gitea?sslmode=disable` |

### 2.4 PostgreSQL (Open Platform Infra Core Database)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | *Internal network only; no public HTTP exposure* |
| **Local Listen Port** | `127.0.0.1:15432` / internal network |
| **Playbook Deployment Mode** | `postgres-standalone` (shares host resources with primary services) |
| **IaC Resources Required** | DNS alias (`postgresql-platform.onwalk.net`), backups enabled |
| **Storage Dependencies** | `PGDATA` directory and automated daily cloud backups |
| **Dedicated Databases** | `vault_storage`, `zitadel`, `gitea` |
| **Dedicated Users** | `vault_storage`, `zitadel_user`, `gitea_user` |

---

## 3. Web SaaS Domain

### 3.1 Console (Main Console Frontend & Unified Router)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | `console.svc.plus` |
| **Local Listen Port** | `127.0.0.1:3000` |
| **Mounted Sub-routes** | `/billing` (billing & payment ledger), `/ebook` (online docs / open-source solutions static assets) |
| **Playbook Deployment Mode** | `vhosts` (Node.js / Next.js) |
| **IaC Resources Required** | DNS A record (`console`) |
| **Storage Dependencies** | CDN static assets, `/opt/modern-it-history/current` (`ebook` mount) |
| **Dedicated Database** | *N/A* |
| **Dedicated User** | *N/A* |
| **Connection String Reference** | (no direct DB access; talks to backends `Accounts` and `xworkmate-bridge`) |

### 3.2 Billing & Payment (Billing Ledger Backend)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | Internal calls and frontend routing via `console.svc.plus/billing` |
| **Local Listen Port** | Internal dynamically mapped port |
| **Playbook Deployment Mode** | `docker` / `vhosts` |
| **IaC Resources Required** | (reuses unified `console` ingress) |
| **Storage Dependencies** | Payment webhook ingestion queue |
| **Dedicated Database** | `billing` |
| **Dedicated User** | `billing_user` |
| **Connection String Reference** | `postgres://billing_user:${BILLING_PG_PASSWORD}@postgresql-saas.onwalk.net:15432/billing?sslmode=disable` |

### 3.3 Install (Install Script Distribution Service)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | `install.svc.plus` |
| **Local Listen Port** | Internal Caddy 302 redirect rule |
| **Playbook Deployment Mode** | `vhosts` (Caddyfile Rewrite) |
| **IaC Resources Required** | DNS A record (`install`) |
| **Dedicated Database** | *N/A* |
| **Dedicated User** | *N/A* |

### 3.4 PostgreSQL (Web SaaS Core Database)
| Attribute | Details |
| :--- | :--- |
| **Caddy Public Ingress** | *Private internal network or dedicated admin channel only; no public HTTP exposure* |
| **Local Listen Port** | `127.0.0.1:15432` / internal network |
| **Playbook Deployment Mode** | `postgres-standalone` (shares host resources with primary services) |
| **IaC Resources Required** | DNS alias (`postgresql-saas.onwalk.net`), backups enabled |
| **Storage Dependencies** | `PGDATA` directory and automated daily cloud backups |
| **Dedicated Database** | *N/A (underlying host)* |
| **Dedicated User** | `billing_user` |
