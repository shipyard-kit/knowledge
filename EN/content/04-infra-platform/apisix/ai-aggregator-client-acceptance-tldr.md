---
title: "AI Aggregator Gateway Integration and Verification TLDR"
description: This article is a historical acceptance snapshot. Today everything uses a unified New API user key with Caddy connecting directly to New API; APISIX bootstrap keys and internal shared token injection no longer apply. See the Unified Entrypoint Design and Tasks doc for current config, auth, and verification steps.
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/04-infra-platform/assets/cover-column.webp
tags:
  - open-platform
  - ai-gateway
  - architecture
---
# AI Aggregator Gateway Integration and Verification TLDR

> This article is a historical acceptance snapshot. Today everything uses a unified New API user key with Caddy connecting directly to New API; APISIX bootstrap keys and internal shared token injection no longer apply. See [Unified Entrypoint Design and Tasks](ai-gateway-unified-entrypoint.md) for current config, auth, and verification steps.

This guide follows [AI Aggregator Gateway: Selection, Architecture, and Home-Lab Implementation](ai-aggregator-gateway-architecture.md) for wiring up clients after completing CPA OAuth. Acceptance snapshot date: 2026-10-01; records reflect point-in-time tests and must be re-run after redeployment.

## 1. Access Contract

```text
Client AI_GATEWAY_CLIENT_KEY
  -> Caddy TLS
  -> APISIX auth, ACL, rate limiting
  -> Inject separate New API client token
  -> New API selects CPA Channel by model
  -> CPA internal Channel Token -> local OAuth -> Provider
```

Clients need only a single gateway token. APISIX accepts `Authorization: Bearer`, `x-api-key`, or `apikey`, then forwards to New API with an internal token. Clients never supply both secrets simultaneously. The New API client token and the New API -> CPA Channel Token are distinct credentials.

| Client | Base URL | SDK Request Format |
| --- | --- | --- |
| OpenAI SDK, IDEs/Agents supporting custom endpoints | `https://ai-internal.onwalk.net/v1` | Bearer; Chat / Responses |
| Anthropic SDK, Claude Code | `https://ai-internal.onwalk.net` | `x-api-key`; `/v1/messages` |

The hostname resolves to private IP `10.79.0.7`, so clients must have matching LAN/VPN reachability. Products like Cursor work only on features that support a custom Base URL; compatibility across every IDE feature is not guaranteed. Legacy `ai.onwalk.net` is not used as the Home-Lab acceptance entrypoint here.

## 2. Credential Preparation

The logical Vault path is `kv/uat/ai-aggregator/gateway/apisix#bootstrap_client_key`; the KV v2 API path is `kv/data/uat/ai-aggregator/gateway/apisix`. The unified client env var is `AI_GATEWAY_CLIENT_KEY`.

Set it via silent input in your client terminal to keep plaintext out of shell history:

```bash
read -r -s -p 'Gateway token: ' AI_GATEWAY_CLIENT_KEY; printf '\n'
export AI_GATEWAY_CLIENT_KEY
```

The snippet above uses Bash; on macOS zsh, run `read -r -s 'AI_GATEWAY_CLIENT_KEY?Gateway token: '`. Retrieve keys via controlled Vault UI/credential workflows—never paste them into chat or docs.

On the Home-Lab root shell, load from the restricted runtime file:

```bash
AI_GATEWAY_CLIENT_KEY=$(< /run/ai-aggregator/apisix/client-key)
export AI_GATEWAY_CLIENT_KEY
```

That file is `root:root 0600` runtime plaintext on tmpfs. The APISIX route config also contains usable auth values on tmpfs readable by workers; do not describe this as "zero plaintext at runtime." Internal New API tokens are never handed to clients. Never enable `set -x`, `curl -v`, or collect logs containing auth headers.

## 3. Listing Aggregated Models

This command validates TLS, bypasses terminal proxies, and exits non-zero on failure:

```bash
curl --noproxy '*' -fsS \
  -H "Authorization: Bearer ${AI_GATEWAY_CLIENT_KEY}" \
  https://ai-internal.onwalk.net/v1/models \
  | jq -r '.data[].id'
```

