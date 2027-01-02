---
title: 'XConnect Zero Cloud: Self-Hosted Gateway / One Onboarding TL;DR'
description: XConnect Zero/Accounts is the single source of truth for networks, devices, invitations, policies, and signed configs. Gateway and One only consume signed configs and run the data plane. A Portal ACK only confirms a config generation and cannot alone prove data-plane connectivity.
entity: xconnect-zero
doc_type: runbook
lang: en
status: published
date: 2026-09-09
category: reference
tags:
- xconnect
- xconnect-zero
- operations
---

# XConnect Zero Cloud: Self-Hosted Gateway / One Onboarding TL;DR

- Status: Draft, updated alongside XConnect One and XConnect Gateway releases
- Date: 2026-09-09
- Scope: UAT and self-hosted Linux Gateway; Linux/macOS/Windows One nodes
- Acceptance: exact peer handshake, authorized private ping, and private HTTP all pass simultaneously

## Objective and Security Boundaries

XConnect Zero/Accounts is the single source of truth for networks, devices, invitations, policies, and signed configurations. Gateway and One only consume signed configurations and run the data plane. A Portal ACK only confirms that a given config generation was acknowledged—it cannot by itself prove data-plane connectivity.

Never write short-lived invitations, device credentials, WireGuard private keys, TLS private keys, Vault values, or real production addresses into Git, shell history, CI arguments, or this runbook.

## One's Product Goal: Connect to a Gateway in One Command

The product responsibility of the XConnect One CLI is to encapsulate the complexity of connecting to a Gateway across platforms. Users should only install One, confirm an invitation in Zero Portal, and run join, status, and leave—never hand-editing Xray JSON, WireGuard peers, keys, ports, routes, or systemd/Windows service definitions.

```text
Install One
  → xconnect join (short-lived invite or approved self-registration)
  → xconnect status
  → xconnect sync (config updates / renewal)
  → xconnect leave
```

The target `join` / `sync` commands must carry identical semantics on macOS, Linux, and Windows:

- Verify platform privileges, external runtime availability, and signed config;
- Generate and protect local keys, Xray transport, WireGuard config, and runtime state;
- Use a local transport adapter to carry WireGuard UDP into the Gateway's VLESS/TLS;
- Start, restart, and stop only the Xray/WireGuard runtimes owned by One via platform adapters;
- Read back the exact peer handshake, report private-network reachability, and ACK the applied result.

One does not act as a Gateway, issue configs, mutate Zero policies, or take over XConnect APP. The app may invoke One via a plugin later without altering the standalone CLI's security boundary.

Current `v0.1.9` is transitional: the CLI already handles signed configs, keys, generation, startup, and ACKs, but node admins must still preinstall external Xray/WireGuard. Future releases will ship verified managed runtimes and macOS/Linux/Windows service adapters to eliminate those manual prerequisites.

## Installation Entry Points

Installers only download, verify, and install the CLI binary; they do not join a network, start Xray/WireGuard, create device private keys, or read Vault.

```sh
# Gateway (Linux)
curl -fsSL https://install.svc.plus/xconnect-gateway | \
  XCONNECT_GATEWAY_VERSION=v0.1.5 bash

# One (Linux/macOS)
curl -fsSL https://install.svc.plus/xconnect-one | \
  XCONNECT_ONE_VERSION=v0.1.9 bash
```

On Windows, use an elevated PowerShell prompt:

```powershell
$env:XCONNECT_ONE_VERSION = 'v0.1.9'
irm https://install.svc.plus/xconnect-one.ps1 | iex
```

Before release, `install.svc.plus` must serve only reviewed install scripts and pull matching-version assets plus `SHA256SUMS` from approved Releases or internal mirrors. Private mirrors use the corresponding `XCONNECT_*_RELEASE_BASE_URL` overrides.

## macOS One

Once the Homebrew formula is merged and released:

```sh
brew install --formula \
  https://raw.githubusercontent.com/ai-workspace-xstream/XConnect-One/main/Formula/xconnect-one.rb

brew install xray wireguard-tools wireguard-go
```

Then confirm the runtime:

