---
title: Unified OpenFeature (OFREP v1) Feature Flag Gateway and Multi-Backend Routing Architecture Whitepaper
description: Defines a zero-vendor-SDK, zero-provider-token-exposure unified OFREP v1 Facade gateway architecture covering the flags.schema.yaml single contract, three pluggable backend adapters, ETag/304 conditional caching, Web/Flutter client onboarding, an 11-item automated acceptance matrix, and a four-phase rollout roadmap.
entity: open-platform
doc_type: whitepaper
lang: en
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

# Unified OpenFeature (OFREP v1) Feature Flag Gateway and Multi-Backend Routing Architecture

> **Core Architecture Principle**: Public clients (Web / Flutter Desktop & Mobile) carry **zero vendor SDKs, zero provider tokens, and zero internal flag exposure**. All public flag evaluations route uniformly through our own **OFREP v1 Facade Gateway**, which performs session authentication, anti-spoofing context sanitization, `flags.schema.yaml` public/internal allowlist filtering, `ETag / 304` conditional caching, and unified OpenTelemetry instrumentation before statically dispatching to pluggable backends (self-hosted `flagd`/rules engine, Cloudflare Flagship Binding, Guance Cloud GFeature).

---

## Background and Replacement Goals (Control Plane and Client Modular Evolution)

For dependency and artifact boundaries, see Sections 2 through 4 of the [Vendor-Neutral SDK Boundary Whitepaper](vendor-neutral-sdk-boundary-and-observability-whitepaper.md). The backend adapters below describe protocol-level invocations. When a vendor SDK is strictly required, it may only be integrated via a separately packaged optional FluxGate extension. The core emits neutral telemetry only; vendor-specific fields are mapped by the Collector at an isolated egress sink.

This design **replaces** earlier fragmented, static feature flag implementations:

- **Legacy State (To Be Replaced)**: Early `xworkmate` and `svc.plus` clients relied on static Flutter `config/feature_flags.yaml`, Web relied on local `portal` flags, and server side relied only on simple beta-group bucketing.
- **Multi-Client Scaling Pain Points**: Extending to **Web and five Flutter targets (iOS / Android / macOS / Windows / Linux)** surfaced three structural issues:
  1. **Flag changes require app releases**: Static configuration is bound to build artifacts, preventing second-level dynamic rollouts or emergency kill switches;
  2. **Inconsistent rules**: Flutter, Web, and backend each maintained separate flag definitions and evaluation logic, causing cross-client behavior drift for identically named capabilities;
  3. **Fragmented rollout and observability**: Beta groups, routing buckets, and telemetry metrics were scattered across layers, preventing correlated debugging by unified `flag_key` / `variant` / `backend`.

| Dimension | Legacy Approach (To Be Replaced) | Unified OFREP v1 Target Architecture |
| --- | --- | --- |
| **Source of Truth** | Flutter `config/feature_flags.yaml` + local Portal flags + server beta groups | Single GitOps contract `flags.schema.yaml` (`key` / `type` / `defaultValue` / `exposure` / `owner` / `expiresAt`) |
| **Change Activation** | Requires rebuild / client re-release | Second-level dynamic delivery + `ETag / 304` conditional caching; static `config/feature_flags.yaml` demoted solely to offline fail-safe `defaultValue` seed |
| **Rollout & Bucketing** | Simple server beta groups; inconsistent rules across clients | Unified monotonic SHA-256 deterministic hash bucketing (`10% → 30% → 50%` strictly non-regressing) + trusted server-side identity override |
| **Observability & Rollback** | Split rollout and monitoring; broken trace/debugging chain | Unified OpenTelemetry `ofrep_*` metrics/logs/SpanEvents (compatible with Guance/Prometheus/VictoriaStack) + one-click Kill Switch and timeout fail-safe |

---

## 0. Project Context Baseline (Confirmed Architecture Boundaries)

