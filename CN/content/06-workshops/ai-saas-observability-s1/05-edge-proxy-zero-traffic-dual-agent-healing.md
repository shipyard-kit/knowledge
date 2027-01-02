---
title: "AI-SaaS 可观测首季 05：分布式边缘节点计量断流与双 Agent 协同自愈实战"
description: "复盘分布式边缘节点出现“业务可用但计量归零（0 B）”假健康故障的完整排查：由观测云 agent.guance.com 只读故障专家 0 条手工 SSH 穿透 6 台节点锁定 Vector 8686 断链并生成 HANDOFF.md，再由 Antigravity 通过 Playbook 重构与 13 项契约测试完成全网 GitOps 自动收敛。"
date: 2026-11-30
author: 潘海涛
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-05-edge-dual-agent-healing.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
categories:
  - 工作坊
tags:
  - workshop
  - ai-saas-observability
  - ai-agents
  - observability
  - ansible
  - self-healing
---

## 一、故障现场：业务正常，计费大盘为何归零？

对于多区域部署的独立 SaaS 而言，实时流量计量不仅关系计费准确性，更直接决定异常突发的熔断能力。某日清晨巡检后台时，控制台实时流量卡片连续数小时停留在 **0 B**：

![故障现场：控制台实时流量骤降为 0 B](/content/06-workshops/ai-saas-observability-s1/assets/w05-01-incident-zero-traffic.png)

此时代理转发与网络延迟完全正常，呈现出典型的**“业务可用、计量失明”幽灵断流**。在传统运维模式下，独立开发者需要逐台 SSH 登录 6 台分布在不同区域的节点检查进程与日志；而在双 Agent 协同范式下，我们用“前线只读取证 + 后方代码治理”完成了全自动闭环。

## 二、前线探查：`agent.guance.com` 故障专家的只读审计

面对 6 台生产节点，全程 **0 条手工 SSH 命令**——我们为 **`agent.guance.com` 故障响应专家**配置只读审计账号 `auditor` 与专用私钥 `/run/id_ed25519`，授权其自主穿透排查。

![前线感知：观测云 Agent 工作台自主穿透诊断](/content/06-workshops/ai-saas-observability-s1/assets/w05-02-guance-obs-agent-investigation.png)

Agent 沿 `Xray (:10086) -> Exporter (:8080) -> Vector (:8686) -> Billing` 采集链路逐级下钻，在数分钟内输出了完整证据链：

![核心结论：故障响应专家穿透证据链](/content/06-workshops/ai-saas-observability-s1/assets/w05-02b-guance-agent-core-findings.jpg)

1. **「全网 0 B」本质是前端差分退化**：实时流量由相邻快照差值计算，断链后无新快照写入导致差分为 0。反证：东京节点实际跑出 **14.57 GB**，面板同样显示 0 B；
2. **锁定根因节点 `ph-edge.example.com`**：Vector 重启后 systemd 显示 `active`，但因配置缺失未监听 `8686` 端口，导致 Exporter 24 小时内被拒 **522 次**——典型的“服务 active ≠ 链路可用”假健康；
3. **顺带暴露连锁盲区**：捕获第二 Xray 实例异常与节点批量重启导致的计数归零问题。

取证完成后，观测 Agent 自动输出标准化 `HANDOFF.md` 报告交接给后方代码治理 Agent。

## 三、后方治理：Antigravity 契约根治与全网收敛

线上故障处置最忌“登录服务器手工改配置文件”。接棒的 **Antigravity** Code Agent 不直接改线上机器，而是基于 `HANDOFF.md` 在代码仓库中彻底根治：

![后方行动：Antigravity 代码治理与验收矩阵](/content/06-workshops/ai-saas-observability-s1/assets/w05-03-antigravity-code-fix-and-audit.jpg)

- **消除硬编码**：重构 Playbook 动态合并节点多域名，杜绝配置下发覆盖自定义项；
- **自适应探测**：为 Vector 增补快照探测逻辑，无缝保留现有 `8686` 监听与凭据；
- **OS 级统一收敛**：`ansible-pull` 在操作系统层同时兼容**非容器（轻量裸机）**与**容器（K8s）**节点，废除碎片化旧定时器，统一由 `pull_convergence.yml` 单原子收敛：
  1. `pull_gitops_declaration.yml`：自动补齐 `/etc/ansible-pull/` 目录与拓扑环境；
  2. `pull_flux_controller_limits.yml`：在无 `kubectl` 的轻量裸机安全跳过（告别旧版 `rc=2` 报错），在容器节点收敛资源边界；
  3. `pull_observability_agent.yml`：收敛 Exporter 与 Vector 配置，去除冗余重复调用；
  4. 全网清理旧服务残留与 systemd 缓存，根除假健康；
- **契约测试全绿**：本地通过 **13 项单元契约测试**后推送至 GitOps 主干。

## 四、秒级自愈：全链路计量恢复

变更合入主干后，各节点通过定时自愈机制完成对齐。故障节点上的 `8686` 监听随即恢复，Exporter 报错清零：

![自愈重生：控制台实时流量面板恢复跳动](/content/06-workshops/ai-saas-observability-s1/assets/w05-04-recovered-traffic-dashboard.jpg)

刷新后台面板，最近 1 小时 **19.75 MB**、24 小时 **21.23 MB** 实时跳动，全网流量计量与计费链路无损恢复。

## 五、双 Agent 运维分工小结

回顾这次实战，真正降低独立开发者心智负担的是清晰的角色边界：

- **前线感知（`agent.guance.com`）**：只读权限自动化穿透多节点，分钟级输出可验证证据与标准 `HANDOFF.md`；
- **后方治理（Antigravity）**：接管上下文做代码级修复、跑通契约测试，再交由 GitOps 全网收敛。

**让数据说话，让 AI 感知，让人决策，让 Agent 行动。**
