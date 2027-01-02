---
title: 线上环境业务系统拓扑总览（Caddy）
description: 通过直连 root@install.svc.plus 并反向梳理 /etc/caddy/conf.d/*.caddy 下的实际配置，结合最新领域驱动安全架构整理生产环境三大核心域拓扑。
entity: open-platform
doc_type: runbook
lang: zh
status: published
tags:
  - open-platform
  - architecture
  - runbook
---

# 线上环境业务系统拓扑总览（Caddy）

通过直连 `root@install.svc.plus` 并反向梳理 `/etc/caddy/conf.d/*.caddy` 下的实际配置，同时结合我们最新的领域驱动安全架构，生产环境的业务系统已映射为三个核心领域。所有服务现均严格绑定至本地回环（`127.0.0.1`），有状态服务通过最小权限专用用户账号连接隔离的 PostgreSQL 数据库。

## 1. AI Workspace 领域
聚焦于核心 AI 与工作流代理服务。

| 业务系统 | 暴露域名 | 内部代理目标（Upstream） | 说明 |
| :--- | :--- | :--- | :--- |
| API Gateway | `apigateway.svc.plus` | `127.0.0.1:9080` | 通用 API 网关 |
| LiteLLM (API) | `api.svc.plus` | `127.0.0.1:4000` | 统一模型路由与 OpenAI/Anthropic 路径兼容层 |
| LiteLLM (UI) | `litellm.svc.plus` | `127.0.0.1:4000` | LiteLLM 管理后台 / 仪表盘 |
| OpenClaw (Bot) | `openclaw.svc.plus` | `127.0.0.1:18789` | 聊天机器人后端服务（无状态，通过 API 连接 QMD） |
| RAG / QMD | `rag-server.svc.plus`<br>`rag-server-contabo-*.svc.plus` | `127.0.0.1:18084` | 检索增强生成后端（已启用 pgvector） |
| XWorkmate Bridge | `xworkmate-bridge.svc.plus` | `127.0.0.1:8787` | 工作流桥接服务，启用严格的 Bearer Token 认证 |
| Hermes | `hermes.svc.plus` | `127.0.0.1:18180` | 消息通知网关 |

### 1.1 内部 Agent Skills 与插件
维护于线上节点目录 `/opt/agent.svc.plus/skills` 下，是供 AI Workspace 中的 Agent 工作流挂载与执行的内置能力集中仓库：

| Skill / 插件名称 | 物理路径 | 说明与核心用途 |
| :--- | :--- | :--- |
| **Git Conventional Commits** | `git.conventional-commits.v1.md` | 强制执行并生成标准 Git 约定式提交的 Skill |
| **Git Commit Check** | `git.commit-check.v1.md` | 提交前代码质量与合规性校验检查 |
| **Secret Incident Response** | `git.secret-incident-response.v1.md` | 针对凭据泄露的自动化事件响应与缓解工作流 |
| **Release Branch Policy** | `release-branch-policy/` | 复合型发布流水线 Skill，包括分支规则集强制执行（`apply_ruleset.sh`）、发布清单生成与多仓库同步脚本 |

## 2. Web SaaS 领域
包含面向用户的前端、账号计费流程以及网络加速池。

| 业务系统 | 暴露域名 | 内部代理目标（Upstream） | 说明 |
| :--- | :--- | :--- | :--- |
| Console | `console.svc.plus` | `127.0.0.1:3000` | AI Workspace 主控制台（连接 Accounts、billing、xworkmate-bridge） |
| Accounts | `accounts.svc.plus` | `127.0.0.1:18081` | 统一账号管理服务 |
| Billing | `billing.svc.plus` | *（集群内部路由）* | 计费与支付网关 |
| Install Scripts | `install.svc.plus` | `302 Redir -> Github` | 基于 curl 的一键安装脚本短链分发 |
| Ebook | `ebook.svc.plus` | 静态文件 | 现代 IT 史电子书（`/opt/modern-it-history/current`） |
| Docs | `docs.svc.plus`<br>`docs-contabo-*.svc.plus` | `127.0.0.1:18083` | 系统帮助文档 |
| JP XHTTP / Xray | `jp-xhttp.svc.plus` | `/dev/shm/xray.sock` | 跨境网络代理隧道与加速池 |
| ~~Accounts (Preview)~~ | ~~`accounts-preview...`~~ | ~~`127.0.0.1:28081`~~ | ⚠️ **【计划废弃】** 测试环境 |

## 3. Open Platform Infra 领域
提供通用基础设施、IAM 与可观测性技术栈。

| 业务系统 | 暴露域名 | 内部代理目标（Upstream） | 说明 |
| :--- | :--- | :--- | :--- |
| Vault | `vault.svc.plus` | `127.0.0.1:8200` | 统一凭据与密钥持久化（生产模式，已剥离 Root token） |
| Zitadel (IAM) | `iam.svc.plus` | `127.0.0.1:19080/19081` | IAM 全局 SSO（API 与 UI） |
| Gitea | `gitea.svc.plus` | `localhost:3001` | 私有 Git 代码托管平台 |
| PostgreSQL Tunnel | `postgresql-contabo...` | 静态 200 响应 | 纯 TLS 握手网络探针（严禁公网直接访问数据库） |
| ~~Code Server~~ | ~~`observability.../code/`~~ | ~~`127.0.0.1:8443`~~ | ⚠️ **【计划废弃】** Web 版 VSCode 环境 |
| ~~Jupyter Lab~~ | ~~`observability.../jupyter/`~~ | ~~`127.0.0.1:8888`~~ | ⚠️ **【计划废弃】** Jupyter 环境 |

### 3.1 可观测性技术栈
`observability.svc.plus` 作为所有监控组件的全局入口，按路径（Path）路由：

| 路径规则 | 内部代理目标（Upstream） | 组件 / 用途 |
| :--- | :--- | :--- |
| `/grafana/*` | `127.0.0.1:3000` | Grafana 可视化仪表盘（亦为默认根路径重定向） |
| `/ingest/metrics/*`<br>`/vmetrics/*` | `127.0.0.1:8428` | VictoriaMetrics（Prometheus 指标写入与查询） |
| `/ingest/logs/*`<br>`/vlogs/*` | `127.0.0.1:9428` | VictoriaLogs / Loki（日志写入与查询） |
| `/ingest/otlp/*`<br>`/vtraces/*` | `127.0.0.1:4318 / 10428` | OpenTelemetry 分布式链路追踪 |
| `/vmalert/*` | `127.0.0.1:8880` | VictoriaMetrics 告警引擎 |
| `/alertmgr/*` | `127.0.0.1:9059` | Alertmanager 路由与派发 |
| `/blackbox/*` | `127.0.0.1:9115` | Blackbox Exporter 网络探测 |
| ~~`/haproxy/pg-meta-1/*`~~ | ~~`10.146.0.6:9101`~~ | ⚠️ **【计划废弃】** HAProxy 管理后台路由 |
| ~~`/insight/*`~~ | ~~`127.0.0.1:8082`~~ | ⚠️ **【计划废弃】** Insight Workbench 数据分析工作台 |

## 4. 已清理的基础设施
以下系统已从线上 `/etc/caddy/conf.d/` 配置中彻底移除：
* `x-cloud-flow.svc.plus`
* `x-ops-agent.svc.plus`
* `x-scope-hub.svc.plus`
