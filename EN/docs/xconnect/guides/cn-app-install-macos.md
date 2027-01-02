---
title: "XConnect Guide: macOS Client Download, Installation, and Setup"
description: In mainland China, Mac users installing overseas software frequently hit missing App Store apps, slow website/GitHub downloads, hung Homebrew updates, and "damaged" or "unidentified developer" warnings. This guide covers all of them in one place.
entity: xconnect
doc_type: guide
lang: en
status: published
tags:
  - xconnect
  - architecture
---

# XConnect Guide: macOS Client Download, Installation, and Setup

In mainland China, Mac users installing overseas software frequently encounter: **apps missing from the App Store, slow official-site/GitHub downloads, stalled Homebrew updates, and "damaged" or "unidentified developer" alerts on launch.** This guide provides end-to-end fixes.

---

## Pain Point 1: Overseas Apps Missing from the Mac App Store

A China-region Apple ID cannot download certain overseas apps (such as XConnect, ChatGPT desktop, or Telegram).

### Fix: Switch to an overseas Apple ID
1. Open the **App Store**.
2. Click your profile avatar in the bottom-left → scroll to the bottom and click **Sign Out**.
3. Sign in with a **US / Japan / Hong Kong Apple ID** (important: **switch accounts inside the App Store only — do NOT sign out under System Settings → Apple ID (iCloud)**, so local photos, notes, and iCloud sync remain intact).
4. Search for and download the app; you can switch back to your China-region account afterward.

---

## Pain Point 2: Slow or Hanging Downloads from Official Sites / GitHub / Homebrew

### 1. Fix DNS cache first
If official sites fail to open or resolve, follow the [macOS DNS Cache Cleanup and Fix Guide](dns-cache-cleanup-and-fix-macos.md) to set DNS to `1.1.1.1 / 8.8.8.8` and flush `mDNSResponder`.

### 2. Homebrew hangs at `Updating Homebrew...`
macOS terminals do not always inherit browser proxy settings, causing `brew install` to hang:
- **Option A (Recommended)**: Enable **Enhanced Mode / TUN Mode** in your proxy client so terminal traffic goes through the proxy directly.
- **Option B (Configure domestic mirrors for standard open-source packages)**:
  Use Tsinghua TUNA or USTC Homebrew mirrors (accelerates open-source formulas only; refer to the Tsinghua TUNA mirror docs for exact commands).

---

## Pain Point 3: App Won't Open — "Unidentified Developer" or "App Is Damaged"

This is caused by macOS **Gatekeeper**, not an actually corrupted binary.

### 1. "`xxx` cannot be opened because Apple cannot check it for malicious software"
1. Click **OK** or **Done** on the alert.
2. Open **System Settings** → **Privacy & Security**.
3. Scroll down to the Security section to find **"`xxx` was blocked from use because it is not from an identified developer."**
4. Click **Open Anyway** on the right and enter your Mac login password.

### 2. "`xxx` is damaged and can't be opened. You should move it to the Trash."
This usually happens when an unsigned or unnotarized browser download carries Apple's quarantine attribute (`com.apple.quarantine`):
1. Make sure the app has been dragged into the **`Applications`** folder.
2. Open **Terminal** and type the following command (note the trailing space — **do NOT press Enter yet**):
   ```bash
   sudo xattr -rd com.apple.quarantine 
   ```
3. Open Finder's `Applications` folder, **drag the blocked app icon directly into the Terminal window** (Terminal auto-fills its path), and then press Enter.
4. Enter your Mac login password (no characters echo while typing; press Enter when done), then launch the app normally.
