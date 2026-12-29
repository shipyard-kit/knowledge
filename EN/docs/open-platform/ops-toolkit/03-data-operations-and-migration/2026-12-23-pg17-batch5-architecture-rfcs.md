---
title: 2026-12-23 PostgreSQL 17 Batch 5 Architecture Evolution RFCs (RLS Privilege Separation, numeric Migration, Partitioning, and PG18 Upgrade)
description: Four phased, rollback-safe architecture evolution RFCs for the prod-k3s-v6 PostgreSQL 17.12 account database — RLS policies and non-superuser least-privilege cutover, double precision to numeric expand-contract migration, monthly RANGE partitioning and 90-day cold archival for ledger/bucket tables, and safe blue-green upgrade from PostgreSQL 17.12 to 18.x.
entity: open-platform
doc_type: architecture
lang: en
slug: 2026-12-23-pg17-batch5-architecture-rfcs
status: published
updated: 2026-12-23
date: 2026-12-23
category: reference
tags:
- postgresql
- pg18
- rfc
- rls
- security
- least-privilege
- numeric
- partitioning
- retention
- upgrade
- prod-k3s-v6
---

# 2026-12-23 PostgreSQL 17 Batch 5 Architecture Evolution RFCs

> **Background baseline**: This document follows up on the Batch 5 roadmap from [2026-12-23 PostgreSQL Advisory Lock Pileup Causing Account Service 502/504 Postmortem and DBA Audit](2026-12-23-pg-advisory-lock-pileup-and-dba-audit.md), providing actionable engineering designs for four architecture/version evolution changes that require cross-repository coordination, staged rollouts, and zero-data-loss rollback capability.
>
> **Status**: `draft` (pending architecture review and scheduling; **none of these are included in the Batch 1–4 hotfixes/tuning**).

---

## RFC Overview and Recommended Execution Order

| RFC | Topic | Priority | Trigger / Goal | Estimated Risk | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| **RFC-1** | RLS policy completion and non-superuser least-privilege role cutover | **P0 (Security)** | Eliminate shared `postgres` superuser usage and RLS bypass across the stack | High (misconfiguration denies all table access) | Complete RLS policies in `accounts` + resolve Chart `identity-accounts.yaml` contract |
| **RFC-2** | Expand–contract migration of monetary and balance columns from `double precision` → `numeric` | **P1 (Billing precision)** | Eliminate floating-point rounding drift (fund columns first) | Medium-high (involves `append_only` trigger handling and Go type switch) | Migration role from RFC-1 ready (or separate controlled maintenance window) |
| **RFC-3** | Monthly `RANGE` partitioning and 90-day cold archival for `traffic_minute_buckets` / `billing_ledger` | **P2 (Capacity / Retention)** | Support `~50M`-row scale or 90-day cold archival compliance | Medium (PK change + atomic cutover) | Tables approaching `~50M` rows, or formal `>90d` retention/archival mandate |
| **RFC-4** | Safe upgrade plan from PostgreSQL 17.12 → PostgreSQL 18.x | **P2 (Major version evolution)** | Blue-green new PG18 PVC + logical migration, enabling `data_checksums` by default and eliminating historical bloat | Medium (includes `pgmq` extension compatibility and `PGDATA` mount-path change) | **Batch 1–3 must be completed first** (`pg_stat_statements` + `postgres_exporter:v0.19.1` + verified backups) and image confirmed to include `pgmq` built for PG18 |

---

## RFC-1: RLS Policy Completion and Non-Superuser Least-Privilege Role Cutover

### 1. Problem Statement and Current Baseline

Based on audits of `gitops` (`b95c6ed8`), `artifacts` (`82c77ac`), and `shipyard-kit/accounts` (`1bd9401e`):

1. **Shared superuser `postgres` across the entire stack**:
   - `gitops:services/prod-k3s-v6/web-saas-prod/database-vault-secrets.yaml:61-102` points both `accounts-db-runtime` and `billing-db-runtime` to the same Vault path `kv/prod/accounts/runtime`.
   - In `web-saas-prod/helmrelease.yaml`, `accounts` (L260-263, 280), `billing` (L317-320, 329), and `xconnectController` (L376-379, 403), the cold-standby workloads `web-saas-task-session-orchestrator` (L118-123) and `web-saas-xworkmate-profile-bridge` (L206-211) in `noncore-standby-workloads.yaml`, as well as Cloudflare Hyperdrive `xconnect-controller-pg` (via `cloudflared-pg-tunnel.yaml:1-2,19-22` and `pg-xconnect-prod.svc.plus`), all connect as `postgres`.
