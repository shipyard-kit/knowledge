---
title: XWorkmate Cloud-Web 与本地客户端双向环境感知、跨平台 Ansible Pull 对齐与四层安全存储架构白皮书
description: 定义 XWorkmate Cloud-Web 与本地桌面端（macOS / Windows / Linux）之间的双向环境感知元数据同步、跨平台声明式 Ansible Pull / PowerShell 对齐、PostgreSQL 独立 schema（xworkmate_meta）、HashiCorp Vault KV v2 零落盘凭证、账号级配额治理以及 XWMBE2 混合后量子加密归档架构。
entity: open-platform
doc_type: whitepaper
lang: zh
slug: xworkmate-bidirectional-env-sync-and-pqc-storage-whitepaper
status: published
updated: 2026-12-29
date: 2026-12-29
category: reference
tags:
  - xworkmate
  - cloud-web
  - env-sync
  - ansible-pull
  - gitops
  - vault
  - postgresql
  - juicefs
  - post-quantum
  - ml-kem
  - ml-dsa
  - openfeature
---

# XWorkmate Cloud-Web 与本地客户端双向环境感知、跨平台 Ansible Pull 对齐与四层安全存储架构白皮书

> **核心原则**：元数据可查、声明可审计、密钥零落盘、制品有配额且抗量子归档、一切能力插件化可独立开关与回滚。本白皮书定义 **Cloud-Web** 与本地 **XWorkmate.app**（macOS / Windows / Linux）之间双向环境感知与对齐的完整契约、信任边界与分阶段交付路线。

相关基础架构规范参见[厂商中立 SDK 边界、统一可观测性与特性开关架构白皮书](vendor-neutral-sdk-boundary-and-observability-whitepaper.zh.md)、[统一 OpenFeature (OFREP v1) 特性开关网关与多后端路由架构白皮书](openfeature-ofrep-feature-flag-gateway-whitepaper.zh.md)与[多云 IAM、Vault 与 Shared CMDB 安全白皮书](multi-cloud-iam-vault-cmdb-security-whitepaper.zh.md)。

---

## 1. 核心目标与四层数据边界

双端运行时（本地桌面版与 Cloud-Web）均作为薄客户端/插件化宿主，**严禁直连数据库、严禁内嵌对象存储根密钥或 Vault Root Token**。所有状态读写统一收口至受控网关 `xworkmate-bridge`（`/acp/rpc`），并按 `(tenant_id, account_id)` 严格隔离。

```mermaid
flowchart TB
    subgraph Clients["双端运行时 (插件化、零 DB / R2 / Vault 根密钥)"]
        Local["本地 XWorkmate.app\n(macOS / Windows / Linux)\n@ai-workspace-lab/dsh-env-sync"]
        Cloud["Cloud-Web\n(xworkmate-cloud.svc.plus)\n@ai-workspace-lab/dsh-env-sync"]
    end

    subgraph Gateway["统一网关层 (/acp/rpc, Per-Account 隔离)"]
        Bridge["xworkmate-bridge\n鉴权(accounts.svc.plus) · 配额守卫 · 审计 · OpenFeature 开关"]
    end

    subgraph FourTiers["四层权威存储边界"]
        DB[("层 1: PostgreSQL\n独立 schema: xworkmate_meta\n环境元数据 · Skills/项目索引\n个人 desired-env · 核心记忆 · 配额账本")]
        GitOps[("层 2: GitOps 仓库 (明文非敏感)\n公共 Tool Catalog · 分 OS Ansible Roles")]
        Vault[("层 3: HashiCorp Vault KV v2\nkv/&lt;env&gt;/users/&lt;tenant&gt;/&lt;account&gt;/*\nCLI/MCP 凭证 · PQC KEK")]
        Storage[("层 4: JuiceFS + R2/S3/云盘\n/tenants/&lt;tenant&gt;/&lt;account&gt;/*\n配额控制 · XWMBE2 混合后量子加密归档")]
    end

    subgraph Reconcile["分 OS 本地收敛执行器 (用户确认 + Dry-Run)"]
        Mac["macOS\nansible-pull + Homebrew / mise"]
        Lin["Linux / Cloud-Web\n用户级隔离 env/mise (零 sudo)"]
        Win["Windows\n原生 PowerShell (winget/scoop) + 可选 WSL2 ansible-pull"]
    end

    Local <-->|"HTTPS /acp/rpc"| Bridge
    Cloud <-->|"Loopback /acp/rpc"| Bridge
    Bridge <--> DB
    Bridge <-->|"只读引用版本化目录"| GitOps
    Bridge <-->|"短期 Scoped Token"| Vault
    Bridge <-->|"配额校验 + PQC 信封"| Storage

    GitOps -->|"只读拉取 Catalog 与 Roles"| Mac
    GitOps -->|"只读拉取 Catalog 与 Roles"| Lin
    GitOps -->|"只读拉取 Catalog 与 Manifest"| Win
    DB -.->|"动态渲染只读 vars"| Mac
    DB -.->|"动态渲染只读 vars"| Lin
    DB -.->|"动态渲染只读 vars"| Win
    Vault -.->|"运行时按需 get (no_log)"| Mac
    Vault -.->|"运行时按需 get (no_log)"| Lin
    Vault -.->|"运行时按需 get (no_log)"| Win
```

