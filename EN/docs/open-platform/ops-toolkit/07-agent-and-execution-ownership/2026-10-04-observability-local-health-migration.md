---
title: "P0a: Observability Local Grafana Health Check Ownership Migration"
description: "1. Add Role: Done. Extended docker/observability_server_operations with verify_local_grafana, with no deployment tasks; explicit inventory, single host, UAT-only, HTTP 200 and JSON database=ok, bounded retries, ..."
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - observability
  - operations
  - runbook
---

# P0a: Observability Local Grafana Health Check Ownership Migration

## Baseline and Scope

- Toolkit baseline: `5d14ee4dad9369896d06745abdcee5e7de6728b1`.
- Playbooks owner: [PR #569](https://github.com/ai-workspace-infra/playbooks/pull/569), merged, pinned SHA `49b37d3a7d35610282f5986367c3853158660457`.
- This batch migrates only the post-deploy local Grafana check in `observability-server.yml` / `deploy_shared_target`.
- Toolkit owns the entry point, environment, ordering, and evidence identity; the Playbooks Role executes the service check on an explicit inventory host. GitOps and IaC boundaries remain unchanged.

## Four-Stage Record

1. **Add Role: Done.** Extended `docker/observability_server_operations` with `verify_local_grafana`, with no deployment tasks; explicit inventory, single host, UAT-only, HTTP 200 and JSON `database=ok`, bounded retries, redirects/proxies disabled, response body hidden.
2. **Switch Toolkit caller: Done.** [PR #1271](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/1271), merge SHA `a4d3217e5558bf03798c1e79457f1f72164f1e26`. Independent checkout pinned to the owner SHA without altering the deployment `source_ref`; passes the original access inventory/node and verifies the checkout SHA before invocation. Success summary records owner SHA, Toolkit SHA, and node; failures produce no success summary and perform no silent fallback.
3. **Verification: Local and PR CI non-mutating dry runs passed.** Owner's 16 tests and Ansible syntax-check passed; Toolkit's 5 tests execute the real workflow command and pinned-SHA Role against a loopback HTTP fixture, covering success, database failure, wrong SHA/target, and summary gating. Workflow gating (39 workflows), Observability OIDC contract, and `git diff --check` passed.
   - Owner main CI: [37214692473](https://github.com/ai-workspace-infra/playbooks/actions/runs/37214692473), succeeded.
   - Toolkit caller CI: [37215024197](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/37215024197), Workflow Gating Verify and security checks succeeded; deployment and other runtime jobs were skipped.
4. **Remove old copy: This cleanup PR.** After the caller merged and CI dry runs passed, the old inline `ansible -m uri | grep` was deleted, preserving the pure control-plane deployment summary and adding an assertion preventing the old probe from returning to Toolkit. After cleanup, Toolkit routing tests total 6.

## Authorization and Evidence Limits

- No real UAT/PROD, DNS, cloud resource operations, or data migrations were triggered; green CI is not real UAT promotion evidence.
- Workflow filenames, Vault jobs, and OIDC permissions did not change; no new Vault allowlists were added.
- This operation proves only local Grafana health—not TLS, public routing, historical data, or overall Observability stack health.
- Original workspace and unrelated changes were left untouched; an isolated worktree based on the latest remote `main` was used.

## Next Batches

- P0b: Remaining Observability public/Shared readiness service checks—extend the Playbooks Role first, then switch each caller; any routing/TLS behavioral differences must be tested first, without relaxing gates along the way.
- P1: Caddy certificate recovery Role → two Toolkit callers → verification → delete old script.
- P2: Reuse/extend the IaC temporary GCP access/CMDB executor to converge Observability, `node-access-gcp`, and AI Aggregator; do not mix in directory renames.
- Follow-on DNS reconciliation, XConnect, SMTP/service credentials, and indirect execution chains continue in separate batches without expanding this PR's scope.