2. **Two hard blockers (direct cutover will fail immediately)**:
   - **Zero RLS policies**: `accounts/sql/init/accounts-native.sql:4362-4446` runs `ENABLE ROW LEVEL SECURITY` on **15 tables** (**10 active in production**: `finance_*`, `mfa_recovery_codes`, `network_teams*`, `team_agent_enrollments`), yet `accounts/sql/` contains **no `CREATE POLICY` or `FORCE ROW LEVEL SECURITY` statements** (only temporary policies inside `*_test.go`). Switching immediately to `NOSUPERUSER NOBYPASSRLS` would cause all production reads/writes to silently return empty sets or fail with permission denials.
   - **`identity-accounts.yaml` Chart contract conflict**: `artifacts:oci/charts/web-saas-fullstack/subcharts/postgresql/templates/identity-accounts.yaml:32-47,69-86` enforces `NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS` on `operator` / `auditor`, rejects role memberships (`\quit 22`/`24`) and object ownership (`\quit 25`/`26`), executes `REVOKE ALL` on every Helm upgrade before re-granting from an allowlist (currently `tables: []`, `sequences: []`, `views: []` in `postgresql-prod/helmrelease.yaml:61-62`), and **does not support function `EXECUTE` grants**.
3. **Startup DDL drift**: `cmd/accountsvc/main.go:674-842` still runs `CREATE TABLE IF NOT EXISTS` / `ALTER TABLE` during process startup, conflicting with least-privilege runtime roles.

### 2. Target Roles and Vault KV Permission Matrix

> [!IMPORTANT]
> The paths below declare canonical names only. **Never write any password value into documentation, logs, or source repositories.**

| Database Role | Login / Attributes | Vault KV Path | Privilege Boundary | Consumers |
| --- | --- | --- | --- | --- |
| `accounts_owner` | `NOLOGIN` | None | Owns business tables, sequences, and functions in the `account` database schema (replacing ownership currently scattered across `root`/`postgres`) | Assumed via `SET ROLE` (or controlled grant) only by migration role during DDL |
| `accounts_migration` | `LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS` | `kv/prod/database/postgresql/accounts_migration` | Enabled only during migration windows/Jobs; allowed to execute DDL (`statement_timeout = 0` during migration) | `migratectl` / pre-release migration Job |
| `accounts_app` | `LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS` | `kv/prod/database/postgresql/accounts_app` | Minimal DML on business tables + sequence `USAGE/SELECT` + `EXECUTE` on required PL/pgSQL functions (including `expire_account_monthly_usage_reset`); no DDL | `web-saas-accounts`, `xconnectController` (evaluate whether to split a separate read-only/restricted role for `standby`) |
| `billing_app` | `LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS` | `kv/prod/database/postgresql/billing_app` | DML limited strictly to billing/traffic tables (`traffic_minute_buckets`, `billing_ledger`, `account_quota_states`, `account_billing_profiles`, `traffic_stat_checkpoints`, `node_health_snapshots`, etc.) + required sequences and function `EXECUTE` | `billing-service` |
| `hyperdrive_app` | `LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS` | `kv/prod/database/postgresql/hyperdrive_app` | Minimal DML only on tables and functions actually accessed by Cloudflare Hyperdrive / Worker controllers | Cloudflare Hyperdrive (`xconnect-controller-pg`) |
| `postgres_exporter` | `LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS` + `GRANT pg_monitor` | `kv/prod/database/postgresql/exporter` | Dedicated to metrics scraping (delivered in Batch 3; **strictly forbidden to reuse `auditor`**) | `postgres_exporter` (`v0.19.1`) |
| `auditor` | `LOGIN NOSUPERUSER ... NOBYPASSRLS`, `default_transaction_read_only = on`, `statement_timeout = '15s'` | `kv/prod/database/postgresql/auditor` (existing) | Strictly read-only allowlisted views/diagnostic queries; no writes and no `pg_monitor` | DBA read-only diagnostics / `postgres-mcp` |
| `postgres` | Superuser | `kv/prod/database/postgresql/admin` (existing) | Reserved solely for `backup-cronjob.yaml` (`pg_dumpall`, later evaluate replacing with a dedicated `pg_read_all_data` backup role) and emergency recovery | Backup CronJob / emergency recovery |

Also revoke default public privileges: `REVOKE CREATE ON SCHEMA public FROM PUBLIC;` and `REVOKE ALL ON DATABASE account FROM PUBLIC;` (explicitly grant `CONNECT` and `USAGE` per role).

### 3. Explicit Policy Design for the 10 Production RLS-Enabled Tables

> [!NOTE]
> `accounts-native.sql:4362-4446` enables RLS on 15 tables in total, of which **10 are active in production** (`finance_*`, `mfa_recovery_codes`, `network_teams*`, `team_agent_enrollments`). During implementation, export the complete live list where `pg_class.relrowsecurity = true` so that **15/15 tables are covered by migrations and isolation tests** with no gaps.

