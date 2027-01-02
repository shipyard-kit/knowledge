---
title: Vault 中的 UCloud 云厂商凭据
description: 规范的 UCloud 云厂商凭据记录是作用域限定于单个环境与单个 UCloud 项目的 Vault KV v2 密钥。
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - vault
  - security
---

# Vault 中的 UCloud 云厂商凭据

规范的 UCloud 云厂商凭据记录是作用域限定于单个环境与单个 UCloud 项目的 Vault KV v2 密钥：

```text
CLI: vault kv get kv/CICD/<env>/ucloud/<project_id>
API: kv/data/CICD/<env>/ucloud/<project_id>
```

支持的环境名称为 `sit`、`uat` 与 `prod`。记录字段如下：

| 字段 | 用途 |
| --- | --- |
| `UCLOUD_PUBLIC_KEY` | UCloud API 公钥 |
| `UCLOUD_PRIVATE_KEY` | UCloud API 私钥 |
| `UCLOUD_PROJECT_ID` | UCloud 项目标识符；必须与路径匹配 |
| `UCLOUD_REGION` | 云厂商请求的默认 UCloud 区域 |

## 初始化或校验记录

使用对目标路径具备写入权限的 Vault token，或已认证的 Vault CLI 会话。需要安装 `curl` 与 `jq`。脚本会将密钥载荷直接流式写入 Vault，不产生明文临时文件。它不会运行 Terraform 或变更 UCloud 资源。

```bash
export VAULT_ADDR="https://vault.svc.plus"
export UCLOUD_ENVIRONMENT="uat"
export UCLOUD_PROJECT_ID="your-project-id"
export UCLOUD_REGION="cn-bj2"
read -r -s -p "UCloud public key: " UCLOUD_PUBLIC_KEY; echo
read -r -s -p "UCloud private key: " UCLOUD_PRIVATE_KEY; echo
export UCLOUD_PUBLIC_KEY UCLOUD_PRIVATE_KEY

scripts/cloud/bootstrap/ucloud/bootstrap_ucloud_auth_kv.sh
UCLOUD_BOOTSTRAP_ACTION=check scripts/cloud/bootstrap/ucloud/bootstrap_ucloud_auth_kv.sh
```

`write` 会用上述四个字段替换 KV 记录。凭据仅在命令执行期间存入环境变量；绝不要提交它们，也不要写入 shell 历史记录、GitOps YAML、Terraform 变量文件或日志。为避免进入 shell 历史记录，请从受保护的密钥管理器读取，或在运行脚本前通过安全提示输入。

## 当前应用边界

UCloud 被分类为 `provisioner: terraform` 与 `terraform_tree: ucloud`。专用的 `ucloud-iac.yml` 工作流会读取此凭据路径与共享的 `iac_state` 路径，然后渲染并运行标准的 `ucloud/ucloud` Terraform 模块。ULightHost 仍分类为 `provisioner: existing`，也是唯一通过 `external-inventory-state.yml` 路由的云厂商。
