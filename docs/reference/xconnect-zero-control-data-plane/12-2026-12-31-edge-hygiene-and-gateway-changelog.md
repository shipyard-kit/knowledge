---
title: 2026-12-30/31 XConnect 边缘节点清理、独立 TLS 路径与 Gateway 启用变更记录
description: 记录 hk-xconnect-01/02、jp-xconnect-01~05、us-xconnect-01 八台节点的独立 Xray TLS 路径迁移、无关服务声明式清理、Fluxgate 0.2.3 对齐及三台 Gateway 入口启用结果。
slug: 2026-12-31-xconnect-edge-hygiene-and-gateway-enablement
lang: zh
tags:
  - xconnect
  - xconnect-gateway
  - fluxgate
  - ansible-pull
  - gitops
  - changelog
---

# 2026-12-30/31 XConnect 边缘节点清理、独立 TLS 路径与 Gateway 启用变更记录

## 一、变更范围与跳过节点

- **覆盖节点（8 台）**：`hk-xconnect-01`、`hk-xconnect-02`、`jp-xconnect-01`、`jp-xconnect-02`、`jp-xconnect-03`、`jp-xconnect-04`、`jp-xconnect-05`、`us-xconnect-01`
- **按约定跳过**：PH 与洛杉矶节点

## 二、已合并 PR 与基础设施变更

