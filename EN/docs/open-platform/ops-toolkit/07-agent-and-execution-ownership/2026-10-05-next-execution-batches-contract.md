---
title: Draft Execution Ownership Migration Contract (P3 / P4 / Cross-Cutting Convergence)
description: Accounts API invitation for declared-network has moved from the mixed Toolkit bootstrap path to the Playbooks owner action xconnect-network-bootstrap, pinned at owner SHA 18fa333e5d7614…
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - operations
---

# Draft Execution Ownership Migration Contract (P3 / P4 / Cross-Cutting Convergence)

## 2026-10-07 XConnect Accounts Invitation Owner/Caller Cutover

`declared-network`'s Accounts API invitation has moved from the mixed Toolkit bootstrap path to the Playbooks owner action `xconnect-network-bootstrap`, pinned at owner SHA `18fa333e5d76143f2a3a3ce94b1766a04003ebd8`. Playbooks consumes only the Toolkit-validated private request and runtime service token, calls the Accounts bootstrap API, and writes a mode-`0600` private handoff; it neither logs into Vault nor persists the invitation.

Toolkit retains GitHub OIDC, the Vault role, pinned GitOps/owner SHAs, target selection, and private invitation persistence. The new `xconnect-network-invite-handoff` action accepts only the exact network/gateway handoff returned by Playbooks and writes it to the Vault KV path scoped to this run/attempt.
`.github/scripts/xconnect-network/bootstrap.sh` remains frozen and is no longer a workflow caller; do not delete it until a live prod/custom declaration completes Accounts HTTP 201, exact response verification, Vault write receipt, and downstream single-use invitation consumption checks. Only offline mock/contract evidence exists today — no Accounts API call or Vault write has run, and this does not constitute UAT completion.

## 2026-10-07 XConnect Lab IaC Lifecycle Owner/Caller Cutover

Terraform preflight/prepare/apply/cleanup in `xconnect-zero-cloud.yaml` have moved to the `xconnect-lab-lifecycle` action pinned at IaC owner SHA `d7e49189a5de9c105a940f1c79abfb3b2b33bbd4`. The owner handles only exact run state, Terraform plan/apply/destroy/output/state evidence, AWS provider facts, lease object CRUD, and sanitized diagnostics; it never invokes Toolkit scripts, SSH, Ansible, systemd, or the Accounts API. `run.sh` continues handling inputs, GitOps topology, release artifacts, and dispatch of unmigrated phases; legacy `prepare.py`, `lease.sh`, and `terraform-diagnostics.py` stay frozen pending real apply/failure/cleanup UAT before removal.

Local mocks cover same-plan apply, private outputs, exact state show, allowed resource sets, empty state after destroy, and lease create/delete; AWS, Terraform remote state, and real resource actions have not yet executed. External Gateway SSH keys are handed off by Toolkit alone as mode-`0600` secret files; live host execution still awaits cutover to the Playbooks owner.

Verification baseline: Toolkit `ec7bc9b1`, Playbooks `14f6196b`, IaC `71746d06`. This file is a code-level assessment and follow-up gate — **not an implemented, merged, or accepted record**. For the P2a owner, see IaC #392. All subsequent batches follow owner → caller → verification → cleanup; no auto-merging, no admin permission changes, no reading real credentials, and no live cloud/host actions.

## P3: Do Not Move Mixed XConnect Scripts Wholesale

The current caller is `.github/workflows/xconnect-zero-cloud.yaml`: lab uses `run.sh` phases `validate/topology/download/preflight/prepare/apply/setup/bootstrap/gateway/one/verify/observability/node-observation/cleanup`; existing One directly calls standalone `deploy.sh`; extra nodes directly call `enroll-node.sh`. Contract tests and runbooks also reference legacy paths, so caller cutover must cover each one.

