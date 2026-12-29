---
title: "Scenario Whitepaper (engineering): Static Analysis, Code Quality & Architecture Governance Loop (static-analysis-arch-governance)"
description: "Technical whitepaper for XWorkmate's 10th general-purpose built-in AgentTeams scenario: a 4-Bot static analysis and tech-debt governance loop built around the 3-layer responsibility matrix (Code Quality Gate vs. Architecture Constraint Gate vs. Weekly Cleanup Audit), a 3-phase incremental rollout roadmap, and a pure open-source, zero-always-on CLI toolchain."
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-dsh-distro-scenario-engineering-static-analysis-arch-governance
status: published
tags:
- xworkmate
- agent-teams
- engineering
- static-analysis
- architecture-governance
- code-quality
- tech-debt
- open-source
- whitepaper
---

# Scenario Whitepaper (`engineering`): Static Analysis, Code Quality & Architecture Governance Loop (`static-analysis-arch-governance`)

> [!NOTE]
> This document is the reference technical whitepaper for **XWorkmate's 10th general-purpose AgentTeams scenario (implemented and merged in code)**, under the **`engineering`** category.
> The scenario definition originates from a single source of truth in `agent-teams-catalog.ts` and `scenario-config-dimensions.ts`. Core and extended dependencies strictly follow the **pure open-source free-first (MIT / Apache-2.0 / GPL-compatible CLI, zero commercial SaaS subscription lock-in, zero always-on analysis servers)** principle, and remain **org-agnostic** so they can be reused across any polyglot microservice and GitOps repository matrix.

---

## 1. Background & Scenario Positioning

As multi-repo microservices, frontend monorepos, database migration scripts, and declarative GitOps configurations evolve in parallel, relying solely on manual code review or scattered linter configs quickly degrades into four failure modes:

1. **Blurred PR Gate Boundaries & "False Green" Risk**: Putting full-repository legacy tech-debt scans directly into PR blocking gates causes "edit one line, get hundreds of historical errors"; conversely, adding `continue-on-error: true` or omitting binary checksum checks renders security and quality gates toothless.
2. **Accumulating Dead Code, Zombie Dependencies & Cross-Layer Violations**: Unused TS/Next.js exports and circular dependencies, unreachable Go functions and unauthorized cross-package imports, duplicated code blocks, legacy organization names, and deprecated Action references pile up unaddressed across daily iterations.
3. **Lack of Early Guardrails for Database DDL & GitOps Config Debt**: High-risk lock-table migrations (index creation without `CONCURRENTLY`, dangerous column type changes), unvalidated K8s/Flux CRDs, and long-standing zero-scan large indexes or zombie tables in production databases lack periodic quantitative visibility.
4. **High Operating & Licensing Cost of Commercial Static Analysis Platforms**: Traditional always-on code analysis servers both consume cluster memory and lock teams into proprietary rule plugins and commercial licenses, making them ill-suited for open-source projects and lean engineering teams.

`static-analysis-arch-governance` combines **2 read-only deep audit tracks + 1 isolated worktree incremental fix track + 1 human approval governance gate (4-Bot DAG)** on a **pure open-source CLI + GitHub Actions-driven** zero-always-on architecture, cleanly separating "PR fast quality baseline," "PR architecture boundary ratchet," and "weekly cleanup audit & hotspot ranking" so tech debt stays quantifiable, removable, and strictly monotonically decreasing.

---

## 2. Scenario Metadata (`AgentTeamScenarioTemplate` Contract)

