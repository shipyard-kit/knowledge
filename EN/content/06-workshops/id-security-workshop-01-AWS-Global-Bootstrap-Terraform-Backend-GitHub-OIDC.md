---
title: "Workshop 01: Hands-On AWS × GitHub OIDC One-Time Keyless Bootstrap"
description: Take the first step into multi-cloud zero trust in 30 minutes—initialize an AWS Terraform S3 Remote State Backend, configure GitHub Actions OIDC federated identity, verify a keyless Plan/Apply loop, and revoke temporary static credentials completely.
date: 2026-12-26
author: 潘海涛
cover: /content/06-workshops/assets/cover-workshop-01-aws-github-oidc.webp
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - workshop
  - multi-cloud
  - identity
  - terraform
  - zero-trust
---

## Lab Objectives and Deliverables

This workshop is Lesson 1 of implementing multi-cloud zero trust with Open Platform. By the end, you will have an AWS infrastructure automation foundation with **zero reliance on long-lived AccessKey/SecretKey pairs**:
- A versioned, encrypted, lock-protected Terraform S3 Remote State bucket;
- An AWS IAM OIDC Role bound precisely to your target GitHub repository and branch;
- A CI pipeline running keyless `terraform plan` verification through GitHub Actions.

## End-to-End Lab Flow

```mermaid
flowchart LR
  S1["Step 1: Prerequisites<br/>Confirm temporary AWS CLI session & target GitHub repo"] --> S2["Step 2: Init State Backend<br/>Create encrypted S3 bucket with delete protection"]
  S2 --> S3["Step 3: Register GitHub OIDC Provider<br/>Configure exact repo + branch Trust Policy"]
  S3 --> S4["Step 4: Test GitHub Actions<br/>Set id-token: write and verify keyless AssumeRole"]
  S4 --> S5["Step 5: Converge & Clean Up<br/>Revoke one-time bootstrap keys & verify audit logs"]
```

## Core Acceptance Checklist

| Step | Verification Action | Expected Pass Criteria |
| --- | --- | --- |
| **1. State Backend** | Check that S3 enables `SSE-S3/KMS` encryption and `Versioning` with Public Access blocked | Remote state writes succeed and historical versions can be rolled back |
| **2. Tight Trust Policy** | Inspect the IAM Role Trust Policy `sub` condition to verify exact repo and protected branch match | Unauthorized branches or external forks cannot exchange for any temporary AWS credentials |
| **3. Keyless Pipeline Run** | Remove all static `AWS_ACCESS_KEY_ID` secrets from GitHub Actions, leaving only the Role ARN | Workflow exchanges OIDC token via STS and prints `aws sts get-caller-identity` |
| **4. Zero Static Keys** | Confirm in IAM console that temporary bootstrap keys are disabled and deleted | Zero active long-lived CI AccessKeys remain in the account |

## Further Reading (Concepts & Multi-Cloud Expansion)

- [Keyless GitHub Actions Access to AWS and GCP via OIDC](/blogs/01-id-security/github-actions-oidc-aws-gcp-keyless/)
- [GCP Cloud IaC Solution: Bootstrap OIDC and Multi-Cloud Landing Zone Onboarding](/docs/open-platform/solutions/gcp-oidc-bootstrap-solution/)
- [Six-Cloud Unified IaC Pipeline: Bootstrap, Accounts, Resources, and Teardown Design](/docs/open-platform/multi-cloud-iac-unified-pipeline-design/)
