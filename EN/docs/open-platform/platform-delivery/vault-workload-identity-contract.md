---
title: Generic Vault Workload Identity Contract
description: 'Status: The generic identity contract remains a design; generic declarations and caller implementations are not yet complete. This document does not automatically authorize writing to Vault, switching Flux, migrating credentials, or deleting old resources.'
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - vault
  - security
---

# Generic Vault Workload Identity Contract

Status: The generic identity contract remains a design; generic declarations and caller implementations are not yet complete. This document does not automatically authorize writing to Vault, switching Flux, migrating credentials, or deleting old resources.

**Latest Live Record (2026-11-06, Beijing Time):** In this batch, the user explicitly assigned `clusterId=prod-k3s-v6`, and current SecretStores continue using `jwt-prod-k3s-prod-k3s-v6`. After cutting ingress traffic over to Traefik, site-wide TLS certificates strictly follow the existing Vault KV logical paths `kv/CICD/domains/svc.plus` and `kv/CICD/domains/xworktech.com`; self-signed certificates are strictly prohibited. The ESO Controller uses ServiceAccount `ingress-tls-reader` (obtaining a short-lived JWT via TokenRequest to authenticate against Vault `jwt-prod-k3s-prod-k3s-v6/role/prod-k3s-v6-ingress-tls-reader`) to sync certificates safely into in-cluster Secrets (`console-tls`, `accounts-tls`, `billing-tls`, `brand-console-tls`). Traefik IngressRoutes mount those Secrets uniformly to terminate public HTTPS.

**Historical Record (2026-11-01):** The old `jwt-prod-k3s-v6` mount on the shared Vault was previously disabled; the old TLS reader role was removed with the mount and issued tokens were revoked, causing SecretStores still referencing the old mount to fail syncing. That state has been resolved by the new mount and caller configuration described above and must not be cited as a current outage.

## Creation Commands and Script Record

**Status: The following retains the creation command template using parameters adopted for the current batch; it is not an execution receipt. The current mount already exists—do not re-run creation or overwrite its configuration.** Before executing against a new target, verify the GitOps declaration, CMDB, actual cluster UID and node UID, SSH host key, issuer, and cluster signing public key. Use a scoped, short-lived Vault admin identity; supply the token via a controlled environment and never write it into command arguments, scripts, repositories, logs, or receipts. Prepare `jq` and a verified public key PEM file; do not use a private key.

```bash
export VAULT_ADDR="https://vault.svc.plus"
CLUSTER_ID="prod-k3s-v6"
MOUNT="jwt-prod-k3s-${CLUSTER_ID}"
ROLE="prod-k3s-tls-reader"
POLICY="prod-k3s-tls-reader"
ISSUER="https://kubernetes.default.svc.cluster.local"
AUDIENCE="vault-prod-k3s-tls"
SUBJECT="system:serviceaccount:vault-prod:vault-tls-reader"
PUBLIC_KEY_FILE="<已核验的JWT公钥PEM路径>"

# 人工核对：新 mount 不存在；同名 policy 不存在，或内容及所有消费者已审查。
vault auth list
vault policy list

# 仅在新 mount 不存在且 policy 可安全创建时执行。
vault auth enable -path="$MOUNT" jwt
jq -n --arg issuer "$ISSUER" --rawfile key "$PUBLIC_KEY_FILE" \
  '{bound_issuer:$issuer,jwt_validation_pubkeys:[$key]}' | \
  vault write "auth/${MOUNT}/config" -
vault policy write "$POLICY" - <<'POLICY_EOF'
path "kv/data/CICD/domains/svc.plus" {
  capabilities = ["read"]
}
path "auth/token/lookup-self" {
  capabilities = ["read"]
}
POLICY_EOF
vault write "auth/${MOUNT}/role/${ROLE}" \
  role_type=jwt user_claim=sub bound_subject="$SUBJECT" \
  bound_audiences="$AUDIENCE" token_policies="$POLICY" \
  token_no_default_policy=true token_type=batch \
  token_ttl=10m token_max_ttl=10m token_explicit_max_ttl=10m
```

