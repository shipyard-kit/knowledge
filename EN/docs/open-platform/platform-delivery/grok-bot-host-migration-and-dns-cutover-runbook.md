---
title: Grok Bot Host Migration, Redeployment, and Internal DNS Cutover Runbook
description: "Status: Planning and operational gate, not a deployment-success or DNS-cutover report. Date: 2026-11-22, Asia/Shanghai. Request ID: GROK-DEBUG-RUNBOOK-20261122. Scope is limited to knowledge documentation; deployment, data restore, internal DNS cutover, and source host retirement are released separately. Goal: Build a rebuildable, isolated debugging environment for Accounts / Billing / Content / Console on Grok Bot's own cloud host…"
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - networking
  - runbook
---

# Grok Bot Host Migration, Redeployment, and Internal DNS Cutover Runbook

> Status: Planning and operational gate, **not a deployment-success or DNS-cutover report**. Date: 2026-11-22, Asia/Shanghai.
> Request ID: `GROK-DEBUG-RUNBOOK-20261122`. This round covers knowledge documentation only; deployment, data restore, internal DNS cutover, and source host retirement are authorized separately.
> Goal: Stand up a rebuildable debugging environment for Accounts / Billing / Content / Console on Grok Bot's own cloud host, isolated with test accounts and sanitized data—without migrating the original SIT host wholesale, production identities, or public entry points.

## 1. Requirements, Basis, and Boundaries

- Inherits the layering, modular independence, identity, and feature-lane concepts from [SIT Modular Delivery and Feature Lane Plan](../../../../internal/ops/platform-delivery/clusters/sit-k3s-v6/SIT-K3S-V6-模块化交付与特性泳道规划.md), without copying its host specs, domains, credentials, or "accepted" conclusions.
- Operational sequence references [SIT Host Migration, Redeployment, and DNS Cutover Runbook](sit-k3s-v6-host-migration-and-dns-cutover-runbook.md); historical execution facts remain in [SIT Host Migration Execution Record](../../../../internal/ops/platform-delivery/clusters/sit-k3s-v6/SIT-K3S-V6-换机执行清单.md). This environment must produce its own evidence.
- Executor ownership follows [ADR-0001](adr-0001-gitops-executors-and-single-owner.md). Helm is only a Kubernetes package manager—**Charts cannot be run directly on a host without Kubernetes**.
- If read-only inventory of the source host is needed, use authorized `auditor@sit-k3s-v6.svc.plus` and verify the host fingerprint; publishing this document does not authorize connecting, escalating privileges, or copying data.
- Do not modify formal SIT/PROD, global resolvers, existing browsers/desktops, existing databases, default kubeconfig, or shared entry points; do not enable ExternalDNS writes or modify public DNS.
- Do not migrate AI desktop production SSO sessions, model gateway account pools, live payment keys, or full production databases. Desktop, AI gateway, and QMD are outside the scope of this four-service deployment.

### Documentation Acceptance Contract

Add a standalone runbook registered in the knowledge base index; it must cover capability gates, single config ownership, four-service and data boundaries, step-by-step redeployment, internal DNS cutover and rollback, and an auditable acceptance matrix. All live results must be labeled `PASS / FAIL / BLOCKED / NOT_RUN`; never treat templates, planning budgets, or historical SIT `PASS` records as success in this environment.

## 2. Live Baseline and Known Limitations

The following are local probes only, not cloud-provider capacity guarantees; re-measure everything after host migration.

| Item | Known Fact | What Cannot Be Inferred |
| --- | --- | --- |
| Visible system resources | 8 CPU, ~16 GiB RAM, ~89 GiB free disk | That containers exclusively own these resources or cover existing service budgets |
| Runtime environment | Container environment, PID 1 is tini; Docker 29.1.4, API 1.52, cgroup v2 | Equivalent to an independent VPS with manageable kernel and systemd |
| Restricted container probe | No-network, read-only root, 64 MiB, drop-ALL Alpine probe exited successfully | That privileged k3s, PVCs, or cross-container networking will work |
| Candidate tooling | k3d 5.9.0 binary verified against official SHA256; selected k3s stable-channel candidate is v1.37.2+k3s1 | That compatibility or business deployment is accepted |
| First bootstrap | `--servers-memory` generated a client-side fake meminfo file; Docker daemon path differed, so bind mount failed; k3d auto-rolled back | That the current cloud host can never run k3s |
| Second bootstrap | Removing the memory flag and disabling image volume produced `failed to ensure tools node` and auto-rolled back | That mounts are fixed, the 3 GiB limit was applied, or a Ready node exists |
| Current conclusion | **k3s bootstrap remains FAIL; all four services, storage, and internal DNS are NOT_RUN** | That shared entry points can be opened or traffic switched |

