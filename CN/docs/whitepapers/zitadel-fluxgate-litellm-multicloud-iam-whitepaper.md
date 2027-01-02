---
title: ZITADEL v4 零分叉内核、FluxGate 边缘代理与 LiteLLM 多云 IAM 统一架构白皮书
description: 定义面向自托管与 K3s 混合部署的云中立统一身份、边缘代理与 AI 网关架构：ZITADEL v4.19.3 零分叉与 AGPL-3.0 合规边界、内核裁剪与 256MiB 内存收敛、FluxGate（Rust/Pingora）边缘卸载与 CIDR 访问控制、Helm/Flux/Flagger 渐进式交付与 DB 升级护栏、ZITADEL→Vault→LiteLLM JWT 联邦及三层（身份/凭据/CMDB）安全边界。
entity: open-platform
doc_type: whitepaper
lang: zh
slug: zitadel-fluxgate-litellm-multicloud-iam-whitepaper
translationKey: zitadel-fluxgate-litellm-multicloud-iam-whitepaper
status: published
updated: 2027-01-02
date: 2027-01-02
author: 潘海涛
category: reference
tags:
  - zitadel
  - agpl-3.0
  - fluxgate
  - pingora
  - litellm
  - vault
  - oidc
  - jwt
  - k3s
  - flagger
  - multi-cloud-iam
---

# ZITADEL v4 零分叉内核、FluxGate 边缘代理与 LiteLLM 多云 IAM 统一架构白皮书

> **作者**：潘海涛  
> **适用仓库**：`fluxgate`、`playbooks`、`gitops`、`artifacts`（`open-platform` Helm Chart）、`knowledge`  
> **核心基线**：ZITADEL `v4.19.3`（官方 Chart `10.5.0`）、LiteLLM `main-v1.65.0-stable`、FluxGate（Rust / Pingora）、`open-platform` Chart `v1.7.0`（`vault-zitadel` `v1.2.0` / `ai-gateway` `v1.1.0`）与独立 Chart `standalone/zitadel` `v0.1.0`（`iam.svc.plus` 独立 `HelmRelease`）

相关文档参见 [多云资源三档权限、IAM 与 Vault 安全集成及 Shared CMDB 白皮书](multi-cloud-iam-vault-cmdb-security-whitepaper.md)、[Shipyard Core + Edge / Fluxgate / MCP 白皮书](shipyard-next-core-edge-fluxgate-mcp-whitepaper.md) 及 [ZITADEL 零分叉内核与 LiteLLM IAM 实战指南](/blogs/01-id-security/zitadel-zero-fork-k3s-litellm-iam/)。

---

## 摘要与总体拓扑

在多产品 SaaS、自动化 Agent 与多云 AI 模型池并行的场景下，身份控制面需要同时满足四项硬约束：**开源许可零污染**、**2C4G/轻量 K3s 可控内存**、**公网暴露面最小化与边缘卸载**、以及 **零静态 AK/SK 的跨云联邦**。

本白皮书定义一套从边缘到 AI 推理网关的端到端架构：以**零分叉 ZITADEL v4.19.3** 作为人类与机器统一身份源，通过 **FluxGate（Rust/Pingora）** 承接 TLS、压缩、`remote_ip` CIDR 守卫与 Cloudflare Pages/Worker 前端卸载，经 **HashiCorp Vault** 的 OIDC/JWT 联邦签发短期 AWS STS / GCP WIF 凭据，最终以无状态 JWT 驱动 **LiteLLM Phase 1** 统一调度多云模型池。

