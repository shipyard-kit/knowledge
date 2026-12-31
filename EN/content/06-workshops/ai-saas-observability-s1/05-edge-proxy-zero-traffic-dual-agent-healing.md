---
title: "AI-SaaS Observability S1 · 05: Distributed Edge Metering Outage and Dual-Agent Self-Healing"
description: "How a read-only Guance diagnostic agent investigated 6 distributed edge nodes with zero manual SSH to isolate a broken Vector :8686 listener behind a '0 B' billing outage, handing off HANDOFF.md to Antigravity for Playbook refactoring, 13 contract tests, and GitOps fleet convergence."
date: 2026-11-30
author: Haitao Pan
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-05-edge-dual-agent-healing.webp
entity: open-platform
doc_type: blog
lang: en
status: published
categories:
  - Workshop
tags:
  - Workshop
  - AI-SaaS Observability S1
  - Dual-Agent SRE
  - Vector
  - Ansible
  - Self-Healing
---

## 1. The Incident: Live Traffic Works, Billing Dashboard Shows 0 B

For a multi-region indie SaaS, real-time traffic metering is critical both for billing accuracy and anomaly circuit-breaking. During a morning check, the console's live traffic card had been frozen at **0 B** for hours:

![Incident: Live traffic card stuck at 0 B](/content/06-workshops/ai-saas-observability-s1/assets/w05-01-incident-zero-traffic.png)

Proxy forwarding and network latency were completely healthy—a classic **"service up, metering blind" ghost outage**. Traditionally, a solo operator would SSH into six geographically distributed nodes one by one. Instead, we ran a clean dual-agent handoff: read-only frontline triage paired with repository-driven remediation.

## 2. Frontline Triage: Read-Only Audit by `agent.guance.com`

Across all 6 production nodes, we ran **zero manual SSH commands**. We granted the **`agent.guance.com` Incident Specialist** a read-only `auditor` account with a dedicated key (`/run/id_ed25519`) to inspect the fleet autonomously.

![Frontline triage in the Guance Agent workbench](/content/06-workshops/ai-saas-observability-s1/assets/w05-02-guance-obs-agent-investigation.png)

Walking the `Xray (:10086) -> Exporter (:8080) -> Vector (:8686) -> Billing` pipeline, the agent produced a complete evidence chain within minutes:

![Evidence chain produced by the Guance Incident Specialist](/content/06-workshops/ai-saas-observability-s1/assets/w05-02b-guance-agent-core-findings.jpg)

1. **Why the fleet showed 0 B**: the live card computes deltas between consecutive snapshots; when ingestion stopped, deltas collapsed to zero. Counter-proof: the Tokyo node had transferred **14.57 GB** while still displaying 0 B;
2. **Root cause on `ph-edge.example.com`**: after restart, Vector reported systemd `active` but lacked config to bind port `8686`, causing **522 rejected Exporter requests** in 24 hours—classic false health (`active != reachable`);
3. **Secondary findings**: flagged a secondary Xray instance anomaly and counter resets triggered by bulk node restarts.

The agent then emitted a structured `HANDOFF.md` report for the engineering remediation agent.

## 3. Backline Remediation: Antigravity Contract Fixes & Fleet Convergence

Hot-patching production servers over SSH guarantees configuration drift. Taking over from `HANDOFF.md`, **Antigravity** fixed the root cause strictly inside Git:

![Antigravity code remediation and verification matrix](/content/06-workshops/ai-saas-observability-s1/assets/w05-03-antigravity-code-fix-and-audit.jpg)

- **Removed hardcoded overrides**: refactored Playbooks to dynamically merge multi-domain node configs instead of overwriting custom entries;
- **Adaptive probing**: added snapshot detection for Vector so existing `8686` listeners and credentials are preserved safely;
- **Unified OS-level convergence**: consolidated fragmented timers into a single atomic `pull_convergence.yml` supporting both **bare-metal** and **Kubernetes** hosts:
  1. `pull_gitops_declaration.yml`: bootstraps `/etc/ansible-pull/` and topology metadata;
  2. `pull_flux_controller_limits.yml`: skips cleanly on non-K8s hosts (eliminating `rc=2` failures) while enforcing limits on cluster nodes;
  3. `pull_observability_agent.yml`: reconciles Exporter and Vector configs without redundant sub-calls;
  4. Purged stale service remnants and systemd caches across the fleet;
- **Contract tests green**: passed all **13 unit contract tests** locally before pushing to GitOps `main`.

## 4. Automated Fleet Recovery

Once merged, scheduled convergence aligned every node automatically. Port `8686` came back online within seconds and Exporter errors dropped to zero:

![Recovered live traffic metering dashboard](/content/06-workshops/ai-saas-observability-s1/assets/w05-04-recovered-traffic-dashboard.jpg)

Refreshing the console showed live traffic ticking again (**19.75 MB** over the last hour, **21.23 MB** over 24 hours), restoring end-to-end metering without manual server edits.

## 5. Takeaway: Clear Dual-Agent Boundaries

- **Frontline sensing (`agent.guance.com`)**: read-only fleet-wide evidence gathering culminating in a standard `HANDOFF.md`;
- **Backline remediation (Antigravity)**: repository-only fixes backed by contract tests and GitOps convergence.

**Let data speak, let AI sense, let humans decide, and let Agents execute.**
