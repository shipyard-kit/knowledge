---
title: "Vault CICD Credentials Migration TL;DR"
description: "kv/CICD/details is not an existing secret path. The currently readable source path is..."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
---

# Vault CICD Credentials Migration TL;DR

## Conclusion

`kv/CICD/details` is not an existing secret path. The currently readable source path is:

```text
Mount:  kv
Path:   CICD
Version: 40
CLI:    kv/CICD
API:    /v1/kv/data/CICD?version=40
```

Therefore, do not use `kv/CICD/details`.

## Execution Script

Script location:

```text
scripts/vault/vault_migrate_cicd_details.sh
```

Run a dry-run first:

```bash
cd /Users/shenlan/workspaces/ai-workspace-infra/platform-ops-toolkit

./scripts/vault/vault_migrate_cicd_details.sh \
  --token "$VAULT_TOKEN" \
  --source-path=kv/CICD \
  --source-version=40
```

Interactive token entry is recommended to avoid leaving the token in shell history:

```bash
export VAULT_ADDR=https://vault.svc.plus
read -rsp 'Vault token: ' VAULT_TOKEN
printf '\n'
export VAULT_TOKEN

./scripts/vault/vault_migrate_cicd_details.sh \
  --source-path=kv/CICD \
  --source-version=40
```

Only write after confirming the dry-run output:

```bash
./scripts/vault/vault_migrate_cicd_details.sh \
  --source-path=kv/CICD \
  --source-version=40 \
  --apply
```

## Default Migration Rules

Common credentials are written to `kv/CICD`:

```text
GHCR_USERNAME
GHCR_TOKEN
ROOT_BOOTSTRAP_PASSWORD
```

Provider/host credentials are written to the three environment paths:

```text
kv/CICD/sit
kv/CICD/uat
kv/CICD/prod
```

Containing:

```text
SSH_PRIVATE_DEPLOY_KEY_B64
VULTR_API_KEY
```

Terraform state credentials are written separately to:

```text
kv/CICD/sit/iac_state
kv/CICD/uat/iac_state
kv/CICD/prod/iac_state
```

Containing:

```text
TF_STATE_ENDPOINT
TF_STATE_BUCKET
TF_STATE_ACCESS_KEY
TF_STATE_SECRET_KEY
TF_STATE_REGION
```

## Unclassified Keys

The script stops when it encounters unclassified keys and will not write even when `--apply` is specified. Currently unclassified items include Cloudflare, GPG, NPM, backup, service token, and non-B64 SSH key credentials.

This is intentional: the environment ownership of these keys has not yet been confirmed in repository docs, so they must not be copied directly into all three environments.

If your immediate goal is simply to populate the base credentials required by workflows, you can leave unclassified keys at the source path and proceed with migrating the confirmed keys:

```bash
./scripts/vault/vault_migrate_cicd_details.sh \
  --source-path=kv/CICD --source-version=40 \
  --unclassified-to=leave --apply
```

Only when you have confirmed that unclassified keys temporarily reuse the same value may you choose one of the following strategies:

```bash
# 写入公共路径；仅适用于确认三环境共用的凭据
./scripts/vault/vault_migrate_cicd_details.sh \
  --source-path=kv/CICD --source-version=40 \
  --unclassified-to=shared --apply

# 写入 sit/uat/prod；只是路径隔离，值仍然相同
./scripts/vault/vault_migrate_cicd_details.sh \
  --source-path=kv/CICD --source-version=40 \
  --unclassified-to=envs --apply
```

`--unclassified-to=envs` does not equal true credential isolation. Before production use, replace them with separate Cloudflare, Vultr, SSH, and service tokens.

## Security Constraints

- The script defaults to dry-run; `--apply` must be passed explicitly to write to Vault.
- By default, keys already present at the target path are skipped; `--force` is required to overwrite.
- Does not delete the `kv/CICD` source path or version 40.
- Never prints secret values — only paths, versions, and key names.
- Passing `--token TOKEN` exposes the token in shell history and process arguments; prefer interactive input.
- Any Vault token that has already been exposed in a terminal or chat must be revoked and regenerated.

## Post-Write Verification

Check key names only; do not print values:

```bash
for path in kv/CICD kv/CICD/sit kv/CICD/uat kv/CICD/prod; do
  vault kv get -format=json "$path" \
    | jq -r --arg path "$path" '"\($path): " + ((.data.data // {}) | keys | join(","))'
done
```