```mermaid
flowchart TB
    subgraph Clients["访问主体"]
        Human["人类管理员 / 开发者\n(Passkey / TOTP)"]
        Machine["自动化 Agent / FinOps\n(ZITADEL Machine JWT)"]
        AIClient["AI 客户端 / 工作台\n(/v1/* Bearer JWT)"]
    end

    subgraph Edge["FluxGate 边缘层 (Rust / Pingora)"]
        FG["FluxGate\nencode zstd gzip · remote_ip · header_up"]
        CF["CF Pages / Worker\n(纯前端 Login UI 卸载, weight 100)"]
        VPS["VPS 回退源\n127.0.0.1:19081 (role fallback)"]
    end

    subgraph IAM["身份层 (ZITADEL v4.19.3 零分叉)"]
        ZCore["zitadel-core (h2c :8080 / :19080)\nGOMEMLIMIT=200MiB · mem_limit 256m"]
        ZLogin["zitadel-login (MIT apps/login)\nNODE_OPTIONS=160MB · mem_limit 256m"]
        ZAction["Action: flattenPlatformClaims\nactor_type · roles · ai_tier · quota_bucket"]
        ZCore --> ZAction
    end

    subgraph Secrets["凭据层 (HashiCorp Vault)"]
        VAuth["OIDC / JWT Auth Roles\nzitadel-oidc-platform-admin\nzitadel-jwt-multicloud-iam-agent\nzitadel-jwt-finops-readonly-agent"]
        VKV["KV v2 密钥库\nkv/data/{sit,prod}/iam/runtime\nkv/data/{sit,prod}/ai-pool/*"]
        VBroker["动态凭据引擎\nAWS STS / GCP Token"]
        ESO["External Secrets Operator\n(K8s Workload Identity)"]
    end

    subgraph AIGW["AI 网关层 (LiteLLM Phase 1)"]
        LLM["LiteLLM :4000\nenable_jwt_auth: true\nleast-busy + cooldown"]
        Pool["多云模型池\n3x Google AI Pro · Codex Enterprise\nAWS Bedrock · GCP Vertex · Aliyun · DeepSeek"]
        LLM --> Pool
    end

    subgraph CMDB["资产与期望状态层"]
        GitOps["GitOps YAML 唯一事实源\nFlux · HelmRelease · Flagger Canary\nShared CMDB 对账"]
    end

    Human --> FG
    Machine --> FG
    AIClient --> FG
    FG -->|"@login_static / @login_app"| CF
    FG -. "回退" .-> VPS
    FG -->|"@oidc_public (h2c)"| ZCore
    FG -->|"@admin_allowed (remote_ip)"| ZCore
    FG -->|"/v1/*"| LLM

    ZCore -->|"JWT / JWKS"| VAuth
    ZCore -->|"JWKS /oauth/v2/keys"| LLM
    VAuth --> VKV
    VAuth --> VBroker
    VKV --> ESO
    ESO --> ZCore
    ESO --> LLM
    GitOps -. "声明式治理与审计" .-> IAM
    GitOps -. "声明式治理与审计" .-> Secrets
    GitOps -. "声明式治理与审计" .-> AIGW
```

---

## 1. ZITADEL v4 源码级分析与 AGPL-3.0 合规边界

### 1.1 为什么坚持零分叉（Zero-Fork）

ZITADEL v4 核心服务端（`ghcr.io/zitadel/zitadel`）采用 **AGPL-3.0** 许可证，其第 13 条明确规定：当用户通过网络与**经过修改的 AGPL-3.0 作品**交互时，部署方必须向这些网络用户提供该修改版本的完整对应源码。

与之相对，ZITADEL v4 将面向用户的登录前端 `apps/login`（`ghcr.io/zitadel/zitadel-login`，Next.js 应用）拆分为独立进程与独立容器镜像，其以 **MIT** 许可发布并通过标准 Session / OIDC API 与核心通信。

| 方案对比 | 核心服务端修改 | 许可证传播风险 | 升级与安全维护成本 | 平台决策 |
| --- | --- | --- | --- | --- |
| 分叉 Go 核心 (`fork`) | 修改 EventStore / API / Console 源码 | **高**：触发 AGPL-3.0 第 13 条，需向公网用户开放修改后源码 | 高：每次上游 v4.x 安全补丁都需解决冲突 | **禁止** |
| 零分叉官方镜像 + `config.yaml` 裁剪 | 不修改源码，仅消费官方不可变 digest | **极低**：仅通过标准 OIDC/JWT/gRPC 协议边界对接，不污染闭源业务 | 低：跟随官方 Chart 与 digest 平滑升级 | **采用** |
| 独立部署 `apps/login`（MIT） | 仅在独立前端容器内定制登录体验或卸载至 CF Pages | **无传染**：独立 MIT 前端通过 HTTP API 调用核心 | 低：可独立扩缩容与边缘静态化 | **采用** |

### 1.2 源码级不可变镜像基线

生产与 SIT 环境均锁定官方 GHCR 不可变摘要（public image digest，不含任何凭据）：

