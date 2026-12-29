---
title: XConnect Download Page Tuning, CI Release Version Matrix Sync, and Dual-Mirror Distribution Plan
description: Covers the current audit of console.svc.plus/download?product=xconnect, authoritative Release version matrix generation and sync from xconnect-app CI (build-and-release.yml), pure-presentation frontend UI (zero regex guessing), CN (cn-dl.svc.plus Aliyun OSS) / Global (dl.svc.plus Cloudflare R2) dual-mirror routing, app-store placeholder slots, and Vault KV v2 + GitOps integration.
slug: xconnect-download-page-and-dual-mirror-plan
lang: en
tags:
- xconnect
- download
- portal
- release-matrix
- aliyun-oss
- cloudflare-r2
- vault
- gitops
- ci-cd
entity: xconnect
doc_type: reference
status: published
---

# XConnect Download Page Tuning, CI Release Version Matrix Sync, and Dual-Mirror Distribution Plan

> [!NOTE]
> This is an end-to-end **Phase 1–3 implementation plan (Planning / Target Architecture)** baselined on `2026-11-23`. Source paths, CI scripts, and live Release artifacts reflect the verified state on that date; target templates, the `release-matrix.json` contract, pure-presentation frontend edits, and blackbox probes describe planned work not yet live in prod.

---

## 1. Background and Baseline Audit (2026-11-23)

### 1.1 Portal Download Center (`ai-workspace-services/portal`)

Current files driving `https://console.svc.plus/download?product=xconnect`:

| File Path | Current Role | Audit Findings |
| :--- | :--- | :--- |
| `src/app/download/page.tsx` | SSR entrypoint (`dynamic = "force-dynamic"`, `revalidate = 3600`) | Aggregates GitHub Releases, artifact manifests, and offline packages, sorting via `prioritizeDownloadProduct`; **does not read visitor region headers (e.g., `cf-ipcountry`) or channel preference** |
| `src/lib/download/catalog.ts` | Product catalog & asset mapping | 1. **Duplicates platform/format regex guessing in frontend**: `PRODUCT_DEFINITIONS` hardcodes 5-platform descriptions, formats, and regexes—drifting whenever `xconnect-app` CI changes architectures or filenames<br>2. **Hardcoded GitHub Release priority**: `getLatestAsset` picks `source === "github-release"` first, falling back to hardcoded `https://dl.svc.plus` only if absent<br>3. **Drops secondary formats**: keeps only 1 asset per platform<br>4. **`.some()` OR matching bug**: Windows `/\.zip$/i` risks matching another platform's `.zip` |
| `src/lib/download/github-releases.ts` | Live GitHub Release API fetch | Polls `api.github.com/repos/<owner>/<repo>/releases/latest` (1h cache, anonymous fallback) |
| `src/lib/download/dl-index-data-artifacts.ts` | Remote mirror manifest reader | Gated by `ALLOW_REMOTE_DL_FETCH === "true"`; hardcodes `https://dl.svc.plus/dl-index/artifacts-manifest.json` with no multi-region config |
| `src/components/download/DownloadCatalog.tsx` | Interactive UI component | Highlights OS via `navigator.userAgent` and displays SHA-256 + other platforms, but lacks **region/mirror switch, release track (`stable`/`latest`) switch, store vs. direct split, multi-format selector, and iOS `.ipa`/Android `.apk` install guidance** |

### 1.2 `xconnect-app` CI Pipeline & Release Artifacts (`ai-workspace-xstream/xconnect-app`)

| File / Job | Current Behavior | Findings & Target Direction |
| :--- | :--- | :--- |
| `.github/workflows/build-and-release.yml` | `prepare-release` → `build` (`linux/x64`, `windows/x64`, `macos/arm64`, `ios/arm64`, `android/universal`) → `release` → `update-readme` | Full 5-platform build & GitHub Release upload already exist; lacks OSS/R2 sync and `release-matrix.json` publication |
| `scripts/ci/compute_release_metadata.sh` | Parses `app_version`, `build_number`, `msi_version` from `pubspec.yaml`; maps `v*` → tag, `release/v*` → `release-<msi>-<id>-<sha>`, `main` → `latest-<id>-<sha>` | Already knows exact version/channel/MSI version, yet emits only `release_tag`, `release_title`, and `release_notes` instead of machine-readable matrix metadata |
| `scripts/update_readme_downloads.py` & `scripts/ci/update_readme_from_release.sh` | Queries GitHub Release `assets` to rewrite `README.md` matrix | Duplicates filename filtering and doesn't share a matrix with Console |
| `scripts/ci/remote_release_sync.sh` | Legacy SSH + `rsync` to single `VPS_HOST` `/data/update-server/` | Unused in workflow; relies on static SSH key—retire in favor of Vault OIDC + OSS/R2 sync |

Live Release `latest-43702841981-33947f3` (`2026-11-15T10:29:28Z`) produced **12 assets**:

| Platform | Filename | Size | CI `audience` & Display Positioning |
| :--- | :--- | ---: | :--- |
| macOS | `xconnect.dmg` | 36.8 MB | `end_user` · **Primary direct download** (Apple Silicon DMG) |
| macOS | `xconnect-latest-33947f3.dmg` | 36.8 MB | `internal` (commit-stamped duplicate of `xconnect.dmg`; omitted from end-user list) |
| Windows | `xconnect-windows.msi` | 91.0 MB | `end_user` · **Primary direct download** (standard MSI installer) |
| Windows | `xconnect-windows.zip` | 49.9 MB | `end_user` · **Portable archive** (no admin install needed) |
| Linux | `xconnect-linux-amd64.deb` | 69.4 MB | `end_user` · **Debian / Ubuntu** (primary default) |
| Linux | `xconnect-linux-x86_64.rpm` | 70.9 MB | `end_user` · **Fedora / RHEL / openSUSE** |
| Linux | `xconnect-linux.AppImage` | 46.0 MB | `end_user` · **Portable AppImage** |
| Linux | `xconnect-linux.zip` | 34.4 MB | `end_user` · **Portable archive** |
| Android | `app-release.apk` | 187.3 MB | `end_user` · **Direct APK (no Google Play required)** |
| Android | `app-release.aab` | 134.9 MB | `store_only` (Google Play App Bundle; hidden from direct UI) |
| iOS | `xconnect.ipa` | 22.1 MB | `sideload` (advanced sideload via AltStore / Sideloadly / enterprise cert) |
| iOS | `xconnect.app.zip` | 22.1 MB | `internal` (build archive; omitted from distribution matrix) |

### 1.3 Core Pain Points

1. **CN "chicken-and-egg" download deadlock**: users in mainland China often cannot reach `github.com` before installing XConnect.
2. **Coupled responsibilities (frontend guessing CI outputs)**: regex matching drifts whenever CI changes builds; CI must publish an authoritative matrix consumed as pure presentation.
3. **No store-vs-direct split**: exposing `xconnect.ipa` as a primary button misleads ordinary iOS users; all four platforms need placeholder store slots.
4. **Hardcoded mirror URLs & missing Vault/GitOps governance**: mirror domains lived in frontend code with no automated OSS/R2 CI sync.

---

## 2. Locked Architecture Decisions

| # | Decision | Locked Value |
| :---: | :--- | :--- |
| **1** | **CN Aliyun OSS mirror (all products)** | `https://cn-dl.svc.plus` (Aliyun OSS + CDN; serves `/releases/<product>/*` and `/offline-package/<product>/*` across the product portfolio) |
| **2** | **Global Cloudflare R2 mirror (all products)** | `https://dl.svc.plus` (existing Cloudflare R2 custom domain; symmetric layout for global users) |
| **3** | **App store status** | iOS (App Store / TestFlight), Android (Google Play), Windows (Microsoft Store), and macOS (Mac App Store) currently marked **Coming Soon / Direct Download Only**, with full placeholder slots in GitOps and UI |
| **4** | **CN Aliyun OSS hotlink/abuse protection** | Phase 1 uses **public read + Aliyun CDN bandwidth cap** (no dynamic URL signing yet); reserve extension slots for future CDN Type-A short-lived signed URLs |
| **5** | **Scope** | **Phase 1 (`portal` UI & config) + Phase 2 (`gitops` templates & Vault KV) + Phase 3 (`xconnect-app` CI dual-mirror sync & probes)** |
| **6** | **CI matrix ownership vs. pure presentation** | **`xconnect-app` CI (`build-and-release.yml`) is the single authoritative producer of versions, channels, platforms, arches, formats, SHA-256, and mirror status; `portal` renders purely from data with zero regex guessing** |

---

## 3. Target Architecture and End-to-End Distribution Topology

```mermaid
flowchart LR
    Vault["Vault KV v2\n(env-isolated OSS/R2 creds)"]
    CI["xconnect-app CI\n(build-and-release.yml:\nprepare-release + build + release + sync-release-matrix)"]
    OSS["CN Mirror: cn-dl.svc.plus\n(Aliyun OSS + capped public CDN)"]
    R2["Global Mirror: dl.svc.plus\n(Cloudflare R2)"]
    GitOps["ai-workspace-infra/gitops\n(download-channels ConfigMap + ESO + Vault Role)"]
    Portal["web-saas-console\n(console.svc.plus/download?product=xconnect\npure presentation: zero regex)"]
    Stores["GitOps store placeholders\n(App Store / TestFlight / Google Play / MS Store)"]
    CNUser["CN User\n(CF-IPCountry=CN -> OSS + Direct)"]
    GLUser["Global User\n(Default R2 + Store/Direct)"]

    Vault -->|"JWT OIDC read-only"| CI
    CI -->|"Atomic sync + tag/matrix.json\n+ channels/*.json + release-matrix.json"| OSS
    CI -->|"Atomic sync + tag/matrix.json\n+ channels/*.json + release-matrix.json"| R2
    GitOps -->|"Mount download-channels.json & env"| Portal
    Vault -.->|"Optional future: CDN Auth Key / GITHUB_TOKEN"| Portal
    OSS -->|"Fetch release-matrix.json"| Portal
    R2 -->|"Fetch release-matrix.json"| Portal

    Portal --> CNUser
    Portal --> GLUser
    CNUser --> OSS
    GLUser --> R2
    Portal -.->|"Shown when status = live/testflight"| Stores
```

