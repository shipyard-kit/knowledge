---
title: 统一 OpenFeature (OFREP v1) 特性开关网关与多后端路由架构白皮书
description: 定义零厂商 SDK、零供应商 Token 暴露的统一 OFREP v1 Facade 网关架构，涵盖 flags.schema.yaml 单一契约、三大可插拔后端适配器、ETag/304 协商缓存、Web/Flutter 客户端接入、11 项自动化验收矩阵与四阶段演进路线。
entity: open-platform
doc_type: whitepaper
lang: zh
slug: openfeature-ofrep-feature-flag-gateway-whitepaper
status: published
updated: 2026-12-28
date: 2026-12-28
category: reference
tags:
  - openfeature
  - ofrep-v1
  - feature-flags
  - flagd
  - cloudflare-flagship
  - guance-gfeature
  - opentelemetry
  - vault
  - frontend-router
  - portal
  - flutter
  - xworkmate
---

# 统一 OpenFeature (OFREP v1) 特性开关网关与多后端路由架构方案

> **核心架构原则**：公网客户端（Web / Flutter Desktop & Mobile）**零厂商 SDK、零供应商 Token、零内部开关暴露**；所有公网开关求值统一经由自有 **OFREP v1 Facade 网关** 完成会话鉴权、上下文防伪造清洗、`flags.schema.yaml` 公私白名单过滤、`ETag / 304` 协商缓存与统一 OpenTelemetry 观测埋点，再静态路由至可插拔后端（自建 `flagd`/规则引擎、Cloudflare Flagship Binding、观测云 GFeature）。

---

## 背景与替代目标（控制面与客户端模块化演进）

有关依赖和制品边界，参见[厂商中立 SDK 边界白皮书](vendor-neutral-sdk-boundary-and-observability-whitepaper.zh.md)第 2 至 4 节。下文的后端适配器描述协议调用。确需厂商 SDK 时，仅允许通过独立打包的可选 FluxGate 扩展接入。核心只发送中立遥测，厂商字段由 Collector 在独立出口转换。

本方案用于**替代**早期分散、静态的特性开关实现：

- **早期现状（待替代）**：早期 `xworkmate` 与 `svc.plus` 客户端依赖 Flutter 静态 `config/feature_flags.yaml`，Web 依赖 `portal` 局部开关，服务端仅靠简单内测分组灰度。
- **多端扩展痛点**：扩展到 **Web 与 Flutter 五端（iOS / Android / macOS / Windows / Linux）** 后，出现三类结构性问题：
  1. **改开关要重发版本**：静态配置与构建绑定，无法秒级动态放量或紧急 Kill Switch；
  2. **规则不统一**：Flutter、Web 与服务端各自维护开关定义与判定逻辑，同名能力跨端行为漂移；
  3. **灰度与监控割裂**：内测分组、路由分桶与可观测性指标分散在不同层，无法按统一的 `flag_key` / `variant` / `backend` 关联排查。

| 维度 | 早期方案（待替代） | 统一 OFREP v1 目标架构 |
| --- | --- | --- |
| **开关真源** | Flutter `config/feature_flags.yaml` + Portal 局部开关 + 服务端内测分组 | 单一 GitOps 契约 `flags.schema.yaml`（`key` / `type` / `defaultValue` / `exposure` / `owner` / `expiresAt`） |
| **变更生效** | 需重新打包 / 重发客户端版本 | 秒级动态下发 + `ETag / 304` 协商缓存；静态 `config/feature_flags.yaml` 仅退化为离线安全 `defaultValue` 种子 |
| **灰度与分桶** | 服务端简单内测分组，跨端规则不一致 | 统一单调 SHA-256 确定性哈希分桶（`10% → 30% → 50%` 严格不回跳）+ 可信服务端身份覆盖 |
| **观测与回滚** | 灰度与监控割裂，排查链路断层 | 统一 OpenTelemetry `ofrep_*` 指标/日志/SpanEvent（可接观测云/Prometheus/VictoriaStack）+ 一键 Kill Switch 与超时 Fail-Safe |

---

## 0. 项目上下文基线（已确认架构边界）

| 维度 | 已确认选型 | 现有仓库与设施对齐 |
|---|---|---|
| **网关运行形态（云中立 Core + Edge）** | **权威主入口（Core 源站/内网网关）**：Node.js BFF (`shipyard-kit/portal`) / Go (`shipyard-kit/accounts` 或独立 OFREP 服务，共用同一份 `flags.schema.yaml` 契约)<br>**降级边缘服务（Edge 可选加速层）**：Cloudflare Workers (TypeScript, `shipyard-kit/frontend-router`) | 源站掌握权威身份真值、上下文清洗与多后端路由（需单独验证 DNS-only 直连及跨云切换）；CF Worker 仅做薄边缘透传、`ETag/304` 协商缓存加速与可选边缘代理 |
| **接入客户端（全端统一演进）** | **已确认**：Web (`shipyard-kit/portal`, `xworkmate-ui` React/Next.js) + Flutter 五端 (`ai-workspace-lab/xworkmate-app` iOS/Android/macOS/Windows/Linux) | **统一替换/演进** Flutter 现有静态 `config/feature_flags.yaml`（保留为编译期离线安全 `defaultValue` 种子）与 Portal 局部开关接口 |
| **设计默认后端** | 默认选用 **`SelfHostedAdapter`**（GitOps 规则 + 单调确定性哈希分桶 / `flagd`），按需可插拔切换 **`GuanceAdapter`**（`cn6-openway.guance.com`）与 **`CloudflareFlagshipAdapter`** | 凭据应统一托管于 Vault `kv/<env>/services/feature-flags/*`（三权分立 ACL 需按环境验证） |
| **可观测性基座（OTel Core Only）** | **已确认**：**OpenTelemetry SDK 为唯一核心 APM / 遥测 SDK**（标准 OTel API + OTLP Metrics/Traces/Logs + 结构化 JSON 日志）；观测云 DataWay/RUM、Prometheus、VictoriaStack 等**全部作为可选的 OTLP 下游对接目标（Optional Sinks）** | 核心代码零专有 APM SDK 绑定（不硬编码 `dd-trace` 或厂商私有埋点 SDK），通过标准 OTLP Endpoint/Collector 按需分发 |

