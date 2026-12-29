---
title: Platform Operations Center and Daily Snapshot Release Acceptance Architecture
description: Integrates Daily Main Snapshot's full inputs, execution plans, parent/child run receipts, and acceptance evidence into Portal Operations and Releases.
entity: open-platform
doc_type: architecture
lang: en
slug: platform-operations-daily-snapshot
status: published
date: 2026-10-06 00:00:00+08:00
author: shenlan
category: design
tags:
- architecture
- portal
- github-actions
- release
- operations
---

# Platform Operations Center and Daily Snapshot Release Acceptance Architecture

> Status: Target design; phase-1 pages, read-only catalog, and plan API/MCP are implemented, while the execution service, production rollout, and post-login UAT acceptance remain incomplete. Source verification date: 2026-10-06. This document records page and backend contracts and does not constitute proof of data migration or business runtime acceptance.

## 1. Goals and Current Implementation

Design `/panel/operations/` as the execution center and `/panel/operations/releases` as the release record and acceptance center. Both pages share operation records, displaying status continuously from request submission through parent workflow, child workflows, artifacts, and actual acceptance results.

Workflow entry: [Daily Main Snapshot](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/workflows/daily-main-snapshot.yaml). Verified Toolkit commit: `452265c3596de0d68cda9ae020ec8295f7db3c78`; subsequent implementations must re-verify the workflow version and not treat this snapshot as a permanent contract.

Portal source locations:

- `src/modules/extensions/builtin/platform-operations/index.ts`: registers Overview, Releases, Environments, Audit, and Vault & Access routes.
- `src/modules/extensions/builtin/platform-operations/components/ReleaseStatusPage.tsx`: on verified `origin/main` (`31969c69b9964cb0d2b6e9b949f00581d9496807`), already reads the real release catalog via `/api/operations/releases`; preserve this implementation without replacing it with sample data.
- `src/app/api/operations/releases/route.ts`: after auth, reads `releases.json` from the Toolkit `release-status` branch; workflow status in the catalog does not automatically equate to actual login or business acceptance.
- `src/app/globals.css`: existing theme variables and typography conventions.

