---
title: "OIDC-First 多云统一身份架构与 ZITADEL v4 容量基线白皮书"
description: "记录 ZITADEL v4 在单节点 prod-k3s-v6（2 vCPU / 3.8 GiB RAM）上的实时资源消耗基线、Cloud Run Mode A 预晋级灰度发布策略、覆盖自托管/Cloudflare Zero Trust Access Free/多云控制台与工作负载的 OIDC-First 统一登录矩阵、/saml/v2 分阶段放行边界、shipyard-platform 三仓治理与 Vault KV v2 路径规范，以及 macOS CLI 统一集中接入（Vault OIDC CLI Hub + iam-cli 零落盘执行）方案。"
entity: open-platform
doc_type: whitepaper
lang: zh
slug: oidc-first-multicloud-iam-and-zitadel-capacity-whitepaper
translationKey: oidc-first-multicloud-iam-and-zitadel-capacity-whitepaper
status: published
updated: 2027-01-02
date: 2027-01-02
author: 潘海涛
category: reference
tags:
  - zitadel
  - oidc
  - iam
  - cloudflare-zero-trust
  - cloud-run
  - capacity-planning
  - k3s
  - vault
  - gitops
  - shipyard-platform
  - macos-cli
---

# OIDC-First 多云统一身份架构与 ZITADEL v4 容量基线白皮书

> **作者**：潘海涛  
> **适用仓库**：`shipyard-platform/gitops`、`shipyard-platform/iac_modules`、`shipyard-platform/playbooks`、`ai-workspace-xstream/XConnect-Gateway`、`shipyard-kit/knowledge`  
> **核心基线**：ZITADEL `v4.19.3`（`prod-k3s-v6` 单节点 `2 vCPU / 3.8 GiB RAM`）、Cloudflare Zero Trust Access Free（≤ 50 用户）、Cloud Run Mode A（`xworktech-canary`）、HashiCorp Vault KV v2

相关文档参见：[多云资源三档权限、IAM 与 Vault 安全集成及 Shared CMDB 技术规范白皮书](multi-cloud-iam-vault-cmdb-security-whitepaper.md)、[Shipyard 下一版规划目标白皮书：云中立 Core + Edge / Fluxgate / MCP](shipyard-next-core-edge-fluxgate-mcp-whitepaper.md)、[轻量全栈系统的特性环境、全链路泳道与渐进发布白皮书](feature-environments-traffic-lanes-k3s-whitepaper.md) 及 [控制面混合云弹性容灾与零成本流量调度架构实践](hybrid-serverless-zero-cost-failover.md)。

---

## 摘要

本文沉淀生产环境统一身份体系的四项工程事实与治理契约：

1. **容量与资源消耗基线**：ZITADEL v4 在单节点 `prod-k3s-v6`（`2 vCPU / 3.8 GiB RAM`）的实时稳态占用仅 **`29m CPU / 222Mi RAM`**，节点稳态运行稳定，真正风险集中在**滚动升级 / Canary Surge 峰值**；因此采用 **Cloud Run Mode A 预晋级验证**与可选的 **Cloudflare Workers/Pages `zitadel-login` 边缘卸载**来化解峰值 OOM 风险。
2. **OIDC-First 统一身份与集中登录架构**：人类与应用登录优先采用 **OIDC Authorization Code + PKCE (`S256`)**，机器与 CI/AI Agent 工作负载优先采用 **OIDC JWT**（Vault JWT、GCP WIF、AWS `AssumeRoleWithWebIdentity`、LiteLLM JWT），仅在平台套餐或能力受限时采用 SAML 2.0、Vault API Token 或 **Passkey + MFA** 兜底。Phase 1 在 `prod-iam-hybrid` 主动拦截 `/saml/v2`（返回 `404`）以收窄公网攻击面。
3. **`shipyard-platform` 三仓治理与 Vault KV Path 规范**：将声明式拓扑（`gitops`）、云/边缘 IaC（`iac_modules`）、主机与 Vault 运行时执行（`playbooks`）以及纯 Go 标准库二进制扩展（`XConnect-Gateway`）严格解耦，确保 **Git 零明文密钥、执行层零硬编码环境、Vault KV v2 路径端到端对齐**。
4. **macOS CLI 统一集中接入规划与实践**：以 **`vault login -method=oidc` 作为本地 CLI 认证中枢**，通过无敏感信息包装脚本 `~/.local/bin/iam-cli` 在子进程环境变量中按需注入短期 STS / GCP Token / Vault KV v2 凭据，实现全套云与平台 CLI 的**零落盘密钥执行**。

