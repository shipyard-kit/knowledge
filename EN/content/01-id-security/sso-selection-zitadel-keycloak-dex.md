---
title: "Cloud-Neutral SSO Selection and Implementation: Engineering Comparison of ZITADEL, Keycloak, and Dex"
description: How should you choose the right open-source identity component for self-hosted and multi-product platforms? This article compares ZITADEL, Keycloak, and Dex across protocol support, resource footprint, multi-tenancy, and operational complexity, sharing lessons from accounts.svc.plus.
date: 2026-12-23
author: 潘海涛
cover: /content/01-id-security/assets/cover-sso-zitadel-keycloak-dex.webp
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - SSO
  - OIDC
  - ZITADEL
  - Keycloak
  - Dex
---
## Why Does a Multi-Product Matrix Need a Unified SSO Control Plane?

When a product line expands from a single web app to a console, desktop client (XWorkmate), mobile app (XConnect), and documentation/knowledge hub, letting each product maintain its own user table—or relying on a single third-party OAuth provider—quickly leads to fragmented sessions across clients, inconsistent subscription entitlement checks, and regional network accessibility issues.

For that reason, XWorkTech's account architecture designates our own unified identity service (`accounts.svc.plus`) as the default SSO entry point, while carefully evaluating three major cloud-native open-source identity projects on the infrastructure side: **ZITADEL**, **Keycloak**, and **Dex**.

## Engineering Comparison of Three Open-Source Identity Solutions

| Evaluation Dimension | Dex | ZITADEL | Keycloak |
| --- | --- | --- | --- |
| **Core positioning** | Lightweight OIDC identity proxy / federation connector | Modern cloud-native multi-tenant IAM (written in Go) | Full-featured enterprise IAM (Java / Quarkus) |
| **User store** | Does not manage full user lifecycle; relies on upstream IdP | Built-in users, organizations, Passkeys, and event-sourced audit log | Built-in user directory, federation, and fine-grained authorization |
| **Memory & resource footprint** | Very low (tens of MB), ideal for lightweight 2C4G clusters | Low (single Go binary, suited for small-to-medium self-hosted teams) | High (JVM foundation; requires substantial memory and GC tuning) |
| **Best fit** | Unified proxy login for Kubernetes / Argo CD / Grafana | Modern multi-tenant SaaS and self-hosted platforms | Strict compliance and complex legacy SAML/LDAP integrations |

## Unified SSO and Product Matrix Integration Architecture

```mermaid
flowchart LR
  subgraph Clients["Multi-Client Applications"]
    Web["Web Console / Portal"]
    Desk["XWorkmate Desktop (PKCE)"]
    Mob["XConnect Mobile (App SSO)"]
    Ops["Grafana / Argo CD / QMD Hub"]
  end

  subgraph SSO["Unified Identity & Entitlement Center (accounts.svc.plus)"]
    OIDC["OIDC / OAuth2 Authorization Endpoint"]
    Session["Unified Session & Refresh Token Rotation"]
    Billing["Subscription Entitlements & Tenant Role Binding"]
  end

  Web --> OIDC
  Desk --> OIDC
  Mob --> OIDC
  Ops --> OIDC
  OIDC --> Session
  Session --> Billing
```

## Selection and Implementation Recommendations

1. **Prefer Dex or direct integration with your own OIDC provider for lightweight internal ops tools**: Avoid taking on heavy operational overhead just to add login to Argo CD or Grafana.
2. **Tightly align end-user SaaS accounts with subscription entitlements**: Consolidate user identity, tenant roles, and Stripe/Apple IAP subscription state inside a unified account service, using standard Authorization Code + PKCE across clients.
3. **Default to self-owned SSO and keep third-party login supplemental**: Ensure account sovereignty and cross-region reachability are never blocked by fluctuations in a single external OAuth provider.

## Further Reading (Account & Identity Docs)

- [Accounts Identity Service Overview](/docs/02-accounts/overview/)
- [Multi-Cloud IAM, Vault, and Shared CMDB Security Whitepaper](/docs/whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper/)
- [Stripe Multi-Entity Hybrid Architecture and Migration Guide](/docs/reference/stripe-multi-entity-architecture/)
