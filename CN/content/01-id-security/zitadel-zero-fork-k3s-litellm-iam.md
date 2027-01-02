---
title: ZITADEL v4 零分叉实战：内核裁剪、FluxGate 边缘代理与 LiteLLM 多云 IAM 接入指南
description: 面向工程团队的实操指南：在不分叉 AGPL-3.0 核心的前提下完成 ZITADEL v4.19.3 内核裁剪与 256MiB 内存收敛、切换 FluxGate（Rust/Pingora）边缘代理、通过 flattenPlatformClaims 串联 Vault OIDC/JWT 与 LiteLLM Phase 1 多云模型池，并在 K3s SIT/PROD 中以 Flagger 安全交付。
date: 2027-01-02
author: 潘海涛
cover: /content/01-id-security/assets/cover-sso-zitadel-keycloak-dex.webp
entity: open-platform
doc_type: blog
lang: zh
translationKey: zitadel-zero-fork-k3s-litellm-iam
status: published
tags:
  - ZITADEL
  - FluxGate
  - LiteLLM
  - Vault
  - OIDC
  - K3s
  - Multi-Cloud-IAM
---

# ZITADEL v4 零分叉实战：内核裁剪、FluxGate 边缘代理与 LiteLLM 多云 IAM 接入指南

在《[云中立 SSO 选型与落地：ZITADEL、Keycloak 与 Dex 工程对比](/blogs/01-id-security/sso-selection-zitadel-keycloak-dex/)》中，我们确定了以 Go 单二进制多租户 IAM **ZITADEL** 作为平台核心身份底座。进入生产交付阶段后，团队必须同时回答三个工程问题：

1. 如何避免触发 **AGPL-3.0** 源码传染，同时保留登录 UI 定制灵活性？
2. 如何在 2C4G 主机或共享 K3s 上把 ZITADEL Core + Login UI 双容器压进 **各 256MiB** 内存？
3. 如何让 ZITADEL JWT 直接驱动 **Vault 动态云凭据**与 **LiteLLM 多云模型池**，不在 Git 中留下任何静态 AK/SK 或 API Key？

本文提炼自生产级规范白皮书《[ZITADEL v4 零分叉内核、FluxGate 边缘代理与 LiteLLM 多云 IAM 统一架构白皮书](/docs/whitepapers/zitadel-fluxgate-litellm-multicloud-iam-whitepaper/)》，给出可直接落地的配置要点与交付清单。

## 一、零分叉边界与内存收敛

- **不 fork Go 核心**：直接消费官方不可变镜像 `ghcr.io/zitadel/zitadel:v4.19.3`；所有自定义能力收敛在外部（`config.yaml`、Action JS、FluxGate、Vault）。
- **独立部署 MIT `apps/login`**：登录 UI（`ghcr.io/zitadel/zitadel-login:v4.19.3`）作为独立容器运行，通过标准 API 交互，也可卸载至 Cloudflare Pages/Worker 降低 VPS 负载。
- **核心裁剪清单**：关闭 `ServicePing`、`Telemetry`、`Quotas.Access`、`Quotas.Execution`、`LogStore.Execution.Stdout`；将 `Projections.RequeueEvery` 调至 `5m`、`MaxParallelTriggers: 2`、`AuditLogRetention: 720h`，PostgreSQL 连接池限制为 `MaxOpenConns: 8 / MaxIdleConns: 2`。
- **双层内存上限**：`zitadel` 设置 `GOMEMLIMIT=200MiB` + `mem_limit: 256m`；`login` 设置 `NODE_OPTIONS=--max-old-space-size=160` + `NEXT_TELEMETRY_DISABLED=1` + `mem_limit: 256m`。
- **实算资源预算（`iam.svc.plus`）**：K8s 稳态 **~250–340 MiB RAM / ~0.03–0.07 vCPU**（聚合 `requests` `75m / 288Mi`、`limits` `800m / 512Mi`）；共享 PostgreSQL 增量 **~30–50 MiB RAM**；含 PG 增量的稳态总占用 **~280–390 MiB RAM**；Flagger 金丝雀发布峰值 **~650–800 MiB RAM**。

## 二、切换 FluxGate（Rust / Pingora）边缘代理

通过 Playbooks 变量 `zitadel_edge_proxy: fluxgate` 切换（保留 `caddy` 一键回退），利用 FluxGate 新增的三项兼容能力收口暴露面：

