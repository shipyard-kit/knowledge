---
title: "AI-SaaS Observability S1 · 04: Diagnosing Silent OOMs and Zero-Downtime Self-Healing on a 2C4G K3s Host"
description: "Postmortem of four invisible resource drains that surfaced 72 hours after launch on a 2C4G Debian 13 production K3s node (prod-k3s-v6)—using Guance DQL derivatives, OOMKilled event correlation, and Go runtime profiling to cut K3s RSS from 955 MiB to 601 MiB (-54% goroutines) with 13-second zero-downtime self-healing."
date: 2026-11-23
author: Haitao Pan
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-04-2c4g-k3s-oom-healing.webp
entity: open-platform
doc_type: blog
lang: en
status: published
categories:
  - Workshop
tags:
  - Workshop
  - AI-SaaS Observability S1
  - K3s
  - OOM
  - Flux CD
  - Self-Healing
---

## Introduction: The Indie Developer's 2C4G Compute Ledger

For indie developers and early-stage AI-SaaS builders, strict cost discipline is non-negotiable. Most production footprints begin on a single 2 vCPU, 4 GiB RAM (3.8 GiB usable on AMD EPYC) VPS running K3s, PostgreSQL, Vault, Traefik, Flux CD, and core SaaS workloads side by side.

A green CI pipeline and an `HTTP 200 OK` health probe only verify that a release booted—not that it remains healthy over time. Seventy-two hours later, reality tends to hit:

- Available host memory quietly drops ~150 MiB per day with no traffic spike;
- A background controller gets silently `OOMKilled` overnight with zero active users;
- CPU and disk I/O exhibit sharp periodic spikes every 60 seconds.

This workshop documents a production optimization pass on `prod-k3s-v6` (2C4G Debian 13): how we uncovered four invisible resource drains, traced them to exact code and config lines, and locked in zero-downtime self-healing via GitOps.

## 1. Four Invisible Resource Drains Under a 3.8 GiB Ceiling

```text
+-----------------------------------------------------------------------------------+
|                   2C4G VPS Memory Contention (3.8 GiB Physical Cap)               |
+-----------------------------------------------------------------------------------+
| [K3s Control Plane 968MB] -> [PostgreSQL 550MB] -> [Vault 152MB] -> [containerd 191MB]
|                                                                                   |
|  Issue 1: Go heap delays GC until GOMEMLIMIT (9,951 goroutines accumulated)       |
|  Issue 2: cert-controller idles at 45MB, spikes to 65MB > 64MB limit (17 OOMs)    |
|  Issue 3: 6 Flux GitRepos polling every 1m -> periodic dual-core CPU/IO spikes    |
|  Issue 4: Idle notification-controller holds 33MB RSS with zero receivers         |
+-----------------------------------------------------------------------------------+
|  Impact: MemAvailable drops toward 1.0 GiB cliff, swap thrashes, host risks hang  |
+-----------------------------------------------------------------------------------+
```

1. **Gradual Go Runtime Heap Bloat**: K3s bundles control-plane components in one binary. With `GOMEMLIMIT=1200MiB, GOGC=75`, Go rarely returned physical pages below 1.2 GiB, letting RSS climb to **968 MiB** with **9,951 goroutines**—nearly a quarter of host RAM.
2. **Micro-Burst Boundary OOM**: `external-secrets-cert-controller` idled at 45 MiB under a `64Mi` memory limit. Every certificate rotation spiked to 65 MiB, triggering **17 silent `OOMKilled` crashes**.
3. **High-Frequency GitOps Churn**: six `GitRepository` resources polled every `1m` with unbounded controller concurrency, causing minute-by-minute CPU sawtooths and memory bursts.
4. **Idle Resident Overhead**: an unused `notification-controller` sat in the background consuming **33 MiB** RSS continuously.

## 2. Discovery: Breaking Through the "Healthy on Launch" Illusion

```mermaid
flowchart TD
    subgraph Discovery["Discovery: Continuous Observability in Guance"]
        D1["DQL 1st Derivative: K3s memory slope positive for 24h+, MemAvailable nearing 1.0GB"]
        D2["Co-Axis Event Overlay: Captured 17 discrete OOMKilled markers for cert-controller"]
        D3["cAdvisor Periodic Metrics: Caught 60-second CPU sawtooth and disk I/O pulses"]
        D4["CMDB Topology Audit: Identified notification-controller with zero downstream sinks"]
    end
```

1. **First-Derivative Leak Detection**: querying `M::k8s_pod:(derivative(memory_working_set_bytes, 1h)) { pod_name = "k3s-server" }` revealed a sustained positive slope for 72 hours even during off-peak hours.
2. **Overlaying Events on Metrics**: enabling **Correlated Events** on the container dashboard exposed 17 red `Reason: OOMKilled, ExitCode: 137` markers that standard metric intervals had smoothed over.
3. **Periodic Pulse Identification**: clean 60-second CPU crests pointed straight at Flux polling intervals.

## 3. Root-Cause Isolation: Cross-Signal Drill-Down

```mermaid
flowchart LR
    subgraph Pinpoint["Root Cause: Evidence Chain & Code-Level Audit"]
        P1["Metric-to-Log Drilldown: Crash aligns with cert rotation at 65.2MB > 64MB cap"]
        P2["Go Runtime Profiling: alloc=666MB, inuse=732MB -> GOMEMLIMIT=1200M too high"]
        P3["GitOps Manifest Audit: 6 repos at 1m poll + missing --concurrent throttling"]
    end
```

