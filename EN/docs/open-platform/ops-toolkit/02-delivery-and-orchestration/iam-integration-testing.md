---
title: iam.svc.plus Automated Testing and Manual Acceptance
description: 'Scope: GCP, AWS, Linode, Vultr, UCloud Global, Grafana. Prefer OIDC; choose SAML only when the target account does not support OIDC for the required purpose. Verify workforce console login, workload API identity, and application login separately. Console SSO success does not prove API federation works.'
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - security
  - gitops
---

# iam.svc.plus Automated Testing and Manual Acceptance

Scope: GCP, AWS, Linode, Vultr, UCloud Global, Grafana.
Prefer OIDC; choose SAML only when the target account does not support OIDC for the required purpose.
Verify workforce console login, workload API identity, and application login separately.
Console SSO success does not prove API federation works.

## 1. Automated Tests

All test cases use dummy credentials, temporary directories, or mock providers; they do not connect to a real Vault, do not run Terraform apply, do not start Docker, and do not modify the IdP. Terraform init downloads providers, so the first run requires network access; once cached, the tests themselves require no cloud services.

Dependencies: Bash, Python 3.12+, jq, Ruby (with minitest), and Terraform 1.16.0 (matching CI).
Grafana tests render through the real Ansible template module; see `playbooks/tests/requirements-iam.txt` for dependencies. CI currently pins Terraform 1.16.0.

Run from the workspace root containing all four repositories:

```bash
python3 -m venv /tmp/iam-test-venv
/tmp/iam-test-venv/bin/python -m pip install -r playbooks/tests/requirements-iam.txt
export PATH="/tmp/iam-test-venv/bin:$PATH"
bash platform-ops-toolkit/scripts/tests/run_iam_tests.sh \
  "$PWD/platform-ops-toolkit" "$PWD/gitops" "$PWD/playbooks" "$PWD/iac_modules"
```

The four arguments may point to separate PR worktrees. The aggregator script exits non-zero immediately on any failure. Terraform runs in a temporary copy and is cleaned up on exit. Never use a directory containing real payloads as the test temp directory. In CI, each repository runs only the tests it owns without reading another repository's `main`.

| Case | Project / Entrypoint | Automated Assertions |
|---|---|---|
| KV-01 | toolkit `scripts/tests/test_identity_bootstrap.py` | All six wrappers route correctly; check performs zero writes |
| KV-02 | same as above | Initial write uses CAS=0; update uses CAS=read version; existing fields preserved |
| KV-03 | same as above | Zero writes on 403, timeout, TLS, or authentication failures |
| KV-04 | same as above | Simulated version conflict fails; single write attempt with no retry or overwrite |
| KV-05 | same as above | Rejects invalid JSON types/syntax, missing required fields, non-0600 mode, path traversal, and unknown combinations |
| KV-06 | same as above | Complete record check succeeds; missing/empty record fails; zero writes |
| KV-07 | same as above | Dummy secrets never enter logs/argv; temp dir is 0700, file is 0600, and cleaned up |
| DECL-01..04 | gitops `tests/test_iam_integrations.rb` | Valid declarations pass; 22 negative cases fail covering protocol, path, environment, sensitive fields, and callbacks |
| AWS-01..02 | iac `modules/oidc_federation/tests/federation.tftest.hcl` | Exact `aud`/`sub`, unique federation principal; 7 invalid inputs fail plan |
| GF-01..03 | playbooks `tests/test_grafana_oidc_runtime.py` | Feature flag, full config, 6 invalid configs, endpoints, PKCE, strict role mapping, 0600 mode, log redaction |
| E2E-01 (path contract) | toolkit `scripts/tests/test_identity_cross_repo.py --gitops-root PATH` | Reads every IAM ref from real declarations; bootstrap checks dummy KV for each provider/purpose with zero writes |

When a local provider mirror is available, set `IAM_TEST_PLUGIN_DIR` to the Terraform provider mirror root so the aggregator passes `init -plugin-dir` and avoids redundant downloads.

The above tests do **not** prove real CAS concurrency, Vault ACLs, IdP signature validation, cloud role permissions, user-deprovisioning propagation, or login success. Those must be verified using the steps below. Root file ownership must also be verified on the deployment target — local rendering tests run as the current user and check permissions only.

## 2. Pre-Acceptance Preparation

