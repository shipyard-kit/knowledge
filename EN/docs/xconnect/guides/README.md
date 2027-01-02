---
title: XConnect Client Installation, Usage, and Network Troubleshooting Guides
description: This directory collects XConnect client onboarding, common network troubleshooting, and system configuration guides for end users and technical support staff—clear, copyable, and executable step by step.
entity: xconnect
doc_type: guide
lang: en
status: published
tags:
  - xconnect
  - networking
  - operations
---

# XConnect User Guides and Troubleshooting

This directory collects XConnect client onboarding, common network troubleshooting, and system configuration guides for end users and technical support staff—clear, copyable, and executable step by step.

## 1. XConnect Client Quick Onboarding (3 Steps)

1. **Sign in and pick a node**: Open XConnect, sign in under **Connectors** to sync your account's nodes (or tap **`+`** in the top-right to import locally / scan a QR code), then return to the home screen, select a node, and connect (approve the system VPN/secure tunnel permission on first launch).
2. **Traffic mode (Settings → Routing)**: Defaults to **Smart Routing** (domestic domains and LAN bypass directly; international traffic goes through the node). If an overseas app fails to route through the tunnel, switch to **Global Proxy**; it takes effect on the next connection.
3. **Encrypted DNS (Settings → DNS)**: DoH and **Tunnel DNS over Proxy** are enabled by default. After changing DNS settings, disconnect and reconnect the tunnel to apply.

## 2. In-App 3-Step Quick Self-Check (By Symptom)

| Common Symptom | First Action Inside the XConnect App | If Still Unresolved (OS Guide Links) |
| :--- | :--- | :--- |
| Cannot connect / high latency / drops | **Settings → Diagnostics → Start Diagnostics** (inspects latency and packet loss across device → router → node and detects conflicting VPNs / game boosters) | Compare using a phone hotspot; check node health or the [Console](https://xconnect.svc.plus/panel) |
| Connected, but overseas domains won't open | **Settings → Repair** (one-tap "Flush DNS Cache" or reset tunnel) | [Windows DNS Fix](dns-cache-cleanup-and-fix-windows.md) / [macOS](dns-cache-cleanup-and-fix-macos.md) / [Linux](dns-cache-cleanup-and-fix-linux.md) / [iOS](dns-cache-cleanup-and-fix-ios.md) / [Android](dns-cache-cleanup-and-fix-android.md) |
| Nodes grayed out / sync failed | Check the top **bell notification** on the home screen + **Connectors → Sync Now** | [Console & Subscription Management](https://xconnect.svc.plus/panel) |
| Cannot install overseas apps in CN / missing from store | — | See the matching platform under "CN Environment Overseas Software Download & Installation Guides" below |

*(To inspect your public egress IP and system environment, use **Settings → System Settings → App Privacy Check**.)*

## 3. Full Platform Guide Directory

- **DNS Cache Cleanup & Overseas Domain Resolution Fix (Primary `1.1.1.1` / Secondary `8.8.8.8`)**
  - [Windows](dns-cache-cleanup-and-fix-windows.md) (includes one-click `.bat` script and Win11/Win10 manual steps)
  - [macOS](dns-cache-cleanup-and-fix-macos.md) (GUI DNS setup, encrypted DNS, and terminal cache flush)
  - [Linux (Modern GNOME / KDE)](dns-cache-cleanup-and-fix-linux.md) (GNOME Settings, KDE Plasma 6 System Settings, and `resolvectl` cache flush)
  - [iOS](dns-cache-cleanup-and-fix-ios.md) (Wi-Fi DNS setup, browser and system cache cleanup)
  - [Android](dns-cache-cleanup-and-fix-android.md) (Private DNS DoT, static Wi-Fi DNS, and browser cache cleanup)

- **CN Environment Overseas Software Download & Installation Guides (Overcoming Local Network & OS Restrictions)**
  - [Windows](cn-app-install-windows.md) (official site/GitHub downloads, `winget`, Microsoft Store region switch, SmartScreen, and runtime libraries)
  - [macOS](cn-app-install-macos.md) (App Store foreign Apple ID switch, Homebrew proxy, fixing "damaged / unidentified developer")
  - [Linux (Mirrors / Repo)](cn-app-install-linux.md) (Ubuntu/Debian/Fedora/Arch domestic mirrors, Flathub acceleration, and terminal proxy)
  - [LoongArch (Reserved)](cn-app-install-loongarch.md) (`loong64` mirrors and LATX/container extension placeholder)
  - [iOS (Switch Overseas Apple ID)](cn-app-install-ios.md) (safe App Store region switching without signing out of iCloud, tax-free state registration tips, and FAQ)
  - [Android (Customized Domestic ROM Workarounds)](cn-app-install-android.md) (enabling GMS, bypassing Pure Mode blocks, avoiding store hijacking, and genuine APK sources)

> **Platform support boundary**: Other proprietary domestic OS ecosystems (including Huawei / HarmonyOS, etc.) are outside the scope of support. *"Those who chose to stay 'far ahead' shouldn't casually look into the distance."*

## 4. Useful Links and Advanced Extensions

- Cross-platform client downloads: [https://xconnect.svc.plus/download?product=xconnect](https://xconnect.svc.plus/download?product=xconnect)
- Console, nodes, and subscription management: [https://xconnect.svc.plus/panel](https://xconnect.svc.plus/panel)
- Single-VPS port 443 one-click self-host script (Fluxgate-443): [https://github.com/ai-workspace-xstream/Xray-examples/tree/main/Fluxgate-443](https://github.com/ai-workspace-xstream/Xray-examples/tree/main/Fluxgate-443)
- Technical support email: `support@xworktech.com`
- Consolidated index of XConnect architecture, plans, runbooks, and postmortems: [docs/reference/xconnect-docs/](../docs/README.md)
