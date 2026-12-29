---
title: Unified Client Distribution and Package Repository Architecture Plan (Dual-Plane + Hub-and-Spoke)
description: Integrates the live direct-download dual mirrors (dl.svc.plus / cn-dl.svc.plus + console.svc.plus/download) with a unified package repository plane (repo.svc.plus / cn-repo.svc.plus), covering ai-workspace-lab/distribution Hub-and-Spoke orchestration, single GPG signing boundary, macOS Homebrew / Linux APT & YUM-DNF / Windows Scoop & WinGet / install.sh & install.ps1 install matrix, and configurable GitOps/Playbooks/IaC/Vault reuse.
slug: unified-package-repository-plan
lang: en
tags:
- client-distribution
- package-repository
- homebrew
- apt
- rpm
- scoop
- winget
- cloudflare-r2
- aliyun-oss
- vault
- gitops
- hub-and-spoke
entity: xconnect
doc_type: reference
status: published
---

# Unified Client Distribution and Package Repository Architecture Plan (Dual-Plane + Hub-and-Spoke)

> [!NOTE]
> **Baseline Status and Scope (2026-11-24)**:  
> 1. **Direct-download dual-mirror plane is live**: The dual mirrors for `xconnect` (`https://dl.svc.plus` Cloudflare R2 and `https://cn-dl.svc.plus` Aliyun HK OSS + CDN) plus `https://console.svc.plus/download?product=xconnect` are running in production (see [01-xconnect-download-page-and-dual-mirror-plan.md](01-xconnect-download-page-and-dual-mirror-plan.md) and [02-client-mirrors-tldr-runbook.md](02-client-mirrors-tldr-runbook.md)).  
> 2. **Scope of this doc**: Adds a **unified package repository plane (`repo.svc.plus` / `cn-repo.svc.plus`)** and a **Hub-and-Spoke release orchestration hub (`ai-workspace-lab/distribution`)** on top of the direct mirrors, bringing macOS (Homebrew), Debian/Ubuntu (APT), RHEL/Rocky/Fedora (YUM/DNF), Windows (Scoop / Phase 2 WinGet), and cross-platform one-liners (`install.sh` / `install.ps1`) into one declarative distribution stack for `xconnect`, `xworkmate`, and future CLIs.

---

## 1. Background and Integration Goals

Direct dual mirrors solved browser/console download splitting and first-install access from mainland China where GitHub is unreachable, but package-manager fragmentation and cross-product duplication remained:

1. **Missing package-manager channels**: Linux users manually downloaded `.deb`/`.rpm` instead of upgrading via `apt upgrade` / `dnf upgrade`; macOS and Windows developers expect `brew install`, `scoop install`, `winget install`, and `curl | sh` / `irm | iex`.
2. **Duplicated signing and indexes across products**: Separate APT/RPM repos, Homebrew Taps, and GPG keys inside `xconnect-app`, `xworkmate-app`, and CLI repos would spread private keys, overwrite `InRelease` / `repodata` concurrently, and fragment mirror config.
3. **CN/Global dual-line parity**: Not only binary downloads (`dl.svc.plus` / `cn-dl.svc.plus`), but repo indexes, static Git Tap/Bucket mirrors, and install scripts must all offer configurable Global (Cloudflare R2) and CN (Aliyun HK OSS + CDN) endpoints.

The architecture therefore evolves into **Dual-Plane Storage Isolation + Hub-and-Spoke Orchestration + Configurable Infrastructure Stack Reuse**.

---

## 2. Dual-Plane Architecture

The system strictly separates storage, caching, domains, and security boundaries into **Direct Binary Plane** and **Package Repository Plane**:

