---
title: Team Proxy Node Enrollment, Assignment, and Approval
description: Team nodes authenticate with the existing shared deployment credential and declare resourceClass=team to register with the control plane. teamId is optional; when provided it only represents a suggested team. The shared credential authenticates deployment identity and does not automatically grant team user access.
entity: xconnect
doc_type: reference
lang: en
status: published
tags:
  - xconnect
  - architecture
---

# Team Proxy Node Enrollment, Assignment, and Approval

## Behavior

After authenticating with the existing shared deployment credential and declaring `resourceClass=team`, a Team node can register itself with the control plane. `teamId` may be empty; when supplied, it serves only as a suggested team. The shared credential authenticates deployment identity and does not automatically grant access to any team's users.

Administrators view node ID, online status, region, suggested team, approval status, and actual assignment in the Team Node Assignment list below the regional entry page. A Root administrator selects an existing team, enters a reason, and executes approve, reject, or revoke. Read permissions and assignment write permissions are separated; actions and authorization updates are audited within the same database transaction, using version conditions to prevent concurrent overwrites.

- `pending`: Awaiting assignment; no users are pushed.
- `approved`: Pushes only active members of the administrator-assigned team.
- `rejected` / `revoked`: Pushes an empty user snapshot to purge existing authorizations.

Administrator assignments override node suggestions. Repeated heartbeats never overwrite an approve, reject, or revoke decision. Changing a node's team requires revoking it first and waiting until the node reports the current empty config version, zero users, successful sync timestamp, and healthy status before assigning a new team. Client entry points stay closed until the node applies the currently approved version. Fallback to public nodes is forbidden. Legacy dedicated per-team credentials with strict binding remain compatible.

Node type is independent of the VLESS transport path; the default path remains `/split`.

## APIs and Rollout Order

Accounts adds `GET/PUT /api/auth/admin/agents/team-enrollments`; Console calls it through the existing session proxy. New table `team_agent_enrollments` is introduced by forward migration `2026102002`, updating both clean-DB and full business snapshot contracts in lockstep. When recovery authorization storage is unreadable, managed node authorization dispatch is disallowed.

Rollout order: review and apply DB migration → Edge Agent → Accounts → Console. Knowledge provides the build-time Chinese and English admin copy. These changes represent local implementation and verification only—not production rollout, live node registration, or end-to-end connection acceptance.

## Local Verification

- Accounts: API, Store, Agent Registry, DB migration, and raw SQL contract tests.
- Isolated PostgreSQL 17: idempotent enrollment, persistent admin decisions, rejection of stale concurrent versions, and rollback of authorization updates on audit failure.
- API integration: empty `teamId` enrollment, admin visibility, admin override of suggestion, team user isolation, revoke clearing, prohibition of public-scope fallback, and waiting for revocation confirmation before reassignment.
- Edge Agent: accepts pending empty config and actual admin assignment; rejects pending payloads carrying users, unknown statuses, and approved responses missing a team; config, sync, and Xray tests.
- Console: approval request includes version and reason, no auto-retry on conflict, revoke omits suggested ownership, error rendering, plus typecheck, lint, and Webpack production build.

UAT still needs to verify page-level approval flows and live connection termination on real nodes; the pre-existing 403 on `18.183.166.215` must be re-verified after the control plane and Agent are officially released and cannot be substituted with local tests.

## V4 Verification Checklist (Not Yet Executed)

1. Record the final `main` commits of all four repositories and the corresponding prebuilt image references; images must use full commit SHAs, and acceptance checks must confirm runtime reporting matches those images.
2. Execute forward migration `2026102002` against the explicitly selected V4 database and confirm `team_agent_enrollments` exists; do not recreate the existing database.
3. Upgrade V4 Team Agent, Accounts, and Console. The Console build must include this Knowledge copy revision; record the actual image or binary version for each release.
4. Register `resourceClass=team` using the V4 node and V4 Accounts endpoint—test both omitting `teamId` and providing a suggested `teamId`; the admin UI must show pending nodes with empty user snapshots.
5. Have an administrator assign a different team than suggested; after approval, only members of the actually assigned team sync. Non-root accounts must not be able to assign.
6. Verify consistency across user node list, full config, subscription, and Agent authorization; when unapproved or degraded, never fall back to public nodes, and keep the VLESS path at `/split`.
7. After revocation, confirm both Xray transport targets remove old users and close existing connections; do not reassign a team until the current empty config version is acknowledged.
8. Verify compatibility with public `shared`/`free`/`plus`/`pro` nodes and legacy dedicated team credentials, and retain approval audits, node applied versions, and real connection evidence.

V4 verification targets only the V4 control plane and test nodes; local test results do not substitute for environment acceptance, and this merge does not constitute a production deployment.
