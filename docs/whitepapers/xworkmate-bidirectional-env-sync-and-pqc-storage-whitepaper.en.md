---
title: 'XWorkmate Bidirectional Environment Sync, Cross-Platform Ansible Pull Reconciliation & Four-Tier PQC Storage Architecture Whitepaper'
description: 'Defines bidirectional CLI/Skills/Workspace metadata awareness between Cloud-Web and local XWorkmate.app (macOS / Windows / Linux), declarative Ansible Pull and PowerShell reconciliation, the dedicated PostgreSQL xworkmate_meta schema, zero-disk Vault KV v2 secrets, per-account storage quotas, and XWMBE2 hybrid post-quantum encrypted archiving.'
entity: open-platform
doc_type: whitepaper
lang: en
slug: xworkmate-bidirectional-env-sync-and-pqc-storage-whitepaper
status: published
updated: 2026-12-29
date: 2026-12-29
category: reference
tags:
  - xworkmate
  - cloud-web
  - env-sync
  - ansible-pull
  - gitops
  - vault
  - postgresql
  - juicefs
  - post-quantum
  - ml-kem
  - ml-dsa
  - openfeature
---

# XWorkmate Bidirectional Environment Sync, Cross-Platform Ansible Pull Reconciliation & Four-Tier PQC Storage Architecture Whitepaper

> **Core Principles**: Queryable metadata, auditable declarations, zero-disk plaintext secrets, quota-enforced post-quantum encrypted archives, and fully pluginized capabilities that can be independently toggled and rolled back. This whitepaper specifies the contract, trust boundaries, and phased delivery roadmap linking **Cloud-Web** and local **XWorkmate.app** across macOS, Windows, and Linux.

See related baselines: [Vendor-Neutral SDK Boundary, Unified Observability & Feature Flag Whitepaper](vendor-neutral-sdk-boundary-and-observability-whitepaper.zh.md), [Unified OpenFeature (OFREP v1) Feature Flag Gateway Whitepaper](openfeature-ofrep-feature-flag-gateway-whitepaper.zh.md), and [Multi-Cloud IAM, Vault & Shared CMDB Security Whitepaper](multi-cloud-iam-vault-cmdb-security-whitepaper.zh.md).

---

## 1. Core Objectives & Four-Tier Data Boundary

Both runtimes (local desktop app and Cloud-Web) operate as thin, pluginized hosts that **must never connect directly to PostgreSQL, embed object-storage root keys, or hold a Vault root token**. All state mutations flow through the unified `xworkmate-bridge` gateway (`/acp/rpc`) with strict per-account isolation keyed by `(tenant_id, account_id)`.

```mermaid
flowchart TB
    subgraph Clients["Dual Runtimes (Pluginized, Zero DB / R2 / Vault Root Keys)"]
        Local["Local XWorkmate.app\n(macOS / Windows / Linux)\n@ai-workspace-lab/dsh-env-sync"]
        Cloud["Cloud-Web\n(xworkmate-cloud.svc.plus)\n@ai-workspace-lab/dsh-env-sync"]
    end

    subgraph Gateway["Unified Gateway (/acp/rpc, Per-Account Isolation)"]
        Bridge["xworkmate-bridge\nAuth (accounts.svc.plus) · Quota Guard · Audit · OpenFeature"]
    end

    subgraph FourTiers["Four-Tier Authoritative Storage Boundaries"]
        DB[("Tier 1: PostgreSQL\nDedicated schema: xworkmate_meta\nEnv Metadata · Skills/Workspace Index\nPersonal desired-env · Core Memory · Quota Ledger")]
        GitOps[("Tier 2: GitOps Repo (Plaintext Non-Secret)\nPublic Tool Catalog · Per-OS Ansible Roles")]
        Vault[("Tier 3: HashiCorp Vault KV v2\nkv/&lt;env&gt;/users/&lt;tenant&gt;/&lt;account&gt;/*\nCLI/MCP Secrets · PQC KEK")]
        Storage[("Tier 4: JuiceFS + R2/S3/Cloud Drive\n/tenants/&lt;tenant&gt;/&lt;account&gt;/*\nQuota Guard · XWMBE2 Hybrid PQC Archive")]
    end

    subgraph Reconcile["Per-OS Local Reconcilers (User Approval + Dry-Run)"]
        Mac["macOS\nansible-pull + Homebrew / mise"]
        Lin["Linux / Cloud-Web\nUser-scoped env/mise (zero sudo)"]
        Win["Windows\nNative PowerShell (winget/scoop) + Optional WSL2 ansible-pull"]
    end

    Local <-->|"HTTPS /acp/rpc"| Bridge
    Cloud <-->|"Loopback /acp/rpc"| Bridge
    Bridge <--> DB
    Bridge <-->|"Read versioned catalog"| GitOps
    Bridge <-->|"Short-lived scoped token"| Vault
    Bridge <-->|"Quota check + PQC envelope"| Storage

    GitOps -->|"Read-only Catalog & Roles"| Mac
    GitOps -->|"Read-only Catalog & Roles"| Lin
    GitOps -->|"Read-only Catalog & Manifest"| Win
    DB -.->|"Render read-only vars"| Mac
    DB -.->|"Render read-only vars"| Lin
    DB -.->|"Render read-only vars"| Win
    Vault -.->|"On-demand runtime get (no_log)"| Mac
    Vault -.->|"On-demand runtime get (no_log)"| Lin
    Vault -.->|"On-demand runtime get (no_log)"| Win
```