| Table Domain | Policy Design Principles | Transaction Context GUC | Performance Constraints (`security-rls-performance`) |
| --- | --- | --- | --- |
| `finance_*` (active financial facts, invoices, payments, refunds, and operations tables) | • `accounts_app` / tenant request path: filter by `account_uuid = NULLIF(current_setting('app.current_account_uuid', true), '')::uuid` (wrap with `(SELECT current_setting(...))` initPlan form to avoid per-row evaluation)<br>• System reconciliation / internal services: `app.service_scope = 'internal'` or a separate restricted `USING` policy<br>• `auditor`: read-only policy (only non-sensitive aggregates/audit queries or explicitly approved views) | `SET LOCAL app.current_account_uuid = '...'` | Ensure `account_uuid` / `user_uuid` columns are indexed; prohibit correlated subqueries inside policies |
| `mfa_recovery_codes` | Allow only the currently authenticated user to access their own records (`user_uuid = (SELECT NULLIF(current_setting('app.current_user_uuid', true), '')::uuid)`); strictly prohibit cross-user reads/writes | `SET LOCAL app.current_user_uuid = '...'` | Reuse/verify index on `user_uuid` |
| `network_teams*` | Scope by team ownership and membership (`team_id` / `owner_user_uuid` / member-set check, combining `app.current_user_uuid` and `app.current_team_id`) | `SET LOCAL app.current_user_uuid` / `app.current_team_id` | Ensure join columns on membership tables hit indexes |
| `team_agent_enrollments` | Allow reads/writes only within the matching team context or authorized `xconnectController` scope; deny requests lacking context | `SET LOCAL app.current_team_id` / `app.service_scope` | Ensure `team_id` filtering uses an index |
| Remaining 5 tables (not active in production, but RLS enabled in `accounts-native.sql`) | Add default-deny / explicit minimal policies in the same `accounts` migration so future feature enablement does not break due to missing policies | Same convention as above | Include in the unified RLS matrix test suite |

**Core security guardrails**:
- Always pass context inside business transactions using `SET LOCAL` (natively compatible with Hyperdrive transaction-level pooling; strictly prohibit session-level `SET`, which leaks tenant state across pooled connections).
- Before enabling `FORCE ROW LEVEL SECURITY`, verify that backfill/DDL paths for the object owner (`accounts_owner`) and migration role (`accounts_migration`) are not blocked.

### 4. Converging `identity-accounts.yaml` and Startup DDL

1. **Decouple the Chart contract**:
   - **Recommended path**: Manage `accounts_app`, `billing_app`, `hyperdrive_app`, and `accounts_migration` as independent application roles via declarative SQL, controlled Jobs, or a separate Vault-synced role manifest instead of mixing them with `operator`/`auditor` governed by `identity-accounts.yaml`.
   - **If continuing to manage them via `identity-accounts.yaml`**: First extend the template in `artifacts` to support a function `EXECUTE` grant list and incremental safety policy checks, and explicitly populate the `tables`/`sequences`/`views` allowlists.
2. **Remove startup DDL**:
   - Gradually migrate and remove the `CREATE TABLE IF NOT EXISTS` / `ALTER TABLE` statements in `cmd/accountsvc/main.go:674-842`.
   - Replace with a startup schema-version assertion only (fail fast if below the expected version, prompting operators to run `migratectl` first).

### 5. Phased Zero-Downtime Cutover Plan

| Phase | Actions | Acceptance Gate |
| --- | --- | --- |
| **Phase 0 (Schema & Tests)** | Add RLS policy migrations in `shipyard-kit/accounts`; remove startup DDL in `main.go:674-842`; run the full unit test and cross-tenant isolation suite in SIT/UAT under a `NOSUPERUSER NOBYPASSRLS` role (verifying "denied without GUC, other tenants invisible, own tenant read/write succeeds") | 100% pass in CI and SIT/UAT, zero `permission denied` errors or unexpected empty sets |
| **Phase 1 (Role & Vault Provisioning)** | Create `accounts_owner` / `accounts_migration` / `accounts_app` / `billing_app` / `hyperdrive_app` in production and populate the corresponding Vault KV paths; add separate ExternalSecrets in `database-vault-secrets.yaml` (keeping legacy `kv/prod/accounts/runtime` untouched) | All `kubectl get externalsecret` resources Ready; read-only smoke test and `EXPLAIN` verification pass under every new role |
| **Phase 2 (Per-Service K3s Canary Cutover)** | Switch `POSTGRES_USER` and ExternalSecret references one service at a time via Flagger Canary in increasing order of risk: **`billing` → `xconnectController` → `accounts`**; observe error rate, P95 latency, and PG logs for at least 30 minutes per service | `0` `permission denied` log entries, `0` anomalous RLS empty results, no `5xx` elevation |
| **Phase 3 (Hyperdrive Cutover)** | Update Cloudflare Hyperdrive (`xconnect-controller-pg`) credentials to `hyperdrive_app`; observe edge Worker traffic and `pg_stat_activity` | `SELECT usename, application_name, count(*) FROM pg_stat_activity GROUP BY 1,2;` confirms **zero application or Hyperdrive sessions using `postgres`** |
| **Phase 4 (Cleanup & Rotation)** | Update cold-standby `noncore-standby-workloads.yaml`; rotate `kv/prod/database/postgresql/admin`; remove `DATABASE_URL`/`POSTGRES_PASSWORD` from `kv/prod/accounts/runtime` | Confirm `backup-cronjob` succeeds at least once consecutively and no component depends on legacy credentials |

