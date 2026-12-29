---
title: "Scenario Whitepaper (engineering): 5-Platform Build, Test & Release Loop (multi-platform-release-loop)"
description: "Technical whitepaper for XWorkmate's 7th general-purpose built-in AgentTeams scenario: coordinating local Mac and remote Linux/Windows nodes via Fastforge and AgentTeams to complete 5-platform packaging, full regression testing, 3-store compliance audits, and human-gated Distribution catalog reconciliation."
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-scenario-engineering-multi-platform-release-loop
status: published
tags:
- xworkmate
- agent-teams
- engineering
- fastforge
- multi-platform
- release
- app-store-compliance
- whitepaper
---

# Scenario Whitepaper (`engineering`): 5-Platform Build, Test & Release Loop (`multi-platform-release-loop`)

> [!NOTE]
> This document is the reference technical whitepaper for **XWorkmate's 7th general-purpose AgentTeams scenario (implemented and merged in code)**, under the **`engineering`** category.
> The scenario definition originates from a single source of truth in `agent-teams-catalog.ts`, `scenario-config-dimensions.ts`, and the companion plugin `@ai-workspace-lab/dsh-release-agent-loop`. All default core dependencies use the **MIT open-source free license**.

---

## 1. Background & Scenario Positioning

Cross-platform desktop and mobile applications (covering **macOS, iOS, Android, Windows, and Linux**) face four recurring engineering friction points during releases:

1. **Fragmented Multi-Platform Versions & Signing State**: `pubspec.yaml` version/Build ID values easily drift out of sync with native configs across the five platforms (Xcode `Info.plist` / Android `build.gradle` / MSIX / AppImage), or collide with previously occupied immutable tags.
2. **Complex Hybrid Compute Node Scheduling**: macOS/iOS builds must be signed and packaged on a local or dedicated Apple Silicon node, while Linux and Windows packages are typically built in parallel on remote build nodes. Manually switching terminals easily causes missed tests or artifact checksums.
3. **High 3-Store Compliance Bars**: Apple App Store (e.g., `2.1` / `3.1.1` / `5.4` / `5.1.1(v)`), Google Play Data Safety, and Microsoft Store MSIX manifests each enforce strict review red lines where a single oversight triggers rejection.
4. **Error-Prone Checksum & Distribution Catalog Reconciliation**: Without automated verification across 64-character SHA256 artifact ledgers, GitHub Release assets, and `distribution` catalog PRs, public download links can return 404 or mismatched checksums.

`multi-platform-release-loop` codifies "version preflight -> hybrid-node 5-platform build & test -> 3-store compliance & SHA256 verification -> human-gated release & Distribution reconciliation" into a standardized **4-Bot release engineering loop**.

---

## 2. Scenario Metadata (`AgentTeamScenarioTemplate` Contract)

