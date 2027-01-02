---
title: Microsoft Partner Center / Microsoft Store (Company Developer Account) Registration Guide Template
description: "Why not bet a utility app on domestic Chinese developer platforms first? Because no matter how hyped \"Brand X\", \"Auto X\", or \"Far Ahead X\" may be, they cannot replace a stable cross-platform ecosystem. Another reason is that the ecosystem is overly closed: once APIs, toolchains, distribution, and device coverage are locked into a single platform, both developers and users bear the migration cost and uncertainty. Recent utility apps explicitly state \"HarmonyOS is not currently supported\"—not to disparage domestic platforms…"
entity: open-platform
doc_type: guide
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Microsoft Partner Center / Microsoft Store (Company Developer Account) Registration Guide Template

## Why Not Compete on Domestic Developer Platforms

Why not bet a utility app on domestic Chinese developer platforms first? Because no matter how hyped "Brand X", "Auto X", or "Far Ahead X" may be, they cannot replace a stable cross-platform ecosystem. Another reason is that the ecosystem is overly closed: once APIs, toolchains, distribution, and device coverage are locked into a single platform, both developers and users bear the migration cost and uncertainty. Recent utility apps explicitly state: HarmonyOS is not currently supported—not to disparage domestic platforms, but because we refuse to gamble user availability and team maintenance costs on experiments.

Updated: 2026-10-11

## Applicable Scenarios

This guide applies to teams preparing to publish Windows desktop clients, Microsoft Store apps, MSIX / MSI / EXE installers, or Edge extensions under a company entity, or planning to later connect with Microsoft Marketplace, Azure, and Microsoft for Startups.

For commercial releases, use a Microsoft Store Company developer account. Do not mistakenly select Individual, because Partner Center does not support converting an Individual developer account directly into a Company account; picking the wrong type usually requires creating a new company account from scratch.

Under the new Microsoft Store registration flow, both Individual and Company developer accounts have no registration fee. Company accounts must enter through the new onboarding entry point, otherwise you may be routed to the legacy flow.

## Entry Points

- New Store developer registration entry: https://storedeveloper.microsoft.com/
- Partner Center: https://partner.microsoft.com/dashboard/
- Microsoft Store app submission area: Partner Center → Apps & Games
- Microsoft for Startups: https://www.microsoft.com/startups

Note: To publish Windows apps or Store apps, go through Store developer onboarding. Microsoft AI Cloud Partner Program and Microsoft for Startups are separate partner or startup support tracks—do not conflate them with the Store developer account step.

## Registration Prerequisites

| Item | Requirement | How to Prepare |
| --- | --- | --- |
| Account type | Select Company account | Always prefer Company for commercial, corporate, and team releases |
| Sign-in account | Company accounts can use either a personal Microsoft Account or a Microsoft Entra ID work account | A long-term controllable MSA works in the early stage; plan an Entra tenant and team permissions as you mature |
| D-U-N-S | A 9-digit DUNS number is recommended for the fastest verification | Prefer D-U-N-S over manual document review |
| Alternative documents | If not using DUNS, you may upload company formation, registration, government registry, or tax documents | Prepare official documents such as formation, registration, good standing, or tax filing records |
| Work email | The verification email should match the company domain; personal email services like Gmail / Yahoo are not supported for the verification field | Use a corporate email assigned to an individual; avoid group aliases and plus addressing |
| Domain proof | If the email domain does not match the company domain, domain ownership proof or purchase/renewal invoices may be required | Keep the primary domain, company email, website, and D-U-N-S aligned as much as possible |
| Customer contact info | Phone number, address, and email may be publicly displayed on the Store listing | Prepare a support email, an answerable phone number, and a publicly listable address or registered agent address |


## Official Website and Work Email Standards

See `website_email_standard_guide.md` for full standards. Microsoft is strict about corporate email and domain consistency. The primary verification email should be a named individual's corporate email, such as `firstname@[company-domain]`, rather than a group alias, generic mailbox, or plus-addressed email.

We recommend setting up your corporate email system with Google Workspace first; if you later need Azure, Entra ID, Teams, or enterprise permission management, plan a Microsoft Entra tenant. Avoid frequently switching email providers, primary domains, or sign-in tenants in the early stage.

The official website must at minimum include Home, Product / Solutions, Privacy Policy, Terms of Service, and Contact / Support. Because Store customer contact details may be made public, plan `support@[company-domain]`, a contact phone number, and a publicly listable address ahead of time.

## Recommended Registration Order

1. Start from `https://storedeveloper.microsoft.com/`—do not begin from legacy Partner Center, Xbox, or Visual Studio entry points.
2. Click Get started and select Company account (free).
3. Sign in with an MSA or a Microsoft Entra ID work account. A personal MSA is only the sign-in identity, not the developer account type; Company account is the developer entity type.
4. Select D-U-N-S verification, enter the company's legal details, and verify the auto-populated legal name and address.
5. Fill in contact information and Store support contact details. The verification email must be on the corporate domain and able to receive OTP codes.
6. Accept the agreement and submit for verification.
7. Check the status of mandatory due diligence, business verification, and employment verification in Verification summary.
8. If routed to manual review, expect 2–5 business days; document review may take 3–5 business days. Wait for email updates during this period and avoid repeatedly editing entity details.
9. Once approved, choose Publish to Store to enter Apps & Games in Partner Center.
10. If the app submission entry is briefly unavailable, wait about 5–30 minutes and refresh.

