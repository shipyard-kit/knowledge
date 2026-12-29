---
title: "Scenario Whitepaper (data): Open-Source PostgreSQL DBA Audit & Optimization Loop (pg-dba-audit-optimization)"
description: Uses a standard open-source PostgreSQL DBA tool matrix (zero Supabase Cloud dependency) to perform read-only health diagnostics, lock/slow-SQL profiling, index bloat and capacity governance, migration DDL blocking, and human approval closure.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-agent-teams-scenario-pg-dba-audit
status: published
tags:
- xworkmate
- agent-teams
- postgresql
- dba
- postgres-mcp
- squawk
- open-source
---

# Scenario Whitepaper (`data`): Open-Source PostgreSQL DBA Audit & Optimization Loop (`pg-dba-audit-optimization`)

> **Positioning**: A 4-Bot read-only diagnostic and safe optimization loop targeting the **three most recent major PostgreSQL releases (PG 17 / PG 18 / PG 19, rolling window policy)**. **100% open source with zero proprietary managed lock-in (no dependency on Supabase Cloud or commercial platforms)**. Production changes, index drops, and `ALTER SYSTEM` calls stop strictly at the human approval gate.

---

## 1. Real-World Incident Background (2026-12-23 `account` PG 17.12 Case)

1. **Stopping a lock-wait avalanche**: `expire_account_monthly_usage_reset` acquired `pg_advisory_xact_lock` and scanned 160K rows in `traffic_minute_buckets` before checking account ownership. Moving a short-circuit `EXISTS (...)` check ahead of the lock dropped hot-path latency from several minutes to **203 ms**, reducing lock waits to zero.
2. **Read-only DBA audit findings**:
   - **P0**: `pg_stat_statements` was not enabled in `shared_preload_libraries`; heavy sequential table scans (`account_quota_states` 8.4M scans, `subscriptions` 1.05M scans, `overlay_devices` 90K scans); `postgres_exporter` incompatibility with PG17 (`pg_ls_waldir` / `checkpoints_timed`).
   - **P1**: Unpartitioned/unarchived ledger tables made up 90%+ of storage (`traffic_minute_buckets` 520 MB + `billing_ledger` 398 MB while `shared_buffers` remained at the 128 MB default); `overlay_enrollment_sessions` showed nearly 30:1 index bloat (1.2 MB table / 35 MB indexes); leftover 46 MB backup table with no primary key.
   - **P2**: 16 foreign keys lacked child-table indexes; hot-path trigger/function fixes had to be captured in versioned migrations to prevent regressions on fresh databases.

---

## 2. Four-Bot Collaboration DAG and Boundaries

| Bot ID | Responsibilities | Permission Mode | Core Deliverables |
| :--- | :--- | :--- | :--- |
| `pg-health-auditor` | Collects system stat views (`pg_stat_statements`, `pg_stat_user_tables/indexes`, `pg_locks`, `pg_stat_checkpointer`), bloat ratios, tables without primary keys, missing FK indexes, and config baselines | Read-only (`SELECT` / read replica) | *PG Health & Capacity Audit Snapshot* (redacted aggregates only; zero business rows) |
| `query-lock-profiler` | Uses `postgres-mcp --access-mode=restricted`, `pg_activity`, `PEV2`, and `pgBadger` to inspect Top-N slow SQL, execution plans, blocking chains, and hypothetical index gains | Read-only (protected by `statement_timeout`) | *Slow Query / Lock Wait / Hypothetical Index Optimization List* |
| `migration-fixer` | Authors forward-compatible migrations (`CONCURRENTLY` / `NOT VALID` / `lock_timeout` / short-circuit guards) in an isolated `worktree`, running `squawk` (blocking) + `sqlfluff` (style) + local PG17 verification | Isolated `worktree` | Reviewable SQL migration PR + rollback notes + manifest checksum verification |
| `dba-gatekeeper` | Validates risk tier (P0/P1/P2), observation window (`stats_reset >= 30d`), lock impact, and rollback plan | Human approval gate (`hasHumanGate: true`) | Sign-off checklist for rollout / index drop / `ALTER SYSTEM` / restart |

---

## 3. Standard Open-Source PostgreSQL DBA Tool Matrix (Zero Supabase Cloud Lock-In)