| Dimension | Plane A: Direct Binary Plane (Live) | Plane B: Package Repository Plane (New) |
| :--- | :--- | :--- |
| **Global endpoint (Cloudflare R2)** | `https://dl.svc.plus` (Bucket: `svc-plus-releases-global`) | `https://repo.svc.plus` (Bucket: `svc-plus-repos-global`, configurable) |
| **CN endpoint (Aliyun HK OSS + CDN)** | `https://cn-dl.svc.plus` (Bucket: `svc-plus-releases-cn-hk`) | `https://cn-repo.svc.plus` (Bucket: `svc-plus-repos-cn-hk`, configurable) |
| **Hosted contents** | - Immutable release artifacts: `/releases/<product>/<tag>/*` (`.dmg`, `.msi`, `.zip`, `.deb`, `.rpm`, `.AppImage`, `.apk`, `.ipa`, tarballs)<br>- Offline packages: `/offline-package/<product>/*`<br>- Version matrices: `<tag>/matrix.json`, `channels/*.json`, `release-matrix.json` | - Bootstrap scripts: `/install.sh`, `/install.ps1`<br>- Public keys: `/gpg.asc`, `/RPM-GPG-KEY-svc-plus`<br>- APT repo: `/apt/dists/*`, `/apt/pool/*`<br>- YUM/DNF repo: `/rpm/repodata/*`, `/rpm/packages/*`<br>- Static Git mirrors: `/homebrew/tap.git/*`, `/scoop/bucket.git/*` |
| **Mutability & cache TTL** | - `<tag>/*`: **immutable**, `Cache-Control: public, max-age=31536000, immutable`<br>- `release-matrix.json` / `channels/*.json`: short TTL `max-age=60, must-revalidate` + CDN purge | - Metadata/sigs/scripts/Git refs (`InRelease`, `Packages*`, `repomd.xml*`, `install.sh`, `install.ps1`, `tap.git/info/refs`): **short TTL** `Cache-Control: public, max-age=60, must-revalidate` + CDN purge<br>- Versioned packages (`/apt/pool/*/*.deb`, `/rpm/packages/*/*.rpm`): immutable `max-age=31536000, immutable` |
| **Integrity verification** | `SHA256SUMS.txt` + embedded SHA-256 and byte sizes in `matrix.json` | - APT: GPG-signed `InRelease`/`Release.gpg` + `Packages` SHA-256<br>- RPM: `rpmsign` package sigs + `repomd.xml.asc` repo sig<br>- Homebrew/Scoop/WinGet/scripts: embedded SHA-256 pointing at immutable Plane A artifacts |
| **Primary consumers** | `console.svc.plus/download`, in-app auto-updater, binary fetches by `brew` / `scoop` / `winget` / `install.sh` | `apt`, `dnf`/`yum`, `brew tap` (CN mirror), `scoop bucket` (CN mirror), terminal one-liners |

### 2.1 Dual-Plane Collaboration and Zero-Duplication Principle

```mermaid
flowchart TB
    subgraph Spokes["Product Spokes (build & direct release)"]
        XConnect["xconnect-app\n(live dl/cn-dl sync)"]
        XWorkmate["xworkmate-app"]
        CLIs["CLI Repos\n(future CLI tools)"]
    end

    subgraph Hub["Hub: ai-workspace-lab/distribution"]
        Catalog["catalog/products.yaml\n(product catalog & channel matrix)"]
        Lock["Concurrency Lock\n(cross-product serial publish lock)"]
        Signer["Single GPG Signing Boundary\n(Vault OIDC -> RAM Ephemeral Keyring)"]
        Builders["Repo & Manifest Builders\n(apt / rpm / homebrew / scoop / winget / scripts)"]
    end

    subgraph PlaneA["Plane A: Direct Binary Plane (immutable artifacts + release-matrix.json)"]
        DL["Global: dl.svc.plus\n(Cloudflare R2)"]
        CNDL["CN: cn-dl.svc.plus\n(Aliyun HK OSS + CDN)"]
    end

    subgraph PlaneB["Plane B: Package Repository Plane (short-TTL metadata + signed repos)"]
        REPO["Global: repo.svc.plus\n(Cloudflare R2)"]
        CNREPO["CN: cn-repo.svc.plus\n(Aliyun HK OSS + CDN)"]
    end

    subgraph Upstreams["Upstream Public Registries"]
        GHTap["GitHub: ai-workspace-lab/homebrew-tap"]
        GHBucket["GitHub: ai-workspace-lab/scoop-bucket"]
        WinGet["Phase 2: microsoft/winget-pkgs"]
    end

    XConnect -->|"1. Sync direct artifacts + release-matrix.json"| DL
    XConnect -->|"1. Sync direct artifacts + release-matrix.json"| CNDL
    XWorkmate -->|"Sync direct artifacts"| DL
    XWorkmate -->|"Sync direct artifacts"| CNDL
    XConnect -.->|"2. repository_dispatch (product, tag, channel)"| Hub
    XWorkmate -.->|"repository_dispatch"| Hub
    CLIs -.->|"repository_dispatch"| Hub

    Catalog --> Lock --> Builders --> Signer
    DL -->|"Fetch verified binaries/.deb/.rpm + SHA256"| Builders

    Signer -->|"Publish APT/RPM/Scripts/GPG pubkey"| REPO
    Signer -->|"Publish APT/RPM/Scripts/CN Tap & Bucket Git mirrors"| CNREPO
    Builders -->|"Push upstream Formula/Cask (points to dl.svc.plus)"| GHTap
    Builders -->|"Push upstream Scoop Manifest (points to dl.svc.plus)"| GHBucket
    Builders -.->|"Phase 2 PR automation"| WinGet
```

