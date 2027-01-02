---
title: "XWorkmate Mobile Preview: Minimalist XConnect Design, Unified IAM/MFA, and On-the-Go Agent Approvals"
description: "Product preview of XWorkmate Mobile for iOS and Android: direct dsh-xworkmate-account sync without extra host plugins, unified IAM/MFA QR sign-in, three-surface ecosystem integration, and lightweight mobile editing."
entity: xworkmate
doc_type: blog
lang: en
slug: xworkmate-mobile-preview
translationKey: xworkmate-mobile-preview
status: published
date: 2027-01-02
updated: 2027-01-02
author: Haitao Pan / XWork Technologies LLC
cover: /content/07-product-updates/assets/cover-xworkmate-mobile-preview.webp
categories:
  - Product Updates
tags:
  - xworkmate
  - xconnect
  - ai-agents
  - security
  - deepseek-harness
---

# XWorkmate Mobile Preview: Minimalist XConnect Design, Unified IAM/MFA, and On-the-Go Agent Approvals

![XWorkmate Mobile Preview Cover](/content/07-product-updates/assets/cover-xworkmate-mobile-preview.webp)

Over the past few months, **XWorkmate** stabilized its Desktop (macOS, Windows, Linux) and multi-tenant Cloud-Web editions with isolated workspaces, 12 AgentTeams scenario templates, 17 published `awesome-dsh-plugin` packages, bidirectional Cloud Handoff, and zero-disk Vault KV secret handling.