| Dimension | Confirmed Selection | Alignment with Existing Repos & Infra |
|---|---|---|
| **Gateway Runtime Form (Cloud-Neutral Core + Edge)** | **Authoritative Primary Entry (Core Origin / Intranet Gateway)**: Node.js BFF (`shipyard-kit/portal`) / Go (`shipyard-kit/accounts` or standalone OFREP service, sharing the same `flags.schema.yaml` contract)<br>**Fallback Edge Service (Optional Edge Acceleration Layer)**: Cloudflare Workers (TypeScript, `shipyard-kit/frontend-router`) | Origin owns authoritative identity truth, context sanitization, and multi-backend routing (direct DNS-only access and cross-cloud failover must be validated separately); CF Worker performs only thin pass-through, `ETag/304` caching acceleration, and optional edge proxying |
| **Target Clients (Unified Full-Stack Evolution)** | **Confirmed**: Web (`shipyard-kit/portal`, `xworkmate-ui` React/Next.js) + Flutter five platforms (`ai-workspace-lab/xworkmate-app` iOS/Android/macOS/Windows/Linux) | **Unified replacement/evolution** of Flutter's static `config/feature_flags.yaml` (kept as compile-time offline fail-safe `defaultValue` seed) and local Portal flag endpoints |
| **Default Backend** | Defaults to **`SelfHostedAdapter`** (GitOps rules + monotonic deterministic hash bucketing / `flagd`), pluggable on demand to **`GuanceAdapter`** (`cn6-openway.guance.com`) and **`CloudflareFlagshipAdapter`** | Credentials should be centrally managed in Vault `kv/<env>/services/feature-flags/*` (three-role separation ACL verified per environment) |
| **Observability Base (OTel Core Only)** | **Confirmed**: **OpenTelemetry SDK as the sole core APM / telemetry SDK** (standard OTel API + OTLP Metrics/Traces/Logs + structured JSON logs); Guance DataWay/RUM, Prometheus, VictoriaStack, etc. are **all optional downstream OTLP sinks (Optional Sinks)** | Zero proprietary APM SDK coupling in core code (no hardcoded `dd-trace` or vendor instrumentation SDKs); dispatched via standard OTLP Endpoint/Collector on demand |

---

## 1. Architecture Topology (Data Flow and Trust Boundaries)

```mermaid
flowchart TB
  subgraph Untrusted["Untrusted Public Client Domain (Zero 3rd-Party Tokens / Standard OFREP v1 Only)"]
    WebClient["Web App (@openfeature/web-sdk + @openfeature/ofrep-web-provider)"]
    FlutterClient["Flutter 5-Platform Client (OfrepFeatureFlagClient + Local Persistent Cache)"]
  end

  subgraph EdgeLayer["Degradable Edge Service Domain (Optional Thin Edge: Cloudflare Worker frontend-router)"]
    EdgePass["Edge Pass-Through & Rate Limit / ETag 304 Cache Acceleration (No core identity truth; DNS-only bypassable)"]
  end

  subgraph SchemaTruth["GitOps Single Contract Source of Truth"]
    SchemaYAML["flags.schema.yaml (key / type / defaultValue / exposure / owner / expiresAt)"]
  end

  subgraph Gateway["Authoritative Primary Entry: Origin / Intranet OFREP v1 Facade Gateway (Node.js Portal BFF / Go Accounts or Standalone)"]
    RateLimit["1. Origin Rate Limiter & Backpressure Guard (429 + Retry-After)"]
    AuthExtractor["2. Authoritative Identity Extractor (Verifies xc_session / Bearer JWT or issues stable anon ID)"]
    CtxSanitizer["3. Context Sanitizer (Size & depth limits + trusted server attrs overwrite client input)"]
    ExposureFilter["4. Public/Internal Allowlist Filter (Public traffic evaluates exposure == public flags only)"]
    ETagCache["5. Origin Conditional Cache (Computes SchemaRev + ContextHash -> ETag / If-None-Match 304)"]
    ObsHook["6. Unified Observability Middleware (OTel Metrics & Span Event + redacted structured logs + RUM tags)"]
    StaticRouter["7. Static Router (Global FLAG_BACKEND + Env + Flag prefix map / No implicit cascading fallback)"]
    FailSafe["8. Fail-Safe Degrader (Timeout 450ms or backend fault -> fallback to Schema defaultValue)"]
  end

  subgraph Backends["Pluggable Backend Domain (Server Intranet / Vault Secret Store)"]
    SelfHosted["SelfHostedAdapter (Self-hosted flagd gRPC-HTTP-OFREP or DB-KV monotonic hash rules engine)"]
    Guance["GuanceAdapter (Guance DataWay cn6-openway.guance.com / Remote OFREP)"]
    CFFlagship["CloudflareFlagshipAdapter (Origin Server Evaluate Token or internal Edge Binding proxy)"]
  end

  subgraph Telemetry["Unified Observability Core & Optional Downstream Plane (OpenTelemetry SDK Core Only)"]
    OTelCore["Core: Standard OpenTelemetry SDK / OTLP Collector (feature_flag.*, latency_ms, cache_status)"]
    OptionalSinks["Optional Downstream Sinks (Guance DataWay / Prometheus / VictoriaStack / Structured Log Archive)"]
  end

  WebClient -->|"POST /ofrep/v1/evaluate/flags (via edge or direct to origin)"| EdgePass
  FlutterClient -->|"POST /ofrep/v1/evaluate/flags (via edge or direct to origin)"| EdgePass
  EdgePass -->|"Pass Cookie / Authorization / If-None-Match"| RateLimit

  RateLimit --> AuthExtractor
  AuthExtractor --> CtxSanitizer
  SchemaYAML -.->|"Compile-time mount / GitOps hot sync"| ExposureFilter
  SchemaYAML -.->|"Supplies safe defaultValue"| FailSafe
  CtxSanitizer --> ExposureFilter
  ExposureFilter --> ETagCache
  ETagCache -->|"On 304 miss"| ObsHook
  ObsHook --> StaticRouter

  StaticRouter -->|"ops.* or FLAG_BACKEND=selfhosted"| SelfHosted
  StaticRouter -->|"exp.* or FLAG_BACKEND=guance"| Guance
  StaticRouter -->|"ui.* or FLAG_BACKEND=cloudflare"| CFFlagship

  SelfHosted -.->|"Timeout / 5xx"| FailSafe
  Guance -.->|"Timeout / 5xx"| FailSafe
  CFFlagship -.->|"errorCode / Exception"| FailSafe

  ObsHook -->|"Standard OTLP async non-blocking emit (zero vendor SDK / zero PII)"| OTelCore
  OTelCore -.->|"Pluggable export on demand"| OptionalSinks
```