---

## 4. Download Page UX and Pure-Presentation Layer (Phase 1: `ai-workspace-services/portal`)

### 4.1 Pure Presentation Principle

For matrix-enabled products (`xconnect` first):
- **Zero filename regexes**: no `/\.zip$/i` guessing or `.aab`/`xconnect.app.zip` frontend blocklists.
- **Zero hardcoded platform/format tables**: tracks, versions, platforms, formats, primary flags, byte sizes, and SHA-256 come strictly from `release-matrix.json`.
- **Config-driven mirrors & stores**: mirror URLs (`cn-dl.svc.plus`/`dl.svc.plus`) and store slot states (`coming_soon`/`testflight`/`live`/`unavailable_in_cn`) come from GitOps-mounted `download-channels.json`.
- **URL assembly**: simply concatenate `selectedMirror.baseUrl + package.path` (falling back to the alternate mirror or `package.githubUrl` if unsynced/degraded).

### 4.2 Top Controls (Region + Channel + Release Track)

Three orthogonal controls synced to URL query (`?product=xconnect&region=cn|global&channel=store|direct&track=stable|latest`) and `localStorage`:
1. **Region / Mirror**: `China Mainland (Aliyun OSS · cn-dl.svc.plus)` | `Global (Cloudflare R2 · dl.svc.plus)`. SSR defaults via `cf-ipcountry` (`CN` → `cn`, else `global`), falling back to `accept-language`.
2. **Channel Preference**: `App Store Available` | `Direct Installer Download`. Currently all four stores are `coming_soon` in GitOps—showing placeholder status cards + direct shortcut button without dead links; changing `status` to `live` or `testflight` in GitOps enables the CTA without frontend code changes.
3. **Release Track / Version (data-driven)**: `stable` (`v*` tag), `latest` (`main` build), plus `history[]` dropdown (up to 10 immutable tags).

### 4.3 Five-Platform Rendering Rules

| Platform | GitOps Store Slots (`stores.<platform>`) | CI Matrix Direct Packages (`audience`) | Pure Presentation UI Rule |
| :--- | :--- | :--- | :--- |
| **iOS** | Primary: `App Store` (`coming_soon`)<br>Secondary: `TestFlight` (`coming_soon`) | `sideload`: `xconnect.ipa` (`xconnect.app.zip` filtered by CI) | Show store-prep card + note that iOS browsers cannot install `.ipa` directly; collapse `xconnect.ipa` under "Advanced Sideloading (AltStore / Sideloadly)" |
| **Android** | `Google Play` (`coming_soon`) | `end_user`: `app-release.apk` (`.aab` marked `store_only`) | Primary button `<mirrorBaseUrl><path>`, size, copyable SHA-256, "allow unknown sources" tip |
| **macOS** | `Mac App Store` (`coming_soon`) | `end_user`: `xconnect.dmg` (`xconnect-latest-*.dmg` excluded) | Version, `arm64`, size, copyable SHA-256 |
| **Windows** | `Microsoft Store` (`coming_soon`) | `end_user`: `xconnect-windows.msi` (`primary: true`) + `.zip` | Primary button = `.msi`; inline format pills (`.msi` / `.zip`) |
| **Linux** | — | `end_user`: `xconnect-linux-amd64.deb` (`primary: true`) + `.AppImage` / `.rpm` / `.zip` | Inline pills looping `packages[]` |

### 4.4 Mirror Fallback Chain

```text
Preferred mirror release-matrix.json (CN -> cn-dl.svc.plus | Global -> dl.svc.plus)
   ├── OK & track valid ──▶ selectedMirror.baseUrl + path (badge "Aliyun OSS" / "Cloudflare R2")
   └── Timeout / 404 / synced === false ──▶ alternate mirror release-matrix.json ──▶ package.githubUrl / GitHub Releases ("Served from backup source")
```

### 4.5 Portal Code Changes

| Module | Change |
| :--- | :--- |
| `src/lib/download/channels.ts` (new) | Loads `DOWNLOAD_CHANNELS_CONFIG_PATH` (safe defaults when missing); defines `DownloadChannelsConfig`, `MirrorRegion`, `StoreChannelInfo`, and `signMirrorUrl()` extension hook |
| `src/lib/download/release-matrix.ts` (new) | Fetches `release-matrix.json` (3000ms timeout, fallback mirror, `revalidate = 300`), validates `schemaVersion === 1`, emits pure ViewModel with zero regex matching |
| `src/lib/download/catalog.ts` | Keeps backward compat for non-matrix products (fixing `.some()` regex bug); bypasses regexes completely when `matrixPath` resolves |
| `src/app/download/page.tsx` | Reads `cf-ipcountry`, `accept-language`, and `searchParams`; fetches `release-matrix.json` in parallel (fallback `getGithubReleaseListings`) |
| `src/components/download/DownloadCatalog.tsx` | Renders region/channel/track switcher, format pills, store placeholder cards, iOS `sideload` disclosure, `CopyButton` SHA-256, and fallback badge |
| `release-matrix.test.ts` & `channels.test.ts` | Vitest coverage for parsing, mirror fallback, track switching, `sideload`/`store_only`, and store slot mapping |

