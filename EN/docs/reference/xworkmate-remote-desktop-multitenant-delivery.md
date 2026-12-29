---
title: XWorkMate Remote Desktop Multi-Tenant Delivery and AI Gateway Archive Record
description: Documents the pure-systemd topology of xworkmate-remote-desktop.svc.plus, JuiceFS R2, litellm-rs, 5 forked DSH plugins, Vault KV v2 No Claude policy, Portal Admin plugin, and end-to-end acceptance evidence.
entity: xworkmate
doc_type: reference
lang: en
slug: xworkmate-remote-desktop-multitenant-delivery
status: published-baseline
updated: 2026-12-27
date: 2026-12-27
category: reference
tags:
  - xworkmate
  - xworkmate-remote-desktop
  - ai-gateway
  - litellm-rs
  - juicefs
  - cloudflare-r2
  - fluxgate
  - dsh
  - vault
  - no-claude
  - multi-tenant
  - sso
---

# XWorkMate Remote Desktop Multi-Tenant Delivery and AI Gateway Archive Record

This reference document archives the authoritative implementation status, topology boundaries, Vault contracts, Portal admin merge outcomes, end-to-end verification evidence, and remaining action items for the `xworkmate-remote-desktop.svc.plus` multi-tenant delivery. **It contains no plaintext passwords, tokens, cookies, or secret values.**

> Reference architecture baseline: `497c33a1-9137-4613-b8d9-aa758427cc3d` (strict frontend page kernel, declarative plugin registry, RSC and `route.ts` export boundaries).

## 1. Host Topology (Pure systemd, Zero Docker)

- **Host**: `xworkmate-remote-desktop` (`asia-northeast1-a`, GCP `e2-medium` 2C/4G/20G SSD + 4G Swap, Ubuntu 24.04, Node 24)
- **Domain and Boundary**: `xworkmate-remote-desktop.svc.plus` (Cloudflare DNS-Only `proxied: false`, only TCP `22/80/443` exposed, no custom UDP port range)
- **Prohibited Components**: No Docker, no containerd, no Caddy, no MausBot, no OpenClaw; all backend services bind strictly to `127.0.0.1`.

| systemd Service | Listen/Mount | Description |
| --- | --- | --- |
| `fluxgate.service` | `:80` / `:443` | Fluxgate `v0.2.2` (HTTP `308` redirect to HTTPS, Certbot standalone HTTP-01 auto-renewal hook, `30` explicit `@ai_desktop` allowlisted routes, blocks `/acp-server/*` with `410`) |
| `xworkmate-bridge.service` | `127.0.0.1:8787` | `xworkmate-bridge` `runtime-0922129732f7` (`BRIDGE_ACCOUNTS_SERVICE_TOKEN` synced from Vault `kv/prod/accounts/runtime#INTERNAL_SERVICE_TOKEN`) |
| `xworkmate-xvfb.service` | `:1` (`1280x720x24`) | Xvfb + Openbox lightweight virtual desktop session |
| `xworkmate-remote-desktop.service` | `127.0.0.1:8090` | Pure Go (`CGO_ENABLED=0`) binary, fixed token leak in `/auth/status` and added auth to `/auth/me` and `/account/devices` (`d415c1e`); `XRD_LOGIN_URL` points to `xworkmate.svc.plus/login?redirect=%2Fai-workspace` |
| `xworkmate-web.service` | `127.0.0.1:3000` | DSH `0.4.0-rc.1` / `distro v1.2.7`, non-root `xworkmate-web`, with Reverse SSO (unauthenticated `HEAD /` returns `302` to `xworkmate.svc.plus/login`) |
| `xworkmate-juicefs.service` | `/mnt/xworkmate` | JuiceFS `v1.4.2` + Cloudflare R2 object storage + `/dev/shm` RAM cache |
| `litellm-rs.service` | `127.0.0.1:4000` | `shipyard-products/litellm-rs` (`main@3ed0d08`), measured at approximately `10.5 MiB RSS` |