---

## 2. Directory Layout and Core Interface Contracts

### 2.1 Recommended Repository and Directory Structure

```text
# 1) Authoritative primary entry (origin / intranet gateway: shipyard-kit/portal Node.js BFF or shipyard-kit/accounts Go service, sharing one schema)
services/ofrep-core-gateway/
├── schema/
│   ├── flags.schema.yaml                      # Single flag contract source of truth (shared by Node.js and Go)
│   ├── flags.rules.yaml                       # SelfHosted rules engine config (Kill Switch / ordered rules / % bucketing)
│   └── validate-schema.ts                     # CI validator (forbids missing owner/expiresAt, validates monotonic bucketing & types)
├── src/                                       # Node.js BFF (portal/src/server/ofrep/) or Go (accounts/internal/ofrep/)
│   ├── handler.ts                             # Authoritative routes (/ofrep/v1/evaluate/flags & /ofrep/v1/evaluate/flags/:key)
│   ├── types/{ofrep,adapter}.ts               # Standard OFREP v1 request/response & unified FlagBackendAdapter interface
│   ├── security/{auth-context,context-sanitizer,exposure-guard}.ts
│   ├── cache/etag.ts                          # Weak ETag generation (W/"<rev>-<ctxHash>") & If-None-Match 304 evaluation
│   ├── router/static-router.ts                # Global FLAG_BACKEND + Flag prefix static routing + timeout Fail-Safe wrapper
│   ├── adapters/{self-hosted,guance,cloudflare-flagship}.ts
│   └── telemetry/otel-hook.ts                 # Unified evaluation observability middleware (OTel Metrics/SpanEvent + redacted JSON logs)
└── test/
    └── {ofrep-conformance,security-boundary,bucketing-monotonicity,failsafe-degradation}.test.ts

# 2) Degradable edge service (optional thin edge layer: shipyard-kit/frontend-router Cloudflare Worker)
frontend-router/src/ofrep-edge-proxy.ts        # Thin pass-through, outer rate limiting, ETag/304 edge cache acceleration (stateless, bypassable anytime)
```

### 2.2 Complete Example of Single Contract File `flags.schema.yaml`

```yaml
schemaVersion: 1
revision: "2026.12.28-r1"

# Static prefix routing table (falls back to FLAG_BACKEND env var when no prefix matches)
routing:
  defaultBackend: selfhosted # selfhosted | cloudflare | guance
  prefixOverrides:
    "ui.": cloudflare
    "exp.": guance
    "ops.": selfhosted
  upstreamTimeoutMs: 450

# Allowlist of non-sensitive client-supplied context attributes (all other client fields are dropped)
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
    description: "Controls whether the Cloud Web AI Workspace is embedded in the /panel left sidebar"
    variants:
      off: false
      on: true

  - key: "xworkmate-web-canary-cohort"
    type: string
    defaultValue: "stable"
    exposure: public
    owner: "team-platform-sre"
    expiresAt: "2027-03-31T00:00:00Z"
    description: "Routes Web workspace traffic to either the stable (:3000) or canary (:3001) lane"
    variants:
      stable: "stable"
      canary: "canary"

  - key: "ui.mobile-compact-composer"
    type: boolean
    defaultValue: false
    exposure: public
    owner: "team-client-flutter"
    expiresAt: "2027-02-28T00:00:00Z"
    description: "Flutter mobile compact input bar experiment flag (prefix-routed to Cloudflare Flagship)"
    variants:
      control: false
      treatment: true

  - key: "ops.litellm-live-model-discovery"
    type: boolean
    defaultValue: true
    exposure: internal
    owner: "team-ai-gateway"
    expiresAt: "2027-06-30T00:00:00Z"
    description: "Server-internal only: controls whether litellm-rs enables upstream /models live discovery (never exposed to public clients)"
    variants:
      disabled: false
      enabled: true
```

