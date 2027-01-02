---
title: "XConnect Troubleshooting Guide: Android DNS Cache Cleanup and Resolution Fix"
description: Android devices use ISP DNS servers (China Telecom / Unicom / Mobile) by default, which often cache incorrect or stale overseas domain IPs. Even after switching networks or turning on a proxy, old entries can linger in Android and mobile browsers.
entity: xconnect
doc_type: guide
lang: en
status: published
tags:
  - xconnect
  - networking
  - operations
---

# XConnect Troubleshooting Guide: Android DNS Cache Cleanup and Resolution Fix

## Why Do Overseas Domains Fail to Open?

Android phones use **carrier DNS servers (China Telecom / Unicom / Mobile)** by default, which frequently cache incorrect or stale IP addresses for overseas domains. Even after switching networks or enabling a proxy, old entries can remain in the OS and browser caches, preventing pages from loading.

> **Target configuration for this guide**:
> - **System-wide encrypted DNS (recommended)**: `one.one.one.one` (maps to `1.1.1.1`)
> - **Static Wi-Fi DNS**: Primary `1.1.1.1` / Secondary `8.8.8.8`

---

## Step 1: Change System DNS (Enabling "Private DNS" Is Recommended)

### Option 1: Enable "Private DNS" (Recommended — Applies to Both Wi-Fi and 4G/5G)

> Works on mainstream Android 9+ devices (Xiaomi/HyperOS, Huawei/Honor, OPPO, vivo, Samsung, Pixel, etc.).

1. Open **Settings** → **Network & internet** (or **Connection & sharing** / **More connections**, depending on vendor; you can also search **`Private DNS`** in Settings).
2. Tap **Private DNS** (some domestic ROMs call it **Encrypted DNS**).
3. Select **Private DNS provider hostname** (or **Designated DNS**).
4. Enter Cloudflare's encrypted DNS hostname:
   ```text
   one.one.one.one
   ```
   *(Note: do not enter the bare IP `1.1.1.1`—Android Private DNS requires a hostname such as `one.one.one.one` or Google's `dns.google`.)*
5. Tap **Save**.

---

### Option 2: Set Static DNS on the Current Wi-Fi Only (Fallback)

If an older router or campus network blocks Private DNS, edit the current Wi-Fi network directly:

1. Open **Settings → WLAN (Wi-Fi)** and tap the **gear / arrow icon** next to the connected network.
2. Tap **Edit** (or **Modify network**) → expand **Advanced options**.
3. Change **IP settings** from **DHCP** to **Static**.
4. Scroll to the DNS fields and enter:
   - **DNS 1**: `1.1.1.1`
   - **DNS 2**: `8.8.8.8`
5. Tap **Save**.

---

## Step 2: Flush the Android System DNS Cache

Android has no standalone flush button; refresh the system cache as follows:

1. Pull down the notification shade, turn **Airplane Mode** ON, wait **10 seconds**, and turn it OFF.
2. If that does not help, reboot the phone once.

---

## Step 3: Clear the Mobile Browser Cache (Crucial)

- **Chrome (Android)**:
  - Open `chrome://net-internals/#dns` in the address bar → tap **`Clear host cache`**.
  - Or open menu → **Settings → Privacy and security → Security → Use secure DNS** → choose **Cloudflare (1.1.1.1)**.
- **Built-in browser / Edge**:
  - Clear **browsing data / cache** in browser settings, then **swipe the browser away from Recents to force-close it** and reopen.

---

## Step 4: Common Troubleshooting

- **"Couldn't connect" after enabling Private DNS**: Your current network (e.g., public Wi-Fi or corporate intranet) blocks encrypted DNS port 853. Switch Private DNS back to **Automatic** or **Off**, and use **Option 2 (static Wi-Fi DNS `1.1.1.1` / `8.8.8.8`)** above.
- **How to restore defaults**: Return to **Settings → Private DNS** and switch back to **Automatic** (or **Off**).
