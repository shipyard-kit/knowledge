---
title: "Indie Developer Observer Program (12/12): Quarterly Review and Exit Evaluation for Solo SaaS Observability"
description: "Over this quarter, AI drafted onboarding declarations, dashboard mappings, alert rules, and triage clues while the Guance Cloud free workspace hosted one UAT flow. At quarter end, the question isn't \"is it nice?\"—it's a three-way choice: stay free, upgrade to Commercial, or exit back to self-hosted."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/03-observability/assets/cover-column.webp
tags:
  - open-platform
  - observability
---

# Indie Developer Observer Program (12/12): Quarterly Review and Exit Evaluation for Solo SaaS Observability

## 1. Scenario: End of Quarter, Time to Reconcile

Over this quarter, AI drafted onboarding declarations, dashboard mappings, alert rules, and triage clues while the Guance Cloud free workspace hosted one UAT flow. At quarter end, the question isn't "is it nice?"—it's a three-way choice: stay free, upgrade to Commercial, or exit back to self-hosted.

## 2. Key Facts: Comparing the Three Paths

- Stay free: 0 CNY, no invoice, yet Agreement 10.4 states no perpetual guarantee and allows termination with 15 days' notice; ingestion halts when over quota.
- Upgrade to Commercial: pay-as-you-go, unlimited users. Costs must be recorded from an actual workspace; any estimate without a bill must state its assumptions (series count, scrape interval, retention).
- Exit: Telemetry arrival does not equal data portability. Free workspaces cannot be deleted and data rotates every 7 days; raw data lives only in self-hosted storage, and declarations remain in Git.

![exit-choice](diagrams/gif/exit-choice-wechat.gif)

![cost-scope](diagrams/gif/cost-scope-wechat.gif)

## 3. Minimal Practice: Quarterly Ledger + One Exit Drill

Four columns in the ledger: quota share, actual bill or assumption-backed estimate, triage payoff (how many incidents shortened via cross-signal correlation), and maintenance hours—all pulled from this quarter's logs. Run the exit drill via IaC: toggle off -> re-run Playbook to restore single sink -> remove RUM SDK -> revert monitor and synthetic declarations in Git and plan (free-workspace apply: [TBD: Test in authorized workspace]) -> rotate Write Token and Management Key -> verify Grafana dashboards and alerts.

![rollback-runbook](diagrams/gif/rollback-runbook-wechat.gif)

## 4. Results and Limitations

Quota share, estimates, triage payoff, maintenance hours, and exit drill duration: [TBD: Measured]. Subscription AI tool spend cannot be converted to per-call API pricing; this quarter's AI cost reflects actual bills only.

![portability](diagrams/gif/portability-wechat.gif)

## 5. Good Fit / Poor Fit

Good fit: Indie developers deciding stay-or-go using a full quarter of real data. Poor fit: Renewing on gut feel without logging usage or maintenance hours.

## Decision Table

| Capability | Characteristics | Cost | Objective Evidence | Best For |
| --- | --- | --- | --- | --- |
| Stay on Free Zone | POC scope | 0 CNY, no invoice | Plan comparison; Agreement 3.1/3.3/10.4 | Single UAT flow |
| Upgrade to Commercial | Unlimited users, PAYG | [TBD: Measured] | Plan comparison page | Production, teams |
| Exit to self-hosted | Full data ownership | Self-hosted ops [TBD: Measured] | Workspace non-deletable, 7-day rolling | Low payoff |
| Toggle + Git revert | One-click single-sink restore | 0 CNY | Playbook / GitOps workflow | Exit drill |
| Credential rotation | Immediate revocation on exit | 0 CNY | Split Vault grants | Full exit |

References: Guance Cloud *Plan Comparison*, *Free Edition Registration*, *Free Edition Subscription Agreement*.

Previous: [When Self-Hosted Monitoring Dies, Who Alerts Me?](../11-who-monitors-monitoring/wechat.md) | Next: [After Cloudflare + Cloud Run + Supabase, I Added the Guance Cloud Free Zone to My Solo SaaS](../01-free-zone-onboarding/wechat.md)
