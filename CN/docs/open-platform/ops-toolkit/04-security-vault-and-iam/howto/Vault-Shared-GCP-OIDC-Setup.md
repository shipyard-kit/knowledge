---
title: 共享 Vault GCP OIDC 前置条件
description: 本指南准备 GCP 项目 open-platform-prod 中共享 Vault 部署所需的 Vault 授权与 KV 契约。
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - vault
  - security
---

# 共享 Vault GCP OIDC 前置条件

本指南准备 GCP 项目 `open-platform-prod` 中共享 Vault 部署所需的 Vault 授权与 KV 契约。GitHub Actions 使用受保护的 GitHub Environment `prod`，而 Vault 路径与 Terraform 状态使用逻辑 `shared` 作用域。GitHub 中绝不应存放 Vault root token、解封分片、服务账号 JSON 密钥或永久 GCP 凭据。

## 1. 仅安装共享 Vault 的角色与策略

经授权的 Vault 管理员在已检出的 `platform-ops-toolkit` `main` 分支上运行以下脚本。默认为只读检查；`--apply` 仅写入两个共享 GCP 角色及三个按阶段限定作用域的 Vault 节点角色与策略（不会改动仓库中的所有角色）：

```bash
export VAULT_ADDR=https://vault.svc.plus
vault login

bash scripts/vault/bootstrap_shared_gcp_roles.sh --check
bash scripts/vault/bootstrap_shared_gcp_roles.sh --apply
bash scripts/vault/bootstrap_shared_gcp_roles.sh --check
```

这些声明按角色名分开存放：

- `scripts/vault/roles/github-actions-platform-ops-toolkit-shared-gcp-bootstrap-open-platform-prod.json`
- `scripts/vault/policies/github-actions-platform-ops-toolkit-shared-gcp-bootstrap-open-platform-prod.hcl`
- `scripts/vault/roles/github-actions-platform-ops-toolkit-shared-gcp-oidc-open-platform-prod.json`
- `scripts/vault/policies/github-actions-platform-ops-toolkit-shared-gcp-oidc-open-platform-prod.hcl`
- `scripts/vault/roles/github-actions-platform-ops-toolkit-shared-vault-node-oidc-open-platform-prod.json`
- `scripts/vault/policies/github-actions-platform-ops-toolkit-shared-vault-node-oidc-open-platform-prod.hcl`
- `scripts/vault/roles/github-actions-platform-ops-toolkit-shared-vault-monitoring.json`
- `scripts/vault/policies/github-actions-platform-ops-toolkit-shared-vault-monitoring.hcl`
- `scripts/vault/roles/github-actions-platform-ops-toolkit-shared-vault-xconnect.json`
- `scripts/vault/policies/github-actions-platform-ops-toolkit-shared-vault-xconnect.hcl`

节点、监控与 XConnect JWT 角色绑定至 `.github/workflows/vault-server.yml@refs/heads/main`。修改工作流文件名后，管理员必须重新运行 `--apply`；现在 `--check` 会拒绝仍绑定到旧文件名的角色。

bootstrap 角色被限制在该仓库、`prod` GitHub Environment、引导工作流与 `main` 分支。它仅可读取共享 bootstrap/state 记录并写入共享运行时 OIDC 记录。运行时角色仅可读取共享运行时 OIDC 记录与共享 state 记录。节点角色仅读取共享运行时 GCP 身份元数据，监控角色仅读取 `CICD/observability`，XConnect 角色仅读取 `CICD/shared/xconnect` 与 `svc.plus` TLS 记录。这些角色绑定至 `main` 上的 Vault 共享 GCP 工作流，必须在对应安装阶段运行前完成预置。

## 2. 准备共享 Terraform 状态 KV 记录

从经批准的共享状态存储管理员/密钥管理器处获取后端端点、存储桶、区域、access key 与 secret key。不要将其复制到 Git、工作流输入或聊天中。从安全来源将其导出到当前 shell，然后写入并校验专用路径：

```bash
export VAULT_ADDR=https://vault.svc.plus
vault login

SHARED_IAC_STATE_ACTION=write bash scripts/cloud/bootstrap/gcp/bootstrap_shared_iac_state_kv.sh
bash scripts/cloud/bootstrap/gcp/bootstrap_shared_iac_state_kv.sh
```

这会写入 KV v2 路径 `kv/CICD/shared/iac_state`，包含且仅包含以下非空字段：

```text
TF_STATE_ENDPOINT
TF_STATE_BUCKET
TF_STATE_REGION
TF_STATE_ACCESS_KEY
TF_STATE_SECRET_KEY
```

脚本会校验记录完整性而不打印任何值。若任一字段缺失则拒绝写入；它不会编造状态存储信息，也不会从其他环境复制凭据。

## 3. 准备一次性 GCP 引导 token