| Field | Contract Configuration Value |
| :--- | :--- |
| `id` | `multi-platform-release-loop` |
| `category` | `engineering` (Chinese: `工程协同` / English: `Engineering`) |
| `badgeZh` / `badgeEn` | `五端发版` / `5-Platform Release` |
| `titleZh` | `五端协同构建 & 合规发版闭环` |
| `titleEn` | `5-Platform Build, Test & Release Loop` |
| `summaryZh` | `基于 Fastforge 与 AgentTeams 协同调度本地 Mac 与远程 Linux/Win 节点，完成五端打包、全量回归测试、三端商店合规审查与 Distribution 目录对账。` |
| `summaryEn` | `Coordinate local Mac and remote Linux/Windows nodes via Fastforge & AgentTeams for 5-platform packaging, full regression tests, 3-store compliance audits, and Distribution catalog sync.` |
| `deliverableZh` | `五端构建产物 + SHA256 摘要台账 + 合规审查单 + Distribution PR` |
| `deliverableEn` | `5-Platform Artifacts + SHA256 Ledger + Store Compliance Report + Distribution PR` |
| `hasHumanGate` | `true` (forces pause at `awaiting_human_approval` pending human sign-off) |
| `source` | `curated` (Built-in curated scenario #7) |

---

## 3. Multi-Bot Collaboration Topology & Authority Boundaries

```mermaid
flowchart LR
    Pre["1. preflight-auditor (Preflight · Parity & Env · Read-only)"] --> Build["2. platform-builder (Builder · 5-Platform Build & Tests · Isolated worktree + Hybrid Nodes)"]
    Build --> QA["3. qa-compliance (QA-Compliance · Store Audit & SHA256 · Read-only)"]
    QA --> Pub["4. release-publisher (Publisher · Pause at awaiting_human_approval Gate)"]
    Pub -. "After human sign-off: open Distribution PR & verify public links" .-> Dist["Distribution Catalog Sync & Public Download Check (HTTP 200/302 + SHA256)"]
```

### Role Responsibilities & Operational Boundaries

| Role ID | Chinese / English Label | Permission Boundary | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| `preflight-auditor` | `Preflight (版本与环境预检)` / `Preflight (Parity & Env)` | **Strictly read-only** | Verify `pubspec.yaml` version and Build ID parity across macOS, iOS, Android, Windows, and Linux native configs; check Fastforge / Flutter / Signing toolchain readiness; block duplicate `(appRepo, tag, buildNumber)` tag collisions. |
| `platform-builder` | `Builder (五端构建与测试)` / `Builder (5-Platform Build)` | **Isolated `worktree` + hybrid-node execution** | Dispatch parallel builds across local Mac (macOS `dmg`/`pkg`/`zip` & iOS `ipa`), remote Linux (Linux `appimage`/`deb`/`rpm` & Android `apk`/`aab`), and remote Windows (`exe`/`msix`/`zip`); execute `flutter analyze`, `flutter test`, and `go test`; record full 64-character SHA256 digests. |
| `qa-compliance` | `QA-Compliance (合规与摘要核验)` / `QA-Compliance (Store Audit)` | **Strictly read-only** | Audit Apple App Store (`2.1` / `3.1.1` / `5.4` / `5.1.1(v)`), Google Play Data Safety, and Windows MSIX identity manifests; verify completeness of the 64-character SHA256 artifact ledger. |
| `release-publisher` | `Publisher (人工闸门与分发)` / `Publisher (Human Gate)` | **Human approval gate prerequisite** | Pause at `awaiting_human_approval` pending human sign-off; once approved, open the `distribution` catalog PR, spot-check public download URLs for HTTP `200`/`302` and SHA256 parity, and emit a redacted release report. |

> [!IMPORTANT]
> **Immutable Release Red Line**: Any attempt to overwrite an already published `(appRepo, tag, buildNumber)` must be rejected during preflight. Without explicit approval past `awaiting_human_approval`, creating official Releases, merging `distribution` catalog PRs, or submitting to app stores is strictly prohibited.

---

## 4. Plugin & Skills Dependency Inventory (Open-Source Free First)

### 4.1 Plugin Dependencies

| Plugin Name | Flag | Role | License & Copyright | Upstream / Mirror Repository | Cost Notes |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `@nanmicoder/dsh-agent-teams` | `required: true` | 4-Bot release pipeline orchestration and collaboration panel | **MIT** · `Copyright (c) 2026 程序员阿江 (Relakkes)` | https://github.com/NanmiCoder/dsh-agent-teams (Distro: https://github.com/ai-workspace-lab/dsh-agent-teams) | Open-source free, built into XWorkmate |
| `@ai-workspace-lab/dsh-release-agent-loop` | Companion Core | 5-platform builds, store compliance audit, 64-char SHA256 verification, and immutable release gate toolkit | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-release-agent-loop | Open-source free (standalone L3 plugin, install on demand) |
| `@ai-workspace-lab/dsh-subagent-acp` | Recommended | Dispatch isolated subagents over ACP for worktree fixes and cross-node build verification | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-subagent-acp | Open-source free (standalone L3 plugin, install on demand) |
| `@ai-workspace-lab/dsh-connectors` | Recommended | GitHub Releases / Actions connector and remote MCP bridge | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-connectors | Open-source free, built into XWorkmate |
| `dsh-slack` | Optional | Slack Socket Mode `#finops` approval broadcasts and audit trail | **MIT** · `Copyright (c) 2026 STARDUSTLC666` | https://github.com/STARDUSTLC666/dsh-slack | Open-source free, built into XWorkmate |

### 4.2 Required Skills

| Skill Name | Flag | Core Constraints | License & Copyright | Upstream Archive Location |
| :--- | :---: | :--- | :--- | :--- |
| `app-store-release-playbook` | `required: true` | Review compliance, asset dimensions, and metadata validation across Apple App Store / Microsoft Partner Center / Google Play | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/app-store-release-playbook`) |
| `ci-cd-workflow-spec` | Recommended | CI/CD separation of duties, immutable artifacts, least-privilege OIDC, and anti-false-green gates | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/ci-cd-workflow-spec`) |
| `multi-environment-delivery-and-release` | Recommended | Multi-environment release isolation, tagging governance, and upgrade/rollback policies | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/multi-environment-delivery-and-release`) |

---

## 5. Workspace Bindings & 7-Dimension Scenario Configuration Contract

### 5.1 Bound Workspaces (`workspaces`)

| Workspace ID | Chinese / English Label | Path Hint (`pathHint`) | Role (`role`) | Read-Only (`readOnly`) |
| :--- | :--- | :--- | :--- | :---: |
| `xworkmate-app` | XWorkmate 构建工作树 / XWorkmate Worktree | `xworkmate-app` | `worktree` | `false` |
| `distribution` | Distribution 分发目录 / Distribution Catalog | `distribution` | `worktree` | `false` |
| `xworkmate-bridge` | Bridge 兼容校验仓 / Bridge Repo | `xworkmate-bridge` | `reference` | `true` |

### 5.2 7-Dimension Scenario Configuration Details (`CURATED_SCENARIO_CONFIG_DIMENSIONS['multi-platform-release-loop']`)

| Dimension | Config Item ID | Contract Details |
| :--- | :--- | :--- |
| **1. Knowledge Bases (`knowledgeBases`)** | `release-compliance-checklist` | 3-store compliance and Fastforge release handbook (`sourceHint: docs/README_TESTING.md`, `scope: local`, `readOnly: true`) |
| **2. Automations (`automations`)** | `release-tag-pipeline` | Manually triggered 5-platform release build (`schedule: manual`, `owner: xworkmate`, `mode: human-gated`) |
| **3. Task Ingestions (`taskIngestions`)** | `git-release-branch` | Release branch and distribution catalog state (`source: dsh-release-agent-loop`, `triggerType: manual`) |
| **4. Skills (`requiredSkills`)** | — | `app-store-release-playbook` (required), `ci-cd-workflow-spec` (recommended), `multi-environment-delivery-and-release` (recommended) |
| **5. MCP Services (`mcpServices`)** | `github-release-mcp` | GitHub Releases / Actions MCP (`endpoint: https://api.githubcopilot.com/mcp/`, `authRef: GITHUB_TOKEN / OIDC`, `readOnly: false`, `required: true`) |
| **6. Message Channels (`messageChannels`)** | `slack-release-gate` | Slack `#finops` approval broadcast (`provider: slack`, `target: #finops`, `botIdentity: @XWorkmate FinOps`, `mode: Socket Mode (dsh-slack)`, `authRef: DSH_SLACK_TOKEN`) |
| **7. Collaboration Topology (`collaboration`)** | Orchestration & Gate Policy | Topology: `Preflight -> Builder (Mac/Linux/Win parallel) -> QA-Compliance -> Publisher (Human Gate)`; `threadIsolation: true`, `maxBotRelays: 4`; Approval gate: `Pause at awaiting_human_approval and open Distribution PR only after human confirmation` |

