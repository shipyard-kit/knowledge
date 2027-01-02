---
title: PROD-K3S-V6 Production Node Seamless Host Cutover Retrospective and Standardized SOP Runbook
description: 'Retrospective and standardized SOP for the PROD-K3S-V6 production node host cutover, covering seamless cross-cloud replacement of a single-node K3s host, zero-loss state and data cutover, and incremental catch-up.'
entity: open-platform
doc_type: reference
lang: en
status: published
slug: prod-k3s-v6-host-cutover-retrospective-sop
tags:
  - open-platform
  - k3s
  - operations
---

# PROD-K3S-V6 Production Node Seamless Host Cutover Retrospective and Standardized SOP Runbook

> **Document Version**: v1.0.0 (Release)  
> **Archive Date**: 2026-11-16  
> **Execution Status**: Cutover complete (running 100% independently and stably on the new node)  
> **Author / Operator**: DevOps Delivery Team  
> **Applicable Scenarios**: Seamless cross-cloud, cross-host replacement of a single-node k3s cluster, zero-loss state and data cutover, and sub-minute incremental catch-up sync.

---

## 1. Architecture and Evolution Background

### 1.1 Node Topology Comparison

| Dimension | Source Host (Old Node) | Target Host (New Node) |
| :--- | :--- | :--- |
| **Cloud Provider & Region** | Akamai (Linode) Tokyo | ULightHost Hong Kong (hk-02) |
| **Public IPv4** | `172.237.24.232` | `152.32.131.48` |
| **Operating System** | Debian 13 (Trixie), Linux 6.12.113 | Debian 12 (Bookworm), Linux 6.1.0-41 |
| **Hardware Spec** | 2C4G, NVMe SSD | 2C4G, high-performance cloud disk |
| **k3s Version** | v1.37.1+k3s1 (Cluster ID: 6) | v1.37.1+k3s1 (Cluster ID: 36) |
| **Pod CIDR** | `10.52.0.0/16` | `10.54.0.0/16` (zero overlap) |
| **Service CIDR** | `10.53.0.0/16` | `10.55.0.0/16` (zero overlap) |
| **Cross-Cloud Tunnel Private IP** | `10.254.253.1` (WireGuard `wg-subm`) | `10.254.253.2` (WireGuard `wg-subm`) |

### 1.2 Core Business Domains and Cutover Targets

- **Web Console**: `console.svc.plus` -> CNAME `console-selfhost-prod-v6.svc.plus` -> A `152.32.131.48`
- **Accounts & Auth Center**: `accounts.svc.plus` -> CNAME `accounts-selfhost-prod-v6.svc.plus` -> A `152.32.131.48`
- **Billing & Payment Center**: `billing.svc.plus` -> CNAME `billing-selfhost-prod-v6.svc.plus` -> A `152.32.131.48`
- **Platform Credentials Center**: `vault.svc.plus` -> CNAME `vault-selfhost-prod-v6.svc.plus` -> A `152.32.131.48`
- **Business Database Endpoint**: `postgresql.svc.plus` -> CNAME `postgresql-selfhost-prod-v6.svc.plus` -> A `152.32.131.48`
- **Corporate Website**: `xworktech.com` -> A `152.32.131.48`

### 1.3 Related Repositories, Playbooks, Roles, and Scripts

1. **Core Code and Configuration Repositories**:
   - **`ai-workspace-infra/playbooks`** (`https://github.com/ai-workspace-infra/playbooks.git`): Roles and execution scripts for k3s platform bootstrap, cross-cloud migration, DNS cutover, scheduled self-reconciliation, and acceptance checks.
   - **`ai-workspace-infra/gitops`** (`https://github.com/ai-workspace-infra/gitops.git`): Source of truth for cluster declarations and Flux orchestration, containing source/target node manifests, Flux root entrypoints, and business table migration contracts.
   - **`ai-workspace-services/knowledge`** (`https://github.com/ai-workspace-services/knowledge.git`): Archive repository for platform delivery standards, architecture plans, and this retrospective SOP runbook.

