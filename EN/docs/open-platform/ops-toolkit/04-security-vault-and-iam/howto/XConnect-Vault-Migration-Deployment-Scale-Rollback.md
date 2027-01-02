---
title: "XConnect + Vault Migration, Deployment, Scaling, and Rollback Runbook"
description: "This runbook turns migrating vault.svc.plus from the legacy node to GCP, establishing the XConnect data plane, deploying Vault Raft, scaling between one and three nodes, switching DNS, and rolling back into a repeatable procedure."
entity: xconnect
doc_type: runbook
lang: en
status: published
slug: ops-toolkit/04-security-vault-and-iam/howto/XConnect-Vault-Migration-Deployment-Scale-Rollback.zh-CN
tags:
  - xconnect
  - vault
  - security
  - runbook
---
# XConnect + Vault Migration, Deployment, Scaling, and Rollback Runbook

## 1. Document Purpose

This runbook turns migrating `vault.svc.plus` from the legacy node to GCP, establishing the XConnect data plane, deploying Vault Raft, scaling between one and three nodes, switching DNS, and rolling back into a repeatable procedure.

This runbook applies when:

- The legacy Vault remains a standalone server and the GCP Vault becomes the new service entry point;
- XConnect Gateway/One provides the Raft and operations data plane via WireGuard over VLESS;
- Vault uses local Integrated Storage (Raft) with a target size of 1 or 3 nodes;
- GitHub Actions handles declaration parsing, IaC, Playbook orchestration, and read-only verification, while initialization, unseal, and final traffic decisions are performed in a controlled operator session.

This runbook never writes tokens, unseal shares, private keys, invite URIs, or age private keys into Git, Actions logs, inventories, or documentation.

## 2. Final State of the Current Instance

The steady state after this migration is as follows:

| Item | Current Value |
| --- | --- |
| Service domain | `vault.svc.plus` |
| GCP project | `open-platform-prod` |
| GCP network | `vault-shared` |
| Current GCP node | `vault-prod-0`, `RUNNING` |
| GCP addresses | Private `10.81.0.4`, Public `35.221.167.104` |
| Vault | 1.21.4, Raft, initialized, unsealed, active leader |
| Current Raft size | 1 voter/leader |
| Legacy node | `46.250.251.132`, `vault-2`, standalone Vault server, container paused for observation |
| DNS | `vault.svc.plus` returns only `35.221.167.104` |
| XConnect Gateway | `10.79.0.1` |

The legacy node and the GCP node share the same `cluster_id` derived from the same Raft snapshot. Therefore the two servers must never accept write traffic simultaneously; any rollback must first point DNS back to a single entry point and stop the other write entry point.

## 3. Architecture and Boundaries

```text
                         控制面
                 Accounts API / XConnect Zero
                      策略、设备、配置分发
                              |
                              v
      旧节点 46.250.251.132          GCP vault-prod-0
              |                         |
              | WireGuard over VLESS    | Gateway
              +-------- XConnect -------+ 10.79.0.1
                         数据面
                              |
                   Vault Raft TCP 8200/8201
                              |
                    vault.svc.plus / Caddy TLS
```

### 3.1 XConnect Control Plane and Data Plane

- The control plane creates networks, issues one-time invites, distributes signed configs, syncs peers, and revokes devices.
- The data plane consists of WireGuard peers on Gateway/One and the local Xray/Caddy transport links; if the control plane becomes briefly unavailable, established data-plane links continue forwarding.
- The public internet carries only protected VLESS/TLS over TCP 443; WireGuard UDP 51820 is not exposed publicly.
- The Gateway's Caddy TLS entry point forwards `/xconnect` to the local Xray socket, and Xray forwards it to the Gateway's WireGuard data plane.
- Vault Raft ports 8200/8201 must only be reachable via the private network or XConnect overlay, never exposed to the public internet.

### 3.2 Vault Control Boundaries