| Field | Contract Configuration Value |
| :--- | :--- |
| `id` | `static-analysis-arch-governance` |
| `category` | `engineering` (Chinese: `工程协同` / English: `Engineering`) |
| `badgeZh` / `badgeEn` | `静态治理` / `Static Arch` |
| `titleZh` | `静态分析、代码质量与架构约束治理闭环` |
| `titleEn` | `Static Analysis, Code Quality & Architecture Governance Loop` |
| `summaryZh` | `基于纯开源 CLI 工具栈按「PR 质量门禁 / 架构约束棘轮 / 周度清理巡检」三层职责矩阵执行 4-Bot 静态治理，覆盖死代码清理、依赖边界、Flutter/Dart UI（flutter analyze / dart_code_linter）、高危 SQL/GitOps、Ansible/IaC（ansible-lint / tflint / Checkov / Trivy）与跨仓目录布局契约（ls-lint / Conftest）及 90 天重构热点排序。` |
| `summaryEn` | `Run a pure open-source CLI 4-bot governance loop across PR quality gates, architecture boundary ratchets, and weekly tech-debt audits covering dead code, dependency boundaries, Flutter/Dart UI (flutter analyze / dart_code_linter), risky SQL/GitOps, Ansible/IaC (ansible-lint / tflint / Checkov / Trivy), cross-repo directory-layout contracts (ls-lint / Conftest), and 90-day churn hotspots.` |
| `deliverableZh` | `三层静态治理矩阵 + 统一周报 Issue（可删 Top 10 / 重构热点 Top 10 / 架构债） + 隔离 worktree 修复 PR + 人工放行检查单` |
| `deliverableEn` | `3-Layer Governance Matrix + Unified Weekly Audit Issue (Deletable Top 10 / Refactor Hotspots / Arch Debt) + Isolated Worktree Fix PR + Human Sign-Off Checklist` |
| `hasHumanGate` | `true` (enforces mandatory human approval gate before promoting blocking rules, large deletion PRs, or high-risk cleanups) |
| `source` | `curated` (Built-in curated scenario #10) |

---

## 3. 4-Bot Collaboration Topology & Authority Boundaries

```mermaid
flowchart LR
    Trigger["PR Changes / Weekly Cron (Mon 01:30 UTC) / Manual Audit"] --> QA["1. quality-auditor (Quality & Dead Code Audit · Read-only)"]
    Trigger --> AG["2. arch-guard (Arch Boundary & Config/SQL Guard · Read-only)"]
    QA --> Fixer["3. cleanup-fixer (Rule Config & Safe Cleanup · Isolated worktree)"]
    AG --> Fixer
    Fixer --> Gate["4. governance-gatekeeper (Governance Gate & Weekly Report · Human Approval)"]
    Gate -. "After human sign-off: merge cleanup PR / promote Blocking gate / update weekly Issue" .-> Merge["3-Phase Gradual Convergence & Mainline Guardrails"]
```

### Role Responsibilities & Operational Boundaries

| Role ID | Chinese / English Label | Permission Boundary | Core Generalized Responsibilities |
| :--- | :--- | :--- | :--- |
| `quality-auditor` | `Quality-Auditor (质量与死代码审计)` / `Quality-Auditor (Quality & Dead Code)` | **Strictly read-only** | Inventory existing CI, tests, and static check baselines across repos; run `Knip`, `deadcode`, `golangci-lint` (`unused`/`unparam`/`gocognit`/`nestif`), `dart format --output=none --set-exit-if-changed`, `flutter analyze`, `dart_code_linter` (`check-unused-files` / `check-unused-code` / complexity), `dependency_validator`, `flutter build --analyze-size`, `jscpd`, `gitleaks`, `actionlint`, as well as `yamllint`, `ansible-lint`, `ansible-playbook --syntax-check`, `ansible-test`, `tofu fmt -check` (`validate`), and `ls-lint`; combine with 90-day `git log` churn to emit "Deletable Now Top 10" and "Refactor Hotspots Top 10", explicitly distinguishing `ok` / `skipped` / `failed` statuses (no false greens). |
| `arch-guard` | `Arch-Guard (架构边界与配置守卫)` / `Arch-Guard (Arch & Config Guard)` | **Strictly read-only** | Check cross-layer and circular dependencies (`dependency-cruiser` / `golangci-lint` `depguard` / `lakos` / `import_lint`), Flutter/Dart UI architecture and accessibility constraints (`dart_code_linter` Widget anti-patterns & nesting depth, `custom_lint` / `riverpod_lint`, `flutter_a11y_agent` WCAG audit), `Opengrep` legacy naming and unsafe pattern rules, `Squawk` / `SQLFluff` PostgreSQL migration risky DDL checks, `KubeLinter` / `kubeconform` / `flux-local` K8s and GitOps compliance, Ansible/IaC static and security checks (`tflint`, `terraform-docs --output-check`, `Checkov`, `Trivy` `trivy config`, `molecule`), cross-repo directory-layout contracts (`Conftest` OPA/Rego and in-repo `repository-layout-contract` / `unittest`), plus strictly read-only DB zombie-index audit criteria. |
| `cleanup-fixer` | `Cleanup-Fixer (规则落地与安全清理)` / `Cleanup-Fixer (Rule & Cleanup PR)` | **Isolated `worktree` read/write** | Inside an isolated Git `worktree`, deliver minimal 3-phase incremental changes: land YAML/TOML tool configs, directory-layout contracts (`.ls-lint.yml`, `Conftest`/layout contract tests), Ansible/IaC lint configs, wire up shared `reusable-static-audit.yml` and report rendering scripts, clean up dual-verified low-risk dead code / zombie dependencies / stale workflows, and pass typecheck, unit tests, and regression checks (strictly honoring repo hard constraints such as YAML-only). |
| `governance-gatekeeper` | `Governance-Gatekeeper (治理闸门与审批)` / `Governance-Gatekeeper (Human Gate)` | **Human approval gate prerequisite** | Aggregate execution completeness across the 3-layer matrix, false-positive convergence evidence, rollback plans, and the unified weekly Markdown report; pause for explicit human sign-off before merging cleanup PRs, promoting `Opengrep` / `depcruise` / `Squawk` from weekly warning to PR blocking, modifying branch protection rules, or publishing DB index cleanup recommendations. |

> [!IMPORTANT]
> **Anti-False-Green & Security Boundary Red Lines**:
> 1. Layer 1 / Layer 2 PR gates **must never use `continue-on-error: true`**; all external GitHub Actions must be pinned to full commit SHAs, and CLI binaries must be version-pinned with SHA-256 verification.
> 2. Respect existing target repository constraints (for example, if a GitOps repo enforces YAML-only, never commit `.json` config files or executable scripts there — host rules and scripts in the shared organization repo).
> 3. Database health audits may only query aggregated, redacted stats (`pg_stat_user_tables` / `pg_stat_user_indexes`) via a restricted read-only role connected to a read-only replica. Superuser or write-capable credentials are strictly forbidden, and any `DROP INDEX CONCURRENTLY` serves solely as a human-review candidate list.

---

## 4. Three-Layer Responsibility Matrix: Code Quality Gate vs. Architecture Constraint Gate vs. Weekly Cleanup Audit

Following the **"zero always-on servers, pure open-source CLI, GitHub Actions-driven"** principle, execution timing, blocking policy, and output format are strictly separated:

| Dimension | Layer 1: Code Quality Gate (Fast PR Baseline) | Layer 2: Architecture Constraint Gate (PR Boundary / Ratchet) | Layer 3: Weekly Cleanup Audit (Scheduled Audit) |
| :--- | :--- | :--- | :--- |
| **Core Goal** | Catch trivial bugs, secret leaks, and syntax/contract breaks; keep `main` buildable | Catch cross-layer violations, layout contract breaks, newly introduced legacy names, and risky DB changes | Surface deletable code/deps, identify high-value refactor hotspots, and track legacy debt trends |
| **Trigger** | `pull_request` (+ `push: main` as needed) | `pull_request` (path filters must cover all inputs) | `schedule` (recommended every Monday `01:30 UTC` / `09:30 CST`) + `workflow_dispatch` |
| **Blocking Policy** | **Blocking (hard red)** | **Blocking (incremental/new violations only)**; legacy debt ratcheted via baseline (only decreases) | **Non-blocking (never blocks dev PRs)**; consolidated into a weekly audit Issue |
| **Target Duration / Perms** | ≤ 3–5 min; `permissions: contents: read` | ≤ 2 min; `permissions: contents: read` | ≤ 15 min; `contents: read` + `issues: write` (DB read-only audit uses a separate least-privilege read-only credential) |
| **TS / Next.js** | `tsc --noEmit`, `eslint`, `vitest run` / `node --test`, `gitleaks`, `actionlint` | Existing boundary check scripts + incremental `dependency-cruiser` (no circular deps or reverse cross-layer imports) + `Opengrep` diff mode (PR added lines only) | `Knip` (unused files/exports/deps), full `dependency-cruiser` list, `jscpd` (`>= 10`-line duplicates), full-repo `Opengrep`, 90-day `git log` churn hotspots |
| **Go** | `go vet ./...`, `go test -race ./...`, `gitleaks`, `actionlint` | `golangci-lint` (`depguard` package boundaries + `errorlint`/`bodyclose`, with `--new-from-rev=origin/main`) + `Opengrep` diff mode | `deadcode` (reporting both `deadcode -test ./...` and production-entrypoint `deadcode ./...`), `golangci-lint` (`unused`/`unparam`/`ineffassign`/`gocognit`/`nestif`), `jscpd`, full-repo `Opengrep` + 90-day hotspots |
| **Flutter / Dart UI** | `dart format --output=none --set-exit-if-changed .`, `flutter analyze --fatal-infos`, `flutter test`, `gitleaks`, `actionlint` (`analysis_options.yaml` explicitly excludes `*.g.dart` / `*.freezed.dart` / `l10n`) | `dart_code_linter` (DCL, MIT open-source `DCM` alternative catching Flutter Widget anti-patterns, non-null assertions & complexity thresholds) + `custom_lint` / `riverpod_lint` + `lakos` / `import_lint` (forbid `presentation/widgets` directly importing `data/repository` or circular deps) + `Opengrep` diff mode | Full `dart_code_linter` (`check-unused-files` / `check-unused-code` / `check-unused-l10n` + cyclomatic complexity / max nesting depth) + `dependency_validator` (zombie & unauthorized transitive deps) + `jscpd` (Dart duplicates) + `flutter build --analyze-size` (bundle size trend) + `flutter_a11y_agent` (WCAG accessibility & semantics audit) + 90-day churn hotspots |
| **PostgreSQL** | Existing PG integration fixture tests, `gitleaks`, `actionlint` | `Squawk` (scans PR added/modified `*.up.sql` only, catching lock-table/non-concurrent indexes/risky alters) + `SQLFluff` (`--dialect postgres`) | Full-repo `SQLFluff` debt stats, `jscpd` (duplicate SQL scripts), **read-only DB audit** (zero-scan large indexes, low-activity zombie tables, redacted aggregates) |
| **K8s / Flux / GitOps** | Existing YAML-only / Schema checks, `gitleaks`, `actionlint`, `kubeconform` (with Flux CRDs) | Existing in-repo validators + `Opengrep` diff mode (forbid legacy image prefixes, `latest` without digest) + `flux-local test` (active or changed overlays only) | Full-repo `KubeLinter` scan (grouping active vs. planned paths), `flux-local diff` render health check, full-repo `Opengrep` + 90-day config hotspots |
| **Ansible / Playbooks** | `yamllint`, `ansible-playbook --syntax-check`, `ansible-test` (Collection Sanity), `ansible-lint` (`--profile production` / `shared`), `gitleaks`, `actionlint` | Strict `ansible-lint` rules (FQCN, standard Role directory layout, idempotency & variable naming) + incremental `Checkov` / `Trivy` (`trivy config`) security checks + `molecule` (key Role double-run idempotency convergence) | Full Role `molecule` integration & convergence regression, full-repo `Checkov` / `Trivy` config debt scan, full-repo `Opengrep` + 90-day config hotspots |
| **Terraform / OpenTofu / IaC** | `tofu fmt -check` / `tofu validate` (compatible with `terraform fmt -check` / `validate`), `gitleaks`, `actionlint` | `tflint` (with cloud provider plugins catching unused vars/outputs & deprecated attrs), `terraform-docs --output-check` (module `README.md` parity), `Checkov` / `Trivy` (`trivy config`) high-severity policy blocking | Full-module `tflint` debt stats, full-repo `Checkov` / `Trivy` security debt summary, full-repo `Opengrep` + 90-day module hotspots |
| **Cross-Repo Layout & Naming Contracts** | `ls-lint` (declarative `.ls-lint.yml` checks for directory hierarchy and `snake_case` / `kebab-case` naming) + in-repo directory-layout unit tests (e.g., `repository-layout-contract` / `unittest`) | `Conftest` (OPA / Rego) enforcing allowed top-level directories and org red lines (e.g., no business scripts scattered in root, no `.json` in GitOps) | Full-repo naming & layout drift inventory, reconciled against `execution-ownership-migration` ownership boundaries |

---

## 5. Three-Phase Incremental Rollout Roadmap

All phases share the same reusable foundation (`reusable-static-audit.yml`, `legacy-rules.yaml`, `render_weekly_report.py`, `upsert_weekly_issue.sh`) to avoid copy-pasting scripts across repositories:

| Phase | Focus Goal | Core Open-Source CLI Stack | Minimal Deliverables & False-Positive Safeguards |
| :--- | :--- | :--- | :--- |
| **Phase 1: Immediate Code Deletion** | Stand up the zero-always-on weekly report base, close obvious security/gate blind spots, and surface high-confidence deletable candidates fast | `Knip` + `deadcode` + `flutter analyze` + `dart_code_linter` (`check-unused-files` / `check-unused-code`) + `Opengrep` (first 5–10 generic/legacy pattern rules) + backfill missing `gitleaks` / `go vet` / `actionlint` | Explicitly declare framework convention entrypoints (e.g., Next.js App Router, script dirs) to prevent `Knip` false positives; on Flutter/Dart, exclude `*.g.dart` / `*.freezed.dart` / `l10n` generated code in `analysis_options.yaml`; on Go, distinguish `deadcode -test ./...` from `deadcode ./...`; converge `Opengrep` to 0 false positives in weekly reports before enabling diff-only blocking on PRs. |
| **Phase 2: Guide Refactor Decomposition** | Drive architecture governance with dependency boundaries, code duplication, and 90-day churn hotspots | `jscpd` + `dependency-cruiser` + `golangci-lint` (`depguard` / `gocognit` / `nestif`) + `dart_code_linter` (cyclomatic complexity / nesting depth) + `custom_lint` / `riverpod_lint` + `lakos` + `dependency_validator` + `flutter build --analyze-size` + `flutter_a11y_agent` + 90-day hotspot scoring | Encode repository architecture constraints (e.g., UI layer cannot import server layer directly, `internal/*` cannot reverse-depend on `cmd/*`, `presentation/widgets` cannot import `data/repository` directly) in `.dependency-cruiser.cjs`, `.golangci.yml`, and `analysis_options.yaml`; enforce only `--new-from-rev=origin/main` on PRs to avoid legacy explosion; rank weekly Top 10 by `score = log2(1 + commits_90d) * (1 + cognitive_complexity/20 + duplicated_lines/50)` (with Flutter/Dart adding `dart_code_linter` complexity, bundle size & a11y trends). |
| **Phase 3: Config, IaC & DB Debt** | Cover GitOps / K8s / Flux, Ansible / Terraform / OpenTofu, cross-repo directory-layout contracts, and PostgreSQL risky DDL / zombie indexes | `kubeconform` + `KubeLinter` + `flux-local` + `ansible-lint` + `yamllint` + `ansible-playbook` / `ansible-test` + `molecule` + `OpenTofu` (`tofu`) + `tflint` + `terraform-docs` + `Checkov` + `Trivy` + `ls-lint` + `Conftest` + `SQLFluff` + `Squawk` + read-only PG stats views | Strictly honor GitOps YAML-only constraints (`.kube-linter.yaml`, no `.json` or executable scripts committed); in IaC/Playbooks repos land `.ls-lint.yml`, `ansible-lint --profile production`, custom directory-layout contract tests (e.g., `repository-layout-contract` / `unittest`), `tflint`, `terraform-docs --output-check`, and `trivy config` / `Checkov`; restrict `Squawk` to added/modified `*.up.sql` so historical migration checksums stay intact; enable read-only DB audit only after an isolated read-only role and read-only replica are ready, validating in non-prod/UAT first. |

---

## 6. Unified Weekly Report Output Contract (Markdown / GitHub Issue)

Every repository reuses the same report rendering script, aggregating `$RUNNER_TEMP/audit/*.json` into Markdown (**never committing `.json` scan artifacts into any repository**) and publishing to a rolling pinned Issue or weekly `tech-debt-audit` Issue:

```markdown
<!-- tech-debt-audit:schema=v1 repo=<org>/<repo> week=2026-W52 -->
# Weekly Static Analysis & Tech-Debt Audit — `<org>/<repo>` (2026-W52)

- **Baseline Commit**: `<short-sha>` (`main`)
- **Triggered Run**: [Workflow Run #<id>](<run-url>) · Duration `<mm>m<ss>s`
- **Execution Completeness**: `knip: ok` | `deadcode: skipped (n/a)` | `golangci-lint: ok` | `jscpd: ok` | `depcruise: ok` | `opengrep: ok` | `sqlfluff: ok` | `kubelinter: ok` | `db-readonly: skipped`
- **Weekly Summary**: Added `<+N>` / Resolved `<-M>`; **Directly deletable candidates: `<X>`**; **Recommended refactor hotspots: `<Y>`**.

## 1. Metric Trends (vs. Last Week Baseline)
| Metric Dimension | Tool | This Week | WoW Delta | Status | Notes |
| --- | --- | ---: | ---: | --- | --- |
| Unused files / zombie exports | `Knip` / `deadcode` | 0 | 0 | ok | Excludes tests & framework entrypoints |
| Unused dependencies | `Knip` / `go mod` | 0 | 0 | ok | — |
| Duplicate code ratio (`>= 10` lines) | `jscpd` | 0.0% | 0.0% | ok | Top 5 duplicate pairs in §3 |
| Arch dependency violations / cycles | `depcruise` / `depguard` | 0 | 0 | ok | — |
| High-complexity functions | `gocognit` / `nestif` | 0 | 0 | ok | Threshold: gocognit > 20 / nestif > 5 |
| Legacy debt hits | `Opengrep` | 0 | 0 | ok | Rule pack version `v1.0.0` |
| Config / SQL debt | `KubeLinter` / `SQLFluff` | 0 | 0 | ok | Grouped by active vs. inactive paths |
| Flutter / Dart static analysis & Widget debt | `flutter-analyze` / `dart-code-linter` | 0 | 0 | ok | Optional flags: `enable_flutter_analyze` / `enable_dart_code_linter` (default `false`, excludes `*.g.dart` / `*.freezed.dart` / `l10n`) |
| Ansible / IaC & layout debt | `ansible-lint` / `tflint` / `Checkov` / `Trivy` / `ls-lint` / `Conftest` | 0 | 0 | ok | Includes layout contract tests & module doc parity |

## 2. Deletable Now Top 10 (Dead Code / Orphan Files / Zombie Deps)
## 3. Refactor Hotspots Top 10 (90-Day Churn × Complexity / Duplication)
## 4. Legacy Debt / Architecture Violations Top 10 (`Opengrep` / `depcruise` / `KubeLinter`)
## 5. Database Health Snapshot (Shown Only for DB-Audit Repos, Redacted Aggregates)
## 6. Unrun / Failed Items & Troubleshooting Links (Never Silently Omitted)
```

---

## 7. Dependency Bill of Materials: Plugins, Open-Source CLI Stack & Skills (Pure Open-Source Free First)

### 7.1 XWorkmate Plugin Dependencies (100% Open-Source Free, Zero Proprietary Plugins)

| Plugin Name | Flag | Role | License & Copyright | Upstream / Mirror Repository | Cost Notes |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `@nanmicoder/dsh-agent-teams` | `required: true` | 4-Bot orchestration and parallel collaboration panel | **MIT** · `Copyright (c) 2026 程序员阿江 (Relakkes)` | https://github.com/NanmiCoder/dsh-agent-teams (Distro: https://github.com/ai-workspace-lab/dsh-agent-teams) | Open-source free, built into XWorkmate |
| `@ai-workspace-lab/dsh-connectors` | `required: true` | GitHub PR / Actions / Issue connector and MCP core | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/dsh-connectors | Open-source free, built into XWorkmate |
| `dsh-deja` | `required: true` | Cross-session retrieval of historical tech-debt baselines, waivers, and refactor retrospectives | **MIT** · `Copyright (c) 2026 Vladislav Shulcz` | https://github.com/vshulcz/deja-vu (Distro: https://github.com/ai-workspace-lab/dsh-deja) | Open-source free, built into XWorkmate |
| `dsh-slack` | `required: false` | Optional weekly report summary broadcasts and human-gate approval notification channel | **MIT** · `Copyright (c) 2026 STARDUSTLC666` | https://github.com/STARDUSTLC666/dsh-slack | Open-source free, enable on demand; does not block the main loop |

> **Compliance Exclusion Red Line**: This scenario introduces **zero** proprietary/commercial static analysis platforms (no commercial SaaS scan paywalls, closed-source rule engines, or proprietary IDE plugins). The core loop is driven completely by local open-source CLIs and GitHub Actions.

### 7.2 Pure Open-Source Static Analysis CLI Tool Matrix

| Tool CLI | Language / Domain Coverage | Layer | Open-Source License | Upstream URL |
| :--- | :--- | :--- | :--- | :--- |
| `Knip` | TypeScript / JS / Next.js dead code & unused deps | Layer 3 | **ISC** | https://github.com/webpro-nl/knip |
| `deadcode` | Go unreachable function detection (`golang.org/x/tools/cmd/deadcode`) | Layer 3 | **BSD-3-Clause** | https://pkg.go.dev/golang.org/x/tools/cmd/deadcode |
| `golangci-lint` | Go meta-linter (`depguard`/`unused`/`gocognit`/`nestif`) | Layer 2 / 3 | **GPL-3.0** | https://github.com/golangci/golangci-lint |
| `jscpd` | Cross-language duplicate code block detection (TS/JS/Go/SQL) | Layer 3 | **MIT** | https://github.com/kucherenko/jscpd |
| `dependency-cruiser` | TS/JS module boundary & circular dependency checks | Layer 2 / 3 | **MIT** | https://github.com/sverweij/dependency-cruiser |
| `Opengrep` | Cross-language custom architecture rules & legacy pattern scanning | Layer 2 / 3 | **LGPL-2.1** | https://github.com/opengrep/opengrep |
| `SQLFluff` | PostgreSQL SQL syntax & style linting | Layer 2 / 3 | **MIT** | https://github.com/sqlfluff/sqlfluff |
| `Squawk` | PostgreSQL migration risky DDL (table locks / indexes) checks | Layer 2 | **GPL-3.0** | https://github.com/sbdchd/squawk |
| `KubeLinter` | K8s YAML & Helm security / reliability best-practice checks | Layer 3 | **Apache-2.0** | https://github.com/stackrox/kube-linter |
| `kubeconform` | K8s & Flux CRD schema validation | Layer 1 | **Apache-2.0** | https://github.com/yannh/kubeconform |
| `flux-local` | Offline Flux Kustomization / HelmRelease rendering & diff | Layer 2 / 3 | **Apache-2.0** | https://github.com/allenporter/flux-local |
| `gitleaks` | Secrets & sensitive credential leak-prevention gate | Layer 1 | **MIT** | https://github.com/gitleaks/gitleaks |
| `actionlint` | GitHub Actions workflow static syntax & security checks | Layer 1 | **MIT** | https://github.com/rhysd/actionlint |
| `ansible-lint` | Ansible Role / Playbook standards & directory layout checks (`--profile production` / `shared`) | Layer 1 / 2 | **MIT** | https://github.com/ansible/ansible-lint |
| `yamllint` | Basic YAML syntax, indentation & duplicate-key checks | Layer 1 | **GPL-3.0** | https://github.com/adrienverge/yamllint |
| `ansible-playbook` / `ansible-test` | Playbook syntax/reference checks (`--syntax-check`) & Collection Sanity structure checks (`ansible-core`) | Layer 1 | **GPL-3.0** | https://github.com/ansible/ansible |
| `molecule` | Ansible Role containerized/isolated integration & double-run idempotency convergence testing | Layer 2 / 3 | **MIT** | https://github.com/ansible/molecule |
| `ls-lint` | Declarative YAML gate for cross-repo directory hierarchy & file naming style (`snake_case` / `kebab-case`) | Layer 1 / 2 | **MIT** | https://github.com/loeffel-io/ls-lint |
| `OpenTofu` (`tofu`) | IaC HCL formatting & block reference validation (`tofu fmt -check` / `validate`, `terraform`-compatible) | Layer 1 | **MPL-2.0** | https://github.com/opentofu/opentofu |
| `tflint` | Terraform / OpenTofu HCL static analysis (unused vars/outputs, deprecated attrs, cloud provider plugins) | Layer 2 / 3 | **MPL-2.0** | https://github.com/terraform-linters/tflint |
| `terraform-docs` | IaC submodule `README.md` input/output/resource doc parity check (`--output-check`) | Layer 2 | **MIT** | https://github.com/terraform-docs/terraform-docs |
| `Checkov` | Multi-stack IaC (Terraform/OpenTofu/Ansible/K8s/Helm/Dockerfile) security & compliance policy scan | Layer 2 / 3 | **Apache-2.0** | https://github.com/bridgecrewio/checkov |
| `Trivy` (`trivy config`) | Multi-stack IaC / K8s / Dockerfile config security & best-practice scan | Layer 2 / 3 | **Apache-2.0** | https://github.com/aquasecurity/trivy |
| `Conftest` | OPA/Rego-based cross-repo directory-layout contract & org red-line policy checks (pairs with in-repo `repository-layout-contract` / `unittest`) | Layer 2 | **Apache-2.0** | https://github.com/open-policy-agent/conftest |
| `postgres-mcp` (Crystal DBA) | Standard PostgreSQL read-only DBA MCP diagnostics (slow queries `pg_stat_statements`, explain plans, hypothetical indexes, bloat & health checks; enforces `--access-mode=restricted` + read-only role, zero Supabase Cloud dependency) | Layer 3 | **MIT** | https://github.com/crystaldba/postgres-mcp |
| `pg_stat_statements` / `pg_stat_user_*` | Built-in standard PostgreSQL read-only statistics views (Top-N slow SQL, seq scans, zero-scan indexes, bloat/dead tuples, lock waits `pg_locks` / `pg_blocking_pids()`) | Layer 3 | **PostgreSQL** | https://www.postgresql.org/docs/current/pgstatstatements.html |
| `PgHero` / `pg_activity` / `pgBadger` / `PEV2` | Standard open-source PG DBA diagnostic toolchain: health dashboard (`PgHero`), live lock/activity TUI (`pg_activity`), log analyzer (`pgBadger`), `EXPLAIN ANALYZE` visualizer (`PEV2`) | Layer 3 | **MIT / PostgreSQL / Apache-2.0** | https://github.com/ankane/pghero |
| `dart analyze` / `flutter analyze` | Flutter / Dart UI static analysis, formatting (`dart format`), Widget unit tests (`flutter test`), and artifact bundle breakdown (`flutter build --analyze-size`) | Layer 1 / 3 | **BSD-3-Clause** | https://docs.flutter.dev/testing/debugging |
| `very_good_analysis` / `flutter_lints` | Strict open-source Dart / Flutter lint rule sets (`analysis_options.yaml`) | Layer 1 / 2 | **MIT / BSD-3-Clause** | https://pub.dev/packages/very_good_analysis |
| `dart_code_linter` (DCL) | Open-source community fork of `DCM`: unused files/code/l10n, cyclomatic complexity, nesting depth & Flutter Widget anti-patterns | Layer 2 / 3 | **MIT** | https://github.com/bancolombia/dart-code-linter |
| `custom_lint` + `riverpod_lint` | Custom Dart AST architecture rules & Riverpod state-management static constraints | Layer 2 | **MIT** | https://pub.dev/packages/custom_lint |
| `dependency_validator` | Detect unused, missing, and unauthorized transitive dependencies in `pubspec.yaml` | Layer 3 | **Apache-2.0** | https://pub.dev/packages/dependency_validator |
| `lakos` | Dart directory/package dependency graph generation & circular dependency detection | Layer 2 / 3 | **MIT** | https://pub.dev/packages/lakos |
| `coverage` (`lcov`) | Dart / Flutter unit & Widget test coverage collection | Layer 3 | **BSD-3-Clause** | https://pub.dev/packages/coverage |
| `alchemist` / Flutter DevTools | Cross-platform Golden UI regression comparison, Widget Rebuild / Frame Timing / memory profiling | Layer 3 | **MIT / BSD-3-Clause** | https://pub.dev/packages/alchemist |

> **Flutter / Dart Commercial Licensing Note**: Per this scenario's "zero commercial subscription lock-in, pure open-source first" red line, commercial `DCM` (Dart Code Metrics Pro) is excluded from the core loop by default in favor of open-source `very_good_analysis` + `dart_code_linter` (MIT) + `custom_lint` + `dependency_validator` + `lakos`.

### 7.3 Required Skills (MIT Open-Source)

| Skill Name | Flag | Core Constraints | License & Copyright | Upstream Archive Location |
| :--- | :---: | :--- | :--- | :--- |
| `ci-cd-workflow-spec` | `required: true` | Cross-repo reusable workflows, commit-SHA pinning, binary SHA-256 verification, and anti-false-green standards | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/ci-cd-workflow-spec`) |
| `project-development-standard` | `required: true` | Isolated topic worktree development, PR target branch, cross-repo coordination, and small-step commits | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/project-development-standard`) |
| `programming-paradigms` | `required: true` | Module boundary decomposition, layered dependency constraints, and Twelve-Factor architecture review principles | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/development-standards/programming-paradigms`) |
| `github-actions` | Recommended | Reusable Workflow I/O contracts, least-privilege permissions, and execution completeness design | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/development-standards/github-actions`) |
| `postgresql-development` | Recommended | PostgreSQL migration safety, index governance, lock/transaction review, and read-only stats views (standard PG first) | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/development-standards/postgresql-development`) |
| `supabase-postgres-best-practices` | Optional | Standard PostgreSQL indexing, locking, RLS, and query tuning rules adapted from open-source `supabase/agent-skills` (**standard PG rules only; zero binding to Supabase Cloud managed services**) | **MIT** · `supabase` | https://github.com/supabase/agent-skills |
| `gitops-canonical-resource-delivery` | Recommended | GitOps declarative single-source constraints, YAML-only boundaries, and render verification standards | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/gitops-canonical-resource-delivery`) |
| `ansible-playbook` | Recommended | Playbook ordering/targets, Role encapsulation of stable capabilities, template-only rendering, `defaults`/env separation, and double-run convergence checks | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/development-standards/ansible-playbook`) |
| `config-as-code-spec` | Recommended | CMDB-first delivery, Vault/OIDC, dir/script responsibility, and IaC handoff standards for Playbooks and ops toolkits | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/config-as-code-spec`) |
| `iac-hcl` | Recommended | Root-module composition vs. submodule boundaries, strongly typed I/O, stable resource identity, and state address moves | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/development-standards/iac-hcl`) |
| `infrastructure-as-code-spec` | Recommended | IaC YAML/Jinja rendering patterns, per-env state isolation, banning implicit fallback defaults, and IaC->Ansible handoff | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/infrastructure-as-code-spec`) |
| `execution-ownership-migration` | Recommended | Clear directory and execution ownership across Orchestrator, IaC, GitOps, Artifacts, and Playbooks to avoid duplicate resource declarations | **MIT** · `ai-workspace-lab` | https://github.com/ai-workspace-lab/xworkspace-core-skills (`skills/engineering-standards/execution-ownership-migration`) |
| `dart-run-static-analysis` / `dart-fix-runtime-errors` / `dart-resolve-package-conflicts` | Recommended | Official Flutter/Dart plugin skills: static analysis, runtime error triage, and `pub` dependency conflict fixes | **BSD-3-Clause** · `Flutter / Dart` | Local `flutter` plugin built-in skill pack |
| `flutter-apply-architecture-best-practices` / `flutter-fix-layout-issues` / `flutter-build-responsive-layout` / `flutter-setup-declarative-routing` / `flutter-setup-localization` | Recommended | Flutter layered architecture, layout overflow diagnosis, responsive UI, declarative routing, and localization governance | **BSD-3-Clause** · `Flutter / Dart` | Local `flutter` plugin built-in skill pack |
| `dart-add-unit-test` / `flutter-add-widget-test` / `flutter-add-integration-test` / `dart-collect-coverage` + `flutter_a11y_agent` | Recommended | Dart/Flutter unit, Widget, and integration tests, coverage collection, and WCAG accessibility subagent | **BSD-3-Clause** · `Flutter / Dart` | Local `flutter` plugin built-in skill pack & `flutter_a11y_agent` |

