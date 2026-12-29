---
title: 2026-12-23 PostgreSQL Advisory Lock Pileup Causing Accounts Service 502/504 Postmortem and DBA Audit
description: Documents the postmortem of the account login 502/504 incident triggered by a lock-ordering defect in public.expire_account_monthly_usage_reset, along with the complete 8-category audit matrix based on Supabase Postgres Best Practices (v1.1.1) and Batch 1–5 remediation tracking.
entity: open-platform
doc_type: reference
lang: en
slug: 2026-12-23-pg-advisory-lock-pileup-and-dba-audit
status: published
updated: 2026-12-23
date: 2026-12-23
category: reference
tags:
- postgresql
- incident
- postmortem
- dba
- audit
- advisory-lock
- accounts
- prod-k3s-v6
- supabase-best-practices
---

# 2026-12-23 PostgreSQL Advisory Lock Pileup Causing Accounts Service 502/504 Postmortem and DBA Audit

> **Related documents**: For the Batch 5 architecture evolution RFCs (RLS and least-privilege role separation, `numeric` currency column migration, ledger table partitioning and cold archiving), see [2026-12-23-pg17-batch5-architecture-rfcs.md](2026-12-23-pg17-batch5-architecture-rfcs.md); for the origin of the legacy backup table, see [2026-11-23-duplicate-exporter-node-id-billing-pingpong.md](2026-11-23-duplicate-exporter-node-id-billing-pingpong.md).

## 1. Incident Overview

- **Occurrence time**: 2026-12-23 19:20–19:32 CST (11:20–11:32 UTC)
- **Impact scope**: `xconnect.svc.plus` / `console.svc.plus` login and account APIs (`POST /api/auth/login` and `GET /api/account/usage/summary` returned `504`; `/api/account/policy` and `/api/account/service-readiness` returned `502`; pages redirected to `/login?error=session_unavailable`).
- **Immediate trigger**: In PostgreSQL 17.12 (`postgresql-prod/postgresql-postgresql-0`, `account` database), `public.expire_account_monthly_usage_reset(target uuid, dual_bucket boolean)` entered loop-like wasted recomputation and `pg_advisory_xact_lock` pileup.
- **Recovery and mitigation**: After terminating the queued connections and moving the `audit_logs` pre-check to the start of the function for short-circuit return, the execution time for the hot account dropped to `203 ms`, `advisory` lock waits dropped to `0`, and production fully recovered.

---

## 2. Root Cause Analysis (Loop-Like Wasted Recomputation)

During the incident, **28 of 50/100 active connections** in the `account` database were all blocked on `Lock / advisory`, with the longest wait approaching 4 minutes, all queued to call `SELECT public.expire_account_monthly_usage_reset($1, $2)`.

Investigation showed only 1 account across the entire database satisfied `period_end <= now()`:
- **`account_uuid`**: `691c5728-be84-48da-b8f6-37418a57e5e8`
- **`period_end`**: `2026-12-23 07:53:10+00`
- **Rows in `traffic_minute_buckets` for the current month**: **160,086 rows** (~1.64M rows total in the table; `276 MB` table + `244 MB` indexes)
- **Whether a matching `admin.monthly_usage.reset` record exists in `audit_logs`**: **`false`** (only 16 live rows in the entire table)

However, the previous function (source in `shipyard-kit/accounts` at `sql/migrations/2026120901_proxy_pause_provenance.up.sql:45-90` and `sql/init/accounts-native.sql:54-100`) executed the steps in reverse order:

1. **Pre-check omitted the `audit_logs` condition**: It checked only `period_end <= now()`, letting this account proceed;
2. **Immediately acquired a transaction-level advisory lock**: `PERFORM pg_advisory_xact_lock(hashtextextended(target::text, 0));`;
3. **Executed a heavy aggregation scan under the lock**: Scanned **160,086 rows** of `traffic_minute_buckets` for this account's current month to compute `usage` and `allowance`, triggering heavy `DataFileRead` / `BufferIo`;
4. **Final `UPDATE ... WHERE EXISTS (audit_logs ...)` failed its condition**: Updated **0 rows**, leaving `period_end` expired;
5. **Cascading avalanche**: `GetAccountQuotaState` (`accounting_postgres.go:620`), `ListProxyBlockedAccountUUIDs` (`accounting_postgres.go:674`), and `billing-service`'s `GetQuotaState` (`postgres.go:175`, called up to 2 times per sample) all triggered this function on the hot path. Every request repeated "acquire the same lock → scan 160K rows → update 0 rows", queueing serially and exhausting the `web-saas-accounts` timeout budget, surfacing externally as `502/504`.

### Emergency Mitigation Fix (Live in Production)

Merged `EXISTS (SELECT 1 FROM public.audit_logs ...)` into the leading `IF NOT EXISTS (...) THEN RETURN; END IF;` at the top of the function so it short-circuits and returns before acquiring `pg_advisory_xact_lock` or scanning `traffic_minute_buckets`, and simultaneously planned a partial expression index on `audit_logs` targeting `details->>'target_uuid'` (strictly forbidding non-`IMMUTABLE` `::timestamptz` casts inside index expressions).

> **Source sync**: Backfilled into `shipyard-kit/accounts` in Batch 1 via a new versioned migration (without modifying frozen `<=2026122301` migrations) and synced to `sql/init/accounts-native.sql`. See "4. Batch 1–5 Remediation Tracking Table" below.

---

## 3. Supabase Postgres Best Practices (`v1.1.1`) Complete 8-Category Audit Matrix

