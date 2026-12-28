---
title: 厂商中立 SDK 边界、统一可观测性与特性开关架构白皮书
description: 面向 Shipyard 核心项目（Accounts、Portal、FluxGate 等）的厂商中立技术基线、强制依赖边界、OpenTelemetry/OFREP 架构规范、PR 合并记录、自动化制品检查与观测云接入路线图。
slug: vendor-neutral-sdk-boundary-and-observability-whitepaper
lang: zh
date: 2026-12-28T00:00:00+08:00
author: shenlan
category: architecture-standard
status: local-verified-pending-prod
tags:
  - whitepaper
  - architecture-standard
  - vendor-neutral
  - opentelemetry
  - otlp
  - openfeature
  - ofrep
  - fluxgate
  - observability
  - guance
---

# 厂商中立 SDK 边界、统一可观测性与特性开关架构白皮书

> **文档状态**：规范基线与阶段性落地复盘（截至 2026-12-28，Asia/Shanghai）。本轮已完成四个核心仓库 PR 合并、`AGENTS.md` 主干回读确认、Skill 沉淀及本地验证；**尚未将新制品晋级至生产环境**。观测云生产图表验收仍待补齐指标维度并部署 Collector 出口后执行。

---

## 1. 背景、目标与适用范围

### 1.1 问题背景

在多服务、多端与多云演进过程中，业务应用如果直接引入特定可观测性平台或特性开关厂商的 SDK，会带来以下长期架构风险：

- **内核与供应商深度绑定**：厂商专有类型、令牌语义和初始化逻辑侵入业务代码与共享库，导致更换后端或自建平台时改造成本极高。
- **客户端膨胀与隐性外联**：浏览器 Bundle、移动端和桌面端直接加载厂商 SDK 或远程脚本，不仅增加包体积与首屏开销，还会在未授权或关闭配置下产生隐性依赖和外联行为。
- **配置关闭不等于依赖移除**：仅通过运行时开关禁用厂商 SDK，并不能将其从构建产物、传递依赖图和 SBOM 中移除，也无法收窄供应链攻击面。
- **故障域耦合**：若遥测导出、特性开关求值、导航跳转与灰度泳道选择共享同一条厂商链路或发布周期，单点故障会导致业务回滚互相牵连。

### 1.2 核心目标

本白皮书将本轮跨仓库治理实践沉淀为所有核心项目的统一技术基线，目标包括：

1. 建立**协议优先、厂商中立**的 13 项技术领域默认标准。
2. 明确**零厂商 SDK 入核**的硬性边界，以及确需厂商 SDK 时的唯一合法落点。
3. 规范应用内埋点、双构建模式（编译期裁剪）与运行时安全降级契约。
4. 归档本轮 PR 合并证据、Skill 规范、自动化制品校验工具与本地验证结果。
5. 客观记录观测云指标接入现状、技术差距及后续生产晋级验收路线图。

### 1.3 适用范围

本规范适用于所有核心项目的以下对象：

- 业务应用内核与后端服务（如 `Accounts`）
- 共享库、公共 SDK 与代码生成绑定
- Web 控制台与前端静态资源 / 浏览器 Bundle（如 `Portal`）
- 移动端与桌面端客户端发行包
- 网关核心与默认构建制品（包括 `FluxGate` 自身默认二进制与默认镜像）

---

## 2. 统一技术标准基线

建议将以下规范作为所有核心项目的默认技术基线。除 **OTel Collector** 与 **FluxGate** 是项目选定的实现载体外，其余协议、语义和接口契约均保持开放且厂商中立。

