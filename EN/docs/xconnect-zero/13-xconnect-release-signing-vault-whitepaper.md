---
title: XConnect Release Signing Certificates and Vault Management Whitepaper
description: Inventory dated December 12, 2026, covering release credentials under kv/prod/services/xconnect/ in Vault KV v2. Only paths and version metadata were read; a version greater than zero indicates a stored version, not that the certificate is valid, access is delivered, or releases are verified.
entity: xconnect-zero
doc_type: whitepaper
lang: en
status: published
tags:
  - xconnect-zero
  - vault
  - whitepaper
---

# XConnect Release Signing Certificates and Vault Management Whitepaper

Inventory dated December 12, 2026. Scope covers release credentials under `kv/prod/services/xconnect/` in Vault KV v2. Only paths and version metadata were read. A version greater than zero indicates that a version exists at the path; it does not by itself establish that the certificate is valid, that permissions have been delivered, or that a release has been verified.

## Credential Directory

Paths in the table below are relative to `kv/prod/services/xconnect/`. When calling the Vault KV v2 API, use `kv/data/prod/services/xconnect/<relative-path>`.

| Relative Path | Purpose or Reserved Purpose | Current Version |
| --- | --- | ---: |
| `android/play` | Google Play AAB upload signing | 1 |
| `apple/app-store` | Apple store distribution credentials | 1 |
| `release/apple/app-store-signing` | Apple store release signing | 1 |
| `apple/developer-id` | Apple Developer ID signing | 0 |
| `release/macos/developer-id` | macOS direct distribution signing | 0 |
| `ios/app-store` | iOS App Store release | 0 |
| `release/macos/homebrew` | Homebrew distribution credentials | 0 |
| `linux/gpg` | Linux package or repository signing | 0 |
| `linux/openbuild` | Open Build Service release credentials | 0 |
| `linux/ppa` | PPA release credentials | 0 |
| `windows/signing` | Windows release signing | 0 |

Paths at version 0 are reserved placeholders. Both Apple store and Developer ID have similarly named paths; before onboarding, release maintainers must verify actual consumers, field contracts, and migration order. Homebrew, Open Build Service, and PPA paths may store distribution credentials whose field schemas are governed by the onboarding contract.

## Permissions and Rotation

- Administrators perform writes, rotations, and recovery through controlled operational entry points. Release CI uses dedicated service identities with short-lived OIDC authentication, granted read access solely to the KV paths it actually consumes. Auditors inspect metadata, policies, and execution logs with strictly read-only permissions and no access to private keys.
- Keystores, private keys, passwords, tokens, and signing containers must never enter Git or build logs. Temporary signing files are scoped strictly to the active build and cleaned up upon exit. Certificate fingerprints, expiration dates, consumers, and release records may be archived separately.
- Before rotation, verify the current store registration, target effective time, and CI permissions. Confirm that the new private key can sign artifacts and that the resulting signature matches the distribution target. For Apple releases, also verify the Team, signing purpose, and app/extension provisioning profiles. For Windows and Linux, verify artifact signatures per target channel.
- Verify that the actual release identity can read the designated path first, then switch the workflow, and finally remove legacy permissions confirmed to have no remaining consumers. Older tags may continue to reference previous workflows. Once a store upload key replacement takes effect, whether reverting to an older Vault version remains usable depends on what the store currently has registered.

## Android Play Cutover Record

The Google Play upload key is used to validate submitted AABs, whereas the app signing key is used by Play to distribute APKs to end users. Both must be verified separately. Signing material already exists at the production path; the new upload certificate is scheduled to take effect at **22:15 on December 14, 2026** (the notification excerpt did not specify a time zone). Actual cutover is confirmed only when Play Console shows the new fingerprint as active.

GitHub Actions path cutover and least-privilege read permissions are tracked by [APP PR #378](https://github.com/ai-workspace-xstream/xconnect-app/pull/378) and [GitOps PR #1142](https://github.com/ai-workspace-infra/gitops/pull/1142), respectively. Merge and run status should be verified against the respective PRs and release records.

After Play confirms activation, update the signing fields under `android/play` and re-sign 1.1.5 (22) with the new key. Before submitting to closed testing, compare version, signature, and device coverage against 1.1.3 (17) to confirm that the previous 19,777-device warning is cleared.
