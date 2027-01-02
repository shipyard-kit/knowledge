---
title: 'Accounts Bridge Credential Pepper: TL;DR'
description: BRIDGE_CREDENTIAL_TOKEN_PEPPER is the long-lived secret used by the Accounts server to HMAC-SHA256 hash Bridge user Bearer tokens. It is not a user Bearer token, nor a temporary value generated automatically by Bridge at runtime
entity: open-platform
doc_type: runbook
lang: en
status: published
slug: ops-toolkit/03-data-operations-and-migration/accounts-bridge-credential-pepper-tldr.zh-CN
tags:
  - open-platform
  - operations
  - runbook
---
# Accounts Bridge Credential Pepper: TL;DR

## Summary

`BRIDGE_CREDENTIAL_TOKEN_PEPPER` is the long-lived secret used by the Accounts server to HMAC-SHA256 hash Bridge user Bearer tokens. It is not a user Bearer token, nor a temporary value generated automatically by Bridge at runtime.

Production and UAT read it from the following Vault KV v2 paths:

```text
kv/data/prod/accounts/runtime
kv/data/uat/accounts/runtime
```

Field name:

```text
BRIDGE_CREDENTIAL_TOKEN_PEPPER
```

## Related Fields

The same `accounts/runtime` path may also contain:

```text
INTERNAL_SERVICE_TOKEN
BRIDGE_REVIEW_AUTH_TOKEN
```

Bridge introspection is configured as:

```text
BRIDGE_ACCOUNTS_INTROSPECTION_URL=https://accounts.svc.plus/api/internal/bridge/credentials/introspect
BRIDGE_ACCOUNTS_SERVICE_TOKEN=<与 Accounts INTERNAL_SERVICE_TOKEN 相同>
```

## Generation and Writing

Generate a pepper for the first time:

```bash
openssl rand -hex 32
```

Write it safely using the script so other fields at the same path are not overwritten:

```bash
scripts/websaas/bootstrap_accounts_runtime_kv.sh --write --env all
```

Verify:

```bash
scripts/websaas/bootstrap_accounts_runtime_kv.sh --check --env all
```

Specify an existing pepper:

```bash
scripts/websaas/bootstrap_accounts_runtime_kv.sh \
  --write --env all --pepper '<existing-long-lived-pepper>'
```

The script uses `vault kv patch`, so it updates only `BRIDGE_CREDENTIAL_TOKEN_PEPPER`.

## Rotation Rules

Do not rotate the pepper casually. Accounts verifies existing credentials using:

```text
HMAC-SHA256(BRIDGE_CREDENTIAL_TOKEN_PEPPER, bridge_token)
```

Changing the pepper invalidates all historical Bridge tokens and forces re-issuance of user credentials.

## Incident Summary

Symptom: Clicking "Connect" in the XWorkmate app did nothing; Bridge status showed `Endpoint: Unavailable` / `Status: not configured`.

Root cause:

1. Bridge's Accounts introspection URL was configured as the Accounts root URL instead of `/api/internal/bridge/credentials/introspect`.
2. The Accounts runtime environment lacked `BRIDGE_CREDENTIAL_TOKEN_PEPPER`, causing introspection to return `503 bridge_credential_unavailable`.

As a temporary workaround, the SecOPS node used static Bearer verification on Bridge; the permanent fix is populating the Accounts pepper and Secret injection, then restoring Accounts introspection.

## Verification Commands

```bash
TOKEN='<bridge-user-bearer-token>'

curl -sS \
  -H "Authorization: Bearer ${TOKEN}" \
  http://10.79.0.7:8787/api/ping

curl -sS \
  -H "Authorization: Bearer ${TOKEN}" \
  -H 'Content-Type: application/json' \
  --data '{"jsonrpc":"2.0","id":1,"method":"acp.capabilities","params":{}}' \
  http://10.79.0.7:8787/acp/rpc
```

Expected: both requests return HTTP 200.
