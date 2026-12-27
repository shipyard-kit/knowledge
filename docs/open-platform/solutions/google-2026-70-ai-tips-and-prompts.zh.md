---
title: "Google 2026 年 70 条实用 AI 技巧与提示词：单篇解决方案"
description: "Google《2026 年 70 条实用 AI 技巧与提示词》中文版全文，按办公协作、个人助手、学习研究、编程开发、生活消费、旅行出行、影像创作与账号安全 8 大场景整理为单篇解决方案，并附 GPT / Codex 与 DeepSeek / DSH 的 8 大场景对照实操与提示词。"
entity: open-platform
doc_type: solution
lang: zh
slug: solutions/google-2026-70-ai-tips-and-prompts
canonical: https://xworktech.com/docs/open-platform/solutions/google-2026-70-ai-tips-and-prompts/
status: published
updated: 2026-12-27
tags:
  - open-platform
  - solution
  - ai-tips
  - prompts
  - gemini
---

# Google 2026 年 70 条实用 AI 技巧与提示词：单篇解决方案

> 文档类型：解决方案（Solution，单篇）  
> 原文：Google《70 of our most helpful tips and prompts of 2026》，发布于 2026 年 12 月 21 日，作者 Molly McHugh-Johnson（[blog.google](https://blog.google/innovation-and-ai/technology/ai/google-ai-tips-2026/)）  
> 整理：潘海涛 / XWork Technologies LLC  
> 版本：v2026.12.27（由原开源电子书 `google-2026-70-tips` v2026.12.25 合并整理为单篇，原电子书路径 `/ebooks/google-2026-70-tips/` 及其章节页 301 跳转至本文）  
> 所属合集：[Open Platform 解决方案合集 v1.1](solutions-collection-v1-1.zh.md) · [Open Platform 解决方案总览](overview.zh.md)

本文把 Google 2026 年精选的 70 条实用 AI 技巧与提示词完整整理为一篇解决方案：正文按 8 大场景逐条保留全部技巧、操作步骤与中英文提示词；附录沿用同样的 8 大场景，补充同一类任务在 OpenAI GPT / Codex 与 DeepSeek / DSH 上的对照做法和可直接复制的提示词。

## 场景速览

| 场景 | 技巧编号 | 主要内容 |
| --- | --- | --- |
| 第一部分：办公协作与文档效率 | 1–9 | 简历整理、语音起草、Meet 实时翻译、Sheets 批量填充、Markdown 协作、Chrome Skills、Gmail 搜索、会议纪要与跟进、Vids 视频 |
| 第二部分：个人助手、语音与多步代办 | 10–19 | Gemini 笔记本、迁移聊天记录、Gemini Live、Pixel 小组件、Chrome auto browse、Gemini 智能体、Rambler、Search Live、话题跟踪 |
| 第三部分：学习、研究与语言练习 | 20–26 | Canvas 测验与计算器、Notebook 录音、幻灯片与视频概览、3D 模型、搜索自测、Circle to Search、Translate 练习 |
| 第四部分：编程、应用构建与本地开源模型 | 27–33 | Antigravity 多智能体编码、草图生成应用、AI Studio 构建应用、Project Genie、Docs MCP 与 Agent Skills、Gemini API 文件切片、离线运行 Gemma 4 |
| 第五部分：购物、理财、穿搭与居家生活 | 34–47 | Personal Intelligence、Chrome 总结与比较、订阅查找、Lens 二手好物、预算礼物、Universal Cart、Price Insights、居家对话、房间布置、造型与虚拟试穿、厨房替换、Health Coach、Ask YouTube 与 Ask Music |
| 第六部分：旅行规划、导航与出行 | 48–55 | 行程规划、Ask Maps、导航中的 Gemini、机票价格跟踪 |
| 第七部分：照片、视频与图像创作 | 56–61 | Google Photos 视频与回顾、语音修图、Nano Banana 图像创作与局部修改 |
| 第八部分：家庭守护、反诈与账号安全 | 62–70 | Family Link、SynthID Detector、广告设置、通行密钥、诈骗识别、来电筛查、屏幕时间、恢复联系人 |

## 目录

- [正文：Google 2026 年 70 条实用 AI 技巧与提示词](#正文google-2026-年-70-条实用-ai-技巧与提示词)
  - [第一部分：办公协作与文档效率（1–9）](#第一部分办公协作与文档效率19)
  - [第二部分：个人助手、语音与多步代办（10–19）](#第二部分个人助手语音与多步代办1019)
  - [第三部分：学习、研究与语言练习（20–26）](#第三部分学习研究与语言练习2026)
  - [第四部分：编程、应用构建与本地开源模型（27–33）](#第四部分编程应用构建与本地开源模型2733)
  - [第五部分：购物、理财、穿搭与居家生活（34–47）](#第五部分购物理财穿搭与居家生活3447)
  - [第六部分：旅行规划、导航与出行（48–55）](#第六部分旅行规划导航与出行4855)
  - [第七部分：照片、视频与图像创作（56–61）](#第七部分照片视频与图像创作5661)
  - [第八部分：家庭守护、反诈与账号安全（62–70）](#第八部分家庭守护反诈与账号安全6270)
- [附录 A：举一反三——GPT / Codex 与 DeepSeek / DSH 8 大场景实操补充手册](#附录-a举一反三gpt--codex-与-deepseek--dsh-8-大场景实操补充手册)
- [附录 B：GPT / Codex 与 DeepSeek / DSH 对照分组文案](#附录-bgpt--codex-与-deepseek--dsh-对照分组文案)

---

## 正文：Google 2026 年 70 条实用 AI 技巧与提示词

> 原文：Google《70 of our most helpful tips and prompts of 2026》，发布于 2026 年 12 月 21 日，作者 Molly McHugh-Johnson。  
> 原文页面：[blog.google](https://blog.google/innovation-and-ai/technology/ai/google-ai-tips-2026/)

可以把这篇当作一整年技巧的合集。2026 年，我们持续分享如何更好地使用最新的 Gemini 模型、搜索中的 AI Mode、Ask Maps、Chrome 中的 Gemini 等功能，这里选出了其中最实用的 70 条。无论你手头要做的是搭建一个能运行的网页应用原型、按预算规划一次旅行、整理庞杂的研究资料，还是处理其他日常事务，都可以接着往下看。

### 第一部分：办公协作与文档效率（1–9）

#### 1. 用 Gemini 把零散笔记整理成一份像样的简历

在 [Gemini 应用](https://gemini.google.com/)中提供你未经整理的成果记录和[目标职位描述](https://blog.google/innovation-and-ai/products/gemini-app/update-resume-with-gemini/)，让它把动作动词写得更有力、把结果量化，并让你的经历与目标岗位对齐。可以试试这样的提示词：

> 英文原文： “Act as a professional resume writer. Use my raw, unedited notes about my past work and turn it into four high-impact resume bullets for a _____ role. Start each bullet with a strong action verb. Keep the tone executive, clear, and ATS-friendly.”

> 中文参考：请以专业简历撰写人的身份，根据我过去工作中未经编辑的原始笔记，为 _____ 岗位写出四条有分量的简历要点。每条都以有力的动作动词开头。语气保持高管风格、清晰，并对 ATS（简历筛选系统）友好。

#### 2. 用 Workspace 语音功能免手操作，起草文档、查找收件箱

不用动手，也能处理工作和生活中的事务。在 Gmail、Google Docs 和 Google Keep 中[自然地说话](https://blog.google/products-and-platforms/products/workspace/voice-features-gmail-docs-keep/)，就可以口述草稿、从收件箱里提取关键信息，或在走动时随手记下想法。

#### 3. 在 Google Meet 通话中，用 63 种语言实时交流

由 [Gemini 4 Live Translate](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-live-gemini-4-live-translate/) 提供支持，[Google Meet](https://meet.google.com/) 的实时语音翻译现在可在 63 种语言的任意组合之间使用，一对一会议和团队会议都适用。任何与会者只需点几下，就能开启自己偏好语言的翻译语音和字幕，且不会打断其他人。

#### 4. 在 Google Sheets 中一次填充最多 3,000 个单元格，并附上可点击的网页引用

使用 [Google Sheets](https://sheets.google.com/) 中的 Fill with Gemini 和 =AI 函数，每次请求最多可填充、分类或调研 3,000 个单元格，并且每个单元格都带有网页来源引用，方便快速核对事实。

#### 5. 在 Google Docs 和 Drive 中用 Markdown 协作编写 AI 提示词和文档

Markdown（.md）是 AI 提示词和技术文档的基础格式。现在，你可以在 Google Docs 和 [Google Drive](https://workspace.google.com/products/drive/) 中原生[预览、编辑并协作处理 Markdown 文件](https://workspace.google.com/blog/product-announcements/october-workspace-drops-edit-markdown-talk-to-gmail-and-docs-translate-meetings-and-more)，支持实时评论、版本历史和渲染预览，无需转换文件格式。

#### 6. 把你最常用的 AI 提示词变成 Chrome 中的一键 Skills

厌倦了在每个页面重复输入同一条提示词？借助桌面版 [Chrome 中的 Skills](https://blog.google/products-and-platforms/products/chrome/skills-in-chrome/)，你可以把 [Gemini in Chrome](https://gemini.google/overview/gemini-in-chrome/) 聊天记录里喜欢的提示词保存下来，或从内置的 Skills 库中挑选一个，之后随时输入斜杠（/）或点击加号（+）再次运行。你可以用一个 Skill 在任意食谱页面计算蛋白质等宏量营养素，或一键并排比较多个已打开购物标签页中的规格参数。

#### 7. 用 Gemini in Gmail 以自然语言搜索收件箱，并总结长邮件线程

不必再依赖关键词，直接在 [Gmail 搜索栏](https://workspaceupdates.googleblog.com/2026/09/gmail-searchs-ai-overviews-now-available-globally.html)中用自然语言提问，即可从邮件中获得即时的 AI 概览。也可以用 AI 生成的摘要快速跟上长邮件线程，该功能面向个人 Gmail 账户提供。

#### 8. 用 Google Meet 的 Quick notes 和一键后续跟进，更快结束会议

Google Meet 中的“Take notes for me”现在默认生成简洁的一页 [Quick notes](https://workspaceupdates.googleblog.com/2026/09/quick-notes-in-take-notes-for-me.html)，记录关键决定和下一步行动（完整文字记录仍保存在文档标签页中）。[会后界面](https://workspaceupdates.googleblog.com/2026/10/find-your-routine-next-steps-on-post-meeting-screen-in-Google-Meet.html)可通过 [Workspace Studio](https://workspace.google.com/studio/) 一键起草后续跟进邮件，并把行动项同步到 [Google Tasks](https://workspace.google.com/products/tasks/)。

#### 9. 用 Omni 1.2 在 Google Vids 中生成更长、更多的 AI 视频片段

基于 Gemini Omni 1.2 Flash 构建，[Google Vids](https://workspace.google.com/products/vids/) 现在支持[更长、质量更高的 AI 视频片段](https://blog.google/products-and-platforms/products/workspace/omni-1-2-flash-google-vids/)，并提供精确的编辑能力和 1080p 超分辨率放大。从现在起到 2027 年 1 月 31 日，任何拥有 Google 账户的用户每月可生成的 AI 视频数量提升至原来的 6 倍，从 4 条增加到 25 条。

### 第二部分：个人助手、语音与多步代办（10–19）

#### 10. 用 Gemini 应用中的笔记本，跟进项目、文件和进行中的对话

点击 Gemini 应用侧边栏中的“new notebook”，可以为课程、求职或旅行创建一个专属空间。把过去的对话移入其中，加入 PDF 和学习笔记，并设置自定义指令，这样 [Gemini 中的笔记本](https://blog.google/innovation-and-ai/products/gemini-app/notebooks-gemini-notebooklm/)就能把项目上下文集中保存在一处，同时仍可使用网页搜索。

#### 11. 换用 Gemini 时，把聊天记录和偏好一起带过来

如果你刚开始使用 Gemini，可以[把 AI 聊天记录一起带过来](https://blog.google/innovation-and-ai/products/gemini-app/switch-ai-assistants-transfer-history)，不必从零开始。前往 [Gemini 导入设置](https://gemini.google/import-memory/)，把内置的偏好提示词复制到你之前使用的 AI 助手中，再上传导出的 ZIP 压缩包，Gemini 就能从你上次停下的地方继续。

#### 12. 用 Gemini Live，针对你眼前看到的任何东西寻求帮助

在 Gemini 应用中点按 Live 图标并选择摄像头，然后把手机对准你需要帮助的对象，例如一份复杂的说明书或一个闪烁的错误代码，并请它给出分步说明。你也可以共享屏幕，请它协助处理一个让人困惑的应用。Gemini 还可以根据你展示的内容采取行动，例如把商店里的商品扫描进心愿单，或把你正在网上比较的商品整理成 Google Doc 或 Sheet。挂断之后它仍会继续工作，并在文档准备好可供查看时通知你。相关说明见[原文](https://blog.google/products-and-platforms/products/gemini/gemini-live-camera-how-to/)。

#### 13. 在 Gemini Live 中听取一天的概要，并用语音整理收件箱

在 Gemini Live 中说“What emails and events do I need to know about today?”（今天有哪些邮件和日程需要我了解？），即可听到来自 Gmail 和日历的[重要更新语音摘要](https://blog.google/innovation-and-ai/products/gemini-app/productivity-features-gemini-live/)。你也可以免手操作地搜索、总结、加星标、归档或删除邮件，例如问：“Are there any urgent emails from the kids’ school today?”（今天有没有孩子学校发来的紧急邮件？）

#### 14. 直接在 Pixel 主屏幕上创建自定义小组件

比如你想要一个专门记录 2027 年目标的小组件。如果你使用 [Pixel](https://store.google.com/category/phones)，点几下就能创建。只需长按 Pixel 主屏幕，依次点按“Widgets”和“Create”，然后描述一个个性化小组件，例如每月支出追踪器、旅行倒计时，或者这里所说的 2027 目标追踪器：它会发送里程碑提醒，并记录你每周的进展。

#### 15. 用 Gemini in Chrome 的 auto browse，把多步骤网页任务交出去

把繁琐的浏览器事务，例如预订活动停车位、更新周期性的在线订单，或安排度假行程，交给 Gemini in Chrome 中的 [auto browse](https://support.google.com/chrome/answer/16821166)。在完成敏感步骤之前，它会先请你确认，因此主动权仍在你手里。相关介绍见[这篇说明](https://blog.google/products-and-platforms/products/chrome/gemini-in-chrome-android-auto-browse)。

#### 16. 用新的 Gemini 智能体跟上每天的安排

打开 Gemini 应用，在左侧菜单中选择新的 “[Agent](https://gemini.google/overview/agent/)”标签页，把快速提问、进行中的计划和后台待办放进[一段连续的对话](https://blog.google/innovation-and-ai/products/gemini-app/new-gemini-agent/)里。它可以把截止日期写入 Google 日历，在 Gmail 中准备好回复草稿，或让你一早醒来就看到根据收件箱和日历整理的重点更新。你可以随时在 Activity 中查看实时进度，并通过语音或一键批准来确认重要操作。

#### 17. 在 Pixel 上用 Rambler 自动整理语音输入的消息

Rambler 作为 [Gemini Intelligence](https://blog.google/products-and-platforms/platforms/android/gemini-intelligence-november-features-devices) 的一部分，适用于 Pixel 10 和 Pixel 11 设备，以及新款 motorola signature 27。回复短信或邮件时，你可以自然地说话，它会自动去掉“um”之类的填充词，并把你的想法整理成简洁、可直接发送、也更容易阅读的消息。

#### 18. 用 Search Live 把问题聊清楚

在 Android 或 iOS 上打开 Google 应用，点按搜索栏下方的 Live 图标，即可进行[实时语音对话](https://blog.google/products-and-platforms/products/search/search-live-global-expansion/)。打开摄像头，把你正在看的东西展示给搜索。随着你说话，分步说明或附近商店列表等关键信息会[出现在屏幕上](https://blog.google/products-and-platforms/products/search/search-live-visual-responses-gemini-4-live/)，并附带网页链接。

#### 19. 让搜索持续关注你关心的话题

只需告诉 AI Mode 具体要留意什么，例如难买的门票开售后的动态、新的周末活动，或降价信息，搜索就会替你持续检查各个网站、论坛和零售商。一旦有新信息，你会在 Google 应用中收到提醒，并附上有用的网页链接，方便你采取下一步行动。相关动态见[这条帖子](https://x.com/rmstein/status/2104720139971404016)。

### 第三部分：学习、研究与语言练习（20–26）

#### 20. 在 Gemini Canvas 中制作学习测验、定价计算器和排版完善的文档

把 [Gemini Canvas](https://gemini.google/overview/canvas/) 当作聊天旁边的[交互式工作区](https://blog.google/innovation-and-ai/products/gemini-app/gemini-canvas-tasks)，可以把课堂 PDF 转成抽认卡，把电子表格变成定价计算器或追踪表，或选中文案当场收紧语气。在 Gemini 应用中打开一个对话，选择 Canvas，然后请它把你的课堂笔记变成一份选择题测验。

#### 21. 用 Gemini Notebook 的录音功能随时记笔记

你已经可以用 [Gemini Notebook](https://notebook.google.com/) 拍照并上传手写笔记、练习题或其他学习材料。现在，你还可以在移动应用中使用[录音功能](https://blog.google/innovation-and-ai/products/gemini-notebook/new-study-tools-september-2026/)，记录课堂内容，并在路上记下自己的想法。这些笔记会直接与你的资料放在一起，因此你可以随时基于它们对话、引用和继续展开，同时持续编辑。

#### 22. 在 Gemini Notebook 中共同创作自定义幻灯片和视频概览

请 Gemini Notebook 把你[上传的资料](https://blog.google/innovation-and-ai/products/gemini-notebook/co-create-slides-videos/)转换成幻灯片或带旁白的视频概览，然后在渲染之前审阅并修改大纲和视觉风格。

#### 23. 在 Gemini 中用交互式 3D 模型和模拟来理解复杂概念

比如你想通过一段可以旋转的动画，看看月相是如何变化的。你可以请 Gemini 把一个难懂的想法，例如旋转的分子或物理模拟，可视化为聊天中的[交互式模型](https://blog.google/innovation-and-ai/products/gemini-app/3d-models-charts/)。

#### 24. 在搜索中针对任何主题自我测验

搜索可以生成一份[交互式练习测验](https://blog.google/products-and-platforms/products/search/back-to-school-study-tools/)，并为每个回答附上解释，也包括 SAT 这类标准化考试的测验。可以搜索类似这样的内容：“create a quiz with the most commonly tested vocab words to help me prep for the SAT.”（用最常考的词汇出一份测验，帮我准备 SAT。）

#### 25. 用 Circle to Search 针对一张图片里的多个对象提问

在 Android 手机屏幕上[圈出多个对象](https://blog.google/products-and-platforms/products/search/circle-to-search-february-2026/)，并针对它们一起提问，例如：“what are all these fish, and how do they coexist?”（这些鱼分别是什么，它们如何共存？）

#### 26. 用 Google Translate 学习和练习一门新语言

Translate 可以为你创建量身定制、可互动的听力和口语练习。只需在 Translate 应用中点按“practice”，并设置你的水平和目标。在点餐或在外与人交谈之前，也可以试试 Android 版 [Google Translate](https://translate.google.com/about/) 应用中的[发音练习](https://blog.google/products-and-platforms/products/translate/fun-facts-google-translate-20-years)（目前在美国和印度提供，支持英语、西班牙语和印地语）。AI 会分析你的发音并即时反馈，帮助你在真正开口交流之前把表达练到位。

### 第四部分：编程、应用构建与本地开源模型（27–33）

#### 27. 在 Google Antigravity 中运行编码、测试和多智能体工作流

使用 [Google Antigravity](https://antigravity.google/)，通过其桌面应用和命令行界面（CLI），借助新的 Gemini 模型进行构建。在符合条件的方案中，Remote Agents 会在[云端虚拟机](https://blog.google/innovation-and-ai/technology/developers-tools/google-antigravity-varun-mohan/)中独立运行：你可以启动一次重构或功能开发，通过[手机](https://antigravity.google/blog/antigravity-mobile/)或桌面浏览器异步查看进度，回来时测试已经通过，并有一个等待你审阅的拉取请求。当任务超出单次会话的规模时，/swarm 会在相互隔离的工作区中协调并行的智能体，帮助避免编辑互相冲突。

#### 28. 用 Gemini 中的 Canvas，把手绘草图变成可运行的应用

你的画作可以变成一个[交互式网页应用](https://blog.google/innovation-and-ai/products/gemini-app/turn-drawings-into-apps-gemini)。先在纸上画出草图（比如习惯追踪器、预算工具或游戏棋盘），然后拍照，上传到 Gemini 应用，并选择 Canvas，即可看到你的想法可能呈现的高质量预览。可以试试这样的提示词：“Can you code this app?”（你能把这个应用写出来吗？）你也可以用 Canvas 实时修改颜色或功能。

#### 29. 在 Google AI Studio 中构建网页应用或原生 Android 应用

使用 [Google AI Studio](https://aistudio.google.com/)，借助我们最新的 Gemini 模型进行构建，把提示词变成[可用于生产的应用](https://blog.google/innovation-and-ai/technology/developers-tools/full-stack-vibe-coding-google-ai-studio/)。通过内置的 Firebase 集成添加数据库和身份验证；对于网页应用，还可以创建多人体验，或直接连接 Google Workspace。你也可以用 Kotlin 和 Jetpack Compose 构建[原生 Android 应用](https://blog.google/innovation-and-ai/technology/developers-tools/google-ai-studio-io-2026/)，并在浏览器中运行的 Android 模拟器上预览，无需本地环境。符合条件的新开发者可以免费将网页应用部署到 Google Cloud。

#### 30. 在 Project Genie 中，根据文字或照片构建并探索交互式世界

用简短、带感官细节的描述来提示 [Project Genie](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/tips-prompt-writing-project-genie)，或上传你自己的照片，再用 [Nano Banana 3](https://deepmind.google/models/nano-banana/nano-banana-3/) 预览并微调你的世界和角色，然后以第一人称或第三人称视角实时探索。举一个例子：你可以请 Project Genie 创建“an underwater scene with lots of coral”（一个有很多珊瑚的水下场景），并让一条金鱼作为你的角色。想象力就是边界。

#### 31. 用 Gemini Docs Model Context Protocol（MCP）和 Agent Skills 提升编码智能体的表现

由于训练数据存在截止日期，智能体可能会生成过时的 Gemini API 代码。[Gemini Docs MCP 服务器](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-api-docsmcp-agent-skills/)会把你的编码智能体连接到实时的 Gemini API 文档（包括当前的 SDK 和模型信息），而 Gemini Agent Skills 则补充最佳实践说明，引导智能体采用当前的 SDK 写法。在我们 2026 年 4 月的评估中，与普通提示相比，同时使用 MCP 和 Skills 的通过率达到 96.3%，每个正确答案所用的 token 减少了 63%。可在 Gemini API 文档中[同时完成这两项设置](https://aistudio.google.com/docs/coding-agents)。

#### 32. 用 Gemini API 的文件切片控制，只请求文件中你需要的部分

借助 Google AI Studio 和 Google Cloud 的 Gemini 平台中的[文件切片控制](https://blog.google/innovation-and-ai/technology/developers-tools/file-slicing-controls/)，你可以把 PDF、Office 和 OpenDocument 文件（文档、幻灯片和电子表格）、音频和视频直接传给 Gemini API，并只请求你需要的页面、电子表格标签页和单元格、媒体片段以及内容层。这样上下文会集中在文件的相关部分，并且只对 Gemini 实际查看的部分计费 token。原生文件切片适用于我们最新的 Gemini 模型。

#### 33. 在自己的硬件上离线运行 Gemma 4 开源模型

[Gemma 4](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) 以 Apache 2.0 许可证发布，支持离线代码、复杂逻辑和智能体工作流。E2B 和 E4B 可在手机、Raspberry Pi 等边缘设备上离线运行；[12B](https://blog.google/innovation-and-ai/technology/developers-tools/introducing-gemma-4-12b/) 可在配备 16 GB 显存或统一内存的笔记本电脑上本地运行；量化后的 26B MoE 和 31B 版本可在消费级 GPU 上原生运行，为代码编辑器和编码助手提供支持。你可以从 Hugging Face、Kaggle 或 Ollama 获取这些模型，并用 Google Colab、Google Cloud 的 Gemini 平台或游戏 GPU 进行训练和适配。

### 第五部分：购物、理财、穿搭与居家生活（34–47）

#### 34. 在 Gemini 应用和搜索中，把 Wallet、Drive 和 Photos 连接到 Personal Intelligence

当你选择将 [Google Wallet](https://wallet.google/)、Drive 和 Photos 连接到 Gemini 应用，或连接到 AI Mode（[google.com/ai](https://google.com/ai)）中的 [Personal Intelligence](https://blog.google/products-and-platforms/products/search/personal-intelligence-expansion/) 后，就可以获得与你个人情况特别相关的回答，例如[个性化的财务帮助](https://blog.google/products-and-platforms/products/search/google-search-personal-intelligence-apps/)，或把分散在 Drive 中的文档汇总起来用于报税准备。

#### 35. 用 Gemini in Chrome 总结报告、比较标签页，无需切换窗口

点击 Chrome 工具栏中的 Ask Gemini 图标打开侧边栏，就可以在正在阅读的网站旁边拆解内容密集的页面、比较商品或解释术语。你可以请 [Gemini in Chrome](https://blog.google/innovation-and-ai/products/gemini-app/research-with-gemini-in-chrome) 总结一长页说明中的主要步骤，或清楚列出与退货政策相关的全部费用和截止日期。

#### 36. 用 Gemini in Gmail 找出你已经忘记的订阅

请 Gmail 侧边栏中的 Gemini 找出那些会[自动向你扣费的服务](https://blog.google/innovation-and-ai/products/gemini-app/gemini-budget-planning-tips/)。可以试试这样的提示词：

> 英文原文： “Find all recurring subscription receipts in my Gmail from the last 6 months. List the service, the monthly cost and the next renewal date.”

> 中文参考：找出我的 Gmail 中过去 6 个月所有周期性订阅的收据。列出服务名称、每月费用和下一次续订日期。

#### 37. 逛二手店时，用 Google Lens 查看复古好物

喜欢复古单品、常逛二手店的人，可以用 [Google Lens](https://blog.google/products-and-platforms/products/search/thrifting-tips/) 提出这样的问题：“What decade is this sweater from?”（这件毛衣是哪个年代的？）或“Can you tell me more about this designer?”（能多介绍一下这位设计师吗？）只需在 Google 应用中点按 [Lens](https://search.google/ways-to-search/lens/) 图标，拍下这件二手物品。你可以当场询问这件物品、查看常见价格，或寻找搭配灵感。

#### 38. 在 Gemini 中，按严格预算构思个性化礼物

简单描述一下对方、两三个爱好，以及一个明确的金额上限，这样 Gemini 就不会给出泛泛的清单，而会提出具体的想法。你也可以把[提示词](https://blog.google/innovation-and-ai/products/gemini-app/holiday-trends-tips-prompts-2026/)写得很具体，例如：

> 英文原文： “Give me 5 creative gift ideas under $100 for an outdoorsy dad who has everything, and 5 thoughtful gift ideas under $100 for a mom who loves gardening and cozy weekends.”

> 中文参考：请给我 5 个 100 美元以内、有创意的礼物点子，对象是一位什么都有、热爱户外的爸爸；再给我 5 个 100 美元以内、贴心的礼物点子，对象是一位喜欢园艺和舒适周末的妈妈。

#### 39. 用 Universal Cart 跨商店管理心愿单、优惠码和银行卡权益

把你在不同零售商那里看中的商品保存到 Google 上的 [Universal Cart](https://blog.google/products-and-platforms/products/shopping/universal-cart-launch/)，即可收到降价和补货提醒，并查看商家优惠码。你甚至可以在通过 [Google Pay](https://pay.google.com/about/) 或零售商网站结账之前，用 Google Wallet 选出权益最优的支付卡。

#### 40. 用 Price Insights 跨商店比价，并跟踪优惠提醒

在 Google 上点按任意商品，即可查看 [price insights](https://support.google.com/faqs/answer/10675605)。它会比较各零售商的价格，并显示今天的价格是偏低、正常还是偏高。之后，你可以选择“Track price”。你甚至可以请 Google 在商品降价时[通知你](https://blog.google/products-and-platforms/products/shopping/black-friday-cyber-monday-shopping-tips-2026)，而不必等待（并且可能错过）邮件通知。

#### 41. 在 Gemini for Home 中开启 Continued Conversation，免手继续对话

在 Google Home 应用中开启 [Continued Conversation](https://blog.google/products-and-platforms/devices/how-to-use-gemini-continued-conversation/)，这样 [Gemini for Home](https://blog.google/products-and-platforms/devices/google-nest/gemini-for-home-launch/) 就能在后续提问之间记住对话脉络，无需重复说“Hey Google”。它还会过滤背景中的闲聊声，并支持家中所有人使用受支持的语言。例如，先问“Hey Google, what’s the news today?”（今天有什么新闻？），再接着问“Tell me more about the second story.”（再多讲讲第二条新闻。）相关技巧见[原文](https://blog.google/products-and-platforms/devices/google-nest/gemini-home-voice-assistant-tips/)。

#### 42. 在 AI Mode 中，用一张照片刷新房间布置

在搜索中打开 AI Mode，上传一张房间照片，然后请它给出与你的空间和风格相匹配的家具建议、墙面颜色或布局调整。可以说类似这样的话：

> 英文原文： “Based on my living room, what kind of couch would you recommend? The wall is 84 inches wide.”

> 中文参考：根据我的客厅，你会推荐什么样的沙发？这面墙宽 84 英寸。

相关建议见[这篇说明](https://blog.google/products-and-platforms/products/search/home-decor-tips/)。

#### 43. 让 Gemini 当你的私人造型师，预览整套穿搭

在 Gemini 应用中上传一张你自己的照片，以及你看中的服装截图，就可以在购买前[看到整套穿搭的效果](https://blog.google/products-and-platforms/products/gemini/stylist-outfit-tips-gemini/)。你甚至可以调整其中的局部，例如请 Gemini 把上衣换成另一种颜色。

#### 44. 在 Google Photos 中建立数字衣橱，并虚拟试穿

让 [Google Photos](https://photos.google.com/) 自动从你过去的照片中整理衣物，形成一个有条理的[衣橱合集](https://blog.google/products-and-platforms/products/photos/google-photos-wardrobe-feature)。然后，你可以按类别筛选（上衣、下装、首饰），把单品搭配到不同场合的情绪板中，并在出门前点按“Try it on”进行虚拟预览。

#### 45. 实时处理厨房里的临时替换，并改造剩菜

做到一半、手上还沾着东西？可以请 Gemini 给出手头食材的[快速替代方案](https://blog.google/innovation-and-ai/products/gemini-app/holiday-trends-tips-prompts-2026/)（高汤、鸡蛋、酪乳），或帮你把剩菜变成一顿快手晚餐。可以试试这样的提示词：

> 英文原文： “I have leftover [ingredient 1], [ingredient 2], and [ingredient 3] in the fridge. Give me 3 easy, crowd-pleasing recipes I can make with that combination in under 30 minutes.”

> 中文参考：冰箱里有剩下的 [ingredient 1]、[ingredient 2] 和 [ingredient 3]。请给我 3 个简单、大家都爱吃的食谱，用这些食材组合在 30 分钟内就能做好。

#### 46. 用 Google Health Coach 获得个性化的健身、睡眠和健康指导

在 Google Health 应用中，[Google Health Coach](https://blog.google/products-and-platforms/products/google-health/google-health-coach/) 会根据你的目标、日常作息、可用器材以及伤病情况做出调整，并在你的计划变化时随之更新。订阅 Google Health Premium 后，你可以获得覆盖健身、睡眠、营养和生理周期追踪的主动洞察，制定灵活的每周训练计划，或随时点按“Ask Coach”获取指导。Google Health Coach 适用于 Pixel Watch 和 Fitbit 设备（也可以连接第三方设备）。

#### 47. 用 Ask YouTube 和 Ask Music，按心情整理 YouTube 信息流并发现推荐内容

通过围绕心情定制的信息流、Ask YouTube 的即时推荐，以及 Ask Music 的新曲目，让你的 [YouTube](https://www.youtube.com/) 首页[更像你自己](https://blog.google/products-and-platforms/products/youtube/made-on-youtube-updates-2026/)。Ask YouTube 还可以通过 Podcast Lineup 生成精选的每周播客摘要。

### 第六部分：旅行规划、导航与出行（48–55）

#### 48. 用 AI Mode 中的 Canvas，把随手记下的想法整理成定制行程

在搜索中打开 AI Mode，从加号（+）菜单中选择 Canvas，然后描述你理想中的旅行（同行的人、预算、节奏、是否需要宠物友好的停留点）。你会在 Canvas 侧边栏中得到一份包含航班、酒店和每日停留点的草稿计划，并可以通过后续对话继续完善。你提供的细节越多，行程就可以越具体。如果细节不多，也没关系。无论你已经清楚五天背包旅行想走哪些徒步路线，还是需要为海边的闺蜜周末找些建议，AI Mode 都可以生成一份计划。相关提示见[原文](https://blog.google/products-and-platforms/products/search/tips-prompts-ai-mode-canvas-travel-planning)。

#### 49. 用 Intelligent Eyewear，在耳边听到翻译和导航

长按镜框上的触控板，并说“start live translation”（开始实时翻译），即可在耳边听到由 Google Translate 提供支持、覆盖 70 多种语言的语音翻译。你也可以用语音设置目的地，并在耳边听到 Google Maps 的步行、骑行或驾车导航。相关介绍见[原文](https://blog.google/innovation-and-ai/technology/xr-ar/google-intelligent-eyewear-on-shelf/)。

#### 50. 用 Google Flights 中的 Flight Deals 寻找机票优惠

如果你的出行日期或目的地比较灵活，可以从 Google Flights 左上角菜单打开 [Flight Deals](https://www.google.com/travel/flights/deals)，直接描述你理想中的出行。可以试试类似这样的说法：“week-long trip this winter to a city with great food, nonstop only.”（今年冬天为期一周的旅行，去一个美食很棒的城市，只要直飞。）它会使用来自数百家航空公司和订票网站的 Google Flights 实时数据，寻找符合条件的优惠，也包括你可能没有考虑过的目的地。相关介绍见[原文](https://blog.google/products-and-platforms/products/search/google-flights-ai-flight-deals/)。

#### 51. 用 Ask Maps 解答现实世界中的问题

Ask Maps 由 Gemini 模型以及覆盖 3 亿个地点的最新信息提供支持，可以回答出行途中的复杂问题。你可以在 Google Maps 中用对话方式提出需求，例如：“Is there a public tennis court with lights on that I can play at tonight?”（今晚有没有亮灯、我可以去打的公共网球场？）准备出发时，你还会获得实用的“Know Before You Go”内部提示、天气和停车信息。相关介绍见 [Ask Maps](https://blog.google/products-and-platforms/products/maps/ask-maps-immersive-navigation/) 和 [Google Maps 出行功能](https://blog.google/products-and-platforms/products/maps/ask-maps-holiday-travel-features-2026/)。

#### 52. 几秒钟内搜索你保存在 Google Maps 列表中的地点

不必在数百个已保存的标记中来回翻找，用 Ask Maps 就能在几秒内找到[列表中保存的地点](https://blog.google/products-and-platforms/products/maps/ask-maps-holiday-travel-features-2026/)。只需问：“Which spots saved in my lists have availability for five people in the next 30 minutes?”（我列表里保存的哪些地点，未来 30 分钟内有五人的空位？）Ask Maps 会查看你的各个列表，并核对实时空位情况，方便你选定地点后出发。

#### 53. 在驾车、步行或骑行时，用 Google Maps 导航中的 Gemini 免手获取回答

在驾车、步行或骑行导航时，你可以请 Gemini 寻找沿途停靠点、了解附近有什么，或告知预计到达时间，而不必停下来打字。可以说类似这样的话：“OK Google, what neighborhood am I in?”（我现在在哪个街区？）或“What are top-rated restaurants nearby?”（附近有哪些评分高的餐厅？）驾车导航相关介绍见[原文](https://blog.google/products-and-platforms/products/maps/gemini-navigation-features-landmark-lens/)，步行和骑行见[原文](https://blog.google/products-and-platforms/products/maps/gemini-navigation-biking-walking/)。

#### 54. 在 Gemini 中比较不同的旅行方式，并把出行控制在预算内

给 Gemini 应用一个旅行的每日或总支出上限，并请它并排比较行程。可以说类似这样的话：

> 英文原文： “Create a 5-day camping and national park itinerary in the Southwest for around $350 a day — and give me variations for a solo wellness retreat and for budget backpacking.”

> 中文参考：请为美国西南部制定一份 5 天的露营和国家公园行程，每天大约 350 美元，并分别给出单人康养度假和低预算背包旅行的变体。

这样你就可以比较不同的出行选择，并快速权衡取舍。相关提示见[原文](https://blog.google/innovation-and-ai/products/gemini-app/holiday-trends-tips-prompts-2026/)。

#### 55. 在 AI Mode 中跟踪机票价格

描述你想飞往哪里、何时出发，然后请 AI Mode [监控价格](https://blog.google/products-and-platforms/products/search/book-travel-ai-mode/)，例如使用提示词“track these flight prices for me.”（帮我跟踪这些机票价格。）如果你的目的地和日期对应的价格发生变化，你会收到邮件。

### 第七部分：照片、视频与图像创作（56–61）

#### 56. 用 Google Photos 中的 Video Remix，几秒内重新演绎日常片段

打开 Google Photos 中的 [Create 标签页](https://blog.google/products-and-platforms/products/photos/google-photos-create-tab-editing-tools/)，试试 [Video Remix](https://blog.google/products-and-platforms/products/photos/video-remix)（由 [Gemini Omni](https://deepmind.google/models/gemini-omni/) 提供支持），点几下即可应用电影感重新布光、替换单调的背景，或添加水彩、素描本和油画效果。

#### 57. 用 Google Photos 把片段做成与节拍对齐的视频

同样在 Google Photos 的 Create 标签页中，你可以点按“video maker”，并描述你想要的[精彩集锦](https://blog.google/products-and-platforms/products/photos/google-photos-video-maker/)。选择喜欢的照片和片段，应用精选模板，并用智能节拍匹配，让剪辑点对齐所选配乐的节奏。

#### 58. 只需开口，就能编辑照片

Ask Photos 可以帮助你快速修饰照片，或完成更复杂的[多步骤编辑](https://blog.google/products-and-platforms/products/photos/ask-button-ask-photos-tips/)，把图片调整到位。只需描述你想要的效果，例如“make it better,”（让它更好看）或“remove the reflections and open my eyes.”（去掉反光，并把我的眼睛睁开。）

#### 59. 用 Google Photos Recap 回顾你的一年

在 Google Photos 应用顶部打开你的 [2026 Recap](https://blog.google/products-and-platforms/products/photos/google-photos-recap-2026/)。开启 Photos 中的 Gemini 功能后，Recap 会加入精选故事、有趣的主题（例如你不知不觉已经具备条件的职业）以及个性化说明文字。分享之前，你还可以替换或隐藏照片，并选择配乐，进一步调整你的 Recap。

#### 60. 在 Gemini 应用中用 Nano Banana 创作反映你自己生活的图像

在开启 Personal Intelligence 并连接你的 Google 应用后，一条简短的提示词就可以调用你的偏好和 [Google Photos 图库](https://blog.google/innovation-and-ai/products/gemini-app/personal-intelligence-nano-banana/)，无需手动上传。可以试试这样的提示词：

> 英文原文： “Create a picture of my desert island essentials.”

> 中文参考：画一张我的荒岛必备物品图。

#### 61. 用 Nano Banana 3 只改图像中的一个部分

选出图像中的某一个部分，例如一件外套、一块招牌或一件商品，只改动这一处，其余部分保持不变。你也可以用指定的十六进制色值给物体重新上色，或制作透明背景的贴纸。相关介绍见 [Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)。

### 第八部分：家庭守护、反诈与账号安全（62–70）

#### 62. 用 Ask Family Link，只需开口就能更改家长控制

Ask Family Link 内置于 [Google Family Link](https://families.google/familylink/) 应用中，你可以查看孩子的数字使用习惯、获得针对性的建议，并直接在对话中[更新孩子的设备设置](https://blog.google/innovation-and-ai/technology/families/ask-family-link-parental-controls/)。可以这样问：“Lock Alex’s phone for dinner,”（晚饭时锁定 Alex 的手机）“Adjust downtime to 8 p.m.,”（把停用时间调整到晚上 8 点）或“Grant 30 minutes of bonus screen time.”（额外给予 30 分钟屏幕时间）

#### 63. 用 SynthID Detector 识别由 AI 生成或修改的媒体

现在更容易判断某样内容是否由 AI 制作或编辑。只需将图片、视频或音频片段上传到 [SynthID Detector](https://synthid.com/)，即可检查它是否带有来自 Google 或合作伙伴 AI 工具的 [SynthID 水印](https://blog.google/technology/ai/google-synthid-ai-content-detector/)。

#### 64. 自定义你看到的广告，并了解广告背后是谁

在搜索、YouTube 或 Discover 中，点击任意广告上的三点菜单，即可查看广告主的验证信息以及“How this ad was made,”（这则广告是如何制作的），其中可能包含使用了生成式 AI 的披露。你也可以随时访问 [My Ad Center](https://myadcenter.google.com/)，设置广告偏好并限制敏感话题。相关说明见[原文](https://blog.google/products/ads-commerce/google-ads-ai-transparency-labels/)。

#### 65. 检查第三方对 Google 账户的访问权限，并改用通行密钥

看看谁能进入你的 [Google 账户](https://blog.google/innovation-and-ai/technology/safety-security/google-security-checkup/)，从来都不是多余的。花两分钟运行 [Google Security Checkup](https://myaccount.google.com/security-checkup)，查看已登录的设备，并移除已连接到 Google 账户但不再使用的第三方应用；同时设置[通行密钥](https://blog.google/innovation-and-ai/technology/safety-security/how-to-set-up-passkey/)，避免仿冒钓鱼网站骗走你的密码。

#### 66. 识别新型广告诈骗，并举报可疑内容

去年，Gemini 帮助 Google 在任何人看到之前拦截了超过 99% 的违规广告，我们也严格禁止欺骗性和冒充类广告。要识别并避开[新型广告诈骗](https://blog.google/products/ads-commerce/how-to-spot-scam-ads/)，请警惕好得不像真的优惠，仔细核对网址，并用三点菜单举报可疑广告。

#### 67. 在 Pixel 11 上，让 Gemini 以对话方式筛查陌生来电

当 Pixel 11 上有陌生号码来电时，点按筛查，让 Gemini 以自然的一问一答询问对方为何来电，同时在屏幕上显示实时文字记录，这样你可以按自己的判断接入通话或挂断。相关介绍见[原文](https://blog.google/security/new-android-security-features-dec-2026/)。

#### 68. 用 Circle to Search 或 Lens 检查一条短信是否为诈骗

如果一条短信看起来不对劲，长按 Android 设备的主屏幕按钮或导航栏打开 Circle to Search，然后[圈出你拿不准的那条消息](https://blog.google/innovation-and-ai/technology/safety-security/circle-to-search-android-text-message-scams/)。你会看到一份 AI 概览，其中有判断建议和下一步操作，然后再决定是否点击链接或分享个人信息。这项能力也可以通过 Lens 使用，适用于 Android 和 iOS 设备上的 Google 应用。只需给这条消息截图，在 Google 应用中打开 Lens，再点按这张截图。

#### 69. 直接在 Android 设置中设定屏幕使用时间限制和停用时段

在可更新到 Android 17 的 Android 设备上，[Android 家长控制](https://blog.google/products-and-platforms/platforms/android/new-expanded-android-parental-controls/)已内置于“设置”中。它受 PIN 码保护，你可以设置每日屏幕使用时间、安排夜间锁定设备的停用时段、按内容分级过滤 Google Play 下载，并限制或屏蔽特定应用。

#### 70. 选择一位你信任的人，帮助你重新进入 Google 账户

如果你丢失了手机或无法登录，[Recovery Contacts](https://myaccount.google.com/signinoptions/recoverycontacts) 可以让朋友或家人帮助确认[确实是你本人](https://blog.google/innovation-and-ai/technology/safety-security/world-password-day-2026/)。你最多可以添加 10 位恢复联系人，他们永远无法访问你的账户或个人信息。

明年还会有更多内容。敬请关注 2027 年全年的更多产品发布、功能更新和实用技巧。

---

## 附录 A：举一反三——GPT / Codex 与 DeepSeek / DSH 8 大场景实操补充手册

> 姊妹篇：对照 Google《2026 年 70 条实用 AI 技巧与提示词》的 8 大场景，补充 OpenAI GPT / Codex 与 DeepSeek / DeepSeek Harness（DSH）的对应做法。  
> 整理日期：2026 年 12 月 25 日。能力以当时公开文档和产品说明为准；DSH 仍处于开发者预览，命令和插件接口可能变化。

### 导语：怎么对照着读

Google 那 70 条，按办公、助手、学习、编程、生活、出行、影像、安全，分成了 8 个场景。这份补充不重复翻译原文，而是沿着同一顺序，回答另一个问题：同一类活，换成 GPT / Codex，或者交给 DeepSeek / DSH，可以怎么做。

三条阅读约定：

- **先看分工，再看步骤。** 每个场景开头有一句分工建议：什么时候留在 Google 生态，什么时候切到 GPT / Codex，什么时候交给 DeepSeek / DSH。
- **只写公开、可复用的做法。** 提示词可以直接复制，再换成你自己的材料。不写内部地址、账号或密钥。
- **碰到绑在特定硬件或单一产品上的能力，会直说替代路径。** 例如 Pixel 小组件、Google Maps 逐步导航、Google Photos 的年度回顾，GPT / Codex 和 DeepSeek / DSH 并没有一一对应的同款功能。能做的是规划、核对、生成素材，或通过插件、MCP、浏览器和桌面操作去配合，而不是假装功能完全一样。

DeepSeek Harness（命令名 `dsh`，软件包 `@deepseek-ai/dsh`）是 DeepSeek 官方开源的智能体运行时。官方说明它采用「一切皆插件」的架构，提供本地 Web 工作区，也能用其他 profile 启动。它负责读写文件、运行命令、委派工作和维护计划；模型可以是 DeepSeek，也可以是其他提供商或自定义的兼容接口。下文把「DeepSeek 对话」和「DSH 执行」分开写：前者适合起草和推理，后者适合在你指定的工作区里把步骤跑完。

### 开篇总览：三大生态分工对照

一句话记住分工：**资料已经在 Google 里，就先用 Google；要把想法收成一份能交差的成品，优先试 GPT；活落在本地文件、命令和可替换的模型上，交给 DSH。** 三者可以串起来用，不必只选一个。

| 项目 | Google Gemini | OpenAI GPT / Codex | DeepSeek / DSH |
| --- | --- | --- | --- |
| 定位 | 搜索、Workspace、地图、相册和 Android 设备上的日常助手 | 对话、资料整理、成品文档，以及面向代码和电脑操作的 Codex | DeepSeek 负责对话与推理；DSH 是可自己部署的智能体运行时，把模型接到文件、命令和插件上 |
| 入口 | Gemini 应用、搜索中的 AI Mode、Chrome、Gmail、Docs、Sheets、Maps、Photos | ChatGPT（网页、桌面和移动端）；Codex 应用、Codex CLI、Codex 云端任务 | DeepSeek 网页和官方应用；DSH 本地 Web UI、桌面端，以及 web、终端、无界面等 profile |
| 自动化 | Chrome 自动浏览、Gemini 智能体、Workspace 里的跟进和提醒 | ChatGPT 可在同一对话里做幻灯片、站点、云端文件和网页操作；Codex 有定时与延续任务、插件和 MCP | DSH 的计划、子智能体、共享任务板、定时提醒、MCP，以及经 ACP 交给程序调用 |
| 隐私 | 资料多在 Google 账户和云端产品里；Gemma 可在自有硬件上离线运行 | 对话和云端任务走 OpenAI 服务；Codex CLI 在本机仓库里工作，但仍受沙箱、审批和账户策略约束 | DSH 的工作区在运行它的电脑上。模型仍可能走云端 API。使用官方模型 API 时，会话日志上传默认开启，敏感材料应先关掉或改走自建接口 |
| 最擅长 | 已经在用 Google 全家桶，需要搜索、邮件、表格、地图和相册连在一起 | 把零散材料写成可交付的文档、表格和幻灯片；在代码仓库里改代码、跑测试、看差异 | 在自己的目录里批量处理文件、按权限执行命令、拆给多个子智能体，并按任务切换模型 |


### 第一部分：办公协作与文档效率（Google 1–9）

**分工建议：** 邮件、会议纪要和表格如果已经在 Gmail、Meet、Sheets 里，继续用 Google 最省事。要把笔记收成简历、方案或对外文档，用 GPT。要把一个文件夹里的多份材料批量改成统一格式，并留下可复查的文件，交给 DSH。

#### GPT / Codex 实操

**1. 用项目把同一件事的对话、文件和说明放在一起。**  
ChatGPT 的项目适合放求职、方案或周报这类会反复打开的材料。把目标职位、旧简历和几条成果笔记放进同一个项目，并写清语气和篇幅，后续修改就不用每次重贴背景。

> 请根据项目里的原始成果笔记和目标职位描述，写四条简历要点。每条以具体动作开头，能量化的结果写上数字；笔记里没有的数字不要补。语气清楚，方便招聘筛选系统阅读。最后列出你认为还缺、需要我补充的事实。

**2. 在对话里直接改文档，而不是只给修改建议。**  
2026 年 12 月起，ChatGPT 把原先分开的对话和办事能力合到同一段对话里。复杂任务可以把推理调高，并要求它产出幻灯片、文档或表格。适合把会议记录收成一页纪要，或把提纲扩成对外说明。较早的 Canvas 侧栏已不再是当前模型的默认写法，直接在对话里要求「给出可继续编辑的正文」即可。

> 把下面的会议记录整理成一页纪要：先写三个决定，再写待办（负责人、事项、截止时间）。没有提到负责人或日期的，标成「待确认」，不要猜测。最后用五句话写一封跟进邮件草稿。

**3. 表格和多份文件，让 Codex 在本地目录里处理。**  
如果材料已经是 Markdown、CSV 或导出的表格，Codex CLI 可以在你指定的目录里读取、合并和改写，并给出差异。适合周报汇总、字段对齐，而不是替代 Sheets 里的协作编辑。

> 读取当前目录中的三份周报，合并成一份 Markdown。按「完成、进行中、风险」分组，保留原文里的数字和日期。不要改原始文件，把结果写到 summary.md，并说明哪些条目互相矛盾。

#### DeepSeek / DSH 实操

**1. 先选工作区，再让它改文件。**  
启动本地 Web UI 后，在「设置 → 模型」填入模型密钥，再选择工作区。没选工作区之前，输入框不可用。之后可以直接要求它阅读目录、起草文档；需要审批的操作会先问你。

> 阅读工作区里的 notes/ 目录，把零散记录整理成 meeting-notes.md。结构固定为：背景、决定、待办、未决问题。只使用文件里出现的信息。写完后列出你改动了哪些文件。

**2. 重复的办公提示词，写成工作区里的固定说明。**  
把「周报格式」「对外邮件语气」「禁止编造数字」写进工作区说明或一份模板，而不是每次重新口述。DSH 会读取工作区文件，同一套格式可以反复用。

> 按 templates/weekly.md 的栏目，把本周 inbox/ 里的记录填进去。缺的栏目留空并标注「原文未提供」。不要覆盖模板，输出到 out/weekly-本周日期.md。

**3. 从 DeepSeek 网页对话接着干。**  
如果你已经在 DeepSeek 网页里讨论过一版文案，可以把历史对话导入 DSH：在「设置 → 通用设置 → 数据管理」里选择导入，从账号取回，或上传官网导出的 ZIP。导入后的对话会成为所选工作区里的会话，便于接着改文件。

> 接着刚才导入的讨论，把定稿写进 out/proposal.md。保留已经确认的标题和三条结论；有争议的句子单独列在文末，不要自行删掉。

### 第二部分：个人助手、语音与多步代办（Google 10–19）

**分工建议：** 一天的邮件和日程概要、手机上的语音整理，如果入口已经是 Gemini Live 或 Pixel，不必为了换工具而换。需要把一件事拆成多步、并在网页或电脑上推进时，用 ChatGPT 的办事能力或 Codex。需要按固定时间重复执行、并且结果落在本地文件里时，用 DSH 的定时提醒。Pixel 主屏幕小组件、陌生来电筛选这类设备功能，另外两家没有同款，不要硬套。

#### GPT / Codex 实操

**1. 把多步任务说成目标、约束和必须停下来确认的节点。**  
ChatGPT 可以在对话里使用内置浏览器，处理网页上的查询和整理。涉及付款、发送、删除时，应明确要求它停下来等你确认。它适合代查、代拟，不适合在你看不见的情况下替你提交。

> 帮我比较三个公开的活动报名页，整理成表格：日期、地点、费用、是否还要额外材料。只根据页面上能看到的信息填写。不要提交表单，不要登录，不要付款。信息冲突时两处都列出来。

**2. 用语音和实时画面问眼前的事。**  
ChatGPT 的语音能力已支持边说边看实时画面，适合对着说明书、报错或桌面上的物品问下一步。问完后，再让它把口头结论收成文字清单，方便保存。

> 我把当前画面给你看。请按步骤告诉我下一步该检查什么。每一步只做一件事。看不清的文字直接说看不清，不要猜型号或错误代码。最后把步骤写成可复制的清单。

**3. 让 Codex 安排稍后继续的重复工作。**  
Codex 的自动化可以在之后醒来，继续一条已经有上下文的任务，适合「明天再核对一次差异」「每周整理一次待审事项」。第一次仍应人工看结果，确认它没有越权修改。

> 请把这项检查安排为之后再次执行：核对 docs/ 里的待办是否都有负责人。只报告，不修改文件。如果发现没有负责人的条目，列出来等我决定。

#### DeepSeek / DSH 实操

**1. 用定时提醒做固定节奏的整理。**  
DSH 的 Web profile 带有定时提醒。可以在对话里请它创建、查看、暂停或删除提醒，并指定时区、重复规则，以及结果送到当前对话还是新对话。被委派的子智能体不能改提醒。

> 请创建一个提醒：每个工作日 09:00，时区 Asia/Shanghai，名称「晨间待办」。指令是：阅读工作区 todo.md，列出今天到期和已经逾期的事项，不要修改文件。投递到每次新建的对话。创建后告诉我频率是不是「每个工作日」，而不是「仅一次」。

**2. 桌面或浏览器上的多步操作，先授权再执行。**  
DSH 的自动电脑操作可在 macOS 和 Windows 上，按窗口内容点击、输入和滚动。它只能操作你允许的应用。适合没有现成接口、但步骤固定的桌面整理。涉及发送和付款时，要求它停在确认前。

> 只在我已经允许的应用里操作。打开本地的待办文档，把未完成事项抄到一份新清单。不要发送消息，不要提交网页表单。每完成一个应用内的步骤，用一句话说明你看到了什么。

**3. 跨会话交接，而不是把所有步骤塞进一段对话。**  
DSH 支持在会话之间发送文本消息。可以把「收集材料」和「汇总」分成两个会话，但自动来回回复会反复消耗额度，只在你明确要求时使用。

> 请把这份材料清单发给负责汇总的会话，内容只包括文件名和待确认问题。不要要求对方自动回复，也不要开始修改文件。

### 第三部分：学习、研究与语言练习（Google 20–26）

**分工建议：** 课堂录音、互动 3D 演示、搜索里的自测和翻译练习，Google 的 Notebook、Canvas 和 Translate 更贴这些入口。需要一份带出处、可以核对的长篇调研时，用 ChatGPT 的深度研究。需要把论文、讲义和笔记放在本地目录里反复对照、摘录和出题时，用 DSH。

#### GPT / Codex 实操

**1. 深度研究适合「要出处」的题目。**  
在工具里选择深度研究，写清题目、读者、时间范围和报告要回答的问题。它可能会先追问，再花一段时间检索并给出带引用的报告。引用仍要自己点开核对，不能直接当结论。

> 我在为一次内部学习准备材料，主题是「小团队如何做代码评审」。请做一份深度研究：近两年公开资料里的常见做法、适用条件和局限。报告分成背景、做法对照、风险、可执行建议四部分。每条关键判断都附来源。不要把厂商宣传语写成效果数据。

**2. 把讲义变成能练的题，而不是再摘要一遍。**  
上传讲义或粘贴笔记，要求按难度出题，并单独给出答案和解析。先自己做，再看解析。

> 根据这份讲义出 8 道题：3 道概念判断、3 道简答、2 道应用。先只给题目。我回答之后，再给答案、对应的讲义段落，以及我错在哪里。不要引入讲义之外的考点，除非单独标明「扩展」。

**3. 语言练习固定纠错规则。**  
让 GPT 当你的对话伙伴，并规定只纠正你指定的错误类型，避免每次反馈标准都不一样。

> 我们用英语练习点餐。你扮演店员，每次只问一个问题。我每说完一句，你先用正确、自然的说法复述，再指出最多两处问题：一处语法，一处用词。不要一次改完整段，也不要改我没说错的地方。

#### DeepSeek / DSH 实操

**1. 把资料目录当成学习仓库。**  
将讲义、论文摘录和自己的笔记放进同一个工作区，让 DSH 按文件对照，而不是只凭记忆回答。要求它引用文件名和段落位置。

> 对照 papers/ 和 notes/ 里的文件，整理一份「概念—出处—我的疑问」表，写入 study/map.md。每一行都写明来自哪个文件。文件之间说法不一致时，并列写出，不要替我选边。

**2. 用子智能体分开「摘录」和「出题」。**  
可以让一个子智能体只负责摘录原文，另一个只根据摘录出题。这样题目不容易悄悄混进原文没有的内容。共享任务板上可以记下谁负责摘录、谁负责出题。

> 请分成两步：先只从指定讲义摘录定义和例子，保存为 study/extract.md；再仅根据这份摘录出 6 道练习题，保存为 study/quiz.md。出题时不要回看摘录以外的内容。两份文件都写明依据。

**3. 语言材料留在本地，方便反复改。**  
把例句、错题和生词表存成文件，每次练习只追加，不覆盖旧记录。适合长期积累，而不是替代发音评分这类专门功能。

> 阅读 study/mistakes.md，按错误类型归类，并各补一个正确例句。新内容追加到文件末尾，保留原来的错句。不要删除历史记录。

### 第四部分：编程、应用构建与本地开源模型（Google 27–33）

**分工建议：** 已经在用 Antigravity、AI Studio 或本机 Gemma 的，可以继续用 Google 这条开发路径。要在仓库里改代码、跑测试、看差异，或把评审意见收回来改，优先 Codex CLI、Codex 应用或云端任务。要把智能体运行时留在自己这边，按插件扩展，并在 DeepSeek 与其他兼容接口之间切换，用 DSH。这一部分是两边差异最大的地方，下面写得更具体。

#### GPT / Codex 实操

**1. 用 AGENTS.md 固定仓库约定。**  
Codex 开始工作前会读取 AGENTS.md。全局约定放在 Codex 主目录，项目约定放在仓库里，离当前目录更近的说明优先。把测试命令、禁止改动的目录和提交前要做的检查写清楚，比在每次对话里重复更稳。

> 先阅读仓库中的 AGENTS.md，再总结你将遵守的约定。然后只修改我指出的函数，补上对应测试，并运行项目已有的测试命令。不要新增依赖。完成后给出差异摘要，以及测试是否通过。

**2. CLI 适合本地小步修改，云端任务适合离开电脑后继续。**  
本地用 Codex CLI 看当前工作树的差异；需要审批的命令按仓库策略确认。较大的重构可以交给云端任务，回来再审阅结果和拉取请求。Codex 应用还可以看多个文件和终端、处理评审评论。无论哪一种，合并前都由人看差异。

> 在当前分支修复这个失败的测试。先说明失败原因，再做最小修改。运行相关测试。不要提交，不要推送。如果需要改测试本身才能通过，先停下来说明原因。

**3. 用 MCP 和插件补上下文，但先分清只读和会改动的操作。**  
Codex 可以连接 MCP 服务器和插件，用来读取文档、议题或设计稿。接入前先列出哪些操作只读取、哪些会写入，并避免把密钥写进提示词。

> 只使用只读方式查看相关文档和议题，整理成实现清单：要改的文件、要补的测试、仍不确定的接口。不要创建、关闭或评论任何议题。

#### DeepSeek / DSH 实操

**1. 在本地工作区里完成「读代码—改代码—跑命令」。**  
用 `npx @deepseek-ai/dsh web` 启动本地 Web UI，选择仓库目录作为工作区。也可以按 profile 使用终端或无界面模式，例如无界面模式直接跑一条任务。智能体会读改文件、运行命令、委派工作并维护计划；权限策略要求审批时会先询问。

> 总结这个仓库的主要目录和启动方式。然后找出测试失败的原因，提出最小修复。在修改前先列出计划。不要安装新的全局依赖，不要改与失败无关的文件。

**2. 子智能体和共享任务板，用来拆开并行的活。**  
DSH 的子智能体负责委派和互相通信；Team 能力让同一棵子智能体树共享任务归属和依赖。适合把「查调用方」「补测试」「写变更说明」分开，再由主会话汇总。并行不等于可以同时改同一个文件，任务里要写清文件边界。

> 把这次修改拆成三项：梳理调用方、补充测试、起草变更说明。三项不要改同一个文件。全部完成后，由你汇总差异，并指出测试结果。任何一项失败就停下来报告，不要自行扩大修改范围。

**3. 插件、MCP、ACP 和模型路由，按需要再加。**  
插件可用 `dsh plugin` 按 profile 管理。实验性的插件索引可以在「发现」里添加你信任的索引源，安装前会要求确认；社区也有 dsh-market 这类插件市场。索引是第三方内容，标题和来源需要自己核对。MCP 可接入记忆或其他工具。ACP 让程序通过标准协议创建、恢复会话、挂载 MCP、选择模型并处理权限提示。模型方面，除了 DeepSeek，还可以添加第三方提供商，或把自建服务、网关配成自定义模型 API。本地模型是否可用，取决于你是否已经在本机提供了兼容接口，而不是 DSH 自带一个离线模型。

> 这次任务只使用当前工作区，不安装新插件。如果需要外部工具，先告诉我工具名称、它会读取什么、会不会写入。模型如果要切换，先说明切换原因，等我确认。

补充边界：官方安全说明写明，DSH 仍是开发者预览，没有经过安全审计，不能当成已经可以放心用于生产的隔离环境。沙箱和审批能降低风险，但不能保证不出错。给它的目录和凭据，应按最小权限准备，并保留备份。

### 第五部分：购物、理财、穿搭与居家生活（Google 34–47）

**分工建议：** 比价提醒、钱包和相册里的个人资料、数字衣橱和虚拟试穿，Google 的购物、Lens 和 Photos 更直接。按预算做取舍、把账单整理成表、比较几份商品说明，用 GPT 很合适。账单和导出的消费记录如果希望留在自己的文件夹里处理，用 DSH，并先去掉账号和卡号。不要把支付密码交给任何助手。

#### GPT / Codex 实操

**1. 先给预算和不能妥协的条件，再让它给候选。**  
适合礼物、家电和日用品。要求它区分「页面上写明的参数」和「它的推断」。

> 预算不超过 300 元，送给一位喜欢喝茶、但不喝浓茶的同事。请给 5 个方向，而不是具体下单链接。每个方向写：为什么合适、可能不合适的原因、需要我再确认的一点。不要假设对方的品牌偏好。

**2. 把消费记录整理成可核对的分类表。**  
上传已脱敏的账单导出，要求按类别汇总，并标出重复扣款和看不懂的商户名。

> 这是一份已去掉卡号和账号的消费记录。请按餐饮、交通、订阅、购物、其他分类，计算各类合计。找出同一商户、相近金额、日期接近的疑似重复项。不要修改原始金额。无法判断的商户单独列出。

**3. 穿搭和房间布置，用文字方案代替虚拟试穿。**  
ChatGPT 可以生成和修改图片，也支持用草图或在图上标注来说明想改哪里。它可以给搭配建议和效果示意，但不能代替真实试穿，也不能保证尺码合适。

> 根据我描述的三件已有衣服，给出两套日常搭配。每套说明颜色如何呼应、适合什么场合。如果要配示意图，请标明这是示意，不是试穿结果。不要建议我必须新买某件商品。

#### DeepSeek / DSH 实操

**1. 在本地目录里对账，原始文件只读。**  
把脱敏后的 CSV 放进工作区，要求输出汇总，不覆盖原文件。

> 读取 bills/2026-11.csv，按类别汇总金额，写入 out/2026-11-summary.md。不要修改原始 CSV。金额对不上时，列出差异行号，不要自行改数。

**2. 订阅和重复支出，用固定规则检查。**  
把「同一商户连续出现」「名称里含会员或订阅」写成检查规则，每月重复跑。

> 按 rules/subscription.md 检查 bills/ 里的记录，列出可能仍在扣费的订阅。每条写明商户、最近日期和金额。不确定的标成「待人工确认」。不要登录任何网站。

**3. 居家清单可以做，设备控制不要默认交给它。**  
采购清单、收纳分类、剩菜怎么搭配，都可以在本地文件里完成。智能音箱上的连续对话、健康教练这类能力，不属于 DSH 的对应功能。若要用电脑操作去点网页，仍须逐个应用授权，并且停在下单之前。

> 根据 kitchen/inventory.md 里现有的食材，给出两顿饭的做法。只用清单上有的材料，缺少的调料单独列出。不要生成购物下单步骤。

### 第六部分：旅行规划、导航与出行（Google 48–55）

**分工建议：** 机票价格跟踪、地图上的地点列表、驾车或步行时的逐步导航，继续用 Google Flights、Maps 和 Ask Maps。把零散想法收成按天排列的行程，用 GPT。把确认单、预算表和行程草稿放在本地文件夹里反复改，用 DSH。智能眼镜上的耳边翻译和导航，另外两家没有对应的穿戴设备能力。

#### GPT / Codex 实操

**1. 先固定天数、预算和节奏，再排行程。**  
要求按天输出，并区分已确认的预订和仍待决定的项目。

> 四天三晚，两名成人，总预算固定。节奏不要太满，每天最多两个主要安排。请按天列出上午、下午、晚上，并单列交通和餐饮的预算上限。没有核实的开放时间和票价，标成「出发前核对」。不要编造具体价格。

**2. 比较出行方式时，把比较维度写死。**  
时间、费用、换乘次数和是否适合带行李，比一句「哪个更好」更有用。

> 比较高铁、飞机和长途汽车这三种方式。只比较：大致耗时、费用区间、换乘、行李是否方便。费用如果不是我提供的，就写「需查询」，不要填写具体票价。最后用一段话说明各自更适合什么情况。

**3. 出发前做一份核对清单。**  
把证件、预订确认、天气相关的衣物和需要提前预约的项目列出来。

> 根据这份行程，生成出发前核对清单，分成证件与预订、交通、住宿、随身物品。已经在行程里确认的项目打勾，其余留空。不要添加行程里没有的城市。

#### DeepSeek / DSH 实操

**1. 行程、预算和确认单分文件保存。**  
工作区里分别放 itinerary、budget 和 bookings，修改时要求说明改了哪一份。

> 阅读 trip/ 目录。把行程按天重排到 trip/itinerary.md，把预算汇总到 trip/budget.md。预订确认里的订单号如果还在，先替换成「已隐藏」再写入摘要。不要删除原始确认单。

**2. 用提醒做出发前检查，而不是做实时导航。**  
可以设一个出发前一天的提醒，检查清单是否还有空项。它不能替代地图导航。

> 创建一个仅一次的提醒：出发前一天 20:00，时区 Asia/Shanghai。指令是：阅读 trip/checklist.md，列出仍未勾选的项目，不要修改文件。

**3. 多段行程可以拆给子智能体核对，但结论要回到一份文件。**  
一段查交通衔接，一段查预算是否超支，主会话合并冲突。

> 分别核对交通衔接和每日预算。不要改原始文件。把冲突写进 trip/review.md：哪一天、冲突是什么、需要我决定什么。

### 第七部分：照片、视频与图像创作（Google 56–61）

**分工建议：** 相册里的视频重混、按节拍成片、年度回顾，以及只改画面局部，Google Photos 和 Nano Banana 是原文对应的入口。要生成或按说明修改一张图，ChatGPT Images 和 Codex 里的图像能力可以直接用。要把一批图片按文件名、尺寸和说明文字整理进项目目录，用 DSH；真正的剪辑和修图，仍交给专门的图像或视频工具，DSH 负责调度文件和记录步骤。

#### GPT / Codex 实操

**1. 生成图片时写清主体、用途和不能出现的内容。**  
ChatGPT Images 2.5 可用于生成和多轮修改，并支持草图参考、模板，以及在图上直接标注修改位置。Codex 也可以在同一工作流里生成图像，用来做界面示意或概念图。

> 生成一张横版示意图，用于介绍「把笔记整理成清单」这个步骤。画面只要桌面、笔记本和三张卡片，不要出现文字、标志或真实人物。风格简洁，留出右侧空白。

**2. 修改时一次只改一处。**  
多轮编辑更容易保住原来的主体。先说明必须保留什么，再说明要改什么。

> 保留人物的姿势、衣服和背景。只把画面左侧的杯子改成透明玻璃杯。不要改变光线方向，不要添加文字。

**3. 视频脚本和分镜可以先写成表，再交给剪辑工具。**  
GPT 适合写旁白、镜头顺序和字幕，不适合被说成已经完成了相册里的自动成片。

> 把这段 30 秒的介绍写成 6 个镜头。每个镜头写：画面、旁白、字幕、大约秒数。旁白口语化。不要声称已经生成视频文件。

#### DeepSeek / DSH 实操

**1. 先盘点素材，再决定怎么做。**  
让它列出目录中的图片和视频、尺寸或文件名规律，以及缺了说明的文件。

> 列出 media/ 里的文件，按图片和视频分开。记录文件名、修改时间，以及是否已有同名说明。结果写入 media/inventory.md。不要移动、压缩或删除任何素材。

**2. 批量改名和配文，先出方案再执行。**  
涉及覆盖文件时，要求先给出对照表。

> 根据 media/inventory.md，提出一套新的文件名，规则是「日期-序号-简述」。先只输出对照表到 media/rename-plan.md，等我确认后再改名。不要覆盖已有文件。

**3. 需要看图时，确认当前模型接受图片输入。**  
DSH 可以为支持图片的模型打开图片输入。不能看图的模型，不要让它描述画面内容。桌面修图软件如果要被自动操作，也只能在你授权的应用里进行。

> 如果当前模型可以查看图片，请描述这张图的主体和明显瑕疵，不要猜测拍摄地点。如果不能查看图片，直接说明，不要根据文件名编造画面内容。

### 第八部分：家庭守护、反诈与账号安全（Google 62–70）

**分工建议：** 家长控制、通行密钥、广告来源说明、来电筛选和账户恢复联系人，应在对应的系统设置和账户页面里完成，不要让聊天助手代替你改安全设置。GPT 适合帮你读懂一条可疑短信、列出核对步骤，并提醒你不要点链接。DSH 适合在本地对日志和导出文件做脱敏、检查权限清单，并且默认只读。任何助手给出的「这是诈骗」或「这是安全的」，都只是辅助判断。

#### GPT / Codex 实操

**1. 可疑短信和来电，先拆开话术，再决定是否核实。**  
把短信内容贴进去之前，去掉验证码、卡号和身份证号。要求它指出催促、索要验证码、要求转账或下载不明应用等信号，并给出通过官方渠道自行核实的步骤。

> 下面是一条已去掉验证码和个人号码的短信。请指出其中可疑的说法，例如催促、索要验证码、要求转账或点击链接。给出三条我可以自己完成的核实步骤，核实途径应是我本来就在用的官方应用或官方电话，而不是短信里的链接。不要让我回复验证码。

**2. 账号权限检查，做成清单而不是代操作。**  
让它根据你导出的授权列表，标出长期不用、权限过大的第三方应用。撤销授权仍由你在账户页面完成。

> 这是一份第三方应用授权清单，已去掉邮箱地址。请按「仍在使用、长期未用、权限看起来过大」分类。对每一项写一句为什么这样分。不要建议我关闭所有授权，也不要索要密码。

**3. 家庭使用规则，写成家人能看懂的约定。**  
屏幕时间、夜间停用和下载限制，最终仍在设备设置里由监护人设定。GPT 可以帮忙把规则写清楚。

> 帮我起草一份家庭屏幕使用约定，包括工作日时长、夜间停用时段、下载前要先询问。语气平等，适合和孩子一起看。不要写成惩罚条款。

#### DeepSeek / DSH 实操

**1. 先脱敏，再分析。**  
在工作区放一份脱敏规则，要求先替换手机号、邮箱、密钥形态的字符串，再做摘要。原始文件保持只读。

> 阅读 inbox/ 中的文本。先按 rules/redact.md 把手机号、邮箱、证件号和看起来像密钥的字符串替换成占位符，结果写到 out/redacted/。不要修改原文件。然后只基于脱敏后的文本做摘要。

**2. 权限最小化：只读、限定目录、先看命令。**  
处理安全相关材料时，使用只读权限，不要把整个用户目录交给它。官方安全说明建议使用所需的最小权限，优先可丢弃的环境，并在允许运行前检查插件、配置和它提出的命令。

> 以只读方式检查 security/permissions.md。列出权限过大的条目和原因。不要执行修改权限的命令，不要访问这个目录以外的文件。如果你认为必须运行命令，先把命令原文给我看。

**3. 留意会话日志上传和第三方插件。**  
DSH 的说明写到：即使当前对话使用本地或第三方模型，生成标题的请求仍可能发给 DeepSeek；「在使用官方模型 API 时上传 Session Log」默认开启。处理敏感材料前，到「设置 → 通用设置 → 数据管理」检查并按需关闭。插件索引和社区市场里的插件来自第三方，安装前核对其来源，不要因为名称像官方就直接安装。

> 在开始之前，先告诉我这次任务会读取哪些文件、会不会运行命令、会不会访问网络。不要安装插件。如果任务需要把内容发给模型以外的服务，先停下来说明。

### 结语：一张可以带走的分工纸条

- **Google Gemini：** 事情已经发生在搜索、邮件、文档、表格、地图、相册或 Android 设置里时，优先留在原处完成。
- **GPT / Codex：** 需要把材料写成文档、表格、幻灯片或图片，或者在代码仓库里小步修改、评审和延续任务时，优先使用。涉及提交、付款和发送，要求它停下来确认。
- **DeepSeek / DSH：** 需要在自己的目录里批量处理文件、运行命令、拆分子智能体，或在不同模型接口之间切换时，优先使用。它仍是开发者预览，权限、备份、插件来源和会话日志上传都要自己把关。

对照阅读时，可以用 Google 原文的条目编号回到对应场景：办公 1–9，助手 10–19，学习 20–26，编程 27–33，生活 34–47，出行 48–55，影像 56–61，安全 62–70。这份补充不替代原文，只补上另外两大生态里可以照着做的路径。

---

## 附录 B：GPT / Codex 与 DeepSeek / DSH 对照分组文案

### 第 4 组（B1）

对应图片：01-封面.png、02-办公协作.png、03-助手代办.png

正文字数：496 字（不含标题和标签，不计空白）

标题：同一件事，GPT和DeepSeek怎么做

正文：

同样的活，换成 GPT / Codex 或 DeepSeek / DSH 怎么做？这套对照卡片按 8 大场景补齐。这一组是分工封面、办公协作和助手代办。

封面先给分工：
1. Google Gemini：搜索、邮件、文档、地图里的事，优先留在原来的入口。
2. GPT / Codex：把材料收成文档、表格、幻灯片，以及仓库里的小步修改。
3. DeepSeek / DSH：在自己的目录里处理文件、跑命令、拆子智能体。

办公协作对照：
1. GPT 把成果笔记、目标职位和旧稿放进同一个项目。写简历要点时，笔记里没有的不要补。
2. 纪要先写决定，再写待办；没写负责人和日期的，标成待确认。
3. 可以在本地合并多份文档或表格，原文件不动。
4. DSH 先选定本地目录，再开始会话，需审批的操作会先问你。
5. 周报栏目写进模板，缺的栏目留空并标注原文未提供。

助手代办对照，重点是规定在哪一步停下来：
1. GPT 可以做查询和整理，但付款、发送、删除前必须停下来。
2. Codex 的自动化可以之后醒来，第一次结果仍要人工看。
3. DSH 的定时提醒可指定时区，比如每个工作日 09:00 列出到期待办。
4. 电脑操作只能在你允许的应用里进行。

三者可以串起来用，不必只选一个。

#AI技巧 #GPT #Codex #DeepSeek #DSH #提示词 #AI办公

---

### 第 5 组（B2）

对应图片：04-学习研究.png、05-开发模型.png、06-生活消费.png

正文字数：496 字（不含标题和标签，不计空白）

标题：学习编程记账对照GPT与DeepSeek

正文：

第二组是学习研究、编程与本地模型、生活消费，写清楚各自适合哪一步。

学习研究：
1. GPT 做深度研究时，先写清题目、读者和时间范围，引用仍要自己点开核对。
2. 讲义出题时先只给题目，回答之后再给答案和错因。
3. 语言练习固定纠错规则，每次最多改两处。
4. DSH 把讲义、摘录和笔记放在同一工作区，回答要写明来自哪个文件。
5. 一个子智能体只摘录，另一个只根据摘录出题。错题只追加不覆盖。

编程与本地模型：
1. 开工前先写清测试命令和禁改目录，作为固定约定。
2. 本地用 CLI 小步改，较大任务可交云端，合并前都由人看差异。
3. 接入 MCP 前，先分清哪些操作只读取、哪些会写入。
4. DSH 并行时写清文件边界，不要同时改同一个文件。
5. 插件索引是第三方内容，安装前核对来源。DSH 仍是开发者预览。

生活消费：
1. 礼物和日用品先给预算和不能妥协的条件，不要让它直接下单。
2. 消费记录只用已脱敏的导出，上传前去掉卡号和账号。
3. 搭配建议可以给文字方案或示意图，但不能代替真实试穿。
4. DSH 本地对账时原文件只读，汇总写到新文件。

比价提醒和虚拟试穿更适合 Google，按预算取舍用 GPT，记录想留在自己文件夹里处理就用 DSH。

#AI技巧 #GPT #Codex #DeepSeek #DSH #AI编程 #学习方法

---

### 第 6 组（B3）

对应图片：07-旅行出行.png、08-影像创作.png、09-安全守护.png

正文字数：499 字（不含标题和标签，不计空白）

标题：出行、整理素材、防骗：对照卡片收尾

正文：

最后一组是旅行出行、影像创作和家庭与账号安全。没有同款的，就做规划、核对和整理。

旅行出行：
1. GPT 排行程时先固定天数、预算和节奏，按天输出，未核实的票价标成出发前核对。
2. 比较出行方式时写死维度：时间、费用、换乘和行李。没有提供的费用写需查询。
3. DSH 把行程、预算、确认单分成三份文件，订单号先替换成已隐藏。
4. 提醒可以在出发前一天列出未勾选项，但它不能替代地图导航。

影像创作：
1. 可以生成图片并多轮修改，也支持草图和在图上标注。
2. 修改时一次只改一处，先说明必须保留什么，再说明要改什么。
3. 可以先写分镜，每个镜头写画面、旁白、字幕和大约秒数。
4. DSH 先盘点素材，不改原文件；批量改名先出对照表，确认前不覆盖。
5. 不能看图的模型，不要根据文件名编造画面。

家庭与账号安全：
1. 可疑短信贴出前去掉验证码和号码，让 GPT 指出催促、索要验证码等信号。
2. 授权按仍在使用、长期未用、权限过大分类，撤销由你完成。
3. DSH 先脱敏再分析，原始文件保持只读；运行前检查它提出的命令。
4. 官方模型接口的会话日志上传默认开启，敏感材料前先检查。

家长控制、通行密钥和恢复联系人，最终还是在对应设置里由你自己完成。

#AI技巧 #GPT #Codex #DeepSeek #DSH #账号安全 #反诈