### Four-Tier Ownership & Security Red Lines

| Tier | Backing Store | Stored Data | Strictly Forbidden |
| --- | --- | --- | --- |
| **Tier 1: Metadata, Personal Desired State & Core Memory** | PostgreSQL dedicated schema `xworkmate_meta` (accessed exclusively via `xworkmate-bridge`, three-role separation, isolated by `(tenant_id, account_id)`) | CLI/tool name & version snapshots, Skills metadata, workspace metadata (logical name, sanitized Git remote, toolchain fingerprints), personal `desired-env.yaml` state, long-term core memory, storage quota ledger | Direct desktop DB access; plaintext secrets, tokens, `.env` contents, or source code bodies |
| **Tier 2: Public Plaintext Declarations** | GitOps repositories (`playbooks/` + `gitops/`) | Cross-OS public `tool-catalog.yaml` mapping table and idempotent per-OS Ansible Roles; users may optionally export their personal `desired-env.yaml` to their **own** GitOps repository (Gitea / GitHub) | Plaintext passwords/tokens; hardcoded production IPs/hostnames; unpinned dynamic `daily-build` download URLs |
| **Tier 3: Secrets** | HashiCorp Vault KV v2 | Personal/workspace API keys, CLI tokens, MCP credentials, custom external backup target credentials, wrapped PQC decryption private key material (`pqc-kek`) | Plaintext on disk; cross-environment sharing (`kv/shared`); writing secrets into logs, snapshots, Git, or cloud drives |
| **Tier 4: Artifacts & Encrypted Archives** | JuiceFS (hot sync) + R2 / S3 / custom object store / cloud drive (cold archive) | Incremental workspace files, profile snapshots, daily session and memory archive bundles under `/tenants/<tenantId>/<accountId>/...` with quota enforcement and **`XWMBE2` hybrid PQC encryption** | Unencrypted archive uploads; bypassing per-account prefixes; storing object-storage root AK/SK on desktop clients |

---

## 2. Bidirectional Environment Awareness Model (Zero-Secret, Minimal Telemetry)

### 2.1 Collection Scope & Redaction Rules

1. **Developer Tools / CLI Inventory (`name` + `version` + `manager` only)**
   - Probed strictly from a controlled allowlist (extensible by the user), e.g.: `git`, `node`, `pnpm`, `python3`, `uv`, `go`, `rustc`, `cargo`, `flutter`, `dart`, `docker`, `kubectl`, `helm`, `terraform`, `packer`, `ansible`, `gh`, `gcloud`, `aws`, `vault`, `jq`, `ripgrep`, `fd`.
   - **Reports only** `{ id, name, version, sourceManager, detectedAt }`.
   - **Never reports** environment variable values, full private `$PATH` entries, shell history, or raw config files.
2. **Skills Inventory**
   - Scans well-known locations (e.g., `~/.agents/skills/*/SKILL.md`, workspace `.agents/skills/`, installed DSH plugin skills).
   - Extracts only `{ name, versionOrCommit, sourceKind, repoOrRegistry, contentSha256, scope }`.
3. **Project Directories & Workspace Metadata**
   - **User-driven access only**: indexes strictly the directories explicitly registered by the user; background disk crawling is forbidden.
   - Emits `{ workspaceId, logicalName, platform, arch, gitRemoteSanitized, defaultBranch, detectedToolchains, activePlugins, activeMcpServers }`.
   - **Path normalization**: local absolute paths (e.g., `/Users/<user>/...`) are normalized to logical roots (`~/workspaces/<repo>`) and mapped to the target host's `workspaceRoot` during reconciliation so local usernames are never leaked.
   - **Git remote sanitization**: strips embedded `user:token@` credentials from remote URLs.