---

## 6. Reusable Bilingual Launch Prompt Templates

* **Chinese Launch Template (`promptZh`)**:
  > 请作为 AgentTeams Captain 启动「五端协同构建 & 合规发版闭环」，严格按 4 阶段 DAG 协同调度：
  > 1. Preflight（只读）：核对 pubspec.yaml 版本号与 Build ID 在 macOS、iOS、Android、Windows、Linux 五端原生配置的一致性，检查 Fastforge / Flutter / Signing 就绪状态并阻断重复 Tag；
  > 2. Builder（隔离 worktree + 混合节点）：并行调度本地 Mac（macOS dmg/pkg/zip & iOS ipa）、远程 Linux（Linux appimage/deb/rpm & Android apk/aab）与远程 Windows（exe/msix/zip），跑通 flutter analyze / flutter test / go test 并记录 64 位 SHA256；
  > 3. QA-Compliance（只读）：审查 Apple App Store（2.1 / 3.1.1 / 5.4 / 5.1.1(v)）、Google Play Data Safety 与 Windows MSIX 清单，核验全量产物 SHA256 台账；
  > 4. Publisher（人工审批闸门）：停在 awaiting_human_approval 等待人工放行，确认后提交 Distribution 目录 PR、抽检公开下载链接 HTTP 200/302 与 SHA256 一致性并输出脱敏发版报告。

* **English Launch Template (`promptEn`)**:
  > Act as AgentTeams Captain and launch the "5-Platform Build, Test & Release Loop" 4-stage DAG:
  > 1. Preflight (read-only): verify pubspec.yaml version+build parity across macOS, iOS, Android, Windows, and Linux native configs, validate Fastforge/SDK readiness, and prevent immutable tag collisions;
  > 2. Builder (isolated worktree + hybrid nodes): fan out builds and test suites across local Mac (macOS dmg/pkg/zip & iOS ipa), remote Linux (Linux appimage/deb/rpm & Android apk/aab), and remote Windows (exe/msix/zip), recording 64-char SHA256 digests;
  > 3. QA-Compliance (read-only): audit Apple App Store (2.1, 3.1.1, 5.4, 5.1.1(v)), Google Play Data Safety, and Windows MSIX identity alongside the SHA256 artifact ledger;
  > 4. Publisher (Human Approval Gate): pause at awaiting_human_approval for sign-off before opening the Distribution catalog PR, verifying public HTTP 200/302 + SHA256 parity, and emitting a redacted release report.

---

## 7. Acceptance Gates & Security Red Lines

1. **Real Green Builds & Tests Across All 5 Platforms**: `flutter analyze`, `flutter test`, and backend compatibility `go test` must execute and pass on real nodes. Skipping failing assertions or substituting stub artifacts to fake passing status is forbidden.
2. **SHA256 & Immutable Tag Gate**: Every 5-platform artifact (`dmg`/`pkg`/`zip`/`ipa`/`appimage`/`deb`/`rpm`/`apk`/`aab`/`exe`/`msix`) must carry a complete 64-character SHA256 digest, and post-release spot checks of public distribution URLs must return HTTP `200`/`302` with exact digest parity against the ledger.
3. **Auto-Redacted Release Report & Human Approval**: `dsh-release-agent-loop` enforces a pause at `awaiting_human_approval` (`humanApproved: true`) before any write operation executes; release reports must never contain plaintext Bearer Tokens, GitHub Tokens, Vault Tokens, signing certificate passwords, or private key contents.
