---
title: CN Environment Linux Overseas Software Installation and Mirror/Repository Configuration Guide
description: In mainland China, the core pain points for Linux software installation are extremely slow or timing-out official repositories (Ubuntu / Debian / Fedora / Arch), apt update errors, and failed pulls from Docker Hub / GitHub / Flathub.
entity: xconnect
doc_type: guide
lang: en
status: published
tags:
  - xconnect
  - architecture
---

# CN Environment Linux Overseas Software Installation and Mirror/Repository Configuration Guide

In mainland China, the core pain points for Linux software installation are **extremely slow or timing-out official repositories (Ubuntu / Debian / Fedora / Arch), `apt update` errors, and failed pulls from Docker Hub / GitHub / Flathub**.

---

## Pain Point 1: Built-in System Repositories (`apt` / `dnf` / `pacman`) Are Slow or Time Out

**Core principle**: Replace the base system repositories with domestic university or cloud mirrors (such as **Tsinghua TUNA**, **Aliyun**, or **USTC**). Daily install speeds typically jump from tens of KB/s to full bandwidth.

### 1. Ubuntu / Debian (APT)
- **GUI (easiest on Ubuntu Desktop)**:
  Open **Software & Updates** → in the "Download from" dropdown select **Other...** → pick `mirrors.tuna.tsinghua.edu.cn` or `mirrors.aliyun.com` → close and reload cache.
- **CLI quick update**:
  After editing `/etc/apt/sources.list` (or `/etc/apt/sources.list.d/ubuntu.sources` on Ubuntu 24.04+), run:
  ```bash
  sudo apt update && sudo apt upgrade -y
  ```
  > Recommended config generator from Tsinghua TUNA: [mirrors.tuna.tsinghua.edu.cn/help/ubuntu/](https://mirrors.tuna.tsinghua.edu.cn/help/ubuntu/)

### 2. Fedora / RHEL Family (DNF)
Fedora uses `metalink` by default, which can assign overseas mirrors inside China. Replace it with TUNA or Aliyun:
- Reference: [mirrors.tuna.tsinghua.edu.cn/help/fedora/](https://mirrors.tuna.tsinghua.edu.cn/help/fedora/)
- Refresh the cache afterward:
  ```bash
  sudo dnf clean all && sudo dnf makecache
  ```

### 3. Arch Linux / Manjaro (Pacman)
- Edit `/etc/pacman.d/mirrorlist` and place TUNA or USTC on the first line:
  ```ini
  Server = https://mirrors.tuna.tsinghua.edu.cn/archlinux/$repo/os/$arch
  ```
- On Manjaro, rank the fastest domestic mirrors automatically in one command:
  ```bash
  sudo pacman-mirrors -i -c China -m rank && sudo pacman -Syyu
  ```

---

## Pain Point 2: Overseas-Only Sources (Flathub, PPA, Docker, GitHub) Blocked or Timing Out

Base OS mirrors only cover core distro packages; **Flathub (Flatpak)**, **Ubuntu PPAs**, **Docker images**, and **GitHub Releases** still require overseas connectivity or dedicated mirrors.

### 1. Flatpak / Flathub Acceleration
If Flatpak installs are painfully slow, switch to the SJTUG or USTC Flathub mirror:
```bash
flatpak remote-modify flathub --url=https://mirror.sjtu.edu.cn/flathub
```
*(To restore the official source: `flatpak remote-modify flathub --url=https://dl.flathub.org/repo/`)*

### 2. Routing the Terminal Through a Proxy (GitHub / PPA / Snap / Docker)
Enabling a proxy in desktop settings **does not automatically propagate to terminals**; export it manually or enable TUN mode in your proxy client:
- **Temporarily proxy the current shell** (assuming local proxy port `7890`):
  ```bash
  export http_proxy=http://127.0.0.1:7890
  export https_proxy=http://127.0.0.1:7890
  ```
- **Note that `sudo` drops environment variables**: pass `-E` when running `sudo apt` or `sudo dnf` (or configure `/etc/apt/apt.conf.d/proxy.conf`):
  ```bash
  sudo -E apt update
  ```
- **Easiest solution**: Enable **TUN (virtual NIC) mode** in your proxy client so all terminal and package-manager traffic is routed automatically.

### 3. DNS Poisoning Causing Name Resolution Failures
If you see `Temporary failure resolving` or abnormal resolution, first follow the [Linux DNS Cache Cleanup and Fix Guide](dns-cache-cleanup-and-fix-linux.md) to set system DNS to `1.1.1.1 / 8.8.8.8` and flush the `systemd-resolved` cache.