Audit baseline:
- **Production environment**: `PostgreSQL 17.12` (Debian `17.12-1.pgdg12+1`), single-node `prod-k3s-v6` (`3.8 GiB` RAM), total `account` DB size **`1015 MB`**, cache hit ratio **`73.78%`** (well below the healthy baseline of `>99%`).
- **Default runtime parameters**: `shared_buffers = 128MB`, `work_mem = 4MB`, `effective_cache_size = 4GB`, `max_connections = 100`, `shared_preload_libraries = ""`, PG container resources `requests 384Mi / limits 512Mi` (resident ~`450Mi` in production).
- **Code baseline**: `shipyard-kit/accounts` (audit baseline `origin/main` = `1bd9401e`, fix baseline `a79f3fd0`), `billing-service` (`d0e0386`), `gitops` (`b95c6ed8`), `artifacts` (`82c77ac`).
- **Standards framework**: `supabase-postgres-best-practices` `v1.1.1` (8 categories, ordered by impact priority from CRITICAL to LOW).

### Summary Overview

| Priority | Category (Prefix) | Impact Level | Overall Verdict | Key Findings (Summary) |
| --- | --- | --- | --- | --- |
| 1 | Query Performance (`query-`) | CRITICAL | **Fail (partial Pass)** | Cache hit ratio **`73.78%`**; high-frequency `seq_scan` on small tables (driven by call volume), missing single-column/leading predicate and duplicate index on `overlay_devices`, unbounded scans on large tables; `billing_ledger` / `traffic_minute_buckets` already have core composite indexes (Pass) |
| 2 | Connection Management (`conn-`) | CRITICAL | **Fail (partial Pass)** | PG17 runs factory defaults, container limit is only **`512Mi`**, no timeout guards, `distributed-web-saas-fullstack` Chart digest lags behind `artifacts` PR #289; application-side connection pools already support upper bounds (Pass) |
| 3 | Security & RLS (`security-`) | CRITICAL | **CRITICAL Fail** | Entire stack shares superuser `postgres` (`kv/prod/accounts/runtime`), bypassing RLS; **10 tables with RLS enabled in production (`15` total in `accounts-native.sql`) have zero `CREATE POLICY`**; `identity-accounts.yaml` contract conflict; leftover startup DDL |
| 4 | Schema Design (`schema-`) | HIGH | **Fail (partial Pass)** | **23 foreign keys** lack a non-partial leading index (Groups A–D; 16 in the PROD view are a subset); 13 `double precision` occurrences (including money columns); 2 million-row ledger tables unpartitioned; PK-less legacy backup table (`46 MB`); `ControlledMigrate` does not support `CONCURRENTLY`; identifiers and constraints conform (Pass) |
| 5 | Concurrency & Locking (`lock-`) | MEDIUM-HIGH | **Pass (primary defect mitigated)** | `expire_account_monthly_usage_reset` lock-ordering defect mitigated in production; remaining **11 functions / 38 triggers** and Go-side `hashtextextended` lock keys and lock-ordering consistency passed audit |
| 6 | Data Access Patterns (`data-`) | MEDIUM | **Fail** | `billing-service` runs uncached `GetBillingProfile` per sample, double-calls `GetQuotaState`, and runs redundant pre-`SELECT`s; `accounts` has N+1 list queries and unbounded loads when time ranges are empty |
| 7 | Monitoring & Diagnostics (`monitor-`) | LOW-MEDIUM | **Fail (partial Pass)** | `pg_stat_statements` not enabled; `postgres_exporter` is older than `v0.17` (reports missing `checkpoints_timed`) and reuses `auditor` (reports `pg_ls_waldir` permission denied); `overlay_enrollment_sessions` index bloat **30:1** (`StartSessionCleanup` is dead code; **must keep `idx_overlay_enrollment_sessions_device_id`**) |
| 8 | Advanced Features (`advanced-`) | LOW | **Warn (Pass / N/A)** | `origin/main` has **21 JSONB columns** and zero GIN indexes; do not blindly create GIN on all columns — add only a partial expression index for `audit_logs.details->>'target_uuid'` |

---

### 1. Query Performance (`query-` · CRITICAL)