| 组件 | 镜像仓库与摘要 |
| --- | --- |
| ZITADEL Core | `ghcr.io/zitadel/zitadel:v4.19.3@sha256:d8430210beea5319bce553a0e6ff77167e30633535c3e072938c6b675f3c115e` |
| ZITADEL Login v2 | `ghcr.io/zitadel/zitadel-login:v4.19.3@sha256:f4fb0eb8acb474e8abba0698dfb69b8b67e0856f5cda9e787c2c67b8205976f3` |
| LiteLLM Phase 1 | `ghcr.io/berriai/litellm:main-v1.65.0-stable@sha256:d781cd3d736b1bd34f9964ebc491a9f91fb8fa140f35d4e6b4176c19dd2b306b` |

所有自定义租户声明、JWT 字段扁平化（`flattenPlatformClaims`）、路由收敛与观测均在核心**外部**（Action JS、FluxGate 配置、Vault 策略、Helm values）完成，严格守住零分叉边界。

---

## 2. `config.yaml` 内核裁剪与容器内存边界

默认配置的 ZITADEL 面向高并发企业级集群，开启了遥测、配额计量、高频投影轮询与较大数据库连接池，在 2C4G 主机或共享 K3s 节点上容易造成内存抖动与无谓的 PG 连接占用。

### 2.1 零分叉 `config.yaml` 裁剪参数表

以下参数同步落地于 `playbooks/roles/docker/zitadel/templates/config.yaml.j2`、`gitops/services/{sit,prod}-k3s-v6/iam-{sit,prod}/helmrelease.yaml` 与 `artifacts/oci/charts/open-platform/charts/vault-zitadel`：

| 配置路径 | 取值 | 裁剪收益与工程理由 |
| --- | --- | --- |
| `ServicePing.Enabled` | `false` | 关闭周期性外部遥测上报，减少出站请求与隐私暴露 |
| `Telemetry.Enabled` | `false` | 关闭默认内置 OpenTelemetry 推送，交由统一观测链路托管 |
| `Quotas.Access.Enabled` | `false` | 关闭核心层访问配额计量写入；AI 配额统一收口至 LiteLLM |
| `Quotas.Execution.Enabled` | `false` | 关闭 Action 执行配额表写入，减轻 EventStore 与 PG 写放大 |
| `LogStore.Execution.Stdout.Enabled` | `false` | 关闭冗长的执行日志标准输出，降低容器日志 IO 与磁盘占用 |
| `Projections.RequeueEvery` | `5m` | 降低后台投影空转重排频率，减少 CPU 与 DB 轮询开销 |
| `Projections.MaxParallelTriggers` | `2` | 限制并发投影触发器数量，避免冷启动瞬间尖峰打满内存 |
| `DefaultInstance.Limits.AuditLogRetention` | `720h` | 审计日志默认保留 30 天（长期审计归档交由独立观测存储） |
| `Database.Postgres.MaxOpenConns` | `8` | 限制最大打开连接数，保护共享 PostgreSQL 实例 |
| `Database.Postgres.MaxIdleConns` | `2` | 仅保留少量热连接，降低 idle 后端进程内存 |
| `Database.Postgres.MaxConnLifetime` | `30m` | 定期轮转连接，防止长时间连接内存碎片与僵死 |
| `Database.Postgres.MaxConnIdleTime` | `2m` | 快速回收空闲连接 |

### 2.2 Compose 与 K3s 内存硬边界

为了防止 Go 运行时或 Node.js V8 堆在接近 cgroup 上限时触发 OOMKill，必须同时设置**语言运行时软上限**与**容器 cgroup 硬上限**：

| 运行时 | 组件 | 运行时软上限环境变量 | 容器 / Pod 资源边界 |
| --- | --- | --- | --- |
| Docker Compose (`compose/zitadel/docker-compose.yml`) | `zitadel` | `GOMEMLIMIT=200MiB` | `mem_limit: 256m`, `memswap_limit: 256m` |
| Docker Compose (`compose/zitadel/docker-compose.yml`) | `login` | `NODE_OPTIONS=--max-old-space-size=160`, `NEXT_TELEMETRY_DISABLED=1` | `mem_limit: 256m`, `memswap_limit: 256m` |
| K3s (`HelmRelease`) | `zitadel` | `GOMEMLIMIT=200MiB` | requests `50m / 160Mi`, limits `500m / 256Mi` |
| K3s (`HelmRelease`) | `login` | `NODE_OPTIONS=--max-old-space-size=160`, `NEXT_TELEMETRY_DISABLED=1` | requests `25m / 128Mi`, limits `300m / 256Mi` |

