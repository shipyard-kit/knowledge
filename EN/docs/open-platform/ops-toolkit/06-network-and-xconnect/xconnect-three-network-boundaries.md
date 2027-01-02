---
title: "XConnect Zero Three-Network Boundaries"
description: "XConnect Zero, Gateway, and One no longer mix the security management network, UAT, and PROD into a single network. Each of the three networks has its own independent network ID, CIDR, Gateway identity, Vault records, and lifecycle."
entity: xconnect
doc_type: reference
lang: en
status: published
tags:
  - xconnect-zero
  - networking
  - open-platform
---

# XConnect Zero Three-Network Boundaries

## Goal

XConnect Zero, Gateway, and One no longer mix the security management network, UAT, and PROD into a single network. Each of the three networks has its own independent network ID, CIDR, Gateway identity, Vault records, and lifecycle.

| Network | Gateway | Planned CIDR | Lifecycle | Purpose |
| --- | --- | --- | --- | --- |
| `net_security_vault` | Security-managed `vault-prod-0` | `10.79.0.0/24` | Persistent | Primary Vault node, controlled operations, and security management channel |
| `net_uat` | Ulighthost `tw-01` / `tw-xconnect.svc.plus` | Dedicated CIDR declared for UAT (currently `10.77.0.0/24`) | UAT | Zero-trust links for UAT `10.79.0.7`, Agent Proxy, and TW/PH existing nodes |
| `net_prod_dedicated` | Dedicated PROD Gateway node | Planned `10.81.0.0/24` | Persistent | PROD Gateway/One and production nodes; does not reuse UAT or `vault-prod-0` |

`10.79.0.0/24` belongs strictly to the security management network; `10.79.0.7` is the UAT existing-selfhost target address, which does not mean UAT nodes or UAT state belong in the security management network. The dedicated PROD Gateway node will be created via an independent IaC declaration and must not replace `vault-prod-0` until acceptance is complete.

## Repository Responsibilities

- GitOps: network IDs, CIDRs, Gateway/One roles, public entry points, lifecycles, non-sensitive Vault record paths, and node ownership.
- Vault: Zero service tokens, VLESS IDs, Gateway/One SSH private keys, sudo passwords, TLS private keys, and Observability credentials.
- `platform-ops-toolkit`: dispatches workflows, Vault JWT roles, approvals, and read-only verification per environment and network profile; must never write secrets into dispatch inputs, Terraform state, or CMDB.
- Ansible Playbooks: install and configure Gateway/One, join specified networks, configure Caddy, monitoring probes, and handshake/private-network connectivity verification.
- `iac_modules`: manages only cloud resources declared as Terraform. The dedicated PROD Gateway node requires an independent namespace/state; existing `vault-prod-0` and UAT TW Gateway must not be adopted by Terraform.

## Runtime Constraints

1. UAT `target_domains=all` prepares Terraform resources first, then invokes the GitOps-declared `net_uat` Gateway/One gate; only after success do Playbooks run against `10.79.0.7`, TW/PH, and regional Agent Proxies.
2. `net_security_vault` is maintained exclusively by security management/platform network workflows; business releases must never call its cleanup or modify its Gateway.
3. PROD uses a separate `net_prod_dedicated` workflow and state; `prod/ulighthost-xconnect/tw-xconnect.svc.plus` must not be used as a substitute record for the PROD Gateway.
4. Every run summary must output `network_id`, CIDR, Gateway record path, One record path, Gateway/One verification results, and rollback boundary — without printing credential values.

## Migration Order

First merge the three-network catalog and the `xconnect_network` block of the UAT matrix in GitOps; next merge the Toolkit scheduler that passes `network_id`/record keys from declarations; finally add the dedicated PROD Gateway resource in `iac_modules`. Until the real hostname, public key, and Vault record for the PROD Gateway exist, only `plan` may run — PROD `apply` is prohibited.