### 四层数据归属与安全红线

| 层级 | 存储媒介 | 存放内容 | 强制禁止事项 |
| --- | --- | --- | --- |
| **层 1：元数据、个人期望声明与核心记忆** | PostgreSQL 独立 schema `xworkmate_meta`（经 `xworkmate-bridge` 统一网关读写，遵循三权分立独立业务账号，按 `(tenant_id, account_id)` 隔离） | 双端工具/CLI 名称与版本快照、Skills 元数据、项目目录元数据（逻辑名 / 脱敏 Git remote / 技术栈指纹）、工作空间元数据、个人 `desired-env.yaml` 状态、核心长期记忆、存储配额账本 | 禁止桌面端直连 DB；禁止存任何明文密钥、token、`.env` 内容或源码正文 |
| **层 2：公共明文期望声明** | GitOps 仓库（`playbooks/` + `gitops/`） | 跨 OS 公共工具映射词典（`tool-catalog.yaml`）、幂等分 OS Ansible Roles；支持用户按需将个人 `desired-env.yaml` 导出至其**个人** GitOps 仓库（Gitea / GitHub） | 禁止明文密码/Token；禁止写死生产 IP/主机名；禁止非锁定 `daily-build` 动态下载 URL |
| **层 3：敏感信息** | HashiCorp Vault KV v2 | 个人/工作区 API Key、CLI Token、MCP 凭证、自定义外部对象存储凭证、PQC 解密私钥包裹材料（`pqc-kek`） | 禁止落盘明文；禁止跨环境复用（`kv/shared`）；禁止写入日志、快照、Git 或云盘 |
| **层 4：制品与加密归档** | JuiceFS（热同步）+ R2 / S3 / 自定义对象存储 / 云盘（冷归档） | 工作区增量文件、Profile 快照、每日会话与记忆归档包，按 `/tenants/<tenantId>/<accountId>/...` 隔离 + 配额校验 + **混合后量子加密（`XWMBE2`）** | 禁止明文归档上传；禁止绕过账号隔离前缀；禁止桌面端保存对象存储根 AK/SK |

---

## 2. 双向环境感知模型（零密钥、最小化采集）

### 2.1 采集范围与隐私脱敏规则

1. **开发工具 / CLI 清单（只记录 `name` + `version` + `manager`）**
   - 仅从受控白名单探测（支持用户自定义扩展名录），例如：`git`、`node`、`pnpm`、`python3`、`uv`、`go`、`rustc`、`cargo`、`flutter`、`dart`、`docker`、`kubectl`、`helm`、`terraform`、`packer`、`ansible`、`gh`、`gcloud`、`aws`、`vault`、`jq`、`ripgrep`、`fd`。
   - **仅上报** `{ id, name, version, sourceManager, detectedAt }`。
   - **严禁上报**环境变量值、`$PATH` 全量私密目录、shell history 或配置文件原文。