### 6. Rollback Plan

- **Phase 0**: Before traffic cutover, production still runs as `postgres` (or roll back the application image / drop the new policy migration).
- **Phase 2 (any service anomaly)**: Immediately switch that Deployment's `POSTGRES_USER` / ExternalSecret back to `postgres` (`kv/prod/accounts/runtime` remains valid until Phase 4) and roll Flagger back to the stable revision—no database structure rollback required.
- **Phase 3 (Hyperdrive anomaly)**: Revert the Hyperdrive credential in the Cloudflare console/config to restore service within seconds.
- **Phase 4**: Rotate `admin` and delete the legacy Secret only after all active and cold-standby Deployments have been switched and stable for 7 days.

---

## RFC-2: Expand–Contract Migration of Monetary and Balance Columns (`double precision` → `numeric`)

### 1. Inventory of Current Findings (13 `double precision` Hits)

`origin/main` contains **13 hits** (12 columns + 1 `CHECK` constraint in `2026122302`):

| Priority | Table & Column | Current Type | Business Meaning | Migration Strategy |
| --- | --- | --- | --- | --- |
| **P0 (Wave 1)** | `billing_ledger.amount_delta` | `double precision` | Ledger balance delta (currency amount) | **Priority expand–contract to `numeric(20, 8)`** |
| **P0 (Wave 1)** | `billing_ledger.balance_after` | `double precision` | Balance after entry | **Priority expand–contract to `numeric(20, 8)`** |
| **P0 (Wave 1)** | `account_quota_states.current_balance` | `double precision` | Current wallet balance | **Priority expand–contract to `numeric(20, 8)`** |
| **P1 (Later)** | `account_billing_profiles.base_price_per_byte` | `double precision` | Unit price factor | Defer (evaluate migrating to `numeric(24, 12)` alongside billing precision review) |
| **P1 (Later)** | 4 multiplier columns (`multipliers`) on `account_billing_profiles` | `double precision` | Rate multipliers | Defer (or migrate to `numeric(12, 6)`) |
| **P1 (Later)** | `traffic_minute_buckets.multiplier` | `double precision` | Per-minute bucket rate multiplier | Defer (520 MB large table—avoid unrelated rewrite; evaluate combining with RFC-3) |
| **P2 (Keep or Defer)** | `node_health_snapshots.{error_rate, health_score}` | `double precision` | Node health telemetry metrics | Non-monetary fields; **recommend keeping `double precision`** |
| **P2 (Keep or Defer)** | `core_usage_events.quantity` + 1 `CHECK` in `2026122302` | `double precision` | Generic usage quantity | Decide on `numeric` after confirming billing semantics |

> [!TIP]
> **Scope reduction rationale**: PAYG (pay-as-you-go traffic charging) has been retired, so production has **`traffic_charge = 0`**. Wave 1 therefore focuses strictly on the three wallet/ledger monetary columns **`billing_ledger.{amount_delta,balance_after}` and `account_quota_states.current_balance`**, avoiding full-table rewrite risk on the large `traffic_minute_buckets` table.

### 2. Target Type, Rounding Rules, and Go Representation

- **SQL target type**: `numeric(20, 8)` (supports up to `±999,999,999,999.99999999`, covering USD and sub-cent accumulations while eliminating IEEE-754 binary floating-point artifacts such as `0.1 + 0.2 != 0.3`).
- **Rounding convention**: Standardize on banker's rounding (lock PostgreSQL `round(numeric, scale)` parity with the application layer in unit tests to prevent `1e-8` trailing-digit drift).
- **Go type strategy**:
  - Prioritize evaluating `shopspring/decimal` (or explicit `pgtype.Numeric` + fixed `int64` micro-dollar wrapper, avoiding `float64` arithmetic on money).
  - **API/JSON compatibility**: Keep existing external JSON contracts during transition (if currently numeric, verify frontend parsing precision and plan a versioned upgrade to string-encoded decimals; ban passing monetary values through `float64` between internal services).

### 3. Five-Phase Expand–Contract Migration

> [!CAUTION]
> **`append_only` trigger on `billing_ledger`**: `billing_ledger` attaches a protection trigger forbidding mutations on fact rows (such as `reject_finance_fact_mutation` or equivalent append-only trigger). Before running Phase 3 historical backfill `UPDATE` statements, gate it via a **controlled maintenance-session GUC allowlist** or a **per-table reviewed temporary bypass window**—never blindly run `DISABLE TRIGGER ALL`.

