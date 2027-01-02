---
title: dsh-litellm-panel × Vault KV × dsh-xworkmate-account 架构统一与实施记录
description: 记录 One Account · Run Anywhere 安全打通架构诊断（5 项差距清单）、Vault KV v2 零落盘内存注水与登出清场、Cloud-Web 租户隔离 /litellm-panel/vault、dsh-litellm-panel 内置聚合 3 个云供应商并从默认内置移出的方案及阶段 1+2 实施验收记录。
entity: xworkmate
doc_type: reference
lang: zh
slug: xworkmate-dsh-distro-08-litellm-vault-account-unification
status: published
updated: 2027-01-02
author: 潘海涛
tags:
- xworkmate
- deepseek-harness
- litellm
- vault
- security
- architecture
---

# `dsh-litellm-panel` × Vault KV × `dsh-xworkmate-account` 架构统一与实施记录

> [!NOTE]
> 本文记录 **XWorkmate DSH 发行版**（基线 `dsh@0.4.0-rc.1` / `xworkmate-app` `origin/main` `5020fecb`）中将 `dsh-litellm-panel` 的 Vault KV 同步与 `@ai-workspace-lab/dsh-xworkmate-account` 安全打通、聚合替代 3 个独立云供应商插件（`google-aistudio`、`nvidia-nim`、`ollama-cloud`）并将其从默认内置移出的完整架构诊断、规划设计与阶段 1+2 本地实施验收记录。所有文档与代码均不含任何明文密钥或本机绝对路径。

---

## 一、架构诊断与 5 项核心差距清单

| 维度 | 改造前现状（已核实源码） | 缺口 / 风险 | 当前状态 |
| :--- | :--- | :--- | :--- |
| 1. 写入后跨端自动恢复（Hydration） | 仅有 `vault.list` / `vault.put` / `vault.delete`；写入时仅注入当前进程 `process.env` 与 `ctx.credentials`，换机或重启不会自动拉回 | 换机登录后 `litellm.key` 与外部 Provider Key 为空，仍需手动粘贴，违背 One Account · Run Anywhere | **阶段 1 已完成**（监听 `svcplus-account/state-changed`，`syncStatus === 'ready'` 自动从 Vault 拉回内存） |
| 2. 零落盘与登出清场 | `store.js` 仍把 LiteLLM Virtual Key 明文落盘到 `resource-center/litellm.key`（0600）；未订阅 `signed-out` / `session-expired` | 登出或切账号后，`process.env` / `ctx.credentials` / `litellm.key` 残留上一账号密钥（跨账号串 Key 风险） | **阶段 1 已完成**（Vault 注水成功后清除 `litellm.key`；订阅登出与会话过期事件全量清零） |
| 3. 桌面端与 Cloud-Web 路径分裂 | `dsh-litellm-panel/lib/index.js` 在 Cloud-Web 重复手写 `resolveCloudBridgeCredentials`；`vault.put/delete` 仅限 `admin`/`operator` | 认证、缓存与脱敏逻辑两处分叉；普通个人账号在 Cloud-Web 无法管理本人隔离 Vault KV | **阶段 1 已完成**（统一收口至 `svcplusAccount.invokeCloudSync`；新增租户隔离路由 `/litellm-panel/vault`） |
| 4. 替代 3 个 cloud-provider 的直连/聚合能力 | `PRESET_VAULT_KEYS` 缺 `NVIDIA_API_KEY`、`OLLAMA_API_KEY`（冗余了 `ANTHROPIC_API_KEY` 与重复 `GOOGLE_AI_STUDIO_API_KEY`）；仅往 `llm-pi-ai` 写单个 `litellm` provider | 无 LiteLLM 网关或离线桌面用户移除 3 个内置 Provider 后将无法直连三家模型 | **阶段 1 + 2 已完成**（新增 `direct-providers.js` 与双来源模型管理；6 预设收敛；3 插件迁至 `optionalPlugins`） |
| 5. 上游仓库与 App 内置包漂移 | `shipyard-products/dsh-litellm-panel` 独立仓库停在旧版（无 Vault KV、无多租户只读视图） | 后续发版容易两边分叉，`awesome-dsh-plugin` 商店也未同步 | **阶段 3 待办** |