2. **Skills 清单**
   - 扫描约定目录（如 `~/.agents/skills/*/SKILL.md`、工作区 `.agents/skills/`、已装 DSH 插件技能）。
   - 仅提取 `{ name, versionOrCommit, sourceKind, repoOrRegistry, contentSha256, scope }`。
3. **项目目录与工作空间元数据**
   - **用户显式授权原则**：仅记录用户显式纳入工作空间列表的目录，严禁后台隐式扫描磁盘。
   - 字段限定为 `{ workspaceId, logicalName, platform, arch, gitRemoteSanitized, defaultBranch, detectedToolchains, activePlugins, activeMcpServers }`。
   - **路径脱敏**：本机绝对路径（如 `/Users/<user>/...`）自动归一化为逻辑根占位符（`~/workspaces/<repo>`），跨机对齐时按目标机 `workspaceRoot` 映射，不泄露本机用户名。
   - **Git remote 脱敏**：自动剥离 URL 中的 `user:token@` 凭证段。
4. **敏感配置引用（仅上报键名存在性，不上报值）**
   - 仅记录 `{ logicalKey, vaultRef, configured }`（例如 `vault://kv/prod/users/<tenant>/<account>/cli#GEMINI_API_KEY`），让另一端准确识别“缺失哪把密钥、应从哪个 Vault 路径拉取”。

### 2.2 标准化元数据 Schema（`EnvInventoryV1`）

```yaml
schemaVersion: 1
deviceId: "dev_macos_arm64_01a2"
edition: "desktop"            # desktop | cloud-web
platform: "darwin"            # darwin | linux | windows
arch: "arm64"                 # arm64 | x64
osVersion: "macOS 15.x"
reportedAt: "2026-12-29T04:45:00Z"
tools:
  - id: "node"
    version: "24.20.0"
    manager: "mise"
  - id: "go"
    version: "1.24.2"
    manager: "brew"
  - id: "packer"
    version: "1.16.3"
    manager: "brew"
skills:
  - name: "config-as-code-spec"
    source: "git:shipyard-products/xworkspace-core-skills"
    ref: "fd0f7d0e"
    sha256: "e3b0c442..."
workspaces:
  - workspaceId: "ws_xworkmate_app"
    logicalName: "xworkmate-app"
    gitRemote: "https://github.com/shipyard-products/xworkmate-app.git"
    toolchains: ["flutter", "node", "go"]
    plugins:
      - "@ai-workspace-lab/dsh-cloud-handoff"
      - "@ai-workspace-lab/dsh-xworkmate-account"
secretRefs:
  - key: "GH_TOKEN"
    vaultPath: "kv/prod/users/<tenant>/<account>/cli"
    configured: true
```

---

## 3. 分 OS 声明式双向对齐与 Ansible Local Pull 设计

### 3.1 平台无关期望清单 + 分 OS 映射词典

用户在 Cloud-Web 或本地点击「对齐环境」时，不执行临时拼接命令，而是消费以下三件套：

1. **`tool-catalog.yaml`（GitOps 公共平台工具映射表）**：将逻辑工具 `id` 映射到三端包管理器与版本 Pinning 规则：

```yaml
tools:
  ripgrep:
    darwin:  { manager: homebrew, pkg: ripgrep }
    linux:   { manager: mise, tool: "ripgrep@{{ version }}" }
    windows: { manager: winget, id: BurntSushi.ripgrep.MSVC, scoop: ripgrep }
  packer:
    darwin:  { manager: homebrew, tap: hashicorp/tap, pkg: hashicorp/tap/packer }
    linux:   { manager: binary_pinned, url: "https://releases.hashicorp.com/packer/{{ version }}/packer_{{ version }}_linux_{{ arch }}.zip", sha256: "<pinned-sha256>" }
    windows: { manager: scoop, bucket: main, pkg: packer }
  node:
    darwin:  { manager: mise, tool: "node@{{ version }}" }
    linux:   { manager: mise, tool: "node@{{ version }}" }
    windows: { manager: mise, tool: "node@{{ version }}" }
```