| Phase | Database Action | Application Action | Lock Impact & Guardrails |
| --- | --- | --- | --- |
| **Phase 1: Expand** | Add nullable columns: `amount_delta_num numeric(20,8)`, `balance_after_num numeric(20,8)`, `current_balance_num numeric(20,8)` (no non-default `DEFAULT` triggering rewrite); add dual-write sync trigger (deriving the new column via `round(old::numeric, 8)` when null, or vice versa) | Unchanged (continue reading/writing old `float8` columns) | PG17 `ADD COLUMN` without default is metadata-only (milliseconds, `SET lock_timeout = '5s'`) |
| **Phase 2: Dual-Write** | Verify trigger and new app dual-write consistency | Deploy dual-write release of `accounts` & `billing-service`: perform monetary math in Go using exact `decimal`, writing both old (`float64` projection) and new (`numeric`) columns | Continuously check `ABS(old::numeric - new) <= 1e-7` on newly written rows |
| **Phase 3: Backfill** | Run an autocommit `psql` cursor script by time/ID in batches of `5,000`–`10,000` rows for `*_num IS NULL` (`billing_ledger` 1.64M rows ≈ 170–330 batches, `pg_sleep(0.1)` between batches to throttle I/O and WAL); then run `ANALYZE` | No change | Monitor replication lag, cache hit ratio, and `autovacuum` progress; `SET lock_timeout = '5s'` |
| **Phase 4: Verify & Cutover** | 1. Verify `COUNT(*) WHERE *_num IS NULL = 0`<br>2. Per-account reconciliation comparing `SUM(amount_delta_num)` against `current_balance_num`<br>3. Add `NOT NULL` check constraint as `NOT VALID`, then `VALIDATE CONSTRAINT` (non-blocking for writes) | Deploy read-cutover release: move all reads and calculations to `*_num`; keep short-term dual writes to old columns for instant rollback | Observe at least 1 complete billing/reconciliation cycle with zero precision alerts |
| **Phase 5: Contract** | Disable dual-write trigger; after confirming zero code references to old columns, run `ALTER TABLE ... DROP COLUMN` to drop old `float8` columns and rename or keep canonical column names (renaming requires views/multi-stage rollout) | Remove dual-write code paths | Execute in a separate change window with a pre-change full backup retained |

### 4. Rollback Plan

- **Phase 1–2**: Drop the dual-write trigger and nullable `*_num` columns (or simply roll back the app image); zero business impact.
- **Phase 3**: The cursor script can be interrupted and resumed from its checkpoint at any time; old columns are never mutated, with zero data risk.
- **Phase 4 (anomaly during read cutover)**: Roll the app directly back to the Phase 2 image (still reading old columns kept in sync by dual writes) for instant lossless rollback.
- **Phase 5**: **Point of no return**—execute only after Phase 4 has run stably for ≥1 full billing cycle and a `pg_dump` backup is archived.

---

## RFC-3: Monthly `RANGE` Partitioning and 90-Day Cold Archival for `traffic_minute_buckets` / `billing_ledger`

### 1. Baseline and Trigger Thresholds (Non-Urgent)

- **Current footprint**:
  - `traffic_minute_buckets`: `520 MB` (heap `276 MB` + idx `244 MB`), `1,638,895` live rows.
  - `billing_ledger`: `398 MB` (heap `225 MB` + idx `172 MB`), `1,640,540` live rows.
  - Combined **`918 MB`**, growing at **`~24K rows/day` (`~700K rows/month`, `~7.5 MB/day`)**—far below the PostgreSQL / Supabase 100M-row partitioning guideline.
- **Formal trigger thresholds (proceed when any one is met)**:
  1. Single table approaches **`~50M` rows** (plenty of runway at current growth rate);
  2. Disk capacity or buffer-cache hit ratio degrades continuously due to historical hot-data growth;
  3. Business or compliance formally mandates **90-day online retention + cold data archival**.

### 2. Partition Key Design and Primary Key Adjustments

Hard PostgreSQL constraint: **every `PRIMARY KEY` or `UNIQUE` constraint on a partitioned table must include the partition key**.

| Table | Partition Strategy & Key | PK / Unique Constraint Changes | Local Index Plan |
| --- | --- | --- | --- |
| `traffic_minute_buckets` | `PARTITION BY RANGE (bucket_start)` (UTC calendar month: `YYYY_MM`) | Audit and confirm existing PK / unique keys (including `(node_id, account_uuid, bucket_start, ...)` or equivalent idempotency key) already contain `bucket_start` | Keep composite indexes such as `(account_uuid, bucket_start)` and summary indexes; PostgreSQL pushes them down to monthly partitions automatically |
| `billing_ledger` | `PARTITION BY RANGE (created_at)` (UTC calendar month: `YYYY_MM`) | **Must change PK to `(id, created_at)`**; also audit all idempotency `UNIQUE` constraints and foreign keys (if external tables reference `billing_ledger(id)`, evaluate moving to app constraints or composite references first) | Keep `(account_uuid, created_at DESC)`, `idx_billing_ledger_wallet_usd_account`, and `idx_billing_ledger_created_brin` |