---

## 1. 容量与资源消耗基线（ZITADEL v4 on `prod-k3s-v6`）

### 1.1 工作负载实时指标与内存护栏

生产身份控制面运行于单节点 `prod-k3s-v6`（规格 `2 vCPU / 3.8 GiB RAM`）。通过对 Go 核心与独立 MIT 登录前端分别施加运行时内存上限，稳态占用收敛在 250MiB 以内：

| 工作负载 | 实时 CPU | 实时内存 | Requests (CPU / RAM) | Limits (CPU / RAM) | 运行时内存护栏 |
| --- | --- | --- | --- | --- | --- |
| `zitadel-primary` | `16m` | `115Mi` | `50m / 160Mi` | `500m / 256Mi` | `GOMEMLIMIT=200MiB` |
| `zitadel-login-primary` | `13m` | `107Mi` | `25m / 128Mi` | `300m / 256Mi` | `NODE_OPTIONS=--max-old-space-size=160` |
| **稳态合计** | **`29m`** | **`222Mi`** | **`75m / 288Mi`** | **`800m / 512Mi`** | — |

### 1.2 节点余量与升级峰值风险分析

| 节点指标 | 当前实测基线 | 风险评估 |
| --- | --- | --- |
| CPU 使用率 | `820m / 2000m`（`41%`） | 余量充足，非瓶颈项 |
| 内存使用率 | `2896Mi / ~3.8Gi`（`73%`） | 稳态安全，但无宽裕爆发空间 |
| 可用物理内存（Available RAM） | `~550Mi` | 仅容许小规模突发 |
| Swap 使用情况 | `600Mi / 1.5Gi` | 已存在一定程度换页缓冲 |
| Memory Limits 超卖比（Overcommit） | `160%` | 并发扩容或新 Pod 调度时易触发压力 |

**核心结论**：ZITADEL v4 在单节点 `prod-k3s-v6` 上的**稳态运行稳定**（合计仅占 `29m CPU / 222Mi RAM`），主要故障风险并非日常流量，而是**升级 / 滚动发布期间的 Surge 峰值**：

- 集群内并发拉起 Canary / 新副本 Pod：瞬时增加 **`+120 ~ 200Mi`** 内存；
- 升级过程执行 `setupJob`（数据库迁移与初始化）：瞬时消耗可达 **`384Mi`**；
- 在仅剩 `~550Mi` 可用物理内存且 Memory Limits 超卖 `160%` 的前提下，若同时触发多个 Pod 滚动与 `setupJob`，极易引发节点内存抖动、换页加剧乃至 `OOMKilled`。

### 1.3 缓解措施与发布策略

1. **Cloud Run Mode A 预晋级灰度门禁（首选主策略）**
   - 在将不可变镜像 Digest 晋级到 VPS / K3s `prod-k3s-v6` Pod **之前**，优先把灰度 / 金丝雀验证卸载至 **Cloud Run Mode A**（`xworktech-canary`）：
     - 弹性配置：`minScale=0, maxScale=1`，无验证流量时零常驻成本、零占用 VPS 内存；
     - 验证通过且晋级完成后，必须通过 `verify_canary_cleanup.py` 双平面清理门禁校验**零残留**：
       - **K3s / Flagger 平面**：每个 Flagger `Canary` 的 `status.phase == "Succeeded"` 且 `status.canaryWeight == 0`，对应 target `Deployment` 的 `spec.replicas == 0` 且 `status.readyReplicas == 0`；
       - **Cloud Run 平面**：受管 `canary-*` 服务（标签 `managed-by=canary-offloader`）中无匹配本次发布服务名 / SHA 的残留实例，且无超过 `ttl-expires-at` 或默认 **`90 分钟`**硬上限（`hard_ceiling_minutes`）的孤儿服务。
   - 仅当 Cloud Run Mode A 验证全绿并确认双平面零残留后，才允许通过 GitOps 晋级不可变 Digest 至 K3s 生产节点。