### 2.3 OFREP v1 API Contract Specification

#### 1) Bulk Evaluation: `POST /ofrep/v1/evaluate/flags`
- **Request Headers**:
  - `Content-Type: application/json`
  - `Cookie: xc_session=...` or `Authorization: Bearer <user_jwt>` (optional; anonymous requests use a stable device ID)
  - `If-None-Match: W/"2026.12.28-r1-9f3a1c8e"` (optional)
- **Request Body**:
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
  *(Note: the client-supplied `"role": "admin"` is dropped by the gateway sanitizer and overwritten with the verified server-side identity.)*
- **Response `200 OK`**:
  - Headers:
    - `Content-Type: application/json; charset=utf-8`
    - `ETag: W/"2026.12.28-r1-9f3a1c8e"`
    - `Cache-Control: private, max-age=15, must-revalidate`
    - `X-OFREP-Cache: MISS`
  - Body (**contains only `exposure: public` flags; `ops.litellm-live-model-discovery` is strictly filtered out**):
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
- **Response `304 Not Modified`**: Returns an empty body in `< 2ms` when `If-None-Match` matches the computed `ETag` over `SchemaRevision + TrustedContextHash + BackendConfigRevision`.

#### 2) Single-Key Evaluation: `POST /ofrep/v1/evaluate/flags/{key}`
- If `{key}` does not exist, or if a public request asks for an `exposure: internal` `{key}`, always return **`404 Not Found`** (never leak the existence of internal flags):
  ```json
  {
    "key": "ops.litellm-live-model-discovery",
    "errorCode": "FLAG_NOT_FOUND",
    "errorDetails": "Flag not found"
  }
  ```
- Error Code Mapping Table:
  - `400 Bad Request` → `{ "errorCode": "INVALID_CONTEXT", "errorDetails": "Context exceeds 4KB or max depth 2" }`
  - `401 Unauthorized` / `403 Forbidden` → Corrupted or invalid auth credential
  - `404 Not Found` → `{ "key": "...", "errorCode": "FLAG_NOT_FOUND", "errorDetails": "..." }`
  - `429 Too Many Requests` → Header `Retry-After: 5` + `{ "errorCode": "GENERAL", "errorDetails": "Rate limit exceeded" }`
  - Upstream timeouts / 500s **never propagate 500 to clients**; they trigger **Fail-Safe** returning `200 OK` (`value: schema.defaultValue`, `reason: "ERROR"`, `errorCode: "GENERAL"`), keeping client core flows uninterrupted.

### 2.4 Core `FlagBackendAdapter` Interface Definitions (TypeScript & Go)

#### TypeScript (Cloudflare Workers / Node.js Gateway)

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