`vault policy write` overwrites any existing policy with the same name; use the creation command above only after confirming the policy does not exist. If it already exists, inspect its exact rules and consumers first, and reuse it without overwriting when the rules match exactly. Names in the command are planning examples; actual runs must match the reviewed GitOps declaration. If execution is interrupted, partial configuration may remain; inspect the mount, config, role, and policy before retrying rather than blindly re-creating them.

After creation, test with a real ServiceAccount TokenRequest to verify the specified certificate path is allowed while adjacent paths, wrong audiences, and wrong ServiceAccounts are denied. Never print JWTs, Vault tokens, or read secrets to the terminal or logs. Record actual non-sensitive names, targets, GitOps commit, public key fingerprint, execution timestamp, commands, and redacted results; mark undetermined names as TBD. Switch SecretStores through GitOps only after verification passes, recording the Flux revision, SecretStore status, and ExternalSecret status. CLI creation success does not equal verified readiness.

## Relationship Between Vault, ESO, and Secret Names

```text
GitOps ──> Flux 控制器 ──> ServiceAccount / SecretStore / ExternalSecret / 工作负载声明
                                      │
ESO controller Deployment ──TokenRequest──> ServiceAccount JWT
           │                                   │
           │                             Vault JWT mount / role / policy
           │                                   │
           └──读取 SecretStore 和 ExternalSecret──> 外部 Vault KV 路径及字段
                                                        │
                                 ExternalSecret target.name ──> Kubernetes Secret
                                                                    │
                                        业务 Deployment / StatefulSet 引用或挂载
```

### Runtime Components

| Component | Responsibility | Example Name or Location | Relationship to Secrets |
| --- | --- | --- | --- |
| External Vault Service | Provides JWT login, policy authorization, and KV data; may be deployed independently outside workload clusters | `https://vault.svc.plus` | Stores source certificates and credentials; SecretStore names never grant access automatically |
| Flux Controllers | Reconcile cluster declarations from GitOps and report status | `source`, `kustomize`, and `helm` controllers in `flux-system` | Create or update declarations; Flux `Ready` does not mean ESO has synced or workloads are ready |
| ESO Controller Deployment | Reads SecretStores and ExternalSecrets, requests ServiceAccount TokenRequests, calls Vault, and maintains target Secrets | Currently `external-secrets/external-secrets` on V6 | Performs syncing; its own runtime identity needs scoped TokenRequest permission on target ServiceAccounts |
| ESO Webhook & Cert Controller | Provide ESO resource validation and webhook certificate management | Currently `external-secrets-webhook` and `external-secrets-cert-controller` on V6 | Support ESO operation; not the source of business Secrets or Vault credentials |
| Vault JWT Auth, Role & Policy | Validate cluster signatures and identity claims, restricting readable paths | Dedicated mount per cluster; dedicated role and policy for TLS reader | Read access to upstream KV is granted by policy only after login; separate system from Kubernetes Secrets |
| Workload Deployment or StatefulSet | Mounts certificates or consumes required fields using the declared Secret name | On V6, in-cluster Vault workloads reference `vault-prod/vault-server-tls` | References must target a synced Secret in the same namespace; workload identity and permissions must be verified independently |

The ESO controller's runtime ServiceAccount and the Vault reader ServiceAccount referenced by a SecretStore may differ: the former runs the controller with scoped TokenRequest permissions, while the latter's JWT subject authenticates to Vault. Never infer Vault authorization or Secret sync success from matching names or Pod `Running` status alone.