### 2.3 裁剪后 `iam.svc.plus` 运行时资源消耗预算

基于上述裁剪参数与容器边界，`iam.svc.plus` 双容器在共享 K3s 集群中的实算资源预算如下：

| 指标维度 | 预算范围 | 构成说明 |
| --- | --- | --- |
| K8s Pod 稳态内存 | **~250–340 MiB RAM** | `zitadel-core` + `zitadel-login` 双容器稳态 RSS 合计 |
| K8s Pod 稳态 CPU | **~0.03–0.07 vCPU** | `RequeueEvery: 5m` 与 `MaxParallelTriggers: 2` 显著消除空转轮询 |
| K8s 聚合 `requests` | **`75m / 288Mi`** | `zitadel`（`50m / 160Mi`）+ `login`（`25m / 128Mi`） |
| K8s 聚合 `limits` | **`800m / 512Mi`** | `zitadel`（`500m / 256Mi`）+ `login`（`300m / 256Mi`） |
| 共享 PostgreSQL 增量开销 | **~30–50 MiB RAM** | `MaxOpenConns: 8`、`MaxIdleConns: 2`、`AuditLogRetention: 720h` |
| **含 PG 增量的稳态总占用** | **~280–390 MiB RAM** | 适合 2C4G 节点或轻量 K3s 长期常驻 |
| **Flagger Canary 发布峰值** | **~650–800 MiB RAM** | 新旧双版本 Pod 并行加 `initJob`/`setupJob` 短时峰值 |

> [!TIP]
> `GOMEMLIMIT=200MiB` 预留了约 56MiB 给 Go 运行时非堆开销、gRPC/h2c 帧缓冲与 TLS/栈空间；`--max-old-space-size=160` 为 Next.js 进程预留了约 96MiB 给 V8 代码空间、原生缓冲与 RSS 抖动，两者均将 `memswap_limit` 与 `mem_limit` 锁定为 `256m`，杜绝隐式 swap 导致的尾部延迟失控。

---

## 3. FluxGate（Rust / Pingora）边缘代理架构

平台将默认边缘代理从 Caddy 切换为自研 Rust / Pingora 网关 **FluxGate**（Playbooks 通过 `zitadel_edge_proxy: fluxgate` 启用，并保留 `caddy` 回滚开关确保零风险切换）。

### 3.1 新增的三项 Caddy 兼容指令

为平滑承接 ZITADEL 与多服务边缘配置，FluxGate 在 `src/config/{ast,parser,validate}.rs` 与 `src/proxy/{route,service}.rs` 中实现了以下原生能力：

1. **`encode zstd gzip`（站点级与 handle 级响应压缩）**：按客户端 `Accept-Encoding` 协商 Zstd / Gzip 下行压缩，自动跳过流式 SSE、h2c 与 gRPC 响应；配置校验阶段拒绝未知编码名称。
2. **`remote_ip <ip_or_cidr...>` 命名匹配器**：同时支持块式（`@admin_allowed { remote_ip 127.0.0.1/8 10.0.0.0/8 100.64.0.0/10 ::1 }`）与行内（`@name remote_ip 100.64.0.0/10`）写法，采用纯标准库 `IpAddr` 位运算匹配 Pingora `session.client_addr()`，配置校验对非法 IP/CIDR fail-fast 并输出精确文件与行号。
3. **`reverse_proxy { header_up <Name> <Value> }` 与裸 `respond <status>`**：支持 `{host}` 动态展开与 `{vault.alias.key}` 运行时密钥引用（`SecretStore`），遵循 `--strict-gitops` 禁止明文密钥。

### 3.2 路由分层、前端卸载与公网攻击面收敛

FluxGate 将 `iam.svc.plus` 的流量划分为五条清晰路径，显著缩小公网暴露面：

