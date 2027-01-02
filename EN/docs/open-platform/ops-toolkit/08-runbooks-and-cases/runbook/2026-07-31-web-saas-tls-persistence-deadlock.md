---
title: "Case Study: web-saas Wildcard Certificate Was Never Actually Reused (2026-07-28 ~ 2026-07-31)"
description: "The ACME DNS-01 wildcard certificate pipeline for *.onwalk.net was never truly 'reused' from day one: every rebuild triggered a fresh issuance and repeatedly hit Let's Encrypt's 5 certs/week rate limit. Surface symptoms changed three times (database could not be created -> certificate was never issued -> certificate was issued but could not be saved to Vault -> saved to Vault but could not be read)."
entity: open-platform
doc_type: runbook
lang: en
status: published
tags:
  - open-platform
  - architecture
  - runbook
---

# Case Study: web-saas Wildcard Certificate Was Never Actually Reused (2026-07-28 ~ 2026-07-31)

## TL;DR

The ACME DNS-01 wildcard certificate pipeline for `*.onwalk.net` was never truly "reused" from day one: every rebuild triggered a fresh issuance and repeatedly hit Let's Encrypt's 5 certificates/week rate limit. The surface symptoms changed shape three times (database could not be created → certificate was never issued → certificate was issued but could not be saved to Vault → saved to Vault but could not be read back), yet all four root-cause layers were **variants of the exact same anti-pattern**: *using "whether downstream already succeeded" to decide "whether upstream should run,"* even though downstream success depends on upstream running first.

The fix landed across five PRs: `platform-ops-toolkit#164/#165` (database creation deadlock), `#170` (verify on every deployment), `#171/#172` (certificate persistence wiring), `#213` (backup deadlock + accidental staging certificate persistence), and `#214` (wrong field checked on restore). This document records the full chain with an emphasis on "how to prevent it"—this anti-pattern recurs in any `prerequisite A → execute B → verify C → feed back into A` loop, not just certificates.

## Background

- **Goal**: Every host rebuild in the `web-saas` domain should come up automatically in ~10 minutes, and certificates should be **reused** across their 90-day validity window rather than re-issued on every run.
- **Mechanism**: Caddy uses ACME DNS-01 (Cloudflare) to obtain a `*.<domain>` wildcard certificate; the certificate material is backed up to Vault at `kv/data/CICD/domains/<domain>` (shared across all three environments; see [`2026-07-29-domain-wildcard-tls-reuse.md`](../../tasks/2026-07-29-domain-wildcard-tls-reuse.md)). On the next rebuild, the certificate is restored from Vault first; if restoration succeeds, Caddy never touches ACME.
- **Initial symptoms**: Rebuilt UAT environments suffered prolonged 502 / TLS handshake failures, with logs repeatedly showing `HTTP 429 too many certificates already issued for this exact set of identifiers`.

## Root-Cause Chain: Four Layers of the Same Anti-Pattern, Peeled Back

Every layer "looked like it worked, yet never actually fired," and **only the next rebuild revealed whether the previous layer's fix had worked**—which is the main reason this investigation took so long: each fix required a real destroy + rebuild to validate, consuming that day's rate-limit budget.

### Layer 1: Database Creation Job Scheduled After Health Check, Forming a Deadlock

**Symptom**: The `accounts` container kept restarting with `relation "users" does not exist`.

**Root cause**: `initialize_web_saas_databases` listed `deploy_web_saas` (which contained the health check) in its `needs`. Without a database, `accounts` could not connect, the health check could never pass, `deploy_web_saas` could never succeed, and therefore the database creation job could never run. Two jobs waited for each other to succeed first.

**Why it took so long to surface**: `deploy_web_saas` originally performed only "validate + confirm pull-only" and never checked whether containers were genuinely healthy—only after adding real endpoint probing (Layer 2) did this deadlock turn from "theoretical" into "fires on every rebuild."

**Fix**: `platform-ops-toolkit#164` / `#165` — moved database creation **before** health checking so `initialize_web_saas_databases` depends only on `deploy_base`, and `deploy_web_saas` depends on database creation completing.

> **Trap #11 also recurred during the same investigation**: While adding restore/backup steps to `deploy_base` (Layer 3), its `hashicorp/vault-action` step did not have `exportToken: true` set, leaving `steps.vault.outputs.vault_token` permanently empty. The error matched Trap #11 in [`2026-07-25-delivery-chain-workplan.md`](../../tasks/2026-07-25-delivery-chain-workplan.md) word for word—`VAULT_TOKEN is required`, reading like a permissions issue when it was actually a missing configuration flag. Hitting a known trap in the same repository days later proves that a "known traps list" must become executable CI checks rather than prose humans are expected to remember (see "How to Prevent" #1 below).

