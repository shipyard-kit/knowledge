---
title: XWork Technologies LLC Company Homepage, Product Matrix, and Compliance Verification Specification
description: "Company and compliance: XWork Technologies LLC company homepage, XWorkMate, XConnect, and XConnect Zero product matrix, and third-party compliance verification specification."
entity: open-platform
doc_type: reference
lang: en
slug: company-homepage-and-product-verification-specification
status: published
tags:
- website
- branding
- compliance
---

# XWork Technologies LLC Company Homepage, Product Matrix, and Compliance Verification Specification

## 1. Brand Migration Background and Unified Legal Entity Definition

| Stage | Domain & Identity | Historical Positioning & Current Status | Governance Action |
| :--- | :--- | :--- | :--- |
| **Stage 1: Early Development** | `onwalk.net` | Early testing and prototype development domain. | **Fully Retired**: Remove all text and code remnants from public pages; apply unified 301 redirects to `xworktech.com`. |
| **Stage 2: Cloud Service Foundation** | `svc.plus` | Infrastructure and backend microservice runtime domain (e.g., `accounts.svc.plus`, `gateway.svc.plus`, `dl.svc.plus`). | **Retained for Backend Network**: Strictly prohibited from direct linking in public marketing navigation or product overview pages to avoid triggering third-party review "domain mismatch" rejections. |
| **Stage 3: Legal Entity Established** | `xworktech.com` | **XWork Technologies LLC**'s sole external brand portal and corporate website. | **Unified Definition**: Consolidate all public homepages, product pages, legal terms, and verification surfaces here. Copyright is standardized as `© 2026 XWork Technologies LLC`. |

---

## 2. Auditor 30-Second Rule

Third-party reviews (such as Google Workspace domain verification, OAuth developer verification, and App Store reviews) are typically conducted through a combination of automated crawling and rapid human inspection. The site must clearly answer the following 6 core questions within **30 seconds**:

```mermaid
graph TD
    A["Auditor visits xworktech.com"] --> Q1["1. Who are you?<br/>XWork Technologies LLC"]
    A --> Q2["2. What are you building?<br/>XWorkMate: AI Workspace connecting models, agents, tools, and data"]
    A --> Q3["3. Is there a real product?<br/>/products/xworkmate: Real architecture, workflows, screenshots, and docs"]
    A --> Q4["4. Can I use it?<br/>Start Free / Client download guide (publicly reachable, no 403 block)"]
    A --> Q5["5. Is the company real?<br/>About / Contact / Terms / Privacy / @xworktech.com email"]
    A --> Q6["6. Is development active?<br/>Real public GitHub repos, release artifacts, commit activity, and docs"]
```

1. **Who are you?**
   - The homepage Header, Badge, and Footer prominently display `Built by XWork Technologies LLC`.
   - The footer copyright is fixed as `© 2026 XWork Technologies LLC`.
2. **What are you building?**
   - Flagship product: **XWorkMate** — a unified AI workspace that connects models, intelligent assistants, tools, and local/remote data to execute real work.
3. **Is there a real product?**
   - Visiting `/products/xworkmate` directly serves server-rendered product UI, feature demos, and technical pipelines; blank loading states or error pages are strictly prohibited.
4. **Can I use it?**
   - Provides a "Start Free" or "Client Download" entry point so both visitors and auditors can immediately understand how the product is delivered.
5. **Is the company real?**
   - Provides complete `/about` (Company Overview), `/contact` (Contact Information), `/privacy` (Privacy Policy), and `/terms` (Terms of Service) pages.
   - Public support email addresses are standardized to `support@xworktech.com` and `contact@xworktech.com`; personal Gmail addresses are strictly prohibited on public verification surfaces.
6. **Is development active?**
   - Each product page includes a "Source code & downloads" section linking directly to public GitHub repositories and the latest GitHub Release artifacts.

---

## 3. Product Landing Page 6-Module Standard