/** Trusted context after gateway auth and allowlist sanitization (clients cannot spoof server attributes) */
export interface TrustedEvaluationContext {
  readonly targetingKey: string; // userId when authenticated, or gateway-issued stable anonId when anonymous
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
  readonly message?: string; // Must never include URL credentials or tokens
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

> **Cloudflare Flagship Adapter Implementation Notes**: Inside Cloudflare Workers, inject `env.FLAGSHIP` binding directly (no API token required) and invoke `env.FLAGSHIP.getBooleanDetails(key, defaultValue, flatContext)` / `getStringDetails(...)` to obtain full `{ value, variant, reason, errorCode }`. Serialize all `Date` values to ISO 8601 strings, and evaluate each key at most once per request. Note that Flagship config changes incur an ~**30s edge propagation window**; disabling a flag acts as a global **Kill Switch** returning the default variant immediately.

#### Go (Origin API Gateway / Intranet Microservice Shared Abstraction)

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

### 2.5 Self-Hosted Deterministic Bucketing Algorithm (Monotonic Non-Regressing Rollouts)

The rules engine built into `SelfHostedAdapter` computes the **first 4 bytes of SHA-256 as a big-endian unsigned integer modulo 10000** (`0.01%` precision):

$$\text{bucket} = \frac{\text{uint32\_be}\left(\text{SHA256}(\text{flagKey} + \text{":"} + \text{targetingKey})[0..4]\right) \bmod 10000}{100.0} \in [0, 100)$$

- When rollout increases from `10%` to `30%`, every user satisfying $\text{bucket} < 10$ necessarily satisfies $\text{bucket} < 30$ — **strictly monotonic with zero regression**.
- Rule evaluation follows a fixed precedence: `1. Enabled == false (Kill Switch -> DISABLED)` → `2. Ordered conditional rule matching (if condition matches but misses rule percentage, continue evaluating downward)` → `3. Default variant (DEFAULT)`.

### 2.6 Gateway Environment Variables and Secret/Binding Inventory

| Variable / Binding Name | Classification | Example Value / Source | Purpose |
|---|---|---|---|
| `FLAG_BACKEND` | Public config | `selfhosted` (`cloudflare` / `guance`) | Global default evaluation backend |
| `FLAG_ENV` | Public config | `prod` (`staging` / `dev`) | Current runtime environment identifier |
| `FLAG_UPSTREAM_TIMEOUT_MS` | Public config | `450` | Hard timeout threshold for upstream backends (ms) |
| `FLAG_ANON_COOKIE_SECRET` | **Secret** | Vault `kv/<env>/services/feature-flags/admin/*` | HMAC secret for signing tamper-proof stable `anon_tk` for anonymous visitors |
| `SESSION_VERIFY_PUBLIC_KEY` / `ACCOUNTS_INTROSPECT_URL` | Public / Intranet | `accounts.svc.plus` JWKS / intranet introspect | Verifies user JWT / `xc_session` to extract trusted `userId`/`tenantId`/`role` |
| `FLAGD_OFREP_URL` | Intranet config | `http://flagd.internal:8016` | Self-hosted `flagd` backend address (optional when using built-in KV engine) |
| `env.FLAGSHIP` | **Worker Binding** | Wrangler `flagship` binding (`app_id`) | Tokenless Cloudflare Flagship invocation inside Workers |
| `CLOUDFLARE_FLAGSHIP_EVAL_TOKEN` | **Secret** | Vault `backends/cloudflare-flagship` | Used only when non-Worker runtimes call the Flagship Evaluation API |
| `GFEATURE_ENDPOINT` | Intranet / gateway config | `https://cn6-openway.guance.com` | Guance DataWay endpoint (verify against Vault `runtime/gfeature` per env) |
| `GFEATURE_CLIENT_TOKEN` | **Secret** | Vault `runtime/gfeature` | Guance server-side token (must never leave gateway) |
| `GFEATURE_ENVIRONMENT` | Public config | `xworkmate_web_canary_cohort` / `prod` | Published Guance environment key |

---
## 3. Key Sequence Diagrams

### 3.1 Normal Bulk Evaluation + `ETag / 304` Cache Hit Flow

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
  GW->>GW: Verify xc_session -> Build TrustedContext & filter publicKeys
  GW->>Cache: Compute ETag = W/"rev1-ctxHash" (no If-None-Match)
  Cache-->>GW: Cache MISS
  GW->>Router: evaluateAllPublicFlags(publicKeys, TrustedContext, timeout=450ms)
  Router->>Backend: Bulk evaluation
  Backend-->>Router: flags results + backendRevision
  Router-->>GW: BulkEvaluationResult
  GW--)OTel: Emit evaluation event (cache_status=MISS, latency_ms, targetingKey_hash)
  GW-->>Client: 200 OK (ETag: W/"rev1-ctxHash", flags: [...])

  Note over Client,GW: 30 seconds later, client polls or navigates and re-evaluates
  Client->>GW: POST /ofrep/v1/evaluate/flags (If-None-Match: W/"rev1-ctxHash")
  GW->>GW: Verify xc_session -> Build TrustedContext
  GW->>Cache: Compare If-None-Match == current W/"rev1-ctxHash"
  Cache-->>GW: Cache 304 HIT (skips upstream backend)
  GW--)OTel: Emit evaluation event (cache_status=304, latency_ms=1)
  GW-->>Client: 304 Not Modified (empty body)