| Object or Field | Purpose | TLS Bootstrap Planning Example | Mapping Relationship |
| --- | --- | --- | --- |
| ServiceAccount | Workload identity in Kubernetes; ESO requests short-lived JWTs for it | `vault-prod/vault-tls-reader` | Targeted by SecretStore `serviceAccountRef.name`; Vault role subject must bind this namespace and name |
| JWT mount | Vault auth entrypoint verifying the current cluster's signatures | `jwt-prod-k3s-<cluster-id>` | Targeted by SecretStore auth `path`; each physical cluster uses its own mount |
| Vault role | Validates subject and audience and grants bound policies | `prod-k3s-tls-reader` | Targeted by SecretStore `role` inside that mount; audience must match TokenRequest |
| Vault policy | Constrains accessible Vault paths and operations after authentication | `prod-k3s-tls-reader` | Referenced by the Vault role; policy name may match role name, but they are distinct objects |
| Vault KV record & fields | Stores certificate chain and private key as ESO's upstream source | KV v2 logical path `kv/CICD/domains/svc.plus`; fields `tls_fullchain_pem_b64`, `tls_key_pem_b64` | API data path authorized by policy is `kv/data/CICD/domains/svc.plus`; ExternalSecret `remoteRef.key` omits the `kv` mount and `data` API prefix |
| SecretStore | Declares Vault address, KV mount, and authentication method | `vault-prod/vault-tls-bootstrap` | Referenced by ExternalSecret `secretStoreRef.name` in the same namespace; need not share a name with the Vault role or Secret |
| ExternalSecret | Declares how upstream fields sync into a Kubernetes Secret | `vault-prod/vault-server-tls` | Output Secret name is set via `spec.target.name`; may match the ExternalSecret name, but they are distinct objects |
| Kubernetes Secret | In-cluster object synced by ESO for workload mounting | `vault-prod/vault-server-tls` | Workload volumes/configs must reference `spec.target.name`; TLS fields are `tls.crt` and `tls.key` |

This table uses the existing V6 TLS field mapping and planned identity names to illustrate relationships; actual records, fields, grants, and sync states must be verified in the target environment. When `secretStoreRef` uses `SecretStore`, lookup is namespace-scoped; adopting `ClusterSecretStore` in the future requires a separate review of scope and authorization. A Secret name is neither a Vault KV path nor a Vault role; never infer connectivity or sync state from identical names.

## Cluster Identity and Responsibilities

The external Vault service is deployed independently from workload clusters. Every real cluster explicitly declares an immutable, non-sensitive `clusterId` unique within the same environment and Vault instance, never derived in code from hostname or version. In this batch, the user explicitly chose `prod-k3s-v6`; that is the current configuration fact. Future independent clusters must use distinct IDs and mounts. When a cluster is rebuilt, re-verify its cluster UID, node UID, and JWT signing trust—never reuse prior trust solely by matching name. Bind targets using IaC/CMDB evidence and authenticated live identity; runtime UIDs, keys, and tokens are never committed to repositories.

GitOps declares environment, cluster ID, Vault address, JWT mount, workload identity, exact KV path, and expected audience; Playbooks handle Vault and cluster identity operations; Flux manages Kubernetes ServiceAccount, SecretStore, and ExternalSecret declarations; IaC provides target facts and CMDB. Manual execution must also follow the same pinned GitOps declaration and evidence, even without using a pipeline.

## GitOps Declaration Fields and Planned Naming

The names below are planning examples and do not indicate that schema fields are implemented or Vault objects already exist. Concrete values must be declared explicitly and never inferred from node versions or directory names.