- **Zero binary duplication for Homebrew / Scoop / WinGet / `install.sh` / `install.ps1`**: manifests and scripts point exclusively at Plane A (`https://dl.svc.plus/releases/<product>/<tag>/...` globally; `https://cn-dl.svc.plus/releases/<product>/<tag>/...` in CN). Plane B stores only lightweight manifests, Git indexes, and bootstrap scripts.
- **Native APT / RPM compatibility**: because `apt` (`Filename:`) and `dnf`/`yum` (`<location href=...>`) resolve package paths relative to `baseurl` and cross-domain `xml:base` behaves inconsistently across distros/proxies, the Hub mirrors declared `.deb` (`/apt/pool/main/<prefix>/<product>/`) and `.rpm` (`/rpm/packages/<product>/`) files into Plane B (R2 + OSS) so native `apt` and `dnf` work out of the box with zero redirect quirks.

---

## 3. Hub-and-Spoke Orchestration and Security Boundaries

### 3.1 Hub Repository Design: `ai-workspace-lab/distribution`

All cross-product repo metadata aggregation, signing, and manifest syncing live in the single hub repository **`ai-workspace-lab/distribution`**:

```text
ai-workspace-lab/distribution/
├── catalog/
│   └── products.yaml              # Authoritative product registry (Spokes, artifact rules, package formats, channels)
├── scripts/
│   ├── ingest-release.py          # Fetch & SHA-256 verify from dl.svc.plus/<product>/<tag>/matrix.json or GitHub Release
│   ├── build-apt-repo.sh          # Incrementally merge pool/*.deb -> dpkg-scanpackages / apt-ftparchive -> GPG InRelease
│   ├── build-rpm-repo.sh          # rpmsign .rpm -> createrepo_c -> gpg detach-sign repomd.xml.asc
│   ├── sync-homebrew-tap.py       # Generate Formula/Cask -> push ai-workspace-lab/homebrew-tap & CN tap.git
│   ├── sync-scoop-bucket.py       # Generate Scoop JSON -> push ai-workspace-lab/scoop-bucket & CN bucket.git
│   ├── render-installers.py       # Render & verify install.sh / install.ps1 (product matrix & dual-mirror routing)
│   └── sync-repo-mirrors.sh       # Atomic sync to repo.svc.plus (R2) & cn-repo.svc.plus (OSS) + CDN purge + probe
├── templates/
│   ├── install.sh.tmpl
│   ├── install.ps1.tmpl
│   ├── homebrew/
│   └── scoop/
└── .github/workflows/
    ├── publish-distribution.yml   # Core orchestrator: repository_dispatch + workflow_dispatch + serial lock
    └── winget-submit.yml          # Phase 2: wingetcreate auto-PR to microsoft/winget-pkgs
```

#### Example `catalog/products.yaml` Contract

```yaml
apiVersion: distribution.svc.plus/v1alpha1
kind: DistributionCatalog
metadata:
  name: svc-plus-unified-catalog
spec:
  mirrors:
    direct:
      global: https://dl.svc.plus
      cn: https://cn-dl.svc.plus
    repo:
      global: https://repo.svc.plus
      cn: https://cn-repo.svc.plus
  products:
    - id: xconnect
      display_name: XConnect
      source_repo: ai-workspace-xstream/xconnect-app
      matrix_url: https://dl.svc.plus/releases/xconnect/release-matrix.json
      channels: ["stable"]
      targets:
        homebrew:
          type: cask
          token: xconnect
          artifacts:
            darwin_arm64: xconnect.dmg
        apt:
          package: xconnect
          arches: ["amd64"]
          artifact_pattern: "xconnect-linux-{arch}.deb"
        rpm:
          package: xconnect
          arches: ["x86_64"]
          artifact_pattern: "xconnect-linux-{arch}.rpm"
        scoop:
          manifest: xconnect
          artifacts:
            64bit: xconnect-windows.zip
        winget:
          package_identifier: AIWorkspaceLab.XConnect
          artifacts:
            x64_msi: xconnect-windows.msi

    - id: xworkmate
      display_name: XWorkmate
      source_repo: ai-workspace-services/xworkmate-app
      matrix_url: https://dl.svc.plus/releases/xworkmate/release-matrix.json
      channels: ["stable"]
      targets:
        homebrew:
          type: cask
          token: xworkmate
        apt:
          package: xworkmate
          arches: ["amd64", "arm64"]
        rpm:
          package: xworkmate
          arches: ["x86_64", "aarch64"]
        scoop:
          manifest: xworkmate
        winget:
          package_identifier: AIWorkspaceLab.XWorkmate
```

### 3.2 Concurrency Lock and Idempotent Aggregation

