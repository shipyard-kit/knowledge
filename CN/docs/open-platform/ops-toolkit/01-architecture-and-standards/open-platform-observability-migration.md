---
title: Open Platform 可观测性迁移方案
description: 本运行手册在 UAT Akamai open-platform 节点上预备部署 observability.svc.plus，同时保留当前 46.250.251.132 主机作为线上源站与回滚点。
entity: open-platform
doc_type: runbook
lang: zh
status: published
tags:
  - open-platform
  - observability
  - operations
  - runbook
---

# Open Platform 可观测性迁移方案

本运行手册在 UAT Akamai `open-platform` 节点上预备部署 `observability.svc.plus`，同时保留当前 `46.250.251.132` 主机作为线上源站与回滚点。在切换之前可以安全执行资源编排与服务安装。请勿在该部署运行中修改 DNS 或停止源站。

## 本次迁移采集的源站清单

源站在 `/opt/observability-server` 下使用 Docker Compose。其 Grafana 数据库位于命名卷 `observability-server_grafana_data` 中；挂载的 JSON 仪表盘目录为 `/opt/observability-server/grafana/dashboards`。Grafana 数据库文件约 24 MB，命名卷约 281 MB。盘点期间数据库 `dashboard` 表为零行，因此所有 11 个活动仪表盘均通过文件方式从 Playbooks 仓库（`roles/docker/observability-server/files/`）中的 JSON 资产预置。Ansible role 现会自动发现并复制该目录下所有由 Git 管理的 `*.json` 文件；对于当前清单，无需从 Grafana SQLite 恢复仪表盘。保留 JSON UID/标题比对作为部署验收门禁。主机侧的两个 `.json.*.bak` 文件不会被加载，也不属于 Git 清单。

有三个线上文件与仓库中的规范文件存在差异：线上 Node Exporter 与 Xray 仪表盘缺少仓库标签，线上 Process Exporter 仪表盘使用较旧的数据源 UID。请直接按原样部署 Playbooks `main` 版本；不要将这些发生漂移的线上副本导入 Git。

预检时观测到的存储大小约为：VictoriaMetrics 3.6 GB、VictoriaLogs 1.2 GB、VictoriaTraces 67 MB、Prometheus 650 MB。持续写入过程中存储大小会变化；请在传输前立即重新测量并确认目标节点具有充足可用空间。所选 Akamai 2C4G 规格对应 `g6-standard-2`（4 GB 内存、2 vCPU、80 GB 磁盘）。

## 分阶段迁移

1. **在不切换流量的前提下部署目标节点。** 使用独立的 Observability 工作流，设置 `deployment_action=deploy`、`instance_plan=2C4G` 和不可变的 `deploy_tag`。它会以 `target_domains=open-platform`、`open_platform_service=observability` 和 `dns_mode=none` 调度 Selfhost Orchestrator。服务选择器会将 Vault 和 IAM 排除在此次安装之外。该工作流从子运行的 CMDB 产物中解析新节点，并验证 Grafana、四个服务容器、HTTPS 主机路由，以及每个 Playbooks 仪表盘 JSON 的 SHA-256 精确匹配。保持旧源站继续承担生产写入与查询。

2. **记录可恢复的基线。** 保留旧源站数据卷完整无损作为回滚副本，并记录校验和、时间戳、组件镜像版本，以及同时来自 Playbooks JSON 资产和运行中 Grafana API 的仪表盘 UID/标题列表。迁移任务会创建应用一致性的存储快照并保留目标节点迁移前的文件，但不会创建异机加密备份。若策略要求异机加密备份，请在切换前备份至经批准的位置。请勿让凭据与仪表盘载荷进入工作流日志。对于其他 Grafana 元数据，可使用 SQLite 在线备份 API 备份 Grafana SQLite，但它不是当前预置仪表盘定义的来源。直接拷贝运行中的 `grafana.db` 不属于一致性备份。

3. **在源站保持在线时批量复制遥测数据。** 使用 `deployment_action=skip` 调度，将 `target_ip_override` 设为现有目标节点，选择 `migration_mode=baseline` 与 `data_components=all`（或单个存储以执行受控重试）。工作流会按 VictoriaMetrics、VictoriaLogs 和 VictoriaTraces 扇出矩阵任务。VictoriaMetrics 使用版本匹配的 `vmbackup` 快照/备份镜像；Logs 和 Traces 按天分区创建一致性快照并复制这些快照。每个矩阵任务都会将数据恢复到对应的目标 Docker 卷中，检查组件就绪度、镜像版本兼容性、目标可用空间以及非空数据，并将目标节点迁移前的文件保留在 `/var/lib/observability-migration-backups/<run-id>/` 下。旧源站数据卷不会被修改。Prometheus 在该部署中是 VictoriaMetrics 挂载的抓取配置，而非独立的历史数据存储。

4. **在目标节点上恢复并比对。** 流水线会停止目标有状态容器，将其当前数据保存至迁移备份目录，并使用相同的组件镜像版本恢复源站存储。验证健康状态、时间范围、序列/分区数量以及代表性历史查询。部署所有由 Git 管理的预置 JSON，然后比对仪表盘 UID/标题列表并打开代表性面板。如果后续盘点发现 Grafana SQLite 中存在仪表盘行，请在切换前将其导出并添加到 Playbooks 仓库。若有任何仪表盘、文件夹、数据源、告警或历史查询缺失，请勿将迁移标记为就绪。