- Playbooks only install and configure Vault; they never execute `vault operator init` or `vault operator unseal`, and never read or write root tokens or unseal shares.
- GitHub Actions does not hold root tokens, unseal shares, operator tokens, or age private keys.
- DNS cutovers, Raft leader transfers, legacy peer removal, and rollbacks must use explicit confirmation phrases and are protected by `prod` Environment approval.

## 4. Pre-Change Preparation

### 4.1 Required Declarations

Prepare the following declarations in GitOps and record the full commit SHA used:

1. Provider-neutral Vault service declaration:
   - `storage.backend: raft`
   - `storage.members: 1` or `3`
   - `storage.leader` and `storage.peers` matching the node list
   - `storage.address_scope: private`
   - `migration.raft_network: private` or `overlay`
   - Fixed ID, SSH host key, and overlay address of the legacy node
2. GCP shared resource declaration:
   - Project `open-platform-prod`
   - Network `vault-shared`
   - Subnet `10.81.0.0/20`
   - Single node `vault-prod-0`, or three nodes `vault-prod-0/1/2`
   - OS Login, SSH `/32` allowlist, and private Raft firewall rules
3. XConnect topology:
   - Gateway ID, WireGuard public key, overlay IP, and endpoint
   - `fixed_nodes` in the three-node scale-out template
   - Device ID and overlay IP of the operator Mac

The three-node list retained in the production provider file may serve as a scale-out template, but cannot substitute for the live shared resource declaration. Before scaling, explicitly verify the network, subnet, machine type, and zone to avoid accidentally using provider defaults.

### 4.2 Credentials and Backups

- Use a short-lived SSH CA user (e.g., `vault-migrate`) for the legacy node instead of a long-lived root key in the pipeline.
- Read XConnect network secrets, JWT roles, and invite URIs only from controlled Vault paths; invites must be one-time use with short TTL.
- Before migration, take a Vault Raft snapshot and complete checksum verification, a temporary Vault restore drill, age encryption, object-storage upload, and read-back verification.
- Keep unseal keys, operator tokens, and age private keys in operator-controlled locations, for example:
  - `/root/vault-migration/operator-token`
  - `/root/vault-migration/unseal-keys.json`

These files are never uploaded to GitHub, placed in Actions artifacts, or echoed on the command line.

### 4.3 Change Window and Stop Conditions

Confirm before the change:

- KV path counts and path sets have been reconciled read-only on both the legacy and new entry points;
- DNS currently resolves to a known entry point;
- The legacy node snapshot is readable and has passed a restore drill;
- The new node's SSH host key matches the declared pin;
- TCP 8200/8201 are bidirectionally reachable on the target data plane;
- An explicit DNS rollback entry point and observation window are defined;
- Stop if any gate fails — do not bypass `stage_plan.py` or live-state checks.

## 5. Unified Pipeline Entry Point

All stages use `platform-ops-toolkit/.github/workflows/vault-server.yml`. Each dispatch executes exactly one class of action:

| Input | Purpose |
| --- | --- |
| `deploy_action=plan` | Run GCP IaC plan only; do not execute node stages |
| `deploy_action=apply` | Apply GCP resource declarations; requires `main` and `prod` approval |
| `deploy_action=none` | Run only a single node stage or DNS verification precondition |
| `service_stage=<stage>` | Select a single `node-*`, `fresh-*`, or `migrate-*` stage |
| `dns_action=verify` | Read-only check of DNS and HTTPS endpoint |
| `dns_action=switch` | Cut over to the declared new entry point; requires `confirm=SWITCH-VAULT-DNS` |
| `dns_action=rollback` | Cut back to the legacy entry point; requires `confirm=ROLLBACK-VAULT-DNS` |

`dns_action` must be dispatched separately and cannot be mixed with node stages or IaC apply. Live Vault stages must run from the workflow on `main` and a reviewed GitOps ref.

## 6. Stage A: Deploy GCP Nodes

### A1. Read-Only Plan

