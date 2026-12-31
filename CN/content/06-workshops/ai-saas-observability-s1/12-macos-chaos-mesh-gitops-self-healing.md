---
title: "AI-SaaS 可观测首季 12：在 macOS 搭建 Chaos Mesh 与 GitOps 混沌演练及手机端审批闭环"
description: "在 Apple Silicon macOS OrbStack Kubernetes（v1.36.5+orb1）上以 helm + kubectl 声明式 CRD 部署 Chaos Mesh 2.8.10，用四道最小爆炸半径边界完成真实 OOMKilled（exitCode=137）与 45s TTL 自动恢复演练，并结合 DataKit Operator v1.10.x Beacon 探针、Webhook 原始体分诊与 dsh-mobile-plugin 手机端人工审批刹车。"
date: 2026-12-30
author: 潘海涛
cover: /content/06-workshops/ai-saas-observability-s1/assets/cover-s1-12-chaos-mesh-macos.webp
entity: open-platform
doc_type: blog
lang: zh
status: published
categories:
  - 工作坊
tags:
  - Workshop
  - AI-SaaS 可观测首季
  - Chaos Mesh
  - GitOps
  - OrbStack
  - 自愈演练
---

## 引言：把混沌演练搬到最小爆炸半径的本机考场

在同时运行 K3s 控制面、PostgreSQL、Vault 与真实业务 Pod 的 2C4G 生产节点上直接注入 `StressChaos`，一旦失控就是线上事故。因此我们将混沌演练主线收敛为：**AI 辅助 + macOS CLI（`helm` + `kubectl` 声明式 CRD）操作本机 Chaos Mesh `2.8.10`**，以最小爆炸半径提前验证系统自愈底线。

> **版本勘误**：Chaos Mesh 自 **`2.8.0` 起已官方弃用并移除 `chaosctl` CLI**。在 Apple Silicon macOS 上操作 `2.8.10`，最稳妥的方式是 **`helm` 管底座 + `kubectl`（`explain` / `apply -k` / `describe` / `get`）管声明式 CRD**，天然适合 AI 辅助编排与审计。

## 一、四道安全边界与 OrbStack 轻量化部署

| 安全边界 | 直接在远端 2C4G 生产机注错 | 本机 Chaos Mesh `2.8.10` + CLI + GitOps |
| :--- | :--- | :--- |
| **1. 物理隔离** | 易诱发级联重启，影响真实用户 | 锁死在 macOS OrbStack 本机，零生产风险 |
| **2. 目标收敛** | 范围写宽易误伤数据库/网关 | `namespace: chaos-lab` + `mode: one` + 精确 `labelSelectors` |
| **3. 时间盒熔断** | 忘删资源导致持续压死 | 强制 `duration: "45s"` TTL，到期自动 `AllRecovered=True` |
| **4. 规则锁死** | 手工 `kubectl apply` 难追溯 | Base 默认注解 `experiment.chaos-mesh.org/pause: "true"`，远端 dryrun 全锁 |

在已运行的 **OrbStack Kubernetes `v1.36.5+orb1`**（`arm64`）上部署时，需要注意 **OrbStack 的容器运行时为 `docker://29.8.2` 而非 `containerd`**，需显式指定 `docker` 与 `/var/run/docker.sock`：

```bash
helm upgrade --install chaos-mesh chaos-mesh/chaos-mesh \
  --version 2.8.10 \
  -n chaos-mesh --create-namespace \
  --set chaosDaemon.runtime=docker \
  --set chaosDaemon.socketPath=/var/run/docker.sock \
  --set dashboard.create=false \
  --set bpfki.create=false \
  --wait --timeout 180s
```

> 实测 `1m37s` 部署成功；资源敏感时建议增加 `--set controllerManager.replicaCount=1`。OrbStack 默认不含 Metrics Server（`kubectl top` 不可用），正好凸显接入 DataKit / 观测云的价值。

## 二、GitOps 存规则与真实 `OOMKilled` 实测

演练规则通过 Kustomize Base + Overlay 纳管。注意 **Chaos Mesh `StressChaos`（`v1alpha1`）没有 `spec.suspend` 字段，暂停实验必须使用注解 `experiment.chaos-mesh.org/pause: "true"`**（`spec.suspend` 仅属于 Flux 资源）：

- `base/`：隔离命名空间 `chaos-lab`、限额 `64Mi` 的 `mock-cert-controller`，以及两条带 `duration: "45s"` TTL 的 `StressChaos`（`cert-controller-oom-spike`、`flux-cpu-jitter`），默认全部 `pause: "true"`；
- `overlays/macos-lab/`：仅显式将 `cert-controller-oom-spike` 改为 `pause: "false"`；
- `overlays/prod-dryrun/`：强制保持 `pause: "true"`（通过 `kubectl apply --dry-run=server -k` 校验）。

### 本机实测结果（`2026-12-27`）

- 下发 `overlays/macos-lab` 后返回 `Selected=True`、`AllInjected=True`；
- 目标 Pod（`limits.memory: 64Mi`）在 `80MiB` 内存尖刺下约 **`10s` 内真实触发内核 `OOMKilled`（`exitCode=137`、`restarts=1`）**；
- `45s` TTL 到期后自动收口为 `desiredPhase=Stop`、`AllInjected=False`、**`AllRecovered=True`**，Pod 恢复 `1/1 Running` 无重启风暴。

规则包同时内置两条核心业务剧本（默认 `pause: "true"`，已通过 `dry-run=server`）：

- **边缘代理节点（`NetworkChaos/edge-proxy-latency-jitter`）**：注入 `250ms` 延迟 + `80ms` 抖动，验证代理 P95、超时与回切信号；
- **AI Workspace（`StressChaos/ai-workspace-burst-stress`）**：注入 `CPU 75% + 64MiB` 突发压力，验证限额保护与恢复能力（`[待实测补齐]`）。

## 三、融入观测云 11–12 月新能力：从采集到自动化分诊

1. **DataKit Operator v1.10.x 自动注入 Beacon 探针**：支持为 Java / Node.js / Python 应用按 **`Beacon -> OpenTelemetry -> DDTrace`** 优先级自动注入 OTLP 采集（自身 CPU/内存开销 `[待实测补齐]`）。
2. **指标 + K8s 事件 + 日志同屏验收**：在测试空间核对内存斜率、`OOMKilled` 事件与断流日志的同轴对齐（`[待实测补齐]`）。
3. **Webhook 原始请求体自动分诊**：观测云 12 月升级支持直接传递 **Webhook 原始请求体**（任务指令选填），告警载荷直推 Obsy Agent Teams 启动只读取证，避免脆弱的文本模板拼接。

## 四、给多 AI Bot 装上“手机端审批刹车”

- **只读与隔离边界**：诊断阶段走 `@ai-workspace-lab/dsh-connector-owl` 默认 15 项只读工具白名单（Vault KV v2 托管凭据，禁存 `OWL_TEMP_CODE`），仅允许在隔离分支提 PR；
- **手机端人工审批门禁**：借助 `dsh-mobile-plugin`（仅暴露 `/api/mobile/v1/*`，无 shell 或任意文件写入；权限分级 `readonly` / `approve` / `full`），P2 噪音静默、仅 P0/P1 推送到手机，在手机上核对证据链即可放行安全配额 PR（如 `64Mi -> 128Mi`）或拦截危险回退补丁。
