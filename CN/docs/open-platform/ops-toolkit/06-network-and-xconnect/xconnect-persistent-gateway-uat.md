---
title: UAT 持久 XConnect Gateway
description: UAT 云工作流支持为 tw-xconnect.svc.plus 入口使用持久、非 IaC 托管的 Gateway。
entity: xconnect
doc_type: reference
lang: zh
status: published
tags:
  - xconnect
  - networking
  - open-platform
---

# UAT 持久 XConnect Gateway

UAT 云工作流支持为 `tw-xconnect.svc.plus` 入口使用持久、非 IaC 托管的 Gateway。在此模式下，工作流仅在现有 UAT 网络中创建一台 `t4g.micro` 一次性 Spot Linux One。它绝不会创建、更新或销毁持久 Gateway 主机。

## 归属边界

```text
Vault:   kv/uat/ulighthost-xconnect/tw-xconnect.svc.plus
         ├─ host / user / ssh_private_key_b64
         └─ endpoint metadata (sensitive values remain in Vault)
One:     kv/uat/ulighthost-xconnect/observability.svc.plus
         ├─ host / user / ssh_private_key_b64 / sudo_password
         └─ endpoint metadata (sensitive values remain in Vault)
TLS:     kv/CICD/domains/svc.plus
         ├─ tls_fullchain_pem_b64
         └─ tls_key_pem_b64

GitOps:  public transport and protocol declaration only
AWS:     one disposable t4g.micro Spot, one-hour lease
Gateway: tw-xconnect.svc.plus, external Linux relay/service
```

持久主机位于 Terraform 归属范围之外。其 Gateway 状态、二进制文件、Xray 运行时、WireGuard 软件包与域名 TLS 材料由 UAT 工作流通过经 Vault 授权的 SSH 通道进行对账。工作流绝不会打印或提交证书或密钥。WireGuard 私钥、TLS 私钥与运行时文件保留在该主机上。工作流仅读取 SSH 与纳管所需的 Vault 字段；不会向 GitOps、Actions 产物或公开桌面交接材料写入任何密钥。

Gateway Xray 二进制文件安装于 `/usr/local/lib/xconnect-gateway/` 下并配以专用 systemd unit。它不得替换现有的 Agent Proxy `/usr/local/bin/xray`、`xray.service` 或 Caddy 配置。若两个服务共用同一主机，必须显式分配公网监听器：同一时刻仅允许一个进程绑定 TCP 443。共享 Caddy `/xconnect` 路由属于独立的运行时变更，本工作流不会启用它。

## 工作流调度

使用以下参数运行 `.github/workflows/xconnect-zero-cloud.yaml`：

```text
deployment_profile=cloud-lab
mode=apply
gateway_provider=external
external_gateway_id=gw-uat-tw-xconnect
external_network_id=net_uat
external_gateway_server_name=tw-xconnect.svc.plus
```

对于既有的持久 One 纳管路径，选择 `deployment_profile=existing-one`，然后提供 `mode=dry-run` 或 `mode=apply`。该 profile 复用既有的 Gateway 与 One Vault 记录，绝不创建 Spot 实例。`cloud-lab` profile 仍用于一次性一小时 AWS Spot 验证（包含 `aws-spot` Gateway 选项）。

随后工作流会执行：

1. 从 Vault 解析固定节点记录与共享 `svc.plus` fullchain/key。
2. 下载并校验固定版本的 Gateway、Xray 与 One 发布包校验和。
3. 安装 Gateway Xray/WireGuard 运行时、注入 TLS 材料，并在 `state.json` 缺失时初始化其本地身份。
4. 创建正式的 Gateway 与 One 邀请，然后通过 Accounts 完成二者纳管。
5. 应用签名配置、发送 ACK，验证精确 peer 握手、私有 ping 与私有 HTTP 检查。

当前稳定传输协议为 TCP 443 上的 VLESS/TLS。公网 WireGuard UDP 51820 不开放。XHTTP 与 Reality 仍作为后续传输 profile。

## 失败边界

如果无法创建 One Spot 或数据面检查失败，工作流仅清理本次运行 Terraform 状态中存在的资源。外部 Gateway 由 `external` provider 模式表示，因此不是可销毁的 Terraform 资源。