2. **Key Playbooks, Roles, and Script Components**:

| Category | Component Path (relative to `ai-workspace-infra/playbooks`) | Responsibility |
| :--- | :--- | :--- |
| **Bootstrap Pipeline (P3)** | `scripts/pipeline/bootstrap-k3s.sh`<br>`k3s_platform_bootstrap.yml` | Validates GitOps/CMDB digests, then orchestrates blank-node initialization and Flux delivery |
| **Bootstrap Role Chain (P3)** | `roles/vhosts/common`<br>`roles/vhosts/k3s-cluster-server`<br>`roles/vhosts/helm_cli`<br>`roles/vhosts/flux_controllers`<br>`roles/vhosts/flux_gitops`<br>`roles/vhosts/k3s_identity` | OS hostname and three-role accounts, k3s control plane, Helm, Flux controllers/GitOps onboarding, and RBAC verification |
| **Self-Reconciliation Timer (P3)** | `ansible-pull-timer.yml`<br>`pull_flux_controller_limits.yml`<br>`roles/vhosts/ansible_pull_timer` | Installs `git` / `ansible-core` and registers `ansible-pull-flux-limits.timer` to periodically reconcile Flux resource limits |
| **P6 Migration Orchestration** | `k3s_platform_migration_p6.yml`<br>`scripts/execute_migration_p6.py` | Sets up WireGuard, restores the Vault Raft snapshot, and performs full PostgreSQL logical import without switching DNS |
| **P7 Cutover Orchestration** | `k3s_platform_dns_cutover_p7.yml`<br>`scripts/execute_dns_cutover_p7.py` | Runs incremental catch-up sync during the cutover window, reconciles Cloudflare DNS, and executes endpoint probes |
| **Migration Ops Role (P6-P8)** | `k3s_platform_migration_ops.yml`<br>`roles/k3s_platform_migration`<br>(`files/common.py`, `audit_business_tables.py`, `catchup_sync.py`, `probe_cutover.py`, `isolate_source_cluster.py`) | Reusable ops role supporting 42-table verification (`audit`), rapid catch-up (`catchup`), end-to-end probing (`probe`), and source scale-down/isolation (`isolate_source`) |
| **DNS & Unit Tests** | `update_site_dns.yml`, `roles/cloudflare_dns`<br>`tests/test_k3s_platform_migration_role.py` | Cloudflare DNS record reconciliation and contract/syntax unit tests for `k3s_platform_migration` |

3. **GitOps Declarations and Vault KV Path Index** (relative to `ai-workspace-infra/gitops`):
   - Source node declaration: `resources/svc.plus/prod/akamai/prod-k3s-v6.yaml` (Flux root path: `./environments/clusters/prod-k3s-v6`)
   - Target node declaration: `resources/svc.plus/prod/ulighthost/prod-k3s-v6-ulhost.yaml` (Flux root path: `./environments/clusters/prod-k3s-v6-ulhost`)
   - 42-table business audit list: `operations/accounts-migration/target-business.yaml`
   - Core Vault KV paths: `kv/prod/security/{root,operator,auditor}`, `kv/prod/platform/{prod-k3s-v6,prod-k3s-v6-ulhost}/ssh`, `kv/prod/platform/prod-k3s-v6-ulhost/vault-unseal`, `kv/prod/database/postgresql/*`

---

## 2. End-to-End Migration Timeline Retrospective

