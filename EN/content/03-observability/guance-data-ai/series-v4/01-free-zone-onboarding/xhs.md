---
title: "My Low-Cost SaaS Is Assembled, Still Missing a Pair of Eyes 👀"
description: Cloudflare Pages/Workers for entrypoint, Cloud Run for backend, Supabase Free for data, and self-hosted Grafana for baseline metrics. Yet when a user says "login failed," I still can't see what happened in their browser.
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
  - finops
---

# My Low-Cost SaaS Is Assembled, Still Missing a Pair of Eyes 👀

![onboarding-pipeline](diagrams/gif/onboarding-pipeline-xhs.gif)

## P1 This Budget Stack Is Nice
Cloudflare Pages/Workers for entrypoint, Cloud Run for backend, Supabase Free for data, and self-hosted Grafana for baseline metrics. Yet when a user says "login failed," I still can't see what happened in their browser.

## P2 Check the Gate Before Grabbing Freebies 🐑
Guance Cloud Free Edition only registers in the "Free Zone (Beijing)", reviewed within 12 hours; 1 workspace per account, max 5 members, cannot be deleted. Commercial use needs written authorization (Agreement 4.7).

## P3 Quota Ledger 📒
✅ 10,000 timelines, max 10 hosts
✅ 20K Traces/day, 5,000 PVs/day
✅ 200K synthetic checks/day
✅ 10 monitors, threshold detection only
✅ 7-day rolling retention, stops reporting when over quota
Free, no invoice, but not guaranteed forever.

## P4 How to Wire It Up 🛠️
No console clicking: AI drafts onboarding checklist & declarations -> GitOps -> renderer generates HCL -> plan, human review. Playbook deploys DataKit and OTel Collector, RUM ships with frontend, synthetic checks as declarations. Three keys stored separately in Vault. Free workspace has no Open API, so apply is blocked [TBD: Test in authorized workspace].

## P5 Who It's For 🙋
Indie developers who already have baseline monitoring and want user experience + request correlation.

[TBD: Measured screenshot]: Put a redacted screenshot after connecting one UAT login path here; don't publish without a real screenshot.

Bottom line: The Free Zone is a near-zero-cost, easy-to-exit POC sandbox—not a production promise. Time to first data point and quota share [TBD: Measured].

Previous: AI, monitoring, bills: was this quarter worth it? | Next: Migrating dashboards—the hardest part is matching query semantics

#indiedev #observability #guancecloud #Cloudflare #SaaS
