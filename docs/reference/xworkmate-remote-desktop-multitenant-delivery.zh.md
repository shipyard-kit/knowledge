---
title: XWorkmate Remote Desktop 多租户交付与 AI Gateway 归档记录
description: 记录 xworkmate-remote-desktop.svc.plus 纯 systemd 拓扑、JuiceFS R2、litellm-rs、5 个 Forked DSH 插件、Vault KV v2 No Claude 策略、Portal Admin 插件与端到端验收证据。
entity: xworkmate
doc_type: reference
lang: zh
slug: xworkmate-remote-desktop-multitenant-delivery
status: published-baseline
updated: 2026-12-27
date: 2026-12-27
category: reference
tags:
  - xworkmate
  - xworkmate-remote-desktop
  - ai-gateway
  - litellm-rs
  - juicefs
  - cloudflare-r2
  - fluxgate
  - dsh
  - vault
  - no-claude
  - multi-tenant
  - sso
---

# XWorkmate Remote Desktop 多租户交付与 AI Gateway 归档记录

本参考文档归档 `xworkmate-remote-desktop.svc.plus` 多租户交付的权威实现状态、拓扑边界、Vault 契约、Portal 管理端合入结果、端到端验证证据与遗留待办。**不包含任何明文密码、Token、Cookie 或秘密值。**

> 参考架构基线：`497c33a1-9137-4613-b8d9-aa758427cc3d`（严格前端页面内核、声明式插件注册表、RSC 与 `route.ts` 导出边界）。

## 1. 主机拓扑（纯 systemd，零 Docker）

- **主机**：`xworkmate-remote-desktop`（`asia-northeast1-a`, GCP `e2-medium` 2C/4G/20G SSD + 4G Swap, Ubuntu 24.04, Node 24）
- **域名与边界**：`xworkmate-remote-desktop.svc.plus`（Cloudflare DNS-Only `proxied: false`，仅开放 TCP `22/80/443`，无自定义 UDP 端口段）
- **禁用组件**：无 Docker、无 containerd、无 Caddy、无 MausBot、无 OpenClaw；所有后端服务严格绑定 `127.0.0.1`。

| systemd 服务 | 监听/挂载 | 说明 |
| --- | --- | --- |
| `fluxgate.service` | `:80` / `:443` | Fluxgate `v0.2.2`（HTTP `308` 跳转 HTTPS，Certbot standalone HTTP-01 自动续期钩子，`30` 条显式 `@ai_desktop` 放行路由，拦截 `/acp-server/*` 返回 `410`） |
| `xworkmate-bridge.service` | `127.0.0.1:8787` | `xworkmate-bridge` `runtime-0922129732f7`（`BRIDGE_ACCOUNTS_SERVICE_TOKEN` 由 Vault `kv/prod/accounts/runtime#INTERNAL_SERVICE_TOKEN` 同步） |
| `xworkmate-xvfb.service` | `:1` (`1280x720x24`) | Xvfb + Openbox 轻量虚拟桌面会话 |
| `xworkmate-remote-desktop.service` | `127.0.0.1:8090` | 纯 Go（`CGO_ENABLED=0`）二进制，修复 `/auth/status` Token 泄露并补充 `/auth/me`、`/account/devices` 鉴权（`d415c1e`）；`XRD_LOGIN_URL` 指向 `xworkmate.svc.plus/login?redirect=%2Fai-workspace` |
| `xworkmate-web.service` | `127.0.0.1:3000` | DSH `0.4.0-rc.1` / `distro v1.2.7`，非 root `xworkmate-web`，含 Reverse SSO（未授权 `HEAD /` 返回 `302` 至 `xworkmate.svc.plus/login`） |
| `xworkmate-juicefs.service` | `/mnt/xworkmate` | JuiceFS `v1.4.2` + Cloudflare R2 对象存储 + `/dev/shm` RAM 缓存 |
| `litellm-rs.service` | `127.0.0.1:4000` | `shipyard-products/litellm-rs`（`main@3ed0d08`），实测约 `10.5 MiB RSS` |