```
[阶段 P1-P4] 目标空环境就绪与 GitOps 全栈渲染部署 (~35 min)
    │
    ▼
[阶段 P5] 跨云网络打通 (Submariner + WireGuard 互联) (~8 min)
    │
    ▼
[阶段 P6.1] Vault 状态迁移 (Raft 快照恢复 + Shamir Unseal + ESO 对账) (~6 min)
    │
    ▼
[阶段 P6.2] PostgreSQL 逻辑基线迁移与表结构核验 (~12 min)
    │
    ▼
[阶段 P6.3] 目标端服务独立就绪验证与 --resolve 探测全绿 (~5 min)
    │
    ▼
[阶段 P7.1] 秒级增量数据追平 (Data Catchup over WireGuard) (~60s)
    │
    ▼
[阶段 P7.2] DNS 公网 A 记录正式切换与生效传播 (~2 min)
    │
    ▼
[阶段 P8] 老机 Flux 挂起与业务副本归零，目标机独立承载测试 (~3 min)
```

**Total Elapsed Time**: approximately **1 hour 12 minutes** (public traffic downtime/unavailability: **0 seconds**; business data discrepancy: **0 loss**).

### 2.1 Automated Pipeline and Phased Playbook / Script Matrix

Core scripts and playbooks throughout the migration lifecycle are strictly decoupled by phase boundary; cross-phase privileged actions are forbidden (for example, P6 must not switch DNS, and P8 must not stop the source host before probes pass):

| Phase | Entry Playbook / Pipeline | Underlying Scripts / Roles | Phase Responsibility & Guardrails | Actual Execution Notes (This Round) |
| :--- | :--- | :--- | :--- | :--- |
| **P3**<br>Platform Bootstrap & Onboarding | `scripts/pipeline/bootstrap-k3s.sh`<br>→ `k3s_platform_bootstrap.yml` | `vhosts/common`, `vhosts/k3s-cluster-server`, `vhosts/helm_cli`, `vhosts/flux_controllers`, `vhosts/flux_gitops`, `vhosts/k3s_identity`, `vhosts/ansible_pull_timer` | Establishes OS identities on the blank target, initializes the k3s control plane, onboards Flux to `ai-workspace-infra/gitops` (producing `p3-bootstrap-receipt-*.json`), validates RBAC, and configures the `ansible-pull` timer | The 15:43 run (`bootstrap-20261116T154309.log`) completed `flux_gitops` and produced the `FLUX_HANDOVER_VERIFIED` receipt, hitting `unreachable=1` due to a transient SSH drop at the end of `k3s_identity`; the 16:11 rerun (`task-713`) was canceled at 16:15 during `k3s-cluster-server` and pods were aligned manually afterward; `ansible-pull-timer.yml` remains to be run |
| **P6**<br>State & Full Migration | `playbooks/k3s_platform_migration_p6.yml` | `playbooks/scripts/execute_migration_p6.py` | Verifies the WireGuard tunnel, migrates the Vault Raft snapshot and reconciles ESO, completes full logical PostgreSQL import and 73-table audit, and **explicitly asserts that public DNS has not switched to the target host** | P6 completed cleanly, produced `p6-migration-receipt-*.json`, and passed all target-side `--resolve` checks |
| **P7**<br>Catch-Up Sync & DNS Cutover | `playbooks/k3s_platform_dns_cutover_p7.yml` | `playbooks/scripts/execute_dns_cutover_p7.py` | Runs rapid PostgreSQL incremental sync during the cutover window (clean schema recreate followed by `pg_restore`), applies or generates the Cloudflare DNS A/CNAME change list, and validates HTTPS responses | Completed window catch-up (`users=39, tenants=1, billing_plans=24, subscriptions=7` 100% matched) and public DNS switch |
| **P6 – P8**<br>Reusable Cross-Phase Ops Role | `playbooks/k3s_platform_migration_ops.yml` | `roles/k3s_platform_migration`<br>(`common.py`, `audit_business_tables.py`, `catchup_sync.py`, `probe_cutover.py`, `isolate_source_cluster.py`) | Reusable via `k3s_platform_migration_phase`:<br>• `audit` (P6/P7: 42-table consistency audit)<br>• `catchup` (P7: WireGuard rapid catch-up)<br>• `probe` (P6 `--resolve` preflight & P7/P8 public probes)<br>• `isolate_source` (P8: suspend Flux on source and scale to 0) | Passed all 6 unit tests and read-only acceptance checks per phase; all parameters read dynamically from GitOps manifests and Vault KV |

