---
title: "AI-SaaS Observability S1 · 10: Rebuilding Web and Five-Platform Flutter Feature Flags with Guance GFeature"
description: "Migrating from static YAML to CNCF OpenFeature/OFREP with Guance GFeature across Web and five Flutter targets—validating server-side R6 canary metrics (P95 214.03 ms, 0% errors) and documenting two zero-app-change Collector fixes for scope_name and DataKit customer_tags_all."
date: 2026-12-28
author: Haitao Pan
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-10-gfeature-feature-flags.webp
entity: open-platform
doc_type: blog
lang: en
status: published
categories:
  - Workshop
tags:
  - Workshop
  - AI-SaaS Observability S1
  - Feature Flags
  - OpenFeature
  - GFeature
  - Progressive Delivery
---

## 1. Background & Pain Points

Early `xworkmate` and cross-platform clients relied on static Flutter `config/feature_flags.yaml`, Web used local `portal` switches, and backend services used simple allowlist groups. Expanding to Web plus five Flutter targets (iOS, Android, macOS, Windows, Linux) meant every flag change required a full release, rules drifted across platforms, and rollouts were completely disconnected from telemetry.

## 2. Guance GFeature: Four Core Capabilities

![Creating a Feature Flag bound to a workspace RUM application](/content/06-workshops/ai-saas-observability-s1/assets/w10-01-create-bind-rum.jpg)

1. **Open standards, zero vendor lock-in**: `@cloudcare/gfeature-web` implements CNCF OpenFeature and reads published policies via OFREP, keeping business code decoupled from proprietary SDKs.
2. **Targeting rules & A/B traffic weights**: combine role allowlists (`admin`/`operator` -> 100% `True`), weighted external splits (`False 90% / True 10%`), and safe `False` fallbacks with instant rollback and zero image rebuilds.

![GFeature targeting rules and A/B traffic split configuration](/content/06-workshops/ai-saas-observability-s1/assets/w10-03-targeting-rules-90-10.jpg)

3. **Native RUM & change-impact correlation**: binding a workspace RUM app records `gfeature_flag_evaluation` actions automatically (`gfeature_flag_key`, `gfeature_outcome`, `gfeature_variant`, version), deduplicated `gfeature_flag_exposure` via `exposureFlags`, automatic chart annotations on toggles, and per-variant **error rate** and **latency** comparisons.

![Published Feature Flag detail panel and Metrics & Impact view](/content/06-workshops/ai-saas-observability-s1/assets/w10-04-published-metrics-impact.jpg)

4. **Lifecycle governance & boundaries**: supports temporary/permanent tags, version history, and multi-environment isolation—requiring matching workspace and `applicationId` between RUM and GFeature plus privacy masking and offline fallbacks.

## 3. AI-Driven Integration & Live Server-Side Verification

Business apps speak only standard OpenTelemetry/OTLP and OpenFeature/OFREP (Web loads `guanceBypass.ts` dynamically via env vars with fail-open semantics; Flutter retains `config/feature_flags.yaml` as offline `defaultValue` seeds). All vendor-specific mapping and auth live inside an isolated Collector egress branch.

### Live Verification (Flag: `panel-ai-workspace-cloud-web` · Cohort: `xworkmate_web_canary_cohort` · Revision: `R6`)

- **Active policy**: `admin`/`operator` -> `True`, external traffic `False 80% / True 20%`, fallback `False` (server-side SDK scope).
- **All three native Metrics & Impact panels populated**:
  - **Evaluations (last 1h)**: **`6`** server-side evaluations (`False`: `6 / 100.0%`, `True`: `0 / 0.0%`);
  - **Errors (last 24h)**: `False` error rate **`0%`** (`0 / 4` samples), `True`: no valid samples (`0 / 0`);
  - **Latency (last 1h)**: `False` **P95 `214.03 ms`** (`4` valid samples, slow-sample drill-down active), `True`: no valid samples.

![GFeature native evaluation, error rate, and P95 latency panels](/content/06-workshops/ai-saas-observability-s1/assets/w10-06-metrics-grid.png)

![Revision R6 detail and evaluation count verification](/content/06-workshops/ai-saas-observability-s1/assets/w10-07-detail-r6-eval-7.jpg)

### Two Zero-App-Change Collector Fixes

1. **Evaluation chart alignment**: CN6 filters evaluations by active revision and an allowlisted GFeature SDK `scope_name`; adding a `scope_name` compatibility mapping on the dedicated metrics Collector egress (preserving `R6` and Delta temporality) restored data immediately (`gitops#1378`).
2. **Error & P95 alignment**: both panels filter by top-level trace tag `gfeature_flag_version="R6"`. Routing the dedicated trace egress through in-cluster DataKit `2.16.1` OTLP/HTTP (which enables `customer_tags_all=true` by default, promoting top-level tags while preserving parent-child spans) populated both charts (`gitops#1379`).

> Note: all 4 anonymous validation requests landed in `control` (`False`) under the 80/20 split; subsequent runs with `admin`/`operator` traffic or longer windows will complete dual-variant and five-platform Flutter comparison.

## 4. Four Suggestions for Future Releases

1. **CLI / OpenAPI / GitOps declarative management** for PR-reviewed multi-environment flag sync;
2. **One-click chart self-diagnosis** showing underlying DQL or flagging version/tag/window mismatches;
3. **Out-of-the-box standard OTel / OFREP compatibility** on public Headless OTLP endpoints to remove Collector translation layers;
4. **Cross-revision comparison (`R5` vs. `R6`)** and clearer empty states distinguishing "unmatched weight" from "no telemetry".