| Rule ID | Status | Measured State / Evidence | Remediation Plan & Owner |
| --- | --- | --- | --- |
| `query-missing-indexes` | **Fail** | **A. High-frequency `seq_scan` on small tables (heap is only 1–2 pages; PG prefers sequential scans due to tiny size, so the root cause is call frequency and N+1 rather than missing PKs)**:<br>• `account_billing_profiles` (7 rows, PK `account_uuid`, `seq_scan = 13.69M`)<br>• `account_quota_states` (123 rows, PK `account_uuid`, `seq_scan = 8.40M`)<br>• `subscriptions` (2 rows, PK `uuid` + `idx_subscriptions_user_uuid`, `seq_scan = 1.05M`)<br>• `overlay_devices` (10 rows, composite PK `(user_uuid, id)`, `seq_scan = 90.5K / idx_scan = 0`): `internal/overlay/repository.go:593,609,648,662` query/update only by `WHERE id = ?`, unable to hit leading column `user_uuid`.<br>**B. Duplicate index**: In `accounts-native.sql:3110,3124`, `idx_overlay_devices_network(network_id)` and `idx_overlay_devices_network_id(network_id)` are exact duplicates (and redundant with unique index `idx_overlay_devices_network_address(network_id, wireguard_address)`).<br>**C. Low cache hit ratio**: Measured **`73.78%`** (`1015 MB` DB vs `128MB` `shared_buffers`). | • Batch 1/2: Drop duplicate index `idx_overlay_devices_network` (keep `idx_overlay_devices_network_id`).<br>• Batch 3: Raise `shared_buffers` to `256MB`, `effective_cache_size` to `1280MB`, and `random_page_cost` to `1.1` (SSD `local-path`).<br>• Batch 4: Add application-side caching and batch loading to eliminate high-frequency small-table queries (add an `(id)` index only after `overlay_devices` grows). |
| `query-partial-indexes` | **Warn** | • `audit_logs` has only `(action, created_at DESC)` (`accounts-native.sql:2939`), causing full JSON parsing during reset checks.<br>• `ListProxyBlockedAccountUUIDs` (`accounting_postgres.go:672-689`) and `ListSuspendedAccountUUIDs` (`:706-707`) scan the entire table (acceptable at 123 rows for now). | • Batch 1/2: Add partial expression index `idx_audit_logs_monthly_reset_target ON public.audit_logs ((details->>'target_uuid'), created_at DESC) WHERE action = 'admin.monthly_usage.reset'` (**no `::timestamptz` casts**).<br>• Add status partial indexes only when `account_quota_states > 10K` rows. |
| `query-index-types` | **Warn** | `billing_ledger` (`398 MB` / `1.64M` rows) lacks an index leading on `created_at`. | • Batch 1/2: Add lightweight `BRIN` index `idx_billing_ledger_created_brin ON public.billing_ledger USING brin (created_at)`. |
| `query-composite-indexes` / `query-covering-indexes` | **Pass** | • `billing_ledger` already has `idx_billing_ledger_wallet_usd_account` (`2026120301_usage_summary_indexes.up.sql`) and `idx_billing_ledger_account_created`, matching `accounting_postgres.go:453,499,509`.<br>• `traffic_minute_buckets` already has `idx_traffic_minute_buckets_account_bucket` and `idx_traffic_minute_buckets_account_summary`.<br>• Historical high average `seq_scan` on large tables (`avg 543,891 rows/seq_scan`) stemmed from scans before `2026120301` went live, stale statistics, or one heavy account representing ~33% (`~542K / 1.64M`). | • Batch 2: Run `ANALYZE` to refresh statistics.<br>• Batch 4: Guard against unbounded historical scans with empty `start`/`end`. |

---

### 2. Connection Management (`conn-` · CRITICAL)

| Rule ID | Status | Measured State / Evidence | Remediation Plan & Owner |
| --- | --- | --- | --- |
| `conn-limits` | **Fail** | • **Root cause**: `gitops` `services/prod-k3s-v6/postgresql-prod/helmrelease.yaml` sets neither `serverParameters` nor `args`; `oci-repository.yaml:10` pins `distributed-web-saas-fullstack@sha256:410f46ab...`, predating `artifacts` PR #289 (`969cfa3`, 2026-11-16) which introduced `serverParameters` rendering. `values.schema.json:231-236` already allows arbitrary string key-value pairs.<br>• **OOM risk**: Container limit is only `requests 384Mi / limits 512Mi` (resident ~`450Mi` in production) on a host with `3.8 GiB` total RAM; raising `shared_buffers` directly would trigger OOM kills.<br>• `max_connections = 100` (production peak is only ~22: 12 local + 10 Hyperdrive). | • Batch 3: Upgrade the `distributed-web-saas-fullstack` compat alias Chart digest to PR #289+ (**keep the compat alias** to avoid repeating the SIT `gitops#887` uninstall/reinstall incident); set memory to `requests 512Mi / limits 768Mi` (or `768Mi/1Gi` if `kubectl top node` confirms `>=1.2 GiB` free); configure `shared_buffers: '256MB'`, `effective_cache_size: '1280MB'`, `work_mem: '4MB'`, `maintenance_work_mem: '64MB'`, `max_connections: '60'`, `random_page_cost: '1.1'`. |
| `conn-idle-timeout` | **Fail** | Factory defaults leave `idle_in_transaction_session_timeout`, `idle_session_timeout`, `lock_timeout`, and `statement_timeout` unset, allowing stalled transactions to hold locks indefinitely (the advisory lock blocked for nearly 4 minutes here). | • Batch 3: Set `idle_in_transaction_session_timeout: '30s'`, `idle_session_timeout: '10min'`, `lock_timeout: '5s'`, `statement_timeout: '30s'`.<br>• **Avoid killing legitimate jobs**: Explicitly set `PGOPTIONS="-c statement_timeout=0"` in `backup-cronjob.yaml:74` (`pg_dumpall`), `migratectl`, and `identity-accounts` sessions. |
| `conn-pooling` | **Pass (bounds to be tightened)** | `accounts` (`cmd/accountsvc/main.go:2085,2090`), `billing-service` (`cmd/billing-service/main.go:140,143`), and `migratectl` (`cmd/migratectl/api.go:242`, `internal/migrate/db.go:20`) all support `MaxOpenConns`/`MaxIdleConns`; the edge already uses Cloudflare Hyperdrive (`xconnect-controller-pg`). | • Batch 3/follow-up: Calculate and tighten pool limits per service so total connections stay `<= 50` (leaving 10 slots of headroom for ops/migrations). |
| `conn-prepared-statements` | **Warn** | Cloudflare Hyperdrive (`pg-xconnect-prod.svc.plus`) runs in transaction pooling mode. | • Ensure Node/Worker PG drivers disable named prepared statements (`prepare: false` / simple protocol) to prevent cross-session statement collisions. |

---

### 3. Security & RLS (`security-` · CRITICAL)

