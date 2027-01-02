---
title: "Indie Developer Observer Program (01/12): Connecting a Cloudflare + Cloud Run + Supabase Stack to Guance Cloud Free Zone"
description: Before jumping on the Beijing Free Zone perk, do the math first. My solo SaaS runs on Cloudflare Pages / Workers, Cloud Run, and Supabase Free, with baseline metrics handled by self-hosted Grafana / VictoriaMetrics (observability-k3s-v5.svc.plus)...
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/03-observability/assets/cover-column.webp
tags:
  - open-platform
  - cloudflare
  - postgresql
  - observability
---

# Indie Developer Observer Program (01/12): Connecting a Cloudflare + Cloud Run + Supabase Stack to Guance Cloud Free Zone

## 1. Scenario: Cheap Stack, Not Enough Visibility

Before jumping on the Beijing Free Zone perk, do the math first. My solo SaaS runs on Cloudflare Pages / Workers, Cloud Run, and Supabase Free, with baseline metrics handled by self-hosted Grafana / VictoriaMetrics (observability-k3s-v5.svc.plus). Each layer has its own free-tier limits: Workers Free allows 100,000 requests/day; Cloud Run request-based billing includes the first 2 million requests/month free; Supabase Free pauses after 1 week of inactivity, excludes Log Drain, and retains logs for 1 day. What's missing is the user perspective and cross-layer correlation.

## 2. Key Facts: Free Zone Eligibility, Quotas, and Cost

- Eligibility: You can only register in the "Free Zone (Beijing)", with review within 12 hours; each account can create 1 workspace, up to 5 members, and the workspace cannot be deleted. Agreement 4.7: commercial use is prohibited without written authorization.
- Quotas: 10,000 timelines, up to 10 hosts; 20,000 Traces/day; 5,000 PVs/day; 200,000 synthetic checks/day; 10 monitors with threshold detection only; 7-day rolling retention; ingestion stops once over quota.
- Cost: Free Edition requires no payment and issues no invoice; Guance Cloud may terminate the service with 15 days' notice—it is not a production SLA commitment.

![quota-map](diagrams/gif/quota-map-wechat.gif)

## 3. Minimal Practice: AI Drafts, Human Reviews PR and Plan

Initial account registration and approval are manual prerequisites. After that, AI drafts the onboarding checklist, declarations, configs, and PR description: GitOps stores only non-sensitive parameters and monitoring intent; the `iac_modules` renderer generates explicit HCL, and a human reviews `terraform plan`; Playbook deploys DataKit and OTel Collector configs; the RUM SDK ships with the frontend release; synthetic checks are written as declarations. Management API Keys, Query Keys, and Write Tokens are injected separately at runtime via Vault and never enter repos or CI logs.

Note: The Free Edition does not support Open API reads/writes for workspace data. A public Terraform Provider does not mean a free workspace has a control-plane API—remote resource apply is blocked: [TBD: Test in authorized workspace].

![onboarding-pipeline](diagrams/gif/onboarding-pipeline-wechat.gif)

![signal-scope](diagrams/gif/signal-scope-wechat.gif)

## 4. Results and Limitations

Time to first data point, 7-day quota share, and onboarding effort: [TBD: Measured]. Supabase internals and the Cloudflare edge remain marked as blind spots until correlated; costs are logged from the actual workspace with no estimates before real bills arrive.

![credential-split](diagrams/gif/credential-split-wechat.gif)

## 5. Good Fit / Poor Fit

Good fit: Indie developers who already have baseline monitoring and want to add user experience and request correlation with a single UAT flow as a POC. Poor fit: Full commercial production onboarding without written authorization.

## Decision Table

| Capability | Characteristics | Cost | Objective Evidence | Best For |
| --- | --- | --- | --- | --- |
| Free Zone | 7-day rolling, stops ingestion when over quota | 0 CNY, no invoice | Plan comparison page; Agreement 3.1/3.3 | UAT POC |
| DataKit + OTel | Deployed via Playbook | Counts toward Trace quota | OpenTelemetry Collector docs | Backend tracing |
| RUM | Frontend perspective | Counts toward PV quota | Plan comparison page | User experience |
| Synthetic Checks | External probing | Counts toward 200K/day | Plan comparison page | Availability |
| Terraform apply | Requires Open API | [TBD: Test in authorized workspace] | Free Edition does not support Open API | Authorized or paid workspace |

References: Guance Cloud *Plan Comparison*, *Free Edition Registration*, *Free Edition Subscription Agreement*; Cloudflare, Cloud Run, and Supabase pricing pages.

Previous: [After Running a Solo SaaS with AI for a Quarter, Will I Keep Using Observability SaaS?](../12-season-review-exit/wechat.md) | Next: [AI-Assisted Grafana Dashboard Migration: From JSON to Guance Cloud Config with Rollback](../02-dashboard-semantic-reconcile/wechat.md)
