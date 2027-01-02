---
title: 'Web SaaS Services & Ingress Domain (Domain: web-saas)'
description: This domain covers external user-facing web consoles, static distribution, billing systems, and traffic-acceleration proxy entry points
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Web SaaS Services & Ingress Domain (Domain: web-saas)

This domain covers external user-facing web consoles, static distribution, billing systems, and traffic-acceleration proxy entry points.

## 1. Asset and Component Inventory

This domain mainly consists of stateless frontend services, distribution platforms, and proxy tunnel nodes:

### Web Services & Console (Core Entry Points)
- **Console**: `console.svc.plus` (127.0.0.1:3000) - Web Site Home Page Control Panel
  - **Sub-route `/billing`**: Includes Billing ledger records, Payment Amount, and related services
  - **Sub-route `/ebook`**: Includes static distribution for online docs and open-source solutions (`/opt/modern-it-history/current`)
- **Accounts**: `accounts.svc.plus` - Unified account service
- **Install Scripts**: `install.svc.plus` (302 Redir -> Github) - Short link distribution for curl-based one-click installation scripts

### Core Database Layer (Database)
- **PostgreSQL**: `postgresql-saas.onwalk.net` - Standalone stateful database service backing Web SaaS workloads

### Acceleration Pools (Proxy Nodes)
- **JP XHTTP / Xray**: `jp-xhttp.svc.plus` (over proxy tunnel `/dev/shm/xray.sock`)
- **TKY Proxy**: `tky-proxy.svc.plus` (over proxy tunnel `/dev/shm/xray.sock`)

## 2. Backup and Synchronization Strategy

### Proxy Tunnel and Certificate Configuration
- Export the underlying Xray routing rules and gateway certificates. Because most components in this domain are frontend entry points and stateless forwarding layers, the priority is smooth migration of underlying certificates (`acme.json` or Caddy/Nginx certificate files) and routing tables.
- If standalone databases related to Xstream or Billing are included, use `pg_dump` to back up billing and payment state.

### Static File Sync
For mounted static assets such as Ebook, run periodic incremental synchronization:
```bash
rsync -avz --delete /opt/modern-it-history/current/ backup-server:/opt/modern-it-history/current/
```

## 3. Recovery and Cutover Flow
1. **Static Data Restore**: Synchronize and restore frontend assets and mounted static volumes.
2. **Proxy Environment Restore**: Configure required network sockets on the target server (such as `/dev/shm/xray.sock`).
3. **Frontend/Gateway Restart**: Before switching DNS, ensure the corresponding web services, Console, and reverse proxy gateway load cleanly. After DNS points to the new host, Caddy will automatically re-run the HTTP challenge to obtain certificates or load the migrated certificates.

## 4. CI Deployment Prerequisites (`deploy_web_saas` job / Vault Secrets)

In `.github/workflows/selfhost-orchestrator.yml`, the `deploy_web_saas` job triggered by
`target_domains=web-saas` (or `all`) deploys these 5 services—`postgresql.svc.plus`,
`stunnel-client`, `accounts.svc.plus`, `billing-service`, and `console.svc.plus`—onto
the same provisioned host.

Secrets come from two paths. **Web-saas-specific** secrets live at `kv/data/WEB_SAAS`
(manually maintained; workflows have read-only access):

| Key (`kv/data/WEB_SAAS`) | Description |
|---|---|
| `POSTGRES_ROOT_PASSWORD` | Root (`postgres`) password for the Postgres container, written on initial `initdb`. To rotate it, update the password inside the container first, then update this key to match; otherwise the next rerun will mismatch. |
| `ACCOUNT_DB_PASSWORD` | Password for the `account_user` role in the `account` database, used by `create_databases_and_users.yml` during provisioning and by `accounts.svc.plus` to connect. |
| `BILLING_DATABASE_URL` | Full Postgres connection string for `billing-service` (`postgres://user:pass@stunnel-client:15432/db?sslmode=disable`); may reuse `account_user`/`account` or use a dedicated role. |
| `INTERNAL_SERVICE_TOKEN` | Internal service-to-service authentication token for `billing-service`. |
| `EXPORTER_BASE_URL` | Single-source compatibility endpoint for `billing-service`; defaults to `http://127.0.0.1:8080`. |
| `EXPORTER_SOURCES_JSON` | Primary source list for `billing-service`. Currently configured with the single source `xhttp-local` for web-saas, expandable to multiple sources later. |

