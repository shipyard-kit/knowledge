---
title: 正式 XConnect UAT 集成验证
description: .github/workflows/xconnect-zero-cloud.yaml 部署工作流消费经评审的 GitOps/IAC commit 与带版本的 GitHub Release 产物。
entity: xconnect
doc_type: reference
lang: zh
status: published
tags:
  - xconnect
  - networking
  - open-platform
---

# 正式 XConnect UAT 集成验证

`.github/workflows/xconnect-zero-cloud.yaml` 部署工作流消费经评审的 GitOps/IAC commit 与带版本的 GitHub Release 产物。它不会构建应用代码，也不会运行实验性的 Zero 控制器。Accounts 是唯一正式的控制/配置源。Portal 保持其当前布局。

## 执行顺序

单个 `xconnect-zero-cloud.yaml` 工作流具有两个显式 profile：

- `cloud-lab`：创建一次性的 AWS Spot 验证资源，并保持下文所述的一小时租约行为。
- `existing-one`：针对持久 Gateway 与既有 `observability.svc.plus` 节点运行原先的固定 UAT One 纳管流程。它不会创建或销毁云资源。

遗留的 `xconnect-one-uat.yaml` 入口已被移除，以避免两条路径在 Vault 角色声明、发布默认值或验证语义上产生漂移。

1. 校验不可变 ref、GitOps 拓扑以及已部署的 Accounts/Portal API 边界。匿名 Portal 检查必须到达 `ssr-console` 与真实的会话感知型 Zero BFF，而不是通用 API 源站。
2. 下载并校验 One、Gateway 与外部 Xray 发布包的校验和。
3. 复用 UAT 账号/默认 VPC/子网。在默认 `gateway_provider=external` 下，保留 `tw-xconnect.svc.plus` 作为稳定 Gateway，仅创建一台一次性的 `t4g.micro` Spot Linux One 及其隔离安全组。显式的 `aws-spot` profile 还会额外创建一台 `t4g.small` Spot Gateway。
4. 当本次运行拥有 AWS Gateway 时，安装已发布的 Gateway 运行时并生成其 WireGuard 身份。通过经评审的 `playbooks` `vhosts/xconnect_one` role 部署动态 Linux One；该 role 会执行运行时引导、冲突预检、受保护邀请暂存、join、sync 及其 systemd 对账定时器。私钥绝不会离开其所属节点。
5. 使用受保护的正式 Accounts 引导 API 预置运行作用域的网络以及一次性、绑定角色/设备的 Gateway 与 Linux One 邀请。
6. 使用其邀请纳管正式 Gateway；校验/应用签名中继配置并启动外部 Xray/WireGuard。
7. 使用其邀请纳管 One；校验/应用签名客户端配置，然后在新设备加入后对账 Gateway peer 集合。
8. 验证绑定身份的签名 sync/ACK 状态、外部服务、双端精确 peer 的近期握手、私有 ping 以及经 WireGuard over VLESS 传输的精确运行特定 HTTP 标记。
9. Linux 验证完成后发布短期、非敏感的桌面端交接产物，然后保留已验证的 Gateway/Linux One 配对直至经评审的一小时租约到期。macOS/Windows 确认仍为独立人工操作，不作为工作流门禁。
10. 到期后，仅销毁本次运行专用的 Terraform 状态并确认其为空。在默认的外部 Gateway profile 中，这仅会删除动态 One Spot 及其安全组，绝不会删除稳定 Gateway。连通性成功与清理成功是两个独立的结果。

Gateway 密钥材料的准备早于邀请签发，但 Gateway 数据面服务仅在正式纳管完成后启动。每个部署/验证阶段都是独立的 GitHub Actions 步骤。

## 输入与发布边界

