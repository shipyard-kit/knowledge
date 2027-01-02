---
title: Action Runner Deployment Prerequisites
description: This document describes the prerequisite secret configuration required in Vault before using the deploy-action-runner-iac.yaml pipeline to automatically provision and register a self-hosted runner (GitHub Actions or Gitea act_runner)
entity: open-platform
doc_type: architecture
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Action Runner Deployment Prerequisites

This document describes the prerequisite secret configuration required in Vault before using the `deploy-action-runner-iac.yaml` pipeline to automatically provision and register a self-hosted runner (GitHub Actions or Gitea `act_runner`).

---

## 1. Why Are These Prerequisites Required?
To keep the pipeline strictly secure, runner registration tokens are never stored statically in GitHub repository Secrets. Instead, they are centrally managed by Vault and dynamically fetched at pipeline runtime via OIDC JWT authentication.

Therefore, before running the deployment pipeline for the first time, you must log in to Vault with a write-capable token and populate the runner credentials for the target environment.

---

## 2. Writing Vault KV Credentials

By default, the pipeline reads variables from the Vault path `kv/data/{env}/action-runner` corresponding to the selected deployment environment (`sit` / `uat` / `prod`).

### Obtaining Tokens:
- **GitHub Runner Token**: Go to the target GitHub repository (or organization) -> **Settings** -> **Actions** -> **Runners** -> click **New self-hosted runner**, and copy the temporary registration token displayed in the middle of the page.
- **Gitea Runner Token**: Log in to the Gitea admin console -> **Site Administration** -> **Actions** -> **Runners** -> click **Create new Runner** and copy the token from the modal dialog.

### Write Commands:

Run the following commands in your terminal (using the UAT environment as an example):

```bash
# 1. 登录 Vault（替换为您的 Vault 管理员 Token）
export VAULT_ADDR="https://vault.svc.plus"
vault login <YOUR_VAULT_TOKEN>

# 2. 写入 action-runner 机密（如果没有 Gitea 或 GitHub，可以留空或写假字符串，但不要漏掉 key）
vault kv put kv/data/uat/action-runner \
  GITHUB_RUNNER_TOKEN="ghp_xxx_your_github_token_here_xxx" \
  GITEA_RUNNER_TOKEN="xxx_your_gitea_token_here_xxx"
```

If you also need to register dedicated runners for the `sit` and `prod` environments, replace `uat` in the command above with the corresponding environment name and repeat.

---

## 3. Deployment Parameter Reference

When triggering the pipeline, select the correct runner type and target repository:

1. **runner_engine**:
   - Selecting `github` automatically reads `GITHUB_RUNNER_TOKEN` and installs the official GitHub Actions Runner.
   - Selecting `gitea` automatically reads `GITEA_RUNNER_TOKEN` and installs Gitea `act_runner`.
2. **github_org_repo**:
   - Used only when `runner_engine=github`; specify the GitHub organization or repository path where the runner will be registered, such as `ai-workspace-infra` or `ai-workspace-infra/platform-ops-toolkit`.
3. **gitea_instance_url**:
   - Used only when `runner_engine=gitea`; point to the externally reachable URL of your self-hosted Gitea instance (must match what you see in the Gitea Runner admin page, e.g., `https://gitea.svc.plus`).

Once these prerequisites are configured, you can safely run the IaC pipeline.
