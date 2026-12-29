---
title: jp-xconnect Memory and Log Optimization Analysis Report
description: Review of Caddy log amplification triggered by canceled XHTTP requests, journald retention governance, Vector memory optimization, and credential risk remediation.
entity: xconnect
doc_type: reference
lang: en
slug: jp-xconnect-memory-log-optimization-20261010
status: reported-results-pending-follow-up
date: 2026-10-10 20:28:00+08:00
author: Haitao Pan
category: performance-optimization
tags:
- xconnect
- xray
- caddy
- vector
- observability
- linux-runtime
---

# jp-xconnect Memory and Log Optimization Analysis Report

Follow-up full upload verification: [XConnect Free Node Large File Upload Benchmarks and Optimization Acceptance (2026-10-18)](xconnect-free-proxy-upload-acceptance-20261018.md), covering 1–512 MB dual-mode tests across JP/SG/US nodes.

October 10, 2026 · Haitao Pan · Timezone: Asia/Shanghai

## Conclusions and Scope of Evidence

The primary issue on `jp-xconnect` is log amplification combined with unconstrained retention policies. Available data shows no clear memory leak: prior to optimization the system still had approximately `1143M` available, improving to approximately `1264M` after log governance. Caddy, journald, and Vector memory usage all improved, though Caddy had only been observed for 44 minutes post-restart—not long enough to completely rule out leaks or prove long-term steady state.

This report is compiled from operator-provided investigation logs and two follow-up checks. Host metrics, script behaviors, and PASS outcomes reflect those records; preparing this document did not involve re-logging into the host or retrieving the three script source files, the full 11-item checklist, or raw samples. General mechanics are supplemented from official documentation; open action items do not imply execution during this documentation pass.

Current priorities are revoking and rotating the leaked billing token, confirming Vector configuration and TLS/authentication behavior, and then completing memory trend observation and codifying log governance at the source. Downsizing to a 1G instance still requires independent capacity acceptance; Caddy will not be replaced at this time.

## Issue Pipeline

Recorded Caddy WARN entries show `aborting with incomplete response … reading: context canceled`, upstream `unix//dev/shm/xray.sock`, request path XHTTP `/split/<uuid>`, and duration under 1 ms. Roughly 30–220 entries occurred per minute at 2–5 KB each, with full request headers (Referer / `x_padding`) accounting for most of the text.

```text
XHTTP client cancels downstream GET
  → Caddy reverse_proxy logs WARN with full request headers
  → journald persists log
  → rsyslog writes to syslog
  → Vector reads, processes, and ships to VictoriaLogs
```

Based on recorded samples, cancellation behavior matches the XHTTP request lifecycle, making log noise the primary governance target. Not all proxy WARNs can be declared harmless solely because of `context canceled`; they must be evaluated alongside error rate, latency, completion rate, and real client connectivity.

Raw log input is estimated at 60–1100 KB/minute based on line count and per-line size, not measured wire traffic. Multi-layer retention and forwarding further amplify disk writes and processing overhead. Log serialization, buffering, and connection state are plausible explanations for Caddy's memory shifts, though no pprof evidence exists yet to quantify each contributor.

## Pre-Optimization Baseline and Memory Definitions

| Process | Recorded Usage | Uptime | Assessment |
| --- | --- | --- | --- |
| Caddy | RSS 167M; cgroup 205M | 1h46m | Both log noise and proxy runtime state need inspection |
| Vector | RSS 137M; another sample 134M | 1h44m | Need to separate fixed overhead, batch, buffer, and input volume |
| Two Xray processes | RSS 66M + 32M | 7m | No anomaly seen in current sample |
| systemd-journald | RSS 63M; journal disk ~1.0G | 7d | Disk retention is oversized; RSS and disk usage are distinct metrics |
| Vault | RSS 50M | 2d | No anomaly seen in current sample |
| blackbox / process / node exporter | RSS 28M / 23M / 21M | Not recorded | Must be included in downsizing memory budget |

Seeing only `64M` under `free` does not mean only `64M` remains available for applications; always check `available`, swap, memory pressure, and OOM counters. Recorded `buff/cache` was `1250M`, though not all of it can be assumed immediately reclaimable. `shared=0` alone also does not prove where journal files are stored; inspect journald's `Storage` configuration and actual usage under `/var/log/journal` and `/run/log/journal`.

RSS and cgroup memory usage are not directly comparable. This document preserves the original `M`/`G` units without injecting unverified byte conversions; future samples should record RSS, PSS (if available), cgroup `memory.current`, and system `available` under fixed sampling windows and loads.

## Implemented Governance (Per Operator Records)

### Caddy and journald

`log-tune.sh` backs up to `/root/log-tune-backup-<timestamp>` prior to execution and is reported as repeatable. Global Caddy configuration excludes `http.handlers.reverse_proxy` from the default logger and routes it to a dedicated ERROR-level logger; it runs `caddy validate`, reloads on success, and restores automatically on validation failure. Caddy was then restarted to release old process memory; restarting interrupts active connections.

