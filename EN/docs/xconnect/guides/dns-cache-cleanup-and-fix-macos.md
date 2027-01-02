---
title: "XConnect Troubleshooting Guide: macOS DNS Cache Cleanup and Resolution Fix"
description: Macs use ISP-assigned DNS (China Telecom / Unicom / Mobile) by default, which frequently caches wrong or stale overseas domain records. Even after changing networks or turning on a proxy, mDNSResponder and browsers may keep stale entries, requiring both a DNS server change and cache cleanup.
entity: xconnect
doc_type: guide
lang: en
status: published
tags:
  - xconnect
  - networking
  - operations
---

# XConnect Troubleshooting Guide: macOS DNS Cache Cleanup and Resolution Fix

## Why Do Overseas Domains Fail to Open?

Macs use **ISP-assigned DNS (China Telecom / Unicom / Mobile)** by default, which frequently caches wrong or stale IP addresses for overseas domains. Even after switching networks or enabling a proxy, macOS's DNS service (`mDNSResponder`) and browsers can retain old entries, so you need to **replace the ISP DNS + flush system and browser caches**.

> **Target configuration for this guide**:
> - **Primary DNS server**: `1.1.1.1` (Cloudflare)
> - **Secondary DNS server**: `8.8.8.8` (Google)

---

## Step 1: Change macOS System DNS

1. Click the **Apple menu (``)** in the top-left → **System Settings** (macOS Ventura and later; "System Preferences" on older versions).
2. Click **Network** in the left sidebar.
3. Click your active connection (**Wi-Fi** or **Ethernet**) → click **Details...** on the right.
4. Select **DNS** in the left pane of the dialog.
5. Click **`+`** at the bottom of the **DNS Servers** list and add these two entries:
   - `1.1.1.1`
   - `8.8.8.8`
   > *(Grayed-out ISP default IPs are automatically overridden once custom DNS servers are added; if there are old manually added addresses, select them and click **`-`** to remove.)*
6. Click **OK** in the bottom-right to save.

---

## Step 2: Flush the macOS System DNS Cache

1. Press **`Command + Space`** to open Spotlight, type **`Terminal`**, and press Enter.
2. Copy and paste the full line below and press Enter:
   ```bash
   sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder
   ```
3. Enter your **Mac login password** when prompted (no characters appear while typing; press Enter when done).
4. If no error is printed, the flush succeeded.

---

## Step 3: Clear Browser Cache and Enable Secure DNS (Crucial)

Chrome, Edge, and Safari each maintain their own caches; handle them together:

1. **Clear built-in browser DNS cache (Chrome / Edge)**
   - **Chrome**: Open `chrome://net-internals/#dns` → click **`Clear host cache`**.
   - **Edge**: Open `edge://net-internals/#dns` → click **`Clear host cache`**.
2. **Enable encrypted DNS (DoH) in Chrome / Edge**
   - **Chrome**: Settings → Privacy and security → Security → enable **Use secure DNS** → choose **Cloudflare (1.1.1.1)**.
   - **Edge**: Settings → Privacy, search, and services → Security → enable **Use secure DNS** → choose **Cloudflare (1.1.1.1)**.
3. **Fully quit and reopen your browser**: Press **`Command + Q`** (do not merely close the window with the red button), then relaunch.

---

## Step 4: Verify It Took Effect

Run the test command below in **Terminal** (using `github.com` as an example):
```bash
nslookup github.com
```
If `Server:` at the top displays **`1.1.1.1`** and valid IP addresses are returned below, the new system DNS is active.

---

## Common Troubleshooting

- **Check for IPv6 interference**: Under **System Settings → Network → active connection → Details → TCP/IP**, if ISP-provided IPv6 DNS interferes, temporarily change "Configure IPv6" to **Link-local only**, click **OK**, and rerun the Step 2 flush command.
- **Check VPN / proxy software**: If using XConnect or another proxy client, **disconnect and reconnect once** to refresh the virtual interface's DNS takeover state.
- **How to restore defaults**: Return to **Network → Details → DNS**, select `1.1.1.1` and `8.8.8.8`, click **`-`**, and click **OK** to revert to automatic DNS.
