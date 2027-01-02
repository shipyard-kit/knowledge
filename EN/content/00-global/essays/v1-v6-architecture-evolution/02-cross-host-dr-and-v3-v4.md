---
title: "V1→V6 Deployment Architecture Evolution (2/7) · Cross-Host DR & V3/V4 Evolution"
description: Cross-host disaster-recovery drills under growing traffic, defusing the Vector traffic-block incident, brand-domain cutover, and dual-path OTel observability.
entity: open-platform
doc_type: blog
lang: en
slug: v1-v6-02-cross-host-dr-and-v3-v4
status: published
date: 2026-11-03
category: cloud-infrastructure
tags:
- multi-cloud
- operations
- opentelemetry
- observability
cover: /content/00-global/assets/cover-column.webp
---
# V1→V6 Deployment Architecture Evolution (2/7) · Cross-Host DR & V3/V4 Evolution

> **Author**: Haitao Pan / Platform Architecture & DevSecOps Practice Group  
> **Column**: WeChat Series *Racing From V1 to V6* (Part 2 of 7)  
> **Key Metrics**: Verified cross-host restore drills, Vector P0 traffic-block resolution, smooth dual-brand domain cutover

---

![Six-Generation Roadmap (Note 02 Focus: V3 & V4)](assets/v1-v6-roadmap-note-02.svg)

---

### 1. V3 Cross-Host Cold-Backup Drill: Never Trust an Untested Backup

Building on V2 containerization, **PROD V3 (2026-10-20)** asked one blunt question: **if your backup has never been decrypted and booted on a clean blank host, why do you call it a backup?**

Many enterprise DR plans turn into theater because teams "back up on schedule, restore never."
When the primary host dies, ops discovers corrupted snapshots, missing decryption keys, absent env vars, or unaligned PostgreSQL sequences.

```mermaid
flowchart LR
    backupFile["Local Encrypted Snapshot (0700/0600)"] -->|Decrypt & verify SHA-256| inspect["Inspect Format Check"]
    inspect -->|Boot isolated sandbox| testDb[("Temp Sandbox DB")]
    testDb -->|Schema / sequence / row check| verify["Verify 100% Alignment"]
    verify -->|Emit sanitized receipt| ready["Confirm Backup Valid"]
```

#### Live Restore Drill & Runbook Standardization
1. **Live simulation**: Simulated instant destruction of the source host and rebuilt all data and config from scratch on a blank server using only the restricted encrypted snapshot plus declarative YAML;
2. **Standardized runbook**: Published the *New Generation Recovery Runbook*, locking env-var mapping and sequence alignment into repeatable steps instead of tribal memory.

---

### 2. Incident Log: Defusing the Vector P0 Traffic Block

During V3, a bizarre production fault struck:
- **Symptom**: Every edge Agent health probe returned HTTP 200, yet usage dashboards and billing records on the central console froze completely;
- **Root cause**: A gateway update allowlisted only `GET /healthz`, while edge Vector aggregators pushed metering payloads via `POST`—causing Caddy to silently drop them as invalid routes;
- **Resolution**: Refined Caddy forwarding matchers and consolidated scattered internal component credentials under a single **Canonical Service Token** standard.

```
[Edge Vector Aggregator] ──(POST /v1/ingest)──► [ Caddy Edge Gateway ]
                                                        │
                      Old bug: GET /healthz only ───────┴──► 403 / 404 (Silent drop!)
                      V3 fix: Canonical Token ───────────► Normal ingest & billing
```

---

### 3. V4 Goes Commercial: Brand Traffic & Dual-Path OTel

On October 21, 2026, the platform upgraded to **PROD V4** to accept global commercial traffic:

```mermaid
flowchart LR
    client["Real User Clients"] -->|Path 1: Client metrics| otelCollector["OTel Collector"]
    edge["Global Edge Nodes (JP / US)"] -->|Path 2: Edge gateway stream| otelCollector
    otelCollector --> vector["Vector Pipeline"]
    vector --> billing["Billing Service (Ledger DB)"]
    vector --> victoriaMetrics["VictoriaMetrics TSDB"]
    victoriaMetrics --> grafana["Grafana Dashboards"]
```

#### 1. Smooth Dual-Domain Brand Cutover
- Brought canonical brand domain (`xworktech.com`) and console platform domain (`*.svc.plus`) online cleanly;
- Configured DNS-only routing via the Cloudflare API while preserving Google Workspace MX and SPF records, establishing a standard handoff-receipt convention for DNS changes.

#### 2. Dual-Path OpenTelemetry Architecture
- To handle frequent cross-border network jitter across Tokyo (JP) and US West edge nodes, we deployed **dual-path OpenTelemetry tracing covering both client end-to-end flows and edge gateways**;
- Built a P0 regression suite (`test_web_saas_brand_route.py`, `test_snapshot_credential_repair.py`) automating domain-route checks, password logins, and token rotations in CI.

---

### Navigation & Discussion
- **Previous**: [Note 01: Selection Philosophy & V1–V2 Origins](01-selection-philosophy-and-v1-v2.md)
- **Next**: [Note 03: Extreme Cost Reduction & V5 All-In](03-extreme-cost-reduction-v5.md)
- **Series Index**: [Back to README.md](./README.md)