---

## 5. Multi-Product Object Storage Layout and `release-matrix.json` Contract (OSS & R2)

`https://cn-dl.svc.plus` and `https://dl.svc.plus` serve the **entire product matrix** with identical keys and caching rules so mirrors interchange seamlessly:

### 5.1 Product Matrix Onboarding

| Product ID | Namespace | Phase | Notes |
| :--- | :--- | :--- | :--- |
| `xconnect` | `/releases/xconnect/*` | **Phase 1–3 initial rollout** | Full `portal` + `gitops` + Vault OIDC + `xconnect-app` CI sync |
| `xworkmate` | `/releases/xworkmate/*` | **Incremental follow-on** | Reuses same dual-mirror root & contract via `products.xworkmate` |
| `ai-workspace-offline` / `open-platform-offline` | `/offline-package/*` | **Shared base** | Symmetric layout on both mirrors alongside `dl-index/` |

### 5.2 Three-Layer Symmetric Paths and Cache-Control

```text
https://{cn-dl.svc.plus | dl.svc.plus}/
├── releases/<product>/
│   ├── release-matrix.json                 # Aggregated matrix (stable + latest + history[])
│   │                                       # Cache-Control: public, max-age=60, must-revalidate
│   ├── channels/
│   │   ├── stable.json                     # Current stable snapshot (max-age=60)
│   │   └── latest.json                     # Current main snapshot (max-age=60)
│   └── <tag>/                              # Immutable release dir (e.g. v1.2.0 or latest-43702841981-33947f3)
│       ├── matrix.json                     # Immutable per-build matrix
│       ├── SHA256SUMS.txt
│       └── <artifact-files...>             # Cache-Control: public, max-age=31536000, immutable
└── offline-package/<product>/...           # Shared offline packages

# Example: xconnect
/releases/xconnect/
  ├── release-matrix.json
  ├── channels/{stable.json, latest.json}
  └── <tag>/
      ├── matrix.json
      ├── SHA256SUMS.txt
      ├── xconnect.dmg
      ├── xconnect-windows.msi
      ├── xconnect-windows.zip
      ├── xconnect-linux-amd64.deb
      ├── xconnect-linux-x86_64.rpm
      ├── xconnect-linux.AppImage
      ├── xconnect-linux.zip
      ├── app-release.apk
      └── xconnect.ipa
```

Client releases live under `/releases/<product>/...` so existing `dl-index/` and `offline-package/` stay untouched.

### 5.3 Authoritative `release-matrix.json` Schema