使用经项目管理员授权、可在 `open-platform-prod` 中管理 Workload Identity Federation、服务账号与项目 IAM 的 GCP 身份。引导流程不会自我提权：若该身份缺少所需权限，必须由现有项目管理员在带外授予。不要仅为运行该工作流就授予 Owner 权限。

使用具备授权的 Vault 写入会话，将短期 ADC 访问 token 写入精确的 shared/account 路径。未设置 `GCP_ACCESS_TOKEN` 时脚本会从本地 ADC 获取 token，且绝不打印其值：

```bash
export VAULT_ADDR=https://vault.svc.plus
vault login

GCP_ENVIRONMENT=shared \
GCP_ACCOUNT_ID=open-platform-prod \
GCP_PROJECT_ID=open-platform-prod \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh

GCP_BOOTSTRAP_ACTION=check \
GCP_ENVIRONMENT=shared \
GCP_ACCOUNT_ID=open-platform-prod \
GCP_PROJECT_ID=open-platform-prod \
bash scripts/cloud/bootstrap/gcp/bootstrap_gcp_auth_kv.sh
```

这会使用 `GCP_ACCESS_TOKEN` 与 `GCP_PROJECT_ID` 初始化 `kv/CICD/shared/gcp-bootstrap/open-platform-prod`。共享辅助脚本会拒绝不同的项目/账号映射，并禁用 `--auth-json` 长期密钥选项。KV v2 不会在 OAuth token TTL 到期时自动使值过期。因此请在运行 bootstrap `apply` 前不久再写入 token。`apply` 完成后，工作流会等待短期 token 过期、删除旧 KV 版本，并仅保留 `GCP_PROJECT_ID`。若自动清理失败，请在授权本地管理员会话中使用辅助脚本的 `GCP_BOOTSTRAP_ACTION=revoke` 模式；在 token 模式下，这会销毁 Vault 中的副本，而不会吊销操作员的 ADC 授权。

## 4. 运行 GitHub Actions 引导

对于新的 `open-platform-shared-510113` 项目（逻辑 Vault 账号 `open-platform-shared`），GitOps Vault 声明掌管 Vault、Observability 与 IAM 虚拟机公网 IP 的白名单。在执行常规共享 GCP IaC `apply` 之前，此策略需要由**组织策略管理员执行一次**；GitHub WIF 部署服务账号不具备组织级策略写入角色。使用管理员 ADC 登录后执行：

```bash
gcloud auth application-default login
bash scripts/cloud/bootstrap/gcp/seed_shared_external_ip_policy.sh \
  --manifest ../gitops/resources/svc.plus/shared/gcp/open-platform-shared-vault.yaml \
  --render
bash scripts/cloud/bootstrap/gcp/seed_shared_external_ip_policy.sh \
  --manifest ../gitops/resources/svc.plus/shared/gcp/open-platform-shared-vault.yaml \
  --apply
```

脚本会拒绝覆盖不同的既有策略。共享 Vault Terraform 状态会在创建任何虚拟机之前导入并检查预置策略；其他共享状态不拥有该策略。变更白名单需要相同的特权评审与对账流程，随后再执行常规 `apply`。

在 **Actions → GCP OIDC Bootstrap** 中使用以下参数调度：

```text
environment = shared
action      = plan
```

检查 plan。若短期 token 已过期，按上一步刷新后再调度：

```text
environment = shared
action      = apply
```

该 job 在受保护的 GitHub Environment `prod`（需要审批）中运行，创建 GCP WIF pool/provider 与部署服务账号，验证身份，并将运行时身份元数据写入 `kv/shared/platform/oidc/open-platform-prod`。

## 5. 运行 Vault 基础设施 plan/apply

引导 apply 成功后，调度 **Vault server**（`.github/workflows/vault-server.yml`）。其默认 GitOps 服务声明为 `resources/svc.plus/shared/vault/server.yaml`；GCP 适配器读取 `resources/xworktech.com/shared/gcp/vault-shared.yaml`。其 `declaration` job 会检查环境、Vault JWT 角色与 KV 路径、项目、网络以及所声明的 XConnect 拓扑；其 `node-stage` job 每次针对单个 `service_manifest` 运行且仅运行一个 `service_stage`。对于其他环境，请在调度前提供经评审的服务与云厂商清单路径，并预置对应的限定作用域 Vault 角色。`node-stage` action 本身消费云厂商中立的 `NodeDeployment` 契约：

```text
cloud_provider = gcp-cloud
deploy_action  = plan
```

确认 plan 包含共享 VPC/子网、三台带静态公网 IPv4 地址的 `e2-custom-2-2048` Vault 虚拟机、无 Cloud NAT、Gateway 上的 TCP 443，以及仅来自 `35.79.83.48/32` 的 TCP 22。任何公网规则都不应暴露 Vault API 端口 8200。若 plan 无误，使用 `deploy_action = apply` 再次调度并完成受保护的 `prod` Environment 审批。

