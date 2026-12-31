---
title: "AI-SaaS Observability S1 · 12: Local Chaos Mesh + GitOps Self-Healing Drills on macOS with Mobile Approval Gates"
description: "Deploying Chaos Mesh 2.8.10 via helm + kubectl declarative CRDs on Apple Silicon macOS OrbStack Kubernetes (v1.36.5+orb1), enforcing four minimal-blast-radius guardrails to reproduce OOMKilled (exitCode=137) with 45s TTL auto-recovery, paired with DataKit Operator v1.10.x Beacon injection, raw Webhook triage, and dsh-mobile-plugin approval gates."
date: 2026-12-30
author: Haitao Pan
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-12-chaos-mesh-macos.webp
entity: open-platform
doc_type: blog
lang: en
status: published
categories:
  - Workshop
tags:
  - Workshop
  - AI-SaaS Observability S1
  - Chaos Mesh
  - GitOps
  - OrbStack
  - Self-Healing
---

## Introduction: Moving Chaos Drills to a Zero-Risk Local Lab

Injecting `StressChaos` directly into a live 2C4G production host running K3s, PostgreSQL, Vault, and user workloads risks turning a drill into a real outage. Instead, we run **AI-assisted Chaos Mesh `2.8.10` via `helm` + `kubectl` declarative CRDs on local macOS OrbStack** under strict blast-radius guardrails.

> **Version note**: Chaos Mesh deprecated and removed `chaosctl` starting in **`2.8.0`**. On Apple Silicon macOS with `2.8.10`, managing the base with **`helm`** and experiments with **`kubectl` (`explain` / `apply -k` / `describe` / `get`)** is cleaner and ideal for AI-assisted auditing.

## 1. Four Blast-Radius Guardrails & OrbStack Deployment

| Guardrail | Direct Injection on Prod 2C4G | Local Chaos Mesh `2.8.10` + CLI + GitOps |
| :--- | :--- | :--- |
| **1. Physical Isolation** | Cascading restarts hit real users | Isolated inside local macOS OrbStack; zero production blast radius |
| **2. Tight Targeting** | Broad selectors risk DB/ingress | `namespace: chaos-lab` + `mode: one` + exact `labelSelectors` |
| **3. Hard TTL** | Forgotten fault starves host | Mandatory `duration: "45s"` TTL auto-converging to `AllRecovered=True` |
| **4. Default Pause** | Ad-hoc `kubectl apply` untraceable | Base sets `experiment.chaos-mesh.org/pause: "true"`; prod dryrun locked |

On **OrbStack Kubernetes `v1.36.5+orb1`** (`arm64`), note that the container runtime is **`docker://29.8.2` rather than `containerd`**, requiring explicit `docker` and `/var/run/docker.sock` flags:

```bash
helm upgrade --install chaos-mesh chaos-mesh/chaos-mesh \
  --version 2.8.10 \
  -n chaos-mesh --create-namespace \
  --set chaosDaemon.runtime=docker \
  --set chaosDaemon.socketPath=/var/run/docker.sock \
  --set dashboard.create=false \
  --set bpfki.create=false \
  --wait --timeout 180s
```

> Deployed cleanly in `1m37s`. Add `--set controllerManager.replicaCount=1` on tight laptops. OrbStack omits Metrics Server by default (`kubectl top` unavailable), underscoring the value of DataKit / Guance telemetry.

## 2. GitOps Experiment Packs & Live `OOMKilled` Verification

Note a common CRD pitfall: **Chaos Mesh `StressChaos` (`v1alpha1`) has no `spec.suspend` field**—pausing requires the annotation `experiment.chaos-mesh.org/pause: "true"` (`spec.suspend` belongs to Flux).

- `base/`: isolated `chaos-lab` namespace, `mock-cert-controller` (`64Mi` limit), and two `45s` TTL `StressChaos` specs (`cert-controller-oom-spike`, `flux-cpu-jitter`), all paused by default;
- `overlays/macos-lab/`: unpauses only `cert-controller-oom-spike`;
- `overlays/prod-dryrun/`: enforces `pause: "true"` (verified via `kubectl apply --dry-run=server -k`).

### Live Verification (`2026-12-27`)

- Applying `overlays/macos-lab` reported `Selected=True` and `AllInjected=True`;
- Under an `80MiB` memory spike against `limits.memory: 64Mi`, the kernel triggered a real **`OOMKilled` (`exitCode=137`, `restarts=1`) within ~10s**;
- At the `45s` TTL, Chaos Mesh converged to `desiredPhase=Stop`, `AllInjected=False`, **`AllRecovered=True`**, returning the Pod cleanly to `1/1 Running`.

Two business-mapped scenarios are also bundled (paused by default, `dry-run=server` verified): `NetworkChaos/edge-proxy-latency-jitter` (`250ms` latency + `80ms` jitter) and `StressChaos/ai-workspace-burst-stress` (`CPU 75% + 64MiB` burst, `[pending live capture]`).

## 3. Integrating Guance's Nov–Dec Upgrades

1. **DataKit Operator v1.10.x Beacon auto-injection**: auto-instruments Java / Node.js / Python apps via OTLP in **`Beacon -> OpenTelemetry -> DDTrace`** priority order (collector overhead `[pending live capture]`).
2. **Co-axis Metrics + Events + Logs**: aligning memory slope, `OOMKilled` events, and service drop logs on one timeline (`[pending live capture]`).
3. **Raw Webhook payload triage**: passes raw alert payloads straight into Obsy Agent Teams without brittle text templating.

## 4. Mobile Human Approval Brakes for Multi-Bot Ops

- **Read-only & isolated worktrees**: triage runs through `@ai-workspace-lab/dsh-connector-owl`'s 15-tool read-only allowlist (Vault KV v2 secrets, no `OWL_TEMP_CODE` stored) and opens PRs only from isolated branches;
- **Mobile approval gate**: `dsh-mobile-plugin` exposes only `/api/mobile/v1/*` (no shell or arbitrary file writes; `readonly` / `approve` / `full` tiers), silencing P2 noise and routing only P0/P1 evidence chains to mobile so operators can approve safe quota PRs (`64Mi -> 128Mi`) or block stale rollback patches on the spot.