---

## 二、`One Account · Run Anywhere` 安全打通架构

核心原则：**身份唯一归口 `dsh-xworkmate-account`，密钥唯一归口 Vault KV，本地零明文落盘，登出即刻清零。**

```mermaid
flowchart TB
    Account["dsh-xworkmate-account (svcplusAccount)<br/>唯一身份与 Broker 出口"]
    Bridge["xworkmate-bridge (/acp/rpc)<br/>vault_user_kv_rpc.go (TTL ≤ 900s)"]
    Vault["Vault KV v2<br/>vault://kv/<env>/users/<tenantId>/<accountId>/cli"]
    Panel["dsh-litellm-panel<br/>Zero-Disk Hydration + 登出清场"]
    ModeA["模式 A: LiteLLM 统一网关<br/>(providerId: litellm · 模型/MCP/Skills/消耗)"]
    ModeB["模式 B: 内置直连聚合<br/>(google-aistudio / nvidia-nim / ollama-cloud)"]

    Account -->|"invokeCloudSync(method, params, { req })"| Bridge
    Bridge -->|"按 TenantID + AccountID 强隔离"| Vault
    Vault -->|"list -> get (仅内存)"| Panel
    Account -. "state-changed / signed-out / session-expired" .-> Panel
    Panel --> ModeA
    Panel -->|"configEditor -> llm-pi-ai"| ModeB
```

### 安全边界设计

1. **统一身份归口**：移除 `dsh-litellm-panel/lib/index.js` 中重复的 `resolveCloudBridgeCredentials` 与裸 `/acp/rpc` 请求；桌面端（Keychain `BRIDGE_AUTH_TOKEN`）与 Cloud-Web（Reverse-SSO `xc_session`）全部统一委托给 `svcplusAccount.invokeCloudSync(method, params, { req })`。
2. **Cloud-Web 会话短缓存与错误脱敏**：`SvcPlusAccountService` 内置私有 `#resolveCloudSsoBridgeAuth`（30 秒 SHA-256 cookie-keyed 缓存，上限 128 项，在 `signOut` 与 `dispose` 时清理）；所有错误输出自动脱敏 `xc_session`、`bridgeToken` 与 `params.value`。
3. **租户权限分层（解决「个人可用 Vault，但不碰平台网关管理」）**：
   - 平台网关管理路由 `/litellm-panel` 继续严格限制为 `admin` / `operator`（非管理员返回 `403`）。
   - 个人 Vault 路由 `/litellm-panel/vault` 对桌面 loopback 与任意已认证 Cloud-Web SSO 角色开放（Cloud-Web 未登录返回 `401`，`sec-fetch-site: cross-site` 返回 `403`）。
   - `canApplyVaultSecretToRuntime(req, verifiedSso)`：仅桌面 loopback、`DSH_WORKSPACES_MODE === 'space'`、或 `admin`/`operator` 才允许将密钥同步进运行态 `process.env`；共享宿主下的 Cloud-Web 普通租户仅读写本人隔离 Vault KV 路径，零污染宿主共享 `process.env`。
4. **Zero-Disk Hydration 与登出清零**：
   - 监听 `svcplus-account/state-changed`：一旦 `status === 'signed-in' && syncStatus === 'ready'`，自动执行 `xworkmate.vault.secret.list` → `xworkmate.vault.secret.get` 注入内存 `process.env` + `ctx.credentials`，并在 `LITELLM_API_KEY` 就绪后立即调用 `store.clearKey()` 删除陈旧 `resource-center/litellm.key`。
   - 保留 `GEMINI_API_KEY` ↔ `GOOGLE_AI_STUDIO_API_KEY` 双向镜像及 `LITELLM_API_KEY` → `DSH_LITELLM_KEY` 映射。
   - 监听 `svcplus-account/signed-out` 与 `svcplus-account/session-expired`：立即 `wipeAccountSecrets()` 清空所有已注水环境变量、`ctx.credentials`、本地 `litellm.key` 并停止已挂载的 MCP 子插件。