| Existing Path / Behavior | Owner & Proposed Split | Gates That Must Be Preserved |
| --- | --- | --- |
| `run.sh` input, ref, GitOps validation, and phase dispatch | Toolkit thin control adapter | Fixed environment/run/release; backend ready before apply; apply attempted + outputs before deploy; observation window opens only after verify |
| `run.sh` Terraform init/plan/apply/output/show/destroy/state list and diagnostics | IaC execution entrypoint | Separate backend identity from Provider OIDC; private logs; cleanup does not overwrite failed-apply evidence; cleanup checks exact run from live state; completes only when state is empty after destroy |
| `lease.sh` S3-compatible put/list/get/delete | IaC lease state adapter | Explicit bucket/endpoint/prefix/run/expiry; never takes over other runs; complete pagination; failure never reports cleanup success |
| `lease.sh` expiry judgment, cleanup inputs, and `gh api .../dispatches` | Toolkit orchestration | Validates recorded run/ref and expiry; separates approval from dispatch; dispatch receipt ≠ resources deleted |
| `deploy.sh` / existing-One / `enroll-node.sh` host install, identity, join/up, systemd, WireGuard, and remote health | Playbooks Roles | Explicit target/SSH trust, device/network/gateway identity, immutable binary/release, run scope; idempotent reruns preserve identity; rejects cross-env/wrong host |
| Accounts API bootstrap/invite and gateway owner reconciliation | Accounts service writes owned by Playbooks parameterized owner; Toolkit retains OIDC/Vault auth, secret handoff, and final gates; host join stays in Playbooks Roles | Never treat API success as host success; invite is a single-use sensitive file; never label mutating invite creation as a non-mutating rehearsal |
| `desktop.sh` / `node-observation.sh` host probe | Playbooks restricted health entrypoint; wait window/aggregation remain in Toolkit | Timeout ≤ lease expiry; `SUMMARY_ONLY` / `UNVERIFIED` pass through unchanged rather than being translated into acceptance success |

### Reuse and First Sub-Batch

Playbooks already provides `deploy_xconnect_one.yml` (`roles/vhosts/xconnect_one`), `deploy_xconnect_gateway.yml` (two-stage identity/enrollment, `roles/vhosts/xconnect_gateway`), and `deploy_xconnect_observability.yml`. Review those Roles' inputs, runtime identity, and failure semantics first; fill only the gaps rather than duplicating an equivalent lab-only implementation.

P3a should start by converging One enrollment's host execution/health: take an explicit CMDB target or controlled existing-host runtime binding plus private invite/binary/CA files, outputting a non-sensitive device/network/runtime receipt. Gateway identity/enrollment, Terraform/lease, and desktop/observer follow as separate sub-batches. Existing One currently gets its target from a Vault source record; refactoring must not replace that with a GitOps IP or `NODE_ID` wildcard discovery.

### Observed Risks That Must Not Be Inherited as New Defaults

- `enroll-node.sh` POSTs Accounts bootstrap before checking `MODE=dry-run`; it creates real invites and is not a no-change rehearsal.
- Host discovery uses a `Name` wildcard picking the first IP; missing hosts and failed SSH still allow exit `0`. New host acceptance must fail closed, and invitation-only runs must use a distinct state rather than being called `deployed`/`enrolled`.
- The script uses `ANSIBLE_HOST_KEY_CHECKING=False` / `accept-new`; the new route must declare a trusted `known_hosts` source and fail gate rather than silently widening trust.
- Vars files are deleted only after Ansible succeeds; the new caller must clean up with `always`. API failure bodies, `join_uri`, device credentials, and host state must never enter public logs/artifacts.
- The observation external-gateway branch only waits until expiry and returns `SUMMARY_ONLY`; that is not One or Gateway data-plane acceptance.

The acceptance matrix must cover at minimum: fake Accounts API + fixture inventory, missing/mismatched target, wrong device/network, expired/used invite, owner missing, SSH trust failure, service/handshake failure, idempotent identity preservation, and `always` secret cleanup. Real acceptance must record owner/Toolkit/binary SHAs, environment/target/run, actual Role, and overlay handshake/private traffic; keep legacy scripts whose callers are not yet covered.

