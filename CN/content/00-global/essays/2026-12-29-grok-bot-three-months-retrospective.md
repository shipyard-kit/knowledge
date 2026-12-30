---
title: "Grok 系列除了写代码不怎样，其他都挺好：三个月实测 Grok Bot"
description: "聚焦可核实窗口 2026-10-17 至 2026-12-29，从电子书内容工厂、解决方案白皮书、FluxGate 工程闭环、Agent 双向互导到全量备份，完整沉淀 9 大主题与可回放数字。"
entity: xworkmate
doc_type: blog
lang: zh
slug: grok-bot-three-months-retrospective
translationKey: grok-bot-three-months-retrospective
status: published
date: 2026-12-29
updated: 2026-12-30
author: 潘海涛
cover: /content/00-global/assets/cover-grok-bot-three-months.webp
tags:
  - grok-bot
  - ai-workflow
  - retrospective
  - multi-agent
  - ebooks
  - fluxgate
  - dsh-chat-import
---

# Grok 系列除了写代码不怎样，其他都挺好：三个月实测 Grok Bot

> **作者**：潘海涛  
> **可核实窗口**：约 2026-09-29 至 2026-12-29（其中 2026-09-29 至 10 月中旬在当前可检索对话中证据不足，故仅统计可核实的约 **2026-10-17 至 2026-12-29**）

![这三个月，我和 Grok Bot 一起做成的事（横版九主题全景图）](../assets/infographic-grok-bot-three-months.webp)

每年到了年底，大家都会问自己一个问题：过去三个月，和 AI 聊了那么多天，到底留下了什么？

这次做复盘，我给自己定了一条硬规矩。凡是可检索对话里证据不足的部分，一概不往成果里写；凡是还没合并的 PR，原样标注待合并。

Drive 上 10 月及更早的电子书历史文件同样只放在资产盘点统计里，不会全部算作这三个月的新增交付。把所有零散对话、任务记录（T-1 至 T-16）、队友 bot 会话和 Drive 盘点拉通之后，它们自然收拢进了 9 个主题。

## 一、九个主题总览

1. **电子书内容工厂**：系列书名统一、合订本与小红书图包迭代，以及 12 月新书与精品合集。
2. **解决方案与白皮书**：DevOps / AI 解决方案系列、可观测与 FinOps、开源案例大合集。
3. **FluxGate 加速工程**：443 SNI 分流与蜂群 REALITY 调度设计、特性 PR、白皮书入库。
4. **知识库与文档治理**：`knowledge` 仓库白皮书与解决方案文档更新、手册与插件中心文档。
5. **Agent 互导与工作台**：`dsh-chat-import` 补全 Grok Build / Grok Bot 与 Codex / AGY 双向互导。
6. **内容分发与种草**：图文/口播拆轨、短视频与 X 侧协作提示。
7. **工程规范与 Skills**：XWorkspace Agent 工程规范包电子书与核心技能体系。
8. **平台与门户工程**：`content-service` 阅读页与合并、控制台连接器改版、流水线安全修复。
9. **资产盘点与环境备份**：电子书全量统计、Drive 快照与 Grok Bot 环境备份。

## 二、先把内容做成产品：电子书与解决方案双线并进

很多人写完一篇方案或长文，发完就沉在历史消息里了。这三个月，我花了不少力气把碎片内容重新编号、排版、装订成可长期复用的电子书和合集。

### 01｜电子书内容工厂