2. **可选远期卸载：无状态 `zitadel-login` 迁出至 Cloudflare 边缘（`-107Mi`）**
   - `zitadel-login` 基于独立 MIT 许可的 Next.js 应用（`apps/login`），仅通过 HTTP/OIDC API 与 `zitadel-primary` 通信，本身无状态。
   - 后续如单节点内存压力进一步上升，可通过 FluxGate 路由键 `cf_iam_edge` 将 `zitadel-login` 卸载至 **Cloudflare Workers / Pages**，预计可在 `prod-k3s-v6` 直接释放约 **`107Mi`** 常驻内存（并消除其 Node.js 滚动 Surge 峰值）。

```mermaid
flowchart LR
    Commit["代码合并与不可变镜像构建\n(Digest 锁定)"] --> Canary["Cloud Run Mode A 预晋级验证\nxworktech-canary (minScale=0, maxScale=1)"]
    Canary --> Gate["双平面零残留门禁\nverify_canary_cleanup.py\n(Flagger 0 副本 + 无过期 canary-* 服务)"]
    Gate -->|"PASS"| Promote["GitOps 晋级不可变 Digest\nprod-k3s-v6 (稳态 29m / 222Mi)"]
    Gate -->|"FAIL"| Block["阻断晋级并回收 Canary 资源"]
    Promote -. "可选远期卸载 (-107Mi)" .-> Edge["Cloudflare Workers / Pages\n(FluxGate cf_iam_edge)"]
```

---

## 2. OIDC-First 统一身份与集中登录架构

### 2.1 核心原则

- **人类与自托管应用（Workforce / Application）**：OIDC Authorization Code + PKCE（`S256`）绝对优先；仅在厂商于当前套餐下不提供 OIDC 时回退至 SAML 2.0。
- **工作负载与自动化（Workload / CI / AI Agent）**：优先使用无静态密钥的 OIDC JWT 联邦（Vault JWT Auth、GCP WIF、AWS `AssumeRoleWithWebIdentity`、LiteLLM JWT）；仅在厂商不支持工作负载联邦时保留受 Vault 管控的最小权限 API Token。
- **非企业版控制台禁止脆弱代理 Hack**：对于将 SSO 锁在 Enterprise 套餐上的 SaaS 管理台，明确排除于 ZITADEL 联邦之外，改用 **Passkey（WebAuthn）+ MFA + Vault 托管恢复码** 与 CI/GitOps OIDC 治理。
- **零明文密钥入库**：所有 Client Secret、签名私钥、PAT 与 API Token 均仅存放在 HashiCorp Vault。

### 2.2 全平台可行性与协议矩阵