## 2. `litellm-rs`, 5 Forked DSH Plugins, and Reverse SSO

- **Gateway Repository**: `shipyard-products/litellm-rs` (`main@3ed0d08`)
- **5 Forked DSH Multi-Tenant Quota Plugins (all merged to default branch)**:
  - `shipyard-products/dsh-litellm-panel`: [`#1`](https://github.com/shipyard-products/dsh-litellm-panel/pull/1) (`49c8befcf357dd4c6c3e5c5f88c10ecaa93bd1e7`)
  - `shipyard-products/dsh-isolated-workspaces`: [`#1`](https://github.com/shipyard-products/dsh-isolated-workspaces/pull/1) (`24c03f1be1f3378397cfa40b13d17d6399f8c8e8`)
  - `shipyard-products/dsh-daily-backup`: [`#1`](https://github.com/shipyard-products/dsh-daily-backup/pull/1) (`35992564972c08a75fe3fb80a49d03b2825e09a0`)
  - `shipyard-products/dsh-butler-memory`: [`#1`](https://github.com/shipyard-products/dsh-butler-memory/pull/1) (`7fa5e391b153b5b29cc550943df23235f6889183`)
  - `shipyard-products/dsh-mcp-manager`: [`#1`](https://github.com/shipyard-products/dsh-mcp-manager/pull/1) (`dd802ec8a65ae6eff1d72121aaf27eff16305e10`)
- **Reverse SSO Local Commit (`xworkmate-app` `feat/dsh-0.4.0-rc.1`, not yet pushed)**:
  - Commit `6dd8b42d`: `feat(dsh-xworkmate-account): add accounts.svc.plus reverse SSO middleware for remote web hosts` (touches only `reverse-sso.ts`, `src/index.ts`, and `tests/reverse-sso.test.ts`).

## 3. Vault KV v2 Contract and No Claude Policy

- **Secret Paths (`max_versions=10`)**:
  - `kv/prod/services/ai-gateway/runtime/litellm-rs`
  - `kv/prod/services/ai-gateway/providers/google-aistudio`
  - `kv/prod/services/ai-gateway/providers/openai`
  - `kv/prod/services/ai-gateway/providers/deepseek`
- **Least-Privilege Policies**: Defines 3 least-privilege Vault ACL policies (detailed spec merged in [`gitops#1339`](https://github.com/shipyard-platform/gitops/pull/1339)).
- **Strict No Claude Policy (verified on live host)**:
  - `kv/prod/services/ai-gateway/providers/aws-bedrock-claude` has been deleted; `vault kv list` shows only `deepseek`, `google-aistudio`, and `openai`.
  - Vault ACL explicitly sets `deny` on both `providers/anthropic` and `providers/aws-bedrock-claude`.
  - In `xworkmate-web` `/opt/xworkmate/web/dsh-home/profiles/xworkmate-distro/cordis.patch.yml`, `subagent-claude-code` is set to `disabled: true`.
  - `/etc/xworkmate/litellm-rs-upstreams.yaml` has `0` upstream entries matching `claude` / `anthropic` / `bedrock` (currently only `google-aistudio` is enabled).

## 4. Portal Admin Plugin Final Merge Status

- **Capability Manifest**: [`shipyard-kit/.github#94`](https://github.com/shipyard-kit/.github/pull/94) (`49d92c88b7666c22eec47f63175fc52e57b1450f`) registers `ops-ai-gateway` under `portal.builtin.user_center` in `capabilities/modules.yaml` (`/panel/ops/ai-gateway`, `roles: [admin, operator]`, `sidebar: { section: admin, order: 19 }`).
- **Portal Admin Plugin**: [`shipyard-kit/portal#710`](https://github.com/shipyard-kit/portal/pull/710) (`7fff9d1f8dd8c6f056f25a8a240f4eb62334aa3e`) is declaratively registered via `user-center/plugins/ops.ts` (`order: 19`) without modifying `PanelSidebarContent.tsx` or `loader.ts`.
- **Key Boundary Constraint**: The BFF route lives at **`/api/ops/ai-gateway`** (**not** `/api/admin/ai-gateway`, complying with the Edge Gateway boundary test `admin-api-boundary.test.ts`).

## 5. End-to-End Acceptance Evidence (2026-12-27)

- **JuiceFS R2 POSIX/Git Smoke Test**: `JUICEFS_POSIX_GIT_SMOKE_OK`; `/mnt/xworkmate` is mounted normally (`236K / 1.0P`), `/dev/shm` usage `144K / 2.0G`.
- **`litellm-rs` Health and Inference**: `127.0.0.1:4000/health` returns `200` (`upstreams: 1`); `gemini-3.5-flash-lite` verified returning `200 'OK'`.
- **`demo-shared` Virtual Key Quota Metadata**: `enabled=1`, `max_budget_usd=20.0`, `daily_budget_usd=2.0`, `rpm_limit=30`, `tpm_limit=60000`, `models=["gemini-3.5-flash-lite","gemini-3.5-flash","gemini-3.8-flash","gemini-3.1-pro-preview"]`.
- **VM Runtime and Public Boundary**: All 7 systemd services are `active` / `enabled`, `0` failed units, `0` `journalctl -p err`; RAM `986Mi / 3.8Gi`, Swap `520Ki / 4.0Gi`, `/` `11G / 19G (56%)`; unauthenticated `HEAD https://xworkmate-remote-desktop.svc.plus/` returns `302` redirecting to `xworkmate.svc.plus/login?redirect=...`.
- **`console.svc.plus` API Verification (`~/K6_TEST_ENV` login `200`)**:
  - `GET /api/xworkmate/profile` -> `200` (`tenant_not_found 502` resolved)
  - `BRIDGE_CREDENTIAL_TOKEN_PEPPER` ([`gitops#1340`](https://github.com/shipyard-platform/gitops/pull/1340)) is **live in production**; however, re-testing `GET /api/ai-workspace/bridge?action=ping` and `GET /api/ai-workspace/sessions/namespaces` returns `409 bridge_credential_unavailable: ERROR: relation "public.bridge_credentials" does not exist (SQLSTATE 42P01)`.
  - `GET /api/ai-workspace/tasks/catalog` -> `401 unauthorized: missing or invalid bearer authorization`.

## 6. Summary of Merged PRs

| Repository | PR | Merge SHA | Description |
| --- | --- | --- | --- |
| `shipyard-platform/gitops` | [`#1331`](https://github.com/shipyard-platform/gitops/pull/1331) | `e86ce54f` | GCP single-host pure-systemd declaration, Fluxgate routes, and Accounts CORS |
| `shipyard-platform/gitops` | [`#1334`](https://github.com/shipyard-platform/gitops/pull/1334) | `6fb4df4e` | `xworkmate.svc.plus` CORS and `accounts#435` image promotion |
| `shipyard-platform/gitops` | [`#1338`](https://github.com/shipyard-platform/gitops/pull/1338) | `0d2171b3a374fbca01cb457d302c887b24308575` | JuiceFS R2 mount and `litellm-rs` topology declaration |
| `shipyard-platform/gitops` | [`#1339`](https://github.com/shipyard-platform/gitops/pull/1339) | `14b877abbf0ae5625a934f1822e956426b74eea7` | Vault KV v2 paths, schema, and No Claude ACL policy documentation |
| `shipyard-platform/gitops` | [`#1340`](https://github.com/shipyard-platform/gitops/pull/1340) | `e9339335f4aab7f17d9e4d12595a48c2ebea4bd7` | Sync `BRIDGE_CREDENTIAL_TOKEN_PEPPER` and roll `web-saas-accounts` |
| `shipyard-platform/playbooks` | [`#1117`](https://github.com/shipyard-platform/playbooks/pull/1117) | `a08acac5965277a60e1abe5cb4c772eb633f3d9a` | Pure-systemd role, `ansible-pull` timer, and Vault sync script |
| `shipyard-platform/playbooks` | [`#1120`](https://github.com/shipyard-platform/playbooks/pull/1120) | `2a8f3f5be879cd57d22eb625c637bd470fc8c06d` | `xworkmate-juicefs` and `litellm-rs` systemd templates |
| `shipyard-kit/.github` | [`#94`](https://github.com/shipyard-kit/.github/pull/94) | `49d92c88b7666c22eec47f63175fc52e57b1450f` | `ops-ai-gateway` capability manifest registration |
| `shipyard-kit/portal` | [`#710`](https://github.com/shipyard-kit/portal/pull/710) | `7fff9d1f8dd8c6f056f25a8a240f4eb62334aa3e` | Portal AI Gateway admin plugin (BFF `/api/ops/ai-gateway`) |
| `shipyard-products/dsh-litellm-panel` | [`#1`](https://github.com/shipyard-products/dsh-litellm-panel/pull/1) | `49c8befcf357dd4c6c3e5c5f88c10ecaa93bd1e7` | Multi-tenant quota adaptation |
| `shipyard-products/dsh-isolated-workspaces` | [`#1`](https://github.com/shipyard-products/dsh-isolated-workspaces/pull/1) | `24c03f1be1f3378397cfa40b13d17d6399f8c8e8` | Multi-tenant quota adaptation |
| `shipyard-products/dsh-daily-backup` | [`#1`](https://github.com/shipyard-products/dsh-daily-backup/pull/1) | `35992564972c08a75fe3fb80a49d03b2825e09a0` | Multi-tenant quota adaptation |
| `shipyard-products/dsh-butler-memory` | [`#1`](https://github.com/shipyard-products/dsh-butler-memory/pull/1) | `7fa5e391b153b5b29cc550943df23235f6889183` | Multi-tenant quota adaptation |
| `shipyard-products/dsh-mcp-manager` | [`#1`](https://github.com/shipyard-products/dsh-mcp-manager/pull/1) | `dd802ec8a65ae6eff1d72121aaf27eff16305e10` | Multi-tenant quota adaptation |

## 7. Remaining Follow-Up Items

1. **Production `accounts` DB migration (blocks Bridge endpoints)**: `BRIDGE_CREDENTIAL_TOKEN_PEPPER` is live via `gitops#1340`, but `console.svc.plus` `GET /api/ai-workspace/bridge?action=ping` and `GET /api/ai-workspace/sessions/namespaces` now return `409 bridge_credential_unavailable: ERROR: relation "public.bridge_credentials" does not exist (SQLSTATE 42P01)`. The corresponding schema migration for `public.bridge_credentials` needs to be executed in the production `accounts` database and re-tested.
2. **Security rotation**: Accidental local stderr echoing occurred during debugging; rotate `kv/prod/accounts/runtime#INTERNAL_SERVICE_TOKEN` in an approved maintenance window and re-sync `/etc/xworkmate/bridge.env` and all consuming services.
3. **Populate upstream provider credentials**: Write real credentials to `kv/prod/services/ai-gateway/providers/openai` and `deepseek`, then enable the corresponding `litellm-rs` upstreams.
4. **Externalize stateful storage**: Migrate JuiceFS metadata and the `litellm-rs` SQLite state database to a remote highly available PostgreSQL instance.
5. **Align config comments**: Clean up the stale comment on line 2 of `35.213.72.132:/etc/xworkmate/litellm-rs-upstreams.yaml` (which currently erroneously states Bedrock is permitted) so it matches the strict **No Claude** policy.
6. **Follow-up wrap-up**: Push the local `xworkmate-app` Reverse SSO commit `6dd8b42d` as needed.