---

## 8. Workspace Bindings & 7-Dimension Scenario Configuration Contract

### 8.1 Bound Workspaces (`workspaces`)

| Workspace ID | Chinese / English Label | Path Hint (`pathHint`) | Isolation Mode (`role`) | Read-Only (`readOnly`) |
| :--- | :--- | :--- | :--- | :---: |
| `app-repo` | 应用业务主仓 (TS / Go / Flutter-Dart) / Application Repo (TS / Go / Flutter-Dart) | `app-repo` | `worktree` | `false` |
| `gitops-repo` | GitOps 与基础设施声明仓 / GitOps Declarations Repo | `gitops` | `worktree` | `false` |
| `iac-playbooks` | IaC 与 Ansible Playbooks 仓 / IaC & Ansible Playbooks Repo | `iac-playbooks` | `worktree` | `false` |
| `shared-workflows` | 共享复用工作流与规则仓 / Shared Workflows & Rules Repo | `.github` | `reference` | `true` |

### 8.2 7-Dimension Scenario Configuration Details (`CURATED_SCENARIO_CONFIG_DIMENSIONS['static-analysis-arch-governance']`)

| Dimension | Config Item ID | Contract Details |
| :--- | :--- | :--- |
| **1. Knowledge Bases (`knowledgeBases`)** | `static-governance-matrix` | 3-layer static analysis matrix and 3-phase rollout spec (`sourceHint: static-analysis-arch-governance`, `scope: shared`, `readOnly: true`) |
| | `ci-cd-workflow-standards` | CI/CD anti-false-green, SHA pinning, and reusable workflow standards (`sourceHint: ci-cd-workflow-spec`, `scope: shared`, `readOnly: true`) |
| | `repo-layout-iac-ansible-specs` | Ansible / IaC and cross-repo directory-layout contract specs (`sourceHint: execution-ownership-migration / config-as-code-spec / infrastructure-as-code-spec`, `scope: shared`, `readOnly: true`) |
| | `deja-tech-debt-baselines` | `/deja` historical tech-debt baselines, waiver allowlists, and cleanup retrospectives (`sourceHint: dsh-deja`, `scope: local`, `readOnly: false`) |
| **2. Automations (`automations`)** | `weekly-static-debt-audit` | Every Monday `30 1 * * 1` (`01:30 UTC` / `09:30 CST`): full-repo read-only weekly cleanup audit & 90-day hotspot aggregation (`owner: xworkmate`, `mode: read-only`) |
| | `pr-quality-arch-gate` | `manual` / PR trigger: Layer 1 quality gate & Layer 2 incremental architecture ratchet (`owner: shared`, `mode: read-only`) |
| | `cleanup-rule-rollout-gate` | `manual`: merging dead-code cleanup PRs, promoting rules to Blocking, and adjusting branch protection (`owner: xworkmate`, `mode: human-gated`) |
| **3. Task Ingestions (`taskIngestions`)** | `github-pr-static-gate` | GitHub PR quality & architecture constraint check events (`source: GitHub Actions / dsh-connectors`, `triggerType: webhook`, `targetHint: quality-auditor`) |
| | `weekly-tech-debt-cron` | Monday 01:30 UTC scheduled static audit & weekly report Issue trigger (`source: GitHub Actions schedule`, `triggerType: poll`, `targetHint: arch-guard`) |
| | `manual-arch-audit-brief` | Manually triggered cross-repo static inventory, rule canary, or phase progression brief (`source: XWorkmate Governance Brief`, `triggerType: manual`, `targetHint: quality-auditor`) |
| **4. Skills (`requiredSkills`)** | — | See Section 7.3 (3 required + recommended/optional general & Flutter/Dart UI skill packs plus `flutter_a11y_agent`, all open-source free) |
| **5. MCP Services (`mcpServices`)** | `github-mcp` | GitHub MCP (`endpoint: https://api.githubcopilot.com/mcp/`, `authRef: GITHUB_TOKEN / OIDC`, `readOnly: true`, `required: true`) |
| | `postgres-mcp` | Optional standard PostgreSQL read-only DBA MCP (`command: uvx postgres-mcp --access-mode=restricted`, `authRef: PG_READONLY_REPLICA_DSN (Vault/OIDC read-only role)`, `readOnly: true`, `required: false`) |
| | `flutter_dart-mcp-server` | Optional Flutter/Dart static analysis & UI diagnostic MCP (capabilities: `analyze_files` / `lsp` / `widget_inspector` / `get_runtime_errors` / `pub`; read-only audit first, `required: false`) |
| **6. Message Channels (`messageChannels`)** | `dsh-static-governance-thread` | Primary XWorkmate static governance session thread (`provider: dsh`, `target: #static-governance`, `botIdentity: @Governance-Captain`, `mode: Local Session Thread`) |
| | `slack-arch-governance-gate` | Optional `#eng-governance` weekly report broadcast & human approval channel (`provider: slack`, `target: #eng-governance`, `botIdentity: @XWorkmate Governance`, `mode: Optional · Socket Mode (dsh-slack)`, `authRef: DSH_SLACK_TOKEN (optional)`) |
| **7. Collaboration Topology (`collaboration`)** | Orchestration, Approval & Fallback Policy | Topology: `quality-auditor (read-only quality/dead code) + arch-guard (read-only arch/SQL/GitOps/IaC/Ansible/Layout) -> cleanup-fixer (worktree incremental fixes) -> governance-gatekeeper (human gate)`; `threadIsolation: true`, `mentionOnly: true`, `maxBotRelays: 4`; explicit human sign-off required before merging deletion PRs, promoting rules to Blocking, modifying branch protection, or emitting DB index drop actions; when GitHub MCP or optional `postgres-mcp` is offline, automatically fall back to pure local open-source CLIs (`knip` / `deadcode` / `golangci-lint` / `jscpd` / `depcruise` / `opengrep` / `sqlfluff` / `squawk` / `kubelinter` / `kubeconform` / `flux-local` / `gitleaks` / `actionlint` / `ansible-lint` / `yamllint` / `ansible-playbook` / `ansible-test` / `molecule` / `ls-lint` / `tofu` / `tflint` / `terraform-docs` / `checkov` / `trivy` / `conftest` / `flutter analyze` / `dart_code_linter` / `dependency_validator` / `lakos`) and read-only `psql` stats views (`pg_stat_statements` / `pg_stat_user_*` / `pg_locks` / `pg_activity` / `pgBadger` / `PgHero` / `PEV2`) to output an offline Markdown weekly report. |