```sh
XCONNECT_BIN="$(brew --prefix)/bin/xconnect"
sudo "$XCONNECT_BIN" diagnose --state-dir /var/lib/xconnect-one
```

Run initial enrollment inside a protected shell using a short-lived invite. Prefer XConnect One's macOS join script so the invite never hits shell history:

```sh
XCONNECT_BIN="$XCONNECT_BIN" \
XCONNECT_STATE_DIR=/var/lib/xconnect-one \
bash /path/to/xconnect-one-macos-join.sh /path/to/handoff.json
```

`join` creates protected local state and WireGuard keys, completes Zero enrollment, fetches and verifies the signed config, generates external Xray transport/WireGuard configs, starts runtimes, and sends an ACK. Use `sync` for updates and `down` to stop. Do not use offline cached `up` for recovery.

```sh
sudo "$XCONNECT_BIN" sync --state-dir /var/lib/xconnect-one
sudo "$XCONNECT_BIN" status --state-dir /var/lib/xconnect-one
sudo "$XCONNECT_BIN" down --state-dir /var/lib/xconnect-one
```

## Linux Gateway

First inject from Vault using protected permissions:

```text
/etc/xconnect-gateway/tls.crt
/etc/xconnect-gateway/tls.key
```

Preinstall `xray`, `wireguard-tools`, and the systemd environment from trusted sources. Then:

```sh
sudo /usr/local/bin/xconnect-gateway diagnose
sudo /usr/local/bin/xconnect-gateway init \
  --state-dir /var/lib/xconnect-gateway \
  --controller https://accounts-uat.example \
  --gateway-id gw-uat-1

# After confirming the Gateway public key in Zero Portal, use its short-lived invite.
sudo /usr/local/bin/xconnect-gateway join \
  --state-dir /var/lib/xconnect-gateway \
  --gateway-id gw-uat-1 \
  'xconnect://join/SHORT_LIVED_INVITE'

sudo /usr/local/bin/xconnect-gateway up \
  --state-dir /var/lib/xconnect-gateway \
  --tls-cert /etc/xconnect-gateway/tls.crt \
  --tls-key /etc/xconnect-gateway/tls.key
```

`up` verifies the Gateway signed config, writes protected runtime files, starts external Xray and WireGuard, and sends an ACK.

## WireGuard-over-VLESS and Verification

```text
One WireGuard
  → One local Xray transport
  → VLESS/TLS/XUDP
  → Gateway Xray
  → Gateway local UDP 127.0.0.1:51820
  → Gateway WireGuard
  → Authorized private network resource
```

The Gateway serves VLESS/TLS externally (typically TCP 443) and does not expose public WireGuard UDP. One's WireGuard Endpoint points at its local Xray transport adapter; clients behind NAT require no inbound ports.

```sh
# One
sudo "$XCONNECT_BIN" status --state-dir /var/lib/xconnect-one
sudo wg show xconone0 latest-handshakes
ping -c 3 10.77.0.1
curl --fail --max-time 10 http://10.77.0.1:8080/uat/run

# Gateway
sudo /usr/local/bin/xconnect-gateway status --state-dir /var/lib/xconnect-gateway
sudo wg show xconnect0 latest-handshakes
sudo systemctl is-active xconnect-gateway-xray.service
sudo ss -lntp | grep ':443'
```

Passing requires all of the following simultaneously: Gateway/One runtimes healthy, exact peer handshake fresh, private ping succeeding, and private HTTP returning the validation marker for this run.

## Code and Detailed Documentation

- [XConnect One](https://github.com/ai-workspace-xstream/XConnect-One): cross-platform CLI, installers, and runtime details.
- [XConnect Gateway](https://github.com/ai-workspace-xstream/XConnect-Gateway): Linux relay and Xray/WireGuard runtime details.
- [XConnect One Self-Hosted Install & Validation](https://github.com/ai-workspace-xstream/XConnect-One/blob/main/docs/self-hosted-install-and-validation.md).
- [XConnect Gateway Self-Hosted Install & Validation](https://github.com/ai-workspace-xstream/XConnect-Gateway/blob/main/docs/self-hosted-install-and-validation.md).