### Layer 2: Health Check Ran Only During Traffic Cutover, Absent from Routine Deploys

**Symptom**: Even when containers were completely healthy, the pipeline verified nothing during routine deployments—it simply stayed green by default.

**Root cause**: The observe/health-check steps lived inside the `switch_dns` job, which ran only when `confirm_dns_switch == true`—a flag defaulting to `false` with documentation stating "enable only for real disaster recovery." In other words, routine deployments **never ran the check once**.

**Fix**: `platform-ops-toolkit#170` — added an `observe_web_saas` job independent of `confirm_dns_switch` that validates every deployment using `--resolve` to pin the domain to the IP produced by the current CMDB output (so DNS cutover state does not affect verification).

### Layer 3: Certificate Backup Scheduled After Health Check and Unconditionally Skipped (Isomorphic to Layer 1)

**Symptom**: The Vault certificate record was created, but every field was empty; on every rebuild, Caddy went back to ACME and repeatedly hit 429.

**Root cause**: The backup step ran **after** `observe_web_saas` health checks with no `if: always()` guard—whenever the check failed (virtually guaranteed whenever no cert was in Vault yet, because Caddy had to hit ACME while already rate-limited), the backup step was skipped. This is **structurally identical** to Layer 1:

```
证书不在 Vault → Caddy 只能找 ACME 签 → 撞 429 拿不到证书
  → observe 因为没有 TLS 而失败 → 备份步骤被 skip（无 if 条件）
  → 证书还是不在 Vault → 下一轮重复
```

**Key lesson**: Adding Layer 3 without its paired safeguard would be dangerous—see Layer 4.

**Fix**: `platform-ops-toolkit#213` — changed the backup step to `if: !cancelled()`, decoupling it from site health: "whether a certificate is reusable" and "whether the service started cleanly" are two distinct questions and must not be gated by the same signal.

### Layer 4 (Paired with Layer 3): Backups Must Accept Only Production-Issued Certs, or a "Poison Cert" Enters the Shared Record

**Symptom** (if Layer 3 were fixed without Layer 4): During Let's Encrypt production rate limits, Caddy falls back to issuing a certificate from the **staging** CA—functionally valid, yet signed by a root untrusted by browsers. An unconditional Layer 3 backup would save that certificate into `kv/data/CICD/domains/onwalk.net`, which is **shared across `sit`, `uat`, and `prod`**.

**Consequence**: Every subsequent rebuild in any environment would "successfully restore" an untrusted certificate from Vault with no obvious log errors—far harder to diagnose than "no certificate," because the pipeline appears healthy on the surface.

**Fix**: In the same PR (`platform-ops-toolkit#213`), the backup script filters out `staging` by Caddy's issuer directory name so only production-CA certificates are written. Filtering was validated against two real directory layouts (staging-only and staging+production coexisting).

### Layer 5: Certificate Was Already in Vault, Yet Restore Checked the Wrong Field

**Symptom**: `kv/data/CICD/domains/onwalk.net` already held a completely valid certificate—issued by Let's Encrypt production, SAN covering `*.onwalk.net`, 88 days remaining, matching private key—yet the restore script printed on every run:

```
Backup entry exists but carries no caddy_data_tar_b64 — treating as no backup.
```

and aborted restoration, forcing Caddy back to ACME.