When `xconnect-app`, `xworkmate-app`, and CLI repos release simultaneously, concurrent writes to `/apt/dists/stable/main/binary-*/Packages` or `/rpm/repodata/repomd.xml` would cause lost updates. The Hub applies **two-layer protection**:

1. **Global serial GitHub Actions lock**:
   ```yaml
   concurrency:
     group: distribution-repo-publish-prod
     cancel-in-progress: false
   ```
   All `repository_dispatch` (`release-published`) and `workflow_dispatch` runs queue sequentially without canceling in-flight metadata rebuilds or signing.
2. **State-first incremental rebuild**:
   - Pull existing `pool/`, `/rpm/packages/`, and catalog state from live `repo.svc.plus`, incrementally update/retain multi-version packages, then recompute `Packages`, `InRelease`, and `repodata/*`.
   - **Atomic publish order**: upload new `.deb`/`.rpm` to `pool/` and `packages/` (confirm via `HEAD 200`) → upload `Packages*` / `repodata/*` and signatures `InRelease` / `Release.gpg` / `repomd.xml.asc` → purge Aliyun CDN URLs/dirs and run end-to-end checks.

### 3.3 Single GPG Signing Boundary and Spoke Responsibilities

| Role | Repos | Minimal Permissions | Strictly Forbidden |
| :--- | :--- | :--- | :--- |
| **Product Spokes** | `xconnect-app`, `xworkmate-app`, CLI repos | - Read `kv/data/prod/platform/storage/{cloudflare-r2,aliyun-oss}` (write only `/releases/<product>/*` on `dl`/`cn-dl`)<br>- Send `repository_dispatch` (`product`, `tag`, `channel`) to `ai-workspace-lab/distribution` | - **Holding any GPG private key**<br>- **Write creds to `repo.svc.plus` / `cn-repo.svc.plus`**<br>- **Direct pushes to `homebrew-tap` / `scoop-bucket`** |
| **Distribution Hub** | `ai-workspace-lab/distribution` | - Vault OIDC Role bound strictly to `repository: ai-workspace-lab/distribution` + `ref: refs/heads/main` (**zero PR access**)<br>- Read-only `kv/data/prod/platform/signing/package-gpg` (GPG signing subkey + passphrase)<br>- Read `kv/data/prod/platform/storage/repo-{cloudflare-r2,aliyun-oss}` for Plane B<br>- Scoped GitHub App Token for `ai-workspace-lab/{homebrew-tap,scoop-bucket}` | - Compiling app source code directly (consumes only SHA-256-verified Spoke artifacts)<br>- Persisting or logging signing keys outside ephemeral `$RUNNER_TEMP/gnupg` (`chmod 700`), cleaned on exit |

---

## 4. Multi-Platform / Multi-OS Fast Install UX Matrix

### 4.1 Global Client Experience Overview

| Platform / Manager | Global Command (Default) | CN Mainland Fast Mirror Command | Backing Source & Verification |
| :--- | :--- | :--- | :--- |
| **macOS / Linux one-liner** | `curl -fsSL https://repo.svc.plus/install.sh \| sh -s -- --product xconnect` | `curl -fsSL https://cn-repo.svc.plus/install.sh \| sh -s -- --product xconnect --mirror cn` | Auto-detects OS/distro/arch; configures native repo or downloads immutable package verified with `SHA256SUMS.txt` |
| **Windows one-liner** | `irm https://repo.svc.plus/install.ps1 \| iex` (supports parameterized call) | `iex "& { $(irm https://cn-repo.svc.plus/install.ps1) } -Product xconnect -Mirror cn"` | Picks Scoop or direct MSI/ZIP, verifies SHA-256, sets up PATH/shortcuts |
| **macOS Homebrew** | `brew tap ai-workspace-lab/tap && brew install --cask xconnect` | `brew tap ai-workspace-lab/tap https://cn-repo.svc.plus/homebrew/tap.git && brew install --cask xconnect` | Upstream points to `dl.svc.plus`; CN static Git mirror (`tap.git`) rewrites Cask/Bottle URLs to `cn-dl.svc.plus` |
| **Debian / Ubuntu APT** | `deb [signed-by=/etc/apt/keyrings/svc-plus.asc] https://repo.svc.plus/apt stable main` | `deb [signed-by=/etc/apt/keyrings/svc-plus.asc] https://cn-repo.svc.plus/apt stable main` | GPG `InRelease` + `Release.gpg` verification; `apt update && apt install -y xconnect` |
| **RHEL / Rocky / Fedora DNF/YUM** | `baseurl=https://repo.svc.plus/rpm` (`gpgkey=https://repo.svc.plus/RPM-GPG-KEY-svc-plus`) | `baseurl=https://cn-repo.svc.plus/rpm` (`gpgkey=https://cn-repo.svc.plus/RPM-GPG-KEY-svc-plus`) | `createrepo_c` + `rpmsign` + `repomd.xml.asc` (`gpgcheck=1`, `repo_gpgcheck=1`) |
| **Windows Scoop** | `scoop bucket add ai-workspace-lab https://github.com/ai-workspace-lab/scoop-bucket && scoop install xconnect` | `scoop bucket add ai-workspace-lab https://cn-repo.svc.plus/scoop/bucket.git && scoop install xconnect` | Upstream points to `dl.svc.plus`; CN static Git mirror (`bucket.git`) points to `cn-dl.svc.plus` |
| **Windows WinGet (Phase 2)** | `winget install AIWorkspaceLab.XConnect` | Phase 2 evaluates CN CDN direct-link compatibility or guides users to CN Scoop / `install.ps1` | Automated PRs to `microsoft/winget-pkgs` with InstallerUrl pointing at `dl.svc.plus` MSI |