---

## 3. Standardized Step-by-Step SOP Runbook

Any engineer following the 8 phases below can reproduce the migration process idempotently.

### Phase 1: Target Node Base Initialization and GitOps Deployment (P1 - P4)

1. **Host Prerequisites and OS Identity Initialization (`vhosts/common`, `vhosts/k3s-cluster-server`)**:
   - **OS & Kernel Modules**: Use Debian 12+ on the target node (Debian 12 Bookworm in this round; on RHEL-family systems ensure `kernel-modules`, `iptables-nft`, `nftables`, and `conntrack-tools` matching the running kernel are installed). Enable `wireguard`, `br_netfilter`, and `overlay` kernel modules (persisted in `/etc/modules-load.d/k3s.conf`).
   - **Network Forwarding Parameters**:
     ```bash
     cat <<'EOF' | tee /etc/sysctl.d/90-k3s.conf
     net.bridge.bridge-nf-call-iptables = 1
     net.bridge.bridge-nf-call-ip6tables = 1
     net.ipv4.ip_forward = 1
     EOF
     sysctl --system
     ```
   - **Base System Packages** (`k3s_platform_bootstrap_packages`): On Debian-family hosts, install `curl`, `git`, `openssh-client`, `ca-certificates`, `python3-pip`, `tar`, and `wireguard-tools` for the cross-cloud tunnel:
     ```bash
     apt-get update && apt-get install -y \
       curl git openssh-client ca-certificates python3-pip tar wireguard-tools
     ```
   - **Pin Hostname and Local Resolution** (`vhosts/common/tasks/node_bootstrap.yml`): Prevent cloud-init from overwriting the node name after reboot (retaining the logical name `prod-k3s-v6`):
     ```bash
     mkdir -p /etc/cloud/cloud.cfg.d
     echo "preserve_hostname: true" > /etc/cloud/cloud.cfg.d/99-k3s-platform-hostname.cfg
     hostnamectl set-hostname prod-k3s-v6
     # 确保 /etc/hosts 包含: 127.0.1.1 prod-k3s-v6
     ```
   - **Three-Role Separation of OS Identities (`vhosts/common/tasks/os_identity.yml`)**: Extract `authorized_keys` from Vault paths `kv/prod/security/{root,operator,auditor}` to provision isolated `root`, `operator`, and `auditor` accounts on the target host.

2. **`ansible-pull` Dependencies and Self-Reconciliation Timer Initialization (`vhosts/ansible_pull_timer`)**:
   - **Prerequisites**: The target host needs `git` and `ansible-core` (providing `ansible-pull`), plus a persistent checkout directory `/var/lib/ansible-pull/playbooks` (`0750`, owned by `root:root`).
   - **Automated Rollout** (runs automatically during `k3s_platform_bootstrap.yml` when `ansible_pull_timer_enabled: true`, or standalone via `ansible-pull-timer.yml`):
     ```bash
     cd /Users/shenlan/workspaces/ai-workspace-infra/playbooks
     ansible-playbook -i inventory/terraform_cmdb.py ansible-pull-timer.yml --limit <target_host>
     ```
   - **Systemd Reconciliation Config**: Creates `/etc/systemd/system/ansible-pull-flux-limits.service` and `.timer` (scheduled `*-*-* 00/6:17:00`, 300s random delay, `Persistent=true`), using `KUBECONFIG=/etc/rancher/k3s/k3s.yaml` to periodically pull `pull_flux_controller_limits.yml` from `https://github.com/ai-workspace-infra/playbooks.git` and converge Flux controller resource limits.
   - **Target Host Check and Manual One-Shot Trigger**:
     ```bash
     command -v git ansible-pull
     systemctl list-timers --all --no-pager ansible-pull-flux-limits.timer
     # 如需立即在本机收敛一次：
     sudo KUBECONFIG=/etc/rancher/k3s/k3s.yaml ansible-pull \
       -U https://github.com/ai-workspace-infra/playbooks.git \
       -d /var/lib/ansible-pull/playbooks -i localhost, \
       pull_flux_controller_limits.yml
     ```
   > **Inspection Note (This Round)**: Checking the new node `152.32.131.48` at 23:02 on 2026-11-16 showed `git`, `wireguard-tools`, `helm`, `flux`, `k3s`, the three-role OS accounts, and the hostname were all ready, while `ansible-core` (`ansible-pull`) and `ansible-pull-flux-limits.timer` had not yet been installed (the source node `172.237.24.232` already had them); run `ansible-pull-timer.yml` once after stabilization to close this gap.

