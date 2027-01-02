---
title: "XConnect Guide: Android Cross-Region App Installation and Environment Setup"
description: 'In mainland China, Android users face two major pain points when installing overseas software: 1. Built-in app stores don''t list overseas apps; 2. Customized domestic ROMs (Xiaomi/HyperOS, OPPO, vivo, etc.) strip Google Play and GMS, and throw repeated warnings or bait-and-switch prompts when sideloading APKs.'
entity: xconnect
doc_type: guide
lang: en
status: published
tags:
  - xconnect
  - architecture
---

# XConnect Guide: Android Cross-Region App Installation and Environment Setup

In mainland China, Android users face two major pain points when installing overseas software: **1. Built-in app stores do not list overseas apps; 2. Customized domestic ROMs (Xiaomi/HyperOS, OPPO, vivo, etc.) remove Google Play Store and GMS services, and intercept third-party APK installations with scare dialogs or prompts steering users back to domestic editions.**

> **Support scope note**: Other proprietary domestic OS ecosystems (including Huawei / HarmonyOS, etc.) are outside the scope of support. *"Those who chose to stay 'far ahead' shouldn't casually look into the distance."*

---

## Pain Point 1: Domestic ROMs Lack the Google Play Store

Most overseas apps (especially those requiring Google services) should ideally be installed from **Google Play** or via an **official APK**.

### 1. Check whether your phone already has a "Google Basic Services" toggle
Many flagship domestic phones actually **preinstall the GMS framework with the toggle turned off by default**:
- **Xiaomi / Redmi (MIUI / HyperOS)**: Settings → search for **Google** or **Google Basic Services** → enable the toggle, then install the Google Play Store APK from Xiaomi's store or an official source.
- **OPPO / OnePlus (ColorOS)**: Settings → Apps → **Google Services** (or search `Google`) → turn on.
- **vivo / iQOO (OriginOS)**: Settings → Apps & Permissions → **System App Settings / Google Basic Services** → turn on.
- **Other supported devices without native GMS**: Download official original installers from the **software's official website**, **GitHub Releases**, or **Aurora Store** (note: Huawei / HarmonyOS are out of scope).

### 2. Google Play spins indefinitely or says "Can't connect to network"
- Google Play requires a stable proxy connection.
- If it still spins with a proxy active:
  1. Follow the [Android DNS Cache Cleanup and Fix Guide](dns-cache-cleanup-and-fix-android.md) to set **Private DNS** to `one.one.one.one` (or set Wi-Fi DNS to `1.1.1.1 / 8.8.8.8`).
  2. Go to **Settings → Apps → Google Play Store → Storage → Clear Cache**, force-stop it, and reopen.

---

## Pain Point 2: Domestic Systems Aggressively Block Direct APK Installs

When you download an `.apk` from an official website or GitHub, domestic Android skins typically display scary pop-ups:

### 1. Warnings like "High-risk app detected / Not security verified / Installation blocked"
This is standard blocking for APKs from outside the manufacturer's store:
- **Xiaomi / HyperOS**: Turn off **Security Guard** on the installer screen, or temporarily disable **Pure Mode** in Settings, then choose **Continue installing / Understand risk and install**.
- **OPPO / vivo**: Enter your lock-screen password, then tap **Install anyway** or **Allow this installation**.

### 2. Watch out for "bait-and-switch" prompts (redirecting to the built-in store)
When installing certain overseas apps (such as browsers or keyboards), some domestic phones display a prominent green button labeled **Safe Install (Recommended)**. Tapping it redirects you to the OEM's own app store to download a localized domestic fork or outdated build.
- **What to do**: Read the smaller text and tap **Standard Install** or **Continue installing local package**.

### 3. "Parse error" or "App not installed"
- Verify the download completed cleanly without dropping mid-transfer (for large overseas files, turn on your proxy and re-download via browser or download manager).
- Verify CPU architecture: almost all modern phones are **`arm64-v8a`**; downloading `x86_64` or legacy `armeabi-v7a` can cause installation failure.

---

## Pain Point 3: Where to Find Genuine Overseas APKs Without a Google Play Account?

Besides the software's **official website** and **GitHub Releases**, these two sources are relatively clean and trustworthy:
1. **F-Droid** (`f-droid.org`): A repository dedicated to open-source Android software—clean and ad-free.
2. **APKMirror** (`apkmirror.com`) or **APKPure**: Host officially signed original APKs (always verify the package name and signature, and avoid clicking web banner ads).
