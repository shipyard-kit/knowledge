---
title: "Indie Developer Observer Program (04/12): End-to-End Distributed Tracing for Cross-Cloud Login Requests"
description: "Reviewing a failed UAT login as a sample case: check Cloudflare Workers logs first, then Cloud Run logs and metrics, and finally Supabase logs. The three share no common request ID, forcing manual timestamp alignment; Supabase Free excludes Log Drain and Metrics endpoint, and API..."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/03-observability/assets/cover-column.webp
tags:
  - open-platform
  - multi-cloud
  - observability
---

# Indie Developer Observer Program (04/12): End-to-End Distributed Tracing for Cross-Cloud Login Requests

## 1. Scenario: Postmortem of a Failed Login

Reviewing a failed UAT login as a sample case: check Cloudflare Workers logs first, then Cloud Run logs and metrics, and finally Supabase logs. The three share no common request ID, forcing manual timestamp alignment; Supabase Free excludes Log Drain and Metrics endpoint, and API/database logs are kept for only 1 day—by the next day the evidence is already incomplete. Time to pinpoint: [TBD: Measured]. The root cause wasn't missing metrics; it was a single request crossing three clouds with no single thread tying it together.

![triage-path](diagrams/gif/triage-path-wechat.gif)

![stack-blindspots](diagrams/gif/stack-blindspots-wechat.gif)

## 2. Key Facts: Context Propagation Decides Trace Length

How far a trace stretches depends on whether each hop forwards W3C trace context: Browser -> Worker -> Cloud Run -> Database call. Drop it at any hop and the trace snaps there. Database internals are invisible on Supabase Free; the app side can only observe the duration of the DB call span. DataKit's OpenTelemetry collector accepts OTLP—officially recommending gRPC; HTTP accepts only `application/x-protobuf`.

![evidence-chain](diagrams/gif/evidence-chain-wechat.gif)

## 3. Minimal Practice: One Flow, One Field Contract

AI drafts the OTel SDK config, Collector exporter declaration, and PR description; Playbook deploys the new Collector exporter pointing to DataKit behind a toggle defaulting to off; the write token is injected at runtime by Vault. The field contract standardizes `env`, `service`, `route`, `revision`, `release_tag`, and `trace_id`—fields outside the contract are not collected. Whether Workers can forward trace context: [TBD: Measured].

![field-contract](diagrams/gif/field-contract-wechat.gif)

## 4. Results and Limitations

Whether one real login request links from the browser hop to Cloud Run spans and DB call spans: [TBD: Measured]. Only segments that actually correlate count as a "trace"; Workers and Supabase internals remain marked as blind spots prior to live verification. Traces count toward the free tier's 20,000/day quota, shared with Agent Monitoring.

## 5. Good Fit / Poor Fit

Good fit: Indie developers whose requests span multiple managed platforms and who debug by hopping across dashboards. Poor fit: Scenarios needing internal query execution plans of a managed database—Supabase Free does not expose that export.

## Decision Table

| Capability | Characteristics | Cost | Objective Evidence | Best For |
| --- | --- | --- | --- | --- |
| Native platform logs | No shared ID | 0 CNY | Supabase Free keeps logs 1 day | Single-layer checks |
| OTLP gRPC -> DataKit | Low overhead | Counts toward Trace quota | OpenTelemetry Collector docs | Backend tracing |
| W3C trace context | Cross-layer correlation | Integration effort [TBD: Measured] | Must propagate every hop | Multi-cloud requests |
| App-side DB span | Call latency only | 0 CNY | No Log Drain | Database blind-spot fallback |
| Field contract | Cross-signal lookup | 0 CNY | Unlisted fields dropped | All signals |

References: Guance Cloud *OpenTelemetry Collector*, *Plan Comparison*; Supabase pricing page.

Previous: [Same Production Incident: Coding Agent vs. Observability Agent for Indie Developers](../03-code-agent-vs-obsy-agent-teams/outline.md) | Next: [How Can AI-Generated Alerts Actually Deserve to Interrupt Me?](../05-actionable-alerts/wechat.md)
