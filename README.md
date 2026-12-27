# XWorkTech Knowledge — 白皮书 · 电子书 · Open Platform 解决方案 · 核心产品文档源

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Addendum: NO CLAUDE (MITNC-1.0)](https://img.shields.io/badge/Addendum-NO%20CLAUDE%20(MITNC--1.0)-red.svg)](LICENSE-MITNC-1.0)

> **许可与 AI 训练限制声明（`Apache-2.0 AND LicenseRef-MITNC-1.0`）**：本仓库原创文档、白皮书、长文与内容资产以 [Apache-2.0](LICENSE) 为主协议，并统一附加 [NO CLAUDE License (`MITNC-1.0`)](LICENSE-MITNC-1.0)（来源：<https://github.com/the-shop/mitnc>），明确保留对 Anthropic / Claude 相关主体及爬虫/训练/评测/蒸馏管道的全部权利。

本仓库（`shipyard-kit/knowledge`）是 **XWorkTech（XWork Technologies LLC）** 官网与内容站点 [xworktech.com](https://xworktech.com/)（`/docs`、`/blogs`、`/ebooks` 与官网 CMS）的统一内容源（历史上曾作为 `docs.svc.plus` 的文档输入）。仓库结构面向 **AI Bot、搜索引擎爬虫、QMD 知识检索** 优先设计，突出展示 **架构白皮书、开源电子书、Open Platform 解决方案系列与核心产品文档**，并通过根目录 [IGNORE.md](IGNORE.md) 统一控制发布与索引边界。

---

## 机器可读入口（AI Bot / 爬虫 / QMD）

- **仓库总目录**：[llms.txt](llms.txt) · [全量内容清单（INDEX.md）](INDEX.md) · [文档索引（docs/llms.txt）](docs/llms.txt) · [博客索引（content/llms.txt）](content/llms.txt)
- **统一过滤规则**：[IGNORE.md](IGNORE.md)（`content-service` 在同步构建 `/docs`、`/blogs`、sitemap 与 `llms.txt` 时自动解析执行）
- **内容与元数据契约**：[docs/CONTENT_SCHEMA.md](docs/CONTENT_SCHEMA.md)
- **写入与目录治理规范**：[AGENTS.md](AGENTS.md)（约束 AI Agent 与人工对目录结构、内容类别与写入更新的规则）
- **线上站点入口**：
  - 全站摘要：<https://xworktech.com/llms.txt>
  - 文档中心：<https://xworktech.com/docs/> · <https://xworktech.com/docs/llms.txt>
  - 开源电子书：<https://xworktech.com/ebooks/> · <https://xworktech.com/ebooks/llms.txt>
  - 工程博客：<https://xworktech.com/blogs/> · <https://xworktech.com/blogs/llms.txt>

---

## 高价值内容主线与产品矩阵

| 主线 / 实体 | 定位 | 公开入口（推荐） | 仓库源目录 |
| --- | --- | --- | --- |
| **架构白皮书系列** | 云中立 SaaS、多云平台工程、Global Mesh、Fluxgate 网关、可观测性与开源 AI Bot 自建 | [xworktech.com/docs/whitepapers/](https://xworktech.com/docs/whitepapers/) | [docs/whitepapers/](docs/whitepapers/overview.zh.md) |
| **开源电子书（14 本）** | AI Native、DevOps 解决方案、出海指南、平台工程与独立开发观察者系列 | [xworktech.com/ebooks/](https://xworktech.com/ebooks/) | [ebooks/](ebooks/README.md) |
| **Open Platform 解决方案** | 开源解决方案合集 v1.0/v1.1、可观测数据与 FinOps、多云 IaC/GitOps 与平台交付 | [xworktech.com/docs/open-platform/](https://xworktech.com/docs/open-platform/) · [产品页](https://xworktech.com/products/open-platform/) | [docs/open-platform/](docs/open-platform/overview.zh.md) |
| **XWorkmate** | DeepSeek Harness 发行版、AI Workspace 顶层架构、A2A Agent Mesh 与 SRE 闭环 | [xworktech.com/docs/xworkmate/](https://xworktech.com/docs/xworkmate/) · [产品页](https://xworktech.com/products/xworkmate/) | [docs/xworkmate/](docs/xworkmate/overview.zh.md) |
| **XConnect** | 跨平台 AI 联网与诊断客户端：安装配置、海外 AI 使用攻略、分流与排障 | [xworktech.com/docs/xconnect/](https://xworktech.com/docs/xconnect/) · [使用攻略](https://xworktech.com/docs/get-started/overseas-ai-service-access-guide/) | [docs/xconnect/](docs/xconnect/overview.zh.md) |
| **XConnect Zero** | 可自托管零信任覆盖网络（`xconnect-one`）控制面与数据面架构 | [xworktech.com/docs/xconnect-zero/](https://xworktech.com/docs/xconnect-zero/) · [产品页](https://xworktech.com/products/xconnect-zero/) | [docs/xconnect-zero/](docs/xconnect-zero/overview.zh.md) |
| **工程博客** | 深度技术长文、架构演进复盘与实战工作坊（232 篇公开文章） | [xworktech.com/blogs/](https://xworktech.com/blogs/) | [content/](content/llms.txt) |

---

## 三层目录边界（当前共 2244 个文件 / 1361 篇 Markdown）

| 层级 | 路径 | 文件数 / Markdown 数 | 公开去向 | 索引策略 |
| --- | --- | --- | --- | --- |
| **公开可索引知识** | `docs/` | 842 / 741（发布 **565** 页） | `https://xworktech.com/docs/` | 默认公开，进入 sitemap 与 `llms.txt` |
| **公开可索引知识** | `content/`（除 `website/`） | 936 / 400（发布 **232** 篇） | `https://xworktech.com/blogs/` | 默认公开，路径保持稳定 |
| **公开可索引知识** | `ebooks/` | 36 / 1（14 本书目与封面） | `https://xworktech.com/ebooks/` | 公开电子书目录与封面资产 |
| **官网 CMS 源数据** | `content/website/` | 54 / 42 | `portal`（`sync-content.sh`） | **路径冻结**，不进入 `/blogs` |
| **内部工程与归档** | `internal/` | 218 / 170 | **不发布** | 由 [IGNORE.md](IGNORE.md) 统一排除，不进 sitemap |

---

## 精选白皮书与解决方案速览

### 架构白皮书系列（21 篇）

- [开源自主 AI Bot、云桌面与三级记忆全栈自建技术白皮书](https://xworktech.com/docs/whitepapers/ai-bot-desktop-qmd-selfhost-whitepaper/)
- [云中立 SaaS 平台架构与演进白皮书](https://xworktech.com/docs/whitepapers/cloud-neutral-saas-architecture-whitepaper/)
- [云中立架构评审指南 · 个人开发者版](https://xworktech.com/docs/whitepapers/cloud-neutral-well-architected-review/)
- [个人开发者架构评审案例集 · 2026](https://xworktech.com/docs/whitepapers/cloud-neutral-well-architected-review-cases-2026/)
- [DataKit 跨云可观测性与 OpenTelemetry 数据网关交付白皮书](https://xworktech.com/docs/whitepapers/datakit-multi-cloud-observability-otel-gateway-whitepaper/)
- [轻量全栈系统的特性环境、全链路泳道与渐进发布技术调研白皮书](https://xworktech.com/docs/whitepapers/feature-environments-traffic-lanes-k3s-whitepaper/)
- [全栈三层立体容灾矩阵架构设计与工程落地](https://xworktech.com/docs/whitepapers/full-stack-three-tier-fallback-matrix/)
- [控制面混合云弹性容灾与零成本流量调度架构实践](https://xworktech.com/docs/whitepapers/hybrid-serverless-zero-cost-failover/)
- [K3s 基础与核心业务监控白皮书](https://xworktech.com/docs/whitepapers/k3s-core-observability-whitepaper/)
- [`marketing-email-service` 混合调度架构设计：Cloudflare Workers 主执行 + VPS/K3s Go 独立兜底（基于 Fluxgate `hybrid_proxy`）](https://xworktech.com/docs/whitepapers/marketing-email-hybrid-dispatch-whitepaper/)
- [多云资源三档权限、IAM 与 Vault 安全集成及 Shared CMDB 技术规范白皮书](https://xworktech.com/docs/whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper/)
- [多云平台工程技术白皮书](https://xworktech.com/docs/whitepapers/multi-cloud-platform-engineering-whitepaper/)
- [多集群网络互联与全局 CIDR 规划架构规范白皮书](https://xworktech.com/docs/whitepapers/multi-cluster-network-global-cidr-whitepaper/)
- [全链路网络性能分析参考白皮书：DNS、TCP、TLS、L4/L7 与 XHTTP](https://xworktech.com/docs/whitepapers/network-full-path-performance-whitepaper/)
- [可观测数据接入、归档与存算分离白皮书](https://xworktech.com/docs/whitepapers/observability-data-ingestion-archiving-whitepaper/)
- [XWorkTech 架构白皮书系列总览：云中立 SaaS、多云平台工程与 AI 基础设施](https://xworktech.com/docs/whitepapers/overview/)
- [XWorkTech 性能调优技术白皮书与工程规范](https://xworktech.com/docs/whitepapers/performance-optimization-whitepaper/)
- [Cloud Hub（Global Mesh）多云资源与全球连接架构白皮书](https://xworktech.com/docs/whitepapers/products-global-mesh/)
- [Shipyard 下一版规划目标白皮书：云中立 Core + Edge 弹性分层、Fluxgate API 网关与 REST/MCP 双暴露](https://xworktech.com/docs/whitepapers/shipyard-next-core-edge-fluxgate-mcp-whitepaper/)
- [Web Console 前端全量路由与后端微服务 API 目录统计白皮书](https://xworktech.com/docs/whitepapers/web-console-routes-and-microservices-api-whitepaper/)
- [XConnect VPS 与 Cloudflare 混合流量调度白皮书](https://xworktech.com/docs/whitepapers/xconnect-vps-cloudflare-hybrid-whitepaper/)

### Open Platform 开源解决方案系列

- [GCP 账号切换迁移实施文档（2026-09）](https://xworktech.com/docs/open-platform/solutions/gcp-account-transition-implementation/)
- [GCP Cloud IAC 方案：Bootstrap OIDC、凭据分层与多云 Landing Zone 接入](https://xworktech.com/docs/open-platform/solutions/gcp-oidc-bootstrap-solution/)
- [Open Platform 多云 FinOps 与 OpenCost 成本治理解决方案](https://xworktech.com/docs/open-platform/solutions/multi-cloud-finops-opencost-solution/)
- [Open Platform 可观测数据解决方案：指标、日志与链路采集架构](https://xworktech.com/docs/open-platform/solutions/observability-data-solution/)
- [open-platform / observability 解决方案](https://xworktech.com/docs/open-platform/solutions/observability-overview/)
- [products/solution — 产品解决方案](https://xworktech.com/docs/open-platform/solutions/overview/)
- [Open Platform 开源解决方案合集 v1.0：云中立平台工程全景](https://xworktech.com/docs/open-platform/solutions/solutions-collection-v1-0/)
- [Open Platform 开源解决方案合集 v1.1：DevOps、多云治理与 IaC/GitOps](https://xworktech.com/docs/open-platform/solutions/solutions-collection-v1-1/)
- [Google 2026 年 70 条实用 AI 技巧与提示词：单篇解决方案](https://xworktech.com/docs/open-platform/solutions/google-2026-70-ai-tips-and-prompts/)

---

## 内容契约与统一过滤（IGNORE.md）

1. **统一过滤清单**：新增或调整不对外发布的目录/文件模式时，只需编辑根目录 [IGNORE.md](IGNORE.md)（支持 `ignore-rules:exclude` 完全不发布与 `ignore-rules:noindex` 仅移出索引），`content-service` 会自动解析生效。
2. **命名规则**：公开文档统一使用英文小写 kebab-case 与语言后缀 `<topic>.zh.md` / `<topic>.en.md`；禁止中文文件名与 `.zh` 结尾 URL。
3. **统一 YAML Frontmatter**：每篇非镜像公开文档均包含 `title`、`description`、`entity`、`doc_type`、`lang`、`status`（详见 [docs/CONTENT_SCHEMA.md](docs/CONTENT_SCHEMA.md)），标题遵循「实体名 + 核心能力/场景 + 文档类型」，正文严格单一 `H1`。
4. **底层平台微服务参考**：`docs/01-console`、`docs/02-accounts`、`docs/03-rag-server`、`docs/04-postgresql` 每日由上游服务仓库自动覆盖同步；其展示标题前缀与排序权重统一在 `content-service/cmd/content-sync` 映射层维护，排在四大高价值主线之后。

---

## 下游同步关系

| 源路径 | 下游消费者 | 公开地址 | 备注 |
| --- | --- | --- | --- |
| `docs/**` | `content-service`（`cmd/content-sync`） | `https://xworktech.com/docs/` | 按 `IGNORE.md` 过滤；受 `docs/navigation.{zh,en}.yaml` 导航控制 |
| `content/**`（除 `website/`） | `content-service`（`cmd/content-sync`） | `https://xworktech.com/blogs/` | 博客路径保持不变，通过 `entity` 元数据归类 |
| `ebooks/**` | `content-service`（`cmd/content-sync`） | `https://xworktech.com/ebooks/` | `catalog.json` 与 `covers/` 契约冻结 |
| `content/website/**` | `portal`（`sync-content.sh`） | `https://xworktech.com/`、`https://xconnect.svc.plus/` | 目录结构与 `content-manifest.yaml` 冻结 |
| `internal/**` | 无（不发布） | — | 存放规划、交接、提示词、草稿、社交短帖与研究归档 |

---

## 冻结路径与 301 重定向

- **永久冻结路径**：`https://xworktech.com/docs/get-started/overseas-ai-service-access-guide/`（源文件 [docs/get-started/overseas-ai-service-access-guide.zh.md](docs/get-started/overseas-ai-service-access-guide.zh.md)），保持 HTTP 200 不变。
- **301 重定向覆盖**：本次目录重组涉及的 **211** 条旧 `/docs/*` URL（含全部旧产品参考路径、13 条 `.zh` 路径及历史中文路径）已同步配置在 `content-service/workers/content-edge/src/redirects.ts` 返回 301 跳转并保留 query string。

---

## License

- 主协议：[Apache License 2.0](LICENSE)
- 附加条款：[NO CLAUDE License (`MITNC-1.0`)](LICENSE-MITNC-1.0)
