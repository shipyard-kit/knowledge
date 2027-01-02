---
title: UAT Accounts schema 修复 — 2026-10-04
description: 本次修复针对观测到的 Serverless UAT schema 滞后，不等同于已完成的旧版本业务验收。不涉及 PROD 数据同步、DNS 变更或应用重建。
entity: open-platform
doc_type: runbook
lang: zh
status: published
tags:
  - open-platform
  - operations
  - runbook
---

# UAT Accounts schema 修复 — 2026-10-04

## 范围与固定产物

本次修复针对观测到的 Serverless UAT schema 滞后，不等同于已完成的旧版本业务验收。不涉及 PROD 数据同步、DNS 变更、应用重建/重部署、会话复制、密码重置或计费提供商调用。

- 来源标签：`daily-build-2026.10.04-r3`
- Accounts 源码：`c2c343fe2c91bb31e7f7f9b4fa60512a66e2b4c9`
- 预期服务摘要：`sha256:4d69adfd3c71eced9ddf711bebed6a65e7ca1dca21bd572901c11cf3d02f0274`
- 已评审迁移：`2026092801_local_finance_ledger.up.sql`
- SQL SHA-256：`d066e223641b4eccbb65a00dce70f717b6dce02491d1d54edc1099baf2071433`
- 已评审迁移转换：`2026092703:false` → `2026092801:false`

目标迁移会创建五张仅限服务端使用的空财务表及其保护触发器。它不会转换现有订阅或支付历史。包装脚本此前拒绝了其中的 `DROP TRIGGER IF EXISTS` 语句。现在该例外要求**同时**匹配此版本号与精确的已评审整文件哈希；其他破坏性载荷仍会被拒绝。

## 执行与证据契约

在修复 PR ref 上使用以下输入运行 Serverless Orchestrator：

```json
{
  "operation": "repair-schema",
  "vault_env_path": "uat",
  "target_domains": "web-saas",
  "cloud_provider": "gcp-cloud",
  "tag_ref": "daily-build-2026.10.04-r3",
  "apply_accounts_schema_migration": "true",
  "accounts_schema_expected_version": "2026092703",
  "accounts_schema_target_version": "2026092801",
  "accounts_schema_sha256": "d066e223641b4eccbb65a00dce70f717b6dce02491d1d54edc1099baf2071433",
  "deploy_cloud_run": "false",
  "deploy_cloudflare": "false",
  "skip_stripe_catalog": "true",
  "dns_mode": "none"
}
```

1. 验证 Supabase 并创建持久加密检查点。所需字段：
   `kv/uat/serverless/supabase:DATABASE_SESSION_POOLER_URL`、
   `kv/CICD/uat/iac_state:TF_STATE_{BUCKET,ACCESS_KEY,SECRET_KEY,REGION,ENDPOINT}`、
   `kv/uat/serverless/database-backup:BACKUP_ENCRYPTION_PASS`。
   仅将清单（manifest）作为 GitHub 产物上传；不上传 SQL。
2. 从 GitOps 解析 UAT 项目/区域，并使用 `kv/uat/serverless/gcp` WIF 身份读取提供服务的 Cloud Run 服务/修订版本。要求预期摘要稳定承载 100% 流量，并在内存中将其数据库连接与 UAT Vault 目标对比。要求 `/readyz` 与 `/api/ping` 返回 HTTP 200。
3. 将所有现有 public 表行（迁移/检查点元数据除外）采集为带密钥的私有 HMAC。权限为 0600 的私有 runner 文件仅保存密钥/计数/指纹，绝不保存源行数据；也不会作为产物发布。
4. 运行两次固定版本的 Accounts 官方 `migratectl migrate`。要求两次运行后均恰好只有一行干净的目标追踪记录、满足前置条件，且私有 users/subscriptions 哨兵未变更。对已应用的干净目标可安全重试；dirty、缺失、多行或非预期版本会 fail closed。
5. 重新检查每张既有表的私有指纹/计数、相同的服务修订版本/摘要以及健康状态。要求 RLS、十一个保护触发器以及已校验的财务表 PK/unique/FK 约束均生效。新建的财务表必须为空。仅发布 `uat-schema-repair-report.json` 汇总数据。

## 验收边界

schema 修复成功**不等同于** `upgrade_acceptance`，且始终记录 `eligible_for_prod=false`。管理员与普通用户的原密码登录及有效权限仍属于由用户负责的人工验证。本次修复前订阅样本为空；不能通过在修复后创建订阅来将其作为留存证据。完整的业务验收仍需要经授权的旧应用基线与非空的升级前样本。

## 验证状态

本地门禁/契约测试以及九项修复证据单元测试均已通过。固定版本的官方迁移已在包含实际 Users/Identities/Subscriptions 表定义及临时非空订阅测试夹具的 PostgreSQL 17 上连续成功运行两次。RLS、十一个触发器、已校验的财务 PK/unique/FK 保护以及原始测试夹具行未变更均通过；篡改/缺失约束会被正确拒绝。这些测试夹具不等同于真实 UAT 验收。

- 修复 PR：https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1243
- 成功的代码 CI（commit `98dcd58fe34306c3d34abb1380b9754b959eff2c`）：
  https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37185105008
- 2026-10-04 15:14 Asia/Shanghai 的真实 UAT 修复尝试：
  https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37185179428
- 运行时结果：在访问数据库凭据/检查点/迁移前被**阻塞（BLOCKED）**。
  Vault 返回 HTTP 400：`claim "ref" does not match any associated bound claim values`。
  当时尝试的 ref 为 `refs/heads/codex/uat-schema-2026092801`。

现有 UAT 角色声明仅允许 main 及选定的 release/bugfix/daily ref。未执行任何 Vault 策略或角色变更、替代 ref 认证绕过或个人 token 迁移。本次运行未修复真实的 UAT schema 版本。PR 必须先遵循已批准的合并/发布路径后再重试；仍需 main 合并授权。发布元数据现已同时包含检查点与 schema 迁移任务的结果，避免该失败在全部跳过的应用泳道背后被隐藏。
