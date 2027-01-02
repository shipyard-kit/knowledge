---
title: Image Tag Cross-Repository Contract
description: DELIVERY-MANIFEST.md specifies which deploy_tag CD consumes. This contract specifies which tags each service repository's CI build must produce — the two must match tightly, or CD will try to pull an image that was never pushed
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - gitops
---

# Image Tag Cross-Repository Contract

[`DELIVERY-MANIFEST.md`](DELIVERY-MANIFEST.md) specifies which `deploy_tag` CD **consumes**.
This contract specifies which tags each service repository's CI build must **produce** — the two must match tightly,
or CD will try to pull an image that was never pushed.

> This is a **cross-repository agreement**, not an implementation detail of any single repository. One `deploy_tag` addresses
> images across multiple repositories in the `web-saas` domain — Console, Accounts, Billing, Postgres, and more.
> If even one repository uses a different tagging rule, that `deploy_tag` becomes half-working:
> some services upgrade while others stay on the old version, even though the deployment itself reports success.

## Contract

| Trigger | Environment | Image Tag CI Must Produce |
|---|---|---|
| push tag `v*` | PROD | `v1.2.3` (verbatim, no prefix) |
| push branch `release/v*` | PROD | `release-1.4` (`/` is illegal in docker tags; normalized to `-`) |
| push branch `release/*` (excluding `release/v*`) | UAT | UAT release source only; must NOT produce PROD release artifacts |
| Explicit daily snapshot | UAT | `daily-build-YYYY.MM.DD-rN` (same-name cross-repo snapshot) |
| **Every single build** | SIT / traceable builds | `sha-<40-char full sha>` |

PROD release sources are governed by a strict allowlist: **ONLY** `refs/tags/v*` and
`refs/heads/release/v*`. `main`, other `release/*` branches, daily/UAT/SIT/snapshot/prod
tags, and any other branch/tag/ref are forbidden from entering PROD; `deploy_env`, image tag names, workflow
inputs, or script inference must not expand this allowlist. Daily snapshots serve SIT/UAT only and must never masquerade as PROD releases.

The last row is unconditional: **every build must additionally produce `sha-<full>`**. SIT's
`deploy_tag` is user-defined, which requires a stable, addressable, cross-repo consistent name.
Mixing short and long SHAs causes the same value to hit in one repository and miss in another.

## Standard Implementation

For all repositories using `docker/metadata-action`, standardize the `tags:` block as:

```yaml
- uses: docker/metadata-action@v5
  with:
    images: <repo>
    tags: |
      type=ref,event=tag
      type=ref,event=branch,enable=${{ startsWith(github.ref, 'refs/heads/release/') }}
      type=sha,format=long
```

- `type=ref,event=tag` makes `v1.2.3` become the image tag verbatim, matching PROD's `deploy_tag` exactly.
- `type=ref,event=branch` is enabled only on `release/*`; metadata-action automatically replaces `/` with `-`.
  Among these, only `release/v*` may serve as a PROD release source; other `release/*` branches are for UAT only. Without
  `enable`, `main` would emit an extra `main` tag, and `main` is not a PROD release source.
- `type=sha,format=long` produces `sha-<40-char>` (`sha-` is the default prefix of metadata-action).

Trigger scopes must also be standardized, or even a correct tag rule will never execute:

```yaml
on:
  pull_request:
    branches: [main]
  push:
    branches: [main, 'release/**']
    tags: ['v*']
  workflow_dispatch:
```

**`main` must be present in `push.branches`.** Without it, the service repository will not emit build artifacts
for snapshot aggregation. UAT may only consume explicit cross-repo snapshot tags, never `latest` or `main`.

## Repositories Not Using metadata-action

Repositories that compute tags themselves (e.g., deriving `IMAGE_TAG` in a script) are equally bound by this contract.
They must emit the immutable tags in the table above, and SHAs must always be **40 characters long with the `sha-` prefix**.
Bare `${GITHUB_SHA}` and `sha-${GITHUB_SHA}` are two different tags.

## Verification

After adding or modifying any service repository's build workflow, self-check against this list:

1. Push a `v*` tag and confirm the same-name tag appears on GHCR with source ref `refs/tags/v*`.
2. When building from `release/v*`, confirm the normalized `release-*` tag appears; when building from other `release/*`
   branches, confirm it cannot be used as a PROD release source.
3. When generating a daily snapshot, confirm every managed service has the same-name `daily-build-*` tag, used only for SIT/UAT.
4. Pick any build and confirm `sha-<40-char>` exists.
5. All version aliases for the same service must point to the same digest — they are aliases of a single image,
   not four separate builds.
