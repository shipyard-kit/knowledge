---
title: Akamai UAT 迁移预检
description: 入口已更新：调度 Toolkit environment-data-operations.yml，模式为 akamai_preflight，环境为 uat，并显式设置 config_json.account。
entity: open-platform
doc_type: runbook
lang: zh
status: published
tags:
  - open-platform
  - operations
  - runbook
---

# Akamai UAT 迁移预检

入口已更新：调度 Toolkit `environment-data-operations.yml`，模式为 `akamai_preflight`，环境为 `uat`，并显式设置 `config_json.account`。执行器现归属于 IaC 在固定合并 SHA 上的 `akamai-state-preflight.yml`；旧的 Toolkit 工作流已退役。下方的账号 `manbuzhe2026` 仅为示例，而非硬编码的运行时默认值。

该手动工作流会盘点六个 UAT Akamai 命名空间、历史共享状态以及匹配的 Linode 实例/防火墙。它是只读的：它仅执行 Terraform 后端初始化加 `terraform show -json`、S3 对象版本元数据读取以及 Linode API `GET` 请求。Terraform JSON 在内存中解析并投影到允许列表中的标识字段；原始输出绝不会被打印或上传。它绝不执行 Terraform plan/apply、state import/move/remove/push 或资源删除。

## 范围与 state key

对于具体的 UAT 账号 `manbuzhe2026`，它会从 `kv/data/CICD/uat/akamai-cloud/manbuzhe2026` 读取云厂商凭据，并从 `kv/data/CICD/uat/iac_state` 读取 S3 兼容后端字段。

它检查以下六个当前 state key：

```text
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/web-saas/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/open-platform/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/ai-workspace/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/agent-proxy-jp/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/agent-proxy-us/terraform.tfstate
terraform/uat/svc.plus/akamai-cloud/manbuzhe2026/agent-proxy-sg/terraform.tfstate
```

遗留候选 key 推导自提交 `77d3a51f5b39f420ebee4fe07a22b442ddd3b206` 上的历史 UAT 路由器：其 UAT Akamai `target_domains=all` 路径设置了 `rf=selfhost`，使用
`terraform/${deployment_env}/${STATE_PROJECT}/${cloud_provider}/${account}/${rf}/terraform.tfstate`，并设置了 `STATE_PROJECT=platform-ops-toolkit`。同一提交的环境默认值将 UAT 账号设为 `manbuzhe2026`。因此得到的精确候选 key 为：

```text
terraform/uat/platform-ops-toolkit/akamai-cloud/manbuzhe2026/selfhost/terraform.tfstate
```

脚本会在脱敏 JSON 中记录来源提交/路径。它不会猜测其他历史 key，也不会写入任何候选 key。

## 运行

首先将实现 PR 合并至 `main`。UAT Vault JWT 角色绑定到了工作流路径与 `refs/heads/main`；合并后，请通过常规管理员引导流程更新该角色，使新工作流位于其 `job_workflow_ref` 白名单中：

```bash
export VAULT_ADDR='https://vault.svc.plus'
export VAULT_TOKEN='<Vault policy/role administrator token>'
export AKAMAI_ACCOUNT_UAT='manbuzhe2026'
bash scripts/cloud/bootstrap/Akamai-Cloud/bootstrap_akamai_oidc_roles.sh --apply --env uat
```

然后打开 **Actions → Akamai UAT migration preflight → Run workflow**，选择 `main` 并启动。该工作流仅支持 `workflow_dispatch`，且不含可变操作输入。它使用 GitHub OIDC 读取 UAT Akamai token 与 state KV 值，检出 `gitops/main` 和 `iac_modules/main`，并运行只读脚本。本变更不会启动任何工作流运行。

运行摘要和七天期 JSON 产物仅包含 state key、资源地址/类型/ID/标签、实例区域/规格/状态、S3 版本元数据、映射计数与建议。Terraform state 正文与凭据绝不会被打印或上传。

## 按命名空间结果

| 状态 | 含义 | 建议下一步 |
| --- | --- | --- |
| `existing-in-legacy-state` | Linode 实例 ID 和标签与旧共享状态匹配 | 评审一对一状态纳管/迁移计划；不要创建重复实例 |
| `existing-in-namespace-state` | 资源已存在于其规范命名空间状态中 | 评审 plan 以排查漂移；不要导入或重建 |
| `existing-unmanaged` | Linode 中存在匹配实例，但不在旧状态中 | 核实归属后，规划受控导入 |
| `absent` | 未发现匹配实例、防火墙或旧状态资源 | 评审单命名空间创建计划 |
| `ambiguous` | 标签/ID 重复、部分资源存在或状态与 API 不一致 | 停止并人工对账 |

任意重复的预期标签、映射到多个命名空间的资源、任何 Akamai 清单/状态中出现旧 `observability.svc.plus` 源站，或清理集合中包含 `open-platform`，都会导致运行失败。`open-platform` 始终报告为持久资源且不符合清理条件。

## 遗留状态退役预览

`retirement_plan` 包含精确的遗留 key、当前与历史 S3 对象版本元数据、是否启用版本控制、建议归档 key，以及逐地址映射到六个目标状态的映射表。它报告一对一、未映射、重复以及错误命名空间的映射数量。建议归档 key 为：

```text
terraform/archive/uat/platform-ops-toolkit/akamai-cloud/manbuzhe2026/selfhost/terraform.tfstate
```

该工作流仅读取 S3 版本列表与归档对象头信息，不会复制或删除状态对象。仅当存储桶已启用版本控制、当前对象具有非空 VersionId，且存在更早的对象版本或建议归档对象已存在并具有匹配的大小与 ETag 时，备份前置条件才视为满足。输出会分别报告这些事实；它绝不会创建归档副本。

遗留状态退役属于后续需单独评审的阶段。在所有六个命名空间 plan 均显示 `0 to add, 0 to change, 0 to destroy`、迁移验收已记录、原始 `ssh ubuntu@observability.svc.plus` 主机在验收期间保持不变，且状态备份/版本前置条件满足之前，退役操作将被阻塞。本 PR 与工作流绝不运行 `terraform state rm` 或退役遗留对象。

### 未来可审计的退役工作流接口

未来的退役工作流应为独立的 `workflow_dispatch` 工作流，具有固定的遗留 key/账号、必需的预期当前 S3 VersionId、已验证的归档 key/version/ETag、六个已评审 plan 运行引用、迁移验收记录，以及原始 observability 主机未被修改的证据。其第一个 job 应为只读并重新生成精确的一对一地址映射。第二个 job 应要求受保护的 `uat-state-retirement` GitHub Environment 审批，重新校验源对象 VersionId 与所有六个门禁，并仅从已评审映射产物中推导地址。它必须拒绝 `open-platform`、未映射资源、重复标识、已变更的对象版本以及用户传入的状态地址。任何未来的状态移除/归档操作都需要其独立评审的实现；本 PR 不实现该工作流，也不授予删除路径。
