---
title: "Web SaaS Legacy Environment Resource Chain and Backup Guide"
description: "This document maps the legacy Web SaaS deployment chain running on the console.svc.plus node and specifies backup targets, image inventory, and Vault secret migration strategy for emergency migrations, node rebuilds, or disaster recovery."
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - architecture
  - runbook
---

# Web SaaS Legacy Environment Resource Chain and Backup Guide

This document maps the legacy Web SaaS deployment chain running on the `console.svc.plus` node and specifies backup targets, image inventory, and Vault secret migration strategy for emergency migrations, node rebuilds, or disaster recovery.

---

## 1. Deployment Chain and Core Asset Inventory

The Web SaaS workloads on this node serve traffic through a tightly coupled set of Docker containers and a Caddy gateway. All core configuration files are currently locked with the host-level immutable flag (`chattr +i`).

When performing system-level backups or migrations, the following physical directories must be included:

### 1. Traffic Gateway Layer (Caddy)
This layer handles SSL termination and reverse proxying for core domains such as `console.svc.plus` and `accounts.svc.plus`.
- **Backup path**: `/etc/caddy/conf.d/`
- **Key files**: `console-80c545a-jp-xhttp-contabo.svc.plus-console-svc-plus.caddy`, `accounts.svc.plus.caddy`

### 2. Container Orchestration and State (Docker Compose)
Configuration files and `.env` declarations for each microservice:
- **Console frontend**: `/opt/cloud-neutral/console/console-c894924-contabo`
- **Accounts service**: `/opt/cloud-neutral/accounts/managed/prod`
- **PostgreSQL database cluster**: `/opt/cloud-neutral/postgresql.svc.plus/deploy/docker`
- **Stunnel secure tunnel**: `/opt/cloud-neutral/stunnel-server`

### 3. Static Image Assets (Offline Backup)
To protect against specific pinned image tags disappearing from remote registries, export the following base images with `docker save`:
- Console: `ghcr.io/x-evor/console:081bedd637f0b1983f73bb5d00bf58a11c507e21`
- Accounts: `ghcr.io/x-evor/accounts:sha-7292fca3b8a0bcf18802a90070190a6515225a17`
- Database: `postgres-extensions:17`
- Tunnel: `ghcr.io/x-evor/stunnel-server:2330d36`

### 4. Business Data Snapshot (PostgreSQL)
Use a logical dump to capture the latest database state:
- **Execution method**: Run `pg_dumpall -U svcplus_vps > db_dump.sql` inside the container.
- Optional host bind-mount backup: the directory mapped to `PG_DATA_PATH`.

---

## 2. Sensitive Data Extraction and Vault Onboarding Strategy

The legacy environment stores credentials extensively in plaintext local `.env` files. To move toward modern cloud-native infrastructure, every high-risk variable extracted from `.env` must be onboarded into the private `vault.svc.plus` instance.

When writing migration scripts or deploying new environments, strictly follow the Vault key-value hierarchy below:

### 📁 `secret/saas/legacy/database`
Stores core database authentication credentials:
- `POSTGRES_USER`: `svcplus_vps`
- `POSTGRES_PASSWORD`: [Core database password]

### 📁 `secret/saas/legacy/internal_auth`
Stores internal service-to-service communication credentials:
- `INTERNAL_SERVICE_TOKEN`: [Inter-service verification token]
- `BRIDGE_AUTH_TOKEN`: [Bridge authentication token]
- `BRIDGE_REVIEW_AUTH_TOKEN`: [Bridge test/review token]

### 📁 `secret/saas/legacy/third_party`
Stores third-party cloud provider and SaaS API keys:
- `CLOUDFLARE_API_TOKEN`: [CF DNS management token]
- `SMTP_USERNAME`: [Sender email address] (e.g., `manbuzhe2009@qq.com`)
- `SMTP_PASSWORD`: [Email app password / authorization code]

### 📁 `secret/saas/legacy/infrastructure`
Stores infrastructure credentials for the node itself or cluster control plane:
- `VAULT_SERVER_ROOT_ACCESS_TOKEN`: [Vault super-admin root token]

---

> [!TIP]
> **Follow-Up Guidance**
> This guide outlines the resource skeleton that must be extracted, archived, cleaned up, and migrated into Vault.
> When your team runs disaster-recovery scripts, performs refactoring, or executes manual migrations, verify every item against the four categories above and immediately remove plaintext configuration files such as `.env` from the physical server after extracting sensitive settings.