- `encode zstd gzip`：协商下行压缩，自动跳过 SSE / h2c / gRPC 流式响应。
- `remote_ip 127.0.0.1/8 10.0.0.0/8 100.64.0.0/10`：将 `/ui/console*`、`/admin/v1*`、`/management/v1*`、`/system/v1*`、`/zitadel.*` 锁定在内网与 XConnect 覆盖网。
- `reverse_proxy { header_up ... }` + `hybrid_proxy`：将 `/.well-known/*`、`/oauth/v2/*`、`/oidc/v1/*` 经 h2c 代理至 `127.0.0.1:19080`；将 `/ui/v2/login*` 卸载至 Cloudflare Pages/Worker（`weight 100`）并保留 VPS `127.0.0.1:19081` 作为 fallback；封禁 `/saml/v2*`、`/scim/v2*`、`/openapi*`、`/debug/*`（404）。

重载前务必执行离线严格校验：

```bash
fluxgate validate --strict-gitops --offline --config /etc/fluxgate/Fluxgatefile
fluxgate reload
```

## 三、ZITADEL → Vault → LiteLLM 零静态密钥链路

1. **ZITADEL Action `flattenPlatformClaims`**：把嵌套项目角色与元数据拍平为顶层 Claim：`actor_type`（`human`/`machine`）、`roles`、`ai_tier`、`quota_bucket`。
2. **Vault 联邦角色（纯 YAML 声明，零 `.hcl`/`.json`）**：
   - `zitadel-oidc-platform-admin`（人类，TTL `1h/4h`，prod 只读禁删）
   - `zitadel-jwt-multicloud-iam-agent`（机器 `ops:agent`，batch TTL `15m/20m`，签发 `aws/sts/multicloud-readonly` 与 `gcp/token/multicloud-readonly`）
   - `zitadel-jwt-finops-readonly-agent`（机器 `finops:readonly`，batch TTL `15m/20m`，签发 `aws/sts/finops-readonly` 与 `gcp/token/finops-readonly`）
3. **LiteLLM Phase 1（无状态 JWT + 多云模型池）**：开启 `enable_jwt_auth: true`，映射 `team_id_jwt_field: "ai_tier"`、`end_user_id_jwt_field: "quota_bucket"`、`user_id_jwt_field: "sub"`，通过 `kv/data/<env>/ai-pool/{runtime,google-ai-pro,codex-enterprise,multicloud}` + ESO 注入环境变量，统一调度 3x Google AI Pro、Codex Enterprise、AWS Bedrock（STS OIDC）、GCP Vertex（WIF）、Aliyun DashScope 与 DeepSeek。
4. **个人消费级云账号保护**：无企业 SSO 的个人云订阅强制开启 **Passkey + TOTP**，恢复码仅进加密离线 Vault，向平台侧只输出受限 API Key。

## 四、K3s 交付与升级护栏 Checklist

- [ ] `iam.svc.plus`（`releaseName: zitadel`）作为**独立 Flux `HelmRelease`** 运行在隔离命名空间与独立 `GitRepository` 中，与 `vault-prod`、`postgresql-prod`、`web-saas` 生命周期解耦；`standalone/zitadel` `v0.1.0`、`open-platform` `v1.7.0`（`vault-zitadel` `v1.2.0` / `ai-gateway` `v1.1.0`）与官方 ZITADEL Chart `10.5.0` 通过 `helm lint`。
- [ ] `sit-k3s-v6`（`suspend: false`）率先完成 OIDC 登录、Action Claim、Vault STS 签发与 LiteLLM `/v1/chat/completions` 验收。
- [ ] `prod-k3s-v6` 在 SIT 绿灯前保持 **`suspend: true`**，且 LiteLLM Secret 挂载为 `optional: false`。
- [ ] 无 Schema 变更走 Flagger Canary（`traefik-error-rate`）；任何 EventStore / PostgreSQL Schema 升级必须先完成备份与隔离恢复演练，再受控执行 `initJob` / `setupJob`。

## 延伸阅读

- [ZITADEL v4 零分叉内核、FluxGate 边缘代理与 LiteLLM 多云 IAM 统一架构白皮书](/docs/whitepapers/zitadel-fluxgate-litellm-multicloud-iam-whitepaper/)
- [多云资源三档权限、IAM 与 Vault 安全集成及 Shared CMDB 白皮书](/docs/whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper/)
- [Vault 凭据治理与动态密钥实践](/blogs/01-id-security/vault-credential-governance-dynamic-secrets/)
