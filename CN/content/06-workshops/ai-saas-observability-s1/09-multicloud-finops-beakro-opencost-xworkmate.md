---
title: "AI-SaaS 可观测首季 09：Beakro 云端观测、OpenCost 与 XWorkmate 的多云 FinOps 协同实践"
description: "拆解 Beakro（云端 7×24 只读面）、OpenCost（存算分离 Home-Lab 成本引擎与 MCP 接口）与 XWorkmate / DSH（本地代码与审批台）的 7 维工程分工，通过多云台账与 4 个真实 FinOps Case（S3 90.4% Tier1 误删拦截、孤立卷扫描、GCP 混跑纠偏、CUR 2.0 双口径精确对账）展示体系化落地。"
date: 2026-12-24
author: 潘海涛
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-09-multicloud-finops.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
categories:
  - 工作坊
tags:
  - Workshop
  - AI-SaaS 可观测首季
  - FinOps
  - OpenCost
  - Beakro
  - XWorkmate
---

## 引言：让每一类工具站在最合适的位置

将 AI Agent 引入研发与运维时，常见误区是试图寻找一个“全能型”平台包揽可观测、告警、成本核算、密钥、代码修改与发布。真实工程落地会很快给出分工边界：

- **云端观测平台（Beakro / 观测云）**：擅长 7×24 在线、秒级感知指标/日志/事件，但不应直接持有本地代码仓、Vault 根凭据与生产写权限；
- **专业成本引擎（OpenCost）**：擅长把资源指标和云账单翻译为标准成本语义与 MCP 工具，但无需常驻占用生产集群内存；
- **本地桌面操作台（XWorkmate / DSH）**：贴近开发者、持有 Git worktree 与内网凭据，适合改代码、跑单测与人工审批，但不必替代云端做全天候巡检。

这套架构同样适用于 SRE 排障、SLO 巡检与多仓发布；本期以 **FinOps 专题**为切入点，展示「工具 × 流程 × 人员 × 成本 × 协同 → 最终洞察」的完整闭环。

## 一、7 维协同切分：Beakro（云端只读面） × XWorkmate / DSH（本机执行台）

![Beakro 与 XWorkmate 七维协同矩阵](/content/06-workshops/ai-saas-observability-s1/assets/w09-02-7-dimensions-matrix.png)

| 配置维度 | Beakro（云端 7×24 只读面） | XWorkmate / DSH（本机 / 内网执行与操作台） |
| :--- | :--- | :--- |
| **1. 知识库** | 业务口径、观测云 DQL 规范、告警排障 SOP（含 FinOps 口径） | 本地代码仓约束、`AGENTS.md`、跨会话工程记忆 |
| **2. 自动化** | **7×24 定时巡检**（SLO 巡检、异常监控、成本日报；本机关机照常运行） | 需要本机 / 内网环境触发的定时回归、打包、本地同步任务 |
| **3. 任务接入** | **观测云原生告警 / 监控事件入口**（秒级触发） | 承接 Slack 频道升级下来的工程任务 / GitHub PR 事件 |
| **4. 技能** | 云端只读分析技能（指标 / 日志 / Trace / 账单归因） | 本地工程交付技能（IaC、GitOps、打包发布、账单脚本等） |
| **5. MCP 服务** | 云端可达的只读 MCP（如可控发布的 `opencost.internal/mcp`） | 需要内网 / 本机凭据的 MCP（本地 Vault、Git、K3s、Athena） |
| **6. 消息渠道** | 作为云端观测哨兵连 Slack 协同频道（7×24 告警推送与只读问答） | 作为本地执行代理经 `dsh-im-union`（Socket Mode）承接改代码 / PR / 审批 |
| **7. Agent 协作** | 云端「告警排查 ↔ 数据分析」只读协同 | 多仓工程闭环（worktree 改代码 → 单测校验 → 人工审批闸门） |