### 节点阶段：每次 dispatch 执行一个阶段

`vault-server.yml` 是 GCP 入口。它先运行 IaC（当 `deploy_action` 为 `plan` 或 `apply` 时），然后针对单个 `service_stage` 运行云厂商中立的 `node-stage` job。使用 `deploy_action=none` 可在不重新执行 Terraform apply 的前提下针对现有虚拟机运行节点阶段；`plan` 不能与节点阶段组合使用。

每个节点阶段都通过 GCP 适配器（`.github/actions/node-access-gcp`）以相同方式打开访问：Vault JWT → Google WIF、65 分钟有效期 OS Login 密钥、实时校验私有 Raft 防火墙规则仅允许来自所声明子网的 8200/8201 流量，以及（在 `bootstrap-public` 模式下）为 TCP/22 创建临时 `vault-shared-ci-ssh-<run>-<attempt>` 规则。实时 SSH 主机密钥必须与 GitOps 指纹匹配。规则与密钥在 job 结束时会被移除，并由独立清理 job 再次确认移除。即使工作流被取消，也请检查是否残留任何 `vault-shared-ci-ssh-*` 规则。

在变更任何内容前，每个阶段都会通过 SSH 探测每台节点（sudo、swap、Vault 的回环 `sys/health` 与 `sys/leader`、服务 unit），除非前置条件成立否则拒绝继续。该探测不需要 Vault token。

#### 全新环境（无现有 Vault）

IaC → 预检 → leader → 手动初始化/解封 → 每次 dispatch 加入一个 peer（每次完成后手动解封并执行 `raft list-peers`）→ 仲裁 → 监控与 XConnect → 服务验证。

| 顺序 | `service_stage` | 前置条件（实时检查） | 执行动作 | 随后需人工操作 |
| --- | --- | --- | --- | --- |
| 1 | `node-preflight` | SSH、sudo、无 swap | 无 | — |
| 2 | `fresh-leader` | 同上 + 无分裂集群 | 在节点 0 上安装 Vault | `vault operator init` + 解封节点 0 |
| 3 | `fresh-peers`（重复） | 节点 0 已解封；每个已加入 peer 已解封 | 仅在**下一个** peer 上安装 Vault | 解封该节点；`vault operator raft list-peers`；再次 dispatch 处理下一个 peer |
| 4 | `vault-raft-verify` | 所有节点已解封、单一集群 ID、单一 active、相同私有 Raft leader | 无 | 确认全部 voter |
| 5 | `node-process-metrics` | SSH | node exporter、process exporter、Vector | — |
| 6–9 | `xconnect-gateway-frontend`、`xconnect-gateway`、`xconnect-one`、`xconnect-operator-invite` | 见下文 | XConnect | 见下文 |
| 10 | `vault-service-verify` | 仲裁正常、监控就绪、Gateway 运行中、`https://vault.svc.plus` 作为本集群返回已解封状态 | 无 | — |

#### 迁移现有 vault.svc.plus 节点

目标节点 IaC/预检/监控 → 只读检查旧节点 → 将旧节点转为单节点 Raft → 加密快照 + 恢复演练 → 在旧集群与新节点之间建立 XConnect → 新节点**逐个**加入 → 手动解封 / voter / 仲裁 → leader 转移 + 集群健康 → DNS 切换（最后一项流量变更）→ 观察与回滚窗口 → 移除旧 peer 并退役节点 → 手动 rekey、轮换、吊销旧 root token。`migrate-auto`（确认词 `MIGRATE-VAULT-AUTO`）会依据实时状态挑选下一步并在每个人工门禁处停止。