---

## 1. 架构拓扑图（数据流与信任边界）

```mermaid
flowchart TB
  subgraph Untrusted["不可信公网客户端域 (零第三方 Token / 仅标准 OFREP v1)"]
    WebClient["Web 应用 (@openfeature/web-sdk + @openfeature/ofrep-web-provider)"]
    FlutterClient["Flutter 五端客户端 (OfrepFeatureFlagClient + 本地持久化缓存)"]
  end

  subgraph EdgeLayer["降级边缘服务域 (可选薄边缘层: Cloudflare Worker frontend-router)"]
    EdgePass["边缘透传与限流 / ETag 304 协商缓存加速 (不持有核心身份真值, DNS-only 可直连绕过)"]
  end

  subgraph SchemaTruth["GitOps 单一契约真相源"]
    SchemaYAML["flags.schema.yaml (key / type / defaultValue / exposure / owner / expiresAt)"]
  end

  subgraph Gateway["权威主入口: 源站 / 内网 OFREP v1 Facade 网关 (Node.js Portal BFF / Go Accounts 或独立服务)"]
    RateLimit["1. 源站速率限制与背压守卫 (429 + Retry-After)"]
    AuthExtractor["2. 权威身份提取器 (源站内网校验 xc_session / Bearer JWT 或签发稳定匿名 ID)"]
    CtxSanitizer["3. 上下文清洗器 (限制体积与深度 + 服务端可信属性强制覆盖客户端输入)"]
    ExposureFilter["4. 公私白名单过滤器 (公网仅允许求值 exposure == public 的 Flag)"]
    ETagCache["5. 源站协商缓存层 (计算 SchemaRev + ContextHash -> ETag / If-None-Match 304)"]
    ObsHook["6. 统一观测中间件 (OTel Metrics & Span Event + 脱敏结构化日志 + RUM 标签)"]
    StaticRouter["7. 静态路由器 (全局 FLAG_BACKEND + 环境 + Flag 前缀映射 / 严禁隐式级联兜底)"]
    FailSafe["8. Fail-Safe 降级器 (超时 450ms 或后端异常 -> 回退 Schema defaultValue)"]
  end

  subgraph Backends["可插拔后端域 (服务端内网 / Vault Secret Store)"]
    SelfHosted["SelfHostedAdapter (自建 flagd gRPC-HTTP-OFREP 或 DB-KV 单调哈希规则引擎)"]
    Guance["GuanceAdapter (观测云 DataWay cn6-openway.guance.com / Remote OFREP)"]
    CFFlagship["CloudflareFlagshipAdapter (源站 Server Evaluate Token 或边缘内部代理 Binding)"]
  end

  subgraph Telemetry["统一可观测核心与可选下游平面 (OpenTelemetry SDK Core Only)"]
    OTelCore["核心: 标准 OpenTelemetry SDK / OTLP Collector (feature_flag.*, latency_ms, cache_status)"]
    OptionalSinks["可选下游对接 (观测云 DataWay / Prometheus / VictoriaStack / 结构化日志归档)"]
  end

  WebClient -->|"POST /ofrep/v1/evaluate/flags (经边缘或直连源站)"| EdgePass
  FlutterClient -->|"POST /ofrep/v1/evaluate/flags (经边缘或直连源站)"| EdgePass
  EdgePass -->|"透传 Cookie / Authorization / If-None-Match"| RateLimit

  RateLimit --> AuthExtractor
  AuthExtractor --> CtxSanitizer
  SchemaYAML -.->|"编译期挂载 / GitOps 热同步"| ExposureFilter
  SchemaYAML -.->|"提供安全 defaultValue"| FailSafe
  CtxSanitizer --> ExposureFilter
  ExposureFilter --> ETagCache
  ETagCache -->|"未命中 304"| ObsHook
  ObsHook --> StaticRouter

  StaticRouter -->|"ops.* 或 FLAG_BACKEND=selfhosted"| SelfHosted
  StaticRouter -->|"exp.* 或 FLAG_BACKEND=guance"| Guance
  StaticRouter -->|"ui.* 或 FLAG_BACKEND=cloudflare"| CFFlagship

  SelfHosted -.->|"超时 / 5xx"| FailSafe
  Guance -.->|"超时 / 5xx"| FailSafe
  CFFlagship -.->|"errorCode / 异常"| FailSafe

  ObsHook -->|"标准 OTLP 异步非阻塞上报 (零厂商 SDK 侵入 / 零 PII)"| OTelCore
  OTelCore -.->|"按需可插拔导出"| OptionalSinks
```

---

## 2. 目录结构与核心接口契约

### 2.1 推荐仓库与目录结构

```text
# 1) 权威主入口（源站 / 内网网关：shipyard-kit/portal Node.js BFF 或 shipyard-kit/accounts Go 服务，共用同一 schema）
services/ofrep-core-gateway/
├── schema/
│   ├── flags.schema.yaml                      # 单一开关契约真相源（Node.js 与 Go 双端共用）
│   ├── flags.rules.yaml                       # SelfHosted 规则引擎配置（Kill Switch / 顺序规则 / 百分比分桶）
│   └── validate-schema.ts                     # CI 校验器（禁止无 owner/expiresAt、校验单调分桶与类型匹配）
├── src/                                       # Node.js BFF (portal/src/server/ofrep/) 或 Go (accounts/internal/ofrep/)
│   ├── handler.ts                             # 权威路由入口 (/ofrep/v1/evaluate/flags & /ofrep/v1/evaluate/flags/:key)
│   ├── types/{ofrep,adapter}.ts               # OFREP v1 标准请求/响应与 FlagBackendAdapter 统一接口
│   ├── security/{auth-context,context-sanitizer,exposure-guard}.ts
│   ├── cache/etag.ts                          # 弱 ETag 生成 (W/"<rev>-<ctxHash>") 与 If-None-Match 304 判定
│   ├── router/static-router.ts                # 全局 FLAG_BACKEND + Flag 前缀静态路由 + 超时 Fail-Safe 包装器
│   ├── adapters/{self-hosted,guance,cloudflare-flagship}.ts
│   └── telemetry/otel-hook.ts                 # 统一求值观测中间件 (OTel Metrics/SpanEvent + 结构化脱敏 JSON 日志)
└── test/
    └── {ofrep-conformance,security-boundary,bucketing-monotonicity,failsafe-degradation}.test.ts

# 2) 降级边缘服务（可选薄边缘层：shipyard-kit/frontend-router Cloudflare Worker）
frontend-router/src/ofrep-edge-proxy.ts        # 仅做薄透传、外层限流、ETag/304 边缘缓存加速（无状态、可随时旁路）
```