3. **Standard Automated Bootstrap and Single-Node k3s Control Plane Installation**:
   - **Standard CI/Playbook Entrypoint** (recommended): Run `playbooks/scripts/pipeline/bootstrap-k3s.sh`, which verifies the GitOps commit SHA and CMDB SHA-256 before invoking `playbooks/k3s_platform_bootstrap.yml` through `vhosts/common` → `k3s-cluster-server` → `helm_cli` (`v3.22.1`) → `flux_controllers` (`2.9.6`) → `flux_gitops` → `k3s_identity` → `ansible_pull_timer`.
   - **Core Control Plane Flags** (declared in `ai-workspace-infra/gitops` at `resources/svc.plus/prod/ulighthost/prod-k3s-v6-ulhost.yaml`):
     ```bash
     # 注意：使用独立 Pod/Service CIDR（10.54.0.0/16 与 10.55.0.0/16），避免与源端冲突；admin kubeconfig 严格保持 0600
     curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION=v1.37.1+k3s1 sh -s - server \
       --cluster-cidr=10.54.0.0/16 \
       --service-cidr=10.55.0.0/16 \
       --cluster-dns=10.55.0.10 \
       --disable=traefik \
       --write-kubeconfig-mode=0600
     ```

4. **FluxCD Bootstrap and GitOps Auto-Reconciliation**:
   Onboard the target host to the official GitOps repository **`ai-workspace-infra/gitops`** (`https://github.com/ai-workspace-infra/gitops.git`). During transition, use the dedicated cluster root path `./environments/clusters/prod-k3s-v6-ulhost` (declared in `resources/svc.plus/prod/ulighthost/prod-k3s-v6-ulhost.yaml`, physically isolated from the source path `./environments/clusters/prod-k3s-v6`). Flux automatically deploys:
   - `ingress-prod` (Traefik v3)
   - `external-secrets` (ESO 2.14.0)
   - `vault-prod` (Vault 1.21.4)
   - `postgresql-prod` (PostgreSQL 17.6)
   - `web-saas-prod` (Accounts, Billing, Console, Content, Flagger)
   - `observability-prod` (Observability Agent & Datakit)

---

### Phase 2: Cross-Cloud Private Tunnel Setup (P5 - Submariner/WireGuard)

To avoid exposing database ports on the public internet, establish a point-to-point WireGuard overlay:
1. **Source (`172.237.24.232`)**:
   - Listens on UDP port `4500`, private IP `10.254.253.1/30`.
2. **Target (`152.32.131.48`)**:
   - Connects to source, private IP `10.254.253.2/30`.
3. **Connectivity Check**:
   ```bash
   # 在目标端执行
   ping -c 3 10.254.253.1
   # 预期：RTT ~49ms，0% packet loss
   ```

---

### Phase 3: Vault State and Credential Migration (P6.1)

Vault handles dynamic credentials, database passwords, and PKI certificate issuance. Never copy the physical data directory even on matching versions—always use a Raft snapshot.

1. **Export Raft Snapshot on Source**:
   ```bash
   export VAULT_ADDR=https://127.0.0.1:8200
   export VAULT_TOKEN="<OPERATOR_TOKEN>"
   vault operator raft snapshot save /tmp/vault_prod_source.snap
   sha256sum /tmp/vault_prod_source.snap
   ```
