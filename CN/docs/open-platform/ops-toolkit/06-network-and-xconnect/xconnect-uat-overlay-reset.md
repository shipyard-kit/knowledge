---
title: UAT XConnect overlay 重置与地址/密钥策略
description: UAT 可为可重复集成测试执行仅限 overlay 的破坏性重置；生产环境绝不得使用此命令。
entity: xconnect
doc_type: reference
lang: zh
status: published
tags:
  - xconnect
  - networking
  - open-platform
---

# UAT XConnect overlay 重置与地址/密钥策略

## 环境边界

UAT 可为可重复集成测试执行仅限 overlay 的破坏性重置。生产环境绝不得使用此命令。生产变更必须是带有备份、验证与经操作员审批维护窗口的前向 schema 迁移，并必须保留用户、订阅、账单与历史用量数据；不允许任何业务表级联删除或 schema 重置。

## UAT 重置范围

UAT 重置仅移除正式的 Accounts overlay 状态：

- `overlay_networks`
- `overlay_invites`
- `overlay_devices`
- `overlay_device_credentials`
- `overlay_enrollment_sessions`
- `overlay_signed_config_acks`
- `overlay_registrations`

该命令使用显式确认令牌，从 Vault 获取 Supabase session pooler URI，锁定这些表，在单个事务中删除行，并在之后验证行数为零。它不会删除 `users`、应用数据、订阅/计费/用量表、Vault 记录或任何节点本地状态，也不会使用全 schema `CASCADE`，因为那会使重置边界不安全。

使用具备 UAT Supabase 记录读取权限的 Vault token 在本地运行：

```bash
export VAULT_ADDR=https://vault.svc.plus
bash scripts/serverless_uat/reset_xconnect_overlay.sh \
  --confirm RESET-UAT-XCONNECT-OVERLAY
```

由于 UAT 兼容表仅用于测试，在确认已部署的 UAT Accounts 版本不再提供旧处理器后，可在单独维护窗口中移除它们：

```bash
bash scripts/serverless_uat/reset_xconnect_overlay.sh \
  --confirm RESET-UAT-XCONNECT-OVERLAY \
  --drop-transitional
```

`--drop-transitional` 仅删除 `overlay_config_acks` 与 `overlay_nodes`（不带 `CASCADE`）；任何非预期的数据库依赖都会中止事务。它绝不会删除或截断账号、订阅、计费、发票或用量表。

此清理已在 UAT 中执行完成。两张兼容表现已不存在。已部署的 UAT 二进制文件必须使用正式的 `/api/overlay/v1` 路径；遗留兼容路由不再是受支持的 UAT 契约。

重置对 UAT overlay 元数据具有破坏性，完成后应重新执行网络/引导/邀请流程。它不是生产重置操作步骤。

## 过渡清理状态

兼容表 `overlay_nodes` 与 `overlay_config_acks` 已从 UAT 移除。仅当 Portal/BFF 及所有调用方全部迁至 `/api/overlay/v1` 后，才可从 PROD 移除它们；同一操作必须是不带 `CASCADE` 的独立版本化生产迁移。新的 v1 表即上方列出的七张表。

当前 v1 schema 字段在该切换前予以保留。特别是 `policy_json` 与 `transport_auth_id` 仍被当前 Accounts 实现消费；后续应在增量迁移中改为策略摘要/引用以及 Vault 密钥引用。在已部署二进制文件仍在查询它们时，切勿手动从 UAT 或 PROD 移除。

### 清理清单与顺序

