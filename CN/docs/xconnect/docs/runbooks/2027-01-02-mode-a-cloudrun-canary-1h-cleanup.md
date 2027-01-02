---
title: Mode A Cloud Run 临时金丝雀与 1 小时三层硬上限清理规范
description: '在保护低内存自托管主站（prod-k3s-v6，可用内存约 701 MiB）的前提下，通过 Mode A 临时 Cloud Run 金丝雀、即时双清与三层无条件 60 分钟硬上限清理实现零常驻云费用与不可变镜像晋级。'
entity: xconnect
doc_type: runbook
lang: zh
status: published
date: '2027-01-02'
category: reference
tags:
- xconnect
- gitops
- serverless
- multi-cloud
- release
---

# Mode A Cloud Run 临时金丝雀与 1 小时三层硬上限清理规范

日期：`2027-01-02`（Asia/Shanghai）  
状态：已上线并完成基线核验  
适用范围：`shipyard-kit` 与 `shipyard-platform/gitops`（`accounts`、`portal`、`billing-service`、`distribution`）  
关联历史白皮书：[Flux / Flagger Canary 外部弹性卸载白皮书（2026-12-25）](2026-12-25-flux-canary-cloudrun-offloading.md)

> **安全边界**：本文仅记录架构决策、清理策略、参数基线与脱敏核验命令，不包含任何邮箱、凭据、Token、静态密钥、项目编号或原始 IP。

---

## 1. 架构总览

核心目标：在保护低内存自托管 VPS（`prod-k3s-v6`，可用内存约 `701 MiB`）的同时，实现 **零常驻云费用**、**不可变镜像晋级** 与 **3 层无条件 60 分钟（1 小时）硬上限清理**。

```text
GHCR (immutable sha-* / @sha256:...)
  -> 临时镜像同步至 Artifact Registry: xworktech-canary/serverless (canary-* tag)
  -> 临时 Cloud Run Mode A (--no-allow-unauthenticated)
       • 探测头使用 X-Serverless-Authorization，避免与应用层 401 鉴权冲突
       • minScale=0, maxScale=1
       • 数据库连接池上限 2
       • BILLING_INGEST_MODE=disabled
       • Guance 可选且默认关闭（非阻塞、零强依赖）
  -> 验证结束（成功 / 失败 / 取消均触发）立即执行双重清理：
       • 删除临时 Cloud Run 服务 + describe 缺失校验
       • 删除临时 Artifact Registry 镜像 + describe 缺失校验
  -> 晋级至 prod-k3s-v6 VPS selfhost Primary（始终承载最新可用核心生产流量）
       • 4 个 Canary 策略收紧为 stepWeight=25, threshold=3, progressDeadlineSeconds=180
       • 双 Pod 重叠窗口缩短约 60%，保护 ~701 MiB 可用内存
```

### 关键设计决策

1. **为什么使用 `--no-allow-unauthenticated` + `X-Serverless-Authorization`？**
   - 将 Cloud Run IAM Token 放入 `Authorization` 请求头会覆盖或干扰应用自身的 Bearer 校验（如预期的 `401 Unauthorized` 负向用例）。
   - 使用 `X-Serverless-Authorization` 后，入口层完成 IAM 鉴权，应用层完整保留原有鉴权语义。
2. **为什么默认禁用计费摄取与观测强依赖？**
   - 临时金丝雀仅执行版本冒烟与契约校验，禁止写入生产副作用：`BILLING_INGEST_MODE=disabled`，数据库连接池严格封顶 `2`。
   - 可观测性组件 Guance 保持可选、默认关闭且非阻塞，消除金丝雀拉起时的外部依赖与额外开销。
3. **为什么要收紧 `prod-k3s-v6` 的 Flagger Canary 窗口？**
   - 在可用内存约 `701 MiB` 的 VPS 上，渐进发布的双 Pod 并存是 OOM 的主要诱因。
   - 统一收紧为 `stepWeight=25`、`threshold=3`、`progressDeadlineSeconds=180` 后，双 Pod 重叠时间下降约 **60%**，同时保障 Primary 始终承载最新可用生产流量。

---

## 2. 即时双清与三层无条件 60 分钟（1 小时）硬上限

| 层级 | 机制 | 触发条件 | 作用范围 |
| --- | --- | --- | --- |
| L1 | 服务级 / 工作流内即时双清 + `describe` 缺失校验 | 每次运行结束（成功 / 失败 / 取消均触发） | 当次创建的 Cloud Run 服务 + AR `canary-*` 镜像 |
| L2 | `*/15` 定时 Reaper 工作流（`apply` 模式） | 每 15 分钟扫描超过 `60m` 的残留资源 | Cloud Run 临时服务 + Artifact Registry 镜像 |
| L3 | GCP 原生 Cleanup Policy（`3600s`） | 仓库级原生策略 `delete-ephemeral-canary-after-1h`（`DELETE`、`tagState: ANY`、`dryRun=false`） | `asia-northeast1/serverless` 全仓库兜底 |

