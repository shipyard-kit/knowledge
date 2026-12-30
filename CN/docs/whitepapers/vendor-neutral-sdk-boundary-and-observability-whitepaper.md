---
title: 厂商中立 SDK 边界、统一可观测性与特性开关架构白皮书
description: 规定业务内核、客户端与网关的 SDK 依赖边界，说明如何用 OpenTelemetry 采集遥测、用 OpenFeature 远程求值，并分别验证字段转换和灰度回滚。
entity: open-platform
doc_type: whitepaper
slug: vendor-neutral-sdk-boundary-and-observability-whitepaper
lang: zh
date: 2026-12-28T00:00:00+08:00
author: 潘海涛
category: architecture-standard
status: published
updated: 2026-12-29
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

> 第 2 至 4 节给出通用规范。第 5 至 7 节保留截至 2026-12-28 的项目合并记录、本地验证和接入示例。第 8 节列出验收步骤。生产部署、实际收数和回滚结果均需按目标环境另行核验。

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
5. 以观测云为例，说明如何分别验证中立信号、厂商字段转换和目标看板。

### 1.3 适用范围

本规范适用于所有核心项目的以下对象：

- 业务应用内核与后端服务（如 `Accounts`）
- 共享库、公共 SDK 与代码生成绑定
- Web 控制台与前端静态资源 / 浏览器 Bundle（如 `Portal`）
- 移动端与桌面端客户端发行包
- 网关核心与默认构建制品（包括 `FluxGate` 自身默认二进制与默认镜像）

---

## 2. 统一技术标准基线

以下 13 项按职责选用。**OTel Collector 和 FluxGate 是项目选定的实现**，分别负责遥测处理和流量治理。更换实现时，业务侧的开放协议和字段语义应保持不变。