Today we are sharing a visual and architectural preview of **[`shipyard-products/Xworkmate-mobile`](https://github.com/shipyard-products/Xworkmate-mobile)** (iOS TestFlight **`1.2.6 (11)`** uploaded and processing, with Wave 1–4 execution actively underway).

From day one, the product boundary stays intentionally focused: **not a cramped phone IDE and not a cartoon chat wrapper**. Instead, it concentrates on four essentials:

1. **Grok-Bot-style simplicity**: check live remote tasks, send quick follow-ups, and tap `Approve Once` or `Reject` inline.
2. **Unified IAM / MFA QR hub**: approve browser and desktop sign-ins across XWorkmate Cloud, Console, and XWorkTech using a 6-digit visual match code.
3. **Direct `dsh-xworkmate-account` sync**: no extra mobile host plugin and no per-machine Bearer token copy-pasting.
4. **Shared XConnect design language**: crisp light and dark engineering surfaces derived directly from the XConnect mobile app.

---

## 1. Tiled Showcase: Six Core Minimalist Screens

Here is the 6-screen overview of the cartoon-free mobile design system:

![XWorkmate Mobile 6-Screen Minimalist UI Overview](/content/07-product-updates/assets/xworkmate-mobile-ui-tiled-6up.webp)

### Screen-by-Screen Gallery

| 01 Home · Pinned Approvals | 02 Session Detail · Minimal Stream | 03 Toolbox · Core Grid |
| :---: | :---: | :---: |
| ![Home and Pinned Approvals](/content/07-product-updates/assets/screen-01-home.webp) | ![Session Detail and Inline Approval](/content/07-product-updates/assets/screen-02-session-approval.webp) | ![Toolbox Grid](/content/07-product-updates/assets/screen-03-toolbox.webp) |
| Node pill + pinned `Needs You` banner + active runs + quick composer | Collapsible single-line tool rows, inline approval card, one-tap stop | Hero QR/MFA action + Approvals & Diff + 12 AgentTeams template sync |

| 04 QR Sign-In · MFA Match Code | 05 Quick Edit & Diff Review | 06 Account · Unified IAM & SSO |
| :---: | :---: | :---: |
| ![QR Sign-In and MFA Match Code](/content/07-product-updates/assets/screen-04-qr-mfa.webp) | ![Quick Edit and Diff Review](/content/07-product-updates/assets/screen-05-diff-edit.webp) | ![Account and Unified IAM](/content/07-product-updates/assets/screen-06-account-iam.webp) |
| 6-digit visual match code with Face ID presence gate and single-use session grant | `#1B202A` console-style diff viewer, policy tweaks, and feedback reply | Unified status for `xworkmate-cloud`, `console`, and `xworktech.com` |

### Navigation Drawer & All Features Grid

| Navigation Drawer (Cartoon-Free) | All Features (4-Group 2-Column Grid) |
| :---: | :---: |
| ![Navigation Drawer](/content/07-product-updates/assets/screen-07-drawer.webp) | ![All Features Grid](/content/07-product-updates/assets/screen-08-all-features.webp) |
| Account device & Cloud status card + editable top 8 engineering shortcuts | Sessions, Hosts & Cloud, Unified IAM & Security, and Settings |

### Continuing the XConnect Light & Dark Palette

![XWorkmate Mobile Light vs Dark Mode Comparison](/content/07-product-updates/assets/xworkmate-mobile-light-dark-compare.webp)

All colors, status semantics, and radii follow the canonical XConnect tokens (`xconnect-app/lib/utils/app_theme.dart` / `xworktech.com`):

- **Surfaces & Cards**: Light `#F8F9FA` / `#FFFFFF` with `1px #E3E7EE`; Dark `#141920` / `#232A36` with `#414E62`.
- **Primary Brand Blue**: Light `#0058BD` (pill CTAs); Dark `#3E658E` fills with `#A1C0E8` highlights.
- **Status Semantics (no neon colors)**: Connected / Positive `#236CA7` / `#DFEFFC`; `Needs You` warnings `#A3580B` / `#FDF4E7` / `#F6DEBA`; Reject / Error `#C23B38` / `#FDEBEA`; Diff / Console wells `#1B202A` / `#0B1017`.
- **Corner Radii (`AppRadius`)**: Strictly 3 steps — `8px` (sunken wells & code rows), `16px` (cards & inputs), and `999px` (pill CTAs & status chips).

---

## 2. Architecture Shift: Direct `dsh-xworkmate-account` Sync (Zero Extra Host Plugin)

Earlier drafts assumed an additional host plugin (`dsh-mobile-plugin` on `/api/mobile/v1/*`) and manual per-host Bearer token pairing. The locked architecture removes that layer completely:

> **No `dsh-mobile-plugin` dependency.** Mobile connects directly to the same **`dsh-xworkmate-account` + `dsh-cloud-handoff` + managed Bridge `/acp/rpc` (`xworkmate.sync.*`) + `accounts.svc.plus` `/api/v1/sessions`** bus already running across Desktop and Cloud-Web.

Signing in with the same account automatically syncs active tasks across devices. Private overlay links (`xconnect://join/...`) remain optional for private network reachability rather than a prerequisite for session sharing.

```mermaid
flowchart TB
  subgraph Eco["XWorkTech Open-Source Ecosystem (Official Cloud / Self-Hosted)"]
    Portal["xworktech.com\nPortal · Docs · Template Catalog"]
    Cloud["xworkmate-cloud.svc.plus\nCloud-Web + dsh-xworkmate-account"]
    Console["console.svc.plus\nUnified Console (portal BFF)"]
    IAM["accounts.svc.plus\nUnified IAM · MFA · /api/v1/sessions"]
    Bridge["xworkmate-bridge.svc.plus/acp/rpc\nxworkmate.sync.* + session.*"]
    XZ["xconnect-zero.svc.plus\nOptional Private Overlay"]
  end

  subgraph Desktop["Desktop Plane"]
    App["XWorkmate Desktop\ndsh-xworkmate-account + dsh-cloud-handoff"]
  end

  subgraph Mobile["XWorkmate Mobile (iOS / Android)"]
    UI["4-Tab Minimalist Shell\nHome · Sessions · Toolbox · Account"]
    Auth["Unified IAM / MFA + Face ID Gate"]
    QR["Unified QR & Deep-Link Router"]
  end

  UI --> Auth
  UI --> QR
  Auth -->|"HTTPS + Bearer session_token"| IAM
  QR -->|"6-Digit Match-Code Approval"| IAM
  QR -->|"xworkmate://handoff"| UI
  QR -.->|"Optional xconnect://join"| XZ
  UI -->|"Bearer BRIDGE_AUTH_TOKEN"| Bridge
  App <--> Bridge
  Cloud <--> Bridge
  Portal --- IAM
  Console --- IAM
```

For open-source self-hosted deployments, `EcosystemProfile` reads `.well-known/xworkmate-ecosystem.json` with strict `https://` validation, explicit confirmation across all 7 origins, and `(profileId, accountId)` secure-storage bucketing.

---

## 3. Unified IAM / MFA & Three-Surface Ecosystem Integration

1. **System-Browser OAuth2 + MFA + Local Biometric Gate**
   - Primary sign-in uses RFC 8252 system-browser **OAuth2 + PKCE S256** (`client_id=xworkmate-mobile` with Universal Links / App Links, replacing fragile loopback listeners).
   - Secondary sign-in supports password + **6-digit TOTP MFA**. Face ID / Android Biometric acts strictly as a local presence gate (never replacing server-side `aal2` MFA), paired with install-anchor cleanup and 5-step atomic sign-out.
2. **One Unified QR & Deep-Link Router**
   - **Cross-device QR approval (`M06` / `M07`)**: browser/desktop displays a QR code; mobile confirms target origin, device summary, and a **6-digit visual match code** (RFC 8628 §5.4) before granting a single-use independent session.
   - **Zero-token handoff**: `xworkmate://handoff?sessionId=<id>&source=desktop|cloud` opens the shared session directly.
   - **Optional private overlay**: parses `xconnect://join/...` with strict `https://` controller validation.
3. **Three Isolated Ecosystem Surfaces**

| Surface | Mobile Presentation | Auth Mechanism | Isolation Rule |
| :--- | :--- | :--- | :--- |
| **`xworkmate-cloud.svc.plus`** | Native device aggregation + isolated Portal WebView | API `session_token`; Web one-time Portal Hand-off | Never inject NativeBridge |
| **`console.svc.plus`** | Account hub → isolated Portal WebView (tenants/nodes/audit) | One-time Portal Hand-off (browser SSO fallback) | Cookies wiped on sign-out |
| **`xworktech.com`** | In-app system browser (`SFSafariViewController` / Custom Tabs) | **Zero credentials / zero cookies** | Never attach tokens or internal headers |

---

## 4. Focused Mobile Editing Roadmap (P0 / P1 / P2)

| Priority | Capability | Details | Minimum Scope |
| :--- | :--- | :--- | :--- |
| **P0** | Shared Incremental Sync | Cursor replay by `(sessionId, afterSeq)` with automatic full resync on `truncated` | Seamless resume across reconnects |
| **P0** | Composer & Crash-Safe Drafts | Multiline Markdown input, per-account/session drafts, idempotent `clientRequestId`, CAS conflict handling (`-32009` / `409`) | Zero lost drafts or duplicate sends |
| **P0** | Inline `Needs You` Approvals | Structured approval & Q&A cards with quick chips and `Approve Once` / `Reject` | First valid revision wins |
| **P0** | Explicit Attachments | User-selected files/images via `file_selector` with pre-send preview | No implicit local directory scans |
| **P1** | Diff Review & Annotations | Console-styled hunk review with line-level feedback sent back to the thread | Review & comment, not a full IDE |
| **P1** | Templates & Memory Micro-Edits | Forms for 12 AgentTeams scenarios, shared memory tombstones, masked Env/Vault key-ref toggles | Zero plaintext secrets shown |
| **P2** | Advanced Control Plane | Remote desktop / Bridge PTY, `cloud-agent-teams`, voice-to-edit | Scheduled after P0/P1 stabilize |

---

## 5. Wave 0–4 Delivery Roadmap

- **Current Baseline**: iOS **`1.2.6 (11)`** on `shipyard-products/Xworkmate-mobile` is signed with `Apple Distribution` and uploaded to TestFlight; the full UI spec, interactive prototype, and pure Flutter theme reference (`xworkmate_theme_reference.dart`) are checked into the repository.
- **Wave 0**: Lock `xworkmate.sync.*` RPC, `/api/v1/sessions` routing ownership, OAuth client, and QR transaction specs.
- **Wave 1**: Adopt `lib/theme/xworkmate_theme.dart`, refactor the 4-Tab shell & drawer, and deliver `EcosystemProfile`, `MobileAuthController`, and unified QR routing.
- **Wave 2**: Wire Cloud / Console / XWorkTech portals plus native Universal/App Link OAuth, Face ID, and privacy overlay.
- **Wave 3**: Switch fully to the account sync bus (removing legacy `/api/mobile/v1/*`) and ship P0 approvals/drafts plus P1 diff review, templates, and memory micro-edits.
- **Wave 4**: Evaluate remote desktop/PTY, `cloud-agent-teams`, and voice input.

Explore the ecosystem and share feedback:

- Mobile repository: [github.com/shipyard-products/Xworkmate-mobile](https://github.com/shipyard-products/Xworkmate-mobile)
- Product page: [xworktech.com/products/xworkmate/](https://xworktech.com/products/xworkmate/)
- Cloud-Web workspace: [xworkmate-cloud.svc.plus](https://xworkmate-cloud.svc.plus/)
- Support: [xworktech.com/support/](https://xworktech.com/support/)