Inspect the declaration and resource diff first:

```bash
gh workflow run vault-server.yml \
  --repo ai-workspace-infra/platform-ops-toolkit \
  -f cloud_provider=gcp-cloud \
  -f deploy_action=plan \
  -f service_stage=none \
  -f dns_action=none \
  -f gitops_repo_ref=main \
  -f provider_manifest=resources/xworktech.com/shared/gcp/vault-shared.yaml
```

Verify that the plan creates or deletes only the expected `vault-prod-*` resources. When scaling down to one node, you should see only `vault-prod-1/2` and their addresses, disks, and associated resources marked for deletion.

### A2. Apply Resources

```bash
gh workflow run vault-server.yml \
  --repo ai-workspace-infra/platform-ops-toolkit \
  -f cloud_provider=gcp-cloud \
  -f deploy_action=apply \
  -f service_stage=none \
  -f dns_action=none \
  -f gitops_repo_ref=main
```

After apply completes, do not switch DNS yet. Run `node-preflight` and `node-process-metrics` to verify OS Login, temporary SSH, swap disabled, sudo, disk, kernel forwarding, and monitoring are all healthy.

## 7. Stage B: Establish the XConnect Data Plane

### B1. Create or Rebuild the Network

After declaring the network, run XConnect Zero Cloud and Network Bootstrap:

1. `deployment_profile=declared-network`
2. `network_environment=prod` or a reviewed custom scope
3. Specify the GitOps manifest and immutable commit SHA
4. Run `mode=dry-run` first to verify network ID, CIDR, Gateway ID, transport SNI/path, and TTL
5. Run `mode=apply`, approved by the `prod` Environment

The control plane writes only short-lived, one-time invite URIs to Vault paths; CI never reads invite contents.

### B2. Gateway Frontend and Gateway Enrollment

Run the Vault workflow stages in the following order:

```text
vault-gateway-frontend
  -> xconnect-gateway
  -> xconnect-one
  -> xconnect-operator-invite（可选）
```

`vault-gateway-frontend` configures Caddy TLS 443 and `/xconnect` on the Gateway node without directly opening WireGuard UDP.

`xconnect-gateway`:

- Generates the Gateway device identity and WireGuard key;
- Enrolls via a one-time invite;
- Confirms Gateway runtime, Xray, WireGuard, and Caddy are all running.

`xconnect-one`:

- One enrollment per node;
- Both new and legacy nodes use distinct device identities;
- Records overlay IPs in the GitOps topology and migration source;
- Never reuses device keys and never writes join URIs into shell history.

### B3. Data Plane Verification

Before joining Vault Raft, confirm the following:

```bash
# 每个节点本地检查
systemctl is-active xconnect-gateway 2>/dev/null || systemctl is-active xconnect-one
ip addr show xconzero0 2>/dev/null || ip addr show xconone0

# overlay 连通性
ping -c 3 10.79.0.1

# Vault API 和 Raft 端口，只从允许的数据面执行
curl -fsS http://<overlay-or-private-address>:8200/v1/sys/health
nc -vz <peer-overlay-or-private-address> 8200
nc -vz <peer-overlay-or-private-address> 8201
```

Acceptance criteria: all expected peers show a recent WireGuard handshake; overlay ping succeeds; 8200/8201 are bidirectionally reachable; public scans cannot see 8200/8201 or UDP 51820.

## 8. Stage C: Fresh Cluster Deployment Path

The fresh path is only for blank new clusters and must not be used for migration targets that already contain historical data.

### C1. Install the Leader

```text
service_stage=fresh-leader
deploy_action=none
```

Playbook `vault-shared-leader` only installs and configures `vault-prod-0`. Run manually in a controlled operator terminal:

```bash
export VAULT_ADDR=https://<leader-entrypoint>
vault operator init
vault operator unseal <one-share>
```

Place the remaining shares and root token into controlled storage immediately; never paste them into Actions logs.