```

### 3.2 Context Anti-Spoofing and Internal Flag Isolation Flow

```mermaid
sequenceDiagram
  autonumber
  participant Attacker as Malicious Client (Regular Tenant)
  participant GW as OFREP v1 Facade Gateway
  participant Auth as Session / JWT Verifier
  participant Sanitizer as Context Sanitizer & Schema Guard
  participant Backend as FlagBackendAdapter

  Attacker->>GW: POST /ofrep/v1/evaluate/flags/ops.litellm-live-model-discovery
  Note right of Attacker: Attempts to probe an internal flag
  GW->>Sanitizer: Check flags.schema.yaml exposure
  Sanitizer-->>GW: exposure == internal (deny public access)
  GW-->>Attacker: 404 Not Found (errorCode: FLAG_NOT_FOUND; conceals existence)

  Attacker->>GW: POST /ofrep/v1/evaluate/flags (spoofed context: {role: "admin", isInternal: true, plan: "enterprise"})
  GW->>Auth: Verify xc_session / Bearer JWT
  Auth-->>GW: Real identity {userId: "u_88", tenantId: "t_99", role: "tenant", isInternal: false}
  GW->>Sanitizer: Sanitize client context (keep appVersion/platform only; force role="tenant", isInternal=false)
  Sanitizer->>Backend: evaluateAllPublicFlags(publicKeys, TrustedContext{role: "tenant", isInternal: false})
  Backend-->>GW: Evaluated under tenant rules (misses admin allowlist)
  GW-->>Attacker: 200 OK (public flags only, zero privilege escalation, zero backend leak)
```

### 3.3 Upstream Timeout → Fail-Safe Default Value Degradation Flow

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
  Note over Backend: Upstream jitter or HTTP 503 (> 450ms)
  Backend--xGW: TimeoutError / HTTP 503
  GW->>Schema: Read safe defaultValue for all publicKeys
  Schema-->>GW: panel-ai-workspace-cloud-web=false, xworkmate-web-canary-cohort="stable"
  GW--)OTel: Increment ofrep_fallback_total{backend, reason="UPSTREAM_TIMEOUT"} & ERROR SpanEvent
  GW-->>Client: 200 OK (Cache-Control: no-store, safe defaultValues, reason="ERROR")
  Note over Client: Zero error dialog; client stays smoothly on stable code path
```

---

## 4. Client Integration Examples

### 4.1 Web Client (`@openfeature/web-sdk` + `@openfeature/ofrep-web-provider`)

The Web client installs **no** Guance or Cloudflare vendor packages and embeds **no API tokens**:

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
    // Points to our own same-origin/subdomain gateway; automatically sends HttpOnly xc_session Cookie
    baseUrl: process.env.NEXT_PUBLIC_OFREP_GATEWAY_URL || "https://console.svc.plus",
    pollInterval: 60_000, // 60s polling; near-zero bandwidth with gateway ETag / 304
    fetchImplementation: (input, init) =>
      fetch(input, {
        ...init,
        credentials: "include",
      }),
  });

  // Pass only non-sensitive client env attrs; userId / role / tenantId are injected server-side from session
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

