---
title: Apple Developer Program (Organization Account) Registration Guide Template
description: "Why not bet a utility app on domestic development platforms first? Because no matter how popular certain domestic ecosystems become, they cannot replace a stable cross-platform ecosystem. Another reason is that the ecosystem is too closed: once APIs, toolchains, distribution, and device coverage are locked into a single platform, both migration costs and uncertainty fall on developers and users. Recent utility apps explicitly state that HarmonyOS is not currently supported—not to talk down domestic platforms, but to avoid gambling with user availability and team maintenance costs."
entity: open-platform
doc_type: guide
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Apple Developer Program (Organization Account) Registration Guide Template

## Why Not Compete in Closed Domestic Development Platforms

Why not bet a utility app on domestic development platforms first? Because no matter how popular certain domestic ecosystems become, they cannot replace a stable cross-platform ecosystem. Another reason is that the ecosystem is too closed: once APIs, toolchains, distribution, and device coverage are locked into a single platform, both migration costs and uncertainty fall on developers and users. Recent utility apps explicitly state: HarmonyOS is not currently supported—not to talk down domestic platforms, but to avoid experimenting with user availability and team maintenance costs.

Last updated: 2026-10-11

## Applicable Scenarios

This guide applies to developers preparing to publish Apple ecosystem apps under a company or organization name—such as iOS, iPadOS, macOS, or visionOS apps—or teams that need TestFlight for external testing.

The core of an organization account is not "registering an Apple ID," but letting Apple verify three things: the applicant entity is a real legal entity capable of entering into contracts, the D-U-N-S Number matches the legal entity records, and the applicant is authorized to sign the Apple Developer Program agreement on behalf of the company.

The standard Apple Developer Program membership fee is currently USD $99/year; the actual enrollment page may display local currency and add applicable taxes depending on your region. Once the organization account is approved, the Seller displayed on the App Store is normally the company's legal name rather than the Account Holder's personal name.

## Entry Points

- Enrollment portal: https://developer.apple.com/programs/enroll/
- Account management and status check: https://developer.apple.com/account/
- App, agreement, tax, and banking management: https://appstoreconnect.apple.com/

## Prerequisites

| Item | Requirement | How to Prepare |
| --- | --- | --- |
| Apple Account | Two-factor authentication enabled; applicant must be at least the legal age of majority locally | Use a long-term, controllable company-purpose Apple Account |
| Legal Entity | Must be a legal entity able to enter into contracts with Apple; Apple does not accept DBAs, fictitious business names, trade names, or branch offices as organization entities | Use the exact full legal name on the company formation documents, e.g., `[Company Legal Name, LLC]` |
| D-U-N-S | 9-digit D-U-N-S Number; company name, address, and legal status in the D&B profile must match | Verify your D&B profile before starting Apple enrollment |
| Work Email | Email domain must be associated with the company domain | Prepare `dev@[company-domain]`, `legal@[company-domain]`, or the applicant's personal corporate email |
| Official Website | Publicly accessible and functional, with a domain clearly associated with the company | Launch the homepage, product overview, contact details, Privacy Policy, and Terms of Service first |
| Authorized Signatory | Applicant must have legal authority to bind the company to agreements | Owner, founder, executive, senior project lead, or authorized employee is fine; what matters is being able to explain the authority relationship |

## Minimum Website Setup

Apple's official enrollment requirements emphasize that the site must be "publicly accessible, functional, and associated with the organization." Privacy Policy and Terms of Service are not literally listed as required fields on the organization enrollment form, but they affect App Review, payments, corporate credibility, and reviews on other platforms, so prepare them together beforehand.

At a minimum, include the following on your website:

- Homepage: clearly explain what the company or product does and who it serves.
- Privacy Policy: describe what data is collected, purposes, third-party services, user rights, and contact information.
- Terms of Service: define service scope, accounts, billing, limitations, disclaimers, and governing law.
- Contact / Support: corporate email, support email, and a reachable phone number.
- Footer: company legal name, primary domain, and links to policy pages.

## Website and Work Email Standards

See `website_email_standard_guide.md` for detailed standards. For an Apple organization account, Apple cares most about whether the website is publicly accessible and functional, whether the domain can be linked to the organization, and whether the work email belongs to the company domain.

Google Workspace is recommended for managing company email. Use a real-person corporate email for the primary applicant (e.g., `firstname@[company-domain]`), `support@[company-domain]` for public support, and `legal@[company-domain]` in privacy and terms documents. Do not use personal Gmail, QQ, or free Outlook addresses as the primary contact email for an organization account.

For the website, prepare at least Home, Privacy Policy, Terms of Service, and Contact / Support. Put the company's legal name, policy links, and same-domain contact emails in the footer.

## Enrollment Region and Global Distribution for Mainland China Developers

Companies registered in Mainland China can enroll in the Apple Developer Program directly under Mainland China; there is no need to register a US account solely to reach overseas users. The enrollment region must stay consistent with the legal entity, contact address, tax details, and banking information—do not borrow information from another country or region to bypass review.