### 2026-10-07 Host/Service Caller Cutover Gate

The gates below track per-chain handoff status. Playbooks [#622](https://github.com/ai-workspace-infra/playbooks/pull/622) is merged at pinned SHA `18fa333e5d76143f2a3a3ce94b1766a04003ebd8` with Roles `xconnect_one`, `xconnect_gateway`, and `xconnect_lab_runtime`, plus new trusted-target runtime/evidence actions covering `gateway_identity/gateway/gateway_reconcile/one/gateway_verify/one_verify`. Accounts device-bound invitation reuses existing `scripts/node_deploy/xconnect_stage.py` rather than adding a duplicate invitation implementation.
Offline owner evidence does not replace trusted lab host keys, private probe URLs/markers, or live runtime evidence. Therefore `run.sh setup/bootstrap/gateway/one/verify`, `xconnect-existing-one-uat/deploy.sh`, and `enroll-node.sh` remain frozen callers and must not be deleted merely because Role files exist or syntax checks pass.

| Gate | Owner Completion Criteria | Offline Evidence | Live UAT Receipt | Current Status |
| --- | --- | --- | --- | --- |
| H1 Trusted target handoff | Toolkit supplies exact host/user, private key, and pre-reviewed `known_hosts`; Playbooks rejects empty targets, wildcard discovery, and `accept-new` | Owner covers missing/mismatch/host-key failure | Owner SHA, target, host-key fingerprint, Ansible recap | OWNER-READY; caller lacks declarative trusted host-key source, still frozen |
| H2 Accounts device invite | Playbooks parameterized service owner supports gateway/one, fixed network/device/role/TTL, and writes private handoff; Toolkit handles only Vault token handoff | Reuses existing node-deploy invitation owner and its tests | HTTP 201, exact network/device/role, invite consumed once | REUSE; caller handoff for exact lab target/contract and live consumption pending verification |
| H3 Gateway identity/enroll/reconcile | `xconnect_lab_runtime` separates identity, join, and peer reconcile; reruns with existing credentials do not consume invites; 401 rotation must be explicit | Role contract, syntax, and runtime action mock passed | Gateway identity preserved, live config generation, timer active | OWNER-PARTIAL; reconcile added, 401 rotation equivalence and runtime behavior pending verification |
| H4 One deploy | `xconnect_one` consumes immutable binary, CA, one-time invite, and exact target; deletes runner/remote invite even on failure | Exact-target runner and private-input cleanup negative cases passed | Joined device/network, credential valid, runtime applied | OWNER-READY; caller still mixed into deploy scripts, not yet live-accepted |
| H5 Data-plane acceptance | Playbooks owner returns sanitized receipt containing One/Gateway status, exact peer handshake age, TLS/SNI, and private ping/HTTP; any missing item fails | CLI rc/state/credential, runtime peer binding, multi-config, stale handshake, and probe negative cases passed | Same run/attempt handshake, private traffic, and live runtime receipt | OWNER-READY; missing private probe declaration; does not claim Gateway CLI status is a signed receipt |
| H6 Existing-One split | Release fetch/validation stays in Toolkit; Accounts writes move to service owner; Gateway/One host ops move to Roles; observation owner reuses existing action | Each owner mocked independently without calling Toolkit scripts | Fixed owner/binary SHA + exact host/network + H2–H5 receipts | BLOCKED: legacy 527-line script still mixes four side-effect classes |

Execution order must be H1 → H2 → H3/H4 → H5 → caller cutover → live UAT → legacy deletion.
H2's HTTP 201, H3/H4's Ansible success, or the existing observation action's `SUMMARY_ONLY` cannot individually satisfy H5. Until migration finishes, this repo's contract tests continue asserting that all five lab host stages and both standalone legacy callers remain present, preventing deletions made solely to turn the scanner green.

## P4: Separating SMTP Secret Manager From Vault

The only primary caller found is the Accounts-only SMTP sync step in `serverless-orchestrator.yml`. It runs before Cloud Run deploy, sharing the validated GitOps project and Google authentication. LandingZone's SMTP notification reader is a separate contract and is not opportunistically migrated in this batch.

Toolkit retains the Vault OIDC/Token boundary, environment KV path reads, `404` unseeded-credential resolution, required username/password validation, project/release/run binding, private runtime input, and `always` cleanup. IaC provides a parameterized Secret Manager executor: explicit project/secret names, private payload file, API/read/write verification, value comparison and version idempotency, and structured sanitized receipts — knowing nothing about Accounts, Vault paths, or environment topology.

### State and Security Contract

- Vault `404` means control-plane `not_seeded`, which does not automatically claim Accounts disables email; actual readiness/config requires separate acceptance. Existing paths missing required keys still fail.
- Missing permission to list services means `unknown`, not `API disabled`. Do not auto-enable APIs or alter IAM by default; if an API is disabled, return the true blocked reason for an authorized operator to resolve.
- Legacy create/add failures could warn and exit `0`; the new owner must report explicit per-secret statuses (`unchanged`/`created`/`version_added`/`failed`), never treating exit `0` as both secrets synced. Whether Toolkit allows non-production degradation requires an explicit policy and separate receipt — never silent swallowing.
- Version comparison is done by IaC rather than Toolkit duplicating `gcloud secrets versions access`. Read failures must not be treated as empty values to append a new version; `missing secret`, `no enabled version`, and `permission denied` must be distinguished.
- Usernames/passwords never enter `argv`, `stdout`, debug logs, digest/hash receipts, or artifacts. Runtime payload parent `0700` / file `0600`, symlinks rejected, credential content unaltered. Writes across secrets are not atomic; failing between the two must return `partial` and never deploy as `synced`.
- Never auto-destroy or disable older secret versions. Recovery uses recorded version references and separately reviewed authorization — never implicit rollback by re-reading and re-writing old plaintext.

Owner tests must use fake `gcloud`/API covering no-change, absent, read forbidden, API unknown/disabled, create/add failure, partial success, lost response, concurrent change, and payload/path/privacy checks. Subsequent callers must verify the receipt's project/environment/run/release and exact secret versions; legacy cleanup is permitted only after real Accounts revision/readiness acceptance.

## Cross-Cutting: Scanner and GCP Access

The scanner is a review aid, not owner authorization. Dedicated batches must test array SSH, variable `curl`, Cloudflare writes, Vault control-plane requests, `gcloud describe`, and read-only image digest gates; never assign ownership purely by `/serverless/`, and never lower debt counts by erasing markers. Existing execution SHAs remain frozen; any newly discovered legacy scripts are registered separately with behavior explained.

For GCP access, first inventory all direct/indirect callers performing VM ensure, OS Login keys, runner `/32` firewalls, revokes, and failure paths; prefer calling the owners in #390/#391. Separate new directory reorganization from caller convergence in review, and do not move paths before dynamic `infra_ref` callers are pinned. Real permission/key operations are not part of verifying this contract doc.

## Current Gates

When these contracts were initially drafted, P3/P4/scanner/GCP were all assessed but not yet implemented. Subsequent independent progress: Playbooks #572 remote observation owner merged at SHA `1308c585bbb3806b69279be678dad2feb8099699` (caller in design); Toolkit #1279 scanner fix proposed with PR checks `SUCCESS`, not yet merged. Other P3 deploy/Provider sub-batches, P4 SMTP, and GCP access remain incomplete; there is no live new-path UAT or legacy cleanup yet. Each sub-batch proceeds as immutable owner → caller → verification → cleanup without substituting standalone PR/CI checks for environment acceptance. Track live progress via handoff docs and actual SHAs/evidence in #1269.
