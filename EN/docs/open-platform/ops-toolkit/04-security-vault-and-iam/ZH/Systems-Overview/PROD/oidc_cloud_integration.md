---
title: "Multi-Cloud CI/CD OIDC Passwordless Authentication Guide"
description: "In automated deployment (CI/CD) workflows, OIDC (OpenID Connect) is a modern and secure mechanism. It uses short-lived JWT tokens issued temporarily by GitHub Actions so workflows can prove their identity directly to cloud providers and exchange them for cloud access permissions. This completely eliminates storing long-lived Access Keys..."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - multi-cloud
  - vault
  - security
---

# Multi-Cloud CI/CD OIDC Passwordless Authentication Guide

In automated deployment (CI/CD) workflows, OIDC (OpenID Connect) is a modern and secure mechanism. It uses short-lived JWT tokens issued temporarily by GitHub Actions so workflows can prove their identity directly to cloud providers and exchange them for cloud access permissions. This completely eliminates the leakage risk of storing long-lived `Access Key` / `Secret Key` credentials in repositories or CI environment variables.

For mainstream cloud providers that support OIDC Identity Federation, the core integration pattern is identical:
1. **On the cloud provider side**: Create an OIDC Identity Provider (pointing to `https://token.actions.githubusercontent.com`), create an authorized Role/Service Account, and configure a trust relationship allowing only specific GitHub repositories/branches to assume that role.
2. **On the GitHub Actions side**: The workflow must declare write permission for OIDC tokens — `permissions: { id-token: write, contents: read }` — and then use the provider's official Action to perform the handshake.

Below are the concrete integration approaches and configuration steps for each cloud provider supported by `iac_modules` and our infrastructure deployments:

---

## 1. AWS (Amazon Web Services)
AWS uses the IAM OIDC Identity Provider mechanism for federated authentication.

*   **AWS Configuration**:
    1. In the IAM console, add an Identity Provider of type **OpenID Connect**, set Provider URL to `https://token.actions.githubusercontent.com`, and set Audience to `sts.amazonaws.com`.
    2. Create an IAM Role and restrict its Trust Policy condition: `"StringEquals": {"token.actions.githubusercontent.com:sub": "repo:ai-workspace-infra/iac_modules:ref:refs/heads/main"}`.
*   **Workflow Action Configuration**:
    ```yaml
    permissions:
      id-token: write
      contents: read

    steps:
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::123456789012:role/my-github-actions-role
          aws-region: ap-northeast-1
    ```

---

## 2. GCP (Google Cloud Platform)
Google Cloud uses Workload Identity Federation to support OIDC.

*   **GCP Configuration**:
    1. In the GCP console, create a Workload Identity Pool and an OIDC Provider (set the Issuer URL to the GitHub token URL).
    2. Create a GCP Service Account and grant the required operational permissions (such as Compute Admin, Storage Admin).
    3. Bind the Service Account to the Identity Pool with conditions restricting assumption to requests from the designated repository and branch.
*   **Workflow Action Configuration**:
    ```yaml
    permissions:
      id-token: write
      contents: read

    steps:
      - uses: google-github-actions/auth@v2
        with:
          workload_identity_provider: 'projects/123456789/locations/global/workloadIdentityPools/my-pool/providers/my-provider'
          service_account: 'my-service-account@my-project.iam.gserviceaccount.com'
    ```

---

## 3. Azure
Azure uses Entra ID (formerly Azure AD) federated credentials to implement OIDC authentication.

*   **Azure Configuration**:
    1. In Entra ID, create an App Registration or corresponding Service Principal.
    2. Add Federated Credentials to the app registration and choose the scenario `GitHub Actions deploying Azure resources`.
    3. Enter your GitHub Organization, Repository, and Branch (for example, `main`).
    4. Grant the application's Service Principal ID the required Azure subscription permissions (such as Contributor).
*   **Workflow Action Configuration**:
    ```yaml
    permissions:
      id-token: write
      contents: read

    steps:
      - uses: azure/login@v2
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}      # 应用的 Client ID
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}      # Azure 租户 ID
          subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}
    ```

---

## 4. Alibaba Cloud
Alibaba Cloud Resource Access Management (RAM) also provides full support for OIDC Identity Providers.

*   **Alibaba Cloud Configuration**:
    1. In the RAM console, create an **OIDC Identity Provider (IdP)** using the GitHub Issuer URL (`https://token.actions.githubusercontent.com`) and Client ID (`sts.aliyuncs.com`).
    2. Create a **RAM Role** with trust type set to OIDC role, and tightly constrain the trust policy condition, e.g., `StringEquals: { "token.actions.githubusercontent.com:sub": "repo:ai-workspace-infra/iac_modules:ref:refs/heads/main" }`.
*   **Workflow Action Configuration**:
    ```yaml
    permissions:
      id-token: write
      contents: read

    steps:
      - uses: aliyun/oidc-github-actions@v1
        with:
          role-arn: 'acs:ram::1234567890123456:role/github-actions-role'
          oidc-provider-arn: 'acs:ram::1234567890123456:oidc-provider/github-actions-provider'
    ```

---

## 5. Vultr (Compensating Pattern for Non-Native Support)
> [!WARNING]
> **Vultr is a smaller cloud provider whose native API does not currently support OIDC Identity Federation.**
This means you cannot present a temporary GitHub token directly to Vultr in exchange for management permissions like you can with AWS/GCP/Azure.

For cloud providers without OIDC support, the following compensating approaches are commonly used — this is also the core reason our system reserves the underlying `vault_integration` capability:

*   **Option A (Traditional Approach)**: Store a long-lived static credential (such as `VULTR_API_KEY`) in GitHub Secrets.
*   **Option B (Advanced Federated Approach)**: Use **HashiCorp Vault** as an intermediary bridge.
    - GitHub Actions uses its OIDC token to prove its identity to your self-hosted Vault server (Vault natively supports GitHub OIDC).
    - After verification, Vault dynamically generates or issues the stored Vultr API Key to the pipeline environment.
    - This indirectly enables secure secret distribution for any cloud provider lacking native OIDC support, ensuring pipeline credentials are never persisted on disk.
