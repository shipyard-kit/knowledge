---
title: "V1→V6 Deployment Architecture Evolution (6/7) · Cold-Start 72 Hours: 9 Troubleshooting Battles"
description: 72-hour cold-start push, the DevSecOps 8-step postmortem method, and full breakdowns of 9 real production troubleshooting battles.
entity: open-platform
doc_type: blog
lang: en
slug: v1-v6-06-72h-nine-battles-postmortem
status: published
date: 2026-11-03
category: cloud-infrastructure
tags:
- postmortem
- troubleshooting
- devsecops
- k3s
- rca
cover: /content/00-global/assets/cover-column.webp
---
# V1→V6 Deployment Architecture Evolution (6/7) · Cold-Start 72 Hours: 9 Troubleshooting Battles

> **Author**: Haitao Pan / Platform Architecture & DevSecOps Practice Group  
> **Column**: WeChat Series *Racing From V1 to V6* (Part 6 of 7)  
> **Key Metrics**: 72-hour cold-start blitz, DevSecOps 8-step postmortem format, full analysis of 9 production battles

---

![72-Hour Troubleshooting Battles Overview Card](assets/nine-battles-postmortem-card.svg)

### Foreword: No Silver Bullets—Only Live Trenches

In polished whitepapers, cloud native always looks effortless: declare YAML, push to Git, Flux reconciles, Pods turn green, traffic shifts smoothly.

As **pragmatic practitioners**, we know better: **industrial production launches are never fairy tales.**

Across 72 hours from 2026-11-01 to 2026-11-03 landing V6 on a fresh Linode 2C4G Debian 13 host, we fought 9 genuinely dangerous battles—GHCR 403s, `OOMKilled` crashes, dangling LoadBalancers, non-root 500s, and cross-generation leaks—any of which threatened 370 users and 921,430 ledger records.

We refused "restart and pray" or `chmod 777` shortcuts. Every battle below follows the **DevSecOps 8-step postmortem format** (Symptom → Evidence → Root Cause → Minimal Fix → Artifact/PR → Reconcile → Live Verification → Lesson).

---

### Battle 1: Private GHCR 403 Block — First Cold-Start Punch