1. Use dedicated UAT accounts and IdP test applications; record the target cloud account/project/company ID.
2. Record the four repository commits, IdP application ID, protocol, exact callbacks, audience, and role/group mappings.
3. Prepare an authorized user, an unauthorized user, and workloads with distinct subjects; pre-create Grafana users.
4. Confirm an emergency admin can log in via a separate browser; back up configuration versions and write recovery steps.
5. Store all real sensitive data only in Vault. When temporary input is required, use a restricted tmpfs/temp file with `umask 077` and delete it immediately after use. Disable shell tracing; never screenshot tokens, secrets, or assertions.
6. Record any failed capability check as `BLOCKED`; never silently fall back to API tokens or claim OIDC/SAML is supported.

## 3. Vault KV v2 Live Verification (P0)

Use an isolated path such as `kv/iam/uat/aws/acceptance-test/workload` with a test policy limited strictly to that path; do not modify live account KV records. The payload must be a complete JSON file with dummy values and mode `0600`.

```bash
# PAYLOAD_FILE is supplied by the operator; do not create real payloads in the repo.
bash scripts/cloud/bootstrap/aws/bootstrap_aws_iam_kv.sh \
  --env uat --account acceptance-test --purpose workload --apply --payload-file "$PAYLOAD_FILE"
bash scripts/cloud/bootstrap/aws/bootstrap_aws_iam_kv.sh \
  --env uat --account acceptance-test --purpose workload --check
# Inspect metadata only; do not display secret data.
vault kv metadata get -mount=kv -format=json iam/uat/aws/acceptance-test/workload \
  | jq '{current_version: .data.current_version}'
```

| Case | Action | Expected / Evidence |
|---|---|---|
| VAULT-01 / P0 | Initial write, then update one dummy field; a controlled verifier prints only the comparison result | Version increments, untouched fields preserved; record version and `PASS` |
| VAULT-02 / P0 | Run `apply` with a token lacking read permission | Non-zero exit; admin read-only check confirms version unchanged |
| VAULT-03 / P0 | Run `apply` with a read-only token; attempt cross-environment `check` | Write / unauthorized read fails; version unchanged |
| VAULT-04 / P0 | Two clients read the same version, then concurrently CAS-write distinct dummy values using that version | Exactly one succeeds, the other conflicts; final state holds only the winner's value |
| VAULT-05 / P0 | Write a complete dummy payload to the target record and run `check` | All required fields present; Vault ref matches declaration |

`VAULT-04` must use a barrier so both clients read the same version; simply launching two bootstrap processes in parallel may succeed serially and fail to prove concurrency protection. After acceptance, the path owner cleans up the isolated record and test ACL and logs the cleanup result; do not mix production Vault cleanup into scripts.

## 4. Shared OIDC/JWT Acceptance (P0)

Use a dedicated application and a real relying party. Use a clean browser session or a fresh token request for each case. Negative tokens must be legitimately signed by the test issuer/application — hand-editing a JWT breaks its signature and cannot independently prove audience or expiry validation.

| ID | Action | Expected |
|---|---|---|
| OIDC-01 | Authorized user completes normal Authorization Code login; inspect redacted auth logs | Login succeeds with expected issuer, user, and target app |
| OIDC-02 | Present a token issued by another test issuer | Target relying party rejects |
| OIDC-03 | Present a validly signed token with the right issuer and wrong audience | Rejected; must not rely solely on client-side pre-checks |
| OIDC-04 | Present an expired validly signed token; separately test future `nbf` | Rejected; service clock sync and allowed skew recorded |
| OIDC-05 | Alter signature or sign with an untrusted key | Rejected |
| OIDC-06 | Modify `state` during browser auth flow; swap ID token corresponding to `nonce` via test proxy | Rejected with no session created |
| OIDC-07 | Request an unregistered callback; replay an already-redeemed authorization code | IdP rejects callback; token endpoint rejects code replay |
| OIDC-08 | Exchange code with a wrong PKCE verifier | Rejected; valid verifier succeeds |

`nonce`/`state`/`code`/PKCE apply to browser flows; workload JWT acceptance does not use those criteria.
Record error codes, redacted request IDs, and timestamps; never record tokens or full authorization URLs.

## 5. Live Acceptance per Integration (P0)

