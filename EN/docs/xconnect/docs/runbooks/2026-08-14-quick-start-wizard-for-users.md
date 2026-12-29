---
title: Wizard-Based Acceleration Node and Client Setup Guide for End Users
description: Provides a complete wizard-driven closed loop—from one-click server deployment to one-click client import and connection—for users who need fast network acceleration to overseas AI services.
entity: xconnect
doc_type: runbook
lang: en
status: published
date: 2026-08-14
category: reference
tags:
- xconnect
- runbook
- quickstart
---

# Wizard-Based Acceleration Node and Client Setup Guide for End Users

- **Created**: 2026-08-14
- **Audience**: Individual developers, heavy AI tool users (Cursor / Claude / ChatGPT / Copilot)
- **Status**: Verified

---

## 🎯 Solution Overview

For users who need to quickly accelerate access to overseas AI services, this guide walks through a complete wizard-style closed loop—from **one-click server deployment** to **one-click client import and connection**.

---

## 🧭 Step-by-Step Instructions

### 1. Prerequisites
- 1 Linux VPS (Ubuntu 22.04 / 24.04 or Debian 12 recommended, with a public IP).
- 1 domain name (e.g., `xhttp.example.com`) with an A record pointing to the VPS's public IP.

### 2. Run the One-Click Deployment Command
SSH into the VPS and run:
```bash
curl -fsSL https://raw.githubusercontent.com/cloud-neutral-toolkit/agent.svc.plus/main/scripts/setup-proxy.sh | \
  bash -s -- --node xhttp.example.com
```

> **Optional flags**:
> - Independent self-hosted mode (no cloud console enrollment): append `--standalone`
> - Binary upgrade only (preserving config): append `--upgrade-only`

### 3. Retrieve Connection Credentials
When deployment finishes, the terminal prints:
- `VLESS XHTTP` link (recommended—best streaming experience)
- `VLESS TCP Vision` link
- Node-specific UUID

### 4. Client Connection

- **Option 1 (Recommended — First-Party Client)**:
  - Go to **[XConnect App Release main-149](https://github.com/ai-workspace-xstream/xconnect-app/releases/tag/main-149)** and download the build for your OS (macOS / Windows / iOS / Linux).
  - Open the app, click Add Node or paste the config link, and enable acceleration.
- **Option 2 (Third-Party Clients)**:
  - Copy the link into **OneXray** / **v2rayN** / **Sing-box** / **Surge**, import it, and enable system proxy.

---

## ⚡ Zero-Ops Managed Cloud Alternative

If you prefer not to maintain your own VPS or domain, use the official managed service directly:
- Visit: **[XConnect Console (https://console.svc.plus/products/xconnect)](https://console.svc.plus/products/xconnect)**
- Supports passwordless sign-in via GitHub / Google OAuth.
