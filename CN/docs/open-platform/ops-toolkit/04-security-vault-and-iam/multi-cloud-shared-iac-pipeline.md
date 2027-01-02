---
title: 云厂商中立的共享 Vault IaC 流水线设计
description: vault.svc.plus 是归属 GCP 项目 open-platform-prod 的单一共享服务，不拆分为 UAT 与 PROD Vault 集群。
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - cloud-neutral
  - multi-cloud
---

# 云厂商中立的共享 Vault IaC 流水线设计

## 共享服务拓扑

`vault.svc.plus` 是归属 GCP 项目 [`open-platform-prod`](https://console.cloud.google.com/welcome/new?project=open-platform-prod) 的单一共享服务。它不拆分为 UAT 与 PROD Vault 集群。以下三个节点标识符描述同一个 Raft 集群的成员；其当前名称中的 `prod` 子串并非环境边界：

| 节点 | XConnect 角色 | 连通性 |
| --- | --- | --- |
| `vault-prod-0` | XConnect Gateway | 必须发布可达的 XConnect 入口，或连接至经批准的中继 |
| `vault-prod-1` | XConnect One 成员 | NAT 出口**或**公网 IP 以访问 Gateway |
| `vault-prod-2` | XConnect One 成员 | NAT 出口**或**公网 IP 以访问 Gateway |

节点可部署在任意受支持的 VPS/云厂商上，无需共享同一云厂商。即使成员拥有公网 IP，防火墙策略仍拒绝公网 SSH 与 Vault API 访问。位于 NAT 后的 Gateway 需要入站映射或出站中继/会合点；仅靠 NAT 出口无法使监听器可达。对于部署在 GCP 中的任何节点，GitOps 项目必须精确为 `open-platform-prod`。若某节点有意部署在其他云厂商上，其实际资源归属于该厂商/账号；GitOps 将其记录为本共享服务的成员，而非暗示它物理上位于 GCP 项目内。

唯一的公网入站端口是 TCP `443`。稳定的客户端端点是经 Caddy 提供有效 TLS 的 `vault.svc.plus`：

```text
vault.svc.plus:443 -> Caddy (TLS termination) -> Vault API over loopback/private network
```

请勿直接发布 Vault 的 8200 端口。Caddy 是唯一的公网 HTTPS 应用入口。公网防火墙规则必须拒绝 SSH、Vault API 8200、监控/exporter 端口以及独立的 XConnect 端口。节点管理、Vault peer 流量与监控均走 XConnect One/Gateway 或其他私有零信任路径。

XConnect 传输必须在不削弱 Caddy/Vault TLS 路由的前提下共享经批准的 443 入口，或者由 Gateway 建立通往经批准中继的出站隧道。不要为图省事再开其他入站端口。成员可使用 NAT 出口或自身公网 IP 访问此 443 入口；在两种情况下，公网源地址本身都不受信任。

若 Caddy 共置在 `vault-prod-0` 上，即使另外两个 Raft voter 保持健康，该主机也会同时成为 XConnect Gateway 与公网 TLS 入口的单点故障。为避免该问题，请在云厂商中立的带健康检查入口/负载均衡或托管 DNS 故障转移后部署冗余 Caddy 入口实例。入口位置属于 GitOps 声明，而非 XConnect 角色的隐式副作用。

## 工作流边界

专用 GitHub Actions 工作流应仅编排 IaC：

1. 加载经评审、云厂商中立的 GitOps 集群清单，其中定义三个节点名称、云厂商/账号、位置、规格、厂商特定资源引用、state workspace 以及 XConnect 角色。
2. 校验精确成员关系：三个命名节点各出现一次；`vault-prod-0` 为 `gateway`；节点 1 和 2 为 `one`；不得从厂商/资源名称推断出第四个 voter。
3. 从这些声明生成云厂商矩阵，并对每个节点/资源组调用既有云厂商流水线。每个云厂商仅通过其受支持的短期 OIDC/WIF/STS 机制认证，并获得独立的 state key。单个云厂商的 OIDC 身份不得跨无关账号复用。
4. 在执行任何 apply 之前对所有厂商 workspace 执行 `plan` 并汇总。变更该共享生产服务需要受保护的审批门禁；该门禁是授权控制措施，而非独立的 Vault 环境。工作流不得提供隐式销毁路径。
5. IaC 仅可通过经评审、非敏感的引导数据安装主机前置条件。不得初始化/解封 Vault、访问 root token 或处理解封分片。

建议的 state key 形式：

```text
terraform/shared/<cloud-project-or-account>/<provider>/<account>/<vault-node>/terraform.tfstate
```

所有节点共享同一集群/服务身份命名空间，而云厂商/账号与节点状态保持隔离。对于 GCP，项目固定为 `open-platform-prod`；不得用 UAT GCP 项目替代。云厂商凭据、XConnect 纳管材料与状态后端凭据保留在 Vault KV 中，仅由按云厂商限定作用域的 Vault JWT 角色读取。非敏感拓扑归属于 GitOps。

## 实施/使用前的能力缺口

现有 toolkit 多云主入口每次运行仅接收一个 `cloud_provider`；它尚不能从单个集群清单推导按节点云厂商矩阵。GCP 流水线同样绑定特定云厂商。因此二者目前都还不是所需的云厂商中立共享服务流水线。实施需要补齐：

- 云厂商中立的 GitOps 集群 schema 及厂商特定资源声明；
- 面向按节点云厂商、账号与共享状态的渲染器/工作流支持；
- 经评审的云厂商白名单，以及按云厂商隔离的 Vault JWT/WIF 角色；
- 仅放行公网 TCP 443 并拒绝公网 Vault API、SSH、监控与独立 XConnect 端口的防火墙契约；
- 面向 `vault.svc.plus` 的 Caddy TLS 证书/续期、私有上游与入口健康/故障转移声明；
- 覆盖同厂商与混合厂商三节点 plan 的 CI 测试夹具。

在上述契约就绪、全部三个节点落点均在 GitOps 中显式选定，且 `plan` 显示预期的独立资源/状态之前，请勿执行生产 apply。手动解封另见 [`manual-unseal.md`](manual-unseal.md)。