2. **个人 `desired-env.yaml`（权威存于 PostgreSQL `xworkmate_meta`）**：合并本地与 Cloud-Web 已确认的工具习惯（工具 ID + 版本策略 `exact | minor | latest-stable` + Skills 引用 + 启用的 DSH 插件 + `vault://` 键引用清单）。网关在对齐时动态渲染为只读 Ansible extra-vars 供本地 pull 消费，并支持用户**可选导出**至个人 GitOps 仓库，兼顾审计可追溯性与隐私隔离，避免多用户并发写入公共 Git 仓库产生冲突。
3. **分 OS Ansible Roles / 收敛引擎**：

| 目标平台 | 收敛机制 | 包管理后端 | 幂等与安全约束 |
| --- | --- | --- | --- |
| **macOS** | `ansible-pull -U <gitops-repo> -C <pinned-ref> local-darwin.yml --tags install,configure,validate` | Homebrew（`community.general.homebrew`）、`mise`、`pnpm`、`uv` | 默认先执行 `--check --diff` 预览；禁止需要无确认 `sudo` 的破坏性系统改动 |
| **Linux / Cloud-Web（多用户共享主机）** | `ansible-pull -U <gitops-repo> -C <pinned-ref> local-linux.yml`（**强制限定用户级隔离目录** `/mnt/xworkmate/tenants/<tenantId>/<accountId>/env/mise` + 会话 `PATH` 注入） | `mise`（用户级首选，零 root）、SHA256 校验不可变二进制 | **严禁普通 Cloud-Web 用户执行系统级 `apt install` 或授予 `sudo`**；互不干扰、不污染宿主机全局环境；严格遵守不可变版本 Pinning |
| **Windows** | **双轨制**：① 原生 `xworkmate-env-reconcile.ps1`（消费同份 `desired-env.yaml` + `tool-catalog.yaml`，幂等调用 `winget` / `scoop` / `mise`）；② 若启用 WSL2，可在 WSL2 内运行标准 `ansible-pull` | `winget`、`scoop`（可复用 `ai-workspace-lab/scoop-bucket`）、`mise` | 解决 Ansible 控制端不支持原生 Windows 的限制，保持同契约体验且不强依赖 WSL2 |

### 3.2 双向对齐交互闭环

```mermaid
sequenceDiagram
    participant Local as "本地 XWorkmate.app (macOS)"
    participant Bridge as "xworkmate-bridge (/acp/rpc)"
    participant DB as "PostgreSQL (xworkmate_meta)"
    participant Vault as "Vault KV v2"
    participant Cloud as "Cloud-Web (Linux, 零 sudo)"

    Local->>Local: "用户授权扫描 CLI (名+版本) / Skills / Workspace 元数据"
    Local->>Bridge: "xworkmate.env.snapshot.push (零密钥)"
    Bridge->>DB: "写入 (tenant_id, account_id, device_id) 快照"

    Cloud->>Bridge: "xworkmate.env.diff.get (compare local vs cloud-web)"
    Bridge->>DB: "计算双向差异 (本地有/云端缺, 云端有/本地缺)"
    Bridge-->>Cloud: "返回 Diff + 推荐对齐 Plan (Dry-Run)"

    Note over Cloud: "用户勾选要补齐的工具 / Skills / 插件并确认"
    Cloud->>Bridge: "xworkmate.env.desired.upsert (持久化个人期望清单)"
    Cloud->>Cloud: "在 tenants/<tenant>/<account>/env/mise 下执行 --check -> 应用"
    Cloud->>Vault: "短期 Scoped Token 按需读取 secretRefs (仅内存态, no_log)"
    Cloud->>Bridge: "重扫上报 xworkmate.env.snapshot.push (对齐验收闭环)"
```

---

## 4. Vault 零落盘敏感信息、账号配额与 `XWMBE2` 后量子加密归档

### 4.1 Vault KV v2 路径与零落盘访问模型

遵循环境优先的 Vault KV v2 路径布局，按环境、租户与账号严格隔离：

