---
title: UAT Web SaaS 空主机验收闭环
description: 事件记录：Toolkit 运行 37397087620，父运行 37396670526，版本 daily-build-2026.10.06-r2，目标 web-saas-uat
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - architecture
---

# UAT Web SaaS 空主机验收闭环

事件：Toolkit 运行 37397087620，父运行 37396670526，版本 `daily-build-2026.10.06-r2`，目标 `web-saas-uat`。

部署前基线 37396779666 捕获到状态为 `absent`。PostgreSQL 正在运行，但仅存在默认的 `postgres` 数据库。Accounts/Billing 无法以 `account_user` 认证。只读探针正确拒绝了该状态；仅靠等待无法创建数据库。显式 `selfhost_init` 是一项仅限 UAT 的独立操作（面向所选 UAT Web SaaS 主机的 `operation=deploy+init`），带有防止误操作非空数据库的门禁，并非普通部署的副作用或遗留数据导入。

Playbooks 负责账号初始化与有界的、标签匹配的服务探测。IaC Modules 负责 UAT Cloudflare 对账，包括从混合 CMDB 元数据中选择主机对象。Toolkit 固定这些归属方、关联精确子运行，并在 DNS 发布前要求 Web SaaS 验收通过。GitOps 保留期望拓扑与不可变服务标签；不提交任何运行时 CMDB。

原始 DNS 补丁 PR #1312 未能通过冻结的 Toolkit 执行门禁。其替代方案确立了 IaC 云厂商归属方、切换了调用方、验证了 UAT，然后删除了未使用的遗留执行器及测试。请勿为了就地修复执行器而更新冻结校验和。

## 关联的 UAT 证据

- Toolkit 调用方：`bea4820f407cdc41ba6d9a1c18411d5b6479a78b`（PR #1313）。
- Playbooks 归属方：`7d660cdb4066e2a4cf3fed68bccafea939771e64`（PR #577）。
- IaC DNS 归属方：`ed299ac0cbf0d7f3c355b36f2ecbed794ceebd7f`（PR #396）。
- 发布版本：`daily-build-2026.10.06-r2`；环境 `uat`；目标 `web-saas-uat`。
- 父运行 [37399874543](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37399874543)：精确基线子运行 [37399972538](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37399972538) 捕获到 `absent`，初始化子运行 [37400271339](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37400271339) 成功，有界只读探针子运行 [37400528913](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37400528913) 成功。IaC DNS 发布在主机验收通过后成功。

公网验证暴露了第三个缺口：GitOps 声明了 SSH 访问但遗漏了 Caddy 的公网 TCP 端口。GitOps PR #389 仅添加了 `[80, 443]`，合并 commit 为 `cd6f28be2fa416f86fa124150df062f4b9d9595e`。[Plan 37406125053](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37406125053) 确认 `1 add / 0 change / 0 destroy`；[infra apply 37406218452](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37406218452) 成功。外部 HTTPS 现已返回 Console Selfhost `200` 与 Bridge ping `401`。父运行 attempt 2 仅重跑了失败的公网验证并以整体 `success` 完成，保留了成功的空主机初始化与子运行回执。该 job 按路由/认证契约验证了两个 Console 根路径 `200`、规范 Accounts 根路径 `404` 以及 Bridge ping `401`。

## 遗留代码退役与范围

在线运行的归属方 DNS 路由允许删除旧的 Toolkit 对账器及其两项执行测试。其余调用方检查会断言不可变的 IaC 固定版本、要求 DNS 前完成主机验收，并拒绝恢复旧执行器。由于对应文件已删除，冻结清单条目也已移除；其他冻结校验和保持不变。归属扫描器现报告剩余 14 个遗留候选项，较最初的 15 项基线减少 1 项。

这证明了空 UAT 数据库的首次部署与端点就绪。它不证明历史订阅留存、备份/恢复演练或 PROD 晋级资格。未执行任何遗留导入或生产操作。
