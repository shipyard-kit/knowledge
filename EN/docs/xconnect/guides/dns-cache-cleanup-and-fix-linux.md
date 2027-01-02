---
title: "XConnect Troubleshooting Guide: Linux (GNOME / KDE) DNS Cache Cleanup and Resolution Fix"
description: Linux desktops (Ubuntu, Fedora, Debian, Arch, etc.) obtain DNS from your router or ISP by default. Domestic ISP DNS often caches wrong or stale overseas domain records in systemd-resolved and browsers, so you need to update system DNS and flush both system and browser caches.
entity: xconnect
doc_type: guide
lang: en
status: published
tags:
  - xconnect
  - networking
  - operations
---

# XConnect Troubleshooting Guide: Linux (GNOME / KDE) DNS Cache Cleanup and Resolution Fix

## Why Do Overseas Domains Fail to Open?

Linux desktop distributions (such as Ubuntu, Fedora, Debian, and Arch) obtain DNS from your router or ISP by default. Domestic carrier DNS frequently caches incorrect or stale IP addresses for overseas domains. Even after switching networks or turning on a proxy, old entries can persist inside `systemd-resolved` and your browser, so you must **change system DNS + flush both system and browser caches**.

> **Target configuration for this guide**:
> - **Primary DNS server**: `1.1.1.1` (Cloudflare)
> - **Secondary DNS server**: `8.8.8.8` (Google)

---

## Step 1: Change System DNS (Choose Your Desktop Environment)

### Option A: Modern GNOME (Ubuntu 24.04+ / Fedora Workstation 40+, etc.)

1. Click the status menu in the top-right corner → **Settings** (gear icon).
2. Select **Wi-Fi** in the left sidebar (or **Network** for wired Ethernet).
3. Click the **gear icon** next to your active connection.
4. Switch to the **IPv4** tab:
   - Locate **DNS** and **turn OFF the Automatic toggle**.
   - Enter `1.1.1.1, 8.8.8.8` in the field below (comma-separated).
5. Click **Apply** in the top-right corner to save.
6. *(Recommended)* Toggle the network connection off and back on so the new DNS takes effect immediately.

---

### Option B: Modern KDE Plasma (KDE Plasma 6 / Kubuntu / Fedora KDE, etc.)

1. Open the application menu → **System Settings**.
2. Go to **Network** → **Connections** (or click the settings icon on the tray network applet).
3. Select your active Wi-Fi or wired connection from the middle list.
4. Switch to the **IPv4** tab on the right:
   - Set **Method** to **Automatic (Only addresses)** (recommended so it stops pulling ISP DNS from the router), or keep **Automatic**.
   - Enter `1.1.1.1, 8.8.8.8` in **DNS Servers**.
5. Click **Apply** in the bottom-right corner.
6. Disconnect and reconnect the network to apply.

---

## Step 2: Flush the Linux System DNS Cache

Open a terminal (usually **`Ctrl + Alt + T`**) and run the command for your DNS resolver (most modern distros use `systemd-resolved`):

```bash
sudo resolvectl flush-caches
```
*(On older systems without `resolvectl`, try: `sudo systemd-resolve --flush-caches`)*

Optionally verify the cache is empty:
```bash
resolvectl statistics
```

---

## Step 3: Clear Browser Cache and Enable Secure DNS (Crucial)

1. **Clear the browser's built-in DNS cache**
   - **Chrome**: Navigate to `chrome://net-internals/#dns` → click **`Clear host cache`**.
   - **Edge**: Navigate to `edge://net-internals/#dns` → click **`Clear host cache`**.
2. **Enable encrypted DNS (DoH) in your browser** (prevents ISPs from intercepting plaintext DNS)
   - **Chrome**: Settings → Privacy and security → Security → turn on **Use secure DNS** → select **Cloudflare (1.1.1.1)**.
   - **Edge**: Settings → Privacy, search, and services → Security → turn on **Use secure DNS to specify how to lookup the network address for websites** → select **Cloudflare (1.1.1.1)**.
   - **Firefox**: Settings → Privacy & Security → scroll to **DNS over HTTPS** → select **Increased Protection** → provider **Cloudflare**.
3. **Completely close and reopen your browser**.

---

## Step 4: Verify Resolution

In a terminal, run:
```bash
resolvectl query github.com
```
Or the portable command:
```bash
nslookup github.com
```
If you see normal IP addresses returned via `1.1.1.1` (or `8.8.8.8`), the new configuration is active.

---

## Common Troubleshooting

- **Check for IPv6 interference**: In the same GNOME or KDE network dialog, open the **IPv6** tab, set Method to **Ignore** (or disable automatic DNS), click **Apply**, reconnect, and rerun `sudo resolvectl flush-caches`.
- **How to restore defaults**: Return to the **IPv4** tab, re-enable **Automatic** DNS (or switch Method back to Automatic and clear manual DNS entries), and click **Apply**.