```text
kv/<env>/users/<tenantId>/<accountId>/cli        # 用户 CLI 凭证 (如 GH_TOKEN, GEMINI_API_KEY)
kv/<env>/users/<tenantId>/<accountId>/mcp        # MCP Server 敏感凭证
kv/<env>/users/<tenantId>/<accountId>/backup     # 外部对象存储 / WebDAV 自定义目标凭证
kv/<env>/users/<tenantId>/<accountId>/pqc-kek    # 后量子归档私钥包裹材料 (KEK)
```

- **认证边界**：桌面端与 Cloud-Web **均不持有长期 Vault Root Token**。基于 `accounts.svc.plus` 身份体系签发的短期 JWT/OIDC 声明，通过 `xworkmate-bridge`（或 Vault JWT Auth Role 绑定 `tenant_id` + `account_id` claims 模板）换取**仅限本人前缀 `kv/<env>/users/{{identity...}}/*`、TTL 15 分钟**的短期 Vault Token。
- **隔离门禁**：同租户账号 A 访问账号 B 路径必须返回 `HTTP 403`；`uat` 与 `prod` 路径严格不可互访。
- **运行态使用**：Ansible 与 CLI 执行时通过 `vault kv get` 动态注入进程环境变量（`no_log: true`）或内存态句柄，退出即销毁，不落盘持久化 `.env`。

### 4.2 账号隔离与存储配额治理（JuiceFS + 对象存储）

沿用已落地的 `/mnt/xworkmate/tenants/<tenantId>/<accountId>/...` 路径隔离，在 `xworkmate-bridge` 层新增统一 **Quota Guard Middleware**：

- **PostgreSQL 账本表（位于 `xworkmate_meta` schema）**：
  - `xworkmate_meta.account_storage_quotas`：记录热空间（JuiceFS）、冷归档（对象存储）、单对象上限、每日写入流量、保留快照数等上限。
  - `xworkmate_meta.account_storage_usage`：记录实时用量并支持定期对账任务。
- **分级默认配额**（可通过 OpenFeature / 订阅计划动态调整）：
  - `free`：热 1 GB / 归档 5 GB / 保留 7 天
  - `pro`：热 10 GB / 归档 100 GB / 保留 90 天
  - `team`：自定义配额 + 支持 BYOS（自有 S3 / R2 / 云盘）
- **硬拦截与优雅降级**：在 `workspace.file.put`、`backup.archive.put` 写入前执行配额校验，超额返回结构化 RPC 错误 `-32010 quota_exceeded`（附当前已用/上限与可清理历史归档列表），不破坏已有数据。

### 4.3 后量子高强度加密归档（`XWMBE2` 混合 PQC 信封）

在现有 `dsh-daily-backup` 的 `XWMBE1`（`HKDF-SHA256 + AES-256-GCM`）之上，升级定义下一代 **`XWMBE2` 混合后量子加密信封**：

| 密码组件 | 算法选型 | 安全设计依据 |
| --- | --- | --- |
| **混合密钥封装（Hybrid KEM）** | **`ML-KEM-1024`（NIST FIPS 203，Level 5）+ `X25519`** | 同时抵御量子计算（Harvest-Now-Decrypt-Later）与经典攻击；任意单一原语未被攻破即保持机密性 |
| **密钥派生（KDF）** | **`HKDF-SHA-512`**（绑定 `salt` + `kem_ct` + `tenantId/accountId/archiveId` 域分离上下文） | 512-bit 摘要在 Grover 算法下仍具备 256-bit 抗碰撞与前像强度 |
| **分块内容加密（Chunked AEAD）** | **`AES-256-GCM`**（256-bit DEK，每 4 MiB 一块，独立 Nonce + AAD 绑定 `chunkIndex` / `isFinal`） | AES-256 具备 128-bit 后量子安全余量；流式分块避免大归档 OOM，防截断与重排 |
| **抗量子完整性签名** | **`ML-DSA-65`（NIST FIPS 204）+ `Ed25519` 混合签名**（覆盖 Manifest + Chunk Merkle Root） | 防对象存储/云盘侧静默篡改、替换或回滚攻击 |
| **密钥托管与灾备恢复** | 归档公钥缓存在元数据（支持离线备份）；解密私钥经包裹后存于 Vault `kv/<env>/users/<tenant>/<account>/pqc-kek`；支持可选 **Argon2id 用户恢复口令** 双路解封（BYOK / 零知识恢复） | 即使对象存储/云盘全量泄露，无 Vault KEK 或恢复口令仍无法解密；支持 `keyVersion` 无痛轮换 |

