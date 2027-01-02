---
title: "XConnect Troubleshooting Guide: iOS DNS Cache Cleanup and Resolution Fix"
description: On Wi-Fi or cellular networks, iPhones and iPads default to ISP DNS servers (China Telecom / Unicom / Mobile). After poisoned or stale entries are cached, old records can linger in iOS and Safari/Chrome even after enabling a proxy or switching nodes.
entity: xconnect
doc_type: guide
lang: en
status: published
tags:
  - xconnect
  - networking
  - operations
---

# XConnect Troubleshooting Guide: iOS DNS Cache Cleanup and Resolution Fix

## Why Do Overseas Domains Fail to Open?

On Wi-Fi or cellular networks, iPhones and iPads default to **carrier DNS servers (China Telecom / Unicom / Mobile)**. Once incorrect or stale IP addresses are cached, old records can linger in iOS and mobile browsers even after enabling a proxy or switching nodes, blocking web pages from loading.

> **Target configuration for this guide**:
> - **Primary DNS server**: `1.1.1.1` (Cloudflare)
> - **Secondary DNS server**: `8.8.8.8` (Google)

---

## Step 1: Change DNS for the Current Wi-Fi Network

> **Note**: iOS stores Wi-Fi DNS settings per SSID. Update whichever Wi-Fi network you are connected to.

1. Open **Settings** → **Wi-Fi**.
2. Tap the **blue `i` icon** next to your currently connected Wi-Fi network.
3. Scroll down and tap **Configure DNS**.
4. Change from **Automatic** to **Manual**.
5. Delete any existing ISP DNS addresses using the red **`-`** button.
6. Tap **Add Server** and add these two entries in order:
   - `1.1.1.1`
   - `8.8.8.8`
7. Tap **Save** in the top-right corner.

---

## Step 2: Flush the iOS System DNS Cache

iOS does not offer a dedicated "Flush DNS" button, but either of these simple methods forces a refresh:

- **Option A (fastest, 10 seconds)**: Swipe down from the top-right to open **Control Center** → turn **Airplane Mode** ON → wait **10 seconds** → turn **Airplane Mode** OFF.
- **Option B (most thorough)**: Hold the side button (or side + volume) and **restart** the device.

---

## Step 3: Clear Browser Cache

- **Safari**:
  1. Close the tabs that failed to load.
  2. Open **Settings** → **Apps** (or scroll down) → **Safari** → tap **Clear History and Website Data** (or retry in a Private Browsing tab).
- **Chrome (iOS)**:
  1. Tap **`...`** in the bottom-right → **Clear Browsing Data** → check **Cached Images and Files** → tap **Clear Browsing Data**.
  2. Swipe Chrome closed from the app switcher and reopen it.

---

## Step 4: Verify and FAQ

1. Revisit the overseas website that previously failed to open.
2. **If using cellular (4G/5G)**: iOS does not let you manually edit cellular DNS; enable your proxy client (such as XConnect) in global/rule mode or install an encrypted DNS configuration profile.
3. **How to restore defaults**: Return to **Settings → Wi-Fi → blue `i` → Configure DNS**, switch back to **Automatic**, and tap **Save**.
