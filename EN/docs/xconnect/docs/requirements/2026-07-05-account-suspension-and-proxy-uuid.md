---
title: Next-Version Account Suspension and Proxy UUID Management Requirements
description: 'Requirements plan for account suspension and proxy UUID management in the next version. The current release does not implement code or database changes.'
entity: xconnect
doc_type: reference
lang: en
status: published
date: 2026-07-05
category: reference
tags:
- xconnect
- security
- architecture
---

# Next-Version Account Suspension and Proxy UUID Management Requirements

> Status: Requirements planning — no code or database changes in the current release  
> Date: 2026-07-05

## 1. Objective

The next release closes the loop on account suspension, payment reactivation, and proxy UUID management: suspending a user immediately terminates their proxy capability while preserving login and renewal access; restoring payment reactivates the service. Root is allowed to safely self-reset its own proxy UUID, while remaining protected against actions by other administrators.

## 2. Root Self-Service Proxy UUID Reset

### 2.1 Permission Rules

- Only root may reset its own `users.proxy_uuid`.
- Other administrators and operators must not reset root's `proxy_uuid`.
- Root remains protected from being suspended, deleted, or having its role modified by any other account.
- This feature must never modify the account primary key `users.uuid`.

### 2.2 Reset Behavior

1. Generate and save a new `proxy_uuid`.
2. Stop syncing the old UUID to nodes.
3. Remove the old UUID from the configuration of all synced nodes.
4. Apply node configurations and immediately disconnect any existing VLESS connections using the old UUID.
5. Sync the new UUID to target nodes.
6. The new UUID becomes usable only after nodes confirm successful application.

### 2.3 Security and Auditing

- The reset operation must require secondary confirmation.
- Audit records must capture the actor, account UUID, old proxy UUID, new proxy UUID, timestamp, and per-node sync results.
- Non-root attempts targeting root must continue to return `root_protected`.
- If any node fails, the UI must display the failed node(s) and a retryable state — never falsely report full success.

## 3. User Suspension

### 3.1 Trigger Conditions

- Manual suspension by an administrator.
- Overdue balance or expired subscription.
- Other explicit risk-control or operational policy triggers.

### 3.2 Post-Suspension User Experience

- Users can still sign in to the console.
- Users can view account status, suspension reason, overdue balance, and the renewal entry point.
- All business features are suspended except sign-in, sign-out, viewing essential account info, and renewal.
- Management pages must explicitly display "Suspended" — never fall back to "Active" when a status field is missing from an API response.

### 3.3 Post-Suspension Proxy Behavior

1. Update the account status to suspended.
2. Stop syncing the user's `proxy_uuid` to all nodes.
3. Remove the UUID from every synced node's configuration.
4. Apply node configurations and immediately disconnect established VLESS connections using that UUID.
5. Block new connections using that UUID.
6. Record the deletion, apply, and disconnect result for each node.

Suspension cannot stop at updating the database flag; the accounts service, config sync, node configs, and live connections must form a complete closed loop.

## 4. Repurchase and Reactivation

Once the payment platform confirms successful repayment:

1. Transition the account to a reactivating state.
2. Preserve and reuse the original `proxy_uuid` — do not generate a new UUID by default.
3. Re-sync that UUID to all valid target nodes.
4. Wait for node configurations to apply successfully.
5. Only after all required nodes succeed, restore the account to active and re-enable business features.
6. If sync fails, keep proxy access disabled, display the failure reason, and allow retry.

Only when the original UUID has been explicitly reset, revoked, or flagged as a security risk should reactivation generate a new UUID.

## 5. Proposed State Model

| State | Login & Renewal | Business Features | Node UUID | VLESS Connections |
| --- | --- | --- | --- | --- |
| `active` | Allowed | Allowed | Synced | Allowed |
| `suspended` | Allowed | Suspended | Removed | Blocked |
| `reactivating` | Allowed | Suspended | Syncing | Blocked |
| `sync_failed` | Allowed | Suspended | Incomplete or failed | Blocked |
| `revoked` | Allowed | Depends on account status | Old UUID removed | Old UUID permanently blocked |

## 6. Acceptance Criteria

- After suspension, both the database and admin UI display the correct suspended state.
- Suspended users can still sign in, view the suspension reason, and complete renewal.
- Suspended users cannot access other business features.
- After suspension, no target node contains the user's UUID.
- VLESS connections established prior to suspension are promptly disconnected and cannot keep transmitting.
- A suspended UUID cannot establish new connections.
- Payment confirmation automatically starts the reactivation sync workflow.
- Proxy access is never re-enabled before required nodes finish syncing.
- After reactivation succeeds, the original UUID is preserved and can establish new connections.
- Root can reset its own `proxy_uuid` without altering `users.uuid`.
- Attempts by other administrators to reset, suspend, delete, or change root's role are all rejected.
- UUID resets, suspensions, node removals, disconnects, reactivations, and sync outcomes are all audited.

## 7. Out of Scope for This Version

- No changes to existing APIs, database schemas, or node configs in the current release.
- Does not modify the account primary key `users.uuid`.
- Does not substitute account deletion for suspension.
- Does not force suspended users to sign out; sign-in is retained so users can inspect status and renew.