```json
{
  "schemaVersion": 1,
  "product": "xconnect",
  "generatedAt": "2026-11-23T07:35:00Z",
  "defaultChannel": "latest",
  "channels": {
    "stable": null,
    "latest": {
      "tag": "latest-43702841981-33947f3",
      "version": "1.0.0",
      "buildNumber": "1",
      "msiVersion": "1.0.1",
      "channel": "latest",
      "commitSha": "33947f3",
      "publishedAt": "2026-11-15T10:29:28Z",
      "releaseUrl": "https://github.com/ai-workspace-xstream/xconnect-app/releases/tag/latest-43702841981-33947f3",
      "workflowRunUrl": "https://github.com/ai-workspace-xstream/xconnect-app/actions/runs/43702841981",
      "mirrors": {
        "cn": { "synced": true },
        "global": { "synced": true }
      },
      "platforms": [
        {
          "id": "macos",
          "label": "macOS",
          "labelZh": "macOS",
          "arch": "arm64",
          "supportStatus": "supported",
          "packages": [
            {
              "name": "xconnect.dmg",
              "format": "dmg",
              "arch": "arm64",
              "path": "/releases/xconnect/latest-43702841981-33947f3/xconnect.dmg",
              "size": 36801009,
              "sha256": "<sha256-hex>",
              "primary": true,
              "audience": "end_user",
              "githubUrl": "https://github.com/ai-workspace-xstream/xconnect-app/releases/download/latest-43702841981-33947f3/xconnect.dmg"
            }
          ]
        },
        {
          "id": "windows",
          "label": "Windows",
          "labelZh": "Windows",
          "arch": "x64",
          "supportStatus": "supported",
          "packages": [
            {
              "name": "xconnect-windows.msi",
              "format": "msi",
              "arch": "x64",
              "path": "/releases/xconnect/latest-43702841981-33947f3/xconnect-windows.msi",
              "size": 91004928,
              "sha256": "<sha256-hex>",
              "primary": true,
              "audience": "end_user",
              "githubUrl": "https://github.com/ai-workspace-xstream/xconnect-app/releases/download/latest-43702841981-33947f3/xconnect-windows.msi"
            },
            {
              "name": "xconnect-windows.zip",
              "format": "zip",
              "arch": "x64",
              "path": "/releases/xconnect/latest-43702841981-33947f3/xconnect-windows.zip",
              "size": 49922449,
              "sha256": "<sha256-hex>",
              "primary": false,
              "audience": "end_user",
              "githubUrl": "https://github.com/ai-workspace-xstream/xconnect-app/releases/download/latest-43702841981-33947f3/xconnect-windows.zip"
            }
          ]
        },
        {
          "id": "linux",
          "label": "Linux",
          "labelZh": "Linux",
          "arch": "x64",
          "supportStatus": "supported",
          "packages": [
            {
              "name": "xconnect-linux-amd64.deb",
              "format": "deb",
              "arch": "amd64",
              "path": "/releases/xconnect/latest-43702841981-33947f3/xconnect-linux-amd64.deb",
              "size": 69397458,
              "sha256": "<sha256-hex>",
              "primary": true,
              "audience": "end_user",
              "githubUrl": "https://github.com/ai-workspace-xstream/xconnect-app/releases/download/latest-43702841981-33947f3/xconnect-linux-amd64.deb"
            },
            {
              "name": "xconnect-linux.AppImage",
              "format": "appimage",
              "arch": "x64",
              "path": "/releases/xconnect/latest-43702841981-33947f3/xconnect-linux.AppImage",
              "size": 45980152,
              "sha256": "<sha256-hex>",
              "primary": false,
              "audience": "end_user",
              "githubUrl": "https://github.com/ai-workspace-xstream/xconnect-app/releases/download/latest-43702841981-33947f3/xconnect-linux.AppImage"
            },
            {
              "name": "xconnect-linux-x86_64.rpm",
              "format": "rpm",
              "arch": "x86_64",
              "path": "/releases/xconnect/latest-43702841981-33947f3/xconnect-linux-x86_64.rpm",
              "size": 70864800,
              "sha256": "<sha256-hex>",
              "primary": false,
              "audience": "end_user",
              "githubUrl": "https://github.com/ai-workspace-xstream/xconnect-app/releases/download/latest-43702841981-33947f3/xconnect-linux-x86_64.rpm"
            },
            {
              "name": "xconnect-linux.zip",
              "format": "zip",
              "arch": "x64",
              "path": "/releases/xconnect/latest-43702841981-33947f3/xconnect-linux.zip",
              "size": 34393031,
              "sha256": "<sha256-hex>",
              "primary": false,
              "audience": "end_user",
              "githubUrl": "https://github.com/ai-workspace-xstream/xconnect-app/releases/download/latest-43702841981-33947f3/xconnect-linux.zip"
            }
          ]
        },
        {
          "id": "android",
          "label": "Android",
          "labelZh": "Android",
          "arch": "universal",
          "supportStatus": "supported",
          "packages": [
            {
              "name": "app-release.apk",
              "format": "apk",
              "arch": "universal",
              "path": "/releases/xconnect/latest-43702841981-33947f3/app-release.apk",
              "size": 187318149,
              "sha256": "<sha256-hex>",
              "primary": true,
              "audience": "end_user",
              "githubUrl": "https://github.com/ai-workspace-xstream/xconnect-app/releases/download/latest-43702841981-33947f3/app-release.apk"
            }
          ]
        },
        {
          "id": "ios",
          "label": "iOS",
          "labelZh": "iOS",
          "arch": "arm64",
          "supportStatus": "supported",
          "packages": [
            {
              "name": "xconnect.ipa",
              "format": "ipa",
              "arch": "arm64",
              "path": "/releases/xconnect/latest-43702841981-33947f3/xconnect.ipa",
              "size": 22107195,
              "sha256": "<sha256-hex>",
              "primary": false,
              "audience": "sideload",
              "githubUrl": "https://github.com/ai-workspace-xstream/xconnect-app/releases/download/latest-43702841981-33947f3/xconnect.ipa"
            }
          ]
        }
      ]
    }
  },
  "history": [
    {
      "tag": "latest-43702841981-33947f3",
      "version": "1.0.0",
      "buildNumber": "1",
      "channel": "latest",
      "publishedAt": "2026-11-15T10:29:28Z",
      "matrixPath": "/releases/xconnect/latest-43702841981-33947f3/matrix.json"
    }
  ]
}
```

Once the first `v*` tag ships, `channels.stable` populates and `defaultChannel` flips to `"stable"`; subsequent `main` builds update only `channels.latest` and `history[]` (latest 10 entries).

### 5.4 Atomic Publish Order (Zero 404 Window)

1. Upload `<tag>/*`, `<tag>/SHA256SUMS.txt`, and `<tag>/matrix.json` to Aliyun OSS and Cloudflare R2 in parallel.
2. `HEAD`-verify every `<tag>/*` object on both mirrors against expected byte lengths.
3. Read existing `release-matrix.json` (or initialize if absent), update only `channels.<channel>`, deduplicate and prepend to `history` (cap 10).
4. Overwrite `channels/<channel>.json` and `release-matrix.json` (`Cache-Control: public, max-age=60, must-revalidate`).
5. Purge Aliyun CDN for `/releases/xconnect/release-matrix.json` and `/releases/xconnect/channels/*` (R2 expires automatically in 60s).

