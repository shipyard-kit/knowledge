---
title: "XConnect Guide: Registering and Subscribing to Overseas AI Services (ChatGPT, Claude, Grok, Gemini)"
description: Use a long-term self-controlled overseas phone number, Gmail, Apple ID, Google Account, and Visa card to complete compliant registration, sign-in, and subscription setup for ChatGPT, Claude, Grok, Gemini, and Antigravity; also summarizes web card billing, app store subscriptions, and PDF download links.
entity: xconnect
doc_type: guide
lang: en
slug: overseas-ai-service-access-guide
status: published
date: 2026-12-03 00:00:00+08:00
author: shenlan
category: guide
tags:
- overseas-services
- account-registration
- ChatGPT
- Claude
- Grok
- Gemini
- Antigravity
- Maya
- Apple Pay
- Google Play
---

# Overseas AI Service Registration and Subscription Practical Guide

This guide documents a maintainable path for registration, login, and subscriptions so the relationships among Gmail, ChatGPT, Claude, Grok, Gemini, Antigravity, Apple App Store, and Google Play remain clear, recoverable, and manageable.

The premise is using real information and maintaining long-term personal control over your phone number, recovery email, Apple ID, Google Account, and payment cards. Regions, phone numbers, and payment methods must comply with each platform's active rules. Anecdotes on X are leads only—always treat current provider, App Store, and Google Play pages as authoritative.

Verification dates are layered as follows; do not mistake earlier notes for official December 2026 policies:

- Original draft verification date: **2026-10-10**.
- *AI Tool Go-Global Pass: Full Registration & Subscription Guide* PDF **v0.2.8** verification date (Antigravity US path, Claude ban & refund terms, etc.): **2026-11-20** (Asia/Shanghai).
- Date Drive PDF filenames, versions, and download links were checked for this update: **2026-12-03** (Asia/Shanghai). Provider help pages were **not** re-opened on 2026-12-03 to verify post-2026-11-20 changes; dates cited follow the PDF. Unconfirmed items are marked `[unverified]`. Always check current official pages before acting.

The main thread remains "overseas AI service registration and subscription." Existing verified sections (especially the XConnect connection wizards and troubleshooting cases) are retained, supplemented only with verified core steps, gaps, and comparisons from the companion PDFs rather than copying full books verbatim. See "PDF Downloads" at the end for full diagrams and drafts.

## Step 1: Prepare Network Access to Overseas Services

Mainland China networks restrict access to certain overseas websites and services. Before registering Gmail, ChatGPT, Claude, Grok, or configuring overseas app store accounts, prepare a stable, self-controlled network path compliant with applicable local laws and terms of service.

This guide uses XConnect as the network entrypoint. Step 1 is downloading, registering, and signing in to XConnect before starting other account registrations. Network reachability is only a prerequisite—it does not replace provider region requirements, phone verification, identity checks, or payment review.

### 1. Download XConnect

![XConnect multi-platform client download page](../../../assets/images/xconnect-download-platforms.png)

The download page detects your device and lists download links for macOS, Windows, Linux, iOS, and Android. Pick the matching build; filenames and version numbers in screenshots change across releases.

