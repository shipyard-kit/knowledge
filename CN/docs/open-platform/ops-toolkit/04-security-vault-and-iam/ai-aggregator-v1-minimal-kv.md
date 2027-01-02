---
title: AI Aggregator v1 最小 Vault KV 契约
description: 本契约独立适用于 https://vault.svc.plus 上 Vault 服务下的 uat 与 prod 环境。
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - ai-gateway
  - vault
  - security
---

# AI Aggregator v1 最小 Vault KV 契约

本契约独立适用于 `https://vault.svc.plus` 上 Vault 服务下的 `uat` 与 `prod` 环境。

## 已批准路径

```text
kv/<env>/ai-aggregator/database/new-api
kv/<env>/ai-aggregator/database/litellm
kv/<env>/ai-aggregator/gateway/caddy
kv/<env>/ai-aggregator/gateway/apisix
kv/<env>/ai-aggregator/gateway/new-api
kv/<env>/ai-aggregator/gateway/litellm
kv/<env>/ai-aggregator/litellm/providers/openai
kv/<env>/ai-aggregator/litellm/providers/anthropic
kv/<env>/ai-aggregator/litellm/providers/xai
```

KV v2 API 使用 `kv/data/<env>/ai-aggregator/...`。运行时配置引用使用不带 `data/` 的逻辑路径。

| 逻辑路径 | 必需字段 | 消费者 |
|---|---|---|
| `database/new-api` | `dsn` | New API |
| `database/litellm` | `dsn` | LiteLLM |
| `gateway/caddy` | `admin_basic_auth_hash` | Caddy |
| `gateway/new-api` | `session_secret`, `crypto_secret`, `jwt_private_key`, `jwt_issuer`, `jwt_audience` | New API |
| `gateway/litellm` | `master_key`, `proxy_secret` | LiteLLM |
| `litellm/providers/<provider>` | `endpoint`, `api_key` | LiteLLM |

v1 仅包含 `openai`、`anthropic` 与 `xai` 提供商记录。

## 明确禁止的路径

新自动化流程不得创建或读取：

```text
kv/<env>/ai-aggregator/accounts/*
kv/<env>/ai-aggregator/instances/*
kv/<env>/ai-aggregator/clients/*
```

CPA OAuth 凭据包保留在对应节点的本地加密认证目录中。客户端 token 哈希、账号/实例元数据、JWT `jti` 状态与吊销状态归属于 PostgreSQL。CI 不会删除既有的已废弃记录；删除需要单独审批的迁移。

## 策略边界

- UAT 与 Prod 身份相互独立，仅可读取各自环境。
- 网关身份仅读取其服务所需的已批准数据库、网关与提供商路径。
- CPA 身份不需要访问 Vault 来获取 OAuth 或渠道凭据。
- CI 仅可通过经显式审批的操作员动作初始化空记录；常规部署角色无删除权限。
- 密钥值不得出现在 Git、Terraform state、Ansible facts、systemd unit、日志或 CI 产物中。