---

## 6. Vault KV v2 and GitOps Contracts (Phase 2: `ai-workspace-infra/gitops`)

Secrets stay in `<env>`-isolated Vault KV v2 paths; non-secret domains, toggles, matrix paths, and store placeholders stay in GitOps.

### 6.1 Vault KV v2 Paths & Least Privilege

| Vault KV v2 Path (root `kv/`) | Required Keys | Consumer | Least-Privilege Scope |
| :--- | :--- | :--- | :--- |
| `kv/<env>/platform/storage/aliyun-oss` | `access_key_id`, `access_key_secret`, `region`, `bucket`, `endpoint`, `cdn_domain` | `github-actions-xconnect-app` (JWT OIDC) | Dedicated RAM user: `PutObject`/`GetObject`/`HeadObject` on target bucket + CDN `RefreshObjectCaches` for `cn-dl.svc.plus` only |
| `kv/<env>/platform/storage/cloudflare-r2` | `account_id`, `access_key_id`, `secret_access_key`, `bucket`, `endpoint` | `github-actions-xconnect-app` (JWT OIDC) | Scoped R2 token: Object R/W on target bucket only |
| `kv/<env>/services/download-channels` *(reserved)* | `CN_OSS_CDN_AUTH_KEY` *(unused initially)* | `web-saas-secrets-reader` (ESO → `web-saas-prod`) | Needed only if migrating to CDN Type-A short-lived signed URLs |

### 6.2 CN Aliyun OSS Security Baseline

1. **Bucket + CDN**: prefer private bucket + Aliyun CDN private-bucket origin auth (blocks direct `*.aliyuncs.com` bypass).
2. **Bandwidth cap**: enable CDN **Bandwidth Cap** and usage alerts on `cn-dl.svc.plus`; fall back cleanly to `dl.svc.plus` or GitHub Release if tripped.
3. **TLS & CORS**: enforce HTTPS + HTTP/2; allow CORS reads on matrix JSON only from `https://console.svc.plus` and `https://xworktech.com`.

### 6.3 GitOps Config Templates (`services/prod-k3s-v6/web-saas-prod/`)

#### (1) `download-channels-configmap.yaml`

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: web-saas-download-channels
  namespace: web-saas-prod
data:
  download-channels.json: |
    {
      "schemaVersion": 1,
      "mirrors": {
        "cn": {
          "id": "cn-oss",
          "provider": "aliyun-oss",
          "baseUrl": "https://cn-dl.svc.plus",
          "label": "China Mainland (Aliyun OSS)",
          "labelZh": "中国大陆镜像（阿里云 OSS）",
          "authMode": "public-cdn-capped",
          "enabled": true
        },
        "global": {
          "id": "global-r2",
          "provider": "cloudflare-r2",
          "baseUrl": "https://dl.svc.plus",
          "label": "Global (Cloudflare R2)",
          "labelZh": "全球镜像（Cloudflare R2）",
          "authMode": "public",
          "enabled": true
        }
      },
      "products": {
        "xconnect": {
          "matrixPath": "/releases/xconnect/release-matrix.json",
          "stores": {
            "ios": [
              {
                "id": "app-store",
                "name": "App Store",
                "nameZh": "App Store（海外区）",
                "status": "coming_soon",
                "url": "",
                "availableInCn": false,
                "note": "App Store submission in preparation.",
                "noteZh": "App Store 审核上架准备中，预留跳转入口。"
              },
              {
                "id": "testflight",
                "name": "TestFlight",
                "nameZh": "TestFlight 公测",
                "status": "coming_soon",
                "url": "",
                "availableInCn": true,
                "note": "TestFlight public link will appear here once published.",
                "noteZh": "TestFlight 内测链接即将开放，后续将优先服务 iOS 用户。"
              }
            ],
            "android": [
              {
                "id": "google-play",
                "name": "Google Play",
                "nameZh": "Google Play",
                "status": "coming_soon",
                "url": "",
                "availableInCn": false,
                "note": "Google Play listing in preparation; use direct APK meanwhile.",
                "noteZh": "Google Play 暂未上架，请使用下方官方 APK 直装包。"
              }
            ],
            "windows": [
              {
                "id": "microsoft-store",
                "name": "Microsoft Store",
                "nameZh": "Microsoft Store",
                "status": "coming_soon",
                "url": "",
                "availableInCn": true,
                "note": "Microsoft Store package in preparation; MSI/ZIP direct install is available.",
                "noteZh": "Microsoft Store 暂未上架，当前提供 MSI 与 ZIP 直装包。"
              }
            ],
            "macos": [
              {
                "id": "mac-app-store",
                "name": "Mac App Store",
                "nameZh": "Mac App Store",
                "status": "coming_soon",
                "url": "",
                "availableInCn": false,
                "note": "Mac App Store listing in preparation; use DMG direct install meanwhile.",
                "noteZh": "Mac App Store 暂未上架，当前提供 DMG 直装包。"
              }
            ]
          }
        }
      }
    }