| 日期 (UTC) | 仓库 / 资源 | PR / 记录 | 变更摘要 |
| :--- | :--- | :--- | :--- |
| 2026-12-30 | `shipyard-platform/gitops` | [#1392](https://github.com/shipyard-platform/gitops/pull/1392) (`68e91113`) | 声明独立 Xray TLS 目录 `/etc/xconnect/tls` |
| 2026-12-30 | `shipyard-platform/playbooks` | [#1131](https://github.com/shipyard-platform/playbooks/pull/1131) (`30b92fcf`) | 新增 `pull_xconnect_tls_path.yml` 迁移 Xray 证书路径并更新 `pull_tls_certs.yml` Vault 同步逻辑 |
| 2026-12-31 | `shipyard-platform/gitops` | [#1393](https://github.com/shipyard-platform/gitops/pull/1393) (`00af1e57`) | 在 `topology/prod/selfhost/xconnect-regional-pools.yaml` 的 `spec.node_maintenance.services` 声明待停用 unit 与待卸载包 |
| 2026-12-31 | `shipyard-platform/playbooks` | [#1132](https://github.com/shipyard-platform/playbooks/pull/1132) (`0fa87663`) | 新增 `pull_xconnect_service_hygiene.yml` 与 `roles/vhosts/xconnect_service_hygiene` 并接入 `pull_convergence.yml` |
| 2026-12-31 | `shipyard-platform/playbooks` | [#1135](https://github.com/shipyard-platform/playbooks/pull/1135) (`79f7e381`) | 将 `roles/vhosts/fluxgate` 默认版本自 `0.2.0` 对齐至 `0.2.3`，并补充 `amd64`/`arm64` 官方 SHA-256 校验值 |
| 2026-12-31 | Cloudflare DNS (`svc.plus`) | Record `4604ebaf8e062cc152e3928d54eb9e23` | 新增 A 记录 `us-xconnect-gateway-01.svc.plus` → `34.83.194.190`（DNS-Only / `proxied: false`，`ttl: 1`） |

## 三、分项实施与验收结果

### 1. Xray 独立 TLS 路径迁移（8 台）

- 八台节点全部切换至 `/etc/xconnect/tls`，留存仅 `root` 可读回退副本（`/var/backups/xconnect-tls-path/retired-caddy-tls`）并清理 `/etc/caddy`。
- 逐台验证 `127.0.0.1:1443` 实时 TLS 握手指纹与 `/etc/xconnect/tls/agent-proxy.crt` 一致，证书有效期至 `Mar 23 09:38:16 2027 GMT`。
- 定向 `ansible-pull` 与 Vault 证书同步均通过且未重建 `/etc/caddy`。

### 2. 无关服务与软件包声明式清理（8 台）

- **已固化停用/禁用 (`disabled_units`)**：`obs-central.service`、`exim4-base.timer`、`exim4.service`、`syslog.socket`、`rsyslog.service`、`google-osconfig-agent.service`、`fail2ban.service`。
- **已固化卸载 (`absent_packages`)**：`exim4-base`、`exim4-config`、`exim4-daemon-light`、`fail2ban`。
- 从合并后的 `main` 分支执行定向 `ansible-pull`，全部 8 台节点结果均为 `ok=8 changed=0 failed=0 skipped=3`。
- **明确暂缓项（WireGuard）**：`hk-xconnect-01`（`xconzero0` `10.87.0.1/32`，约 1 天前有握手且 `xconnect-gateway-xray.service` 有引用）与 `jp-xconnect-02`（`xconzero0` `10.67.0.1/32`，配置 6 个 peer `10.67.0.2–.7`）存在活跃/历史隧道，本次未清理。

### 3. 三台节点 `init.sh` 开启 `with-gateway` 并执行收敛

在 `hk-xconnect-01`、`jp-xconnect-01`、`us-xconnect-01` 的 `/root/init.sh` 中均保留原 `0600` 权限与备份（`/root/init.sh.bak-*`），设置 `XCONNECT_GATEWAY_ENABLED=true`、对应 `XCONNECT_GATEWAY_DOMAIN`，并在 `setup-proxy.sh` 参数追加 `--with-xconnect-gateway --gateway-domain "$XCONNECT_GATEWAY_DOMAIN"`。其中 `hk-xconnect-01` 另行补齐缺失的 `AGENT_PROXY_DOMAIN="hk-xconnect-01.svc.plus"`，`jp-xconnect-01` 在临时解除 `+i` 后更新并恢复 `+i`。

执行前拦截并修复 `fluxgate 0.2.0` 降级覆盖导致 `obs-archive.svc.plus.conf` 中 `sni` 指令校验失败的问题（已合并 Playbooks #1135 对齐至 `0.2.3`）。

| 节点 | Gateway 域名 | DNS 目标 IP | `init.sh` 收敛结果 | 节点 / Gateway HTTPS | 核心服务与 Ingress |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `hk-xconnect-01` | `hk-xconnect-gateway-01.svc.plus` | `152.32.174.5` | `ok=323 changed=20 failed=0` | `200` / `200` (`XConnect Gateway Node`) | `fluxgate 0.2.3`、`xconnect-proxy-xray`、`xconnect-edge-agent`、`vector`/`vector-otlp` 均 `active` |
| `jp-xconnect-01` | `jp-xconnect-gateway-01.svc.plus` | `43.207.89.150` | `ok=324 changed=22 failed=0` | `200` / `200` (`XConnect Gateway Node`) | `haproxy`、`xconnect-proxy-xray`、`xconnect-edge-agent`、`vector`/`vector-otlp` 均 `active` |
| `us-xconnect-01` | `us-xconnect-gateway-01.svc.plus` | `34.83.194.190` | `ok=327 changed=23 failed=0` | `200` / `200` (`XConnect Gateway Node`) | `fluxgate 0.2.3`、`xconnect-proxy-xray`、`xconnect-edge-agent`、`vector`/`vector-otlp` 均 `active` |

另行复核 `hk-xconnect-01` 代理的观测入口：`https://obs-archive.svc.plus/` 返回 `401`，`https://obs-ingest.svc.plus/` 返回 `401`（鉴权正常）。

## 四、遗留观察与未验证项

1. **三台节点 `xconnect-gateway-xray.service`**：当前仍为 `inactive`（入口反代 `/xconnect` 已就绪并指向 `/run/xconnect-gateway/xray.sock`，但独立 Gateway Xray 数据面进程需按各自 invite/runtime 身份单独启停）。
2. **`/etc/caddy/tls` 被 `init.sh` 重建（已定位）**：`init.sh` 经 `setup-proxy.sh` 调用 `deploy_xray_proxy_server.yml` 时，在未走独立 TLS 目录覆写的 Fluxgate 节点（`hk-xconnect-01`、`us-xconnect-01`）上重新创建了 `/etc/caddy/tls/{agent-proxy.crt,agent-proxy.key}`，并将 Xray `config.json` 与模板（`xray.proxy.template.json`、`xray.tcp.template.json`）的 `certificateFile`/`keyFile` 写回 `/etc/caddy/tls/...`；使用 HAProxy 的 `jp-xconnect-01` 未受影响（仍为 `ABSENT`）。后续需在 `deploy_xray_proxy_server.yml` 的 `fluxgate` 路径与 `roles/vhosts/xconnect_proxy/defaults/main.yml` 中将默认 TLS 目录改为 `/etc/xconnect/tls`，再重新执行 `pull_xconnect_tls_path.yml` 清理。
3. **验证边界**：尚未执行完整 VLESS 客户端端到端连接测试、未验证证书轮换后 Xray 是否无需重启自动重载、未手动执行完整的 `pull_convergence.yml`。