**跨语言互通与平滑迁移**：采用中立密码抽象层（不绑定专有云 KMS SDK）。Go（`xworkmate-bridge`，Go 1.24+ 原生 `crypto/mlkem`）与 Node.js（`@noble/post-quantum` 或 OpenSSL 3.5+ 原生 ML-KEM）共享同一份 `XWMBE2` Header / Chunk 规范；过渡期内保留 `XWMBE1` 只读解密兼容以便历史归档平滑迁移，并明确退场时间窗口。

---

## 5. 插件职责边界与现有体系复用

在不修改 `@deepseek-ai/*` 内核、不向核心引入任何厂商 SDK 的前提下，按单一职责边界复用与扩展：

| 组件 | 归属 / 形态 | 核心职责与复用关系 |
| --- | --- | --- |
| **`@ai-workspace-lab/dsh-env-sync`**（新增） | 独立可选插件（Desktop + Cloud-Web 双向挂载） | **Host 侧**：白名单 CLI / Skills / Workspace 只读扫描器、脱敏器、Diff 引擎、分 OS 对齐执行器（Dry-Run 预览 + 用户确认）、Vault 键存在性探测；**UI 侧**：提供「环境对齐（Local ⇄ Cloud-Web）」视图、差异表、缺失密钥提示与配额仪表盘 |
| **`@ai-workspace-lab/dsh-xworkmate-account`**（复用） | 现有插件 | 唯一认证真值与 `/acp/rpc` 通道提供方，零重复认证 |
| **`@ai-workspace-lab/dsh-cloud-handoff`**（增强） | 现有插件 | 在「一键云端接力」时触发可选环境兼容性预检（例如提示“云端缺少 `packer@1.16.3`，是否先执行对齐”） |
| **`dsh-daily-backup` & `dsh-profile-backup-rollback-and-cloud-sync`**（升级） | 现有插件 | 加密信封升级至 `XWMBE2`（混合 PQC），接入统一配额上报，保留 JuiceFS + S3 / R2 / 云盘多目标 |
| **`xworkmate-bridge`**（扩展） | Go 统一网关 | 新增 `xworkmate.env.*` RPC 族（`snapshot.push`、`snapshot.list`、`diff.get`、`desired.get/upsert`、`reconcile.plan`、`quota.get`）、Quota Guard Middleware 与 Vault 短期凭证换票代理 |
| **`playbooks/roles/xworkmate_dev_env/`**（新增） | Config-as-Code 角色 | 承载公共 `tool-catalog.yaml` 与幂等分 OS 收敛任务（`darwin.yml`、`linux.yml`、`windows_manifest.yml`） |

---

## 6. 已冻结架构决策（ADR 记录）

以下 3 项关键边界决策已于 **2026-12-29** 经评审正式确认，作为 Phase 1–4 的强制实现基线：

| 编号 | 决策主题 | 已确认结论 | 决策依据 |
| --- | --- | --- | --- |
| **ADR-01** | **PostgreSQL 元数据落库形态** | 复用现有业务 PostgreSQL 实例，创建**独立 schema `xworkmate_meta`**（遵循三权分立，配置独立最小权限业务读写账号与只读审计账号） | 与账号/计费核心表逻辑解耦，降低运维成本同时满足最小权限与审计隔离 |
| **ADR-02** | **用户级 GitOps 期望清单存放形态** | 公共 `tool-catalog.yaml` 与分 OS Ansible Roles 放入 GitOps 仓库；个人 `desired-env.yaml` **权威存于 DB（`xworkmate_meta`）**，支持按需可选导出至用户个人 GitOps 仓库 | 兼顾公共基础设施的 GitOps 不可变审计性，避免大量用户并发写公共 Git 仓库造成冲突与隐私外泄 |
| **ADR-03** | **Cloud-Web 工具补齐权限边界** | 在多用户共享的 Linux Cloud-Web 主机上，工具对齐强制限定在**用户级隔离目录** `/mnt/xworkmate/tenants/<tenantId>/<accountId>/env/mise` + 会话 `PATH` 注入，**零 `sudo`、禁止系统级 `apt install`** | 严格遵守最小权限与三权分立，防止跨租户工具版本互相污染及主机提权风险 |

