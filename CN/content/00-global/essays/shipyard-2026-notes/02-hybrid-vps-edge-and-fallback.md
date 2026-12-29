---
title: "Shipyard 2026 架构笔记（2/4）：2C4G 主机与边缘混合部署的多产品稳定运行实践"
description: "2026 年沉淀笔记第 2 篇：在 2 vCPU / 3.8Gi 内存主集群上坚持静动分离、5.4 MiB Rust 薄网关 Fluxgate、Cloud Run Mode A 阅后即焚灰度与 SMTP 钉死 VPS。"
entity: xconnect
doc_type: blog
lang: zh
slug: shipyard-2026-notes-02-hybrid-vps-edge-and-fallback
status: published
date: 2026-12-27
updated: 2026-12-27
author: 潘海涛
category: cloud-infrastructure
series: shipyard-2026-notes
weight: 2
cover: /content/00-global/assets/cover-shipyard-hybrid-vps.webp
tags:
  - shipyard
  - fluxgate
  - cloudflare-pages
  - cloud-run
  - vps
  - xconnect
  - xconnect-zero
legacy_suffix: zh
---
# Shipyard 2026 架构笔记（2/4）：2C4G 主机与边缘混合部署的多产品稳定运行实践

> **作者**：潘海涛  
> **系列**：《2026年沉淀笔记：Shipyard 云中立白皮书与三产品体系》（第 2 篇，共 4 篇） · [系列导读](README.md)

![Shipyard 2026 混合交付与小机器稳态封面](../../assets/cover-shipyard-hybrid-vps.webp)

翻看 2026 年的运维记录，有一组数字我特别喜欢留在笔记本上提醒自己。

这一年我们的生产主集群 `prod-k3s-v6`，配置一直停留在 **2 vCPU 和 3.8Gi 内存**。跑着数据库、控制台、账户、计费、代理控制面、网关和采集器以后，平时剩余可用内存经常只有几百兆。

资源越紧，人反而越容易做出好决定。它逼着你一整年都在问自己三个问题。哪些流量根本不该碰 VPS，哪些东西死也不能离开 VPS，以及云边缘突然抽风时，你能不能几秒钟退回原点。

## 第一条心得，边缘可以快，但关掉边缘后得能活

今年很多朋友都在聊全量上 Serverless，我试用下来的体会更保守一点。Cloudflare Pages 和轻量 Worker 确实好用，但在我的笔记里，它们只负责卸载匿名、可安全重放的公开流量，从来不是唯一真相来源。

这一年分出去的三块静态产物，分工很干脆。

- 主站和营销产品页交给 Cloudflare Pages（`ai-workspace-portal-prod`）。
- 独立产品介绍页交给 `xconnect-product-pages`。
- 文档、博客和电子书交给 `content-service-edge` 和 `xworktech-content-pages`。

效果很实在，3.8G 的 VPS 没多吃 1 MB 静态渲染内存，用户访问也拿到了全球边缘的速度。

但下面这条底线，我全年一次都没破过。**任何涉及身份、数据库主写、以及 SMTP 事务邮件发送的链路，全部钉死在 VPS 上。**

注册验证码、邮箱验证、找回密码、邮件偏好与退订，这些东西宁可慢几十毫秒，也不去赌边缘运行时的兼容性。用户收不到验证码的那一刻，再快的首页都没意义。

## 第二条心得，用 Rust 写个 5.4 兆的薄网关当总闸

既然要同时留着云边缘和本地源站两条路，中间就得有一个又轻又听话的流量开关。

今年我们用 Rust 和 Pingora 写了 **Fluxgate**。冷启动内存只有约 5.4 MiB，支持 5 秒热重载路由权重。

平时可以把公开静态路由的权重交给 Cloudflare Pages。哪天遇到边缘规则误配、缓存异常，或者想单独确认源站状态，只要把对应上游权重改回 0 和 100，几秒钟流量就稳稳退回 VPS 上的 `web-saas-console`。

这种随时能退回原点的底气，比盲目追求架构看起来时髦，让人踏实太多了。

## 第三条心得，内存只剩几百兆时怎么发灰度

小机器发版，最怕新旧两个容器外加探针同时挤爆内存。

下半年我们摸索出了一套用着特别顺手的办法，记在白皮书里叫 **Cloud Run Mode A 弹性预晋级卸载**。

1. 新镜像严格绑定不可变 SHA digest，全年禁止使用 `latest`。
2. 先在按量计费的 Cloud Run 上拉起一个 `min=0, max=1` 的临时预览实例，跑完只读探针验证启动、路由和健康检查。
3. 探针一过，**立刻销毁**这个临时实例，再用脚本二次确认零残留。
4. 最后才回到 3.8G 的 VPS 上，单服务串行跑 Flagger Canary，升完立刻把灰度副本缩回 0。

顺便把今年真踩过的两个小坑记在这儿，省得别人再踩一遍。

Cloud Run 的外层网关会直接拦截 `/healthz` 并返回 404，所以探测服务健康记得优先走 `/api/ping`。

还有，测 VPS 本机兜底时，千万别只在自己开着代理的开发机上跑命令，SNI 很容易把请求拐去 Cloudflare，给你一种「以为验过源站」的错觉。登录到 VPS 本机用 `curl --resolve <域名>:443:127.0.0.1` 直连探测，才算真证据。

## 这几页退路笔记，刚好撑住了两个连接产品

回头看，今年这两套连接类产品之所以跑得比较省心，靠的就是这股「先想好退路」的劲儿。

一个是面向个人的 **XConnect**（`xconnect.svc.plus`）。它的独立站被裁剪成非常克制的 Allowlist，手机端打开就能看懂下载、订阅和剩余流量。哪怕公开分流层临时出故障，回退 VPS 照样能正常登录、查看额度和续费。

另一个是面向团队的 **XConnect-Zero**。当团队需要访问私有文档和内网资源时，才会按需引入它。

它这一年只死守一条原则。**网络可达不等于业务授权。** 就算网络通道通了，资料服务依然要独立核对文档权限；一旦管理员撤销了网络访问，排队里的任务也不许绕过策略自动重试。

年底再看那台 2 核 3.8G 的小机器，竟然挺感谢它的。如果不是预算卡着，我大概也不会在 2026 年逼出这么多既省钱又踏实的退路。

下一篇笔记回到前端代码现场。记录年底刚完成的侧边栏插件化、Git/JSON 首页模板，以及两个差点把上线拦住的 Next.js 16 小坑。

---

**笔记原文与体验**

- 完整白皮书（含部署拓扑盘点与 Fluxgate 规则）：[cloud-neutral-saas-architecture-whitepaper.zh.md](https://github.com/shipyard-kit/knowledge/blob/main/docs/whitepapers/cloud-neutral-saas-architecture-whitepaper.zh.md)
- XConnect 独立产品站：[xconnect.svc.plus](https://xconnect.svc.plus)
- 上一篇：[扫完925条接口后我当场沉默了，295条后端接口里144条都在拖后腿，真正核心契约只剩16个端点](01-core-boundary-and-16-endpoints.md) · 下一篇：[单测和打包全绿，一上Docker容器却直接炸了，我被Next.js 16这两个坑上了一课](03-strict-frontend-kernel-and-nextjs-16.md)