| 匹配器 / 路径 | 目标上游与策略 | 安全与成本目的 |
| --- | --- | --- |
| `@blocked`：`/saml/v2*`、`/scim/v2*`、`/openapi*`、`/debug/*` | `respond "Not Found" 404` | 禁用未启用的重协议与调试接口，阻断扫描 |
| `@login_static` / `@login_app`：`/ui/v2/login*` | 可选 `hybrid_proxy`：Cloudflare Pages/Worker（`weight 100`）→ K3s（`weight 0`）→ VPS `127.0.0.1:19081` / `iam-vps-fallback.svc.plus`（`role fallback`） | 纯前端静态资源与登录 UI 卸载至免费边缘，零 VPS 带宽压力 |
| `@oidc_public`：`/.well-known/*`、`/oauth/v2/*`、`/oidc/v1/*` | `127.0.0.1:19080`（`versions h2c 2` + `header_up Host {host}` / `X-Forwarded-Proto https`），JWKS/Discovery 开启边缘缓存 | 仅向公网开放标准 OIDC 发现、令牌与公钥端点 |
| `@admin_allowed`：`/ui/console*`、`/admin/v1*`、`/management/v1*`、`/system/v1*`、`/zitadel.*` | 仅放行 `remote_ip 127.0.0.1/8 10.0.0.0/8 100.64.0.0/10`（本地、VPC 内网、WireGuard/XConnect 覆盖网） | 管理控制台与 gRPC 管理 API 彻底隐身于内网/零信任覆盖网 |
| 默认兜底 | VPS 模板 `respond "Forbidden" 403`；PROD Ingress `respond "Not Found" 404` | 最小暴露、默认拒绝 |

同时，`ai.svc.plus` 入口仅将 `/v1/*` 转发至 `ai-gateway-litellm.ai-gateway-prod.svc.cluster.local:4000`，其余路径默认 `404`。

### 3.3 校验与无中断重载

Playbooks 渲染 `/etc/fluxgate/conf.d/{{ zitadel_domain }}.conf` 后强制执行离线严格校验，通过后才热重载：

```bash
fluxgate validate --strict-gitops --offline --config /etc/fluxgate/Fluxgatefile
fluxgate reload
```

---

## 4. K3s Flux + Helm + Flagger 渐进式交付与数据库升级护栏

### 4.1 独立 `HelmRelease` 边界与 Chart 矩阵

为避免身份控制面与密钥服务、数据库或业务前端产生升级耦合，**`iam.svc.plus`（`releaseName: zitadel`）以完全独立的 Flux `HelmRelease` 运行**，拥有隔离的命名空间（`iam-sit` / `iam-prod`）、独立的 `GitRepository` 源定义以及独立的升级与回滚生命周期，与 `vault-prod`、`postgresql-prod` 和 `web-saas` 彻底解耦。

平台在 `artifacts` 中维护通用 Helm Umbrella Chart（`open-platform` `v1.7.0`）以及无捆绑的独立子图（`standalone/zitadel` `v0.1.0`），均遵循通用默认值（零生产域名与零密钥）：

| 层级 | 组件 / 版本 | 关键开关与契约 |
| --- | --- | --- |
| `artifacts` Umbrella Chart | `open-platform` `v1.7.0` | 汇总 `vault-zitadel` 与 `ai-gateway` 子图 |
| `artifacts` Standalone Chart | `standalone/zitadel` `v0.1.0` (`appVersion: 4.19.3`) | **零 Vault / 零 PG 捆绑**：纯零分叉 ZITADEL v4 + MIT `zitadel-login` + `h2c` + Flagger `replicaCount: 0` + ESO Secret 引用 |
| Subchart: `vault-zitadel` | `v1.2.0` (`appVersion: 4.19.3`) | `vault.enabled: true`、`zitadel.enabled: false`、`zitadelLogin.enabled: false`、支持 `replicaCount: 0`（供 Flagger 接管）、`h2c` Service、裁剪后 `configmapConfig` |
| Subchart: `ai-gateway` | `v1.1.0` (`appVersion: 1.65.0`) | `newApi.enabled: true`、`litellm.enabled: true`、移除硬编码 `masterKey`、改用 `existingSecret` + `envFrom`、内置 `jwtAuth` / `routerSettings` / `modelList` |
| GitOps 独立 IAM Release | 官方 `zitadel` `10.5.0`（独立 `HelmRelease`） | 独立命名空间与 `GitRepository`，与 `vault-prod`/`postgresql-prod`/`web-saas` 解耦；`postgresql.enabled: false`、`ingress.enabled: false`、`replicaCount: 0`、Traefik `h2c` 注解、`initJob` / `setupJob` / `cleanupJob` |

