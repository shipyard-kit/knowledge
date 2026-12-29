---
title: "XWorkmate Content Factory and GitHub Actions Multi-Channel API Auto-Publishing Guide"
description: "Defines how XWorkmate indie-content-factory (Stage 1-3 with hasHumanGate: true) hands off approved documentation to Stage 4 GitHub Actions API distribution across Dev.to, Hashnode, X, GitHub, and the Official MCP Registry, including secrets, dry-run to live SOP, and the dsh-release-orchestrator caller contract."
entity: xworkmate
doc_type: guide
lang: en
slug: api-auto-publishing-guide
canonical: https://xworktech.com/docs/en/reference/api-auto-publishing-guide/
status: published
updated: 2026-12-29
tags:
  - xworkmate
  - indie-content-factory
  - github-actions
  - api-syndication
  - mcp-registry
---

# XWorkmate Content Factory and GitHub Actions Multi-Channel API Auto-Publishing Guide

This guide specifies the **Stage 4 multi-channel API distribution pipeline** in `shipyard-kit/knowledge`. It documents how human-approved technical documentation produced by XWorkmate `indie-content-factory` is distributed to five official external API/CLI channels via GitHub Actions without bypassing the mandatory human review gate (`hasHumanGate: true`).

---

## 1. End-to-End 4-Stage Pipeline: `indie-content-factory` to Stage 4 Distribution

`indie-content-factory` handles local evidence extraction, parallel drafting, and human verification (Stages 1–3). External distribution runs as an isolated **Stage 4** inside GitHub Actions (`.github/workflows/syndicate-content.yml`) and is invoked only via manual `workflow_dispatch` after human sign-off and merge to `main`.

```mermaid
flowchart LR
    S1["Stage 1: evidence-miner (Read-Only Source Logs & /deja)"]
    S2A["Stage 2: tech-writer (Long-Form Markdown)"]
    S2B["Stage 2: social-editor (Social Copy & Prompts)"]
    S3["Stage 3: fact-checker + hasHumanGate: true"]
    HG{"Human Sign-Off & Merge to main (status: published)"}
    S4["Stage 4: GitHub Actions syndicate-content.yml (workflow_dispatch)"]
    CH["Dev.to / Hashnode / X / GitHub Meta"]

    S1 --> S2A
    S1 --> S2B
    S2A --> S3
    S2B --> S3
    S3 --> HG
    HG --> S4
    S4 --> CH
```

### 1.1 Human-Gate Preservation Guards

Three hard controls prevent Stage 4 from bypassing Stage 3 fact-checking and redaction:

1. **Manual trigger only**: `.github/workflows/syndicate-content.yml` exposes only `workflow_dispatch`. It does not trigger on `push` or `pull_request`, so unreviewed commits cannot publish externally.
2. **Code-level frontmatter status guard**: Before issuing any API call, `scripts/syndicate/common.py` parses YAML frontmatter and blocks documents whose `status` is `draft`, `planning`, `review-draft`, `internal`, or `reconstructed-draft-original-transcript-pending` unless `--allow-draft` is explicitly passed on the CLI.
3. **Clean canonical URL enforcement**: Long-form syndication resolves the canonical URL on `https://xworktech.com` (`CN/docs/...` → `/docs/.../`, `EN/docs/...` → `/docs/en/.../`, `CN/content/...` → `/blogs/.../`, `EN/content/...` → `/blogs/en/.../`, honoring explicit `canonical` and `slug` fields) and rejects any canonical URL containing UTM query parameters.

---

## 2. Channel Matrix and GitHub Secrets Reference

### 2.1 Five Official API / CLI Integrations

| Channel | Official API / Endpoint | Executor | Default Safety Mode | Key Contract & Constraints |
| :--- | :--- | :--- | :--- | :--- |
| **Dev.to** | Forem REST API (`POST https://dev.to/api/articles`) | `scripts/syndicate/publish_devto.py` | Draft (`published: false`); requires `--publish` for live | Sanitizes up to 4 lowercase alphanumeric tags; sets clean `canonical_url`; supports `--dry-run` |
| **Hashnode** | Hashnode GraphQL API (`POST https://gql.hashnode.com`) | `scripts/syndicate/publish_hashnode.py` | Draft (`createDraft` mutation); requires `--publish` (`publishPost`) | Sets `originalArticleURL` to clean canonical URL; targets `$HASHNODE_PUBLICATION_ID`; supports `--dry-run` |
| **X (Twitter)** | X API v2 (`POST https://api.x.com/2/tweets`) | `scripts/syndicate/publish_x.py` | Runs only when `x` is selected and `dry_run` is `false` | Supports OAuth 2.0 User Bearer or OAuth 1.0a HMAC-SHA1; enforces `<= 280` chars counting URLs as 23 chars (`t.co`); supports `--text` override |
| **GitHub Releases / Discussions / Topics** | GitHub REST (`PUT /repos/{owner}/{repo}/topics`, `POST /repos/{owner}/{repo}/releases`) & GraphQL (`createDiscussion`) | `scripts/syndicate/sync_github_meta.py` | Supports `--dry-run` payload preview | `discussion` resolves category by name (default `Show and tell`); `release` optionally renders a SHA-256 checksum table from `CN/ebooks/catalog.json` via `--ebooks-catalog` |
| **Official MCP Registry** | `mcp-publisher` CLI + GitHub OIDC (`modelcontextprotocol/registry`) | `.github/workflows/publish-mcp-registry.yml` (reusable) | Always runs `mcp-publisher validate`; logs in and publishes only when `dry_run != 'true'` | Zero static secrets via OIDC `id-token: write`; published versions are immutable |