2. **Transfer Over the Tunnel into the Target Container**:
   ```bash
   scp /tmp/vault_prod_source.snap root@10.254.253.2:/tmp/
   # 在目标机拷贝进 Pod
   kubectl cp /tmp/vault_prod_source.snap vault-prod/vault-0:/vault/data/vault.snap
   ```
3. **Force-Restore Snapshot and Unseal**:
   ```bash
   kubectl exec -n vault-prod vault-0 -- vault operator raft snapshot restore -force /vault/data/vault.snap
   # 输入源集群原始 Shamir Key 解密
   kubectl exec -n vault-prod vault-0 -- vault operator unseal <SHAMIR_UNSEAL_SHARE>
   ```
4. **Update Kubernetes Auth on Target Cluster and Reconcile ESO**:
   ```bash
   # 更新 auth/kubernetes 配置指向目标本地 K3s API
   kubectl exec -n vault-prod vault-0 -- vault write auth/kubernetes/config \
       kubernetes_host="https://kubernetes.default.svc:443"
   
   # 校验 17 个 ExternalSecret 全部同步
   kubectl get externalsecrets -A
   # 预期：所有项均为 SecretSynced: True
   ```

---

### Phase 4: PostgreSQL Full Logical Baseline Migration (P6.2)

1. **Export Global Roles and Business Database**:
   ```bash
   # 源端执行
   k3s kubectl --kubeconfig=/etc/rancher/k3s/k3s.yaml exec -n postgresql-prod postgresql-postgresql-0 -- \
       sh -c 'PGPASSWORD=$POSTGRES_PASSWORD pg_dumpall -g' > /tmp/pg_globals.sql
   k3s kubectl --kubeconfig=/etc/rancher/k3s/k3s.yaml exec -n postgresql-prod postgresql-postgresql-0 -- \
       sh -c 'PGPASSWORD=$POSTGRES_PASSWORD pg_dump -Fc -Z 6 -d account' > /tmp/account.dump
   
   scp /tmp/pg_globals.sql /tmp/account.dump root@10.254.253.2:/tmp/
   ```
2. **Import Global Roles and Schema on Target**:
   ```bash
   # 目标端执行
   kubectl exec -i -n postgresql-prod postgresql-postgresql-0 -- \
       sh -c 'PGPASSWORD=$POSTGRES_PASSWORD psql -U postgres' < /tmp/pg_globals.sql
   
   kubectl exec -i -n postgresql-prod postgresql-postgresql-0 -- \
       sh -c 'PGPASSWORD=$POSTGRES_PASSWORD pg_restore --clean --if-exists --no-owner -d account' < /tmp/account.dump
   ```
3. **Verify Baseline 73-Table Schema and Row Counts**:
   ```bash
   kubectl exec -n postgresql-prod postgresql-postgresql-0 -- \
       env PGPASSWORD=$POSTGRES_PASSWORD psql -U postgres -d account -t -A -c \
       "SELECT count(*) FROM information_schema.tables WHERE table_schema='public';"
   # 预期返回：73
   ```

---

### Phase 5: Independent Target Ingress and HTTPS Preflight (P6.3)

Before switching public DNS, probe the target node IP directly using `--resolve` to confirm end-to-end readiness:

```bash
TARGET_IP="152.32.131.48"

# 1. 控制台
curl -s -k -o /dev/null -w "%{http_code}" --resolve console.svc.plus:443:$TARGET_IP https://console.svc.plus/
# 2. 账号健康探测
curl -s -k -o /dev/null -w "%{http_code}" --resolve accounts.svc.plus:443:$TARGET_IP https://accounts.svc.plus/readyz
# 3. 计费中心探测
curl -s -k -o /dev/null -w "%{http_code}" --resolve billing.svc.plus:443:$TARGET_IP https://billing.svc.plus/readyz
# 4. Vault 状态探测
curl -s -k -o /dev/null -w "%{http_code}" --resolve vault.svc.plus:443:$TARGET_IP https://vault.svc.plus/v1/sys/health
# 5. 官网探测
curl -s -k -o /dev/null -w "%{http_code}" --resolve xworktech.com:443:$TARGET_IP https://xworktech.com/
```
> **Go/No-Go Criterion**: Every probe must strictly return **HTTP 200**.

