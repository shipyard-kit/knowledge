---
title: Mode A Cloud Run Ephemeral Canary & 1-Hour Hard-Ceiling Cleanup Spec
description: 'Validate immutable release images on ephemeral Mode A Cloud Run canaries with immediate dual cleanup and a 3-layer unconditional 60-minute hard ceiling before promoting to the low-memory prod-k3s-v6 self-hosted VPS primary.'
entity: xconnect
doc_type: runbook
lang: en
status: published
date: '2027-01-02'
category: reference
tags:
- xconnect
- gitops
- cloudflare
- multi-cloud
- release
---

# Mode A Cloud Run Ephemeral Canary & 1-Hour Hard-Ceiling Cleanup Spec

Date: `2027-01-02` (Asia/Shanghai)  
Status: Rolled out and baseline-verified  
Scope: `shipyard-kit` & `shipyard-platform/gitops` (`accounts`, `portal`, `billing-service`, `distribution`)  
Companion historical whitepaper: [Flux / Flagger Canary External Elastic Offloading Whitepaper (2026-12-25)](2026-12-25-flux-canary-cloudrun-offloading.md)

> **Security boundary**: This document records architectural decisions, cleanup policies, parameter baselines, and redacted verification commands only. It contains no emails, credentials, tokens, static keys, project numbers, or raw IP addresses.

---

## 1. Architecture Overview

Core goal: protect the low-memory self-hosted VPS (`prod-k3s-v6`, ~`701 MiB` available RAM) while achieving **zero idle cloud cost**, **immutable image promotion**, and a **3-layer unconditional 60-minute (1-hour) cleanup ceiling**.

```text
GHCR (immutable sha-* / @sha256:...)
  -> Ephemeral mirror to Artifact Registry: xworktech-canary/serverless (canary-* tag)
  -> Ephemeral Cloud Run Mode A (--no-allow-unauthenticated)
       • Probes use X-Serverless-Authorization to avoid colliding with app-level 401 checks
       • minScale=0, maxScale=1
       • Database connection pool capped at 2
       • BILLING_INGEST_MODE=disabled
       • Guance optional and disabled by default (non-blocking, zero hard dependency)
  -> Immediate dual cleanup on run end (success, failure, or cancellation):
       • Delete ephemeral Cloud Run service + describe absence check
       • Delete ephemeral Artifact Registry image + describe absence check
  -> Promote verified digest to prod-k3s-v6 VPS selfhost Primary (core production traffic)
       • All 4 Canaries tightened to stepWeight=25, threshold=3, progressDeadlineSeconds=180
       • Cuts dual-pod overlap window by ~60%, preserving ~701 MiB available RAM
```

### Key Design Decisions

1. **Why `--no-allow-unauthenticated` + `X-Serverless-Authorization`?**
   - Putting the Cloud Run IAM token in the standard `Authorization` header interferes with application-level Bearer checks (such as expected `401 Unauthorized` negative probes).
   - `X-Serverless-Authorization` handles platform IAM authentication while preserving full application auth semantics.
2. **Why disable billing ingest and Guance hard dependencies by default?**
   - Ephemeral canaries run smoke and contract validation only and must not produce production side effects: `BILLING_INGEST_MODE=disabled`, DB pool strictly capped at `2`.
   - Guance observability remains optional, disabled by default, and non-blocking to eliminate startup failures and extra overhead.
3. **Why tighten Flagger Canary windows on `prod-k3s-v6`?**
   - On a VPS with ~`701 MiB` available RAM, concurrent Primary + Canary pods during progressive rollouts are the main OOM trigger.
   - Tightening all 4 Canaries to `stepWeight=25`, `threshold=3`, and `progressDeadlineSeconds=180` cuts dual-pod overlap time by ~**60%** while keeping the Primary serving the latest available production traffic.

---

## 2. Immediate Dual Cleanup & 3-Layer Unconditional 60-Minute Ceiling

| Layer | Mechanism | Trigger | Scope |
| --- | --- | --- | --- |
| L1 | Service-level / in-workflow immediate dual cleanup + `describe` absence check | Every run completion (success / failure / cancellation) | Cloud Run service + AR `canary-*` image created by the run |
| L2 | Scheduled `*/15` reaper workflow (`apply` mode) | Scans every 15 minutes for resources older than `60m` | Ephemeral Cloud Run services + Artifact Registry images |
| L3 | GCP-native Cleanup Policy (`3600s`) | Repo-level policy `delete-ephemeral-canary-after-1h` (`DELETE`, `tagState: ANY`, `dryRun=false`) | Full `asia-northeast1/serverless` repository backstop |