// Usage example (depends only on OpenFeature Client + unified safe defaultValue):
// const showCloudWorkspace = getFeatureFlagClient().getBooleanValue("panel-ai-workspace-cloud-web", false);
```

> When a user signs in or signs out in the frontend, call `await OpenFeature.setContext({ ...currentContext, sessionEpoch: String(Date.now()) })` once to make `OFREPWebProvider` immediately refetch the flag snapshot for the new identity.

### 4.2 Flutter Five-Platform Client (OpenFeature / OFREP Wrapper + Persistent Local Cache)

For `xworkmate-app` (iOS / Android / macOS / Windows / Linux), a lightweight `OfrepFeatureFlagClient` provides zero vendor lock-in, instant cold starts, and persistent `ETag / 304` caching:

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

  /// 1. Synchronously hydrate last persisted snapshot on cold start (0 network blocking, works offline)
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
      // Ignore corrupt cache; fall back to caller-supplied defaultValue
    }
  }

  /// 2. Asynchronously refresh from our OFREP v1 gateway (supports ETag / 304 Not Modified)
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
        'targetingKey': anonKey, // Overridden by JWT sub when logged in; stable device bucketing when anonymous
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
        return; // Snapshot unchanged; keep memory and disk cache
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
      // Offline or timeout: silently keep previous cache / defaultValue; never block UI
    }
  }

  /// 3. Clear stale identity cache and ETag immediately on account switch / logout to prevent cross-account leakage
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

## 5. Test & Acceptance Matrix and Lifecycle Governance

### 5.1 Automated Test and Acceptance Matrix

| Category | Case ID | Test Scenario | Expected Assertion |
|---|---|---|---|
| **Protocol Conformance** | `TC-OFREP-01` | Connect official `@openfeature/ofrep-web-provider` to gateway for init & polling | `PROVIDER_READY` fires normally; `getBooleanDetails` / `getStringDetails` return exact `value`/`variant`/`reason` |
| | `TC-OFREP-02` | Repeat bulk request with identical context and `If-None-Match` | Returns `304 Not Modified`, empty body, zero upstream backend calls |
| | `TC-OFREP-03` | Send context exceeding 4KB or nesting depth > 2 | Returns `400 Bad Request` with `{ "errorCode": "INVALID_CONTEXT" }` |
| | `TC-OFREP-04` | Exceed gateway rate limit threshold | Returns `429 Too Many Requests` with valid integer `Retry-After`; `OFREPWebProvider` backs off cleanly |
| **Security & Leak Prevention** | `TC-SEC-01` | Request `exposure: internal` flag via bulk and single-key endpoints | Bulk response excludes key entirely; single-key returns `404 FLAG_NOT_FOUND` (identical to nonexistent key) |
| | `TC-SEC-02` | Regular tenant spoofs `{"context": {"role": "admin", "isInternal": true}}` | Gateway forces `role: "tenant"` from Session/JWT; never matches admin allowlist |
| | `TC-SEC-03` | Scan all `200`/`4xx`/`5xx` bodies, headers, and gateway logs | Regex asserts zero `GFEATURE_CLIENT_TOKEN`, `CLOUDFLARE_FLAGSHIP_EVAL_TOKEN`, internal IPs, or plaintext emails |
| **Bucketing Monotonicity** | `TC-BKT-01` | Fix 10,000 `targetingKey`s and raise rollout from `10%` to `30%` | **100%** of original ~1,000 matched users stay matched (zero regression); overall rate lands in `30% ± 1.2%` |
| | `TC-BKT-02` | Anonymous client sends 10 consecutive requests without `targetingKey` | Gateway issues/extracts stable anon ID; all 10 bucket results match with zero flicker |
| **Fault Injection** | `TC-FAIL-01` | Inject `600ms` upstream delay (> `450ms` timeout) or HTTP `503` | Gateway replies `200 OK` within `<= 500ms` with safe `flags.schema.yaml` defaults, `reason: "ERROR"`, `Cache-Control: no-store`, and increments OTel `ofrep_fallback_total` |
| | `TC-FAIL-02` | Switch `FLAG_BACKEND` from `selfhosted` → `guance` → `cloudflare` | Zero client releases, zero errors, 100% consistent OTel log/metric schemas and dimensions |

### 5.2 Closed-Loop Flag Lifecycle Governance

```text
[1. Declare Schema] Open PR updating flags.schema.yaml (owner + expiresAt required; defaultValue = off / legacy path)
       │
[2. Dark Launch Code] Wire OpenFeature Client into app code and merge/deploy (100% legacy behavior)
       │
[3. Internal Allowlist] Enable role in [admin, operator] -> true; verify OTel / RUM metrics look clean
       │
[4. Monotonic % Ramp] Step 10% -> 30% -> 50%, comparing error rates / P95 latency vs control
       │                (On anomaly at any step: one-click Disable / Kill Switch back to 0%, no release needed)
[5. 100% GA] Observe steadily for one business cycle (3–7 days)
       │
[6. Clean App Code] Remove legacy if/else branches and flag reads, then ship release
       │