### 2.2 单一契约文件 `flags.schema.yaml` 完整示例

```yaml
schemaVersion: 1
revision: "2026.12.28-r1"

# 静态前缀路由表（未匹配前缀时使用环境变量 FLAG_BACKEND 指定的默认后端）
routing:
  defaultBackend: selfhosted # selfhosted | cloudflare | guance
  prefixOverrides:
    "ui.": cloudflare
    "exp.": guance
    "ops.": selfhosted
  upstreamTimeoutMs: 450

# 客户端允许上报的非敏感上下文字段白名单（其余客户端字段一律丢弃）
clientContextAllowlist:
  - appVersion
  - platform     # web | ios | android | macos | windows | linux
  - locale
  - deviceTier

flags:
  - key: "panel-ai-workspace-cloud-web"
    type: boolean
    defaultValue: false
    exposure: public
    owner: "team-ai-workspace"
    expiresAt: "2027-03-31T00:00:00Z"
    description: "控制 /panel 左侧边栏是否内嵌展示 Cloud Web 版 AI Workspace"
    variants:
      off: false
      on: true

  - key: "xworkmate-web-canary-cohort"
    type: string
    defaultValue: "stable"
    exposure: public
    owner: "team-platform-sre"
    expiresAt: "2027-03-31T00:00:00Z"
    description: "控制 Web 工作台流量落入 stable(:3000) 或 canary(:3001) 泳道"
    variants:
      stable: "stable"
      canary: "canary"

  - key: "ui.mobile-compact-composer"
    type: boolean
    defaultValue: false
    exposure: public
    owner: "team-client-flutter"
    expiresAt: "2027-02-28T00:00:00Z"
    description: "Flutter 移动端紧凑输入栏实验开关（按前缀路由至 Cloudflare Flagship）"
    variants:
      control: false
      treatment: true

  - key: "ops.litellm-live-model-discovery"
    type: boolean
    defaultValue: true
    exposure: internal
    owner: "team-ai-gateway"
    expiresAt: "2027-06-30T00:00:00Z"
    description: "仅服务端内部可见：控制 litellm-rs 是否开启上游 /models 实时发现（严禁下发公网客户端）"
    variants:
      disabled: false
      enabled: true
```

### 2.3 OFREP v1 API 契约规范

#### 1) 批量求值：`POST /ofrep/v1/evaluate/flags`
- **请求头**：
  - `Content-Type: application/json`
  - `Cookie: xc_session=...` 或 `Authorization: Bearer <user_jwt>`（可选；未登录走匿名设备 ID）
  - `If-None-Match: W/"2026.12.28-r1-9f3a1c8e"`（可选）
- **请求体**：
  ```json
  {
    "context": {
      "targetingKey": "client_hint_ignored_when_logged_in",
      "appVersion": "1.2.7",
      "platform": "macos",
      "locale": "zh-CN",
      "role": "admin"
    }
  }
  ```
  *(注：客户端传入的 `"role": "admin"` 会被网关清洗器直接丢弃并由服务端已验签身份覆盖)*
- **响应 `200 OK`**：
  - Headers:
    - `Content-Type: application/json; charset=utf-8`
    - `ETag: W/"2026.12.28-r1-9f3a1c8e"`
    - `Cache-Control: private, max-age=15, must-revalidate`
    - `X-OFREP-Cache: MISS`
  - Body（**仅包含 `exposure: public` 的开关，`ops.litellm-live-model-discovery` 被严格过滤**）：
    ```json
    {
      "flags": [
        {
          "key": "panel-ai-workspace-cloud-web",
          "value": true,
          "variant": "on",
          "reason": "TARGETING_MATCH",
          "metadata": {
            "flagSetRevision": "2026.12.28-r1"
          }
        },
        {
          "key": "xworkmate-web-canary-cohort",
          "value": "stable",
          "variant": "stable",
          "reason": "DEFAULT"
        },
        {
          "key": "ui.mobile-compact-composer",
          "value": false,
          "variant": "control",
          "reason": "SPLIT"
        }
      ]
    }
    ```
- **响应 `304 Not Modified`**：当 `If-None-Match` 与当前 `SchemaRevision + TrustedContextHash + BackendConfigRevision` 计算出的 `ETag` 一致时返回空 Body，耗时 `< 2ms`。

#### 2) 单键求值：`POST /ofrep/v1/evaluate/flags/{key}`
- 若 `{key}` 不存在，或公网请求访问了 `exposure: internal` 的 `{key}`，统一返回 **`404 Not Found`**（不泄露内部开关存在性）：
  ```json
  {
    "key": "ops.litellm-live-model-discovery",
    "errorCode": "FLAG_NOT_FOUND",
    "errorDetails": "Flag not found"
  }
  ```
- 错误码映射表：
  - `400 Bad Request` → `{ "errorCode": "INVALID_CONTEXT", "errorDetails": "Context exceeds 4KB or max depth 2" }`
  - `401 Unauthorized` / `403 Forbidden` → 鉴权凭证损坏或无效
  - `404 Not Found` → `{ "key": "...", "errorCode": "FLAG_NOT_FOUND", "errorDetails": "..." }`
  - `429 Too Many Requests` → Header `Retry-After: 5` + `{ "errorCode": "GENERAL", "errorDetails": "Rate limit exceeded" }`
  - 上游超时/500 **不向客户端抛 500**，而是走 **Fail-Safe** 返回 `200 OK`（`value: schema.defaultValue`, `reason: "ERROR"`, `errorCode: "GENERAL"`），保证客户端主流程永不中断。