| 技术领域 | 默认标准 | 职责与边界说明 |
| --- | --- | --- |
| 应用遥测 | OpenTelemetry SDK | HTTP、Gin、SQL、出站请求与异步链路进程内采集 |
| 遥测传输 | [OTLP](https://opentelemetry.io/docs/specs/otlp/) | Metrics、Logs、Traces 三类信号统一传输 |
| 遥测语义 | [Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/) | 统一字段、属性、资源标签与指标命名 |
| 链路传播 | [W3C Trace Context](https://www.w3.org/TR/trace-context/) | 跨进程、跨服务分布式追踪上下文传播 |
| 特性开关 | [OpenFeature + OFREP](https://openfeature.dev/specification/appendix-c/) | 统一求值接口、强类型默认值与安全降级 |
| 遥测集中处理 | OTel Collector | 接收、过滤、脱敏、转换、聚合与多路导出（项目选定实现） |
| 代理与流量治理 | FluxGate 可选插件 | 代理、调度、灰度分流与可选厂商适配（项目选定实现） |
| 指标兼容 | OpenMetrics | 兼容 Prometheus 及自建时序监控生态 |
| HTTP API | OpenAPI | 标准化 REST 接口契约与跨端对齐 |
| RPC | gRPC + Protobuf | 跨语言、强类型服务间通信 |
| 异步事件 | CloudEvents | 统一异步事件信封与上下文携带规范 |
| 身份认证 | OIDC + OAuth 2.0 | 统一身份认证与委托授权协议 |
| 传输安全 | TLS / mTLS | 服务间传输加密与双向身份校验 |

---

## 3. 统一参考架构与强制边界约束

### 3.1 总体架构拓扑

```mermaid
flowchart TB
    A[业务应用内核]
    A --> B[OpenTelemetry SDK]
    A --> C[OpenFeature SDK]
    B -->|OTLP| D[OTel Collector]
    C -->|OFREP| E[FluxGate]
    D --> F[中立遥测存储]
    D --> G[可选厂商字段转换]
    G --> H[观测云 / 其他平台]
    E --> I[流量调度与灰度分流]
    E --> J[可选厂商插件]
    J --> K[GFeature / Flagship / 其他后端]
    I --> L[Stable]
    I --> M[Canary]
```

**数据流与控制流职责分离：**

- **遥测链路**：业务应用内核仅依赖 OpenTelemetry SDK，以 OTLP 协议将信号发往 OTel Collector。Collector 作为集中处理层，一侧直写中立遥测存储（如 Victoria 全家桶），另一侧通过独立的声明式字段转换分支导出至观测云或其他商业平台。
- **特性开关与灰度链路**：业务应用内核仅依赖 OpenFeature SDK，通过标准 OFREP 协议向 FluxGate 请求求值结果。FluxGate 默认构建负责流量调度、灰度分流（Stable / Canary）及标准协议转发；确需对接特定厂商私有 SDK 时，仅通过独立打包的可选厂商插件对接后端（GFeature / Flagship / 其他后端）。

### 3.2 五条强制约束（不可豁免）

1. **禁止厂商 SDK 进入核心路径**：任何厂商 SDK 禁止进入业务内核、共享库、客户端（Web / 移动 / 桌面）及 FluxGate 默认制品。**传递依赖、代码生成绑定、内置二进制、外部 Agent 注入、动态导入、远程脚本标签及运行时注入，均等价于直接引入。** 仅通过配置项关闭不视为移除依赖。
2. **中立 SDK 必须支持编译期裁剪与运行时关闭**：每个受支持的目标平台都应提供文档化的编译期选项（如 Go build tag），允许将中立 SDK 完整编译剔除并保留 no-op 接口实现；运行时关闭或导出器故障时，业务功能与返回值不得受到影响，也不得回退触发任何厂商 Tracer。
3. **Collector 支持独立的声明式厂商字段转换**：厂商专有的指标名、属性映射与聚合方式，必须隔离在 OTel Collector 独立启用的导出转换分支中，通过声明式配置完成，禁止反向污染业务应用埋点语义。
4. **厂商 SDK 的唯一合法落点是可选 FluxGate 扩展**：确因协议能力缺口必须引入厂商 SDK 时，仅允许独立构建、独立版本化、独立打包和独立发布为可选 FluxGate 扩展。默认 FluxGate 二进制与默认镜像必须能够在无此扩展时正常构建和运行。在核心仓库中封装“平台适配器”、重命名 shim 或包裹条件开关，均不满足本约束。
5. **四个回滚域彼此独立**：遥测上报、特性开关求值、前端导航跳转与流量泳道选择（Stable / Canary）必须支持**独立回滚**。任一链路异常（例如观测云导出中断或特性平台超时）不得阻塞其他链路的正常服务与回滚操作。

```mermaid
flowchart LR
    subgraph RB["四个独立回滚域"]
        R1["遥测域<br/>OTLP / Collector 出口"]
        R2["特性求值域<br/>OFREP / 默认值降级"]
        R3["导航跳转域<br/>前端路由开关"]
        R4["泳道选择域<br/>Stable / Canary 分流"]
    end
    R1 -. 故障不阻塞 .-> R2
    R2 -. 故障不阻塞 .-> R3
    R3 -. 故障不阻塞 .-> R4
```

---

## 4. 进程内埋点、双构建模式与特性求值规范

### 4.1 为什么必须保留进程内中立埋点

代理层（如 FluxGate）只能观测网络边界的入口与出口，无法还原进程内部的函数调用、SQL 执行、内部重试及异步任务上下文。因此，应用内核仍需保留基于 OpenTelemetry SDK 的进程内中立埋点，覆盖：

- Web 框架请求 Span（如 Gin 中间件）
- 数据库驱动 Span（如 `database/sql`）
- 出站 HTTP 调用与 W3C Trace Context 注入
- 异步任务生产者 / 消费者的 Span Link 或上下文传播

其他语言栈（Node.js / TypeScript、Rust、Python 等）遵循同等原则。

### 4.2 编译期裁剪与运行时降级契约

| 运行态模式 | 构建状态 | 配置状态 | 预期行为 |
| --- | --- | --- | --- |
| `compile-out`（默认/极简制品） | 未包含 OTel SDK（no-op 实现） | 任意 | 依赖图与二进制元数据无 OTel/厂商 SDK，零导出尝试，业务结果一致 |
| `runtime-off`（完整制品关闭采集） | 包含 OTel SDK | 采集禁用 | 业务正常，不建立导出连接，不激活任何厂商 Tracer |
| `exporter-fail`（导出目标不可达） | 包含 OTel SDK | 采集启用 | 有界超时与失败丢弃，不阻塞业务请求，不影响特性求值与路由 |
| `enabled-healthy`（正常运行） | 包含 OTel SDK | 采集启用 | 跨 HTTP / SQL / 异步任务维持 Span 父子或 Link 连续性，无敏感信息泄漏 |

### 4.3 OpenFeature + OFREP 安全与求值规范

- **协议而非厂商 SDK**：客户端与业务服务仅使用 OpenFeature 客户端 + OFREP Provider，并显式声明强类型默认值。
- **可信服务派生身份**：禁止客户端直接伪造或覆盖评估身份（identity override）；评估上下文必须由可信服务端基于已认证会话派生。
- **求值与鉴权分离**：特性开关仅控制功能可见性与灰度路径，不能替代 RBAC、OIDC 或业务权限校验。
- **最小凭据与超时边界**：任何可选 FluxGate 厂商扩展必须按路由或池显式启用，配置有界超时，并将最小权限凭据托管于客户端之外。
- **六态验证矩阵**：必须分别验证 Provider 在 **缺席（absent）**、**禁用（disabled）**、**健康（healthy）**、**超时（timed-out）**、**响应畸形（malformed）** 与 **不可用（unavailable）** 六种状态下的降级行为。

---

## 5. 本轮 PR 合并与仓库治理结果

本轮针对业务服务、前端门户、边缘网关与工程规范仓库完成四项 PR 合并，三个业务仓库的 `AGENTS.md` 均已回读主干确认：

| 仓库与 PR | 合并 SHA | 核心交付内容 | 状态 |
| --- | --- | --- | --- |
| [Accounts #440](https://github.com/shipyard-kit/accounts/pull/440) | `26c181ea` | 移除 `dd-trace-go`，落地 OpenTelemetry 双构建模式（开启 / 裁剪） | 已合并，`AGENTS.md` 已回读主干 |
| [Portal #727](https://github.com/shipyard-kit/portal/pull/727) | `704ee0e0` | 移除浏览器端 GFeature SDK，消除客户端厂商依赖 | 已合并，`AGENTS.md` 已回读主干 |
| [FluxGate #33](https://github.com/shipyard-platform/fluxgate/pull/33) | `cda416cc` | 新增可选 OFREP 灰度路由能力，默认构建保持中立 | 已合并，`AGENTS.md` 已回读主干 |
| [Core Skills #91](https://github.com/shipyard-products/xworkspace-core-skills/pull/91) | `fd0f7d0e` | 沉淀通用规范、Skill、制品检查脚本与 OTel Collector 转换示例 | 已合并 |

> **说明**：以上合并 SHA 记录的是源码合入与主干确认状态，**不代表对应新制品已完成生产环境晋级或线上验收**。

---

## 6. Skill 体系、审查规程与本地验证

### 6.1 沉淀资产清单

- [通用 SDK 边界 Skill (`vendor-neutral-sdk-boundary/SKILL.md`)](https://github.com/shipyard-products/xworkspace-core-skills/blob/main/skills/engineering-standards/vendor-neutral-sdk-boundary/SKILL.md)
- [项目约束模板 (`references/vendor-neutral-sdk-boundary.md`)](https://github.com/shipyard-products/xworkspace-core-skills/blob/main/skills/engineering-standards/references/vendor-neutral-sdk-boundary.md)
- [OTel Collector 观测云转换配置示例 (`gfeature-metrics.yaml`)](https://github.com/shipyard-products/xworkspace-core-skills/blob/main/skills/operations-management/unified-observability-architecture/examples/gfeature-metrics.yaml)
- 本机环境已完成该 Skill 安装，可直接用于后续 PR 评审、新增依赖审查与构建产物审计。

### 6.2 分语言依赖与制品核查规程

审查可疑依赖时，必须区分“工具/测试引用与协议字符串”和“真实可执行依赖”，并追踪至最终发布制品：

- **Go**：对比启用与关闭 build tag 两种模式下的 `go list -deps` 生产入口依赖图，并使用 `go version -m` 检查最终可执行文件元数据。
- **Rust**：对比发布目标与最小构建的 `cargo tree --locked -e normal,features`，检查镜像层及动态链接库。
- **Web / Node.js**：检查生产依赖图、服务端构建包、浏览器 Chunk 以及浏览器实际发出的网络请求（包括用户同意后延迟加载的远程脚本标签）。
- **移动端 / 桌面端 / 托管运行时**：逐个目标平台核查解析后的发布依赖、原生插件、归档包与进程启动参数。

### 6.3 Go 制品自动化检查工具

`vendor-neutral-sdk-boundary` Skill 内置了 Go 双制品校验脚本，用于基于同一干净检出目录构建的开启/关闭二进制比对：

```sh
python3 scripts/check_go_builds.py /path/to/otel-on /path/to/otel-off --deny example.org/provider/sdk
```

> **能力边界提示**：该脚本校验 Go 构建元数据、OTel SDK 模块边界及已知禁用厂商前缀列表（可通过重复 `--deny` 扩展）。它不能穷举所有厂商、改名包、外部 Agent 注入或元数据被剥离的二进制，也不能单独证明运行时行为；证据缺失一律视为校验失败，需结合源码与运行时抓包补充核验。

### 6.4 本轮本地验证结果

| 验证项 | 验证结果 | 说明 |
| --- | --- | --- |
| Skill 安装 | 通过 | 本机已安装 `vendor-neutral-sdk-boundary` |
| 单元测试 | 通过（14 项） | 覆盖边界检查与相关逻辑单测 |
| Accounts 双制品依赖检查 | 通过 | 验证 OTel 开启与裁剪双构建模式的依赖边界 |
| OTel Collector 本地 OTLP 转换验证 | 通过（连续 3 次） | 基于 OTel Collector `0.167.0` 验证本地 OTLP 接收与声明式转换 |

---

## 7. 观测云指标接入状态与差距分析

### 7.1 已验证指标转换能力

通过本地 OTel Collector `0.167.0` 连续三次 OTLP 转换验证，可选转换配置已支持以下特性开关指标与聚合语义：

- `gfeature.evaluations`（求值次数）
- `gfeature.evaluation.duration`（求值耗时）
- `gfeature.outcome`（求值结果分类）
- `delta` 聚合时序语义

### 7.2 观测云官方关联要求

根据[观测云官方说明（Feature Flags / Flag Details）](https://docs.guance.com/en/feature-flags/flag-details/)，若要在看板中完整计算与展示特性开关对应的**错误率**与**业务延迟**，除基础计数指标外，还需要关联：

- `gfeature.evaluate` 评估信号
- 对应的业务入口 Span 上下文

### 7.3 生产接入现状与待补齐差距

| 维度 | 当前状态 | 距生产验收的差距 / 待办 |
| --- | --- | --- |
| 源码与 `AGENTS.md` | 已合并并回读主干 | 无需重复改写，后续新增依赖按 Skill 门禁拦截 |
| 本地转换验证 | 已通过（Collector `0.167.0` × 3） | 尚未部署至生产 Collector 实例 |
| 业务制品晋级 | **尚未晋级生产** | 需按既有发布流水线将 Accounts / Portal / FluxGate 新制品晋级生产 |
| Accounts 指标覆盖 | 本地双构建已验证 | 需补齐 **Accounts 求值指标** 输出 |
| Portal 指标维度 | 已移除浏览器厂商 SDK | 需补齐 **Portal 逐 Flag 耗时维度** |
| 观测云图表与出口 | 未验收 | 部署 Collector 出口后，逐项验收观测云图表（错误率、业务延迟与关联 Span） |

---

## 8. 生产晋级路线图与验收清单

```mermaid
flowchart LR
    P1["阶段 1：代码与本地基线<br/>（已完成）"]
    P2["阶段 2：补齐指标与维度<br/>Accounts 求值指标 + Portal 逐 Flag 耗时"]
    P3["阶段 3：部署 Collector 出口<br/>声明式转换分支上线"]
    P4["阶段 4：新制品晋级与验收<br/>观测云图表 + 独立回滚演练"]
    P1 --> P2 --> P3 --> P4
```

### 生产验收门禁清单（Gate Checklist）

- [ ] **制品依赖门禁**：Accounts 双构建（`otel-on` / `otel-off`）、Portal 浏览器 Bundle、FluxGate 默认镜像均无禁止厂商 SDK。
- [ ] **指标补齐**：Accounts 输出 `gfeature.evaluations` / `gfeature.outcome` 等求值指标；Portal 补齐逐 Flag 耗时维度。
- [ ] **Span 关联**：验证 `gfeature.evaluate` 与业务入口 Span 在 OTLP 链路中正确关联，字段无敏感信息与高基数泄漏。
- [ ] **Collector 出口**：声明式厂商字段转换分支独立部署并健康运行，不影响中立遥测存储写入。
- [ ] **观测云图表验收**：在观测云目标看板确认错误率、业务延迟与求值量均真实收数，区分“求值成功”与“遥测入库成功”。
- [ ] **独立回滚演练**：分别验证禁用遥测导出、关闭/超时 OFREP Provider、回滚前端导航开关、回滚泳道分流至 `Stable`，确认彼此互不阻塞。

---

## 9. 附录：参考资料与项目 `AGENTS.md` 约束摘要

### 9.1 外部开放标准与官方文档

- [OpenTelemetry OTLP Specification](https://opentelemetry.io/docs/specs/otlp/)
- [OpenTelemetry Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/)
- [W3C Trace Context Specification](https://www.w3.org/TR/trace-context/)
- [OpenFeature OFREP Specification (Appendix C)](https://openfeature.dev/specification/appendix-c/)
- [观测云官方文档：Feature Flags Details](https://docs.guance.com/en/feature-flags/flag-details/)

### 9.2 内部关联文档与 PR 基线

- [Accounts PR #440](https://github.com/shipyard-kit/accounts/pull/440)（`26c181ea`）
- [Portal PR #727](https://github.com/shipyard-kit/portal/pull/727)（`704ee0e0`）
- [FluxGate PR #33](https://github.com/shipyard-platform/fluxgate/pull/33)（`cda416cc`）
- [Core Skills PR #91](https://github.com/shipyard-products/xworkspace-core-skills/pull/91)（`fd0f7d0e`）
- [K3s 基础与核心业务监控白皮书](k3s-core-observability-whitepaper.zh.md)
- [轻量全栈系统的特性环境、全链路泳道与渐进发布](feature-environments-traffic-lanes-k3s-whitepaper.zh.md)

### 9.3 项目 `AGENTS.md` 最小落地约束摘要

在各业务仓库 `AGENTS.md` 中落地时，应至少明确以下五点（完整模板见 Core Skills 中的 `references/vendor-neutral-sdk-boundary.md`）：

1. **禁止依赖边界**：明确禁止厂商 SDK 进入内核、共享库、客户端及默认网关制品。
2. **中立契约与编译开关**：写明本项目使用的 OTel / OFREP 开关名、构建命令及 no-op 默认行为。
3. **支持制品清单**：列出需分别检查的构建产物、镜像与客户端 Bundle。
4. **必测验证项**：双构建对比、运行时关闭测试、Provider 六态降级与身份防伪造检查。
5. **独立回滚说明**：记录遥测、特性求值、导航跳转与泳道选择的各自回滚入口。