> Even if a CI runner crashes mid-run, hits network issues, or GitHub Actions is unreachable, the L3 native policy unconditionally deletes leftover images after `3600s`.

---

## 3. Live GCP Configuration & Verified Baseline

- **Repo-scoped least privilege**: `roles/artifactregistry.repoAdmin` bound strictly on `asia-northeast1/serverless` for `canary-offloader` and `canary-reaper` (no broad project-level grant).
- **Native hard-ceiling policy**: `delete-ephemeral-canary-after-1h` active (`DELETE`, `tagState: ANY`, `3600s`, `dryRun=false`).
- **Identity federation**: Workload Identity Federation (WIF) bound on `accounts` and `portal` (**zero static keys**).
- **Stale orphan removal**: Removed legacy image `billing-service:canary-a3870b1b`.
- **Live baseline**: `0` ephemeral Cloud Run services / `0` ephemeral Artifact Registry images.

---

## 4. Merged Pull Requests

All CI checks passed, squash-merged, and remote branches deleted:

| Repo & PR | Description | Supersedes |
| --- | --- | --- |
| [`shipyard-kit/.github#103`](https://github.com/shipyard-kit/.github/pull/103) | Ephemeral canary workflow & scheduled reaper (incl. `60m` `apply` mode) | `#102` (closed) |
| [`shipyard-kit/.github#104`](https://github.com/shipyard-kit/.github/pull/104) | Fix `reusable-canary-offload.yml` `ttl_minutes` input type to `string` (default `"30"`) to align callers | Follow-up fix |
| [`shipyard-kit/distribution#19`](https://github.com/shipyard-kit/distribution/pull/19) | Distribution & promotion contract alignment | — |
| [`shipyard-kit/billing-service#88`](https://github.com/shipyard-kit/billing-service/pull/88) | Mode A canary adaptation with `BILLING_INGEST_MODE=disabled` | `#87` (closed) |
| [`shipyard-kit/accounts#453`](https://github.com/shipyard-kit/accounts/pull/453) | WIF & Mode A ephemeral canary onboarding | — |
| [`shipyard-kit/portal#754`](https://github.com/shipyard-kit/portal/pull/754) | WIF & Mode A ephemeral canary onboarding | — |
| [`shipyard-platform/gitops#1421`](https://github.com/shipyard-platform/gitops/pull/1421) | Tighten 4 `prod-k3s-v6` Canaries (`stepWeight=25` / `threshold=3` / `progressDeadlineSeconds=180`) | `#1414` (closed) |

---

## 5. Live Verification Records

1. **Scheduled reaper (`apply` mode)**
   - Repo variable: `ENABLE_CANARY_OFFLOAD_REAPER_APPLY=true` (`shipyard-kit/.github`).
   - Run: Reaper Run `#5` ([`53248865240`](https://github.com/shipyard-kit/.github/actions/runs/53248865240)), `DRY_RUN=false`, `HARD_CEILING_MINUTES=60`.
   - Scope: Cloud Run + Artifact Registry; result: **success**, `0` deletions, `0` errors.
2. **Mode A failure-path automatic dual cleanup**
   - Run: `billing-service` Run [`53249969619`](https://github.com/shipyard-kit/billing-service/actions/runs/53249969619) (`dry_run=false`, `ttl_minutes=30`).
   - `validate-and-plan` and `mirror-image` (WIF + GHCR→AR `crane` mirror) **succeeded**; `deploy-and-probe` failed because the container did not listen on `PORT=8080` in time (follow-up needed on standby DB startup behavior and port binding).
   - `cleanup` **succeeded automatically**: removed the mirrored image and passed absence checks. Independent observation confirmed `0` Cloud Run services and `0` AR images remaining.

---

## 6. Verification Commands (Redacted Examples)

```bash
# 1. Check for leftover images in the ephemeral Artifact Registry repo
gcloud artifacts docker images list \
  asia-northeast1-docker.pkg.dev/<PROJECT_ID>/serverless \
  --include-tags

# 2. Verify the repo-level 3600s native cleanup policy (confirm dryRun is not true)
gcloud artifacts repositories describe serverless \
  --location=asia-northeast1 \
  --project=<PROJECT_ID> \
  --format="value(cleanupPolicyDryRun,cleanupPolicies)"

# 3. Check ephemeral Cloud Run service baseline (expected empty)
gcloud run services list \
  --region=asia-northeast1 \
  --project=<PROJECT_ID>

# 4. Inspect the scheduled reaper verification run
gh run view 53248865240 --repo shipyard-kit/.github
```