| Rule ID | Status | Measured State / Evidence | Remediation Plan & Owner |
| --- | --- | --- | --- |
| `security-privileges` | **CRITICAL Fail** | • All live and standby workloads hardcode `POSTGRES_USER: postgres` and share the same Vault path `kv/prod/accounts/runtime` (`database-vault-secrets.yaml:61-102`): `accounts` (`helmrelease.yaml:260-263,280`), `billing` (`L317-320,329`), `xconnectController` (`L376-379,403`), standby `web-saas-task-session-orchestrator` (`noncore-standby-workloads.yaml:118-123`) and `web-saas-xworkmate-profile-bridge` (`L206-211`), and Cloudflare Hyperdrive (`cloudflared-pg-tunnel.yaml:1-2,19-22`).<br>• **Startup DDL privilege drift**: `cmd/accountsvc/main.go:674-842` still runs `CREATE TABLE IF NOT EXISTS` / `ALTER TABLE` at startup.<br>• **Pass (base paths exist)**: `postgresql-prod/vault-secrets.yaml` already defines ExternalSecrets for `admin` (L76), `operator` (L154), and `auditor` (L232), though applications are not yet wired to them. | • **Batch 5 / RFC-1**: Split out `accounts_app` / `billing_app` / `hyperdrive_app` / `accounts_migration` / `postgres_exporter` / `auditor`; remove startup DDL from `main.go`; cut over non-destructively in phases via Canary and Hyperdrive and rotate `admin` credentials. |
| `security-rls-basics` / `security-rls-performance` | **CRITICAL Fail** | • **Superuser bypasses RLS**: All app connections use `postgres`, rendering RLS ineffective.<br>• **Zero-policy lockout risk**: `accounts/sql/init/accounts-native.sql:4362-4446` enables RLS on **15 tables** (**10 active in production**: `finance_*`, `mfa_recovery_codes`, `network_teams*`, `team_agent_enrollments`), but `accounts/sql/` contains **0 `CREATE POLICY` / `FORCE ROW LEVEL SECURITY` statements** (only temporary policies in `*_test.go`). Switching directly to a `NOSUPERUSER NOBYPASSRLS` role would deny all reads and writes on all 10 live tables.<br>• **Chart contract conflict**: `artifacts:...subcharts/postgresql/templates/identity-accounts.yaml:32-47,69-86` enforces zero role memberships (`\quit 22`/`24`) and zero object ownership (`\quit 25`/`26`) for `operator`/`auditor`, revokes everything on each Helm upgrade and re-grants from an empty allowlist (`tables: []`), and does not support function `EXECUTE` grants. | • **Batch 5 / RFC-1**: Add explicit policies and regression tests in `accounts` covering all 10 live RLS tables; resolve the `identity-accounts.yaml` contract and function `EXECUTE` grant gaps before running staged cutover. |

---

### 4. Schema Design (`schema-` · HIGH)

| Rule ID | Status | Measured State / Evidence | Remediation Plan & Owner |
| --- | --- | --- | --- |
| `schema-primary-keys` | **Fail** | Production still holds legacy backup table `traffic_minute_buckets_backup_20261123` (**`46 MB` / `47,759,360` B**, **no primary key**, 0 indexes). **Measured correction (`#29`)**: `pg_stat_user_tables.n_live_tup = 0` was caused by never running `ANALYZE`; **exact `SELECT count(*)` is `278,619` live rows**.<br>**Org-wide reference scan (`#20`)**: `origin/main` across `gitops`, `playbooks`, `ai-workspace-service/accounts`, `ai-workspace-infra/accounts`, and `artifacts` has **0 references**; the only org-wide hit is historical doc `ai-workspace-infra/docs:runbooks/2026-11-23-exporter-node-id-uniqueness-and-billing-pingpong.md:59`. | • Batch 2: Confirmed `pg_dumpall` backup exists in `postgresql-backup-data` and recorded exact size/row count; **not deleted**. If historical forensics must be retained, archive separately before requesting human confirmation to run `DROP TABLE`. |
| `schema-foreign-key-indexes` | **Fail** | `origin/main` `sql/init/accounts-native.sql` defines **62 foreign keys**, of which **23** lack a non-partial leading index (the 16 in the PROD view are a subset due to differences in `any(indkey)`/partial/composite matching). **Full Groups A–D listed below**. | • Batch 1: Add indexes in `2026122303` for 8 high-priority small-table foreign keys (`task_runs(session_id)` from Group B + 7 from Group D). |
| `schema-data-types` | **Fail** | **13 `double precision` occurrences** (12 columns + 1 `CHECK` in `2026122302`): `billing_ledger.{amount_delta,balance_after}`, `account_quota_states.current_balance`, `account_billing_profiles.{base_price_per_byte, 4 multipliers}`, `traffic_minute_buckets.multiplier`, `node_health_snapshots.{error_rate,health_score}`, `core_usage_events.quantity`. | • **Batch 5 / RFC-2**: Use expand-and-contract migration, **prioritizing money columns** (`billing_ledger.{amount_delta,balance_after}`, `account_quota_states.current_balance`; PAYG retirement keeps `traffic_charge = 0`); observability/scoring metrics can stay or be deferred. |
| `schema-partitioning` | **Warn (deferred)** | `traffic_minute_buckets` (`520 MB` / `1.64M` rows) and `billing_ledger` (`398 MB` / `1.64M` rows) total `918 MB` (>90% of the DB); current growth is ~`24K rows/day` (`~700K rows/month`, `~7.5 MB/day`), well below Supabase's 100M-row partitioning threshold. | • **Batch 5 / RFC-3**: Not an urgent hotfix; implement shadow partitioned tables when tables approach `~50M` rows or when **90-day cold archiving/retention** is required. |
| `schema-lowercase-identifiers` / `schema-constraints` | **Pass** | Tables/columns/indexes use lowercase snake_case; core fact tables are protected by `append_only` triggers, and `users` has `users_no_delete_trg` blocking hard deletes. | • Continuously guarded by Squawk PG17 + CI gates. |
| **Migrator `CONCURRENTLY` constraint** | **Warn (critical operational boundary)** | `migratectl controlled-migrate` (`internal/migrate/controlled.go:35-100+`) **forces every migration file inside `tx, err := conn.Begin(ctx)`**, and `splitMigrationSQL` explicitly rejects `BEGIN`/`COMMIT`/`ROLLBACK`/`START`/`END`, so it **cannot run `CREATE/DROP INDEX CONCURRENTLY` or `REINDEX CONCURRENTLY`** (error `25001`). About 24 legacy files (including `2026120901_proxy_pause_provenance.up.sql:1,92`) still contain leftover `BEGIN;...COMMIT;`. | • **Large-table operating procedure**: First execute `CONCURRENTLY` online in autocommit mode via `psql -v ON_ERROR_STOP=1` (Batch 2), then write the equivalent non-`CONCURRENTLY` `IF NOT EXISTS` DDL into `sql/migrations/` and sync `sql/init/accounts-native.sql` so fresh DB initialization stays consistent. |