```

*(Note: `labelZh`, `nameZh`, and `noteZh` values above are intentional localized Chinese UI strings displayed to Chinese-locale visitors by Portal.)*

#### (2) `helmrelease.yaml` Mount and Env Vars

```yaml
# 1. postRenderers -> web-saas-console -> containers[name=console].env:
- name: DOWNLOAD_CHANNELS_CONFIG_PATH
  value: /etc/console/download-channels.json
- name: ALLOW_REMOTE_DL_FETCH
  value: "true"

# 2. values.console.singleContainer.volumes:
- name: download-channels
  configMap:
    name: web-saas-download-channels

# 3. values.console.singleContainer.volumeMounts:
- name: download-channels
  mountPath: /etc/console/download-channels.json
  subPath: download-channels.json
  readOnly: true
```

Register `- download-channels-configmap.yaml` in `services/prod-k3s-v6/web-saas-prod/kustomization.yaml` (plus matching `sit`/`uat` manifests).

#### (3) Vault ACL Policy & JWT Role (`gitops/security/vault/`)

- `policies/github-actions-xconnect-app.yaml`: read-only on `kv/data/prod/platform/storage/{aliyun-oss,cloudflare-r2}` (plus existing `kv/data/github-actions/xconnect-app`) and corresponding `kv/metadata/...`.
- `roles/github-actions-xconnect-app.yaml`: `bound_audiences: ["vault"]`, scoped strictly to `repository: ai-workspace-xstream/xconnect-app` and protected refs (`main`, `release/v*`, `refs/tags/v*`); zero PR access.

---

## 7. CI Release Matrix Sync and Observability (Phase 3: `xconnect-app` + `observability`)

### 7.1 Extended `build-and-release.yml` Flow

```text
prepare-release (app_version / build_number / msi_version / release_channel / release_tag)
   └──▶ build (5-platform matrix: linux/x64, windows/x64, macos/arm64, ios/arm64, android/universal)
           └──▶ release (upload GitHub Release artifacts)
                   ├──▶ sync-release-matrix (Vault OIDC -> matrix.json & release-matrix.json -> atomic OSS & R2 sync)
                   └──▶ update-readme (reuse matrix.json to refresh README download table)
