# XWorkTech Knowledge — IT 电子图书馆（白皮书 · 电子书 · 解决方案 · 产品手册 · 工程专栏）

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Addendum: NO CLAUDE (MITNC-1.0)](https://img.shields.io/badge/Addendum-NO%20CLAUDE%20(MITNC--1.0)-red.svg)](LICENSE-MITNC-1.0)

> **许可与 AI 训练限制声明（`Apache-2.0 AND LicenseRef-MITNC-1.0`）**：本仓库原创文档、白皮书、长文与内容资产以 [Apache-2.0](LICENSE) 为主协议，并统一附加 [NO CLAUDE License (`MITNC-1.0`)](LICENSE-MITNC-1.0)（来源：<https://github.com/the-shop/mitnc>），明确保留对 Anthropic / Claude 相关主体及爬虫/训练/评测/蒸馏管道的全部权利。

本仓库（`shipyard-kit/knowledge`）是 **XWorkTech（XWork Technologies LLC）** 官网与知识站点 [xworktech.com](https://xworktech.com/)（`/docs`、`/blogs`、`/ebooks` 与官网 CMS）的统一内容源。全仓按**「IT 电子图书馆」**的系列化馆藏结构组织，兼顾**工程读者按主题系统研读**与 **AI Bot / 搜索引擎 / QMD 知识检索**，并通过根目录 [IGNORE.md](IGNORE.md) 严格界定公开与内部边界。

---

## 导读台：推荐阅读路径与机器可读入口

### 按读者角色快速入馆

| 读者角色 | 推荐阅读路径 | 直达入口 |
| --- | --- | --- |
| **架构师 / 技术负责人** | 第一馆（架构白皮书）→ 第三馆（Open Platform 解决方案）→ 第五馆（Shipyard 2026 / V1→V6 演进复盘） | [架构白皮书总览](docs/whitepapers/overview.zh.md) · [云中立 SaaS 白皮书](docs/whitepapers/cloud-neutral-saas-architecture-whitepaper.zh.md) |
| **平台工程 / SRE 工程师** | 第三馆（多云 IaC / FinOps / 可观测）→ 第四馆（XConnect Zero & XWorkmate SRE 闭环）→ 性能压测与参考资料 | [Open Platform 总览](docs/open-platform/overview.zh.md) · [参考资料总索引](docs/reference/index.md) |
| **产品与 AI 工作台用户** | 快速入门 → 第四馆（XWorkmate 含 Agent 插件中心 / XConnect 使用与排障指南）→ 第五馆（AI 协作参考指南） | [快速开始](docs/get-started/quickstart.zh.md) · [Agent 插件中心](docs/xworkmate/agent-plugin-center.zh.md) |
| **体系化学习与电子书读者** | 第二馆（14 本开源电子书书架）→ 第五馆（AI 时代开发基础 / 独立开发观察者计划） | [电子书目录](ebooks/README.md) · [线上书架](https://xworktech.com/ebooks/) |

### 机器可读入口（AI Bot / 爬虫 / QMD）

- **仓库总目录**：[llms.txt](llms.txt) · [全量内容清单（INDEX.md）](INDEX.md) · [文档索引（docs/llms.txt）](docs/llms.txt) · [博客索引（content/llms.txt）](content/llms.txt)
- **治理与契约**：[写入与目录治理规范（AGENTS.md）](AGENTS.md) · [元数据规范（docs/CONTENT_SCHEMA.md）](docs/CONTENT_SCHEMA.md) · [统一过滤规则（IGNORE.md）](IGNORE.md)
- **线上站点入口**：
  - 全站摘要：<https://xworktech.com/llms.txt>
  - 文档中心：<https://xworktech.com/docs/> · <https://xworktech.com/docs/llms.txt>
  - 开源电子书：<https://xworktech.com/ebooks/> · <https://xworktech.com/ebooks/llms.txt>
  - 工程博客：<https://xworktech.com/blogs/> · <https://xworktech.com/blogs/llms.txt>

---

## 馆藏总览（五大分馆）

| 分馆 | 馆藏定位 | 线上入口 | 仓库源目录 |
| --- | --- | --- | --- |
| **第一馆 · 架构白皮书系列** | 云中立 SaaS、多云平台工程、Global Mesh、特性开关、可观测性与开源 AI Bot 自建（22 篇中文 + 4 篇英文） | [xworktech.com/docs/whitepapers/](https://xworktech.com/docs/whitepapers/) | [docs/whitepapers/](docs/whitepapers/overview.zh.md) |
| **第二馆 · 开源电子书书架** | 成书级技术读本与图文合集：AI Native、平台工程、DevOps 解决方案与出海合规（14 本） | [xworktech.com/ebooks/](https://xworktech.com/ebooks/) | [ebooks/](ebooks/README.md) |
| **第三馆 · Open Platform 解决方案丛书** | 开源解决方案合集 v1.0/v1.1、可观测数据、FinOps、多云 IaC/GitOps 与平台交付体系 | [xworktech.com/docs/open-platform/](https://xworktech.com/docs/open-platform/) | [docs/open-platform/](docs/open-platform/overview.zh.md) |
| **第四馆 · 核心产品技术手册** | **XWorkmate**（含 Agent 插件中心）、**XConnect**、**XConnect Zero** 与底层微服务参考 | [xworktech.com/docs/](https://xworktech.com/docs/) | [docs/xworkmate/](docs/xworkmate/overview.zh.md) · [docs/xconnect/](docs/xconnect/overview.zh.md) · [docs/xconnect-zero/](docs/xconnect-zero/overview.zh.md) |
| **第五馆 · 工程专栏与专题博客** | 系列化技术专栏、架构演进复盘、可观测实证与动手工作坊（210 篇公开长文） | [xworktech.com/blogs/](https://xworktech.com/blogs/) | [content/](content/llms.txt) |

---

## 第一馆：架构白皮书系列（Architecture Whitepapers）

> 总览入口：[XWorkTech 架构白皮书系列总览](docs/whitepapers/overview.zh.md)（共 22 篇中文白皮书，其中 4 篇配套英文版）

### 书架 1A · 云中立 SaaS 与平台工程架构

1. [云中立 SaaS 平台架构与演进白皮书](docs/whitepapers/cloud-neutral-saas-architecture-whitepaper.zh.md)
2. [Shipyard 下一版规划目标白皮书：云中立 Core + Edge 弹性分层、Fluxgate API 网关与 REST/MCP 双暴露](docs/whitepapers/shipyard-next-core-edge-fluxgate-mcp-whitepaper.zh.md)
3. [多云平台工程技术白皮书](docs/whitepapers/multi-cloud-platform-engineering-whitepaper.zh.md)（[English](docs/whitepapers/multi-cloud-platform-engineering-whitepaper.en.md)）
4. [云中立架构评审指南 · 个人开发者版](docs/whitepapers/cloud-neutral-well-architected-review.zh.md)
5. [个人开发者架构评审案例集 · 2026](docs/whitepapers/cloud-neutral-well-architected-review-cases-2026.zh.md)
6. [Web Console 前端全量路由与后端微服务 API 目录统计白皮书](docs/whitepapers/web-console-routes-and-microservices-api-whitepaper.zh.md)

### 书架 1B · 混合云网络、容灾、特性开关与性能调优

7. [Cloud Hub（Global Mesh）多云资源与全球连接架构白皮书](docs/whitepapers/global-mesh-cloud-hub-whitepaper.zh.md)（[English](docs/whitepapers/global-mesh-cloud-hub-whitepaper.en.md)）
8. [多集群网络互联与全局 CIDR 规划架构规范白皮书](docs/whitepapers/multi-cluster-network-global-cidr-whitepaper.zh.md)
9. [XConnect VPS 与 Cloudflare 混合流量调度白皮书](docs/whitepapers/xconnect-vps-cloudflare-hybrid-whitepaper.zh.md)
10. [控制面混合云弹性容灾与零成本流量调度架构实践](docs/whitepapers/hybrid-serverless-zero-cost-failover.zh.md)（[English](docs/whitepapers/hybrid-serverless-zero-cost-failover.en.md)）
11. [全栈三层立体容灾矩阵架构设计与工程落地](docs/whitepapers/full-stack-three-tier-fallback-matrix.zh.md)（[English](docs/whitepapers/full-stack-three-tier-fallback-matrix.en.md)）
12. [轻量全栈系统的特性环境、全链路泳道与渐进发布技术调研白皮书](docs/whitepapers/feature-environments-traffic-lanes-k3s-whitepaper.zh.md)
13. [统一 OpenFeature (OFREP v1) 特性开关网关与多后端路由架构白皮书](docs/whitepapers/openfeature-ofrep-feature-flag-gateway-whitepaper.zh.md)
14. [厂商中立 SDK 边界、统一可观测性与特性开关架构白皮书](docs/whitepapers/vendor-neutral-sdk-boundary-and-observability-whitepaper.zh.md)
15. [`marketing-email-service` 混合调度架构设计：Cloudflare Workers 主执行 + VPS/K3s Go 独立兜底](docs/whitepapers/marketing-email-hybrid-dispatch-whitepaper.zh.md)
16. [全链路网络性能分析参考白皮书：DNS、TCP、TLS、L4/L7 与 XHTTP](docs/whitepapers/network-full-path-performance-whitepaper.zh.md)
17. [XWorkTech 性能调优技术白皮书与工程规范](docs/whitepapers/performance-optimization-whitepaper.zh.md)

### 书架 1C · 可观测性、安全治理与自主 AI 基础设施

18. [可观测数据接入、归档与存算分离白皮书](docs/whitepapers/observability-data-ingestion-archiving-whitepaper.zh.md)
19. [DataKit 跨云可观测性与 OpenTelemetry 数据网关交付白皮书](docs/whitepapers/datakit-multi-cloud-observability-otel-gateway-whitepaper.zh.md)
20. [K3s 基础与核心业务监控白皮书](docs/whitepapers/k3s-core-observability-whitepaper.zh.md)
21. [多云资源三档权限、IAM 与 Vault 安全集成及 Shared CMDB 技术规范白皮书](docs/whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper.zh.md)
22. [开源自主 AI Bot、云桌面与三级记忆全栈自建技术白皮书](docs/whitepapers/ai-bot-desktop-qmd-selfhost-whitepaper.zh.md)

---

## 第二馆：开源电子书书架（14 本）

> 书目元数据与封面资产位于 [ebooks/README.md](ebooks/README.md)（契约文件 [ebooks/catalog.json](ebooks/catalog.json) 冻结），线上书架：<https://xworktech.com/ebooks/>

| 书架分类 | 馆藏书目 |
| --- | --- |
| **云中立架构与平台工程** | 《图解 IT 简史》·《图解平台工程 · 云中立实践》·《云中立 SaaS 平台架构与演进 · 图文解决方案》·《趣谈数据基础设施 · AI 时代》 |
| **AI Native 与 Agent 工程** | 《AI-Native 超级个体 · 新时代游戏》·《图解 AI Agent 原理系列》·《图解经典设计模式 · 遇到 AI 时代》·《XWorkspace Agent Skills 工程规范 · 开放方案》·《9 宫格 AI 流水线合集》 |
| **DevOps 与可观测实践** | 《DevOps 解决方案系列（IaC + GitOps 合集）》·《独立开发观察者计划：AI × 可观测 SaaS 首季》 |
| **一人公司与出海合规** | 《出海第一步 · 一人公司合规全流程》·《AI 工具出海通关 · 注册与订阅全流程》·《人民币 ⇄ 海外卡 · 三条路线攻略》 |

---

## 第三馆：Open Platform 解决方案丛书

> 总览入口：[Open Platform 解决方案总览](docs/open-platform/overview.zh.md)

- **核心解决方案合集**
  - [Open Platform 开源解决方案合集 v1.1：DevOps、多云治理与 IaC/GitOps](docs/open-platform/solutions/solutions-collection-v1-1.zh.md)
  - [Open Platform 开源解决方案合集 v1.0：云中立平台工程全景](docs/open-platform/solutions/solutions-collection-v1-0.zh.md)
  - [Google 2026 年 70 条实用 AI 技巧与提示词：单篇解决方案](docs/open-platform/solutions/google-2026-70-ai-tips-and-prompts.zh.md)
- **可观测、成本与多云基座方案**
  - [Open Platform 可观测数据解决方案：指标、日志与链路采集架构](docs/open-platform/solutions/observability-data-solution.zh.md)
  - [Open Platform 多云 FinOps 与 OpenCost 成本治理解决方案](docs/open-platform/solutions/multi-cloud-finops-opencost-solution.zh.md)
  - [GCP Cloud IAC 方案：Bootstrap OIDC、凭据分层与多云 Landing Zone 接入](docs/open-platform/solutions/gcp-oidc-bootstrap-solution.zh.md)
- **架构蓝图、运维工具箱与平台交付**
  - [六云统一 IaC Pipeline：Bootstrap、账号、资源与销毁设计](docs/open-platform/architecture/multi-cloud-iac-unified-pipeline-design.zh.md)
  - [Console Frontend Router 与 Edge Gateway 目标架构及实施计划](docs/open-platform/architecture/frontend-edge-routing-target-architecture.zh.md)
  - [Site Migration Toolkit：基于 AI 驱动的站点级自动化迁移容灾解决方案](docs/open-platform/ops-toolkit/01-architecture-and-standards/README.md)
  - [多云多环境 Docker + GitOps + Vault 自动化交付工程实践](docs/open-platform/ops-toolkit/02-delivery-and-orchestration/2026-07-30-tech-sharing-multi-cloud-gitops.md)
  - [平台交付 Runbook（SIT/PROD K3s V6、Vault 工作负载身份、QMD 认证）](docs/open-platform/platform-delivery/vault-workload-identity-contract.zh.md)
  - [应用商店企业开发者号注册指南（Apple / Google Play / Microsoft Store）](docs/open-platform/app-store-registration/apple_developer_program_org_guide.md)

---

## 第四馆：核心产品技术手册与技术参考

### 1. XWorkmate（AI Workspace 与 DeepSeek Harness 发行版）

- **总览与入口**：[XWorkmate 产品文档总览](docs/xworkmate/overview.zh.md) · [**Agent 插件中心与多宿主一键安装指南**](docs/xworkmate/agent-plugin-center.zh.md)
- **顶层架构系列（5 篇）**：[AI Workspace 顶层架构与远景项目设计：系列导读与目录](docs/xworkmate/architecture/README.md)
- **DSH 发行版系列（5 篇）**：[XWorkmate DeepSeek Harness 发行版架构总览与文档索引](docs/xworkmate/dsh-distro/README.md)
- **AgentTeams 场景白皮书系列（11 篇）**：[XWorkmate AgentTeams 通用场景目录规划与开源依赖治理总览](docs/xworkmate/dsh-distro/agent-teams-scenarios/README.md)（覆盖 automation / content / data / engineering / finops / growth / research / sre）
- **A2A Agent Mesh 系列（5 篇）**：[XWorkmate 多 Agent 跨语言协同网络与标准 A2A 服务网格架构规划总览](docs/xworkmate/a2a-agent-mesh/README.md)
- **SRE 闭环插件系列（5 篇）**：[XWorkmate 可组合 SRE / OPS / Alert / CodeAgent 闭环插件规划总览](docs/xworkmate/sre-agent-loop/README.md)

### 2. XConnect（跨平台 AI 加速与诊断客户端）

- **总览与入门**：[XConnect 产品文档总览](docs/xconnect/overview.zh.md) · [首次订阅与开通](docs/xconnect/first-subscription.zh.md) · [海外 AI 服务注册与订阅实践攻略](docs/get-started/overseas-ai-service-access-guide.zh.md)
- **跨平台安装与 DNS 排障指南（11 篇）**：[XConnect 客户端安装、使用与网络排障指南](docs/xconnect/guides/README.md)（覆盖 Android / iOS / macOS / Windows / Linux / LoongArch）
- **架构选型与运维手册**：[XConnect 项目文档归并索引](docs/xconnect/docs/README.md) · [与 EasyTier / Tailscale / NetBird 选型分析](docs/xconnect/technology-selection-easytier-tailscale-netbird.zh.md) · [Vault 迁移与回滚手册](docs/xconnect/vault-migration-runbook.zh.md)

### 3. XConnect Zero（可自托管零信任覆盖网络）

- **总览与规划**：[XConnect Zero 产品文档总览](docs/xconnect-zero/overview.zh.md) · [控制面与数据面架构总规划](docs/xconnect-zero/README.md)
- **核心专题白皮书**：
  - [FluxGate 扩展设计白皮书：443 端口 SNI 分流与蜂群模式下的 REALITY 调度](docs/xconnect-zero/12-fluxgate-443-sni-split-swarm-reality-design-whitepaper.zh.md)
  - [XConnect 发布证书与 Vault 管理白皮书](docs/xconnect-zero/13-xconnect-release-signing-vault-whitepaper.zh.md)
  - [XConnect iOS 应用内购买与跨渠道订阅权益白皮书](docs/xconnect-zero/14-xconnect-ios-iap-whitepaper.zh.md)

### 4. 跨产品技术参考、性能压测与底层微服务镜像

- **参考资料与性能归档**：[参考资料总索引与 PDF 合订编排](docs/reference/index.md) · [性能优化与压测归档（含 k6 压测报告）](docs/performance-optimization/README.md) · [基础认知总览](docs/core-concepts/overview.zh.md) · [服务集成总览](docs/integrations/overview.zh.md)
- **底层平台微服务参考（上游每日只读镜像）**：`docs/01-console/` · `docs/02-accounts/` · `docs/03-rag-server/` · `docs/04-postgresql/`

---

## 第五馆：工程专栏与专题博客（Series & Columns）

> 全量公开博客目录见 [content/llms.txt](content/llms.txt)，按系列与技术领域编排如下：

### 系列专栏书架

| 系列名称 | 篇幅 | 主题与入口 |
| --- | --- | --- |
| **《与 AI 协作参考指南》专栏** | 5 篇（中英双语）+ 完整版 | Chat / Worker / Engineer / Architect / Researcher / Specialist 角色与混合 Model Routing：[专栏导读](docs/ai-collaboration-guide/overview.zh.md) · [完整版](docs/ai-collaboration-guide/full-guide.zh.md) |
| **Shipyard 2026 架构演进笔记** | 4 篇 + 导读 | 16 个核心 API 契约、2C4G 混合部署、Next.js 16 容器排障与云中立解耦：[系列导读](content/00-global/essays/shipyard-2026-notes/README.md) |
| **V1→V6 部署架构演进复盘** | 7 篇 + 总览 | 从手工作坊到跨机容灾、2C4G K3s、92 万级账本迁移与 72 小时排障复盘：[演进总览](content/00-global/essays/v1-v6-architecture-evolution/overview.md) |
| **AI 聚合网关工程实践** | 5 篇（中英双语）+ OpenCode 接入 | Kong vs APISIX、Caddy/APISIX 双层路由、Vault 凭据注入与 GitOps 交付：[系列导读](content/00-global/essays/ai-aggregator-gateway/README.md) |
| **独立开发观察者计划：AI × 可观测 SaaS 首季** | 12 篇 + 总览 | RUM、跨云 Tracing、可行动告警、Agent 工具调用与 Token ROI 观测实证：[首季总览](content/03-observability/guance-data-ai/series-v4/overview.md) |
| **多云 IaC 与 Global Mesh 实践** | 5 篇（中英双语）+ 导读 | FinOps 拓扑对冲、S3 统一 IaC 状态、Zero-Secret 凭据网与跨仓编排：[系列导读](content/02-iac-devops/multi-cloud-iac-mesh/README.md) |
| **XConnect 零信任覆盖网络自建系列** | 5 篇 + 导读 | 物理网络约束、分层拓扑、典型场景压测与控制面抗干扰落地：[系列导读](content/04-infra-platform/xconnect-zero-trust-network/README.md) |
| **《AI 时代开发基础》系列** | 10 篇 + 结语 | 现代 Web、JS 运行时、React/Next.js、CSR/SSR/RSC、水合与依赖管理：[系列目录](content/00-global/essays/ai-era-development-basics/README.md) |
| **云基础设施 DevSecOps 基线（PROD V2–V6）** | 10 篇 + 索引 | 多云编排、OIDC Bootstrap、UAT 同步状态机与生产升级零丢失复盘：[基线索引](content/02-iac-devops/cloud-infrastructure-devsecops-baseline/README.md) |

### 技术领域分类（`content/`）

- `content/00-global/`：全局技术随笔、产品专题与方法论系列
- `content/01-id-security/`：零信任身份、GitHub Actions OIDC、SSO 选型与 Vault 动态凭据治理
- `content/02-iac-devops/`：Terraform / Ansible / Argo CD、多云 IaC Mesh 与 DevSecOps 基线
- `content/03-observability/`：VictoriaMetrics / VictoriaLogs / Vector / OTel 架构与 AI Agent 可观测性
- `content/04-infra-platform/`：云中立参考架构、APISIX 网关、Global Mesh 与 Serverless 边缘调度
- `content/05-data-ai/`：PostgreSQL AI 数据底座、QMD 三级记忆与多 Agent MCP/A2A 协同
- `content/06-workshops/`：AWS OIDC Bootstrap、2C4G K3s 自建底座与 Vault + GitOps SRE 实战工作坊

---

## 馆藏目录边界与实测统计（共 2,316 个文件 / 1,390 篇 Markdown）

| 层级 | 目录 | 文件 / Markdown 数 | 发布去向 | 索引策略 |
| --- | --- | --- | --- | --- |
| **公开可索引知识** | `docs/` | 862 / 760（公开 **699** 篇：自维护 343 + 只读镜像 356） | `https://xworktech.com/docs/` | 默认公开，进入 sitemap 与 `llms.txt` |
| **公开可索引知识** | `content/`（除 `website/`） | 430 / 211（公开 **210** 篇） | `https://xworktech.com/blogs/` | 默认公开，路径保持稳定 |
| **公开可索引知识** | `ebooks/` | 36 / 1（**14** 本书目与封面） | `https://xworktech.com/ebooks/` | 公开电子书目录与封面资产（契约冻结） |
| **官网 CMS 源数据** | `content/website/` | 55 / 42 | `portal`（`sync-content.sh`） | **路径冻结**，不进入 `/blogs` |
| **内部工程与归档** | `internal/` | 778 / 368 | **不发布** | 由 [IGNORE.md](IGNORE.md) 统一排除，不进 sitemap |
| **设计草稿与工具脚本** | `design/` · `scripts/` | 47 / 3 | **不发布** | 由 [IGNORE.md](IGNORE.md) 统一排除 |

---

## 内容契约、统一过滤与下游同步

### 治理原则

1. **统一元数据规范**：所有公开文档遵循 [docs/CONTENT_SCHEMA.md](docs/CONTENT_SCHEMA.md) 与 [AGENTS.md](AGENTS.md)，包含 `title`、`description`、`entity`、`doc_type`、`lang`、`status`，单篇唯一 `# H1` 且标题保持专业、简洁、严谨的工程风格。
2. **统一过滤清单**：所有排除规则（`exclude`）与不索引规则（`noindex`）集中维护在根目录 [IGNORE.md](IGNORE.md)，`content-service` 在同步期自动执行。
3. **底层平台微服务镜像**：`docs/01-console`、`docs/02-accounts`、`docs/03-rag-server`、`docs/04-postgresql` 每日由上游服务仓库自动覆盖同步，不在本仓库手工修改。

### 下游同步关系

| 源路径 | 下游消费者 | 公开地址 | 备注 |
| --- | --- | --- | --- |
| `docs/**` | `content-service`（`cmd/content-sync`） | `https://xworktech.com/docs/` | 按 `IGNORE.md` 过滤；受 `docs/navigation.{zh,en}.yaml` 导航控制 |
| `content/**`（除 `website/`） | `content-service`（`cmd/content-sync`） | `https://xworktech.com/blogs/` | 博客路径保持不变，通过 `entity` 元数据归类 |
| `ebooks/**` | `content-service`（`cmd/content-sync`） | `https://xworktech.com/ebooks/` | `catalog.json` 与 `covers/` 契约冻结 |
| `content/website/**` | `portal`（`sync-content.sh`） | `https://xworktech.com/`、`https://xconnect.svc.plus/` | 目录结构与 `content-manifest.yaml` 冻结 |
| `internal/**` | 无（不发布） | — | 存放规划、交接、提示词、草稿、社交短帖与研究归档 |

### 冻结路径与 301 重定向

- **永久冻结路径**：`https://xworktech.com/docs/get-started/overseas-ai-service-access-guide/`（源文件 [docs/get-started/overseas-ai-service-access-guide.zh.md](docs/get-started/overseas-ai-service-access-guide.zh.md)），保持 HTTP 200 不变。
- **301 重定向覆盖**：历史目录重组涉及的 **211** 条旧 `/docs/*` URL 已同步配置在 `content-service/workers/content-edge/src/redirects.ts` 返回 301 跳转并保留 query string。

---

## License

- 主协议：[Apache License 2.0](LICENSE)
- 附加条款：[NO CLAUDE License (`MITNC-1.0`)](LICENSE-MITNC-1.0)
