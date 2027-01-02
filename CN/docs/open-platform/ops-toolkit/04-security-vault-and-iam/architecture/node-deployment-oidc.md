---
title: 云厂商中立的 OIDC 与节点部署
description: GitOps 声明期望资源与服务阶段；iac_modules 渲染并创建云厂商资源；platform-ops-toolkit 编排身份、状态、校验与 playbook 执行。
entity: open-platform
doc_type: architecture
lang: zh
status: published
tags:
  - open-platform
  - cloud-neutral
  - vault
  - security
---

# 云厂商中立的 OIDC 与节点部署

## 设计边界

GitOps 声明期望资源与服务阶段；`iac_modules` 渲染并创建云厂商资源；`platform-ops-toolkit` 编排身份、状态、校验与 playbook 执行；`playbooks` 负责主机配置。共享节点契约是 Terraform 输出与 Ansible 之间的接缝。它包含已解析的地址与非敏感连接元数据，不包含云厂商特定的 Terraform 字段或凭据。

```text
GitHub Actions job OIDC JWT
   ├─ audience=vault ─> Vault JWT role ─> scoped short-lived Vault token
   │                                  └─> only that stage's internal secrets
   └─ provider audience ─> provider federation ─> short-lived cloud session
                                            └─> IaC / short-lived SSH identity
                                                       └─> common Ansible contract
```

GitHub OIDC token 是工作负载身份断言，而非可复用的云凭据。每个 job 都会以特定 audience 请求全新的 token。Vault 角色与云厂商角色相互独立，并应绑定不可变的 GitHub 仓库与 owner ID、受保护环境、分支/ref 以及精确的调用方或可复用工作流声明。策略仅授予所需的 KV 路径与操作。Vault JWT token 应为 batch、短期有效、不可续期，且不带 default 策略。

## 云厂商适配器模型

保持一份云厂商中立的部署契约，以及每个云厂商或凭据机制一个适配器。仅在云厂商提供受支持联邦流程时才实现特定厂商认证；不要因为工作流自身持有 GitHub OIDC token 就假设某个 VPS API 支持 OIDC。

| 关注点 | 共享契约 | 当前实现/状态 |
| --- | --- | --- |
| 虚拟机创建 | GitOps 声明 → 云厂商 IaC 渲染器 | 现有渲染器仍按云厂商区分 |
| 运行时事实 | 节点 id、云厂商、可达地址、SSH 端口/用户、Ansible 分组 | 校验器与 inventory 渲染器已添加至 `scripts/node_deploy/` |
| GCP 身份 | GitHub OIDC → Vault JWT 角色 → Google WIF/STS | 由共享 GCP IaC 工作流使用；OS Login 是计划中的临时 SSH 路径 |
| AWS 身份 | GitHub OIDC → Vault JWT 角色 → AWS STS 角色会话 | 保持现有 AWS OIDC 工作流与模块不变 |
| VPS 身份 | GitHub OIDC → Vault JWT 角色，随后使用云厂商支持的短期会话或窄作用域 Vault 签发凭据 | 适配器因云厂商而异，不假定已实现 |
| 主机访问 | 短期 OS Login 密钥、SSH 用户证书或单次运行 SSH 密钥 | 首批灰度范围仅包含 GCP OS Login 适配器 |
| 服务配置 | Ansible inventory + 选定的 playbook 阶段 | 共享 Vault playbook 消费常规 Ansible 分组与显式阶段变量 |

当云厂商不提供工作负载联邦时，使用云厂商特定的 Vault JWT 角色释放最小可用凭据，优先采用短期租约，并记录轮换/吊销流程。不要在 GitOps、Terraform state、工作流输入或标准化节点契约中存储云厂商 API token。对于 VPS SSH，优先使用签发短期用户证书的 Vault SSH CA；在 CA 建成前，必须通过受控带外流程创建并安装单次运行密钥，随后吊销/移除。绝不要静默回退到长期共享 SSH 密钥。

## 节点契约

`scripts/node_deploy/render_inventory.py` 接收已解析的 `ops.svc.plus/v1alpha1` `NodeDeployment` 文档，并写入严格的 Ansible INI inventory。每个阶段映射到显式的目标分组，因此混合云厂商机群可以仅部署至已完成认证适配器准备的节点。云厂商资源渲染器应由 GitOps 声明加 apply 后运行时输出构建该文档。该契约支持公网 IPv4、私有 overlay 地址或 DNS 名称，允许 VPS 与云虚拟机加入相同的部署阶段。

`auth.adapter` 字段命名凭据能力，绝不是凭据本身：

- `gcp-oslogin-ephemeral` — Google WIF 身份添加短期 OS Login 密钥。
- `ssh-certificate` — SSH CA 签发短期用户证书。
- `ephemeral-ssh-key` — 云厂商集成安装单次运行公钥。