This policy suppresses **all** WARNs from that logger, not only canceled requests. When rolling out elsewhere, preserve ERROR logs and proxy monitoring, and verify no other diagnostically valuable WARNs are lost.

Added `/etc/systemd/journald.conf.d/90-limits.conf` setting `SystemMaxUse=300M`, `MaxRetentionSec=14day`, and `RuntimeMaxUse=64M`, with compression and rate limiting enabled (exact compression and rate-limit values were not provided). Vacuumed existing journals, deleted rotated logs older than 14 days under `/var/log` (`.gz`, `.1`, `.old`), and ran `apt-get clean`.

These deletions cannot be restored from configuration backups. Before rolling out to other hosts, confirm retention policies, verify required historical logs are archived, and confirm deletion targets are strictly expendable rotated logs.

### Vector

The main text states `vector-tune.sh` was executed and Vector restarted (RSS 118M at 26 minutes), while the original appendix and TODO list still mark it as "pending." Consolidated record: **reported as executed in the main text, while config writes and systemd limits remain pending verification**; do not blindly re-run it as a substitute for state inspection.

| Item | Reported Proposed/Applied Change | Evidence Pending Verification |
| --- | --- | --- |
| internal_metrics | `scrape_interval_secs = 30` | Actual source configuration |
| system_logs / process_logs | Drop `reverse_proxy` logs; truncate other records to 4KB | VRL rules, length definition, and log samples |
| VictoriaLogs sink | 1MB batch, 500-event memory buffer | Actual sink type, parameter names, and version compatibility |
| docker_logs | Removed when Docker is not running; `KEEP_DOCKER=1` retains it | Container log collection needs and actual source config |
| Worker threads & systemd | `VECTOR_THREADS=1`, MemoryHigh 150M, MemoryMax 250M | Environment variables, drop-in file, cgroup, and restart/OOM history |

The record notes the script checks TOML, modifies a copy, validates with `vector validate`, applies changes, and automatically rolls back if Vector is not healthy within 10 seconds of restart, storing backups in `/root/vector-tune-backup-<timestamp>`. Because the script source was not attached, these safeguards are not considered source-audited.

A 500-event buffer limits event count, while a 1MB batch bounds a separate stage; do not equate the process memory budget directly to their sum. Vector's sink count, batch size, and buffer size affect memory; the breakdown of the remaining 118M remains unmeasured. ([Vector sizing guide](https://vector.dev/docs/setup/going-to-prod/sizing/))