```

Key steps:
1. Extend `scripts/ci/compute_release_metadata.sh` to output `app_version`, `build_number`, `msi_version`, `release_channel` (`stable` / `release-branch` / `latest` / `build`), and 7-char `commit_sha`.
2. Add `sync-release-matrix` job (`needs: [prepare-release, build, release]`; never on PRs) using `hashicorp/vault-action@v4` (`method: jwt`, `role: github-actions-xconnect-app`, `jwtGithubAudience: vault`).
3. Add `scripts/ci/build_release_matrix.py`: tags `app-release.aab` as `store_only`, excludes `xconnect.app.zip` and `xconnect-latest-*.dmg` as `internal`, hashes the 9 user-facing artifacts into `<tag>/SHA256SUMS.txt` and `<tag>/matrix.json`, and merges `release-matrix.json` preserving the other channel and latest 10 `history[]` entries.
4. Parallel upload `<tag>/*` (`immutable`), `HEAD`-verify sizes, overwrite `channels/<channel>.json` and `release-matrix.json` (`max-age=60`), purge Aliyun CDN, and `curl -fsSI` probe both mirrors.
5. Switch `scripts/update_readme_downloads.py` to consume `matrix.json` and retire legacy `scripts/ci/remote_release_sync.sh`.

### 7.2 Blackbox Probes (`observability-prod`)

Add 3 HTTP 200 probes in `gitops/services/prod-k3s-v6/observability-prod/agent-release.yaml`:
- `https://cn-dl.svc.plus/releases/xconnect/release-matrix.json` (`service: xconnect-mirror-cn`)
- `https://dl.svc.plus/releases/xconnect/release-matrix.json` (`service: xconnect-mirror-global`)
- `https://console.svc.plus/download?product=xconnect` (`service: console`, `route: /download`)

---

## 8. Phased Task Matrix and Acceptance Criteria (Phase 1–3)

### 8.1 Phase 1: `ai-workspace-services/portal` (Pure Presentation & Config)

| Task ID | Repo & Files | Deliverable | Acceptance |
| :--- | :--- | :--- | :--- |
| **P1-1** | `portal`: `src/lib/download/channels.ts` | GitOps `download-channels.json` loader, defaults, region/channel resolver, signing hook | Unit tests cover mounted config & fallback defaults |
| **P1-2** | `portal`: `src/lib/download/release-matrix.ts`, `catalog.ts` | Matrix fetch + fallback; bypass regex guessing when `matrixPath` exists | `vitest run src/lib/download` green; shows all formats minus `.aab`/`xconnect.app.zip` |
| **P1-3** | `portal`: `src/app/download/page.tsx` | Read `cf-ipcountry` & `searchParams`, default CN to `cn` mirror | Tests confirm CN→`cn-dl.svc.plus`, US→`dl.svc.plus` |
| **P1-4** | `portal`: `src/components/download/DownloadCatalog.tsx` | Switchers, store placeholders, format pills, SHA-256 copy, iOS sideload disclosure, fallback badge | `build` / `tsc --noEmit` / Vitest green; clean mobile & desktop layout |

### 8.2 Phase 2: `ai-workspace-infra/gitops` (Vault KV & K8s Mount)

| Task ID | Repo & Files | Deliverable | Acceptance |
| :--- | :--- | :--- | :--- |
| **P2-1** | `gitops`: `download-channels-configmap.yaml` & `kustomization.yaml` | Dual mirrors, `matrixPath`, 4 store `coming_soon` slots | `kubectl kustomize` valid JSON |
| **P2-2** | `gitops`: `helmrelease.yaml` (plus `sit`/`uat`) | Mount `/etc/console/download-channels.json`, set env vars | Pod reads file cleanly, zero CrashLoopBackOff |
| **P2-3** | `gitops`: `security/vault/{policies,roles}/github-actions-xconnect-app.yaml` | Read-only OIDC Role & Policy for storage KV paths | `validate-vault-env-isolation.py` passes |
| **P2-4** | Ops bootstrap (Vault + DNS/CDN) | Populate Vault KV creds; configure `cn-dl.svc.plus` (OSS+CDN+cap) & `dl.svc.plus` (R2) | Valid TLS on both; CDN bandwidth cap alert active |

### 8.3 Phase 3: `xconnect-app` & Observability

| Task ID | Repo & Files | Deliverable | Acceptance |
| :--- | :--- | :--- | :--- |
| **P3-1** | `xconnect-app`: `scripts/ci/compute_release_metadata.sh` | Emit `app_version`, `build_number`, `msi_version`, `release_channel`, `commit_sha` | Shell tests cover `v*`, `release/v*`, `main` |
| **P3-2** | `xconnect-app`: `scripts/ci/build_release_matrix.py` | Build `SHA256SUMS.txt`, `<tag>/matrix.json`, merged `release-matrix.json` | Channel merge preserves peer channel; deduped ordered `history` |
| **P3-3** | `xconnect-app`: `build-and-release.yml` & `update_readme_downloads.py` | Add `sync-release-matrix` job; align README source | Release green; both mirrors serve matching version & SHA-256 |
| **P3-4** | `gitops`: `observability-prod/agent-release.yaml` | Add 3 blackbox probes | All 3 report `probe_success == 1` in VictoriaMetrics |

### 8.4 Pre-Launch Checklist, IaC, and SaaS Role Automation (`P2-4`)

Layered architecture: **GitOps** (`resources/svc.plus/prod/client-mirrors/mirrors.yaml` + Vault OIDC roles) + **IaC** (`iac_modules/terraform-hcl-standard/client-mirrors/` + `client-mirrors-iac.yml`) + **Playbooks SaaS Role** (`roles/saas/client_mirrors/`, `configure_client_mirrors.yml`, `client-mirrors-reconcile.yml`).

1. Reuse existing `kv/prod/serverless/cloudflare` and `kv/CICD/prod/iac_state`; bootstrap only Aliyun AK/SK (`kv/prod/platform/alicloud`):
   ```bash
   cd /Users/shenlan/workspaces/ai-workspace-infra/playbooks/roles/saas/client_mirrors/files
   export VAULT_ADDR="https://vault.svc.plus"

   # Verify existing Cloudflare entry (no overwrite needed)
   ./bootstrap-admin-vault-kv.sh --provider cloudflare --preflight

   # First-time bootstrap for Aliyun admin AK/SK -> kv/prod/platform/alicloud
   ./bootstrap-admin-vault-kv.sh --provider alicloud
   ```
2. Reconcile via **Option A** (`ansible-playbook -i 'localhost,' configure_client_mirrors.yml -e client_mirrors_mode=plan` then `apply`, or `client-mirrors-reconcile.yml`) or **Option B** (`client-mirrors-iac.yml` using `kv/CICD/prod/iac_state`). Both write scoped creds back to `kv/prod/platform/storage/{cloudflare-r2,aliyun-oss}` and verify `releases/_health/probe.json` returns `200` with CORS headers on both endpoints.
3. For new products (`xworkmate`, etc.), add a `github-actions-<repo>` OIDC role granting read-only access to the same two storage KV paths. Configure Aliyun CDN Usage Cap (and optional CAS cert / 301 redirect in `mirrors.yaml`). Once first `sync-release-matrix` passes, set `XCONNECT_REQUIRE_MIRROR_SYNC=true` in `xconnect-app` and verify:
   ```bash
   curl -fsSI https://cn-dl.svc.plus/releases/xconnect/release-matrix.json
   curl -fsSI https://dl.svc.plus/releases/xconnect/release-matrix.json
   curl -fsSI "https://console.svc.plus/download?product=xconnect"
   ```

### 8.5 Rollback Strategy

- **Portal rollback**: set `enabled: false` on any degraded mirror in the GitOps ConfigMap to fall back automatically to the healthy mirror or GitHub Release with zero frontend redeploy.
- **CI matrix rollback**: because `<tag>/*` is immutable, repoint `channels/<channel>.json` and `release-matrix.json` to the previous stable entry in `history[]` and purge CDN to revert in seconds.
