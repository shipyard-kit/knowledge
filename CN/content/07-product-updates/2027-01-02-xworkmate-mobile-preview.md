---
title: "XWorkmate Mobile 预告版：延续 XConnect 极简设计，打通统一 IAM、扫码 MFA 与随身审批工作台"
description: "XWorkmate 移动端（iOS / Android）产品预告：基于 dsh-xworkmate-account 与受管 Bridge 统一同步总线，实现免插件跨端会话共享、统一 IAM/MFA 扫码登录、三端生态打通与去卡通极简移动轻编辑体验。"
entity: xworkmate
doc_type: blog
lang: zh
slug: xworkmate-mobile-preview
translationKey: xworkmate-mobile-preview
status: published
date: 2027-01-02
updated: 2027-01-02
author: 潘海涛
cover: /content/07-product-updates/assets/cover-xworkmate-mobile-preview.webp
categories:
  - 产品动态
tags:
  - xworkmate
  - xconnect
  - ai-agents
  - security
  - deepseek-harness
---

# XWorkmate Mobile 预告版：延续 XConnect 极简设计，打通统一 IAM、扫码 MFA 与随身审批工作台

![XWorkmate Mobile 预告版封面](/content/07-product-updates/assets/cover-xworkmate-mobile-preview.webp)

过去几个月，我们先把 **XWorkmate** 的桌面端（macOS / Windows / Linux）与多租户 Cloud-Web 端跑通了日常工程闭环：隔离工作空间、12 套 AgentTeams 场景模板、17 个 `awesome-dsh-plugin` 生态插件、Cloud Handoff 双端接力与零落盘 Vault KV 凭据治理。

