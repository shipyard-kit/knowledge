---
title: Site Migration and Data Sync Implementation Summary (Walkthrough)
description: I have implemented the complete site-wide one-way data migration and environment replication system following the design you confirmed. It fully supports multi-environment deployments and automatically rewrites domains (for example, migrating svc.plus to onwalk.net) in a declarative, parameterized manner.
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - operations
  - runbook
---

# Site Migration and Data Sync Implementation Summary (Walkthrough)

I have implemented the complete **site-wide one-way data migration and environment replication system** following the design you confirmed. It fully supports multi-environment deployments and automatically rewrites domains (for example, migrating `svc.plus` to `onwalk.net`) in a declarative, parameterized manner.

---

## Core Implementation Structure

### 1. Declarative Configuration Template (YAML)
**File**: [defaults/main.yml](file:///Users/shenlan/workspaces/ai-workspace-infra/playbooks/roles/site_migration/defaults/main.yml)

Here I defined the global variable `migration_flow` based on data-flow direction. Both `source.domain_base` and `destination.domain_base` are fully parameterized and can be overridden on demand by the pipeline. The configuration cleanly splits four modules—`ai_core_db`, `zitadel_db`, `gitea_data`, and `caddy_configs`—so extending migration coverage later requires only adding or removing entries in this list without modifying underlying logic.

### 2. Core Execution Engine (Ansible Role)
**Role directory**: [roles/site_migration](file:///Users/shenlan/workspaces/ai-workspace-infra/playbooks/roles/site_migration/)
**Entry playbook**: [migrate_site.yml](file:///Users/shenlan/workspaces/ai-workspace-infra/playbooks/migrate_site.yml)

The role executes in two phases:
- **Phase 1 (Extract)**: Connects to the `migration_source` host, runs concurrent `pg_dump` operations per the YAML configuration, and packages the file paths requiring synchronization. Finally, it uses Ansible's pull mechanisms (`fetch`/`synchronize pull`) to securely cache all artifacts on the runner.
- **Phase 2 (Load)**: Pushes the artifacts to the `migration_target` host (`synchronize push`). During execution, it automatically intercepts artifact modules marked `domain_rewrite: true` and applies streaming replacement (`sed` across SQL dumpfiles, Caddy configuration contents, and file renaming) to thoroughly replace values such as `svc.plus` with `onwalk.net`. It then restores data as needed and restarts Gitea, Caddy, and related Docker services.

### 3. CI/CD IaC Orchestration Pipeline
**Workflow**: [.github/workflows/deploy-env-migration.yaml](file:///Users/shenlan/workspaces/ai-workspace-infra/playbooks/.github/workflows/deploy-env-migration.yaml)

In GitHub Actions, I created a new workflow supporting `workflow_dispatch`. You can directly enter `source_domain_base` (such as `svc.plus`) and `target_domain_base` (such as `onwalk.net`) in the UI.
The pipeline orchestrates:
1. **Provision**: Invokes underlying Terraform to allocate new servers.
2. **Deploy Base**: Performs initial bootstrap environment setup.
3. **Data Migration**: Generates a dynamic Ansible inventory and then invokes `migrate_site.yml` to clone data and configuration from the old environment.

### 4. Runtime Prerequisite (Vault OIDC Authorization)

Because we created the standalone `platform-ops-toolkit` repository, it must authenticate to Vault via GitHub Actions OIDC to fetch credentials. Before running the pipeline for the first time, use admin credentials in your terminal (or on the `vault.svc.plus` host) to authorize the new pipeline to pull secrets:

```bash
export VAULT_ADDR=https://vault.svc.plus
export VAULT_TOKEN="hvs.xxxxxxxxx" # 请替换为你拥有管理员权限的真实 Token

vault write auth/jwt/role/github-actions-platform-ops-toolkit - <<EOF
{
  "role_type": "jwt",
  "user_claim": "repository",
  "bound_audiences": ["vault"],
  "bound_claims_type": "glob",
  "bound_claims": {
    "repository": "ai-workspace-infra/platform-ops-toolkit",
    "sub": "repo:ai-workspace-infra/platform-ops-toolkit:*"
  },
  "token_policies": ["github-actions-xworkspace-console"],
  "token_ttl": "20m",
  "token_max_ttl": "30m"
}
EOF
```

> [!TIP]
> If you are performing a pure "disaster recovery drill" or "environment data sync" between already-provisioned and configured hosts, uncheck `run_provision_and_deploy` in the workflow inputs so the pipeline jumps straight to the core **data cloning stage**, which runs much faster.