5. **执行最终同步与可选的 DNS 切换。** 启动一次独立的工作流运行，设置 `deployment_action=skip`、目标 IP 覆盖值、`migration_mode=final`、`data_components=all` 和 `confirm_source_writers_paused=true`。该布尔值是操作员证明：调度前请先暂停指向旧源站的所有外部写入方。每个存储的最终快照恢复后，矩阵验证任务会检查存储字节数、分区数量、组件就绪度、Grafana 健康状态、仪表盘文件校验和以及 HTTPS 主机路由。保持 `dns_action=none` 可完成验证并单独评审目标节点。如需切换，请选择 `dns_action=cutover`、设置 `confirm_dns_change=true`，且仅在将基线恢复目标上的代表性指标、日志与链路查询同源站比对一致后，再设置 `confirm_target_historical_queries=true`。GitHub `uat` 环境可以配置必需审批人。
   DNS 任务仅修改 `observability.svc.plus` 的 A 记录，且除非其当前值仍与 `source_ip` 匹配，否则拒绝继续。它会将原始记录保存在权限为 `0600` 的 runner 检查点中，然后设置 TTL 60 与仅 DNS（DNS-only）路由。IaC Modules 会变更并验证该记录；Playbooks Observability Role 会按需刷新 Caddy 并在精确目标节点上验证 HTTPS。若服务验收失败，Toolkit 会通过 IaC 恢复检查点，同时保持工作流处于失败状态。
   `dns_action=rollback` 可与 `deployment_action=skip` 配合使用；提供 `target_ip_override` 时，它也会在恢复源站 IP 之前被用作预期的当前值。

6. **回滚与观察。** 若任意门禁失败，请将记录的 DNS 值恢复至源站，验证源站写入与仪表盘访问，并保留两份副本以供排查。切换后，在约定的观察窗口内监控目标节点的写入与查询健康状态。退役源站属于独立的获批变更，绝不会成为本工作流的一部分。

## 工作流控制项与边界

| 输入 | 可选值 / 默认值 | 效果 |
| --- | --- | --- |
| `deployment_action` | `plan`（默认）、`infra`、`deploy`、`skip` | 校验、仅编排基础设施、部署服务，或为后续同步/切换运行跳过部署。 |
| `instance_plan` | `2C4G`（默认）、`4C8G` | 部署运行时使用的 Akamai 规格。 |
| `mcp_services` | `none`（默认）、`all` 或逗号分隔的服务名 | 可选的 MCP 适配器（`grafana`、`victoriametrics`、`victorialogs`、`victoriatraces`）。每个所选适配器都会针对其对应的核心后端进行部署与验证；Grafana 与 Victoria 核心服务仍独立保持启用。 |
| `deploy_tag` | 空 | 当 `deployment_action=deploy` 时必填的不可变 UAT 每日构建标签。 |
| `source_ref` | `main` | 用于 toolkit、Playbooks 与子工作流输入的已评审 ref。 |
| `migration_mode` | `none`（默认）、`baseline`、`final` | 选择不复制、在线基线快照，或在源站写入方暂停后的最终快照。 |
| `data_components` | `all`（默认）、`metrics`、`logs`、`traces` | 选择一个或全部矩阵组件。DNS 切换要求为 `all`。 |
| `dns_action` | `none`（默认）、`cutover`、`rollback` | 默认不写 DNS；切换与回滚仅影响 Observability A 记录。 |
| `source_ip` | `46.250.251.132` | SSH 源站以及切换时预期的当前 DNS 值。 |
| `target_ip_override` | 空 | 跳过基础设施编排的迁移运行所需的现有目标 IP。 |
| `confirm_source_writers_paused` | `false` | `migration_mode=final` 时必填；操作员必须先暂停写入方。 |
| `confirm_target_historical_queries` | `false` | DNS 切换时必填；证明基线恢复后代表性历史查询与源站一致。 |
| `confirm_dns_change` | `false` | 任一 DNS 操作时必填。 |

父工作流拆分为目标部署、目标 IP 解析、按存储迁移矩阵、按存储验证矩阵、仪表盘/服务验证与 DNS 任务。依赖关系会确保前置阶段成功之前不会执行验证或切换。历史查询证明基于基线运行后的人工目标/源站比对。流水线无法推断源站是否已暂停写入；最终同步确认仍是操作员证明。
已知源站 Grafana DB 的 dashboard 表为零行，因此面板来自 Git 并按校验和比对。若后续有仅保存在 SQLite 中的仪表盘行，必须先导出至 Git 才能视为持久预置资产。

DNS 阶段会独立于 `source_ref` 固定已评审的 IaC 与 Playbooks commit SHA。IaC 执行器为 `scripts/pipeline/cloudflare-dns-record.py`；主机/服务执行入口为 `observability_operations.yml` 并设置 `observability_operation=post_dns_cutover`。执行器会保留原始地址、TTL、代理状态、注释、标签与设置，并在恢复前验证环境、记录标识与预期当前状态是否仍然匹配。若发生并发外部变更，恢复将暂停等待操作员评审。检查点仅包含 DNS 状态；Vault 值保留在步骤作用域的运行时输入中。两个执行仓库都必须先合并，再修改其固定的调用方 ref。

## 主要参考资料

- [Playbooks Grafana dashboard source of truth](https://github.com/ai-workspace-infra/playbooks/blob/main/docs/observability-grafana-dashboards.md)
- [VictoriaMetrics backup and restore](https://docs.victoriametrics.com/vmbackup/)
- [VictoriaLogs backup and restore](https://docs.victoriametrics.com/victorialogs/)
- [VictoriaTraces backup and restore](https://docs.victoriametrics.com/victoriatraces/)
- [VictoriaMetrics snapshot and restore](https://docs.victoriametrics.com/victoriametrics/#how-to-work-with-snapshots)
