---
title: Development Environment Toolchain (macOS / Windows / Linux / Grok Bot Remote Dev Host)
description: "Updated: 2026-10-26. The macOS and Windows columns list common installation methods with unverified specific versions; the final column lists verified versions measured on the Grok Bot remote dev host (Debian Linux)."
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Development Environment Toolchain (macOS / Windows / Linux / Grok Bot Remote Dev Host)

> Updated: 2026-10-26. The macOS and Windows columns list common installation methods with unverified specific versions; the final column lists verified versions measured on the Grok Bot remote dev host (Debian Linux).

| Tool | macOS | Windows | Linux (Debian/Ubuntu) | Grok Bot Remote Dev Host |
|---|---|---|---|---|
| git | Built-in / `brew install git` | `winget install Git.Git` | `apt install git` | 2.47.3 |
| gh | `brew install gh` | `winget install GitHub.cli` | Official apt repo | 2.103.0 |
| kubectl | `brew install kubectl` | `winget install Kubernetes.kubectl` | Official binary | v1.37.1 |
| helm | `brew install helm` | `winget install Helm.Helm` | Official install script | v3.22.1 |
| flux | `brew install fluxcd/tap/flux` | `choco install flux` | Official install script | 2.9.6 |
| terraform | `brew install hashicorp/tap/terraform` | `winget install Hashicorp.Terraform` | HashiCorp apt repo | v1.17.0 |
| vault | `brew install hashicorp/tap/vault` | `winget install Hashicorp.Vault` | HashiCorp apt repo | v2.2.1 |
| jq / yq | `brew install jq yq` | `winget install jqlang.jq MikeFarah.yq` | apt / Official binary | 1.7 / v4.54.1 |
| psql | `brew install libpq` | PostgreSQL installer | `apt install postgresql-client` | 17.11 |
| curl / openssl | Built-in | curl built-in; openssl installed separately | apt | 8.14.1 / 3.5.7 |
| ssh | Built-in | Built-in OpenSSH | `apt install openssh-client` | 10.0p2 |
| Local K3s cluster | Requires k3d or colima | Requires WSL2 + k3s or k3d | Native install script | v1.37.1+k3s1 (with Flux) |

## Remote Dev Host Notes

- No systemd: K3s runs as a background process and must be started via the startup script after a reboot.
- Networking: flannel `host-gw` backend (vxlan is not supported in this environment), with traefik disabled.
- Two kubeconfig contexts: `box-k3s` (local) and `dev-k3s-v5` (non-production Dev host, retrieved over SSH).
- No keys, host addresses, or credentials are recorded in this document.