| 输入 | 契约 |
|---|---|
| `deployment_profile` | `cloud-lab`（一次性 AWS 验证）或 `existing-one`（持久 UAT One 路径） |
| `mode` | `dry-run`、`apply` 或恢复性 `cleanup` |
| `iac_ref` | 包含 `vpn-overlay/xconnect-lab` 的完整已评审 commit SHA |
| `gitops_ref` | 包含 `vpn-overlay/uat/xconnect-lab.json` 的完整已评审 commit SHA |
| `playbooks_ref` | 包含 `deploy_xconnect_one.yml` 与 `vhosts/xconnect_one` 的完整已评审 commit SHA |
| `gateway_provider` | `external`（默认，稳定的 `tw-xconnect.svc.plus`）或 `aws-spot`（一次性 Gateway + One） |
| `cli_release_tag` | GitOps 固定的 XConnect-One 版本；`xconnect-linux-arm64` 与 `SHA256SUMS` |
| `gateway_release_tag` | GitOps 固定的 XConnect-Gateway 版本；`xconnect-gateway-linux-arm64` 与 `SHA256SUMS` |
| `xray_release_tag` | GitOps 固定的官方 Xray ARM64 归档与摘要 |
| `cleanup_run` | 仅限 cleanup：精确的 `xcl-RUN_ID-ATTEMPT` |

对于所请求的一小时 AWS ARM Spot 验证，使用 `deployment_profile=cloud-lab`、`mode=apply` 与 `gateway_provider=aws-spot`。这会在现有 UAT 网络中创建一次性的 `t4g.small` Gateway 与 `t4g.micro` Linux One，执行数据面检查，并将配对保留至经评审的租约/观察窗口结束。`existing-one` profile 不得与 `cleanup` 或 Spot 专属输入组合使用。

完整的 UAT 交付由 `daily-main-snapshot.yaml` 发起，它保留每日定时调度并在部署前发布一个不可变的应用 TAG。组合 UAT 调度随后将已评审的 IAC/GitOps main commit 解析为 SHA，并使用拓扑中的发布版本启动此 lab。lab 本身没有定时部署，也无法从不受信任的分支向 Vault 认证。

## 凭据

GitHub OIDC JWT（`aud=vault`）使用限定于 main ref 工作流的 `github-actions-platform-ops-toolkit-uat-xconnect-cloud-lab` 向 `https://vault.svc.plus` 认证。不要为运行某个分支而放宽该信任绑定。

| Vault KV v2 API 路径 | 本工作流使用的字段 |
|---|---|
| `kv/data/CICD/github-app/daily-snapshot` | `app_private_key` |
| `kv/data/CICD/uat/iac_state` | `TF_STATE_ENDPOINT`, `TF_STATE_BUCKET`, `TF_STATE_ACCESS_KEY`, `TF_STATE_SECRET_KEY`, `TF_STATE_REGION` |
| `kv/data/uat/xconnect-one` | `VLESS_ID`, `ZERO_SERVICE_TOKEN`, `ZERO_OWNER_EMAIL` |
| `kv/data/prod/ulighthost-xconnect/tw-xconnect.svc.plus` | `host`, `user`, `ssh_private_key_b64`（供 UAT 使用的生产归属稳定 Gateway 的只读例外） |

该专用角色不具备宽泛的生产策略；它仅可读取这一精确的外部中继记录，因为 UAT lab 需要通过该生产归属主机连接。

固定 One UAT 工作流还会额外读取共享证书记录 `kv/data/CICD/domains/svc.plus`。对于 AWS 归属的一次性 Gateway，fullchain/key 会安装到 Gateway 受保护的运行时路径中，并从该节点回读公共 CA。对于外部管理的持久 Gateway，lab 不会变更主机，也不要求实验专属的 CA 文件。外部管理的持久 Gateway 已使用公共 `svc.plus` 证书，因此 One 使用主机常规的公共 CA 存储；lab 不会将无关的 Vault 信任包强加到该节点上。对于 AWS 归属的一次性 Gateway，One 会从基于 Vault 的 lab 运行时接收 Gateway 分发的 CA 交接材料。runner 不会探测持久 Gateway 受限的 `443/TLS` 端点；Linux One 会在握手与私有连通性断言之前从数据面路径执行权威的实时 TLS/SNI 检查。lab 本身不读取也不轮换该证书。

