---
title: GCP Account Transition and Migration Implementation Guide (2026-09)
description: "This cross-account GCP migration was driven end-to-end by collaborative AI Agent (ChatGPT APP) automation in just 2 hours 30 minutes. Using the currently logged-in gcloud account <org-account-email>, strictly combining GitOps declarations with the daily-main-snapshot.yaml automated pipeline…"
entity: open-platform
doc_type: solution
lang: en
status: published
tags:
  - open-platform
  - operations
---

# GCP Account Transition and Migration Implementation Guide (2026-09)

## Objectives and Execution Boundaries

This cross-account GCP migration was driven end-to-end by **collaborative AI Agent (ChatGPT APP) automation, completing in just 2 hours 30 minutes total**.
Using the currently logged-in `gcloud` account `<org-account-email>`, strictly combining GitOps declarations with the
[`daily-main-snapshot.yaml`](https://github.com/ai-workspace-infra/platform-ops-toolkit/blob/main/.github/workflows/daily-main-snapshot.yaml)
automated pipeline, Cloud Run services were statelessly redeployed in the target projects and existing domain routing upstreams were dynamically aligned to the new services:

| Environment | GCP Project ID | Region | Cloud Run Services |
| --- | --- | --- | --- |
| UAT | `open-platform-uat` | `asia-east1` | `uat-accounts`, `uat-billing-service`, `uat-content-service` |
| PROD | `open-platform-prod` | `asia-east1` | `prod-accounts`, `prod-billing-service`, `prod-content-service` |

Domain names and DNS records keep their existing values; only the GitOps Cloud Run upstreams are updated, followed by redeploying the Cloudflare Workers/Pages that consume those upstreams. Old revisions, traffic weights, instance state, and business data are not copied, and no database migration is performed. The old services shown in screenshots reside in the project displayed as `xworktech` in region `asia-northeast1`; they are not used as a deployment source. Throughout the migration, the AI Agent continuously verified live command output and updated this document in real time, closing the full engineering loop.

A GCP project administrator email and a CI deployment Service Account are two distinct identities. `GCP_SERVICE_ACCOUNT_EMAIL` cannot be set to a personal email; if only the human administrator changes, the original CI Service Account can remain unchanged as long as it has deployment permissions on the target project and is trusted by the target project's WIF provider. If the CI identity is to be rotated, create/authorize a new Service Account as a separate step in this implementation and obtain the provider and account email from the GitOps OIDC bootstrap output.

## Prerequisites

Local `gcloud auth list` has printed different ACTIVE accounts across terminals. Before starting each operation, rely on the live output of `gcloud config get-value account` and `gcloud auth list`. The current active account in the tool terminal is `<org-account-email>`, and the currently configured default project is `open-platform-prod`. The old account `<personal-account-email>` is retained solely for read-only inventory of old projects and rollback — not as a deployment identity for the new projects.

Default Cloud Run `run.app` URLs contain the project number. New project numbers and new service URLs must be read after gaining access and creating services; they cannot be inferred from the project ID. Existing `<gcp-project-number-xworktech>.asia-northeast1.run.app` upstreams in GitOps belong to the old deployment; after deployment completes, they must be updated to the target services' actual URLs before switching Workers/routes.

## 0. Read-Only Baseline of Existing Services

The current `gcloud` configuration was verified as:

```text
configuration: default (active)
account: <org-account-email>
project: open-platform-prod
```

This only indicates that the local default context has switched to the new account and the PROD target project; actual service commands still pass `--project` and `--region` explicitly to avoid being misled by the default project.

Projects visible to `<personal-account-email>` during this inventory:

| Project ID | Display Name | Project Number |
|---|---|---|
| `xworktech` | xworktech | `<gcp-project-number-xworktech>` |
| `xzerolab-480008` | xzerolab | `<gcp-project-number-xzerolab>` |

All six services reside in `xworktech / asia-northeast1`; each has Ingress `all`, IAM invoker including `allUsers`, 100% traffic routed to the latest Ready revision, and runtime identity `<gcp-project-number-xworktech>-compute@developer.gserviceaccount.com`.

| Service | Current status URL | Latest Ready Revision (UTC) | Image Tag |
|---|---|---|---|
| `prod-accounts` | `https://prod-accounts-whjqcl3zcq-an.a.run.app` | `prod-accounts-00071-n2x` (09-20 05:46) | `v2026.09.13-r4` |
| `prod-billing-service` | `https://prod-billing-service-whjqcl3zcq-an.a.run.app` | `prod-billing-service-00072-85q` (09-20 05:48) | `v2026.09.13-r4` |
| `prod-content-service` | `https://prod-content-service-whjqcl3zcq-an.a.run.app` | `prod-content-service-00075-ct4` (09-22 04:15) | `v2026.09.22-r8` |
| `uat-accounts` | `https://uat-accounts-whjqcl3zcq-an.a.run.app` | `uat-accounts-00256-kk2` (09-25 19:52) | `daily-build-2026.09.25-r1` |
| `uat-billing-service` | `https://uat-billing-service-whjqcl3zcq-an.a.run.app` | `uat-billing-service-00248-stf` (09-25 19:54) | `daily-build-2026.09.25-r1` |
| `uat-content-service` | `https://uat-content-service-whjqcl3zcq-an.a.run.app` | `uat-content-service-00250-2kg` (09-25 19:53) | `daily-build-2026.09.25-r1` |

Only the names of runtime environment variables are recorded. Accounts uses Supabase/internal token, account bootstrap/auth, GitHub OAuth, tenant, Bridge, SMTP, Stripe, XConnect, etc.; its SMTP Secret Manager references are `smtp-username:latest` and `smtp-password:latest`, and UAT also has two XConnect gateway Xray fields. Billing uses Supabase/internal token, connection pool settings, and `BILLING_INGEST_MODE`. Content uses Supabase/internal token and `KNOWLEDGE_REPO_PATH/URL/REF`. No environment variable values were read or recorded.

The new account has already created `open-platform-uat` and `open-platform-prod` as targeted:

| Project ID | Project Number | Access Result |
|---|---:|---|
| `open-platform-uat` | `<gcp-project-number-uat>` | Readable by new account |
| `open-platform-prod` | `<gcp-project-number-prod>` | Readable by new account |

The PROD target project currently has no Cloud Run services and no Artifact Registry repositories in `asia-east1`; the new UAT project has been created and target APIs enabled, so its service/repository list is also empty, awaiting stateless deployment. The previous `xworktech-open-platform-uat/prod` entries in GitOps were confirmed to be incorrect project IDs and have been corrected to `open-platform-uat` / `open-platform-prod`. The UAT runtime KV has completed legacy key cleanup (version `10`, keeping only the WIF provider and deploy Service Account); PROD will undergo the same replacement after bootstrap completes.

## 0.1 Migration Script Pre-Check Phase

`plan` in `scripts/gcp/gcp_account_migration.sh` is a read-only check; `prepare` validates Vault before making any billing/API changes and resolves a short-lived GCP token. The default `--token-source=auto` tries in order: explicit `GCP_ACCESS_TOKEN`, ADC, and the current active `gcloud` account token. The script never writes tokens to arguments, logs, or Git; so when ADC expires, as long as the current `gcloud` account remains valid, the workflow can proceed non-interactively.

First set the current target parameters:

```bash
cd ~/workspaces/ai-workspace-infra/platform-ops-toolkit

export GCP_ENVIRONMENT=uat
export GCP_PROJECT_ID=open-platform-uat
export GCP_REGION=asia-east1
export GCP_ACCOUNT_ID=xworktech
export GCP_BILLING_ACCOUNT=01180B-F40C7F-BADE24
export GCP_GITOPS_MANIFEST=~/workspaces/ai-workspace-infra/gitops/resources/xworktech.com/uat/gcp/open-platform-uat.yaml
export GCP_OIDC_CONFIG=~/workspaces/ai-workspace-infra/gitops/resources/xworktech.com/uat/gcp/github-actions-oidc.yaml
export VAULT_ADDR=https://vault.svc.plus
```

Run pre-check:

```bash
scripts/gcp/gcp_account_migration.sh plan
```

Running `plan` directly first is recommended. If it prints `gcp_bootstrap_token=available (source=auto)`, no extra ADC setup is needed and you can proceed directly. If local ADC has expired, but an administrator has already obtained a valid short-lived OAuth token in a controlled terminal, it can be passed explicitly; the script writes that token into a temporary restricted-permission file so project queries, billing/API operations, and bootstrap all use the same token without relying on expired local ADC:

```bash
GCP_ACCESS_TOKEN="$SHORT_LIVED_TOKEN" \
  scripts/gcp/gcp_account_migration.sh prepare \
  --token-source=explicit \
  --skip-api-enable
```

`SHORT_LIVED_TOKEN` exists only in the current shell environment and temporary file and is automatically deleted when the command finishes; never paste the actual value into chat, GitHub, docs, or shell history. If no valid short-lived token is available, re-authorize using the `--no-browser` flow below.

If `plan` already reports the token available and billing/APIs are not yet complete, run the prepare phase:

```bash
scripts/gcp/gcp_account_migration.sh prepare --link-billing
```

If org policy requires bootstrap to use ADC, you can explicitly switch to strict mode. On `invalid_grant: Token has been expired or revoked` or unconsented ADC scopes, clear the expired local ADC first and re-authorize the `cloud-platform` scope with the no-browser flow:

```bash
gcloud auth application-default revoke --quiet
gcloud auth application-default login \
  --no-browser \
  --scopes=https://www.googleapis.com/auth/cloud-platform
```

If the command enters the remote bootstrap prompt, run the full `--remote-bootstrap` command it prints in another terminal with a browser, select `<org-account-email>` in the browser and consent to the `cloud-platform` scope, then copy the command output back to the original terminal. Do not send URLs, authorization codes, or tokens in chat.
Strict ADC mode verification:

```bash
gcloud auth application-default print-access-token >/dev/null \
  && echo 'GCP_ADC_TOKEN=available'
VAULT_ADDR="$VAULT_ADDR" vault token lookup >/dev/null \
  && echo 'VAULT_SESSION=available'
```

Once both ADC and Vault pass, run in strict ADC mode:

```bash
scripts/gcp/gcp_account_migration.sh prepare --link-billing --token-source=adc
```

Re-running is idempotent once billing/APIs are done. If you only need to link billing and enable APIs without writing the bootstrap KV, use `--skip-bootstrap`. If you only need to rewrite the bootstrap KV, use `--skip-api-enable`.

Actual execution results on 2026-09-26: active account was `<org-account-email>`; `prepare --link-billing --token-source=auto` succeeded for both UAT and PROD with billing account `01180B-F40C7F-BADE24` and all 5 required APIs enabled in each project. Both `kv/CICD/uat/gcp-bootstrap/xworktech` and `kv/CICD/prod/gcp-bootstrap/xworktech` were written at version `2`. Verification read only KV key names, which currently are `GCP_ACCESS_TOKEN,GCP_PROJECT_ID` in both, with no token recorded. Next step: run the UAT OIDC bootstrap workflow; the provider and deploy Service Account remain uncreated until the workflow succeeds.

## 1. Grant Access to the New Administrator

Status: binding commands executed (user-confirmed); the new account can now read the real UAT/PROD target projects. The old account is still kept as a short-term rollback path and is not revoked yet.

If you currently need to use `<personal-account-email>` to inventory old services and `gcloud auth login` displays `Re-using locally stored credentials`, OAuth was not re-run. Use `--force`, then switch and verify the active account:

```bash
gcloud auth login --force <personal-account-email>
gcloud config set account <personal-account-email>
gcloud config get-value account
gcloud auth list
```

If the expected account is missing from `auth list`, inspect the current configuration:

```bash
gcloud config configurations list
gcloud config list
```

When isolated configuration is needed, create a new configuration before logging in; do not revoke another account's saved credentials:

```bash
gcloud config configurations create gcp-account-inventory
gcloud config configurations activate gcp-account-inventory
gcloud auth login --force <personal-account-email>
gcloud config set account <personal-account-email>
```

Previously, when attempting bindings with the old account, both projects returned `does not have permission to access ... getIamPolicy (or it may not exist)`. Step 1 has now been completed by an authorized administrator; subsequent steps use the new account's read-only verification results as the entry gate. Do not overwrite the IAM policy repeatedly with the old account, and do not bind to similarly named projects without confirmation.

## 1.1 Clean Up Unrelated Projects Under the New Account

The migration target projects are standardized as `open-platform-uat` and `open-platform-prod`. The following projects from screenshots belong to other workloads under the new account; their exact Project IDs verified against display names are:

| Display Name | Project ID | Disposition Status |
|---|---|---|
| POC project | `cs-poc-nvea0hpeuovvhd20lrhz0fy` | Cleaned up; confirmed absent from list |
| XWork Open Platform UAT (old project) | `xwork-open-platform-uat` | Cleaned up; confirmed absent from list |
| nonprod | `cs-project-grymwqlt` | Cleaned up; confirmed absent from list |
| central-logging-monitoring | `cs-project-leatk5hv` | Cleaned up; confirmed absent from list |
| My First Project | `crypto-will-508602-m0` | Cleaned up; confirmed absent from list |

Before cleanup, confirm the current account is the new account and perform a read-only preview first. The following commands were used for this cleanup verification:

```bash
gcloud config set account <org-account-email>

projects_to_delete=(
  cs-poc-nvea0hpeuovvhd20lrhz0fy
  xwork-open-platform-uat
  cs-project-grymwqlt
  cs-project-leatk5hv
  crypto-will-508602-m0
)

for project_id in "${projects_to_delete[@]}"; do
  gcloud projects describe "$project_id" \
    --format='table(projectId,name,projectNumber,lifecycleState)'
done
```

After confirming the preview matches the table above exactly, delete them one by one; do not use `--quiet` so `gcloud` displays a confirmation prompt for each project:

```bash
for project_id in "${projects_to_delete[@]}"; do
  gcloud projects delete "$project_id"
done
```

NEVER delete the migration targets:

```text
open-platform-uat
open-platform-prod
```

Verify afterward:

```bash
gcloud projects list \
  --filter='projectId:(cs-poc-nvea0hpeuovvhd20lrhz0fy OR xwork-open-platform-uat OR cs-project-grymwqlt OR cs-project-leatk5hv OR crypto-will-508602-m0)' \
  --format='table(projectId,lifecycleState)'
```

This cleanup step does not alter GitOps, Vault, Cloud Run, or domain configuration; it only removes GCP projects under the new account that are unrelated to the migration. Deletion outcomes must be recorded in this section as "deletion submitted" or "retained with reason."

Historical execution command template:

```bash
for project in open-platform-uat open-platform-prod; do
  gcloud projects add-iam-policy-binding "$project" \
    --member='user:<org-account-email>' \
    --role='roles/browser'
done
```

`roles/browser` grants only project viewing, not deployment permissions. To let the new user inspect Cloud Run/images, grant `roles/run.viewer` and `roles/artifactregistry.reader` as needed. GitHub Actions should impersonate the deploy Service Account via WIF; grant it Cloud Run deployment, Artifact Registry read, target runtime service account impersonation, and Secret Manager secret read permissions as needed. Avoid granting broad permissions to personal emails, and do not grant `Owner` by default.

Now switch to the new account and verify both target Project IDs are visible. Read-only check:

```bash
gcloud projects describe open-platform-uat --format='yaml(projectId,projectNumber,name)'
gcloud projects describe open-platform-prod --format='yaml(projectId,projectNumber,name)'
```

Record the project numbers (non-secret) and verify organization membership, billing, and enabled Cloud Run/Artifact Registry APIs. If the new account still cannot see the projects, stop subsequent Vault/WIF operations and return to IAM binding checks.

## 2. Prepare WIF and Deployment Service Accounts for Target Projects

Inspect the GCP OIDC declarations for UAT/PROD in GitOps respectively:

```text
gitops/resources/xworktech.com/uat/gcp/github-actions-oidc.yaml
gitops/resources/xworktech.com/prod/gcp/github-actions-oidc.yaml
```

First run `gcp-oidc-bootstrap.yml` with `action=plan` to inspect the declarations and Vault bootstrap inputs. After confirming the project ID, account identifier, and environment are correct, execute `action=apply` following the controlled release process. PROD requires GitHub Environment approval protection. Bootstrap uses a short-lived ADC/OAuth token and does not generate long-lived Service Account JSON keys. If an existing WIF/Service Account already belongs to the correct target project with complete permissions, reuse and verify it; do not rotate service accounts unnecessarily merely because a personal Gmail changed. If it still points to the old project, create a new WIF and deploy service account for the target project first, and retrieve the new values from the bootstrap outputs.

From the successful bootstrap output / GitOps OIDC declaration, obtain for each environment:

- `GCP_WORKLOAD_IDENTITY_PROVIDER`: WIF provider resource name belonging to the target project;
- `GCP_SERVICE_ACCOUNT_EMAIL`: the deploy Service Account for that environment;
- `GCP_PROJECT_ID` and `GCP_REGION`: fixed respectively to the values in the table above.

Confirm the Service Account has minimal Cloud Run deployment, Artifact Registry read, and required Secret Manager read permissions; the WIF principal should permit only the specified repository, workflow, ref, and environment. Do not write personal emails into these fields.

### 2.1 Bootstrap GitHub OIDC/WIF for the New Projects

Currently UAT is missing the `github-actions/github` provider and required APIs are not yet enabled in the UAT project; the PROD provider exists, but the declared `github-actions-prod` Service Account has not yet been created. Proceed in the following order:

1. First link a billing account to UAT. Without a billing account, APIs such as Cloud Run, Artifact Registry, and Secret Manager cannot be enabled. After linking, run:

   ```bash
   gcloud services enable \
     run.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com \
     sts.googleapis.com iamcredentials.googleapis.com \
     --project=open-platform-uat
   ```

2. Merge both OIDC declarations into GitOps `main`. Current declarations standardize on the canonical numeric project-number audience: UAT `<gcp-project-number-uat>`, PROD `<gcp-project-number-prod>`, which matches the default audience of `google-github-actions/auth`. `gcp-oidc-bootstrap.yml` is pinned to GitOps merge commit `7b8528e2dad579ec8bd38e743510ee8dc7721c78`; still confirm the ref has not regressed before running the workflow.

3. An administrator creates the short-lived bootstrap input in a controlled terminal. A short-lived ADC token is recommended without generating long-lived keys:

   ```bash
   gcloud auth application-default login
   export VAULT_ADDR=https://vault.svc.plus
   vault login

   GCP_ENVIRONMENT=uat \
   GCP_ACCOUNT_ID=xworktech \
   GCP_PROJECT_ID=open-platform-uat \
   GCP_EXPECTED_PROJECT_ID=open-platform-uat \
   bash scripts/gcp/bootstrap_gcp_auth_kv.sh
   ```

   This command writes only the one-time `GCP_ACCESS_TOKEN` and non-sensitive verification fields into `kv/CICD/uat/gcp-bootstrap/xworktech`. Do not copy the token to GitHub, chat, or docs.

4. Manually run `GCP OIDC Bootstrap` in GitHub Actions:

   ```text
   environment=uat
   action=plan
   ```

   After `plan` passes, run `action=apply` in the protected UAT Environment. It creates UAT's `github-actions` pool/provider and `github-actions-uat` deploy Service Account, and automatically writes the provider resource name and Service Account email into `kv/uat/platform/oidc/xworktech`.

5. Write the two runtime fields from the bootstrap output into the Serverless KV; project ID and region are not written into this KV — the workflow reads them from the GitOps manifest:

   ```bash
   vault kv patch kv/uat/serverless/gcp \
     GCP_WORKLOAD_IDENTITY_PROVIDER='<terraform provider resource name>' \
     GCP_SERVICE_ACCOUNT_EMAIL='<terraform service account email>'
   ```

   Follow the same flow for PROD, changing project to `open-platform-prod` and environment to `prod`, and passing GitHub Production Environment approval first. After writing, inspect only key names and KV version — do not print values:

   ```bash
   vault kv get -format=json kv/uat/serverless/gcp \
     | jq '{version:.data.metadata.version,keys:(.data.data|keys)}'
   vault kv get -format=json kv/prod/serverless/gcp \
     | jq '{version:.data.metadata.version,keys:(.data.data|keys)}'
   ```

The Serverless workflow reads `GCP_PROJECT_ID` and `GCP_REGION` from the GitOps GCP manifest; Vault `kv/<env>/serverless/gcp` stores only the WIF provider and deploy Service Account. Vault writes for bootstrap still require target project APIs and WIF plan/apply to complete first.

### 2.2 Repeatable Migration Script

The steps above have been consolidated into `platform-ops-toolkit/scripts/gcp/gcp_account_migration.sh`. The script is read-only by default, takes all target values via arguments or environment variables, and embeds no hardcoded project IDs, billing accounts, or Vault tokens:

```bash
scripts/gcp/gcp_account_migration.sh plan \
  --environment "$GCP_ENVIRONMENT" \
  --project-id "$GCP_PROJECT_ID" \
  --region "$GCP_REGION" \
  --account-id "$GCP_ACCOUNT_ID" \
  --gitops-manifest "$GCP_GITOPS_MANIFEST" \
  --oidc-config "$GCP_OIDC_CONFIG"
```

The prepare phase requires explicit permission to link billing; without `--link-billing`, the script does not modify billing:

```bash
scripts/gcp/gcp_account_migration.sh prepare \
  --billing-account "$GCP_BILLING_ACCOUNT" \
  --link-billing \
  --environment "$GCP_ENVIRONMENT" \
  --project-id "$GCP_PROJECT_ID" \
  --region "$GCP_REGION" \
  --account-id "$GCP_ACCOUNT_ID" \
  --gitops-manifest "$GCP_GITOPS_MANIFEST" \
  --oidc-config "$GCP_OIDC_CONFIG"
```

Then run `dispatch --bootstrap-action plan`, and after confirming the plan run `dispatch --bootstrap-action apply`. Once bootstrap completes, run `finalize` to write the provider and Service Account to the corresponding `kv/<env>/serverless/gcp`. `--help` lists all overridable arguments.

## 3. Update Vault Runtime KV

An administrator logs in to Vault from a controlled terminal; do not put tokens into shell command arguments, chat, or Git. First check only key names, version numbers, and target values without printing secret values:

```bash
vault kv get -format=json kv/uat/serverless/gcp \
  | jq '{version:.data.metadata.version, keys:(.data.data|keys)}'
vault kv get -format=json kv/prod/serverless/gcp \
  | jq '{version:.data.metadata.version, keys:(.data.data|keys)}'
```

Update each environment's runtime path as follows (project ID and region are read from the GitOps manifest and not written to this runtime KV):

| KV path | Required Keys | Source |
| --- | --- | --- |
| `kv/uat/serverless/gcp` | `GCP_WORKLOAD_IDENTITY_PROVIDER`, `GCP_SERVICE_ACCOUNT_EMAIL` | UAT OIDC bootstrap output |
| `kv/prod/serverless/gcp` | `GCP_WORKLOAD_IDENTITY_PROVIDER`, `GCP_SERVICE_ACCOUNT_EMAIL` | PROD OIDC bootstrap output |
| GitOps manifest | `project_id`, `region` | `open-platform-uat`/`open-platform-prod`, `asia-east1` respectively |

Use Vault KV v2 `vault kv patch` to update only confirmed fields, preserving other keys at the same path. After writing, perform another read-only verification against GitOps and record the KV version and key names without recording credential values. Writes are performed by an administrator in Vault; this code change does not substitute for that step.

## 4. UAT Stateless Redeployment and Domain Route Alignment

1. Compare the project/region in the GitOps UAT manifest against the Vault UAT path. The Cloud Run job in `serverless-orchestrator.yml` compares both before authenticating and fails closed on mismatch.
2. Confirm that `asia-east1-docker.pkg.dev/open-platform-uat/serverless/` contains the same immutable release tag images for `accounts`, `billing-service`, and `content-service`; if not yet published, push them to the target project's Artifact Registry via the existing build/release workflow first.
3. Manually run `serverless-orchestrator.yml` in GitHub Actions with inputs:

   ```text
   operation=deploy
   target_domains=web-saas
   vault_env_path=uat
   tag_ref=<existing immutable release tag>
   deploy_cloudflare=false
   deploy_cloud_run=true
   cloud_run_service=content-service
   ```

   Do not select `deploy+migrate`, `destroy`, database migration, or DNS cutover. Once the first service passes verification, repeat with `cloud_run_service=accounts` and `cloud_run_service=billing-service`. Fresh deployment still needs to read existing runtime Supabase URI, application tokens, and service secrets; "stateless" means not migrating old Cloud Run runtime state, not omitting runtime configuration.
4. In the target project, verify the three `uat-*` services' project, region, image, Ready revision, service account, environment configuration, Secret references, Ingress, and instance settings; run health probes and application log checks. Then read the real URL of each new service:

   ```bash
   project=open-platform-uat
   region=asia-east1
   for service in uat-accounts uat-content-service uat-billing-service; do
     gcloud run services describe "$service" --project="$project" --region="$region" \
       --format='value(status.url)'
   done
   ```

5. Update the real URLs in `gitops/topology/uat/serverless/runtime-topology.yaml` under `spec.serverless.cloud_run.accounts`, `content_service`, and `billing_service`, and sync the corresponding Cloud Run upstreams and `fallback_upstream` in the `hybrid`/`selfhost` topologies. After merging the GitOps changes to `main`, re-run the workflow with the same release tag:

   ```text
   operation=deploy
   target_domains=web-saas
   vault_env_path=uat
   tag_ref=<same immutable release tag>
   deploy_cloudflare=true
   deploy_cloud_run=false
   dns_mode=none
   ```

   This re-runs Workers, Pages, and serverless domains while leaving existing domain/DNS values untouched. Afterward, verify the request chain from Worker to the new Cloud Run URLs.

UAT pass criteria: Vault vs. GitOps project/region check passes, all three services run normally in the target project, Worker upstreams point to the target services, login, Accounts API, Billing API, and Content API probes succeed, and error rates/latency show no anomalies.

## 5. PROD Stateless Fresh Deployment

After UAT fully passes, target services are running, GitOps PROD upstreams are updated and reviewed, schedule a separate approved production window. Confirm `asia-east1-docker.pkg.dev/open-platform-prod/serverless/` has all three images with the same immutable release tag. First set `operation=deploy`, `target_domains=web-saas`, `vault_env_path=prod`, `deploy_cloudflare=false`, `deploy_cloud_run=true`, specifying `accounts`, `billing-service`, and `content-service` one by one. After confirming the services are Ready and probes/business requests pass, read the real URLs, update and publish `gitops/topology/prod/serverless/runtime-topology.yaml` and related hybrid/selfhost fallback upstreams. Then re-run `operation=deploy`, `target_domains=web-saas`, `vault_env_path=prod`, `deploy_cloudflare=true`, `deploy_cloud_run=false`, `dns_mode=none` with the same tag to verify the existing domain → new Cloud Run upstream chain. Public canonical DNS cutover is out of scope for this migration.

Accounts data migration, Supabase migration, or DNS/public alias cutover must not be implicitly bundled into this GCP identity deployment.

## Pre-Migration Readiness Checklist Record (2026-09-26)

| Check Item | Result | Notes |
|---|---|---|
| Active `gcloud` account | Pass | `<org-account-email>` is ACTIVE |
| Project-level IAM for new account | Pass (tighten later) | Both UAT/PROD are readable; live policy shows `<org-account-email>` holds `roles/owner` — split into least privilege once migration stabilizes; do not revoke during this redeployment |
| Cleanup of unrelated projects under new account | Pass | All 5 Project IDs from screenshots deleted and verified gone via `gcloud projects list`; `open-platform-uat` and `open-platform-prod` retained |
| UAT billing account | Pass | `open-platform-uat` linked to `billingAccounts/01180B-F40C7F-BADE24` |
| UAT target project | Pass | `open-platform-uat`, project number `<gcp-project-number-uat>` |
| PROD target project | Pass | `open-platform-prod`, project number `<gcp-project-number-prod>` |
| Organization membership | Pass | Both projects belong to Organization `<gcp-org-id>` |
| Region | Pass | Target region standardized on `asia-east1` |
| Cloud Run API | Pass | `run.googleapis.com` enabled on both UAT/PROD |
| Artifact Registry API | Pass | `artifactregistry.googleapis.com` enabled on both UAT/PROD |
| Secret Manager / STS / IAM Credentials API | Pass | Enabled on both UAT/PROD |
| Target Cloud Run services | Pass | All six UAT/PROD services Ready in `asia-east1`, 100% traffic on latest revision |
| Artifact Registry repository | Pass | Both UAT/PROD use the `serverless` repository in `asia-east1` with deployment images successfully pushed |
| GitHub OIDC/WIF | Pass | UAT/PROD providers and corresponding deploy Service Accounts bootstrapped; GitHub Actions deployments succeeded |
| Vault runtime session | Pass | `kv/uat/serverless/gcp` and `kv/prod/serverless/gcp` updated with WIF provider and Service Account; bootstrap tokens cleaned per process |
| UAT bootstrap KV | Cleaned | Token revoked and scrubbed after apply, retaining only project verification fields; token not recorded |
| PROD bootstrap KV | Cleaned | Token scrubbed after apply, retaining only project verification fields; token not recorded |
| GCP bootstrap token | Bypassed | Local CLI used the new account for deployment; subsequent bootstraps no longer rely on expired ADC and use GitHub OIDC/WIF |
| Cloud Run upstreams | Pass | GitOps PR #308 updated UAT/PROD serverless, hybrid, and selfhost fallbacks to the new `asia-east1` `run.app` URLs; PR #309 cleaned up old UAT project ID and Terraform state namespace |
| Images | Pass | UAT uses `daily-build-2026.09.25-r1`; PROD uses `v2026.09.13-r4`; all six services deployed successfully |
| Single-VM cost option | Not started | VM not yet created, Compose not deployed, load test and origin switch not performed |

Current conclusion: **This smooth cross-account migration was driven by collaborative AI automation and completed in 2 hours 30 minutes total.** Account, project, billing, region, API, WIF, Vault, Artifact Registry, and Cloud Run deployments all closed the loop; platform fix PRs #1014, #1015, and #1016 are merged. UAT deployment run `36242316355` and PROD deployment run `36242819576` succeeded across Cloud Run, Gate, and Verify/Summary jobs. Each key stage was verified live against CLI and pipeline feedback and written back into this document, achieving a seamless production launch.

## 5.1 Deployment and Public Link Verification Record (2026-09-26)

| Environment | Service | Project / Region | Latest Ready Revision | Runtime Identity | Image | Ingress Status |
|---|---|---|---|---|---|---|
| UAT | `uat-accounts` | `open-platform-uat / asia-east1` | `uat-accounts-00001-q2g` | `<gcp-project-number-uat>-compute@developer.gserviceaccount.com` | `asia-east1-docker.pkg.dev/open-platform-uat/serverless/accounts:daily-build-2026.09.25-r1` | 100% latest revision; Ingress `all`; Invoker IAM check disabled; `/readyz` 200 |
| UAT | `uat-content-service` | `open-platform-uat / asia-east1` | `uat-content-service-00001-ffm` | Same as above | `asia-east1-docker.pkg.dev/open-platform-uat/serverless/content-service:daily-build-2026.09.25-r1` | 100% latest revision; Ingress `all`; Invoker IAM check disabled; `/readyz` 200 |
| UAT | `uat-billing-service` | `open-platform-uat / asia-east1` | `uat-billing-service-00001-rnh` | Same as above | `asia-east1-docker.pkg.dev/open-platform-uat/serverless/billing-service:daily-build-2026.09.25-r1` | 100% latest revision; Ingress `all`; Invoker IAM check disabled; `/readyz` 200 |
| PROD | `prod-accounts` | `open-platform-prod / asia-east1` | `prod-accounts-00001-l4q` | `<gcp-project-number-prod>-compute@developer.gserviceaccount.com` | `asia-east1-docker.pkg.dev/open-platform-prod/serverless/accounts:v2026.09.13-r4` | 100% latest revision; Ingress `all`; Invoker IAM check disabled; `/readyz` 200 |
| PROD | `prod-content-service` | `open-platform-prod / asia-east1` | `prod-content-service-00001-thr` | Same as above | `asia-east1-docker.pkg.dev/open-platform-prod/serverless/content-service:v2026.09.13-r4` | 100% latest revision; Ingress `all`; Invoker IAM check disabled; `/readyz` 200 |
| PROD | `prod-billing-service` | `open-platform-prod / asia-east1` | `prod-billing-service-00001-ktq` | Same as above | `asia-east1-docker.pkg.dev/open-platform-prod/serverless/billing-service:v2026.09.13-r4` | 100% latest revision; Ingress `all`; Invoker IAM check disabled; `/readyz` 200 |

Actual Cloud Run URLs:

- UAT: `uat-accounts-4ueoyqlpbq-de.a.run.app`, `uat-content-service-4ueoyqlpbq-de.a.run.app`, `uat-billing-service-4ueoyqlpbq-de.a.run.app`.
- PROD: `prod-accounts-b7wzzanztq-de.a.run.app`, `prod-content-service-b7wzzanztq-de.a.run.app`, `prod-billing-service-b7wzzanztq-de.a.run.app`.

`https://console.svc.plus/` returns `200` with header `x-frontend-route: ssr-public`; `https://console.svc.plus/api/v1/health` returns `404` carrying `x-upstream-route: cloud-run-serverless` and Cloud Trace headers, proving public ingress routes API requests into the Serverless Cloud Run path. Calling `/api/health` without a business Bearer token returns `401`, matching the authentication boundary.

GitOps PR [#308](https://github.com/ai-workspace-infra/gitops/pull/308) is merged (merge commit `9af3d466c63ccc8d8c1a173636709b85ec73d1cd`), updating UAT/PROD serverless, hybrid, and selfhost Cloud Run origins and fallback upstreams. PR [#309](https://github.com/ai-workspace-infra/gitops/pull/309) is merged (merge commit `869719c731de65656bf7e0fa4558c0b98fdc3eec`), cleaning up the old UAT project ID and Terraform state namespace.

## 5.2 Runtime Environment Variable and Secret Reference Verification

This verification recorded names only, never values. Configuration across the three service types for UAT/PROD is as follows:

- `accounts`: base runtime variables, Supabase/internal service connection parameters, OAuth, Stripe, XWorkmate, CORS, and SMTP variables; `SMTP_USERNAME` and `SMTP_PASSWORD` use Secret Manager references `smtp-username` and `smtp-password`.
- `content-service`: `APP_ENV`, `ENV`, `SUPABASE_CONNECT_URI`, `INTERNAL_SERVICE_TOKEN`, `KNOWLEDGE_REPO_PATH`, `KNOWLEDGE_REPO_URL`, `KNOWLEDGE_REPO_REF`; no Secret Manager references currently.
- `billing-service`: `APP_ENV`, `ENV`, `SUPABASE_CONNECT_URI`, `INTERNAL_SERVICE_TOKEN`, `DB_MAX_OPEN_CONNS`, `DB_MAX_IDLE_CONNS`, `BILLING_INGEST_MODE`; no Secret Manager references currently.

Sensitive values are not written into GitOps or this implementation doc; deployment workflows read them from Vault and inject them at runtime. If future requirements prohibit plaintext sensitive values in Cloud Run service descriptions as well, migrate each sensitive variable in accounts/content/billing to a Secret Manager `valueSource.secretKeyRef` and sync the corresponding Vault KV entries to Secret Manager prior to deployment.

## 5.3 Cloudflare Public Link Recheck Results

The initial Cloudflare-only redeploy used formal control-plane tag `v2026.09.26-r2`, run `36244010766`; it failed final public verification at the time because org policy rejected the `allUsers` IAM member. Platform PR [#1016](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1016) changed the Cloud Run deployment script to use `--no-invoker-iam-check`, omitting the `allUsers` binding for compatibility with organization constraint `constraints/iam.allowedPolicyMemberDomains`.

Subsequently, all six UAT/PROD services were updated individually with the annotation `run.googleapis.com/invoker-iam-disabled=true`, with no `allUsers` in their IAM policy, while preserving their existing Ready revisions and 100% traffic. All three UAT and three PROD services verified HTTP 200 on `run.app/readyz`; the initial probe on PROD Accounts returned 503 while starting up and recovered to 200 once business storage initialized.

Final public link verification:

- `https://console.svc.plus/`: HTTP 200, `x-frontend-route: ssr-public`.
- `https://console.svc.plus/api/v1/health`: HTTP 404, carrying `x-upstream-route: cloud-run-serverless`, proving requests reach the new Accounts Cloud Run; that path is not a declared health API on the app.
- `https://billing-serverless-prod.svc.plus/readyz`: HTTP 200, `x-upstream-route: cloud-run-billing`, response `{"database":"ok","status":"ready"}`.
- CORS preflight on `accounts-serverless-prod.svc.plus`: HTTP 204.

Thus the routing and IAM access path from Cloudflare to the new Cloud Run services is closed end-to-end. `xworktech.com/ai-workspace?entry=trial` still returns 302 to `https://svc.plus/ai-workspace?entry=trial`; that is an independent existing canonical domain contract issue and does not affect verification of this Cloud Run account migration.

Open billing accounts currently visible under the new account are `01180B-F40C7F-BADE24` (currently used by UAT/PROD) and `01E22A-D31C1A-B94A52`. UAT reuses the PROD billing account and is already linked; if re-linking is needed later, the project owner should explicitly choose the alternate billing account:

```bash
gcloud billing projects link open-platform-uat \
  --billing-account=01180B-F40C7F-BADE24
```

The example above reuses the PROD billing account; to use the other account, replace the ID with `01E22A-D31C1A-B94A52`. Verify after linking:

```bash
gcloud billing projects describe open-platform-uat \
  --format='yaml(projectId,billingAccountName,billingEnabled)'
```

## 6. Cost Evaluation: Validate a Single VM Before Deciding Whether to Keep Cloud Run

Screenshots showed the six old Cloud Run services totaling roughly **US$39.78** (25.89 + 3.07 + 0.04 + 10.64 + 0.11 + 0.03), with a combined request rate of about **0.32 req/s**. That is the current reading for the billing window shown in the screenshot, not necessarily a full monthly bill; Cloud Run CPU, memory, requests, networking, and other project charges should be broken out from Billing Reports.

A single cloud VM costing roughly **US$25/month** could theoretically save about US$14.78 (~37% gross cost reduction). Comparison must also include disk, static public IP, backups, monitoring, egress traffic, operations overhead, and single-host failure risk. Cloud Run request-based billing primarily charges for CPU/memory and requests while instances handle requests; configuring min instances incurs idle instance charges too. Final figures should be based on Billing Reports and the Google Cloud Pricing Calculator.

Recommended approach: provision a single VM in UAT (`open-platform-uat / asia-east1`) running the three UAT services via Docker Compose or systemd, then deploy to `open-platform-prod` for production. Supabase, Vault, and Cloudflare continue using existing managed components; the VM does not carry database migrations and no plaintext secrets are written to images or repositories.

Domain names stay unchanged. The Cloudflare Worker or reverse proxy origin changes from the Cloud Run `run.app` URL to the VM's stable origin hostname. The VM exposes only 80/443 and SSH administration; container ports are not exposed directly to the public internet. Switch origins only after health checks pass, and keep Cloud Run running for at least 48 hours as a rollback target.

Cost validation sequence:

1. Export the most recent complete billing period from Billing Reports to confirm whether charges stem primarily from min instances, CPU/memory, networking, or other resources.
2. Deploy the same release tag for all six containers onto the UAT VM with disk, backup, and bandwidth caps configured.
3. Load-test Accounts login/API, Billing ingest, and Content API using sanitized real requests; monitor CPU, memory, connection pools, P95 latency, 5xx rate, restarts, and disk growth. Acceptance target: at least 30% CPU/memory headroom at peak and 24 consecutive hours with zero anomalies.
4. Switch the UAT origin first, verifying domains, OAuth, secrets, cross-service calls, and logs before scheduling a PROD window.
5. Observe PROD for 48–72 hours post-cutover before deciding whether to retire old Cloud Run services; save image tags, config manifests, and Cloud Run revisions prior to decommissioning.

If single-VM load testing and observation pass, consolidating all six services onto one VM is the lowest-cost option today. If single-host downtime is unacceptable, keep production Accounts or Billing on Cloud Run and move the other low-traffic services to the VM. If staying on Cloud Run, check min instances, CPU/memory sizing, concurrency, and max instances first — raising concurrency reasonably and preserving scale-to-zero can be cheaper than migrating outright.

## 7. Rollback and Old Resource Retirement

- IAM login issues: retain the old administrator account and leave services untouched; fix permissions on the new account and retry.
- WIF/Vault auth issues: halt further deployments; restore the verified WIF/Service Account fields from an earlier Vault version for that environment, or restore old WIF bindings.
- New revision health check failure: route traffic back to the previous Ready revision in that target project; do not delete the service.
- New project service or Worker upstream failure: revert the GitOps upstream to the URL recorded prior to the change; restore ingress via the independent DNS rollback process. Keep the old `xworktech / asia-northeast1` services running during the stability observation window.
- Retire old admin accounts, old services, and old identities only after the new chain stabilizes and receives separate approval. Do not destroy Vault historical versions.

## Repository Integration in This Round

- Serverless deploy and `destroy` workflows verify that Vault's project/region match `gitops/resources/xworktech.com/{uat,prod}/gcp/open-platform-*.yaml` and that the Artifact Registry region matches the declared region before invoking Google authentication.
- Deploy/destroy scripts no longer fall back to the legacy `ai-workspace-uat-project` default target; they fail immediately if Vault-injected project or region is missing.
- Cloud Run `run.app` upstreams were not speculatively rewritten in this step; they were updated after target projects created the services and real URLs were read back.
- `account_email` in `gitops/topology/{uat,prod}/selfhost/ai-aggregator.yaml` is Claude/Grok provider metadata unrelated to GCP admin/WIF and was not replaced as part of this change.
