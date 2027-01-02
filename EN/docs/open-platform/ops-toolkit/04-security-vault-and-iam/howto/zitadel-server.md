---
title: Standalone Shared ZITADEL Deployment
description: "Entrypoint: .github/workflows/zitadel-server.yml. Targets are resolved from GitOps resources/svc.plus/shared/gcp/open-platform-shared-iam.yaml; the current target is open-platform-shared-510113 /…"
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
---

# Standalone Shared ZITADEL Deployment

Entrypoint: `.github/workflows/zitadel-server.yml`. Targets are resolved from GitOps
`resources/svc.plus/shared/gcp/open-platform-shared-iam.yaml`; the current target is
`open-platform-shared-510113 / iam-shared-0`, with service domains taken from `service_domains`.

| `deploy_action` | `service_stage` | Behavior |
| --- | --- | --- |
| `plan` | `none` | Standalone IAM Terraform state plan |
| `apply` | `none` | Create or update IAM infrastructure only |
| `apply` | `deploy` | Deploy ZITADEL after infrastructure succeeds |
| `none` | `deploy` | Deploy or upgrade ZITADEL standalone on an existing VM |
| `none` | `verify` | Verify only public OIDC discovery, issuer, and JWKS endpoints |

Following the Vault/Observability entrypoints, Shared service jobs use the GitHub `prod` Environment and `main` ref; resource identity comes from declarations, and GCP identity is loaded via GitHub OIDC → Vault → WIF.
At runtime, a temporary OS Login key, a runner `/32` SSH firewall rule, and a single-host inventory are generated, and access is revoked after the job finishes. The default action is `plan`, with no `destroy` or migration entrypoint.

If `iam.svc.plus` does not yet point to the new VM, explicitly enable the DNS job in the same run:

```text
dns_action=update
confirm_dns_change=true
cloudflare_zone_id=<optional-32-character-zone-id>
```

The DNS job uses `CLOUDFLARE_DNS_API_TOKEN` from the `prod` Environment, updates only the declared `iam.svc.plus` A record, and waits until DNS resolves to the Terraform-declared VM. When `cloudflare_zone_id` is omitted, the unique active Cloudflare zone is resolved automatically from the `svc.plus` suffix of `iam.svc.plus`; `dns_action=none` is the default.
ZITADEL Ansible/Doco-CD deployment runs only after DNS succeeds.

Before first deployment, create the dedicated Vault role/policy:

```bash
bash scripts/create_vault_service_repo_roles.sh --apply \
  --role github-actions-platform-ops-toolkit-shared-zitadel
```

Use an authorized administrator CLI session. The deployment job reads only:

Initial Shared KV bootstrap uses Toolkit's IAM bootstrap entrypoint. It writes only the following two KV v2 paths — it does not create VMs, run Terraform/Ansible, modify DNS, or migrate legacy services:

```bash
export VAULT_ADDR='https://vault.svc.plus'
# 使用授权管理员会话：VAULT_TOKEN 或本机 vault login
bash scripts/cloud/bootstrap/iam/bootstrap_zitadel_kv.sh --check
bash scripts/cloud/bootstrap/iam/bootstrap_zitadel_kv.sh --apply --generate-missing
bash scripts/cloud/bootstrap/iam/bootstrap_zitadel_kv.sh --check
```

`--generate-missing` generates independent random values only for missing fields while preserving existing ones; to rotate explicitly, pass the matching environment variables with `--apply`. The script never prints secret values.

Contract read by the deployment job:

| KV v2 API path | Fields |
| --- | --- |
| `kv/data/shared/platform/oidc/open-platform-shared` | Existing four GCP WIF identity fields |
| `kv/data/shared/iam` | `masterkey`, `zitadel-admin@iam.svc.plus`, `login_session_cookie_secret` (at least 32 characters) |
| `kv/data/shared/databases` | `postgres_root_password`, `zitadel_pg_password` |

`masterkey` must be a persistently stored, non-placeholder 32-character key; redeployments keep the same key.
The administrator password must satisfy the existing role's complexity requirements. Credentials are injected and masked by the Vault action; temporary Ansible extra-vars files use mode `0600` and are deleted when the job finishes — neither credentials nor inventory are uploaded.

IAM DNS must point to the GitOps-declared VM public IP first; otherwise deployment stops to prevent Caddy ACME requests from hitting an old node. The VM must be `RUNNING` with OS Login enabled. The GCP service account requires the standard Shared-service instance-read, OS Admin Login, and temporary firewall permissions.

The application entrypoint uses `playbooks/deploy_iam_domain.yml`, preparing local PostgreSQL and the dedicated ZITADEL database/user first before invoking `playbooks/deploy_zitadel_docker.yaml` as requested.
No other business databases are initialized. This entrypoint pins `zitadel_deployment_mode=doco-cd`; Ansible manages only host secrets, PostgreSQL, Caddy, and the standalone Doco-CD runtime, while the application stack is managed by GitOps `.doco-cd.zitadel.yaml` → `compose/zitadel/docker-compose.yml`.
The resolved GitOps SHA is passed to both IaC and Doco-CD using `target: zitadel` so it does not accidentally deploy the repository's default Web SaaS stack. API, Login, and Doco-CD image digests come from GitOps `.env.shared`; upgrades go through reviewed GitOps PRs and explicit reruns.
This follows the [Doco-CD target configuration polling contract](https://doco.cd/latest/Poll-Settings/).

Merge the corresponding GitOps and Playbooks PRs before deploying Toolkit. Legacy Compose mode remains only as an explicitly selected compatibility entrypoint and does not co-manage the app alongside Doco-CD. Existing legacy stacks are never taken over automatically and their data is never deleted; if an older IAM container already exists on the target host, plan a separate non-destructive takeover rather than running two stacks side by side.
Host config and secrets are written to `root`/mode-`0600` files; the persistent database and `/opt/zitadel` PAT are not cleaned up.
Redeployments reject accidental changes to an existing `masterkey`. Initialization uses the [official ZITADEL start-from-init flow](https://zitadel.com/docs/self-hosting/manage/cli/overview) without swallowing initialization failures.

Deployment success requires confirming the live API/Login containers run the target digests and are healthy, followed by TLS OIDC discovery verification; a healthy Doco-CD container alone does not count as acceptance. Passing code checks does not prove remote deployment is complete.