#### 23 Foreign Keys Missing a Non-Partial Leading Index (Complete Groups A–D)

| Group | Description & Handling Strategy | Details (23 Total) |
| --- | --- | --- |
| **Group A (4)** | Already covered by a non-leading composite full index; **defer** (unless parent-table deletes or standalone filters appear on that FK) | 1. `bridge_credentials(tenant_id)` (`bridge_credentials_user_tenant_idx(user_uuid,tenant_id,status)`, `ON DELETE CASCADE`)<br>2. `rbac_role_permissions(permission_key)` (PK `(role_key,permission_key)`, `ON DELETE CASCADE`)<br>3. `referral_settlement_items(reward_id)` (PK `(settlement_id,reward_id)`, `ON DELETE RESTRICT`)<br>4. `traffic_stat_checkpoints(account_uuid)` (PK `(node_id,account_uuid)`, `ON DELETE CASCADE`) |
| **Group B (6)** | Covered only by a partial leading index; keep partial indexes and add full indexes only on high-risk deletable parent tables | 5. `finance_invoices(subscription_uuid)` (`WHERE subscription_uuid IS NOT NULL`, `RESTRICT`)<br>6. `mfa_recovery_codes(user_uuid)` (active only, `RESTRICT`)<br>7. `mfa_reset_requests(user_uuid)` (pending only, `RESTRICT`)<br>8. `password_recovery_challenges(user_uuid)` (active only, `RESTRICT`)<br>9. `referral_rewards(referrer_uuid)` (pending/eligible only, `RESTRICT`)<br>10. **`task_runs(session_id)`** (`WHERE client_request_id <> ''`, `CASCADE`) — **High priority (added in Batch 1)** |
| **Group C (2)** | Leading column of composite FK already indexed; **defer** (append-only accounting tables) | 11. `finance_payments(invoice_id,account_uuid,amount_minor,currency)` (`finance_payments_invoice_uk(invoice_id)`)<br>12. `finance_refunds(payment_id,currency)` (`finance_refunds_payment_created_idx(payment_id,created_at)`) |
| **Group D (11)** | Completely unindexed single-column FKs: **7 added immediately (Batch 1)**; **4 actor/auditor columns deferred** (`users_no_delete_trg` blocks hard deletes on `users`) | **Add immediately (7)**:<br>13. `task_sessions(account_uuid) -> users(uuid)` (`CASCADE`)<br>14. `scheduler_decisions(account_uuid) -> users(uuid)` (`CASCADE`)<br>15. `subscription_extension_ledger(subscription_uuid) -> subscriptions(uuid)` (`RESTRICT`)<br>16. `subscription_lifecycle_states(operation_id) -> finance_operations(id)` (`NO ACTION`)<br>17. `referrals(referral_code) -> referral_codes(code)` (`RESTRICT`)<br>18. `referral_reward_campaign_snapshots(campaign_revision) -> referral_campaign_revisions(revision)` (`RESTRICT`)<br>19. `referral_rewards(invitee_uuid) -> users(uuid)` (`RESTRICT`)<br>**Deferred (4 auditor FKs)**:<br>20. `mfa_reset_requests(reviewer_uuid)`<br>21. `referral_campaign_revisions(actor_uuid)`<br>22. `referral_reward_events(actor_uuid)`<br>23. `referral_settlements(completed_by)` |

---

### 5. Concurrency & Locking (`lock-` · MEDIUM-HIGH)

| Rule ID | Status | Measured State / Evidence | Remediation Plan & Owner |
| --- | --- | --- | --- |
| `lock-advisory` | **Pass (defect mitigated / lock keys consistent)** | • **Defect**: `public.expire_account_monthly_usage_reset` acquired `pg_advisory_xact_lock` and scanned 160K rows before checking `audit_logs` (mitigated in production).<br>• **Pass (lock key consistency)**: `hashtextextended(target::text, 0)` (64-bit) matches identically across the SQL function, `billing-service/internal/repository/postgres.go:514`, `internal/store/monthly_usage_reset.go:45`, and `internal/store/operator_proxy_pause.go:39`. | • Batch 1: Backfill the live short-circuit logic into migration `2026122303` and `sql/init/accounts-native.sql`. |
| `lock-short-transactions` / `lock-deadlock-prevention` | **Pass (with minor note)** | • Go-side `ResetMonthlyUsage`, `SetOperatorProxyPause`, and `billing-service` `WithAccountTransaction` all acquire `pg_advisory_xact_lock` first; `internal/store/postgres.go:795,806` and `:1026,1037` both lock `account_billing_profiles` → `account_quota_states` in consistent order.<br>• **Minor note**: `CreditTopUp` (`accounting_postgres.go:443-447`) takes `FOR UPDATE` directly on `account_quota_states` without acquiring the advisory lock (no deadlock cycle, but may briefly wait on `billing-service` transactions). | • Enforce the standing hard rule: **hot-path stored procedures/triggers must never omit lightweight short-circuit conditions before locking, and must never perform unbounded scans over million-row ledger tables**. |
| `lock-skip-locked` | **Pass / N/A** | No queue-polling row-lock contention hotspot found. | — |