- **Symptom**: After Flux applied manifests, every Pod in `web-saas-prod` stalled in `ImagePullBackOff`.
- **Evidence**: `kubectl describe pod` reported `rpc error: code = Unknown desc = failed to pull and unpack image ... unexpected status code 403 Forbidden`.
- **Root Cause**: Pulling private GitHub Container Registry packages lacked a `read:packages` pull secret, while configs pointed to a private namespace.
- **Minimal Fix & Artifact**: Switched production base artifacts to Public OCI packages and pinned immutable SHA-256 digests in GitOps ([GitOps #743](https://github.com/ai-workspace-infra/gitops/pull/743)).
- **Live Verification**: Image pulls dropped below 15s and all Pods entered `Running`.
- **Lesson**: **Supply-chain credentials must clear before cold start.** Image policy (public vs. private + strict `ImagePullSecret`) belongs at gate one.

---

### Battle 2: Datakit 128Mi `OOMKilled` Crash Loop

- **Symptom**: Datakit monitoring Pod entered `CrashLoopBackOff`, cutting console telemetry.
- **Evidence**: `kubectl describe pod` showed `Last State: Terminated, Reason: OOMKilled, Exit Code: 137`. ESO also logged `SecretStore "vault-backend" not found` and missing Token fields.
- **Root Cause**:
  1. Datakit's `ExternalSecret` referenced a retired Store plus a case-mismatched Vault KV path;
  2. Tight limits capped Datakit at `128Mi`, instantly bursting during full node-log ingestion.
- **Minimal Fix & Artifact**:
  1. Updated `ExternalSecret` to match Vault path `kv/datakit/shared/dataway` ([GitOps #746](https://github.com/ai-workspace-infra/gitops/pull/746));
  2. Adjusted quotas: `Request: 128Mi`, `Limit: 512Mi` ([GitOps #750](https://github.com/ai-workspace-infra/gitops/pull/750)).
- **Live Verification**: Datakit ran steadily for **22+ hours** with zero restarts, hovering around ~180Mi RSS.
- **Lesson**: **Minimalism must never starve daemon headroom.** Size node agents from real peak ingestion and alert on OOMs.

---

### Battle 3: Disabled ServiceLB Leaving Public External-IP `<pending>`

- **Symptom**: Caddy Ingress's `LoadBalancer` Service stayed stuck in `<pending>`, leaving port 443 unreachable.
- **Evidence**: `kubectl get svc -n ingress-prod` showed `caddy-ingress LoadBalancer <pending>` with no ServiceLB Pod present.
- **Root Cause**: K3s install carried over legacy flag `--disable servicelb` from an external-LB setup, omitting the built-in controller.
- **Minimal Fix & Artifact**: Re-ran K3s install removing `--disable servicelb` so built-in ServiceLB launched `svclb-caddy` DaemonSet.
- **Live Verification**: External-IP `172.237.24.232` bound cleanly, handing host ports 80/443 to the Pod.
- **Lesson**: **Single-node clusters should embrace built-in all-in-one features** rather than copying multi-node external-LB splits.

---

### Battle 4: Console Non-Root Nginx Cache Directory HTTP 500

- **Symptom**: Console frontend returned HTTP 500 Internal Server Error.
- **Evidence**: Nginx logged: `open() "/var/cache/nginx/client_temp/..." failed (13: Permission denied)`.
- **Root Cause**: Hardening ran the container as non-root (UID 1001) with a read-only root filesystem, while default `/var/cache/nginx` remained root-owned and read-only.
- **Minimal Fix & Artifact**: Redirected `client_body_temp`, `proxy_temp`, etc. into an `emptyDir`-backed `/tmp/nginx` directory ([GitOps #760](https://github.com/ai-workspace-infra/gitops/pull/760)).
- **Live Verification**: Frontend homepage and static assets returned HTTP 200 across the board.
- **Lesson**: **Non-root runtimes require explicitly remapping stateless temp directories.**

---

### Battle 5: Caddy Ingress ConfigMap Static-Mount & Hot-Reload Trap

- **Symptom**: Updating Ingress rules had zero effect on live traffic routing.
- **Evidence**: `/etc/caddy/Caddyfile` inside the Pod held new rules, yet Caddy logged zero reloads.
- **Root Cause**: `subPath` ConfigMap mounts don't auto-refresh in Kubernetes, and the Caddy image lacked `inotify` watching.
- **Minimal Fix & Artifact**: Added a `config-hash` Pod annotation in GitOps so ConfigMap edits force clean rolling restarts.
- **Live Verification**: Changes smoothly restarted Caddy with new routes active in ~1 second.
- **Lesson**: **Tie static proxy config changes directly to Pod lifecycle** via native reload hooks or hash annotations.

---

### Battle 6: Hardcoded Dummy Token Overriding Vault Secret (JP Agent 401)

- **Symptom**: Tokyo edge node (JP Agent) failed pulling client lists with auth errors.
- **Evidence**: JP Agent logged `status=401, error="invalid_token"`.
- **Root Cause**: Accounts' Helm values carried a leftover local-test `dummy-token-placeholder` that overrode the real env var injected by ESO from Vault.
- **Minimal Fix & Artifact**: Stripped hardcoded defaults from Helm values so Vault via ESO is the sole source ([GitOps #771](https://github.com/ai-workspace-infra/gitops/pull/771)).
- **Live Verification**: JP Agent returned to HTTP 200 heartbeats syncing 12 clients continuously.
- **Lesson**: **Template defaults are landmines.** Sensitive config must obey single-source-of-truth rules with zero fake fallbacks.

---

### Battle 7: Legacy Image Rejecting `custom` Tier (US Agent 400) — Choosing Restraint

- **Symptom**: US single-node Agent hit `400 agent_scope_invalid` when registering and pulling lists.
- **Evidence**: Response body flagged `resourceClass: custom` as unrecognized.
- **Root Cause**: V6's initial Accounts image predated support for `custom` resource class and `customAllowFree` filtering.
- **Architectural Choice (Pragmatic Core)**:
  - *Over-engineered path*: Stand up a bloated "multi-virtual-node scheduling cluster" just to appease the old API;
  - *Pragmatic path*: **Hard no!** Reuse existing lightweight single-node code by upgrading Accounts to an immutable digest supporting `custom` and allowlist filtering ([GitOps #772](https://github.com/ai-workspace-infra/gitops/pull/772)).
- **Live Verification**: US Agent received HTTP 200, recognized as `custom`, receiving its exact 3-user allowlist.
- **Lesson**: **Architects must know when to veto over-engineering.** Never stack infrastructure to dodge a tiny backward-compatible update.

---

### Battle 8: Console Defaulting to Cloud Run Endpoint (Cross-Generation Leak)

- **Symptom**: Intermittent session drops and auth calls leaking across the public internet to an old GCP Cloud Run URL.
- **Evidence**: Browser DevTools caught auth requests hitting an external hostname instead of internal cluster DNS.
- **Root Cause**: Container build defaults fell back to a cross-cloud URL when K3s deployment omitted an explicit override env var.
- **Minimal Fix & Artifact**: Explicitly bound Console auth URL to `http://accounts.web-saas-prod.svc.cluster.local:8080` and pinned an immutable SHA digest ([GitOps #773](https://github.com/ai-workspace-infra/gitops/pull/773)).
- **Live Verification**: 100% of Console → Accounts traffic stayed on internal ClusterIP, cutting latency from 150ms to under 2ms.
- **Lesson**: **Bind container-to-container traffic explicitly to internal DNS.** Leave zero implicit public fallbacks inside production images.

---

### Battle 9: Console Team Assignment Path 404 Causing JSON Parse Error

- **Symptom**: Admin Team assignment view threw a frontend JSON syntax error.
- **Evidence**: Console called `/api/admin/agents/team-enrollments`; Caddy returned plaintext `404 page not found`, crashing `JSON.parse`.
- **Root Cause**: Accounts registered `/api/auth/admin/agents/team-enrollments`, missing a gateway prefix rewrite.
- **Minimal Fix & Artifact**: Added an exact Caddy rewrite rule routing `/api/admin/agents/team-enrollments` to Accounts' `/api/auth/admin/...`.
- **Live Verification**: Requests returned proper JSON `401 Unauthorized`—proving they reached Accounts' auth middleware instead of getting lost in Caddy.
- **Lesson**: **Keep gateway routing contracts covered by automated tests against backend routes** rather than discovering drift in the UI.

---

### Summary: Evidence-Driven SRE Resilience

Across all 9 battles in 72 hours, we never guessed or randomly restarted:
1. **Follow logs and process state**: Let `kubectl describe`, `dmesg`, and `syslog` talk;
2. **Minimal isolated edits**: One small variable per PR, pipeline-checked, Flux-reconciled;
3. **Two-way verification**: Not just `Running`, but real business payloads verified (US 3-user allowlist, JP 12 clients).

---

### Navigation & Discussion
- **Previous**: [Note 05: Zero Secret Leaks & the 920k-Row Data Migration](05-vault-restore-and-92w-data-migration.md)
- **Next**: [Note 07: Objective Acceptance Matrix, 7 Golden Rules & Runbook](07-acceptance-matrix-and-runbook.md)
- **Series Index**: [Back to README.md](./README.md)
