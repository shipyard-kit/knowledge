---
title: Google Play Console (Organization Developer Account) Registration Guide Template
description: Why not bet a utility app on domestic development platforms first? No matter how hyped "Brand X", "Auto Y", or "Way-Ahead Z" may be, they cannot replace a stable cross-platform ecosystem. Another reason is overly closed ecosystems — once APIs, toolchains, distribution, and device coverage are locked into a single platform, migration costs and uncertainty fall on both developers and users. For recent utility apps, we explicitly state that HarmonyOS is not currently supported — not to disparage domestic platforms, but because we refuse to gamble user availability and team maintenance costs.
entity: open-platform
doc_type: guide
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Google Play Console (Organization Developer Account) Registration Guide Template

## Why Not Compete on Domestic Development Platforms

Why not bet a utility app on domestic development platforms first? No matter how hyped "Brand X", "Auto Y", or "Way-Ahead Z" may be, they cannot replace a stable cross-platform ecosystem. Another reason is overly closed ecosystems: once APIs, toolchains, distribution, and device coverage are locked into a single platform, migration costs and uncertainty fall on both developers and users. For recent utility apps, we explicitly state: HarmonyOS is not currently supported — not to disparage domestic platforms, but because we refuse to gamble user availability and team maintenance costs.

Updated: 2026-10-11

## Applicable Scenarios

This guide applies to developers preparing to publish Android apps under a company, organization, or commercial entity. Organization accounts are suited for long-term operations, multi-person collaboration, brand publishing, advertising or in-app purchase monetization, and high-sensitivity app categories such as finance, health, VPN, and government.

Organization and personal accounts offer essentially the same features, but their verification logic differs. Organization accounts place greater weight on D-U-N-S, organizational documents, payment profiles, authorized representative identity, official website ownership, and corporate contact information.

Note: Google's current official documentation states that new personal developer accounts need at least 12 testers continuously opted in for 14 days before applying for production access — not 20. Organization accounts are not subject to this new-personal-account testing threshold, but must still complete organization identity, contact information, website, and payment profile verification.

The Google Play Console registration fee is a one-time $25 USD charge.

## Portals

- Play Console: https://play.google.com/console/signup
- Android Developer Console Help: https://support.google.com/android-developer-console/
- Play Console Help: https://support.google.com/googleplay/android-developer/

## Registration Prerequisites

| Item | Requirement | Preparation |
| --- | --- | --- |
| Google Account | Used to create and hold the Play Console developer account | Use a long-term, company-controlled Google Account; enable 2FA |
| Account Type | Select Organization | Prefer an Organization account for commercial publishing instead of casually opening a personal account first |
| Google Payments profile | Bound during registration; legal name and address come from the payments profile | Create or select an organization payments profile whose name and address match company filings |
| D-U-N-S | Required for organization accounts; Google explicitly states you cannot create an organization account without a D-U-N-S (the few regions where it is unavailable must contact support first) | Confirm your D&B record is accurate before registering Play Console |
| Organization Documents | Official organizational documents; name must match the D&B record | Prepare formation documents, certificate of registration, certificate of good standing, tax documents, or government filings |
| Authorized Representative ID | Official ID for an individual authorized to represent the organization | Prepare passport, national ID, or locally supported identification |
| Official Website | Organization accounts must verify website ownership | Add the official website to Google Search Console in advance |
| Contact Information | Contact email and phone require OTP verification; organization emails should be tied to the business | Prepare `admin@[company-domain]`, `dev@[company-domain]`, or the applicant's corporate email |

## Official Website and Domain Preparation

Google requires organization accounts to verify website ownership. The process links Android Developer Console with Google Search Console via an association. If the site is not yet in Search Console, register and complete domain verification first.

Complete the following before applying:

- Unified primary domain: use the same primary domain across all platform emails, the official website, and policy pages wherever possible.
- Search Console domain verification: DNS TXT is the most reliable method.
- Official policy pages: Privacy Policy and Terms of Service.
- Public Play Store contact info: developer email, developer phone, and website must all be maintainable long-term.
- Privacy Policy URL: if the app collects personal or device data, a privacy policy is mandatory for subsequent release.


## Official Website and Work Email Standards

See `website_email_standard_guide.md` for full standards. Because Google organization accounts verify website ownership, it is recommended to manage company email with Google Workspace and use the same ecosystem to verify the domain in Google Search Console.

