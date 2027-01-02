---
title: "GCP Cloud IaC Solution: Bootstrap OIDC, Credential Tiering, and Multi-Cloud Landing Zone Onboarding"
description: "Related Epic: ai-workspace-infra/platform-ops-toolkit#804 — Multi-Cloud IaC Integration and Landing Zone. Related P0: ai-workspace-infra/platform-ops-toolkit#805 — GCP bootstrap E2E."
entity: open-platform
doc_type: solution
lang: en
status: published
tags:
  - open-platform
  - multi-cloud
  - gitops
---

# GCP Cloud IaC Solution: Bootstrap OIDC, Credential Tiering, and Multi-Cloud Landing Zone Onboarding

> Related Epic: [`ai-workspace-infra/platform-ops-toolkit#804`](https://github.com/ai-workspace-infra/platform-ops-toolkit/issues/804) — Multi-Cloud IaC Integration and Landing Zone
> Related P0: [`ai-workspace-infra/platform-ops-toolkit#805`](https://github.com/ai-workspace-infra/platform-ops-toolkit/issues/805) — GCP bootstrap E2E
> Project Board: https://github.com/orgs/ai-workspace-infra/projects/2
> Involved Repositories: `platform-ops-toolkit` (workflows/scripts/docs/tests), `iac_modules` (Terraform modules), `gitops` (environment/resource declarations)
> Handoff Document (current progress / next execution details — read this first): `gcp-oidc-bootstrap-handoff.md` in the same directory
> Last Updated: 2026-09-22

## 1. Background and Objectives

The Multi-Cloud IaC Integration and Landing Zone Epic requires the GCP side to align with the existing AWS pattern: GitHub Actions OIDC → Vault JWT role → cloud provider STS/WIF → short-lived deployment identity, with no static cloud account keys appearing in day-to-day change pipelines. During an audit of the Project Board, GCP bootstrap (`#805`) was found to be stuck at P0 for a long time; the issue appeared to be "missing IAM permissions," but the actual root cause was a misconfigured GCP project ID. Furthermore, how the bootstrap phase itself completes the initial WIF setup under a "zero permanent human credentials" premise was an architectural question that had not previously been documented clearly. This solution covers:

1. Root cause identification and fix (incorrect project ID).
2. The credential tiering architecture across Bootstrap and Runtime phases, and why the Bootstrap phase must allow a one-time Admin JSON key.
3. Full lifecycle implementation of the one-time Admin SA key (create → use → revoke), and how to handle Organization Policy constraints.
4. Conditional refactoring of the IaC rendering pipeline: enabling a minimal manifest that "only creates a Spot VM" to safely run end-to-end through GitOps → Terraform → GitHub Actions without touching the full platform stack (network/Artifact Registry/Cloud Run).
5. Per-manifest Terraform state isolation to prevent the minimal validation manifest and the full platform state from overwriting each other.
6. Inventory of merged / pending changes and remaining wrap-up tasks.

## 2. Root Cause: Misspelled GCP Project ID, Not a Permission Issue

Historical comments on `#805` consistently assumed insufficient IAM permissions. The actual diagnostic chain was:

```
gcloud projects add-iam-policy-binding xworktech-open-platform-uat ...
  → PERMISSION_DENIED: ... does not have permission ... getIamPolicy (or it may not exist)
```

Cross-checking with `gcloud projects list` across multiple accounts confirmed that the project IDs declared in GitOps (`xworktech-open-platform-uat` / `xworktech-open-platform-prod`) did not exist in GCP at all. The real projects are:

| Environment | Incorrect ID (Original GitOps Declaration) | Real ID |
|---|---|---|
| UAT | `xworktech-open-platform-uat` | `xwork-open-platform-uat` |
| PROD | `xworktech-open-platform-prod` | `xwork-open-platform-prod` |

Both real projects sit under Organization `<gcp-org-id>` (xworktech.com). The fix was a global correction across all three repositories (see Section 7), rather than adding extra IAM grants — granting permissions on a non-existent project never takes effect.

## 3. Credential Tiering Architecture

This is the core convention of this solution and has been synced to the "Credential Tiering Convention" section of Epic `#804`. The design goal is: Bootstrap (establishing WIF for the first time) permits one-time use of Admin-level credentials; once WIF is in place, day-to-day change pipelines are never allowed to contain any static Service Account credentials, matching the effect of the AWS `AssumeRoleWithWebIdentity` pattern.

| Phase | Trigger Method | Permitted Credentials | Credential Source |
|---|---|---|---|
| **Bootstrap Init** (one-time, executed once per environment) | Manual `workflow_dispatch` on `gcp-oidc-bootstrap.yml` | One Admin-privileged Service Account JSON key: `GCP_AUTH_JSON` | Vault `kv/CICD/<env>/gcp-bootstrap/<account>`, exchanged inside the Job for a short-lived access token and immediately revoked |
| **Day-to-Day Change Pipelines** (`gcp-iac-pipeline.yml` and all LandingZone/Account/Resources/Master matrix workflows) | Normal CI triggers | Short-lived WIF credentials only; **no static JSON keys / long-lived tokens / Admin identities permitted** | GitHub OIDC → Vault JWT role `github-actions-platform-ops-toolkit-<env>-gcp-oidc-<account>` → Google STS/WIF |

### 3.1 Why Bootstrap Must Allow a One-Time Admin JSON Key

The WIF Pool, Provider, and deploy Service Account do not yet exist, so when creating them for the first time there cannot already be a WIF identity available — this is a chicken-and-egg problem. Therefore, the Bootstrap phase must allow one of two inputs:

- A short-lived `GCP_ACCESS_TOKEN` from a human account that already holds permissions (`gcloud auth application-default print-access-token`, expires in ~1 hour, requires no org policy changes);
- Or a `GCP_AUTH_JSON` key from a dedicated, one-time Admin Service Account (added by this solution; see Section 4), suited for scenarios without a standing administrator account or requiring scripted/unattended bootstrap execution.

Both paths are used only inside this one-time Bootstrap Job, and neither is persisted to GitHub Secrets, Git repositories, or runner disks — they only pass through memory/Vault.

### 3.2 Hard Constraints for Day-to-Day Pipelines

- The sole identity source is the `configure-gcp-oidc` composite action: GitHub OIDC token → Vault JWT role → `kv/<env>/platform/oidc/<account>` (written from Terraform outputs after Bootstrap apply succeeds) → short-lived credentials exchanged via Google WIF.
- The deploy Service Account is granted least-privilege roles (see 4.4), with no `Owner`/`Editor` or any IAM administration roles.
- The contract test (`.github/scripts/tests/gcp_oidc_bootstrap_contract_test.sh`) enforces that:
  - Strings such as `credentials.json` / `service_account_key` / `private_key` must not appear in any workflow/action outside Bootstrap;
  - The role list (`kv_helper` variable) in `bootstrap_gcp_auth_kv.sh` must not contain `roles/owner` or `roles/editor`;
  - The Bootstrap workflow must include step strings for key deletion and Vault field destruction.

## 4. Bootstrap One-Time Admin SA Key: `--auth-json` Implementation

`scripts/gcp/bootstrap_gcp_auth_kv.sh` originally only supported writing/checking a short-lived `GCP_ACCESS_TOKEN` (token mode). This solution adds an `--auth-json` mode to compress "manual preparation" into a single command with built-in revocation.

### 4.1 Comparison of the Two Modes

| | Token Mode (default, existing) | `--auth-json` Mode (new) |
|---|---|---|
| Use case | An existing human admin account is available; temporarily borrow its ADC | No standing human admin account, or scripted bootstrap is required |
| Vault fields written | `GCP_ACCESS_TOKEN`, `GCP_PROJECT_ID` | `GCP_AUTH_JSON`, `GCP_PROJECT_ID`, `GCP_BOOTSTRAP_SERVICE_ACCOUNT`, `GCP_AUTH_KEY_ID` |
| Org Policy change required | No | Yes (see 4.3); must be reverted afterward |
| Validity | ~1 hour (GCP token expires naturally) | Long-lived SA key; **must** be revoked with `revoke` immediately after bootstrap apply succeeds |
| Trigger method | `GCP_BOOTSTRAP_ACTION=write \| check` | Same, plus `GCP_BOOTSTRAP_ACTION=revoke` |

### 4.2 Dedicated Bootstrap Service Account

`--auth-json` does not reuse any existing account; instead, it creates a dedicated, single-purpose Service Account per environment:

- Account ID: `gcp-bootstrap-<env>` (e.g., `gcp-bootstrap-uat`)
- Granted roles match the defaults of the `service_account_roles` variable in the Terraform `bootstrap/identity` module exactly (see 4.4) — **only these 4 roles, no Owner/Editor**:

  | Role | Purpose |
  |---|---|
  | `roles/iam.workloadIdentityPoolAdmin` | Create WIF Pool / Provider |
  | `roles/iam.serviceAccountAdmin` | Create deploy Service Account and set its IAM policy |
  | `roles/resourcemanager.projectIamAdmin` | Grant project-level roles to the deploy Service Account |
  | `roles/serviceusage.serviceUsageAdmin` | Enable platform APIs required during the Bootstrap phase |

`ensure_bootstrap_service_account()` is idempotent: if the SA does not exist it creates and enables it; if it exists it only ensures it is enabled; then it unconditionally reconciles these 4 role bindings.

### 4.3 Org Policy Constraint: `iam.disableServiceAccountKeyCreation`

Direct testing confirmed this Org Policy is set to `enforced: true` on Organization `<gcp-org-id>`:

```
gcloud resource-manager org-policies describe iam.disableServiceAccountKeyCreation \
  --organization=<gcp-org-id> --effective
booleanPolicy:
  enforced: true
```

This means SA keys **cannot be created by default** in any project, including for the newly created `gcp-bootstrap-<env>`. Before actually attempting key creation, `preflight_key_creation_policy()` in `--auth-json` reads the effective policy on that project via `--effective`; if it is still enforced, it fails fast and prints the exact remediation steps (rather than forcing users to guess through layers of API errors):

```bash
# Temporary exemption (requires roles/orgpolicy.policyAdmin; project Owner does not have this by default)
cat > /tmp/allow-sa-key.yaml <<'YAML'
name: projects/<PROJECT_ID>/policies/iam.disableServiceAccountKeyCreation
spec:
  rules:
  - enforce: false
YAML
gcloud org-policies set-policy /tmp/allow-sa-key.yaml

# ...run --auth-json write / revoke...

# Must revert to the organization default after Bootstrap and revoke complete
gcloud org-policies delete iam.disableServiceAccountKeyCreation --project=<PROJECT_ID>
```

Only an account holding `roles/orgpolicy.policyAdmin` can perform this operation — the project Owner role is not sufficient. This is explicitly documented in the design to avoid assuming that "running the script with an Owner account will always succeed."

We also recommend configuring the Org Policy `constraints/iam.serviceAccountKeyExpiryHours` for one-time keys as a hard backstop in case revocation fails (the key expires automatically).

### 4.4 Full Lifecycle of the One-Time Key

`write_auth_json()`:

1. Invokes `gcloud iam service-accounts keys create` inside a `0700` temporary directory created via `mktemp -d` under `umask 077`; the key file never lands outside this temporary directory in the user home or CI workspace.
2. Validates the key payload with `jq`: `.type == "service_account"`, `.project_id` matches the target project, and `.client_email` matches the target SA — preventing accidental writes of a key pointing to the wrong project/account.
3. Extracts `private_key_id` and writes four fields — `GCP_AUTH_JSON` (raw JSON string), `GCP_PROJECT_ID`, `GCP_BOOTSTRAP_SERVICE_ACCOUNT`, and `GCP_AUTH_KEY_ID` — via `vault kv put` (full replacement, not patch). Because a single `kv put` replaces the entire secret, any prior `GCP_ACCESS_TOKEN` (if token mode was used previously) is automatically removed, ensuring only one bootstrap credential type exists at any moment.
4. Immediately runs `rm -rf` on the temporary directory and clears the `trap`, minimizing the key file's lifetime on disk.

`revoke_auth_json()` (must be executed after bootstrap apply succeeds):

1. Reads the current record back from Vault and extracts `GCP_BOOTSTRAP_SERVICE_ACCOUNT` and `GCP_AUTH_KEY_ID`.
2. Runs `gcloud iam service-accounts keys delete <key_id>` to delete that exact key (matched by `private_key_id`, so no other keys are accidentally removed).
3. Runs `gcloud iam service-accounts disable <sa>` to disable the entire bootstrap SA (even if key deletion fails, the SA can no longer be used).
4. Destroys **all historical versions** of this path in Vault (`vault kv metadata delete` / `DELETE kv/metadata/<path>`), rather than only deleting the latest version — KV v2 soft-deletion merely marks versions deleted and leaves history readable, so metadata must be destroyed as well.
5. Re-writes Vault keeping only the `GCP_PROJECT_ID` field so the same path can be reused cleanly for a future re-bootstrap.

`check:auth_json` validates that `GCP_AUTH_JSON` is valid JSON of type `service_account` with a matching `project_id`, and that the `GCP_PROJECT_ID` field matches. It is used for read-only self-checks in CI without needing to materialize the key contents.

### 4.5 Command Examples

```bash
export VAULT_ADDR=https://vault.svc.plus   # already logged in via vault login or VAULT_TOKEN set
gcloud config set account <Project Owner>

# One-time generate and write
GCP_ENVIRONMENT=uat GCP_ACCOUNT_ID=xworktech GCP_PROJECT_ID=xwork-open-platform-uat \
bash scripts/gcp/bootstrap_gcp_auth_kv.sh --auth-json

# Read-only check (used in CI)
GCP_BOOTSTRAP_ACTION=check GCP_ENVIRONMENT=uat GCP_ACCOUNT_ID=xworktech \
GCP_PROJECT_ID=xwork-open-platform-uat bash scripts/gcp/bootstrap_gcp_auth_kv.sh --auth-json

# Revoke immediately after bootstrap apply succeeds
GCP_BOOTSTRAP_ACTION=revoke GCP_ENVIRONMENT=uat GCP_ACCOUNT_ID=xworktech \
GCP_PROJECT_ID=xwork-open-platform-uat bash scripts/gcp/bootstrap_gcp_auth_kv.sh
```

Full behavioral tests have been executed using stub `gcloud`/`vault` executables covering: failure when the org policy is not exempted, successful write, passing check, revoke cleanup, token mode unaffected, invalid action, and invalid arguments — all 7 scenarios behaved as expected.

## 5. IaC Rendering Pipeline: Conditional Resource Generation per Manifest

Alongside the full platform manifest (`open-platform-<env>.yaml`), a minimal validation manifest declaring only a Spot VM was added to verify end-to-end that "the deploy SA can actually create a GCP resource via WIF" without touching network/Artifact Registry/Cloud Run. The rendering pipeline was refactored to support conditional generation.

### 5.1 Feature Toggle Derivation in `scripts/generate.py`

```python
enable_network            = bool(global_config.get("network_name"))
enable_artifact_registry  = bool(global_config.get("artifact_registry_id"))
enable_cloud_run          = bool(global_config.get("cloud_run_service_name"))
```

Consistency checks were added (to prevent incomplete declarations from rendering invalid Terraform):

- `nodes` or `spot_vms` declared without `network_name` → `SystemExit`;
- `enable_network` is true without `subnet_cidr` → `SystemExit`;
- `enable_artifact_registry` is true without `artifact_registry_location` → `SystemExit`;
- `enable_cloud_run` is true without `cloud_run_image` → `SystemExit`.

`vault_machine_type` / `vault_image` were changed to `.get(...)` with defaults so minimal manifests do not need to declare Vault configuration.

### 5.2 Conditional Template Rendering

`templates/open-platform.tf.j2`:

```jinja
{% if enable_network %}
module "network" { ... }
{% endif %}
{% if enable_artifact_registry %}
module "artifact_registry" { ... }
{% endif %}
{% if enable_cloud_run %}
module "cloud_run" { ... }
{% endif %}
```

`cloud_run_uri` inside the `platform_runtime` output was correspondingly made conditional: it outputs `null` when `enable_cloud_run` is false instead of referencing a non-existent module.

In `templates/variables.tf`, `network_name`, `subnet_cidr`, `artifact_registry_location`, `artifact_registry_id`, `cloud_run_service_name`, and `cloud_run_image` were changed from required `string` to `string` with `default = null` to work with the toggles above.

### 5.3 Minimal Spot Validation Manifest

A standalone manifest was created under `gitops` (instead of reusing the `spot_vms` field in the full platform manifest), ensuring that "creating a single disposable validation resource" and "formal platform resources" remain two completely independent files at the GitOps declaration layer:

`resources/xworktech.com/uat/gcp/spot-validation-uat.yaml`:

```yaml
global:
  network_name: spot-validation-uat
  subnet_cidr: 10.61.0.0/24
spot_vms:
  - name: oidc-spot-validation-uat
    zone: asia-east1-a
    machine_type: e2-micro
    image: debian-12
    labels:
      owner: platform-ops
      purpose: oidc-e2e-validation
      ttl: disposable
```

The `spot_vms` block previously inside `open-platform-uat.yaml` was removed so the Spot validation resource is managed solely in this file. It is triggered by passing it as the `gcp_resource_manifest` input to `gcp-iac-pipeline.yml` to override the default path; `deploy_action=plan|apply|destroy` can all operate independently on this minimal state without planning against the full platform stack.

### 5.4 Only One Role Added to the Deploy SA

Following the principle of "using a minimal manifest rather than granting the deploy SA a broad bundle of roles," `deploy_service_account_roles` in `bootstrap/identity/main.tf` only added `roles/compute.networkAdmin` (the Spot VM needs to create an instance inside the newly created validation subnet):

```hcl
variable "deploy_service_account_roles" {
  type = set(string)
  default = [
    "roles/artifactregistry.writer",
    "roles/compute.instanceAdmin.v1",
    "roles/compute.networkAdmin",   # Added: network creation permission needed solely for the Spot validation manifest
    "roles/run.admin",
    "roles/serviceusage.serviceUsageConsumer",
  ]
}
```

### 5.5 Platform API Enablement Moved Forward to Bootstrap

So the day-to-day deploy SA does not need administrative permissions like `serviceusage.services.enable`, enablement of platform APIs was moved forward into Bootstrap-phase Terraform (`bootstrap/identity/main.tf` adds a `platform_services` variable + `google_project_service.platform` `for_each` resource covering six APIs: `artifactregistry`, `compute`, `logging`, `monitoring`, `run`, and `secretmanager`), and the original 8 `google_project_service` resources were removed from `modules/project/main.tf`, leaving only a comment noting "APIs are enabled by bootstrap/identity." Result: the runtime deploy SA role list retains only `serviceusage.serviceUsageConsumer` (to consume already-enabled APIs) and no longer requires any API-enablement permission.

## 6. Per-Manifest Terraform State Isolation

If multiple manifests (full platform + minimal Spot validation) shared the same state key, `terraform plan` would treat resources declared in the other manifest as "to be destroyed," which is dangerous. `gcp-iac-pipeline.yml` therefore adds `state_workspace` derivation logic:

```bash
# Default manifest (full platform) → workspace fixed to "platform"
# Custom manifest (e.g. spot-validation-uat.yaml) → workspace = manifest filename (without .yaml)
state_workspace="platform"   # default path branch
state_workspace="$(basename "${manifest}" .yaml)"   # custom manifest branch
# Validate naming
[[ "${state_workspace}" =~ ^[a-z0-9][a-z0-9-]*$ ]]
```

The Terraform backend `key=` was changed from the previously hardcoded `.../platform/terraform.tfstate` to:

```
terraform/${DEPLOY_ENV}/${project_id}/gcp-cloud/${GCP_ACCOUNT_ID}/${state_workspace}/terraform.tfstate
```

Result: `open-platform-uat.yaml` (full platform stack) uses `.../platform/terraform.tfstate`, while `spot-validation-uat.yaml` uses `.../spot-validation-uat/terraform.tfstate`. The two are physically isolated, unaware of each other's declared resources, and can be independently targeted by `plan`/`apply`/`destroy`.

## 7. Runtime OIDC/WIF Authentication Chain (Current State, Unchanged)

Day-to-day `gcp-iac-pipeline.yml` (and all other LandingZone/Account/Resources/Master matrix workflows) authenticates via the `configure-gcp-oidc` composite action:

```
GitHub Actions OIDC token
  → Vault JWT role: github-actions-platform-ops-toolkit-<env>-gcp-oidc-<account>
  → Vault read: kv/<env>/platform/oidc/<account> (provider, deploy SA email, audience, project_id)
  → google-github-actions/auth@v2, exchanging for short-lived credentials using the WIF Provider created during Bootstrap
```

This chain itself was already implemented previously (not changed in this round). This round ensured its "upstream" — the Bootstrap phase — can create the WIF Provider and deploy SA using one-time credentials rather than long-lived keys, and guaranteed that `kv/<env>/platform/oidc/<account>` read on the runtime side never contains private keys (Terraform outputs contain only the provider resource name and SA email, with no key material).

## 8. Current State of the Bootstrap Workflow (`gcp-oidc-bootstrap.yml`)

`workflow_dispatch` inputs: `environment` (uat/prod), `action` (plan/apply). Main steps:

1. Separately checks out `gitops` (sparse-checkout of `github-actions-oidc.yaml` only) and `iac_modules`, both pinned by fixed commit SHA (`ref:` / `iac_ref:`) to prevent Bootstrap from unexpectedly pulling unreviewed latest code.
2. `resolve_github_oidc_config.sh` parses the audience, `organization_id`, etc. declared in GitOps.
3. `hashicorp/vault-action@v3` uses role `github-actions-platform-ops-toolkit-<env>-gcp-bootstrap-<account>` to read `kv/data/CICD/<env>/gcp-bootstrap/<account>` (`GCP_ACCESS_TOKEN` | `GCP_PROJECT_ID`) and `kv/data/CICD/<env>/iac_state` (Terraform state backend credentials).
4. Verifies `GCP_PROJECT_ID` in Vault matches the GitOps declaration.
5. Uses `cloudresourcemanager.googleapis.com:testIamPermissions` to preflight four permissions: `iam.serviceAccounts.create`, `iam.serviceAccounts.setIamPolicy`, `resourcemanager.projects.setIamPolicy`, and `serviceusage.services.enable` (the two WIF Pool/Provider permissions cannot be preflighted because the target Pool does not exist yet and can only be validated by the IAM API during apply).
6. Writes Terraform tfvars and executes `init/fmt/validate/plan/apply` against the `bootstrap/identity` module.
7. Captures `provider_resource_name` / `service_account_email` outputs.
8. Performs a self-check login using the newly created WIF via `google-github-actions/auth@v2`, verifies access via `gcloud projects describe`, and explicitly verifies that the UAT identity cannot access the PROD project.
9. After `apply` succeeds, POSTs the OIDC outputs (without private keys) to `kv/<env>/platform/oidc/<account>`.

**Not yet completed**: This workflow currently only consumes `GCP_ACCESS_TOKEN` (token mode); it has not yet been updated to read `GCP_AUTH_JSON` and exchange it for a short-lived token inside the Job, nor to automatically invoke the `revoke` logic from Section 4 after apply succeeds. That is the next step following Section 4 (see Section 10).

## 9. Change Inventory and Merge Status

| Repository | Branch/PR | Contents | Status |
|---|---|---|---|
| `gitops` | PR #274 | Fixed GCP project IDs (`xworktech-open-platform-*` → `xwork-open-platform-*`); added minimal validation manifest `spot-validation-uat.yaml`; removed inline `spot_vms` from `open-platform-uat.yaml` | ✅ Merged (main `b7268fe`) |
| `iac_modules` | PR #324 | Fixed project IDs; added `compute.networkAdmin` to `deploy_service_account_roles`; added `platform_services` API enablement moved forward; conditional rendering refactoring in template/variables/`generate.py` | ✅ Merged (main `2ba98f3`) |
| `platform-ops-toolkit` | PR #855 | Fixed project IDs; updated `iac_ref`/`ref:` to the two new SHAs above; per-manifest state workspace isolation in `gcp-iac-pipeline.yml` | ✅ Merged (main includes `a77f3e2` and merge commit `dcb679f`) |
| `platform-ops-toolkit` | PR #870 | Added `--auth-json`/`revoke` to `bootstrap_gcp_auth_kv.sh`; added corresponding assertions to contract test; added "One-Time Admin SA Key" section to howto doc | ✅ Merged (main `ccf892f`) |
| `platform-ops-toolkit` | PR #881 | `gcp-oidc-bootstrap.yml` consumes `GCP_AUTH_JSON` (in-job token exchange + automatic in-job revocation of one-time credentials); Vault policy HCLs for both environments allow create/update/delete on corresponding fields; contract test and howto synced | ✅ Merged (main `03974c6`) |
| Epic `#804` | Issue body | Added "Credential Tiering Convention" section specifying Bootstrap allows one-time Admin JSON key while day-to-day pipelines forbid any static JSON keys | ✅ Updated (edited directly on GitHub) |

### Note on Merge Method

Because this work was completed inside an isolated cloud session whose outbound git requests were blocked by the repository authorization proxy (`access denied by the git proxy: ... is not in this session's authorized repository set`), direct `git push` to these three repositories was not possible. All actual PR submissions, CI checks, and merges were executed via executable scripts delivered to the user's local machine and run in their local terminal using the `gh` CLI: clone → apply patch → run contract test locally → push → `gh pr create` → poll CI checks → squash merge once all green. All five changes (gitops #274, iac_modules #324, platform-ops-toolkit #855, #870, #881) have been merged this way.

## 10. Remaining Work

**All code-level work has been merged** (including workflow consumption of `GCP_AUTH_JSON` and automatic revocation; see PR #881 above). What remains are wrap-up actions requiring real environments/human permissions:

1. **Sync Vault Policies to real Vault**: PR #881 opened up capabilities (create/update/delete for bootstrap secrets) in `scripts/vault/policies/*.hcl`, but that is declarative code only — someone with a Vault admin token needs to run once:
   ```bash
   export VAULT_ADDR=https://vault.svc.plus
   bash scripts/create_vault_service_repo_roles.sh --apply --env uat
   bash scripts/create_vault_service_repo_roles.sh --apply --env prod
   ```
   Until this is run, if `--auth-json` bootstrap is triggered, automatic revocation in the workflow degrades to a warning on the Vault side (GCP-side key deletion/SA disabling is unaffected and succeeds normally).
2. **Real UAT E2E validation has never been executed in any automated environment**: The cloud sandbox used for this work could neither reach the Terraform provider registry nor use `gh` CLI / GitHub credentials, so it could not trigger GitHub Actions workflows on the user's behalf. Thus, the "Bootstrap plan → apply → runtime plan → Spot VM apply → destroy" chain has only undergone **static/offline validation** (template rendering logic, contract tests, `terraform fmt -check`, and stub `gcloud`/`vault`/`curl` behavioral tests). Real `terraform plan`/`apply` results must be filled in after the user triggers the workflow locally.
3. **One-click verification script delivered**: To complete the real E2E verification above, `gcp-e2e-verification.sh` has been prepared (sent to the user + written to `~/Downloads/` on Mac). Per explicit user requirement, it defaults to `--auth-json` one-time credential mode (revoked immediately inside the bootstrap job, after which runtime uses only GitHub OIDC → Vault JWT role → Google WIF) and chains: Vault Policy sync → temporary Org Policy exemption (if needed) → automatic creation of `gcp-bootstrap-uat` service account and one-time key generation → trigger `GCP OIDC Bootstrap` (plan → confirm → apply, and check auto-revocation logs) → trigger `gcp-iac-pipeline.yml` (manifest=`spot-validation-uat`, plan → confirm → apply → hold ~1 hour → destroy). See Section 4 of the handoff document (linked at the top) for full design notes and execution details. After running, paste the 5 GitHub Actions run links printed by the script back into `#805`/`#806` and check off Epic `#804`'s Definition of Done items one by one.
4. **PROD Environment**: All changes in this solution are symmetric for UAT/PROD (the PROD project ID has likewise been corrected to `xwork-open-platform-prod`), but per Epic convention, PROD bootstrap/apply must pass protected GitHub Environment approval. This round did not involve actual PROD execution; consider it after the UAT chain passes verification.

## 11. Quick Reference for Key Paths

| Item | Value |
|---|---|
| Organization | `<gcp-org-id>` (xworktech.com) |
| UAT Project ID | `xwork-open-platform-uat` |
| PROD Project ID | `xwork-open-platform-prod` |
| Bootstrap Credential Vault Path | `kv/CICD/<env>/gcp-bootstrap/<account>` |
| Terraform State Credential Vault Path | `kv/CICD/<env>/iac_state` |
| Runtime WIF Output Vault Path | `kv/<env>/platform/oidc/<account>` |
| Bootstrap Vault JWT Role | `github-actions-platform-ops-toolkit-<env>-gcp-bootstrap-<account>` |
| Runtime Vault JWT Role | `github-actions-platform-ops-toolkit-<env>-gcp-oidc-<account>` |
| Dedicated Bootstrap SA (`--auth-json`) | `gcp-bootstrap-<env>@<project>.iam.gserviceaccount.com` |
| Bootstrap Terraform Module | `iac_modules/terraform-hcl-standard/gcp-cloud/bootstrap/identity` |
| Runtime Terraform Template | `iac_modules/terraform-hcl-standard/gcp-cloud/templates/open-platform.tf.j2` |
| Full Platform Manifest | `gitops/resources/xworktech.com/<env>/gcp/open-platform-<env>.yaml` |
| Minimal Spot Validation Manifest | `gitops/resources/xworktech.com/uat/gcp/spot-validation-uat.yaml` |
| Bootstrap Workflow | `platform-ops-toolkit/.github/workflows/gcp-oidc-bootstrap.yml` |
| Runtime Workflow | `platform-ops-toolkit/.github/workflows/gcp-iac-pipeline.yml` |
| One-Time Credential Helper Script | `platform-ops-toolkit/scripts/gcp/bootstrap_gcp_auth_kv.sh` |
| Contract Test | `platform-ops-toolkit/.github/scripts/tests/gcp_oidc_bootstrap_contract_test.sh` |
| Operations Guide | `platform-ops-toolkit/docs/howto/GCP-OIDC-Bootstrap-howto.md` |
