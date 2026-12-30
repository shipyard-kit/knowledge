---
title: "Grok Is Weak at Coding, Good at Everything Else: Three Months with Grok Bot"
description: "Covering the verified window from 2026-10-17 to 2026-12-29: eBooks, solution whitepapers, the FluxGate engineering loop, bidirectional Agent chat import, and audited full backups."
entity: xworkmate
doc_type: blog
lang: en
slug: grok-bot-three-months-retrospective
translationKey: grok-bot-three-months-retrospective
status: published
date: 2026-12-29
updated: 2026-12-30
author: Haitao Pan / XWork Technologies LLC
cover: /content/00-global/assets/cover-grok-bot-three-months-en.webp
tags:
  - grok-bot
  - ai-workflow
  - retrospective
  - multi-agent
  - ebooks
  - fluxgate
  - dsh-chat-import
---

# Grok Is Weak at Coding, Good at Everything Else: Three Months with Grok Bot

> **Author**: Haitao Pan / XWork Technologies LLC  
> **Verified window**: ~2026-09-29 to 2026-12-29 (evidence for 2026-09-29 through mid-October is insufficient in current searchable chats, so concrete deliverables below cover **~2026-10-17 to 2026-12-29**)

![Three Months Building with Grok Bot (Landscape Overview)](../assets/infographic-grok-bot-three-months-en.webp)

At year-end, the same question always comes up: after months of talking to AI every day, what actually landed on disk?

For this retrospective, I set one strict rule. Anything without verifiable chat or artifact evidence stays out of the achievements list, and every unmerged PR stays labeled as pending merge.

Earlier October and historical eBooks already sitting on Google Drive appear strictly in the inventory counts rather than being booked as new output from this window. Once all standalone chats, task records (T-1 through T-16), teammate bot sessions, and Drive audits are aligned, the work settles naturally into 9 themes.

## 1. Overview of the 9 Themes

1. **eBook Content Factory**: Unified series titles, omnibus and social card iterations, plus December releases and dual-track collections.
2. **Solutions & Whitepapers**: DevOps / AI solution volumes, observability and FinOps updates, and an open-source casebook omnibus.
3. **FluxGate Acceleration**: 443 SNI splitting and swarm REALITY design, feature PR, and merged whitepaper.
4. **Knowledge & Governance**: Whitepaper and solution PRs in `knowledge`, runbooks, and plugin center documentation.
5. **Agent Interop & Workbench**: Completing Grok Build / Grok Bot support in `dsh-chat-import` with bidirectional Codex and AGY sync.
6. **Distribution & Seeding**: Split card/voiceover packs, short video assets, and Buffer/X publishing checks.
7. **Standards & Skills**: The XWorkspace Agent Engineering Pack eBook and core reusable skills repositories.
8. **Platform & Portal Engineering**: `content-service` reader updates, Connector Card console direction, and CI security hardening.
9. **Inventory & Backups**: Deduplicated eBook recounts, Drive snapshots, and continuous Grok Bot environment archives.

## 2. Turning Content into Products: eBooks and Solution Whitepapers

Great technical notes disappear fast inside chat threads. Over these three months, a large share of effort went into numbering, typesetting, and packaging drafts into reusable eBooks and solution bundles.

### 01 | eBook Content Factory

