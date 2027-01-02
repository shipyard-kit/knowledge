---
title: V5 → V6 Accounts Standalone Migration API and Snapshot Alignment Plan
description: "Updated: 2026-11-02 (Beijing Time). Status: Read-only live inventory and code/release artifact verification complete; migration API not yet deployed; snapshot, preview, and business writes not yet executed. Uses manual operations / Ansible Playbooks + GitOps + Flux, Caddy + k3s ServiceLB."
entity: open-platform
doc_type: reference
lang: en
status: published
slug: prod-k3s-v6-accounts-migration-sync-plan
tags:
  - open-platform
  - k3s
  - operations
---

# V5 → V6 Accounts Standalone Migration API and Snapshot Alignment Plan

Updated: 2026-11-02 (Beijing Time). Status: Read-only live inventory and code/release artifact verification complete; migration API not yet deployed; snapshot, preview, and business writes not yet executed. Uses manual operations / Ansible Playbooks + GitOps + Flux, Caddy + k3s ServiceLB.

## Implementation Progress and Tonight's Cutover Requirements (2026-11-02)

### 2026-11-02 Listener and Candidate DB Delivery Preparation (Latest)

[Playbooks #959](https://github.com/ai-workspace-infra/playbooks/pull/959) delivers Secrets, migration DB identities, and the empty-candidate initializer owner; [GitOps #752](https://github.com/ai-workspace-infra/gitops/pull/752) declares the `accounts-migration` namespace on both ends, listeners/Services, encrypted staging PVCs, V6's isolated PostgreSQL 17/PVC, and exact Caddy TLS routes for `/api/migrations/v1` and `/api/migrations/v1/*`. Both PRs await merge; no DB identities, candidate DBs, or Secrets have been created yet, and no snapshots/previews have been run.

| Item | V5 source | V6 target |
| --- | --- | --- |
| Vault material path | `kv/prod/accounts/migration/v5-to-v6/source` | `kv/prod/accounts/migration/v5-to-v6/target` |
| Credential fields | `database_password`, `staging_key` | `database_password`, `staging_key`, `admin_password` |
| Migration role | `readonly_release`, scoped read-only | `accounts_migration`, scoped DML/TEMP on candidate DB only |
| Database | Existing V5 `account`, no business-data changes | Empty `account` on new instance `migration-candidate`, dedicated 2Gi PVC |
| Staging | Dedicated 1Gi PVC, `0700` dir, separate encryption key | Dedicated 1Gi PVC, `0700` dir, separate encryption key |
| Runtime material | `migration-listener`, `migration-tls` Secrets | Same, plus candidate admin/init Secrets |

The existing `readonly_release` password is set and currently shows 0 connections; this does not prove there are no offline consumers. The execution owner preserves an explicit approval flag for source password rotation. Candidate initialization uses the native initializer inside the pinned image and accepts empty DBs only; the Job is not auto-run by Flux. Implementation sequence: merge owner and declarations → Secrets → start candidate → explicit empty-DB init → scoped permissions on both ends → reconcile listeners → live allow/deny identity verification → snapshot/preview. Backup receipt, apply, and receipt initialization are not yet configured.

Static checks: Kustomize builds for both cluster roots and source/target, Ansible syntax-check, Python compile, diff, and secret scans passed; the new Caddy configs passed read-only `validate` inside live containers on both ends without reloading. The V6 node reaches V5 Accounts over WireGuard `10.254.250.1:443`, returning 200 with valid TLS; live listener Pod paths and runtime migration verification await deployment. V6 memory usage was ~71% at inspection time; requests/limits for new services are explicitly capped, and capacity must be re-verified at execution.


### 2026-11-02 Accounts Service Token Authorization Release Acceptance (Latest)

GitOps [#750](https://github.com/ai-workspace-infra/gitops/pull/750) and [#751](https://github.com/ai-workspace-infra/gitops/pull/751) are merged and reconciled automatically by Flux. V5 Accounts is pinned to commit `85263b78bc4398ff11acc19a1097b99bd2cc628e`, and V6 is pinned to `a0a867f0c7b9bf9480f5db42a4b7aec316daa9fb`. Pods on both ends are `1/1 Running` after successful rolling updates, and public `/api/ping` reports commits and images matching declarations.

Using each node's `INTERNAL_SERVICE_TOKEN` from its respective Secret, `POST /api/admin/migration/authorize` with `source.read` returned `200` on both ends; wrong tokens returned `401` on both ends without outputting credentials. `GET /api/migrations/v1/plans/<test-UUID>` still returns `404` on both ends because migration listeners/routes are not yet verified; no snapshot, preview, or migration write was performed.


### 2026-11-02 Service Token Release Preparation (Latest)

Accounts #296 and #298 are merged: V5 merge commit `85263b78bc4398ff11acc19a1097b99bd2cc628e`, V6 merge commit `a0a867f0c7b9bf9480f5db42a4b7aec316daa9fb`. Both pinned images were verified and pre-pulled over SSH; GitOps image declarations were submitted in [#750](https://github.com/ai-workspace-infra/gitops/pull/750) and [#751](https://github.com/ai-workspace-infra/gitops/pull/751), passing declaration and secret checks, awaiting merge. Business Pods on neither end were updated by this action. Existing `web-saas-secrets` on both ends contain `INTERNAL_SERVICE_TOKEN` (values unread).


Accounts #297 is merged, switching migration authorization to `INTERNAL_SERVICE_TOKEN`. Live V5 and V6 run separate `email-union` release lines and cannot simply be replaced with a `main` image. V5 backport [Accounts #296](https://github.com/ai-workspace-services/accounts/pull/296) has been updated and V6 backport [Accounts #298](https://github.com/ai-workspace-services/accounts/pull/298) submitted; both passed targeted auth tests and gitleaks checks, were merged, and published pinned images. Business Deployments on neither end were updated by this change. The shared token authorizes all migration scopes and cannot distinguish individual human operators; backup, schema, and conflict gates still apply.


### V5 Accounts Release Status (2026-11-02, Latest)

Accounts [PR #292](https://github.com/ai-workspace-services/accounts/pull/292) was merged to `release/v2026.11.02-registration`, merge commit `aec6c28bee4a8820da1a88c6cec81648a7ca50e0`. It backports only the admin migration auth endpoint, its tests, and route—no SQL/runtime/catalog/business config changes. The release build succeeded, pinning GHCR ref `ghcr.io/ai-workspace-services/accounts:sha-aec6c28bee4a8820da1a88c6cec81648a7ca50e0@sha256:a316e9d08e89462935b8cb795d6a9b89991df341b61fd1dd3865489c2af7b4df`.

V5 currently runs the PR #294 image merged into `release/v2026.11.02-email-union-v5`: `sha-d906d85d133a35ae0b9e1e1d82e201927791501b`, replicas `1/1`; public `/api/ping` returns `HTTP 200` with valid TLS and reports that version. That commit is a sibling of Accounts #292's target branch; using #292's artifact directly on V5 would drop current email-union functionality, so its image must not be deployed directly.

[GitOps PR #749](https://github.com/ai-workspace-infra/gitops/pull/749), which mistakenly referenced the sibling-branch artifact, has been closed. The minimal auth change from #292 is now backported to V5's actual release line in [Accounts PR #296](https://github.com/ai-workspace-services/accounts/pull/296), targeting `release/v2026.11.02-email-union-v5` from live commit `d906d85`. Targeted `go test ./api -run 'TestMigrationAccounts|TestAdmin|TestLogin|TestToken' -count=1`, `git diff --check`, and PR gitleaks checks passed; PR is not yet merged and the pinned artifact is not yet built. V5 HelmRelease is managed by Flux; once #296 merges and the exact merge-SHA image is verified, update both `workload.image` and runtime `IMAGE` in GitOps to that same digest.

This round did not update V5 Deployment, touch V6, pause services, run migration/preview/business writes, change DNS, or dispatch deployment workflows. Next steps: complete the release-line backport, verify pinned image digest, merge GitOps declaration, and trigger Flux reconciliation via SSH on V5; runtime acceptance must verify the Pod's pinned digest, `/api/ping` image/tag/commit, readiness, and unauthenticated rejection on the migration auth endpoint. Image pull success or PR merge does not equal runtime acceptance.

### Earlier Main-Branch Artifact Verification Record

The pinned image for Accounts #291 `main` merge commit `ba673c014c9e630c3cae815040035ac4d852828f` is `ghcr.io/ai-workspace-services/accounts:sha-ba673c014c9e630c3cae815040035ac4d852828f@sha256:52110a5d5a3c23d0a468eea583e608133d39e1d6e6a89940ca81e1ecaad54cf6`. It is reserved for subsequent deployment evaluation of the standalone migration listener and does not replace V5's existing release-branch application image. Accounts #289's earlier source-compatibility artifact `677fb48ef92be426904864f8f849a1e9ac044bab` and its image are kept for historical record only and are not the standard V5 Accounts release target.

### Current Deployment Gate

V5's database still uses the existing `2026102002` runtime contract. The #292 backport did not alter the DB or standard Accounts version checks, so deployment must use the pinned release-line image—do not substitute the full `main` native runtime image directly onto V5. Do not apply live image patches before GitOps PR #749/replacement merges, to avoid Flux overwrite drift.

### Live Migration Verification Check (2026-11-02)

Checking V5 `accounts.svc.plus` and V6 `accounts-selfhost-prod-v6.svc.plus` over HTTPS (TLS valid): both `POST /api/admin/migration/authorize` and `GET /api/migrations/v1/plans/<test-UUID>` return `404`. V5 Accounts still runs `d906d85`; V6 Accounts Pod is `1/1 Running` with image `sha-1b1fadf707958e59ff97701b1b86549e44446c53@sha256:d453e66232653a388c10ba8f8d0909ea997bfc7e47cf632bf5374a08425633d4`. Neither migration API is ready yet; no snapshot, preview, apply, DB write, service pause, or DNS cutover has been executed.

On the V6 node, `/root/migrate.sh` started as `0644`, contained inline Accounts tokens, and lacked a shell line-continuation character on the target URL line; the script was not executed. Token values were removed and replaced with env vars read from the calling shell, continuation fixed, permissions set to `0700`, and `bash -n` passed; `migratectl` is not yet installed on V6. Because the old file was readable by other local users, those Accounts tokens should be treated as potentially exposed and rotated. The current script covers default snapshot and preview only (explicitly excluding `--apply`); wait until API routes are deployed and use a controlled client before verifying.

The user requires GitOps to hold declarations only, with PR checks limited to declaration formatting and secret scanning. [GitOps #728](https://github.com/ai-workspace-infra/gitops/pull/728) (superseded by mainline business-namespace interconnect policy) was closed; [GitOps #747](https://github.com/ai-workspace-infra/gitops/pull/747) narrowed automated checks from 11 down to 2 (YAML declaration validation and gitleaks), removing automatic IaC/IAM and business/runtime PR checks. Both remaining checks passed locally, gitleaks found no leaks in PR commit range, and #747 merged with both checks green. Production declarations and branch protections were unchanged; `main` originally had no required status contexts or extra rulesets.


The user explicitly permitted updating V5 Accounts directly to a pinned version meeting migration requirements (no longer requiring cherry-picks); V6 will simultaneously use the latest accepted pinned artifact. Target is completing V5 → V6 data migration and business cutover tonight. No live deployment or mutation occurred after this read-only inventory.

Accounts [PR #289](https://github.com/ai-workspace-services/accounts/pull/289), commit `03fcac83`, enables the API **source side only** to accept the audited `2026102002` checkpoint while keeping the target guard strict. This change does not upgrade the V5 DB or alter the standard Accounts runtime checkpoint contract. Until merged to `main` and released as an immutable artifact, the local fix cannot be treated as live.

Verification results:

- `go test ./cmd/migratectl ./internal/migrate -count=1` passed.
- Local isolated Docker PG17 `TestMigrationAPIPostgres17` passed, covering rejection of unknown fields / dirty / unaudited versions, old target checkpoint rejection, conflict rollback, restart recovery, and chunks exceeding 32 MiB.
- Using V5's pinned native SQL (verified checksum `f45db242…0498b1`), `TestMigrationAPIPredecessorArtifact` passed: synthetic users, subscriptions, and quotas snapshotted from the legacy schema, previewed on the current target, and transactionally inserted with original UUIDs, password hashes, and quota `9007199254740993` preserved exactly. No production user data or connections were used.
- Test-only containers were removed; neither production service was stopped or upgraded.

| Stage | Actionable Steps & Cutover Gate | Current Status |
|---|---|---|
| Fix artifact | Merge Accounts #289, publish and pin image/CLI usable on both ends; verify standard V5 Accounts startup compatibility (do not equate source API compatibility with standard app startup) | PR submitted; not yet released/deployed |
| Migration infra | k3s listener/ESO/routes, real source reader, complete target candidate DB, short-lived tokens, isolated backup/restore | Not yet delivered |
| Online drill | Keep V5 serving, capture snapshot, run `transfer-api` preview, apply on isolated candidate and verify full scope | Not executed |
| Final catch-up | Stop/isolate actual V5 writers, drain in-flight requests; keep drill DB intact, load final consistent snapshot into a brand-new final candidate DB | Not executed |
| Business cutover | Verify final snapshot/target full-scope fingerprint, eliminate background dual-execution risk, point Accounts/Billing to the same V6 DB, start target and verify, then hand over corresponding business entry cutover | Not executed |
| Observe & rollback | Retain V5, old V6 DB, candidate, and backups; if rolling back after new V6 writes, reconcile new facts first—never blindly re-enable writes on old DB | Not executed |

The existing API cannot overwrite balances/quotas/subscriptions that have already mutated in an older candidate DB. Final cutover therefore does not catch up by "overwriting conflicts"; instead, after isolating source writers, it runs final snapshot migration, restore verification, and business acceptance into a **new isolated final candidate DB**. Changing the target DB alters physical DB identity and baseline, requiring fresh plan/backup-restore receipts rather than reusing drill receipts. Business data outside the 42-table scope must be listed and migrated/accepted separately before claiming full-DB completion.

## 1. Simplified Operational Contract

The Mac only invokes `migratectl transfer-api` over HTTPS using existing Accounts admin tokens on both ends; it does not manage dedicated migration JWTs, read either `DATABASE_URL`, or connect directly to PostgreSQL. Listeners inside each cluster use dedicated DB identities to perform consistent read-only source snapshots, schema checks, chunked transfer, target preview, and guarded transactional writes.

Source snapshotting, transfer, and preview require no pause to V5/V6 services. Target preview creates transactional temporary tables and rolls them back without mutating persistent business tables; temp data, sort/temp disk, lock waits, and capacity still need budgeting. Target business writes invalidate the plan baseline, causing `apply` to reject and require re-preview. First-round migration prioritizes an isolated candidate DB and standalone migration Pods so existing V6 apps stay online without background jobs mutating the candidate baseline.

The existing API semantics are: "skip identical rows, insert missing rows, stop on same-key content conflict." It does not update existing users/balances/quotas/subscription states, remap UUIDs/emails, or delete target-only data. Re-requesting the same `snapshot_id` resumes the same immutable snapshot rather than capturing new changes. New snapshots bring new rows but cannot automatically overwrite mutated rows. Final cutover still needs separate writer handoff and final catch-up; continuous CDC or automatic overwriting of mutable billing state is outside current capabilities.

## 2. Live Environment Baseline

| Item | V5 Source | V6 Target |
|---|---|---|
| SSH / clusterId | `root@104.105.141.213` / `prod-k3s-v5` | `root@172.237.24.232` / `prod-k3s-v6` |
| Accounts namespace | `web-saas-k3s-v5` | `web-saas-prod` |
| Accounts image source commit | `b1ea07695b448c6527eb612d0cd7e0dba41c0e03` | `3ef09c82f46152096bfc16edc9ba767f128a197f` |
| PostgreSQL Service | `web-saas-postgresql.web-saas-k3s-v5.svc.cluster.local:5432` | `postgresql-postgresql.postgresql-prod.svc.cluster.local:5432` |
| DB live check | PG17.11, `account`, 76 public base tables; `schema_migrations=2026102002,false` | PG17.11, `account`, 51 public base tables; `schema_migrations` absent |
| Source read-only role | `readonly_release` exists, non-superuser, NOINHERIT, LOGIN, no memberships; `pg_control_system()` EXECUTE is true | `readonly_release` absent; not required on target |
| App Vault source | In-cluster `https://vault-raft.platform-vault.svc.cluster.local:8200`, KV v2 `kv/prod/services/web-saas-k3s-v5/database`, field `database_url`, app role `app` | `https://vault.svc.plus`, KV v2 `kv/prod/Accounts-service`, field `DATABASE_URL`, app role `postgres` |
| WireGuard | `v5v6=10.254.250.1/30`, remote Pod route `10.52.0.0/16` | `v5v6=10.254.250.2/30`, remote Pod route `10.42.0.0/16` |
| Standalone migration workload / route | None found in inspected Deployments/StatefulSets/DaemonSets; no `/api/migrations/v1` in ConfigMaps | Same |
| Current HTTPS path probe | Forced SNI/addr `accounts.svc.plus:443 → 104.105.141.213`, GET migration plan path returned 404, TLS=0 | Forced connection to V6 canonical and `accounts-selfhost-prod-v6.svc.plus`, same path 404, TLS=0 |

Role existence and the admin read-only inventory above do not equal dedicated-identity acceptance; full table visibility, RLS, and denied permissions have not yet been verified using actual `readonly_release` credentials. Table counts do not imply migration-scope consistency, and existing app DSNs must never serve as migration credentials.

## 3. Pinned Code and Artifacts

- Local Accounts worktree at `/Users/shenlan/workspaces/ai-workspace-service/accounts` is behind and has other uncommitted changes; left untouched. Inspection used `origin/main@2c929048186cac559f5b2f1f6ab5f707d29a7969`.
- Release `daily-build-2026.11.01-r1` checked: manifest source commit `4a9c811dd76aa31a46c250f5a1ca0830e10d5832`; local `migratectl-darwin-arm64` SHA-256 `f8fd6bfbe475d16b0840a5bfc4c3b1545710f271ce1b326d27242284702ebc0c`; Linux amd64 `2c66fb220f897fe3c9286658d84011d0e19e7f2342cd0790e3a9757ba76a202d`. Mac verified digest and ran `serve` / `transfer-api` help. That release is a capability baseline only—not yet verified against live DB compatibility on both ends and cannot be treated directly as deployable.
- Pick platform-specific digests from the same release version (Darwin and Linux need not match byte-for-byte). Both listeners pin the exact same Linux artifact/image source commit, and the client pins the same source release; never compile on nodes or use floating `latest`.
- `cmd/migratectl/api.go`: `serve`, `migration-token`, `transfer-api` flags, and in-memory Vault `token` reads.
- `internal/migrate/api_data.go`: scope, source read-only identity, live schema fingerprint, physical DB identity.
- `api_transport.go`: server-side pair/job and actor binding, TLS, CIDR, HTTP, and plan handling; new mode delegates to Accounts auth, legacy HS256 migration JWT retained only as a mutually exclusive mode.
- `api_chunks.go` / `api_chunk_apply.go`: encrypted chunks, checkpoint resume, temp-table diff, and transactional inserts.
- `api_backup.go`: target backup-restore proof verification.

Both the release baseline and inspected `main` have `FullBusinessVersion = 2026102801`; `verifyCatalogCheckpoint` also accepts `2026101901/2026101902` with matching audited history. Live V5's `2026102002` is not in that allowlist, and V6 lacks a checkpoint. You must first validate on isolated restored data and add real version/schema compatibility eligibility, or upgrade the candidate DB with audited migrations. Never forge `schema_migrations`, force versions, remove guards, or upgrade live V5 DB directly just to deploy the listener.

## 4. Data Scope and Conflict Boundaries

Scope name `identity-billing-v1`, currently fixed at 42 tables:

```text
users identities mfa_recovery_codes account_lifecycle_events
subscriptions subscription_records subscription_lifecycle_states billing_plans
account_billing_profiles account_quota_states account_policy_snapshots billing_ledger
billing_source_sync_state traffic_minute_buckets traffic_stat_checkpoints stripe_webhook_events
finance_invoices finance_payments finance_refunds finance_operations finance_operation_events
referral_verified_invoices referral_campaign_revisions referral_reward_campaign_snapshots
referral_codes referrals referral_rewards referral_reward_events referral_payment_risks
referral_settlements referral_settlement_items subscription_extension_ledger
network_teams network_team_members team_agent_enrollments
audit_logs tenants tenant_domains tenant_memberships rbac_roles rbac_permissions rbac_role_permissions
```

Does not cover the entire database. Sessions, OAuth exchange codes, and recovery challenges are not transferred; node runtime state, service configs, Billing `cloud_vendor_costs`, etc. are outside this API list. If out-of-scope records are needed, business owners must first define new data contracts and verification—never claim full-DB replication from a 42-table success.

Existing V6 bootstrap users, tenants, or plans may cause unique-key or full-row conflicts; even identical emails never remap UUIDs. Prefer an isolated candidate DB with auto-seed and background writers disabled; if initialization requires static catalogs, verify source parity first. Preserve existing V6 data—never wipe databases or delete conflicting rows to turn a plan green.

## 5. k3s, Caddy, and WireGuard Delivery Design

```mermaid
flowchart LR
    M["Mac: migratectl transfer-api"] -->|HTTPS 443 + source token| C5["V5 ServiceLB / Caddy"]
    M -->|HTTPS 443 + target token| C6["V6 ServiceLB / Caddy"]
    C5 -->|Migration path / upstream HTTPS| S["Standalone source listener"]
    C6 -->|Migration path / upstream HTTPS| T["Standalone target listener"]
    S -->|Dedicated read-only conn| D5[("V5 account")]
    T -->|Dedicated migration conn| D6[("V6 isolated candidate DB")]
    T -->|HTTPS + source token over WireGuard| C5
```

- First pass reuses existing HTTPS origins: source `https://accounts.svc.plus`, target `https://accounts-selfhost-prod-v6.svc.plus`. Add only exact Caddy routes for `/api/migrations/v1` and `/api/migrations/v1/*` placed ahead of standard Accounts upstreams; canonical DNS stays on V5. Clients pass the origin without appending the API prefix; the CLI appends it.
- Each end runs a standalone migration Pod + ClusterIP Service (`accounts-migration-source` / `accounts-migration-target`) inside the existing Accounts namespace; never inject migration identities into app Pods, replace standard Accounts images, or share business credentials via sidecars.
- Single replica, `Recreate`, single persistent staging PVC; never run multiple replicas sharing runtime state. Non-root UID, read-only rootfs, dropped capabilities, no privilege escalation, staging dir `0700`, files `0600`; size resources and PVCs based on source bytes, index/temp space, and V6 2C4G capacity measurements.
- Pods listening on `0.0.0.0:9097` use CLI `--tls-cert/--tls-key`; never use loopback HTTP flags for cross-Pod plaintext. Caddy upstream TLS validates trusted certs/SNI; deliver certs precisely into the namespace via existing Vault/ESO mechanisms without sharing signing/staging keys with Caddy.
- Public entry remains external 443 → ServiceLB → Service 443 → Caddy 8443; no NodePort/LoadBalancer for 9097, no public PostgreSQL. Restrict migration entry with Caddy client CIDR allowlists and Pod NetworkPolicies; note that existing broad business-namespace interconnect policies are additive, so a new narrow policy alone does not revoke already-allowed traffic—do not claim full isolation from it alone.
- Plan to apply a Pod-scoped resolution override on the V6 target listener for the source origin (`accounts.svc.plus → 10.254.250.1`, `--allowed-source-url https://accounts.svc.plus`, `--allowed-peer-cidr 10.254.250.1/32`) so chunks flow over WireGuard, while the Mac keeps using existing public HTTPS origins. Before go-live, verify live V6 Pod → V5 WireGuard `443` reachability, SNI, and source IP observed by V5; route existence alone does not prove this path works. Fix explicit routes/firewalls/listeners if broken rather than silently falling back to public internet or widening CIDRs.
- Caddy trusts only configured proxies; CIDR checks must never trust arbitrary client `X-Forwarded-For`. Disable/sanitize logging of migration request bodies, `Authorization` headers, and snapshot response bodies.
- Job UUID binds this pair of endpoints. Service names and implementations carry no generation suffixes; `clusterId` and audience are parameters (e.g., `accounts-migration-prod-k3s-v5`, `accounts-migration-prod-k3s-v6`) so the next generation changes declarations only.

## 6. Authentication: Directly Reusing Existing Accounts Admin Tokens

Implementation submitted in [Accounts PR #291](https://github.com/ai-workspace-services/accounts/pull/291), commit `dca13426`. Unit/API admin regressions, Accounts authorizer race tests, and the full isolated PG17 migration API suite passed—covering standard Accounts token snapshot/preview, apply refusal without backup, apply/idempotent retry behind explicit test gates, refusal when another valid admin reads a plan, disabled accounts, and revoked sessions. Test containers were removed. This is a code PR delivered and undeployed, not live migration completion.


This round switched to reusing each end's existing Accounts auth, removing client-side dedicated migration JWTs, dated job-token KV paths, and DB DSN requirements. Source/target token format, TTL, refresh, and revocation are governed by each Accounts service; the migration tool does not impose a 15-minute cap or mint/refresh tokens. Standard users, operators, read-only/demo accounts, and `INTERNAL_SERVICE_TOKEN` cannot replace admin login.

| Client Input | Required Value |
|---|---|
| `source-url` | `https://accounts.svc.plus` |
| `target-url` | `https://accounts-selfhost-prod-v6.svc.plus` |
| `SOURCE_ACCOUNTS_TOKEN` | Existing valid V5 root/admin Accounts token, injected at runtime |
| `TARGET_ACCOUNTS_TOKEN` | Existing valid V6 root/admin Accounts token, injected at runtime |

The CLI accepts `--*-token-env` references so token values stay out of process arguments and command history; legacy `auth-kv` flags remain available as optional secret-store adapters without requiring dedicated migration KV records or JWTs. Never paste tokens into chats, docs, or public receipts.

Server-side adds `POST /api/admin/migration/authorize`: reuses existing Accounts JWT/session verification, re-confirms active root/admin status against current DB state, and returns a sanitized local actor and permitted actions. Standalone listeners use `--accounts-auth-url <local Accounts HTTPS origin>`, delegating auth per request with no caching, no redirects, and no ambient HTTP proxy; mutually exclusive with legacy `--auth-key-env` mode and never falling back to legacy JWTs on failure.

Source snapshots keep source admin ownership; target plans, encrypted stages, and receipts belong to the target admin. Admins on the two ends may differ and need not share email or UUID. Source/target pair/job remains a server-side runtime binding rather than a client JWT requirement; date `2026-11-02` is purely a migration record label. A different target admin cannot read another admin's plan by plan ID.

DB identities, read-only source connections, full schema validation, chunk encryption, and backup-restore gates remain enforced server-side. Removing client DSN requirements does not remove server-side DB access; DB and staging materials are delivered by deployment owners, never held by the Mac. This change does not let admin tokens bypass conflicts, physical DB identity, backup, or transaction checks.

## 7. Simplified Snapshot and Preview Commands

Use the template below only after Accounts/migration listeners with the new auth code and routes are actually deployed on both ends. `SOURCE_ACCOUNTS_TOKEN`/`TARGET_ACCOUNTS_TOKEN` are injected into the env via existing Accounts login flows or controlled credential channels; never paste real values into commands.

```bash
(
  set -euo pipefail
  set +x
  : "${MIGRATECTL_BIN:?已校验的固定二进制}"
  : "${SOURCE_ACCOUNTS_TOKEN:?V5现有Accounts管理员token}"
  : "${TARGET_ACCOUNTS_TOKEN:?V6现有Accounts管理员token}"
  export SOURCE_ACCOUNTS_TOKEN TARGET_ACCOUNTS_TOKEN
  "$MIGRATECTL_BIN" transfer-api \
    --source-url https://accounts.svc.plus \
    --target-url https://accounts-selfhost-prod-v6.svc.plus \
    --source-token-env SOURCE_ACCOUNTS_TOKEN \
    --target-token-env TARGET_ACCOUNTS_TOKEN
)
```

Neither `VAULT_ADDR`, `JOB_ID`, DSN, schema hash, nor `writers-paused` is needed. By default this captures a consistent snapshot, transfers it, and runs preview; schema checks stay server-side. Auth token lifetime is independent of snapshot/plan TTL—expired snapshots/plans still require re-preview.

Record the generated snapshot ID, plan ID, and SHA. Resume interruptions using original IDs; if a token expires, obtain a fresh token via the normal Accounts flow so the same target admin can continue reading the plan. Status checks need only the target token:

```bash
"$MIGRATECTL_BIN" transfer-api --status \
  --target-url https://accounts-selfhost-prod-v6.svc.plus \
  --target-token-env TARGET_ACCOUNTS_TOKEN --plan-id "$PLAN_ID"
```

The migration record label for this run is `2026-11-02`. Two earlier dated KV token paths returned `not_found`—those belong to the legacy design and are no longer required. Migration paths on both ends most recently returned `404` (TLS=0), status `PRECHECK_BLOCKED`; tests of the new auth code are isolated verification, not live preview passes. Subsequent records capture deployed artifacts on both ends, date, sanitized source/target actors, auth results, snapshot/plan IDs and SHAs, actual snapshot boundaries, schema/identity/baseline fingerprints, exit codes, and acceptance status—never credentials or user data.

## 8. Transactional Writes and Online Conditions

First-round `apply` without pausing live V5/V6 apps targets an isolated candidate DB disconnected from standard apps and finance jobs. The target API locks in-scope tables itself, verifies plan baseline, inserts missing rows, and commits receipts in the same transaction; zero lock waits cannot be guaranteed. If choosing a live active V6 DB in the future, first prove zero competing background/finance writers on that scope, stable plans, and safe abort on timeout/drift—never treat "the command lacks a pause flag" as evidence for unconditional live apply.

Sequence: save preview → owner takes encrypted backup of target and restores to isolated DB → verify baseline/schema/identity match → generate protected backup receipt → initialize private receipts schema in migration-enabled config → re-preview and confirm plan still matches receipt → enable target write gate separately. `--initialize-receipts` itself adds a dedicated schema; if schema fingerprint changes, re-issue preview/receipt. Deployment owners must verify true stability rather than forging restore proof.

Target starts in preview/status mode by default; enabling `apply` requires read-only mounting an owner-issued `--backup-receipt-file`. The receipt binds backup SHA, target physical identity/schema/baseline, real isolated restore summary, verification time, and ≤24h TTL, mode `0600` inside an ownership-compliant parent dir. Initial receipts setup requires explicit `--initialize-receipts --receipt-owner-role accounts_migration_executor` (planned identity, not yet created); restricted `CREATE` privileges must be reviewed by the DB owner and never left permanently on app roles.

```bash
# 仅在无冲突计划、真实恢复证明和目标隔离条件全部通过后运行。
"$MIGRATECTL_BIN" transfer-api --apply \
  --target-url https://accounts-selfhost-prod-v6.svc.plus \
  --target-token-env TARGET_ACCOUNTS_TOKEN \
  --plan-id "$PLAN_ID" --plan-sha256 "$REVIEWED_PLAN_SHA256"
```

On lost response, query the original plan with `--status` first—never blindly regenerate IDs and re-import; committed receipts remain queryable. `401`/`403` indicate auth issues; `404`/`405`/`501` mean unsupported (never fall back to SSH/DSN); `409`/conflict/expiry/target baseline drift all require stopping and investigating. Distinguish token/snapshot expiration from real row conflicts—never delete staging or target data to force a retry.

## 9. Implementation Order and File Ownership

| Order | Deliverable & Acceptance | Sole Edit Owner / Handoff Entry |
|---|---|---|
| A | Pin code/artifacts; isolated restore of V5 `2026102002`, prove API readability and version-acceptance compatibility; prepare full V6 candidate schema | Accounts: `cmd/migratectl/api.go`, `internal/migrate/{api_data.go,api_chunks.go,api_chunk_apply.go,native_runtime.go}`; Billing owns only its data contract, never borrowing user commands |
| B | Verify real source reader allow/deny, target migration identity, backup/restore, staging permissions and capacity | Parameterized Playbooks role; existing `selfhost_migration_listener` is target-only Docker/Doco-CD and cannot be used directly on two k3s clusters—add k3s adaptation instead of copying legacy generation code |
| C | Standalone listeners, Services, ESO, PVCs, network constraints, and Caddy routes on both ends; `apply` disabled by default | GitOps: `accounts-migration/` under V5 service root (locate from actual Flux source path first); V6 `services/prod-k3s-v6/web-saas-prod/accounts-migration/`; V6 Caddy solely via `services/prod-k3s-v6/ingress-prod/helmrelease.yaml`; trace V5 Caddy file from its source path rather than guessing |
| D | Manual Playbook resolves materials/verifies receipts in a restricted window, Flux reconciles deployment, E2E checks: unauth 401, wrong scope/peer reject, snapshot/preview, restart recovery | Integration execution owner; no pipeline buildout; standard business HelmReleases must not depend on optional migration component Readiness |
| E | Conflict-free apply to candidate DB, same-plan retry, per-table full fingerprint, backup populated candidate and restore in isolation | Accounts tx + Playbooks restore owner; Knowledge stores sanitized evidence only |
| F | Final delta / mutable-record diff plan, single-writer, and business cutover window | Separate business cutover decision; API snapshot/apply does not auto-authorize this phase |

GitOps stores parameters, refs, image digests, and toggles; Playbooks executes permissions, backup/restore, receipts, and secret node material; Accounts owns migration semantics; Knowledge records status. Only each file's owner edits it; handoffs include pinned `main` SHA, PR, artifact digest, failing items, and sanitized receipt paths—no extra handoff system.

Acceptance covers at minimum: dedicated reader table visibility plus write/escalation denials, TLS and 401 probes on both ends, wrong audience/job/subject rejections, source snapshot boundaries, missing-schema/unknown-field rejections, target unique-key conflict rollback, target baseline drift rejection, expired backup-receipt rejection, encrypted stage restart/resume, single apply / lost-response status / idempotent retry, full-row digests across scope, and live business checks on the candidate. Real production payments, email, and jobs must never trigger as a side effect of migration verification.

## 10. Current Open Items

1. Release baseline rejects live V5 `2026102002`, and V6 is not fully initialized; the API cannot become runnable merely by deploying.
2. Listeners, Caddy migration routes, k3s owner adaptation, and dedicated Vault records/migration credentials on both ends are not yet delivered.
3. Actual login and full RLS checks for V5 reader, target execution identity, and backup/restore still await acceptance.
4. WireGuard routes exist, but target Pod → source HTTPS TLS and observed source IP over WG are unverified.
5. The 42-table scope is not the entire database; existing mutable business records cannot be continuously overwritten conflict-free.

## References

- [Accounts Migration API v1](https://github.com/ai-workspace-services/accounts/blob/2c929048186cac559f5b2f1f6ab5f707d29a7969/docs/migrations/api-v1.md)
- [CLI Implementation](https://github.com/ai-workspace-services/accounts/blob/2c929048186cac559f5b2f1f6ab5f707d29a7969/cmd/migratectl/api.go)
- [Existing Playbooks Listener Owner](https://github.com/ai-workspace-infra/playbooks/blob/main/roles/selfhost_migration_listener/README.md)
- [V6 Status Archive](PROD-K3S-V6-规划与部署状态归档.md)