### 2.4 `FlagBackendAdapter` 核心接口定义（TypeScript & Go）

#### TypeScript（Cloudflare Workers / Node.js 网关）

```typescript
export type FlagValue = boolean | string | number | Record<string, unknown>;

export type EvaluationReason =
  | "STATIC"
  | "DEFAULT"
  | "TARGETING_MATCH"
  | "SPLIT"
  | "DISABLED"
  | "CACHED"
  | "ERROR";

export type BackendId = "selfhosted" | "cloudflare" | "guance";

/** 经网关鉴权与白名单清洗后的可信上下文（客户端不可伪造服务端字段） */
export interface TrustedEvaluationContext {
  readonly targetingKey: string; // 已登录为 userId，未登录为网关签发的稳定 anonId
  readonly authenticated: boolean;
  readonly userId?: string;
  readonly tenantId?: string;
  readonly role: "admin" | "operator" | "tenant" | "anonymous";
  readonly plan?: string;
  readonly isInternal: boolean;
  readonly environment: "dev" | "staging" | "prod";
  readonly clientAttrs: {
    readonly appVersion?: string;
    readonly platform?: string;
    readonly locale?: string;
    readonly deviceTier?: string;
  };
}

export interface FlagEvaluationResult<T extends FlagValue = FlagValue> {
  readonly key: string;
  readonly value: T;
  readonly variant?: string;
  readonly reason: EvaluationReason;
  readonly errorCode?: "FLAG_NOT_FOUND" | "TYPE_MISMATCH" | "INVALID_CONTEXT" | "PROVIDER_NOT_READY" | "GENERAL";
  readonly metadata?: Readonly<Record<string, string | number | boolean>>;
}

export interface BulkEvaluationResult {
  readonly flags: readonly FlagEvaluationResult[];
  readonly backendRevision?: string;
}

export interface BackendHealth {
  readonly backend: BackendId;
  readonly healthy: boolean;
  readonly latencyMs: number;
  readonly revision?: string;
  readonly message?: string; // 严禁包含 URL 凭证或 Token
}

export interface FlagBackendAdapter {
  readonly id: BackendId;

  evaluateFlag(
    key: string,
    defaultValue: FlagValue,
    trustedContext: TrustedEvaluationContext,
    signal?: AbortSignal,
  ): Promise<FlagEvaluationResult>;

  evaluateAllPublicFlags(
    publicSchemas: ReadonlyArray<{ key: string; type: string; defaultValue: FlagValue }>,
    trustedContext: TrustedEvaluationContext,
    signal?: AbortSignal,
  ): Promise<BulkEvaluationResult>;

  healthCheck(signal?: AbortSignal): Promise<BackendHealth>;
}
```

> **Cloudflare Flagship 适配器实现要点**：在 Cloudflare Workers 内直接注入 `env.FLAGSHIP` Binding（无需任何 API Token），调用 `env.FLAGSHIP.getBooleanDetails(key, defaultValue, flatContext)` / `getStringDetails(...)` 获取完整 `{ value, variant, reason, errorCode }`；所有 `Date` 统一序列化为 ISO 8601 字符串，且单次请求对同一 key 仅求值一次。注意 Flagship 配置变更存在约 **30s 边缘传播窗口**，禁用开关即作为全局 **Kill Switch** 立即返回默认变体。

#### Go（源站 API Gateway / 内网微服务共用抽象）

```go
package openfeaturegw

import "context"

type BackendID string

const (
	BackendSelfHosted BackendID = "selfhosted"
	BackendCloudflare BackendID = "cloudflare"
	BackendGuance     BackendID = "guance"
)

type TrustedContext struct {
	TargetingKey  string            `json:"targetingKey"`
	Authenticated bool              `json:"authenticated"`
	UserID        string            `json:"userId,omitempty"`
	TenantID      string            `json:"tenantId,omitempty"`
	Role          string            `json:"role"`
	Plan          string            `json:"plan,omitempty"`
	IsInternal    bool              `json:"isInternal"`
	Environment   string            `json:"environment"`
	ClientAttrs   map[string]string `json:"clientAttrs,omitempty"`
}

type FlagSchemaEntry struct {
	Key          string
	Type         string
	DefaultValue any
}

type EvaluationResult struct {
	Key       string         `json:"key"`
	Value     any            `json:"value"`
	Variant   string         `json:"variant,omitempty"`
	Reason    string         `json:"reason"`
	ErrorCode string         `json:"errorCode,omitempty"`
	Metadata  map[string]any `json:"metadata,omitempty"`
}

type BackendHealth struct {
	Backend   BackendID `json:"backend"`
	Healthy   bool      `json:"healthy"`
	LatencyMs int64     `json:"latencyMs"`
	Revision  string    `json:"revision,omitempty"`
}

type FlagBackendAdapter interface {
	ID() BackendID
	EvaluateFlag(ctx context.Context, entry FlagSchemaEntry, tc TrustedContext) (EvaluationResult, error)
	EvaluateAllPublicFlags(ctx context.Context, entries []FlagSchemaEntry, tc TrustedContext) ([]EvaluationResult, string, error)
	HealthCheck(ctx context.Context) BackendHealth
}
```

### 2.5 自建确定性分桶算法（保证单调放量不回跳）

`SelfHostedAdapter` 内置规则引擎使用标准 **SHA-256 前 4 字节大端无符号整数模 10000**（精度 `0.01%`）：

$$\text{bucket} = \frac{\text{uint32\_be}\left(\text{SHA256}(\text{flagKey} + \text{":"} + \text{targetingKey})[0..4]\right) \bmod 10000}{100.0} \in [0, 100)$$

