---
title: "Cross-Cloud Login Trace Propagation: End-to-End OTel from User Click to Database Write"
description: When a single login request traverses the browser, Cloudflare edge gateway, Console frontend, Accounts identity service, and PostgreSQL database, learn how to use W3C Trace Context for unbroken end-to-end tracing and compress cross-cloud troubleshooting from hours to minutes.
date: 2026-12-24
author: 潘海涛
cover: /content/03-observability/assets/cover-cross-cloud-login-trace.webp
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - Distributed Tracing
  - OpenTelemetry
  - Cross-Cloud Troubleshooting
  - W3C Trace Context
---
## Why "Intermittently Slow or Failing Logins" Are Among the Hardest Production Issues to Debug

In a modern multi-cloud architecture, a seemingly simple login operation often spans four or five independent components: frontend browser RUM, edge CDN/Worker, reverse proxy gateway, unified identity service (`accounts.svc.plus`), and backend database or external OAuth callback. When users report "login spinning and timing out," without a single `trace_id` running across the full chain, engineers are left piecing clues together blindly across separate cloud consoles.

## Cross-Cloud W3C Trace Context Propagation Overview

```mermaid
sequenceDiagram
  participant Browser as Browser RUM (Frontend Span)
  participant Edge as Cloudflare Worker / Edge Entrypoint
  participant Console as Web Console / BFF
  participant Accounts as Accounts SSO Service
  participant DB as PostgreSQL

  Browser->>Edge: POST /login (with traceparent)
  Edge->>Console: Forward traceparent + record edge latency
  Console->>Accounts: Initiate OIDC verification (inherit Parent Span)
  Accounts->>DB: Query user & persist session (SQL Span)
  DB-->>Accounts: Return latency & lock-wait metadata
  Accounts-->>Console: Issue token & session
  Console-->>Browser: Return response & echo Trace-ID header
```

## Four Key Details to Keep Cross-Cloud Traces Unbroken

| Hop | Common Trace Break Cause | Engineering Fix |
| --- | --- | --- |
| **Browser to Gateway** | CORS does not allow `traceparent` / `tracestate` headers | Explicitly configure CORS Allow-Headers on the gateway so frontend RUM joins backend traces |
| **Edge & Reverse Proxy** | Intermediate proxies rewrite or drop unknown headers | Standardize verification that Nginx / APISIX / Cloudflare Worker forward W3C standard headers |
| **Async Callbacks & Retries** | OAuth callbacks or webhooks detach from the original HTTP context | Attach `correlation_id` and the original `trace_id` in callback state or structured logs |
| **Slow Request Diagnosis** | Knowing an endpoint is slow without knowing if it's network, TLS, or SQL | Split child spans at key boundaries to separate edge connection, external IdP, and database query time |

## Further Reading (Observability Series & Reference Docs)

- [OpenTelemetry + Vector Observability Data Pipeline Whitepaper](/docs/whitepapers/observability-data-ingestion-archiving-whitepaper/)
- [AI Agent Observability: Token Costs, Tool Calls, and the Read-Only Observability MCP Loop](/blogs/03-observability/ai-agent-observability-readonly-mcp/)
- [Accounts Service Overview](/docs/02-accounts/overview/)