The original notes attributed the remaining usage to fixed runtime overhead and memory mapping of the 512MB billing disk buffer. Disk capacity is not RSS capacity; whether mmap is used and how much is resident require process maps and buffer metrics to verify, so this remains a hypothesis. ([Vector buffering model](https://vector.dev/docs/architecture/buffering-model/))

## Results and Two Follow-Up Checks

Both recorded verification runs reported `PASS 11 / WARN 0 / FAIL 0`, covering HTTPS 200, certificate validation, Caddy-to-Xray socket health, and zero ERRORs in the last 10 minutes. This supports service availability within the check window, though an HTTPS homepage 200 does not replace full XHTTP client and tunnel functional acceptance.

| Metric | Before | First Follow-Up | Second Follow-Up (20:28) |
| --- | --- | --- | --- |
| Caddy log rate | 30–220 lines/min | Reported as 0 | Only 1 line in last 20 min |
| journal disk usage | ~1.0G | 298M | 306M |
| Caddy RSS | 167M | 71M (5m post-restart) | 108M (44m post-restart) |
| journald RSS | 63M | 11M | 25M |
| Vector RSS | 134–137M (different samples) | 134M | 118M (~26m post-change) |
| Xray RSS | 66M + 32M | 64M + 29M | 65M + 29M |
| System used / available | 721M / 1143M | 589M / 1275M | used ~600M / available 1264M |
| Root partition | Not provided | 4.4G / 7.7G (reported 60%) | No new sample |

In the second sample, `available` rose by ~121M vs. baseline (~132M in the first follow-up). Vector dropped from 134M to 118M (~12%), falling short of the earlier 60–80M estimate. Caddy climbed from 71M (5m post-restart) to 108M (44m post-restart), requiring continued observation rather than taking the post-restart low as steady state.

306M exceeds the 300M target but remains within the script's stated 10% tolerance (330M). Verification output should state "306M > 300M, within acceptance tolerance," not "306M ≤ 300M." Because journald only deletes archived files while active files also count toward disk usage, total size may not immediately drop below the target after vacuuming; the original note's "50M file granularity" requires checking live configuration. ([journald retention mechanics](https://www.freedesktop.org/software/systemd/man/252/journald.conf.html), [journalctl vacuum behavior](https://www.freedesktop.org/software/systemd/man/255/journalctl.html))

## Security Issues and Follow-Up Execution Order

| Priority | Action Item | Completion Evidence |
| --- | --- | --- |
| P0 | Revoke leaked billing token; generate and deploy new token | Old token invalidated, new token has least privilege and billing succeeds; zero credential values in docs or logs |
| P0 | Investigate credential leak path | Configuration outputs, terminal logs, and log access scopes audited and remediated per policy |
| P1 | Restore TLS certificate verification on all three sinks | CA/hostname verification succeeds, no Vector certificate errors, real sink delivery confirmed |
| P1 | Verify literal `Bearer` prefix in observability basic auth | Server auth contract confirmed, real credentials accepted, anonymous/invalid credentials rejected as expected |
| P1 | Audit Vector configuration and limits | `vector validate`, live systemd parameters, RSS/cgroup, zero 401/403/OOM, both logs and billing delivered |
| P2 | Resolve legacy journald `1G / 30day` configuration | Merged config and runtime state confirmed; duplicate declarations cleaned up per ownership |
| P2 | Rotate historical WARNs out of syslog | Check logrotate policy and archival rules before rotating; verify no ongoing repeated input |
| P2 | Fix verification script tolerance message | Clearly display measured value, target, and tolerance; do not claim fixed until source is reviewed |
| P2 | Observe Caddy and Vector steady state | Sample every 5 min for at least 1 hour, recording load/connections/GC/memory; recheck long-term and peak windows |
| P3 | Evaluate 1G instance | No OOM under representative load, log backlog, sink outage, and deploy restart; latency/error rate/headroom meet criteria |

New tokens may be injected via Vault or a controlled runtime environment. If using `/etc/vector/secrets.env`, confirm Vector config references and systemd `EnvironmentFile`, enforce restricted file permissions, and ensure values never appear in diagnostic output; merely creating the file does not switch consumers automatically. This report stores no tokens, passwords, or authenticated response bodies.

## Go Service Memory Tuning and 1G Downsizing

The original statements "Caddy does not need GOMEMLIMIT yet" and "next step: set GOGC/GOMEMLIMIT for Go services" can both hold true: log governance comes first, while Go tuning is a candidate step during downsizing evaluation—not yet implemented.

Establish a measured peak budget for each Go service before tuning individually. Lowering `GOGC` can increase GC CPU overhead; `GOMEMLIMIT` is a soft Go runtime limit, not a hard RSS or cgroup cap, and setting it too low can cause GC thrashing. Do not apply unverified uniform values across all processes. ([Go GC guide](https://go.dev/doc/gc-guide))

Vector runs on Rust/Tokio, so Go's `GOGC`/`GOMEMLIMIT` do not apply. Confirm the runtime and version individually for Vault, Caddy, Xray, agents, and exporters. The current ~600M used comes from a ~2G host; caching, peaks, and co-located deployment processes vary, so this figure alone does not justify approving a 1G downsize.

The 100–130M range for Caddy is only an observation window suggested by the original notes, not a universal healthy threshold. If usage continues climbing under comparable load, collect Go heap/GC stats, connection counts, and pprof profiles.

## Codifying Configuration at Source and Rollout Scope

Codify log levels, journald limits, Vector batch/buffer settings, runtime credential references, and verification messaging into the actual Playbooks templates and roles; declare targets and versions in GitOps. Diff against live configs before codifying so the next deployment does not overwrite manual tuning.

PROD retains the immutable `v*` release tag requirement. Manual SSH / `gcloud ssh` releases must also record the pinned version, exact host, backup path, config diff, service verification, and rollback outcome. The earlier `v2026.10.10-r1` tag addressed Xray stats/exporter fixes and is not evidence that this log optimization is released or rolled out.

The original notes proposed rolling out to `us`, `hk`, and `ph-xconnect`; whether to include SG remains undecided. Establish read-only baselines on each host first, then verify proxy paths, log ingestion, and metric reporting node by node. No changes were executed on other nodes during this pass.

The operator suggested this matches a historical `tky-proxy` issue. This report records it as a similar log/proxy lifecycle symptom; historical metric correlation is insufficient to declare a proven identical root cause.

## Scripts and Rollback Record

| Script | Purpose | Consolidated Status |
| --- | --- | --- |
| `log-tune.sh` | Caddy ERROR logger, journald limits, old log cleanup | Reported executed; source and version pending archive |
| `verify-log-tune.sh` | Read-only check, non-zero exit on FAIL | Reported passing 11 items twice; tolerance message pending fix |
| `vector-tune.sh` | Vector input/batch/buffer/thread and limit tuning | Reported executed in body; config, credentials, and TLS hardening pending audit |
| Go tuning script (filename unprovided) | GOGC/GOMEMLIMIT trial | Reported ready; source, parameters, and execution pending confirmation |

Because the scripts were not attached to the original record, this document neither generates scripts with those names nor treats example commands as authorization to execute them. Vector staying alive for 10 seconds post-restart is only a basic liveness check; sink errors and real data delivery must still be verified.

Rollbacks must select the explicit backup directory created for that change and verify version and file integrity. Restore Caddy config and run `validate` before `reload`; restore only the affected journald files; restore Vector config and drop-in, then run `validate`, `daemon-reload`, and `restart`, followed by functional verification. Never auto-select the "latest" backup lexicographically, and never delete pre-existing drop-ins as a substitute for restoring them.

Because the old credential is compromised, rolling back must not re-enable it. Journal vacuuming, deleted rotated logs, and cache cleanup are not reversible through configuration rollback.
