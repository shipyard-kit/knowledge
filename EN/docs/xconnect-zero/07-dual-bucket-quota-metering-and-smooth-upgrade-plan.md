---
title: XConnect Dual-Bucket Quota (High-Speed + VPS Traffic) Pool Metering and Smooth Upgrade Plan
description: Safe, progressive, zero-downtime task breakdown and rolling upgrade plan (Expand -> Shadow -> Verify -> Enforce) across accounts, billing-service, portal, and gitops for Pro dual-bucket quotas (e.g., ¥50 = 30GB high-speed + 50GB VPS), Plus Media-Pool-only (Pro hidden), and Custom dedicated whitelist unlimited.
entity: xconnect-zero
doc_type: reference
lang: en
slug: xconnect-zero-dual-bucket-quota-metering-and-smooth-upgrade-plan
status: published
tags:
- xconnect
- billing
- quota
- dual-bucket
- pro-ec2-pool
- media-pool
- migration
- rollout
---

# XConnect Dual-Bucket Quota (High-Speed + VPS Traffic) Pool Metering and Smooth Upgrade Plan

> [!IMPORTANT]
> Following Section 3.4 of [05-three-tier-traffic-split-routing-and-observability.md](05-three-tier-traffic-split-routing-and-observability.md), this plan provides **safe, incremental, instantly rollbackable engineering tasks and smooth rolling-upgrade steps** spanning database DDL, pool-based billing deduction, independent control-plane admission, and console UI.
>
> **Five Engineering Safety Red Lines**:
> 1. **Additive, backward-compatible DDL only (Expand-Only)**: Only add columns with defaults; **do not alter the existing composite primary key `(bucket_start, node_id, account_uuid, region, line_code)` on `traffic_minute_buckets`**, and never drop or modify legacy columns, keeping older `accounts` and `billing-service` pods 100% compatible throughout the rollout window.
> 2. **Dual-flag shadow metering first (Shadow Before Enforce)**: Two independent env flags—`DUAL_BUCKET_QUOTA_ENFORCE` (`billing-service`) and `DUAL_BUCKET_PRO_GATE_ENABLED` (`accounts`), both defaulting to `false`—turn on pool tagging and shadow reconciliation first; enforce deduction and gating only after drift is `< 2%`. Flipping either flag off rolls back in `< 30s` with zero data loss.
> 3. **Zero forced edge upgrade dependency**: Existing `xray-exporter` `Snapshot` payloads (`node_id`, `env`, `samples`) and local Vector (`127.0.0.1:8686` + 512MiB disk buffer) keep their contract unchanged; `billing-service` resolves `node_id -> routing_pool` from the shared PostgreSQL dimension table (60s TTL cache, safely defaulting unknown nodes to `Media-Pool`).
> 4. **Three Entitlement Invariants**:
>    - **`Pro` subscriptions** (e.g., ¥50 `PRO-MONTHLY-V2`): `30 GiB` high-speed traffic (`Pro-EC2-Pool`) + `50 GiB` VPS traffic (`Media-Pool`). Exhausting high-speed quota **disables only `Pro-EC2-Pool` while keeping `Media-Pool` active**.
>    - **`Plus` / `Free` / `Shared` subscriptions**: `high_speed_quota_bytes = 0`; **`Pro-EC2-Pool` nodes stay completely hidden**, consuming only `Media-Pool` VPS traffic.
>    - **`Custom` dedicated nodes (`Custom-Dedicated`)**: **whitelist-bound with no usage limits**; still written to `traffic_minute_buckets` (`rating_status = 'exempt'`) for auditing, exempt from quota deduction and `quotaExhausted` blocking.
> 5. **Strict multi-environment promotion**: `Feature SIT -> UAT Current -> UAT Verified -> Immutable Release Manifest (pinned Digest) -> PROD (prod-k3s-v6)`. Never run `latest` in prod or turn on enforcement prior to shadow reconciliation.

---

## 1. Live Baseline Audit (Code and Schema Facts)

From source audits of `ai-workspace-service/accounts`, `ai-workspace-service/billing-service`, `ai-workspace-xstream/xray-exporter`, and `ai-workspace-service/portal`:

| Component / Table | Current Baseline | Dual-Bucket Evolution |
| :--- | :--- | :--- |
| **`public.billing_plans`** (`accounts/sql/migrations/2026101901_v3_billing_catalog.up.sql`) | `PRO-MONTHLY-V2` exists: ¥50/mo (`5000 CNY`), `included_quota_bytes = 53687091200` (50 GiB), `package_name = 'pro'`; `PLUS` is ¥20/mo | Keep `included_quota_bytes` as **VPS/base quota** (Pro = 50 GiB); add **`high_speed_quota_bytes`** (`PRO-MONTHLY-V2` = `32212254720` = 30 GiB, `PRO-YEARLY-V2` = unlimited, `PLUS`/`FREE` = `0`) |
| **`public.account_billing_profiles`** (`accounts/internal/store/store.go`) | Stores `included_quota_bytes`, `package_name`, `pricing_rule_version` | Add **`high_speed_quota_bytes BIGINT NOT NULL DEFAULT 0`** |
| **`public.account_quota_states`** (`accounts/internal/store/store.go`) | Stores `remaining_included_quota`, `period_start`, `period_end`, `proxy_access_state`, `suspend_state` | Add **`remaining_high_speed_quota BIGINT NOT NULL DEFAULT 0`** |
| **`public.traffic_minute_buckets`** (`billing-service/sql/billing-service-schema.sql`) | Primary key `(bucket_start, node_id, account_uuid, region, line_code)`; `node_id` format `<env>:<agent_id>` (e.g., `prod:jp-xconnect-pro-01.svc.plus`) | Add non-PK column **`routing_pool TEXT NOT NULL DEFAULT ''`**, keeping PK and idempotent `UpsertMinuteBucket` untouched |
| **`public.agents` / `public.node_health_snapshots`** | Stores `node_id`, `groups` (`resource:pro` / `resource:plus` / `resource:shared` / `resource:custom`), and `pricing_group` | Authoritative DB lookup table for `billing-service` mapping `node_id -> routing_pool` (60s TTL in-memory cache) |
| **`accounts/api/free_quota.go`** | `quotaExhaustedForAgentScope(ctx, user, scope, groups)` already receives `scope.ResourceClass` and `groups`, returning `false` for `custom`/`team` | Independently check `remaining_high_speed_quota <= 0` when `scope.ResourceClass == agentResourcePro` (behind flag) |
| **`accounts/api/accounting.go`** | `GET /api/account/usage/summary` returns `includedQuotaBytes`, `remainingIncludedQuota`, `usedBytes`, `quotaExhausted` | Keep all legacy fields 100% intact; add `highSpeed*`, `vps*`, and `poolUsageBreakdown` |

---

## 2. Phased Smooth Upgrade Path (Wave 0 $\rightarrow$ Wave 4)

```mermaid
flowchart LR
    W0["Wave 0: Additive DB Expand<br/>ADD COLUMN DEFAULT 0<br/>Backfill Pro plans & existing Pro accounts"] --> W1["Wave 1: billing-service Shadow Metering<br/>DUAL_BUCKET_QUOTA_ENFORCE=false<br/>Persist routing_pool + 24~72h reconcile"]
    W1 -- "Drift < 2% & 0 unknown nodes" --> W2["Wave 2: accounts Dual-Bucket Grant & API<br/>DUAL_BUCKET_PRO_GATE_ENABLED=false<br/>Dual reset + additive JSON fields"]
    W2 --> W3["Wave 3: portal Dual Progress Bars<br/>Pro shows 30GB high-speed + 50GB VPS<br/>Graceful fallback for old API"]
    W3 --> W4["Wave 4: UAT E2E -> PROD Cutover<br/>Enable ENFORCE & PRO_GATE=true<br/><30s lossless flag rollback"]
```

### Rolling-Window Compatibility Matrix