> [!NOTE]
> All Python syndication scripts use only the Python 3 standard library. If credentials for an optional channel are unset, the script prints a structured JSON summary and exits with code `0` (graceful no-op) so partially configured environments do not fail the entire run.

### 2.2 GitHub Secrets and Workflow Permissions Table

| Secret / Permission | Scope | Channel | Notes |
| :--- | :--- | :--- | :--- |
| `DEVTO_API_KEY` | Repository / Environment Secrets | Dev.to (`publish_devto.py`) | Sent via `api-key` header; graceful no-op if unset |
| `HASHNODE_TOKEN` | Repository / Environment Secrets | Hashnode (`publish_hashnode.py`) | Sent via `Authorization: Bearer <token>`; graceful no-op if unset |
| `HASHNODE_PUBLICATION_ID` | Repository / Environment Secrets | Hashnode (`publish_hashnode.py`) | Target Hashnode publication ID; paired with `HASHNODE_TOKEN` |
| `X_ACCESS_TOKEN` | Repository / Environment Secrets | X (`publish_x.py`) | Used as OAuth 2.0 User Context Bearer when `X_API_KEY` is unset, or as OAuth 1.0a access token |
| `X_BEARER_USER_TOKEN` | Repository / Environment Secrets | X (`publish_x.py`) | Optional; when set, preferred as OAuth 2.0 User Context Bearer |
| `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN_SECRET` | Repository / Environment Secrets | X (`publish_x.py`) | Required together with `X_ACCESS_TOKEN` for OAuth 1.0a HMAC-SHA1 signing |
| `GITHUB_TOKEN` | Built-in GitHub Actions token | GitHub Topics / Discussions / Releases (`sync_github_meta.py`) | Provided automatically; requires `contents: write` (for `github_topics`/`github_release`) and `discussions: write` (for `github_discussion`) |
| `id-token: write` (OIDC) | Workflow `permissions` | Official MCP Registry (`publish-mcp-registry.yml`) | No static secret required; authorizes `mcp-publisher login github-oidc` alongside `contents: read` |

---

## 3. Standard Operating Procedure: `workflow_dispatch` Dry-Run → Draft → Live

`.github/workflows/syndicate-content.yml` accepts the following inputs (all passed via `env:` inside the workflow rather than raw `${{ inputs.* }}` shell interpolation):

| Input | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `file_path` | `string` (required) | — | Repo-relative path to the Markdown document, e.g. `EN/docs/xworkmate/agent-plugin-center.md` |
| `channels` | `string` | `devto,hashnode` | Comma-separated subset of `devto`, `hashnode`, `x`, `github_discussion`, `github_topics`, `github_release` |
| `publish_mode` | `choice` | `draft` | `draft` or `live` |
| `dry_run` | `boolean` | `true` | When `true`, validates inputs and renders payloads without sending external write requests |
| `x_custom_text` | `string` (optional) | `""` | Custom X post text (still validated against the 280-char `t.co` limit) |
| `github_discussion_category` | `string` | `Show and tell` | Target GitHub Discussion category name |
| `release_tag` | `string` (optional) | `""` | Tag name for `github_release` |
| `ebooks_catalog` | `string` (optional) | `CN/ebooks/catalog.json` | Catalog JSON used to render SHA-256 checksums in release notes |

### Step 1: Dry-Run Validation (`dry_run=true`, `publish_mode=draft`)

After Stage 3 human approval (`status: published` merged to `main`), run a zero-side-effect preflight:

```bash
gh workflow run syndicate-content.yml \
  --repo shipyard-kit/knowledge \
  --ref main \
  -f file_path=EN/docs/xworkmate/agent-plugin-center.md \
  -f channels=devto,hashnode,x \
  -f publish_mode=draft \
  -f dry_run=true
```

Inspect the run's **Step Summary (`$GITHUB_STEP_SUMMARY`)** to confirm:
- Frontmatter status guard passed;
- `canonical_url` / `originalArticleURL` resolves to a clean `https://xworktech.com/...` URL with no UTM parameters;
- Dev.to tags are sanitized (`<= 4` lowercase alphanumeric tags);
- X post text is `<= 280` chars (counting URLs as 23 chars via `t.co`) and factual.

### Step 2: Remote Draft Review (`dry_run=false`, `publish_mode=draft`)

Create unpublished drafts on platforms that support a remote draft state (Dev.to and Hashnode) to verify Markdown tables, code fences, and canonical metadata in each platform's editor:

```bash
gh workflow run syndicate-content.yml \
  --repo shipyard-kit/knowledge \
  --ref main \
  -f file_path=EN/docs/xworkmate/agent-plugin-center.md \
  -f channels=devto,hashnode \
  -f publish_mode=draft \
  -f dry_run=false
```

> [!IMPORTANT]
> X posts and GitHub Discussions do not have a platform-side draft state. Restrict `channels` to `devto,hashnode` during Step 2, and include `x` or `github_discussion` only in Step 3.

### Step 3: Live Distribution (`dry_run=false`, `publish_mode=live`)

Once drafts are verified, trigger live distribution (include `release_tag` when publishing `github_release`):

```bash
gh workflow run syndicate-content.yml \
  --repo shipyard-kit/knowledge \
  --ref main \
  -f file_path=EN/docs/xworkmate/agent-plugin-center.md \
  -f channels=devto,hashnode,x,github_discussion \
  -f publish_mode=live \
  -f dry_run=false
```

Record the published URLs from `$GITHUB_STEP_SUMMARY` and verify that syndicated pages emit `<link rel="canonical">` pointing to `https://xworktech.com`.

---

## 4. Official MCP Registry Contract (`shipyard-products/dsh-release-orchestrator`)

`shipyard-kit/knowledge/.github/workflows/publish-mcp-registry.yml` is a reusable workflow (`workflow_call` and `workflow_dispatch`) for publishing MCP servers to the Official Model Context Protocol Registry. Below is the ready-to-paste caller workflow and `server.json` contract for `shipyard-products/dsh-release-orchestrator` (npm package `@ai-workspace-lab/release-orchestrator-mcp`).

### 4.1 Caller Workflow (`.github/workflows/publish-mcp-registry.yml`)

Add the following workflow to `shipyard-products/dsh-release-orchestrator`:

```yaml
name: Publish MCP Server to Official Registry

on:
  workflow_dispatch:
    inputs:
      dry_run:
        description: "Validate server.json only without publishing"
        type: boolean
        default: true
      mcp_publisher_version:
        description: "Pinned mcp-publisher release tag"
        type: string
        default: "v1.3.8"
  push:
    tags:
      - "v*.*.*"

permissions:
  id-token: write
  contents: read

jobs:
  publish-mcp-registry:
    uses: shipyard-kit/knowledge/.github/workflows/publish-mcp-registry.yml@main
    with:
      server_json_path: "server.json"
      mcp_publisher_version: ${{ inputs.mcp_publisher_version || 'v1.3.8' }}
      dry_run: ${{ github.event_name == 'workflow_dispatch' && inputs.dry_run || false }}
```

### 4.2 `server.json` Contract

Maintain `server.json` at the root of `shipyard-products/dsh-release-orchestrator` with a version matching the published npm release:

```json
{
  "$schema": "https://static.modelcontextprotocol.io/schemas/2025-10-17/server.schema.json",
  "name": "io.github.shipyard-products/release-orchestrator-mcp",
  "description": "MCP stdio server and fail-closed HTTP gateway for multi-platform release orchestration.",
  "repository": {
    "url": "https://github.com/shipyard-products/dsh-release-orchestrator",
    "source": "github"
  },
  "version": "0.1.0",
  "packages": [
    {
      "registryType": "npm",
      "identifier": "@ai-workspace-lab/release-orchestrator-mcp",
      "version": "0.1.0",
      "transport": {
        "type": "stdio"
      }
    }
  ]
}
```

### 4.3 Mandatory Pre-Publish Verification Checklist

Before running with `dry_run: false`, verify all three items:

1. **npm `mcpName` ownership verification**: The Official MCP Registry verifies package ownership against npm. The target version of `@ai-workspace-lab/release-orchestrator-mcp` must **already be published to npm**, and its `package.json` must declare an exact matching `"mcpName"` field:
   ```json
   "mcpName": "io.github.shipyard-products/release-orchestrator-mcp"
   ```
2. **Immutable registry versions**: Published versions in the Official MCP Registry are **immutable** and cannot be overwritten in place. Any metadata or build correction requires bumping the semver version in both `package.json` (published to npm) and `server.json` before re-running the workflow.
3. **`MITNC-1.0` license verification**: Verify `package.json`'s `license` field against the target repository's actual `LICENSE` file using a valid SPDX expression (such as `LicenseRef-MITNC-1.0`, or `<primary> AND LicenseRef-MITNC-1.0` when applied as an addendum) rather than a bare non-standard identifier or a conflicting SPDX claim.

---

## 5. Related Documentation

- [Content & Frontmatter Metadata Schema](/docs/en/reference/content-schema/)
- [Agent Plugin Center (17 First-Party `@ai-workspace-lab/*` Plugins)](/docs/en/xworkmate/agent-plugin-center/)
- [XWorkmate `indie-content-factory` Scenario Whitepaper (Chinese)](/docs/xworkmate/xworkmate-dsh-distro-scenario-content-indie-content-factory/)