#### Audit Inventory of 12 Custom PL/pgSQL Functions and 38 Triggers

`origin/main`'s `sql/init/accounts-native.sql` contains **12 custom PL/pgSQL functions and 38 triggers** (the initial live count of 10/22 excluded later/auto-generated `trg_*` timestamp and version maintenance triggers):
- **CRITICAL (mitigated in prod, backfilled in Batch 1)**: `expire_account_monthly_usage_reset(target, dual_bucket)`.
- **Pass (remaining 11 functions have no lock-scan defects)**:
  - Lightweight index/PK checks: `guard_pending_account_credentials()` (`FOR KEY SHARE` on `users(uuid)` PK), `validate_finance_invoice_subscription()` (PK check on `subscriptions(uuid)`), `snapshot_referral_campaign()` (hits `referral_campaign_effective_idx`).
  - Pure in-memory/exception guards: `keep_operator_proxy_pause()`, `reject_finance_fact_mutation()`, `bump_version()`, `set_updated_at()`, `guard_pending_account_deletion()`, `reject_account_lifecycle_event_mutation()`, `reject_referral_campaign_mutation()`, `reject_user_hard_delete()`.

---

### 6. Data Access Patterns (`data-` · MEDIUM)

| Rule ID | Status | Measured State / Evidence | Remediation Plan & Owner |
| --- | --- | --- | --- |
| `data-n-plus-one` | **Fail** | • `billing-service`: `GetBillingProfile` (`postgres.go:324-328`) runs **uncached per sample** at `service.go:421`; `GetQuotaState` (`postgres.go:174-182`) runs **up to twice per sample** at `service.go:429,464` (repeatedly invoking `expire_account_monthly_usage_reset`).<br>• `accounts`: List loops perform N+1 calls to `GetAccountQuotaState` (`api/api.go:3790`), `ListSubscriptionsByUser` (`api/api.go:3809`, `api/stripe_reconciliation.go:291`), and admin handlers (`admin_plan_groups.go:195,283`, `admin_subscription_records.go:527,575`, `admin_whitelist_groups.go:95,127,339`). | • Batch 4 (`billing-service`): Add short-TTL (10s) in-memory cache for `GetBillingProfile`; reuse the single `GetQuotaState` result.<br>• Batch 4 (`accounts`): Batch-load at `api/api.go:3790,3809`. |
| `data-upsert` | **Fail** | `billing-service/internal/repository/postgres.go:76,134` perform redundant `minuteBucketExists` / `ledgerExists` pre-`SELECT`s before inserts. | • Batch 4: Replace with atomic `INSERT ... ON CONFLICT ... RETURNING (xmax = 0)`. |
| `data-pagination` | **Fail** | • `CountTrafficMinuteBuckets` (`accounting_postgres.go:245-248`, `api/accounting.go:570` `adminCollectorStatus`) runs `SELECT COUNT(*)`.<br>• `ListTrafficMinuteBuckets` (`accounting_postgres.go:361-365`, `api/accounting.go:577`) runs unbounded `ORDER BY bucket_start ASC`.<br>• `api/accounting.go:534` loads the entire historical minute-bucket set for an account when `start`/`end` are empty (~`542K` rows for the heavy account). | • Batch 4 (`accounts`): Guard empty `start`/`end` queries with a bounded range; evaluate approximate `pg_class.reltuples` or cached counts for `adminCollectorStatus`. |
| `data-batch-inserts` | **Pass** | `PruneExpiredEnrollmentSessions` already implements batched cleanup (the gap is that it was never wired into startup; see Monitoring). | • Batch 1/2: Clean up in batches of 500–1000 rows. |

---

### 7. Monitoring & Diagnostics (`monitor-` · LOW-MEDIUM)

