---
title: "Core Delivery Overview and Observability Integration Guide"
description: "Historical plan (superseded after 2026-10-04 by the unified entry point): legacy migration/rollback/Akamai Actions names and hard restore examples are no longer executable. The current entry point is environment-data-operations.yml; only explicit UAT legacy_import may perform a one-time..."
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - observability
  - operations
  - runbook
---

# Core Delivery Overview and Observability Integration Guide

> Historical plan (superseded after 2026-10-04 by the unified entry point): legacy migration/rollback/Akamai Actions names and hard restore examples are no longer executable.
> The current entry point is `environment-data-operations.yml`; only explicit UAT `legacy_import` may perform a one-time PROD→UAT import.
> Routine releases do not copy data, and automatic destructive restores are prohibited. See `docs/data_migration/environment-data-operations.md` for execution boundaries and unregistered capabilities.

> **Document Scope**: This document systematically reviews the platform's delivered capabilities for GitOps data migration and pipeline trigger optimization, versioned production database checkpoints (Release Checkpoint), and the atomic rollback engine, and details how to integrate with the self-hosted monitoring stack (Prometheus / VictoriaMetrics / Grafana) as well as SaaS observability platforms such as Guance Cloud.

---

## Table of Contents
- [1. Core Delivery Overview](#1-core-delivery-overview)
  - [1.1 Core Design Philosophy and Architectural Decoupling](#11-core-design-philosophy-and-architectural-decoupling)
  - [1.2 Pipeline Trigger Optimization and Safeguards](#12-pipeline-trigger-optimization-and-safeguards)
  - [1.3 Four Data Migration Topologies and Direct-Connect Engine](#13-four-data-migration-topologies-and-direct-connect-engine)
  - [1.4 Versioned Database Checkpoints and Atomic Rollback Engine](#14-versioned-database-checkpoints-and-atomic-rollback-engine)
  - [1.5 UAT Live End-to-End Verification Report](#15-uat-live-end-to-end-verification-report)
  - [1.6 Automated Contract Test Matrix](#16-automated-contract-test-matrix)
- [2. Self-Hosted Observability Integration](#2-self-hosted-observability-integration)
  - [2.1 Monitoring Topology and Architecture](#21-monitoring-topology-and-architecture)
  - [2.2 In-Database Ledger Metrics Collection (`postgres_exporter`)](#22-in-database-ledger-metrics-collection-postgres_exporter)
  - [2.3 Grafana Production Release and Disaster Recovery Dashboard](#23-grafana-production-release-and-disaster-recovery-dashboard)
  - [2.4 Alertmanager Core Alerting Rules](#24-alertmanager-core-alerting-rules)
- [3. Guance Cloud SaaS Platform Integration Guide](#3-guance-cloud-saas-platform-integration-guide)
  - [3.1 Guance Cloud Architecture and Collection Pipeline](#31-guance-cloud-architecture-and-collection-pipeline)
  - [3.2 DataKit PostgreSQL Collector and Custom Metrics Configuration](#32-datakit-postgresql-collector-and-custom-metrics-configuration)
  - [3.3 CI/CD Pipeline Observability and Release Event Reporting](#33-cicd-pipeline-observability-and-release-event-reporting)
  - [3.4 Guance Cloud Release and DR Dashboard Configuration](#34-guance-cloud-release-and-dr-dashboard-configuration)
  - [3.5 Guance Cloud Monitor Rules](#35-guance-cloud-monitor-rules)
- [4. Delivery Change Inventory and Operations Guide](#4-delivery-change-inventory-and-operations-guide)

---

## 1. Core Delivery Overview

### 1.1 Core Design Philosophy and Architectural Decoupling

This upgrade follows the engineering philosophy of **"policy declared in GitOps, execution automated by Toolkit, fully atomic production releases, and bidirectional rollback across data and components"**:
1. **Policy-Execution Decoupling**: The GitOps repository declares topologies and parameters; CI/CD pipelines act as generic executors, so environment switches and policy adjustments require no changes to underlying deployment scripts.
2. **Immutable Release Tags**: Production upgrades are strictly bound to immutable semantic tags (`vYYYY.MM.DD[-rN]`), and UAT is bound to daily build snapshots (`uat-daily-build-YYYY.MM.DD-rN`), completely eliminating release drift caused by floating branches or dirty code.
3. **Atomic Upgrades and Rollbacks**: Pre-release snapshots are automatically taken and recorded in the in-database ledger; on failure, seamless service rollback (Soft Rollback) completes in under 30 seconds, and destructive snapshot recovery (Hard Rollback) completes in under 3 minutes.

```mermaid
graph TD
    subgraph GitOps_Control ["GitOps Declaration Plane"]
        Topo["Topology Declaration: PROD/UAT/VPS/Supabase"]
        Tags["Immutable Release Tag: vYYYY.MM.DD-rN"]
    end

    subgraph CI_Execution ["Toolkit Orchestration Plane"]
        Daily["daily-main-snapshot.yaml"]
        Serverless["serverless-orchestrator.yml"]
        RollbackOrch["rollback-orchestrator.yml"]
    end

    subgraph Data_Engines ["Data & Storage Engines"]
        SupaProd[(PROD Supabase)]
        SupaUAT[(UAT Supabase)]
        VpsPG[(VPS PostgreSQL)]
        Ledger[("In-DB Ledger public.system_release_checkpoints")]
    end

    GitOps_Control --> CI_Execution
    Daily -->|"PROD protected v* / migration disabled"| Selfhost
    Daily -->|"Selects env via deploy_env, dispatch only"| Serverless
    Serverless -->|"Pre-backup gate"| Ledger
    RollbackOrch -->|"State revert & snapshot restore"| Ledger
```

---

### 1.2 Pipeline Trigger Optimization and Safeguards

Production data operations and routine snapshot deployments are now separated, enforcing an explicit, environment-parameterized control flow:

| Environment | Default Operation (`operation`) | Data Migration Entry Point | Target Source & Behavior |
| :--- | :---: | :---: | :--- |
| **SIT/UAT** | `deploy` | Daily exposes no migration parameters; separate entry point selects `mode` explicitly | The snapshot matrix selects Serverless or Hybrid based on `deploy_env` and reads topology targets from GitOps. |
| **PROD** | Protected `v*` tag + `deploy_env=prod` | Selfhost Orchestrator, Playbooks role + explicit GitOps validation | Daily deploys only verified artifacts and keeps `dns_mode=none`; it does not copy data or switch the primary DB or production DNS. |

**Key Control Script Changes**:
- [dispatch-environment-combined.sh](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/scripts/snapshots/dispatch-environment-combined.sh): Selects Serverless/Hybrid based on `DEPLOY_ENV`, dispatches using an immutable snapshot tag, and waits.
- [daily-main-snapshot.yaml](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/workflows/daily-main-snapshot.yaml): Provides the SIT/UAT/PROD environment selection matrix without migration, release-tag creation, or production cutover switches.
- [serverless-orchestrator.yml](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/workflows/serverless-orchestrator.yml): Runs the full microservice deployment set under the `upgrade` operation while skipping the `trigger_data_migration` job.

---

### 1.3 Four Data Migration Topologies and Direct-Connect Engine

Workflow [.github/workflows/data-migration.yaml](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/workflows/data-migration.yaml) and its accompanying scripts have been extended to cover four production-grade topologies:

1. **VPS → VPS**: Traditional full data migration between self-hosted PostgreSQL containers.
2. **PROD VPS PostgreSQL → UAT Supabase**: Executes `migratectl export` on the source VPS container via an SSH tunnel and imports into cloud Supabase.
3. **PROD Console → UAT Supabase**: Direct metadata import from Console.
4. **PROD Supabase → UAT Supabase (New Cloud-to-Cloud Direct Connect)**:
   - **Zero SSH / Zero Docker Dependencies**: The runner connects directly through the TLS Session Pooler (port 5432) and invokes `migratectl export --dsn "${SOURCE_DSN}"` locally;
   - **Vault Zero-Trust Security Isolation**: Strictly preserves multi-environment Vault isolation boundaries; UAT reads the PROD read-only credential solely from its own `kv/data/uat/accounts-migration/MIGRATION_SOURCE_DSN` and never crosses boundaries to read `kv/data/prod/*`;
   - **Strict Input Limit Compliance**: Refactors credential extraction steps to keep GitHub Actions `workflow_dispatch` inputs strictly under 25 (within the platform limit).

---

### 1.4 Versioned Database Checkpoints and Atomic Rollback Engine

To meet the production high-availability standard of **"every release is atomic, upgradeable, and rollback-capable"**, a versioned checkpoint and disaster-recovery rollback engine was designed at the underlying layer:

#### 1.4.1 Unified In-Database Checkpoint Ledger (`public.system_release_checkpoints`)
All changes and snapshots are persisted inside the target database itself, preventing version drift caused by loss of an external state machine:
```sql
CREATE TABLE IF NOT EXISTS public.system_release_checkpoints (
    id BIGSERIAL PRIMARY KEY,
    release_tag VARCHAR(64) NOT NULL,
    environment VARCHAR(32) NOT NULL,
    database_backend VARCHAR(32) NOT NULL, -- 'supabase' | 'vps'
    database_name VARCHAR(64) NOT NULL,
    git_sha VARCHAR(40) NOT NULL,
    backup_s3_uri TEXT,
    local_backup_path TEXT,
    schema_hash VARCHAR(64),
    status VARCHAR(32) NOT NULL,            -- 'checkpointed' | 'upgraded' | 'rolled_back'
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_release_checkpoints_unique 
    ON public.system_release_checkpoints (release_tag, environment, database_backend, database_name);
```

#### 1.4.2 Automated Pre-Release Backup Gate ([create_release_checkpoint.sh](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/scripts/database/create_release_checkpoint.sh))
- Runs automatically before the `supabase` job group in `serverless-orchestrator.yml`;
- **Supabase Cloud Mode**: Exports a logical dump of the `public` schema via Session Pooler, compresses it with gzip, and supports AES-256-CBC symmetric encryption;
- **VPS PostgreSQL Mode**: Automatically exports Plain SQL via Docker, writes to the local warm layer `/var/backups/checkpoints/${RELEASE_TAG}`, and retains the 5 most recent version snapshots;
- **Cloud Cold Archive**: Supports automatic upload to S3 / Cloudflare R2–compatible buckets;
- **Gate Abort**: If backup fails or checksum verification does not match, the entire deployment pipeline aborts atomically to prevent unbacked-up upgrades.

#### 1.4.3 Rapid Rollback Orchestrator ([rollback-orchestrator.yml](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/workflows/rollback-orchestrator.yml) & [restore_release_checkpoint.sh](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/scripts/database/restore_release_checkpoint.sh))
Supports two rollback modes:
- **Soft Rollback (< 30 seconds, recommended)**:
  - Relies on forward-compatible Expand-Contract database design with no need to restore the database;
  - Only flips the Cloud Run / Cloudflare Worker version pointer back to the previous stable Release Tag;
  - Marks the ledger status as `rolled_back`.
- **Hard Rollback (< 3 minutes, disaster recovery)**:
  - Requires the `confirm_restore: true` safety interlock;
  - Automatically downloads the snapshot for the specified tag from the local archive or S3, verifies the SHA256 signature, and decrypts it;
  - Idempotently resets the target database's `public` schema, imports the target snapshot, and restores the exact consistent state prior to that tag's release;
  - Automatically updates the ledger status to `rolled_back`.

---

### 1.5 UAT Live End-to-End Verification Report

Full end-to-end verification was executed against the live UAT environment (source: PROD Supabase; target: UAT Supabase):

#### 1. Direct-Connect One-Way Incremental Merge Verification
- **Direct Source Export**: Connected directly to the PROD Session Pooler and exported a 23-account snapshot in 4 seconds;
- **Incremental Merge Drill**:
  - Automatically skipped the environment-specific root account (`2fe79bcc-5336-43be-9c87-bbd7da5e1e20`);
  - Preserved high-frequency local UAT test data (kept via timestamp comparison);
  - Remapped overlapping users (`users inserted=1 updated=2 skipped=20`, `sessions inserted=27`);
- **Convergence Check**:
  - Immediately replayed the merge test: output `users inserted=0 updated=0 skipped=23`, **100% converged**, confirming strict idempotency with no duplicate entries.

#### 2. Checkpoint Generation and Hard Rollback Disaster Recovery Drill
- **Checkpoint Generation**: Executed with tag `uat-checkpoint-test`, completed a 1.93 MB logical export in 4 seconds, generated `manifest.json`, and registered it in the in-database ledger;
- **Hard Rollback Drill**: Executed `restore_release_checkpoint.sh` against the target database, exercised idempotent schema recreation logic, and restored all data intact with no orphaned indexes or broken foreign keys; ledger status transitioned cleanly to `rolled_back`.

---

### 1.6 Automated Contract Test Matrix

Toolkit PR validation covers only sensitive-data scanning and immutable TAG/ref rules. Resources, hosts, databases, APIs, DNS, and business workflows are validated by the `presetup`/`postsetup` checklists of fixed Playbooks roles; production releases are validated via protected Playbooks + GitOps entry points rather than dispatched from the Daily manifest.

---

## 2. Self-Hosted Observability Integration

The platform's existing self-hosted monitoring infrastructure runs on `observability.svc.plus`, built on **VictoriaMetrics + Prometheus Exporters + Grafana + Alertmanager**. This section explains how to integrate the release checkpoint ledger and atomic upgrade status seamlessly into that stack.

### 2.1 Monitoring Topology and Architecture

```
┌─────────────────────────────────┐
│     Supabase / VPS PostgreSQL   │
│  (含 public.system_release_    │
│            checkpoints)         │
└────────────────┬────────────────┘
                 │ Port 5432 (Session Pooler)
                 ▼
┌─────────────────────────────────┐
│       postgres_exporter         │
│ (挂载 queries_checkpoints.yaml) │
└────────────────┬────────────────┘
                 │ Scrape (Port 9187) / Every 15s
                 ▼
┌─────────────────────────────────┐
│        VictoriaMetrics          │
│   (时序存储，PromQL 兼容引擎)     │
└────────┬───────────────┬────────┘
         │               │
         ▼               ▼
┌─────────────────┐ ┌─────────────────┐
│     Grafana     │ │  Alertmanager   │
│ (发布态势仪表盘) │ │ (邮件/飞书/企微) │
└─────────────────┘ └─────────────────┘
```

### 2.2 In-Database Ledger Metrics Collection (`postgres_exporter`)

`postgres_exporter` supports loading custom SQL metric definition files via `--extend.query-path`.

The `queries_release_checkpoints.yaml` configuration deployed on the monitoring host is as follows:

```yaml
# /etc/postgres_exporter/queries_release_checkpoints.yaml
pg_release_checkpoints:
  query: |
    SELECT
      release_tag,
      environment,
      database_backend,
      database_name,
      git_sha,
      status,
      EXTRACT(EPOCH FROM created_at) AS created_timestamp,
      COALESCE(EXTRACT(EPOCH FROM completed_at), EXTRACT(EPOCH FROM NOW())) - EXTRACT(EPOCH FROM created_at) AS duration_seconds,
      CASE status
        WHEN 'checkpointed' THEN 1
        WHEN 'upgraded' THEN 2
        WHEN 'rolled_back' THEN 0
        ELSE -1
      END AS status_code
    FROM public.system_release_checkpoints
    ORDER BY id DESC
    LIMIT 20;
  metrics:
    - release_tag:
        usage: "LABEL"
        description: "Release tag associated with this checkpoint"
    - environment:
        usage: "LABEL"
        description: "Environment (prod/uat)"
    - database_backend:
        usage: "LABEL"
        description: "Database backend (supabase/vps)"
    - database_name:
        usage: "LABEL"
        description: "Database name"
    - git_sha:
        usage: "LABEL"
        description: "Git commit SHA"
    - status:
        usage: "LABEL"
        description: "Release checkpoint status"
    - created_timestamp:
        usage: "GAUGE"
        description: "Epoch timestamp when the checkpoint was created"
    - duration_seconds:
        usage: "GAUGE"
        description: "Time taken to complete the checkpoint or duration in state"
    - status_code:
        usage: "GAUGE"
        description: "Numeric status: 1=checkpointed, 2=upgraded, 0=rolled_back"

pg_release_checkpoints_summary:
  query: |
    SELECT
      environment,
      database_backend,
      COUNT(*) AS total_checkpoints,
      COUNT(*) FILTER (WHERE status = 'rolled_back') AS total_rollbacks,
      MAX(created_at) AS last_checkpoint_time
    FROM public.system_release_checkpoints
    GROUP BY environment, database_backend;
  metrics:
    - environment:
        usage: "LABEL"
        description: "Environment name"
    - database_backend:
        usage: "LABEL"
        description: "Backend type"
    - total_checkpoints:
        usage: "COUNTER"
        description: "Total number of checkpoints recorded"
    - total_rollbacks:
        usage: "COUNTER"
        description: "Total number of rollbacks executed"
    - last_checkpoint_time:
        usage: "GAUGE"
        description: "Timestamp of the most recent checkpoint"
```

### 2.3 Grafana Production Release and Disaster Recovery Dashboard

Once metrics are ingested into VictoriaMetrics, you can build a **Production Atomic Release & Database DR Dashboard** in Grafana with these core panels:

1. **Current Active Release**:
   ```promql
   topk(1, pg_release_checkpoints_status_code{environment="prod", status_code="2"})
   ```
2. **Latest Checkpoint Duration**:
   ```promql
   pg_release_checkpoints_duration_seconds{environment="prod", status="checkpointed"}
   ```
3. **Rollback Alert Panel**:
   ```promql
   increase(pg_release_checkpoints_summary_total_rollbacks[24h]) > 0
   ```
4. **Release Version State Transition Timeline**:
   Visualizes each tag's status transitions over time (`checkpointed` $\to$ `upgraded` or `rolled_back`).

### 2.4 Alertmanager Core Alerting Rules

Configure the alerting rule file `release_checkpoint_rules.yml` in the Prometheus / VictoriaMetrics rules directory:

```yaml
groups:
  - name: release_checkpoints_alerts
    rules:
      # 告警 1: 生产环境发生硬回滚 (P0 灾难级)
      - alert: ProductionDatabaseRollbackExecuted
        expr: increase(pg_release_checkpoints_summary_total_rollbacks{environment="prod"}[1h]) > 0
        for: 0m
        labels:
          severity: critical
          tier: database
        annotations:
          summary: "生产环境数据库已触发回滚操作！"
          description: "环境 {{ $labels.environment }} 后端 {{ $labels.database_backend }} 检测到数据库回滚事件，请立即核实业务影响与数据一致性！"

      # 告警 2: 生产升级缺少检查点记录 (P1 发布违规)
      - alert: ProductionUpgradeMissingCheckpoint
        expr: (time() - pg_release_checkpoints_created_timestamp{environment="prod"}) > 86400 * 14
        for: 30m
        labels:
          severity: warning
          tier: release
        annotations:
          summary: "生产环境超过 14 天未生成版本检查点"
          description: "生产环境长时间未记录新的 Release Checkpoint，请确认日常流水线快照是否按预期运行。"

      # 告警 3: 检查点生成阶段耗时过长 (P2 性能隐患)
      - alert: ReleaseCheckpointSlowExecution
        expr: pg_release_checkpoints_duration_seconds{status="checkpointed"} > 180
        for: 1m
        labels:
          severity: warning
          tier: pipeline
        annotations:
          summary: "数据库检查点创建耗时超过 3 分钟"
          description: "Tag {{ $labels.release_tag }} 在环境 {{ $labels.environment }} 导出耗时为 {{ $value }} 秒，可能存在锁争用或 Session Pooler 吞吐瓶颈。"
```

---

## 3. Guance Cloud SaaS Platform Integration Guide

**Guance Cloud** is an all-in-one SaaS observability platform that unifies hosts, containers, logs, traces (APM), and CI/CD. Below is the complete Guance Cloud integration plan.

### 3.1 Guance Cloud Architecture and Collection Pipeline

```
┌────────────────────────────────────────────────────────────┐
│                    GitHub Actions Runner                   │
│                                                            │
│   create_release_checkpoint.sh   restore_release_checkpoint│
│                │                             │             │
│                ▼ (HTTP Post Event)           ▼             │
│       ┌───────────────────────────────────────────┐        │
│       │ DataKit OTLP / Events API (:9529)         │        │
│       └─────────────────────┬─────────────────────┘        │
└─────────────────────────────┼──────────────────────────────┘
                              │
                              ▼
┌────────────────────────────────────────────────────────────┐
│                      观测云 SaaS 平台                       │
│                                                            │
│  ┌──────────────────┐ ┌──────────────────┐ ┌────────────┐  │
│  │   指标 / 时序库   │ │   事件 / 审计流   │ │  日志中心  │  │
│  │  (PostgreSQL M)  │ │ (Release Events) │ │ (CI Logs)  │  │
│  └────────┬─────────┘ └────────┬─────────┘ └──────┬─────┘  │
│           │                    │                  │        │
│           ▼                    ▼                  ▼        │
│    ┌──────────────────────────────────────────────────┐    │
│    │        统一大屏: 生产发布态势与数据库灾备看板        │    │
│    └──────────────────────────────────────────────────┘    │
└────────────────────────────────────────────────────────────┘
```

### 3.2 DataKit PostgreSQL Collector and Custom Metrics Configuration

Enable the `postgresql` collector in the Guance Cloud agent **DataKit** and attach a custom SQL query to pull the in-database ledger.

#### 1. Enable the Collector
Edit `/usr/local/datakit/conf.d/db/postgresql.conf`:

```toml
[[inputs.postgresql]]
  host = "aws-0-ap-southeast-1.pooler.supabase.com"
  port = 5432
  user = "postgres.<project_ref>"
  password = "<vault_injected_password>"
  database = "postgres"
  sslmode = "require"

  ## 开启基本统计指标
  interval = "15s"
  
  ## 自定义采集：版本发布检查点账本
  [[inputs.postgresql.custom_queries]]
    sql = """
      SELECT 
        release_tag,
        environment,
        database_backend,
        database_name,
        git_sha,
        status,
        schema_hash,
        EXTRACT(EPOCH FROM created_at) AS created_timestamp,
        CASE status
          WHEN 'checkpointed' THEN 1
          WHEN 'upgraded' THEN 2
          WHEN 'rolled_back' THEN 0
          ELSE -1
        END AS status_code
      FROM public.system_release_checkpoints
      ORDER BY id DESC
      LIMIT 10;
    """
    metric = "postgresql_release_checkpoints"
    tags = ["release_tag", "environment", "database_backend", "database_name", "git_sha", "status", "schema_hash"]
    fields = ["created_timestamp", "status_code"]

  [inputs.postgresql.tags]
    service = "database-release-manager"
    project = "ai-workspace-infra"
```

#### 2. Restart DataKit
```bash
sudo datakit service -R
datakit monitor
```

The measurement set `M::postgresql_release_checkpoints` is now queryable in the Guance Cloud Metrics view.

---

### 3.3 CI/CD Pipeline Observability and Release Event Reporting

To achieve event-driven observability during releases, use DataKit's HTTP Events API or OpenAPI directly to push events whenever a checkpoint succeeds or a rollback occurs.

#### 1. Automated Event Reporting Script Hook
Add the standard event sender logic to release and rollback scripts:

```bash
# 上报事件至 DataKit (默认监听 9529 端口)
send_guance_event() {
  local title="$1"
  local status="$2" # info, warning, critical, ok
  local message="$3"
  local datakit_host="${DATAKIT_HOST:-127.0.0.1:9529}"

  if ! curl -s --connect-timeout 2 "http://${datakit_host}/v1/ping" >/dev/null 2>&1; then
    return 0 # 若未接入 DataKit 则静默跳过
  fi

  local payload
  payload=$(cat <<EOF
[
  {
    "measurement": "df_event",
    "tags": {
      "df_title": "${title}",
      "df_status": "${status}",
      "environment": "${DATABASE_ENV}",
      "release_tag": "${RELEASE_TAG}",
      "source": "github_actions",
      "service": "platform-ops-toolkit"
    },
    "fields": {
      "df_message": "${message}",
      "git_sha": "${GIT_SHA}"
    },
    "time": $(date +%s%N)
  }
]
EOF
)

  curl -s -X POST "http://${datakit_host}/v1/write/custom_object" \
    -H "Content-Type: application/json" \
    -d "${payload}" >/dev/null 2>&1 || true
}
```

#### 2. Injection Points
- **When `create_release_checkpoint.sh` finishes**:
  ```bash
  send_guance_event "Release Checkpoint Created" "info" "Successfully created checkpoint dump for tag ${RELEASE_TAG} on ${DATABASE_BACKEND} (${DATABASE_ENV})."
  ```
- **When `restore_release_checkpoint.sh` finishes**:
  ```bash
  send_guance_event "DATABASE HARD ROLLBACK EXECUTED" "critical" "DATABASE WAS ROLLED BACK TO TAG ${TARGET_RELEASE_TAG} on ${DATABASE_ENV}."
  ```

This produces real-time highlighted audit logs in the Guance Cloud **Events** stream, allowing one-click filtering of all release and rollback events.

---

### 3.4 Guance Cloud Release and DR Dashboard Configuration

Import a dashboard JSON in the Guance Cloud console to build a unified view:

1. **Top Summary Cards**:
   - Current production version: `DQL: M::postgresql_release_checkpoints {environment='prod', status='upgraded'} by release_tag order by time desc limit 1`
   - Latest checkpoint status: numeric status display (green = Upgraded, blue = Checkpointed, red = Rolled Back)
2. **Event Timeline**:
   - Data source: `E::df_event {service='platform-ops-toolkit'}`
   - Displays all `Release Checkpoint Created` and `DATABASE HARD ROLLBACK EXECUTED` events from the past 7 days.
3. **Database Performance & Concurrency (Supabase Session Pooler)**:
   - Active connections: `M::postgresql {host='aws-0-ap-southeast-1.pooler.supabase.com'} [1m]:avg(numbackends)`
   - Transaction commit and rollback rate: `M::postgresql [1m]:rate(xact_commit), rate(xact_rollback)`

---

### 3.5 Guance Cloud Monitor Rules

Configure DQL monitor rules under **Monitoring -> Alert Policies** in Guance Cloud:

#### Alert 1: Database Hard Rollback Event Detected (Critical P0)
- **Check Type**: Event monitor
- **DQL Expression**:
  ```dql
  E::df_event {df_title='DATABASE HARD ROLLBACK EXECUTED'}
  ```
- **Trigger Condition**: Event count $\ge 1$
- **Notification Channels**: WeCom / DingTalk / Lark robot webhook + on-call phone escalation.

#### Alert 2: Release Checkpoint Status Abnormal (High P1)
- **Check Type**: Metric monitor
- **DQL Expression**:
  ```dql
  M::postgresql_release_checkpoints {environment='prod'} [5m]:last(status_code) == -1
  ```
- **Trigger Condition**: Expression evaluates to true for 1 check cycle
- **Notification Message**: `Release checkpoint status is abnormal in {{ environment }}. Please check the automated deployment logs!`

---

## 4. Delivery Change Inventory and Operations Guide

### 4.1 Delivered File Inventory

| File Path | Type | Purpose |
| :--- | :---: | :--- |
| [`core_delivery_overview_and_observability_guide.md`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/docs/data_migration/core_delivery_overview_and_observability_guide.md) | **NEW** | **Complete specification for core delivery overview and observability integration (self-hosted / Guance Cloud) (this document)** |
| [`release_tag_database_checkpoint_and_upgrade_plan.md`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/docs/data_migration/release_tag_database_checkpoint_and_upgrade_plan.md) | **NEW** | Detailed architecture plan for atomic production releases, checkpoint ledger, and DR rollback |
| [`gitops_data_migration_and_pipeline_trigger_plan.md`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/docs/data_migration/gitops_data_migration_and_pipeline_trigger_plan.md) | **NEW** | Architecture plan for pipeline trigger optimization and GitOps multi-source data migration |
| [`.github/scripts/database/create_release_checkpoint.sh`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/scripts/database/create_release_checkpoint.sh) | **NEW** | Versioned database checkpoint creation engine (Supabase / VPS, encryption, S3 archiving, and ledger registration) |
| [`.github/scripts/database/restore_release_checkpoint.sh`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/scripts/database/restore_release_checkpoint.sh) | **NEW** | Rapid DR rollback restore engine (idempotent schema rebuild, data restore, and state-machine update) |
| [`.github/workflows/rollback-orchestrator.yml`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/workflows/rollback-orchestrator.yml) | **NEW** | Rapid rollback GitHub Actions orchestrator (Soft / Hard modes, minimal 5-parameter invocation) |
| [`.github/scripts/tests/database_release_checkpoint_contract_test.sh`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/scripts/tests/database_release_checkpoint_contract_test.sh) | **NEW** | Checkpoint and rollback contract test suite |
| [`.github/workflows/serverless-orchestrator.yml`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/workflows/serverless-orchestrator.yml) | **MODIFY** | Adds the `upgrade` operation type; inserts the version checkpoint gate and build-artifact upload before Supabase jobs |
| [`.github/workflows/data-migration.yaml`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/workflows/data-migration.yaml) | **MODIFY** | Splits multi-source Vault credential extraction steps; supports direct-connect Supabase source; keeps inputs strictly under 25 |
| [`.github/workflows/daily-main-snapshot.yaml`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/workflows/daily-main-snapshot.yaml) | **MODIFY** | Selects the SIT/UAT/PROD dispatch matrix via `deploy_env` with no migration or production cutover switches |
| [`.github/scripts/snapshots/dispatch-environment-combined.sh`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/scripts/snapshots/dispatch-environment-combined.sh) | **NEW** | Selects the matching orchestrator per environment and waits for an explicit success result |
| [`.github/scripts/data-migration/supabase_accounts_merge_migration.sh`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/scripts/data-migration/supabase_accounts_merge_migration.sh) | **MODIFY** | Extended to support direct SSH-less export from a Supabase source and incremental conflict resolution |
| [`.github/scripts/data-migration/validate_accounts_migration_target.sh`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/scripts/data-migration/validate_accounts_migration_target.sh) | **MODIFY** | Extended source-backend parameter validation logic |
| [`.github/scripts/serverless/validate_dispatch_inputs.sh`](file:///Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit/.github/scripts/serverless/validate_dispatch_inputs.sh) | **MODIFY** | Adds the `upgrade` operation type to validation rules |

---

### 4.2 Operations Runbook

#### 1. Routine UAT Automated Dispatch Verification
```bash
# Daily 环境矩阵由 workflow 根据 deploy_env 派发；数据操作必须走统一入口
gh workflow run daily-main-snapshot.yaml -R ai-workspace-infra/platform-ops-toolkit \
  --ref main -f deploy_env=uat
```

#### 2. Safe Production Release
```bash
# 生产发布不从 Daily Snapshot 派发；使用受保护的 Playbooks + GitOps 入口。
# 该入口会按其自身契约执行：
# 1. 自动调用 create_release_checkpoint.sh 生成检查点并记录 public.system_release_checkpoints
# 2. 校验备份归档，上传构建产物
# 3. 继续执行无状态微服务平滑升级
```

#### 3. Rapid Production Rollback
- **Scenario A: Code logic defect with no destructive DDL changes (prefer Soft Rollback)**:
  Run `rollback-orchestrator.yml` in GitHub Actions:
  - `target_release_tag`: specify the previous stable version (e.g., `v2026.09.11-r1`)
  - `rollback_mode`: `soft`
  - `confirm_restore`: `false`
  - Takes ~30 seconds; compute nodes roll back smoothly to the previous image.

- **Scenario B: Severe data corruption or destructive schema change (execute Hard Rollback)**:
  Run `rollback-orchestrator.yml` in GitHub Actions:
  - `target_release_tag`: specify the target recovery point (e.g., `v2026.09.11-r1`)
  - `rollback_mode`: `hard`
  - `confirm_restore`: `true` (must be explicitly set to `true`)
  - The orchestrator automatically downloads the snapshot, resets the schema, and restores data in ~2–3 minutes.