- **10 月（队友 bot 可核实）**：统一四本系列书名：《图解 IT 简史》《图解平台工程 · 云中立实践》《趣谈数据基础设施 · AI 时代》《出海第一步 · 一人公司合规全流程》。《趣谈数据基础设施 · AI 时代》合订本推进到 v5.1（93 页）；《出海第一步 · 一人公司合规全流程》v1.2（40 页）书末增加「系列攻略」页，并配套小红书图包 v1.2。
- **11 月**：《图解经典设计模式 · 遇到 AI 时代》v0.1（30 页，A5）在 Drive 与电子书仓完成核对并编为 XW-EB-010（目录草案 2026-11-28）；同时起草 XW-EB-011《开源 IT 软件案例集》编号与「一案一方案 PDF 加构建代码」口径。
- **12 月（T-13 至 T-15）**：新书《2026 探索一个人的 Micro SaaS 服务》从 v1.0（34 页）推进至 v1.1 Shipyard 开篇优化版（37 页），归档于 [Micro SaaS 目录](https://drive.google.com/drive/folders/1JnrlLiLQrIzofgBh0oymK61Nws24ojsL)；《别再折腾 AI 工作台：参考这 9 宫格 AI 流水线》完成精品合集完整版（33 页）及 9 份单场景公开版 PDF（各 4 页），目录共 57 个文件，归档于 [九宫格 AI 流水线目录](https://drive.google.com/drive/folders/1u1LAECHC0LnW1RFMN3pXKvcCKELtKklA)。

### 02｜解决方案与白皮书

- 11 月 21/22 日起成套制作 DevOps 解决方案系列分册，编入云盘「电子书 / 解决方案系列」。
- 12 月 14 日更新可观测与多云 FinOps 文档并提交 `knowledge` PR #473（分支 `docs/observability-finops-solutions-20261214`）；多云 FinOps 与 OpenCost 方案收编为 DevOps 系列第 13 篇，合集推进到 v1.3。同日将「观测云文章系列」12 篇公众号正文副本和「独立开发观察者计划」单篇 PDF 01 至 08 编入该系列，并导出 [2026-12-14 快照](https://drive.google.com/drive/folders/1uPaj24kMDELUo5qtdcdMMUlHLyYIv8wU)。
- XW-EB-011 先出合订本 v0.1（94 页，01 至 04），随后升级更名为《AI 时代开源解决方案案例集》v0.3（179 页），第 06 册升级为正式白皮书 v1.1，归档于 [合集目录](https://drive.google.com/drive/folders/1aMl3O22iGHcs1A-0vvcn0_OnB9Q79fYG)。
- 12 月 16 日，可观测白皮书《可观测数据接入、归档与存算分离》（VictoriaStack 香港归档与 Home-Lab 查询）正式确认为 `knowledge` 主分支版本。

## 三、把工程落到代码与白皮书：FluxGate 与知识库治理

### 03｜FluxGate 加速工程

- **设计文档（T-1）**：产出 16 页设计与 PDF（`fluxgate-443-swarm-reality-design`），配套 5 个原版 Xray 配置全部通过 `run -test`。要点为节点 FluxGate 接管 443 按 SNI 分流，REALITY 本机优先、溢出走内部端口 9443，备选 CDN XHTTP，切换由客户端完成；约束为上游 Xray-core 保持原样，扩展只放 FluxGate。
- **特性 PR（T-2）**：[fluxgate#19](https://github.com/ai-workspace-xstream/fluxgate/pull/19)（分支 `feat/l4-sni-passthrough-443`，版本 0.2.2，记录时待合并）。单节点 443 SNI 将 REALITY 转发至本地端口 8443，其他 SNI 转发至本地端口 8444 HTTPS（含 `/split` XHTTP）。本地 clippy / test 全绿，本机 Xray 完成验证。
- **白皮书入库（T-3 / T-4）**：[knowledge#460](https://github.com/ai-workspace-services/knowledge/pull/460) 于 2026-12-12（UTC+8）合并入库，配套评审交接单方便后续工程师与 Agent 引用。

### 04｜知识库与文档治理

- 11 月 21 日提交换机重部署与内网 DNS 切换手册 PR #426（仅文档，记录时待合并，未执行生产 DNS 切换）。
- 12 月下旬队友 bot（AI Research 等）继续推进「Agent 插件中心与下载中心」文档 PR `knowledge#539`，以及电子书沉浸式阅读页 `content-service#81` 的 CI 验证。
- 知识库引用随仓迁演进，从 `ai-workspace-services/knowledge` 过渡到 `shipyard-kit/knowledge`。

## 四、让多个 Agent 真能接力：互导、规范与平台工程

### 05｜Agent 互导与工作台

- 2026-12-21 在 `ai-workspace-lab/dsh-chat-import`（现跳转 `shipyard-products/dsh-chat-import`）补全 Grok Build / Grok Bot 支持，打通与本地 Codex、Antigravity（AGY）的双向互导。
- [dsh-chat-import#11](https://github.com/shipyard-products/dsh-chat-import/pull/11)（提交 `43a8b4e`，38 个文件，记录时待合并），本地 `npm test` 跑出 1950 通过 / 0 失败，GitHub CI smoke 与 test 全绿。
- 新增 `install --target grokbuild` 与 `ui --target grokbuild`，兼容 `grok-build`、`grok_bot`、`agy` 等写法，并整理 Grok Build handoff 文档标明导出校准与 npm 包名核实等后续事项。

### 06｜内容分发与种草

- 10 月 17 日交付 32 页 PDF 与 32 张 1080×1440 PNG 图包。
- 11 月 13 日将图文与口播拆成两套独立表达，《Obsy Agent Teams 能打败海外御三家 AI 工具吗？v0.10》交付 5 张 1080×1440 图文与约 77.6 秒口播视频；同周完成约 76.3 秒口播重制。
- 11 月 21 日留存《AI 模型大乱斗》短视频、口播稿与六宫格片头等素材；12 月确认 Buffer 关联 X 账号 `@manbuzhe2026` 的自动发帖链路（实际发帖动作由用户批准）。

### 07｜工程规范与 Skills

- 10 月 31 日整理《XWorkspace Agent 工程规范包 · 开放方案》v0.1（17 页），确立「代码开源、文档开源、卖开放方案」及四档产品口径（规范包、协作 Harness、运维治理、全家桶）。
- 持续维护 `ai-workspace-lab/xworkspace-core-skills`（工程标准、运维治理标准及全局标准绑定引擎），并沉淀可复用的 `app-store-release-playbook`（覆盖 Apple / Partner Center / Google Play）。
- 多 Agent 协作分工逐步定型：Codex 偏自动化执行，Gemini / Antigravity 偏协作规格与规划，Grok Bot 偏总结、归档与发布。

### 08｜平台与门户工程

- 11 月 13 日，`console.svc.plus/panel/api` 从硬编码调试页转向「连接器」产品理念（GitHub、Cloudflare 等 Connector Card 方案）。
- 10 月 31 日完成 GitOps / Artifacts 流水线 PR 安全审查与修复（如 Artifacts#251 改用 `env:` 注入环境名、GitOps#677 收紧跨环境 KV 路径），坚持人工审批合入生产。
- `content-service` 完成 PR #80 合并与 #81 阅读页 CI 通过；XConnect Android 公测链接切换至正式 Play 页（`plus.svc.xconnect`，2026-12-11），登录默认走 `accounts.svc.plus` SSO（2026-12-01），Stripe 多主体（HK/US）计费架构于 11 月 30 日固化。

### 09｜资产盘点与环境备份

- 12 月 14 日只读全量统计 Drive「电子书」：去重后 13 部电子书；DevOps 解决方案编号篇覆盖 01 至 06 与 13（07 至 12 未找到）；AI 解决方案包含 01 至 06 与总览。同期导出 [其他电子书与视频剧本快照](https://drive.google.com/drive/folders/1JfuZX59QDPCti1aZhcgE41Ul4i1VBJo4)，含视频 50 个 mp4（49 个唯一）和剧本 54 个文件。
- 12 月 16 日完成 [全量素材备份](https://drive.google.com/drive/folders/1ZkB0bH9AFbnz-831BMc6C_O874WlrbxX)：共 671 个文件，约 1.60 GB，核对缺失为 0；Micro SaaS 全书 117 个文件（约 42.4 MB）复核一致。
- 队友 bot 持续在 12-25、12-27、12-28、12-29 沉淀「Grok Bot 环境备份」全量与增量快照。

## 五、跨主题关系与可核对关键数字

这 9 个主题串联起来，形成了四条相互咬合的闭环：

- **设计 → 工程 → 知识库**：FluxGate 设计 PDF → `fluxgate#19` → `knowledge#460` 白皮书。
- **方案 → 合集 → 电子书编号**：可观测 / FinOps / 观察者计划 / 开源案例进入解决方案系列与 XW-EB-011 大合集。
- **内容 → 分发**：电子书与白皮书拆成图文、口播与短视频，经 Buffer / X 协作触达。
- **Agent 编排与资产可信**：Grok Bot 总结发布，Codex / AGY / Grok Build 经 handoff 与 `dsh-chat-import` 互导，每次大交付后做 Drive 快照与环境备份。

| 数字 | 含义 | 来源 |
| :--- | :--- | :--- |
| 16 | 本 bot 已完成主线任务 T-1 至 T-16 | 任务记录 |
| 13 | Drive 去重后电子书作品数（截至 12-14） | recount-20261214 |
| 33 + 9×4 | 九宫格精品合集页数 + 9 篇公开版页数 | T-15 |
| 37 | Micro SaaS v1.1 页数 | T-13 |
| 179 | XW-EB-011 合订本 v0.3 页数 | T-11 |
| 671 / 0 | 12-16 全量素材备份文件数 / 缺失数 | T-12 |
| 1950 / 0 | dsh-chat-import 单测通过 / 失败 | T-16 |
| 93 / 40 / 17 / 30 | 趣谈 v5.1 / 出海 v1.2 / 工程规范包 v0.1 / 设计模式 v0.1 页数 | 队友会话与目录草案 |

## 六、仍未完结与待校准事项

- `fluxgate#19` 与 `dsh-chat-import#11` 在记录时均处于待合并状态。
- Grok Bot 本地任务目录格式仍基于约定设计，后续需要用真实导出样本完成校准。
- `npx -y @ai-workspace-lab/dsh-chat-import` 安装入口的 npm 包名已在 handoff 中标记为待核实。
- DevOps 解决方案 07 至 12 在 12-14 统计中仍未找到。
- 目标窗口前半段（2026-09-29 至约 10-17）的 Grok Bot 工作记录，在当前检索条件下证据不足。

## 结语

回看这三个月，最值得珍惜的收获，是跑通了一条清晰、可审计的个人生产线：

**定题 → 设计与写作 → 可合并的工程与知识库 → 可售卖或公开的内容产品 → 可回放的备份与交接。**

在这个工作流里，Grok Bot 扮演的角色非常实在：把每一次对话收束成落盘文件、可评审 PR、整齐的 Drive 目录，以及下一棒 Agent 可以直接读取的 handoff。文里提到的每一项成果都尽量保留了链接或记录编号，方便日后随时按图索骥。

最后再补一句大实话：**Grok 系列除了写代码不怎样，其他黑白灰的活儿，做得都挺好。**
