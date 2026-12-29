---
title: "Scenario Whitepaper (data): Multi-Format File Cleaning & Reconciliation (data-reconciliation-clean)"
description: "Reference technical whitepaper for XWorkmate's 5th curated AgentTeams scenario: centered on read-only source isolation and idempotent script generation, a Parser -> Normalizer -> Reconciler trio handles CSV/JSON/log deduplication, schema normalization, discrepancy auditing, and reproducible delivery."
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-scenario-data-data-reconciliation-clean
status: published
tags:
- xworkmate
- agent-teams
- data
- reconciliation
- data-cleaning
- python-shell
- postgresql
- whitepaper
---

# Scenario Whitepaper (`data`): Multi-Format File Cleaning & Reconciliation (`data-reconciliation-clean`)

> [!NOTE]
> This document is the reference technical whitepaper for **XWorkmate's 5th curated AgentTeams scenario (merged into the catalog implementation)** under the **`data` (Data)** category.
> The scenario adheres to **non-destructive processing and deterministic reproducibility**: the source data directory is strictly read-only (`readOnly: true`), and all cleaned outputs, discrepancy reports, and idempotent scripts are written to a separate staging directory so agents can never modify or corrupt raw bills or logs in place.

---

## 1. Background and Scenario Positioning

When handling multi-cloud bills, payment ledgers, exported spreadsheets, or heterogeneous service logs, engineering and operations teams routinely hit three pain points:

1. **Mixed formats and inconsistent schemas**: A single reconciliation batch often combines UTF-8/GBK CSVs, nested JSON, semi-structured text logs, and mixed-timezone timestamps with inconsistent field names, currency precision, and primary key formats.
2. **Irreproducible manual edits that risk corrupting sources**: Ad-hoc spreadsheet edits or one-off shell commands cannot be replayed when rules change and can accidentally overwrite raw exports.
3. **High effort to spot discrepancies**: Duplicate entries, missing rows, rounding drift, and cross-source total mismatches require row-by-row cross-checking that is slow and error-prone by hand.

`data-reconciliation-clean` captures this workflow as a **non-destructive Parser -> Normalizer -> Reconciler 3-Bot pipeline**, emitting both ready-to-use datasets and idempotent, reproducible Python/Shell scripts plus SQL/schema documentation.

---

## 2. Scenario Metadata (`AgentTeamScenarioTemplate` Contract)

| Field | Code Implementation Value |
| :--- | :--- |
| `id` | `data-reconciliation-clean` |
| `category` | `data` (English: `Data` / Chinese: `数据对账`) |
| `badgeZh` / `badgeEn` | `数据对账` / `Data Clean` |
| `titleZh` | `多格式文件清洗 & 账单/日志对账` |
| `titleEn` | `Multi-Format File Cleaning & Reconciliation` |
| `summaryZh` | Batch-parses CSV/JSON/logs/reports, deduplicates, normalizes schemas, flags anomalies, and generates reproducible scripts (Chinese UI copy configured in catalog). |
| `summaryEn` | `Parse CSV/JSON/logs in batch, deduplicate and normalize schemas, flag discrepancies, and emit deterministic scripts.` |
| `deliverableZh` | Normalized dataset (CSV/JSON) + discrepancy report + reproducible cleaning script (Chinese UI copy configured in catalog). |
| `deliverableEn` | `Normalized Dataset (CSV/JSON) + Discrepancy Report + Cleaning Script` |
| `hasHumanGate` | `false` (non-destructive safety enforced via read-only source isolation and separate output directory) |

---

## 3. Three-Bot Collaboration Topology and Boundaries

```mermaid
flowchart LR
    Source["workspace-data (Read-Only Source Directory)"] -. "Read-only scan" .-> Parser["1. parser (Extract · Schema & Missingness Profiling)"]
    Parser --> Normalizer["2. normalizer (Schema · Idempotent Cleaning Script)"]
    Normalizer --> Reconciler["3. reconciler (Audit · Duplicates & Discrepancy Check)"]
    Reconciler --> Output["staging-output (Normalized CSV/JSON + Report + Script)"]
```

### Role Responsibilities and Permission Boundaries

| Role ID | Label (EN) | Permission Boundary | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| `parser` | `Parser (Extract)` | **Strictly read-only** | Scans CSV, JSON, and log samples inside the target directory; identifies character encodings, delimiters, nested structures, field mapping dictionaries, and null/dirty-data patterns; emits a structured schema diagnostic report. |
| `normalizer` | `Normalizer (Schema)` | **Writes to `staging-output` only** | Writes an idempotent, re-runnable cleaning script (Python/Shell) based on `parser`'s findings; standardizes timestamps (UTC/ISO-8601), currency units, and primary key IDs; writes normalized CSV/JSON to `staging-output`. |
| `reconciler` | `Reconciler (Audit)` | **Read-only source + writes report** | Cross-checks source line items against summary totals; flags duplicate records, missing rows, amount/count variances, and threshold-breaching rows; updates the task board and outputs actionable remediation suggestions. |

> [!IMPORTANT]
> **Non-destructive operation redline**: `workspace-data` is strictly enforced as `readOnly: true`. No role may perform in-place edits, deletions, or renames inside the source directory. Re-running the generated cleaning script must yield identical idempotent output.

---

## 4. Dependency Bill: Plugins (Open-Source/Free-First)

Every default and recommended plugin is open source so sensitive bills and logs can be processed completely offline without uploading raw records to third-party commercial cloud cleaners.

### 4.1 Core and Recommended Plugins