| Rule ID | Status | Measured State / Evidence | Remediation Plan & Owner |
| --- | --- | --- | --- |
| `monitor-pg-stat-statements` | **Fail** | `SHOW shared_preload_libraries;` is empty, preventing Top-N and cumulative slow-query tracking; `log_min_duration_statement` is also unset. | • Batch 3: Configure `shared_preload_libraries: 'pg_stat_statements'`, `pg_stat_statements.max: '2000'`, `pg_stat_statements.track: 'top'`, `log_min_duration_statement: '250ms'`; run `CREATE EXTENSION IF NOT EXISTS pg_stat_statements;` after the PG pod restarts. |
| **`postgres_exporter` PG17 and permission errors** | **Fail** | • `gitops` `postgresql-prod/helmrelease.yaml:66-72` (same issue in `sit-k3s-v6/postgresql-sit/helmrelease.yaml:71-74`) uses the legacy image `postgres-exporter@sha256:386b12d1...` pinned in `artifacts` `values.yaml:55` (older than `v0.17`), throwing `column "checkpoints_timed" does not exist` (moved to `pg_stat_checkpointer` in PG17). The host role `playbooks:roles/vhosts/postgres_exporter/defaults/main.yml:3` is already on `0.19.1`.<br>• Violates `subcharts/postgresql/README.md:48` by reusing **`auditor`** (zero role memberships, `identity-accounts.yaml:78`), continuously throwing `permission denied for function pg_ls_waldir`; granting `pg_monitor` to `auditor` is strictly forbidden (triggers Helm Job `\quit 24`). | • Batch 3 (`artifacts`): Upgrade `metrics.image` to `postgres-exporter:v0.19.1` (optionally expose `metrics.args`).<br>• Batch 3 (`gitops`): Create dedicated `postgres_exporter` login role (`GRANT pg_monitor`), Vault path `kv/prod/database/postgresql/exporter`, and ExternalSecret `postgresql-exporter`; fix `prod` and `sit` `helmrelease.yaml` and consider bumping `metrics.resources.limits.memory` from `64Mi` to `96Mi`. |
| `monitor-vacuum-analyze` | **Pass (Batch 2 mitigated; Batch 1 pending scheduled cleanup hook)** | • Before remediation, `overlay_enrollment_sessions` totaled **`36 MB`**: heap only `1.2 MB` (`2,881` rows / `63` rows expired `>24h`; an earlier observation window saw 2,815 expired rows), while 4 indexes bloated to **`35 MB`** (index-to-table ratio nearly **30:1**).<br>• **Root cause (dead code)**: `internal/overlay/cleanup.go:18-72` implements `PruneExpiredEnrollmentSessions` and `StartSessionCleanup` (default 1h interval / 24h retention), but `git grep StartSessionCleanup` hits only `cleanup.go` — it was **never started in `cmd/accountsvc/`**.<br>• **Critical index correction (keep!)**: Although `idx_overlay_enrollment_sessions_device_id` (`accounts-native.sql:3152`) showed `idx_scan = 0` during the observation window, `DeleteNetwork` (`internal/overlay/repository.go:322-324`) runs `DELETE FROM overlay_enrollment_sessions WHERE device_id IN ?`. **It must be kept — do not drop it!** | • Batch 1: Wire `StartSessionCleanup` into `cmd/accountsvc/main.go` (with context-based graceful shutdown).<br>• **Batch 2 (completed)**: Batched delete of 63 rows expired `>24h` + `REINDEX TABLE CONCURRENTLY` (indexes **`35 MB` → `584 kB`, reclaimed `-34.26 MiB` / `-98.36%`**; `device_id` index retained and shrunk from `1816 kB` to `40 kB`) + `ANALYZE`. |
| `monitor-explain-analyze` | **Pass** | Incident root cause was closed via `pg_stat_activity`, table/index stats, and function execution plans. | • Batch 2: Retain post-index `EXPLAIN` evidence for `audit_logs`. |

---

### 8. Advanced Features (`advanced-` · LOW)

| Rule ID | Status | Measured State / Evidence | Remediation Plan & Owner |
| --- | --- | --- | --- |
| `advanced-jsonb-indexing` | **Warn** | `origin/main` has **21 `jsonb` columns** (16 before `2026122302` + 5 added in `2026122302`), currently **0 GIN indexes**. **Do not blindly create GIN indexes on all 21 columns** (causes severe write amplification and bloat). | • Batch 1/2: Add only the partial expression index `idx_audit_logs_monthly_reset_target` for the hot predicate; add `gin (details jsonb_path_ops)` in the future only if general `@>` containment queries emerge. |
| `advanced-full-text-search` | **Pass / N/A** | The core `account` database currently has no full-text search requirement. | — |

---

## 4. Batch 1–5 Remediation Tracking Table

> [!NOTE]
> Commit SHAs, PR links, and before/after production metrics below are backfilled from the 2026-12-23 main-thread wrap-up state.