![FinOps Slack 跨端协同工作流](/content/06-workshops/ai-saas-observability-s1/assets/w09-03-finops-slack-workflow.png)

![Beakro Bot 协同问答演示](/content/06-workshops/ai-saas-observability-s1/assets/w09-09-beakro-bot-demo.png)

## 二、OpenCost 的关键位置：存算分离 + 按需 Home-Lab + MCP

1. **生产瘦身与存算分离**：生产集群 `prod-k3s-v6` 仅保留轻量采集与归档链路（`obs-ingest.internal` / `obs-archive.internal` 7×24 在线）；OpenCost API、UI 与 MCP Server 运行在 Mac Home-Lab（OrbStack `dev-k3s-v6`），开机后 `archive-sync` 自动断点回放归档指标并按 `k8s_cluster_name` 隔离。
2. **K8s 估算 + AWS CUR 2.0 双口径对齐**：对未配置自定义单价的节点（如 UCloud `ulhost`）显式标注为估算值；对接 AWS CUR 2.0（Athena `opencost.cur2`）采用最小权限只读用户 `opencost-cloudcost-readonly` 与 Vault/ESO 交付 `cloud-integration.json`。
3. **标准化 OpenCost MCP**：UI/API 与 MCP 入口在 Traefik 与 Vault 层采用独立 BasicAuth 凭据，Slack `#finops` 智能体直接调用统一 MCP 获取一致事实。

## 三、多云资源盘点与成本百分比拆解（台账 v1 快照）

![多云 FinOps 盘点与成本结构统计](/content/06-workshops/ai-saas-observability-s1/assets/w09-04-multicloud-finops-stats.png)

台账明确区分「0 资源 / 权限不足 / API 未启用 / 手工来源 / 未认证」五类语义，拒绝虚构任何金额：

### 3.1 多云账号与资产分布

| 云平台 / 渠道 | 覆盖范围 | 活跃 / 闲置 / 孤立资源 | 账单与治理状态 |
| :--- | :--- | :--- | :--- |
| **AWS** | 1 账号，18 个已启用 Region | 2 Lightsail 运行；1 EC2 `stopped`（挂 8 GiB 卷）；**1 孤立 EBS（8 GiB `gp3`）**；0 EIP | CUR 2.0 `opencost.cur2` 已就绪并与 OpenCost 打通 |
| **GCP（含 AI Studio）** | 4/6 账号已认证，1 组织、7 项目、4 结算账号 | 4 台 GCE 运行 + 4 块 10 GiB `pd-balanced` 磁盘；0 静态 IP | 发现 **2 台边缘 VM 混跑在 AI Studio 默认项目**；另 2 账号待登录 |
| **Akamai / Linode** | 1 账号 | 实例 / 卷 / LB / 域名均为 **0 活跃资源** | 10 月、11 月发票 $0.00，但 **12 月出账 $4.26**（待排查对象存储） |
| **UCloud (`ulhost`)** | 1 节点（`prod-k3s-v6`，2 vCPU / 3.83 GiB RAM） | 1 K3s 生产节点运行中 | 无自动化 API，归属手工发票台账 + OpenCost 估算标注 |
| **Cloudflare / 阿里云 / SaaS** | 待交互认证 / 手工发票对账 | 待补录 | 已列入权限缺口清单，不虚构金额 |

### 3.2 AWS 成本百分比结构（7 天 $8.5788 · 月至今 $11.6853）

- **最近 7 天 OpenCost `/model/cloudCost`（合计 $8.5788）**：
  - `AmazonS3`：**$8.0500（93.8%）**
  - `AmazonEC2`：**$0.4542（5.3%）**
  - `AmazonLightsail`：**$0.0743（0.9%）**
  - `PaymentCryptography`：**$0.0004（< 0.1%）**
