---
title: Vault OIDC Policy Configuration and 403 Forbidden Troubleshooting Guide
description: This guide resolves 403 (Forbidden) permission errors encountered when authenticating to Vault via GitHub Actions OIDC in site migration and disaster recovery pipelines.
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
---

# Vault OIDC Policy Configuration and 403 Forbidden Troubleshooting Guide

This guide resolves `403 (Forbidden)` permission errors encountered when authenticating to Vault via GitHub Actions OIDC in site migration and disaster recovery pipelines.

---

## 1. Symptoms and Error Message

During specific pipeline steps (such as `Load Vault secrets for DNS` in the final `switch_dns` stage, or during `deploy_agent_proxy`), fetching Vault secrets with `vault-action` fails with:

```
Error: Response code 403 (Forbidden)
```

Example pipeline `with` configuration at the time of failure:
```yaml
with:
  url: https://vault.svc.plus
  method: jwt
  role: github-actions-platform-ops-toolkit
  jwtGithubAudience: vault
  ignoreNotFound: true
  secrets: |
    kv/data/CICD CLOUDFLARE_DNS_API_TOKEN | CLOUDFLARE_DNS_API_TOKEN ;
    kv/data/uat/agent-proxy xray_uuid | XRAY_UUID
```

---

## 2. Root Cause Analysis

The core cause is that the **Vault policy bound to the role does not grant read permissions for the specific secret paths**.

Specifically:
1. The pipeline exchanges its OIDC token for a short-lived Vault token bound to the `github-actions-platform-ops-toolkit` policy.
2. The initial policy allowed only static shared paths (such as `kv/data/CICD` and `kv/data/WEB_SAAS`).
3. After the pipeline was refactored to introduce parameterized, per-environment configuration (e.g., `uat`, `prod`), it began reading and writing environment-specific paths dynamically, such as:
   - Database credentials: `kv/data/uat/databases`
   - Tunnel proxy credentials: `kv/data/uat/agent-proxy`
4. Because the old Vault policy did not authorize these dynamic paths (e.g., `kv/data/+/databases` or `kv/data/+/agent-proxy`), Vault rejected requests to those paths with `403 Forbidden`.

---

## 3. Solution

To permanently resolve this issue, a Vault administrator must update the `github-actions-platform-ops-toolkit` policy to add wildcard permissions for dynamic environment paths.

### 3.1 Complete Standard Vault Policy Configuration

Update the `github-actions-platform-ops-toolkit` policy to the following complete definition:

```hcl
# ==========================================
# 1. 共享/全局 CICD 密钥读取权限
# ==========================================
path "kv/data/CICD" {
  capabilities = ["read"]
}
path "kv/metadata/CICD" {
  capabilities = ["read", "list"]
}

# ==========================================
# 2. Web SaaS 域专属密钥读取权限
# ==========================================
path "kv/data/WEB_SAAS" {
  capabilities = ["read"]
}
path "kv/metadata/WEB_SAAS" {
  capabilities = ["read", "list"]
}

# ==========================================
# 3. 动态环境数据库凭证权限 (uat/prod 等环境)
# ==========================================
# 允许自动建库流水线创建、更新和读取数据库凭证
path "kv/data/+/databases" {
  capabilities = ["read", "create", "update", "patch"]
}
path "kv/metadata/+/databases" {
  capabilities = ["read", "list"]
}

# ==========================================
# 4. 动态环境 Agent Proxy 隧道 UUID 读写权限
# ==========================================
# 允许 Xray 代理服务写入与读取自动生成的 UUID
path "kv/data/+/agent-proxy" {
  capabilities = ["read", "create", "update", "patch"]
}
path "kv/metadata/+/agent-proxy" {
  capabilities = ["read", "list"]
}
```

### 3.2 Commands to Write and Apply the Policy

As a Vault administrator, run the following commands from a terminal with secure access to `https://vault.svc.plus`:

```bash
export VAULT_ADDR=https://vault.svc.plus
export VAULT_TOKEN="你的管理员Token"

# 覆盖并更新策略
vault policy write github-actions-platform-ops-toolkit - <<'EOF'
# 共享/全局 CICD 密钥读取权限
path "kv/data/CICD" {
  capabilities = ["read"]
}
path "kv/metadata/CICD" {
  capabilities = ["read", "list"]
}

# Web SaaS 域专属密钥读取权限
path "kv/data/WEB_SAAS" {
  capabilities = ["read"]
}
path "kv/metadata/WEB_SAAS" {
  capabilities = ["read", "list"]
}

# 动态环境数据库凭证权限
path "kv/data/+/databases" {
  capabilities = ["read", "create", "update", "patch"]
}
path "kv/metadata/+/databases" {
  capabilities = ["read", "list"]
}

# 动态环境 Agent Proxy 隧道 UUID 读写权限
path "kv/data/+/agent-proxy" {
  capabilities = ["read", "create", "update", "patch"]
}
path "kv/metadata/+/agent-proxy" {
  capabilities = ["read", "list"]
}
EOF
```

---

## 4. Verification Checklist

* [ ] Run `vault policy read github-actions-platform-ops-toolkit` and confirm the output includes wildcard rules such as `kv/data/+/agent-proxy`.
* [ ] Re-trigger the pipeline and verify `Load Vault secrets for DNS` in the `switch_dns` stage completes without throwing `403`.
* [ ] Confirm the JWT role referenced in the workflow is `github-actions-platform-ops-toolkit` (matching the policy name).
