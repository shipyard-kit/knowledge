---
title: PROD Selfhost Mainline Delivery Status (2026-10-07)
description: GitOps declarations -> IaC resources/CMDB -> Playbooks persistent disk, host & fresh empty DB schema -> Accounts migratectl user/identity logical copy & full business data owner -> Full business consistency & single-writer receipt -> Edge Gateway API ingress cutover -> Production business acceptance
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - gitops
---

# PROD Selfhost Mainline Delivery Status (2026-10-07)

## Mainline and Boundaries

GitOps declarations → IaC resources/CMDB → Playbooks persistent disk, host & fresh empty DB schema → Accounts `migratectl` user/identity logical copy & full business data owner → Full business consistency & single-writer receipt → Edge Gateway API ingress cutover → Production business acceptance.

- `xworktech.com` retains branding, legal, support, and store-review materials; `console.svc.plus` retains the console entry point.
- `accounts.svc.plus` / `billing.svc.plus` connect to Edge Gateway via mode-scoped CNAMEs and raw Host Worker Routes.
- Serverless is Cloud Run + PROD Supabase; Selfhost is `open-platform-prod / web-saas-prod` all-in-one + PostgreSQL.
- PROD Supabase is a dedicated read-only source; matched by normalized email while preserving PROD Proxy UUIDs, identities, subscriptions, quotas, and ledgers. Identity copy alone cannot substitute for full business consistency.
- Daily resource deployment uses GitHub OIDC/Vault/WIF. Initial bootstrap or permission-contract fixes are independent one-off operations; personal GCP logins are not prerequisites for routine releases.

## Confirmed Resource Facts

