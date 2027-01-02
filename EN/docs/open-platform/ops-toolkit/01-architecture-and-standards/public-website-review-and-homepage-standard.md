---
title: Public Website and App Store Review Standard
description: This standard defines the public website requirements of XWork Technologies for Google Play and Apple App Review, governing homepage design, legal pages, domain routing, and release acceptance. Websites must be publicly accessible materials reviewers can inspect without logging in, installing the app, or receiving manual authorization—not a console login gate.
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Public Website and App Store Review Standard

This standard defines the public website requirements of XWork Technologies for Google Play and Apple App Review, governing homepage design, legal pages, domain routing, and release acceptance. Websites must be publicly accessible materials reviewers can inspect without logging in, installing the app, or receiving manual authorization—not a console login gate.

## 1. Review Objectives

Every release environment must serve a stable brand homepage and expose the following pages directly under the same brand domain:

| Path | Purpose | Review Requirement |
| --- | --- | --- |
| `/` | Company & product homepage | `200`, HTTPS, no cross-brand redirects; states company name, product purpose, and support entry |
| `/about` | Company & product overview | `200`, identifies the legal entity and product positioning |
| `/privacy` | Privacy Policy | `200`, publicly readable; describes data collection, usage, sharing, retention, and deletion |
| `/terms` | Terms of Service | `200`, publicly readable; covers service scope, account responsibilities, and contact channels |
| `/contact` | Contact information | `200`, provides a working corporate email or other stable contact channel |
| `/support` | User support | `200`, provides support entry, contact info, and issue-reporting channels |
| `/robots.txt` | Crawl rules | `200`, must not block Googlebot or Apple reviewers from accessing public pages |
| `/sitemap.xml` | Page index | `200`, lists only canonical URLs under the current brand domain |

All public review pages must satisfy:

- Valid HTTPS certificate, accessible to both ordinary browsers and cookie-less automated clients.
- First response must not return `3xx`; legal pages must never redirect to `svc.plus`, `console.svc.plus`, or unrelated domains.
- No login, subscription, CAPTCHA, geo-restriction, or JavaScript required to read privacy policies and contact details.
- Company name must remain consistent across page body, `title`, `meta description`, organization structured data, and footer. When `XWork Technologies LLC` is the legal entity, all review materials must use that exact name; `XWork Technologies` may be used as the display brand name.
- Footer must link directly from the homepage to Privacy, Terms, Support, and Contact, with no links to deprecated domains.
- Homepage clearly describes the product as a legitimate Secure Network Tunnel, Privacy Protection, or Network Reliability service—no misleading claims or placeholder content.

## 2. Privacy and Legal Content

`/privacy` is a mandatory review page and must not merely contain an external link. At a minimum, it must clearly state:

1. Which account, device, diagnostic, and usage data are collected, and the source of each category;
2. The purpose of each data category, and which data are strictly necessary to deliver the service;
3. Whether data are shared with analytics, hosting, payment, or other third parties, and the safeguards those third parties must observe;
4. Data retention periods, deletion procedures, how to withdraw consent, and how users exercise their rights;
5. Organization name, mailing address or email, and the channel for handling privacy inquiries.

The page must show a last-updated date and be readable on mobile devices. Collection disclosures must align with in-app permissions, SDKs, App Store Connect privacy nutrition labels, and the Play Console Data Safety form.

Apple requires a privacy policy URL in App Store Connect plus an easy-to-find link inside the app, and requires the Support URL to provide up-to-date contact info. Google Play organization accounts require verifying ownership of the organization's website, so the website entity name, domain, and Play Console / Payments Profile details must match. Official guidance: [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/), [Apple App Review FAQ](https://developer.apple.com/app-store/review/), [Google Android Developer Website Verification](https://support.google.com/android-developer-console/answer/16641416), and [Google Play Developer Account Information Requirements](https://support.google.com/googleplay/android-developer/answer/13628312).

## 3. Homepage Design Standards

At or near the top of the homepage (above the fold), reviewers should immediately confirm:

- The `XWork Technologies` brand name and consistent legal entity name;
- What the product is, what user problem it solves, and which platforms are supported;
- Visible links to Privacy, Terms, Support, and Contact;
- Corporate email or support channels;
- Relevant descriptions of security, privacy, and system networking capabilities.

Homepage design must work across mobile and desktop viewports and satisfy these accessibility constraints:

- Semantic heading hierarchy with exactly one primary `h1` per page;
- Clear contrast on body text and links, with keyboard focus and activation support for all navigation items;
- Does not rely on hover, animation, or color alone to convey meaning;
- Complete `lang`, page title, canonical link, and social preview metadata;
- Key text is rendered as real text rather than embedded inside images, with no horizontal overflow on narrow screens;
- Legal pages use stable static or SSR content so the organization name and contact details remain visible even if client scripts fail.

The homepage may link to the console for sign-in, but review information and legal pages must stay on the brand homepage domain. The brand homepage must never auto-redirect reviewers into a login page or console.

## 4. Environment Domain Contract

Environment routing must preserve the following boundaries:

| Environment | Brand Homepage | Console / Runtime Entry | Rule |
| --- | --- | --- | --- |
| UAT | `https://onwalk.net` | `https://console.onwalk.net`; `console-cloudflare-uat.onwalk.net` only as the declared UAT entry | Homepage and legal pages must return `200` in place on `onwalk.net` or `console.onwalk.net` |
| PROD | `https://xworktech.com` | `https://console.svc.plus`; `https://console-serverless-prod.svc.plus` | Homepage is pinned to `xworktech.com`; do not add or rely on `console.xworktech.com` or `console-serverless-prod.xworktech.com` |

Frontend Router website routing must identify brand domains by `Host`: homepage and public review pages render in place on the brand domain; only login, account, and console features cross into the `svc.plus` control plane per established rules. Adding or removing domains requires updating GitOps declarations, Cloudflare Custom Domains, DNS, canonicals, robots, and sitemap in lockstep.

## 5. Pre-Release Hard Gates

PROD preparation is permitted only after UAT passes. If any check below fails, the pipeline must halt in the current environment and must not start PROD:

```bash
PUBLIC_HOSTS=(console.onwalk.net) # UAT; change to xworktech.com for PROD verification
for host in "${PUBLIC_HOSTS[@]}"; do
  for path in / /about /privacy /terms /contact /support /robots.txt /sitemap.xml; do
    curl --fail --silent --show-error --max-time 15 \
      --dump-header - --output /dev/null \
      --write-out "$host$path %{http_code} %{redirect_url}\n" \
      "https://$host$path"
  done
done
```

Acceptance records must include at minimum:

1. Final status `200` for every URL, with no `Location` header;
2. `Content-Type` is `text/html` for HTML pages and matching text/XML types for robots and sitemap;
3. HTML canonicals point to the current brand domain, never to legacy `svc.plus` pages;
4. `robots.txt` allows crawling public review pages, and `sitemap.xml` lists only valid URLs under the current brand domain;
5. Re-verify Homepage, Privacy, and Support using a cookie-less, logged-out browser session;
6. Save the UAT workflow run link, router version, Cloudflare Custom Domain status, and probe results into the release evidence.

Production verification must additionally inspect `xworktech.com`; UAT results cannot substitute for PROD. Current review snapshot (2026-09-13): on UAT snapshot `daily-build-2026.09.13-r8`, the homepage, legal, and support paths plus robots/sitemap on both `onwalk.net` and `console.onwalk.net` returned `200` with no redirects; release records are [Daily Main Snapshot 34743118398](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/34743118398) and [Serverless Orchestrator 34743298874](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/34743298874). PROD completed self-hosted deployment using immutable release ref `v2026.09.13-r6` and verified app artifact `v2026.09.13-r4`, with all stages succeeding in [Selfhost Orchestrator 34748398026](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/34748398026). Public probes confirmed that `xworktech.com`'s Homepage, About, Privacy, Terms, Contact, Support, `robots.txt`, and `sitemap.xml` all return `200` directly with no `Location` redirect; HTML pages include the organization name and point canonicals to `https://xworktech.com`. `console.svc.plus` and `console-serverless-prod.svc.plus` remain protected by Cloudflare challenges and serve as production control-plane entry points—not public legal pages for Google Play/Apple—so they must never be linked as homepage or legal page URLs.

## 6. Change Checklist

- [ ] Homepage, About, Privacy, Terms, Contact, and Support return `200` directly on every target brand domain.
- [ ] No legal-page redirects to `svc.plus`, no stale Custom Domains, and no broken DNS records.
- [ ] Organization legal name, email, and address match Google Payments Profile, D-U-N-S, Play Console, and App Store Connect.
- [ ] Privacy disclosures align with app permissions, SDKs, Data Safety form, and in-app entry points.
- [ ] Both the homepage footer and in-app settings open Privacy and Support.
- [ ] robots, sitemap, canonicals, TLS, and mobile layout are verified.
- [ ] UAT run succeeded and evidence is archived; create or trigger PROD release only after every check passes.