| Mixed-Version State | Behavior | Safe? |
| :--- | :--- | :---: |
| **New Schema + Old `billing-service` + Old `accounts`** | New columns have `DEFAULT 0 / ''`; legacy explicit-column `INSERT/SELECT` queries are unaffected | Safe |
| **New Schema + New `billing-service` (Shadow) + Old `accounts`** | `billing-service` writes `traffic_minute_buckets.routing_pool` and shadow-logs high-speed bytes while retaining existing `remaining_included_quota` logic; zero behavior change | Safe |
| **New Schema + New `billing-service` (Shadow) + New `accounts` (Gate OFF)** | `accounts` maintains both buckets and emits additive JSON fields; `Pro` admission still uses legacy logic while UI and reconciliation finish | Safe |
| **New `portal` + Old `accounts`** | `portal` null-checks new fields and falls back to the single progress bar | Safe |
| **Emergency rollback (any time)** | Flip `DUAL_BUCKET_PRO_GATE_ENABLED=false` and `DUAL_BUCKET_QUOTA_ENFORCE=false`; pods roll in `< 30s` with **no DB rollback needed and 100% of collected `traffic_minute_buckets` preserved** | Safe |

---

## 3. Per-Repository Executable Task Breakdown

### Stage A: Additive Database Migration (`ai-workspace-service/accounts`)

| Task ID | Target Files | Changes | Verification & Acceptance |
| :---: | :--- | :--- | :--- |
| **DB-1** | `accounts/sql/migrations/2026112101_dual_bucket_high_speed_quota.up.sql` *(new)*<br>`accounts/sql/migrations/2026112101_dual_bucket_high_speed_quota.down.sql` *(new)*<br>`accounts/sql/init/accounts-native.sql`<br>`billing-service/sql/billing-service-schema.sql` | 1. Single-transaction idempotent migration adding 4 defaulted columns:<br>   - `billing_plans.high_speed_quota_bytes BIGINT NOT NULL DEFAULT 0`<br>   - `account_billing_profiles.high_speed_quota_bytes BIGINT NOT NULL DEFAULT 0`<br>   - `account_quota_states.remaining_high_speed_quota BIGINT NOT NULL DEFAULT 0`<br>   - `traffic_minute_buckets.routing_pool TEXT NOT NULL DEFAULT ''`<br>2. Set `high_speed_quota_bytes = 32212254720` (30 GiB) only on `PRO-MONTHLY-V2` (keeping `included_quota_bytes = 53687091200` as 50 GiB VPS quota); keep `PRO-YEARLY-V2` unlimited; keep `PLUS` / `FREE` at `0`.<br>3. Idempotently backfill active `Pro` users (only where `lower(package_name) = 'pro' AND high_speed_quota_bytes = 0`; **never overwrite consumed or manually adjusted `remaining_included_quota`**).<br>4. Add non-destructive migration tests (no `DROP` / `TRUNCATE` / PK changes). | `go test ./internal/billingcatalog/... ./internal/store/...`;<br>Migration runs idempotently twice on both empty and historical snapshot DBs. |

> [!TIP]
> **SQL Migration Skeleton (`2026112101_dual_bucket_high_speed_quota.up.sql`)**:
> ```sql
> BEGIN;
>
> ALTER TABLE public.billing_plans
>   ADD COLUMN IF NOT EXISTS high_speed_quota_bytes BIGINT NOT NULL DEFAULT 0;
>
> ALTER TABLE public.account_billing_profiles
>   ADD COLUMN IF NOT EXISTS high_speed_quota_bytes BIGINT NOT NULL DEFAULT 0;
>
> ALTER TABLE public.account_quota_states
>   ADD COLUMN IF NOT EXISTS remaining_high_speed_quota BIGINT NOT NULL DEFAULT 0;
>
> ALTER TABLE public.traffic_minute_buckets
>   ADD COLUMN IF NOT EXISTS routing_pool TEXT NOT NULL DEFAULT '';
>
> -- ¥50 Pro monthly: 30 GiB high-speed (Pro-EC2-Pool) + 50 GiB VPS (Media-Pool)
> UPDATE public.billing_plans
> SET high_speed_quota_bytes = 32212254720,
>     updated_at = now()
> WHERE plan_id = 'PRO-MONTHLY-V2'
>   AND high_speed_quota_bytes = 0;
>
> UPDATE public.billing_plans
> SET high_speed_quota_bytes = 9223372036854775807,
>     updated_at = now()
> WHERE plan_id = 'PRO-YEARLY-V2'
>   AND high_speed_quota_bytes = 0;
>
> -- Idempotently backfill active Pro accounts' high-speed quota (leaving VPS balances untouched)
> UPDATE public.account_billing_profiles
> SET high_speed_quota_bytes = 32212254720,
>     updated_at = now()
> WHERE lower(package_name) = 'pro'
>   AND high_speed_quota_bytes = 0;
>
> UPDATE public.account_quota_states q
> SET remaining_high_speed_quota = p.high_speed_quota_bytes,
>     updated_at = now()
> FROM public.account_billing_profiles p
> WHERE q.account_uuid = p.account_uuid
>   AND p.high_speed_quota_bytes > 0
>   AND q.remaining_high_speed_quota = 0;
>
> COMMIT;
> ```