环境隔离与门禁策略：

| 环境 | 命名空间 | Flux 状态 | Secret 挂载语义 | 入口与保护 |
| --- | --- | --- | --- | --- |
| `sit-k3s-v6` | `iam-sit`, `ai-gateway-sit` | **`suspend: false`**（`wait: false`） | LiteLLM `optional: true`（允许首次引导） | `iam-sit.svc.plus`、`ai-sit.svc.plus`（`shared-observability-tls`） |
| `prod-k3s-v6` | `iam-prod`, `ai-gateway-prod` | **`suspend: true`**（等待 SIT 全量验收通过） | LiteLLM `optional: false`（缺失即阻断启动） | `iam.svc.plus`、`ai.svc.plus`（`console-tls` + `TraefikService/fluxgate-ai-gateway-failover`）；`/ui*`、`/team*`、`/key*` 受 `ipAllowList`（`100.64.0.0/10`、`10.42.0.0/16`）保护 |

### 4.2 Flagger Canary 与数据库升级分类护栏

所有运行时变更必须按是否涉及持久化状态分为两类：

1. **无 Schema 变更发布（配置 / Login UI / 小版本补丁）**：走 Flagger `Canary`（`provider: traefik`），`MetricTemplate` `traefik-error-rate` 监控错误率；ZITADEL 探针检查 `/debug/ready` 与 `/debug/healthz`，Login UI 检查 `/ui/v2/login/healthy`，LiteLLM 检查 `/health/liveliness` 与 `/health/readiness`。
2. **DB 级发布（任何 EventStore 或 PostgreSQL Schema 变更）**：**严禁直接依赖自动金丝雀切流**，必须依次完成：
   - 对目标 PostgreSQL `zitadel` 数据库执行全量备份；
   - 在隔离实例完成恢复校验（restore drill）；
   - 经评审后受控执行 `initJob` / `setupJob`（使用独立 `zitadel_admin` 角色）；
   - 核验投影与 `/debug/ready` 绿灯后再放行运行时 Pod（使用受限 `zitadel_runtime` 角色）切流。

---

## 5. ZITADEL → Vault → LiteLLM Phase 1 JWT 与多云 IAM 联邦

### 5.1 `flattenPlatformClaims` Action 扁平化契约

ZITADEL 原生的项目角色声明结构为嵌套对象（`urn:zitadel:iam:org:project:roles`），而 Vault JWT/OIDC Role 与 LiteLLM `litellm_jwtauth` 均期望顶层扁平字段。平台在 ZITADEL 外部挂载 **Action JS (`flattenPlatformClaims`)**，在签发 JWT 时注入四个顶层 Claim：

```javascript
// ZITADEL Action: flattenPlatformClaims (Complement Token -> Pre Access Token creation)
function flattenPlatformClaims(ctx, api) {
  const grants = ctx.v1.user.grants;
  const roles = [];
  if (grants && grants.grants) {
    for (const g of grants.grants) {
      if (g.roles) {
        for (const r of g.roles) {
          if (roles.indexOf(r) === -1) roles.push(r);
        }
      }
    }
  }
  const actorType = ctx.v1.user.machine ? "machine" : "human";
  const metadata = ctx.v1.user.getMetadata();
  const metaMap = {};
  if (metadata && metadata.metadata) {
    for (const m of metadata.metadata) {
      metaMap[m.key] = m.value;
    }
  }
  api.v1.claims.setClaim("actor_type", actorType);
  api.v1.claims.setClaim("roles", roles.join(","));
  api.v1.claims.setClaim("ai_tier", metaMap["ai_tier"] || "free");
  api.v1.claims.setClaim("quota_bucket", metaMap["quota_bucket"] || ctx.v1.user.id);
}
```

### 5.2 Vault OIDC / JWT 联邦角色矩阵

`gitops/security/vault/` 是**纯 YAML 授权声明源**（禁止提交任何 `.hcl` 或 `.json`），仅由受控 Toolkit 在 `--apply` 时渲染写入 Vault。三类核心角色通过 `actor_type` 与 `roles` 严格隔离人类与机器流量：