| 分层 | 平台 / 系统 | 人类 / 应用登录协议 | 工作负载 / CI 认证协议 | 回调 URI / 集成要点 | 当前状态 / 阶段 |
| --- | --- | --- | --- | --- | --- |
| **自托管应用** | `accounts.svc.plus` | OIDC（兼 Phase 1 外部 IdP） | — | `https://accounts.svc.plus/api/auth/oauth/zitadel/callback`（作为外部 IdP 时暴露 `/.well-known/openid-configuration`、`/oauth/authorize`、`/oauth/token`、`/oauth/userinfo`） | Phase 1 |
| **自托管应用** | `console.svc.plus` | OIDC (Code + PKCE) | — | `https://console.svc.plus/api/auth/callback/zitadel` | Phase 1 |
| **自托管应用** | Grafana (`grafana.svc.plus`) | OIDC Generic OAuth | — | `https://grafana.svc.plus/login/generic_oauth`；角色映射读取 `urn:zitadel:iam:org:project:roles` | Phase 1 |
| **自托管应用** | HashiCorp Vault UI (`vault.svc.plus`) | OIDC (`auth/zitadel-oidc`) | OIDC JWT (`auth/jwt-zitadel`) | UI：`https://vault.svc.plus/ui/vault/auth/zitadel-oidc/oidc/callback`；CLI：`http://localhost:8250/oidc/callback`；角色 `zitadel-oidc-platform-admin` | Phase 1 |
| **自托管应用** | LiteLLM AI Gateway (`ai.svc.plus`) | — | OIDC JWT / PAT | JWKS：`https://iam.svc.plus/oauth/v2/keys`；经 ZITADEL Action `flattenPlatformClaims` 注入 `ai_tier`、`quota_bucket`、`roles` | Phase 1 |
| **自托管应用** | XWorkmate | OIDC (Code + PKCE) | OIDC JWT / Session | 与 `svc-plus-platform` ZITADEL Project 对齐，统一平台角色声明 | Phase 1 |
| **边缘零信任** | Cloudflare Zero Trust Access Free（≤ 50 用户） | Generic OIDC IdP | CF Access Service Tokens | 组织域名 `curly-haze-db75.cloudflareaccess.com`；回调 `https://curly-haze-db75.cloudflareaccess.com/cdn-cgi/access/callback`；保护 `xconnect-gw.svc.plus` 等自托管入口 | Phase 1 |
| **多云与 API** | Vultr | OIDC SSO | Vault API Token | `https://console.vultr.com/openid/`；API 侧尚无标准 OIDC 工作负载联邦 | Phase 2（人类）/ 持续（API） |
| **多云与 API** | GCP | Workforce OIDC | Workload OIDC（WIF） | 发行方 `https://iam.svc.plus`，JWKS `https://iam.svc.plus/oauth/v2/keys` | Phase 2 |
| **多云与 API** | AWS | SAML 2.0（IAM Identity Center） | Workload OIDC（`AssumeRoleWithWebIdentity`） | 人类端当前账户仅支持 SAML 2.0；工作负载端直接走 IAM OIDC Provider | Phase 2（Workload）/ Phase 3（SAML） |
| **多云与 API** | Linode（Akamai） | SAML 2.0 | Vault API Token | Cloud Manager 仅支持 SAML 2.0；API 走 Vault 托管 Token | Phase 3（SAML）/ 持续（API） |
| **多云与 API** | UCloud Global | SAML 2.0 | Vault API Token | IAM 子用户 SSO 仅支持 SAML 2.0；API 走 Vault 托管 Token | Phase 3（SAML）/ 持续（API） |
| **套餐受限例外** | Cloudflare Dashboard（非 Enterprise） | **Passkey + MFA + Vault 恢复码** | Scoped API Token（Vault） | Free/Standard 仅 Zero Trust *Access* 支持 Generic OIDC，Dashboard SSO 需 Enterprise | 长期治理策略 |
| **套餐受限例外** | GitHub Organization（非 Enterprise） | **Passkey + MFA** | GitHub Actions OIDC JWT | 组织 SAML/OIDC SSO 需 GitHub Enterprise Cloud；CI 禁用静态 PAT，走 OIDC JWT | 长期治理策略 |

### 2.3 关键路由安全说明：`/saml/v2` 在 Phase 1 主动阻断（`404`）

在 `prod-iam-hybrid` 边缘路由契约中，Phase 1 **明确拦截 `/saml/v2` 路径并返回 `404`**。这一设计有两层工程意图：

1. **最小化攻击面**：避免在尚未完成 SAML 2.0 证书轮转、Metadata 审计与租户白名单收敛前，将 SAML XML 解析与断言端点暴露于公网；
2. **不阻塞 OIDC-First 主链路**：所有 Phase 1 与 Phase 2 的 OIDC 应用、Cloudflare Zero Trust Access Free、Vault OIDC/JWT、LiteLLM、Vultr OIDC 与 GCP/AWS Workload OIDC 均仅依赖 `/oauth/v2/*` 与 `/oidc/v1/*`，无需开放 `/saml/v2`。

