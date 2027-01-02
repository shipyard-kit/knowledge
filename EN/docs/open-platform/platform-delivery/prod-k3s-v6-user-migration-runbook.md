---
title: V5 → V6 User Migration Runbook
description: "Updated: 2026-11-02. The currently selected approach is the standalone Accounts Migration API + migratectl transfer-api; the Mac accesses HTTPS and dedicated Vault token references only. Snapshots and previews require no downtime; transactional writes still require real backup-restore proof, a stable target baseline, and explicit conflict semantics."
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - k3s
  - operations
  - runbook
---

# V5 → V6 User Migration Runbook

Updated: 2026-11-02. The currently selected approach is the [standalone Accounts Migration API + `migratectl transfer-api` plan](../../../../internal/ops/platform-delivery/clusters/prod-k3s-v6/PROD-K3S-V6-Accounts迁移API单向同步规划.md); the Mac accesses HTTPS and dedicated Vault token references only. Snapshots and previews require no downtime; transactional writes still require real backup-restore proof, a stable target baseline, and explicit conflict semantics.

Earlier direct-DSN `compare`/`copy` commands belong to the legacy path and are no longer the preferred entry point for this round. The latest pinned release's `compare-core-users` does not require `writers-paused` or a Billing hash—do not mix flags from older binaries. No database migration was performed in this round.

## Verified Application Connection Sources

| Environment | Vault CLI Path | Field | Current Consumer |
|---|---|---|---|
| V5 | `kv/prod/services/web-saas-k3s-v5/database` | `database_url` | `web-saas-k3s-v5/web-saas-secrets` `DATABASE_URL`, business role `app` |
| V6 | `kv/prod/Accounts-service` | `DATABASE_URL` | `web-saas-prod/accounts-db-runtime`, `billing-db-runtime`, business connection currently uses `postgres` |

V5's SecretStore points to in-cluster Vault, and V6's points to `https://vault.svc.plus`; the local shared Vault session can also read both records above. The DSNs contain in-cluster database addresses that the Mac cannot resolve or connect to directly, and application roles must never impersonate dedicated migration identities. In API mode, these paths serve solely for source inventory and are never loaded on the Mac. Migration DB credentials, signing/staging keys, and short-lived tokens remain separated; see the linked plan for full design and simplified commands.

## Legacy User Backfill Tool

[User Baseline and Single-User Backfill](../../../../EN/docs/02-accounts/migratectl-generation-users.md) is used for identity baseline alignment and gap checks after alignment—it does not handle subscriptions or billing. Constraints on `sync-user apply` (such as source writer isolation) still follow its actual implementation; do not apply its constraints to `transfer-api`, nor ignore final single-writer handoff merely because the API omits a write-pause flag.