今天带来移动端 **[`shipyard-products/Xworkmate-mobile`](https://github.com/shipyard-products/Xworkmate-mobile)**（iOS TestFlight **`1.2.6 (11)`** 已上传处理中，Android 与 Wave 1–4 演进并行推进）的**产品预告片版本**。

我们从第一天起就定下了克制的产品边界：**不做塞进手机里的重型 IDE，也不做二次元卡通套壳聊天框**。它只做好四件事：

1. **像 Grok Bot 一样极简**：随时查看远程任务进展、追问续聊、一键完成「仅本次批准 / 拒绝」。
2. **统一 IAM / MFA 扫码中枢**：用手机一次登录，即可通过 6 位视觉匹配码安全授权 Cloud、Console 与桌面端。
3. **直连 `dsh-xworkmate-account` 总线**：告别额外宿主插件与逐台电脑粘贴 Bearer Token 的繁琐步骤。
4. **延续 XConnect 极简设计语言**：与家族网络产品视觉统一，浅色/深色双主题工程化呈现。

---

## 一、平铺展示：6 屏极简移动端设计图

下图为 **XWorkmate Mobile** 最新定稿的 6 屏核心 UI 平面总览（零卡通立绘、零装饰轨道背景）：

![XWorkmate Mobile 6 屏极简设计图总览](/content/07-product-updates/assets/xworkmate-mobile-ui-tiled-6up.webp)

### 核心界面逐屏平铺

| 01 首页 · 待办审批置顶 | 02 会话详情 · 类 Grok 极简流 | 03 工具箱 · 黄金网格 |
| :---: | :---: | :---: |
| ![首页与待办审批置顶](/content/07-product-updates/assets/screen-01-home.webp) | ![会话详情与内联审批](/content/07-product-updates/assets/screen-02-session-approval.webp) | ![工具箱黄金网格](/content/07-product-updates/assets/screen-03-toolbox.webp) |
| 节点状态胶囊 + 置顶 `Needs You` 审批 + 进行中任务 + 单行快捷输入 | 工具调用折叠为单行摘要，敏感操作内联审批，随时停止与追问 | 1 大通栏（扫码授权/入网）+ 2 小卡（审批 / Diff）+ 12 套场景同步 |

| 04 扫码授权 · MFA 匹配码 | 05 轻编辑与 Diff 审阅 | 06 我的 · 统一 IAM 三端 |
| :---: | :---: | :---: |
| ![扫码授权与 MFA 匹配码](/content/07-product-updates/assets/screen-04-qr-mfa.webp) | ![轻编辑与 Diff 审阅](/content/07-product-updates/assets/screen-05-diff-edit.webp) | ![我的与统一 IAM 三端](/content/07-product-updates/assets/screen-06-account-iam.webp) |
| 核对网页端 6 位视觉匹配码，经 Face ID 本机确认后单次授予独立会话 | 沿用 `#1B202A` 控制台深色块查看变更，表单微调策略并批注回传 | 集中管理 `xworkmate-cloud` / `console` / `xworktech.com` SSO 与凭据 |

### 左侧抽屉与全部功能网格

| 左侧抽屉（去掉「营地」与卡通头像） | 全部功能（4 组 2 列胶囊网格） |
| :---: | :---: |
| ![左侧抽屉](/content/07-product-updates/assets/screen-07-drawer.webp) | ![全部功能网格](/content/07-product-updates/assets/screen-08-all-features.webp) |
| 账号设备与 Cloud 节点状态 + 可编辑「常用」8 项高频工程入口 | 会话与协作 / 主机与云端 / 统一 IAM 与安全 / 系统设置 |

### 延续 XConnect 浅色 / 深色双主题语言

![XWorkmate Mobile 浅色与深色模式对比](/content/07-product-updates/assets/xworkmate-mobile-light-dark-compare.webp)

全部颜色、状态语义与圆角令牌均直接延续 XConnect 手机端（单一真源 `xconnect-app/lib/utils/app_theme.dart` / `xworktech.com` 统一调色板）：

- **画布与卡片**：Light `#F8F9FA` / `#FFFFFF` + `1px #E3E7EE`；Dark `#141920` / `#232A36` + `#414E62`。
- **品牌主蓝**：Light `#0058BD`（胶囊主按钮）；Dark `#3E658E` 填充 + `#A1C0E8` 高亮。
- **状态语义（零荧光色）**：正向/已连接沿用同蓝系 `#236CA7` / `#DFEFFC`；`Needs You` 待审批沿用暖琥珀 `#A3580B` / `#FDF4E7` / `#F6DEBA`；拒绝与高危操作沿用砖红 `#C23B38` / `#FDEBEA`；Diff 控制台块沿用 `#1B202A` / `#0B1017`。
- **圆角体系（`AppRadius`）**：严格收敛 3 档 —— `8px`（内嵌槽/代码摘要）、`16px`（卡片/输入框）、`999px`（胶囊主按钮/状态标签）。

---

## 二、架构跃迁：直连 `dsh-xworkmate-account`，告别额外宿主插件

在早期方案中，手机端需要依赖额外的移动宿主插件（`dsh-mobile-plugin` 的 `/api/mobile/v1/*`）并逐台电脑扫码粘贴设备 Bearer Token。这次规划定稿做了一次关键减法：

> **完全移除 `dsh-mobile-plugin` 依赖**，直接复用桌面端与 Cloud-Web 端已在运行的 **`dsh-xworkmate-account` + `dsh-cloud-handoff` + 受管 Bridge `/acp/rpc`（`xworkmate.sync.*`）+ `accounts.svc.plus` `/api/v1/sessions`**。

只要手机登录与电脑/云端相同的统一账号，**任务会话自动跨端共享**；`xconnect://join/...` 仅作为可选的私网可达性入网通道，不再阻塞主流程。

```mermaid
flowchart TB
  subgraph Eco["XWorkTech 开源解决方案生态（官方云 / 自托管同构）"]
    Portal["xworktech.com\n开源门户 · 文档 · 模板目录"]
    Cloud["xworkmate-cloud.svc.plus\nCloud-Web + dsh-xworkmate-account"]
    Console["console.svc.plus\n统一控制台 (portal BFF)"]
    IAM["accounts.svc.plus\n统一 IAM · MFA · /api/v1/sessions"]
    Bridge["xworkmate-bridge.svc.plus/acp/rpc\nxworkmate.sync.* + session.*"]
    XZ["xconnect-zero.svc.plus\n可选私网 Overlay 入网"]
  end

  subgraph Desktop["桌面端"]
    App["XWorkmate Desktop\ndsh-xworkmate-account + dsh-cloud-handoff"]
  end

  subgraph Mobile["XWorkmate Mobile (iOS / Android)"]
    UI["4-Tab 极简工作台\n首页 · 会话 · 工具箱 · 我的"]
    Auth["统一 IAM / MFA + Face ID 门禁"]
    QR["统一扫码与深链路由"]
  end

  UI --> Auth
  UI --> QR
  Auth -->|"HTTPS + Bearer session_token"| IAM
  QR -->|"6 位匹配码扫码授权"| IAM
  QR -->|"xworkmate://handoff"| UI
  QR -.->|"可选 xconnect://join"| XZ
  UI -->|"Bearer BRIDGE_AUTH_TOKEN"| Bridge
  App <--> Bridge
  Cloud <--> Bridge
  Portal --- IAM
  Console --- IAM
```

同时，面向私有化与开源自托管部署，App 通过 **`EcosystemProfile`** 支持官方预设与自托管发现清单（`.well-known/xworkmate-ecosystem.json`）：所有域名强制 `https://`、导入前须用户显式确认 7 个生态域名，本地存储严格按 `(profileId, accountId)` 双键隔离。

---

## 三、统一 IAM / MFA 与三大生态入口打通

1. **双通道认证 + 本机生物识别门禁**
   - 主通道为系统浏览器 **OAuth2 + PKCE S256**（RFC 8252 合规，独立客户端 `xworkmate-mobile` + Universal Link / App Link 精确回调，告别不稳定的本地环回监听）。
   - 辅通道支持账密 + **TOTP 6 位动态码 MFA**；iOS Face ID / Android 生物识别仅作本机在场门禁（不替代服务端 `aal2` MFA），配合 `install_anchor_uuid` 重装自动清理与五步原子登出（断流 → 服务端注销 → 安全存储擦除 → Cookie 清理 → 内存归零）。
2. **一码多用统一扫码路由**
   - **跨端扫码授权（`M06` / `M07`）**：网页/桌面出码，手机展示目标域名、设备摘要与 **6 位视觉匹配码**（RFC 8628 §5.4），Face ID 确认后仅授予目标端独立会话。
   - **零 Token 会话续接**：支持 `xworkmate://handoff?sessionId=<id>&source=desktop|cloud` 直接拉起对应共享会话。
   - **可选私网入网**：识别 `xconnect://join/...` 并严格校验 `https://` 控制器域名。
3. **三大核心入口差异化隔离打通**

| 入口 | 移动端接入方式 | 鉴权机制 | 安全边界 |
| :--- | :--- | :--- | :--- |
| **`xworkmate-cloud.svc.plus`** | 原生设备列表聚合 + 隔离 Portal WebView | API 携 `session_token`；Web 走 One-Time Portal Hand-off | WebView 严禁注入 NativeBridge |
| **`console.svc.plus`** | 账号中心 → 隔离 Portal WebView（租户/节点/审计） | One-Time Portal Hand-off（未上线前降级系统浏览器 SSO） | 登出同步清理 Cookie |
| **`xworktech.com`** | 系统内浏览器（`SFSafariViewController` / Custom Tabs） | **零鉴权、零凭据** | 严禁附带 Token 或内部 Header |

---

## 四、移动端核心轻编辑能力（P0 / P1 / P2）

| 优先级 | 模块 | 核心能力 | 最小交付边界 |
| :--- | :--- | :--- | :--- |
| **P0** | 共享会话与增量同步 | 按 `(sessionId, afterSeq)` 增量拉取并持久化游标，`truncated` 自动重建 | 断网重开无缝续看同一条会话 |
| **P0** | 增强型指令与草稿 | 多行 Markdown 编辑、按账号/会话防抖存稿、`clientRequestId` 幂等发送与 CAS 冲突合并（`-32009` / `409`） | 断线不重发、杀进程不丢稿 |
| **P0** | 审批与答疑（`Needs You`） | 聚合待审批/提问事件，支持选项 Chip、自定义回复与「仅本次批准 / 拒绝」 | 多端并发以首个有效 revision 为准 |
| **P0** | 显式附件上传 | 仅限用户主动选图/文件，发送前预览删减 | 严禁隐式扫描本地目录 |
| **P1** | Diff 审阅与行级批注 | 深色控制台视图浏览变更 hunk，点选行号批量回传批注 | 专注审阅批注，不做全量 IDE |
| **P1** | 场景模板与记忆轻编辑 | `xworktech.com` 12 套 AgentTeams 模板表单、共享记忆 tombstone 还原、Env/Vault 键名微调 | 零明文密钥回显 |
| **P2** | 进阶控制面 | 云端远程桌面 / Bridge PTY、`cloud-agent-teams` 协作、语音转写微调 | P0/P1 双端稳定后排期 |

---

## 五、Wave 0–4 路线图与当前进展

- **已就绪基线**：`shipyard-products/Xworkmate-mobile` iOS **`1.2.6 (11)`** 已完成 `Apple Distribution` 签名归档并上传 TestFlight；全套 UI 设计规范、可交互原型与 Flutter 主题代码（`xworkmate_theme_reference.dart`）已入库。
- **Wave 0（契约锁定）**：锁定 `xworkmate.sync.*` RPC、`/api/v1/sessions` 生产路由归属、OAuth 客户端与扫码事务状态机。
- **Wave 1（UI 与 IAM 底座）**：迁入 `lib/theme/xworkmate_theme.dart`、重构 4-Tab 极简壳与抽屉，落地 `EcosystemProfile`、`MobileAuthController` 与统一扫码路由。
- **Wave 2（三端与原生加固）**：打通 Cloud / Console / XWorkTech 三大门户 Hub；单次集中合入 Universal/App Link 回调、Face ID 与隐私遮罩。
- **Wave 3（直连总线与轻编辑）**：全面切换至账号同步总线并清理旧 `/api/mobile/v1/*` 耦合，交付 P0 审批/草稿与 P1 Diff 批注、模板及记忆轻编辑。
- **Wave 4（进阶能力）**：评估移动端远程桌面/PTY、云端 AgentTeams 与语音输入。

欢迎前往相关入口了解最新进度或反馈建议：

- 移动客户端仓库：[github.com/shipyard-products/Xworkmate-mobile](https://github.com/shipyard-products/Xworkmate-mobile)
- 产品主页：[xworktech.com/products/xworkmate/](https://xworktech.com/products/xworkmate/)
- Cloud-Web 工作台：[xworkmate-cloud.svc.plus](https://xworkmate-cloud.svc.plus/)
- 技术支持：[xworktech.com/support/](https://xworktech.com/support/)
