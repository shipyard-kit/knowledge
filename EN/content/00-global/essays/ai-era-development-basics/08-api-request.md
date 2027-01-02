---
title: "AI-Era Dev Fundamentals (08/10): API Contract Design & End-to-End Request Model"
description: AI can quickly generate a `GET /api/user`, yet what truly matters about an API request isn't "does it respond?"
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/00-global/assets/cover-column.webp
tags:
  - open-platform
  - architecture
---

# AI-Era Dev Fundamentals (08/10): API Contract Design & End-to-End Request Model

## WeChat / Moments

AI can quickly generate a `GET /api/user`, yet what truly matters about an API request isn't "does it respond?" It's:

**Which boundaries does it cross? What does each layer own? Can you trace failures clearly?**

One seemingly simple request may pass through:

**Browser  
→ HTTP / TLS  
→ API / BFF  
→ Go Service  
→ Redis  
→ PostgreSQL  
→ Service  
→ BFF  
→ Browser**

### Clarify 5 Things Before Asking AI to Design an API

1. **Who is the caller?** Browser, mobile app, internal service, or background job?
2. **Who enforces authentication?** Gateway, BFF, or domain service?
3. **Who owns business rules?** Never keep critical validation solely on the frontend.
4. **Who owns durable truth?** The browser must never touch the database directly.
5. **How are failures observed?** Every layer needs status codes, logs, traces, or metrics.

A crisp ownership model:

**Frontend owns experience.**  
**Services own rules.**  
**Databases own facts.**

## How to Debug Failed API Requests

Walk inward along the request path:

1. **Browser**: Was the request sent? Are URL, params, cookies, and tokens right?
2. **HTTP / TLS**: Blocked by CORS, certificates, proxy, or gateway?
3. **API / BFF**: Did routing, auth, protocol conversion, and input validation pass?
4. **Service**: Did business rules, transactions, or downstream calls fail?
5. **Cache / Database**: Cache expired or stampeded? DB timed out or row missing?
6. **Response**: Is this a transport error, HTTP error, or business error?

Don't just tell AI "fix the failed request"—hand it the full path, error logs, and expected contract.

> **API design isn't wiring the frontend straight to a database—it's crafting a verifiable, observable, controllable trust boundary.**

## Xiaohongshu (XHS)

**Title:**

> Before AI writes an API, draw every boundary the request crosses

The browser requests:

```text
/api/orders
```

AI writes the call in seconds, yet real systems are rarely:

**Browser → Database**

Instead:

Browser  
↓  
HTTP / TLS  
↓  
API Gateway / BFF  
↓  
Go Service  
↓  
Redis  
↓  
PostgreSQL  
↓  
Return payload  
↓  
BFF shapes response  
↓  
Browser Rendering

### Ask 5 Questions When AI Designs an API

1. Who is calling?
2. Who authenticates?
3. Who owns business rules?
4. Who holds final truth?
5. Where do we inspect failures?

Keep every layer's job explicit:

- **Frontend**: UX, interaction, display
- **BFF**: aggregation, protocol adaptation, auth entry
- **Domain Service**: rules, verification, transactions
- **Database**: durable facts

### Debugging API Failures

From outside in:

1. Did the browser send the request?
2. Are URL, params, cookies, and token correct?
3. Blocked by CORS, TLS, gateway, or proxy?
4. Did BFF routing and validation pass?
5. Did the domain service or DB time out?
6. Is it an HTTP error or a business error?

Especially remember:

> **Never grant the Browser direct database privileges.**

AI can fill in endpoint code, yet humans must define boundaries, permissions, and error contracts first.

## X

**Title:** AI should design API boundaries, not just generate fetch calls.

A request like `GET /api/user` may cross:

Browser → HTTP/TLS → BFF/API → Service → Cache → Database → Service → Browser

Before asking AI to design the endpoint, define:

1. Who is calling?
2. Where is authentication enforced?
3. Which layer owns business rules?
4. Which system owns durable truth?
5. How will each failure become observable?

Debug from the outside inward:

1. Browser: request, URL, params, cookies, token.
2. Transport: CORS, TLS, proxy, gateway.
3. BFF: routing, auth, validation, composition.
4. Service: business rules, transactions, dependencies.
5. Cache/database: expiry, latency, consistency, missing data.
6. Response: transport, HTTP, or business error?

**Frontend owns experience. Services own rules. Databases own durable truth.**

08/10

## LinkedIn

**Title:** Designing AI-assisted APIs around trust, ownership and observability

An API request is not merely a frontend call. It is a chain of runtime, trust and data boundaries.

A production request may cross:

Browser → HTTP/TLS → BFF/API → domain service → cache → database → response composition → browser.

When asking AI to design an endpoint, make five responsibilities explicit:

1. **Caller** — browser, mobile client, internal service or background job.
2. **Authentication** — where identity and authorization are enforced.
3. **Business rules** — which service owns validation, transactions and invariants.
4. **Durable truth** — which data store is authoritative.
5. **Observability** — how latency, errors, traces and dependency failures are recorded.

When a request fails, debug it along the actual path:

1. Verify the client request and runtime configuration.
2. Check transport, TLS, CORS, proxy and gateway behavior.
3. Check BFF routing, authentication and contract validation.
4. Check service rules, transactions and dependency calls.
5. Check cache behavior and database latency or consistency.
6. Separate transport errors, HTTP errors and business errors.

The key security principle remains simple:

> **The browser should not own database privileges.**

AI can generate the endpoint implementation, but engineers still need to define the trust boundary, ownership model, error contract and verification path.

## AI-Native Engineering Loop

```mermaid
flowchart LR
  Goal["Goal Setting & Architecture Boundaries"] --> Agents["Multi-AI Agent Collaborative Execution"]
  Agents --> Repo["Git Source of Truth & Persistent Knowledge"]
  Repo --> Gate["Automated Build & Acceptance Gates"]
```