### C2. Join Nodes One at a Time

Dispatch `fresh-peers` once per node:

1. The playbook installs one peer that has not yet joined;
2. The operator unseals that node with the approved unseal material;
3. Run `vault operator raft list-peers` and confirm the node is a voter;
4. Only then dispatch the next `fresh-peers`.

After all three nodes are complete, run:

```text
service_stage=vault-raft-verify
deploy_action=none
```

Acceptance criteria: all nodes are unsealed, Raft quorum is healthy, leader/standby roles are correct, and Raft addresses use private or overlay addresses.

## 9. Stage D: Legacy Vault Migration Path

The migration path preserves legacy node data; never run `fresh-leader` or `vault operator init`.

### D1. Pre-Migration Checks

```text
service_stage=node-preflight
service_stage=node-process-metrics
service_stage=migrate-preflight
```

`migrate-preflight` is a read-only report verifying legacy node reachability, Vault unsealed state, storage backend type, version, disk backup directory, and overlay address.

### D2. Convert the Legacy Node to Single-Node Raft

After confirming the legacy node is enrolled and the `legacy-overlay` check passes:

```text
service_stage=migrate-convert
confirm=CONVERT-VAULT-TO-RAFT
deploy_action=none
```

The `vault-legacy-convert` and `vault-single-raft` tags in playbook `deploy_vault_legacy_migration.yml` perform:

1. Back up the old `vault_storage` and compute sha256;
2. Stop Vault;
3. Migrate the legacy PostgreSQL backend data into the local Raft data directory;
4. Write the single-node Raft configuration;
5. Enable the host port guard so only loopback/overlay can reach 8200/8201;
6. Start Vault.

After conversion, the operator unseals with the existing keys and verifies `vault.svc.plus` remains readable.

If conversion fails, and after confirming no Raft writes need to be preserved, run:

```text
service_stage=migrate-rollback
confirm=ROLLBACK-VAULT-TO-POSTGRESQL
```

This rollback only restores the PostgreSQL-backed Vault; any new data written to Raft after conversion is not written back to PostgreSQL.

### D3. Backup and Restore Drill

```text
service_stage=vault-snapshot
deploy_action=none
```

This stage retrieves a Raft snapshot from the Vault API, checks `meta.json`, `state.bin`, and `SHA256SUMS`, runs a force-restore drill in a disposable Vault instance on the runner, encrypts the snapshot with age, uploads it to object storage, and performs read-back verification.

New nodes may join only after snapshot, restore drill, encrypted upload, and read-back verification all succeed.

### D4. Join New Nodes One at a Time

One dispatch per peer:

```text
service_stage=migrate-join
deploy_action=none
```

Stage gates must all pass simultaneously:

- The legacy node is the active Raft leader;
- The new node does not belong to a foreign cluster;
- `raft-overlay` and `overlay-raft-path` succeed;
- The new node is the next declared peer not yet joined;
- The snapshot-first guard gate passes.

The playbook only configures the join and does not initialize a new cluster. After each peer joins:

1. The operator unseals it using the existing unseal material;
2. `vault operator raft list-peers` confirms voter status;
3. Check replication status and leader address;
4. Only then dispatch the next `migrate-join`.

### D5. Leader Cutover

Once all new nodes are unsealed voters:

```text
service_stage=migrate-cutover
confirm=MOVE-VAULT-LEADER
deploy_action=none
```

The runner uses the restricted `raft-operator` token to request the legacy node to step down and retries until a new node becomes leader. At this point the legacy node may still forward requests as standby, so DNS has not yet been switched.

### D6. DNS Cutover and Observation Window

Run read-only verification first:

```text
deploy_action=apply
service_stage=none
dns_action=verify
```

Check HTTPS, Vault health, cluster ID, version, and leader/standby state on every target node. Once the matrix passes completely, cut over:

```text
deploy_action=apply
service_stage=none
dns_action=switch
confirm=SWITCH-VAULT-DNS
```