| ID | Integration | Action & Success Criteria | Negative Cases |
|---|---|---|---|
| GCP-WF | GCP workforce OIDC | Authorized user logs into target project via test workforce provider; principal and group mapping accurate; allowed read-only action succeeds | Unauthorized user, cross-project access, and ungranted admin actions fail |
| GCP-WL | GCP workload OIDC | Exchange specified subject/audience for short-lived credentials; service account matches declaration; expiry recorded | Wrong subject/audience fails; out-of-scope resource access fails |
| AWS-WF | AWS workforce SAML | Confirm SAML on target Identity Center identity source; test user receives expected permission set | Unassigned user, unauthorized account, and ungranted action fail |
| AWS-WL | AWS workload OIDC | Valid JWT calls `AssumeRoleWithWebIdentity`; role ARN matches, credentials short-lived | Wrong subject/audience/issuer fails; APIs beyond least privilege denied |
| LINODE-WF | Linode SAML | Confirm capability on target Cloud Manager account; NameID maps to right user; read-only console action succeeds | Unmatched user and over-privileged actions fail |
| VULTR-WF | Vultr OIDC | Confirm OIDC availability and real redirect URI on target account; authorized user completes callback login | Unauthorized user and unregistered callback fail; console identity not used as API credential |
| UCLOUD-WF | UCloud Global SAML | `company ID`, `ACS`, `entity ID`, `NameID`, and sub-user mapping accurate; allowed action succeeds | Wrong company/user mapping and over-privileged action fail |
| GRAFANA-APP | Grafana OIDC | Pre-created Viewer/Editor/Admin users each log in and receive only their role; external URL is HTTPS | Non-pre-created user and missing-role user fail; Viewer write action denied |
| API-FALLBACK | Linode/Vultr/UCloud workload | Confirm declaration reference matches existing Vault API credential; least-privilege read-only request succeeds | Cross-account / over-privileged request fails; record as API credential acceptance, not OIDC |

For AWS, use the command below to print only session expiry and assumed identity without exposing short-lived credentials. `JWT_FILE` is a `0600` runtime temp file deleted right after testing:

```bash
aws sts assume-role-with-web-identity \
  --role-arn "$TEST_ROLE_ARN" --role-session-name iam-acceptance \
  --web-identity-token "file://$JWT_FILE" \
  --query '[Credentials.Expiration,AssumedRoleUser.Arn]' --output json
```

Run SAML acceptance separately against a dedicated test application: valid signed assertion succeeds; unsigned/tampered signature, wrong Audience, wrong Recipient/ACS, expired assertion, and replayed assertion are all rejected. Have the test IdP/tooling generate validly signed negative samples one by one; never replay assertions against production accounts. Record SP errors and redacted events without exporting assertions into acceptance docs.

On the Grafana target host, also verify: `grafana.env` is owned by `root` with mode `0600`; Compose contains no plaintext secrets; deployment logs and `--diff` leak no secrets; actual ZITADEL claims match the configured role expression. Do not use default `admin/admin` as emergency admin credentials.

## 6. Revocation, Rotation, and Rollback

| ID | Priority | Action | Pass Criteria |
|---|---|---|---|
| LIFE-01 | P1 | Disable test user and revoke group/role; re-login and request fresh credentials | New access fails as expected; max surviving lifetime of existing sessions measured and documented |
| LIFE-02 | P1 | Rotate OIDC signing key and record JWKS cache window | New key succeeds; revoked old key rejected after agreed window |
| LIFE-03 | P1 | Rotate client secret / SAML certificate | New credential succeeds; old credential fails once removed; zero lockout during transition |
| ROLLBACK-01 | P0 | Restore test config to pre-enable version; log in with separate emergency admin | Login recovers; IAM privileges did not expand; normal user behavior restored |
| AUDIT-01 | P0 | Inspect success, denial, and permission-change events | Correlates user, target account, timestamp, and request ID; zero secrets/tokens |

## 7. Acceptance Record Template

Copy the table below with one row per test case. Status values are strictly `PASS`/`FAIL`/`BLOCKED`/`NOT_RUN`; `BLOCKED` and `NOT_RUN` do not count as passing.

| Case | Four-Repo Versions / Env | Account or Test App | Expected | Actual / Status | Redacted Evidence & Timestamp | Cleanup / Owner |
|---|---|---|---|---|---|---|
| GRAFANA-APP | TBD / UAT | TBD | Three roles accurate, missing role denied | NOT_RUN | TBD | TBD |

An integration may only be enabled once **all** applicable P0 cases (shared auth, Vault, permissions, rollback, and audit) are `PASS`.
Expand user scope only after P1 passes. Any exception must record explicit risk, owner, and deadline.