> 即使 CI Runner 突然中断、网络抖动或 GitHub Actions 长时间不可用，L3 原生策略仍会在 `3600s` 后无条件删除残留镜像。

---

## 3. GCP 线上配置与已核验基线

- **仓库级最小权限**：仅在 `asia-northeast1/serverless` 为 `canary-offloader` 与 `canary-reaper` 绑定 repo-scoped `roles/artifactregistry.repoAdmin`（不授予项目级宽泛权限）。
- **原生强清策略**：`delete-ephemeral-canary-after-1h` 已启用（`DELETE`、`tagState: ANY`、`3600s`、`dryRun=false`）。
- **身份认证**：`accounts` 与 `portal` 统一绑定 Workload Identity Federation（WIF），**零静态密钥**。
- **历史孤儿清理**：已清除遗留镜像 `billing-service:canary-a3870b1b`。
- **实时基线**：`0` 临时 Cloud Run 服务 / `0` 临时 Artifact Registry 镜像。

---

## 4. 已合并 PR 清单

全部 CI 通过、squash-merge 合入并已清理远端分支：

| 仓库与 PR | 说明 | 替代关系 |
| --- | --- | --- |
| [`shipyard-kit/.github#103`](https://github.com/shipyard-kit/.github/pull/103) | 临时金丝雀工作流与定时 Reaper（含 `60m` `apply` 模式） | 替代 `#102`（已关闭） |
| [`shipyard-kit/.github#104`](https://github.com/shipyard-kit/.github/pull/104) | 将 `reusable-canary-offload.yml` 的 `ttl_minutes` 输入修正为 `string`（默认 `"30"`），对齐各调用方 | 后续修复 |
| [`shipyard-kit/distribution#19`](https://github.com/shipyard-kit/distribution/pull/19) | 分发与晋级契约对齐 | — |
| [`shipyard-kit/billing-service#88`](https://github.com/shipyard-kit/billing-service/pull/88) | Mode A 金丝雀适配与 `BILLING_INGEST_MODE=disabled` | 替代 `#87`（已关闭） |
| [`shipyard-kit/accounts#453`](https://github.com/shipyard-kit/accounts/pull/453) | 接入 WIF 与 Mode A 临时金丝雀验证 | — |
| [`shipyard-kit/portal#754`](https://github.com/shipyard-kit/portal/pull/754) | 接入 WIF 与 Mode A 临时金丝雀验证 | — |
| [`shipyard-platform/gitops#1421`](https://github.com/shipyard-platform/gitops/pull/1421) | `prod-k3s-v6` 4 个 Canary 参数收紧（`stepWeight=25` / `threshold=3` / `progressDeadlineSeconds=180`） | 替代 `#1414`（已关闭） |

---

## 5. 实测验证记录

1. **定时 Reaper `apply` 模式验证**
   - 仓库变量：`ENABLE_CANARY_OFFLOAD_REAPER_APPLY=true`（`shipyard-kit/.github`）。
   - 验证运行：Reaper Run `#5`（[`53248865240`](https://github.com/shipyard-kit/.github/actions/runs/53248865240)），`DRY_RUN=false`、`HARD_CEILING_MINUTES=60`。
   - 覆盖范围：Cloud Run + Artifact Registry；结果：**成功**，`0` 删除、`0` 错误。
2. **Mode A 失败路径自动双清实测**
   - 验证运行：`billing-service` Run [`53249969619`](https://github.com/shipyard-kit/billing-service/actions/runs/53249969619)（`dry_run=false`、`ttl_minutes=30`）。
   - `validate-and-plan` 与 `mirror-image`（WIF + GHCR→AR `crane` 镜像）**成功**；`deploy-and-probe` 因容器未在 `PORT=8080` 及时监听而失败（后续需核查 Standby DB 启动行为与端口配置）。
   - `cleanup` 作业**自动执行成功**：删除临时镜像并完成缺失校验，独立观测确认 Cloud Run 服务 `0`、AR 镜像 `0`，无任何残留。

---

## 6. 常用核验命令（脱敏示例）

```bash
# 1. 检查 Artifact Registry 临时仓库中是否存在残留镜像
gcloud artifacts docker images list \
  asia-northeast1-docker.pkg.dev/<PROJECT_ID>/serverless \
  --include-tags

# 2. 核验仓库级 3600s 原生清理策略（确认 dryRun 非 true）
gcloud artifacts repositories describe serverless \
  --location=asia-northeast1 \
  --project=<PROJECT_ID> \
  --format="value(cleanupPolicyDryRun,cleanupPolicies)"

# 3. 检查临时 Cloud Run 服务基线（预期为空）
gcloud run services list \
  --region=asia-northeast1 \
  --project=<PROJECT_ID>

# 4. 查看定时 Reaper 验证运行
gh run view 53248865240 --repo shipyard-kit/.github
```