After cutover, record `spec.migration.observation.dns_switched_at` and continuously monitor during the observation window:

- DNS resolver results;
- `sys/health` and client reads/writes;
- Raft peers/leader;
- XConnect handshakes and 8200/8201;
- Monitoring, audit logs, and error rates.

### D7. Remove the Legacy Peer After Observation

Once the observation window passes:

```text
service_stage=migrate-remove
confirm=REMOVE-LEGACY-VAULT-PEER
deploy_action=none
```

Only when DNS has switched, the legacy node is standby, all new nodes are voters, and the observation window is satisfied does this stage:

1. Remove the legacy peer via the Vault API;
2. Stop and disable Vault on the legacy node;
3. Retain old data for the audit window rather than deleting immediately;
4. Manually perform rekeying, legacy root token rotation/revocation, and `vault_init.json` cleanup.

## 10. Scaling Between One and Three Nodes

### 10.1 Scale Out from One Node to Three Nodes

The scale-out order must be "declare first, provision resources second, join Raft third":

1. Update the GitOps service declaration to `members: 3` and add `peers: [vault-prod-1, vault-prod-2]`;
2. Add the two nodes, zones, host keys, machine types, and public bootstrap addresses to the shared GCP resource declaration;
3. Add two One nodes to the XConnect topology and verify there are no overlay IP conflicts;
4. Run `deploy_action=plan` and confirm only the expected instances, disks, IPs, and firewall dependencies are added;
5. Run `deploy_action=apply`;
6. Run `node-preflight` and `node-process-metrics`;
7. Enroll each node via `xconnect-one` one at a time;
8. Join each node one at a time via `migrate-join` (existing-data cluster) or `fresh-peers` (blank cluster);
9. Unseal each node and confirm voter status;
10. Run `vault-raft-verify` and `vault-service-verify`.

Never create VMs first and patch Raft addresses ad hoc; Raft `cluster_addr` and listeners must be generated from the private/overlay declarations.

### 10.2 Scale In from Three Nodes to One Node

Confirm you intentionally accept losing HA before scaling in. Recommended order:

1. Confirm the target leader is `vault-prod-0`;
2. Perform a controlled `remove-peer` on `vault-prod-1/2` and confirm they are no longer voters;
3. Confirm single-node `vault-prod-0` remains initialized, unsealed, and active;
4. Update GitOps to `members: 1`, `peers: []`, retaining only `vault-prod-0`;
5. Run `deploy_action=plan` and confirm only the instances, addresses, disks, and associated resources for `prod-1/2` are destroyed;
6. Run `deploy_action=apply`;
7. Run the CMDB resolver and confirm only a single node contract is generated;
8. Run `dns_action=verify` and `vault-service-verify`.

Scaling in must not delete the legacy node's standalone Vault. Stopping the legacy node for observation is a separate operational action and is not deleted by GCP IaC.

## 11. Rollback Strategy

Choose rollback actions based on the failure stage; never conflate DNS rollback, Raft rollback, and PostgreSQL rollback into a single action.

| Failure Point | Rollback Action | Key Constraint |
| --- | --- | --- |
| XConnect not established | Stop subsequent stages; fix Gateway/One, handshake, and 8200/8201 | Do not allow nodes to join Raft |
| `fresh-leader` initialization fails | Keep the blank node; fix Playbook/declaration and rerun | Do not reuse a legacy snapshot |
| Legacy node conversion fails | `migrate-rollback` | New writes after Raft conversion do not return to PostgreSQL |
| Snapshot/restore drill fails | Stop migration; fix the backup pipeline | Do not run `migrate-join` |
| Unseal/replication fails after peer join | Keep the legacy leader; remove the problematic peer or repair the node | Do not execute cutover |
| DNS not switched after cutover | Legacy node remains standby/forwarding; repair the new leader first | Do not remove the legacy peer |
| Observation issue after DNS switch | `dns_action=rollback` + `ROLLBACK-VAULT-DNS` | Confirm the legacy node can still serve safely first |
| Issue after observation window closes | No automatic rollback; enter manual DR assessment | The legacy peer may already be removed |
| After legacy peer is removed | Restore using the latest snapshot/DR procedure | Cannot rely on the legacy node automatically rejoining |