| 顺序 | `service_stage` | 前置条件（实时检查） | 执行动作 | 随后需人工操作 |
| --- | --- | --- | --- | --- |
| 1 | `node-preflight`、`node-process-metrics` | SSH | 检查目标节点并在整个迁移期间保持监控 | — |
| 2 | `xconnect-gateway-frontend`、`xconnect-gateway`、`xconnect-one` | 见下文 | overlay；`xconnect-one` 还会纳管旧节点（不变更 Vault） | 记录 `spec.migration.source.overlay_address` |
| 3 | `migrate-preflight` | 旧节点已解封；磁盘；存储 | 只读报告 | — |
| 4 | `migrate-convert`（`CONVERT-VAULT-TO-RAFT`） | 旧节点已解封、已有报告、已声明 overlay 地址 | PostgreSQL → 就地转为单节点 Raft（其 Raft 地址为 overlay 地址） | 使用现有密钥解封 |
| 5 | `vault-snapshot` | `spec.backup` | 快照 → 在临时 Raft Vault 中执行恢复演练 → age 加密 → 上传 → 回读校验 → 清单 | 离线保管 age 身份私钥与解封密钥 |
| 6 | `migrate-join`（重复） | 旧节点在 Raft 上为 active；单一集群；**每个节点均可通过 overlay 在 8200/8201 互连**；所有已加入节点均已解封 | 先执行快照 + 演练，再仅加入**下一个**新节点 | 使用现有密钥解封；`raft list-peers`；再次 dispatch |
| 7 | `migrate-cutover`（`MOVE-VAULT-LEADER`） | 所有节点已解封、单一集群、单一 leader | 快照 + 演练，随后使旧节点 step down 直至新节点成为 leader；确认旧节点为 standby **且**仲裁健康 | 切换 `vault.svc.plus` DNS；记录 `spec.migration.observation.dns_switched_at` |
| 8 | 观察窗口 | — | 无：旧节点保持为 voter 并向 leader 转发 | 回滚 = 将 DNS 指回旧节点 |
| 9 | `migrate-remove`（`REMOVE-LEGACY-VAULT-PEER`） | 旧节点为 standby、DNS 不再指向它、已过 `dns_switched_at + hours`（默认 24） | 快照 + 演练，移除旧 Raft peer，停止并禁用旧 Vault | — |
| 10 | `vault-service-verify` | 同全新路径 | 无 | rekey、轮换并吊销旧 root token（M7） |

Vault 服务声明中的 `spec.migration.observation`：

```yaml
spec:
  migration:
    observation:
      dns_switched_at: 2026-10-01T08:00:00Z   # when vault.svc.plus moved (UTC offset required)
      hours: 24                             # 1–720, default 24
```

#### XConnect 阶段

| `service_stage` | 前置条件（实时检查） | 执行动作 | 随后需人工操作 |
| --- | --- | --- | --- |
| `xconnect-gateway-frontend` | SSH | 在节点 0 上部署 Caddy：`vault-xconnect.svc.plus` 的 TLS 443，仅转发 `/xconnect` | 将 `vault-xconnect.svc.plus` 指向节点 0 |
| `xconnect-gateway` | SSH（不要求 Raft：旧节点通过该 overlay 加入） | 安装已验证运行时、`init`、签发绑定 Gateway 密钥的一次性邀请、完成纳管、启动 Xray + 同步；确认 `gateway-running` | 在 Zero 门户检查 Gateway |
| `xconnect-one` | Gateway 已纳管 | 将 vault-prod-1/2 以及在声明 `spec.migration` 时将现有 vault.svc.plus 节点（M4）作为 One 纳管；每个未加入节点一张邀请 | 在 GitOps 中记录 overlay IP（`fixed_nodes[].xconnect.overlay_ip`、`spec.migration.source.overlay_address`） |
| `xconnect-operator-invite` | Gateway 已纳管 | 为 GitOps 中声明的操作员设备签发一次性邀请，并写入 `kv/data/CICD/shared/xconnect-operator-invite`（CI 可创建/更新，绝不可读取）；不变更主机 | 30 分钟内在 Mac 上执行：`vault kv get -field=join_uri kv/CICD/shared/xconnect-operator-invite`，然后执行 `xconnect join` |

在 `migrate-join` 之前，Zero 访问策略必须放行各 Vault 节点与旧节点之间的 TCP 8200/8201；该阶段会从每个节点检测连通性，若丢包则拒绝继续。

`xconnect-gateway` 需要在 `kv/data/CICD/shared/xconnect` 中配置共享网络的 `ZERO_SERVICE_TOKEN`、`ZERO_OWNER_EMAIL` 与 `VLESS_ID`（而非 UAT 的值）。xconnect 角色还会读取 `svc.plus` 信任包以及用于签发私有 XConnect 发布包只读 token 的 GitHub App 密钥；拉取此策略后请重新应用角色（`bootstrap_shared_gcp_roles.sh --apply`）。在已纳管的 Gateway 上重跑该阶段不会再签发邀请。

初始化与解封始终在受保护的操作员终端中完成（参见 `playbooks` 中的 `docs/vault/operator-runbook.md`）。GitHub Actions 绝不会接收 root token、解封分片或操作员凭据，因此 `vault operator raft list-peers` 确认也保留为人工步骤。

XConnect Zero 网络/策略创建、Gateway 与 One 纳管、DNS 切换以及零信任 SSH 适配器仍是独立的检查点。在全部三个 overlay 地址与内部 DNS 名称验证完成前，请勿移除操作员 `/32` SSH 白名单。GitHub Actions 绝不得接收 Vault root token 或解封分片。请注意，仅将 GitHub Environment 命名为 `prod` 并不会自动强制审批：请在执行生产安装前于仓库设置中配置必需审批人。