| Vault Role (`security/vault/roles/`) | 类型 / Audience | 绑定 Claims | TTL / 类型 | 绑定 Policy 与核心权限 |
| --- | --- | --- | --- | --- |
| `zitadel-oidc-platform-admin` | `oidc` / `vault-ui` | `actor_type=human`, `roles=platform:admin` | `1h` / max `4h` | `zitadel-platform-admin-ui`：`kv/data/sit/*` 读写、`kv/data/prod/*` **只读**、**禁止删除 prod 数据或元数据** |
| `zitadel-jwt-multicloud-iam-agent` | `jwt` / `vault-multicloud-iam` | `actor_type=machine`, `roles=ops:agent` | `15m` / max `20m`（`batch`） | `zitadel-multicloud-iam-federation`：`aws/sts/multicloud-readonly`、`gcp/token/multicloud-readonly`、`kv/data/prod/ai-pool/multicloud-readonly` |
| `zitadel-jwt-finops-readonly-agent` | `jwt` / `vault-finops` | `actor_type=machine`, `roles=finops:readonly` | `15m` / max `20m`（`batch`） | `zitadel-finops-readonly-agent`：`aws/sts/finops-readonly`、`gcp/token/finops-readonly`、`kv/data/prod/finops/readonly` |

集群工作负载侧通过独立 Kubernetes ESO 身份同步凭据：`{sit,prod}-k3s-v6-iam-runtime-reader`、`{sit,prod}-k3s-v6-ai-gateway-runtime-reader`（及 `sit-k3s-v6-contabo-vps-*` 覆盖层身份）。

### 5.3 LiteLLM Phase 1 JWT 鉴权与路由配置

LiteLLM 直接验证 ZITADEL JWKS（`JWT_PUBLIC_KEY_URL`：SIT `https://iam-sit.svc.plus/oauth/v2/keys`，PROD `https://iam.svc.plus/oauth/v2/keys`；`JWT_AUDIENCE: ai-gateway`），无需每次调用反查 userinfo：

```yaml
general_settings:
  enable_jwt_auth: true
litellm_jwtauth:
  team_id_jwt_field: "ai_tier"
  end_user_id_jwt_field: "quota_bucket"
  user_id_jwt_field: "sub"
  oidc_userinfo_enabled: false
  enforce_scope_based_access: false
  allowed_routes:
    - "/v1/chat/completions"
    - "/v1/responses"
    - "/v1/models"
    - "/v1/embeddings"
router_settings:
  routing_strategy: "least-busy"
  num_retries: 2
  cooldown_time: 60
  enable_pre_call_checks: true
```

### 5.4 多云模型池与 Vault KV 凭据映射（仅路径与键名）

> [!IMPORTANT]
> 下表严格遵循零明文原则，仅记录 Vault KV v2 路径与键名。所有 LiteLLM `model_list` 条目通过 `os.environ/*` 引用，禁止任何字面量 Key 进入 Git。

| 模型池逻辑名 | 上游认证机制 | Vault KV v2 路径 | 键名 / 环境变量 |
| --- | --- | --- | --- |
| 运行时基础 | 主控与加密盐 | `kv/data/<env>/ai-pool/runtime` | `LITELLM_MASTER_KEY`, `LITELLM_SALT_KEY`, `DATABASE_URL` |
| `gemini-pro-pool`（3x） | 3 路独立 Google AI Pro Key | `kv/data/<env>/ai-pool/google-ai-pro` | `GOOGLE_AI_PRO_KEY_01`, `GOOGLE_AI_PRO_KEY_02`, `GOOGLE_AI_PRO_KEY_03` |
| `codex-enterprise` | 企业 API Key | `kv/data/<env>/ai-pool/codex-enterprise` | `CODEX_ENTERPRISE_API_KEY` |
| `bedrock-claude-sonnet` | **AWS STS OIDC 联邦**（零静态 AK/SK） | `kv/data/<env>/ai-pool/multicloud` | `AWS_BEDROCK_ROLE_ARN` |
| `vertex-gemini-pro` | **GCP WIF 联邦**（零 SA JSON） | `kv/data/<env>/ai-pool/multicloud` | `GCP_VERTEX_PROJECT`, `GCP_VERTEX_LOCATION` |
| `aliyun-qwen-max` | API Key | `kv/data/<env>/ai-pool/multicloud` | `ALIYUN_DASHSCOPE_API_KEY` |
| `deepseek-chat` | API Key | `kv/data/<env>/ai-pool/multicloud` | `DEEPSEEK_API_KEY` |
| ZITADEL IAM 运行时 | 加密主键与 PG 双角色 | `kv/data/<env>/iam/runtime` | `ZITADEL_MASTERKEY`, `ZITADEL_PG_PASSWORD`, `ZITADEL_PG_ADMIN_PASSWORD`, `ZITADEL_LOGIN_SESSION_COOKIE_SECRET` |