The primary application account may be a Workspace account. Use `support@[company-domain]` as the public-facing developer email, and real-person corporate emails such as `firstname@[company-domain]` for the platform owner or payments profile administrator. Personal emails or generic emails unrelated to the company are not recommended for organization accounts.

At a minimum, the official website should include Home, Product / Solutions, Privacy Policy, Terms of Service, and Contact / Support. The Privacy Policy URL will be reused repeatedly across app submission, the Data Safety form, and review workflows.

## Recommended Order of Steps

1. Decide on the primary domain and configure company email, official website, Privacy Policy, and Terms of Service.
2. Verify the primary domain in Google Search Console.
3. Verify D-U-N-S details: company name, address, legal entity, and registration documents must match.
4. Prepare an organization payments profile. Do not substitute a personal payments profile for a company entity.
5. Prepare company documents: formation documents, certificate of good standing, tax ID documents, D&B info, and proof of business address or utility bills.
6. Prepare the authorized representative's ID along with a company email and phone capable of receiving OTPs.
7. Go to Play Console signup and pay the $25 registration fee.
8. Select Organization and enter developer name, D-U-N-S, organization name, address, website, contact person, language, organization type, and organization size.
9. Complete identity verification: D-U-N-S, authorized representative ID, official organization documents, and email/phone OTPs.
10. Complete website verification: approve the association through Search Console.
11. If monetizing, open Payments settings to configure merchant tax, bank, and payout details.
12. Before creating an app, prepare package name, signing key, privacy policy, Data Safety form, test accounts, and review notes.

## Tax and Payouts

Google handles registration identity verification and merchant tax separately. Creating an organization account centers on D-U-N-S, organizational documents, authorized representative identity, payments profile, website, and contact information. To receive timely merchant payouts, you must also add tax information in the payments profile.

Google's official documentation states that LLCs, corporations, and partnerships must provide an EIN and IRS-registered legal business name in the payments profile so information Google reports to the IRS matches. U.S. merchants typically submit Form W-9; non-U.S. merchants typically submit a Certificate of Foreign Status (e.g., W-8BEN) according to system prompts.

Example: if the entity is a U.S. LLC, wait until you receive the official EIN confirmation letter before configuring merchant tax info, to avoid exhausting TIN/business name verification attempts or triggering manual review.

## Network and Account Risk Controls

Google's risk controls are more sensitive than the surface workflow suggests; treat your "account environment" as part of your registration materials.

- Manage Play Console from a clean, fixed, long-term stable device and network.
- Do not mix with previously suspended developer accounts, devices, browser profiles, payment profiles, phone numbers, or email addresses.
- Do not frequently switch proxies, countries/regions, device fingerprints, or login locations.
- Keep your Google Account, payments profile, D-U-N-S, official website, Search Console, and tax info aligned under a single company identity.
- After registration, start with minimal, compliant operations — do not mass-create package names, repeatedly delete/modify apps, or submit low-completeness APKs/AABs in a short period.
- Ensure all public contact info is real and reachable; Google may check account activity by email or phone.

## Common Blockers

| Blocker | Typical Cause | Resolution |
| --- | --- | --- |
| D-U-N-S rejected | D&B company name/address does not match payments profile | Fix D&B first, then update payments profile so both match exactly |
| Organization document unsupported | Document is not from a trusted government, tax, chamber of commerce, or business registry source | Submit official formation, registration, good standing, or tax authority documents |
| Website verification failed | Search Console owner did not approve, or URL was entered incorrectly | Complete Search Console domain verification with the same Google Account |
| Email/phone verification failed | OTP not received, or email is too personal / cannot be maintained long-term | Switch to a corporate domain email and stable phone number |
| Tax info failed | EIN or legal business name does not match IRS records | Enter the exact name shown on the tax ID confirmation letter |
| Review delayed | Inconsistencies across registration data, device, network, or payment profile | Pause changes, align all records, and resubmit |

## Official References

- Get started with Play Console: https://support.google.com/googleplay/android-developer/answer/6112435
- Required information to create an Android Developer Console account: https://support.google.com/android-developer-console/answer/16640818
- Choose a developer account type: https://support.google.com/android-developer-console/answer/16641046
- Verify your Android developer identity information: https://support.google.com/android-developer-console/answer/16641416
- Contact information requirements: https://support.google.com/googleplay/android-developer/answer/10840893
- App testing requirements for new personal developer accounts: https://support.google.com/googleplay/android-developer/answer/14151465
- Enter merchant tax information: https://support.google.com/googleplay/android-developer/answer/7163598