The first failure mechanism can be inspected in [k3d v5.9.0 node.go](https://github.com/k3d-io/k3d/blob/v5.9.0/pkg/client/node.go): setting node memory creates a fake meminfo and appends a mount. The root cause of the second failure is not yet confirmed; keep logs and perform single-variable diagnosis rather than attributing it to insufficient capacity or forcing retries until it passes.

Current evidence resides on the executor at `/workspace/grok-debug-deployment/evidence/`: `runtime-probe.json`, `cluster-bootstrap.log`, and `cluster-bootstrap-retry.log`. These are local paths, not durable archive guarantees; sanitize and archive before host migration, and record the archive ID and checksum in the execution receipt.

## 3. Configuration Ownership and Module Assembly

| Sole Owner | Owns | Constraints in This Round |
| --- | --- | --- |
| IaC | Resources, DNS providers, state, CMDB | Only approved resource/DNS changes run plan/apply; never hardcode runtime addresses into static inventory |
| GitOps | Desired state of isolated debug environment, module toggles, dependencies, image refs | Create a new standalone candidate path; do not reuse formal SIT's root reconciliation path; path exists only after PR lands |
| Artifacts | Container image and Helm/OCI Chart build & release | Sole Chart owner; pin Chart/image digests and verify current Chart names/values instead of copying historical doc names |
| Playbooks | Host/service/database, backup/restore, and migration execution | Respect VPS vs container boundaries; do not run full OS bootstrap on a shared host; Doco-CD/Compose use their own roles |
| Platform-Orchestrator | Inputs, authorization, DAG, dispatch, waiting, receipt aggregation | Does not implement database, DNS provider, or host mutations |
| knowledge | This runbook, risk notes, and sanitized execution records | Must not become a second executable configuration or secret store |

Suggested logical target environment name: `grok-debug`. This is a planning identifier and must not impersonate formal `sit-k3s-v6`. Each value is defined once in its owning declaration; the runbook references declarations instead of maintaining parallel production values.

```mermaid
flowchart TD
    A["Approved Declarations & Pinned Artifacts"] --> B["Isolated Kubernetes Capability Gate"]
    B --> C["Identity & Isolated Storage"]
    C --> D["Isolated PostgreSQL"]
    D --> E["Accounts / Billing / Content"]
    E --> F["Console + Isolated Debug Gateway"]
    F --> G["Internal DNS for Designated Clients"]
    G --> H["Four-Service & Security Acceptance"]
    B --> I["Lightweight Diagnostics & Metrics"]
    H --> J["On-Demand Isolated Feature Lanes"]
```

The minimum composition is the four services, database, debug gateway, and required identity. Enable Flux/ESO depending on target identity and repository access readiness; if temporarily deploying manually via Helm before Flux is wired, declare a single writer so Flux never co-manages the same Release. Full monitoring, MCP, and Flagger are deferred; do not enable progressive delivery without matching ingress controllers, metrics, and rollback probes.

### Resource Gates

- The original 3 GiB was only a capability-probe target, not a full-workload capacity verdict; the second script failed before updating resources, so hard limits cannot be claimed active.
- Workloads may initially evaluate a 3 CPU / 6 GiB cap—**this is only a budget suggestion, not yet allocated**. Read actual cgroup limits, existing service peaks, and disk/inode headroom before approving budgets; stop at planning if insufficient, rather than starving the desktop or other services.
- Before execution, validate hard Docker container limits, Pod requests/limits, and namespace `ResourceQuota`/`LimitRange`; never equate k3d fake meminfo with hard isolation. Confirm allocatable node resources and scheduling behavior—do not approve just because "16 GiB appears available."
- Cap logs, temp volumes, image caches, and test DB capacity; write quotas, alert thresholds, evidence retention, and cleanup deadlines into the execution ticket instead of hardcoding them from this runbook.

## 4. Rebuild Checklist to Preserve Before Host Migration

| Category | Required Inputs and Protection |
| --- | --- |
| Target identity | Cloud resource ID / hostname, runtime boundary, available budget, SSH fingerprint verification method; actual addresses come from CMDB, never literal addresses in Git |
| Artifacts | Resolved SHAs for GitOps / Playbooks / Artifacts, Chart versions and digests, four-service image digests, CPU architecture, k3s/k3d/Helm/Flux versions; no unpinned `latest` |
| Cluster | Unique cluster UID, namespace/release plan, CNI/StorageClass, isolated kubeconfig, and three-role RBAC; credential files excluded from archive bundles |
| Database | Engine major version, schema/migration version, isolated empty target, per-DB roles, test seed version, sanitized dataset approval, backup ID and checksum |
| Secrets | Store only controlled Vault references and owners, never values; target-specific runtime identity, JWT issuer/audience, TLS and key re-issuance flow |
| DNS / Entry | Designated clients/resolvers, private view or local mapping owner, prior values and candidate targets, TTL and negative caching, certificate trust chain, rollback list |
| DR | Rebuildable baseline, encrypted backup archive location, restore verification result, RPO/RTO targets and measured values, old-environment retention conditions |

A new cloud host is not guaranteed to carry the current machine's persistent disk, browser sessions, CLI logins, background tasks, or Vault identities. Tool installation can be scripted; authenticated sessions should be re-established through formal procedures. Do not copy an entire home directory, Docker data directory, or browser profile as a recovery step, and never back up the Grok Bot managed desktop itself or platform runtime directories.

## 5. Redeployment Sequence and Stop Conditions

### Phase A: Read-Only Preflight

Record target identity and free resources, existing listeners/containers/volumes, whether Docker client and daemon share a host, daemon filesystem, and the network namespace where ports are published; verify images and Charts can be pulled. Use only existing approved runtime interfaces—never open unauthenticated Docker management ports.

Existing hosts are not bare VPSs: do not run global firewall resets, user rebuilds, hostname resets, full disk formatting, or Docker/k3s cleanup commands. If same-named clusters/volumes/listeners are found, verify ownership first instead of deleting and recreating.

### Phase B: Single-Node Capability Acceptance

Diagnose the preserved k3d tools-node failure first, then decide whether to fix k3d or choose a separate Kubernetes target. Change one hypothesis per attempt, retain failed objects and logs for diagnosis, and clean up only objects explicitly created and confirmed owned by this run.

- Bind the API only to management-side loopback or an approved private network. **The Docker daemon's loopback is not the executor container's or remote client's loopback**; verify reachability from the actual caller.
- Store the isolated kubeconfig in a private workspace directory with `0600` permissions; never modify the default context. Verify cluster UID before allowing writes.
- Use minimal test workloads to verify Ready state, Pod DNS, Pod-to-Pod networking, image pulls, PVC read/write, data persistence across Pod delete/recreate, port mapping, and resource limits. Use a dedicated temporary test volume without touching existing volumes.
- If the capability gate still fails, do not proceed to the four services or DNS cutover. Fallback options are another approved Kubernetes target or a Compose adaptation authorized under a separate ticket; Chart rendering validates statically only and does not prove runtime capability. Never claim "direct Helm deployment without a cluster."

### Phase C: Identity and Database

This environment uses isolated `root`/`operator`/`auditor` governance boundaries without creating or resetting accounts on a shared host; implement cluster RBAC and DB roles on the available runtime. `auditor` has no plaintext Secret access, `exec`, `port-forward`, or write permissions; service accounts have no admin/DDL rights.

Enable ESO synchronization for approved test secrets only after target-specific short-lived identity authentication passes. Without approved Vault integration, mark it `BLOCKED`; any temporary test secret mechanism requires separate review—never fall back to copying production Secrets or admin kubeconfig.

Create fresh isolated databases and empty volumes; verify migration tools/versions against each business repository's current contract. Do not run schema upgrades in place on a healthy source DB; create a new target and verify migrations there. Accounts, Billing, and Content each use restricted runtime accounts; Console accesses approved APIs only.

### Phase D: Four-Service Installation

Before executing, read the current Charts and service repository specs to verify whether Content is a standalone service or built into this version; never invent ports, Deployment names, or health URLs before confirming its artifact and interface. Run `helm lint`, `helm template`, and actual schema validation before applying to isolated namespaces/releases. Follow Accounts → Billing/Content → Console ordering per actual dependency contracts.

Runtime state must match GitOps declarations, with all four services pinned by digest and attached to an isolated debug gateway. On the first pass, do not install ExternalDNS, do not reuse shared Ingress, and do not enable real payments, email, SMS, production webhooks, or background billing jobs.

### Phase E: Backup/Restore and Migration Drill

Test seeds are regenerable; when using sanitized data, record the approved dataset version, field-processing rules, verification outcome, and retention period. Encrypted backups are handled by the owning Playbooks workflow and transferred under control to a brand-new target; never copy live PGDATA or Docker volumes in place of a consistent backup.

On a populated candidate DB, perform backup → isolated restore → schema/representative-row/permission/app-query verification, recording actual elapsed time and data timestamp; never use an empty-DB restore to prove business recoverability. The source remains unchanged and the target must not take production writes.

### Phase F: Cut Over Internal DNS Only After Approval

Release client-by-client per the next section; if acceptance fails, immediately roll back that client or private view without touching public records. While evidence gates are incomplete, stay on direct debug entry points and do not declare host migration complete.

## 6. Test Accounts and Data Isolation

| Module | Minimum Test Set | Forbidden to Import / Trigger |
| --- | --- | --- |
| Accounts | Isolated admin, standard user, disabled user; login/logout/expired session | Production password hashes, production SSO cookies, production JWT signing keys |
| Billing | Synthetic subscriptions, trial/expired/cancelled orders, sandbox payment events and dedupe cases | Live payment credentials, real charges, production webhooks, real invoices/statements |
| Content | Synthetic drafts, published test items, unauthorized-access cases | Real private body text/attachments, user privacy data, unauthorized full object-storage copies |
| Console | Cross-module login, permission prompts, status display, error states | Browser-cached production sessions, cross-environment API fallbacks |

Prefer synthetic data. If sanitized data is truly required, strip tokens, cookies, password hashes, and keys; replace names, emails, phones, and IDs; and verify cross-table referential integrity and non-linkability to real subjects. Test emails use non-deliverable example domains, outbound adapters are disabled or pointed to local sinks, and egress allowlists cover all payment, email, SMS, object storage, and telemetry endpoints. Test roles themselves must never hold production permissions.

## 7. Internal DNS Planning and Cutover Runbook

### 7.1 Three Non-Interchangeable Name Spaces

| Layer | Purpose | Owner / Constraint |
| --- | --- | --- |
| In-Pod Service DNS | In-cluster service discovery | Kubernetes/CoreDNS; use actual Service FQDNs, never override entire production zones |
| Designated debug-client resolution | Browser/CLI access to candidate entry | Designated private DNS view or temporary local hosts for a small number of clients; debug clients only |
| Public authoritative DNS | Formal SIT/PROD entry | **Unchanged in this round**; never mistake internal cutover for Cloudflare/ExternalDNS writes |

Start with the reserved test domain `grok-debug.test`, with example names `console.grok-debug.test`, `accounts.grok-debug.test`, `billing.grok-debug.test`, and `content.grok-debug.test`. These are candidate names only—not created, no certs issued, no DNS configured. `.test` requires self-provided approved client resolution and cannot obtain publicly trusted ACME certificates.

Target addresses come from runtime CMDB/gateway mappings stored in the execution ticket, never committed to Git. Consider loopback only when caller and entry point truly share the same network namespace; remote user devices must first have an approved route/tunnel to the private entry—never mistake remote loopback for the cloud host entry. Verify container host mappings hop by hop as well.

If formal SIT business domains must be emulated, obtain separate approval for **exact-FQDN split-horizon**, active only on designated test clients/private resolver views—never override all of `onwalk.net` or `svc.plus`. Certificate SAN/trust, Cookie Domain, Secure/SameSite, OIDC issuer/redirect URI, CORS, and frontend build-time API URLs must all match the test identity; never reuse production `.svc.plus` sessions.

### 7.2 Pre-Cutover Execution Ticket

Record per FQDN: client set, resolver/view, record type, current value, candidate value, CNAME chain, A/AAAA, TTL, negative cache TTL, DoH/browser secure DNS, VPN split-DNS, write owner, TLS trust, expected application identity, and rollback value. Shared CNAMEs must list every consumer; stop if unenumerable.

`hosts` supports exact entries only (no wildcards), and browsers/containers may not read the same file; it is a client-local mapping, not a substitute for an internal authoritative DNS zone. Never overwrite an entire `hosts` file, global resolver, or Docker daemon DNS to simplify testing.

### 7.3 Cutover Steps

1. **Entry point first**: Confirm the candidate gateway is reachable from actual clients. Use controlled temporary resolution (e.g., `curl --resolve`) to verify the target vhost, TLS SAN/cert chain, business environment identifier, and dependency readiness; never accept `-k` as proof. For `.test`, use an approved internal CA with an explicit trust file—do not install system root certs unilaterally.
2. **Capture baseline**: Export exact prior mappings or private view versions for approved clients, saving checksums and rollback steps; query public and private views separately as the "public unchanged" baseline. If TTL needs adjustment, change it under the same authorization scope and wait out the prior TTL rather than assuming caches clear immediately.
3. **Single client first**: Have the sole writer add minimal records/mappings to the approved private view or client. Compare against the prior value and abort on concurrent changes rather than overwriting others' edits.
4. **Multi-layer verification**: Check the private resolver, system resolver, browser/DoH, and Pod CoreDNS independently; simultaneously confirm non-participating clients still resolve the original environment. Verify A/AAAA/CNAME and clear caches strictly on approved clients.
5. **Four-service probes**: Walk real user paths for login, authorization, sandbox orders, content read/write, and Console routing; verify environment/artifact identity in responses to avoid false positives from stale gateway caches.
6. **Expand and observe**: After the single client passes, onboard approved debug clients group by group. Record start/end times, observation window, error-rate/latency targets, and actual values; define those thresholds before execution. Unauthorized clients, original SIT, and public results must remain unchanged.

### 7.4 Rollback and Abort

- Stop expansion immediately on untrusted TLS, resolution drift, wrong environment / production account access, cross-environment API redirects, non-sandbox egress, DB errors, or impact on existing services.
- Restore only the exact client entries/private view records modified in this run, comparing prior vs current values; flush caches within approved scope and verify old entry, TLS, login, and dependencies recover. Never touch public records to fix local DNS faults.
- DNS rollback is not data rollback. If the new target accepted test writes that must be preserved, keep backups/receipts first and decide whether to discard or replay under control; never overwrite the old DB directly or claim dual-writes are consistent.
- Retain the old debug environment and backups until observation ends; deleting instances/volumes, revoking old identities, and cleaning up DNS require separate enumeration and authorization and are not included in "cutover complete."

## 8. Acceptance and Execution Receipt

| Gate | Evidence and Verdict | Current |
| --- | --- | --- |
| G0 Container capability | Exit code and logs of restricted container probe | PASS (minimal probe only) |
| G1 Kubernetes | Ready, UID, CNI, DNS, hard limits, and quotas | FAIL (two bootstrap failures; root causes tracked separately) |
| G2 Persistent storage | Temp PVC read/write and data persistence after Pod recreate | NOT_RUN |
| G3 Identity and secrets | Isolated identity, unauthorized read/exec denied, test Secret consumable | NOT_RUN |
| G4 Four services | Pinned digests, dependencies Ready, happy and denied paths across all four modules | NOT_RUN |
| G5 Data and sandbox | Sanitization scan, integrity, zero live egress/billing | NOT_RUN |
| G6 Rebuild and restore | Populated backup isolated restore, schema/permission/query checks, measured RPO/RTO | NOT_RUN |
| G7 Internal DNS | Approved clients succeed; non-participants/public unchanged; TLS trusted | NOT_RUN |
| G8 Rollback and observation | Local rollback drill, data-handling decision, observation period, no resource interference | NOT_RUN |

Each execution receipt records: `task_id`, `run_id`, operator, Asia/Shanghai timestamp, source/target identity, cluster UID, resolved SHAs across repos, Chart/image digests, dataset/backup ID, test commands and exit codes, controlled evidence refs for before/after DNS values, each gate's status, blockers, and rollback outcome. Store only sanitized summaries and references in Git; addresses, tokens, kubeconfigs, full databases, and credential material never enter the repo.

### Follow-Up Work Queue (Not Authorized as Executed)

1. Diagnose the k3d tools-node failure first, verifying container/host path, network, and capability boundaries; select a different approved Kubernetes target if needed.
2. Verify Artifacts' current four-service Charts and Content delivery form; propose minimal PRs for standalone GitOps declarations / Playbooks entry points without copying historical SIT config.
3. Advance through gates for test data, isolated restore, entry points, and single-client drill; do not cut over any DNS beforehand.
4. Execute separately only after the user confirms exact internal cutover scope, before/after targets, and window; merging this runbook does not constitute runtime authorization.
