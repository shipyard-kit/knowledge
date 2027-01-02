---
title: Integrating OpenCode CLI & Desktop App With AI Gateway
description: Standardize on the Home-Lab AI Gateway
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/00-global/assets/cover-column.webp
tags:
  - open-platform
  - ai-gateway
---
# Integrating OpenCode CLI & Desktop App With AI Gateway

## Goal

Standardize both CLI and desktop clients on the Home-Lab AI Gateway:

```text
OpenCode CLI / OpenCode App
        ↓
https://ai-internal.onwalk.net/v1
        ↓
Caddy → New API → CPA / LiteLLM
```

Both the CLI and Desktop App share the same Provider ID, endpoint, and OpenCode local credential store.

## Non-Sensitive Configuration

OpenCode config file location:

```text
~/.config/opencode/opencode.json
```

Store only the endpoint, model, and timeouts here—never real API keys:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "model": "ai-internal/gpt-5.6-luna",
  "provider": {
    "ai-internal": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "AI Gateway Home-Lab",
      "options": {
        "baseURL": "https://ai-internal.onwalk.net/v1",
        "timeout": 600000,
        "headerTimeout": 120000,
        "chunkTimeout": 120000
      }
    }
  }
}
```

Never place the following inside this file:

- New API user API keys;
- APISIX bootstrap keys;
- New API admin passwords;
- CPA OAuth tokens.

## Credential Setup

Run locally:

```bash
opencode auth login ai-internal
```

Enter your New API user API key. OpenCode's official credential store lives at:

```text
~/.local/share/opencode/auth.json
```

Restrict permissions so only the current user can read it:

```bash
chmod 700 ~/.local/share/opencode
chmod 600 ~/.local/share/opencode/auth.json
```

Create and revoke API keys exclusively on the New API Keys page:

```text
https://ai-internal.onwalk.net/keys
```

If a key has ever appeared in chat, logs, screenshots, or Git, revoke it first before creating a replacement.

## CLI Verification

Check whether the credential entry is registered (prints provider names only):

```bash
opencode auth list
```

List Gateway models:

```bash
opencode models | grep '^ai-internal/'
```

Send a minimal inference request:

```bash
opencode run \
  --model ai-internal/gpt-5.6-luna \
  "Reply exactly: hello"
```

Success criteria: model text returns without `Invalid token`, `401`, or upstream timeout.

## Desktop App Verification

1. Quit OpenCode App completely.
2. Reopen the App.
3. Start a new session.
4. Select Provider `AI Gateway Home-Lab`.
5. Select `gpt-5.6-luna`.
6. Send `hello`.

When launched from Finder, the desktop app must not rely on environment variables from `.zshrc`; using OpenCode's credential store is the most reliable path.

## Troubleshooting

### `command not found: opencode`

Confirm `~/.local/bin` is on your `PATH`:

```bash
export PATH="$HOME/.local/bin:$PATH"
rehash
opencode --version
```

### `Invalid token`

The request reached New API, meaning the key OpenCode sent is invalid, expired, or not a New API user API key. Re-run:

```bash
opencode auth login ai-internal
```

Do not use the APISIX bootstrap key or admin password.

### `/v1/models` Works, but Inference Fails

A reachable model catalog only proves routing and config visibility—not that user credentials or upstream accounts work. Always execute a minimal inference request.

## Current Verification Log

As of 2026-10-04:

- `opencode.json` passes JSON syntax validation;
- `ai-internal` provider configuration is present;
- Base URL is `https://ai-internal.onwalk.net/v1`;
- Local model catalog loads 22 `ai-internal/*` models;
- OpenCode credential entry exists;
- Minimal inference request still returns `Invalid token`;
- The previously exposed key must be revoked, followed by running `opencode auth login ai-internal` locally.

After logging in again, re-run both CLI and Desktop App checks before declaring end-to-end readiness.

## Core Architecture Overview

```mermaid
flowchart LR
  Client["Multi-Platform Clients"] --> Edge["Edge Ingress / Gateway Forwarding"]
  Edge --> Mesh["Zero-Trust Overlay Mesh"]
  Control["Self-Hosted Control Plane"] -. "Identity & Policy Dispatch" .-> Edge
  Control -. "Topology & Health Probing" .-> Mesh
```