---

## 9. Reusable Bilingual Launch Prompt Templates

* **Chinese Launch Template (`promptZh`)**:
  > 请作为 AgentTeams Captain 启动「静态分析、代码质量与架构约束治理闭环」4-Bot 协同 DAG（零常驻服务、纯开源 CLI 优先、写操作与规则升级停在人工审批闸门）：
  > 1. **quality-auditor（只读质量与死代码审计）**：盘点目标仓库现有 CI 与静态检查缺口，运行 `Knip` / `deadcode` / `golangci-lint` / `flutter analyze` / `dart_code_linter` / `dependency_validator` / `jscpd` / `gitleaks` / `actionlint` 以及 `yamllint` / `ansible-lint` / `ansible-playbook --syntax-check` / `ansible-test` / `tofu fmt -check` (`validate`) / `ls-lint`，并结合 90 天 `git log` Churn 输出「可立刻删除 Top 10」与「重构热点 Top 10」，显式标注 `ok`/`skipped`/`failed` 严禁假绿；
  > 2. **arch-guard（只读架构边界与配置/SQL 守卫）**：运行 `dependency-cruiser` / `golangci-lint depguard` / `lakos` / `custom_lint`、`dart_code_linter`（Widget 反模式与嵌套深度）、`flutter_a11y_agent`（无障碍审查）、`Opengrep`、`SQLFluff` / `Squawk`、`kubeconform` / `KubeLinter` / `flux-local` 以及 `tflint` / `terraform-docs --output-check` / `Checkov` / `Trivy` (`trivy config`) / `Conftest` (OPA/Rego) / `molecule` 与仓内目录布局契约测试，核查跨层依赖、历史遗留模式、高危 DDL、IaC/Ansible 安全规范与跨仓目录结构合规性（尊重 YAML-only 等仓库硬约束）；
  > 3. **cleanup-fixer（隔离 worktree 增量落地）**：在独立 `worktree` 按 Phase 1->3 小步提交规则配置、目录布局契约（`.ls-lint.yml`、`Conftest`/布局契约测试）、Ansible/IaC lint 配置、共享复用工作流或高置信度死代码清理补丁，跑通 typecheck、单测与回归检查；
  > 4. **governance-gatekeeper（治理闸门与人工审批）**：渲染统一周报 Issue 草案（含趋势、Top 10 与执行完整性），在合入清理 PR、升级规则为 PR Blocking 阻断、调整分支保护或发布 DB 只读索引清理建议前停在人工确认闸门。