Every product introduction landing page (using `/products/xworkmate` as the baseline template) must include the following 6 structured information modules:

```text
┌────────────────────────────────────────────────────────┐
│ 1. Hero & Tagline                                      │
│    - Product name, one-line positioning, Primary/Sec   │
│      CTAs                                              │
├────────────────────────────────────────────────────────┤
│ 2. What it is                                          │
│    - Clear product definition removing ambiguity       │
├────────────────────────────────────────────────────────┤
│ 3. Problem                                             │
│    - Core pain points: fragmented models, siloed       │
│      tools, stateless conversations                    │
├────────────────────────────────────────────────────────┤
│ 4. How it works                                        │
│    - Architecture diagram & 4-step execution flow      │
│      (App → Bridge → Session)                          │
├────────────────────────────────────────────────────────┤
│ 5. Product screenshots                                 │
│    - High-res screenshots of desktop client & console  │
├────────────────────────────────────────────────────────┤
│ 6. Current availability & Get started                  │
│    - Multi-platform matrix (macOS / Win / Linux / Web) │
│    - GitHub repo links & Release download links        │
└────────────────────────────────────────────────────────┘
```

---

## 4. Frontend Architecture: No Hardcoding Standard

Drawing on modular decoupling practices from modern SaaS starter projects (such as `startfast-pro`), frontend code must follow these contracts:

1. **Single Source of Truth**:
   - All brand names, legal company names, official email addresses, social links, and GitHub repository URLs are read from `src/lib/company.ts`.
   - Hardcoding `https://xworktech.com` or `© 2026 ...` directly in page components (`page.tsx`) or data files (`homepage.json`) is prohibited.
2. **Root-Relative Internal Links**:
   - Internal routes must always be written as `href="/products/xworkmate"`, `href="/prices"`, `href="/about"`, never full domain URLs, to prevent cross-origin or certificate issues when switching environments (Local / Preview / Prod).
3. **Dead-Link Governance Rules**:
   - The pricing page route is `/prices` (`/pricing` is prohibited).
   - The registration route is `/register` (`/signup` is prohibited).
   - Documentation points uniformly to `/docs` or specific GitHub READMEs; generating non-existent internal dead links is prohibited.

---

## 5. Public Product Source Code and Release Artifact Mapping Matrix

| Product Slug | Product Name | Positioning | Public GitHub Repositories | Latest Release Download Entry |
| :--- | :--- | :--- | :--- | :--- |
| `xworkmate` | XWorkMate | Unified AI workbench and multi-agent collaboration | `ai-workspace-lab/xworkmate-app`<br/>`ai-workspace-lab/xworkmate-bridge`<br/>`ai-workspace-lab/xworkspace-core-skills`<br/>`ai-workspace-lab/openclaw-multi-session-plugins` | `xworkmate-app` Release (macOS/Win/Linux)<br/>`xworkmate-bridge` Release |
| `xconnect` | XConnect | Zero-trust connector for AI workspaces | `ai-workspace-xstream/xconnect-app`<br/>`ai-workspace-xstream/xconnect-one`<br/>`ai-workspace-xstream/xconnect-gateway`<br/>`ai-workspace-xstream/xconnect-edge-agent` | `xconnect-app` Release<br/>`xconnect-one` Release |
| `ai-workspace` | AI Workspace | Unified enterprise agent runtime platform | `ai-workspace-services/portal`<br/>`ai-workspace-services/accounts`<br/>`ai-workspace-services/gateway` | Latest `portal` release artifact |
| `open-platform`| Open Platform | Open-source, cloud-neutral infrastructure foundation | `ai-workspace-services/portal`<br/>`ai-workspace-infra/platform-ops-toolkit`<br/>`ai-workspace-infra/iac_modules` | `platform-ops-toolkit` Release |
| `global-mesh`  | Global Mesh | Global non-business out-of-band zero-trust management network | `ai-workspace-infra/global-mesh` | GitHub Releases |