| Batch | Scope & Carrier | Core Remediation Items | Status | Commit / PR | Key Verification / Prod Before vs After |
| --- | --- | --- | --- | --- | --- |
| **Batch 1** | `shipyard-kit/accounts`<br>branch `fix/pg-dba-batch1-batch4`<br>(worktree `accounts-pg-dba-fixes`) | • Added migration `2026122303_db_perf_hotfix` (no `BEGIN/COMMIT`, compatible with `ControlledMigrate`) backfilling `expire_account_monthly_usage_reset` short-circuit fix<br>• `idx_audit_logs_monthly_reset_target` (no `::timestamptz`), dropped `idx_overlay_devices_network`, added 8 high-priority FK indexes, added `idx_billing_ledger_created_brin`<br>• Synced `sql/init/accounts-native.sql`<br>• Wired `StartSessionCleanup` in `cmd/accountsvc/main.go` | **PR opened** | `212699e4` · [accounts#423](https://github.com/shipyard-kit/accounts/pull/423) | Local PG 17.11 `down→up→up` passed; `go test` green (`squawk`/`sqlfluff` not installed locally; written per `.squawk.toml` PG17 rules, pending CI check) |
| **Batch 2** | `prod-k3s-v6` live non-disruptive maintenance<br>(`postgresql-prod/postgresql-postgresql-0`, `account` DB) | • Verified latest `pg_dumpall` backup in `postgresql-backup-data`<br>• Batched delete of `overlay_enrollment_sessions` rows expired `>24h` (63 rows) + `REINDEX TABLE CONCURRENTLY` (**kept** `idx_overlay_enrollment_sessions_device_id`)<br>• `DROP INDEX CONCURRENTLY IF EXISTS idx_overlay_devices_network` (absent in prod, safe no-op)<br>• `CREATE INDEX CONCURRENTLY idx_audit_logs_monthly_reset_target` & `idx_billing_ledger_created_brin`<br>• `ANALYZE` on four core tables<br>• Verified `traffic_minute_buckets_backup_20261123` row count/size and PG18 preflight facts | **Completed** (legacy backup table awaiting human confirmation) | Live lock-free maintenance (`#29` / `#30`) | • Latest backup: `pg_all_databases_20261223_110001.sql.gz` (`93M`, `2026-12-23 19:00:48 +0800`)<br>• DB `account`: `1019 MB` → **`985 MB` (`-34.17 MiB`)**<br>• `overlay_enrollment_sessions` indexes: `35 MB` → **`584 kB` (`-34.26 MiB` / `-98.36%`)**<br>• `indisvalid = false`: **`0`**; waiting locks: **`0`**<br>• `audit_logs` `EXPLAIN`: `Seq Scan` `0.129 ms / 20 buf` → `Index Scan` **`0.025 ms / 1 buf`** (5.2× faster)<br>• `billing_ledger` BRIN: **`+24 kB`**, `Bitmap Index Scan` `4.131 ms`<br>• Cumulative cache hit ratio: `73.74%` → `73.79%` (expected to jump once Batch 3 raises `shared_buffers`)<br>• Legacy backup table: **`278,619` rows / `46 MB` (awaiting user confirmation to drop)** |
| **Batch 3** | `artifacts` (`fix/pg17-exporter-v0191`) +<br>`gitops` (`fix/pg17-tuning-and-exporter`) | • `artifacts`: Upgraded `metrics.image` to `postgres-exporter:v0.19.1` (optionally exposes `metrics.args`)<br>• `gitops`: PG container `512Mi/768Mi` + `serverParameters` (including `pg_stat_statements`, `shared_buffers=256MB`, `max_connections=60`, timeouts)<br>• Added `PGOPTIONS="-c statement_timeout=0"` to `backup-cronjob.yaml`<br>• Dedicated `postgres_exporter` role and ExternalSecret (fixes `prod` and `sit`) | **PR opened** (`gitops` Draft) | • `artifacts`: `6c131a0` · [artifacts PR](https://github.com/shipyard-platform/artifacts/pull/318)<br>• `gitops`: `df4d2358` · [gitops#1279](https://github.com/shipyard-platform/gitops/pull/1279) | • `helm lint` / `helm template` / `kubectl kustomize` green; `test_web_saas_independent_releases.py` 8/8 passed<br>• Prerequisite ops (Vault `kv/{prod,sit}/database/postgresql/exporter`, PG role `GRANT pg_monitor`, Chart digest bump, `CREATE EXTENSION pg_stat_statements`): `pending` |
| **Batch 4** | `billing-service` (`fix/pg-dba-batch4-queries`) +<br>`accounts` (`fix/pg-dba-batch1-batch4`) | • `billing-service`: Short-TTL cache (10s, cap 10000 with negative caching) for `GetBillingProfile`, merged duplicate `GetQuotaState`, `INSERT ... ON CONFLICT ... RETURNING (xmax = 0)`<br>• `accounts`: Batch loading at `api/api.go:3790,3809`, empty time-range guard at `api/accounting.go:534`, `adminCollectorStatus` count optimization | **PR opened** | • `billing-service`: `2c0cb67` · [billing-service#78](https://github.com/shipyard-kit/billing-service/pull/78) (**CI green**)<br>• `accounts`: `212699e4` · [accounts#423](https://github.com/shipyard-kit/accounts/pull/423) | • `billing-service`: `go vet` + `go test -race ./...` green; GitHub CI 5/5 passed<br>• `accounts`: `TestAdminTrafficAccountDefaultsToBoundedRange`, `TestAdminListUsersUsesBatchStore`, and related package unit tests passed |
| **Batch 5** | Architecture evolution RFCs (same directory) | • **RFC-1**: RLS policy backfill and non-superuser least-privilege role separation cutover<br>• **RFC-2**: Expand-and-contract migration of amount/balance columns from `double precision` → `numeric`<br>• **RFC-3**: Monthly `RANGE` partitioning and 90-day cold archiving for `traffic_minute_buckets` / `billing_ledger`<br>• **RFC-4**: Safe PostgreSQL 17.12 → PostgreSQL 18.x upgrade plan (blue-green new PVC + logical import) | RFC drafted (pending review) | [2026-12-23-pg17-batch5-architecture-rfcs.md](2026-12-23-pg17-batch5-architecture-rfcs.md) | Architecture review & scheduling: `pending review` (PG18 preflight completed, `#30`) |

---

## 5. Recommended PostgreSQL DBA Toolchain

1. **CI Static Migration Auditing (Block Bad SQL Before Merge)**:
   - **`squawk`** (Rust CLI, upgraded to PG17 rules in `shipyard-kit/accounts` PR #421): Automatically blocks non-`CONCURRENTLY` index creation, locking non-null column additions on large tables, and dangerous `ALTER TABLE` rewrites at PR time.
   - **`sqlfluff` (PostgreSQL dialect)**: Standardizes migration SQL formatting and basic anti-pattern checks.
2. **Production Read-Only DBA Diagnostics & MCP Integration**:
   - **`postgres-mcp` (Crystal DBA / Postgres MCP Pro, read-only mode)**: Combines with `pg_stat_statements` to automatically output cache hit ratios, table/index bloat, `EXPLAIN ANALYZE` index recommendations, and health scores (production must bind read-only DB role `auditor`).
   - **Supabase Postgres Best Practices Skill (`v1.1.1`)**: Provides 8-category review rules across indexing, connections, security/RLS, schema, locking, and monitoring.
   - **Built-in `postgresql-development` skill**: Load before writing or reviewing migrations, paired with periodic read-only inspection scripts for this database.