* **English Launch Template (`promptEn`)**:
  > Act as AgentTeams Captain and launch the "Static Analysis, Code Quality & Architecture Governance Loop" 4-bot DAG (zero always-on servers, pure open-source CLI stack, human-gated writes and blocking upgrades):
  > 1. **quality-auditor (read-only quality & dead-code audit)**: inventory existing CI and static check gaps, run `Knip` / `deadcode` / `golangci-lint` / `flutter analyze` / `dart_code_linter` / `dependency_validator` / `jscpd` / `gitleaks` / `actionlint` plus `yamllint` / `ansible-lint` / `ansible-playbook --syntax-check` / `ansible-test` / `tofu fmt -check` (`validate`) / `ls-lint` and 90-day `git log` churn scoring to emit Deletable Top 10 and Refactor Hotspots Top 10 with explicit `ok`/`skipped`/`failed` completeness (zero false greens);
  > 2. **arch-guard (read-only architecture, SQL, IaC & GitOps guard)**: run `dependency-cruiser` / `golangci-lint depguard` / `lakos` / `custom_lint`, `dart_code_linter` (Widget anti-patterns & nesting), `flutter_a11y_agent` (WCAG audit), `Opengrep`, `SQLFluff` / `Squawk`, `kubeconform` / `KubeLinter` / `flux-local`, plus `tflint` / `terraform-docs --output-check` / `Checkov` / `Trivy` (`trivy config`) / `Conftest` (OPA/Rego) / `molecule` and repository layout contract tests to verify layer boundaries, legacy patterns, risky DDL, IaC/Ansible posture, and directory-layout compliance (respecting repo constraints such as YAML-only);
  > 3. **cleanup-fixer (isolated worktree)**: apply minimal Phase 1-3 tool configs, directory-layout contracts (`.ls-lint.yml`, `Conftest`/layout contract tests), Ansible/IaC lint configs, reusable workflow wiring, or verified low-risk dead-code cleanup PRs inside an isolated worktree and pass typecheck, unit, and regression checks;
  > 4. **governance-gatekeeper (human approval gate)**: render the unified weekly audit Issue draft with execution completeness and pause at the human approval gate before merging cleanup PRs, promoting rules to PR blocking, changing branch protection, or recommending DB index drops.

