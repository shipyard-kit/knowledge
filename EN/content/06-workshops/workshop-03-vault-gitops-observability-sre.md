---
title: "Workshop 03: Hands-On Vault + GitOps + Closed-Loop Observability SRE"
description: Connect credential security, declarative continuous delivery, and end-to-end observability into one production line—practice Vault dynamic injection, controlled GitOps rollouts, Vector + VictoriaMetrics dashboards, and 5-minute automated rollbacks.
date: 2026-12-24
author: 潘海涛
cover: /content/06-workshops/assets/cover-workshop-03-vault-gitops-sre.webp
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - workshop
  - vault
  - gitops
  - observability
  - sre
---
## Lab Goal: Close the "Secure Release → Live Observability → Fast Rollback" Loop

Installing individual tools is easy; what truly determines production stability is **whether those tools form a closed loop**. Building on the first two workshops, this lab links HashiCorp Vault, Argo CD/GitOps, and VictoriaMetrics/VictoriaLogs to walk through a complete SRE loop from config change and fault injection to alert firing and one-click rollback.

## End-to-End SRE Lab Loop

```mermaid
sequenceDiagram
  participant Dev as Engineer (Git PR)
  participant Vault as Vault KV v2 + ESO
  participant GitOps as Argo CD / GitOps Controller
  participant App as k3s Workload
  participant Obs as Vector + VictoriaMetrics / Logs

  Dev->>Vault: Update controlled-environment secret version
  Dev->>GitOps: Merge config / image version PR
  GitOps->>App: Trigger rolling update & mount latest Secret
  App->>Obs: Report pre/post-release metrics, error logs & traces
  Obs-->>Dev: Fault injection triggers alert & root-cause lookup
  Dev->>GitOps: Run git revert to verify minute-level lossless rollback
```

## Four Practical Acceptance Drills

| Drill Step | Action | Pass Criteria |
| --- | --- | --- |
| **1. Zero-plaintext injection** | Keep zero plaintext secrets in Git; sync Secrets from Vault KV via ESO | Pod boots and reads config with zero sensitive credentials in Git history |
| **2. GitOps drift self-healing** | Manually change a non-critical replica count inside the cluster and observe controller behavior | GitOps detects drift and restores the declared Git state within 3 minutes |
| **3. Observability & redaction** | Send a request carrying a mock token to the test endpoint | Logs appear in VictoriaLogs by `trace_id` with the token automatically redacted by the pipeline |
| **4. Fault rollback drill** | Deploy an image intentionally returning 500 errors and perform rollback | Alert fires as expected; error rate drops to zero within 2 minutes after rollback |

## Further Reading (Architecture Docs & Series)

- [Common Vault Workload Identity Contract](/docs/open-platform/platform-delivery/vault-workload-identity-contract/)
- [OpenTelemetry + Vector Observability Data Pipeline Whitepaper](/docs/whitepapers/observability-data-ingestion-archiving-whitepaper/)
- [XConnect + Vault Migration, Deployment, Scaling, and Rollback Runbook](/docs/xconnect/vault-migration-runbook/)
- [Self-Hosting a Cost-Effective Observability Stack: VictoriaMetrics + VictoriaLogs in Practice](/blogs/03-observability/observability-server-core/)