---

## 三、聚合替代 3 个 Cloud Provider 与默认内置移除方案

### 3.1 预设但非强制的快捷 API Key 按钮列表

`PRESET_VAULT_KEYS`（仅快捷填充，后端仍支持任意大写自定义 `KEY_NAME` 与 `GEMINI_API_KEY` ↔ `GOOGLE_AI_STUDIO_API_KEY` 双向镜像）：

- `LITELLM_API_KEY`
- `GEMINI_API_KEY`
- `NVIDIA_API_KEY`
- `OLLAMA_API_KEY`
- `OPENAI_API_KEY`
- `OPENROUTER_API_KEY`

（已移除冗余的 `ANTHROPIC_API_KEY` 与重复的 `GOOGLE_AI_STUDIO_API_KEY` 按钮。）

### 3.2 能力对照与迁移策略

| 原默认内置插件 | 协议 / Base URL | Vault Key | `dsh-litellm-panel` 内置形态 | 发行版归属 |
| :--- | :--- | :--- | :--- | :--- |
| `@ai-workspace-lab/dsh-aistudio-cloud-provider` | `https://generativelanguage.googleapis.com/v1beta/openai`（`AIza` / `AQ.` 格式识别） | `GEMINI_API_KEY`（别名 `GOOGLE_AI_STUDIO_API_KEY`） | 模型页直连供应商 `google-aistudio`（拉取 `/models`、勾选写入 `llm-pi-ai`、停用） | 移出默认内置，登记为 `optionalPlugins`（保留仓库，商店按需安装） |
| `@ai-workspace-lab/dsh-nvidia-cloud-provider` | `https://integrate.api.nvidia.com/v1` | `NVIDIA_API_KEY` | 模型页直连供应商 `nvidia-nim` | 移出默认内置，登记为 `optionalPlugins` |
| `@goodandready/dsh-ollama-cloud-provider` | `https://ollama.com/v1` | `OLLAMA_API_KEY` | 模型页直连供应商 `ollama-cloud` | 移出默认内置，登记为 `optionalPlugins` |

> [!IMPORTANT]
> 3 个独立包源码目录（`packages/dsh-aistudio-cloud-provider`、`packages/dsh-nvidia-cloud-provider`、`packages/dsh-ollama-cloud-provider`）均保留维护，且**未**加入 `RETIRED_BUNDLED_PLUGINS`，需要多账号池、429 冷却轮换或 Ollama Native `/api/chat` 的用户仍可从 DSH Market 自由安装且不被重启清除。

---

## 四、阶段 1 + 阶段 2 实施记录（本地已提交验证）

- **目标仓库**：`shipyard-products/xworkmate-app`
- **隔离分支**：`feat/litellm-vault-account-unify`（基于 `origin/main` `5020fecb`）
- **本地 Commit SHA**：`15020c4d7e268e59e262131c4b9eb01decb88d76`（17 files changed, +1880 / -570，尚未推送 / 未开 PR）

### 关键改动文件清单

1. **统一账号 Broker 与 Reverse-SSO 放行（`dsh-distro/packages/dsh-xworkmate-account`）**
   - `src/reverse-sso.ts`：新增并导出 `isTenantPersonalVaultRoute(method, pathname)`；保留 `/litellm-panel` 其余操作 `admin`/`operator` 限制。
   - `src/index.ts`：扩展 `SvcPlusAccountService.invokeCloudSync(method, params, { timeoutMs, req })`，新增 `#resolveCloudSsoBridgeAuth` 30 秒脱敏短缓存。
   - `tests/reverse-sso.test.ts`、`tests/cloud-sync.test.ts`：补充租户 Vault 路由与每请求 `xc_session` 隔离及脱敏单测。
