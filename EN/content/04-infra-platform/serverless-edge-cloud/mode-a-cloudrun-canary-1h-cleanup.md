---
title: '701 MiB Free RAM Left: Protecting a Self-Hosted Primary with Ephemeral Cloud Run Canaries & a 1-Hour Hard Ceiling'
description: 'How we validate immutable releases with ephemeral Mode A Cloud Run canaries, X-Serverless-Authorization probe isolation, a 3-layer unconditional 60-minute cleanup ceiling, and tightened Flagger windows on prod-k3s-v6.'
entity: xconnect
doc_type: blog
lang: en
slug: mode-a-cloudrun-canary-1h-cleanup
status: published
date: '2027-01-02'
author: shenlan
category: infra-platform
tags:
- serverless
- cloud-run
- gitops
- finops
- architecture
---

The scariest part of running a lean SaaS isn't shipping a new feature—it's **a single deploy pushing your primary VPS into OOM**.

Our core production traffic runs on a self-hosted `prod-k3s-v6` VPS with roughly `701 MiB` of available RAM. Under normal load it is rock solid, but overlapping Primary and Canary pods during a rollout squeezes memory hard. Keeping an always-on cloud staging cluster just for canaries defeats the whole point of lean infrastructure.

We recently moved our pre-promotion validation to **Mode A ephemeral Cloud Run canaries backed by a 3-layer unconditional 60-minute cleanup ceiling**. All pull requests are merged, live cleanup policies are active, and the baseline sits cleanly at zero.

## 1. Core Idea: Borrow the Cloud to Validate, Keep Production Self-Hosted

1. **Immutable image source**: Pull `sha-*` / `@sha256:...` images from GHCR.
2. **Ephemeral mirror**: Mirror temporarily to `xworktech-canary/serverless` with a `canary-*` tag.
3. **Ephemeral Cloud Run (Mode A)**:
   - Keep `--no-allow-unauthenticated` and send IAM tokens via `X-Serverless-Authorization`, leaving `Authorization` untouched so app-level expected `401` checks never collide with platform auth.
   - `minScale=0`, `maxScale=1`, DB pool capped at `2`.
   - `BILLING_INGEST_MODE=disabled` so ephemeral checks never trigger billing write side effects.
   - Zero Guance hard dependency (optional, disabled by default, non-blocking).
4. **Immediate dual cleanup**: On success, failure, or cancellation, delete both the Cloud Run service and the Artifact Registry image, followed by `describe` absence checks.
5. **Promote back to Primary**: Once verified, promote the same immutable digest to `prod-k3s-v6`. All 4 Canaries are tightened to `stepWeight=25`, `threshold=3`, and `progressDeadlineSeconds=180`, cutting dual-pod overlap time by ~**60%**.

## 2. The Easy-to-Miss Trap: Ephemeral Resources Without a Hard Ceiling Become Bills

Relying only on a final CI cleanup step always leaves a gap: when a runner crashes or drops a cancel signal, orphan images linger—in fact, we removed a stale `billing-service:canary-a3870b1b` during this rollout.

So we added a **3-layer unconditional 60-minute (1-hour) ceiling**:

- **Layer 1 (seconds)**: Service-level cleanup deletes both the service and the image immediately after each run, with `describe` absence verification.
- **Layer 2 (minutes)**: Scheduled `*/15` reaper workflow with `ENABLE_CANARY_OFFLOAD_REAPER_APPLY=true`, `DRY_RUN=false`, and `HARD_CEILING_MINUTES=60`.
- **Layer 3 (platform backstop)**: GCP-native `3600s` Artifact Registry cleanup policy `delete-ephemeral-canary-after-1h` (`DELETE`, `tagState: ANY`, `dryRun=false`) on `asia-northeast1/serverless`. Even if GitHub Actions is unreachable all day, GCP removes expired images on its own.

Least-privilege access stayed tight:

- Repo-scoped `roles/artifactregistry.repoAdmin` on `asia-northeast1/serverless` only for `canary-offloader` and `canary-reaper`.
- Workload Identity Federation (WIF) on `accounts` and `portal`—**zero static keys**.

## 3. Rollout & Verification

Merged PRs (all CI green, squash-merged, remote branches deleted):

- [`shipyard-kit/.github#103`](https://github.com/shipyard-kit/.github/pull/103) (superseded `#102`) and follow-up [`#104`](https://github.com/shipyard-kit/.github/pull/104)
- [`shipyard-kit/distribution#19`](https://github.com/shipyard-kit/distribution/pull/19)
- [`shipyard-kit/billing-service#88`](https://github.com/shipyard-kit/billing-service/pull/88) (superseded `#87`)
- [`shipyard-kit/accounts#453`](https://github.com/shipyard-kit/accounts/pull/453)
- [`shipyard-kit/portal#754`](https://github.com/shipyard-kit/portal/pull/754)
- [`shipyard-platform/gitops#1421`](https://github.com/shipyard-platform/gitops/pull/1421) (superseded `#1414`)

Scheduled reaper run `#5` ([`53248865240`](https://github.com/shipyard-kit/.github/actions/runs/53248865240)) succeeded in `apply` mode across Cloud Run and Artifact Registry with **0 deletions and 0 errors**. During a subsequent live `billing-service` test ([`53249969619`](https://github.com/shipyard-kit/billing-service/actions/runs/53249969619)), automatic failure-path cleanup removed the mirrored image immediately, keeping the baseline at `0` Cloud Run services and `0` AR images.

Full technical spec: [Mode A Cloud Run Ephemeral Canary & 1-Hour Hard-Ceiling Cleanup Spec](/docs/xconnect/docs/runbooks/2027-01-02-mode-a-cloudrun-canary-1h-cleanup/).

## Takeaway

For small teams and solo builders, **stability doesn't come from buying bigger boxes—it comes from wiring an unconditional zero-backstop fuse onto every temporary cloud expense**.