## Tax, Payout Permissions, and Receiving Funds

If you only publish free apps, you do not necessarily have to set up payout and tax profiles immediately. If you plan to sell paid apps, in-app purchases, subscriptions, Marketplace transactable offers, or other monetized items, you must configure a payout account and tax forms in Partner Center.

Per Microsoft's official documentation: after completing your account, Publisher agreement, and vetting, publishing a transactable offer requires configuring a payout account and completing tax forms. Non-US publishers typically submit an IRS W-8 form guided online; US entities typically submit a W-9. After submitting tax and payout profiles, verification usually takes up to 48 hours.

Example: For a US LLC, prepare your EIN confirmation letter, IRS legal business name, company address, and USD bank account routing number, account number, account holder name, and bank address. If the platform asks for beneficial owners or authorized representatives, provide the legal representative or authorized officer truthfully.

## Edge Extensions and Windows Desktop Clients

Microsoft Store / Partner Center handles Windows app publishing. Edge extensions are typically submitted through Microsoft Edge Add-ons; while the account and Microsoft ecosystem profile are related, do not assume every material is shared seamlessly between Store apps and Edge extensions. Keep your company identity, domain, privacy policy, and support email unified so they can be reused across Store, Edge, Azure, and Marketplace.

If your Windows desktop client will be distributed through the Store:

- Prepare documentation for installation, uninstallation, updates, and permissions for MSI / EXE / MSIX packages.
- Publish the privacy policy URL and support URL in advance.
- Ensure customer contact details are real and reachable.
- If the app involves background services, network proxying, device control, AI features, or account login, prepare reviewer notes and test accounts.

## Relationship Between Azure Startup Credits and Partner Center

Microsoft for Startups / Founders Hub is a separate registration process from the Store developer account. Azure credits are requested through Microsoft for Startups and managed in the Azure Portal. According to Microsoft documentation, the new flow may start with a smaller initial startup credit allocation and unlock higher tiers as business verification, usage, and project progress advance.

Practical strategy: prepare your company entity, official website, domain email, D-U-N-S, tax ID, privacy policy, and terms of service first; these materials can simultaneously serve the Store Company developer account, Google / Apple organization accounts, and Microsoft for Startups.

## Common Blockers

| Blocker | Typical Cause | Resolution |
| --- | --- | --- |
| Routed to legacy flow or paid page | Entered from legacy Partner Center / Visual Studio / Xbox entry point | Sign out and restart from `storedeveloper.microsoft.com` |
| Accidentally selected Individual | Assumed using an MSA sign-in made Individual vs. Company interchangeable | Create a new Company developer account; Individual cannot be directly converted to Company |
| D-U-N-S mismatch | Company name, address, or domain differs from D&B records | Fix D&B and official website details first, then retry |
| Verification email failed | Used Gmail / Yahoo, group alias, plus addressing, or a mismatched domain | Use a named individual's corporate-domain email capable of receiving OTPs |
| Domain verification failed | Domain purchase records do not clearly show the company or contact | Prepare domain registration or renewal invoices, WHOIS / registrar records, and official website entity info |
| Slow document review | Skipped DUNS and uploaded documents into manual review | Prefer DUNS; for follow-up requests, upload only official, current, legible documents |
| Vetting rejected | Failed any of the five verification categories | Review the rejection reason in Partner Center Account settings and use Fix now to submit the required materials |

## Risk Control Recommendations

- During company account registration, do not repeatedly switch sign-in accounts, tenants, domains, or emails.
- Keep MSA, Entra, Partner Center, D-U-N-S, official website, tax, and banking records under the exact same company identity.
- Assign at least two Owners / administrators in Partner Center to avoid recovery issues from losing a single account.
- Store customer contact details may be publicly visible—plan the support email, phone number, and address in advance.
- Wait until entity verification passes before enabling paid or payout capabilities; do not repeatedly modify tax profiles while company verification is still unstable.

## Official References

- Open a Microsoft Store developer account: https://learn.microsoft.com/en-us/windows/apps/publish/partner-center/open-a-developer-account
- Company account verification requirements: https://learn.microsoft.com/en-us/windows/apps/publish/store-business-verification-reqs
- Set up payout and tax profiles: https://learn.microsoft.com/en-us/partner-center/account-settings/set-up-your-payout-account
- Microsoft for Startups FAQ: https://learn.microsoft.com/en-us/startups/microsoft-for-startups/mfs-faqs
- Getting started with Microsoft for Startups: https://learn.microsoft.com/en-us/startups/microsoft-for-startups/getting-started-mfs