**Root cause**: Restore logic initially checked `caddy_data_tar_b64` (a tarball of Caddy's internal directory) rather than the standard PEM fields (`tls_fullchain_pem_b64` / `tls_key_pem_b64`). During a manual record cleanup, `caddy_data_tar_b64` had been cleared/deleted (the field itself was flawed; see "Decision" below), while the PEM fields remained intact—holding a perfectly valid certificate that was rejected simply because it was not packaged in one specific format.

**Decision**: Rather than restoring `caddy_data_tar_b64`, **retire that path entirely**. It froze Caddy's private internal directory layout (`certificates/<issuer>/<name>/` trio + certmagic `.json` metadata) into a cross-environment shared Vault contract. A Caddy upgrade or issuer-directory rename could silently break restoration and produce "restore succeeded, yet Caddy still re-issued"—the same class of invisible failure as Layer 4 ("appears to work, actually doesn't").

**Fix**: `platform-ops-toolkit#214` — switched the restore check to `tls_fullchain_pem_b64` + `tls_key_pem_b64`, removed `caddy_data_tar_b64` from both readers and writers, and standardized the record format on pure PEM.

## How to Prevent: Reusable Design Principles

None of these rules are certificate-specific; they serve as a general checklist for any `prerequisite → execute → verify → feed back into prerequisite` loop. Walk through them during coding and design reviews whenever you spot a similar structure.

### 1. Draw the Real Dependency Direction; Don't Trust "Roughly This Order"

Layers 1 and 3 were the exact same bug happening twice because nobody drew out the `needs:` graph—`initialize_web_saas_databases` depended on `deploy_web_saas`, `deploy_web_saas` required healthy `accounts`, and healthy `accounts` required initialized databases. That is a cycle: easy to miss when skimming YAML, immediately obvious as a graph.

> **Action item**: Add a CI check for multi-job workflows that extracts the `needs:` graph and rejects cycles (DAG validation). This repository already built an Ansible target assertion guard in `setup-deployment-runner` for "0 hosts matched still exits 0" (see Trap #12 in [`2026-07-25-delivery-chain-workplan.md`](../../tasks/2026-07-25-delivery-chain-workplan.md)); dependency-cycle detection belongs at the same priority.

### 2. Decouple "Verification" from "Persisting Artifacts/State" into Separate Signals

Lesson from Layer 3: never gate "should we save the certificate" on "is the service healthy." Those are two different questions:

- Is the certificate itself valid and reusable? (Layers 4/5)
- Did the service start cleanly on this deployment? (`observe`)

Using the latter to gate the former's **persistence action** means every failed deployment blocks the very mechanism meant to help the next deployment succeed—a downward spiral: the worse it fails, the less chance it has to recover.

> **Action item**: Separate "checks that block traffic cutover" (may be strict) from "actions that accumulate state for future runs" (should be permissive, guarded with `!cancelled()` or equivalent, degrading to `::warning::` rather than failing the whole job).

### 3. Always Test the Data Itself, Never Whether It Is Wrapped in an Expected Package Format

Lesson from Layer 5: the check tested whether `caddy_data_tar_b64` was non-empty rather than "is there a usable certificate?" The two were assumed equivalent at design time, but field names and semantics drift—manual cleanup, schema refactors, and version upgrades can decouple the "packaging format" from the underlying data.

> **Action item**: Check `is X usable?` by validating X directly (parseable, unexpired, matching fingerprint), not by checking whether an ancillary bundle field is non-empty. If a bundle field is retained (e.g., for efficiency), fall back to checking the raw data when it is missing rather than immediately declaring X unavailable.

### 4. "Safe to Reuse" Criteria for Shared State Must Include Trust Provenance, Not Just Existence/Expiry

Lesson from Layer 4: usability requires a third dimension beyond "exists" and "not expired"—"who issued it." When ACME production/staging, self-signed certs, and third-party CAs can land in the same store, "non-empty + unexpired" is insufficient to prove "safe to reuse."

> **Action item**: Any automated write into shared storage (especially cross-environment storage) must explicitly validate trust provenance beforehand rather than assuming "whatever got generated is good." In this case, `docs/tasks/2026-07-31-upload-vault-tls-cert.sh` enforces six checks: parseable / SAN covers wildcard / key matches cert / **not staging or self-signed** / ≥14 days remaining / complete chain.

### 5. Private Implementation Details Must Not Leak into Cross-System/Cross-Version Shared Formats

Decision from Layer 5: the fundamental flaw with `caddy_data_tar_b64` was not that the field was cleared, but that **it should never have existed**—it embedded one Caddy version's internal directory layout inside the shared Vault contract. Shared persistence formats should use only universal standards (here, standard PEM), letting each consumer (Caddy, stunnel, or any future service) parse them via standard mechanisms.

> **Action item**: When designing shared storage contracts, ask: "If the consumer switches implementation tomorrow (version upgrade or library swap), can this record still be decoded correctly?" If the answer depends on private internals of the consumer's current version, keep it out of the shared contract.

### 6. Verify Every Layer on Real Infrastructure—and Budget for External Rate Limits

The five root causes surfaced **one layer at a time**: fixing Layer 1 exposed Layer 2; fixing Layer 2 triggered Layer 3; verifying each fix required a destroy + rebuild that consumed precious certificate-issuance quota.

> **Action item**: When debugging against rate-limited external APIs (ACME, third-party quotas), validate at **layers that do not consume quota** first—later in this investigation we switched to reading Vault directly and validating locally with `openssl` (see "How to Verify Independently" below) instead of running full destroy + rebuild cycles just to observe rate limits.

## How to Verify Independently (Without a Full Deployment)

When investigating issues like this, prefer these **zero-quota** checks before running destroy + rebuild:

```bash
# 1. 直接读 Vault 记录，看字段是否齐全（不需要主机、不消耗限流）
curl -sS -H "X-Vault-Token: ${VAULT_TOKEN}" \
  "${VAULT_ADDR}/v1/kv/data/CICD/domains/<domain>" | jq '.data.data | keys'

# 2. 把 PEM 字段解码后用 openssl 独立校验（同 2026-07-30-verify-vault-tls-cert.sh
#    与本次新增的 2026-07-31-upload-vault-tls-cert.sh 的校验逻辑）
openssl x509 -in cert.pem -noout -subject -issuer -dates
openssl x509 -in cert.pem -noout -ext subjectAltName

# 3. 私钥与证书是否配对
diff <(openssl x509 -in cert.pem -noout -pubkey | openssl md5) \
     <(openssl pkey  -in key.pem  -pubout        | openssl md5)

# 4. 在真实主机上直接看 Caddy 日志，判断它当前到底在跟哪个 ACME 目录对话
#    （acme-v02 = 生产, acme-staging-v02 = staging）
ssh root@<host> 'docker logs --tail=100 web-saas-caddy 2>&1 | grep -iE "acme|issuer|429"'

# 5. 用 --list-hosts 验证 Ansible playbook 的 hosts 模式是否真的命中目标
#    （见第 1 层同源问题：hosts 模式写错会静默匹配 0 台主机）
ansible-playbook -i inventory.ini playbook.yml --limit <host> --list-hosts
```

## Related PR / Commit Index

| Layer | Fix | PR |
|---|---|---|
| Layer 1: DB creation deadlock | Move DB creation job before health checks | [platform-ops-toolkit#164](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/164) / [#165](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/165) |
| Layer 2: No-op health check | Add `observe_web_saas`, independent of `confirm_dns_switch` | [platform-ops-toolkit#170](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/170) |
| Infrastructure | Caddy + Cloudflare DNS image | [artifacts#183](https://github.com/ai-workspace-infra/artifacts/pull/183) |
| Infrastructure | Migrate `ansible-lint` off dead registry | [artifacts#184](https://github.com/ai-workspace-infra/artifacts/pull/184) |
| Wiring | Wildcard Caddyfile + DNS-01 + `caddy.env` | [playbooks#202](https://github.com/ai-workspace-infra/playbooks/pull/202) / [#203](https://github.com/ai-workspace-infra/playbooks/pull/203) |
| Wiring | Swap `CADDY_IMAGE` + add `env_file` | [gitops#124](https://github.com/ai-workspace-infra/gitops/pull/124) |
| Wiring | Deliver `CLOUDFLARE_DNS_API_TOKEN` + cert persistence scaffolding | [platform-ops-toolkit#171](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/171) / [#172](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/172) |
| Vault policy | Authorize shared domain cert path | `docs/tasks/vault_auth_split.sh` (shipped with #172) |
| Layers 3/4: Backup deadlock + staging cert leak | Guard backup with `!cancelled()`; filter out staging certs | [platform-ops-toolkit#213](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/213) |
| Layer 5: Wrong restore field | Switch restore check to PEM fields; retire `caddy_data_tar_b64` | [platform-ops-toolkit#214](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/214) |
| Ops tooling | Manual cert upload/renewal script + 6 mandatory checks | `docs/tasks/2026-07-31-upload-vault-tls-cert.sh` (shipped with #214) |

## Cross-References

- [`2026-07-29-domain-wildcard-tls-reuse.md`](../../tasks/2026-07-29-domain-wildcard-tls-reuse.md) — design decision and Vault contract field definitions for cross-environment wildcard cert sharing
- [`2026-07-30-verify-vault-tls-cert.sh`](../../tasks/2026-07-30-verify-vault-tls-cert.sh) — read-only verification script (the new upload script reuses the same checks plus mandatory pre-write gates)
- [`2026-07-25-delivery-chain-workplan.md`](../../tasks/2026-07-25-delivery-chain-workplan.md) — earlier set of related traps uncovered in this repository (#11 `exportToken`, #12 `--list-hosts` false green, #16 empty password without crash); lessons from Layers 1 and 5 are different instances of the same class as Traps #12 and #16
