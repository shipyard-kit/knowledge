---
title: "R1 | Platform-Switch Drill: Can One OTel Stream Feed Both Self-Hosted and Guance Cloud?"
description: "Status: Backup outline (no extra episode count; can replace #08) | Template: Hands-on walkthrough | XHS title: Need to rewrite code to switch platforms? Run a dual-target drill first"
entity: open-platform
doc_type: blog
lang: en
status: published
---

# R1 | Platform-Switch Drill: Can One OTel Stream Feed Both Self-Hosted and Guance Cloud?

> Status: Backup outline (no extra episode count; can replace #08) | Template: Hands-on walkthrough | XHS title: Need to rewrite code to switch platforms? Run a dual-target drill first

![portability](diagrams/gif/portability-wechat.gif)

## 1. Scenario
Worried about vendor lock-in: if you switch observability platforms tomorrow, do you have to rewrite app code?

## 2. Key Facts
- An OTel Collector can configure multiple exporters for a single stream; app SDKs stay backend-agnostic
- DataKit `opentelemetry` recommends gRPC; HTTP only accepts `application/x-protobuf` at `/otel/v1/traces`
- Telemetry arrival does not equal data portability: Guance Cloud Free Edition rolls every 7 days, so self-hosted VictoriaTraces / VictoriaMetrics remain the source of truth for raw data

## 3. Minimal Practice (AI-Assisted IaC / GitOps / Playbook)
- AI drafts the Collector dual-exporter config, human reviews PR; Playbook rolls it out with the toggle defaulting to off
- Write token injected at runtime by Vault—never committed to Git or CI logs
- Disable the Guance Cloud exporter and verify the self-hosted side remains intact as the exit drill

## 4. Results and Limitations
- Span count delta across both ends and impact of turning one off: [TBD: Measured]
- Drill performed in UAT only, never touching production

## 5. Good Fit / Poor Fit
Good fit: Teams already on OTel wanting to preserve exit rights. Poor fit: Apps wired directly to proprietary vendor SDKs that cannot refactor soon.

## Decision Table (Draft)
| Capability | Characteristics | Cost | Objective Evidence | Best For |
| --- | --- | --- | --- | --- |
| Collector multi-exporter | Backend switch transparent to apps | Self-hosted resources [TBD: Measured] | OTel Collector config model | Platform evaluation |
| DataKit OTLP ingest | gRPC recommended | Counts toward 20,000 Traces/day | OpenTelemetry Collector docs | Guance Cloud side |
| Self-hosted raw store | Exportable | Self-hosted ops effort [TBD: Measured] | Free tier 7-day rolling | Long-term retention |

## Evidence Required Before Final Draft
- Redacted UAT dual-target reconciliation screenshot; before/after comparison when disabling the exporter