SAML 2.0 云控制台（AWS IAM Identity Center、Linode Cloud Manager、UCloud Global）严格等待 Phase 3 显式放行 `/saml/v2` 路由后再行启用。

### 2.4 三阶段落地路线图

```mermaid
flowchart LR
    P1["Phase 1：纯 OIDC 核心闭环\n• accounts.svc.plus 外部 IdP 灰度\n• console / grafana / vault / LiteLLM\n• Cloudflare Zero Trust Access Free\n• XConnect-Gateway CF Access 扩展\n• /saml/v2 保持 404 拦截"]
    P2["Phase 2：多云 OIDC 与工作负载联邦\n• Vultr Workforce OIDC\n• GCP Workforce + Workload OIDC (WIF)\n• AWS Workload OIDC\n  (AssumeRoleWithWebIdentity)"]
    P3["Phase 3：按需开放 SAML 与长尾治理\n• 显式放行 prod-iam-hybrid /saml/v2\n• 接入 AWS / Linode / UCloud SAML\n• 维持 CF Dashboard / GitHub\n  Passkey + MFA + Vault/OIDC 治理"]
    P1 --> P2 --> P3
```

- **Phase 1（纯 OIDC 核心闭环）**：
  - 在 ZITADEL 启用 `DefaultInstance.LoginPolicy.AllowExternalIdp: true`，将 `accounts.svc.plus` 挂载为外部 Generic OIDC IdP，按 fail-closed 规则仅放行灰度范围（`admin@svc.plus`、`@svc.plus` 或内部管理角色）；
  - 接通 `accounts`、`console`、`grafana`、`vault`（`auth/zitadel-oidc` + `auth/jwt-zitadel`）与 LiteLLM（`ai.svc.plus`）；
  - 启用 Cloudflare Zero Trust Access Free（`curly-haze-db75.cloudflareaccess.com`）Generic OIDC IdP 与 `xconnect-gateway-prod` Access 应用及 Service Token；
  - 实网冒烟关注项：确认 ZITADEL `v4.19.3` 接受 `accounts.svc.plus/.well-known/jwks.json` 的 `EdDSA`（Ed25519）签名 `id_token`；如开启 `is_auto_creation=true` 且无前置 Action，需评估补齐 `given_name` / `family_name` 声明。
- **Phase 2（多云 OIDC 与工作负载联邦）**：
  - 接入 Vultr 控制台 OIDC SSO（`https://console.vultr.com/openid/`）；
  - 接入 GCP Workforce Identity Federation 与 Workload Identity Federation（免密钥 CI/自动化）；
  - 接入 AWS IAM OIDC Identity Provider 与 `sts:AssumeRoleWithWebIdentity` 信任策略。
- **Phase 3（可选 SAML 放行与长尾治理）**：
  - 仅在审计与证书托管就绪后，在 `prod-iam-hybrid` 显式放行 `/saml/v2`；
  - 接入 AWS IAM Identity Center、Linode（Akamai）与 UCloud Global 的 SAML 2.0 控制台 SSO；
  - 持续以 Passkey + MFA + Vault 恢复码 + GitHub Actions OIDC JWT 治理非企业版 SaaS 控制台。

---

## 3. `shipyard-platform` 三仓治理与 Vault KV Path 规范

所有 OIDC-First IAM 与 Cloudflare Zero Trust Access 配置严格遵守**所有权分离原则**——明文拓扑声明、基础设施即代码、主机运行时执行与二进制能力彼此隔离，禁止跨层混写。

### 3.1 四仓职责边界表

