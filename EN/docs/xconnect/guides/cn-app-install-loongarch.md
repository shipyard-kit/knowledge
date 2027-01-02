---
title: CN Environment LoongArch Overseas Software Installation and Repository Extension Guide (Reserved)
description: 'Status note: This document is a reserved guide for overseas software installation, mirrors, and ecosystem extensions on LoongArch (loong64) systems (such as Loongnix, Debian loong64, and Arch Linux for LoongArch), to be expanded as client and repository support matures.'
entity: xconnect
doc_type: guide
lang: en
status: published
tags:
  - xconnect
  - architecture
---

# CN Environment LoongArch Overseas Software Installation and Repository Extension Guide (Reserved)

> **Status note**: This document is a reserved guide for overseas software installation, mirrors, and ecosystem extensions on **LoongArch (`loong64`)** systems (such as Loongnix, Debian loong64, and Arch Linux for LoongArch), to be expanded as client and repository support matures.

---

## 1. Support Scope and Platform Boundary Statement

- **Supported and reserved scope**: Windows, macOS, Linux (including `x86_64` / `arm64`, plus **LoongArch** reserved here), iOS, and Android (stock / near-stock and mainstream unrestricted ecosystems).
- **Out of scope**: Other proprietary domestic OS ecosystems (including Huawei / HarmonyOS, etc.) are outside the scope of support.
  > *"Those who chose to stay 'far ahead' shouldn't casually look into the distance."*

---

## 2. Mirror and Repository Expansion Directions (Reserved)

1. **Loongnix / Debian `loong64` mirrors**:
   - Prefer official or domestic university mirrors (such as Tsinghua TUNA and USTC) offering `loong64` packages to avoid timeouts against direct overseas sources.
   - If domain resolution fails, consult the [Linux DNS Cache Cleanup and Fix Guide](dns-cache-cleanup-and-fix-linux.md) to set DNS to `1.1.1.1 / 8.8.8.8`.
2. **Arch Linux (`loong64`)**:
   - Track community-maintained `loong64` mirror repositories and `pacman` source configurations.
3. **Cross-architecture compatibility and containers (LATX / Containerization)**:
   - For overseas tools without native `loong64` builds yet, future updates will add **LATX binary translation** and **container (Docker / Podman)** execution and proxy guidance.