If DNS is not updated yet, add `--resolve ai-internal.onwalk.net:443:10.79.0.7` to the same curl command. Do not bypass TLS verification with `-k` during normal onboarding.

Inspect HTTP status and response body:

```bash
curl --noproxy '*' -sS --http1.1 \
  -H "x-api-key: ${AI_GATEWAY_CLIENT_KEY}" \
  -w '\nHTTP_STATUS=%{http_code}\n' \
  https://ai-internal.onwalk.net/v1/models
```

Expected: `200` and a non-empty `data` list. Returning `200` with `data: []` means the catalog path works but no models are visible. `000`/`Empty reply` indicates a transport failure, never success—inspect terminal proxy, Caddy, and APISIX worker logs. `Invalid API key` comes from APISIX, while `new_api_error / Invalid token` signals an internal New API auth issue.

## 4. Minimal OpenAI SDK Request

Install `openai` inside an existing test virtualenv and use a real model ID from the catalog—do not assume aliases like `codex-main` are configured.

```bash
export OPENAI_BASE_URL='https://ai-internal.onwalk.net/v1'
export OPENAI_API_KEY="$AI_GATEWAY_CLIENT_KEY"
export TEST_OPENAI_MODEL='<pick a GPT model ID from catalog>'
```

```python
import os
from openai import OpenAI

client = OpenAI(base_url=os.environ['OPENAI_BASE_URL'],
                api_key=os.environ['OPENAI_API_KEY'], timeout=45, max_retries=0)
model = os.environ['TEST_OPENAI_MODEL']
response = client.chat.completions.create(
    model=model, messages=[{'role': 'user', 'content': 'Reply only OK.'}])
assert response.choices and response.choices[0].message.content
print('OpenAI Chat PASS')

response = client.responses.create(model=model, input='Reply only OK.')
assert response.output
print('OpenAI Responses PASS')

seen = False
for chunk in client.chat.completions.create(
        model=model, messages=[{'role': 'user', 'content': 'Reply only OK.'}], stream=True):
    seen |= bool(chunk.choices and chunk.choices[0].delta.content)
assert seen
print('OpenAI streaming PASS')
```

## 5. Anthropic SDK / Claude Code

Install `anthropic` inside an existing test virtualenv:

```bash
export ANTHROPIC_BASE_URL='https://ai-internal.onwalk.net'
export ANTHROPIC_API_KEY="$AI_GATEWAY_CLIENT_KEY"
export TEST_CLAUDE_MODEL='<pick a Claude model ID from catalog>'
```

```python
import os
from anthropic import Anthropic

client = Anthropic(base_url=os.environ['ANTHROPIC_BASE_URL'],
                   api_key=os.environ['ANTHROPIC_API_KEY'], timeout=45, max_retries=0)
model = os.environ['TEST_CLAUDE_MODEL']
message = client.messages.create(
    model=model, max_tokens=32,
    messages=[{'role': 'user', 'content': 'Reply only OK.'}])
assert message.content
print('Anthropic Messages PASS')

with client.messages.stream(model=model, max_tokens=32,
        messages=[{'role': 'user', 'content': 'Reply only OK.'}]) as stream:
    text = ''.join(stream.text_stream)
assert text
print('Anthropic streaming PASS')
```

Claude Code uses the same env vars; run `claude --model "$TEST_CLAUDE_MODEL"` and confirm requests are actually emitted. IDEs use the custom OpenAI Base URL, the same gateway token, and visible model IDs. Standalone CPA OAuth login and client SDK integration are two separate steps.

## 6. Acceptance Records and Open Items

| Check | 2026-10-01 Measurement |
| --- | --- |
| Caddy -> APISIX -> New API internal token translation | Fixed |
| Request without token | `401` |
| Bearer / x-api-key model catalog query | `200`, non-empty list |
| Four CPA model catalogs | All readable |
| Four New API Channels | All enabled, `status=1` |
| Claude minimal inference | Upstream `403 Request not allowed`, failed |
| Google minimal inference | Test failed, not passed |
| GPT minimal inference | No passing evidence yet |
| Full official SDK requests, Responses, streaming, tool calls, IDE/Agent | Pending acceptance |

