---
title: GCP Vault Migration and Resource Reconciliation Implementation Record
description: "Date: 2026-09-27 Environment: shared / GCP open-platform-prod / asia-east1 Service: vault.svc.plus"
entity: open-platform
doc_type: runbook
lang: en
status: published
slug: ops-toolkit/04-security-vault-and-iam/2026-09-27-gcp-vault-migration-implementation-record-zh
tags:
  - open-platform
  - vault
  - security
  - runbook
---
# GCP Vault Migration and Resource Reconciliation Implementation Record

Date: 2026-09-27
Environment: `shared` / GCP `open-platform-prod` / `asia-east1`
Service: `vault.svc.plus`

## 1. Final State

| Item | Result |
| --- | --- |
| GCP Vault nodes | Only `vault-prod-0`, `RUNNING` |
| GCP private IP | `10.81.0.4` |
| GCP public IP | `35.221.167.104` |
| Vault status | initialized, unsealed, active leader |
| Raft | Single node, `vault-prod-0` as voter/leader |
| Vault version | 1.21.4 |
| DNS | `vault.svc.plus` returns only `35.221.167.104` |
| Legacy node | `vault-2` kept as standalone Vault server, not joined to GCP Raft |

The legacy node is currently Vault 1.21.3, running as an independent single-node Raft leader. It was neither deleted nor had its business data modified.

## 2. Declaration and CMDB Reconciliation

GitOps `main` currently declares:

- `spec.storage.members: 1`
- `spec.storage.leader: vault-prod-0`
- `spec.storage.peers: []`
- `spec.migration.raft_network: private`
- The live shared declaration in `resources/xworktech.com/shared/gcp/vault-shared.yaml` contains only `vault-prod-0`
- `resources/xworktech.com/prod/gcp/open-platform-prod.yaml` still retains the `vault-prod-0/1/2` three-node scale-out template; it is not the active resource manifest for this `shared` workspace
- That prod provider file defaults globally to network `open-platform-prod` and machine type `e2-standard-2`; this `shared` resource declaration explicitly overrides them to `vault-shared` and `e2-highcpu-2`, matching the live GCP resources.
- GCP VPC `vault-shared`, subnet `10.81.0.0/20`
- Machine type `e2-highcpu-2`, Debian 12, 50 GB `pd-balanced`

Regenerating the NodeDeployment CMDB contract from the main declarations and live GCP instance/firewall output produces 1 node:

```text
vault-prod-0
provider: gcp
public: 35.221.167.104
private: 10.81.0.4
ssh adapter: gcp-oslogin-ephemeral
groups: vault_shared_nodes, xconnect_gateway, vault_shared_peers
```

The declared ED25519 host key matches the live `ssh-keyscan 35.221.167.104` output.

## 3. Live GCP Resource Verification

| Resource | Actual Result |
| --- | --- |
| Compute instance | Actually only `vault-prod-0`, `asia-east1-a`, `RUNNING`; `vault-prod-1/2` in the prod provider file are scale-out templates only |
| Static address | `vault-prod-0-public-ip` → `35.221.167.104`, `IN_USE` |
| Boot disk | `vault-prod-0`, 50 GB, `pd-balanced`, `READY` |
| Runtime service account | `vault-prod-0-runtime@open-platform-prod.iam.gserviceaccount.com`, enabled |
| Network | `vault-shared`, regional routing |
| Subnet | `vault-shared-subnet`, `10.81.0.0/20`, Private Google Access enabled |
| Cloud NAT | Not configured, matching declared `enable_cloud_nat: false` |
| HTTPS firewall | `0.0.0.0/0` → TCP/443 |
| Raft firewall | `10.81.0.0/20` → TCP/8200, 8201 |
| SSH firewall | `35.79.83.48/32` → TCP/22 |

Instances, addresses, disks, and runtime service accounts for `vault-prod-1` and `vault-prod-2` were all cleaned up by IaC scale-in.

## 4. Vault and Network Verification

`vault-prod-0`:

- systemd Vault: `active`
- storage: Raft
- sealed: `false`
- Raft peers: only `vault-prod-0 10.81.0.4:8201 leader true`
- `net.ipv4.ip_forward=1`
- `rp_filter=0`
- XConnect Gateway address: `10.79.0.1`

Legacy node `vault-2`:

- Standalone Raft peer: only `vault-2 46.250.251.132:8201 leader true`
- sealed: `false`
- Not joined to GCP Raft

## 5. Pipeline and Change Record

### Scale-Out and Scale-In

- Three-node scale-out apply: `36281561086`, succeeded; all three nodes became Raft voters, Autopilot healthy
- Single-node plan: `36287710987`, `0 add / 0 change / 10 destroy`
- Single-node apply: `36287784202`, succeeded; only `vault-prod-0` retained
- Read-only CMDB/node preflight: `36288700637`, succeeded

### DNS Switch, Rollback, and Re-Switch

- DNS verify: `36288820528`, succeeded
- DNS switch: `36288982485`, succeeded
- DNS rollback: `36289258912`, succeeded
- Final DNS switch: `36289337733`, succeeded
- 1.1.1.1, 8.8.8.8, and 9.9.9.9 all finally resolved to `35.221.167.104`

### Merged PRs

- GitOps single-node resource declaration: [#316](https://github.com/ai-workspace-infra/gitops/pull/316)
- GitOps private-network Raft single-node declaration: [#317](https://github.com/ai-workspace-infra/gitops/pull/317)
- Standalone legacy Vault DNS rollback verification: [#1030](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1030)
- Standalone legacy Vault leader rollback compatibility: [#1031](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1031)

## 6. Execution Path

1. Established data-plane connectivity between the legacy node and GCP nodes via SSH and WireGuard over VLESS.
2. Initialized/joined the three-node Raft cluster directly over SSH and confirmed three voters with healthy Autopilot.
3. Safely removed `vault-prod-1/2` from Raft membership and submitted the single-node GitOps declaration.
4. Ran IaC apply to clean up the instances, addresses, disks, and service accounts for `prod-1/2`.
5. Restored single-node data on `vault-prod-0` from the legacy Vault Raft snapshot and brought the service up using the existing unseal material.
6. Ran DNS switch, verified rollback to the legacy node, and finally switched DNS back to `vault-prod-0`.

## 7. Known Items and Follow-Up Actions

- `resources/xworktech.com/prod/gcp/open-platform-prod.yaml` and `vpn-overlay/shared/xconnect-vault-shared.yaml` still retain the three-node scale-out template, whereas the shared live declaration and CMDB contain only `vault-prod-0`; before scaling out, restore the three-node resource declaration and verify the topology.
- Before scaling out or switching providers, explicitly verify network, subnet, and machine-type overrides to avoid accidentally inheriting legacy defaults from the prod provider file.
- Both the legacy node and GCP node share the same `cluster_id` from the same Raft snapshot. The two standalone servers must not accept write traffic simultaneously; DNS and manual cutovers must maintain a single active write endpoint.
- The migration pipeline's snapshot-first guard still requires an off-site backup declaration; because that backup secret does not currently exist, this restore used the audited direct SSH snapshot/restore path. Add the backup declaration later before enabling the full automated `migrate-join` path.