1. Open the [XWorkTech Download Page](https://xworktech.com/download).
2. Download the XConnect app matching your OS.
3. Install, launch, and review app permissions and terms of service.
4. Sign in with your email, or register in the console if you do not have an account.

### 2. Register an XConnect Account (When Using Managed Nodes)

Self-hosted connections can be imported free under "Connectors" without registering or subscribing.

![XConnect console registration page](../../../assets/images/xconnect-console-register.png)

The registration form collects username, email, password, and password confirmation, verified via email code, and assigns a globally unique UUID upon completion. UI text and layout may change across versions.

Registration entrypoint: [console.svc.plus/register](https://console.svc.plus/register).

Usernames must be 4–16 alphanumeric characters starting with a letter; passwords must be at least 8 characters. Once registered, the console assigns a globally unique UUID viewable in the user center for downstream integration.

Use your prepared Gmail primary address, immediately bind a recovery email, and enable available security verification. Never post passwords, verification codes, or UUIDs in public docs, screenshots, or group chats.

### 3. Sign In and Verify Reachability

1. Sign in to the XConnect app with your console account.
2. Sync authorized nodes under "Connectors." Existing subscribers use their existing account—no duplicate purchase needed.
3. Once connected, open the official pages for Google, Gmail, X, ChatGPT, and Claude.
4. Confirm pages and sign-in portals load cleanly without switching exit nodes mid-registration.
5. Finish network checks before registering Gmail or other services.

#### 3.1 Configure Connectors

If no profile exists yet, open "Connectors" in the bottom or side navigation and choose self-hosted connector or add connection, entering values from your console:

- Workspace endpoint: your console or server endpoint;
- Account ID / email: your registered XConnect console account;
- Password: your console password;
- Connection name: memorable labels such as `jp`, `ph`, `sg`, or `us`.

![XConnect mobile connector setup screen](../../../assets/images/xconnect-ios-connector-setup.jpg)

Tap "Connect Account" when complete. Endpoints, accounts, and passwords shown in screenshots are illustrative placeholders only—never copy them or expose real credentials in docs, screenshots, or chat logs.

#### 3.2 iOS Connection Wizard

Sign in to the default workspace under "Connectors," expand "Subscriptions" to compare monthly Plus Go, Plus, and Pro plans, and purchase via Apple In-App Purchase (actual plans and pricing per App Store). When switching devices, tap "Restore Purchases" with the original Apple Account and XConnect account. Cancel auto-renewal under "Manage Subscriptions."

1. Launch XConnect on iOS and open "Home."
2. Confirm available nodes appear (e.g., `jp`, `ph`, `sg`, `us`).
3. Select a node and tap "Start Connection."
4. Wait until status shifts from "Connecting" to "Connected."
5. Verify displayed node, elapsed duration, and latency.

![XConnect iOS connecting](../../../assets/images/xconnect-ios-connecting.jpg)

To switch nodes, stop the current session before selecting a new one. Keep a single node and stable egress throughout Gmail, ChatGPT, Claude, or Grok registration.

#### 3.3 Android Connection Wizard

1. Launch XConnect on Android and sign in to your console account.
2. Pick a configured node on "Home."
3. Tap "Start Connection" and wait for "Connected."
4. Verify duration, location, and latency stats appear.
5. Keep the app running in the background while opening your browser or target service app.

![XConnect Android connected](../../../assets/images/xconnect-android-connected.jpg)

Test Google, Gmail, ChatGPT, or Claude only after Android shows "Connected." If stuck on "Connecting," check account config, node status, and OS network permissions.

#### 3.4 Desktop Connection Wizard

macOS, Windows, and Linux clients follow the same flow:

1. Launch XConnect Desktop.
2. Open "Connectors" on the left or pick an existing connection on "Home."
3. Confirm endpoint, account, and config details.
4. Click "Start Connection."
5. Wait until "Home" shifts from "Disconnected" to "Connected."

![XConnect Desktop disconnected state](../../../assets/images/xconnect-desktop-disconnected.png)

When connected, active node info and runtime metrics appear. Browsers, mail clients, and desktop apps route through the active connection—confirm XConnect is connected before launching overseas services.

#### 3.5 Post-Connection Verification Flow

1. Open an ordinary webpage to confirm general access.
2. Open Google or Gmail to confirm pages and login forms load.
3. Open ChatGPT, Claude, X, or Grok to verify reachability.
4. Stay on the same `jp`/`ph`/`sg`/`us` node during registration or billing.
5. Return to "Home" to confirm connection status and duration.
6. Click "Disconnect" when finished so other apps do not keep routing through it.

![XConnect iOS disconnected and server list](../../../assets/images/xconnect-ios-server-list-disconnected.jpg)

"Connected" confirms the client tunnel is established—not that Gmail, ChatGPT, Claude, Grok, or payment processors will automatically pass region, phone, identity, or card checks. Always use real info and long-term self-controlled recovery channels.

If download pages, the console, or target services fail to load, check network, DNS, app version, and account status—never spoof regions, submit fake details, or spam duplicate registrations.

### 4. XConnect Quick Manual (Bilingual User Manual)

#### 4.1 Basic Connection Without Sign-In

- **Chinese**: If you have a `vless://` link from a self-hosted or authorized node, no registration or login is required—import it after installing XConnect to connect directly.
- **English**: If you already have a `vless://` link from your self-hosted or authorized server, **no account registration or sign-in is required**—launch XConnect, import the URI, and connect directly.

Example VLESS URI format (replace placeholders with your own values; never expose a live UUID publicly):

```text
vless://<your-uuid>@<server-host>:443?encryption=none&type=xhttp&security=tls&host=<server-host>&path=%2Fsplit&mode=auto&sni=<server-host>&fp=chrome&alpn=h2%2Chttp%2F1.1%2Ch3#<node-name>
```

#### 4.2 macOS / Desktop & iOS / iPadOS Step-by-Step Guide

![XConnect Home screen in Disconnected state](../../../assets/images/xconnect-en-home-disconnected.jpg)

1. **Launch XConnect**: Install and launch XConnect (switch UI language via `EN / 中` in the top-right bar).
2. **Import Connection URI** (choose either method):
   - **Method A (Manual Paste)**: Click `+` in the top-right → select `Enter Connection` → paste your `vless://` URI into `Paste Link` → click `Save Config`.
   - **Method B (Clipboard Import)**: Copy the `vless://` URI to the clipboard → click `+` → select `Import from Clipboard`.

![XConnect Paste Link screen](../../../assets/images/xconnect-en-paste-link.jpg)

3. **Review Privacy Notice & Start Connection**:
   - Return to `Home`, select the imported node under `Connections`, and click `Start Connection`.
   - On first connect, review the privacy notice, click `Continue to connect`, and click `Allow` on the macOS/iOS/iPadOS system prompt to add the VPN configuration.
4. **Verify & Disconnect**:
   - Once status shows `Connected`, live `Download` / `Upload` speed, `CPU`, `Memory`, and `Latency` appear.
   - Click `Disconnect` when done.

![XConnect Home screen in Connected state](../../../assets/images/xconnect-en-home-connected.jpg)

#### 4.3 Advanced Features, Optional Tools & Privacy

- **Connectors & Account Management**: Sign in under `Connectors` to sync cloud nodes or manage self-hosted workspaces; signed-in users can request account deletion directly under `Connectors → Delete account`.
- **Optional Opt-In Diagnostic Tools**: Under `Settings → System → Experimental Features`, `Network self-diagnosis`, `App privacy check`, and `Conflict check & quick repair` are all disabled by default and run only when manually enabled.
- **Privacy & Operational Logs**: The client does not inspect or store browsing contents. When connected to XConnect-operated nodes, servers retain 3 days of operational logs strictly for maintenance and troubleshooting; self-hosted servers are governed by their operators (see [Privacy Policy](https://xworktech.com/privacy/)).

## 2. Overall Relationship Flow

```text
XConnect APP
    ↓
Overseas network access
    ↓
Overseas phone number + Gmail + recovery email
    ↓
ChatGPT / Claude / Grok / Gemini signup or sign-in
    ↓
Antigravity desktop / CLI / IDE sign-in
    ↓
Apple ID or Google Account
    ↓
Visa / Maya / App Store / Google Play
    ↓
Subscription, renewal, cancellation & account recovery
```

Recommended sequence:

1. Confirm XConnect reaches Google, Gmail, Gemini, ChatGPT, Claude, Grok, and X stably.
2. Prepare a long-term self-controlled overseas phone number and recovery email.
3. Register Gmail first, then ChatGPT, Claude, and Grok.
4. Configure Apple ID, Google Play, and payment methods last.
5. After each step, immediately verify sign-in, email receipt, SMS receipt, and recovery paths.

Do not create multiple accounts at once or spam verification codes. Repeated failures trigger risk controls and obscure whether an issue stems from network, phone, device, or billing data.

## 3. Prerequisites

### 3.1 XConnect APP

Before registering, verify at minimum:

- Google Search, Gmail, Google Account, and Gemini load normally;
- ChatGPT, Claude, Grok, and Antigravity login pages/clients work normally;
- Pages do not repeatedly trigger region, network, or security challenges;
- Phone and computer egress regions remain stable without frequent switching;
- Email and SMS delivery work reliably.

XConnect solves network reachability only—it does not substitute for real region eligibility, phone numbers, billing info, or identity verification.

### 3.2 Accounts and Recovery Materials

Prepare the following for every critical account:

| Item | Purpose | Requirement |
| --- | --- | --- |
| Primary Gmail | Sign up for ChatGPT, Claude, etc. | Self-controlled, long-term mail access |
| Recovery email | Recover Gmail, AI, and payment accounts | Independent from primary account recovery loop |
| Overseas phone number | Signup, SMS verification, recovery | Long-term ownership, renewable |
| Password manager | Passwords, recovery codes, subscription logs | Never write passwords in public docs |
| Visa card | App Store, Google Play, or web billing | Personal card supporting cross-border online & 3-D Secure |

Recovery emails and phone numbers are not one-time signup tools; keep them active, renewable, and reachable for the lifetime of the account.

## 4. Phone Number Preference Order

### 4.1 First Choice: Physical Overseas SIM

Prefer a physical overseas SIM supporting SMS and pay-as-you-go top-ups. Verify:

- Receives international service verification SMS;
- Supports online top-up or low-cost retention;
- Does not immediately recycle numbers after idle periods;
- Shows balance, expiry, and plan status online;
- Physical SIM/account stays under your personal long-term control;
- Recoverable when switching phones.

Physical SIMs suit long-term bindings for Gmail, ChatGPT, Claude, Grok, Apple ID, Google Account, and Maya.

### 4.2 Second Choice: SMS-Capable Overseas eSIM

For example, a Philippines DITO eSIM. Before buying, confirm the plan explicitly includes **SMS**—many travel eSIMs are data-only.

Verify:

1. Provides a real phone number (not data-only);
2. Supports inbound SMS;
3. Renewable via pay-as-you-go or equivalent;
4. Recoverable if suspended;
5. Whether real-name KYC is required;
6. Receives SMS in the target country or while roaming.

Periodically check balance and validity; once recycled, bound accounts may become unrecoverable.

### 4.3 Last Resort: Virtual SMS Platforms

Examples include overseas virtual SMS platforms such as [5SIM](https://5sim.net/).

Use strictly for temporary testing—never for critical accounts—because:

- Numbers may be recycled or reassigned;
- Future recovery SMS may fail;
- Shared numbers carry history across users/services;
- Platforms frequently reject VoIP/high-risk ranges;
- Unreliable for payment checks, account recovery, and 2FA.

If forced to use one temporarily, swap immediately to a self-controlled number and add recovery email, 2FA, and backup codes. For Gmail, Apple ID, Google Account, Maya, or paid AI plans, get a physical SIM or SMS eSIM first.

## 5. Registering Gmail

### 5.1 Steps

1. Open Google Account signup via XConnect.
2. Select personal use and enter real name, birth date, etc.
3. Choose a Gmail address and strong unique password.
4. If phone verification appears, use your long-term overseas number.
5. Bind a recovery email.
6. Sign in to Gmail and confirm sending/receiving works.
7. Enable 2-Step Verification in Google Account security settings.
8. Save backup codes and test sign-in on a second trusted device.

Google notes phone verification may be required during signup/sign-in and limits how many accounts one number can verify. ([Google: Verify your account](https://support.google.com/accounts/answer/114129))

### 5.2 Post-Signup Checks

- Primary inbox receives mail;
- Recovery email receives security alerts;
- Phone number shows verified;
- 2-Step Verification enabled;
- Backup codes saved offline;
- No codes, passwords, or backup codes shared with anyone.

Gmail is the core recovery hub for ChatGPT, Claude, Google Play, and payment receipts—never use disposable emails.

## 6. Registering ChatGPT

### 6.1 Steps

1. Open the official ChatGPT website or app.
2. Sign up with Gmail or "Continue with Google."
3. Complete sign-in with your prepared Gmail.
4. If prompted for SMS verification, use your long-term overseas number.
5. In Settings, add recovery options / MFA if offered.
6. Use the free tier first to verify stability before subscribing.

The Philippines is listed on OpenAI's supported countries page. ([OpenAI: ChatGPT Supported Countries](https://help.openai.com/en/articles/7947663-chatgpt-supported-countries))

ChatGPT subscriptions, API billing, and in-app purchases are separate billing systems—do not confuse Plus/Pro subscriptions with API credits.

### 6.2 Subscription Paths

- Web: managed via ChatGPT web billing;
- iPhone/iPad: managed via Apple App Store;
- Android: managed via Google Play.

Apple App Store and Google Play subscriptions must be managed in the respective store; uninstalling the app does not cancel billing. ([OpenAI: Canceling your ChatGPT subscription](https://help.openai.com/en/articles/7232927-canceling-your-chatgpt-subscription))

### 6.3 Desktop Client and Codex

Download the desktop client from OpenAI's official site and sign in with the same account; subscriptions sync automatically. Check the official download page for supported OS versions (from PDF v0.2.8, no newer verification date than 2026-10-10).

Codex is OpenAI's coding tool. It typically authenticates via a ChatGPT subscription or API account (separate billing paths). Download only from OpenAI official channels. Because coding agents read/write project files and run shell commands, never place passwords, recovery codes, API tokens, private keys, `.env`, or billing info inside accessible workspaces.

## 7. Registering Claude

### 7.1 Steps

1. Open the official Claude website or app.
2. Register with Gmail or sign in with Google.
3. Complete email verification.
4. If phone verification appears, use your long-term supported-region number.
5. Test stability on the free tier first.
6. Open Settings to verify email, phone, and billing access.

Anthropic requires users to be physically located in a supported region and verify with a supported-region phone number; an overseas number alone does not replace physical location requirements. ([Anthropic: How do I sign up for Claude Pro?](https://support.anthropic.com/en/articles/8325609-how-do-i-sign-up-for-claude-pro))

### 7.2 Subscription Paths

- Web or desktop: Claude Billing page;
- iOS: Apple App Store;
- Android: Google Play.

Cancel through the original purchase platform at least 24 hours before renewal. ([Anthropic: How do I cancel my paid Claude subscription?](https://support.anthropic.com/en/articles/8325617-how-do-i-cancel-my-paid-claude-subscription))

### 7.3 Desktop Client and Claude Code

Download the official desktop client and sign in with the same account; subscriptions sync automatically.

Claude Code is Anthropic's coding tool, authenticating via Claude subscription or API (Console) account (separate billing paths). Download only from official Anthropic channels and keep secrets, recovery codes, tokens, private keys, `.env`, and payment info out of accessible workspaces.

### 7.4 Note: Subscription Payment and Account Bans (Author Case)

Excerpted from PDF v0.2.8 (official terms checked **2026-11-20** Asia/Shanghai; **not** re-verified on 2026-12-03, `[unverified]` whether wording changed since).

The author paid for a Claude subscription using **Google Pay** while using **Claude Code**; after the account was banned, **the unused subscription balance was not refunded in that instance**. This is one personal case, not a universal guarantee across all users or payment channels.

Per official terms checked 2026-11-20: Anthropic's [Consumer Terms](https://www.anthropic.com/legal/consumer-terms) state that if access is terminated for violating terms, subscribers are **not entitled to a refund**; pro-rated refunds apply only if Anthropic terminates for other reasons on direct web purchases. [Request a refund for a paid Claude plan](https://support.claude.com/en/articles/12386328-request-a-refund-for-a-paid-claude-plan) likewise notes payments are generally non-refundable unless stated in terms, required by law, or fraudulent. Distinguish clearly between:

- **Google Pay**: wallet/payment method (used on web checkouts, etc.);
- **Google Play**: Android app store billing channel (refunds handled per Play Store and Anthropic help docs).

This guide does not contact support, process refunds, or record order IDs, charge dates, or plan names. If banned, follow Claude's in-app appeal flow and official refund policy.

## 8. Using Grok AI

Grok is typically accessed via an X account:

1. Register or sign in to X with real info;
2. Bind a long-term self-controlled email and phone;
3. Complete required email/SMS verification;
4. Enter Grok via the X app or official web entrypoint;
5. Before paying, note whether billing is on X web, Apple App Store, or Google Play;
6. Track which platform bills you to prevent duplicate subscriptions.

Feature availability, tiers, and regional limits change over time—treat what appears inside your signed-in account as authoritative. Download the official Grok desktop client where supported; if using Grok models inside Cursor, follow Cursor's official site, pricing, and workspace security boundaries.

## 9. Registering Gemini and Using Antigravity

### 9.1 Using Gemini

Gemini Apps use your Google Account—no separate Gemini account needed. Some features work signed out; saving activity, expanded features, and paid plans require a personal Google Account (work/school accounts depend on admin and Workspace tier). ([Google: Use Gemini Apps](https://support.google.com/gemini/answer/13275745))

Recommended flow:

1. Open [Gemini](https://gemini.google.com/) using your long-term Gmail/Google Account.
2. Verify pages load and check features/regions available to your account.
3. Confirm recovery email, phone number, and 2FA remain active.
4. Test free chat, files, and images first.
5. Review any offered Google AI plans (name, region, billing cycle, account).
6. After subscribing, verify orders and renewal dates under Google Account or Google Play "Payments & subscriptions."

Regional availability differs across Gemini web, mobile apps, and paid plans. While the Philippines is listed, opening Gemini does not guarantee every model or paid plan is enabled. ([Google: Gemini Apps plans & upgrades](https://support.google.com/gemini/answer/16275805)) Never spoof addresses, billing profiles, or account details; Play country changes carry physical presence, payment method, and cooldown rules.

### 9.2 Registering and Using Antigravity

Antigravity is Google's agent-first development platform spanning desktop app, IDE/editor integrations, CLI, and SDK. Sign in with a personal Google Account or a Gemini Enterprise Business account. ([Google Antigravity: Getting Started](https://antigravity.google/docs/getting-started))

#### Desktop / IDE Flow

1. Download from the [official Antigravity download page](https://antigravity.google/download) (macOS, Windows, Linux).
2. Launch and sign in with your Google Account (or Gemini Enterprise for orgs).
3. Create a Project and use "Add folder" to scope a local workspace or Git repo.
4. Before running tasks, review project scope, read/write access, shell commands, and browser permissions.
5. Have the Agent generate a plan or Artifact before approving file writes, tests, or commits.
6. Inspect diffs, test results, and Artifacts before keeping or committing changes.

Never expose passwords, recovery codes, API tokens, private keys, `.env` files, or payment details inside workspaces accessible to agents. Scope external repos with least privilege and review diffs/commands first. ([Google Antigravity: Create a project](https://antigravity.google/docs/getting-started))

#### CLI / Editor Extensions

Use only official CLI and VS Code, JetBrains, Visual Studio, Zed, and Xcode integrations listed on the download page; sign in with your own account, avoiding unofficial scripts, cracks, or shared accounts.

#### Antigravity Plans and Pricing

Individual free, Google AI Pro/Ultra, and Cloud/org tiers vary by model, rate limits, quotas, and billing owner. ([Google Antigravity: Pricing](https://antigravity.google/pricing)) Before paying, verify the target Google Account, whether the plan covers Antigravity quotas or Gemini/Google AI, checkout channel (Google One / Play / Cloud / org admin), auto-renewal/cancel path, and receipt ownership. Do not assume Gemini chat, Antigravity agent quotas, Cloud APIs, and third-party subscriptions share allowances.

### 9.3 Practical Guide: Preferring a US-Region Google Account Path

Core excerpt from PDF v0.2.8 §9.3 (checked **2026-11-20** Asia/Shanghai; **not** re-checked on 2026-12-03, `[unverified]`). Do not conflate "author's US region switch passed" with Antigravity activation or paid subscription success.

**Author recommendation (not an official "US-only" rule):** When setting up Antigravity App, prefer a personal Google Account whose Terms of Service country association is the US, paired with US payment details matching your real issuing-bank statement. The official [Antigravity FAQ · geographical availability](https://antigravity.google/docs/faq/) lists multiple countries; eligibility typically checks the country associated with your Google Account's [Terms of Service](https://policies.google.com/terms) plus age 18+.

Community replies similarly stress that eligibility checks the account's ToS-associated country rather than Play country, billing address, or current IP alone. ([Google AI Developers Forum thread](https://discuss.ai.google.dev/t/antigravity-says-ineligible-not-available-in-your-location-despite-us-account-and-us-connection/191504))

#### Distinguish Four "Country" Fields (They Are Not One Switch)

| Field | What It Controls | Editable Freely? | Relation to Antigravity Eligibility |
| --- | --- | --- | --- |
| Google Account · ToS associated country | Country shown on Terms page | Submit [country association form](https://policies.google.com/country-association-form) if incorrect (Google reviews) | Official FAQ checks this list |
| Google Payments profile country | Fixed country, address, payment methods, receipts & subscriptions | **Cannot change an existing profile**; create a new profile ([Payments Center help](https://support.google.com/paymentscenter/answer/9037801)) | Governs usable payment methods; does **not** automatically change ToS country |
| Google Play country/region | Play catalog & some in-app purchases | Usually requires local presence & payment method; typically ≥90-day cooldown ([Play Help](https://support.google.com/googleplay/answer/7431675)) | Separate from ToS country |
| Gmail address itself | `@gmail.com` sign-in ID | String does not denote country | Personal Gmail works; **domain suffix ≠ region eligibility** |

Do not assume adding a US card to Payments automatically flips ToS or Play country to US, or guarantees Antigravity eligibility. Never fabricate billing addresses or phone numbers.

#### Author Feedback (2026-11-20, Asia/Shanghai)

- The author moved two existing Google Accounts onto the US path (without recording phone numbers or claiming phone country changes).
- After aligning legitimate profile info, selecting US as the Payments profile country, and binding a US card (Mercury business virtual card matching exact card/bank billing details), **the Google US region switch succeeded**.
- **Scope boundary**: this confirms only the "US switch passed"—**not** Antigravity activation, subscription pricing, or universal merchant acceptance.

#### Community Cross-Checks (Unofficial)

PDF v0.2.8 compared Zhihu search snippets (full page returned login wall/empty shell, not claimed as read in full) with two public X posts:

- [X @dasungta_zhang (2026-11-18)](https://x.com/dasungta_zhang/status/2122937116468629965): US node, payment, home, and Play addresses all showed US, yet Antigravity remained blocked because ToS country was still China.
- [X @WeiSumiqixai (2026-11-18)](https://x.com/WeiSumiqixai/status/2123142923898499543): Subscribing to US Gemini Pro ≠ Antigravity access; account-associated country and Play billing country are independent.

When community claims conflict, trust current Google Help Center pages.

#### Official Verification Links Quick Reference

Double-check your browser is signed into the **target** Google Account before opening:

| Entrypoint | Field Checked | Proves | Does NOT Prove |
| --- | --- | --- | --- |
| [policies.google.com/terms](https://policies.google.com/terms) | Country version / association | ToS country matching Antigravity FAQ | Does not prove Play US or payment success |
| [Country association form](https://policies.google.com/country-association-form) | Correction request | Submits review if ToS country is wrong | No guarantee; does not alter Payments/Play |
| [payments.google.com](https://payments.google.com) | Profile country, address, card | Which profile is billed (create new to change country) | Does not prove ToS country or Antigravity eligibility |
| [play.google.com/settings](https://play.google.com/settings) or Play App | Play country/profile | Store catalog & IAP region | Does not prove ToS country |
| [myaccount.google.com](https://myaccount.google.com) / [age verification](https://myaccount.google.com/age-verification) | Profile, 18+ status | Recovery details & age check | Home/work address is not a global region switch |
| [Antigravity FAQ](https://antigravity.google/docs/faq/) | Supported countries & errors | Official rules (publicly readable) | Does not display your account's country |

#### Checklist: US-Preferred Path

1. **Check ToS country first** at [Terms](https://policies.google.com/terms); if incorrect and eligible, submit the [association form](https://policies.google.com/country-association-form).
2. Confirm personal account type and [age verification](https://myaccount.google.com/age-verification) (18+).
3. **Payments profile**: verify country is US at [payments.google.com](https://payments.google.com) (create a new profile if not).
4. **Bind US card** with exact bank/card billing details (author used Mercury business virtual card); **never fabricate addresses**.
5. Check Play country at [play.google.com/settings](https://play.google.com/settings) per [official rules](https://support.google.com/googleplay/answer/7431675).
6. Sign in to Antigravity; if still blocked, re-check step 1.

#### Mercury Virtual Card: Business Tool, Not a Consumer Card

Mercury provides checking accounts and virtual/physical cards for US-registered businesses ([Mercury FAQ](https://mercury.com/faq)), requiring a legal entity, EIN, controlling-person ID, and US operating/address compliance. Card billing addresses generally match legal company address ([Find card details](https://support.mercury.com/hc/en-us/articles/28779226316436-Find-your-Mercury-Business-card-details-in-the-dashboard-or-mobile-app), [Company address requirements](https://support.mercury.com/hc/en-us/articles/28769699533588-Company-address-requirements)).

- Not a universal consumer virtual card; requires a legitimate business entity.
- No guarantee every merchant (including Google) accepts it.
- Author feedback confirmed US switch passed, not Antigravity activation or paid checkout.
- Company formation, EIN, and funding are covered in companion PDF *First Step Overseas: One-Person Company Compliance Guide*.

## 10. Three Optional Payment Methods

Excerpted from PDF v0.2.8 Ch. 10 (base date 2026-10-10; not re-tested 2026-12-03, `[unverified]`):

| Method | How It Works | Best For | Caveats |
| --- | --- | --- | --- |
| 1. Maya virtual Visa direct on web (primary) | Enter Maya virtual Visa directly on provider web billing page without Apple Pay/Google Play (author-tested) | Most web subscriptions | Personal KYC & card; risk controls vary |
| 2. Overseas Apple Pay / Google Play + Visa | Add personal Visa to overseas Apple ID or Google Account for IAP | Preferring iOS/Android IAP | Account region must match location & billing info |
| 3. Non-mainland China bank card (incl. HK/Macau) | Use personal non-mainland card on web or store | Already holding HK/overseas card | Needs cross-border online & 3-D Secure enabled |

Keep only one billing path per service and log where it charges to avoid duplicates. "Overseas ID + any Visa" is never guaranteed. Funding flows (CNY ⇄ HK / PH / US Mercury) are covered in companion PDF *CNY ⇄ Overseas Cards: Three-Route Guide*.

## 11. Apple ID and App Store Subscriptions

The primary route is direct web billing (§10). Use this section only for iPhone/iPad IAP:

1. Use real info for a new or existing Apple ID matching your actual region.
2. Enable 2FA on the Apple Account.
3. Add a personal Visa supporting cross-border online charges and 3-D Secure.
4. Confirm ChatGPT or Claude app and pricing in App Store.
5. Verify under "Settings → Apple Account → Subscriptions."

Apple lists GCash, Smart mobile billing, bank cards, and ShopeePay for Philippines Apple Accounts—not Apple Pay as a generic Apple Account method. ([Apple: Philippines payment methods](https://support.apple.com/en-ph/111741))

### 11.2 Maya and Apple Pay

Some X posts claim certain cards bind Apple Pay for GPT/Claude:
- [Goupenguin: Bybit card, Apple Pay, GPT/Claude cashback](https://x.com/Goupenguin/status/2051650931301687413)
- [dafangbigfang: Bybit card, Apple Pay, ChatGPT experience](https://x.com/dafangbigfang/status/2056323108416446858)

These contain referral/promo links and do not prove Maya works reliably in App Store. Apple's official Philippines Apple Pay issuers list does not include Maya. ([Apple: Participating banks in PH](https://support.apple.com/en-us/102897)) Treat your Apple Account's displayed payment options as authoritative.

## 12. Google Account and Google Play Subscriptions

Use this section only for Android IAP:

1. Sign in to Google Play with your Gmail.
2. Confirm Play country matches physical location and billing profile.
3. Add personal Visa, or funded PayMaya/Maya on a Philippines Play profile.
4. Subscribe inside the ChatGPT/Claude Android app under the right Google Account.
5. Verify renewal date under Play "Payments & subscriptions → Subscriptions."

Philippines Google Play officially supports PayMaya when registered and funded. ([Google Play: PH payment methods](https://support.google.com/googleplay/answer/2651410/google-play-%E6%8E%A5%E5%8F%97%E7%9A%84%E4%BB%98%E6%AC%BE%E6%96%B9%E5%BC%8F-%E7%BE%8E%E5%9B%BD?co=GENIE.CountryCode%3DPH)) Changing Play country requires presence, local payment method, and typically a 90-day cooldown. ([Google Play: Change country](https://support.google.com/googleplay/answer/7431675))

For Maya on PH Play: complete Maya KYC, ensure PH SMS works, fund Maya, add PayMaya/Maya in Play, run a small test purchase first, then subscribe and record order IDs. Google Play does not support generic virtual credit cards; keep Maya, phone, Google Account, and billing under the same owner.

## 13. Maya and Philippines Phone Number

### 13.1 DITO eSIM Prep

Confirm SMS support, international OTP delivery, top-up renewal, device eSIM band compatibility, personal KYC eligibility, and device-transfer recovery. Immediately test ordinary SMS, Google OTP, and Gmail security alerts, logging expiry and next top-up date.

### 13.2 Maya Setup and Maintenance

Author's stack: **Philippines DITO eSIM for OTPs + Maya virtual Visa for payments**. PDF v0.2.8 records Maya virtual Visa worked directly on web checkouts without Apple Pay/Google Play (`[unverified]` as of 2026-12-03).

1. Register Maya with your PH phone number.
2. Complete real-identity KYC.
3. Set a unique password and app security checks.
4. Fund and issue a Maya virtual Visa card.
5. Enter the card directly on provider web billing pages (primary route).
6. For Android IAP, add Maya wallet or personal Visa to Google Play and run a small test purchase first.
7. Log billing platform, renewal date, cancel path, and card ownership.

Never use another person's Maya account, card, ID, or SMS OTP, and never fabricate region or billing addresses.

## 14. Related Accounts and Funding (Summary Only)

The author's overseas accounts include US Mercury, HK ZA Bank / HSBC HK / BOCHK, PH Maya, and Singapore **Starry Blu** (PDF v0.2.8 Ch. 14 notes step-by-step Starry Blu onboarding was unavailable and therefore omitted rather than fabricated).

The author wired funds via HSBC HK "Global Transfer to Other Accounts" as a member contribution into Mercury Checking (**$100 USD received, $20 USD fee** at the time—not a fixed HSBC fee). Annual state report/renewal was still pending when PDF v0.2.8 / v1.4 were written (`[unverified]` now).

For entity setup, EIN (147C), Mercury docs, and org developer accounts, see *XW-EB-04* PDF v1.4. For CNY ⇄ overseas card funding routes, see *XW-EB-08* PDF v1.3 (links below).

## 15. Troubleshooting

### Not Receiving Verification Codes

1. Verify country code.
2. Confirm SIM/eSIM supports SMS (not data-only).
3. Check carrier international SMS roaming.
4. Check if the number has been reused heavily.
5. Wait for SMS delay.
6. Avoid requesting too many codes rapidly.
7. Switch to email or official recovery if available.

For critical accounts, replace virtual numbers with a long-term physical SIM or SMS eSIM.

### Google Play Payment Failures

Check Play country vs. billing profile match, active Google Account, Maya KYC, balance, cross-border Visa enablement, 3-D Secure, and existing duplicate subscriptions under another account.

### Apple Payment Failures

Check Apple ID region vs. payment method, accurate billing address, bank approval for overseas digital goods, issuer verification, duplicate subscriptions, and unpaid past balances.

### Duplicate Charges

ChatGPT and Claude can carry separate active subscriptions on web, App Store, and Google Play simultaneously. Inspect receipts to find the charging platform and cancel there—uninstalling an app does not stop store billing.

### Supported Platforms

| Platform | Support | Notes |
| --- | --- | --- |
| Windows 10/11, macOS | Supported | Browser or XConnect Desktop |
| iOS / iPadOS | Supported | |
| Android (incl. CN brands) | Supported | Devices without GMS see below |
| Huawei/Honor HarmonyOS 2.x–4.x (Android-compat) | Limited | Follow non-GMS Android guidance |
| HarmonyOS NEXT (no Android compat) | Unsupported | Use PC, Android, or iOS instead |

### Webpage Won't Open: Standard Diagnostics

#### Windows

1. Power-cycle modem/router (off ~30 s).
2. Change DNS: `Win+R` → `ncpa.cpl` → adapter Properties → IPv4 → `223.5.5.5` / `119.29.29.29` (or `1.1.1.1` / `8.8.8.8`), testing one pair at a time.
3. Run in Admin Command Prompt:

   ```bat
   ipconfig /flushdns
   ipconfig /release
   ipconfig /renew
   nslookup <target-domain>
   curl -I https://<target-domain>
   ```

4. Clear browser cache (`Ctrl+Shift+Delete`, All time, cookies + cached files) or hard-refresh (`Ctrl+F5`).
5. Check proxy settings (Settings → Network & Internet → Proxy) for stray manual proxy or PAC scripts, plus VPN/security software.
6. Simplest sequence: switch DNS → flush DNS → restart browser → incognito → test mobile hotspot.

#### macOS

1. Power-cycle router.
2. Change DNS in System Settings → Network → Details → DNS, or via terminal:

   ```bash
   networksetup -listallnetworkservices
   sudo networksetup -setdnsservers Wi-Fi 223.5.5.5 119.29.29.29
   # Restore DHCP automatic:
   sudo networksetup -setdnsservers Wi-Fi Empty
   ```

3. Flush DNS cache:

   ```bash
   sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder
   ```

4. Test `nslookup <target-domain>` and `curl -I https://<target-domain>`.
5. Check System Settings → Network → Proxies and retest in Safari/Chrome private window.

#### Linux / iOS / Android (Summary)

- **Linux**: `resolvectl flush-caches` (systemd-resolved), test `dig <target-domain>` and `curl -I https://<target-domain>`; check `http_proxy`/`https_proxy`.
- **iOS / iPadOS**: toggle airplane mode; set manual DNS under Wi-Fi → Configure DNS; inspect Settings → VPN & Device Management.
- **Android**: toggle airplane mode; disable Private DNS or set a reachable DoT host; compare Wi-Fi vs. cellular data.

#### Quick Triage

| Symptom | Likely Cause |
| --- | --- |
| Fails on corporate Wi-Fi, works on hotspot | Corporate egress, VPN, or firewall policy |
| Fails on all networks | Local proxy, DNS, browser, or security tool |
| Works on one ISP, fails on another after DNS change | ISP routing, IPv6, CDN PoP, or resolver issue |
| Loads fine, errors after login | Account or org policy (see below) |
| Only one site fails | Site access policy or outage |

### Case: Corporate PC Cannot Open NotebookLM

On a Windows corporate PC hitting "Can't reach this page" for `notebook.google.com`, suspect network policy first: corporate egress blocking Google, stale proxy/PAC, DNS filtering, Workspace admin disabling NotebookLM (usually loads then fails on login), or browser/TLS inspection. Test `nslookup`, `ping`, and `curl -I` plus a mobile hotspot; contact IT if corporate-only.

### Case: Works on China Unicom, Fails on China Mobile

Often ISP peering, IPv6, CDN routing, or resolver issues—changing DNS may not fix it. Temporary workaround: switch to Unicom or mobile hotspot.

### Login and Account Errors

Record exact error text, screenshot, timestamp, URL/app version. Separate "won't load," "login error," and "missing OTP." Use official password reset for bad credentials, try incognito/hotspot for CAPTCHA/blocks, wait out server outages, and contact Workspace/school IT for org policy blocks.

### Case: ChatGPT Subscription Declined with Overseas Card

Approval hinges on account and physical usage region matching official support—not just the card's issuing country. Cross-check [OpenAI: ChatGPT Supported Countries](https://help.openai.com/en/articles/7947663-chatgpt-supported-countries).

### Non-GMS Domestic Android Phones

Install APKs from official sites or trusted stores without Google Play; use web versions for Google-account services; manage Google Play subscriptions from iOS, desktop, or a GMS Android phone. HarmonyOS NEXT is unsupported.

### Case: Washed-Out or Shifted App Colors on Phone

If screenshots look fine but the screen looks gray/tinted, check system Accessibility → Color Correction / Color Inversion and Display → Color Mode (Natural vs. Adaptive).

## 16. Recommended Acceptance Checklist

### Network and Phone

- [ ] XConnect reliably reaches Google, Gmail, Gemini, X, ChatGPT, Claude, and Grok
- [ ] Overseas phone receives ordinary SMS
- [ ] Overseas phone supports pay-as-you-go top-ups
- [ ] Carrier account, balance, and expiry recorded
- [ ] Confirmed number is not immediately recycled when idle

### Accounts

- [ ] Gmail signs in and sends/receives mail
- [ ] Recovery email bound to Gmail
- [ ] Long-term phone bound to Gmail
- [ ] 2-Step Verification enabled on Gmail
- [ ] ChatGPT sign-in works
- [ ] Claude sign-in works
- [ ] Grok accessible via X account
- [ ] Gemini accessible with personal Google Account
- [ ] Antigravity accessible with personal or org Google Account
- [ ] Antigravity project scope and agent permissions reviewed
- [ ] Zero shared passwords across accounts

### Subscriptions and Billing

- [ ] Single primary billing path chosen per service (web card vs. App Store / Play) with no duplicates
- [ ] If web card: Maya virtual Visa or non-mainland card tested/active
- [ ] Apple ID region matches billing info
- [ ] Google Play country matches billing info
- [ ] If using Antigravity: ToS-associated country checked separately from Payments/Play
- [ ] Visa supports cross-border online payments
- [ ] Maya KYC complete
- [ ] Maya balance sufficient
- [ ] Billing platform logged per subscription
- [ ] Next renewal date logged
- [ ] Cancel entrypoints known for web, Apple, and Google Play

## 17. X Leads and Official References

### X Community Leads

- [Bybit U card + Apple Pay + GPT/Claude cashback claim](https://x.com/Goupenguin/status/2051650931301687413)
- [Bybit Georgia card + Apple Pay + ChatGPT notes](https://x.com/dafangbigfang/status/2056323108416446858)
- [Claude marketing post](https://x.com/mayaislam_ai/status/2070170058073268644): promotional content without reliable signup/payment proof.

Caveat: many X posts carry referral links, invite codes, or cashback promos—they prove only "someone said this," never long-term compliance or reliability.

### Official Documentation

- [Google: Verify your account](https://support.google.com/accounts/answer/114129)
- [OpenAI: ChatGPT Supported Countries](https://help.openai.com/en/articles/7947663-chatgpt-supported-countries)
- [OpenAI: Canceling your ChatGPT subscription](https://help.openai.com/en/articles/7232927-canceling-your-chatgpt-subscription)
- [Anthropic: How do I sign up for Claude Pro?](https://support.anthropic.com/en/articles/8325609-how-do-i-sign-up-for-claude-pro)
- [Anthropic: How do I cancel my paid Claude subscription?](https://support.anthropic.com/en/articles/8325617-how-do-i-cancel-my-paid-claude-subscription)
- [Google: Use Gemini Apps](https://support.google.com/gemini/answer/13275745)
- [Google: Gemini Apps plans & upgrades](https://support.google.com/gemini/answer/16275805)
- [Google Antigravity: Getting Started](https://antigravity.google/docs/getting-started)
- [Google Antigravity: Download](https://antigravity.google/download)
- [Google Antigravity: Pricing](https://antigravity.google/pricing)
- [Google Antigravity FAQ · Geographical availability](https://antigravity.google/docs/faq/) (PDF verified 2026-11-20)
- [Google: Terms of Service](https://policies.google.com/terms)
- [Google: Country association form](https://policies.google.com/country-association-form)
- [Google Payments: Profile country](https://support.google.com/paymentscenter/answer/9037801)
- [Google Play: Philippines payment methods](https://support.google.com/googleplay/answer/2651410/google-play-%E6%8E%A5%E5%8F%97%E7%9A%84%E4%BB%98%E6%AC%BE%E6%96%B9%E5%BC%8F-%E7%BE%8E%E5%9B%BD?co=GENIE.CountryCode%3DPH)
- [Google Play: Change country or region](https://support.google.com/googleplay/answer/7431675)
- [Anthropic Consumer Terms](https://www.anthropic.com/legal/consumer-terms)
- [Anthropic: Request a refund for a paid Claude plan](https://support.claude.com/en/articles/12386328-request-a-refund-for-a-paid-claude-plan)
- [Mercury FAQ](https://mercury.com/faq)
- [Mercury: Company address requirements](https://support.mercury.com/hc/en-us/articles/28769699533588-Company-address-requirements)
- [Mercury: Find card details](https://support.mercury.com/hc/en-us/articles/28779226316436-Find-your-Mercury-Business-card-details-in-the-dashboard-or-mobile-app)
- [Apple: Philippines Apple Account payment methods](https://support.apple.com/en-ph/111741)
- [Apple: Participating Apple Pay banks in PH](https://support.apple.com/en-us/102897)
- [Maya: Apple Pay merchant docs](https://developers.maya.ph/docs/apple-pay)

Antigravity FAQ, country association, Payments, refund terms, and Mercury docs carry PDF v0.2.8's **2026-11-20** verification date (`[unverified]` as of 2026-12-03).

## 18. Conclusion

The most reliable chain is: XConnect APP → long-term self-controlled overseas physical SIM or SMS eSIM → Gmail + recovery email → ChatGPT / Claude / Grok / Gemini → Antigravity desktop/CLI → personal Visa directly on web checkout (author-tested primary route: Maya virtual Visa). Apple ID / App Store and Google Play are optional IAP paths; on Philippines Google Play, Maya/PayMaya is officially supported. For Antigravity, check your Google Account's ToS-associated country first rather than treating Play or Payments country as the same switch. Keep virtual SMS strictly as a last resort.

Full diagrams, drafts, and funding/compliance guides live in the PDFs below; always verify against current official platform pages.

## 19. PDF Downloads

Drive file IDs and versions were verified on **2026-12-03** (Asia/Shanghai) with zero fabricated IDs. Content excerpts reflect **PDF v0.2.8** (34 pages, generated 2026-11-20 23:42:34 Asia/Shanghai) and matching versions of XW-EB-04 and XW-EB-08.

Primary document:

- [XW-EB-05 *AI Tool Go-Global Pass: Full Registration & Subscription Guide* PDF v0.2.8](https://drive.google.com/file/d/1HAN29B0VYoEHGqN3b_EBGdvzM3-2uI_B/view?usp=drivesdk)

Related reading (entity formation, funding, CNY ⇄ overseas card routes):

- [XW-EB-04 *First Step Overseas: One-Person Company Compliance Guide* PDF v1.4](https://drive.google.com/file/d/1z36up2-1qnYN_vFT_DlMx2TXX_Dv93bg/view?usp=drivesdk)
- [XW-EB-08 *CNY ⇄ Overseas Cards: Three-Route Guide* PDF v1.3](https://drive.google.com/file/d/1ftAz_9O8RdRXvfuIyH_RFEQYs4ooYH17/view?usp=drivesdk)

### Link Reachability Notes (Verified 2026-12-03)

- `1HAN29B0VYoEHGqN3b_EBGdvzM3-2uI_B`: confirmed v0.2.8, but resided in Drive Trash when checked (`[unverified]` if restored). No active duplicate v0.2.8 copy was found. Fallback non-trashed **PDF v0.2.7**: [Open v0.2.7](https://drive.google.com/file/d/1Hai79zyzVCkglix0kpeSf5__RWtcdSBi/view?usp=drivesdk) (modified 2026-11-30 12:31 Asia/Shanghai; predates the §9.3 US-path section).
- `1z36up2-1qnYN_vFT_DlMx2TXX_Dv93bg`: confirmed *First Step Overseas* v1.4, also in Drive Trash when checked. Identical non-trashed copy (2,968,916 bytes): [Open v1.4 (active copy)](https://drive.google.com/file/d/15HW9izduAsuGCUCojT6TbVkTjQK5v5CN/view?usp=drivesdk) (modified 2026-11-30 12:31 Asia/Shanghai).
- `1ftAz_9O8RdRXvfuIyH_RFEQYs4ooYH17`: confirmed *CNY ⇄ Overseas Cards* v1.3, **not** in Trash on 2026-12-03 and directly accessible.

Source repo version tags may trail issued PDFs (e.g., XW-EB-05 source read v0.2.7 while PDF was v0.2.8); always cite the verified PDF release tag.
