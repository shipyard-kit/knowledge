---
title: "Shipyard 2026 架构笔记（3/4）：Next.js 16 严格前端内核与 Docker 容器化排障复盘"
description: "2026 年沉淀笔记第 3 篇：portal#696/#697/#698 三连收官实录，拆光侧边栏硬编码、落地 Git/JSON HomepageManifest 与 VPS 兜底，以及两个真实踩到的 Next.js 16 边界坑。"
entity: open-platform
doc_type: blog
lang: zh
slug: shipyard-2026-notes-03-strict-frontend-kernel-and-nextjs-16
status: published
date: 2026-12-27
updated: 2026-12-27
author: 潘海涛
category: cloud-infrastructure
series: shipyard-2026-notes
weight: 3
cover: /content/00-global/assets/cover-shipyard-frontend-kernel.webp
tags:
  - shipyard
  - nextjs
  - frontend-architecture
  - rsc
  - homepage-manifest
  - plugin-system
legacy_suffix: zh
---
# Shipyard 2026 架构笔记（3/4）：Next.js 16 严格前端内核与 Docker 容器化排障复盘

> **作者**：潘海涛  
> **系列**：《2026年沉淀笔记：Shipyard 云中立白皮书与三产品体系》（第 3 篇，共 4 篇） · [系列导读](README.md)

![严格前端页面内核、HomepageManifest 与 VPS 兜底架构图](../../assets/cover-shipyard-frontend-kernel.webp)

后端边界理顺之后，年底我终于鼓起勇气回头收拾 Portal 前端仓库里攒了一整年的旧账。

打开代码的瞬间其实挺扎心的。

侧边栏组件 `PanelSidebarContent.tsx` 里塞满了各种按功能名写的特判。哪一项插在谁后面、哪一组默认折叠、哪个开关读什么环境变量、页脚按钮给谁看，全焊死在了渲染壳里。

首页更夸张，`GuidedHomeSections.tsx` 长到了 1,029 行。产品轨道、架构层、文案、FAQ 和 JSON-LD 全部堆在一个文件里，而按域名区分品牌的 `surface-manifests.ts` 竟然一直晾在旁边没接进来。

2026 年 12 月 27 日，我用 3 个小步 PR（`portal#696`、`#697`、`#698`）给这一整年的前端硬编码做了一次收尾。趁热把过程和踩到的两个 Next.js 16 坑记进笔记。

## 第一页，把侧边栏壳清空成纯渲染器

在 `portal#696` 里，我把臃肿的 `user-center` 单体拆成了 6 个内聚的领域插件：`workspace`、`productivity`、`subscription`、`accounts`、`preferences` 和 `ops`。

然后给内核定了五个声明式插槽。

- `sidebarSections`：自己声明分组标题、双语标签、排序和默认折叠状态。
- `sidebarItems`：独立于核心路由契约声明入口项，比如把硬编码的网关分组迁回 `xconnect-zero` 插件。
- `sidebarFooterActions`：按优先级、宿主白名单和权限声明页脚按钮。
- `subNav`：声明二级子树和同步事件，订阅子菜单不再写死在壳里。
- `activeMatch`：显式写明精确匹配还是前缀匹配，顺手治好子页面误高亮父菜单的老毛病。

开关判断也统一改成泛型声明 `featureToggle: { category, feature, envVar }`。加载器不再认识 `ai-aggregator` 这种业务名字，只管按优先级求值。

改完跑验收的那一刻非常治愈。内核和渲染壳里，历史硬编码关键字归零。33 条注册路由和能力清单逐一对齐，200 个单测文件、1,170 条用例一次全过。

## 第二页，忍住没自建 CMS，用 Git 和 JSON 做可配置首页

紧接着动首页的时候，我其实犹豫过要不要给后台塞一套 Payload、Strapi，或者上可视化拖拽平台。

后来拿笔记本算了算账。主集群只有 2 核 3.8G 内存，为了偶尔改几句首页文案去自建一套吃 300 到 600MB 内存的 CMS，怎么想都太重了。

比完三种方案，我还是选了今年最对我胃口的那条路，叫 **Git/JSON `HomepageManifest` + Section Registry + Cloudflare Pages SSG**。

