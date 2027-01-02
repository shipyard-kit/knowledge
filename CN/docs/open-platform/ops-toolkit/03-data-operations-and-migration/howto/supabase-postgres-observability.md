---
title: Supabase PostgreSQL → Observability
description: 本运行手册将组织仪表盘中展示的两个 Supabase 项目接入 observability.svc.plus，且不在 Git 中存放任何数据库密码。
entity: open-platform
doc_type: runbook
lang: zh
status: published
tags:
  - open-platform
  - postgresql
  - observability
  - runbook
---

# Supabase PostgreSQL → Observability

本运行手册将组织仪表盘中展示的两个 Supabase 项目接入 `observability.svc.plus`，且不在 Git 中存放任何数据库密码：

| Grafana 实例 | Supabase 项目 | 区域 |
| --- | --- | --- |
| `supabase-xworktech` | `xworktech` | AWS `ap-northeast-1` |
| `supabase-xworktech-prod` | `xworktech-prod` | AWS `ap-southeast-1` |

Observability 主机为每个项目运行一个 `postgres_exporter` 容器。VictoriaMetrics 每 15 秒在内部抓取它们，因此现有的 **PostgreSQL Database Overview** 仪表盘可以选择任一实例。

## 1. 获取最小权限连接串

在每个 Supabase 项目中打开 **Connect**，复制 **Session pooler** 连接串（端口 `5432`）。当 Observability 主机仅支持 IPv4 时，这是适用于持久客户端的正确选项。仅当该主机具有 IPv6 连通性或项目已开通 IPv4 附加组件时，才优先使用直连。

在每个项目中创建专用的监控角色并授予 `pg_monitor` 权限；在连接串中使用该角色。不要使用浏览器/API 密钥、service-role 密钥或生产应用密码。

如果启用了 Database network restrictions，请在两个 Supabase 项目中放行 `observability.svc.plus` 的公网出口 IP。

## 2. 在 Git 之外保存两个 DSN

将这些值放入由 Ansible-Vault 加密的 inventory 或由 Vault 支撑的外部 inventory 中。下面的名称与标签可安全提交；只有 `data_source_name` 属于敏感信息。

```yaml
observability_postgres_exporters:
  - name: xworktech
    instance: supabase-xworktech
    environment: production
    region: ap-northeast-1
    data_source_name: "postgresql://<monitor-user>:<password>@aws-<region>.pooler.supabase.com:5432/postgres?sslmode=require"
  - name: xworktech-prod
    instance: supabase-xworktech-prod
    environment: production
    region: ap-southeast-1
    data_source_name: "postgresql://<monitor-user>:<password>@aws-<region>.pooler.supabase.com:5432/postgres?sslmode=require"
```

实际的 pooler 主机名与用户名包含项目引用（project reference）。请从各项目的 **Connect** 对话框复制，而非根据显示名称自行推导。

## 3. 部署与验证

```bash
cd /Users/shenlan/workspaces/ai-workspace-infra/playbooks
ansible-playbook -i inventory.ini deploy_observability.yml \
  -e @<vault-backed-observability-vars.yml>
```

在 Observability 主机上验证两个 exporter 及其目标健康状态：

```bash
docker ps --format '{{.Names}}' | grep xstream_postgres_exporter
curl -fsS http://127.0.0.1:9090/api/v1/query \
  --data-urlencode 'query=pg_up{job="postgres-exporter"}'
```

然后打开 PostgreSQL 仪表盘，在 **Instance** 中选择 `supabase-xworktech` 或 `supabase-xworktech-prod`。健康的集成会返回 `pg_up == 1` 以及各数据库的 `pg_stat_database_*` 序列。

## 故障排查

- `pg_up = 0` 且报 DNS/网络错误：使用 Session pooler 端点，并在 Supabase Database network restrictions 中放行 Observability 出口 IP。
- 认证失败：确保 pooler 用户名包含项目引用，且仅更新 Vault 支撑的 DSN。
- 权限失败：为专用监控角色授予 `pg_monitor`；保持 exporter 为只读。
- `pg_up = 1` 但仪表盘无数据：在 Grafana Explore 中使用 `job="postgres-exporter"` 检查 `pg_stat_database_*`；所选仪表盘必须查询相同的 VictoriaMetrics 数据源。
