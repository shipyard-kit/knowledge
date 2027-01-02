---
title: K3s Role Responsibilities and Dependency Matrix
description: "Archive note: This document preserves the original role inventory and point-in-time evidence; for the current actual status of V6, refer to the latest entries at the top of the V6 Planning and Deployment Status Archive and do not treat historical run records as current acceptance."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - k3s
---

# K3s Role Responsibilities and Dependency Matrix

> Archive note: This document preserves the original role inventory and point-in-time evidence; for the current actual status of V6, refer to the latest entries at the top of the [V6 Planning and Deployment Status Archive](PROD-K3S-V6-规划与部署状态归档.md) and do not treat historical run records as current acceptance.

> Source: `roles/vhosts/k3s_platform_bootstrap/k3s-role-map.md` from Playbooks `main` commit `7b7f44164ef1429dc86c01582393e704257ac386`; this is an archived copy, and runtime status must be verified against the latest receipts.

## Latest Call-Chain Review (2026-10-31)

| Stage | Current Status and Refactoring Items |
| --- | --- |
| Orchestrator → Playbooks | In run [41200258539](https://github.com/ai-workspace-infra/Platform-Orchestrator/actions/runs/41200258539), Resolve and IaC/Provision succeeded; [Deploy sub-run 41200534051](https://github.com/ai-workspace-infra/Platform-Orchestrator/actions/runs/41200534051) selected nodes from CMDB and GitOps and invoked Playbooks. The Deploy job still mixes in legacy Web SaaS variables and logic, which should be migrated item by item to their respective owners—establish the new call chain first before removing old implementations. |
| common / OS identity | The operator login check failed because Ansible expanded `$HOME` prematurely in an argument; [Playbooks #927](https://github.com/ai-workspace-infra/playbooks/pull/927) proposes a fix and splits out diagnostics, pending merge. Both read-only reproduction and the three corrected checks produced live `changed=0` evidence. |
| Host security baseline | `k3s_platform_bootstrap.yml` uses the `node_bootstrap.yml` entrypoint of `vhosts/common`, which configures hostname, OS identities, and data disk, but does not invoke the SSH, fail2ban, limits, and firewall tasks in `common/tasks/main.yml`; therefore it cannot claim a complete baseline. Reusable baseline tasks and SSH/K3s network rules should be reviewed, wired in, and backed by live receipts, avoiding direct reuse of the old entrypoint that rewrites hostname/hosts. |
| Data disk, K3s, Flux | This run stopped at the identity check; auditor confirmed `/dev/sdc` (100 GB) is unformatted/unmounted and K3s is not running. There are no successful receipts for downstream steps, live identity/RBAC, or service acceptance. |

The table above reflects actual runtime status; dated entries below preserve historical snapshots. Do not mark the current node as accepted merely because a role exists, code was merged, or prior CI passed.

### Workflow DAG and Matrix Refactoring Target

The longest serial `needs` chain in a control-plane workflow should be kept to 3–5 jobs; same-layer matrix replicas count as a single stage. The root workflow already has five stages: Resolve → IaC/Provision → Deploy → Migrate/Configure → Verify. The Deploy sub-workflow still contains multiple mixed legacy service chains and must be refactored according to real dependencies—do not shorten the graph by hiding dependencies or stuffing execution code into the orchestrator.

By static inspection of Orchestrator `main` `2e25af0f`, the longest chain in `selfhost-stage-deploy.yml` is **10 jobs**:

```text
parent-gate → provision → capture_web_saas_baseline → update_gitops_tags
→ initialize_empty_web_saas → deploy_web_saas → accept_web_saas_upgrade
→ deploy_agent_proxy_non_iac → deploy_monitor_agent → stage-output
```

The repository depth policy currently keeps a 10-layer historical exception for this file; the goal is to gradually reduce it to at most 5 layers with complete real owner calls and receipts, then remove the exception. Historical dependencies cannot be dropped merely because the graph is long; paths covering data initialization, mutations, proxy, and monitoring must each have their true ordering and impact confirmed.

| Stage | Responsibility and Matrix | Outputs and Failure Propagation |
| --- | --- | --- |
| 1 Resolve | Control plane parses inputs, pins base repository SHAs, and verifies release records against the unique GitOps target | Outputs target inventory and scope; fails immediately on mismatch |
| 2 IaC | Dispatches IaC owner by declared provider/account/namespace matrix; identical state must execute serially | Independent state and CMDB receipts per target; failed targets must not proceed to deploy |
| 3 Bootstrap / Deploy | Calls Playbooks owner by CMDB node matrix: common, data disk, K3s, identity, and Flux; Flux manages add-ons and business resources | Verifies node, identity, and Flux handoff receipts; node failures must not masquerade as success |
| 4 Migrate / Configure | Dispatches owners only for explicitly selected migration or configuration operations; `deploy` never runs data migration implicitly | Collects results per target; skipped must be distinguishable from succeeded |
| 5 Verify / Report | Aggregates receipts from every owner and matrix item, invoking read-only acceptance over actual execution scope | Missing, failed, skipped, and not-run are recorded separately; green CI never replaces real identity/business acceptance |

Matrix inputs come from the pinned GitOps declarations and IaC CMDB of the run, never synthesized from node names or batches; matrix outputs must correlate per target rather than keeping only the last output. Work requiring distinct permissions, approvals, or runners remains in separate jobs, with true ordering expressed by owner or Flux dependencies. Before splitting, record existing callers and operational semantics, and proceed as owner implementation → caller switch → receipt verification → old copy removal; this section is a target design and has no completed refactoring receipt yet.

## Current Mainline and Dependencies

```text
IaC CMDB + desired GitOps config resolved to commit
  → Entrypoint binds target
  → common: hostname, three OS accounts/groups, and invokes web_saas_data_volume to prepare dedicated data disk
  → k3s_platform_bootstrap (orchestration only)
      → flux_gitops / k3s_identity: input preflight
      → k3s-cluster-server: control-plane initialization and API readiness
      → helm_cli: Helm client
      → flux_controllers: Flux controllers and rollout
      → flux_gitops: source/root handoff and standalone receipt
      → k3s_identity: delivery of three auth credentials and real allow/deny checks
      → flux_workload_readiness: readiness evidence for declared sources, Kustomizations, and HelmReleases
  → Flux reconciles RBAC, ESO/TLS, Vault, DB, monitoring, and business resources per GitOps dependencies
```

RBAC must be ready before running live identity authorization acceptance; it must not depend in reverse on not-yet-issued three-identity credentials, nor may "admin impersonation succeeded" substitute for real identity login. Hostname, Flux root name, environment batch directory, and source path are each independent and never inferred from naming.

## Current Related Role List (2026-10-31)

The status below distinguishes repository `main`, open merge candidates, and live production acceptance. Role existence or green CI does not mean the target cluster is deployed.

| Item | Current Status | Current Responsibility and Gaps |
| --- | --- | --- |
| `vhosts/common` and dedicated data disk | ✅ [Playbooks #916](https://github.com/ai-workspace-infra/playbooks/pull/916) merged; ❌ target node disk readiness pending acceptance | The generic K3s entrypoint calls the data disk role via common and emits the common receipt only after mount and UUID verification pass; previously the node's 100 GB disk was unmounted with no filesystem and must be re-verified after execution |
| PROD-K3S-V6 current node read-only observation | ❌ 2026-10-31 18:16 Asia/Shanghai live SSH inspection; not a pipeline receipt | hostname `prod-k3s-v6`, Debian 13, 2 vCPU / ~3.8 GiB; root/operator/auditor all logged in via SSH successfully. operator has `/bin/bash` and writable home, with sudo limited to `systemctl is-system-running`; auditor cannot read `/etc/shadow`, write `/etc`, or use sudo. `/dev/sdc` (100 GB) has no filesystem/mount; K3s/kubectl and operator kubeconfig do not exist; `fail2ban`, `auditd`, and `ufw` are inactive. Cloud firewall requires IaC verification. Inspection was read-only and made no production changes |
| `k3s_platform_bootstrap` | ✅ Playbooks #903 merged | Only orchestrates sub-roles and dependency order |
| `k3s-cluster-server` | ✅ #903 merged | K3s control-plane initialization, hostname check, API readiness; does not install add-ons |
| `k3s-cluster` | ✅ #903 removed old implementation | Both installation entrypoints switched to `k3s-cluster-server` |
| `helm_cli`, `flux_controllers`, `flux_gitops`, `k3s_identity` | ✅ #903 merged | Responsible respectively for Helm client, Flux controllers, declaration handoff, and three-identity delivery/verification; live identities, Vault writer, and RBAC still require target-cluster acceptance |
| `k3s` old installer | ✅ [Playbooks #905](https://github.com/ai-workspace-infra/playbooks/pull/905) merged and old implementation removed | Installation is owned by server; non-default CNI is explicitly rejected and must be delivered as a separate CNI capability |
| `k3s_platform_addon`, `k3s-addon` | ✅ Removed from current code and callers | Platform add-ons are explicitly selected per environment via GitOps; Flux adoption and runtime acceptance of existing releases still need item-by-item verification |
| cert-manager, reloader, APISIX, ExternalDNS, NGINX Ingress | ✅ [GitOps #681](https://github.com/ai-workspace-infra/gitops/pull/681) merged | Independently selectable Flux templates provided, not yet wired into any environment; ExternalDNS defaults to dry-run |
| ESO, Caddy | ✅ V6 HelmRelease declarations exist in GitOps; ❌ actual reconciliation and service acceptance pending | No longer installed redundantly via the old addon role |
| `k3s-reset` | ❌ Security boundary pending fix; [Playbooks #915](https://github.com/ai-workspace-infra/playbooks/pull/915) pending merge | Empty-node no-op fix verified on target node; reset of an installed cluster still needs separate verification and is not an initialization dependency |
| `k3s_runtime_secret_sync` | ✅ Standalone operations entrypoint | Not part of bootstrap; generic KV sync and environment-specific projections still need cleanup |
| OS operator and K3s client prerequisites | ✅ Playbooks [#925](https://github.com/ai-workspace-infra/playbooks/pull/925) merged; ❌ formal common receipt on target node pending | common configures and verifies the operator interactive shell at creation time. Live SSH proved shell/home work, but `kubectl`/`k3s` are not installed; common does not deliver kubeconfig/RBAC or add sudo/runtime socket permissions |
| operator kubeconfig and RBAC | ⚠️ Playbooks [#924](https://github.com/ai-workspace-infra/playbooks/pull/924), GitOps [#686](https://github.com/ai-workspace-infra/gitops/pull/686) checks passing, pending merge | `k3s_platform_bootstrap` orchestrates the K3s identity role to deliver the default kubeconfig for operator; GitOps RBAC declaration scopes business-namespace reads on Pods/ReplicaSets/Events and Deployment scale-only. Live K3s is not installed and no kubeconfig exists, so live allow/deny checks have not run |
| Three identities and Flux RBAC | ✅ [GitOps #682](https://github.com/ai-workspace-infra/gitops/pull/682), [Playbooks #906](https://github.com/ai-workspace-infra/playbooks/pull/906) merged; ❌ target-cluster acceptance pending | Base three-identity and RBAC declarations are on main; extra runtime reads for operator are added in pending #686. Operator default kubeconfig is managed by the K3s identity role and must not be mapped by common. Live authentication and allow/deny checks remain pending on the target cluster |
| Orchestrator → IaC CMDB → Playbooks | ⚠️ Parameter selection and call entry merged; end-to-end production run not accepted | [Orchestrator #1585](https://github.com/ai-workspace-infra/Platform-Orchestrator/pull/1585) merged: selects exact target declaration from IaC CMDB catalog and resolves K3s bootstrap reader, SSH Vault fields, and three-identity writer parameters from GitOps host vars. GitOps [#684](https://github.com/ai-workspace-infra/gitops/pull/684) and Playbooks [#920](https://github.com/ai-workspace-infra/playbooks/pull/920) merged, but there is no new receipt for live reader auth and target path allow/deny. The latest apply [#41187083044](https://github.com/ai-workspace-infra/Platform-Orchestrator/actions/runs/41187083044) used a pre-merge revision and stopped at the old Vault `ref` claim before common, data disk, or K3s/Flux ran; the full chain must be re-accepted from current main |
| Vault writer and live identity acceptance | ❌ Runtime acceptance incomplete; [Playbooks #918](https://github.com/ai-workspace-infra/playbooks/pull/918), [GitOps #683](https://github.com/ai-workspace-infra/gitops/pull/683) merged | K3s identity writer policy/role was applied selectively, granting create/read on exactly three paths and bound to the protected PROD Deploy identity; this identity archives issued credentials and is not used for node SSH login or common public key reads. Live JWT login, adjacent-path denial, and three-account RBAC remain pending |
| common Vault public key reader | ✅ GitOps [#684](https://github.com/ai-workspace-infra/gitops/pull/684), Playbooks [#920](https://github.com/ai-workspace-infra/playbooks/pull/920) merged; ❌ production auth and path denial unaccepted | Declaration and HTTPS KV v2 reader implementation are on main; live authentication still needs to verify that only the three OS public key records are allowed and adjacent paths are denied |
| Verify stage preconditions | ✅ [Orchestrator #1587](https://github.com/ai-workspace-infra/Platform-Orchestrator/pull/1587) merged; ⚠️ [#1589](https://github.com/ai-workspace-infra/Platform-Orchestrator/pull/1589) owner-contract fix pending merge | Verify requires Resolve, IaC/Provision, and Deploy to succeed before running; #1589 passes workflow checks but is still OPEN |
| Flux handoff and service deployment | ❌ No complete runtime acceptance evidence yet | Latest apply failed in Provision, skipping Deploy/Migrate/Verify; recent runs are push/PR CI only with no subsequent production `workflow_dispatch`. There is no current-run readiness evidence for common, data disk, OS/K3s identities, K3s/Flux, Vault, PostgreSQL, Observability, Web SaaS, or Ingress. Re-dispatch from current main after related PRs merge and record live receipts |

### Optional Checks: Vault OIDC

Select checks based on the identity provider actually used by the deployment or workflow; neither item is a mandatory gate for every K3s initialization or service deployment. When selected, verify the declaration in the pinned GitOps commit, exact identity binding of the Vault role, least-privilege paths and capabilities in referenced policies, and live authentication showing authorized paths allowed and adjacent paths denied. When not selected, mark "N/A" and do not infer configuration or acceptance.

| Optional Check | Scope | Verification Items | Status Recording Rule |
| --- | --- | --- | --- |
| `vault_github_oidc` | Jobs authenticating to Vault via GitHub Actions OIDC | Repository, workflow, ref/environment claims; GitOps policy references; least-privilege path grants and allow/deny results | Check only when applicable; does not imply Vault role or runtime identity acceptance |
| `vault_google_oidc` | Jobs authenticating to Vault via Google OIDC | Issuer, audience, subject claims; GitOps policy references; least-privilege path grants and allow/deny results | Check only when applicable; does not imply Vault role or runtime identity acceptance |

Optional OIDC checks do not replace independent Kubernetes authentication and RBAC acceptance for K3s `root`, `operator`, and `auditor`, nor do they automatically authorize modifying Vault auth mounts, roles, or policies. The SSH observations above are manual point-in-time checks and do not constitute `COMMON_NODE_VERIFIED`, K3s/Flux bootstrap, or formal pipeline receipts; the full security baseline, data disk UUID/mount evidence, and cloud firewall state must still be executed and accepted by their respective owners.

[Playbooks #904](https://github.com/ai-workspace-infra/playbooks/pull/904), which moved this inventory file into its current directory, is merged. All roles follow the single-responsibility rules in `AGENTS.md`.

## Mainline Execution Roles

| Role | Single Capability | Preconditions | Outputs / Acceptance |
| --- | --- | --- | --- |
| `vhosts/common` `node_bootstrap.yml` | Validates node identity, creates three OS accounts, and chains declared dedicated disk preparation | Exact CMDB node, controlled SSH public keys; existing node and PV affinity checks | Mainline emits `COMMON_NODE_VERIFIED` only after disk mount and UUID evidence pass; does not represent a full host security baseline |
| `vhosts/common` OS Vault reader | Reads public keys for the three accounts via a controlled Vault session | Explicit HTTPS Vault, target environment, read-only session; strict TLS verification; depends respectively on GitOps reader declaration and exact read-only Vault role | Candidate #920 uses KV v2 HTTPS API without requiring Vault CLI on the runner; fails on missing or denied read; no live V6 invocation receipt yet |
| `web_saas_data_volume` | Verifies and prepares the declared dedicated filesystem | Matching CMDB instance, volume, and device; empty-disk initialization requires explicit authorization | Mount point, UUID, filesystem evidence; never automatically reformats an existing filesystem |
| `k3s-cluster-server` | Initializes single-node K3s control plane | Hostname set by common; volume evidence passed when a dedicated disk is required | K3s service started and API `/readyz`; skips installer on existing installation (does not imply upgrade) |
| `k3s_platform_bootstrap` | Orchestrates sub-roles in dependency order | Entrypoint binding, common, and data disk roles complete | Runs sub-roles sequentially; stops on failure; does not represent business service acceptance |
| `helm_cli` | Prepares Helm client | Host packages/CA/network | Existing client or successful install; deploys no charts |
| `flux_controllers` | Initializes Flux CLI and controllers | K3s API, private admin kubeconfig | Controller rollout ready |
| `flux_gitops` | Reviewed source/root handoff | GitOps config resolved to commit and ready Flux | Flux handoff receipt; does not claim business Ready |
| `k3s_identity` | Maps OS users to Kubernetes subjects and manages the three-identity lifecycle | OS three accounts created by common, actual CA/UID, GitOps RBAC, controlled Vault writer | Separate keys/certs/private kubeconfigs; currently only `operator`'s `~/.kube/config` points to its restricted identity config; KV CAS archival, live auth, and allow/deny checks |
| `flux_workload_readiness` | Read-only observation of declared Flux objects | Three-identity tasks complete and GitOps specifies objects to observe | Standalone `FLUX_OBJECTS_READY` receipt recording each object's revision; does not replace app API, data, and user-flow acceptance; candidate in #918, not production-verified |

Generators, templates, defaults, and acceptance scripts moved with their capability; no second implementation was duplicated. Existing `k3s_platform_*` and `k3s_identity_*` form the call contract, with no environment-specific aliases added.

## Inputs, Evidence, and Re-run Boundaries

| Stage | Required Inputs and Failure Conditions | Recordable Evidence and Re-run Boundaries |
| --- | --- | --- |
| Entrypoint selection | `MATRIX_HOST`, CMDB file and SHA, pinned GitOps checkout/SHA, in-repo resource declaration path, and new receipt path; fails on target/region/instance/disk mismatch | Current GitOps/Playbooks SHA, CMDB SHA, and instance ID; entrypoint currently still validates Linode fields, so cross-provider support must not be assumed |
| common | Node name, OS identities, and declared dedicated disk inputs; stops on existing node/PV affinity conflict or unready disk | Mainline `COMMON_NODE_VERIFIED` includes node, OS identities, instance ID, and mount evidence; does not mean fail2ban, auditd, UFW, or cloud firewall passed |
| Dedicated disk | Exact volume ID, device, mount target, and filesystem; stops if mounted elsewhere, unknown signature, or target already contains files | Records real UUID and mount result; verifies same device and preserves data when already mounted; initializes only signature-free empty disks with explicit authorization |
| Control plane and Flux | Hostname, K3s version, private admin kubeconfig, declared source/root/path; fails on mismatch between declaration and live node/version/disk | `FLUX_HANDOVER_VERIFIED` records source/applied revision plus cluster and node markers; does not imply RBAC, identity, or business readiness. Current active verifier enforces single node and ext4 |
| Three identities | Declared RBAC Kustomization is Ready on current generation with selected commit applied; separate short-lived Vault writer, actual CA, UID, and allow/deny manifest | Master issues separate credentials, verifies trust chain, and writes with KV v2 CAS=0 while keeping the CA private key on master; fails on differing records, partial issuance, or expired certs—never deletes data to force retries |
| Services and DNS | GitOps dependency graph, controlled credentials and artifacts required by services, target environment declarations | Records per-service health, API, and data evidence separately; DNS changes must follow separate declarations and authorization, and Flux handoff receipt is neither traffic cutover nor service acceptance |

**Receipt timing:** Currently `flux_gitops` writes its handoff receipt before `k3s_identity` runs. If the identity task fails, that file may still exist; consumers must check both the overall playbook/owner process exit status and live identity acceptance, never treating the file or `FLUX_HANDOVER_VERIFIED` alone as mainline success.

The entrypoint identity-field assertions run before common and data disk; full role preflights for `flux_gitops` and `k3s_identity` run after both. Therefore, when certain Flux inputs are missing, one cannot claim that no host or data-disk actions have occurred; preflight checks should be reinforced upstream in the caller.

Matching existing mounts and protected identity state allow partial retries; there is currently no full repeat-run evidence on the target node. Upgrades or migrations of database versions, SQL schemas, Vault Raft, monitoring storage, and other persistent volumes are still handled as new clusters and separate storage; code or receipt rollback does not equal data rollback.

## Verification and Release Boundaries

This change synchronized affected Python wrappers, test imports, Ansible entrypoints, and CI path filters. Contract tests verify that the orchestrator has no direct side effects, standalone roles resolve cleanly, preflight failures stop before installation, and the live identity generator enforces certificate/target binding/CAS behavior. Production verification must separately record the live GitOps/Playbooks SHA, CMDB instance, run ID, and real identity/service outcomes.

This merged split performed no uninstallation, in-place upgrade, disk deletion, data migration, DNS update, or credential rotation. A rollback PR restores only code call paths; it neither rolls back data nor revokes issued certificates.

## Historical Roles and Migration Record

The table below records legacy implementations and dispositions at the completion of #903; subsequent changes follow the top status table and corresponding PRs.

| Original Role | Actual Responsibility / Issue | Disposition and Follow-up Boundary |
| --- | --- | --- |
| `k3s_platform_bootstrap` | Previously mixed K3s, Helm, Flux, handoff, credential generation, and acceptance; README held stale paused-state notes | Converted to an orchestrator that only invokes sub-roles; all execution logic moved to respective sub-roles |
| `k3s-cluster-server` | Old bootstrap installed K3s/Flux/ESO together, wrote business namespaces/Vault token Secrets, hardcoded target in static vars, and left five action files empty | Kept as the sole mainline control-plane install role; replaced old mixed bootstrap, removed empty actions, static vars, unused templates, and old generator script. Implements init only; non-bootstrap actions explicitly rejected |
| `k3s-cluster` | Script installed K3s, then implicitly installed nerdctl/CNI, local Registry, and self-signed CA; duplicated install with bundled extras | Merged control-plane capability into `k3s-cluster-server`; updated both playbook callers and deleted directory. New mainline does not implicitly create Registry; this behavior change must be confirmed in review |
| `k3s` | Legacy script mixed K3s/Helm/CNI; meta auto-depended on common; contained hardcoded domains and ignored errors | Unified K3s installation into server, switched callers, removed old implementation. Non-default CNI explicitly rejected and must be delivered via a separate GitOps declaration and execution chain |
| `k3s_platform_addon` | Managed cert-manager/ESO/reloader/Caddy/APISIX/external-dns directly via Helm with business routes/domains by default; overlapped with GitOps resource owner | Old implementation and entrypoints removed; environments opt into Flux templates as needed, with adoption of existing releases verified separately |
| `k3s-addon` | Script managed ingress/DNS, meta auto-installed cert-manager, contained ignored errors and destructive operations | Old implementation and callers removed; Ingress and DNS are delivered via reviewed GitOps/IaC |
| `k3s-reset` | Invoked reset script, old default `cluster_reset=enable`; destructive recovery | Retained separately, excluded from init dependencies. Not executed here; explicit confirmation, exact scope, backup, and recovery verification guards still need hardening |
| `k3s_runtime_secret_sync` | Vault KV field CAS sync including dev-registry projection mode; not K3s install/RBAC | Retained as standalone ops entrypoint outside bootstrap. Split generic KV sync from environment projection later; must not automatically widen path permissions or overwrite business records |

These historical role issues are inventory findings; not every legacy implementation was refactored in this change, so "not called by current mainline" must not be rewritten as "all stale code across the repo has been cleaned up."

### Entrypoints and Legacy Caller Migration

| Entrypoint | Call Path | Scope |
| --- | --- | --- |
| `k3s_platform_bootstrap.yml` / `scripts/pipeline/bootstrap-k3s.sh` | CMDB → common (invoking dedicated disk role) → bootstrap sub-role DAG | Standard IaC delivery |
| `k3s_platform_bootstrap_with_gitops.yml` | bootstrap sub-role DAG | Caller completes common/storage and non-sensitive input binding first |
| `k3s_identity_bootstrap.yml` | Direct `k3s_identity` | Standalone identity init on an existing master without reinstalling cluster |
| `k3s-cluster.yaml`, `setup-k3s-node.yaml`, `init_k3s_cluster_server` | Direct `k3s-cluster-server` | Control-plane init only, target group unified as `k3s`; no longer implicitly deploys Registry/Flux/ESO |
| `k3s_reset.yml`, `reconcile_k3s_runtime_secrets.yml` | Retained standalone legacy entrypoints | Not dependencies of new bootstrap; never auto-executed |

Empty worker roles and entrypoints were removed. Standalone scripts simulating Flux/ESO installation do not constitute acceptance of this DAG; historical OrbStack simulation probes are not evidence of the split call chain or idempotency.

The legacy Dev reusable workflow still pins a historical Playbooks SHA and does not automatically adopt this split; its dedicated adapter still relies on old source/root defaults and lacks the full identity contract. It is not a wired-up new entrypoint—before updating that consumer, populate configuration and common prerequisites from the selected GitOps declaration rather than merely bumping the checkout SHA or citing old receipts as passing.
