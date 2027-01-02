---
title: "CPA Manual OAuth TLDR: OpenAI / Anthropic / xAI / Google"
description: "Verified date: 2026-10-01. The flags below were verified directly against Home-Lab /opt/ai-aggregator/cliproxyapi --help; this guide does not execute logins or enable channels."
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/04-infra-platform/assets/cover-column.webp
tags:
  - open-platform
  - architecture
---
# CPA Manual OAuth TLDR: OpenAI / Anthropic / xAI / Google

Verified date: 2026-10-01. The flags below were verified directly against Home-Lab `/opt/ai-aggregator/cliproxyapi --help`; this guide does not execute logins or enable channels.

This guide is the operational appendix to [AI Aggregator Gateway: Selection, Architecture, and Home-Lab Implementation](ai-aggregator-gateway-architecture.md). Refer to the main doc for architecture, selection, credential ownership, and acceptance scope.

## Confirm Instance Mapping First

| Platform | Instance | Flag | Current Status |
| --- | --- | --- | --- |
| OpenAI / Codex | `cpa-codex-01`, `cpa-codex-02` | `--codex-device-login` | Two isolated account instances deployed |
| Anthropic / Claude | `cpa-claude-01` | `--claude-login` | Deployed |
| xAI / Grok | `cpa-grok-01` | `--xai-login` | Not deployed; commands are post-deploy reference only |
| Google: Antigravity / Gemini CLI | `cpa-antigravity-01` | CPA `--antigravity-login` | Antigravity adapter deployed; Gemini CLI login is separate |

The four running instances today are two Codex, one Claude, and one Antigravity—not one per platform. Adding Grok requires declaring and deploying a separate instance first rather than replacing or reusing an existing auth directory. Actual Gemini model availability depends on the post-login catalog and live calls.

## Shared Preflight Checks

Open an interactive terminal from your Mac:

```bash
ssh -t root@10.79.0.7
/opt/ai-aggregator/cliproxyapi --help
```

Check Unix user, config, service, and auth mount for the target instance:

```bash
cpa_id=cpa-codex-01
id "$cpa_id"
test -r "/run/ai-aggregator/$cpa_id.yaml"
```

Service units follow `ai-aggregator-<instance-id>.service`, e.g., `ai-aggregator-cpa-codex-01.service`:

```bash
systemctl is-active "ai-aggregator-$cpa_id.service"
findmnt -T "/var/lib/ai-aggregator/cpa/$cpa_id/auth"
stat -c '%U %G %a' "/var/lib/ai-aggregator/cpa/$cpa_id/auth"
```

Confirm the auth directory is owned by the instance user with mode `0700` and that the underlying encrypted volume/mount is ready; `findmnt` alone does not prove encryption. Keep commands interactive—never capture auth URLs, device codes, or callback payloads with `tee`, screen recordings, or CI.

## OpenAI: Codex Device Login

On the current Home-Lab, the Codex device flow opens the device login page inside the AI Desktop remote desktop. SSH only launches CPA and prints the device code; the remote desktop browser completes Google/ChatGPT sign-in.

### Codex-01 Full Steps

Connect to Home-Lab from local terminal window 1:

```bash
ssh -t root@10.79.0.7
```

Run line by line in the Home-Lab root shell:

```bash
cpa_id=cpa-codex-01
cd "/var/lib/ai-aggregator/$cpa_id" || exit 1
systemctl stop "ai-aggregator-$cpa_id.service"
runuser -u "$cpa_id" -- /opt/ai-aggregator/cliproxyapi \
  --config "/run/ai-aggregator/$cpa_id.yaml" \
  --codex-device-login --no-browser
```

The terminal prints output similar to:

```text
Starting Codex device authentication...
Codex device URL: https://auth.openai.com/codex/device
Codex device code: <DEVICE_CODE>
```

The device code is single-use for this login—never copy it into chat, tickets, logs, or screenshots. Leave the SSH window running and do not press Ctrl-C yet.

In the Home-Lab `ai_desktop` remote desktop:

1. Open a browser.
2. Visit the exact `Codex device URL` printed in the terminal; do not rewrite the domain manually.
3. Enter the `<DEVICE_CODE>` printed in the terminal.
4. Sign in with the matrix-assigned account `<codex-account-1-email>`.
5. After authorizing, return to the SSH window and wait for login success / authentication complete.