### 4.2 Bootstrap Script Spec (`install.sh` / `install.ps1`)

1. **`install.sh` contract**:
   - POSIX `sh` compatible (no bashisms; supports Alpine/Debian/Ubuntu/RHEL/Fedora/macOS).
   - Flags: `--product <id>`, `--channel <stable|latest>`, `--mirror <auto|global|cn>`, `--method <auto|pkg|binary>`, `--yes`.
   - **Auto region**: if `--mirror` is omitted, infer from script origin (`cn-repo.svc.plus` → `cn`) or optional probe latency.
   - **Linux APT/DNF integration**: under `--method auto|pkg` with `root`/`sudo` and `apt-get` or `dnf`/`yum`, import matching GPG key (`/etc/apt/keyrings/svc-plus.asc` or `/etc/pki/rpm-gpg/RPM-GPG-KEY-svc-plus`), write repo config, and install; without `sudo`, fall back to user-dir portable archive/AppImage with SHA-256 verification.
2. **`install.ps1` contract**:
   - Compatible with Windows PowerShell 5.1 and PowerShell 7+.
   - Parameters: `-Product`, `-Channel`, `-Mirror` (`auto|global|cn`), `-Method` (`auto|scoop|msi|zip`).
   - Prefers Scoop when already installed under `-Method auto` (adding `cn-repo.svc.plus/scoop/bucket.git` on CN); otherwise downloads `.msi` or `.zip` from `dl.svc.plus`/`cn-dl.svc.plus`, verifies via `Get-FileHash -Algorithm SHA256`, and installs.

### 4.3 Static Git Mirroring (CN Homebrew Tap & CN Scoop Bucket)

To deliver fast `brew tap` and `scoop bucket add` in China **without running a dynamic Git server**, Plane B uses **static HTTP dumb Git repos**:

- After pushing `ai-workspace-lab/homebrew-tap` and `ai-workspace-lab/scoop-bucket` to GitHub, the Hub clones locally and builds a CN branch replacing `https://dl.svc.plus` with `https://cn-dl.svc.plus`.
- Runs `git clone --bare` + `git update-server-info` (emitting `info/refs` and `objects/info/packs`) and syncs to:
  - `https://cn-repo.svc.plus/homebrew/tap.git/`
  - `https://cn-repo.svc.plus/scoop/bucket.git/`
- Also mirrors to `https://repo.svc.plus/homebrew/tap.git/` and `https://repo.svc.plus/scoop/bucket.git/` as fallback when GitHub is unreachable.
- Sets short TTL (`max-age=60, must-revalidate`) on `info/refs`, `HEAD`, `packed-refs`, and `objects/info/packs` and purges Aliyun CDN on every release so `brew update` / `scoop update` see new versions within minutes.

### 4.4 APT and YUM/DNF Metadata Standards

- **APT (`/apt`)**:
  - Structure: `dists/stable/main/binary-amd64/`, `dists/stable/main/binary-arm64/`, `dists/stable/InRelease`, `dists/stable/Release`, `dists/stable/Release.gpg`.
  - Overwrite live `dists/stable/` only after `gpg --verify InRelease` succeeds.
  - Client setup example (Global vs. CN differs only by domain):
    ```bash
    curl -fsSL https://repo.svc.plus/gpg.asc | sudo tee /etc/apt/keyrings/svc-plus.asc >/dev/null
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/svc-plus.asc] https://repo.svc.plus/apt stable main" | sudo tee /etc/apt/sources.list.d/svc-plus.list
    sudo apt-get update && sudo apt-get install -y xconnect
    ```
- **YUM / DNF (`/rpm`)**:
  - Embed GPG v4 signatures into every `.rpm` via `rpmsign`, build `/rpm/repodata/` with `createrepo_c --database`, and detach-sign `repomd.xml.asc`.
  - Enable both `gpgcheck=1` and `repo_gpgcheck=1` in client `.repo` files against tampering and rollback attacks.