| 对象 | 决策 | 移除门禁 |
| --- | --- | --- |
| `overlay_nodes` | 过渡性旧网关读写模型；允许在 UAT 删除 | 移除旧 `/api/overlay` 与心跳代码，证明源码与运行日志中零引用，然后在 UAT 运行 `--drop-transitional` 或执行版本化 PROD 迁移 |
| `overlay_config_acks` | 过渡性 ACK 模型；允许在 UAT 删除 | 将所有 ACK 读写迁至 `overlay_signed_config_acks`，验证 Portal/BFF 与 Gateway/One 冒烟测试，然后在 UAT 运行 `--drop-transitional` 或执行版本化 PROD 迁移 |
| `overlay_networks.policy_json` | 元数据行中过大的策略载荷 | 添加 `policy_digest`/`policy_ref`，让签名器与 Portal 使用引用，回填并校验后再删除该 JSON 列 |
| `overlay_networks.transport_auth_id` | 当前与网络行耦合的传输凭据 | 替换为 Vault 定位符/引用；签名器在运行时解析凭据而不将密钥持久化在 Accounts 中，再删除原始字段 |
| `overlay_devices.user_id` | 与 `user_uuid` 并存的重复所有者表示 | 将所有查询与外键校验统一到租户/账号 UUID，回填校验后仅删除重复文本列 |
| `overlay_invites`, `overlay_device_credentials`, `overlay_enrollment_sessions`, `overlay_signed_config_acks`, `overlay_registrations` | 必需的 v1 生命周期与审计元数据 | 保留；对过期 token 摘要与旧 ACK 执行 TTL/留存清理，不删除活动设备或账号元数据 |

清理必须严格按以下顺序实施：代码切换与引用检查、增量添加替代列、回填/校验、兼容部署、留存清理，最后才移除废弃对象。若旧表或旧列仍被引用，迁移必须 fail closed。

## 生产迁移契约

生产路径为维护窗口迁移：

1. 停止或排空 Accounts 写入方；
2. 获取并校验 Supabase 备份/导出，包括订阅与用量表；
3. 仅针对 overlay 元数据运行增量、幂等迁移；
4. 校验行数以及外键/索引健康状态；
5. 部署兼容的 Accounts 版本并执行签名配置冒烟测试；
6. 恢复流量并保留备份及迁移证据。

若 PROD 将来确实需要破坏性清理旧 overlay 行，必须是经单独评审、按租户限定作用域的留存操作。它不能成为 schema 迁移的一部分，也不能使用 `DROP`、`TRUNCATE ... CASCADE` 或跨业务表的大范围 `DELETE`。

PROD 迁移必须使用 `ALTER TABLE ... ADD COLUMN`，按有界批次执行回填，且仅在旧版本不再读取后于后续版本中移除遗留列/表。回滚计划必须在任何破坏性 DDL 之前先恢复旧 Accounts 二进制文件；即使 users、subscriptions、invoices 与历史用量表不在 XConnect overlay 范围内，备份也必须包含它们。

## Gateway WireGuard 地址

cloud lab 不再在 `deploy.sh`、探测代码或 Accounts 引导载荷中硬编码 Gateway 地址。解析顺序为：

1. 可选的 `workflow_dispatch` 输入 `gateway_wireguard_address`；
2. 经评审的 GitOps 值 `spec.overlay.gateway_address`。

该值必须是规范的 IPv4 `/32`，属于 `spec.overlay.cidr`，且与 One 地址不同。默认声明可保留 `10.77.0.1/32`，但 UAT 运行无需编辑部署脚本即可选择其他空闲地址。HTTP 探测、路由检查、交接与引导载荷均使用该解析值。

## WireGuard 密钥处理

WireGuard 密钥在节点初始化时生成（`wg genkey` / 已发布的 Gateway 或 One 运行时），而不是由数据库或 GitOps 生成：

- 仅将公钥、地址、角色、设备/网络 ID、状态与最后可见元数据发送给 Accounts；
- 私钥保留在节点状态目录中并限制为仅属主可读；
- 邀请、纳管令牌、凭据、TLS 密钥、VLESS ID 与 Xray 配置绝不会被打印或提交。

对于需要容灾备份的持久节点，未来可在显式的 Vault 记录中将私钥保存于节点作用域路径下（如 `kv/data/uat/xconnect-one/<node-id>`，包含 `wireguard_private_key_b64` 与匹配的公钥指纹）。此类备份必须为 opt-in 且仅由节点引导角色读取；一次性 Spot 运行无需备份。当前的仅传输与 cloud-lab 流程有意将临时私钥保留在节点本地以减少密钥副本。

## Accounts 存储边界

Accounts 应保持为轻量级控制面元数据存储：网络与设备标识、租户/所有者关系、WireGuard 公钥身份、地址、策略引用或摘要、生命周期状态、过期时间、代次与 ACK 元数据。完整签名配置与运行时密钥归属于服务/运行时边界与 Vault，而非数据库行或 GitOps。重置脚本有意仅限于 overlay 元数据表，以便在不触及应用账号的前提下演进此边界。
