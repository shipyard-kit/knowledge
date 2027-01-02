---
title: XConnect Zero 网络引导工作流
description: .github/workflows/xconnect-zero-cloud.yaml 保留其现有 UAT cloud-lab 与 existing-one profile，并新增基于 GitOps 声明的 declared-network profile。
entity: xconnect-zero
doc_type: reference
lang: zh
status: published
tags:
  - xconnect-zero
  - networking
  - open-platform
---

# XConnect Zero 网络引导工作流

`.github/workflows/xconnect-zero-cloud.yaml` 保留其现有的 UAT `cloud-lab` 与 `existing-one` profile。新增的 `declared-network` profile 基于经评审的 GitOps YAML 声明引导 PROD 或自定义 Zero 网络；它不会创建云计算资源或安装 Gateway 二进制文件。

## 配置与密钥边界

非敏感网络配置归属于 GitOps 的 `vpn-overlay/networks/` 下，并通过不可变的 GitOps commit SHA 选定。声明提供 Accounts API URL、网络 ID/名称/CIDR、Gateway ID/WireGuard 公钥/地址/端点、传输 SNI/类型/端口/路径/模式，以及邀请有效期。所选 `prod|custom` 作用域必须与 `metadata.environment` 匹配。

敏感值保留在 Vault 中：

- `CICD/shared/xconnect`：`ZERO_SERVICE_TOKEN` 与 `VLESS_ID`。所有者邮箱是非敏感信息，归属于 GitOps（`spec.zero.owner_email`）；`declared-network` profile 不再读取既有 KV 副本。
- `CICD/github-app/daily-snapshot`：用于只读检出 GitOps 的 `app_private_key`。
- `CICD/shared/xconnect-operator-invite/<network_id>-<run_id>-<attempt>`：对 CI 唯一的只写路径；保存短期一次性 `JOIN_URI` 及其网络与 Gateway ID。CI 对邀请无读取权限；精确路径会写入 Actions 摘要。

专用 JWT 角色 `github-actions-platform-ops-toolkit-shared-xconnect-network` 绑定至 `main` 上的本工作流与 GitHub Environment `prod`。其策略无法读取 UAT/PROD 主机凭据，也无法回读邀请。工作流选择 `prod` Environment；如果 apply 必须等待显式审批，请在 GitHub Environment 设置中配置必需审批人。调度此 profile 前，请通过仓库常规的 Vault 角色预置入口添加该角色与策略。

## GitOps 声明结构

```yaml
apiVersion: gitops.svc.plus/v1alpha1
kind: XConnectNetwork
metadata:
  name: shared-vault
  environment: prod # or custom
spec:
  zero:
    accounts_api_url: https://accounts.svc.plus
    owner_email: haitaopan@xworktech.com
  network:
    id: net_shared_vault
    display_name: Shared Vault
    cidr: 10.90.0.0/24
  gateway:
    id: gw-vault-prod-0
    device_id: vault-prod-0
    wireguard_public_key: <public-key-produced-by-the-Gateway>
    wireguard_address: 10.90.0.1/32
    endpoint_host: vault.svc.plus
    endpoint_port: 51820
    transport:
      server_name: vault.svc.plus
      kind: vless-xhttp
      port: 443
      path: /xconnect
      mode: auto
      host: vault.svc.plus
  invitation_ttl_minutes: 15
```

请将示例 API 源站替换为真实环境的 API 端点；不要在 GitOps 中放入 token、私钥或邀请 URI。工作流会拒绝格式错误的 ID、非 HTTPS API URL、不匹配的目标作用域、无效 CIDR，以及超出网段的 Gateway 地址。

## 调度

1. 在 GitOps 中添加并评审声明，然后记录其完整 commit SHA。
2. 运行 **XConnect Zero Cloud and Network Bootstrap**，设置 `deployment_profile=declared-network`、`network_environment=prod|custom`、`network_manifest=vpn-overlay/networks/<declaration>.yaml` 与不可变的 GitOps SHA。
3. 先运行 `mode=dry-run`。这仅校验声明并构造私有请求。
4. 评审 diff/输入后，运行 `mode=apply`。GitHub `prod` Environment 规则将生效（若已配置则包括审批人审批）。该 job 会创建网络及按声明 TTL 有效期的一次性 Linux Gateway 邀请，然后将其写入网络/运行作用域唯一的 Vault 路径。CI 无法回读。
5. 操作员使用经独立授权的 Vault 会话获取并消费邀请。Gateway 安装/纳管、主机 SSH、One 纳管、监控与网络删除仍是独立阶段；此 profile 有意不执行它们。

请勿使用此 profile 在不同所有者之间转移现有网络或删除网络。此类操作需要独立评审的 Accounts API 能力。