---

## 5. Configurable Infrastructure Reuse (GitOps + Playbooks + IaC + Vault)

Follows the existing four-layer pattern of the `mirrors` stack ("GitOps declaration → IaC / Playbooks SaaS Role reconciliation → Vault KV writeback & probing"), parameterizing the `repos` stack **without duplicating scripts or role logic**.

### 5.1 GitOps Declaration: `gitops/resources/svc.plus/prod/client-mirrors/repos.yaml`

Added alongside [mirrors.yaml](file:///Users/shenlan/workspaces/ai-workspace-infra/gitops/resources/svc.plus/prod/client-mirrors/mirrors.yaml) using the same `ClientMirrorStack` contract (`stack: repos`):

```yaml
apiVersion: gitops.svc.plus/v1alpha1
kind: ClientMirrorStack
metadata:
  name: svc-plus-package-repos
  project: svc.plus
  environment: prod
spec:
  global:
    zone_name: svc.plus
    stack: repos
    managed_by: terraform-client-mirrors
    saas_role: playbooks/roles/saas/client_mirrors
    state:
      project: svc.plus
      environment: prod
      account: svc-plus-prod
      namespace: repos
  products:
    - slug: xconnect
      prefixes:
        - apt/
        - rpm/
        - homebrew/
        - scoop/
    - slug: xworkmate
      prefixes:
        - apt/
        - rpm/
        - homebrew/
        - scoop/
  admin_vault_sources:
    cloudflare: kv/prod/serverless/cloudflare
    alicloud: kv/prod/platform/alicloud
    iac_state: kv/CICD/prod/iac_state
  cloudflare_r2:
    id: global_repo_r2
    bucket_name: svc-plus-repos-global
    custom_domain: repo.svc.plus
    location: apac
    min_tls: "1.2"
    cors_allowed_origins:
      - https://console.svc.plus
      - https://xworktech.com
    cors_allowed_methods:
      - GET
      - HEAD
    cors_max_age_seconds: 3600
    token_name: svc-plus-client-repos-r2-rw
    vault_kv_path: prod/platform/storage/repo-cloudflare-r2
  aliyun_oss_cdn:
    id: cn_repo_oss_cdn
    bucket_name: svc-plus-repos-cn-hk
    oss_region: cn-hongkong
    oss_acl: public-read
    cdn_domain: cn-repo.svc.plus
    cdn_type: download
    cdn_scope: overseas
    cdn_rate_limit: 10m
    cdn_rate_limit_after: 1m
    cdn_bandwidth_alarm_bps: 500000000
    cdn_alarm_contact_group: ""
    cdn_cas_cert_id: ""
    cdn_tls_vault_path: kv/CICD/domains/svc.plus
    # Short-TTL guard (rapid rollout for InRelease / repomd.xml / install.sh / tap.git refs)
    cdn_cache_rules:
      - path_pattern: "^/(install\\.(sh|ps1)|gpg\\.asc|RPM-GPG-KEY-svc-plus|apt/dists/.*|rpm/repodata/.*|(homebrew|scoop)/.*\\.(git/HEAD|git/info/refs|git/packed-refs))$"
        ttl_seconds: 60
      - path_pattern: "^/(apt/pool/|rpm/packages/).*$"
        ttl_seconds: 31536000
    ram_user_name: ci-client-repos-oss-rw
    ram_policy_name: ci-client-repos-oss-rw-policy
    vault_kv_path: prod/platform/storage/repo-aliyun-oss
```

### 5.2 Parameterized `playbooks` Toggle: `client_mirrors_stack=repos`

Add `client_mirrors_stack` (`mirrors`, `repos`, `all`; default `mirrors` for full backward compatibility) to `ai-workspace-infra/playbooks/roles/saas/client_mirrors` and `configure_client_mirrors.yml`:

- `mirrors`: reads `mirrors.yaml`, reconciles `dl.svc.plus`/`cn-dl.svc.plus`, probes `/releases/_health/probe.json`.
- `repos`: maps manifest to `repos.yaml`, reuses the exact same Cloudflare R2 API, Aliyun OSS/CDN/TXT verification, RAM least-privilege user, Vault KV writeback (`prod/platform/storage/repo-*`), and HTTPS/CORS probes (`/_health/probe.json`, `/gpg.asc`, `Cache-Control`).
- `all`: reconciles and verifies both stacks sequentially.

```bash
cd /Users/shenlan/workspaces/ai-workspace-infra/playbooks
export VAULT_ADDR="https://vault.svc.plus"
export VAULT_TOKEN="$(cat ~/.vault-token)"

# Preview repo.svc.plus and cn-repo.svc.plus changes
ansible-playbook -i 'localhost,' configure_client_mirrors.yml \
  -e client_mirrors_stack=repos -e client_mirrors_mode=plan

# Apply reconciliation and Vault writeback
ansible-playbook -i 'localhost,' configure_client_mirrors.yml \
  -e client_mirrors_stack=repos -e client_mirrors_mode=apply
```

### 5.3 Parameterized `iac_modules` Reuse: `terraform-hcl-standard/client-mirrors`

Parameterize `ai-workspace-infra/iac_modules/terraform-hcl-standard/client-mirrors/` via `stack_name` (`mirrors`/`repos`) and separate remote state namespaces (`mirrors` vs. `repos` under `kv/CICD/prod/iac_state`) to manage:

- `cloudflare_r2_bucket`, `cloudflare_r2_custom_domain`, `cloudflare_record` (`repo.svc.plus`, `cn-repo.svc.plus` non-proxied CNAME, `verification.svc.plus` TXT)
- `alicloud_oss_bucket`, `alicloud_cdn_domain_new` (with short-TTL `cache_expired` rules), `alicloud_ram_user`, `alicloud_ram_policy`
- Leaves the existing `dl.svc.plus`/`cn-dl.svc.plus` Terraform state isolated with zero risk of accidental recreation.

### 5.4 Vault OIDC and GPG Key Boundary Matrix

| Vault Path / Role | Purpose & Fields | Allowed OIDC Identity | Isolation Constraint |
| :--- | :--- | :--- | :--- |
| `kv/data/prod/platform/storage/cloudflare-r2`<br>`kv/data/prod/platform/storage/aliyun-oss` | Plane A (`dl`/`cn-dl`) least-privilege write creds | Product Spokes (`github-actions-xconnect-app`, `github-actions-xworkmate-app`) | `main` / `release/v*` / `refs/tags/v*` only; blocked on PRs |
| `kv/data/prod/platform/storage/repo-cloudflare-r2`<br>`kv/data/prod/platform/storage/repo-aliyun-oss` | Plane B (`repo`/`cn-repo`) least-privilege write creds | **Hub only** (`github-actions-distribution`: `repository: ai-workspace-lab/distribution`) | **Zero read access** from Product Spokes |
| `kv/data/prod/platform/signing/package-gpg` | Offline-generated package-signing GPG private key (`gpg_private_key_armored`, `gpg_passphrase`, `gpg_fingerprint`, `gpg_public_key_armored`) | **Hub only** (`github-actions-distribution`, `ref: refs/heads/main`) | Keep Certify-only master key offline; store only expiring Signing Subkey (e.g., 2-year rotation) in Vault |
| `kv/data/prod/platform/github/distribution-bot` | Scoped GitHub App / fine-grained PAT for `homebrew-tap` / `scoop-bucket` (and Phase 2 `winget-pkgs` PRs) | **Hub only** (`github-actions-distribution`) | `contents:write` / `pull_requests:write` on named repos only |

---

## 6. Phased Implementation Plan and Acceptance Criteria (Phase 0–4)

### Phase 0: Dual-Stack Infrastructure and Key Boundaries

- **Work**:
  1. Add `resources/svc.plus/prod/client-mirrors/repos.yaml` and `security/vault/{policies,roles}/github-actions-distribution.yaml` in `ai-workspace-infra/gitops`.
  2. Extend `iac_modules/terraform-hcl-standard/client-mirrors/` and `playbooks/roles/saas/client_mirrors/` with `client_mirrors_stack=repos`.
  3. Generate GPG signing key offline (master offline, Signing Subkey in `kv/prod/platform/signing/package-gpg`), run `configure_client_mirrors.yml -e client_mirrors_stack=repos -e client_mirrors_mode=apply` to provision `repo.svc.plus` and `cn-repo.svc.plus` and write creds back to Vault.
- **Acceptance**:
  - `https://repo.svc.plus/_health/probe.json` and `https://cn-repo.svc.plus/_health/probe.json` return HTTP `200` with valid TLS.
  - Vault isolation check confirms repos other than `ai-workspace-lab/distribution` cannot mint `package-gpg` or `repo-*` creds via JWT OIDC.

### Phase 1: Hub Skeleton, Catalog Contract, and Bootstrap Scripts

- **Work**:
  1. Initialize `ai-workspace-lab/distribution`, `catalog/products.yaml` (`xconnect` and `xworkmate`), global `concurrency` lock, and Vault OIDC auth.
  2. Ship `render-installers.py` and publish `/gpg.asc`, `/RPM-GPG-KEY-svc-plus`, `/install.sh`, and `/install.ps1`.
  3. Fall back safely to `dl.svc.plus`/`cn-dl.svc.plus` direct artifacts with SHA-256 verification before APT/RPM repos go live.
- **Acceptance**:
  - `curl -fsSI https://repo.svc.plus/gpg.asc` and `https://cn-repo.svc.plus/gpg.asc` return `200` matching Vault `gpg_fingerprint`.
  - Clean macOS / Linux / Windows checks confirm `install.sh --product xconnect --dry-run` and `install.ps1 -Product xconnect -WhatIf` resolve and verify accurately.

### Phase 2: Linux Package Repositories (APT + YUM/DNF)

- **Work**:
  1. Implement `build-apt-repo.sh` (`dists/stable/*`, `InRelease`/`Release.gpg`) and `build-rpm-repo.sh` (`rpmsign` + `createrepo_c` + `repomd.xml.asc`).
  2. Implement idempotent incremental pool merging and `60s` short-TTL CDN purging.
  3. Add CI smoke matrix using `ubuntu:24.04`, `debian:12`, `rockylinux:9`, and `fedora:41`.
- **Acceptance**:
  - `apt-get update && apt-get install -y xconnect` succeeds on both `ubuntu:24.04` and `debian:12` against both `repo.svc.plus/apt` and `cn-repo.svc.plus/apt` with zero GPG warnings or hash mismatches.
  - `dnf install -y xconnect` with `gpgcheck=1` and `repo_gpgcheck=1` succeeds on `rockylinux:9` and `fedora:41` against both endpoints.

### Phase 3: macOS / Windows Package Managers and Spoke Triggers

- **Work**:
  1. Create `ai-workspace-lab/homebrew-tap` and `ai-workspace-lab/scoop-bucket`; auto-update manifests and sync static Git mirrors to `cn-repo.svc.plus/homebrew/tap.git` and `cn-repo.svc.plus/scoop/bucket.git`.
  2. Append a `repository_dispatch` trigger after `sync-release-matrix` in `xconnect-app` (and upcoming `xworkmate-app`) workflows (`continue-on-error: true` initially so existing direct release SLA is untouched).
  3. **Phase 3b (WinGet)**: wire automated PR submissions to `microsoft/winget-pkgs` for `stable` Windows MSIs.
- **Acceptance**:
  - macOS installs via `brew tap ai-workspace-lab/tap` (and CN mirror `https://cn-repo.svc.plus/homebrew/tap.git`) + `brew install --cask xconnect` with SHA-256 verified.
  - Windows installs via `scoop bucket add` (GitHub upstream and CN `https://cn-repo.svc.plus/scoop/bucket.git`) + `scoop install xconnect`.
  - Releases in `xconnect-app` automatically trigger `distribution` to refresh all channels.

### Phase 4: Portal Download Integration, Blackbox Observability, and GA

- **Work**:
  1. Extend `ai-workspace-services/portal` (`console.svc.plus/download`) to add copyable package-manager commands (Homebrew / APT / DNF / Scoop / WinGet / `install.sh` / `install.ps1`) switching with Global/CN region selection alongside existing direct-download cards.
  2. Add blackbox probes in `gitops/services/prod-k3s-v6/observability-prod/agent-release.yaml` for `repo.svc.plus` and `cn-repo.svc.plus` (`/gpg.asc`, `/install.sh`, `/apt/dists/stable/InRelease`, `/rpm/repodata/repomd.xml`).
  3. Document repo ops & GPG rotation runbooks, remove `continue-on-error` from Spokes, and mark GA.
- **Acceptance**:
  - Toggling CN/Global on `console.svc.plus/download?product=xconnect` switches both direct links and package-manager commands between `cn-dl`/`cn-repo` and `dl`/`repo`.
  - All `repo.svc.plus` and `cn-repo.svc.plus` blackbox probes hold `probe_success == 1` in VictoriaMetrics.

---

## 7. Rollback and Incident Contingency

1. **Repo degradation never breaks live direct downloads**: Plane A (`dl`/`cn-dl`) and Plane B (`repo`/`cn-repo`) isolate buckets, credentials, and pipelines, so `console.svc.plus/download` and in-app updates keep working even during a Plane B outage.
2. **Fast APT / RPM index rollback**: Hub retains the last `N` versions of `.deb`/`.rpm` inside `pool/` and `packages/`. To roll back, re-dispatch `workflow_dispatch` targeting the previous stable `<tag>` to regenerate and overwrite signed indexes globally within 1 minute.
3. **GPG subkey rotation / revocation**: On suspected compromise, revoke the old subkey with the offline master key, generate a new Signing Subkey into Vault `kv/prod/platform/signing/package-gpg`, update `/gpg.asc` and `/RPM-GPG-KEY-svc-plus`, and re-sign `InRelease` and `repomd.xml.asc`.