GitOps [#391](https://github.com/ai-workspace-infra/gitops/pull/391) is merged: `resources/svc.plus/prod/gcp/web-saas.yaml`, STANDARD `e2-medium`, separate 50 GB data disk, deletion protection, and OS Login; reuses `terraform/prod/svc.plus/gcp-cloud/xworktech/web-saas/terraform.tfstate`.

- [Initial plan 37458022020](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37458022020): approval environment `production` mismatched existing `prod` WIF claim.
- [Aligned plan 37460508241](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37460508241): existing `prod` OIDC succeeded; 8 to add, 0 to change, 0 to destroy.
- [apply 37461248828](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37461248828): OIDC succeeded and network/subnet/separate disk were created; firewall permissions, Organization Policy API, and external IP policy blocked subsequent resources, leaving VM/CMDB incomplete.
- [Incremental plan 37478158368](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37478158368): pinned IaC/GitOps SHAs and existing OIDC succeeded; 5 to add, 0 to change, 0 to destroy, preserving already-created resources.
- [Incremental apply 37478514735](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37478514735): still failed due to `orgpolicy.googleapis.com` being disabled and missing `compute.firewalls.create`; no VM created. A passing plan does not prove creation authorization is effective.

[Toolkit #1325](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1325) is merged, unifying the Selfhost controller's PROD approval environment to `prod` with its existing required reviewer. WIF subjects, IAM permissions, and existing Terraform state were not altered.

## Specific Contract for Resource Bootstrap Repair

The one-off bootstrap principal must reconcile and converge project roles for `github-actions-prod@open-platform-prod.iam.gserviceaccount.com`. Existing IaC identity bootstrap declarations include `roles/compute.securityAdmin`, yet the live apply lacked `compute.firewalls.create` — source declarations are not proof of live authorization.

1. Using a sufficiently privileged bootstrap principal, inspect live IAM and add project-scoped firewall management capability per existing declarations.
2. Bootstrap enables `orgpolicy.googleapis.com`; the organization policy admin converges the external IP policy against the fixed GitOps allowlist, allowing only declared instances rather than opening all instances.
3. Verify the daily runtime identity's capabilities for project, CMDB, and OS Login; never grant org-admin to the daily deployer as a shortcut.
4. Run an incremental plan against the same resource state, preserving created network/subnet/disk; stop immediately on any destroy/replace. Re-apply only after plan review passes.

The bootstrap Vault record contained only the project ID; this repair used a one-off account explicitly selected and renewed by the user, with credentials passed solely at runtime. The daily deployer does not self-elevate; routine resource releases continue using GitHub OIDC.

The user completed the one-off account login and authorized proceeding; the `identity` IAM/API target has genuinely converged,
state serial `8 -> 8`, protected resource fingerprint unchanged, and all three targets are no-op. The unified Shell control entrypoint automatically prepares pinned
IaC/GitOps sources with no placeholder checkout path required. See
[`scripts/cloud/bootstrap/gcp/PROD-SELFHOST.md`](../../scripts/cloud/bootstrap/gcp/PROD-SELFHOST.md).
Executed in two stages — `identity` and `external-ip` — each running plan → review summary → apply → re-plan to confirm no-op.
Invokes only the pinned IaC owner, reuses the original state, rejects destroy/replace and out-of-scope writes, and leaves the daily OIDC chain untouched.
Differences between old declarations and the existing Vault bucket were aligned by merged
[GitOps #394](https://github.com/ai-workspace-infra/gitops/pull/394); neither the bucket nor state key was migrated.
The live repair contract originated in [IaC #401](https://github.com/ai-workspace-infra/iac_modules/pull/401) and is now unified under the Shell owner;
the control entrypoint pins that owner and declaration SHA instead of executing mutable `main`.
Live inspection of the external IP policy discovered that the old project policy's parent was the numeric project ID with an existing instance allowance.
The initial plan was correctly rejected due to parent `ForceNew`; GitOps #395 / IaC #403 preserve the old allowance,
declare the numeric parent, adopt the policy in the original state, and add only the `web-saas-prod` allowance.
On 2026-10-07 the external IP policy converged live: original resource state serial **4 → 5**, protected resource fingerprint unchanged;
updated only the existing policy, preserving the `open-platform-prod` legacy instance allowance and adding `web-saas-prod`, with zero destroys/replacements.
Approved plan digest: `5755a064184316dabcdc5b2a6c3d9762885b1db89f87f876ae8f452863cdc2bf`.
Both bootstrap receipts show `converged` and `database_cutover_approved=false`.
The routine resource [OIDC plan 37493269747](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37493269747)
succeeded with **4 to add, 0 to change, 0 to destroy** (VM, two firewall rules, and OS Login), pinning IaC `ee876e29101d251ed19fadb00a3a3f0bcd1987d6` and GitOps
`f5083eb7c60d187a648d757d87953ffb59a7e056`, reusing the original resource state.
[Resource apply 37493634930](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37493634930)
completed **4 to add, 0 to change, 0 to destroy**: `web-saas-prod` is `RUNNING` with STANDARD, deletion protection, and OS Login enabled, and separate data disk verification passed.
That run failed during the subsequent CMDB generation stage; resource creation alone does not equal full-pipeline success.
[IaC #404](https://github.com/ai-workspace-infra/iac_modules/pull/404), [#405](https://github.com/ai-workspace-infra/iac_modules/pull/405), [#406](https://github.com/ai-workspace-infra/iac_modules/pull/406), and [#407](https://github.com/ai-workspace-infra/iac_modules/pull/407) are merged: they verify the exact WIF principal, query the specified project's OS Login API, and log only HTTP status, exception type, or account count — never tokens, profiles, or keys.
[apply 37497921330](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37497921330) was 0/0/0, yet profile resolution still failed; IAM was not widened and keys were not registered by guesswork.
With diagnostic owner pinned to `4d7f2eeb4cfef7a62427296d25c8e127fccaae6c`,
[plan 37500096383](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37500096383) succeeded with no changes;
[apply 37500322590](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37500322590) was 0/0/0, but the API returned no POSIX account list.
[IaC #408](https://github.com/ai-workspace-infra/iac_modules/pull/408) adds first-time profile initialization: only under the exact WIF principal when POSIX is missing, it imports an unused 1-minute public key (private key deleted before import, public key revoked immediately), then re-queries; revocation failure rejects CMDB. 43 renderer and Shell contract checks plus CI passed and merged; pinned owner `b2ebd57ae10b34b0c72af48acc95fe0f95da0fec`'s [plan 37501153551](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37501153551) had zero changes, and
[apply 37501354395](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37501354395) succeeded end-to-end with 0/0/0, persistent disk verification, CMDB generation, S3 publishing, and artifact attachment.
`gcp-prod-web-saas-inventory` artifact `11430250658`, digest `sha256:9cf10d6e659d22acb0602fd3e490921545b88b7fff7f602277782fe9870aec2d`.
Live evidence exists for the resource phase; host/DB initialization and primary database cutover had not yet begun.

Accounts native initialization artifact: `ghcr.io/ai-workspace-services/accounts:sha-ddee4b01778fd1d1d644a1bc936624c81ec76093`,
manifest digest `sha256:feabb7179713ff57914ad20e2afc6816414672edf7d480d6035e2d9c667b6f30`,
SQL SHA256 `842cef3beb98ef819dc854ecdf5f85683233641a0cd85a9156b30ad59f7e0206`.
CI publishing evidence does not prove the target host has pulled, initialized, or achieved full business data consistency.

## PROD Native Standby Caller

Playbooks [#593](https://github.com/ai-workspace-infra/playbooks/pull/593) and
[#594](https://github.com/ai-workspace-infra/playbooks/pull/594) merged the host standby role and pinned action;
70 local data-contract checks plus CI separate-disk / PostgreSQL 17 checks passed.
Playbooks [#595](https://github.com/ai-workspace-infra/playbooks/pull/595) adds image binary eligibility checks before mounting the production data directory, along with an isolated runner contract using private `known_hosts` and disabled SSH multiplexing. It projects only PostgreSQL from pinned GitOps compose, verifies the separate disk, empty-database eligibility, and paused app/CD writers, without initializing business schema or inserting data.
IaC [#409](https://github.com/ai-workspace-infra/iac_modules/pull/409) merged the time-limited OS Login / runner `/32` access action bound to the original CMDB digest and live VM/disk facts for the same run/attempt, revoking access even on failure.

The existing `selfhost-orchestrator.yml` added `operation=native-standby` with no new dispatch inputs.
It allows only immutable `v*` tags, PROD/GCP/xworktech/web-saas/svc.plus, online mode, and `dns_mode=none`.
It validates the reviewed successful resource run, workflow/commit/tag/attempt, artifact ID/ZIP digest, and raw CMDB/inventory digests, re-attaching only the original artifact to the approved Selfhost workflow without hand-written CMDB.
It then invokes pinned IaC and Playbooks owners, publishing the standby receipt only after real host checks and temporary access revocation pass.
`schema_initialized=false`, `database_cutover_approved=false`; the legacy UAT `deploy+init` guard remains,
and this intermediate stage must not be treated as DB initialization, full copy, or production release completion.

SSH tightening plan [37509129291](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37509129291)
showed 0 to add / 1 to change / 0 to destroy, yet only added an internal range while keeping the old default entry; apply
[37509812845](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37509812845)
was cancelled before approval with no resource changes made.
[Google provider 7.46.1's diffSuppressSourceRanges](https://github.com/hashicorp/terraform-provider-google/blob/v7.46.1/google/services/compute/resource_compute_firewall.go)
suppresses removal of default `0.0.0.0/0` when replacing one element with one element.
GitOps expresses the same internal `/24` as two `/25` blocks so the plan explicitly removes the public default range; IaC's pre-access check also verifies the live firewall has no public range. Re-review [plan 37510472481](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37510472481)
explicitly removed `0.0.0.0/0` and added two internal `/25` blocks;
[apply 37510999229](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37510999229)
succeeded end-to-end with 0/1/0, protected disk, CMDB, S3, and artifact checks passing.
Original artifact `11435337628`, ZIP digest
`sha256:a25f787b3f6c3305cdf51fca4aefeb20f716991e9310b309cfbd0de01f688bc3`;
CMDB and inventory bytes unchanged. Control config pins this acceptance evidence; unaccepted resource receipts reject standby deployment.
The pinned caller shipped via Toolkit [#1331](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1331)
as `v2026.10.07-r1`. The first live [native-standby 37512354869](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37512354869)
passed original resource artifact, OIDC/Vault, and IaC temporary access checks and installed Docker; it then halted at the existing container check because newer Docker's lowercase `error: no such object` tripped the old guard. Failure occurred before data disk preparation — PostgreSQL did not start, no schema/data were written, IaC keys and temporary firewall rules were revoked cleanly, and no success receipt was published.
Playbooks [#596](https://github.com/ai-workspace-infra/playbooks/pull/596) accepts only case-normalized "object not found" for the exact target with exit code 1, rejecting all other Docker/permission errors; full inspect output is suppressed to protect container environment variables.
Four new regression tests and separate-disk / PostgreSQL 17 CI passed; the caller pins the new owner for retry.
Source code, CI, and resource acceptance never substitute for host/database acceptance.

Round 2 [37517922011](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37517922011)
used `v2026.10.07-r2`, prepared, mounted, and verified the separate disk, and confirmed PostgreSQL 17 binary eligibility for the pinned image.
The container was created but crash-looped, failing 30 readiness checks; business schema/full copy did not start, no success receipt was published, and IaC temporary access was revoked cleanly.
Playbooks [#598](https://github.com/ai-workspace-infra/playbooks/pull/598)
fixed bind parent-directory ownership for nested `PGDATA`: it resolves UID/GID from the exact image and updates only the real non-symlink parent directory to mode `0700` without recursion, moving, deleting, or recreating existing databases. The official entrypoint only chowns `PGDATA`, not a root-owned bind parent directory. CI 37520394869 reproduced the permission failure on a disposable PostgreSQL 17 instance and confirmed same-container recovery; run receipts store only a boolean for permission failure from raw private logs without publishing DB logs. Toolkit #1334 merged and `v2026.10.07-r3` triggered [37520882685](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37520882685), which still failed readiness; Round 4's successful live acceptance is recorded below.

Native schema owner Playbooks [#597](https://github.com/ai-workspace-infra/playbooks/pull/597) merged:
defaults to dry-run (missing DB dry-run does not create a DB); explicit apply runs `migratectl init` from the pinned Accounts image, overriding the service entrypoint.
It does not start the app, read source data, seed, or reset, and preserves the fresh empty DB on failure. Toolkit [#1333](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1333)
merged the independent data approval and live standby evidence caller and passed CI; Round 4 set live standby accepted to `true`, while production review config was still pending so initialization had not run. Existing production data scripts require `prevent_self_review=true`, whereas config remained `false` with the sole reviewer identical to the triggerer; independent review was requested without weakening environment protection or data guards.

Round 3 [37520882685](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37520882685)
used `v2026.10.07-r3`: the parent-directory ownership fix ran, yet the container still restarted and failed readiness; temporary access revoked cleanly, with no success receipt, schema init, or data copy. Live localhost Ansible reproduced a second credential-rendering bug:
an unnamed `include_vars` overwrote the task-level standby dictionary, producing 32 common keys and an empty PostgreSQL password.
Playbooks [#599](https://github.com/ai-workspace-infra/playbooks/pull/599) isolates tuning defaults inside a namespace, and the real renderer confirmed exactly two PostgreSQL keys with verbatim password. Recovery is allowed only for a matching owner/GitOps/image container with missing password, truly empty `PGDATA`, and no `PG_VERSION`; existing clusters or containers missing the ownership marker are rejected, with zero file deletion, migration, or reset.
Diagnostics emit only fixed statuses, booleans, and known error codes — no raw logs or env values; live production acceptance requires rerunning the new pinned release.

Billing [#44](https://github.com/ai-workspace-services/billing-service/pull/44) merged the standalone incremental SQL and checksum manifest for `cloud_vendor_costs`, boundary `2026100601 → 2026100701`;
PR/main PostgreSQL 17 CI and main image Pipeline succeeded on source `5b7285bf49af12983027f7624d196ab3f2b1804f`.
SQL digest `a7133f3ef2ea9013a055cfd1442a7488d2b837f289e0f5d9b61624d4fde9bc53`,
verified 12 native columns, zero seed rows, index/unique key/upsert, and rejection of duplicate DDL. It adds only Billing's own table without replaying shared Accounts tables; bounded `migratectl` owner integration/execution remains pending, and full business consistency must cover 52+1 tables.

## Remaining Code and Runtime Gates

| Item | Status |
| --- | --- |
| PROD `deploy+init` support | GitOps #393 (PROD Doco-CD & `/data/postgresql` bind) and Playbooks #592 (separate disk, exact CMDB, empty-DB owner) merged; Linux CI verified formatting, mount, idempotent recovery, and fail-closed behavior. VM and trusted resource CMDB completed; PROD `native-standby` caller integrated; Rounds 1–3 failed standby with temporary access cleaned up; Round 3 restarted after permission fix, Playbooks #599 isolated credential vars and guarded empty-dir recovery; Round 4 `37526370757` fully passed separate disk / PG17 / empty DB / paused writers / access revocation; current UAT-only DB operation guard retained |
| Latest schema & container artifacts | Accounts [#194](https://github.com/ai-workspace-services/accounts/pull/194) delivers 52-table native SQL & `migratectl init` with pinned hash, empty-DB guard, transaction lock, timeout, default dry-run, zero business rows, and clean version receipt. Local & final PG17 CI passed, merged as `ddee4b01778fd1d1d644a1bc936624c81ec76093`; post-merge [CI 37500884987](https://github.com/ai-workspace-services/accounts/actions/runs/37500884987) published the full-SHA image; Playbooks #597 owner merged; caller #1333 merged and accepted live standby, independent review & real init pending. Billing #44 `cloud_vendor_costs` SQL/main CI qualified, Playbooks #600 bounded incremental owner merged & passed live PG17; production caller/execution pending; non-empty DB rebuild prohibited |
| `migratectl` + full business copy | `migratectl` currently handles Users/Identities/Sessions; full owner for subscriptions, quotas, ledgers, and other business tables pending integration |
| GTM / CNAME | Edge #28/#29, IaC #398/#400, Toolkit #1326 merged; Serverless DNS caller uses pinned IaC reusable workflow, PROD gateway routes via protected Edge entrypoint. GitOps #392 activation awaits Vault contract and live UAT/prod ingress evidence |
| Writer protection | Target Accounts/Billing and Doco-CD must remain paused during init, copy, and consistency verification; runtime guards for Accounts' root/sandbox/review bootstrap, Proxy rotator, default catalog/overlay writes, and Billing background writers remain pending — cannot rely solely on zero gateway traffic |
| Primary DB cutover | Read-only source baseline complete; target full business consistency, final catch-up, and trusted cutover receipt pending — production stays on Serverless |
| UAT → PROD Full promotion | UAT two-hop sync, upgrade/rollback/re-upgrade, and business qualification verified separately; fresh empty PROD DB does not qualify Full upgrades |

For detailed architecture and free-tier quotas, see Knowledge Whitepaper sections 7.2.1–7.2.2; eight mainline tasks are in 12.3; documentation [knowledge #106](https://github.com/ai-workspace-services/knowledge/pull/106) is merged.

## Owner / Caller Refactor and Acceptance Order

- IaC [#399](https://github.com/ai-workspace-infra/iac_modules/pull/399): one-off bootstrap API declaration and VM dependency; 15 local GCP contract checks and `terraform validate` passed, not proof of live IAM application.
- IaC [#398](https://github.com/ai-workspace-infra/iac_modules/pull/398), [#400](https://github.com/ai-workspace-infra/iac_modules/pull/400): merged provider and exact GitOps SHA, caller/environment validation, reusable workflow, and stable API alias protection; 21 provider/request checks plus migrated legacy/GTM DNS behavior tests passed.
- Edge [#28](https://github.com/ai-workspace-services/edge-gateway/pull/28), [#29](https://github.com/ai-workspace-services/edge-gateway/pull/29): merged shared Accounts/Billing mode, full data cutover gate, and same-run/commit/plan time-limited deployment authorization. Old PROD controllers cannot bypass this entrypoint.
- GitOps [#392](https://github.com/ai-workspace-infra/gitops/pull/392): mode-scoped CNAME declarations for Accounts/Billing; activated only after caller/owner migration verification.

This branch covers control plane only: Serverless preflight pins GitOps SHA and every downstream lane uses that same SHA; Cloudflare changes delegate to `iac_modules/.github/workflows/cloudflare-serverless-domains.yml@a7ac40fb0c3e620bdec89edd72b172afefc1f2ee`. Stable GTM API aliases are invoked separately by Edge's guarded caller calling the IaC action; the Serverless publisher must not rebind them. HTTP checks for brand homepage, console, CORS, and static assets are retained. All PROD legacy Edge deployments are skipped; legacy UAT release entrypoints remain unchanged.

The frozen legacy DNS executor is kept temporarily solely for existing regression checks; delete it only after live UAT owner → caller verification. Before activating new GitOps declarations, stop or drain existing runs using the old owner/Edge source so old callers cannot overwrite routes. Vault job/workflow claims and environment protection for the new reusable workflow must be verified live; PR/local CI does not prove authorization works.

SIT/UAT/PROD Vault role sources have been updated with the single pinned IaC workflow SHA above; repositories, existing ref restrictions, and token policies were not expanded. After merge, sync via the existing Vault role apply process before live owner/caller verification. Source allowlists do not prove live Vault state; PROD still permits only version tags and release branches.

Merge order: IaC owner → Toolkit caller & Edge guarded release entrypoint → GitOps declaration activation. Actual primary DB cutover continues to wait for full business consistency and single-writer receipts; identity copy, routing plans, or DNS convergence cannot substitute for it.

## Round 4 Live Standby Acceptance (2026-10-07)

[37526370757](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37526370757) (`v2026.10.07-r4` / `2b239ba604483e172c68407fcf3dea5a48e30854`) fully succeeded. Pinned Playbooks `c6a4cb6c54c7e6dd2d63c43767f44a228385312a` repaired the missing password on the container matching the exact ownership marker, image, and zero database files; PostgreSQL 17, separate persistent disk, empty business DB, paused app/CD writers, IaC temporary key/firewall revocation, and original CMDB preservation all passed.

Success artifact `prod-native-standby-receipt` ID `11442304366`, ZIP digest `sha256:fe5afc9f409d35fcf095f5648938f5c1f5c355968de8341cf029045179012714`, raw receipt SHA-256 `d4bee2cf17648099732a14506b8572d0da9feb83d0db8e0507596d7306d0b9ce` downloaded and verified. Initialization config binds this run/attempt/tag/SHA/artifact/hash with `standby_accepted=true`; this does not mean schema or data have been written. Independent production review remains pending; the initialization caller checks for live independent approval before reading Vault or opening access — self-review bypass is rejected. Primary DB stays Serverless.

## Native Incremental Tooling & Billing Bounded Owner Qualification

Billing #44 SQL and Playbooks [#600](https://github.com/ai-workspace-infra/playbooks/pull/600) owner merged; [37529510281](https://github.com/ai-workspace-infra/playbooks/actions/runs/37529510281) fully succeeded, verifying 52-table native init + 53rd table incremental migration, idempotent rerun, and bad-digest rejection on a disposable PostgreSQL 17 instance. Round 1 (`37527995099`) found the old tool required historical SQL for the current version; Accounts [#195](https://github.com/ai-workspace-services/accounts/pull/195) fixed bounded source to require only SQL-free metadata for the applied checkpoint plus the exact-hash SQL for the next migration, with no `down` or replay of old schema.

Merged Accounts source `ac3239a6ddb89fd49c2b15416bf5f6ea588c6797`'s [main CI 37529455394](https://github.com/ai-workspace-services/accounts/actions/runs/37529455394) built and published `ghcr.io/ai-workspace-services/accounts:sha-ac3239a6ddb89fd49c2b15416bf5f6ea588c6797`, digest `sha256:8a8d92fc2d7cc8a8855400970bb971436fc117bd39366595f55f7e1283a1e961`; native SQL hash / 52 tables / version `2026100601` unchanged, and current init config pins this prebuilt image and Playbooks `96065b03b2e0e3d329f6f9a5ed7aff5fe521dbd2`. Live production still requires registry pull, compiled manifest verification, and target guard receipts; qualification is not production execution. Billing production caller and live init / incremental / full business copy / cutover continue behind gates; production schema writes await the requested independent review config.

## Billing Native Incremental Production Caller

`native-billing-plan` / `native-billing` use the existing `selfhost-orchestrator.yml` operation; dispatch inputs remain 25,
default operation remains `plan`, and the original UAT-only path is unchanged. Toolkit checks only the current independent PROD review, successful resource / standby / actual init
run/tag/SHA/attempt, and original artifact bytes — it runs no host or database commands. Pinning Billing checkout
`5b7285bf49af12983027f7624d196ab3f2b1804f`, Playbooks `96065b03b2e0e3d329f6f9a5ed7aff5fe521dbd2`,
and published Accounts `ac3239a6ddb89fd49c2b15416bf5f6ea588c6797` image/digest, the bounded executor upgrades only version
`2026100601` to `2026100701`: 52+1 tables, zero business rows, no seed/down/reset, app/CD writers kept stopped.

Production initialization has not yet run, so `.github/config/prod-native-billing.yaml` keeps `initialization_accepted=false` with empty actual init run/artifact/hash; CI, dry-run, standby success, or hand-written receipts must never be entered as actual init success.
Only after retrieving an actual apply receipt, verifying cleanup, and checking the raw artifact may that acceptance record be updated via PR.
Control guards reject unaccepted initialization before reading credentials or opening access; IaC always cleans up same-run temporary access, and schema evidence is published only after cleanup succeeds. All original resource/standby metadata derive from accepted live runs with zero hand-written CMDB.
Dry-runs do not modify schema, and an actual upgrade does not prove full business copy or cutover; full business copy, final catch-up, single-writer, and production ingress acceptance are still required.

## Full Business Copy & Compare Owner → Caller (2026-10-07)

Playbooks [#601](https://github.com/ai-workspace-infra/playbooks/pull/601) merged as
`0faff281de9cefa29ab01595cc40c7d2c60b08fc`, pinning execution owner to reviewed commit
`7e9b16fa6c83a2dd8bafc22dca5870e06154253f`. Isolated PostgreSQL 17
[run 37540184936](https://github.com/ai-workspace-infra/playbooks/actions/runs/37540184936)
passed production-container stdin script launch, dry-run, 53-table copy/compare, 1,003-row ledger pagination, big-integer precision, and zero-credential Docker config checks.
Round 1 missed the version-tracking table created separately by `InitializeNative`; the test was fixed and rerun with no production SQL or data executed.

The new Toolkit caller reuses `selfhost-orchestrator.yml`, adding three operations while keeping the original 25 inputs and default `plan`.

| operation | Behavior | Prerequisite Evidence |
| --- | --- | --- |
| `native-business-plan` | Read-only catalog/user dry-run; does not download large business tables or write target rows | Actual resource, standby, native init, and Billing incremental success receipts |
| `native-business-copy` | Single source snapshot, 1,000 rows/batch copied to zero-row 53-table target with table-by-table compare before commit | Same as dry-run; rejects immediately if target contains any business rows |
| `native-business-compare` | No target writes; re-reads same source snapshot and full target, comparing users and business references by email | Above evidence plus raw complete receipt from actual copy |

Before reading credentials or opening access, it verifies the current independent PROD review, pinned tag/SHA, every actual successful run/attempt,
workflow/repository, artifact ID/digest, and raw receipt bytes. Original CMDB stays unchanged, pinned IaC owner opens and always revokes access in the same run,
and redacted business receipts are published only after clean revocation. Toolkit adds no host, database, cloud, or DNS execution.

Uses published Accounts image `sha-7b3112eb09ec1e7fbb9d35f25029818d8500980f`, digest
`sha256:339e7e840a5de627833e67f6dce74145a8db8c22f6ebe11a6dca9cc9cd3e35cd`,
native Accounts SQL `842cef3beb98ef819dc854ecdf5f85683233641a0cd85a9156b30ad59f7e0206`,
and Billing SQL `a7133f3ef2ea9013a055cfd1442a7488d2b837f289e0f5d9b61624d4fde9bc53`.
The host only pulls and verifies the compiled manifest of this image; no on-host builds.

The source must be the approved PROD session pooler `readonly_release.PROJECT_REF` (5432/TLS);
`migratectl` verifies the actual role and full RLS visibility while source RLS stays enabled.
The new caller reads `PROD_SUPABASE_READONLY_DSN` only from `kv/prod/database-upgrade`, never reading UAT credentials across environments.
Vault policy source allows the current PROD path and the role binds the original workflow/version tag; source does not prove live Vault config.
`source.identity_sha256` is the digest of the approved Host/Port/Database/Role JSON (password excluded);
never populate a pending contract using a value computed directly from runtime credentials. Runtime connections must match this digest.
Connection credentials pass via SSH/container stdin, never written to host env files or persistent Docker config; registry auth lives only in a private temporary tmpfs directory.
Receipts contain only source/snapshot/catalog digests, per-table row counts and digests, scope/version/time, and read-only status — no business rows, emails, or Proxy UUIDs.

`.github/config/prod-full-business.yaml` currently has `ready=false / identity_sha256=null`,
all init/Billing/copy acceptance flags `false`, and all actual receipt fields empty. Real prerequisite receipts must be collected, reviewed, and updated via PR —
never filled from CI, dry-runs, or hand-written receipts. Independent PROD review is still not successfully configured, so production primary DB remains Serverless.

Both copy and compare explicitly report `source_writers_paused=false`, `final_catchup_complete=false`, and `database_cutover_approved=false`.
They prove consistency only for their respective snapshots and cannot automatically cut over Edge/CNAME. Remaining gates include source business writer freeze, final catch-up, full consistency within 10 minutes,
single-writer proof for Accounts/Billing against the same primary DB, and production ingress acceptance. Current tooling rejects baseline copy onto tables with existing business rows;
aligning the non-empty UAT target with 23 users under different UUIDs requires separately reviewed reference-by-reference reconciliation, never wiping the target.

Legacy identity-domain export/import is `LEGACY` and kept while existing callers remain; review deletion conditions only after 53-table copy and live owner → caller acceptance complete. Identity-domain import receipts cannot substitute for full business consistency.