| Layer / Purpose | Tool / Extension | License | Core Capabilities | Integration & Security Requirements |
| :--- | :--- | :--- | :--- | :--- |
| **MCP read-only diagnostics** | [`crystaldba/postgres-mcp`](https://github.com/crystaldba/postgres-mcp) | **MIT** | Top-N slow SQL, enhanced `EXPLAIN`, hypothetical indexes, bloat and health checks | **Enforce `--access-mode=restricted`** + read-only replica DSN + `statement_timeout` |
| **Built-in stats & lock views** | `pg_stat_statements` / `pg_stat_user_*` / `pg_locks` / `pg_blocking_pids()` / `pg_stat_checkpointer` | **PostgreSQL** | Normalized slow queries, sequential scans, zero-scan indexes, dead tuples, blocking trees, and PG17 checkpoint stats | Grant only `pg_monitor` / `SELECT` on system views; forbid `postgres` superuser |
| **Live TUI troubleshooting** | [`pg_activity`](https://github.com/dalibo/pg_activity) | **BSD-3-Clause** | `htop`-style real-time view of active sessions, wait events, and blocking trees | Connect via read-only role during incident triage only |
| **Health dashboard** | [`PgHero`](https://github.com/ankane/pghero) | **MIT** | Slow-query trends, missing-index hints, cache hit ratio, connection and bloat overview | Run as an ephemeral on-demand container without permanent write access |
| **Offline log postmortem** | [`pgBadger`](https://github.com/darold/pgbadger) | **PostgreSQL** | Parses PostgreSQL logs into HTML reports for slow queries, lock waits, checkpoints, and errors | Offline read-only log analysis; no direct primary DB connection |
| **Execution plan visualizer** | [`PEV2`](https://github.com/dalibo/pev2) | **Apache-2.0** | Open-source `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)` visualizer (replaces commercial pgMustard) | Rendered offline / on a local static page |
| **CI migration DDL gate** | [`Squawk`](https://github.com/sbdchd/squawk) + [`SQLFluff`](https://github.com/sqlfluff/sqlfluff) | **GPL-3.0 / MIT** | PR diff-only blocking of table-locking DDL (non-`CONCURRENTLY`, missing timeouts, dropped columns, etc.) and PG dialect linting | Freeze historical migrations as baseline; lint new migrations only (e.g. `> 2026122301`) |
| **Metrics exporter compatibility** | [`postgres_exporter`](https://github.com/prometheus-community/postgres_exporter) | **Apache-2.0** | Supports PG17+ `pg_stat_checkpointer` metrics and validates least-privilege read-only access | Avoids legacy queries against removed `checkpoints_timed` or unauthorized `pg_ls_waldir` |

### Companion Skills

| Skill | Flag | Purpose | Dependency Boundary |
| :--- | :---: | :--- | :--- |
| `postgresql-development` | `required: true` | Standards for migrations, constraints, indexes, lock timeouts, transactions, and versioned checksums | Local / standard open-source PG |
| `observability-slo-and-alerting` | Recommended | Alert baselines for slow SQL, lock waits, connections, and exporter compatibility | Standard metrics |
| `backup-disaster-recovery-and-data-migration` | Recommended | Recovery verification prior to archiving large tables, switching partitions, or retiring legacy backup tables | Standard PG ops |
| `supabase-postgres-best-practices` | Optional | Reference only for standard PG rules (unindexed FKs, RLS/View safety, connection pooling) | **Zero Supabase Cloud lock-in** |

---

## 3.5. Version Support Policy (Rolling Last Three Major Releases: PG 17 / PG 18 / PG 19)

This scenario and DBA toolchain follow a **rolling window of the three most recent major PostgreSQL releases** (currently **PG 17 / PG 18 / PG 19**; shifts to 18/19/20 upon PG 20 GA):

| Major Version | GA Date | Key Monitoring / Stat View Changes | `squawk` / Toolchain Alignment |
| :--- | :--- | :--- | :--- |
| **PG 17** (current `account` prod baseline `17.12`) | 2024-09 | Checkpoint stats moved from `pg_stat_bgwriter` to **`pg_stat_checkpointer`**; removed legacy columns like `checkpoints_timed` | `.squawk.toml` `pg-version = "17.0"`; `postgres_exporter` must support PG17 views |
| **PG 18** (target upgrade / compat matrix) | 2025-09 | Added `num_done`, `slru_written`, etc. to `pg_stat_checkpointer`; async I/O and stats enhancements | Set upgraded repos' `.squawk.toml` to `"18.0"`; add PG18 to CI matrix |
| **PG 19** (latest major / forward compat) | 2026-11 | Enhanced lock statistics and autovacuum metric views | Track latest `postgres_exporter` / `postgres-mcp` / `squawk` support for PG19 |

- **Local verification tip**: Keep `postgresql@17` to reproduce production, and install `postgresql@18` / `postgresql@19` via Homebrew or isolated containers to run the three-version regression matrix.

---

## 4. Seven-Dimension Scenario Configuration Contract

- **Knowledge Bases (`knowledgeBases`)**: `pg-dba-audit-matrix` (this tool matrix), `pg-incident-case-archive` (`pg-advisory-lock-pileup-and-dba-audit` postmortem), `deja-pg-waivers` (`/deja` waivers and historical baselines).
- **Automations (`automations`)**: Weekly read-only health snapshot (`30 2 * * 1`, `read-only`); PR new-migration diff-only Squawk/SQLFluff (`manual`, `read-only`); `DROP INDEX CONCURRENTLY` / `VACUUM` / parameter tuning human approval gate (`human-gated`).
- **MCP (`mcpServices`)**: `postgres-mcp` (`stdio://uvx postgres-mcp --access-mode=restricted`, `PG_READONLY_REPLICA_DSN`, `readOnly: true`, `required: false`) + `github-mcp` (`readOnly: true`, `required: true`).
- **Offline degradation**: When `postgres-mcp` is offline or direct connections are unavailable, automatically degrade to read-only `psql` inspection scripts + `pgBadger` log parsing + `PEV2` plan review + local `Squawk`/`SQLFluff` CLI.

---

## 5. Non-Negotiable Security Guardrails

1. **Never use superuser or write roles for AI audits**: Enforce a dedicated read-only role, a read replica where available, and `statement_timeout = '10s'`.
2. **Zero business row data in outputs**: Collect only table/index names, estimated row counts, byte sizes, scan counts, lock PIDs, and redacted SQL fingerprints.
3. **Human gate required for index drops, table drops, partitioning, and tuning**: `idx_scan = 0` with `stats_reset >= 30d` identifies candidates only; verify application code and at least one full billing cycle before running `DROP INDEX CONCURRENTLY`.
4. **Never alter already-deployed historical migrations**: Fix functions/indexes strictly via new versioned migrations (`> cutoff`) and re-verify the schema manifest SHA-256.