---

### Stage B: Pool Metering & Shadow/Enforced Dual Deduction (`ai-workspace-service/billing-service`)

> [!NOTE]
> Branch cleanly from the latest `origin/main` in `ai-workspace-service/billing-service` before editing (avoid building on stale local branches).

| Task ID | Target Files & Symbols | Changes | Verification & Acceptance |
| :---: | :--- | :--- | :--- |
| **B-1** | `internal/model/types.go`<br>`internal/repository/postgres.go`<br>`internal/service/pool_resolver.go` *(new)* | 1. Extend models: `MinuteBucket.RoutingPool`, `BillingProfile.HighSpeedQuotaBytes`, `QuotaState.RemainingHighSpeedQuota` (`Snapshot` optionally accepts `RoutingPool` for legacy exporters).<br>2. Add `NodePoolResolver` (60s TTL cache): strip `<env>:` prefix from `storageNodeID`, query `public.agents.groups` and `public.node_health_snapshots.pricing_group` to map to `Pro-EC2-Pool` / `Media-Pool` / `Custom-Dedicated`; on miss, safely fall back to **`Media-Pool`** with a WARN log and Prometheus counter (`billing_unknown_node_pool_total`), never falsely charging scarce high-speed quota. | `go test ./internal/repository/... ./internal/service/...`;<br>Tests cover `prod:jp-xconnect-pro-01.svc.plus -> Pro-EC2-Pool`, `prod:jp-xconnect-01.svc.plus -> Media-Pool`, `prod:us-xconnect.svc.plus -> Custom-Dedicated`, and unknown node fallback to `Media-Pool`. |
| **B-2** | `internal/service/service.go` (`processSampleLocked`)<br>`internal/config/config.go` | 1. Add `DUAL_BUCKET_QUOTA_ENFORCE` env var (default `false`).<br>2. Always persist resolved `routingPool` to `traffic_minute_buckets.routing_pool`.<br>3. Inside `WithAccountTransaction` + `!ledgerExisted` idempotency guard:<br>   - **`Custom-Dedicated`**: record minute bucket (`rating_status = 'exempt'`); **deduct zero quota and incur zero charge**.<br>   - **`Pro-EC2-Pool`**:<br>     - `ENFORCE=false` (shadow): emit `shadow_high_speed_bytes` metrics and diff logs while keeping legacy deduction path;<br>     - `ENFORCE=true` (enforced): deduct `quota.RemainingHighSpeedQuota` (leaving `RemainingIncludedQuota` untouched), handling overage per plan policy or deferring to control-plane gating.<br>   - **`Media-Pool`**: deduct `quota.RemainingIncludedQuota` (VPS bucket), preserving existing behavior.<br>4. Keep existing `quota.PeriodStart` late-arrival guard so stale snapshots prior to `PeriodStart` never deduct from a new cycle. | `go test -race ./...`;<br>Tests cover replay idempotency across both buckets, zero deduction for `Custom`, `Pro-EC2-Pool` touching only `RemainingHighSpeedQuota`, and `Media-Pool` touching only `RemainingIncludedQuota`. |

---

### Stage C: Dual-Bucket Provisioning, Independent `Pro` Gate & Compatible API (`ai-workspace-service/accounts`)

