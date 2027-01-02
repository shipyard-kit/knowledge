---
title: "Agent workflow_dispatch Catalog"
description: "This document is the repository-specific catalog for conversational agents (such as XWorkMate's Harness Workflow plugin): which workflow_dispatch workflows may be dispatched, what each input actually does, which inputs are dead, which combinations are illegal, and what evidence to verify after dispatch. General safe-dispatch/confirm/acceptance discipline is covered by the skill..."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Agent `workflow_dispatch` Catalog

This document is the **repository-specific** catalog for conversational agents (such as XWorkMate's Harness Workflow plugin):
which `workflow_dispatch` workflows can be dispatched, what each input actually does, which inputs are dead, which combinations are illegal,
and what evidence must be verified after dispatch. General "how to safely dispatch/confirm/verify" discipline lives in the
`github-actions-operational-dispatch` skill (`xworkspace-core-skills` repository). This document holds only
repository-specific facts and must be kept in sync as workflows change so drifting repo details never enter the generic skill.

Updated: 2026-09-23 (see [`uat-feature-release-and-schema-upgrade.md`](uat-feature-release-and-schema-upgrade.md) for UAT schema release rules)

---

## 1. `cron-rotate-domain-tls-certs.yaml` — Zero Inputs

`workflow_dispatch:` has no inputs; the dispatch payload only needs `ref`.

- `VAULT_ROLE: github-actions-platform-ops-toolkit-tls-rotation`. This role is bound strictly to this workflow and `refs/heads/main`; its policy permits only reading `kv/data/CICD` and updating `kv/data/CICD/domains/*`. Do not revert it to the general PROD role.
- With no parameters, all agent value lies in verification: a run conclusion of `success` does not guarantee the certificates actually rotated.

**Verification**: Do not rely solely on run conclusion. Check actual certificate expiration and issuance timestamps. Known failure mode —
Let's Encrypt rate-limits duplicate certificate sets to 5 per 168h (`too many certificates ... retry after ...`);
inside that rate-limit window, **any rerun is futile**. Tell the user directly to wait for the window to expire; do not suggest retrying.

---

## 2. `daily-main-snapshot.yaml` — Snapshots, Deployments, and Environment Matrix

Daily handles only full snapshots, read-only Shared readiness checks, and environment dispatch selected via `deploy_env`.
Migrations, baseline adoption, schema migration, and PROD releases are no longer Daily inputs; those operations go through
the `environment-data-operations.yml` Playbooks role + GitOps validation chain.

| input | Type | Current Behavior |
|---|---|---|
| `snapshot_tag` | string | Blank → `daily-build-$(date -u +%Y.%m.%d)` |
| `snapshot_source_ref` | string | Blank uses `main`; may also specify an explicit source ref |
| `deploy_env` | choice: sit / uat | Defaults to `uat`; PROD is not dispatched from the Daily Snapshot entry point |
| `repositories` | string, comma-separated | Blank → full build list in `.github/daily-snapshot-builds.json`; specifying a subset builds only and skips combined deployment |

- **`snapshot_source_ref` is active**: the value is passed as `SNAPSHOT_REF` to the tagging script; the new tag is pinned to that selected ref. It applies to the full repository matrix, not per-repo overrides; a single repo's PR branch cannot be used to release full UAT. You cannot move an existing tag to another commit — use a new retry tag instead.
- **Tag naming rules and hard constraints**:
  - **Must contain `daily-build-`**: the script defaults to `daily-build-YYYY.MM.DD`, and custom runs typically use `uat-daily-build-YYYY.MM.DD-rN`.
  - **Release-shaped tags such as `v*` (e.g., `v2026.08.15`) or `*-release-*` are strictly prohibited**:
    1. Release asset publishing (`release-manifest.json`) in each Service CI activates only for `daily-build-*`. The snapshot waiter verifies that asset only for SIT/UAT daily tags; controlled production `v*` tags use the immutable tag plus a passing CI run as their release contract.
    2. `v*` tags are routed directly to production (`prod`) by multi-environment routing rules, creating catastrophic accidental-release risk.
  - `infer_deploy_env_from_tag()` in `docs/tasks/tag-ai-workspace-mains.sh` infers the deployment environment by prefix
    (`v*`→prod, `release/*`→uat, `sit-*`/`snapshot-*`→sit, `uat-*`→uat, `prod-*`→prod,
    everything else falls back to `uat`) to choose which Vault role to exchange; this is only an implementation detail and does not replace the source-ref allowlist. For PROD, `snapshot_source_ref` **only** permits verified `v*` or `uat-daily-build-*` tags; `main` may only be used as the workflow trigger ref, not as a production artifact source.
    PROD must explicitly supply a new `v*` `snapshot_tag`; that tag is cut from the selected source tag and is immutable.
- **Tag immutability**: Snapshot tags never move or overwrite existing git tags. When `main` has new commits to build, use a new revision suffix (`-r2`, `-r3`, etc.).
- **Tag deprecation and ignoring rules (no physical deletion)**:
  - If a tag (such as `v2026.08.15` or `uat-daily-build-*`) is deprecated due to tagging error, severe defect, or misrouting, **never physically delete the tag from the remote** (preserve audit history and build traces).
  - **Release deprecation**: Use `gh release edit <tag>` to prefix the title with `[DEPRECATED] <tag>`, downgrade status to `Pre-release`, and add a `> [!CAUTION]` notice with the replacement version at the top of the Notes.
  - **GitOps and deployment isolation**: Environment config files (`.env.uat` / `.env.prod`) must never reference deprecated tags; fixes must ship as a brand-new revision or patch tag.
- The matrix spans 4 orgs, but each job processes only repositories in the build manifest belonging to its own org; `infra` and `xstream` currently have no manifest targets and are skipped. Each repository has an independent wait budget so one repo without a run does not falsely time out subsequent completed builds. `xworkmate-bridge` does not receive daily tag pushes; instead it triggers an explicit `workflow_dispatch` (`environment=uat`, `run_apply=false`) after tagging completes.

**Verification**: A green run does not guarantee every repo received the expected tag/release. Verify per repository with
`gh release view <tag> -R <repo>` or confirm the corresponding assets exist (`wait-daily-snapshot-builds.sh`
is this check itself — this item reminds agents not to skip it or rely solely on job conclusions).

---

## 3. `serverless-orchestrator.yml` — SIT Environment Releases and Independent Data Operations

After a full snapshot build completes, `daily-main-snapshot.yaml` dispatches `serverless-orchestrator.yml` (SIT) or `hybrid-orchestrator.yml` (UAT) according to the `deploy_env` matrix. SIT passes `operation=deploy`, `vault_env_path=sit`, and the immutable `tag_ref`; UAT is further dispatched to its child workflows by Hybrid according to GitOps topology. Daily passes no migration control parameters.

Only when dispatching serverless manually may data operations execute under that workflow's own protected inputs; it also explicitly passes `supabase_target_existing_strategy=accounts_merge` so existing `public` tables in UAT do not abort due to the reusable migration workflow's default `reject`. Accounts' `migratectl --merge` incrementally merges only users, identities, and sessions without deleting UAT rows. Manual dispatch also defaults to `accounts_merge`.

Only after the Serverless workflow succeeds and passes Accounts verification does the combined dispatcher continue calling `selfhost-orchestrator.yml` with fixed parameters `operation=deploy`, `vault_env_path=uat`, `target_domains=agent-proxy`, and the same `deploy_tag`. Agent Proxy's `agent_controller_url` points to this Serverless Web SaaS instance at `https://accounts-serverless-uat.onwalk.net` so registration never mistakenly connects to Selfhost Accounts; manual Selfhost dispatch without that input still falls back to the same Selfhost Web SaaS Accounts.

The source repo for Agent Proxy is `ai-workspace-xstream/xconnect-edge-agent`, which must be triggered for build by the same immutable `deploy_tag`; Selfhost deployment then reads `INTERNAL_SERVICE_TOKEN` from Vault via toolkit, checks out source at that tag, and deploys. The Agent repository only builds and publishes artifacts; it no longer deploys over SSH from its own GitHub Actions or reads repo-level Secrets.

Combined dispatch runs only when the full matrix succeeds and `repositories` is empty; partial repository filtering neither resolves a TAG nor dispatches any downstream environment.

Select `supabase_target_existing_strategy=replace_public` and check `supabase_target_confirm_replace=true` only when UAT is disposable and the operator explicitly confirms. The pipeline first uploads a `public` schema/data backup, then clears target `public` objects and imports the PROD snapshot; without confirmation or when `reject` is selected, it never writes to a non-empty target.

This automated chain is also the sole entry point that XWorkMate/OpenClaw plugins should call: plugins only dispatch workflows with an immutable `uat-daily-build-*` tag and poll results, never directly holding Vault, database, or Cloudflare credentials. The XWorkMate APP should connect to `XWORKMATE_BRIDGE_SERVER_URL` (UAT default `https://bridge-uat.onwalk.net`). `accounts-uat.onwalk.net` is a lightweight IAM/multi-tenant management plane protected by password + MFA, and Bridge should validate and distribute auth context on its behalf; plugins cannot bypass MFA or connect directly to internal Accounts endpoints. See [`xworkmate-openclaw-uat-automation.md`](xworkmate-openclaw-uat-automation.md) for the full tool contract.
Verification must include at least the workflow conclusion, no-op replay of Accounts merge, and live API responses for the UAT `/panel/management` top summary and user list.

## 4. `platform-ops.yaml` — ~20 Inputs, Most Dangerous Items

### 3.1 Implicit Rules (Hard-Coded Script/Workflow Behavior Invisible in YAML Schema)

Source: `.github/scripts/platform-ops/provision/platform-ops_provision_route-ref-to-an-explicit-profile.sh` and workflow header comments.

1. `run_application_deploy=true` must be paired with `run_infrastructure=true`; otherwise the script exits with `echo "::error::..." && exit 1` (the inventory/CMDB used by deployment is generated during the provision stage).
2. `run_full_stack=true` **forcibly overrides** both toggles above to `true` and forcibly enables DNS publishing — this is an explicit override, not a `||` fallback, so passing `false` will not weaken it.
3. `action=destroy` forces `run_infrastructure=true` / `run_application_deploy=false` regardless of the actual checkbox values.
4. `deploy_tag` is **required**, and CD is **pull-only**: the gitops side consumes only already-pinned image tags and never writes back to gitops because of a dispatch. Passing a tag that gitops has not pinned will **intentionally fail** during Deploy Web SaaS with `gitops pins 'latest', requested '<tag>'`. This is an intentional guard, not a bug — to deploy a given tag, first update `compose/web-saas/.env.uat` in `ai-workspace-infra/gitops` (contract in that repo's `docs/domains/IMAGE-TAG-CONTRACT.md`). **Agents should verify whether `deploy_tag` is pinned in gitops before dispatching**, rather than discovering it via a CI failure 20 minutes later.
5. `instance_plan` applies only to the `web-saas` host. Agent Proxy uses its own `agent_proxy_plan` input, defaulting to `1C1G` and optionally set to `1C2G`; it injects `AGENT_PROXY_PLAN_API` into the cloud provider's resource declaration instead of hard-coding into `agent-proxy.yaml`, so it cannot be accidentally overridden by Web SaaS sizing.
6. `target_domains="web-saas + agent-proxy"` uses `rf="web-saas-agent-proxy"`, Terraform workspace `uat-vultr-vps-platform-ops-toolkit-web-saas-agent-proxy`, and state key `uat/vultr-vps/platform-ops-toolkit/web-saas-agent-proxy.tfstate` — **not the same state** as `...-web-saas` used by `all` / `web-saas`. Dispatching this combination **creates two new hosts** rather than adding an agent-proxy to the existing `console-uat` host. Make this explicit during user confirmation so it is not mistaken for scaling the existing environment.
7. `concurrency.group: deploy-env-migration` + `cancel-in-progress: false` → global serial queue. Staying in `queued` for a long time after dispatch is normal; do not treat it as stuck and re-dispatch (re-dispatching only lengthens the queue).
8. The final delivery phase runs in fixed order: `switch_dns` handles DNS updates only; next, the matrix jobs `observe_web_saas_after_dns` and `observe_agent_proxy_after_dns` inspect service status and public endpoints in parallel; finally, `deployment_summary` aggregates deployment, DNS, service health, and data migration results. Service verification no longer executes before DNS updates.

### 3.2 Dangerous Fields (Require Explicit User Confirmation on the Field Itself Before Dispatch)

- `action=destroy`
- `dns_mode=prod-cutover`
- `vault_env_path=prod` (allowed only when source ref is `refs/tags/v*` or `refs/heads/release/v*`)
- `run_full_stack=true` (implicitly enables the two items above)

### 3.3 Parameters for Target Tasks (Concrete Case Verified 2026-08-02)

**Task: Provision UAT `web-saas` + `agent-proxy`**
```
ref: main
vault_env_path=uat, target_domains="web-saas + agent-proxy",
cloud_provider=vultr-vps, instance_plan=2C4G, action=deploy,
run_infrastructure=true, run_application_deploy=true,
target_domain_base=onwalk.net, deploy_tag=<gitops 已 pin 的值>,
dns_mode=none
```
Result: `web-saas` host `vc2-2c-4gb` (2C4G) and `agent-proxy` host defaulting to `vc2-1c-1gb` (1C1G);
to match legacy sizing, set `agent_proxy_plan` to `1C2G` at dispatch time.
Both are newly provisioned (isolated state), and DNS runs observe-only without shifting traffic.

---

## 5. `environment-data-operations.yml`

Unified data preflight, backup, reviewed migration, upgrade/rollback gates, and Akamai UAT preflight. Environment must be explicitly chosen as `uat`/`prod`; parameters include `mode`, immutable `release_tag`, candidate run/version/checksum, and non-sensitive `config_json`.
Legacy migration, rollback, and Akamai entry points are retired; `toolkit_action=restore` and automatic hard restores are no longer permitted.
One-time PROD→UAT import is restricted to `legacy_import`, UAT-only, and explicit `confirm_legacy_import=true`; routine releases do not copy data.
If real executors for full release or standalone app rollback are unregistered, execution must block — never treat dispatch itself as execution acceptance.
See [Unified Operations and Capability Boundaries](../data_migration/environment-data-operations.md).

---

## 6. Verification: Green Run ≠ Job Done

Historically, nearly every failure on this pipeline has been "green without taking effect." After dispatching, agents must never rely solely on run `conclusion`:

- **DB Setup / Deployments**: When `ansible-playbook --list-hosts` matches 0 hosts because `--limit` and the playbook's `hosts` pattern have an empty intersection, it still exits `0` — this actually occurred (`deploy_accounts_svc_plus.yml` used `hosts: accounts`, a group CMDB never assigned). Verify directly against service endpoints: `accounts-uat.onwalk.net/` returning **404 is expected** (the service mounts only `/api/*`); hit `/api/account/service-readiness` and expect **401** to prove connectivity. For console, run `docker exec web-saas-caddy wget -qS -O /dev/null http://console:3000/` on the host and expect 200.
- **Certificate Rotation**: See Section 1 — do not retry when hitting Let's Encrypt rate limits.
- **Snapshot Tagging**: See Section 2 — verify per repository that releases/assets actually exist.

---

## 7. Boundaries

Agents may call `workflow_dispatch` only on the four workflows listed in this document. Never create branches, tags, or PRs to bypass trigger rules, and never edit these workflows, their scripts, or target repositories (gitops, Vault) as a way to make a dispatch "succeed". When existing trigger or authorization rules cannot satisfy a legitimate request, inform the user honestly that a human must adjust routing or role bindings rather than bypassing them.