---

### Phase 6: Sub-Minute Incremental Catch-Up During Cutover Window (P7.1)

Execute the final incremental sync inside the 1-minute cutover window:

```bash
# 1. 源端导出最新快照并推送至目标端
ssh root@172.237.24.232 "k3s kubectl --kubeconfig=/etc/rancher/k3s/k3s.yaml exec -n postgresql-prod postgresql-postgresql-0 -- sh -c 'PGPASSWORD=\$POSTGRES_PASSWORD pg_dump -Fc -Z 4 -d account' > /tmp/account_cutover.dump && scp -o StrictHostKeyChecking=no /tmp/account_cutover.dump root@10.254.253.2:/tmp/"

# 2. 目标端原子清理旧模式并极速恢复
ssh root@152.32.131.48 "
kubectl exec -n postgresql-prod postgresql-postgresql-0 -- sh -c '
PGPASSWORD=\$POSTGRES_PASSWORD psql -U postgres -d account -c \"
DROP SCHEMA public CASCADE;
CREATE SCHEMA public;
GRANT ALL ON SCHEMA public TO postgres;
GRANT ALL ON SCHEMA public TO public;
DROP SCHEMA IF EXISTS accounts_migration_api CASCADE;
DROP SCHEMA IF EXISTS pgmq CASCADE;
DROP SCHEMA IF EXISTS auth CASCADE;
\"
' && \
kubectl exec -i -n postgresql-prod postgresql-postgresql-0 -- sh -c 'PGPASSWORD=\$POSTGRES_PASSWORD pg_restore --no-owner -d account' < /tmp/account_cutover.dump
"

# 3. 42 张核心业务表一致性比对（通过 GitOps + Vault KV 动态执行，零硬编码）
python3 playbooks/roles/k3s_platform_migration/files/audit_business_tables.py
# 或通过 Ansible Role 编排（含增量追平 + 42 表核验）一键执行：
# ansible-playbook -i localhost, playbooks/k3s_platform_migration_ops.yml -e k3s_platform_migration_phase=catchup
# 确认 users, subscriptions, billing_plans, finance_* 100% 吻合！
```

---

### Phase 7: Public DNS A-Record Cutover (P7.2)

In the Cloudflare Console (or via API), update the following A records to the new node IP:

| Record Name | Type | Value (IPv4) | Proxy Status | Corresponding Production Alias |
| :--- | :---: | :---: | :---: | :--- |
| `console-selfhost-prod-v6` | A | `152.32.131.48` | DNS Only (gray) | `console.svc.plus` |
| `accounts-selfhost-prod-v6` | A | `152.32.131.48` | DNS Only (gray) | `accounts.svc.plus` |
| `billing-selfhost-prod-v6` | A | `152.32.131.48` | DNS Only (gray) | `billing.svc.plus` |
| `vault-selfhost-prod-v6` | A | `152.32.131.48` | DNS Only (gray) | `vault.svc.plus` |
| `postgresql-selfhost-prod-v6` | A | `152.32.131.48` | DNS Only (gray) | `postgresql.svc.plus` |
| `@` (xworktech.com) | A | `152.32.131.48` | DNS Only (gray) | `xworktech.com` |

---

### Phase 8: Old Node Isolation and Final Acceptance (P8)

To verify conclusively that all traffic is served by the new node and the old node carries zero load, perform an active cutoff test (using the packaged reusable role is recommended; equivalent manual commands follow below):

