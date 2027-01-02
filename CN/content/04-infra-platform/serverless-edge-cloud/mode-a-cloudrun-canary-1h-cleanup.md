---
title: 可用内存只剩 701 MiB：我怎么用「临时 Cloud Run 金丝雀 + 1 小时三层强清」保住自托管主站
description: 面向低内存自托管 VPS（prod-k3s-v6，可用内存约 701 MiB）的 Mode A 临时 Cloud Run 金丝雀实践：零常驻云费用、X-Serverless-Authorization 隔离鉴权头、三层无条件 60 分钟硬上限清理与 Flagger 窗口收紧。
date: '2027-01-02'
author: 潘海涛
entity: xconnect
doc_type: blog
lang: zh
status: published
tags:
- serverless
- cloud-run
- gitops
- finops
- indie-dev
legacy_suffix: zh
---

做独立 SaaS 运维最怕什么？不是新功能写不完，而是**发一次版把主站 VPS 挤 OOM 了**。

我们的核心生产流量一直跑在自托管的 `prod-k3s-v6` VPS 上。平时很稳，但可用内存大约只有 `701 MiB`。每到发版做金丝雀验证，新旧两个 Pod 一重叠，内存就绷得特别紧；而如果为了跑金丝雀去长期开一台云端测试集群，又违背了控制成本的初衷。

最近我们把整条链路改造成 **Mode A 临时 Cloud Run 金丝雀 + 3 层无条件 1 小时硬上限清理**，目前相关 PR 已全部合入上线，实测基线归零。把踩过的坑和设计取舍记下来，给同样在省钱和稳定性之间走钢丝的朋友参考。

## 一、核心思路：验证借云端，生产留自托管

整条流水线的流向很清晰：

1. **不可变镜像源**：从 GHCR 拉取带 `sha-*` / `@sha256:...` 的不可变镜像。
2. **临时镜像中转**：仅在验证期间镜像到 `xworktech-canary/serverless`（打 `canary-*` 标签）。
3. **临时拉起 Cloud Run（Mode A）**：
   - 保持 `--no-allow-unauthenticated`，用 `X-Serverless-Authorization` 头传递云端 IAM 探测凭证，**不占用业务自己的 `Authorization` 头**，这样应用层预期的 `401` 负向用例不会撞车。
   - `minScale=0`、`maxScale=1`，数据库连接池封顶 `2`。
   - `BILLING_INGEST_MODE=disabled`，绝不让临时验证产生计费写入副作用。
   - 零 Guance 强依赖（可选且默认关闭、非阻塞），避免金丝雀拉起时被外部可观测组件拖慢或报错。
4. **即刻双重清理**：无论任务成功、失败还是被取消，结束时立刻删除 **Cloud Run 服务 + Artifact Registry 镜像**，并紧跟 `describe` 不存在性校验，拒绝“假成功”。
5. **晋级回主站**：验证通过后，再把同一个不可变 Digest 晋级到 `prod-k3s-v6` 自托管主站。同时我们把 4 个 Canary 的发布参数收紧为 `stepWeight=25`、`threshold=3`、`progressDeadlineSeconds=180`，**双 Pod 重叠时间直接缩短约 60%**。

## 二、最容易被忽略的坑：没有“硬上限”的临时资源一定会变成账单

在清理这件事上，我吃过一个经典亏：以前只靠工作流最后一步删除，一旦 Runner 中断或者取消信号没接住，仓库里就会默默躺着一个孤儿镜像——这次上线前我们真的顺手清掉了一个遗留的 `billing-service:canary-a3870b1b`。

所以这次直接上了 **三层无条件 60 分钟（1 小时）强清**：

- **第 1 层（秒级）**：服务级清理脚本，在 CI 结束时立即删服务 + 删镜像，并做 `describe` 缺失校验。
- **第 2 层（分钟级）**：`*/15` 定时 Reaper 工作流，开启 `ENABLE_CANARY_OFFLOAD_REAPER_APPLY=true`，以 `DRY_RUN=false`、`HARD_CEILING_MINUTES=60` 巡检 Cloud Run 和 Artifact Registry。
- **第 3 层（平台原生兜底）**：在 GCP Artifact Registry 仓库 `asia-northeast1/serverless` 上配置原生 `3600s` 清理策略 `delete-ephemeral-canary-after-1h`（`DELETE`、`tagState: ANY`、`dryRun=false`）。哪怕 GitHub Actions 挂一整天，GCP 自己也会到点删除。

权限方面也没有偷懒：

- 仅在 `asia-northeast1/serverless` 仓库级给 `canary-offloader` 和 `canary-reaper` 授予最小权限 `roles/artifactregistry.repoAdmin`。
- `accounts` 与 `portal` 统一走 Workload Identity Federation（WIF），**零静态密钥**。

## 三、落地与验收结果

这次改造涉及以下 PR，全部 CI 通过、squash-merge 合入并清理了远端分支：

- [`shipyard-kit/.github#103`](https://github.com/shipyard-kit/.github/pull/103)（替代已关闭的 `#102`）与后续参数类型修复 [`#104`](https://github.com/shipyard-kit/.github/pull/104)
- [`shipyard-kit/distribution#19`](https://github.com/shipyard-kit/distribution/pull/19)
- [`shipyard-kit/billing-service#88`](https://github.com/shipyard-kit/billing-service/pull/88)（替代已关闭的 `#87`）
- [`shipyard-kit/accounts#453`](https://github.com/shipyard-kit/accounts/pull/453)
- [`shipyard-kit/portal#754`](https://github.com/shipyard-kit/portal/pull/754)
- [`shipyard-platform/gitops#1421`](https://github.com/shipyard-platform/gitops/pull/1421)（替代已关闭的 `#1414`）

定时 Reaper 开启 `apply` 模式后，实测 Run `#5`（[`53248865240`](https://github.com/shipyard-kit/.github/actions/runs/53248865240)）横跨 Cloud Run 与 Artifact Registry 执行完毕：**0 删除、0 错误**。在随后的 `billing-service` 真实触发测试（[`53249969619`](https://github.com/shipyard-kit/billing-service/actions/runs/53249969619)）中，即使部署探测阶段失败，自动清理也立即删光了临时镜像，当前临时资源基线稳定在 `0` 个 Cloud Run 服务 / `0` 个 AR 镜像。

完整技术规范见：[Mode A Cloud Run 临时金丝雀与 1 小时三层硬上限清理规范](/docs/xconnect/docs/runbooks/2027-01-02-mode-a-cloudrun-canary-1h-cleanup/)。

## 小结

对小团队和一人公司来说，**稳定性靠的不是堆机器，而是给每一次临时开销装上“无条件归零”的保险丝**。把金丝雀卸载到按秒计费的临时 Cloud Run、把鉴权头隔离清楚、把 60 分钟硬上限写进云平台原生策略里，主站 VPS 就能安心守住核心流量。