> [!WARNING]
> **Fallback default partition and pre-creation**:
> 1. Create a `*_default` (`DEFAULT`) partition for both tables to prevent write failures during extreme clock skew or automation delays.
> 2. Add a monthly pre-creation CronJob that **always pre-creates the next 3 months (`N+3`) of partitions**, with alerts when "days until next missing partition `< 30`" and when "`*_default` partition row count `> 0`".

### 3. Zero-Downtime Shadow-Table Migration Plan

> [!IMPORTANT]
> All partitioning DDL, `CREATE INDEX CONCURRENTLY`, and `DETACH PARTITION CONCURRENTLY` statements must run **outside explicit transaction blocks** (via autocommit `psql -v ON_ERROR_STOP=1` scripts); they **cannot** be placed directly inside single-transaction `migratectl controlled-migrate`.

1. **Phase 1: Create shadow partitioned tables and pre-create partitions**
   - Create `traffic_minute_buckets_p` and `billing_ledger_p` (with the adjusted `PRIMARY KEY (id, created_at)`), pre-create partitions spanning the earliest historical month through `N+3` plus `*_default`, and recreate equivalent indexes and triggers.
2. **Phase 2: Dual-write sync**
   - Attach an `AFTER INSERT` (and `UPDATE`, if applicable) trigger on the original table to mirror rows into the shadow partitioned table (`ON CONFLICT DO NOTHING` for idempotency); verify per-write latency overhead is acceptable.
3. **Phase 3: Month-by-month historical backfill**
   - Backfill chronologically from earliest to latest month: `INSERT INTO *_p SELECT * FROM * WHERE <partition_key> >= $m_start AND <partition_key> < $m_end ON CONFLICT DO NOTHING;`.
   - **Per-month reconciliation**: compare `COUNT(*)` and key monetary/byte `SUM(...)` totals between original and shadow tables; variance must be `0`.
   - Run `ANALYZE` across all monthly shadow partitions.
4. **Phase 4: Atomic cutover window**
   - Verify no long-running transactions or lock waits exist, then apply a short `SET lock_timeout = '3s';`:
     ```sql
     BEGIN;
     LOCK TABLE public.traffic_minute_buckets IN ACCESS EXCLUSIVE MODE;
     ALTER TABLE public.traffic_minute_buckets RENAME TO traffic_minute_buckets_legacy;
     ALTER TABLE public.traffic_minute_buckets_p RENAME TO traffic_minute_buckets;
     -- billing_ledger 同理执行，并在同一事务内卸载旧表双写触发器
     COMMIT;
     ```
   - Cutover takes only milliseconds (pure catalog metadata swap). Immediately confirm new writes land in the current month's partition and query plans apply partition pruning.
5. **Phase 5: Observation period and legacy table retirement**
   - Retain `*_legacy` read-only for **at least 7–14 days** as a rapid rollback safety net; only after confirming zero anomalies and completing a full `pg_dumpall` backup, drop `*_legacy` via manual approval.

### 4. 90-Day Cold Archival and Reclamation Loop

For whole monthly partitions older than the 90-day window (confirmed no longer queried frequently by online monthly recalculations, reconciliations, or disputes), strictly follow "**archive first, verify second, detach third, drop last**":

1. **Export cold archive**: Export the target monthly partition to a compressed columnar/portable format (Parquet or gzipped CSV), upload to cold object storage under `env/db/table/YYYY-MM/`, and write a `SHA-256` manifest plus row-count and `SUM` digest JSON.
2. **Offline verification and restore drills**: Verify object size and `SHA-256`, and run periodic (at least quarterly) restore drills into an ephemeral non-production database to guarantee readability.
3. **Non-blocking detach**: Execute `ALTER TABLE public.<table> DETACH PARTITION public.<table>_YYYY_MM CONCURRENTLY;` (supported in PG14+; **requires autocommit and cannot proceed if blocked by `DEFAULT` partition constraint checking**).
4. **Drop after grace period**: Keep the detached table for 7 days confirming no query errors, then with approval execute `DROP TABLE public.<table>_YYYY_MM;` to reclaim disk space instantly (zero `VACUUM FULL` bloat overhead).

### 5. Rollback Plan

- **Phase 1–3**: Drop the dual-write trigger and shadow table `*_p`; the original table is untouched with zero impact.
- **During Phase 4 observation window**: If partition pruning, constraint conflicts, or performance regressions occur, swap `*_p` and `*_legacy` names back in a single transaction, backfill incremental rows written after `$cutover_ts` into `*_legacy`, and restore traffic.
- **Cold archival stage**: Within the post-detach grace period, re-attach directly via `ATTACH PARTITION`; if already dropped, restore from the object-storage archive and checksum manifest into a temp table or re-attach as a partition.