4. **Secret Reference Presence (key names only, never values)**
   - Reports only `{ logicalKey, vaultRef, configured }` (e.g., `vault://kv/prod/users/<tenant>/<account>/cli#GEMINI_API_KEY`) so peer environments can identify missing keys and their authoritative Vault paths.

### 2.2 Standardized Metadata Schema (`EnvInventoryV1`)

```yaml
schemaVersion: 1
deviceId: "dev_macos_arm64_01a2"
edition: "desktop"            # desktop | cloud-web
platform: "darwin"            # darwin | linux | windows
arch: "arm64"                 # arm64 | x64
osVersion: "macOS 15.x"
reportedAt: "2026-12-29T04:45:00Z"
tools:
  - id: "node"
    version: "24.20.0"
    manager: "mise"
  - id: "go"
    version: "1.24.2"
    manager: "brew"
  - id: "packer"
    version: "1.16.3"
    manager: "brew"
skills:
  - name: "config-as-code-spec"
    source: "git:shipyard-products/xworkspace-core-skills"
    ref: "fd0f7d0e"
    sha256: "e3b0c442..."
workspaces:
  - workspaceId: "ws_xworkmate_app"
    logicalName: "xworkmate-app"
    gitRemote: "https://github.com/shipyard-products/xworkmate-app.git"
    toolchains: ["flutter", "node", "go"]
    plugins:
      - "@ai-workspace-lab/dsh-cloud-handoff"
      - "@ai-workspace-lab/dsh-xworkmate-account"
secretRefs:
  - key: "GH_TOKEN"
    vaultPath: "kv/prod/users/<tenant>/<account>/cli"
    configured: true
```

---

## 3. Cross-OS Declarative Reconciliation & Ansible Local Pull

### 3.1 Platform-Agnostic Desired State + Per-OS Catalog

Reconciliation never runs ad-hoc shell strings. It consumes three deterministic artifacts:

1. **`tool-catalog.yaml` (public GitOps mapping catalog)**: maps logical tool IDs to package managers and pinned binary verification rules across all three OS families:

```yaml
tools:
  ripgrep:
    darwin:  { manager: homebrew, pkg: ripgrep }
    linux:   { manager: mise, tool: "ripgrep@{{ version }}" }
    windows: { manager: winget, id: BurntSushi.ripgrep.MSVC, scoop: ripgrep }
  packer:
    darwin:  { manager: homebrew, tap: hashicorp/tap, pkg: hashicorp/tap/packer }
    linux:   { manager: binary_pinned, url: "https://releases.hashicorp.com/packer/{{ version }}/packer_{{ version }}_linux_{{ arch }}.zip", sha256: "<pinned-sha256>" }
    windows: { manager: scoop, bucket: main, pkg: packer }
  node:
    darwin:  { manager: mise, tool: "node@{{ version }}" }
    linux:   { manager: mise, tool: "node@{{ version }}" }
    windows: { manager: mise, tool: "node@{{ version }}" }
```

2. **Personal `desired-env.yaml` (authoritative in PostgreSQL `xworkmate_meta`)**: captures the reconciled union of approved tools (`exact | minor | latest-stable`), Skills refs, enabled DSH plugins, and `vault://` secret references. The gateway dynamically renders it as read-only extra-vars for local pull runs, and users may **optionally export** it to their own personal GitOps repository. This preserves GitOps immutability for shared roles while avoiding write contention and privacy leakage in a shared repository.
3. **Per-OS Ansible Roles / Reconcilers**:

| Target Platform | Reconciliation Engine | Package Backends | Idempotency & Security Constraints |
| --- | --- | --- | --- |
| **macOS** | `ansible-pull -U <gitops-repo> -C <pinned-ref> local-darwin.yml --tags install,configure,validate` | Homebrew (`community.general.homebrew`), `mise`, `pnpm`, `uv` | Always previews with `--check --diff` first; forbids destructive changes requiring unconfirmed `sudo` |
| **Linux / Cloud-Web (multi-tenant shared host)** | `ansible-pull -U <gitops-repo> -C <pinned-ref> local-linux.yml` (**strictly confined** to `/mnt/xworkmate/tenants/<tenantId>/<accountId>/env/mise` + session `PATH` injection) | `mise` (user-scoped, zero root), SHA256-pinned binaries | **Zero `sudo` and no system-level `apt install` for Cloud-Web users**; keeps tenants isolated without mutating global host packages; strict version pinning |
| **Windows** | **Dual-track**: (1) native `xworkmate-env-reconcile.ps1` consuming the exact same `desired-env.yaml` + `tool-catalog.yaml` (`winget` / `scoop` / `mise`); (2) optional WSL2 `ansible-pull` | `winget`, `scoop` (reuses `ai-workspace-lab/scoop-bucket`), `mise` | Avoids requiring WSL2 since Ansible's control node does not run natively on Windows |