2. **资源中心零落盘同步、租户路由与直连聚合（`dsh-distro/packages/dsh-litellm-panel`）**
   - `lib/direct-providers.js`（新增）：定义 `DIRECT_PROVIDER_PRESETS`（`google-aistudio`、`nvidia-nim`、`ollama-cloud`）及目录拉取、合并、`configEditor` 写入逻辑。
   - `lib/store.js`：增加 `directProviders` 持久化结构与 `clearKey()`。
   - `lib/index.js`：移除重复 Bridge 凭据解析，新增 `hydrateFromAccountVault()`、`wipeAccountSecrets()` 与账号生命周期事件订阅。
   - `lib/routes.js`：新增 `/litellm-panel/vault`、`canApplyVaultSecretToRuntime` 与 `direct.sync` / `direct.save` / `direct.disable` 操作。
   - `lib/client.js`：更新 6 个 `PRESET_VAULT_KEYS` 按钮、双语 `VaultApiKeySyncCard`（同时挂载到管理员与只读租户视图 `litellm` 标签）、`ModelsTab` 内 `DirectProvidersSection`。
   - `tests/vault-account-sync.test.mjs`（新增）：覆盖租户隔离 `/litellm-panel/vault`、零落盘注水与登出/过期清场、3 家直连供应商全链路及 6 预设按钮断言。
3. **发行版内置收敛与文档更新**
   - `dsh-distro/profile/package.json`、`dsh-distro/profile/compatibility.json`、`dsh-distro/distro.manifest.json`、`dsh-distro/pnpm-lock.yaml`：移除 3 个默认内置云供应商并将它们登记至 `optionalPlugins`；保留 `dsh-litellm-panel` 在桌面端与 Cloud-Web 双形态内置。
   - `dsh-distro/scripts/host.test.mjs`：更新桌面端 bundle 断言（`27 -> 24`，Cloud-Web 保持 `19`），增加 3 个 `optionalPlugins` 校验。
   - `docs/howto/api-keys-and-ai-setup.md`、`docs/architecture/litellm-vault-account-unification.md`（新增）。

### 实测验收结果

| 校验项 | 执行命令 | 结果 |
| :--- | :--- | :--- |
| `dsh-xworkmate-account` 类型/构建/测试 | `pnpm --filter @ai-workspace-lab/dsh-xworkmate-account run typecheck && build && test` | **PASS**（6 files / 41 passed） |
| `dsh-litellm-panel` 语法与单元测试 | `node --test packages/dsh-litellm-panel/tests/*.test.mjs` | **PASS**（10 passed / 0 failed） |
| Distro 全包构建 | `pnpm run build` | **PASS** |
| Host 与多租户集成测试 | `node --test scripts/host.test.mjs scripts/multi-tenant-plugins.test.mjs` | **PASS**（11 + 5 = 16 passed） |
| 发行版总门禁 | `pnpm run verify:distro` | **PASS**（`24 bundles verified, @deepseek-ai/dsh@0.4.0-rc.1, dump-config rendered 266 entries`） |

---

## 五、阶段 3 后续规划

1. **同步独立上游仓库**：将 `xworkmate-app/dsh-distro/packages/dsh-litellm-panel` 的 Vault KV、租户隔离只读视图与直连供应商聚合能力回推至 `shipyard-products/dsh-litellm-panel`，并更新 `awesome-dsh-plugin` 商店条目。
2. **非敏感配置跨端同步增强**：结合 `dsh-env-sync` 或 `xworkmate.sync.*` 同步「启用的供应商开关、选中的模型 ID、网关 Base URL」，与 Vault KV 密钥注水形成完整跨设备零配置体验。
3. **发布收敛**：在确认推送并合入 `shipyard-products/xworkmate-app` PR 后，随下一版 Desktop 与 Cloud-Web `.tar.gz` 发布并做双端实机登录 → 换机恢复 → 登出清场验收。