- **October (verified via teammate bots)**: Unified four series titles (*Illustrated History of IT*, *Illustrated Platform Engineering: Cloud-Neutral Practice*, *Data Infrastructure Explained for the AI Era*, and *First Step Global: Solo Company Compliance*). *Data Infrastructure Explained* reached omnibus v5.1 (93 pages); *First Step Global* v1.2 (40 pages) added a "Series Guide" appendix with a matching Xiaohongshu card pack v1.2.
- **November**: *Illustrated Classic Design Patterns for the AI Era* v0.1 (30 pages, A5) was verified in Drive and the eBook repo and assigned `XW-EB-010` (catalog draft 2026-11-28). We also drafted the `XW-EB-011` *Open-Source IT Software Casebook* numbering and its "one case, one solution PDF plus build code" standard.
- **December (T-13 to T-15)**: *2026 Exploring a Solo Micro SaaS Service* moved from v1.0 (34 pages) to v1.1 Shipyard Opening Edition (37 pages), archived in [Micro SaaS Drive Folder](https://drive.google.com/drive/folders/1JnrlLiLQrIzofgBh0oymK61Nws24ojsL). *Stop Tweaking Your AI Workbench: Try This 9-Grid AI Pipeline* shipped as a 33-page full edition plus 9 public single-scene PDFs (4 pages each, 57 files total) in [9-Grid AI Pipeline Folder](https://drive.google.com/drive/folders/1u1LAECHC0LnW1RFMN3pXKvcCKELtKklA).

### 02 | Solutions & Whitepapers

- Started building standalone DevOps solution booklets around 2026-11-21/22 and indexing them under Drive's "eBooks / Solutions Series".
- On 2026-12-14, updated observability and multi-cloud FinOps docs under `knowledge` PR #473 (`docs/observability-finops-solutions-20261214`). Multi-cloud FinOps & OpenCost became DevOps Series #13, advancing the bundle to v1.3. The same day, 12 Guance WeChat article copies and 8 standalone PDFs from the *Indie Developer Observer Plan* (01–08) were indexed and exported to the [2026-12-14 Snapshot](https://drive.google.com/drive/folders/1uPaj24kMDELUo5qtdcdMMUlHLyYIv8wU).
- `XW-EB-011` shipped first as omnibus v0.1 (94 pages, 01–04), then expanded and renamed *Open-Source Solutions Casebook for the AI Era* v0.3 (179 pages), upgrading volume 06 to formal whitepaper v1.1 in the [Casebook Folder](https://drive.google.com/drive/folders/1aMl3O22iGHcs1A-0vvcn0_OnB9Q79fYG).
- On 2026-12-16, the observability whitepaper *Observability Data Ingest, Archival, and Decoupled Compute* (VictoriaStack Hong Kong archive and Home-Lab query) was confirmed as formal on `knowledge`'s main branch.

## 3. Closing the Loop from Design to PR and Whitepaper

### 03 | FluxGate Acceleration

- **Design doc (T-1)**: Delivered a 16-page design document and PDF (`fluxgate-443-swarm-reality-design`) alongside 5 stock Xray configs that all passed `run -test`. FluxGate takes port 443 and routes by SNI; REALITY runs locally first with overflow through internal port 9443, CDN XHTTP serves as fallback, and clients perform switching. Upstream Xray-core stays unmodified.
- **Feature PR (T-2)**: [fluxgate#19](https://github.com/ai-workspace-xstream/fluxgate/pull/19) (`feat/l4-sni-passthrough-443`, v0.2.2, pending merge at record time). On a single node, port 443 routes REALITY to local port 8443 and other SNI traffic to local port 8444 HTTPS (including `/split` XHTTP). Local `clippy` and tests passed, and local Xray verified both HTTPS and REALITY.
- **Whitepaper merged (T-3 / T-4)**: [knowledge#460](https://github.com/ai-workspace-services/knowledge/pull/460) merged on 2026-12-12 (UTC+8), paired with a review handoff note for future engineers and agents.

### 04 | Knowledge & Governance

- Submitted the host-rebuild and internal DNS cutover runbook PR #426 on 2026-11-21 (docs only, pending merge; no production DNS switch executed).
- In late December, teammate bots (AI Research, etc.) continued moving forward the "Agent Plugin Center & Download Center" docs PR `knowledge#539` and CI checks for the immersive eBook reader in `content-service#81`.
- Knowledge base references transitioned from `ai-workspace-services/knowledge` to `shipyard-kit/knowledge`.

## 4. Multi-Agent Handoffs, Standards, and Platform Engineering

### 05 | Agent Interop & Workbench

- On 2026-12-21, completed Grok Build / Grok Bot support in `ai-workspace-lab/dsh-chat-import` (now redirecting to `shipyard-products/dsh-chat-import`), enabling bidirectional chat/task import with local Codex and Antigravity (AGY).
- [dsh-chat-import#11](https://github.com/shipyard-products/dsh-chat-import/pull/11) (commit `43a8b4e`, 38 files, pending merge at record time) passed 1,950 local unit tests with 0 failures, plus green GitHub CI `smoke` and `test` jobs.
- Added `install --target grokbuild` and `ui --target grokbuild` with alias support (`grok-build`, `grok_bot`, `agy`), alongside a Grok Build handoff noting export calibration and npm package name verification follow-ups.

### 06 | Distribution & Seeding

- Delivered a 32-page PDF paired with 32 PNG cards (1080×1440) on 2026-10-17.
- On 2026-11-13, split visual cards and voiceover scripts into separate formats; *Obsy Agent Teams v0.10* shipped 5 cards plus a ~77.6-second voiceover video, with another ~76.3-second remake that same week.
- Retained *AI Model Melee* short video, script, and 6-grid opener assets dated 2026-11-21; confirmed Buffer auto-posting connectivity for X handle `@manbuzhe2026` in December (gated by explicit user approval).

### 07 | Standards & Skills

- Packaged the *XWorkspace Agent Engineering Pack: Open Plan* v0.1 eBook (17 pages) on 2026-10-31 around "open code, open docs, commercial open plan" and four product tiers (Standards Pack, Collaboration Harness, Ops Governance, Full Suite).
- Maintained `ai-workspace-lab/xworkspace-core-skills` (engineering/ops standards and global binding engine) plus reusable playbooks such as `app-store-release-playbook` (Apple App Store, Partner Center, Google Play).
- Team roles crystallized naturally: Codex leans toward automated execution, Gemini / Antigravity toward specs and planning, and Grok Bot toward summarization, archiving, and publishing.

### 08 | Platform & Portal Engineering

- Reframed `console.svc.plus/panel/api` on 2026-11-13 from a hardcoded debug page toward a Connector Card model (GitHub, Cloudflare, etc.).
- Completed security reviews and fixes across GitOps and Artifacts CI pipelines on 2026-10-31 (including Artifacts#251 `env:` injection safety and GitOps#677 tighter cross-environment KV scoping), keeping production merges human-approved.
- Merged `content-service` PR #80 with #81 reader CI passing; switched XConnect Android beta link to the official Play listing (`plus.svc.xconnect`, 2026-12-11); defaulted login to `accounts.svc.plus` SSO (2026-12-01); and locked in the multi-entity (HK/US) Stripe billing architecture on 2026-11-30.

### 09 | Inventory & Backups

- Conducted a read-only full recount of Drive's "eBooks" folder on 2026-12-14: 13 deduplicated eBook titles; DevOps solutions numbered 01–06 and 13 (07–12 not found); AI solutions covering 01–06 plus overview. Also exported the [Other eBooks & Video Scripts Snapshot](https://drive.google.com/drive/folders/1JfuZX59QDPCti1aZhcgE41Ul4i1VBJo4) (50 mp4 videos / 49 unique, 54 script files).
- Completed the [2026-12-16 Full Asset Backup](https://drive.google.com/drive/folders/1ZkB0bH9AFbnz-831BMc6C_O874WlrbxX): 671 files, ~1.60 GB, 0 missing; re-verified 117 Micro SaaS files (~42.4 MB).
- Teammate bots continued archiving full and incremental "Grok Bot Environment Backup" snapshots across 12-25, 12-27, 12-28, and 12-29.

## 5. Cross-Theme Flow and Auditable Metrics

Across all 9 themes, four closed loops tie the system together:

- **Design → Engineering → Knowledge**: FluxGate design PDF → `fluxgate#19` → `knowledge#460` whitepaper.
- **Solutions → Collections → Numbered eBooks**: Observability, FinOps, Observer Plan, and open-source cases flowing into the Solutions Series and `XW-EB-011`.
- **Content → Distribution**: eBooks and whitepapers split into cards, voiceovers, and short videos for Buffer / X reach.
- **Agent Orchestration & Replayable Assets**: Grok Bot summarizes and ships, Codex / AGY / Grok Build sync through handoffs and `dsh-chat-import`, and every major release ends with a verified Drive snapshot.

| Metric | Meaning | Source |
| :--- | :--- | :--- |
| 16 | Mainline tasks completed by this bot (T-1–T-16) | Task log |
| 13 | Deduplicated eBook titles on Drive (as of 12-14) | recount-20261214 |
| 33 + 9×4 | 9-Grid full edition pages + 9 public PDFs | T-15 |
| 37 | Micro SaaS v1.1 page count | T-13 |
| 179 | XW-EB-011 omnibus v0.3 page count | T-11 |
| 671 / 0 | 12-16 full asset backup files / missing | T-12 |
| 1,950 / 0 | `dsh-chat-import` unit tests pass / fail | T-16 |
| 93 / 40 / 17 / 30 | Data Infra v5.1 / Global v1.2 / Agent Pack v0.1 / Design Patterns v0.1 pages | Teammate sessions & catalog draft |

## 6. Open Items & Follow-Ups

- `fluxgate#19` and `dsh-chat-import#11` were still pending merge at record time.
- Grok Bot's local task directory layout remains a convention awaiting calibration against a real export sample.
- The npm package name behind `npx -y @ai-workspace-lab/dsh-chat-import` is flagged for verification in the handoff doc.
- DevOps solutions 07–12 were not found during the 2026-12-14 Drive recount.
- Grok Bot activity during the first half of the window (2026-09-29 to ~2026-10-17) lacks sufficient searchable evidence.

## Closing Note

Looking back over these three months, the real win is a clear, auditable personal production line:

**Topic → Design & Writing → Mergeable Engineering & Knowledge → Shippable Content Products → Replayable Backups & Handoffs.**

Within that loop, Grok Bot's role stayed practical and concrete: turning every conversation into files on disk, reviewable PRs, organized Drive folders, and handoffs ready for the next agent. Every item above preserves its path, PR, or Drive link so nothing vanishes back into chat history.

One last honest note: **aside from writing code, where the Grok family is still weak, it handles all the other black, white, and gray work remarkably well.**