- 当灰度比例从 `10%` 提升至 `30%` 时，原先满足 $\text{bucket} < 10$ 的全部用户必然满足 $\text{bucket} < 30$，**严格单调不跳变**。
- 规则求值固定顺序：`1. Enabled == false (Kill Switch -> DISABLED)` → `2. 顺序条件规则匹配（若匹配条件但未落入该规则百分比，继续向下匹配）` → `3. 默认变体 (DEFAULT)`。

### 2.6 网关环境变量与 Secret/Binding 清单

| 变量 / Binding 名 | 级别 | 示例值 / 来源 | 用途说明 |
|---|---|---|---|
| `FLAG_BACKEND` | 公开配置 | `selfhosted` (`cloudflare` / `guance`) | 全局默认求值后端 |
| `FLAG_ENV` | 公开配置 | `prod` (`staging` / `dev`) | 当前运行环境标识 |
| `FLAG_UPSTREAM_TIMEOUT_MS` | 公开配置 | `450` | 访问上游后端的硬超时阈值（毫秒） |
| `FLAG_ANON_COOKIE_SECRET` | **Secret** | Vault `kv/<env>/services/feature-flags/admin/*` | 为匿名访客签发防篡改稳定 `anon_tk` 的 HMAC 密钥 |
| `SESSION_VERIFY_PUBLIC_KEY` / `ACCOUNTS_INTROSPECT_URL` | 公开/内网 | `accounts.svc.plus` JWKS / 内网校验 | 验证用户 JWT / `xc_session` 提取可信 `userId`/`tenantId`/`role` |
| `FLAGD_OFREP_URL` | 内网配置 | `http://flagd.internal:8016` | 自建 `flagd` 后端地址（使用内置 KV 引擎时可留空） |
| `env.FLAGSHIP` | **Worker Binding** | Wrangler `flagship` binding (`app_id`) | Workers 内零 Token 调用 Cloudflare Flagship |
| `CLOUDFLARE_FLAGSHIP_EVAL_TOKEN` | **Secret** | Vault `backends/cloudflare-flagship` | 仅非 Workers 环境调用 Flagship Evaluation API 时使用 |
| `GFEATURE_ENDPOINT` | 内网/网关配置 | `https://cn6-openway.guance.com` | 观测云 DataWay 地址（按环境核对 Vault `runtime/gfeature`） |
| `GFEATURE_CLIENT_TOKEN` | **Secret** | Vault `runtime/gfeature` | 观测云服务端 Token（严禁出网关） |
| `GFEATURE_ENVIRONMENT` | 公开配置 | `xworkmate_web_canary_cohort` / `prod` | 观测云已发布环境 Key |

---

## 3. 关键流程时序图

### 3.1 正常批量求值 + `ETag / 304` 缓存命中流程

```mermaid
sequenceDiagram
  autonumber
  participant Client as Web / Flutter Client
  participant GW as OFREP v1 Facade Gateway
  participant Cache as ETag Negotiator
  participant Router as Static Router
  participant Backend as Active FlagBackendAdapter
  participant OTel as OTel / Structured Log

  Client->>GW: POST /ofrep/v1/evaluate/flags (Cookie: xc_session, context: {appVersion, platform})
  GW->>GW: 验签 xc_session -> 构建 TrustedContext & 过滤 publicKeys
  GW->>Cache: 计算 ETag = W/"rev1-ctxHash" (无 If-None-Match)
  Cache-->>GW: Cache MISS
  GW->>Router: evaluateAllPublicFlags(publicKeys, TrustedContext, timeout=450ms)
  Router->>Backend: 批量求值
  Backend-->>Router: flags 结果 + backendRevision
  Router-->>GW: BulkEvaluationResult
  GW--)OTel: 记录求值事件 (cache_status=MISS, latency_ms, targetingKey_hash)
  GW-->>Client: 200 OK (ETag: W/"rev1-ctxHash", flags: [...])

  Note over Client,GW: 30 秒后客户端轮询或页面切换再次发起批量求值
  Client->>GW: POST /ofrep/v1/evaluate/flags (If-None-Match: W/"rev1-ctxHash")
  GW->>GW: 验签 xc_session -> 构建 TrustedContext
  GW->>Cache: 比对 If-None-Match == 当前 W/"rev1-ctxHash"
  Cache-->>GW: Cache 304 HIT (无需请求上游后端)
  GW--)OTel: 记录求值事件 (cache_status=304, latency_ms=1)
  GW-->>Client: 304 Not Modified (空响应体)
```

### 3.2 上下文防伪造与内部开关隔离流程

```mermaid
sequenceDiagram
  autonumber
  participant Attacker as 恶意客户端 (普通租户)
  participant GW as OFREP v1 Facade Gateway
  participant Auth as Session / JWT Verifier
  participant Sanitizer as Context Sanitizer & Schema Guard
  participant Backend as FlagBackendAdapter

  Attacker->>GW: POST /ofrep/v1/evaluate/flags/ops.litellm-live-model-discovery
  Note right of Attacker: 试图探测 internal 开关
  GW->>Sanitizer: 检查 flags.schema.yaml exposure
  Sanitizer-->>GW: exposure == internal (拒绝公网访问)
  GW-->>Attacker: 404 Not Found (errorCode: FLAG_NOT_FOUND, 不泄露内部存在性)

  Attacker->>GW: POST /ofrep/v1/evaluate/flags (伪造 context: {role: "admin", isInternal: true, plan: "enterprise"})
  GW->>Auth: 校验 xc_session / Bearer JWT
  Auth-->>GW: 真实身份 {userId: "u_88", tenantId: "t_99", role: "tenant", isInternal: false}
  GW->>Sanitizer: 清洗客户端 context (仅保留 appVersion/platform, 强制覆盖 role="tenant", isInternal=false)
  Sanitizer->>Backend: evaluateAllPublicFlags(publicKeys, TrustedContext{role: "tenant", isInternal: false})
  Backend-->>GW: 按普通 tenant 规则返回 (未命中 admin 白名单)
  GW-->>Attacker: 200 OK (仅含 public 开关且无越权变体, 零后端信息泄露)
```

### 3.3 上游后端超时 -> Fail-Safe 安全默认值降级流程

