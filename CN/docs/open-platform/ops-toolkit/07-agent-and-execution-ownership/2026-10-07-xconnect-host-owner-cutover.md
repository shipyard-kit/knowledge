---
title: XConnect 主机归属切换门禁（2026-10-07）
description: 本批次经评审的 Playbooks 归属方修订版本为 9d585e147348800b1603c4f7b0d8a6bcf0546007。在发布 Toolkit 调用方 commit 之前，必须先发布该精确 commit。
entity: xconnect
doc_type: reference
lang: zh
status: published
tags:
  - xconnect
  - open-platform
---

# XConnect 主机归属切换门禁（2026-10-07）

本批次经评审的 Playbooks 归属方修订版本为 `9d585e147348800b1603c4f7b0d8a6bcf0546007`。在发布 Toolkit 调用方 commit 之前，必须先发布该精确 commit。不得使用改写过或不可用的归属方 SHA 发布调用方。

## 受信任的 SSH 输入

`xconnect-runtime-control.yml` 从同一 UAT 部署记录读取 SSH 身份与主机信任信息：

- `kv/data/CICD/uat` 字段 `SSH_PRIVATE_DEPLOY_KEY_B64`
- `kv/data/CICD/uat` 字段 `SSH_KNOWN_HOSTS_B64`

`SSH_KNOWN_HOSTS_B64` 必须解码为非空的 OpenSSH `known_hosts` 文件，且必须包含所选的精确目标。Playbooks 归属方使用 `ssh-keygen -F` 校验目标并启用 `StrictHostKeyChecking=yes`。不存在 keyscan 或首次使用即信任（TOFU）回退。

仓库配置仅证明预期的字段名与读取路径，不能证明 `SSH_KNOWN_HOSTS_B64` 当前已填充或其主机密钥与 UAT 匹配。请在调度运行时控制调用方前，先注入并独立校验该字段。

外部持久 Gateway 对账改为使用其目标专属记录：`kv/data/prod/ulighthost-xconnect/tw-xconnect.svc.plus`。`host`、`user`、`ssh_private_key_b64` 与 `known_hosts_b64` 字段必须来自同一条记录。仓库配置不能证明新的 `known_hosts_b64` 字段当前已填充或与目标匹配。

## Vault 声明推广

角色源码将 UAT 角色绑定至 `main`、`uat` 环境，且精确限定为以下工作流：

- `.github/workflows/xconnect-zero-cloud.yaml`
- `.github/workflows/xconnect-runtime-control.yml`

该 JSON 变更属于配置即代码。授权操作员必须先应用角色更新，运行时工作流才能完成认证。仓库测试不能证明线上 Vault 角色已更新。

## 仍需完成的验收

仅当某次 UAT 运行记录了精确归属方 SHA、Toolkit SHA、GitHub run 与 attempt、所选目标、已校验的 SSH 主机密钥指纹以及操作专属回执后，切换才算完成。XHTTP 验收还要求实际生效的 Gateway 或 One 运行时与经评审的地址、TLS SNI、路径、模式与 Host 契约一致。私有数据面验收要求运行作用域的标记探针通过 `always()` 清理移除，且同一运行的证据回执验证私有 HTTP 与 WireGuard 证据。

在取得这些回执前，被调用的 `.github/scripts/xconnect-lab/` 与 `.github/scripts/xconnect-existing-one-uat/` 遗留路径保持冻结。它们的源码存在、契约测试通过与归属 action 可用均不构成删除授权。
