---
title: CN Environment iOS (iPhone / iPad) Overseas Software Installation Guide (Switching to an Overseas Apple ID)
description: In mainland China, iPhones and iPads cannot directly search for or download overseas apps (such as XConnect, ChatGPT, Telegram, YouTube, or overseas games) from the China App Store. The only safe, official solution is switching to an overseas Apple ID inside the App Store.
entity: xconnect
doc_type: guide
lang: en
status: published
tags:
  - xconnect
  - architecture
---

# CN Environment iOS (iPhone / iPad) Overseas Software Installation Guide (Switching to an Overseas Apple ID)

In mainland China, iPhones and iPads cannot directly search for or download overseas apps (such as XConnect, ChatGPT, Telegram, YouTube, or overseas games) from the China App Store. **The only safe, official solution is switching to an overseas Apple ID inside the App Store.**

---

## Core Rule (Must Read — Avoid Locking Your Device or Losing Data!)

> **Never sign out of the personal profile banner (iCloud) at the very top of the Settings app!**
> Switch accounts **inside the App Store app only**. That way your photos, contacts, notes, and iCloud backups remain completely untouched.

---

## Step 1: Switch to an Overseas Apple ID in the App Store

1. Open the **App Store** app on your home screen.
2. Tap your **profile icon** in the top-right corner.
3. Scroll all the way down to the bottom and tap **Sign Out** (this signs out of the store only and does not affect iCloud on your device).
4. Scroll back to the top, enter your **overseas Apple ID** (e.g., US, Japan, or Hong Kong region) and password, and tap **Sign In**.
5. If prompted for two-factor authentication, enter the verification code.
6. After signing in, the App Store automatically refreshes to that country/region's storefront (for example, English UI for the US store). You can now search for and download overseas apps normally.

---

## Step 2: Don't Have an Overseas Apple ID? (Tips for Registering One Yourself)

You can register using a new email address (such as Gmail, Outlook, or an unused domestic mailbox) on Apple's official site [account.apple.com](https://account.apple.com):
1. **Country / Region**: Choose **United States** (or **Japan / Hong Kong**). **US** is recommended because it has the broadest app catalog.
2. **Phone verification**: You may use your own **mainland China `+86` phone number** for SMS verification—this is officially supported.
3. **Payment method (key step)**:
   - The first time you download a free app in the App Store after registering, a prompt will state "This Apple ID has not yet been used in the iTunes Store"—tap **Review**.
   - Accept the terms, then choose **None** on the Payment Method screen.
   - For the billing address, enter a valid street/ZIP in a US sales-tax-free state (such as Oregon or Delaware).
4. Once submitted, you can download any free overseas app normally.

---

## Step 3: Common Issues and Fixes

### 1. Still can't find the app / page spins forever after switching
- **Cause**: Network or DNS caching issue.
- **Fix**:
  - Follow the [iOS DNS Cache Cleanup and Fix Guide](dns-cache-cleanup-and-fix-ios.md) to set your current Wi-Fi DNS to `1.1.1.1 / 8.8.8.8`.
  - Force-close the App Store from the app switcher, turn Airplane Mode on for 10 seconds then off, and reopen the App Store.

### 2. Updating an overseas app says "This app is no longer available" or asks for a password
- Updates require whichever Apple ID originally downloaded the app.
- Switch back to that overseas Apple ID, pull down to refresh on the App Store account screen, and update; alternatively, uninstall the app and redownload it under your current overseas ID.

### 3. Do I need to switch back to the China store after downloading?
- **You can switch back anytime.** Installed overseas apps remain on your home screen and continue working normally.