```mermaid
sequenceDiagram
  autonumber
  participant Client as Web / Flutter Client
  participant GW as OFREP v1 Facade Gateway
  participant Schema as flags.schema.yaml Store
  participant Backend as Guance / Flagship / flagd
  participant OTel as OTel Metrics & Alerting

  Client->>GW: POST /ofrep/v1/evaluate/flags
  GW->>Backend: evaluateAllPublicFlags (AbortSignal.timeout(450ms))
  Note over Backend: 上游网络抖动或 503 (> 450ms)
  Backend--xGW: TimeoutError / HTTP 503
  GW->>Schema: 读取所有 publicKeys 的安全 defaultValue
  Schema-->>GW: panel-ai-workspace-cloud-web=false, xworkmate-web-canary-cohort="stable"
  GW--)OTel: 上报 ofrep_fallback_total{backend, reason="UPSTREAM_TIMEOUT"} & ERROR SpanEvent
  GW-->>Client: 200 OK (Cache-Control: no-store, flags 全部取安全 defaultValue, reason="ERROR")
  Note over Client: 客户端无异常弹窗，平稳运行于既有稳定功能路径
```

---

## 4. 客户端接入示例

### 4.1 Web 端（`@openfeature/web-sdk` + `@openfeature/ofrep-web-provider`）

Web 客户端**不安装**任何观测云或 Cloudflare 专有客户端包，也**不配置任何 API Token**：

```typescript
// src/lib/featureFlags/ofrepClient.ts
import { OpenFeature } from "@openfeature/web-sdk";
import { OFREPWebProvider } from "@openfeature/ofrep-web-provider";

let initialized = false;

export async function initFeatureFlags(clientMeta: {
  appVersion: string;
  locale: string;
}): Promise<void> {
  if (initialized || typeof window === "undefined") return;

  const provider = new OFREPWebProvider({
    // 指向自有同域/子域网关，自动通过 credentials 携带 HttpOnly xc_session Cookie
    baseUrl: process.env.NEXT_PUBLIC_OFREP_GATEWAY_URL || "https://console.svc.plus",
    pollInterval: 60_000, // 60s 轮询，配合网关 ETag / 304 几乎零带宽开销
    fetchImplementation: (input, init) =>
      fetch(input, {
        ...init,
        credentials: "include",
      }),
  });

  // 仅传非敏感客户端环境属性；userId / role / tenantId 由网关从服务端会话注入
  await OpenFeature.setContext({
    appVersion: clientMeta.appVersion,
    platform: "web",
    locale: clientMeta.locale,
  });

  await OpenFeature.setProviderAndWait(provider);
  initialized = true;
}

export function getFeatureFlagClient() {
  return OpenFeature.getClient("xworkmate-web");
}

// 业务读取示例（只依赖 OpenFeature Client + 统一安全 defaultValue）：
// const showCloudWorkspace = getFeatureFlagClient().getBooleanValue("panel-ai-workspace-cloud-web", false);
```

> 当用户在前端完成登录或退出登录时，调用一次 `await OpenFeature.setContext({ ...currentContext, sessionEpoch: String(Date.now()) })`，即可触发 `OFREPWebProvider` 立即重新向网关批量拉取新身份下的开关快照。

### 4.2 Flutter 五端客户端（OpenFeature / OFREP 封装 + 本地持久化缓存）

针对 `xworkmate-app`（iOS / Android / macOS / Windows / Linux），提供零第三方锁定、支持冷启动秒开与 `ETag / 304` 持久化的轻量 `OfrepFeatureFlagRepository`：

```dart
// lib/runtime/feature_flags/ofrep_feature_flag_client.dart
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

class FlagValueDetail<T> {
  const FlagValueDetail({
    required this.key,
    required this.value,
    required this.reason,
    this.variant,
  });

  final String key;
  final T value;
  final String reason;
  final String? variant;
}

class OfrepFeatureFlagClient {
  OfrepFeatureFlagClient({
    required this.gatewayBaseUrl,
    required this.prefs,
    required this.tokenProvider,
    http.Client? httpClient,
  }) : _http = httpClient ?? http.Client();

  static const _cachePayloadKey = 'ofrep.flags.cache.v1.payload';
  static const _cacheEtagKey = 'ofrep.flags.cache.v1.etag';
  static const _anonIdKey = 'ofrep.flags.anon_targeting_key.v1';

  final Uri gatewayBaseUrl;
  final SharedPreferences prefs;
  final Future<String?> Function() tokenProvider;
  final http.Client _http;

  final Map<String, Map<String, dynamic>> _memoryFlags = {};

  /// 1. 应用冷启动同步加载上一次持久化快照（0 网络阻塞，离线可用）
  void hydrateFromDisk() {
    final raw = prefs.getString(_cachePayloadKey);
    if (raw == null || raw.isEmpty) return;
    try {
      final decoded = jsonDecode(raw) as Map<String, dynamic>;
      final list = decoded['flags'] as List<dynamic>? ?? const [];
      _memoryFlags
        ..clear()
        ..addEntries(
          list.whereType<Map<String, dynamic>>().map((f) => MapEntry(f['key'] as String, f)),
        );
    } catch (_) {
      // 损坏缓存自动忽略，回退代码传入的 defaultValue
    }
  }

  /// 2. 异步向自有 OFREP v1 网关批量刷新（支持 ETag / 304 Not Modified）
  Future<void> refresh({
    required String appVersion,
    required String platform,
    required String locale,
  }) async {
    final anonKey = _getOrCreateAnonKey();
    final jwt = await tokenProvider();
    final cachedEtag = prefs.getString(_cacheEtagKey);

    final headers = <String, String>{
      'Content-Type': 'application/json',
      if (jwt != null && jwt.isNotEmpty) 'Authorization': 'Bearer $jwt',
      if (cachedEtag != null && cachedEtag.isNotEmpty) 'If-None-Match': cachedEtag,
    };

    final body = jsonEncode({
      'context': {
        'targetingKey': anonKey, // 已登录时网关会用 JWT sub 覆盖；未登录时保持设备级稳定分桶
        'appVersion': appVersion,
        'platform': platform,
        'locale': locale,
      },
    });

    try {
      final response = await _http
          .post(gatewayBaseUrl.resolve('/ofrep/v1/evaluate/flags'), headers: headers, body: body)
          .timeout(const Duration(milliseconds: 1500));

      if (response.statusCode == 304) {
        return; // 快照未变化，继续使用内存与本地缓存
      }
      if (response.statusCode == 200) {
        final decoded = jsonDecode(response.body) as Map<String, dynamic>;
        final list = decoded['flags'] as List<dynamic>? ?? const [];
        _memoryFlags
          ..clear()
          ..addEntries(
            list.whereType<Map<String, dynamic>>().map((f) => MapEntry(f['key'] as String, f)),
          );
        await prefs.setString(_cachePayloadKey, response.body);
        final nextEtag = response.headers['etag'];
        if (nextEtag != null && nextEtag.isNotEmpty) {
          await prefs.setString(_cacheEtagKey, nextEtag);
        }
      }
    } catch (_) {
      // 网络离线或超时静默保留上次缓存 / defaultValue，绝不阻塞 UI
    }
  }

  /// 3. 账号切换 / 退出登录时立即清空旧身份缓存与 ETag，防止跨账号串状态
  Future<void> onIdentityChanged({
    required String appVersion,
    required String platform,
    required String locale,
  }) async {
    _memoryFlags.clear();
    await prefs.remove(_cachePayloadKey);
    await prefs.remove(_cacheEtagKey);
    await refresh(appVersion: appVersion, platform: platform, locale: locale);
  }

  bool getBooleanValue(String key, {required bool defaultValue}) {
    final entry = _memoryFlags[key];
    final val = entry?['value'];
    return val is bool ? val : defaultValue;
  }

  String getStringValue(String key, {required String defaultValue}) {
    final entry = _memoryFlags[key];
    final val = entry?['value'];
    return val is String ? val : defaultValue;
  }

  String _getOrCreateAnonKey() {
    final existing = prefs.getString(_anonIdKey);
    if (existing != null && existing.isNotEmpty) return existing;
    final created = 'anon_${DateTime.now().microsecondsSinceEpoch}';
    prefs.setString(_anonIdKey, created);
    return created;
  }
}
```