| 仓库 | 权威职责 | 关键文件 / 模块 | 明确禁止事项 |
| --- | --- | --- | --- |
| `shipyard-platform/gitops` | 纯明文期望状态声明与非敏感 Vault KV 路径引用 | `resources/svc.plus/prod/iam/identity-integrations.yaml`<br>`resources/svc.plus/prod/cloudflare/zero-trust-access.yaml`<br>`security/vault/roles/*.yaml` | 严禁写入任何密钥、Token、私钥或 Terraform/Ansible 执行代码 |
| `shipyard-platform/iac_modules` | 云与边缘资源 Terraform/OpenTofu 模块（Cloudflare Zero Trust Access Free Generic OIDC IdP、Access Apps、Policies、Service Tokens） | `terraform-hcl-standard/modules/cloudflare-zero-trust-access-oidc/`（`cloudflare ~> 5.0`）<br>`scripts/pipeline/cloudflare-zero-trust-access.py`（离线校验与非敏感 tfvars 导出） | 严禁硬编码环境名、域名、Account ID 或默认值密钥；敏感输出严格隔离于 `sensitive = true` |
| `shipyard-platform/playbooks` | 主机 / 运行时执行与 Vault Auth Mount/Role 对账 | `deploy_xconnect_gateway.yml` / `roles/vhosts/xconnect_gateway/`（`0600` `cf-access.env`、`no_log: true`，绝不写入 `state.json`）<br>`roles/vhosts/vault_config_executor/`（`oidc_jwt_auth` 支持 `zitadel-oidc` / `jwt-zitadel`）<br>`roles/vhosts/vault_zitadel_bootstrap/files/setup-vault-zitadel.sh` | 严禁在默认变量中硬编码生产域名或 Vault 路径；严禁在日志/stdout 输出密钥或接受内联明文 secret |
| `ai-workspace-xstream/XConnect-Gateway` | 纯 Go 标准库二进制能力扩展（不改动 `go.mod`） | `internal/cfaccess`（出站 Service Token `WrapRoundTripper` 仅允许 HTTPS 目标主机并在降级/跨域重定向时剥离请求头；入站 RS256 JWKS 中间件与 fail-closed `401`）<br>`internal/gateway`、`internal/relay/http.go`、`cmd/xconnect-gateway` | 严禁硬编码域名/账号/密钥；严禁将 `CF-Access-Client-Secret` 落盘至 `state.json` |

### 3.2 规范化 Vault KV v2 路径表（仅含路径与键名模板，零密钥值）

| 用途 / 消费方 | Vault KV v2 路径（API / ESO / Playbooks） | 期望密钥键名（仅键名，不入库） | 对齐仓库 |
| --- | --- | --- | --- |
| Cloudflare Zero Trust Access Generic OIDC IdP（`iam.svc.plus`） | `kv/data/iam/prod/cloudflare-access/workforce` | `client_id`、`client_secret` | `gitops`、`iac_modules` |
| XConnect-Gateway Cloudflare Access Service Token | `kv/data/prod/xconnect-gateway/cf-access` | `CF_ACCESS_CLIENT_ID`、`CF_ACCESS_CLIENT_SECRET` | `gitops`、`iac_modules`、`playbooks`、`XConnect-Gateway` |
| Vault Workforce OIDC（`auth/zitadel-oidc`） | `kv/data/iam/prod/vault/workforce/workforce` | `client_id`、`client_secret` | `gitops`、`playbooks` |
| ZITADEL 运行时核心凭据 | `kv/data/prod/iam/runtime` | 仅运行时通过 ESO / Ansible 读取（不在 Git 登记明文值） | `gitops`、`playbooks` |

> **说明**：`resources/svc.plus/prod/iam/identity-integrations.yaml` 中记录的是逻辑引用（如 `kv/iam/prod/vault/workforce/workforce`、`kv/iam/prod/cloudflare-access/workforce/workforce`），而 Terraform KV v2 读取、ESO 与 Ansible `vault_config_executor` / `cf_access.yml` 均统一使用标准 KV v2 数据平面前缀 `kv/data/...`。所有密钥值**仅**在 Vault 中写入与轮转，严禁出现在 Git 提交、PR 描述、Ansible stdout 或知识库文档中。

### 3.3 上线前已知对账项（非阻塞 follow-up）