DNS rollback example:

```text
deploy_action=apply
service_stage=none
dns_action=rollback
confirm=ROLLBACK-VAULT-DNS
```

After rollback completes, re-run DNS resolver checks, HTTPS health, Raft status, and read-only KV reconciliation. Never let both the legacy node and the new node serve write traffic simultaneously.

## 12. Verification Checklist

### 12.1 CMDB/GCP

```bash
gcloud compute instances list \
  --project=open-platform-prod \
  --filter='name~^vault-prod-' \
  --format='table(name,zone,status,machineType,networkInterfaces[0].networkIP,networkInterfaces[0].accessConfigs[0].natIP)'

gcloud compute addresses list \
  --project=open-platform-prod \
  --filter='name~^vault-prod-' \
  --format='table(name,address,status,region)'
```

The output must exactly match the 1 or 3 nodes declared in the live shared GitOps declaration. The `NodeDeployment` generated by the CMDB resolver must contain the correct provider, public/private addresses, host key, auth adapter, and group.

### 12.2 Vault/Raft

```bash
export VAULT_ADDR=https://vault.svc.plus
vault status
vault operator raft list-peers
curl -fsS "$VAULT_ADDR/v1/sys/health"
```

Verify:

- initialized/unsealed;
- In single-node mode, only the target leader is present; in three-node mode, one leader and two voters/standbys are present;
- Cluster address does not use a public IP;
- Version, cluster ID, audit configuration, and KV mounts match pre-migration records.

### 12.3 DNS / Entry Point

```bash
for resolver in 1.1.1.1 8.8.8.8 9.9.9.9; do
  dig +short vault.svc.plus A @"$resolver"
done

curl -fsS https://vault.svc.plus/v1/sys/health
```

### 12.4 KV Reconciliation

Perform a read-only recursive listing of KV v2 metadata paths and compare between the legacy and new entry points:

- Set of mounts;
- Version of each mount;
- Total secret path count;
- Digest of the sorted path list.

Never read or print secret values. Matching paths do not verify business semantics for every value; have business owners run controlled canary reads where needed.

## 13. Evidence Index for the Completed Instance

Key pipeline runs used in this migration:

| Operation | Run ID |
| --- | ---: |
| Three-node scale-out apply | `36281561086` |
| Single-node plan | `36287710987` |
| Single-node apply | `36287784202` |
| Node read-only preflight | `36288700637` |
| DNS verify | `36288820528` |
| DNS switch | `36288982485`, `36289337733` |
| DNS rollback | `36289258912` |

Implementation records for this final state:

- [`2026-09-27-gcp-vault-migration-implementation-record-zh.md`](../vault/2026-09-27-gcp-vault-migration-implementation-record-zh.md)
- [`Vault-Server-Migration.md`](../../../../../../EN/docs/open-platform/ops-toolkit/04-security-vault-and-iam/howto/Vault-Server-Migration.md)
- [`XConnect-Zero-Network-Bootstrap.md`](XConnect-Zero-Network-Bootstrap.md)

## 14. Incident Handling Principles

1. Stop the next stage first; never use force flags to bypass gates.
2. Inspect live state first: Vault health, Raft peers, WireGuard handshakes, Caddy/Xray logs, and DNS.
3. Confirm the single current active write entry point before repairing or rolling back.
4. Execute any action requiring root tokens, unseal shares, or operator tokens in a controlled terminal — never output them via GitHub Actions.
5. After fixing declarations, re-run `plan` to confirm the diff contains only expected resources before running `apply`.
6. Record the Git commit, Actions run ID, DNS result, and Vault/Raft state for every change.