- **2026-12 月至今下钻（Athena `opencost.cur2` 合计 $11.6853）**：
  - `AmazonS3` 占 **70.5%（$8.2344）**；单桶 `sit-victoria-archive` 占 $7.8655，其中 **`Requests-Tier1`（PUT/LIST 请求费）占该桶 90.4%（$7.1127）**，`Requests-Tier2` 占 **8.6%（$0.6797）**，实际存储容量费仅占 **0.9%（$0.0731）**。
  - `AmazonEC2` 占 **28.1%（$3.2871）**（含 `Usage` $0.9063 + 月度 `RIFee` $2.3808）。
  - `AmazonLightsail` 占 **1.4%（$0.1634）**。

## 四、4 个真实 Case 验证：跨端协同如何产生真实洞察

### Case 1：7 天 S3 账单异动排查——拦住“整桶 24h TTL”误删风险

![Case 1：S3 Tier1 请求占比与风险拦截验证](/content/06-workshops/ai-saas-observability-s1/assets/w09-05-case1-s3-tier1.png)

OpenCost 发现 7 天 S3 占比高达 **93.8%（$8.0500）**，Athena 确认 90.4% 来自高频 Tier1 请求而非存储。直觉上容易直接配置 `Days=1` 自动过期，但本地只读盘点与 `#finops` 核查发现该桶**混用着活跃 JuiceFS 对象块**且 `logs`/`traces` 消费端尚未建立——**云端发现 + 本地核查 + 人工闸门**直接拦下了一次数据损坏事故。

### Case 2：僵尸与孤立资产扫描——看见持续扣费盲区

![Case 2：孤立 EBS 卷与 Linode 账单排查](/content/06-workshops/ai-saas-observability-s1/assets/w09-06-case2-orphaned-ebs.png)

只读台账精准揪出三类隐藏成本：AWS 1 块未挂载 8 GiB `gp3` 孤立卷、1 台已 `stopped` 仍挂 8 GiB 卷的 `t4g.micro`，以及 Linode 活跃资源为 0 却在 12 月出账 **$4.26** 的历史/对象存储疑点；同时确认 AWS EIP 与 GCP 静态 IP 均为 `0 资源`。

### Case 3：GCP 项目边界治理——纠偏 AI Studio 与基础设施混用

![Case 3：GCP AI Studio 默认项目混跑边缘 VM 核验](/content/06-workshops/ai-saas-observability-s1/assets/w09-07-case3-gcp-vm.png)

盘点发现 `gen-lang-client-0648439732` 挂着 AI Studio 默认项目名，却启用了 Compute Engine 并运行着 **2 台核心边缘代理 GCE 及 2 块磁盘**。若仅按项目前缀分摊，会把基础设施成本错算进 AI API 预算。

### Case 4：双口径账单严格对账——区分 Usage 实付、RIFee 与估算

![Case 4：OpenCost 与 Athena CUR 2.0 月度双口径对账](/content/06-workshops/ai-saas-observability-s1/assets/w09-08-case4-opencost-vs-athena.png)

将 OpenCost `/model/cloudCost` 与 Athena `opencost.cur2` 逐项比对：`AmazonS3`（$8.2344）、`AmazonEC2 Usage`（$0.9063）、`AmazonLightsail`（$0.1634）**精确到小数点后四位完全一致**；差异的 $2.3808 精确等于 `AmazonEC2 RIFee`（月度预留实例固定费），UCloud 节点显式标注 `estimated`，彻底杜绝混账。

## 五、小结：FinOps 是「工具 × 流程 × 人员 × 成本 × 协同 → 洞察」的工程体系

- **工具**：Beakro（7×24 云端观测）、OpenCost + Athena（标准化成本引擎）、XWorkmate / DSH（本地工程台与 `dsh-im-union` Socket Mode 桥）各站其位；
- **流程**：只读采集 → 占比下钻 → 隔离 `worktree` 改 IaC/GitOps → CI 与人工审批闸门；
- **人员**：在 `#finops` 频道明确 `@mention` 分工与 Vault 权限隔离；
- **洞察**：既省下不该花的钱，也绝不为了省几美元误删生产与未消费数据。
