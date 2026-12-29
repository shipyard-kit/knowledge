---
title: "Workshop 02: Building a Self-Hosted Open Platform Foundation on a 2C4G Cloud Host"
description: A hands-on workshop for indie developers and small teams—harden a single 2C4G Linux host, install lightweight k3s, configure automated TLS ingress, attach persistent PostgreSQL with backups, and hook up lightweight observability on a portable cloud-neutral foundation.
date: 2026-12-25
author: 潘海涛
cover: /content/06-workshops/assets/cover-workshop-02-open-platform-selfhost.webp
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - Workshop
  - k3s
  - Open Platform
  - Self-Host
---
## Lab Objectives and Resource Budget

Many developers assume running Kubernetes and a full platform engineering stack requires multi-node clusters starting at 16 GB RAM. This workshop shows how disciplined component trimming and declarative orchestration let you run a stable, memory-efficient, migration-ready Open Platform MVP foundation on **a single standard 2C4G cloud host**.

## Single-Node 2C4G k3s Foundation Roadmap

```mermaid
flowchart TB
  H1["1. Host Baseline Hardening<br/>SSH keys / minimal UFW ports / swap & kernel sysctl"] --> H2["2. Install Lightweight k3s<br/>Disable redundant built-ins, keep core scheduler & Ingress"]
  H2 --> H3["3. Certs & Domain Wiring<br/>Cloudflare DNS + cert-manager auto TLS"]
  H3 --> H4["4. Data & Secrets Ready<br/>Attach persistent volume + PostgreSQL & scheduled S3 backups"]
  H4 --> H5["5. Smoke Test & Resource Audit<br/>Verify memory headroom < 65% & self-healing on reboot"]
```

## Key Resource Budget and Acceptance Baseline

| Component Layer | Recommended RAM Reserve | Core Acceptance Metric |
| --- | --- | --- |
| **OS + k3s Control Plane** | ~700 MB | `kubectl get nodes` reports `Ready`; core pods recover automatically after reboot |
| **Ingress Gateway & TLS** | ~150 MB | HTTPS certificate issues automatically; HTTP 301-redirects to HTTPS |
| **PostgreSQL Data Layer** | ~512 MB | Connection cap enabled; logical backup archives to object storage and restores cleanly |
| **App Services + Light Collector** | ~1.2 GB | Keep at least 30% burst memory headroom to prevent cascading OOM kills |

## Further Reading (Architecture Docs & Next Lesson)

- [Open Platform Deployment and Runbook Guide](/docs/open-platform/ops-toolkit/02-delivery-and-orchestration/prod-selfhost-mainline-status/)
- [Open Platform Open-Source Solutions Collection v1.1](/docs/open-platform/solutions/solutions-collection-v1-1/)
- [Workshop 03: Hands-On Vault + GitOps + Closed-Loop Observability SRE](/blogs/06-workshops/workshop-03-vault-gitops-observability-sre/)