- **VPS 零内存新增**：构建完就是纯静态 HTML，结构化 JSON-LD（`Organization`、`WebSite`、`ItemList`、`FAQPage`）首屏内联直出，SEO 和 AEO 不打折。
- **5 秒原生回滚**：首页配置就是仓库里的 JSON 文件，改坏了直接 `git revert` 或切换部署，不会出现代码版本和数据库内容对不上的尴尬。
- **VPS 自建 100% 兜底**：`templates/home/brand.json` 和 `xconnect.json` 全部通过静态 ES 模块打包进构建产物，零 Edge KV、零外置 CMS 依赖。哪怕彻底断开 Cloudflare，VPS 上的 Next.js standalone 照样能独立把首页渲染出来。

在 `portal#697` 里，原来 1,029 行的 `GuidedHomeSections.tsx` 被拆成了 6 个原子 section：`hero.orbit`、`goal.finder`、`architecture.layers`、`product.catalog`、`verify.strip` 和 `faq.hairline`。

同一个前端仓库，靠 `surface-manifests.ts` 切换配置，就能在 `xworktech.com` 呈现完整品牌站，在 `xconnect.svc.plus` 呈现克制干净的连接产品首页。

至于以后真的要给非研发同学编辑，或者模板超过 5 到 10 套时，再接 Git-backed 的 Keystatic，或者把同一批 section 适配给开源的 `@puckeditor/core`。这一年学到的最重要的一句省钱哲学就是，先用最小方案跑通，别为想象中的未来提前买单。

## 第三页，年底最后一天真踩到的两个 Next.js 16 坑

在 `portal#698` 里，我们顺手清掉了早期静态导出遗留的 `404`/`500` 残留页、几条纯重定向页面和一处失效子链接。

但这一轮合并前，有两个坑真把我教育了一把，必须原样写进笔记提醒明年的自己。

**第一个坑，RSC 客户端边界泄漏。**

`portal#697` 刚提上去的时候，`tsc --noEmit`、单元测试和 `--webpack` 静态构建全部都是绿的。结果一进 Docker SSR 容器冒烟测试，首页直接报错退出，说服务端试图调用客户端函数 `extractGoalFinderItemIds()`。

排查下来其实特别简单。服务端加载器 `templates.ts` 从一个带 `"use client"` 的组件文件里，顺手导入了一个纯工具函数。把纯函数挪到无 `"use client"` 的共享模块以后，立马恢复正常。

这课上得值。以后凡是碰了 SSR 入口，绝对不能只看单测和静态打包，**Docker SSR 冒烟就是硬门槛。**

**第二个坑，App Router `route.ts` 的非合法导出。**

仓库里有个老接口 `src/app/api/ops/ai-bot-policy/baseline/route.ts`，为了写单测方便，把解析函数 `parseRobotsBaseline` 也从 `route.ts` 里 `export` 了出去。类型检查和单测一直放行，直到全阶段 `next build` 做路由类型校验才炸出来。把辅助函数挪进 `src/lib/aiBotPolicyBaseline.ts` 之后，全阶段构建才彻底畅通。

合完这三个 PR，再看代码目录，整个人觉得 2026 年的债终于清了一大截。

下一篇是这组沉淀笔记的最后一篇。跳出代码和框架，用一次「给团队生成周报」的日常任务，聊聊我今年最花心思的 **XWorkMate**，以及为什么我只想把 **Open Platform** 做成一套谁都能拆走的开放方案。

---

**笔记原文与改动记录**

- 白皮书前端内核与 `HomepageManifest` 章节：[cloud-neutral-saas-architecture-whitepaper.zh.md](https://github.com/shipyard-kit/knowledge/blob/main/docs/whitepapers/cloud-neutral-saas-architecture-whitepaper.zh.md)
- 对应已合入 PR：[`portal#696`](https://github.com/shipyard-kit/portal/pull/696)、[`portal#697`](https://github.com/shipyard-kit/portal/pull/697)、[`portal#698`](https://github.com/shipyard-kit/portal/pull/698)
- 上一篇：[全网都在吹全量上云，我偏用一台2核3.8G小破机，把多产品发布扛了一整年](02-hybrid-vps-edge-and-fallback.md) · 下一篇：[别再折腾超级大平台了，干完两年底座我终于想通，真正值钱的是让人随时能拆走](04-open-platform-and-xworkmate.md)
