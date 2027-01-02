---
title: XWorkMate / OpenClaw UAT Automation Boundaries
description: Allow both OpenClaw deployed on console.svc.plus and the desktop XWorkMate APP to drive the same UAT release and data-verification pipeline without exposing GitHub, Vault, Supabase, or database credentials to models or plugin parameters.
entity: xworkmate
doc_type: reference
lang: en
status: published
tags:
  - xworkmate
  - open-platform
---

# XWorkMate / OpenClaw UAT Automation Boundaries

## Goal

Allow both OpenClaw deployed on `console.svc.plus` and the desktop XWorkMate APP to drive the same UAT release and data-verification pipeline without exposing GitHub, Vault, Supabase, or database credentials to models or plugin parameters.

## Recommended Topology

```text
XWorkmate APP plugin ─┐
                      ├─ XWorkmate Bridge / MCP ── GitHub Actions ── UAT serverless
OpenClaw on console ──┘          │                         │
                                 └─ read-only status/probes ─┘
```

- XWorkMate APP and OpenClaw invoke only Bridge tool interfaces; they never SSH directly to PROD or connect directly to Supabase.
- The UAT entrypoint uses `XWORKMATE_BRIDGE_SERVER_URL` injected by the orchestrator, defaulting to `https://bridge-uat.onwalk.net`. `accounts-uat.onwalk.net` is the lightweight IAM and multi-tenant admin plane protected by user password + MFA; Bridge accesses it on behalf of the APP and it must not be confused with Bridge itself.
- Bridge handles credential verification, tenant context binding, and scoped dispatch. Plugins receive only the run ID, status, and sanitized log summaries; when accessing Accounts user data, they reuse the user's MFA-verified session/grant without handing user passwords or MFA secrets to OpenClaw, plugins, or GitHub Actions.

## Plugin Tool Contract

The XWorkMate Harness plugin and OpenClaw MCP adapter should reuse the following tools (specific API names are implemented by Bridge; never hardcode Accounts internal endpoints in plugins):

1. `resolve_tenant_context(tenant)`: Verifies the current user's MFA session via Bridge and returns minimal tenant context; never returns passwords, MFA secrets, or long-lived tokens.
2. `get_auth_distribution(tenant, audience)`: Has Bridge mint short-lived auth material for the target audience and distribute it to XWorkMate/OpenClaw workflows within tenant boundaries.
3. `trigger_uat_release(tag_ref, migration_strategy)`: Accepts only immutable `uat-daily-build-*` tags; automated releases always pass `accounts_merge`. `replace_public` requires extra human confirmation and must never be chosen by default by a model.
4. `get_job_status(run_id)`: Reads job status for the serverless orchestrator and reusable migration, returning failed steps and GitHub Actions links.
5. `verify_uat_accounts()`: Performs read-only checks on the Accounts merge no-op replay, user API status codes, and whether the `/panel/management` summary API returns data.
6. `read_uat_observability(window)`: Performs read-only queries over logs, metrics, and traces; exposes no restart, database-drop, or alert-mutation tools.

## Automation Discipline

- Every automated release triggers `deploy+migrate` on `serverless-orchestrator.yml` after `daily-main-snapshot.yaml` finishes building the immutable tag, with migration strategy explicitly set to `accounts_merge`.
- When the target `public` schema is non-empty, Accounts merge preserves UAT rows and merges by timestamp; only explicit `replace_public` with confirmation backs up and clears `public`.
- Plugins should wait for the migration job after release finishes before running live API checks; never treat workflow `success` as sufficient evidence that data display has recovered.
- Any credential rotation, Vault policy change, production cutover, or deletion must bypass automatic model approval flows and go through standard PR/approval processes.