---

## 5. 测试与验收矩阵 & 生命周期治理

### 5.1 自动化测试与验收矩阵

| 类别 | 用例编号 | 测试场景 | 预期断言标准 |
|---|---|---|---|
| **协议一致性** | `TC-OFREP-01` | 使用官方 `@openfeature/ofrep-web-provider` 连接网关初始化与轮询 | `PROVIDER_READY` 正常触发，`getBooleanDetails` / `getStringDetails` 拿到精确 `value`/`variant`/`reason` |
| | `TC-OFREP-02` | 携带相同上下文与 `If-None-Match` 重复请求批量接口 | 返回 `304 Not Modified`、空响应体、不触发上游后端调用 |
| | `TC-OFREP-03` | 上下文超 4KB 或嵌套超过 2 层 | 返回 `400 Bad Request` 及标准 `{ "errorCode": "INVALID_CONTEXT" }` |
| | `TC-OFREP-04` | 触发网关限流阈值 | 返回 `429 Too Many Requests` 且包含合法整数 `Retry-After` 头，`OFREPWebProvider` 自动退避不狂刷 |
| **安全与防泄漏** | `TC-SEC-01` | 批量求值与单键求值请求 `exposure: internal` 的 Flag | 批量结果绝不包含该 key；单键求值返回 `404 FLAG_NOT_FOUND`（与不存在的 key 响应完全一致） |
| | `TC-SEC-02` | 普通租户在请求 body 中伪造 `{"context": {"role": "admin", "isInternal": true}}` | 网关强制用 Session/JWT 中的 `role: "tenant"` 覆盖，绝不命中管理员白名单规则 |
| | `TC-SEC-03` | 扫描所有 `200`/`4xx`/`5xx` 响应体、响应头与网关日志输出 | 正则断言零 `GFEATURE_CLIENT_TOKEN`、`CLOUDFLARE_FLAGSHIP_EVAL_TOKEN`、内网 IP 或用户明文邮箱 |
| **分桶单调性** | `TC-BKT-01` | 固定 10,000 个 `targetingKey`，将某 Flag 比例从 `10%` 调至 `30%` | 原先命中的 ~1,000 个用户 **100% 继续命中**（零回跳），总命中率落在 `30% ± 1.2%` |
| | `TC-BKT-02` | 未登录客户端不传 `targetingKey` 连续请求 10 次 | 网关签发/提取稳定匿名标识，10 次分桶结果完全一致，不发生随机闪烁 |
| **故障演练** | `TC-FAIL-01` | 注入上游后端 `600ms` 延迟（超过 `450ms` 超时阈值）或返回 `503` | 网关在 `<= 500ms` 内返回 `200 OK`，所有值为 `flags.schema.yaml` 安全默认值，`reason: "ERROR"`，`Cache-Control: no-store`，同时 OTel `ofrep_fallback_total` 指标 +1 |
| | `TC-FAIL-02` | 一键切换 `FLAG_BACKEND` 从 `selfhosted` → `guance` → `cloudflare` | 客户端零发版、零报错，OTel 日志/指标字段格式与维度 100% 保持一致 |

### 5.2 Flag 全生命周期治理闭环

```text
[1. 声明 Schema] PR 提交 flags.schema.yaml (必填 owner + expiresAt, defaultValue 设为关闭/旧逻辑)
       │
[2. 暗发布代码] 业务代码接入 OpenFeature Client 读取开关，合并上线（此时线上 100% 走旧逻辑）
       │
[3. 内部白名单] 后端开启 role in [admin, operator] -> true，内部验证 OTel / RUM 指标无异常
       │
[4. 单调比例灰度] 按 10% -> 30% -> 50% 递增，对比实验组与对照组错误率 / P95 延迟
       │         (任一阶段异常：一键 Disable 触发 Kill Switch 或秒切回 0%，无需重新发版)
[5. 100% 全量] 稳定观察一个业务周期（3~7 天）
       │
[6. 清理业务代码] 移除代码中的 if/else 旧分支与开关读取调用，发版上线
       │
[7. 下线 Schema 与后端] 最后从 flags.schema.yaml 及 Flagship/观测云/flagd 中归档删除该开关
```

