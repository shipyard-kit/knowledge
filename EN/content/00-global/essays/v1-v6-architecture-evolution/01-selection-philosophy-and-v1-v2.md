---
title: "V1→V6 Deployment Architecture Evolution (1/7) · Selection Philosophy & V1/V2 Origins"
description: First principle of pragmatic engineering, extreme 2C4G budget constraints, and evolving from the V1 Docker monolith to V2 supervised containers.
entity: open-platform
doc_type: blog
lang: en
slug: v1-v6-01-selection-philosophy-and-v1-v2
status: published
date: 2026-11-03
category: cloud-infrastructure
tags:
- architecture
- docker
- devsecops
- philosophy
cover: /content/00-global/assets/cover-column.webp
---
# V1→V6 Deployment Architecture Evolution (1/7) · Selection Philosophy & V1/V2 Origins

> **Author**: Haitao Pan / Platform Architecture & DevSecOps Practice Group  
> **Column**: WeChat Series *Racing From V1 to V6* (Part 1 of 7)  
> **Key Metrics**: Linode 2C4G ($24/mo), pragmatic engineering mindset, V1 bare VPS to V2 containerization

![Cover Image](assets/cloud_native_2c4g_cover.jpg)

---

### 1. First Principle of Pragmatic Engineering: 2C4G Is the Best "Occam's Razor"

![Pragmatic Engineering Selection Philosophy](assets/pragmatic-engineering-philosophy-card.svg)

During rapid AI product growth, engineers fall easily into **Hype-Driven Development**:
- Introducing a heavy Istio service mesh for just a handful of core services;
- Cramming a self-hosted observability suite consuming 3 GB of RAM onto a single host for a few hundred edge Agents;
- Diagrams look impressive—until a 2 AM outage leaves you unable to tell which Envoy layer dropped the request.

**Pragmatic practitioners choose the opposite path:**
We keep a sharp eye on frontier technology, study it thoroughly, and understand how it works—**yet never blindly follow the herd**. We deliberately cap hardware at a single 2C4G VM (2 vCPU / 4 GB RAM).

Why 2C4G?
Because tighter resources make the cost of over-engineering brutally visible. **On a 2C4G box, every megabyte of RAM and every extra network hop must directly buy business determinism.**
Do not multiply entities beyond necessity! That Occam's razor forced our highest-ROI trade-offs across all six generations.

---

### 2. The Wild V1 Era (2024–2025): The Heavy Price of Hand-Crafted Ops

![Six-Generation Roadmap (Note 01 Focus: V1 & V2)](assets/v1-v6-roadmap-note-01.svg)

Every serious system starts messy. In V1, the control plane lived on a single bare VPS:
- **Topology**: Node.js, Python backend, PostgreSQL, and native Nginx all crammed onto one host OS;
- **Ops habits**: Manual SSH logins, `curl | bash` installs, API keys and database DSNs sitting plaintext inside `.env`;
- **Core pain points**:
  1. **Severe configuration drift**: edits made directly under `/etc/` with zero Git history;
  2. **Hardcoded-secret disasters**: keys scattered everywhere—leaks meant manual scavenger hunts to rotate;
  3. **Single-point fragility**: a failed OS disk or OOM meant two full days of manual rebuilding because nothing was reproducible in code.

> 💡 **Hard Lesson From V1**:
> Infrastructure without code and declarative management is fundamentally a disposable toy. One unexpected outage charges you full price for an "unreproducible environment."

---

### 3. V2 Container Awakening: First DevSecOps Baseline & 7-Failure Self-Healing

To escape V1's fragility, **PROD V2 (2026-10-19)** established our first DevSecOps baseline: **decoupled container lifecycles and immutable delivery**.

```
┌────────────────────────────────────────────────────────┐
│           Linode 2C4G VPS · PROD V2 Control Plane      │
│                                                        │
│   Public HTTPS ──► [ Caddy Edge Proxy (Auto TLS) ]     │
│                         │                              │
│       ┌─────────────────┼──────────────────┐           │
│       ▼                 ▼                  ▼           │
│  [ Console UI ]   [ Accounts Auth ]   [ Billing Svc ]  │
│       └─────────────────┬──────────────────┘           │
│                         ▼                              │
│               [ PostgreSQL Database ]                  │
│                         ▲                              │
│          [ Periodic Cold Backup (capture.py) ]         │
└────────────────────────────────────────────────────────┘
```

#### 1. Architectural Breakthroughs
- **Docker Compose decoupling**: Split Next.js Console, Accounts auth, Billing, and PostgreSQL into lightweight containers behind Caddy with automatic Let's Encrypt TLS;
- **Immutable artifacts**: Floating tags like `latest` and `dev` banned in production—images strictly pin Git Commit SHAs;
- **Structured offline cold backups**: Automated scripts (`capture.py`, `capture_vault.py`) capture encrypted daily snapshots of core databases and configs.

#### 2. Classic Battle: Zero Data Loss Across 7 Cascading Failures
During a routine maintenance window, **7 cascading anomalies** struck at once—bad image digest, mount path drift, init-script permission failures—briefly knocking the control plane offline.
Because V2 rigidly enforced **storage/container separation, one-way data export, and full offline cold backups**, sanitized backups and recovery scripts restored the stack cleanly with zero disk destruction and zero data loss.

That battle produced our well-known postmortem *PROD V2 Zero-Data-Loss Upgrade Retrospective* and cemented a core truth: **a single host is not the original sin—missing backups and rollback mechanisms are.**

---

### Navigation & Discussion
- **Next**: [Note 02: Cross-Host DR & V3–V4 Exploration](02-cross-host-dr-and-v3-v4.md)
- **Series Index**: [Back to README.md](./README.md)
