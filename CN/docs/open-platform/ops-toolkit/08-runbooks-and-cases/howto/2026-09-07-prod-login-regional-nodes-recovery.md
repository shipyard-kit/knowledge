---
title: PROD 登录与区域节点恢复 — 2026-09-07
description: 规范 Console DNS 校验现按环境选择主机名。UAT/SIT 要求各自的 CNAME；PROD 保留其 Worker 自定义域名要求。
entity: open-platform
doc_type: runbook
lang: zh
status: published
tags:
  - open-platform
  - architecture
  - runbook
---

# PROD 登录与区域节点恢复 — 2026-09-07

## 证据与边界

| 现象 | 已验证证据 | 结论 |
| --- | --- | --- |
| 每日发布失败 | 每日运行 `34050510028` 调度了 Serverless 运行 `34050718684`；其校验在部署前拒绝了规范 Console CNAME。UAT 清单声明 `console-uat.onwalk.net`，而校验器即便在非 PROD 环境下也去查询 `console.svc.plus`。 | 已确认为每日 UAT 门禁中的环境硬编码回归；并非 PROD 运行时故障。 |
| US 节点缺失 | Selfhost 运行 `34036295720`、job `101495141164` 等待 `admin@35.170.67.199` 超时。US 节点的引导、服务部署与后续检查均未执行。 | US 部署未完成。仅凭超时本身无法区分 Spot 容量过期、CMDB 陈旧、安全组、路由还是 SSH 认证问题。 |
| Serverless 登录跳回登录页 | 路由器将 `/api/auth/login` 与 `/api/auth/session` 发往 Accounts API_AUTH。Accounts 源码包含会话 cookie 处理；Portal SSR 构建排除了 API 路由。 | 仅绕过 Portal BFF 并不能证明登录失败。将这些路由重定向到当前 SSR 构建会有返回 404 的风险。 |
| CLI 探测返回 HTML 质询 | 来自调试机器的未认证探测收到了 Cloudflare 质询响应。 | 这无法确定已认证用户的浏览器收到什么响应。不要仅凭此证据全局禁用 WAF。 |
| Console 缺少两个区域 | US 引导失败；尚未捕获真实的已认证节点 API 载荷。 | 既未确认双节点可用性，也未确认属于纯前端渲染缺陷。 |

## 已实施修复

规范 Console DNS 校验现按环境选择主机名。UAT/SIT 要求各自的 CNAME；PROD 保留其 Worker 自定义域名要求（Console 别名存在，且无相互冲突的规范 CNAME）。回归测试会拒绝缺失/错误目标以及跨环境记录，并在 PR CI 中运行。

## 剩余诊断与修复计划

1. 捕获一次真实的浏览器登录事务以及紧随其后的会话请求。仅记录状态码、内容类型、路由/上游响应头与 cookie 属性；绝不记录密码、token 或 cookie 值。检查浏览器是否接受该会话 cookie，并在 `/panel` 与 `/api/auth/session` 请求中携带它。
2. 关联 frontend-router、edge auth gateway 与 Accounts 之间的请求 ID。验证当前生效的部署 SHA 与运行时模式。登录与会话必须使用同一生产 Accounts 会话存储；不要仅凭本地 YAML 或 DNS 推断线上状态。
3. 区分认证拒绝（401/无效会话）、授权拒绝（403）与依赖故障（5xx/质询 HTML）。Portal 的会话 BFF 目前在上游失败时会清除其 cookie，但仅当该 BFF 实际处于线上请求路径上时，这才能解释观察到的循环。
4. 从当前 Terraform/CMDB 与 AWS API 解析 US 实例，检查生命周期、存活时间、公网 IP、SSH 用户与安全组。一小时有效期的 Spot 节点可能在部署前已过期。不要在缺乏证据的情况下盲目重试历史 IP 或拉长超时时间。保留东京节点，且不要修改遗留节点。
5. US 服务启动后，在 Console 所使用的同一 PROD Accounts 后端中验证动态注册：独立的节点 ID、东京/US 区域、健康心跳以及正确的订阅端点。不要在 UI 中伪造节点。

## 发布与验收

- 将通过测试的修复合并至 `main`，按 Asia/Shanghai 发布日期生成下一个未使用的 `uat-daily-build-YYYY.MM.DD-rN`，并等待必需门禁通过。将该精确的不可变引用晋级为下一个未使用的 `vYYYY.MM.DD-rN`；绝不移动既有标签。
- 本次核心恢复发布设置 `skip_stripe_catalog=true`，同时保留其他所有强制门禁。
- 仅当真实浏览器登录在刷新后仍保持有效、两个区域节点均出现在已认证 API 中，且两者均承载真实用户流量时，才宣告验收通过。仅靠 Grafana API 探测流量不构成验收。
- 独立检查计费链路：`Xray → Exporter snapshot → Vector → Billing → PostgreSQL → Accounts API → Portal`。排除内部 API 探测，对比按用户的增量与时间戳新鲜度。
- 如需回滚，通过上一版不可变发布回退。不要将删除数据库、共享 Terraform 状态或东京基础设施作为登录恢复的一部分。

## 本地验证

```sh
python3 -m unittest discover -s scripts/serverless_uat -p 'test_console_dns_validation.py'
# DNS and endpoint acceptance is a Playbooks postsetup role responsibility.
git diff --check
```

本文档将已验证原因与剩余假设区分开来；它不是宣告 PROD 恢复已完成的声明。