```bash
# 方式 A：通过 Ansible Role 编排执行（默认不带 confirm 为只读 dry-run 巡检）
cd /Users/shenlan/workspaces/ai-workspace-infra/playbooks
ansible-playbook -i localhost, k3s_platform_migration_ops.yml \
  -e k3s_platform_migration_phase=isolate_source \
  -e k3s_platform_migration_confirm_source_scale_down=true
```

1. **Suspend Flux and Scale All Pods to 0 on the Old Node (equivalent manual commands)**:
   ```bash
   ssh root@172.237.24.232 "
   export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
   # 挂起 Flux
   k3s kubectl get kustomization -A -o custom-columns=NS:.metadata.namespace,NAME:.metadata.name --no-headers | while read ns name; do
       k3s kubectl patch kustomization \$name -n \$ns --type=merge -p '{\"spec\":{\"suspend\":true}}' || true
   done
   k3s kubectl get helmrelease -A -o custom-columns=NS:.metadata.namespace,NAME:.metadata.name --no-headers | while read ns name; do
       k3s kubectl patch helmrelease \$name -n \$ns --type=merge -p '{\"spec\":{\"suspend\":true}}' || true
   done

   # 业务与核心服务全部缩容至 0 副本
   k3s kubectl scale deployment --all -n web-saas-prod --replicas=0
   k3s kubectl scale statefulset --all -n vault-prod --replicas=0
   k3s kubectl scale statefulset --all -n postgresql-prod --replicas=0
   k3s kubectl scale deployment --all -n ingress-prod --replicas=0
   k3s kubectl scale deployment --all -n external-secrets --replicas=0
   "
   ```
2. **Live Public Probes (without `--resolve`)**:
   ```bash
   curl -I https://console.svc.plus/
   curl -I https://accounts.svc.plus/healthz
   curl -I https://billing.svc.plus/healthz
   curl -s https://vault.svc.plus/v1/sys/health
   curl -I https://xworktech.com/
   ```
   - All endpoints return **HTTP 200**.
   - Vault reports `cluster_id: 986a31dc-2ab8-42a0-de21-a7690ffcda3b`, `leader_address: https://10.54.0.31:8200` (the new cluster's private IP).
   - PostgreSQL reports `total_active_connections = 6`.
3. **Commit Final State to GitOps**:
   Set `public_dns_cutover: true` in `resources/svc.plus/prod/ulighthost/prod-k3s-v6-ulhost.yaml` and merge to the main branch.

---

## 4. Lessons Learned and Pitfall Guide

1. **PostgreSQL Logical Restore Unique-Index Conflicts**:
   - *Issue*: Running `pg_restore` directly can hit conflicts against existing temp tables or sequences (e.g., `idx_email_deliveries_dedupe_key` errors).
   - *Fix*: Before the final incremental restore, run `DROP SCHEMA public CASCADE; CREATE SCHEMA public;` inside a transaction to ensure a clean, 100% idempotent restore.
2. **Missing Traefik `ServersTransport`**:
   - *Issue*: After deploying Traefik on the new node, requests to `vault.svc.plus` returned HTTP 404 because the IngressRoute referenced `serversTransport: vault-transport` without declaring that CRD instance in the target namespace.
   - *Fix*: Explicitly define the `ServersTransport` resource in namespace `vault-prod` and commit it to GitOps.
3. **Cloudflare Credential Scope Isolation**:
   - *Issue*: Tokens prefixed with `cfat_` are Zero Trust Access credentials and fail with HTTP 403 / 401 when calling the zone Client API.
   - *Fix*: Keep Zero Trust Service Tokens separate from Zone DNS API Tokens (which require `Zone:DNS:Edit`).
4. **WireGuard / Private Tunnel MTU**:
   - Setting the cross-cloud tunnel MTU to `1420` is recommended to keep large block transfers stable without packet drops or fragmentation stalls.

---
**Sign-off**: Cutover succeeded, the old node has been safely taken offline, and production traffic runs entirely on the new node.