Once complete, press `Ctrl-C` in SSH to exit the login process, then start the service:

```bash
systemctl start ai-aggregator-cpa-codex-01.service
systemctl is-active ai-aggregator-cpa-codex-01.service
```

Check local auth artifacts, printing filenames only:

```bash
find /var/lib/ai-aggregator/cpa/cpa-codex-01/auth \
  -maxdepth 2 -type f -printf '%P\n'
```

If the browser reports an expired/invalid device code or wrong account, stop the login process and repeat from the start to generate a fresh code—never reuse an old one.

```bash
cd /var/lib/ai-aggregator/cpa-codex-01
runuser -u cpa-codex-01 -- /opt/ai-aggregator/cliproxyapi \
  --config /run/ai-aggregator/cpa-codex-01.yaml \
  --codex-device-login --no-browser
```

The second account uses a completely separate instance and login flow. Verify the account is `<codex-account-2-email>`:

```bash
cd /var/lib/ai-aggregator/cpa-codex-02
runuser -u cpa-codex-02 -- /opt/ai-aggregator/cliproxyapi \
  --config /run/ai-aggregator/cpa-codex-02.yaml \
  --codex-device-login --no-browser
```

Again, open the printed device URL in the AI Desktop remote desktop and enter the newly generated device code—never reuse Codex-01's code or browser session.

## Anthropic: Claude OAuth

### Claude Full Steps

```bash
cpa_id=cpa-claude-01
cd "/var/lib/ai-aggregator/$cpa_id" || exit 1
systemctl stop "ai-aggregator-$cpa_id.service"
runuser -u cpa-claude-01 -- /opt/ai-aggregator/cliproxyapi \
  --config /run/ai-aggregator/cpa-claude-01.yaml \
  --claude-login --no-browser
```

Open the printed authorization URL in the AI Desktop remote desktop browser, verify the account is
`<personal-account-email>`, complete authorization, and return to SSH for the success prompt. If CPA explicitly requests a localhost callback, use the SSH tunnel steps further below.

Press `Ctrl-C` when done, restart the service, and verify:

```bash
systemctl start ai-aggregator-cpa-claude-01.service
systemctl is-active ai-aggregator-cpa-claude-01.service
find /var/lib/ai-aggregator/cpa/cpa-claude-01/auth \
  -maxdepth 2 -type f -printf '%P\n'
```

On failure or wrong account, terminate the process and restart from stopping the service; use a fresh authorization flow each time.

## xAI: Grok OAuth (After Instance Deployment)

Prerequisite: `cpa-grok-01` is declared in GitOps with its Unix user, config file, encrypted auth directory, and systemd unit deployed. Home-Lab does not yet meet this condition.

```bash
cpa_id=cpa-grok-01
cd "/var/lib/ai-aggregator/$cpa_id" || exit 1
systemctl stop "ai-aggregator-$cpa_id.service"
runuser -u cpa-grok-01 -- /opt/ai-aggregator/cliproxyapi \
  --config /run/ai-aggregator/cpa-grok-01.yaml \
  --xai-login --no-browser
```

Follow terminal prompts to open the authorization page in the AI Desktop remote desktop browser (if a URL is printed) and sign in with the approved xAI account. Do not treat an official xAI API key as an OAuth bundle.

After success, press `Ctrl-C`, then run:

```bash
systemctl start ai-aggregator-cpa-grok-01.service
systemctl is-active ai-aggregator-cpa-grok-01.service
find /var/lib/ai-aggregator/cpa/cpa-grok-01/auth \
  -maxdepth 2 -type f -printf '%P\n'
```

Do not execute until GitOps, Unix user, config, auth directory, and systemd unit are provisioned.

## Google: Antigravity OAuth and Gemini CLI

The current CPA Google entrypoint uses Antigravity:

```bash
cpa_id=cpa-antigravity-01
cd "/var/lib/ai-aggregator/$cpa_id" || exit 1
systemctl stop "ai-aggregator-$cpa_id.service"
runuser -u cpa-antigravity-01 -- /opt/ai-aggregator/cliproxyapi \
  --config /run/ai-aggregator/cpa-antigravity-01.yaml \
  --antigravity-login --no-browser
```

Open the printed auth URL in the AI Desktop remote desktop browser, confirm `<personal-account-email>`, and wait for completion in SSH. Press `Ctrl-C`, restart, and inspect:

```bash
systemctl start ai-aggregator-cpa-antigravity-01.service
systemctl is-active ai-aggregator-cpa-antigravity-01.service
find /var/lib/ai-aggregator/cpa/cpa-antigravity-01/auth \
  -maxdepth 2 -type f -printf '%P\n'
```

This authenticates only the CPA Antigravity adapter—it does not log in the standalone Gemini CLI or guarantee every Gemini model is callable.

The current CPA `--help` exposes no standalone Gemini login flag. To sign in to Gemini CLI:

1. Enter the AI Desktop remote desktop and open a terminal as the CodeAgent user.
2. Launch the installed `gemini` CLI and choose Google sign-in from the interactive prompt.
3. Complete Google login in the remote desktop browser and confirm `<personal-account-email>`.
4. Return to Gemini CLI, wait for login to finish, then run a minimal model list or request check.

Do not invent unverified flags like `gemini login`, and never copy `.gemini/config/config.json` or the entire `.gemini/` directory into CPA, Vault, Git, or chat.

## localhost Callback: Mac SSH Tunnel

Only if CPA asks for a localhost callback, forward the exact port it prints from a second Mac terminal. Replace `<port>` with the numeric port:

```bash
ssh -N -o ExitOnForwardFailure=yes \
  -L 127.0.0.1:<port>:127.0.0.1:<port> root@10.79.0.7
```

Keep the tunnel open until login finishes, then close it with Ctrl-C. Callback ports never traverse Caddy/APISIX and are not exposed publicly; verify the actual bind address on the host. If a port conflicts, set `--oauth-callback-port` and update the tunnel accordingly per actual CLI output.

## After Login: Restart -> Verify -> Activate

Start the login process from a working directory accessible to the instance user; running `runuser` directly from `/root` causes Go's `stat .` to fail with `permission denied`. If the CLI reports a port or file conflict, stop only that instance and restore it afterward. The wrapper below guarantees restart on normal failure or interrupt:

```bash
(
  cpa_id=cpa-claude-01
  login_flag=--claude-login
  trap 'systemctl start "ai-aggregator-$cpa_id.service"' EXIT
  systemctl stop "ai-aggregator-$cpa_id.service" || exit 1
  cd "/var/lib/ai-aggregator/$cpa_id" || exit 1
  runuser -u "$cpa_id" -- /opt/ai-aggregator/cliproxyapi \
    --config "/run/ai-aggregator/$cpa_id.yaml" "$login_flag" --no-browser
)
```

Verify status, permissions, and auth file count without printing file contents:

```bash
cpa_id=cpa-claude-01
systemctl is-active "ai-aggregator-$cpa_id.service"
stat -c '%U %G %a' "/var/lib/ai-aggregator/cpa/$cpa_id/auth"
find "/var/lib/ai-aggregator/cpa/$cpa_id/auth" -maxdepth 2 -type f -name '*.json' -printf '.\n' | wc -l
```

Keep OAuth bundles solely inside the instance's local encrypted auth directory—never upload them to Vault, databases, Git, or chat. After CLI login succeeds, run a controlled validator reading credentials to verify the model catalog, one real inference call, streaming, tool calls, and target protocol; avoid writing keys into CLI args or shell history.

The existing host provides the single-channel activation script below; check its `--help`, account, and model first, as it triggers a real inference request and alters Channel state:

```bash
python3 /opt/ai-aggregator/bootstrap/activate-cpa.py --help
python3 /opt/ai-aggregator/bootstrap/activate-cpa.py cpa-codex-01 \
  --model '<actual-model-id>' \
  --confirm-account-email '<codex-account-1-email>' --approve-inference
```

The complete acceptance flow is `stage -> manual OAuth -> validate / smoke test -> activate`. OAuth login runs in CPA; clients subsequently use gateway credentials and agreed upstream authorization—never hand OAuth tokens to clients.

References: [Architecture and Selection](ai-aggregator-gateway-architecture.md), [CPA Project](https://github.com/ai-workspace-lab/CLIProxyAPI). Defer to the deployed binary for exact flags.

## Gateway Access and Routing Chain

```mermaid
flowchart LR
  Client["AI Clients / Agents"] --> GW["Unified AI Aggregator Gateway (APISIX)"]
  GW --> Auth["Auth / OAuth & Quota Control"]
  Auth --> Upstream["Multi-Upstream Model Pool & Circuit-Breaker Fallback"]
```
