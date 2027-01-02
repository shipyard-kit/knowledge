---
title: XConnect Gateway 与 One 可观测性
description: 每个已部署的 Linux Gateway 与 One 都会安装相同的基础采集器
entity: xconnect
doc_type: reference
lang: zh
status: published
tags:
  - xconnect
  - observability
  - networking
  - open-platform
---

# XConnect Gateway 与 One 可观测性

每个已部署的 Linux Gateway 与 One 都会安装相同的基础采集器：

```text
xconnect-node-exporter + XConnect textfile collector
  -> Vector remote write
  -> https://observability.svc.plus
  -> VictoriaMetrics datasource in Grafana
```

部署工作流仅从 `kv/data/CICD/observability` 读取 Vector basic-auth 凭据。GitOps 声明 UAT 端点、环境、指标前缀与采集契约，不包含任何密钥。

采集器发布以下 UAT 指标：

- `xconnect_runtime_info`
- `xconnect_runtime_up{component="wireguard|xray|state"}`
- `xconnect_wireguard_peer_count`
- `xconnect_wireguard_latest_handshake_age_seconds`

所有指标均包含稳定的 `role`、`environment` 与 `instance` 标签。对于外部 TW Gateway，实例名为 `gw-uat-tw-xconnect`；每个一次性 One 使用其绑定运行的设备 ID。

云工作流仅在以下条件全部满足后才验收部署：每个节点都存在本地 textfile 指标、`xconnect-node-exporter` 在本地 `127.0.0.1:19100` 监听、`vector` 与采集器定时器处于活动状态，且中心 VictoriaMetrics 查询端点为 Gateway 与 One 各返回一条 `xconnect_runtime_info` 序列。Grafana 读取同一数据源，因此无需在 Grafana 侧另行注册 agent。本部署有意不修改 Gateway 主机基线、防火墙、主机名或 SSH 配置。