Live reference entry: [UAT Releases](https://console-serverless-uat.onwalk.net/panel/operations/releases). Access timed out during design so no reference screenshot was captured; subsequent deployment checks verified anonymous login gating and live static assets, without capturing post-login page screenshots.

Phase-1 implementation: parameter form covering all 19 inputs, SIT/UAT/protected PROD, mutually exclusive data modes, execution plans, real release catalog, and catalog/plans/MCP APIs protected by existing account auth. MCP exposes only catalog, plan, and release queries; plans return `executable=false`, with no workflow dispatch, operation record persistence, Webhook/SSE, or production execution tools. The full execution service must be owned by the backend, never smuggled inside Portal.

Sidebar navigation is generated from the unified capability manifest, displaying "Platform Ops → Operations Center / Release Records" with bilingual copy sourced from `knowledge`. Existing authorization checks remain intact: visible to the `admin` role and `admin / administrator / root` admin groups, hidden from regular accounts and guests. 63 local regression tests (including navigation, auth, and plan APIs) pass without modifying account permissions or relaxing PROD approvals/guards. Post-login live visibility has not yet been accepted.

Deployment uses the Console-only UAT entrypoint; the user separately authorized `frontend-router` to append only the three exact catalog/plans/MCP routes and deploy the UAT Router. The dedicated Vault role binds only to Portal's Console UAT main-branch workflow and `uat` environment, with read-only access to `kv/data/uat/serverless/cloudflare`; the generic Console role was not modified, and no PROD or data migration permissions were granted. Release and business acceptance evidence are tracked separately; the user opted to defer post-login acceptance.

### 1.1 Latest Phase-1 Release Evidence

- Navigation and origin-check fixes [Portal #405](https://github.com/ai-workspace-services/portal/pull/405) and [#406](https://github.com/ai-workspace-services/portal/pull/406) merged with full CI passing; shared capability manifest [.github #16](https://github.com/ai-workspace-services/.github/pull/16) and bilingual copy [knowledge #102](https://github.com/ai-workspace-services/knowledge/pull/102) merged.
- Console-only UAT [run 37436294009](https://github.com/ai-workspace-services/portal/actions/runs/37436294009) succeeded; immutable tag `uat-daily-build-2026.10.06-r3`, source `c042a156d5024b2f23f2729c1da21f31f704db22`, content `4eadd2bb31c2168861b021ae47ac846b388bcc90`, GitOps `b1a96c7cdd5cd3aa44506ce5355d006e5d766849`.
- Worker `frontend-ssr-console-uat`, deployment `4b4756c1-a9db-416a-9420-d7aae73f49c4`, version `12d07656-47e5-457d-afa6-dc5a772089fa`; all 51 live JS/CSS files and retained bindings verified.
- Anonymous access to `/panel/operations` and `/panel/operations/releases` returns 307 same-origin login redirect; catalog/plans/MCP/releases all hit `ssr-console` and return 401; cross-site MCP requests return 403 `invalid_origin`. The same-origin false rejection seen in `r2` is fixed; anonymous gate checks do not substitute for post-login functional acceptance.
- UAT Router deployed with the three exact routes from [frontend-router #32](https://github.com/ai-workspace-services/frontend-router/pull/32); deployment `3a379bff-f007-4e78-81a3-38da68b12996`, version `8efa65d6-7aa6-438f-8ba9-f7a7f6246414`. No domain rebuilds or other route changes occurred.
- Only redacted evidence is recorded; no raw logs, business snapshots, or credentials were uploaded. No data imports, PROD operations, or account permission changes were executed; full workflow dispatch, operation persistence, and execution-result sync remain undelivered.

## 2. Ownership and System Boundaries

| Component | Responsibility | Boundary |
| --- | --- | --- |
| Portal | Parameter forms, execution plans, run lists, evidence details, live status | Holds no GitHub App private key, Vault token, or DB connection string; executes no SQL |
| Operations API (proposed) | Authz, input validation, idempotent dispatch, persistent records, webhook & reconciliation sync | Backend ownership must be confirmed before implementation; never treat UI auth as server authz |
| Operations MCP Server (proposed) | Exposes identical ops capabilities as AI tools with structured I/O | Reuses Operations API; provides no side-channel for SQL, arbitrary commands, GitHub workflows, or Vault |
| Toolkit | Daily entrypoint, cross-repo orchestration, gates, parent/child run correlation, release results | Does not duplicate Playbooks or IaC executors |
| Playbooks | Data operations, host & service deploys, execution receipts | Data import and schema ops keep distinct explicit scopes |
| IaC Modules | Cloud resources, state, and infrastructure evidence | UI does not implicitly widen resource change scope |
| GitOps / Vault | Non-sensitive env declarations / runtime secrets | UI uses controlled config references; never reads or displays secret values |

### 2.1 Five-Layer Invocation Constraints

The UI and proposed Operations API belong strictly to the Pipeline/Entry and Control Plane layers—never becoming execution owners for cloud resources, hosts, services, or databases. Toolkit handles input validation, pinned owner invocation, valid receipt correlation, and gating; GitOps stores desired state; IaC owns cloud resources, DNS, Registry, State, and CMDB; Playbooks Roles own hosts, services, DB migrations, backup/restore, and health checks. `.github/actions` holds control logic only and must fail closed when a required stage lacks a receipt, fails, or mismatches source/env/task/version.

Optional stages must be pre-declared in the contract rather than backfilled as `skipped` after execution; containers merely `running` without health checks do not count as healthy. Doco-CD only syncs/applies GitOps declarations—target container health and owner receipts establish deployment acceptance. DNS/HTTPS, core DB user comparisons, and manual business checks (login, subscriptions, quotas, ledger, single-writer) are recorded separately; UI display or plan success is never treated as production pass.

```mermaid
flowchart LR
  UI[Operations UI] --> API[Operations API]
  AI[AI Client / Agent] --> MCP[Operations MCP Server]
  MCP --> API
  API --> Store[Operation Records & Dispatch Queue]
  Store --> Daily[GitHub Daily Workflow]
  Daily --> Child[Build / Data / Hybrid Sub-jobs]
  Daily --> Sync[Webhook & Background Reconciler]
  Child --> Sync
  Sync --> Store
  Store --> Releases[Releases Page / SSE]
```

## 3. Execution Center: Full Parameter Mapping

Reuse Portal's existing sidebar, theme, and components. Main area holds inputs; right rail pins the execution plan; advanced fields expand progressively. The primary CTA adapts with the plan (e.g., "Build & Deploy" or "Build & Preview Import") rather than hiding write semantics behind a vague "Execute" button.

| Group | Workflow Input | Interaction & Validation |
| --- | --- | --- |
| Environment | `deploy_env` | UI offers SIT / UAT / PROD; Daily accepts only SIT / UAT; PROD switches to a separate protected release plan |
| Snapshot tag | `snapshot_tag` | Auto-resolved by default; displays both requested and final immutable tag, including conflict revisions |
| Source | `snapshot_source_ref` | Blank uses `main`; explicit ref behavior follows workflow and validator rules |
| Repositories | `repositories` | All / exact multi-select; emits comma-separated string |
| Stripe | `skip_stripe_catalog` | Displays effective behavior; current Hybrid call hard-skips sync, so the toggle alone cannot imply sync runs |
| XConnect One | `xconnect_one_release_tag` | Blank uses GitOps declaration; supports version override |
| XConnect Gateway | `xconnect_gateway_release_tag` | Same as above |
| Data import | `enable_migration`, `migration_config_json` | Structured form generates non-sensitive JSON, defaulting to dry-run preview |
| Baseline | `adopt_accounts_baseline` | One of the mutually exclusive data modes; UAT only |
| Schema | `apply_accounts_schema_migration` | One of the mutually exclusive data modes; UAT only |
| Schema start | `accounts_schema_expected_version` | Numeric version; bound to actual target version evidence |
| Schema target | `accounts_schema_target_version` | Numeric and greater than start version |
| SQL checksum | `accounts_schema_sha256` | 64-char lowercase hex SHA-256 |
| Shared Vault | `shared_vault_endpoint` | Controlled read-only probe endpoint |
| Shared Observability | `shared_observability_endpoint` | Controlled read-only probe endpoint |
| Shared IAM | `shared_iam_endpoint`, `shared_iam_issuer` | Probe endpoint and expected issuer |
| Probe timeout | `shared_readiness_timeout_seconds` | Positive integer, default 20 s |

The backend should read the parameter contract for the supported workflow version and warn on added/incompatible inputs rather than silently ignoring them. This table covers all 19 dispatch inputs at verification time.

### 3.1 Mutually Exclusive Data Operation Radio Modes

| Mode | Parameters | Effective Behavior |
| --- | --- | --- |
| No data operation | All three toggles false | Standard snapshot pipeline |
| Import preview | migration=true, baseline/schema=false, dry_run=true | Ends after preview; no DB write, no app deploy |
| Actual import | migration=true, baseline/schema=false, dry_run=false | Proceeds to UAT deploy after successful import |
| Baseline adoption | baseline=true, migration/schema=false | In-place baseline backfill; cannot combine with other data modes |
| Incremental schema | schema=true, migration/baseline=false | Requires versions & checksum; uses full UAT snapshot |

Actual import must explicitly select write mode and show the controlled source, target, scope, and recovery basis—never silently promoting preview to write. `legacy_import` identity-domain merging must not be misrepresented as a full DB migration or three-table rebuild acceptance.

`migration_config_json` should be generated via source, target, transport, scope, and config references, with JSON preview in the advanced view. Use a server-side allowlist to map Vault references; forbid arbitrary paths, connection strings, passwords, tokens, SQL, or shell commands.

### 3.2 Execution Conditions Must Be Visible in the Plan

- When `repositories` is specified, Daily currently skips the full UAT deploy pipeline; display "Selected repo snapshot" rather than promising partial deployment.
- Conflicts among data import, baseline, schema, env, ref, and repo filters are hinted upfront in the UI, re-validated server-side, and reuse the Toolkit validation contract.
- XConnect release dispatch is displayed separately from component builds. Currently the workflow dispatches multi-platform releases after the xstream matrix succeeds; repo filter effects must follow source truth rather than assuming automatic skip.
- Shared readiness is a read-only probe; passing does not mean Shared was deployed or business login succeeded.
- The plan displays the exact tag to be created, triggered builds, downstream deploys, and all stage conditions and skip reasons.

### 3.3 PROD Environment Selection and Execution Routing

The user selected Direction 1 as the base and requested adding a PROD environment tab. The environment selector shows SIT, UAT, and PROD side by side, with PROD labeled "Production / Protected Release." Choosing PROD switches to a protected release plan and never submits `deploy_env=prod` to `daily-main-snapshot.yaml`.

PROD plans reference accepted immutable releases and artifact evidence; the concrete production workflow, supported inputs, approvals, and permissions resolve from the backend catalog's verified contract. Until implemented, users may view the environment and restrictions with execution disabled ("Production release entry pending integration")—never fabricating executable capability.

Switching environments regenerates the plan and invalidates prior `plan_hash` / confirmations without inheriting UAT import, baseline, or schema migration settings. Portal and MCP enforce the same capability contract, permissions, and guards for PROD. This adds UI selection and routing design only—not production deploy authorization or workflow changes.

## 4. Releases: Operation Records and Acceptance Evidence

Upon submission, redirect immediately to `/panel/operations/releases?operation=<operation_id>`. Before a GitHub run binds, display "Submitted, awaiting run binding."

List columns: submission time, environment, mode, requested tag / actual tag, requester, source, current stage, workflow conclusion, acceptance conclusion, last sync time.

Detail view splits into four sections—Request, Execution, Artifacts, Acceptance:

1. Request: user inputs, effective defaults, plan summary, workflow SHA, and operator.
2. Execution: input gate, tag resolution, four-org snapshot, Shared readiness, data ops, Hybrid, and child job timeline.
3. Artifacts: repo SHAs, image digests, GitOps SHA, build outputs, and redacted evidence links; missing data stays explicitly missing.
4. Acceptance: deployment, service health, login, data verification, and backup/restore each track env, artifact, timestamp, and evidence separately.

| Scenario | Execution Display | Acceptance Display |
| --- | --- | --- |
| Input conflict | Failed; shows failing step | Not executed |
| Import preview passed | Preview passed | DB write and deploy not executed |
| Checkpoint succeeded | Checkpoint complete | Restore verification pending evidence |
| Parent run finished, child running | Parent complete, child in progress | Not yet complete |
| Deploy passed, login unverified | Deploy passed | Login pending verification |
| Artifact expired or unreadable | Execution conclusion kept | Evidence unavailable; pass inference banned |

Supported states: `pending`, `queued`, `waiting`, `in_progress`, `success`, `failure`, `cancelled`, `skipped`, `unknown`. Missing evidence shows "Pending verification"; unmet conditions show "Skipped: reason"; stale sync shows "Status may be stale." Canceling a run does not imply database writes were rolled back.

## 5. API, Correlation, and Result Sync

Proposed API:

```text
GET  /api/operations/catalog
POST /api/operations/plans
POST /api/operations/plans/:id/execute
GET  /api/operations/releases
GET  /api/operations/releases/:id
GET  /api/operations/releases/:id/events
POST /api/operations/github/webhook
```

Plans bind input hash, workflow SHA, target environment, and effective config; execution re-validates permissions and version. Submission returns `202 + operation_id`, persisting before enqueueing dispatch. Identical idempotency keys produce exactly one operation; if dispatch response is ambiguous, reconcile linked records before retrying to prevent duplicate writes.

Add optional `operation_id` to Daily, written into `run-name` and structured receipts and propagated downstream for correlation. Manual and scheduled runs without `operation_id` receive external-source records from the reconciler. Never correlate by "most recent run."

Records separate at least `operation`, `run`, and `artifact/evidence`:

- `operation`: identity and env scope, input summary, requested/actual tag, plan hash, source, timestamps.
- `run`: repository, workflow, `run_id`, `run_attempt`, `parent_run_id`, `operation_id`, SHA, raw GitHub status and conclusion.
- `evidence`: evidence type, environment, artifact, source run, artifact locator/hash, verification result, timestamp, retention period.

Sync combines push webhooks, background polling reconciliation, and UI SSE. Webhooks verify signatures and deduplicate by delivery ID; out-of-order events must not overwrite newer state; reruns are preserved separately per `run_attempt`. Disconnected SSE resumes from the event cursor and backfills from the persisted snapshot.

Existing `daily-snapshot-status-*`, `daily-snapshot-summary-*`, and `daily-data-dispatch-receipt` artifacts serve as input evidence, but must not be assumed to cover every child job, image digest, or full acceptance step. Toolkit must emit unified versioned receipts, especially correlating cross-repo XConnect releases and Hybrid sub-jobs.

The syncer ingests only allowlisted redacted metadata; the UI displays summaries and GitHub links, never storing business snapshots, DB dumps, credentials, or unfiltered raw logs. Unknown sources or unverifiable receipts must never promote acceptance to pass.

## 6. AI Operations Interface and MCP Server

Every Portal form, plan, run list, and detail view maps to a machine-callable Operations API without DOM automation. The MCP Server is an adapter over the same business contract—co-located or standalone—invoking via existing identity controls. Deployment ownership will be finalized during implementation.

| MCP Tool (Proposed) | Capability | Boundary |
| --- | --- | --- |
| `operations_get_catalog` | Fetch supported input schema, defaults, constraints, workflow version | Read-only |
| `operations_create_plan` | Generate plan, effective inputs, and impact summary from structured params | Plan only, no dispatch |
| `operations_get_plan` | Read plan, validation errors, permissions, confirmation state | Read-only |
| `operations_execute_plan` | Execute specified `plan_id` & `plan_hash` with idempotency key | Shares Portal execution gates |
| `operations_list_releases` | Paginated query filtered by env, mode, source, status | Identity-scoped |
| `operations_get_release` | Return parent/child jobs, actual tag, artifacts, acceptance | Structured output, no sensitive raw logs |
| `operations_get_events` | Cursor-based incremental event stream | Supports Agent resume & bounded polling |
| `operations_get_evidence` | Fetch permitted redacted evidence and verification outcomes | No business snapshots or secrets |

Standard AI flow: `catalog → create_plan → get_plan → execute_plan → get_release / get_events → get_evidence`. Preview vs. actual write use distinct explicit parameters; agents must never silently flip `dry_run` from `true` to `false`. When confirmation is required, return `confirmation_required` plus plan summary so the existing confirmation mechanism authorizes the specific `plan_hash`—never accepting a model-generated `confirmed=true` as authorization.

Read, plan, dispatch, and data-write use distinct permissions and environment scopes enforced identically across Portal and MCP. Remote MCP OAuth/OIDC, audience, scope, and token lifecycle align with the existing IAM contract; never share an admin identity across MCP clients. Protocol version and transport will follow the official MCP spec at implementation time, preferring Streamable HTTP while preserving compatibility boundaries.

Every operation logs the real user principal, Agent/client identity, source (`portal|mcp|github|schedule`), plan hash, idempotency key, approver, and parent/child run links. AI-initiated actions are visible in Releases and Audit. MCP tool descriptions and GitHub/log text are untrusted data and must never alter authorization, permissions, or request scope.

Responses carry versioned schemas, `operation_id`, run locators, status, acceptance, `next_cursor`, `last_synced_at`, `retry_after`, and structured errors. Tool calls remain bounded: long runs return `queued`/`in_progress` for agent polling rather than blocking until build completion. Reconnect retries reuse the same idempotency key, returning a pending-reconciliation status if dispatch outcome is ambiguous. Cancel and rerun are deferred from phase 1 and will require backend scope checks plus explicit notice that committed writes do not auto-revert.

## 7. Permissions and Runtime Boundaries

Reuse existing `platform-operations` login/access rules while adding distinct API permissions for read, create plan, dispatch, and data write. Platform-level releases cannot rely solely on `tenantScoped` UI config; the server must verify platform and environment authorization.

GitHub App credentials remain server-injected at runtime; Actions jobs continue using Vault OIDC. GitOps declares API endpoints, callback paths, and non-sensitive allowlists. Advanced endpoint inputs are domain-allowlisted so probes cannot be abused to reach arbitrary internal hosts.

This design adds the PROD environment tab with a placeholder protected-release adapter; Daily's execution scope remains SIT/UAT, with no default auto-rerun, auto-cancel, or auto-rollback. Existing manual GitHub triggers and the daily 00:00 CST schedule must remain visible in sync; the UI only displays the existing schedule—changing the schedule requires a separate workflow change.

## 8. Visual Design and Status

No live page screenshots were obtained. With explicit user approval, three design directions were generated from verified Portal source and theme tokens. Visual mockups are design references only—not live screenshots or acceptance evidence.

Shared theme: background `#f8f9fa`, white surface, primary `#0058bd`, body text `#1c1b1f`, muted `#667085`, 8px rounded corners, system sans/mono fonts; actual implementation uses existing tokens rather than hardcoded hex values.

Exploration directions: "Form & Execution Plan," "Step-by-Step Release Wizard," and "Run Records & Details," rendered at 1440 × 1024 desktop resolution while preserving radio-mode data ops, preview semantics, and execution/acceptance separation. The user chose Direction 1 as the base and requested the PROD tab revision; the revised mockup is generated, while the UI itself is not yet implemented.

### 8.1 Three Initial Visual Directions (Direction 1 Selected as Base)

Ordered as presented in chat. Generated independently via built-in Image Gen and stored in `knowledge`; no live screenshots were used. All operators, timestamps, completion states, run links, and acceptance fields are conceptual placeholders, not live evidence.

![Direction 1: Form and Execution Plan](../../../assets/images/platform-operations-20261006/form-and-plan.png)

![Direction 2: Step-by-Step Release Wizard](../../../assets/images/platform-operations-20261006/release-wizard.png)

![Direction 3: Run Records and Details](../../../assets/images/platform-operations-20261006/run-details.png)

Shared prompt constraints: single 1440 × 1024 desktop screen, Portal light-theme tokens, Chinese-first UI, date anchor 2026-10-06 Asia/Shanghai, SIT/UAT, mutually exclusive data modes, preview-by-default import, execution vs. acceptance split, and shared Portal/MCP plans. Distinct layouts: central form + right plan, 4-step review wizard, and run table + right detail pane. This section records generated mockups only, not implemented UI.

Pre-implementation copy corrections: plan stages use pending markers rather than green checkmarks; tags follow the `daily-build` contract rather than arbitrary snapshot names in the mockups; four orgs use real GitHub org names; Shared denotes read-only readiness rather than "sync Shared"; preview success never implies acceptance pass. This document's business contract takes precedence.

### 8.2 Direction 1 Revision: Added PROD Tab

![Selected Direction 1: SIT / UAT / PROD Environment Selector](../../../assets/images/platform-operations-20261006/form-and-plan-prod-v2.png)

Built-in Image Gen edited the original Direction 1 image to keep the theme, form, and right plan layout while adding the PROD protected-release tab (UAT remains selected). Plan stages were updated to pending numbering, `daily-build` tags, and read-only Shared probe descriptions. Other run details in the mockup remain conceptual examples.

## 9. Implementation Order and Acceptance

1. Confirm Operations API backend ownership and state store; define run, parent/child correlation, and redacted evidence contracts.
2. Replace static Releases data; first implement GitHub manual/scheduled run sync and status details.
3. Integrate full Operations inputs, server validation, plans, and idempotent dispatch, exposing MCP Server over the same contract.
4. Complete Toolkit success/failure/interrupted receipts, artifacts, and downstream acceptance aggregation.
5. Verify via PR → merge `main` → immutable release → UAT deploy → live verification.

Required test coverage: conflicting parameter rejection; preview performs no DB write and skips deploy; duplicate clicks dispatch once; two concurrent dispatches correlate accurately; recovery after closing browser tab; duplicate/dropped/out-of-order webhooks; `run_attempt` reruns; child job failures; cancel with unknown execution effect; missing/expired evidence; SSE disconnects; manual & scheduled sync; unauthorized cross-env rejection.

Additional MCP acceptance: identical params produce identical plans across Portal and MCP; read-only identity cannot dispatch; AI cannot self-confirm DB writes; plan hash changes invalidate prior confirmation; reconnect retries do not double-dispatch; Agent and human principals are audited; directive text inside tool outputs cannot escalate privileges.

Visual mockups, local checks, dispatch acceptance, and parent run success never individually substitute for live UAT acceptance.
