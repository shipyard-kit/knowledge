---
title: "QMD Hub Login: `qmd login` Unified Authentication Guide"
description: "Baseline: QMD Monolithic Runtime and Distributed Asynchronous Sync Architecture Spec (ai-workspace-services/knowledge#400), Mode 2 (Hub-Spoke) / Mode 4 (Enterprise Persistent Storage). Implementation: ai-workspace-lab/qmd#13 (CLI), ai-workspace-infra/playbooks#1026 (Hub whoami endpoint)."
entity: open-platform
doc_type: guide
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# QMD Hub Login: `qmd login` Unified Authentication Guide

> Baseline: [QMD Monolithic Runtime and Distributed Asynchronous Sync Architecture Spec](qmd-monolithic-distributed-async-sync-spec.md) (ai-workspace-services/knowledge#400), Mode 2 (Hub-Spoke) / Mode 4 (Enterprise Persistent Storage).
> Implementation: ai-workspace-lab/qmd#13 (CLI), ai-workspace-infra/playbooks#1026 (Hub `whoami` endpoint). For deployment context, see [QMD Hub-Spoke Deployment Receipt (2026-11-14)](../../../../internal/ops/platform-delivery/architecture/QMD-Hub-Spoke部署回执-20261114.md).

## 1. Purpose

`qmd login` lets any Spoke (personal desktop, VPS, Agent node) sign in to a QMD Hub using the **unified accounts.svc.plus account**:

- Official Hub: `https://qmd.svc.plus` (default);
- Custom Hub: any https domain (`--hub qmd.example.com`).

The authentication model matches `desktop.svc.plus` (ai-desktop-lab/xworkmate-remote-desktop): humans use an accounts session (`Authorization: Bearer <session>`, verified by the Hub via `GET {accounts}/api/auth/session` with role enforcement—the official Hub allows `admin` only); machines use the Hub's sync token.

## 2. Command Quick Reference

| Scenario | Command |
|---|---|
| Interactive login (default Hub) | `qmd login` → prompts sequentially for account, password (hidden input), and TOTP if MFA is enabled |
| Custom-domain Hub | `qmd login --hub qmd.example.com` |
| Non-interactive all-in-one (recommended) | `qmd login --email me@example.com --password-stdin --mfa-code 123456 < ~/.secrets/pw` |
| Non-interactive (env vars) | `QMD_EMAIL=… QMD_PASSWORD=… QMD_MFA_CODE=… qmd login` |
| Machine token | `qmd login --token-stdin < /etc/qmd/hub-token`, or `QMD_HUB_TOKEN=… qmd login` |
| Inspect identity | `qmd whoami [--json]`, equivalent to `qmd login status` / `qmd login --status` |
| Logout | `qmd logout` (also revokes the accounts session), `qmd logout --all`, `--keep-session` removes local state only |

Exit codes: `0` success; `1` auth/network failure; `2` missing input; `3` account requires MFA but non-interactive mode did not provide `--mfa-code`/`--totp`/`QMD_MFA_CODE` (never prompts a second time).

## 3. Flow

1. Resolve Hub: `--hub` > `QMD_HUB_URL` > `hub.url` in `index.yml` > last login > `https://qmd.svc.plus`; only https is allowed (localhost excepted).
2. Resolve accounts service: `--accounts-url` > `QMD_ACCOUNTS_URL` > `index.yml hub.accounts_url` > saved profile > `accounts_url` in Hub 401 response body > `https://accounts.svc.plus`.
3. Call public accounts endpoints (no modifications to accounts):
   - `POST /api/auth/login` `{identifier, password[, totpCode]}`; non-interactive mode submits TOTP together to complete login + MFA in a single call;
   - Interactive mode prompts for TOTP when receiving `mfaRequired`, then calls `POST /api/auth/mfa/verify` `{mfa_ticket, code, method: totp}`.
4. Call Hub `GET /api/v1/auth/whoami` (legacy Hub falls back to `GET /`) with the session token so the Hub enforces role policy; if rejected (403), immediately revoke via `DELETE /api/auth/session` without writing to disk.
5. Persist by Hub domain to `~/.config/qmd/credentials.json` (0600, directory 0700, overridable via `QMD_CREDENTIALS_FILE`). No output ever prints tokens or passwords.

> Why password + TOTP instead of browser/device code: accounts.svc.plus does not currently expose a device-code endpoint, and OAuth callback `frontend_url` only accepts registered tenant domains (no loopback callback). The CLI therefore uses the same public endpoints as the xworkmate-remote-desktop login proxy; passwords are accepted only via hidden input or stdin, and passing plaintext in arguments is discouraged. Accounts bound only to GitHub/Google without a password cannot use interactive login yet and can use a machine token instead.

## 4. Hub-Side Contract (`qmd-hub-syncd`)

- `GET /api/v1/auth/whoami` (alias `/api/v1/sync/whoami`): returns `{service, identity:{method, email, name, roles}, accounts_url}` when authenticated;
- Unauthenticated: 401 with JSON body containing `login_url` and `accounts_url`; **no new anonymous paths added**, and Traefik forwardAuth still covers every path on `qmd.svc.plus`;
- Sync token channel is unchanged; `qmd-spoke-sync` falls back to reading the profile saved by `qmd login` when `QMD_HUB_TOKEN_FILE` is not configured.

## 5. Self-Test

```sh
qmd login                    # Use a svc.plus account with the admin role; enter TOTP if MFA is enabled
qmd whoami                   # Expected: Identity: <email> [admin], Method: accounts_session
qmd logout
# When DNS has not propagated yet, pin resolution (TLS still verifies against the real domain):
QMD_HUB_RESOLVE=qmd.svc.plus:443:5.189.172.69 qmd whoami
```

## 6. Verification Receipt (2026-11-14)

- Unit tests `test/hub-login.test.ts` (15 cases): interactive/non-interactive × with/without MFA, exit 3 on missing MFA code, exit 2 on missing password, wrong password/TOTP, Hub 403 revocation, machine token, multi-Hub profiles, and logout revocation.
- Live check: on the box, `qmd login --token-stdin` against `https://qmd.svc.plus` (pinned to 5.189.172.69) identified as `static_token`; forged tokens returned 401. Live interactive login with a real account remains for user self-test.

## 7. Merge and Redeployment Receipt (2026-11-14 20:36–20:50, UTC+8)

**Merged (squash)**: ai-workspace-lab/qmd#13 → `f626412`; ai-workspace-infra/playbooks#1026 → `58f890f`; this repo #415 → `9e89190`.

**Hub (`sit-k3s-v6`, 5.189.172.69)**: `deploy_qmd_hub.yml` from playbooks main `58f890f`, `-e qmd_hub_version=f626412` (one-off temporary inventory).

| Run | ok | changed | failed | Notes |
|---|---|---|---|---|
| `--check --diff` | 33 | 2 | 0 | Expected changes: QMD source checkout, syncd script |
| Live apply | 56 | 5 | 0 | checkout, build, script, restart syncd, restart qmd-hub; new whoami check passed |
| Second run | 53 | 0 | 0 | Idempotent |

**Spoke (Grok Bot box `~/qmd-spoke`)**: `deploy_qmd_standalone.yml`, `-e qmd_standalone_version=f626412`; check `ok=17 changed=3`, apply `ok=20 changed=4`, second run `ok=19 changed=1`. The remaining 1 change is `config/index.yml`: `qmd update` rewrites the config into an equivalent format (adding `models`, stripping comments and quotes), so the template rewrites it on every run. That behavior predates this change and is left as a follow-up item.

**Verification (via Traefik `https://qmd.svc.plus`, pinned locally on the Hub, TLS verify 0)**:

- Unauthenticated: `/`, `/api/v1/auth/whoami`, `/api/v1/sync/whoami`, `/api/v1/sync/{health,auth,changes,events}`, `/mcp`, and `/random` all returned 401; the 401 JSON body includes `login_url` and `accounts_url`. Forged Bearer tokens and forged `xc_session` values also returned 401.
- Sync token: `/api/v1/auth/whoami` returned 200 with `identity.method=static_token`; `/api/v1/sync/whoami` and `/health` also returned 200.
- `qmd` on box (`f626412`): both `qmd login --token-stdin` and `qmd whoami --json` identified as `static_token`; `--non-interactive` without a password exited with code 2.
- Bidirectional `sync.sh` (transport `https`): push sent 6 files with `hub_fence=741`; pull retrieved 1 Hub note (fence 734→741). Hub notes are searchable on the box and box notes are searchable on the Hub.
- Version pin: playbooks default is still `917637d`; ai-workspace-infra/playbooks#1027 was opened to bump it to `f626412` (pending approval).