| Task ID | Target Files & Symbols | Changes | Verification & Acceptance |
| :---: | :--- | :--- | :--- |
| **A-1** | `internal/store/store.go`<br>`internal/store/accounting_postgres.go`<br>`internal/store/accounting_memory.go`<br>`internal/store/free_quota.go`<br>`internal/billingcatalog/` | 1. Wire `HighSpeedQuotaBytes` / `RemainingHighSpeedQuota` / `RoutingPool` reads/writes across `BillingPlan`, `AccountBillingProfile`, `AccountQuotaState`, and `TrafficMinuteBucket`.<br>2. Atomically reset both buckets in the same transaction across activation, Stripe renewal, monthly reset, Admin plan change (preview/apply), and bonus/upgrade paths (`Pro` = `30 GiB high-speed + 50 GiB VPS`; `Plus`/`Free` = VPS bucket with `high_speed = 0`; upgrades preserve consumed bytes per bucket). | `go test ./internal/store/... ./internal/billingcatalog/...`;<br>Verify idempotent monthly reset, no lost usage on upgrade, and immediate zeroing of `high_speed_quota_bytes` on `Pro -> Plus` downgrade. |
| **A-2** | `api/free_quota.go` (`quotaExhaustedForAgentScope`)<br>`api/agent_server.go` (`authorizedAgentClients`)<br>`api/user_agents.go`<br>`api/regional_pools.go` | 1. Add `DUAL_BUCKET_PRO_GATE_ENABLED` (default `false`).<br>2. Update `quotaExhaustedForAgentScope(ctx, user, scope, groups)`:<br>   - `Custom` / `Team` (`agentResourceCustom` / `agentResourceTeam`): **always return `false` (whitelist unlimited)**;<br>   - `Pro` (`scope.ResourceClass == agentResourcePro`): when `DUAL_BUCKET_PRO_GATE_ENABLED=true` and user is not unlimited/overridden, return `true` if `profile.HighSpeedQuotaBytes > 0 && quota.RemainingHighSpeedQuota <= 0` (removing user **only from `Pro-EC2-Pool` nodes' `authorizedAgentClients`**, leaving `Media-Pool` accessible);<br>   - `Plus` / `Shared` / `Free` (`Media-Pool`): continue checking `quota.RemainingIncludedQuota <= 0`.<br>3. In `getSubscription` and `listAgentNodes`, when a `Pro` user exhausts high-speed quota with the flag enabled, set `AllowPro = false` (and annotate `highSpeedQuotaExhausted: true`) so clients seamlessly fall back to `Media-Pool` 50 GiB VPS nodes. | `go test ./api -run "TestAgent\|TestQuota\|TestRegionalPools\|TestPublicTier"`;<br>Matrix tests verify:<br>- Pro high-speed=0 & VPS=40GB -> dropped from `Pro-EC2-Pool`, kept in `Media-Pool`;<br>- Pro high-speed=10GB & VPS=0 -> kept in `Pro-EC2-Pool`, dropped from `Media-Pool`;<br>- Plus never sees `Pro-EC2-Pool` regardless of balance;<br>- Whitelisted Custom user passes even with both buckets at 0. |
| **A-3** | `api/accounting.go` (`accountUsageSummary`) | Keep all legacy fields in `GET /api/account/usage/summary` unchanged and add backward-compatible fields:<br>- `highSpeedQuotaBytes`, `remainingHighSpeedQuota`, `highSpeedUsedBytes`, `highSpeedUsagePercent`, `highSpeedQuotaExhausted`<br>- `vpsQuotaBytes`, `remainingVpsQuota`, `vpsUsedBytes`, `vpsUsagePercent`, `vpsQuotaExhausted`<br>- `poolUsageBreakdown` (period traffic grouped by `traffic_minute_buckets.routing_pool`) | `go test ./api -run "TestAccountUsage\|TestAccounting"`;<br>Legacy client contract tests pass 100% and new fields match expected values. |

---

### Stage D: Console Dual Progress Bar UI (`ai-workspace-service/portal`)

| Task ID | Target Files & Symbols | Changes | Verification & Acceptance |
| :---: | :--- | :--- | :--- |
| **P-1** | `src/modules/extensions/builtin/user-center/lib/fetchAccountUsage.ts`<br>`src/modules/extensions/builtin/user-center/components/xds/AccountPanels.tsx`<br>`src/modules/extensions/builtin/user-center/routes/subscription.tsx` | 1. Add optional fields `highSpeedQuotaBytes` / `remainingHighSpeedQuota` / `highSpeedUsedBytes` / `highSpeedQuotaExhausted` and `vpsQuotaBytes` / `remainingVpsQuota` / `vpsUsedBytes` to `AccountUsageSummary`.<br>2. For `Pro` users (`highSpeedQuotaBytes > 0`), render two side-by-side progress bars: **"High-Speed Traffic (`Pro-EC2-Pool`): Used / 30 GB"** and **"VPS Traffic (`Media-Pool`): Used / 50 GB"**, clearly noting when high-speed is depleted that VPS traffic remains available.<br>3. For `Plus` / `Free` users, show only the VPS traffic bar; fall back gracefully to the legacy single bar if new fields are absent. | `npx vitest run --config tests/unit/vitest.config.ts src/modules/extensions/builtin/user-center/`;<br>`yarn typecheck && yarn lint`. |

---

### Stage E: GitOps Rollout and Canary Flags (`ai-workspace-infra/gitops`)

| Task ID | Target Files & Symbols | Changes | Verification & Acceptance |
| :---: | :--- | :--- | :--- |
| **G-1** | `services/prod-k3s-v6/web-saas-prod/helmrelease.yaml` (and matching UAT config) | 1. Following immutable digest promotion, pin verified `accounts`, `billing-service`, and `portal` digests in UAT first.<br>2. Phase 1 rollout sets `DUAL_BUCKET_QUOTA_ENFORCE: "false"` and `DUAL_BUCKET_PRO_GATE_ENABLED: "false"` for shadow reconciliation.<br>3. Once gates pass, flip both flags to `"true"` in a separate PR and let Flux roll out; retain flags as `< 30s` emergency breakers. | `ruby -ryaml` validates cleanly; Flux `Kustomization` and `HelmRelease` report `Ready: True`. |

---

## 4. Shadow Reconciliation Gates and Go/No-Go Checklist

During Wave 1–Wave 2 observation (full UAT regression + 24–72h in PROD), all deterministic gates below must pass before enabling Wave 4 enforcement:

### 1. Data Consistency Reconciliation (PostgreSQL vs. VictoriaMetrics)
- **PostgreSQL pool totals (24h)**:
  ```sql
  SELECT routing_pool,
         count(DISTINCT account_uuid) AS active_users,
         round(sum(total_bytes)::numeric / 1024 / 1024 / 1024, 3) AS total_gib
  FROM public.traffic_minute_buckets
  WHERE bucket_start >= now() - interval '24 hours'
  GROUP BY routing_pool
  ORDER BY routing_pool;
  ```
- **VictoriaMetrics edge egress totals (24h)**:
  ```promql
  sum by (routing_pool) (
    increase(xray_traffic_downlink_bytes_total{dimension="outbound"}[24h])
    +
    increase(xray_traffic_uplink_bytes_total{dimension="outbound"}[24h])
  ) / 1024 / 1024 / 1024
  ```
- **Pass thresholds**:
  - `0` rows with `routing_pool = ''` (unresolved pool);
  - `< 2%` divergence in 24h bytes for both `Pro-EC2-Pool` and `Media-Pool`;
  - `0` increase in `billing_unknown_node_pool_total`.

### 2. UAT End-to-End Functional & Boundary Tests
1. **Pro independent bucket exhaustion**:
   - Using a ¥50 Pro test account (30 GiB high-speed + 50 GiB VPS), consume 30 GiB on `jp-xconnect-pro-01.svc.plus`.
   - Expected: `remaining_high_speed_quota = 0`, `remaining_included_quota = 50 GiB` untouched; `jp-xconnect-pro-01.svc.plus` drops the UUID while `jp-xconnect-free-01.svc.plus` / `ph-xconnect.svc.plus` continue forwarding.
2. **Plus isolation**:
   - Verify a Plus account never sees `jp-xconnect-pro-01.svc.plus` or `Pro-EC2-Pool` across `/api/agent-server/v1/nodes`, `/api/agent-server/v1/regional-pools`, or any of the 5 subscription formats (Clash / Sing-box / Xray / One / VLESS).
3. **Custom whitelist unlimited**:
   - Set both `remaining_included_quota` and `remaining_high_speed_quota` to `0` for a whitelisted user; verify `Custom-Dedicated` nodes keep forwarding with zero billing deductions.
4. **Rollback drill**:
   - Flip `DUAL_BUCKET_PRO_GATE_ENABLED` and `DUAL_BUCKET_QUOTA_ENFORCE` from `"true"` back to `"false"` in UAT; confirm rollout finishes in `< 30s`, `Pro` nodes reappear immediately, and zero restart errors occur.