---

## 7. 四阶段交付路线图、验收标准与开关回滚

| 阶段 | 范围与核心交付 | 验收标准（DoD） | 独立开关与回滚方式 |
| --- | --- | --- | --- |
| **Phase 1：双向环境感知与元数据入库（只读视图）** | ① `xworkmate_meta` schema（`env_snapshots`、`env_desired_profiles`、`account_storage_quotas`、`account_storage_usage`）；② `xworkmate-bridge` 新增 `xworkmate.env.snapshot.{push,list}` 与 `diff.get`（严格 `<tenantId>/<accountId>` 隔离）；③ `@ai-workspace-lab/dsh-env-sync` 只读扫描器 + Zero-Secret 脱敏单测；④ Desktop + Cloud-Web 双端对比表 UI | macOS 本地与 `xworkmate-cloud.svc.plus` 可互见 CLI 名/版本、Skills 与工作空间元数据；单测证明零绝对路径/密钥泄露，跨账号访问返回 `403` | OpenFeature Flag `xworkmate_env_sync_enabled`（默认仅内部白名单开启；关闭即卸载路由与 UI） |
| **Phase 2：GitOps Tool Catalog + 分 OS `ansible-pull` 对齐** | ① `playbooks/` 建立 `tool-catalog.yaml` 与 `roles/xworkmate_dev_env/`（macOS Brew/mise + Linux 用户级 `env/mise`）；② Windows 原生 PowerShell 幂等对齐脚本（`winget`/`scoop`/`mise`）；③ `dsh-env-sync` Dry-Run 预览 → 确认执行 → 重扫闭环；④ 接入 `dsh-cloud-handoff` 预检 | macOS ↔ Cloud-Web 双向补齐 3+ 常见 CLI（如 `jq`、`ripgrep`、`go`）幂等执行两次，第二次 `changed=0`；Cloud-Web 全程零 `sudo`；`ansible-playbook --syntax-check` 与单测全绿 | `xworkmate_env_reconcile_enabled`；对齐前自动保存 LKG Profile 快照，失败不破坏现有工具链 |
| **Phase 3：Vault KV 账号隔离与运行态零落盘注入** | ① Vault policy 模板与短期 JWT/OIDC 换票路径 `kv/<env>/users/<tenantId>/<accountId>/*`；② `dsh-env-sync` 与 Ansible 接入 `vault://` 逻辑引用（运行时按需拉取、`no_log: true`）；③ 越权拒绝自动化测试 | 本地写入敏感配置入 Vault 后，Cloud-Web 运行时可直接 `vault kv get` 生效；磁盘/日志/Git/DB 扫描明文密钥命中数为 `0`；跨账号/跨环境/无 token 全 `403` | `xworkmate_vault_user_kv_enabled`；关闭即退回手动本地 Keychain 模式 |
| **Phase 4：配额治理 + `XWMBE2` 后量子加密归档** | ① `xworkmate-bridge` 上线 Per-Account Quota Guard 与对账任务；② 实现 `XWMBE2`（`ML-KEM-1024 + X25519` + `HKDF-SHA-512` + 分块 `AES-256-GCM` + `ML-DSA-65 + Ed25519` 签名）跨 Go/Node 互通测试向量；③ 接入 `dsh-daily-backup`、Vault `pqc-kek` 与可选 Argon2id 恢复口令 | Go 与 Node 互加互解通过测试向量；超配额准确拦截返回 `-32010`；篡改任一密文分块或跨账号重放均验签失败；`XWMBE1` 历史归档可只读平滑读取 | `xworkmate_pqc_archive_v2` & `xworkmate_storage_quota_enforce`；可按账号灰度切回 `XWMBE1` |