### 3.2 Closed-Loop Reconciliation Flow

```mermaid
sequenceDiagram
    participant Local as "Local XWorkmate.app (macOS)"
    participant Bridge as "xworkmate-bridge (/acp/rpc)"
    participant DB as "PostgreSQL (xworkmate_meta)"
    participant Vault as "Vault KV v2"
    participant Cloud as "Cloud-Web (Linux, zero sudo)"

    Local->>Local: "User-approved scan of CLI (name+ver) / Skills / Workspaces"
    Local->>Bridge: "xworkmate.env.snapshot.push (zero secrets)"
    Bridge->>DB: "Persist (tenant_id, account_id, device_id) snapshot"

    Cloud->>Bridge: "xworkmate.env.diff.get (compare local vs cloud-web)"
    Bridge->>DB: "Compute bidirectional diff (missing on cloud / local)"
    Bridge-->>Cloud: "Return diff + recommended Dry-Run plan"

    Note over Cloud: "User selects tools / Skills / plugins and confirms"
    Cloud->>Bridge: "xworkmate.env.desired.upsert (save personal desired-env)"
    Cloud->>Cloud: "Run --check -> apply under tenants/<tenant>/<account>/env/mise"
    Cloud->>Vault: "Short-lived scoped token reads secretRefs (in-memory, no_log)"
    Cloud->>Bridge: "Re-scan & push xworkmate.env.snapshot.push (verified loop)"
```

---

## 4. Vault Zero-Disk Secrets, Per-Account Storage Quotas & `XWMBE2` Hybrid PQC Archiving

### 4.1 Vault KV v2 Path Contract & Zero-Disk Access

Following the environment-first Vault KV v2 layout, secrets are strictly scoped by environment, tenant, and account:

```text
kv/<env>/users/<tenantId>/<accountId>/cli        # User CLI credentials (e.g. GH_TOKEN, GEMINI_API_KEY)
kv/<env>/users/<tenantId>/<accountId>/mcp        # MCP Server credentials
kv/<env>/users/<tenantId>/<accountId>/backup     # External S3 / WebDAV custom backup credentials
kv/<env>/users/<tenantId>/<accountId>/pqc-kek    # Wrapped PQC archive decryption key material (KEK)
```

- **Auth boundary**: neither Desktop nor Cloud-Web holds a long-lived Vault root token. Short-lived JWT/OIDC assertions issued via `accounts.svc.plus` are exchanged by `xworkmate-bridge` (or a Vault JWT Auth Role templated on `tenant_id` and `account_id` claims) for **15-minute scoped tokens restricted to `kv/<env>/users/{{identity...}}/*`**.
- **Isolation enforcement**: cross-account access within the same tenant must return `HTTP 403`; `uat` and `prod` paths are strictly isolated.
- **Runtime injection**: Ansible and CLI invocations inject values dynamically via `vault kv get` (`no_log: true`) into process memory and discard them on exit—no persistent `.env` files are written.

### 4.2 Per-Account Storage Quotas (JuiceFS + Object Storage)

Building on `/mnt/xworkmate/tenants/<tenantId>/<accountId>/...` path isolation, `xworkmate-bridge` enforces a **Quota Guard Middleware**:

- **PostgreSQL ledger tables (in `xworkmate_meta`)**:
  - `xworkmate_meta.account_storage_quotas`: caps hot storage (JuiceFS), cold archive storage (object store), max single-object size, daily ingress bandwidth, and snapshot retention count.
  - `xworkmate_meta.account_storage_usage`: tracks live usage with periodic reconciliation jobs.
- **Tiered defaults** (adjustable dynamically via OpenFeature / subscription plan):
  - `free`: 1 GB hot / 5 GB archive / 7-day retention
  - `pro`: 10 GB hot / 100 GB archive / 90-day retention
  - `team`: custom quotas + optional BYOS (own S3 / R2 / cloud drive)