| Plugin Name | Role | Flag | License & Attribution | Upstream / Distro Repo | Runtime Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `@nanmicoder/dsh-agent-teams` | 3-Bot scheduling and thread-isolation board | `required: true` | **MIT** · `Copyright (c) 2026 Relakkes (NanmiCoder)` | https://github.com/NanmiCoder/dsh-agent-teams (Distro: https://github.com/ai-workspace-lab/dsh-agent-teams) | Open source and free; bundled with XWorkmate |
| `@linxin666/dsh-client-ui-task-board` | Sidebar multi-column reconciliation task board and batch tracking | Recommended (`recommendedPlugins`) | **Apache-2.0** · `zhu1090093659 / linxin666` | https://github.com/zhu1090093659/dsh-web (Distro: https://github.com/ai-workspace-lab/dsh-client-ui-task-board) | Open source and free; bundled with XWorkmate for tracking parse/clean/audit subtasks per batch |

---

## 5. Dependency Bill: Skills List

| Skill Name | Role & Responsibilities | Flag | License & Owner | Upstream URL / Status |
| :--- | :--- | :--- | :--- | :--- |
| `python-shell` | Standardizes input contracts, argument validation, error handling, and exit codes for Python CLI and Shell cleaning scripts | `required: true` | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/development-standards/python-shell`) · Open-sourced |
| `data-autocleaning` | Best practices for automated data quality checks, schema mapping, deduplication, and anomaly cleaning | Recommended (`requiredSkills`) | **Apache-2.0** · `Google LLC` | Data Agent Kit (`dak`) ecosystem plugin · Open source and free |
| `postgresql-development` | Safe transactions, indexes, and query standards when loading reconciliation results or verifying totals in SQL | Recommended (`requiredSkills`) | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/development-standards/postgresql-development`) · Open-sourced |

---

## 6. Workspace Bindings and 7-Dimension Configuration Contract

### 6.1 Bound Workspaces (`workspaces`)

| Workspace ID | Role Label | Path Hint (`pathHint`) | Isolation Mode (`role`) | Read-Only (`readOnly`) |
| :--- | :--- | :--- | :--- | :---: |
| `workspace-data` | `Read-Only Source Data` | `workspace-data` | `primary` | `true` |
| `staging-output` | `Normalized Output` | `staging-output` | `worktree` | `false` |

### 6.2 Seven-Dimension Config Details (`CURATED_SCENARIO_CONFIG_DIMENSIONS['data-reconciliation-clean']`)

| Dimension | Config Item ID | Notes & Contract |
| :--- | :--- | :--- |
| **1. Knowledge Bases (`knowledgeBases`)** | `reconcile-schema-dict` | Billing and log field mapping dictionary (`sourceHint: workspace-data/schemas`, `scope: local`, `readOnly: true`) |
| **2. Automations (`automations`)** | `batch-reconcile-run` | Per-batch non-destructive cleaning and reconciliation (`schedule: manual`, `owner: xworkmate`, `mode: read-only`) |
| **3. Task Ingestions (`taskIngestions`)** | `local-csv-json-drop` | Local CSV / JSON / log drop directory ingestion (`source: workspace-data`, `triggerType: manual`) |
| **4. Skills (`requiredSkills`)** | — | See Section 5 (`python-shell` required; `data-autocleaning` and `postgresql-development` recommended) |
| **5. MCP Services (`mcpServices`)** | `dsh-task-board-mcp` | Task Board reconciliation panel endpoint (`endpoint: dsh-client-ui-task-board`, `readOnly: false`) |
| **6. Message Channels (`messageChannels`)** | `dsh-data-audit` | XWorkmate discrepancy report output channel (`provider: dsh`, `target: staging-output`) |
| **7. Collaboration Topology (`collaboration`)** | Orchestration & isolation policy | `Parser (read-only scan) -> Normalizer (idempotent script) -> Reconciler (discrepancy audit)`; enables `threadIsolation: true` to isolate context and outputs per batch. |

---

## 7. Reusable Launch Prompt Templates (EN / ZH)

The template below matches `data-reconciliation-clean` in `CURATED_AGENT_TEAM_SCENARIOS` and can be launched with one click from XWorkmate:

* **English launch prompt (`promptEn`)**:
  > Launch the "Multi-Format File Cleaning & Reconciliation" AgentTeams workflow (non-destructive; never overwrite input files):
  > 1. Parser: inspect target CSV/JSON/log samples and document schema variations and missing values;
  > 2. Normalizer: produce an idempotent cleaning script and normalized output artifacts;
  > 3. Reconciler: cross-check totals, flag duplicates and anomalies, and emit a structured reconciliation report.

* **Chinese launch prompt (`promptZh`)** — equivalent structured instructions stored in the catalog for Chinese-locale UI launches:
  1. `Parser`: scan user-specified CSV/JSON/log samples and summarize field schemas, encodings, and missing-value patterns;
  2. `Normalizer`: write an idempotent cleaning script, unify timestamp/currency/ID formats, and emit normalized output files;
  3. `Reconciler`: cross-check line items against summary totals, list duplicates, amount/count variances, and emit remediation suggestions.

---

## 8. Acceptance Gates and Security Guardrails

1. **Zero source-file tampering**: After reconciliation finishes, compare SHA-256 checksums and mtimes of all files in `workspace-data` against pre-run values; they must match identically.
2. **Script idempotency gate**: Running `normalizer`'s cleaning script twice consecutively on the same input set must yield identical row counts, column ordering, and amount totals with no duplicate appends.
3. **Auditable discrepancy gate**: `reconciler`'s discrepancy report must cite exact sample row numbers/primary keys, source values, target values, and variance formulas — never vague assertions that everything matched.
4. **Local data privacy boundary**: Billing line items, PII, and business logs stay in the local workspace by default. Strip sensitive columns such as account IDs and customer emails before sharing any report externally.