---

## RFC-4: Safe Upgrade Plan from PostgreSQL 17.12 → PostgreSQL 18.x

> [!IMPORTANT]
> **Current policy: keep PostgreSQL 17.12 running stably; do not skip prerequisites for a blind major-version upgrade.** Complete Batch 1–3 first (including `pg_stat_statements`, `postgres_exporter:v0.19.1`, and `backup-cronjob` verification) and execute a full rehearsal in SIT before touching production.

### 1. Why "Fresh PG18 PVC + Logical `pg_dumpall`/`pg_restore` (or Logical Replication Cutover)" Beats In-Place `pg_upgrade`

For the single-node `prod-k3s-v6` (`3.8 GiB` RAM) instance hosting the **`~1 GB`** (`985 MB` measured post-Batch 2 cleanup) `account` database, a fresh PG18 PVC + logical migration strictly dominates in-place `pg_upgrade`:

1. **Zero-risk instant rollback**: The original PG17 PVC and data directory remain **completely unmodified**; if any regression appears after cutover, repoint the application or Service back to PG17 for second-level recovery.
2. **`data_checksums` enabled by default**: Live PG17 preflight confirmed `data_checksums = off` (see Section 2 below). Logical import into a freshly initialized PG18 instance enables end-to-end page checksums natively, whereas in-place `pg_upgrade` would be forced to pass `--no-data-checksums`.
3. **One-shot bloat cleanup**: Logical dump and restore rebuilds compact heaps and B-Tree indexes while avoiding post-`pg_upgrade` statistics/catalog surprises.
4. **Very short maintenance window**: Restoring a ~1 GB database (compressed backup measured at just `93M`) over localhost/LAN takes only a few minutes; if near-zero downtime is required, logical replication from PG17 → PG18 can catch up before a brief switchover.

### 2. Live PG18 Preflight Baseline (`#30`) and Breaking Traps

| Check | Live `prod-k3s-v6` PG17.12 Result | PG18 Impact & Mitigation |
| --- | --- | --- |
| `server_version` | `17.12 (Debian 17.12-1.pgdg12+1)` | Target latest stable PG18 patch release (`18.x`) |
| `data_checksums` | **`off`** | **Trap #1**: PG18 `initdb` enables `data_checksums` by default. Fresh PVC + logical import gets checksums naturally; mistakenly running in-place `pg_upgrade` from PG17 requires explicitly passing `--no-data-checksums` |
| `PGDATA` and mount path | `PGDATA=/var/lib/postgresql/data/pgdata`, PVC mounted at `/var/lib/postgresql/data` (`subPath=`) | **Trap #2**: Official PG18 Docker images change default `PGDATA` to **`/var/lib/postgresql/18/docker`**. Update the volume mount point to **`/var/lib/postgresql`** to prevent path mismatches or accidental empty-DB initialization on restart |
| `password_encryption` / role hashes | `scram-sha-256`; `5` login roles total (**`0` `md5`, `5` `SCRAM-SHA-256`, `0` `NULL`**) | **Trap #3**: PG18 deprecates MD5 password authentication. Production currently has **0 MD5 blockers (Pass)**; keep `SCRAM-SHA-256` for all newly created roles (`accounts_app` / `billing_app` / `postgres_exporter`, etc.) |
| Extensions (`account` DB) | `pgcrypto 1.3`, **`pgmq 1.8.0`**, `plpgsql 1.0` (`pg_stat_statements` not yet installed) | **Hard blocker**: **Confirm the PG18 build of `ghcr.io/shipyard-kit/postgresql` includes a compatible `pgmq` version (plus `pg_stat_statements`)** before proceeding, or logical restore will fail |
| Encoding / collation | `account` / `postgres` / `template0` / `template1` all `UTF8`, `datlocprovider = c`, `en_US.utf8` | Match encoding and locale in PG18 `initdb` to avoid collation-induced index behavior differences |
| Timezone abbreviation precedence | Mostly UTC storage; audit SQL literals using TZ abbreviations | **Trap #4**: PG18 adjusted precedence for certain timezone abbreviations—verify month-boundary and reset-time calculations for `billing_ledger` / `traffic_minute_buckets` during SIT regression |

### 3. Prerequisites and Phased Upgrade Procedure

#### Prerequisites (Do Not Start PROD Cutover Until All Are Met)
1. **Batch 1–3 deployed and stable**: `pg_stat_statements` enabled, `postgres_exporter:v0.19.1` scraping cleanly with zero PG17/18 compatibility errors, and `backup-cronjob` (with `PGOPTIONS="-c statement_timeout=0"`) passing consecutively.
2. **Custom image verified**: `ghcr.io/shipyard-kit/postgresql:18.x` built and smoke-tested with `pgmq`, `pgcrypto`, and `pg_stat_statements`.
3. **Host memory check**: `prod-k3s-v6` has roughly `865Mi` available RAM (measured in Batch 2); running two PG instances in parallel for blue-green cutover may hit the host memory ceiling—confirm headroom, temporarily scale host RAM, or schedule a brief write-quiesce maintenance window (`~5–10 min`).