- **Fail-safe rejection**: `workspace.file.put` and `backup.archive.put` validate quota before writing; exceeding limits returns structured RPC error `-32010 quota_exceeded` with current usage, cap, and prunable snapshots without corrupting existing data.

### 4.3 Hybrid Post-Quantum Encrypted Archiving (`XWMBE2` Envelope)

Extending the existing `XWMBE1` format (`HKDF-SHA256 + AES-256-GCM`) in `dsh-daily-backup`, **`XWMBE2`** provides defense-in-depth against both classical and quantum adversaries:

| Cryptographic Component | Selected Algorithm | Security Rationale |
| --- | --- | --- |
| **Hybrid KEM** | **`ML-KEM-1024` (NIST FIPS 203, Level 5) + `X25519`** | Mitigates Harvest-Now-Decrypt-Later threats while preserving classical security guarantees if either primitive weakens |
| **Key Derivation (KDF)** | **`HKDF-SHA-512`** (domain-separated with `salt`, `kem_ct`, `tenantId/accountId/archiveId`) | Retains 256-bit preimage/collision margin under Grover's algorithm |
| **Chunked AEAD** | **`AES-256-GCM`** (256-bit DEK, 4 MiB chunks, unique nonce + AAD bound to `chunkIndex` / `isFinal`) | Provides 128-bit post-quantum margin; streaming prevents OOM on large archives and blocks truncation/reordering |
| **Hybrid Signature** | **`ML-DSA-65` (NIST FIPS 204) + `Ed25519`** (signed over manifest + chunk Merkle root) | Detects silent tampering, chunk substitution, or rollback on object storage / cloud drives |
| **Key Custody & Recovery** | Public archive key cached in metadata for offline encryption; private decryption key wrapped in Vault `kv/<env>/users/<tenant>/<account>/pqc-kek`; optional **Argon2id recovery passphrase** dual-unseal (BYOK / zero-knowledge) | Compromising the object store or cloud drive alone reveals nothing; supports seamless `keyVersion` rotation |

**Cross-language interoperability & migration**: implemented behind a vendor-neutral crypto interface with no proprietary cloud KMS SDK dependencies. Go (`xworkmate-bridge`, Go 1.24+ native `crypto/mlkem`) and Node.js (`@noble/post-quantum` or OpenSSL 3.5+ native ML-KEM) share identical `XWMBE2` framing specs. Read-only `XWMBE1` decryption remains available during a bounded migration window so historical backups stay readable.

---

## 5. Plugin Boundaries & Reuse Matrix

Without modifying `@deepseek-ai/*` kernel packages or pulling vendor SDKs into core code, responsibilities stay strictly partitioned:

| Component | Form Factor | Responsibility & Reuse |
| --- | --- | --- |
| **`@ai-workspace-lab/dsh-env-sync`** (new) | Independent optional plugin (Desktop + Cloud-Web) | **Host**: allowlisted read-only CLI / Skills / Workspace scanner, redactor, diff engine, per-OS reconciler (Dry-Run + user confirmation), Vault key presence probe; **UI**: Local ⇄ Cloud-Web diff table, missing secret prompts, and quota dashboard |
| **`@ai-workspace-lab/dsh-xworkmate-account`** (reused) | Existing plugin | Single source of authentication and `/acp/rpc` transport |
| **`@ai-workspace-lab/dsh-cloud-handoff`** (enhanced) | Existing plugin | Optional environment compatibility preflight when handing off a session to Cloud-Web |
| **`dsh-daily-backup` & `dsh-profile-backup-rollback-and-cloud-sync`** (upgraded) | Existing plugins | Adopt `XWMBE2` hybrid PQC envelope and quota reporting while keeping JuiceFS + S3 / R2 / cloud drive targets |
| **`xworkmate-bridge`** (extended) | Go unified gateway | Adds `xworkmate.env.*` RPC methods (`snapshot.push`, `snapshot.list`, `diff.get`, `desired.get/upsert`, `reconcile.plan`, `quota.get`), Quota Guard Middleware, and Vault scoped-token brokerage |
| **`playbooks/roles/xworkmate_dev_env/`** (new) | Config-as-Code role | Hosts shared `tool-catalog.yaml` and idempotent per-OS tasks (`darwin.yml`, `linux.yml`, `windows_manifest.yml`) |

---

## 6. Frozen Architectural Decisions (ADR Record)

All three foundational decisions were formally approved on **2026-12-29** and govern Phases 1–4:

| ID | Topic | Approved Decision | Rationale |
| --- | --- | --- | --- |
| **ADR-01** | **PostgreSQL metadata placement** | Reuse the existing business PostgreSQL instance under a **dedicated `xworkmate_meta` schema** with three-role separation (least-privilege read/write app role and read-only audit role) | Decouples environment metadata from core account/billing tables while keeping operational overhead low and audit boundaries crisp |
| **ADR-02** | **Storage of user-level GitOps desired state** | Keep public `tool-catalog.yaml` and per-OS Ansible Roles in the GitOps repository; store personal `desired-env.yaml` **authoritatively in PostgreSQL (`xworkmate_meta`)**, with optional export to the user's personal GitOps repo | Preserves immutable GitOps auditing for shared roles while avoiding write conflicts and privacy exposure in a shared repository |
| **ADR-03** | **Cloud-Web tool reconciliation privilege boundary** | Strictly confine Cloud-Web tool installs to **user-scoped directory** `/mnt/xworkmate/tenants/<tenantId>/<accountId>/env/mise` + session `PATH` injection, with **zero `sudo` and no system-level `apt install`** | Enforces least privilege and three-role separation on the multi-tenant Linux host, preventing cross-user interference and privilege escalation |

---

## 7. Four-Phase Delivery Roadmap, Verification & Rollback Flags

| Phase | Scope & Deliverables | Acceptance Criteria (DoD) | Feature Flag & Rollback |
| --- | --- | --- | --- |
| **Phase 1: Bidirectional awareness & metadata store (read-only UI)** | (1) `xworkmate_meta` schema (`env_snapshots`, `env_desired_profiles`, `account_storage_quotas`, `account_storage_usage`); (2) `xworkmate-bridge` `xworkmate.env.snapshot.{push,list}` & `diff.get` (`<tenantId>/<accountId>` isolation); (3) `@ai-workspace-lab/dsh-env-sync` read-only scanner + zero-secret redaction tests; (4) Dual-end comparison table UI | macOS local and `xworkmate-cloud.svc.plus` display each other's CLI names/versions, Skills, and workspace metadata; tests confirm zero path/secret leaks and `403` on cross-account reads | `xworkmate_env_sync_enabled` (internal allowlist default; disabling unmounts routes & UI) |
| **Phase 2: GitOps Tool Catalog + per-OS `ansible-pull` reconciliation** | (1) `tool-catalog.yaml` and `roles/xworkmate_dev_env/` in `playbooks/` (macOS Brew/mise + Linux user-scoped `env/mise`); (2) Windows native PowerShell reconciler (`winget`/`scoop`/`mise`); (3) Dry-Run → confirm → apply → re-scan loop in `dsh-env-sync`; (4) `dsh-cloud-handoff` preflight hook | Align 3+ CLIs (`jq`, `ripgrep`, `go`) bidirectionally; second run reports `changed=0`; zero `sudo` on Cloud-Web; `ansible-playbook --syntax-check` and unit tests pass | `xworkmate_env_reconcile_enabled`; automatic LKG profile snapshot prior to every apply |
| **Phase 3: Vault KV per-account isolation & zero-disk injection** | (1) Vault policy template & JWT/OIDC exchange for `kv/<env>/users/<tenantId>/<accountId>/*`; (2) `vault://` logical references in `dsh-env-sync` / Ansible (`no_log: true`); (3) Automated cross-account / cross-env denial suite | Secret written from local host resolves via `vault kv get` in Cloud-Web runtime; zero plaintext secret hits across disk/logs/Git/DB scans; cross-account, cross-env, and unauthenticated requests all return `403` | `xworkmate_vault_user_kv_enabled`; rollback reverts to manual local Keychain mode |
| **Phase 4: Quota enforcement + `XWMBE2` hybrid PQC archiving** | (1) Quota Guard Middleware & usage reconciliation in `xworkmate-bridge`; (2) `XWMBE2` (`ML-KEM-1024 + X25519`, `HKDF-SHA-512`, chunked `AES-256-GCM`, `ML-DSA-65 + Ed25519`) cross-language Go/Node vectors; (3) `dsh-daily-backup` + Vault `pqc-kek` + optional Argon2id recovery passphrase | Go and Node interoperate on shared test vectors; over-quota writes fail cleanly with `-32010`; tampered chunks or cross-account replay fail signature checks; legacy `XWMBE1` archives remain readable | `xworkmate_pqc_archive_v2` & `xworkmate_storage_quota_enforce`; per-account rollback to `XWMBE1` |