Each of the two Codex channels synced 14 models; Claude synced 17 models at the time, and Antigravity synced 12. Catalogs may overlap or change—do not sum them as unique model totals. Readable catalogs and enabled channels do not prove every model can run inference.

Next, complete minimal requests per platform, then validate streaming, tool-call argument/result round-trips, error formatting, cross-tenant rejection, rate limiting, and single-CPA fault isolation. Log protocol, model ID, HTTP status, latency, and failure category—never log auth values or OAuth payloads. Official Provider/LiteLLM routes require separate verification and are not covered by this table.

### 2026-10-02 Follow-Up: OpenCode and Catalog vs. Allowlist Drift

Currently Home-Lab `/v1/models` reports 42 models (catalog count, not inference pass count). Live inspection of APISIX `new-api-inference-allowlist` `request-validation` shows the inference `model` enum still lists only 22 models; the extra 20 models are not allowlisted just because they appear in the catalog. Five of those extras are `gpt-image-*` image-generation models and should not be added as OpenCode coding-chat models. Both configs must be reconciled in GitOps/Ansible and re-verified—do not treat this snapshot as permanent truth.

OpenCode uses a custom OpenAI-compatible provider with `npm` set to `@ai-sdk/openai-compatible`, `baseURL` set to `https://ai-internal.onwalk.net/v1`, and model IDs matching the allowlisted catalog exactly. Configure the client key with `{env:AI_GATEWAY_CLIENT_KEY}` or `/connect -> Other`—never commit it to Git. `@ai-sdk/openai-compatible` targets Chat Completions; Responses requires `@ai-sdk/openai` and separate acceptance. See [OpenCode Custom provider official docs](https://opencode.ai/docs/providers/#custom-provider). An example local config path is `~/.config/opencode/opencode.json`; never copy its env or key state into a repo.

Quick companion script: [verify-ai-aggregator-opencode.sh](scripts/verify-ai-aggregator-opencode.sh). It only prints the catalog count and runs minimal Chat requests against three currently allowlisted models, outputting HTTP status, latency, and whether a non-empty reply arrived—no keys, no request/response bodies, and no service changes. Defaults are `gpt-5.6-luna`, `claude-sonnet-5`, and `gemini-3-flash`; pass positional arguments to specify other allowlisted models. Before running, set `AI_GATEWAY_CLIENT_KEY` via silent input above and verify VPN/LAN reachability:

```bash
bash content/04-infra-platform/apisix/scripts/verify-ai-aggregator-opencode.sh
# Or specify allowlisted models, e.g.:
bash content/04-infra-platform/apisix/scripts/verify-ai-aggregator-opencode.sh gpt-5.6-luna
```

Interpretation: Catalog `200` proves only model visibility; inference `401` points to client auth; `403` distinguishes APISIX allowlist rejection vs. upstream denial; timeouts require layered checks across Caddy -> APISIX -> New API -> CPA. A passing script proves only minimal Chat—still verify chat, streaming, tool calls, and Responses inside OpenCode itself. Never use `curl -v`, `set -x`, or paste commands containing keys into logs.

## 7. Operations Checks

```bash
systemctl is-active caddy ai-aggregator-apisix ai-aggregator-new-api ai-aggregator-litellm
for id in cpa-codex-01 cpa-codex-02 cpa-claude-01 cpa-antigravity-01; do
  systemctl is-active "ai-aggregator-$id.service"
done
```

APISIX workers must be able to read their config; setting configs globally to root-only previously broke worker startup. After placing sensitive routes on tmpfs, verify worker UID, directory traverse permissions, file permissions, and restart recovery. Home-Lab-specific bootstrap fixes still need to converge back into GitOps/Ansible so redeployments don't overwrite them.

Clear current shell variables after completing work:

```bash
unset AI_GATEWAY_CLIENT_KEY OPENAI_API_KEY ANTHROPIC_API_KEY
```

## Core Architecture Overview

```mermaid
flowchart LR
  Client["Multi-Device Clients"] --> Edge["Edge Entrypoint / Gateway Forwarding"]
  Edge --> Mesh["Zero-Trust Overlay Mesh"]
  Control["Self-Hosted Control Plane"] -. "Identity & Policy Dispatch" .-> Edge
  Control -. "Topology & Health Probes" .-> Mesh
```