| Declaration Item | Purpose and Scope | Planned Name or Example |
| --- | --- | --- |
| Environment | Isolates identities and grants across prod, UAT, and SIT | `prod`, `uat`, `sit` |
| Cluster ID | Identifies a real cluster within the same Vault and environment; explicitly assigned, re-verified on rebuild | `clusterId: prod-k3s-v6` for this batch; future independent clusters must not reuse this ID |
| Vault Address | HTTPS endpoint of external Vault, independent of cluster location | `https://vault.svc.plus` |
| JWT auth mount | Independent signing-trust boundary per physical cluster | `jwt-<environment>-k3s-<cluster-id>`, e.g., `jwt-prod-k3s-a7f39c` |
| Workload namespace | Kubernetes namespace containing the ServiceAccount | TLS bootstrap example: `vault-prod` |
| ServiceAccount | Identity for which the workload obtains short-lived TokenRequests | TLS bootstrap example: `vault-tls-reader` |
| Vault role | Binds subject, audience, and policy inside the cluster's mount | TLS bootstrap example: `prod-k3s-tls-reader` |
| Vault policy | Precisely restricts accessible Vault paths and operations; globally scoped inside Vault | TLS bootstrap example: `prod-k3s-tls-reader` |
| KV path | Exact KV v2 API data path granted to the consumer | TLS bootstrap example: `kv/data/CICD/domains/svc.plus` |
| Audience | Constrains the intended receiving scope of the JWT | TLS bootstrap example: `vault-prod-k3s-tls` |
| SecretStore | Flux-managed ESO Vault connection and identity reference | TLS bootstrap example: `vault-tls-bootstrap` |

Vault policies are global objects inside Vault: share a single policy name only when the exact policy contents genuinely need to be shared and their lifecycles are coordinated; otherwise declare distinct policy names. Separate mounts alone do not isolate global policies. Example cluster IDs in the table are illustrative, not actually assigned values.

Every role binds an exact subject and audience, issues short-lived tokens, and grants only the required KV v2 data paths. Each workload uses its own ServiceAccount, role, and least-privilege policy. Use the authenticated cluster JWKS as the public key source so external Vault never needs to reach a private cluster API. Cross-cluster wildcard grants and disabling TLS verification are prohibited.

## Caller Contract

GitOps identity operation declarations and their corresponding Flux SecretStores must resolve to the exact same mount, role, ServiceAccount, and audience. These values must be driven by a single authoritative declaration or checked for consistency; missing, conflicting, or unexpanded fields must fail loudly. Identity operations must specify environment, target declaration reference, cluster ID, Vault address, policy, and explicit allow/deny test paths. Callers must not infer targets from `v6`/`v7` names or silently fall back to old mounts.

The existing `VaultWorkloadIdentityOperation` schema already contains explicit parameters, but cluster ID allocation, shared declaration rendering, and automatic consistency validation against Flux resources are not yet implemented. The existing Playbooks role accepts explicit identity parameters, yet its `refresh` replaces the entire set of signing keys on the mount. Close and test these gaps before treating this contract as deployment evidence.

## Migration and Acceptance

1. Inventory current mounts, live roles, policies, consumers, and key fingerprints. Authenticate the target cluster and record CMDB and GitOps revision evidence; never assume a versioned hostname uniquely identifies a cluster.
2. Prepare the generic owner and declaration caller with fail-on-missing-param contract checks. Test missing inputs, mismatched declarations, cluster rebuilds, and two clusters running simultaneously on separate mounts.
3. Using a scoped, short-lived Vault admin identity, configure the new mount and exact workload role, verifying its key fingerprint against the target cluster. Confirm the designated ServiceAccount and exact path succeed while wrong ServiceAccounts, wrong audiences, and adjacent paths are denied.
4. Once the new identity passes verification, switch Flux-managed SecretStores one at a time. Record the applied GitOps revision, confirm SecretStore `Valid` and ExternalSecret `SecretSynced`, and verify certificate chain, SANs, validity period, cert/key match, and live SNI per usage. Migrate other workloads one by one after their own roles and paths are ready.
5. Keep old mounts, policies, and source services intact until every real consumer is confirmed migrated and separate retirement authorization is granted. If cutover fails while the old identity remains valid, roll back to the previous GitOps reference; inspect any partial Vault writes before retrying.

Never use `refresh` to replace keys on a shared mount before completing a consumer inventory, independent fingerprint review, and serialized execution. Vault JWT configuration has no compare-and-swap. Future V7 deployments change only target facts and cluster ID without duplicating implementation; V6 and V7 may coexist without sharing signing trust.