---

## 10. Acceptance Gates & Security Red Lines

1. **Zero False-Green Discipline**: Layer 1/2 workflows must never contain `continue-on-error: true`; Layer 3 reports must list `ok` / `skipped` / `failed` for every tool. Unrun or errored tools must never report "0 issues".
2. **Incremental Ratchet Principle**: When wiring `Opengrep`, `dependency-cruiser`, `golangci-lint`, and `Squawk` into PR blocking gates, use diff-only / `--new-from-rev=origin/main` or frozen baselines to avoid detonating legacy debt across normal feature iterations.
3. **Credential & Read-Only Boundaries**: GitHub MCP defaults to `readOnly: true`; CLI downloads are version-pinned with SHA-256 verification; PostgreSQL audits may only use a read-only role connected to a read-only replica querying system stats views, and output must never include business row data.
4. **Mandatory Human Gate (`hasHumanGate: true`)**: Large code deletions, promoting warning rules to hard blocking, altering branch protection rules, or proposing production index drops must pass explicit human sign-off at `governance-gatekeeper`.

---

## 11. Authoritative Reusable Workflows & Template Index (`shipyard-kit/.github`)

All reusable static analysis workflows, shared rule packs, weekly report rendering scripts, and per-stack caller templates are hosted in **`shipyard-kit/.github` (`main` branch)** as the single authoritative source of truth; application repositories only copy minimal configs and caller templates:

| Asset Category | Description | Authoritative GitHub Link (`main`) |
| :--- | :--- | :--- |
| **Reusable Workflow Engine** | Read-only static analysis & tech-debt audit engine (includes optional `enable_flutter_analyze` / `enable_dart_code_linter` flags, default `false`) | https://github.com/shipyard-kit/.github/blob/main/.github/workflows/reusable-static-audit.yml |
| **Org Repo Weekly Self-Check Entrypoint** | `shipyard-kit/.github`'s own weekly static audit workflow | https://github.com/shipyard-kit/.github/blob/main/.github/workflows/weekly-static-audit.yml |
| **Shared Opengrep Rule Pack** | Cross-repo legacy org names, retired gateways & supply-chain security rules (LGPL-2.1) | https://github.com/shipyard-kit/.github/blob/main/static-analysis/opengrep/legacy-rules.yaml |
| **Unified Weekly Report Renderer** | Pure stdlib Python script aggregating tool JSONs and 90-day churn hotspot scores | https://github.com/shipyard-kit/.github/blob/main/static-analysis/scripts/render_weekly_report.py |
| **Rolling Issue Upsert Script** | Idempotently creates/updates each repository's single rolling pinned weekly audit Issue | https://github.com/shipyard-kit/.github/blob/main/static-analysis/scripts/upsert_weekly_issue.sh |
| **Multi-Stack Onboarding Guide Overview** | 3-phase rollout matrix, read-only guardrails & template mapping table | https://github.com/shipyard-kit/.github/blob/main/static-analysis/templates/README.md |
| **Flutter / Dart UI Templates** | Weekly caller workflow template and `analysis_options.yaml` config template (excludes `*.g.dart` / `*.freezed.dart` / `l10n`) | [weekly-flutter-dart.yml](https://github.com/shipyard-kit/.github/blob/main/static-analysis/templates/workflows/weekly-flutter-dart.yml) · [analysis_options.yaml](https://github.com/shipyard-kit/.github/blob/main/static-analysis/templates/configs/analysis_options.yaml) |
| **TS / Next.js Caller Template** | `Knip` + `dependency-cruiser` + `jscpd` + `Opengrep` | https://github.com/shipyard-kit/.github/blob/main/static-analysis/templates/workflows/weekly-ts-nextjs.yml |
| **Go Service Caller Template** | `deadcode` + `golangci-lint` + `jscpd` + `Opengrep` (optional SQL) | https://github.com/shipyard-kit/.github/blob/main/static-analysis/templates/workflows/weekly-go-service.yml |
| **GitOps YAML Caller Template** | YAML-only: `KubeLinter` + `flux-local` + `Opengrep` | https://github.com/shipyard-kit/.github/blob/main/static-analysis/templates/workflows/weekly-gitops-yaml.yml |
| **DB Read-Only Audit Caller Template** | Gated behind `vars.ENABLE_DB_READONLY_AUDIT == 'true'` and read-only replica DSN | https://github.com/shipyard-kit/.github/blob/main/static-analysis/templates/workflows/weekly-db-readonly.yml |