#### Phased Execution Steps

| Phase | Environment & Actions | Acceptance Gate |
| --- | --- | --- |
| **Phase 1: Full SIT Rehearsal** | Deploy a standalone PG18 instance on `sit-k3s-v6` (mount `/var/lib/postgresql`, `PGDATA=/var/lib/postgresql/18/docker`), logically restore a sanitized/prod-sized `pg_dumpall`, and run full regressions across `accounts` / `billing-service` / `xconnectController` (covering `pgmq`, RLS, month-boundary timing, and `postgres_exporter:v0.19.1`) | Restore succeeds with zero errors; `SHOW data_checksums;` returns `on`; all unit/integration tests and dashboards green |
| **Phase 2: Pre-deploy PG18 in PROD** | Provision a separate PVC and `postgresql-18` Release (carrying over Batch 3 tuned `serverParameters`, with no production traffic routed yet); verify `data_checksums = on`, `password_encryption = scram-sha-256`, and extension creation | PG18 Pod Ready; `pg_stat_statements` and `postgres_exporter:v0.19.1` collecting normally |
| **Phase 3: Cutover Window (Logical Import or Logical Replication)** | **Option A (recommended, short maintenance window)**: (1) Quiesce write traffic (`accounts` / `billing` / Hyperdrive / CronJob); (2) take final `pg_dumpall` from PG17 (verify zero errors); (3) restore into PG18 and run `ANALYZE`; (4) verify core table row counts, monetary `SUM`s, and sequence `last_value`s; (5) point Service/connection target to PG18 and resume traffic.<br>**Option B (near-zero downtime)**: Use logical replication catch-up only if `<1 min` downtime is required (sequences do not replicate automatically—sync via `setval` before cutover) | Checksums / row counts / sequences match 100%; login, billing ingestion, Hyperdrive, `pg_stat_statements`, and `postgres_exporter` alert-free |
| **Phase 4: Observation Period & PG17 Retirement** | Retain the PG17 PVC cold and read-only for **at least 7–14 days** (writes disabled to prevent split-brain); complete at least one `pg_dumpall` backup and restore sample on PG18 before retiring the PG17 PVC with manual approval | Sustained stability with zero regressions; PG18 backup/restore drill passed |

### 4. Instant Rollback Plan

- **Before cutover (Phase 1–2)**: Delete or scale down PG18 resources; PG17 is untouched.
- **Validation failure inside cutover window (Phase 3)**: Before resuming writes, point the Service/connection target back to PG17 and restart workloads—zero data loss.
- **Regression discovered post-cutover (during Phase 4 observation)**: Once PG18 has accepted new writes, **never discard PG18 and blindly revert to the old snapshot**—first stop writes, backfill/reconcile new PG18 deltas (or confirm acceptable RPO), and only then switch back to the untouched PG17 PVC.

---

## Sign-off Checklist

- [ ] **RFC-1**: Export and confirm the full live `pg_class.relrowsecurity = true` table list (covering all 10 active tables plus the remaining 5 in `accounts-native.sql`)
- [ ] **RFC-1**: Confirm the `identity-accounts.yaml` decoupling plan and schedule for removing startup DDL in `cmd/accountsvc/main.go:674-842`
- [ ] **RFC-1**: Confirm the `xconnect-controller-pg` Hyperdrive cutover window and retention period for the legacy Secret
- [ ] **RFC-2**: Confirm the Go monetary type standard (`shopspring/decimal` vs. `pgtype.Numeric` / micro-dollar `int64`) and frontend JSON compatibility
- [ ] **RFC-2**: Confirm the controlled maintenance bypass mechanism for the `billing_ledger` `append_only` trigger during Phase 3 backfill
- [ ] **RFC-3**: Confirm `>90d` cold archival compliance requirements and object-storage bucket lifecycle rules (plus alerting on the `~50M`-row trigger threshold)
- [ ] **RFC-3**: Verify whether any external system depends on single-column uniqueness of `billing_ledger(id)` (confirm compatibility of changing PK to `(id, created_at)`)
- [ ] **RFC-4**: Confirm Batch 1–3 are live and stable in PROD, and `ghcr.io/shipyard-kit/postgresql` PG18 image includes a compatible `pgmq` (aligned with live `1.8.0`) plus `pg_stat_statements`
- [ ] **RFC-4**: Confirm memory headroom on `prod-k3s-v6` for blue-green overlap and Chart adaptation for `PGDATA=/var/lib/postgresql/18/docker` (mounting `/var/lib/postgresql`)