Apple Developer Program membership supports global app distribution. After your organization account is approved, select target countries or regions under App Availability in App Store Connect to submit for global release; final availability depends on Apple review, local laws, export controls, payment capabilities, and content policies.

If you choose to serve users on the Mainland China App Store, separately verify requirements such as app filing (备案), licenses, cryptography, healthcare, finance, publishing, or other regulated industry obligations. Being eligible to list in a country or region does not automatically satisfy local compliance requirements; complete any required filings or permits before submitting regulated services for review.

Once approved, the Seller on the App Store normally shows the company's legal name rather than the Account Holder's personal name. The legal entity name must match formation documents, D-U-N-S, tax, and banking records. Brand names, DBAs, or product names belong in the App Name, developer website, or product descriptions—not in place of the Seller legal name.

## Recommended Sequence

1. Lock down the primary domain first, e.g., `[company-domain.com]`. Use the same primary domain across Apple, Google, Microsoft, your website, and email whenever possible.
2. Configure corporate emails, e.g., `dev@[company-domain]`, `support@[company-domain]`, `legal@[company-domain]`.
3. Launch baseline website content: homepage, Privacy Policy, Terms of Service, and contact information.
4. Verify your D-U-N-S profile: confirm the legal entity name, registered address, mailing address, and legal entity status match your formation documents.
5. If you just requested or updated a D-U-N-S Number, wait for D&B to sync with Apple before submitting. Apple generally notes that D&B updates can take up to 2 business days to sync.
6. Prepare company documents: formation documents, certificate of registration or good standing, tax ID documentation, and D&B profile screenshots or confirmation emails.
7. Sign in to the enrollment portal using a long-term, controllable Apple Account and choose **Organization**.
8. Fill in the legal entity name, D-U-N-S Number, website, work email, applicant role, and phone number.
9. Wait for Apple verification. Apple may email or call to verify the applicant's authority to sign the developer agreement, and may request notarized copies of business documents.
10. After approval, pay the annual fee and access App Store Connect.
11. If you plan to sell paid apps, IAPs, or subscriptions, sign the Paid Apps Agreement and submit tax and banking information.

## Common Blockers

| Blocker | Typical Cause | Resolution |
| --- | --- | --- |
| D-U-N-S not found | Not yet generated by D&B, or company name/address mismatch | Update D&B first, wait for Apple sync, then retry |
| Company name mismatch | Different spellings across formation documents, D&B, tax, banking, and website | Pick one exact legal name as the canonical spelling; do not omit LLC, Inc., punctuation, or suffixes |
| Website rejected | Parked domain, thin content, or no clear tie to the company | Add homepage, policy pages, contact details, and legal entity identification |
| Work email rejected | Personal email used, or domain mismatches website/company domain | Use a corporate domain email and verify it can receive mail |
| Missed phone verification | Nobody answered Apple's call to the business representative | Keep the phone reachable during review; ensure voicemail and email also work |
| Additional document request | Regional or reviewer requirement for notarized business documents | Prepare crisp PDFs; obtain a notarized copy if required |

## Payouts and Taxes

If you only publish free apps after approval, you do not need to finish payout setup right away. Whenever you sell paid apps, IAPs, or subscriptions, you must sign the Paid Apps Agreement in the Business section of App Store Connect and provide tax and banking information.

Apple's official requirement: banking details and required tax forms must be submitted before receiving payouts. US entities typically file W-9 with an EIN; non-US entities may file W-8BEN, W-8BEN-E, or W-8ECI as guided by the questionnaire. The bank account must be held in the name of the enrolled developer legal entity (or individual).

Example: For a US LLC, prepare the EIN confirmation letter, legal entity name, company address, USD bank account details, routing number, and account number. The bank account holder name must match the developer entity.

## Risk-Control Recommendations

- Do not frequently change the company name, address, domain, or email during enrollment.
- Keep the entity name completely consistent across the Apple Account, corporate email, D&B, website, banking, and tax records.
- Use stable devices and stable network connections for enrollment and day-to-day management; avoid frequently switching regions, proxies, and browser fingerprints.
- Treat Apple's requests for supplementary documents as highest priority, and submit only clear, official, verifiable documents.
- Add at least two trusted team members, while keeping the Account Holder role with the most stable, long-term controllable person.

## Official References

- Apple Developer Program: https://developer.apple.com/programs/
- Program enrollment: https://developer.apple.com/help/account/membership/program-enrollment
- D-U-N-S Number: https://developer.apple.com/help/account/membership/D-U-N-S/
- Identity verification: https://developer.apple.com/help/account/membership/identity-verification/
- Provide tax information: https://developer.apple.com/help/app-store-connect/manage-tax-information/provide-tax-information
- Enter banking information: https://developer.apple.com/help/app-store-connect/manage-banking-information/enter-banking-information/