1. **`web-saas-prod` 环境变量与特性开关接线**：在 `gitops/services/prod-k3s-v6/web-saas-prod/` 中补齐 `ZITADEL_*`、`FLAGD_OFREP_URL` 与 `OIDC_PROVIDER_*` 注入，并同步切换特性开关后端配置；
2. **ZITADEL Generic OIDC 实网冒烟**：验证 `v4.19.3` 对 `accounts.svc.plus` 所签发 `EdDSA` `id_token` 的兼容性，并确认 `is_auto_creation=true` 下 `given_name` / `family_name` 映射；
3. **PROD Grafana 与 Vault ESO 漂移收敛**：对齐 Grafana `root_url`（`https://grafana.svc.plus/login/generic_oauth`）及 Vault `prod-k3s-v6-web-saas-secrets-reader`、`prod-k3s-v6-grafana-admin-reader` 策略声明；
4. **控制面收尾操作**：在 ZITADEL Console 完成应用与 Action（`flattenPlatformClaims`）配置，向 Vault 预置上述 KV v2 键名对应密钥后执行 `iac_modules` 与 `playbooks` 对账。

---

## 4. macOS CLI 统一集中接入规划与实践

面向运维与开发者的 macOS 工作站，统一 CLI 认证以 **Vault OIDC CLI Hub** 为唯一人类登录入口，避免在 `~/.zshrc`、`~/.aws/credentials`、明文 `.env` 或本地脚本中长期沉淀静态 Token/密钥。

### 4.1 工作流架构：`vault login -method=oidc` 中枢 + `iam-cli` 零落盘执行

```mermaid
flowchart LR
    Dev["macOS 开发者 / 运维"] --> Login["iam-cli login\nvault login -method=oidc\n-path=zitadel-oidc role=zitadel-oidc-platform-admin\n(回调 http://localhost:8250/oidc/callback)"]
    Login --> IdP["ZITADEL (https://iam.svc.plus)\nOIDC Code + PKCE"]
    IdP --> Vault["HashiCorp Vault\n(https://vault.svc.plus)"]
    Vault --> Exec["iam-cli exec <provider> -- <cmd...>\n仅向子进程环境变量注入短期凭据\n(零落盘 · 不回显 Secret)"]
    Exec --> CLIs["目标 CLI 执行\nvault / gcloud / aws / kubectl / terraform\ncf / wrangler / gh / linode-cli / vultr-cli / ucloud"]
    Dev --> CFLogin["iam-cli cf-login <hostname>\ncloudflared access login https://<hostname>"]
    CFLogin --> CFAccess["Cloudflare Zero Trust Access Free\ncurly-haze-db75.cloudflareaccess.com"]
```

- **包装入口**：由 Ansible 渲染的非敏感可执行脚本 `~/.local/bin/iam-cli`（权限 `0755`），支持四个标准子命令：
  - `iam-cli login`：触发 `vault login -method=oidc -path=<mount> role=<role>`（通过 `http://localhost:8250/oidc/callback` 完成本地浏览器 OIDC 登录）；
  - `iam-cli exec <provider> -- <cmd...>`：按 `<provider>` 动态从 Vault 读取短期 STS / GCP Token 或 KV v2 凭据，**仅注入到当前子进程环境变量**，命令退出即销毁，绝不写入 `~/.zshrc`、`~/.aws/credentials` 或磁盘，绝不回显 Secret 值；
  - `iam-cli cf-login <hostname>`：调用 `cloudflared access login https://<hostname>`，借助 Cloudflare Zero Trust Access Free 的 ZITADEL Generic OIDC IdP 完成边缘访问鉴权；
  - `iam-cli status`：检查本机 CLI 安装清单与 Vault Token TTL，严禁打印 Token 原文。

### 4.2 macOS 工作站 CLI 清单与逐项认证矩阵

**已安装（实测基线）**：`vault`、`gcloud`、`aws`、`gh`、`kubectl`、`helm`、`flux`、`terraform`、`ansible`、`wrangler`、`cf`、`linode-cli`  
**可选（Homebrew 按需安装）**：`cloudflared`、`vultr-cli`、`ucloud`