## 2. `litellm-rs`、5 个 Forked DSH 插件与 Reverse SSO

- **Gateway 仓库**：`shipyard-products/litellm-rs`（`main@3ed0d08`）
- **5 个 Forked DSH 多租户配额插件（全部已合入默认分支）**：
  - `shipyard-products/dsh-litellm-panel`: [`#1`](https://github.com/shipyard-products/dsh-litellm-panel/pull/1) (`49c8befcf357dd4c6c3e5c5f88c10ecaa93bd1e7`)
  - `shipyard-products/dsh-isolated-workspaces`: [`#1`](https://github.com/shipyard-products/dsh-isolated-workspaces/pull/1) (`24c03f1be1f3378397cfa40b13d17d6399f8c8e8`)
  - `shipyard-products/dsh-daily-backup`: [`#1`](https://github.com/shipyard-products/dsh-daily-backup/pull/1) (`35992564972c08a75fe3fb80a49d03b2825e09a0`)
  - `shipyard-products/dsh-butler-memory`: [`#1`](https://github.com/shipyard-products/dsh-butler-memory/pull/1) (`7fa5e391b153b5b29cc550943df23235f6889183`)
  - `shipyard-products/dsh-mcp-manager`: [`#1`](https://github.com/shipyard-products/dsh-mcp-manager/pull/1) (`dd802ec8a65ae6eff1d72121aaf27eff16305e10`)
- **Reverse SSO 本地提交（`xworkmate-app` `feat/dsh-0.4.0-rc.1`，尚未推送）**：
  - Commit `6dd8b42d`：`feat(dsh-xworkmate-account): add accounts.svc.plus reverse SSO middleware for remote web hosts`（仅涉及 `reverse-sso.ts`、`src/index.ts`、`tests/reverse-sso.test.ts`）。

## 3. Vault KV v2 契约与 No Claude 策略

- **Secret 路径（`max_versions=10`）**：
  - `kv/prod/services/ai-gateway/runtime/litellm-rs`
  - `kv/prod/services/ai-gateway/providers/google-aistudio`
  - `kv/prod/services/ai-gateway/providers/openai`
  - `kv/prod/services/ai-gateway/providers/deepseek`
- **最小权限策略**：定义 3 份 least-privilege Vault ACL 策略（详规已合入 [`gitops#1339`](https://github.com/shipyard-platform/gitops/pull/1339)）。
- **严格 No Claude 策略（实机复核通过）**：
  - `kv/prod/services/ai-gateway/providers/aws-bedrock-claude` 已删除；`vault kv list` 仅存 `deepseek`、`google-aistudio`、`openai`。
  - Vault ACL 对 `providers/anthropic` 与 `providers/aws-bedrock-claude` 均显式 `deny`。
  - `xworkmate-web` `/opt/xworkmate/web/dsh-home/profiles/xworkmate-distro/cordis.patch.yml` 中 `subagent-claude-code` 已设 `disabled: true`。
  - `/etc/xworkmate/litellm-rs-upstreams.yaml` 中 `claude` / `anthropic` / `bedrock` 上游条目数为 `0`（当前仅启用 `google-aistudio`）。

## 4. Portal Admin 插件最终合入状态

- **能力清单**：[`shipyard-kit/.github#94`](https://github.com/shipyard-kit/.github/pull/94) (`49d92c88b7666c22eec47f63175fc52e57b1450f`) 在 `capabilities/modules.yaml` 的 `portal.builtin.user_center` 下注册 `ops-ai-gateway`（`/panel/ops/ai-gateway`，`roles: [admin, operator]`，`sidebar: { section: admin, order: 19 }`）。
- **Portal 管理插件**：[`shipyard-kit/portal#710`](https://github.com/shipyard-kit/portal/pull/710) (`7fff9d1f8dd8c6f056f25a8a240f4eb62334aa3e`) 通过 `user-center/plugins/ops.ts`（`order: 19`）声明式注册，不修改 `PanelSidebarContent.tsx` 或 `loader.ts`。
- **关键边界约束**：BFF 路由位于 **`/api/ops/ai-gateway`**（**不是** `/api/admin/ai-gateway`，符合 Edge Gateway 边界测试 `admin-api-boundary.test.ts`）。

## 5. 端到端验收证据（2026-12-27）

- **JuiceFS R2 POSIX/Git 冒烟**：`JUICEFS_POSIX_GIT_SMOKE_OK`；`/mnt/xworkmate` 挂载正常（`236K / 1.0P`），`/dev/shm` 使用 `144K / 2.0G`。
- **`litellm-rs` 健康与推理**：`127.0.0.1:4000/health` 返回 `200`（`upstreams: 1`）；`gemini-3.5-flash-lite` 实测返回 `200 'OK'`。
- **`demo-shared` 虚拟 Key 配额元数据**：`enabled=1`, `max_budget_usd=20.0`, `daily_budget_usd=2.0`, `rpm_limit=30`, `tpm_limit=60000`, `models=["gemini-3.5-flash-lite","gemini-3.5-flash","gemini-3.8-flash","gemini-3.1-pro-preview"]`。
- **VM 运行时与公网边界**：7 个 systemd 服务全部 `active` / `enabled`，`0` failed units，`0` `journalctl -p err`；RAM `986Mi / 3.8Gi`，Swap `520Ki / 4.0Gi`，`/` `11G / 19G (56%)`；未授权 `HEAD https://xworkmate-remote-desktop.svc.plus/` 返回 `302` 跳转 `xworkmate.svc.plus/login?redirect=...`。
- **`console.svc.plus` 接口实测（`~/K6_TEST_ENV` 登录 `200`）**：
  - `GET /api/xworkmate/profile` -> `200`（`tenant_not_found 502` 已解决）
  - `BRIDGE_CREDENTIAL_TOKEN_PEPPER`（[`gitops#1340`](https://github.com/shipyard-platform/gitops/pull/1340)）**已线上生效**；但复测 `GET /api/ai-workspace/bridge?action=ping` 与 `GET /api/ai-workspace/sessions/namespaces` 返回 `409 bridge_credential_unavailable: ERROR: relation "public.bridge_credentials" does not exist (SQLSTATE 42P01)`。
  - `GET /api/ai-workspace/tasks/catalog` -> `401 unauthorized: missing or invalid bearer authorization`。

## 6. 已合入 PR 汇总

| 仓库 | PR | Merge SHA | 说明 |
| --- | --- | --- | --- |
| `shipyard-platform/gitops` | [`#1331`](https://github.com/shipyard-platform/gitops/pull/1331) | `e86ce54f` | GCP 单机纯 systemd 声明、Fluxgate 路由与 Accounts CORS |
| `shipyard-platform/gitops` | [`#1334`](https://github.com/shipyard-platform/gitops/pull/1334) | `6fb4df4e` | `xworkmate.svc.plus` CORS 与 `accounts#435` 镜像晋级 |
| `shipyard-platform/gitops` | [`#1338`](https://github.com/shipyard-platform/gitops/pull/1338) | `0d2171b3a374fbca01cb457d302c887b24308575` | JuiceFS R2 挂载与 `litellm-rs` 拓扑声明 |
| `shipyard-platform/gitops` | [`#1339`](https://github.com/shipyard-platform/gitops/pull/1339) | `14b877abbf0ae5625a934f1822e956426b74eea7` | Vault KV v2 路径、Schema 与 No Claude ACL 策略文档 |
| `shipyard-platform/gitops` | [`#1340`](https://github.com/shipyard-platform/gitops/pull/1340) | `e9339335f4aab7f17d9e4d12595a48c2ebea4bd7` | 同步 `BRIDGE_CREDENTIAL_TOKEN_PEPPER` 并滚动 `web-saas-accounts` |
| `shipyard-platform/playbooks` | [`#1117`](https://github.com/shipyard-platform/playbooks/pull/1117) | `a08acac5965277a60e1abe5cb4c772eb633f3d9a` | 纯 systemd 角色、`ansible-pull` 定时器与 Vault 同步脚本 |
| `shipyard-platform/playbooks` | [`#1120`](https://github.com/shipyard-platform/playbooks/pull/1120) | `2a8f3f5be879cd57d22eb625c637bd470fc8c06d` | `xworkmate-juicefs` 与 `litellm-rs` systemd 模板 |
| `shipyard-kit/.github` | [`#94`](https://github.com/shipyard-kit/.github/pull/94) | `49d92c88b7666c22eec47f63175fc52e57b1450f` | `ops-ai-gateway` capability manifest 注册 |
| `shipyard-kit/portal` | [`#710`](https://github.com/shipyard-kit/portal/pull/710) | `7fff9d1f8dd8c6f056f25a8a240f4eb62334aa3e` | Portal AI Gateway 管理插件（BFF `/api/ops/ai-gateway`） |
| `shipyard-products/dsh-litellm-panel` | [`#1`](https://github.com/shipyard-products/dsh-litellm-panel/pull/1) | `49c8befcf357dd4c6c3e5c5f88c10ecaa93bd1e7` | 多租户配额适配 |
| `shipyard-products/dsh-isolated-workspaces` | [`#1`](https://github.com/shipyard-products/dsh-isolated-workspaces/pull/1) | `24c03f1be1f3378397cfa40b13d17d6399f8c8e8` | 多租户配额适配 |
| `shipyard-products/dsh-daily-backup` | [`#1`](https://github.com/shipyard-products/dsh-daily-backup/pull/1) | `35992564972c08a75fe3fb80a49d03b2825e09a0` | 多租户配额适配 |
| `shipyard-products/dsh-butler-memory` | [`#1`](https://github.com/shipyard-products/dsh-butler-memory/pull/1) | `7fa5e391b153b5b29cc550943df23235f6889183` | 多租户配额适配 |
| `shipyard-products/dsh-mcp-manager` | [`#1`](https://github.com/shipyard-products/dsh-mcp-manager/pull/1) | `dd802ec8a65ae6eff1d72121aaf27eff16305e10` | 多租户配额适配 |

## 7. 遗留跟进项

1. **生产 `accounts` DB 迁移（阻断 Bridge 接口）**：`BRIDGE_CREDENTIAL_TOKEN_PEPPER` 已随 `gitops#1340` 线上生效，但 `console.svc.plus` 的 `GET /api/ai-workspace/bridge?action=ping` 与 `GET /api/ai-workspace/sessions/namespaces` 现返回 `409 bridge_credential_unavailable: ERROR: relation "public.bridge_credentials" does not exist (SQLSTATE 42P01)`。需在生产 `accounts` 库执行 `public.bridge_credentials` 对应 schema 迁移并复测。
2. **安全轮换**：调试期间曾发生本地 stderr 意外回显，需在批准窗口内轮换 `kv/prod/accounts/runtime#INTERNAL_SERVICE_TOKEN` 并重新同步 `/etc/xworkmate/bridge.env` 及所有消费服务。
3. **补齐上游 Provider 凭据**：向 `kv/prod/services/ai-gateway/providers/openai` 与 `deepseek` 写入真实凭据后启用对应 `litellm-rs` upstream。
4. **状态外置迁移**：将 JuiceFS 元数据与 `litellm-rs` SQLite 状态数据库迁移至远端高可用 PostgreSQL。
5. **配置注释对齐**：清理 `35.213.72.132:/etc/xworkmate/litellm-rs-upstreams.yaml` 第 2 行遗留注释（目前错误写有 Bedrock 允许），使其与严格 **No Claude** 策略一致。
6. **后续收口**：视需要推送 `xworkmate-app` 本地 Reverse SSO 提交 `6dd8b42d`。