---

## 6. 三层安全边界：身份（ZITADEL）/ 凭据（Vault）/ 资产 CMDB（GitOps）

将身份、密钥和资产清单混为一谈是自托管平台最常见的架构反模式。本方案强制将三者解耦为互不越权的独立平面：

| 层次 | 权威载体 | 回答的核心问题 | 允许存储 | 严禁存储 |
| --- | --- | --- | --- | --- |
| **第一层：身份与授权面** | **ZITADEL v4.19.3** | 你是谁（human/machine）？拥有哪些 `roles` 与 `ai_tier`？ | 用户/机器账号、组织、Passkey、TOTP、OAuth/OIDC Client、Action JS | 云厂商长期 AK/SK、数据库密码、LLM API Key、基础设施拓扑 |
| **第二层：凭据与动态签发面** | **HashiCorp Vault** | 该主体在当前 TTL 内可读取哪个秘密或换取哪个短期云 Token？ | KV v2 秘密值、加密盐、STS/WIF Role 配置、审计日志 | 业务组织架构复制品、未经审批的长期静态高权凭据 |
| **第三层：资产与期望状态 CMDB 面** | **GitOps + Shared CMDB** | 集群有哪些命名空间、镜像摘要、路由规则与授权声明？是否漂移？ | 纯 YAML 拓扑、`HelmRelease`、`VaultACLPolicy`/`VaultJWTAuthRole` 声明、只读资产快照 | 任何明文密钥、`.hcl`/`.json` 生成物、Session Cookie、恢复码 |

### 6.1 个人消费级云账号的补偿护栏（Passkey + TOTP）

对于尚不支持企业 SAML/OIDC 联邦的**个人消费级云账号**（如个人 Google AI Pro 订阅、个人云控制台、Apple ID、个人 GitHub），严禁直接将其账号密码写入自动化脚本或共享给多人，应执行以下基线：

1. **强制启用 Passkey（WebAuthn）作为主因素 + TOTP 作为备用因素**，禁用短信验证码作为唯一 MFA。
2. 恢复码与主账号邮箱凭据仅存入离线或个人加密 Vault，不进入任何团队 GitOps 仓库或共享文档。
3. 向平台工程侧仅以**受配额约束的 API Key** 形式单向投入 `kv/data/<env>/ai-pool/*`，由 Vault + ESO 注入 LiteLLM，调用方仅持有短期 ZITADEL JWT，永远无法触及上游个人账号本身。

---

## 7. 跨仓落地验证与演进检查清单

1. **FluxGate 校验**：`fluxgate validate --strict-gitops --offline` 覆盖 `examples/conf.d/zitadel-iam.conf`、Playbooks 渲染配置与 PROD `fluxgate-helmrelease.yaml` 提取配置。
2. **Playbooks 契约测试**：验证 `config.yaml.j2` 全部裁剪键与 `zitadel-site.fluxgate.conf.j2` 渲染结果，保留 `zitadel_edge_proxy: caddy` 回退路径。
3. **Artifacts Chart 校验**：`helm lint` 通过 `vault-zitadel`（`1.2.0`）、`ai-gateway`（`1.1.0`）与 `open-platform`（`1.7.0`），确认默认 values 零生产域名与零密钥。
4. **GitOps 隔离校验**：确认 `security/vault/` 零 `.hcl`/`.json`、SIT 与 PROD Vault 路径零串环境引用、`prod-k3s-v6` 保持 `suspend: true` 直至 SIT 全量验收绿灯。
5. **切换前 DB 护栏**：PROD 首次启用或任何 EventStore Schema 升级前，必须完成 PostgreSQL 备份与隔离恢复演练记录。