> **严格遵守删除顺序（Delete Flags Last）**：必须先部署移除了开关调用的代码，确认无旧版本客户端仍在求值后，再从 `flags.schema.yaml` 与后端平台删除开关；CI 每日巡检 `expiresAt`，逾期未清理的临时开关在 PR 检查中输出告警以防技术债堆积。

---

## 6. 分阶段实施计划（Phase 1 ~ Phase 4）

| 阶段 | 范围与核心交付物 | 验收标准 | 回滚方式 |
|---|---|---|---|
| **Phase 1：契约、源站权威 OFREP v1 核心网关与自建后端** | 1. 建立 `flags.schema.yaml`、`flags.rules.yaml` 与 CI Schema 校验脚本；<br>2. 在**源站/内网权威网关**（`shipyard-kit/portal` Node.js BFF 与/或 `shipyard-kit/accounts` Go 服务，共用同一契约）实现 `/ofrep/v1/evaluate/flags` 与 `/{key}`、内网权威 Session/JWT 上下文清洗、`exposure: public` 过滤、`ETag/304`、`429 Retry-After`；<br>3. 实现 `SelfHostedAdapter`（内置单调 SHA-256 规则引擎 + 可选对接内网 `flagd`）与统一 OTel 观测钩子；`shipyard-kit/frontend-router` CF Worker 仅作为薄边缘透传与 `304` 加速层（DNS-only 直连源站同样完整可用）。 | `TC-OFREP-01~04`、`TC-SEC-01~03`、`TC-BKT-01~02`、`TC-FAIL-01` 单元测试与集成测试 100% 通过；源站直连与经边缘转发双路径契约一致。 | 旁路边缘 Worker 或将源站 OFREP 路由切回静态默认响应，客户端自动落回本地 `defaultValue`。 |
| **Phase 2：Web 与 Flutter 客户端标准接入** | 1. Web (`portal` / `xworkmate-ui`) 接入 `@openfeature/web-sdk` + `@openfeature/ofrep-web-provider`；<br>2. Flutter (`xworkmate-app`) 落地 `OfrepFeatureFlagClient`（冷启动磁盘缓存 + `ETag/304` + 账号切换缓存清理），桥接现有 `AppCapabilities`。 | Web 与 Flutter 真机/模拟器实测：冷启动 0 阻塞、抓包确认零第三方 Token、第二次刷新命中 `304`、账号登出立即清除旧开关缓存。 | 客户端环境变量切回本地静态配置模式，无需后端改动。 |
| **Phase 3：Cloudflare Flagship & 观测云双适配器** | 1. 实现 `CloudflareFlagshipAdapter`（Workers 原生 `env.FLAGSHIP` Binding `*Details` + 本地 `wrangler flagship flags pull` 开发流）；<br>2. 实现 `GuanceAdapter`（服务端代理 `https://cn6-openway.guance.com` + RUM 上下文关联，读取 Vault `runtime/gfeature`）；<br>3. 打通 `FLAG_BACKEND` 全局切换与前缀静态路由（`ui.*`、`exp.*`、`ops.*`）。 | 三后端切换一致性测试（`TC-FAIL-02`）全绿；观测云 OTel 看板可按 `flag_key` + `variant` + `backend` 下钻查看求值量与耗时。 | 将 `FLAG_BACKEND` 一键改回 `selfhosted`（秒级环境变量切换）。 |
| **Phase 4：运营控制面联动与生命周期巡检** | 1. 将网关状态与 `flags.schema.yaml` 接入 `/panel/ops/feature-flags` 运营管理面（只读巡检、后端健康检查、紧急 Kill Switch）；<br>2. 增加 GitHub Actions `expiresAt` 僵尸开关巡检与灰度放量演练 SOP。 | 完成一次完整 `0% -> 内部白名单 -> 10% -> 模拟超时自动降级 -> 一键 Kill Switch 回滚` 端到端演练并归档证据。 | 运营面插件可通过自身开关独立停用，不影响网关数据面求值。 |

### 已落地基线 PR 与关联契约

| 仓库 | PR | 说明 |
| --- | --- | --- |
| `shipyard-platform/gitops` | [`#1350`](https://github.com/shipyard-platform/gitops/pull/1350) | 登记可选插件 `@ai-workspace-lab/dsh-gfeature-flags`（`built_in: false`, `enabled: false`, `removable: true`） |
| `shipyard-platform/gitops` | [`#1353`](https://github.com/shipyard-platform/gitops/pull/1353) | 定义多后端 OpenFeature Vault KV v2 路径契约与三权分立 ACL 策略（`docs/feature-flags-openfeature-vault-kv.md`） |
| `shipyard-kit/portal` | [`#716`](https://github.com/shipyard-kit/portal/pull/716) | 声明式 `/panel/ai-workspace` 插件与 OpenFeature 服务端求值器（`GET /api/feature-flags`） |
| `shipyard-kit/portal` | [`#717`](https://github.com/shipyard-kit/portal/pull/717) | 对齐连字符 Flag Key（`panel-ai-workspace-cloud-web`）并发布至 `console.svc.plus` |
| `shipyard-kit/portal` | [`#720`](https://github.com/shipyard-kit/portal/pull/720) | 声明式 `/panel/ops/feature-flags` 多后端运营管理插件与 `/api/ops/feature-flags` BFF |
| `shipyard-kit/frontend-router` | [`#3`](https://github.com/shipyard-kit/frontend-router/pull/3) | 边缘 Worker `xc_aiws_cohort` 粘性灰度分桶与 CSP/SSO 透传（默认 `0%` canary） |
| `shipyard-platform/playbooks` | [`#1122`](https://github.com/shipyard-platform/playbooks/pull/1122) | FluxGate 双泳道（Stable `:3000` / Canary `:3001`）与按需 `xworkmate-web-canary.service` 模板 |