**Shared service** secrets live at `kv/data/CICD` (shared across all three environments, read-only):

| Key (`kv/data/CICD`) | Description |
|---|---|
| `GHCR_USERNAME` | GHCR username used to pull private `ghcr.io/x-evor/*` and `ghcr.io/ai-workspace-services/*` images. |
| `GHCR_TOKEN` | Corresponding GHCR token. Mapped to the `GHCR_PASSWORD` environment variable inside the workflow (the name consumed by the scripts). |
| `ROOT_BOOTSTRAP_PASSWORD` | System admin password for `accounts`, used only for initial bootstrap or resetting the root account. |

**Base credentials** are split per environment under `kv/data/CICD/<env>` (each role reads only its own):

| Key (`kv/data/CICD/{sit,uat,prod}`) | Description |
|---|---|
| `SSH_PRIVATE_DEPLOY_KEY_B64` | Deployment private key used by Ansible to connect to target hosts. |
| `VULTR_API_KEY` | Cloud account API key used during provisioning to create hosts. |
| `TF_STATE_*` | Access credentials for the Terraform state backend. |

Two workflow variables map to these paths: `VAULT_KV` (shared services) and `VAULT_KV_BASE`
(environment-scoped base credentials). See
[vault_authentication_and_policy_isolation.md §2](../../vault/vault_authentication_and_policy_isolation.md)
for the layering rationale and KV v2 path matching semantics.

> GHCR credentials previously lived in `kv/data/WEB_SAAS` and have now been consolidated into
> `kv/data/CICD`—image pulling is a shared capability across all domains with no reason to split
> per environment. By contrast, SSH private keys and cloud API keys grant host login and
> infrastructure control (actual privilege escalation vectors), so they remain isolated per environment.
>
> `ROOT_BOOTSTRAP_PASSWORD` is also a shared bootstrap credential and is stored centrally in
> `kv/data/CICD`, never inside `WEB_SAAS` or any service-specific path.

All of these keys must be pre-populated with real values in Vault manually. If any web-saas-specific
key is missing, the `Validate environment-scoped web-saas secrets` step fails red **before** any
deployment action runs (`vault-action` sets `ignoreNotFound`, so a misspelled key silently resolves
to an empty string—making this validation mandatory).

### Required Vault Policy (Confirmed Blocker in [run #28732574921](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/28732574921/job/85200873591))

The `Load Vault secrets` step returned `403 Forbidden` in live testing (failing the entire job
at secret loading before any subsequent deployment step runs).

**Root cause**: When the `github-actions-platform-ops-toolkit` JWT role was initialized
(see [walkthrough.md §4](../../ZH/BackUP/Site-Migration/walkthrough.md)), it **did not have its
own policy and borrowed `token_policies: ["github-actions-xworkspace-console"]`**. That policy
(defined in the `xworkspace-console` repo at `docs/operations/vault-github-actions.md`) only covers
`kv/data/CICD` and `kv/data/openclaw`, so reading the newly added `kv/data/WEB_SAAS` inevitably
returns 403.