所有者邮箱必须标识将在 Portal 中查看本次运行的账号。不会为了使其他用户的节点可见而绕过所有者隔离。Accounts 签名密钥注入归属于 Accounts UAT 部署；本工作流绝不向 Gateway、One 或浏览器导出该签名密钥。

云厂商、Vault、GitHub 与内部服务凭据均保留在受保护的 runner 上。节点仅接收其限定作用域的邀请与运行时材料。`xconnect-desktop-handoff-*` 产物仅包含已校验的 CA 证书以及公开的、绑定本次运行的端点/身份元数据。它不含邀请、token、私钥、Terraform 状态或 Terraform 日志，且在一天后过期。邀请在手动 join 脚本中交互式输入，绝不放入产物中。

## 证据边界

Linux PASS 仅证明显式的 Linux 检查通过。Portal 页面返回 HTTP 200 或有效的匿名 BFF 响应**不能**证明已认证用户可以列出/管理其资源。这需要在部署后执行已登录 Portal 验收检查。

Accounts `recent_ack` 是近期的配置确认，而非实时 WireGuard 链路遥测。Spot 清理后节点纳管记录仍会保留在 Accounts 中；不得将其展示为当前在线状态。

此前的 macOS 检查统计了任意第二个 peer，且缺少外部传输访问/TLS 信任交付。它不属于本工作流。本工作流不会开启桌面观察窗口，也不会因 macOS/Windows 验收而阻塞。后续的任何桌面端检查都必须使用产物中绑定身份的材料人工执行，且不作为 Linux cloud-lab PASS 的证据。独立的 One 不需要宿主适配器/Packet Tunnel 集成。策略强制执行、吊销与会话续期验收属于独立检查；仅凭签名 v1 sync 不能证明这些能力。

## 资源限制与恢复

Gateway 是独立的 Linux 中继，绝不是 Cloud Run 或 Worker。两台云节点均为 ARM64 一次性 Spot，配备加密的临时磁盘。公网 WireGuard UDP 保持关闭。SSH 仅限 runner `/32`。

专用状态：`uat/xconnect-lab/xcl-RUN_ID-ATTEMPT/terraform.tfstate`。一份非敏感租约保留运行标识、厂商 profile、ref、固定发布版本以及经评审的 60 分钟到期时间。工作流会保留已验证通过的配对直至到期，随后执行常规的 `always()` 清理。部分编排失败可能会更早触发清理。job 上限为 90 分钟，并且由于初始 AWS OIDC 会话有效期为一小时，会在清理前重新获取新的会话。到期标签本身不会独立终止 EC2。对应的 IaC 模块还配置了一个持久的绝对到期 systemd 定时器，可独立于 runner 关闭一次性、terminate 策略的 Spot 实例。不要在 Spot 上设置 `instance_initiated_shutdown_behavior`：云厂商会尝试不支持的属性修改。请固定包含该定时器与 Spot 兼容省略配置的 IaC 版本。该回退机制会释放实例及其临时根盘，但不能替代对剩余安全组与状态租约的 Terraform 清理。若 runner 丢失/取消，请使用原始 ref 与精确运行 ID 显式执行恢复性 `cleanup`；旧的 60/120 分钟清理租约仍保持兼容，任何清理失败都意味着潜在的资源泄漏。

### 安全的 Terraform 失败诊断

Terraform plan/apply/destroy/validate 使用 JSON 诊断格式。原始输出保留在 runner 私有的、按命令区分的 `terraform-<command>.log` 文件中，这样清理不会覆盖失败的 apply 证据。这些日志不会作为产物上传。Actions 注解与 job 摘要仅暴露固定的白名单操作、资源、错误码与属性标签；绝不暴露诊断文本、状态、plan、凭据、URL 或厂商请求载荷。无法识别的错误报告为 `unclassified`，而非原样打印。runner 私有日志随 runner 销毁；Actions 仅保留安全摘要。私有 output/state 读取同样通过该安全摘要捕获 stderr。如果 state 读取失败，清理会 fail closed 并明确报告资源释放未验证；它绝不会在未校验归属的情况下销毁资源。