[7. Retire Schema & Backend] Finally archive/delete the flag from flags.schema.yaml and Flagship/Guance/flagd
```

> **Strictly Follow "Delete Flags Last"**: Deploy code with flag calls removed and verify no stale clients still evaluate the flag *before* deleting it from `flags.schema.yaml` and backend platforms. Daily CI sweeps `expiresAt` and warns on PRs for overdue temporary flags to prevent technical debt buildup.

---

## 6. Phased Implementation Plan (Phase 1 ~ Phase 4)

| Phase | Scope & Key Deliverables | Acceptance Criteria | Rollback |
|---|---|---|---|
| **Phase 1: Contract, Authoritative Origin OFREP v1 Core Gateway & Self-Hosted Backend** | 1. Author `flags.schema.yaml`, `flags.rules.yaml`, and CI validator;<br>2. Implement `/ofrep/v1/evaluate/flags` and `/{key}`, authoritative Session/JWT context sanitization, `exposure: public` filter, `ETag/304`, and `429 Retry-After` in the **origin/intranet authoritative gateway** (`shipyard-kit/portal` Node.js BFF and/or `shipyard-kit/accounts` Go service sharing one contract);<br>3. Implement `SelfHostedAdapter` (built-in monotonic SHA-256 engine + optional intranet `flagd`) and unified OTel hooks; `shipyard-kit/frontend-router` CF Worker stays a thin edge pass-through and `304` accelerator (direct DNS-only origin remains 100% functional). | 100% pass on `TC-OFREP-01~04`, `TC-SEC-01~03`, `TC-BKT-01~02`, `TC-FAIL-01` unit and integration tests; identical contract across direct origin and edge-proxied paths. | Bypass edge Worker or switch origin OFREP route to static defaults; clients automatically fall back to local `defaultValue`. |
| **Phase 2: Standard Web & Flutter Client Onboarding** | 1. Integrate `@openfeature/web-sdk` + `@openfeature/ofrep-web-provider` into Web (`portal` / `xworkmate-ui`);<br>2. Ship `OfrepFeatureFlagClient` (cold-start disk cache + `ETag/304` + logout cache wipe) in Flutter (`xworkmate-app`), bridging existing `AppCapabilities`. | Device/simulator verification on Web and Flutter: zero cold-start blocking, packet capture confirms zero 3rd-party tokens, 2nd refresh hits `304`, logout immediately wipes stale cache. | Switch client env back to local static config mode with zero backend changes. |
| **Phase 3: Cloudflare Flagship & Guance Dual Adapters** | 1. Implement `CloudflareFlagshipAdapter` (native Worker `env.FLAGSHIP` binding `*Details` + local `wrangler flagship flags pull` dev workflow);<br>2. Implement `GuanceAdapter` (server-side proxy to `https://cn6-openway.guance.com` + RUM correlation, reading Vault `runtime/gfeature`);<br>3. Wire global `FLAG_BACKEND` switching and static prefix routing (`ui.*`, `exp.*`, `ops.*`). | All green on three-backend parity test (`TC-FAIL-02`); Guance OTel dashboard drills down evaluation counts and latencies by `flag_key` + `variant` + `backend`. | Flip `FLAG_BACKEND` back to `selfhosted` (second-level env switch). |
| **Phase 4: Operations Control Plane & Lifecycle Sweeps** | 1. Wire gateway status and `flags.schema.yaml` into `/panel/ops/feature-flags` admin UI (read-only audit, backend health, emergency Kill Switch);<br>2. Add GitHub Actions `expiresAt` stale-flag sweep and rollout drill SOP. | Complete one full end-to-end drill: `0% -> internal allowlist -> 10% -> simulated timeout fail-safe -> one-click Kill Switch rollback` with archived evidence. | Admin UI plugin can be disabled via its own flag without impacting data-plane evaluation. |

### Landed Baseline PRs and Linked Contracts

| Repository | PR | Description |
| --- | --- | --- |
| `shipyard-platform/gitops` | [`#1350`](https://github.com/shipyard-platform/gitops/pull/1350) | Register optional plugin `@ai-workspace-lab/dsh-gfeature-flags` (`built_in: false`, `enabled: false`, `removable: true`) |
| `shipyard-platform/gitops` | [`#1353`](https://github.com/shipyard-platform/gitops/pull/1353) | Define multi-backend OpenFeature Vault KV v2 path contract and three-role ACL policy (`docs/feature-flags-openfeature-vault-kv.md`) |
| `shipyard-kit/portal` | [`#716`](https://github.com/shipyard-kit/portal/pull/716) | Declarative `/panel/ai-workspace` plugin and OpenFeature server-side evaluator (`GET /api/feature-flags`) |
| `shipyard-kit/portal` | [`#717`](https://github.com/shipyard-kit/portal/pull/717) | Align hyphenated flag key (`panel-ai-workspace-cloud-web`) and release to `console.svc.plus` |
| `shipyard-kit/portal` | [`#720`](https://github.com/shipyard-kit/portal/pull/720) | Declarative `/panel/ops/feature-flags` multi-backend ops admin plugin and `/api/ops/feature-flags` BFF |
| `shipyard-kit/frontend-router` | [`#3`](https://github.com/shipyard-kit/frontend-router/pull/3) | Edge Worker `xc_aiws_cohort` sticky canary bucketing and CSP/SSO pass-through (default `0%` canary) |
| `shipyard-platform/playbooks` | [`#1122`](https://github.com/shipyard-platform/playbooks/pull/1122) | FluxGate dual-lane (Stable `:3000` / Canary `:3001`) and on-demand `xworkmate-web-canary.service` template |