**Fix (recommended: create a dedicated policy for this repo instead of reusing `xworkspace-console`'s)**—
run on `vault.svc.plus` with an admin token:

```bash
export VAULT_ADDR=https://vault.svc.plus
export VAULT_TOKEN="hvs.xxxxxxxxx"   # 管理员 Token

# 1. 独立 policy：CICD 共享键(SSH/TF/Vultr) + web-saas 专属键
vault policy write github-actions-platform-ops-toolkit - <<'EOF'
path "kv/data/CICD" {
  capabilities = ["read"]
}
path "kv/metadata/CICD" {
  capabilities = ["read", "list"]
}
path "kv/data/WEB_SAAS" {
  capabilities = ["read"]
}
path "kv/metadata/WEB_SAAS" {
  capabilities = ["read", "list"]
}
EOF

# 2. 把 role 的 token_policies 从借用的 xworkspace-console 切换到独立 policy
#    (其余 bound_claims 参数与 walkthrough.md 首次初始化保持一致)
vault write auth/jwt/role/github-actions-platform-ops-toolkit - <<'EOF'
{
  "role_type": "jwt",
  "user_claim": "repository",
  "bound_audiences": ["vault"],
  "bound_claims_type": "glob",
  "bound_claims": {
    "repository": "ai-workspace-infra/platform-ops-toolkit",
    "sub": "repo:ai-workspace-infra/platform-ops-toolkit:*"
  },
  "token_policies": ["github-actions-platform-ops-toolkit"],
  "token_ttl": "20m",
  "token_max_ttl": "30m"
}
EOF
```

> An alternative is appending the `WEB_SAAS` path directly to the shared
> `github-actions-xworkspace-console` policy. That is a smaller diff, but it grants the
> `xworkspace-console` repo pipeline read access to web-saas database passwords, violating
> least privilege—not recommended.

After applying this change:

1. Open [kv/WEB_SAAS](https://vault.svc.plus/ui/vault/secrets/kv/list/WEB_SAAS/) and confirm all 6 keys contain real values.
2. Re-trigger the workflow directly; role/policy updates take effect immediately with no other action needed.

Until this is fixed, runs with `target_domains=web-saas` (or `all`) will fail with 403 during
`Load Vault secrets` and will not deploy any web-saas services.

---

## 5. `deploy_web_saas` Deployment Chain

Single-host deployment: all 5 services run on the same provisioned host. In this mode,
`postgres` exposes only port `5432` inside the container, `stunnel-server` exposes `15433`
externally, and `stunnel-client` provides the local proxy port `15432` on the application side;
cross-node access flows through `stunnel-client -> stunnel-server -> postgres`.
Therefore, the shared prerequisites that each service assumes "already exist" in production
must be provisioned first—none of them exist on a brand-new host.

### 5.1 Placement of the Four Prerequisites

| Prerequisite | Step | Description |
|---|---|---|
| **Docker engine installation** | Step 12 `Bootstrap Docker + Caddy + shared network + stunnel certs` | A fresh host has no Docker engine; all subsequent compose steps depend on it. |
| **`cn-toolkit-shared` Docker network** | Same as above (Step 12) | Every service role assumes this network already exists, yet **no playbook creates it**. Bootstrap probes it with `docker network inspect` and runs `docker network create` if missing, so **no separate network step is needed**. |
| **stunnel self-signed certificates** | Same as above (Step 12) | The `postgresql_service` role fails immediately if certificates are missing. Generated by `roles/host/stunnel-certs` into `/opt/cloud-neutral/stunnel-server/certs`. |
| **`account` database / `account_user` role** | Step 19 `Provision account database and role`<br>Step 21 `Initialize account schema when absent` | Must run **after Postgres is up**. A fresh instance has no tables, causing `accounts` to crash-loop with `relation users does not exist`. |

> Step 12 handles the first three items together (Docker / network / certificates), so you will
> not see separate "create network" or "generate certs" steps in the chain.

### 5.2 Complete Chain (Deployment Backbone Within 26 Steps)

```
Install Ansible
  → Build billing 二进制                    (runner 上 go build，不依赖外部产物)
  → Bootstrap (docker / cn-toolkit-shared 网络 / stunnel 证书)
  → 构建并灌入 postgres-extensions 镜像      (runner build → docker save | ssh docker load)
  → GHCR 登录                                (目标主机 docker login，后续私有镜像才拉得动)
  → Postgres
  → stunnel-client (仅跨节点模式需要)
  → 建 account 库 + 账号
  → 灌基线 schema
  → accounts → billing → console
  → Vault (co-located)
  → Monitoring (Vector / Node / Process)
```

Several non-obvious dependency reasons:

- **The `postgres-extensions` image must be built locally**. The `postgresql_service` role defaults
  to `postgresql_service_postgres_pull_image: false`, assuming `postgres-extensions:17` already
  exists locally on the target host. It is not a public image—it is a custom build from
  `postgresql.svc.plus` compiling `pgvector`, `pg_jieba`, and `pgmq`, never published to any
  registry. On a fresh host, `compose up` tries to pull `postgres-extensions` from Docker Hub
  and fails with 404/403.
- **Port semantics must stay fixed**. Current convention: `postgres` listens only on container
  port `5432`, `stunnel-server` binds `15433` externally, and `stunnel-client` binds `15432`
  internally. Both single-node and cross-node modes share the same semantic chain without mixing
  the database port and the TLS entry port.
- **GHCR login must happen before Postgres**. Private images such as `stunnel-server` and
  `accounts` live in GHCR; on a fresh host without login state, implicit pulls fail with
  unauthorized errors.
- **The schema is loaded only once when the `users` table does not exist**. `schema.sql` is a
  drop-and-recreate baseline and **must never be re-run against a database containing existing data**.

### 5.3 Why Per-Service Steps Instead of a Single Compose File

Commit `942e523 refactor(ci): compress platform-ops deployment steps` previously collapsed the
entire sequence above into a single monolithic compose step, directly causing
[run #29884606925](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/29884606925)
to **report ✓ success while deploying nothing at all**:

- That step set `working-directory: playbooks`, whereas the CMDB artifact was downloaded under
  `cmdb/` at the repo root, so `-i cmdb/inventory.ini` resolved to a nonexistent
  `playbooks/cmdb/inventory.ini`.
- **Ansible ad-hoc returns exit 0 when matching 0 hosts**, so `set -e` could not catch it; all 4
  tasks were silently skipped and the job stayed green.

Moreover, that monolithic compose file itself was broken: container names mismatched surrounding
scaffolding (`web-saas-postgres` vs. the `postgresql` expected by roles), and it bind-mounted 7
files absent from the synced directory, including `stunnel-server.conf` and `stunnel-client.conf`,
which do not exist anywhere in the repository.

The chain has therefore been restored to per-service steps. **Never collapse it back into a single
step**—each service has distinct prerequisites, image sources, and failure semantics. Merging them
obscures failure localization and reintroduces the "0 hosts matched = green" false-green path.

### 5.4 False-Green Guard

The Ansible target assertion from `setup-deployment-runner` runs at the start of the first
host-mutating step (Step 12 bootstrap), asserting that the target host resolves in inventory and
is reachable; matching 0 hosts **fails red immediately**. A single assertion protects the entire
sequence.

### 5.5 Switching Conventions for the Two Database Topologies

| Mode | Connection Path | Use Case | Required Components |
|---|---|---|---|
| Single-node direct | `compose -> postgres` | Local debugging, scripts, and backup verification on the same host | `postgres` only |
| Local proxy | `compose -> stunnel-client -> postgres` | Uniform local `15432` endpoint for applications | `postgres + stunnel-client` |
| Cross-node TLS | `compose -> stunnel-client -> stunnel-server -> postgres` | Remote host access, cross-host service connections | `postgres + stunnel-server + stunnel-client` |

Switching principles:

- `postgres` handles database storage only and no longer publishes ports directly on the host.
- `stunnel-server` owns the external TLS entry point, fixed on `15433`.
- `stunnel-client` owns the application-side local proxy, fixed on `15432`.
- Business containers continue targeting `stunnel-client` by default so switching to cross-node mode requires no app config changes.
- For pure single-node acceptance checks, containers on the same Docker network can connect directly to `postgres:5432`, bypassing `stunnel-client`.

Whenever adding a new host-mutating step that uses Ansible ad-hoc (instead of `ansible-playbook`),
verify that failures propagate—ad-hoc returns exit code 0 when matching 0 hosts.