校验器目前接受这些适配器名称以保持契约稳定，但共享 GCP 工作流仅实现了 GCP 适配器。如果声明的适配器缺少具体签发方、限定作用域权限、主机密钥校验与清理/吊销步骤，工作流必须 fail closed。

## OIDC 与密钥分离

- IaC job 角色：仅读取运行 Terraform 所需的云厂商身份元数据与共享远端状态字段。
- 节点配置角色：仅读取选定 playbook 阶段所需的服务配置字段（例如可观测性凭据或 XConnect 纳管材料）；不能修改云 IAM 或 Terraform 状态。
- 引导角色：仅用于一次性初始化；不被部署任务复用。
- 手动 Vault 初始化/解封仍为操作员流程。Root token、解封分片与一次性 XConnect 邀请绝不是工作流密钥。
- 临时 SSH 私钥/证书在 runner 上创建，仅在当前 job 期间保留，并在 `always()` 清理步骤中删除。GitHub 托管的 job 日志与产物不得包含它们。

共享 Vault 部署使用 `prod` 作为其 GitHub Environment。在真实生产上线前，请在该 Environment 上配置必需审批人并验证审批强制执行；仅有一个 Environment 名称并不等于审批规则。当前引导连接模式运行在 GitHub 托管 runner 上：WIF 认证完成后，job 会创建一条唯一命名的 GCP 防火墙规则，仅在本次运行期间允许 `0.0.0.0/0` 访问带 `vault` 标签虚拟机的 TCP/22。它使用会过期的 OS Login 密钥，将实时 Ed25519 主机密钥与已评审 GitOps 指纹对比，并同时具备 job 内与独立清理步骤。若被取消的工作流同时中断了两条清理路径，操作员必须在宣告运行完成前检查并删除任何 `vault-shared-ci-ssh-*` 规则。该临时暴露仅在初始纳管期间可接受。

安装 job 始终使用自动分配的 GitHub 托管 `ubuntu-latest` runner；不要求注册自托管 runner。待 XConnect Zero 为每个节点分配并验证 overlay IP 与内部 DNS 后，为该托管 runner 添加按 job 签发的短期 XConnect One 纳管，随后将 GitOps 更新为 `xconnect-zero` 并移除公网 `/32` SSH 白名单。在该临时 runner 适配器实现并测试之前，`xconnect-zero` 工作流输入保持不可用。当所选连接模式与已评审 GitOps 清单不匹配时，服务阶段拒绝运行。runner 是执行边界而非凭据：它接收按 job 的 OIDC token 与短期身份，不得持有持久云凭据。

## 工作流布局

```text
vault-server.yml (entry, provider = gcp-cloud)
  ├─ declaration      GitOps service + provider manifests → environment, Vault paths, mode
  ├─ gcp-shared       optional IaC plan/apply (gcp-iac-pipeline.yml)
  ├─ node-stage       adapter open → host-key pin → gate → playbook → confirm → adapter close
  └─ cleanup-node-access  adapter close again (always)
```

云厂商适配器是一个包含 `open` 与 `close` 阶段的复合 action（composite action）。`open` 输出 `contract`（NodeDeployment JSON）、`ssh_private_key` 与 `auth_adapter`；`close` 吊销凭据并移除临时入站规则。`.github/actions/node-access-gcp` 是唯一了解 Google WIF、OS Login 与 GCP 防火墙规则的文件。VPS 或其他云适配器只需向 `vault-server.yml` 的 `node-stage` job 添加一个 `open` 步骤与一个 `close` 步骤；阶段计划、门禁与 playbook 保持不变。

Vault JWT 角色将 `workflow_ref` 绑定至 `main` 上的 `vault-server.yml`；没有需要保持绑定同步的可复用工作流层。

## 灰度顺序

1. IaC 创建节点与私有 Raft 通道（仅子网内开放 8200/8201）。GCP 适配器在每个阶段重新检查实时防火墙。
2. `node-preflight`、`fresh-leader`、`fresh-peers`、`vault-raft-verify`、`node-process-metrics`：每个执行一次 dispatch，以实时状态为门禁。操作员在两次 dispatch 之间执行初始化/解封。
3. XConnect Gateway 与 One：阶段门禁已存在，但在 Gateway 前端、发布产物与一次性邀请签发接线完成前禁用 dispatch。随后操作员 Mac 通过自己的一次性邀请加入，GitOps 切换至 `xconnect-zero`，IaC 移除公网 SSH 白名单。
4. 从旧 PostgreSQL 后端 Vault 迁移数据以及迁移 `vault.svc.plus` 是独立的操作员门禁步骤，需具备备份、验证与回滚机制（参见 playbooks 操作员运行手册）。旧节点绝不会加入新 Raft 集群。