1. **17 Silent Crashes (64 MiB Cliff)**: clicking event markers opened synchronized logs showing kernel `dmesg` kills coinciding with X.509 key-pair generation at **65.2 MiB** working set.
2. **K3s Heap Bloat**: Go runtime metrics (`go_memstats_alloc_bytes = 666 MB`, `go_memstats_heap_inuse_bytes = 732 MB`) paired with `/etc/systemd/system/k3s.service.env` confirmed `GOMEMLIMIT=1200MiB` discouraged aggressive `MADV_FREE` page reclamation.
3. **CPU Sawtooth**: inspecting Flux manifests confirmed `interval: 1m` on all 6 repos and missing `--concurrent` flags on `kustomize-controller` and `helm-controller`.

## 4. Remediation: Zero-Downtime Self-Healing & GitOps Lock-In

```mermaid
flowchart TD
    subgraph Resolve["Remediation: Automation & Self-Healing Loop"]
        R1["AI-Assisted Tuning: 128Mi limit, 5m polling, --concurrent=2 throttling"]
        R2["safe-k3s-mem-restart.sh: KillMode=process ensures zero workload disruption"]
        R3["GitOps PR Lock-In: PR #941 & PR #1034 eliminate configuration drift"]
    end
```

### 1. Lifting the 64 MiB Cap and Trimming Flux CD

- **Memory Limit**: raised `external-secrets-cert-controller` from `64Mi` to `128Mi` (~50% headroom above the 65 MiB peak), dropping restarts to **zero**.
- **Concurrency & Polling**: added `--concurrent=2` to `kustomize-controller` and `helm-controller`, and relaxed all 6 `GitRepository` intervals from `1m` to `5m`, cutting sync churn and tar unpacking overhead by **80%**.
- **Removing Unused Controllers**: scaled `notification-controller` to 0 replicas and removed `--events-addr`, reclaiming **33 MiB** resident RAM immediately.

### 2. Zero-Downtime K3s Control-Plane Self-Healing (`safe-k3s-mem-restart.sh`)

To reclaim bloated single-node control-plane memory safely, we deployed `/usr/local/bin/safe-k3s-mem-restart.sh`:

- **Key Mechanism**: verifying `KillMode=process` in the systemd unit ensures restarting `k3s server` leaves `containerd-shim` and all running application Pods completely untouched—**zero traffic interruption**.
- **Execution Loop**: snapshot SQLite/etcd → restart K3s control plane → poll `/readyz` (API server recovers within **13 seconds**) → enforce `GOMEMLIMIT=768MiB` and `GOGC=50`.

### 3. Production Before-and-After Benchmark (`prod-k3s-v6`)

| Dimension | Baseline | Optimized | Measured Gain |
| :--- | :--- | :--- | :--- |
| **K3s Server RSS** | **955 MiB** (976,208 kB) | **601 MiB** (~800 MiB steady) | **354 MiB physical RAM reclaimed** |
| **K3s Goroutines** | **9,951** | **4,564** | **-54% concurrent goroutines** |
| **Host MemAvailable** | 1.0 GiB (Free: 383 MiB) | **1.25 GiB** (Free: 540 MiB) | **+25% usable safety headroom** |
| **CertController Stability** | 17 cumulative OOM crashes | **0 restarts** (128Mi limit) | **Boundary OOMKilled eliminated** |
| **Flux CD Resident RAM** | ~160 MiB | **~125 MiB** (notification off) | **-33 MiB, CPU spikes eliminated** |
| **Workload Health** | Drift & burst risk | **11 Kustomizations / 8 Helm 100% Ready** | **Zero-downtime recovery** |

## 5. Alerting & Self-Healing Rules for 2C4G Nodes

```mermaid
flowchart LR
    A["1. Alert Design"] -->|Slope + Discrete OOMs| B["2. Co-Axis Monitoring"]
    B -->|Metrics + Events| C["3. Tiered Self-Healing"]
    C -->|KillMode=process Zero Downtime| A
```

### 1. Retire Static 80% Memory Alerts

On a 4 GiB Linux host, PageCache naturally keeps usage around 70%–80%. Static `Memory > 80%` alerts cause fatigue, while `90%` triggers too late. Use three sharper rules instead:

1. **Slope Prediction**: use DQL `predict_linear` to warn when a container will exhaust its limit within 2 hours;
2. **Discrete OOM Capture**: alert on every single `k8s_event` with `Reason == "OOMKilled"`;
3. **True Schedulable Headroom**: alert on `MemAvailable / MemTotal < 0.12`, ignoring reclaimable PageCache.

### 2. Three-Tier Automated Recovery

- **Level 1 (Runtime Defense)**: `GOMEMLIMIT=768MiB` + `GOGC=50` for proactive Go GC;
- **Level 2 (Smooth Control-Plane Recovery)**: webhook-triggered `safe-k3s-mem-restart.sh` recovering in 13s without dropping application Pods;
- **Level 3 (GitOps Baseline)**: commit every tuning parameter via PR so production never drifts from Git.

## Summary & Engineering References

Shifting focus from single-release checks to lifecycle observability lets a modest 2C4G host run with deterministic production resilience.

- **GitOps repo**: PR #941 (External Secrets 128Mi limit, Flux `--concurrent=2`, 5m polling)
- **Playbooks repo**: PR #1034 (`safe-k3s-mem-restart.sh`, `GOMEMLIMIT=768MiB` template, lightweight SQLite profile)
- **Knowledge baseline**: `PROD-K3S-V6` memory optimization specification