| CLI 工具 | 本机状态 | 推荐认证模式 | 凭据 / 会话来源（零明文入库） | 备注 |
| --- | --- | --- | --- | --- |
| `vault` | 已安装 | OIDC CLI 登录（认证中枢） | `https://vault.svc.plus`（`auth/zitadel-oidc`，角色 `zitadel-oidc-platform-admin`） | 回调 `http://localhost:8250/oidc/callback` |
| `gcloud` | 已安装 | Workforce OIDC / Vault 短期 Token | `iam-cli exec gcloud -- ...`（WIF 或 Vault GCP Secrets 短期 Token） | 可与 Phase 2 GCP WIF 无缝衔接 |
| `aws` | 已安装 | Vault STS / OIDC 联邦 | `iam-cli exec aws -- ...`（临时 `AWS_ACCESS_KEY_ID`/`SECRET`/`SESSION_TOKEN`） | 禁止写入静态 `~/.aws/credentials` |
| `cf` / `wrangler` | 已安装 | Vault API Token（作用域最小化） | `iam-cli exec cloudflare -- ...`（`kv/data/CICD/prod/cloudflare`） | 仅子进程环境变量注入 |
| `cloudflared` | 可选（Brew） | Cloudflare Zero Trust Access OIDC | `iam-cli cf-login <hostname>`（`curly-haze-db75.cloudflareaccess.com`） | 依赖 `iac_modules` 暴露 CLI 兼容应用参数 |
| `gh` | 已安装 | Passkey + MFA（人工）/ OIDC（CI） | 本机 Keychain 短期会话或 `iam-cli exec`；CI 使用 GitHub Actions OIDC JWT | 非 Enterprise 版禁用静默代理 Hack |
| `kubectl` / `helm` / `flux` | 已安装 | OIDC / 短期 Kubeconfig 或 Zero Trust 入口 | 通过受控入口与 Vault 管理的短期凭据执行 | 不向 Git 提交集群凭据 |
| `linode-cli` | 已安装 | Vault API Token | `iam-cli exec linode -- ...`（`kv/data/CICD/prod/akamai-cloud/linode`） | 控制台 SSO 等待 Phase 3 SAML |
| `vultr-cli` | 可选（Brew） | Vault API Token | `iam-cli exec vultr -- ...`（`kv/data/CICD/prod/vultr`） | 控制台 SSO 走 Phase 2 OIDC |
| `ucloud` | 可选（Brew） | Vault API Token | `iam-cli exec ucloud -- ...`（`kv/data/CICD/prod/ucloud/project`） | 控制台 SSO 等待 Phase 3 SAML |
| `terraform` | 已安装 | Vault 动态凭据 / 短期子进程 Env | `iam-cli exec <cloud> -- terraform ...` | 严禁将凭据写入 `.tfvars` 或 state |
| `ansible` | 已安装 | Vault Runtime 查找（`no_log: true`） | 运行时从 Vault KV v2 读取，渲染 `0600` 目标文件 | 严禁 stdout 输出 Secret |

### 4.3 `shipyard-platform` 三仓所有权映射（macOS CLI 增量）

| 仓库 | macOS CLI 对应职责 | 关键产物 | 边界约束 |
| --- | --- | --- | --- |
| `shipyard-platform/gitops` | 纯明文 CLI Profile 声明与 Vault KV/STS 路径引用 | `resources/svc.plus/prod/iam/macos-cli-profiles.yaml`、`docs/iam-oidc-unification.md`（Section 9） | 零密钥、零执行脚本 |
| `shipyard-platform/iac_modules` | Cloudflare Zero Trust Access 应用对 `cloudflared access login` 的 CLI 兼容性参数 | `terraform-hcl-standard/modules/cloudflare-zero-trust-access-oidc/`（`auto_redirect_to_identity`、`session_duration`、`app_launcher_visible`） | 零硬编码生产域名/账号/密钥 |
| `shipyard-platform/playbooks` | macOS 工作站引导与 `~/.local/bin/iam-cli` 包装脚本渲染 | `bootstrap_macos_iam_cli.yml`、`roles/workstation/macos_iam_cli/` | 默认变量不含生产域名与 Vault 路径；零落盘密钥 |