| 技术领域 | 默认标准 | 职责与边界说明 |
| --- | --- | --- |
| 应用遥测 | OpenTelemetry SDK | 在进程内采集入站 HTTP（如 Gin）、SQL、出站 HTTP 和异步任务的调用信息 |
| 遥测传输 | [OTLP](https://opentelemetry.io/docs/specs/otlp/) | 统一传输指标（metrics）、日志（logs）和追踪（traces） |
| 遥测语义 | [Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/) | 统一资源属性、Span 名称、指标名称与单位 |
| 链路传播 | [W3C Trace Context](https://www.w3.org/TR/trace-context/) | 通过 `traceparent` 和可选的 `tracestate` 传播跨服务追踪上下文 |
| 特性开关 | [OpenFeature + OFREP](https://openfeature.dev/specification/appendix-c/) | OpenFeature SDK 提供类型化求值接口和默认值，Provider 通过 OFREP 请求远程求值 |
| 遥测集中处理 | OTel Collector | 接收、过滤、脱敏、聚合并分路导出，仅在厂商分支转换字段并执行厂商鉴权 |
| 代理与流量治理 | FluxGate 可选插件 | FluxGate 负责代理、调度与灰度分流，厂商适配插件独立打包、按需启用 |
| 指标兼容 | OpenMetrics | 以开放格式暴露指标，供 Prometheus 等系统抓取 |
| HTTP API | OpenAPI | 描述 HTTP 路径、操作、请求与响应，供客户端和服务端核对契约 |
| RPC | gRPC + Protobuf | 用 Protobuf 定义消息与服务，用 gRPC 执行跨语言调用 |
| 异步事件 | CloudEvents | 统一事件信封，标识事件来源、类型和 ID，追踪上下文按传输绑定传播 |
| 身份与授权 | OIDC + OAuth 2.0 | OIDC 验证用户身份，OAuth 2.0 约束委托访问的权限范围 |
| 传输安全 | TLS / mTLS | TLS 加密传输并验证服务端身份，需要双向身份校验时使用 mTLS |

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
    D --> G["Collector 可选出口（字段转换与厂商鉴权）"]
    G --> H[观测云 / 其他平台]
    E --> I[流量调度与灰度分流]
    E -.-> J["可选厂商插件（独立制品）"]
    J --> K[GFeature / Flagship / 其他后端]
    I --> L[Stable]
    I --> M[Canary]
```

**遥测链路**只从应用接收中立信号。Collector 将脱敏后的信号写入中立存储，按需在独立出口执行[声明式字段转换](https://opentelemetry.io/docs/collector/transforming-telemetry/)。停用该出口后，中立存储仍应持续收数。

**特性求值与流量治理**分别由求值接口和路由策略控制。OpenFeature SDK 通过 Provider 发起 OFREP 求值请求，Stable / Canary 是路由目标。源站负责验证身份和授权，FluxGate 可按策略使用求值结果分流。仅对非遥测集成，在标准协议无法满足需求时，才通过虚线所示的独立扩展接入厂商 SDK。

### 3.2 五条强制约束（不可豁免）

1. **禁止厂商 SDK 进入核心路径**：任何厂商 SDK 禁止进入业务内核、共享库、客户端（Web / 移动 / 桌面）及 FluxGate 默认制品。**传递依赖、代码生成绑定、内置二进制、外部 Agent 注入、动态导入、远程脚本标签及运行时注入，均等价于直接引入。** 仅通过配置项关闭不视为移除依赖。
2. **中立 SDK 必须支持编译期裁剪与运行时关闭**：每个受支持的目标平台都应提供文档化的编译期选项（如 Go build tag），允许将中立 SDK 完整编译剔除并保留 no-op 接口实现；运行时关闭或导出器故障时，业务功能与返回值不得受到影响，也不得回退触发任何厂商 Tracer。
3. **厂商遥测适配只在 Collector 出口执行**。应用仅使用标准协议。应用通过 OTLP 向受信 Collector 发送中立遥测，通过 OpenFeature 和 OFREP 求值。应用可以使用内部接入身份，但不得持有遥测厂商的目标地址、令牌、专用请求头或字段映射。只有 Collector 的可选导出分支负责厂商字段转换和遥测出口鉴权。凭据按出口从运行时秘密引用注入，禁止写入 URL、日志或遥测属性。FluxGate 可代理流量，不承担遥测转换和厂商鉴权。
4. **非遥测集成的厂商 SDK 仅限可选 FluxGate 扩展**：确因协议能力缺口必须引入厂商 SDK 时，仅允许独立构建、独立版本化、独立打包和独立发布为可选 FluxGate 扩展。默认 FluxGate 二进制与默认镜像必须能够在无此扩展时正常构建和运行。在核心仓库中封装“平台适配器”、重命名 shim 或包裹条件开关，均不满足本约束。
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

OpenFeature SDK 与 OFREP Provider 也要分别验证编译期裁剪和运行时关闭。两种模式下，业务调用都应取得约定类型的安全默认值，且不发起远程求值请求。关闭遥测时，已启用的求值功能应继续工作。

### 4.3 OpenFeature + OFREP 安全与求值规范

- **协议而非厂商 SDK**：客户端与业务服务仅使用 OpenFeature 客户端 + OFREP Provider，并显式声明强类型默认值。
- **可信服务派生身份**：禁止客户端直接伪造或覆盖评估身份（identity override）；评估上下文必须由可信服务端基于已认证会话派生。
- **求值与鉴权分离**：特性开关仅控制功能可见性与灰度路径，不能替代 RBAC、OIDC 或业务权限校验。
- **最小凭据与超时边界**：任何可选 FluxGate 厂商扩展必须按路由或池显式启用，配置有界超时，并将最小权限凭据托管于客户端之外。
- **六态验证矩阵**：必须分别验证 Provider 在 **缺席（absent）**、**禁用（disabled）**、**健康（healthy）**、**超时（timed-out）**、**响应畸形（malformed）** 与 **不可用（unavailable）** 六种状态下的降级行为。

---

## 5. 项目 PR 合并与仓库治理记录

下表沿用 [白皮书初版 #547](https://github.com/shipyard-kit/knowledge/pull/547) 记录的四项源码变更和主干核对结果。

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
- 该 Skill 可用于 PR 评审、新增依赖审查与构建产物审计。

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

### 6.4 初版归档的本地验证结果

| 验证项 | 验证结果 | 说明 |
| --- | --- | --- |
| Skill 安装 | 通过 | 本机已安装 `vendor-neutral-sdk-boundary` |
| 单元测试 | 通过（14 项） | 覆盖边界检查与相关逻辑单测 |
| Accounts 双制品依赖检查 | 通过 | 验证 OTel 开启与裁剪双构建模式的依赖边界 |
| OTel Collector 本地 OTLP 转换验证 | 通过（连续 3 次） | 基于 OTel Collector `0.167.0` 验证本地 OTLP 接收与声明式转换 |

---

## 7. 接入示例与证据范围（观测云）

### 7.1 已验证指标转换能力

初版记录了 OTel Collector `0.167.0` 的三次本地 OTLP 转换测试。下列厂商名称仅用于观测云出口。业务埋点和中立存储都应保留中立命名。

- `gfeature.evaluations`（求值次数）
- `gfeature.evaluation.duration`（求值耗时）
- `gfeature.outcome`（求值结果分类）

该示例使用 `delta` 聚合时序，按时间窗记录增量。

### 7.2 观测云官方关联要求

按[观测云服务端图表说明](https://docs.guance.com/en/feature-flags/flag-details/)，求值量可按计数增量汇总。分析业务错误率和延迟时，还要从同一条 Trace 的 `gfeature.evaluate` Span 沿父子关系找到业务入口 Span。求值耗时与入口请求耗时应分别核对。

业务侧创建中立的求值 Span，并保留与入口 Span 的父子关系。Collector 仅在厂商出口映射 Span 名称及属性。缺少入口 Span 或关联信息时，应先补齐中立埋点，不能靠重命名指标推断调用关系。

### 7.3 从本地记录到目标环境验收

| 对象 | 已有证据 | 目标环境仍需核验 |
| --- | --- | --- |
| 源码与制品 | 第 5 节的合并记录 | 将运行制品摘要与构建提交对应，核对实际加载的依赖 |
| 服务与客户端 | Accounts 双构建检查、Portal 浏览器依赖变更 | 对同一次求值核对服务端计数、结果分类和客户端逐 Flag 耗时 |
| Collector | 本地声明式转换测试 | 核对运行配置版本、中立存储与可选出口的同批样本 |
| 目标看板 | 平台定义的关联条件 | 核对入库记录、求值量、错误率、入口请求延迟和对应 Trace |

## 8. 生产晋级路线图与验收清单

```mermaid
flowchart LR
    P1["阶段 1：核对源码与本地制品"]
    P2["阶段 2：补齐指标与维度<br/>中立求值指标与逐 Flag 耗时"]
    P3["阶段 3：部署 Collector 出口<br/>声明式转换分支上线"]
    P4["阶段 4：新制品晋级与验收<br/>目标看板与独立回滚演练"]
    P1 --> P2 --> P3 --> P4
```

### 生产验收门禁清单（Gate Checklist）

选取一次可追踪的求值，记录环境、制品摘要、配置版本和时间窗。在同一时间窗内比对以下证据，缺少证据的项目保留未勾选状态。

- [ ] **制品与开关**。检查业务内核、共享库、各端发行包和 FluxGate 默认制品的依赖与运行时加载记录，确认无厂商 SDK。分别测试中立 SDK 的完整构建、裁剪构建和运行时关闭。
- [ ] **核心只发中立信号**。在 Collector 入口检查 OTLP 样本。服务与客户端按职责记录求值次数、结果、逐 Flag 耗时和求值 Span，保留入口 Span 关联。排除厂商字段、敏感值和无界维度。
- [ ] **出口凭据**。核查部署后应用和 Collector 的配置引用，只记录目标主机、路径和请求头名称。即使应用只依赖标准 SDK，向应用注入厂商 OTLP 地址或鉴权头也不合规。停用厂商分支或撤去其凭据后，验证中立管线可以独立启动和写入。
- [ ] **分流与入库**。用匹配、无关和缺少服务名的样本检查分流，保留业务入口与求值 Span。按出口和信号分别检查接收拒绝、排队失败、发送失败和实际入库。对照同一时间窗的原始数据和看板，空图不能推断为零错误率。
- [ ] **Collector 转换**。对比同一批数据的中立存储和厂商出口。仅后者出现厂商字段（如 `gfeature.*`），且 Trace ID、Span ID 和父子关系保持一致。关闭转换分支后复查中立写入。
- [ ] **目标平台**。分别核对求值结果、遥测入库和图表展示。检查求值量、错误率和入口请求延迟，不能仅凭求值成功判定看板已收数。
- [ ] **独立回滚**。逐次只改变一项，分别停用遥测出口、关闭 OFREP Provider 并核对安全默认值、恢复原导航跳转、将泳道切回 Stable。每次核对另外三项仍可独立控制，记录恢复结果。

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
- [OpenFeature 与 OFREP 网关白皮书](openfeature-ofrep-feature-flag-gateway-whitepaper.md)（可信上下文、后端路由和客户端降级）
- [K3s 基础与核心业务监控白皮书](k3s-core-observability-whitepaper.md)
- [轻量全栈系统的特性环境、全链路泳道与渐进发布](feature-environments-traffic-lanes-k3s-whitepaper.md)

### 9.3 项目 `AGENTS.md` 最小落地约束摘要

在各业务仓库 `AGENTS.md` 中落地时，应至少明确以下五点（完整模板见 Core Skills 中的 `references/vendor-neutral-sdk-boundary.md`）：

1. **禁止依赖边界**：明确禁止厂商 SDK 进入内核、共享库、客户端及默认网关制品。
2. **中立契约与编译开关**：写明本项目使用的 OTel / OFREP 开关名、构建命令及 no-op 默认行为。
3. **支持制品清单**：列出需分别检查的构建产物、镜像与客户端 Bundle。
4. **必测验证项**：双构建对比、运行时关闭测试、Provider 六态降级与身份防伪造检查。
5. **独立回滚说明**：记录遥测、特性求值、导航跳转与泳道选择的各自回滚入口。
