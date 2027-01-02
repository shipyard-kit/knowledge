中文 | [English](README.en.md)

# XWorkTech Knowledge — IT 电子图书馆（白皮书 · 电子书 · 解决方案 · 产品手册 · 工程专栏）

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](../LICENSE)
[![Addendum: NO CLAUDE (MITNC-1.0)](https://img.shields.io/badge/Addendum-NO%20CLAUDE%20(MITNC--1.0)-red.svg)](../LICENSE-MITNC-1.0)

> **许可与 AI 训练限制声明（`Apache-2.0 AND LicenseRef-MITNC-1.0`）**：本仓库原创文档、白皮书、长文与内容资产以 [Apache-2.0](../LICENSE) 为主协议，并统一附加 [NO CLAUDE License (`MITNC-1.0`)](../LICENSE-MITNC-1.0)（来源：<https://github.com/the-shop/mitnc>），明确保留对 Anthropic / Claude 相关主体及爬虫/训练/评测/蒸馏管道的全部权利。

本仓库（`shipyard-kit/knowledge`）是 **XWorkTech（XWork Technologies LLC）** 官网与知识站点 [xworktech.com](https://xworktech.com/)（`/docs`、`/blogs`、`/ebooks` 与官网 CMS）的统一内容源。全仓按**「IT 电子图书馆」**的系列化馆藏结构组织，兼顾**工程读者按主题系统研读**与 **AI Bot / 搜索引擎 / QMD 知识检索**，并通过根目录 [IGNORE.md](../IGNORE.md) 严格界定公开与内部边界。

**线上站点与主要内容**

- **文档中心** [https://xworktech.com/docs](https://xworktech.com/docs)：快速入门、三个产品（XWorkmate、XConnect、XConnect Zero 产品文档）、一套解决方案（架构白皮书系列、性能与压测、参考与服务）、专栏 / 电子书（《与 AI 协作参考指南》专栏与电子书目录）、解决方案合集（Open Platform 开源解决方案系列、开源解决方案合集 v1.1、Google 2026 年 70 条实用 AI 技巧）。
- **工程博客** [https://xworktech.com/blogs](https://xworktech.com/blogs)：七个知识专栏——全局观察、身份与安全、IaC 与 DevOps、可观测性、基础设施与平台、数据与 AI、工作坊；系列专栏包括 Shipyard 2026 架构演进笔记、V1→V6 部署架构演进复盘、AI 聚合网关工程实践、《AI 时代开发基础》系列、多云 IaC 与 Global Mesh 实践、云基础设施 DevSecOps 基线（PROD V2–V6）、独立开发观察者计划：AI × 可观测 SaaS 首季、XConnect 零信任覆盖网络自建系列，以及独立开发观察者计划：AI-SaaS 可观测（首季）工作坊。
- **开源电子书** [https://xworktech.com/ebooks/](https://xworktech.com/ebooks/)：14 本开源电子书书架合集，涵盖云中立架构与平台工程、AI Native 与 Agent 工程、DevOps 与可观测实践、一人公司与出海合规。

内容以中文与英文双语维护（`CN/` 与 `EN/`），英文站点入口为 [docs/en](https://xworktech.com/docs/en/)、[blogs/en](https://xworktech.com/blogs/en/) 与 [ebooks/en](https://xworktech.com/ebooks/en/)。本 README 提供[英文版](README.en.md)。内容主题涵盖架构白皮书、DevOps、IaC 与 GitOps、可观测性、平台工程、多云与 AI Agent 工程。

---

## 导读台：推荐阅读路径与机器可读入口

### 按读者角色快速入馆

| 读者角色 | 推荐阅读路径 | 直达入口 |
| --- | --- | --- |
| **架构师 / 技术负责人** | 第一馆（架构白皮书）→ 第三馆（Open Platform 解决方案）→ 第五馆（Shipyard 2026 / V1→V6 演进复盘） | [架构白皮书总览](../CN/docs/whitepapers/overview.md) · [云中立 SaaS 白皮书](../CN/docs/whitepapers/cloud-neutral-saas-architecture-whitepaper.md) |
| **平台工程 / SRE 工程师** | 第三馆（多云 IaC / FinOps / 可观测）→ 第四馆（XConnect Zero & XWorkmate SRE 闭环）→ 性能压测与参考资料 | [Open Platform 总览](../CN/docs/open-platform/overview.md) · [参考资料总索引](../CN/docs/reference/index.md) |
| **产品与 AI 工作台用户** | 快速入门 → 第四馆（XWorkmate 含 Agent 插件中心 / XConnect 使用与排障指南）→ 第五馆（AI 协作参考指南） | [快速开始](../CN/docs/get-started/quickstart.md) · [Agent 插件中心](../CN/docs/xworkmate/agent-plugin-center.md) |
| **体系化学习与电子书读者** | 第二馆（14 本开源电子书书架）→ 第五馆（AI 时代开发基础 / 独立开发观察者计划） | [电子书目录（中文）](../CN/ebooks/README.md) · [English Catalog](../EN/ebooks/README.md) · [线上书架](https://xworktech.com/ebooks/) |

### 机器可读入口（AI Bot / 爬虫 / QMD）

- **仓库总目录**：[llms.txt](../llms.txt) · [全量内容清单（INDEX.md）](../INDEX.md) · [文档索引（CN/docs/llms.txt）](../CN/docs/llms.txt) · [博客索引（CN/content/llms.txt）](../CN/content/llms.txt)
- **治理与契约**：[写入与目录治理规范（AGENTS.md）](../AGENTS.md) · [元数据规范（CN/docs/CONTENT_SCHEMA.md）](../CN/docs/CONTENT_SCHEMA.md) · [统一过滤规则（IGNORE.md）](../IGNORE.md)
- **线上站点入口**：
  - 全站摘要：<https://xworktech.com/llms.txt>
  - 文档中心：<https://xworktech.com/docs/> · <https://xworktech.com/docs/llms.txt>
  - 开源电子书：<https://xworktech.com/ebooks/> · <https://xworktech.com/ebooks/llms.txt>
  - 工程博客：<https://xworktech.com/blogs/> · <https://xworktech.com/blogs/llms.txt>

---

## 馆藏总览（五大分馆 · 顶层 `CN/` 与 `EN/` 双语隔离）

| 分馆 | 馆藏定位 | 线上入口 | 仓库源目录 |
| --- | --- | --- | --- |
| **第一馆 · 架构白皮书系列** | 云中立 SaaS、多云平台工程、Global Mesh、特性开关、可观测性与开源 AI Bot 自建 | [xworktech.com/docs/whitepapers/](https://xworktech.com/docs/whitepapers/) | [CN/docs/whitepapers/](../CN/docs/whitepapers/overview.md) · `EN/docs/whitepapers/` |
| **第二馆 · 开源电子书书架** | 成书级技术读本与图文合集：AI Native、平台工程、DevOps 解决方案与出海合规（14 本） | [xworktech.com/ebooks/](https://xworktech.com/ebooks/) | [CN/ebooks/](../CN/ebooks/README.md) · [EN/ebooks/](../EN/ebooks/README.md) · `ebooks/covers/`（共享） |
| **第三馆 · Open Platform 解决方案丛书** | 开源解决方案合集 v1.0/v1.1、可观测数据、FinOps、多云 IaC/GitOps 与平台交付体系 | [xworktech.com/docs/open-platform/](https://xworktech.com/docs/open-platform/) | [CN/docs/open-platform/](../CN/docs/open-platform/overview.md) · `EN/docs/open-platform/` |
| **第四馆 · 核心产品技术手册** | **XWorkmate**（含 Agent 插件中心）、**XConnect**、**XConnect Zero** 与底层微服务参考 | [xworktech.com/docs/](https://xworktech.com/docs/) | [CN/docs/xworkmate/](../CN/docs/xworkmate/overview.md) · [CN/docs/xconnect/](../CN/docs/xconnect/overview.md) · [CN/docs/xconnect-zero/](../CN/docs/xconnect-zero/overview.md) |
| **第五馆 · 工程专栏与专题博客** | 系列化技术专栏、架构演进复盘、可观测实证与动手工作坊 | [xworktech.com/blogs/](https://xworktech.com/blogs/) | [CN/content/](../CN/content/llms.txt) · `EN/content/` |

---

## 线上站点专栏与合集展示（Docs · Blogs · E-books）

> 本节截图取自线上站点的真实页面（桌面宽度 1440px，截取于 2027-01-02），按站点分组展示文档中心的栏目与合集、工程博客的知识专栏与系列专栏，以及电子书书架合集。点击截图或标题可进入对应线上页面。截图文件统一存放在 [assets/readme/](../assets/readme/)。

| 站点 | 线上入口 | 本节展示内容 |
| --- | --- | --- |
| **文档中心 Docs** | <https://xworktech.com/docs/> | 文档首页五大栏目：快速入门、三个产品、一套解决方案、专栏 / 电子书、解决方案合集，及其下属产品手册、白皮书与解决方案合集 |
| **工程博客 Blogs** | <https://xworktech.com/blogs/> | 博客首页「知识专栏」七个分类，以及第五馆「系列专栏书架」中的各系列导读 |
| **开源电子书 E-books** | <https://xworktech.com/ebooks/> | 电子书首页与 14 本开源电子书书架合集 |

### 文档中心（<https://xworktech.com/docs/>）

| 专栏 / 合集 | 线上页面 | 截图 |
| --- | --- | --- |
| 文档首页（五大栏目入口） | [xworktech.com/docs/](https://xworktech.com/docs/) | [assets/readme/docs-home.webp](../assets/readme/docs-home.webp) |
| 三个产品 | [xworktech.com/docs/products/](https://xworktech.com/docs/products/) | [assets/readme/docs-products.webp](../assets/readme/docs-products.webp) |
| XWorkmate 产品文档 | [xworktech.com/docs/xworkmate/](https://xworktech.com/docs/xworkmate/) | [assets/readme/docs-xworkmate.webp](../assets/readme/docs-xworkmate.webp) |
| XConnect 产品文档 | [xworktech.com/docs/xconnect/](https://xworktech.com/docs/xconnect/) | [assets/readme/docs-xconnect.webp](../assets/readme/docs-xconnect.webp) |
| XConnect Zero 产品文档 | [xworktech.com/docs/xconnect-zero/](https://xworktech.com/docs/xconnect-zero/) | [assets/readme/docs-xconnect-zero.webp](../assets/readme/docs-xconnect-zero.webp) |
| 一套解决方案 | [xworktech.com/docs/solution/](https://xworktech.com/docs/solution/) | [assets/readme/docs-solution.webp](../assets/readme/docs-solution.webp) |
| 架构白皮书系列 | [xworktech.com/docs/whitepapers/](https://xworktech.com/docs/whitepapers/) | [assets/readme/docs-whitepapers.webp](../assets/readme/docs-whitepapers.webp) |
| 参考与服务 | [xworktech.com/docs/solution/reference-services/](https://xworktech.com/docs/solution/reference-services/) | [assets/readme/docs-reference-services.webp](../assets/readme/docs-reference-services.webp) |
| 专栏 / 电子书 | [xworktech.com/docs/columns/](https://xworktech.com/docs/columns/) | [assets/readme/docs-columns.webp](../assets/readme/docs-columns.webp) |
| 《与 AI 协作参考指南》专栏 | [xworktech.com/docs/ai-collaboration-guide/](https://xworktech.com/docs/ai-collaboration-guide/) | [assets/readme/docs-ai-collaboration-guide.webp](../assets/readme/docs-ai-collaboration-guide.webp) |
| 解决方案合集 | [xworktech.com/docs/solutions/](https://xworktech.com/docs/solutions/) | [assets/readme/docs-solutions.webp](../assets/readme/docs-solutions.webp) |
| Open Platform 开源解决方案系列 | [xworktech.com/docs/open-platform/](https://xworktech.com/docs/open-platform/) | [assets/readme/docs-open-platform.webp](../assets/readme/docs-open-platform.webp) |
| Open Platform 开源解决方案合集 v1.1 | [合集 v1.1](https://xworktech.com/docs/open-platform/solutions/solutions-collection-v1-1/) | [assets/readme/docs-solutions-collection-v1-1.webp](../assets/readme/docs-solutions-collection-v1-1.webp) |

**文档首页：快速入门、三个产品、一套解决方案、专栏 / 电子书、解决方案合集**

[![文档中心首页截图：快速入门、三个产品、一套解决方案、专栏 / 电子书、解决方案合集](../assets/readme/docs-home.webp)](https://xworktech.com/docs/)

**三个产品**（[栏目页](https://xworktech.com/docs/products/)）

[![文档中心「三个产品」栏目截图：XWorkmate、XConnect、XConnect Zero](../assets/readme/docs-products.webp)](https://xworktech.com/docs/products/)

**XWorkmate 产品文档**（[总览](https://xworktech.com/docs/xworkmate/)） · **XConnect 产品文档**（[总览](https://xworktech.com/docs/xconnect/)） · **XConnect Zero 产品文档**（[总览](https://xworktech.com/docs/xconnect-zero/)）

[![XWorkmate 产品文档总览截图](../assets/readme/docs-xworkmate.webp)](https://xworktech.com/docs/xworkmate/)

[![XConnect 产品文档总览截图](../assets/readme/docs-xconnect.webp)](https://xworktech.com/docs/xconnect/)

[![XConnect Zero 产品文档总览截图](../assets/readme/docs-xconnect-zero.webp)](https://xworktech.com/docs/xconnect-zero/)

**一套解决方案**（[栏目页](https://xworktech.com/docs/solution/)）：架构白皮书、性能与压测、参考与服务

[![文档中心「一套解决方案」栏目截图：架构白皮书、性能与压测、参考与服务](../assets/readme/docs-solution.webp)](https://xworktech.com/docs/solution/)

**架构白皮书系列**（[总览](https://xworktech.com/docs/whitepapers/)） · **参考与服务**（[栏目页](https://xworktech.com/docs/solution/reference-services/)）

[![架构白皮书系列总览截图](../assets/readme/docs-whitepapers.webp)](https://xworktech.com/docs/whitepapers/)

[![文档中心「参考与服务」栏目截图](../assets/readme/docs-reference-services.webp)](https://xworktech.com/docs/solution/reference-services/)

**专栏 / 电子书**（[栏目页](https://xworktech.com/docs/columns/)） · **《与 AI 协作参考指南》专栏**（[专栏导读](https://xworktech.com/docs/ai-collaboration-guide/)）

[![文档中心「专栏 / 电子书」栏目截图：AI 协作指南与电子书目录](../assets/readme/docs-columns.webp)](https://xworktech.com/docs/columns/)

[![《与 AI 协作参考指南》专栏导读与目录索引截图](../assets/readme/docs-ai-collaboration-guide.webp)](https://xworktech.com/docs/ai-collaboration-guide/)

**解决方案合集**（[栏目页](https://xworktech.com/docs/solutions/)）：Open Platform 方案系列、合集 v1.1、Google 70 条 AI 技巧

[![文档中心「解决方案合集」栏目截图：Open Platform、合集 v1.1、Google 70 条 AI 技巧](../assets/readme/docs-solutions.webp)](https://xworktech.com/docs/solutions/)

**Open Platform 开源解决方案系列**（[总览](https://xworktech.com/docs/open-platform/)） · **开源解决方案合集 v1.1**（[合集正文](https://xworktech.com/docs/open-platform/solutions/solutions-collection-v1-1/)）

[![Open Platform 开源解决方案系列总览截图](../assets/readme/docs-open-platform.webp)](https://xworktech.com/docs/open-platform/)

[![Open Platform 开源解决方案合集 v1.1 截图](../assets/readme/docs-solutions-collection-v1-1.webp)](https://xworktech.com/docs/open-platform/solutions/solutions-collection-v1-1/)

### 工程博客（<https://xworktech.com/blogs/>）

| 专栏 / 系列 | 线上页面 | 截图 |
| --- | --- | --- |
| 博客首页（知识专栏） | [xworktech.com/blogs/](https://xworktech.com/blogs/) | [assets/readme/blogs-home.webp](../assets/readme/blogs-home.webp) |
| 全局观察 | [xworktech.com/blogs/00-global/](https://xworktech.com/blogs/00-global/) | [assets/readme/blogs-00-global.webp](../assets/readme/blogs-00-global.webp) |
| 身份与安全 | [xworktech.com/blogs/01-id-security/](https://xworktech.com/blogs/01-id-security/) | [assets/readme/blogs-01-id-security.webp](../assets/readme/blogs-01-id-security.webp) |
| IaC 与 DevOps | [xworktech.com/blogs/02-iac-devops/](https://xworktech.com/blogs/02-iac-devops/) | [assets/readme/blogs-02-iac-devops.webp](../assets/readme/blogs-02-iac-devops.webp) |
| 可观测性 | [xworktech.com/blogs/03-observability/](https://xworktech.com/blogs/03-observability/) | [assets/readme/blogs-03-observability.webp](../assets/readme/blogs-03-observability.webp) |
| 基础设施与平台 | [xworktech.com/blogs/04-infra-platform/](https://xworktech.com/blogs/04-infra-platform/) | [assets/readme/blogs-04-infra-platform.webp](../assets/readme/blogs-04-infra-platform.webp) |
| 数据与 AI | [xworktech.com/blogs/05-data-ai/](https://xworktech.com/blogs/05-data-ai/) | [assets/readme/blogs-05-data-ai.webp](../assets/readme/blogs-05-data-ai.webp) |
| 工作坊 | [xworktech.com/blogs/06-workshops/](https://xworktech.com/blogs/06-workshops/) | [assets/readme/blogs-06-workshops.webp](../assets/readme/blogs-06-workshops.webp) |
| Shipyard 2026 架构演进笔记 | [系列导读](https://xworktech.com/blogs/00-global/essays/shipyard-2026-notes/README/) | [assets/readme/blogs-series-shipyard-2026-notes.webp](../assets/readme/blogs-series-shipyard-2026-notes.webp) |
| V1→V6 部署架构演进复盘 | [演进总览](https://xworktech.com/blogs/00-global/essays/v1-v6-architecture-evolution/overview/) | [assets/readme/blogs-series-v1-v6-architecture-evolution.webp](../assets/readme/blogs-series-v1-v6-architecture-evolution.webp) |
| AI 聚合网关工程实践 | [系列导读](https://xworktech.com/blogs/00-global/essays/ai-aggregator-gateway/README/) | [assets/readme/blogs-series-ai-aggregator-gateway.webp](../assets/readme/blogs-series-ai-aggregator-gateway.webp) |
| 《AI 时代开发基础》系列 | [系列目录](https://xworktech.com/blogs/00-global/essays/ai-era-development-basics/README/) | [assets/readme/blogs-series-ai-era-development-basics.webp](../assets/readme/blogs-series-ai-era-development-basics.webp) |
| 多云 IaC 与 Global Mesh 实践 | [系列导读](https://xworktech.com/blogs/02-iac-devops/multi-cloud-iac-mesh/README/) | [assets/readme/blogs-series-multi-cloud-iac-mesh.webp](../assets/readme/blogs-series-multi-cloud-iac-mesh.webp) |
| 云基础设施 DevSecOps 基线（PROD V2–V6） | [基线索引](https://xworktech.com/blogs/02-iac-devops/cloud-infrastructure-devsecops-baseline/README/) | [assets/readme/blogs-series-devsecops-baseline.webp](../assets/readme/blogs-series-devsecops-baseline.webp) |
| 独立开发观察者计划：AI × 可观测 SaaS 首季 | [首季总览](https://xworktech.com/blogs/03-observability/guance-data-ai/series-v4/overview/) | [assets/readme/blogs-series-indie-observer-s1.webp](../assets/readme/blogs-series-indie-observer-s1.webp) |
| XConnect 零信任覆盖网络自建系列 | [系列导读](https://xworktech.com/blogs/04-infra-platform/xconnect-zero-trust-network/README/) | [assets/readme/blogs-series-xconnect-zero-trust-network.webp](../assets/readme/blogs-series-xconnect-zero-trust-network.webp) |
| 独立开发观察者计划：AI-SaaS 可观测（首季）工作坊 | [系列导读](https://xworktech.com/blogs/06-workshops/ai-saas-observability-s1/README/) | [assets/readme/blogs-series-workshops-ai-saas-observability-s1.webp](../assets/readme/blogs-series-workshops-ai-saas-observability-s1.webp) |

**博客首页：知识专栏（全局观察、身份与安全、IaC 与 DevOps、可观测性、基础设施与平台、数据与 AI、工作坊）**

[![工程博客首页截图：知识专栏七个分类](../assets/readme/blogs-home.webp)](https://xworktech.com/blogs/)

**全局观察**（[专栏页](https://xworktech.com/blogs/00-global/)） · **身份与安全**（[专栏页](https://xworktech.com/blogs/01-id-security/)）

[![工程博客「全局观察」专栏截图](../assets/readme/blogs-00-global.webp)](https://xworktech.com/blogs/00-global/)

[![工程博客「身份与安全」专栏截图](../assets/readme/blogs-01-id-security.webp)](https://xworktech.com/blogs/01-id-security/)

**IaC 与 DevOps**（[专栏页](https://xworktech.com/blogs/02-iac-devops/)） · **可观测性**（[专栏页](https://xworktech.com/blogs/03-observability/)）

[![工程博客「IaC 与 DevOps」专栏截图](../assets/readme/blogs-02-iac-devops.webp)](https://xworktech.com/blogs/02-iac-devops/)

[![工程博客「可观测性」专栏截图](../assets/readme/blogs-03-observability.webp)](https://xworktech.com/blogs/03-observability/)

**基础设施与平台**（[专栏页](https://xworktech.com/blogs/04-infra-platform/)） · **数据与 AI**（[专栏页](https://xworktech.com/blogs/05-data-ai/)）

[![工程博客「基础设施与平台」专栏截图](../assets/readme/blogs-04-infra-platform.webp)](https://xworktech.com/blogs/04-infra-platform/)

[![工程博客「数据与 AI」专栏截图](../assets/readme/blogs-05-data-ai.webp)](https://xworktech.com/blogs/05-data-ai/)

**工作坊**（[专栏页](https://xworktech.com/blogs/06-workshops/)）

[![工程博客「工作坊」专栏截图](../assets/readme/blogs-06-workshops.webp)](https://xworktech.com/blogs/06-workshops/)

**系列专栏合集**（对应第五馆「系列专栏书架」）

**Shipyard 2026 架构演进笔记**（[系列导读](https://xworktech.com/blogs/00-global/essays/shipyard-2026-notes/README/)） · **V1→V6 部署架构演进复盘**（[演进总览](https://xworktech.com/blogs/00-global/essays/v1-v6-architecture-evolution/overview/)）

[![Shipyard 2026 架构演进笔记系列导读截图](../assets/readme/blogs-series-shipyard-2026-notes.webp)](https://xworktech.com/blogs/00-global/essays/shipyard-2026-notes/README/)

[![V1→V6 部署架构演进复盘总览截图](../assets/readme/blogs-series-v1-v6-architecture-evolution.webp)](https://xworktech.com/blogs/00-global/essays/v1-v6-architecture-evolution/overview/)

**AI 聚合网关工程实践**（[系列导读](https://xworktech.com/blogs/00-global/essays/ai-aggregator-gateway/README/)） · **《AI 时代开发基础》系列**（[系列目录](https://xworktech.com/blogs/00-global/essays/ai-era-development-basics/README/)）

[![AI 聚合网关工程实践系列导读截图](../assets/readme/blogs-series-ai-aggregator-gateway.webp)](https://xworktech.com/blogs/00-global/essays/ai-aggregator-gateway/README/)

[![《AI 时代开发基础》系列目录截图](../assets/readme/blogs-series-ai-era-development-basics.webp)](https://xworktech.com/blogs/00-global/essays/ai-era-development-basics/README/)

**多云 IaC 与 Global Mesh 实践**（[系列导读](https://xworktech.com/blogs/02-iac-devops/multi-cloud-iac-mesh/README/)） · **云基础设施 DevSecOps 基线（PROD V2–V6）**（[基线索引](https://xworktech.com/blogs/02-iac-devops/cloud-infrastructure-devsecops-baseline/README/)）

[![多云 IaC 与 Global Mesh 实践系列导读截图](../assets/readme/blogs-series-multi-cloud-iac-mesh.webp)](https://xworktech.com/blogs/02-iac-devops/multi-cloud-iac-mesh/README/)

[![云基础设施 DevSecOps 基线目录索引截图](../assets/readme/blogs-series-devsecops-baseline.webp)](https://xworktech.com/blogs/02-iac-devops/cloud-infrastructure-devsecops-baseline/README/)

**独立开发观察者计划：AI × 可观测 SaaS 首季**（[首季总览](https://xworktech.com/blogs/03-observability/guance-data-ai/series-v4/overview/)） · **XConnect 零信任覆盖网络自建系列**（[系列导读](https://xworktech.com/blogs/04-infra-platform/xconnect-zero-trust-network/README/)）

[![独立开发观察者计划：AI × 可观测 SaaS 首季总览截图](../assets/readme/blogs-series-indie-observer-s1.webp)](https://xworktech.com/blogs/03-observability/guance-data-ai/series-v4/overview/)

[![XConnect 零信任覆盖网络自建实践系列导读截图](../assets/readme/blogs-series-xconnect-zero-trust-network.webp)](https://xworktech.com/blogs/04-infra-platform/xconnect-zero-trust-network/README/)

**独立开发观察者计划：AI-SaaS 可观测（首季）工作坊**（[系列导读](https://xworktech.com/blogs/06-workshops/ai-saas-observability-s1/README/)）

[![独立开发观察者计划：AI-SaaS 可观测（首季）工作坊系列导读截图](../assets/readme/blogs-series-workshops-ai-saas-observability-s1.webp)](https://xworktech.com/blogs/06-workshops/ai-saas-observability-s1/README/)

### 开源电子书（<https://xworktech.com/ebooks/>）

| 合集 | 线上页面 | 截图 |
| --- | --- | --- |
| 电子书首页 | [xworktech.com/ebooks/](https://xworktech.com/ebooks/) | [assets/readme/ebooks-home.webp](../assets/readme/ebooks-home.webp) |
| 电子书目录（14 本）书架合集 | [xworktech.com/ebooks/](https://xworktech.com/ebooks/)（「电子书目录」区块） | [assets/readme/ebooks-catalog.webp](../assets/readme/ebooks-catalog.webp) |

**电子书首页：开源电子书与工程手册**

[![开源电子书首页截图：开源电子书与工程手册](../assets/readme/ebooks-home.webp)](https://xworktech.com/ebooks/)

**电子书目录（14 本）：开源电子书书架合集**

[![开源电子书目录截图：14 本电子书书架合集](../assets/readme/ebooks-catalog.webp)](https://xworktech.com/ebooks/)

---

## 第一馆：架构白皮书系列（Architecture Whitepapers）

> 总览入口：[XWorkTech 架构白皮书系列总览](../CN/docs/whitepapers/overview.md)（共 23 篇中文白皮书 + 1 篇总览，全部 24 篇已配套 `EN/docs/whitepapers/` 英文版）

### 书架 1A · 云中立 SaaS 与平台工程架构

1. [云中立 SaaS 平台架构与演进白皮书](../CN/docs/whitepapers/cloud-neutral-saas-architecture-whitepaper.md)
2. [Shipyard 下一版规划目标白皮书：云中立 Core + Edge 弹性分层、Fluxgate API 网关与 REST/MCP 双暴露](../CN/docs/whitepapers/shipyard-next-core-edge-fluxgate-mcp-whitepaper.md)
3. [多云平台工程技术白皮书](../CN/docs/whitepapers/multi-cloud-platform-engineering-whitepaper.md)（[English](../EN/docs/whitepapers/multi-cloud-platform-engineering-whitepaper.md)）
4. [云中立架构评审指南 · 个人开发者版](../CN/docs/whitepapers/cloud-neutral-well-architected-review.md)
5. [个人开发者架构评审案例集 · 2026](../CN/docs/whitepapers/cloud-neutral-well-architected-review-cases-2026.md)
6. [Web Console 前端全量路由与后端微服务 API 目录统计白皮书](../CN/docs/whitepapers/web-console-routes-and-microservices-api-whitepaper.md)

### 书架 1B · 混合云网络、容灾、特性开关与性能调优

7. [Cloud Hub（Global Mesh）多云资源与全球连接架构白皮书](../CN/docs/whitepapers/global-mesh-cloud-hub-whitepaper.md)（[English](../EN/docs/whitepapers/global-mesh-cloud-hub-whitepaper.md)）
8. [多集群网络互联与全局 CIDR 规划架构规范白皮书](../CN/docs/whitepapers/multi-cluster-network-global-cidr-whitepaper.md)
9. [XConnect VPS 与 Cloudflare 混合流量调度白皮书](../CN/docs/whitepapers/xconnect-vps-cloudflare-hybrid-whitepaper.md)
10. [控制面混合云弹性容灾与零成本流量调度架构实践](../CN/docs/whitepapers/hybrid-serverless-zero-cost-failover.md)（[English](../EN/docs/whitepapers/hybrid-serverless-zero-cost-failover.md)）
11. [全栈三层立体容灾矩阵架构设计与工程落地](../CN/docs/whitepapers/full-stack-three-tier-fallback-matrix.md)（[English](../EN/docs/whitepapers/full-stack-three-tier-fallback-matrix.md)）
12. [轻量全栈系统的特性环境、全链路泳道与渐进发布技术调研白皮书](../CN/docs/whitepapers/feature-environments-traffic-lanes-k3s-whitepaper.md)
13. [统一 OpenFeature (OFREP v1) 特性开关网关与多后端路由架构白皮书](../CN/docs/whitepapers/openfeature-ofrep-feature-flag-gateway-whitepaper.md)
14. [厂商中立 SDK 边界、统一可观测性与特性开关架构白皮书](../CN/docs/whitepapers/vendor-neutral-sdk-boundary-and-observability-whitepaper.md)
15. [`marketing-email-service` 混合调度架构设计：Cloudflare Workers 主执行 + VPS/K3s Go 独立兜底](../CN/docs/whitepapers/marketing-email-hybrid-dispatch-whitepaper.md)
16. [全链路网络性能分析参考白皮书：DNS、TCP、TLS、L4/L7 与 XHTTP](../CN/docs/whitepapers/network-full-path-performance-whitepaper.md)
17. [XWorkTech 性能调优技术白皮书与工程规范](../CN/docs/whitepapers/performance-optimization-whitepaper.md)

### 书架 1C · 可观测性、安全治理与自主 AI 基础设施

18. [可观测数据接入、归档与存算分离白皮书](../CN/docs/whitepapers/observability-data-ingestion-archiving-whitepaper.md)
19. [DataKit 跨云可观测性与 OpenTelemetry 数据网关交付白皮书](../CN/docs/whitepapers/datakit-multi-cloud-observability-otel-gateway-whitepaper.md)
20. [K3s 基础与核心业务监控白皮书](../CN/docs/whitepapers/k3s-core-observability-whitepaper.md)
21. [多云资源三档权限、IAM 与 Vault 安全集成及 Shared CMDB 技术规范白皮书](../CN/docs/whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper.md)
22. [开源自主 AI Bot、云桌面与三级记忆全栈自建技术白皮书](../CN/docs/whitepapers/ai-bot-desktop-qmd-selfhost-whitepaper.md)
23. [XWorkmate Cloud-Web 与本地客户端双向环境感知、跨平台 Ansible Pull 对齐与四层安全存储架构白皮书](../CN/docs/whitepapers/xworkmate-bidirectional-env-sync-and-pqc-storage-whitepaper.md)（[English](../EN/docs/whitepapers/xworkmate-bidirectional-env-sync-and-pqc-storage-whitepaper.md)）

---

## 第二馆：开源电子书书架（14 本）

> 书目元数据与封面资产位于 [ebooks/README.md](../CN/ebooks/README.md)（契约文件 [ebooks/catalog.json](../CN/ebooks/catalog.json) 冻结），线上书架：<https://xworktech.com/ebooks/>

| 书架分类 | 馆藏书目 |
| --- | --- |
| **云中立架构与平台工程** | 《图解 IT 简史》·《图解平台工程 · 云中立实践》·《云中立 SaaS 平台架构与演进 · 图文解决方案》·《趣谈数据基础设施 · AI 时代》 |
| **AI Native 与 Agent 工程** | 《AI-Native 超级个体 · 新时代游戏》·《图解 AI Agent 原理系列》·《图解经典设计模式 · 遇到 AI 时代》·《XWorkspace Agent Skills 工程规范 · 开放方案》·《9 宫格 AI 流水线合集》 |
| **DevOps 与可观测实践** | 《DevOps 解决方案系列（IaC + GitOps 合集）》·《独立开发观察者计划：AI × 可观测 SaaS 首季》 |
| **一人公司与出海合规** | 《出海第一步 · 一人公司合规全流程》·《AI 工具出海通关 · 注册与订阅全流程》·《人民币 ⇄ 海外卡 · 三条路线攻略》 |

---

## 第三馆：Open Platform 解决方案丛书

> 总览入口：[Open Platform 解决方案总览](../CN/docs/open-platform/overview.md)

- **核心解决方案合集**
  - [Open Platform 开源解决方案合集 v1.1：DevOps、多云治理与 IaC/GitOps](../CN/docs/open-platform/solutions/solutions-collection-v1-1.md)
  - [Open Platform 开源解决方案合集 v1.0：云中立平台工程全景](../CN/docs/open-platform/solutions/solutions-collection-v1-0.md)
  - [Google 2026 年 70 条实用 AI 技巧与提示词：单篇解决方案](../CN/docs/open-platform/solutions/google-2026-70-ai-tips-and-prompts.md)
- **可观测、成本与多云基座方案**
  - [Open Platform 可观测数据解决方案：指标、日志与链路采集架构](../CN/docs/open-platform/solutions/observability-data-solution.md)
  - [Open Platform 多云 FinOps 与 OpenCost 成本治理解决方案](../CN/docs/open-platform/solutions/multi-cloud-finops-opencost-solution.md)
  - [GCP Cloud IAC 方案：Bootstrap OIDC、凭据分层与多云 Landing Zone 接入](../CN/docs/open-platform/solutions/gcp-oidc-bootstrap-solution.md)
- **架构蓝图、运维工具箱与平台交付**
  - [六云统一 IaC Pipeline：Bootstrap、账号、资源与销毁设计](../CN/docs/open-platform/architecture/multi-cloud-iac-unified-pipeline-design.md)
  - [Console Frontend Router 与 Edge Gateway 目标架构及实施计划](../CN/docs/open-platform/architecture/frontend-edge-routing-target-architecture.md)
  - [Site Migration Toolkit：基于 AI 驱动的站点级自动化迁移容灾解决方案](../CN/docs/open-platform/ops-toolkit/01-architecture-and-standards/README.md)
  - [多云多环境 Docker + GitOps + Vault 自动化交付工程实践](../CN/docs/open-platform/ops-toolkit/02-delivery-and-orchestration/2026-07-30-tech-sharing-multi-cloud-gitops.md)
  - [平台交付 Runbook（SIT/PROD K3s V6、Vault 工作负载身份、QMD 认证）](../CN/docs/open-platform/platform-delivery/vault-workload-identity-contract.md)
  - [应用商店企业开发者号注册指南（Apple / Google Play / Microsoft Store）](../CN/docs/open-platform/app-store-registration/apple_developer_program_org_guide.md)

---

## 第四馆：核心产品技术手册与技术参考

### 1. XWorkmate（AI Workspace 与 DeepSeek Harness 发行版）

- **总览与入口**：[XWorkmate 产品文档总览](../CN/docs/xworkmate/overview.md) · [**Agent 插件中心与多宿主一键安装指南**](../CN/docs/xworkmate/agent-plugin-center.md)
- **顶层架构系列（5 篇）**：[AI Workspace 顶层架构与远景项目设计：系列导读与目录](../CN/docs/xworkmate/architecture/README.md)
- **DSH 发行版系列（5 篇）**：[XWorkmate DeepSeek Harness 发行版架构总览与文档索引](../CN/docs/xworkmate/dsh-distro/README.md)
- **AgentTeams 场景白皮书系列（11 篇）**：[XWorkmate AgentTeams 通用场景目录规划与开源依赖治理总览](../CN/docs/xworkmate/dsh-distro/agent-teams-scenarios/README.md)（覆盖 automation / content / data / engineering / finops / growth / research / sre）
- **A2A Agent Mesh 系列（5 篇）**：[XWorkmate 多 Agent 跨语言协同网络与标准 A2A 服务网格架构规划总览](../CN/docs/xworkmate/a2a-agent-mesh/README.md)
- **SRE 闭环插件系列（5 篇）**：[XWorkmate 可组合 SRE / OPS / Alert / CodeAgent 闭环插件规划总览](../CN/docs/xworkmate/sre-agent-loop/README.md)

### 2. XConnect（跨平台 AI 加速与诊断客户端）

- **总览与入门**：[XConnect 产品文档总览](../CN/docs/xconnect/overview.md) · [首次订阅与开通](../CN/docs/xconnect/first-subscription.md) · [海外 AI 服务注册与订阅实践攻略](../CN/docs/get-started/overseas-ai-service-access-guide.md)
- **跨平台安装与 DNS 排障指南（11 篇）**：[XConnect 客户端安装、使用与网络排障指南](../CN/docs/xconnect/guides/README.md)（覆盖 Android / iOS / macOS / Windows / Linux / LoongArch）
- **架构选型与运维手册**：[XConnect 项目文档归并索引](../CN/docs/xconnect/docs/README.md) · [与 EasyTier / Tailscale / NetBird 选型分析](../CN/docs/xconnect/technology-selection-easytier-tailscale-netbird.md) · [Vault 迁移与回滚手册](../CN/docs/xconnect/vault-migration-runbook.md)

### 3. XConnect Zero（可自托管零信任覆盖网络）

- **总览与规划**：[XConnect Zero 产品文档总览](../CN/docs/xconnect-zero/overview.md) · [控制面与数据面架构总规划](../CN/docs/xconnect-zero/README.md)
- **核心专题白皮书**：
  - [FluxGate 扩展设计白皮书：443 端口 SNI 分流与蜂群模式下的 REALITY 调度](../CN/docs/xconnect-zero/12-fluxgate-443-sni-split-swarm-reality-design-whitepaper.md)
  - [XConnect 发布证书与 Vault 管理白皮书](../CN/docs/xconnect-zero/13-xconnect-release-signing-vault-whitepaper.md)
  - [XConnect iOS 应用内购买与跨渠道订阅权益白皮书](../CN/docs/xconnect-zero/14-xconnect-ios-iap-whitepaper.md)

### 4. 跨产品技术参考、性能压测与底层微服务镜像

- **参考资料与性能归档**：[参考资料总索引与 PDF 合订编排](../CN/docs/reference/index.md) · [性能优化与压测归档（含 k6 压测报告）](../CN/docs/performance-optimization/README.md) · [基础认知总览](../CN/docs/core-concepts/overview.md) · [服务集成总览](../CN/docs/integrations/overview.md)
- **底层平台微服务参考（上游每日只读镜像）**：`docs/01-console/` · `docs/02-accounts/` · `docs/03-rag-server/` · `docs/04-postgresql/`

---

## 第五馆：工程专栏与专题博客（Series & Columns）

> 全量公开博客目录见 [content/llms.txt](../CN/content/llms.txt)，按系列与技术领域编排如下：

### 系列专栏书架

| 系列名称 | 篇幅 | 主题与入口 |
| --- | --- | --- |
| **《与 AI 协作参考指南》专栏** | 5 篇（中英双语）+ 完整版 | Chat / Worker / Engineer / Architect / Researcher / Specialist 角色与混合 Model Routing：[专栏导读](../CN/docs/ai-collaboration-guide/overview.md) · [完整版](../CN/docs/ai-collaboration-guide/full-guide.md) |
| **Shipyard 2026 架构演进笔记** | 4 篇 + 导读 | 16 个核心 API 契约、2C4G 混合部署、Next.js 16 容器排障与云中立解耦：[系列导读](../CN/content/00-global/essays/shipyard-2026-notes/README.md) |
| **V1→V6 部署架构演进复盘** | 7 篇 + 总览 | 从手工作坊到跨机容灾、2C4G K3s、92 万级账本迁移与 72 小时排障复盘：[演进总览](../CN/content/00-global/essays/v1-v6-architecture-evolution/overview.md) |
| **AI 聚合网关工程实践** | 5 篇（中英双语）+ OpenCode 接入 | Kong vs APISIX、Caddy/APISIX 双层路由、Vault 凭据注入与 GitOps 交付：[系列导读](../CN/content/00-global/essays/ai-aggregator-gateway/README.md) |
| **独立开发观察者计划：AI × 可观测 SaaS 首季** | 12 篇 + 总览 | RUM、跨云 Tracing、可行动告警、Agent 工具调用与 Token ROI 观测实证：[首季总览](../CN/content/03-observability/guance-data-ai/series-v4/overview.md) |
| **多云 IaC 与 Global Mesh 实践** | 5 篇（中英双语）+ 导读 | FinOps 拓扑对冲、S3 统一 IaC 状态、Zero-Secret 凭据网与跨仓编排：[系列导读](../CN/content/02-iac-devops/multi-cloud-iac-mesh/README.md) |
| **XConnect 零信任覆盖网络自建系列** | 5 篇 + 导读 | 物理网络约束、分层拓扑、典型场景压测与控制面抗干扰落地：[系列导读](../CN/content/04-infra-platform/xconnect-zero-trust-network/README.md) |
| **《AI 时代开发基础》系列** | 10 篇 + 结语 | 现代 Web、JS 运行时、React/Next.js、CSR/SSR/RSC、水合与依赖管理：[系列目录](../CN/content/00-global/essays/ai-era-development-basics/README.md) |
| **云基础设施 DevSecOps 基线（PROD V2–V6）** | 10 篇 + 索引 | 多云编排、OIDC Bootstrap、UAT 同步状态机与生产升级零丢失复盘：[基线索引](../CN/content/02-iac-devops/cloud-infrastructure-devsecops-baseline/README.md) |

### 技术领域分类（`content/`）

- `content/00-global/`：全局技术随笔、产品专题与方法论系列
- `content/01-id-security/`：零信任身份、GitHub Actions OIDC、SSO 选型与 Vault 动态凭据治理
- `content/02-iac-devops/`：Terraform / Ansible / Argo CD、多云 IaC Mesh 与 DevSecOps 基线
- `content/03-observability/`：VictoriaMetrics / VictoriaLogs / Vector / OTel 架构与 AI Agent 可观测性
- `content/04-infra-platform/`：云中立参考架构、APISIX 网关、Global Mesh 与 Serverless 边缘调度
- `content/05-data-ai/`：PostgreSQL AI 数据底座、QMD 三级记忆与多 Agent MCP/A2A 协同
- `content/06-workshops/`：AWS OIDC Bootstrap、2C4G K3s 自建底座、Vault + GitOps SRE 与[《独立开发观察者计划：AI-SaaS 可观测（首季）》13 篇双语实战工作坊](../CN/content/06-workshops/ai-saas-observability-s1/README.md)（[English](../EN/content/06-workshops/ai-saas-observability-s1/README.md)）

---

## 馆藏目录边界（顶层 `CN/` / `EN/` 与共享根资产）

| 层级 | 目录 | 发布去向 | 索引策略 |
| --- | --- | --- | --- |
| **公开可索引知识（中文）** | `CN/docs/`、`CN/content/`、`CN/ebooks/` | `https://xworktech.com/docs/`、`/blogs/`、`/ebooks/` | 默认公开，进入 sitemap 与 `llms.txt` |
| **公开可索引知识（英文）** | `EN/docs/`、`EN/content/`、`EN/ebooks/` | `https://xworktech.com/docs/en/`、`/blogs/en/`、`/ebooks/en/` | 默认公开，进入 sitemap 与 `llms.txt` |
| **共享电子书封面** | `ebooks/covers/` | 由 `{CN,EN}/ebooks/catalog.json` 共享引用 | 34 张 `.webp` 位于仓库根目录，不重复复制 |
| **官网 CMS 源数据** | `content/website/` | `portal`（`sync-content.sh`） | **根路径冻结**，不进入 `/blogs` |
| **内部工程与归档** | `internal/` | **不发布** | 由 [IGNORE.md](../IGNORE.md) 统一排除，不进 sitemap |
| **设计草稿与工具脚本** | `design/` · `scripts/` | **不发布** | 由 [IGNORE.md](../IGNORE.md) 统一排除 |

---

## 内容契约、统一过滤与下游同步

### 治理原则

1. **统一元数据规范**：所有公开文档遵循 [CN/docs/CONTENT_SCHEMA.md](../CN/docs/CONTENT_SCHEMA.md) 与 [AGENTS.md](../AGENTS.md)，包含 `title`、`description`、`entity`、`doc_type`、`lang`、`status`，单篇唯一 `# H1` 且标题保持专业、简洁、严谨的工程风格。
2. **统一过滤清单**：所有排除规则（`exclude`）与不索引规则（`noindex`）集中维护在根目录 [IGNORE.md](../IGNORE.md)，`content-service` 在同步期自动执行。
3. **底层平台微服务镜像**：`{CN,EN}/docs/01-console`、`{CN,EN}/docs/02-accounts`、`{CN,EN}/docs/03-rag-server`、`{CN,EN}/docs/04-postgresql` 每日由 `scripts/sync-service-docs.sh` 从上游服务仓库自动拉取并按语言拆分覆盖，不在本仓库手工修改。

### 下游同步关系

| 源路径 | 下游消费者 | 公开地址 | 备注 |
| --- | --- | --- | --- |
| `{CN,EN}/docs/**` | `content-service`（`cmd/content-sync`） | `https://xworktech.com/docs/`、`/docs/en/` | 按 `IGNORE.md` 过滤；受 `{CN,EN}/docs/navigation.yaml` 导航控制 |
| `{CN,EN}/content/**` | `content-service`（`cmd/content-sync`） | `https://xworktech.com/blogs/`、`/blogs/en/` | 非 Markdown 媒体集中存放在 `CN/content/` |
| `{CN,EN}/ebooks/**` + `ebooks/covers/**` | `content-service`（`cmd/content-sync`） | `https://xworktech.com/ebooks/`、`/ebooks/en/` | `catalog.json` 分语言维护，`covers/` 根路径共享 |
| `content/website/**` | `portal`（`sync-content.sh`） | `https://xworktech.com/`、`https://xconnect.svc.plus/` | 目录结构与 `content-manifest.yaml` 冻结 |
| `internal/**` | 无（不发布） | — | 存放规划、交接、提示词、草稿、社交短帖与研究归档 |

### 冻结路径与 301 重定向

- **永久冻结路径**：`https://xworktech.com/docs/get-started/overseas-ai-service-access-guide/`（源文件 [CN/docs/get-started/overseas-ai-service-access-guide.md](../CN/docs/get-started/overseas-ai-service-access-guide.md)），保持 HTTP 200 不变。
- **301 重定向覆盖**：历史目录重组涉及的旧 `/docs/*` URL 统一在 `content-service/workers/content-edge/src/redirects.ts` 与 `redirects-map.json` 返回 301 跳转并保留 query string。

---

## License

- 主协议：[Apache License 2.0](../LICENSE)
- 附加条款：[NO CLAUDE License (`MITNC-1.0`)](../LICENSE-MITNC-1.0)
