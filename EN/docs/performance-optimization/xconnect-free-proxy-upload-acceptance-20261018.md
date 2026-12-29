---
title: XConnect Free Node Large File Upload Benchmarks and Optimization Acceptance
description: Executes real file uploads against three Free Selfhost PROD nodes to verify transfer correctness under the current policy.levels.0.connIdle=3600 configuration, recording end-to-end latency, throughput, and failure stages. All payloads are random synthetic binary data containing no business files.
entity: xconnect
doc_type: reference
lang: en
slug: xconnect-free-proxy-upload-acceptance-20261018
status: partial-acceptance
date: 2026-10-18
category: performance-optimization
tags:
- xconnect
- xhttp
- upload
- performance
- operations
version: '1.1'
---

# Free Proxy Large File Upload Configuration Acceptance Case (2026-10-18)

## Purpose and Acceptance Scope

Execute real file uploads against three Free Selfhost PROD nodes to verify transfer correctness under the current `policy.levels.0.connIdle=3600` configuration, recording end-to-end latency, throughput, and failure stages. All payloads are randomly generated synthetic binary data containing no business files.

This case validates the VLESS/XHTTP path to a controlled HTTPS receiver and does not represent ChatGPT app uploads or specific client app acceptance; because no paired before/after config trial was executed, improvements from the `connIdle` adjustment cannot be quantified from this run alone.

All three nodes were aligned to `connIdle=3600` via SSH + Playbook, with templates and live configs verified identical. The full remote Linux matrix achieved **58/60 (96.67%)**: `auto` passed 30/30; `packet-up` passed 28/30, failing at US 32 MB and JP 512 MB. Summary conclusion: **`auto` mode passed all sizes up to 32 MB on this Linux test path; large files are not guaranteed to succeed.** A separate local macOS matrix achieved 27/60, demonstrating that this result cannot be generalized across client platforms and network paths.

## Fixed Matrix

- File ladder: 1, 2, 4, 8, 16, 32, 64, 128, 256, 512 MB (`1 MB = 1,000,000 bytes`).
- Proxy modes: `auto`, `packet-up`; executed once per node, mode, and file size (60 items total). Each client reuses the same files and hashes across both modes.
- All three node paths run concurrently, stepping upward by file size within each path; zero retries.
- Per-item hard timeout: 900 seconds; abort if transfer rate stays below 8,192 bytes/s for 60 consecutive seconds; complete all ladder steps and record failures individually without auto-reruns.
- Total planned synthetic upload volume: 6,138 MB. Throughput is affected by cross-region paths and concurrent load and is not a single-node bandwidth ceiling.

| Proxy Under Test | Client Host | HTTPS Receiver Host |
| --- | --- | --- |
| `jp-free-selfhost-prod-v2.svc.plus` | `us-free-selfhost-prod-v2.svc.plus` | `sg-free-selfhost-prod-v2.svc.plus` |
| `sg-free-selfhost-prod-v2.svc.plus` | `jp-free-selfhost-prod-v2.svc.plus` | `us-free-selfhost-prod-v2.svc.plus` |
| `us-free-selfhost-prod-v2.svc.plus` | `sg-free-selfhost-prod-v2.svc.plus` | `jp-free-selfhost-prod-v2.svc.plus` |

End-to-end path: client curl → local ephemeral SOCKS5 → ephemeral Xray client → target node HTTPS/XHTTP `/split` → target Xray VLESS → remote node public HTTPS receiver → Caddy → loopback-only streaming verification receiver.

## Client and Receiver Contract

The client reuses an authorized administrative test identity without creating accounts or modifying entitlements. Node credentials are read only at runtime into `0600` temp configs deleted after completion. This test exercises Free node transport capability, not regular Free user login, authorization, or billing rules.

Test client core: Xray `26.3.27`. Below is the redacted configuration; `RUNTIME_UUID`, `NODE_PUBLIC_IPV4`, `NODE_FQDN`, and SOCKS port are injected inside a temp directory. Linux test processes bind `eth0`; the Mac control sample binds `en0` to avoid traversing an active VPN.

```json
{
  "log": {"loglevel": "warning"},
  "inbounds": [{
    "listen": "127.0.0.1", "port": 19080, "protocol": "socks",
    "settings": {"auth": "noauth", "udp": false}
  }],
  "outbounds": [{
    "protocol": "vless",
    "settings": {"vnext": [{
      "address": "NODE_PUBLIC_IPV4", "port": 443,
      "users": [{"id": "RUNTIME_UUID", "encryption": "none"}]
    }]},
    "streamSettings": {
      "network": "xhttp", "security": "tls",
      "sockopt": {"interface": "eth0"},
      "tlsSettings": {"serverName": "NODE_FQDN", "alpn": ["h2"], "fingerprint": "chrome"},
      "xhttpSettings": {"path": "/split", "mode": "auto"}
    }
  }],
  "policy": {"levels": {"0": {"connIdle": 3600}}}
}
```

Round two changes only the client mode to `packet-up`. Production node services and user configs remain running throughout, with temporary clients operating as separate processes.

The HTTPS receiver reuses existing certificates on all three nodes, creating a unique path and ephemeral auth token per run. Caddy temporarily adds a matching host/path route proxying to a random loopback port. The receiver hashes the body chunk-by-chunk with SHA-256, keeping only byte count, hash, elapsed time, and egress IP—never storing uploaded content. Max body: 512,000,000 bytes.

Success response contract:

```json
{"run_id":"run-id","received_bytes":512000000,"sha256":"synthetic file SHA-256","elapsed_s":0,"egress_ip":"proxy public egress IP"}
```

Each request uses a standard HTTPS POST file stream with no node credentials on the command line. Equivalent reproduction command (`RUNTIME_CURL_CONFIG` supplies the one-time receiver auth header via a `0600` file):

```sh
curl --config "$RUNTIME_CURL_CONFIG" \
  --noproxy '' --socks5-hostname "127.0.0.1:$SOCKS_PORT" --http2 \
  --request POST --upload-file "$PAYLOAD" --header 'Expect:' \
  --connect-timeout 20 --max-time 900 --speed-limit 8192 --speed-time 60 \
  --retry 0 --output "$RECEIPT_JSON" --write-out '%{json}' "$RECEIVER_URL"
```

## Metrics and Pass Criteria

Each item retains curl exit code, HTTP status, SOCKS connect time, target TLS handshake time, TTFB, total duration, actual bytes uploaded, and receiver verification outcome. curl `time_total` captures the full request path excluding file generation and temp core startup. Each curl request opens a new SOCKS/target TLS session; the per-mode core stays running, so the underlying XHTTP connection pool may be reused. Throughput is computed as `speed_upload_bytes_s × 8 / 1,000,000` Mbps. TTFB is curl's raw timing and may include HTTP informational responses, so it is not treated as upload completion time.

An item passes only when all criteria hold: curl exit 0, HTTP 200, sent and received lengths equal file length, SHA-256 matches, and the receiver observes an egress IP belonging to the tested proxy. Failures are classified as SOCKS connect, proxy transport/target TLS, upload stream, target HTTP/response, content integrity, or egress mismatch; deliberately canceled baseline samples are not counted as node failures.

Pass rates represent only passed/executed items in this smoke matrix; with one run per item, they do not establish production SLAs or long-term stability. Throughput is recorded as measured; this case defines no minimum Mbps business SLO.

## Local Mac Control Sample

Initial routing checks detected `utun6`, so the VPN-stacked baseline was stopped. Test clients were then bound exclusively to physical interface `en0`, confirming all three temporary Xray TLS sockets sourced from `en0`.

Over `en0`, uploading 1 MB directly from Mac to the SG HTTPS receiver took 29.602 s (~0.270 Mbps), while uploading 1 MB via JP `auto` took 24.680 s (~0.324 Mbps). Because concurrent test traffic was active, these two samples are not a fair protocol speed comparison; they show that the local-to-WAN path itself can exhibit low throughput, so slow local uploads cannot be blamed directly on server-side Caddy/Xray settings. The full acceptance ladder uses the Linux client paths above.

## Local macOS Client Full Matrix (Supplemental Run)

Run `smoke-mac-20261018T054727Z-ff69c0ce`, UTC `2026-10-18T05:47:41Z` to `2026-10-18T07:46:05Z`. macOS 27.0.1 / Xray 26.3.27; ephemeral clients bound to `en0`, with all 5 observed proxy TLS sockets confirming `en0` (bypassing utun VPN). Three proxy paths ran concurrently, ascending in file size; `auto` followed by `packet-up`, once per node/mode/size, no retries. Final result: **27/60 passed (45.00%)**, actual bytes sent 744,719,699 bytes (6,138 MB is expected file total, not actual sent volume). This macOS run is reported separately from the Linux 60-item matrix. By node: JP 8/20, SG 7/20, US 12/20; by mode: `auto` 12/30, `packet-up` 15/30. Cells show curl `time_total` as `PASS / seconds` or `FAIL / seconds / stage`. Full fields in [macOS CSV](evidence/xconnect-free-proxy-upload-2026-10-18/xconnect-free-proxy-upload-2026-10-18-macos.csv) and [macOS raw JSON](evidence/xconnect-free-proxy-upload-2026-10-18/xconnect-free-proxy-upload-2026-10-18-macos.json).

### `auto` Mode

| File MB | JP | SG | US |
| ---: | --- | --- | --- |
| 1 | PASS / 25.4497s | PASS / 33.6378s | PASS / 17.3112s |
| 2 | PASS / 48.4188s | PASS / 63.0924s | PASS / 19.7841s |
| 4 | FAIL / 160.9632s / `target_http_or_response` | PASS / 85.6505s | PASS / 60.1266s |
| 8 | PASS / 234.4672s | FAIL / 117.2636s / `upload_stream` | PASS / 150.7804s |
| 16 | FAIL / 64.8183s / `upload_stream` | FAIL / 285.1152s / `upload_stream` | PASS / 261.2561s |
| 32 | PASS / 704.4385s | FAIL / 591.6585s / `upload_stream` | FAIL / 245.3017s / `upload_stream` |
| 64 | FAIL / 468.7630s / `upload_stream` | FAIL / 559.9905s / `upload_stream` | FAIL / 850.8114s / `upload_stream` |
| 128 | FAIL / 667.7966s / `upload_stream` | FAIL / 166.6080s / `upload_stream` | FAIL / 99.3428s / `upload_stream` |
| 256 | FAIL / 900.0025s / `upload_stream` | FAIL / 874.1781s / `upload_stream` | FAIL / 154.7952s / `upload_stream` |
| 512 | FAIL / 595.9776s / `upload_stream` | FAIL / 572.4636s / `upload_stream` | FAIL / 736.9633s / `upload_stream` |

### `packet-up` Mode

| File MB | JP | SG | US |
| ---: | --- | --- | --- |
| 1 | PASS / 37.1831s | PASS / 11.8155s | PASS / 33.9155s |
| 2 | PASS / 78.3175s | PASS / 40.6235s | PASS / 51.4887s |
| 4 | PASS / 143.6476s | PASS / 78.3304s | PASS / 77.7221s |
| 8 | PASS / 155.7045s | PASS / 251.1727s | PASS / 227.6336s |
| 16 | FAIL / 175.7022s / `upload_stream` | FAIL / 464.7073s / `upload_stream` | PASS / 382.6091s |
| 32 | FAIL / 16.0027s / `proxy_transport_or_target_tls` | FAIL / 261.4913s / `upload_stream` | PASS / 568.8074s |
| 64 | FAIL / 16.0025s / `proxy_transport_or_target_tls` | FAIL / 16.0032s / `proxy_transport_or_target_tls` | PASS / 735.3282s |
| 128 | FAIL / 16.0023s / `proxy_transport_or_target_tls` | FAIL / 16.0020s / `proxy_transport_or_target_tls` | FAIL / 628.3387s / `upload_stream` |
| 256 | FAIL / 16.0025s / `proxy_transport_or_target_tls` | FAIL / 16.0022s / `proxy_transport_or_target_tls` | FAIL / 900.0025s / `upload_stream` |
| 512 | FAIL / 16.0027s / `proxy_transport_or_target_tls` | FAIL / 16.0023s / `proxy_transport_or_target_tls` | FAIL / 900.0064s / `upload_stream` |

### Failure Elapsed Time, Bytes Sent, and Failure Stage

HTTP `0` in `curl/HTTP` indicates no HTTP response was received. Error strings preserve verbatim curl output.

| Node | Mode | MB | Elapsed s | Sent bytes | curl/HTTP | Failure Stage | Error |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| jp | auto | 4 | 160.9632 | 4000000 | 28/0 | `target_http_or_response` | `curl: (28) Operation too slow. Less than 8192 bytes/sec transferred the last 60 seconds` |
| sg | auto | 8 | 117.2636 | 2227923 | 28/0 | `upload_stream` | `curl: (28) Operation too slow. Less than 8192 bytes/sec transferred the last 60 seconds` |
| jp | auto | 16 | 64.8183 | 1179346 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| sg | auto | 16 | 285.1152 | 4652754 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| us | auto | 32 | 245.3017 | 9961170 | 55/0 | `upload_stream` | `curl: (55) Send failure: Broken pipe` |
| sg | auto | 32 | 591.6585 | 19988178 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| us | auto | 64 | 850.8114 | 27459282 | 28/0 | `upload_stream` | `curl: (28) Operation too slow. Less than 8192 bytes/sec transferred the last 60 seconds` |
| us | auto | 128 | 99.3428 | 6422225 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| jp | auto | 64 | 468.7630 | 29621970 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| sg | auto | 64 | 559.9905 | 20119250 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| us | auto | 256 | 154.7952 | 2227921 | 28/0 | `upload_stream` | `curl: (28) Operation too slow. Less than 8192 bytes/sec transferred the last 60 seconds` |
| sg | auto | 128 | 166.6080 | 2293457 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| jp | auto | 128 | 667.7966 | 16383697 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| us | auto | 512 | 736.9633 | 20119249 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| sg | auto | 256 | 874.1781 | 25231057 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| jp | auto | 256 | 900.0025 | 28901073 | 28/0 | `upload_stream` | `curl: (28) Operation timed out after 900002 milliseconds with 0 bytes received` |
| sg | auto | 512 | 572.4636 | 15924945 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| jp | auto | 512 | 595.9776 | 14155473 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| sg | packet-up | 16 | 464.7073 | 11271890 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| sg | packet-up | 32 | 261.4913 | 10550994 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| jp | packet-up | 16 | 175.7022 | 8257234 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| sg | packet-up | 64 | 16.0032 | 0 | 35/0 | `proxy_transport_or_target_tls` | `curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to us-free-selfhost-prod-v2.svc.plus:443` |
| jp | packet-up | 32 | 16.0027 | 0 | 35/0 | `proxy_transport_or_target_tls` | `curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to sg-free-selfhost-prod-v2.svc.plus:443` |
| sg | packet-up | 128 | 16.0020 | 0 | 35/0 | `proxy_transport_or_target_tls` | `curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to us-free-selfhost-prod-v2.svc.plus:443` |
| jp | packet-up | 64 | 16.0025 | 0 | 35/0 | `proxy_transport_or_target_tls` | `curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to sg-free-selfhost-prod-v2.svc.plus:443` |
| sg | packet-up | 256 | 16.0022 | 0 | 35/0 | `proxy_transport_or_target_tls` | `curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to us-free-selfhost-prod-v2.svc.plus:443` |
| jp | packet-up | 128 | 16.0023 | 0 | 35/0 | `proxy_transport_or_target_tls` | `curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to sg-free-selfhost-prod-v2.svc.plus:443` |
| sg | packet-up | 512 | 16.0023 | 0 | 35/0 | `proxy_transport_or_target_tls` | `curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to us-free-selfhost-prod-v2.svc.plus:443` |
| jp | packet-up | 256 | 16.0025 | 0 | 35/0 | `proxy_transport_or_target_tls` | `curl: (35) Recv failure: Connection reset by peer` |
| jp | packet-up | 512 | 16.0027 | 0 | 35/0 | `proxy_transport_or_target_tls` | `curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to sg-free-selfhost-prod-v2.svc.plus:443` |
| us | packet-up | 128 | 628.3387 | 88866513 | 16/0 | `upload_stream` | `curl: (16) Error in the HTTP2 framing layer` |
| us | packet-up | 256 | 900.0025 | 91684561 | 28/0 | `upload_stream` | `curl: (28) Operation timed out after 900002 milliseconds with 0 bytes received` |
| us | packet-up | 512 | 900.0064 | 45219537 | 28/0 | `upload_stream` | `curl: (28) Operation timed out after 900006 milliseconds with 0 bytes received` |

### Local Supplemental Conclusion and Cleanup

The local macOS WAN path achieved 45%, markedly lower than the Linux client's 96.67%. Failures spanned HTTP/2 framing errors, low speed/timeouts, broken pipes, TLS handshake failures, and connection resets, reflecting the combined effects of client access network, cross-region path, proxy, and receiver chain. Neither universal superiority of XHTTP/`packet-up` nor guaranteed large-file delivery can be claimed. While Linux `auto` passed 1–32 MB, macOS failed both US `auto` 32 MB and SG `auto` 32 MB—confirming the Linux conclusion applies only to that test path.

Post-test cleanup stopped all local Xray processes and confirmed removal of temporary receiver routes, receiver processes, and scratch files across JP, SG, and US. Receipt: [cleanup JSON](evidence/xconnect-free-proxy-upload-2026-10-18/xconnect-free-proxy-upload-2026-10-18-macos-cleanup.json). Archives retain only redacted measurements and synthetic payload SHA-256 hashes—no tokens, private IPs, or uploaded content.

## Earlier Interrupted Sample and Fix

The first remote matrix `smoke-20261018T040909Z-92a47842` completed 58 items (53 passed, 5 failed) before being cut short. Around 12:16 CST, agents on each node synced config and restarted Xray; live configs reverted to cached old templates while Caddy and temporary receiver routes stayed up.

| Node | Mode | File MB | Failure Elapsed s | Sent bytes | Failure Stage / Evidence |
| --- | --- | ---: | ---: | ---: | --- |
| SG | packet-up | 64 | 2.9099 | 4538367 | curl 18, HTTP/2 stream closed early |
| SG | packet-up | 128 | 0.0676 | 0 | curl 35, proxy transport/target TLS error |
| SG | packet-up | 256 | 0.0730 | 0 | curl 35, proxy transport/target TLS error |
| US | auto | 512 | 140.5515 | 300646100 | curl 56, EOF mid-upload |
| JP | packet-up | 256 | 3.3754 | 10616532 | curl 56, EOF mid-upload |

Varying sizes and durations do not indicate a fixed file-size cap. The automated stage label on the raw SG TLS entries was overly broad; rely on the curl 35 error (original JSON retains raw labels). Agents were reloaded to read the new template, and Playbooks gained template-change notifications and idempotent alignment entrypoints. Details: [config optimization record](https://github.com/ai-workspace-infra/playbooks/blob/main/docs/env/xconnect-proxy-large-upload-timeout-2026-10-18.md).

A second run `smoke-20261018T042558Z-8010b47f` was stopped by the operator after 3 passes to apply the Playbook first; it is not counted as a failure or in the pass rate. Temporary resources from interrupted runs were cleaned up. Raw results, lifecycle, and config-revert evidence: [interrupted baseline JSON](evidence/xconnect-free-proxy-upload-2026-10-18/xconnect-free-proxy-upload-2026-10-18-interrupted-baseline.json).

## Related Historical Optimizations

This test builds on two prior JP XConnect optimization records:

1. [Memory and Log Optimization Analysis (2026-10-10)](jp-xconnect-memory-log-optimization-20261010.md): covered Caddy/Xray/Vector resources, log retention, and runtime stability, noting that real client uploads still needed acceptance.
2. [Stability Incremental Configuration Verification (2026-10-14)](../reference/performance-optimization-jp-xconnect-stability-20261014.zh.md): covered short-window validation of XHTTP buffer, log level, and Caddy flush policy without testing large uploads.

This report extends verification to JP, SG, and US Free nodes and both XHTTP modes across 1–512 MB controlled synthetic files. With two `packet-up` failures still awaiting root-cause analysis, it supplements prior records without declaring the full objective closed. Playbooks implementation and rollout: [config optimization note](https://github.com/ai-workspace-infra/playbooks/blob/main/docs/env/xconnect-proxy-large-upload-timeout-2026-10-18.md), [PR #675](https://github.com/ai-workspace-infra/playbooks/pull/675), and [PR #676](https://github.com/ai-workspace-infra/playbooks/pull/676).

## Remote Linux Client Matrix Results

Run `smoke-20261018T042856Z-cf2597e6`; 2026-10-18 12:28:56 to 13:05:31 CST. Full matrix: **58/60 passed (96.67%)**; actual synthetic payload sent: 5,901.363 MB.

| Node | Mode | Pass Rate | 512 MB Total Time (s) | 512 MB Throughput (Mbps) | Ladder-Weighted Throughput (Mbps) |
| --- | --- | --- | ---: | ---: | ---: |
| JP | auto | 10/10 (100%) | 139.832 | 29.292 | 28.053 |
| JP | packet-up | 9/10 (90%) | 140.270 (failed) | — | 21.849 |
| SG | auto | 10/10 (100%) | 174.570 | 23.463 | 22.603 |
| SG | packet-up | 10/10 (100%) | 172.421 | 23.756 | 22.778 |
| US | auto | 10/10 (100%) | 230.356 | 17.781 | 17.257 |
| US | packet-up | 9/10 (90%) | 235.333 | 17.405 | 15.018 |

Ladder-weighted throughput is total bytes sent divided by total request time, including partial bytes from failed requests; it does not represent receiver-confirmed goodput. Failed 512 MB items omit completion throughput.

### `auto` Step-by-Step Results

Passing cells show end-to-end seconds / Mbps; FAIL shows elapsed time and failure stage.

| File (MB) | JP | SG | US |
| ---: | ---: | ---: | ---: |
| 1 | 2.100 / 3.809 | 2.602 / 3.075 | 3.026 / 2.644 |
| 2 | 2.068 / 7.735 | 2.780 / 5.754 | 3.366 / 4.753 |
| 4 | 1.919 / 16.671 | 3.054 / 10.478 | 3.260 / 9.816 |
| 8 | 2.903 / 22.049 | 4.397 / 14.554 | 4.781 / 13.386 |
| 16 | 5.339 / 23.973 | 6.888 / 18.583 | 7.999 / 16.002 |
| 32 | 9.218 / 27.771 | 12.047 / 21.250 | 14.498 / 17.658 |
| 64 | 17.646 / 29.015 | 23.251 / 22.021 | 31.338 / 16.338 |
| 128 | 36.342 / 28.177 | 44.627 / 22.946 | 59.531 / 17.201 |
| 256 | 74.369 / 27.538 | 87.866 / 23.308 | 116.097 / 17.640 |
| 512 | 139.832 / 29.292 | 174.570 / 23.463 | 230.356 / 17.781 |

### `packet-up` Step-by-Step Results

Passing cells show end-to-end seconds / Mbps; FAIL shows elapsed time and failure stage.

| File (MB) | JP | SG | US |
| ---: | ---: | ---: | ---: |
| 1 | 1.928 / 4.150 | 2.515 / 3.181 | 2.908 / 2.751 |
| 2 | 2.180 / 7.340 | 2.728 / 5.864 | 3.601 / 4.443 |
| 4 | 1.893 / 16.909 | 3.162 / 10.119 | 3.240 / 9.877 |
| 8 | 2.937 / 21.790 | 4.353 / 14.704 | 4.799 / 13.335 |
| 16 | 5.210 / 24.567 | 6.869 / 18.635 | 8.160 / 15.686 |
| 32 | 9.388 / 27.270 | 12.496 / 20.487 | FAIL 83.070s: upload_stream |
| 64 | 17.683 / 28.954 | 22.847 / 22.410 | 29.683 / 17.249 |
| 128 | 36.178 / 28.304 | 43.967 / 23.290 | 56.923 / 17.989 |
| 256 | 71.543 / 28.626 | 87.933 / 23.291 | 115.367 / 17.752 |
| 512 | FAIL 140.270s: upload_stream | 172.421 / 23.756 | 235.333 / 17.405 |

### Integrity, Failure Stages, and Cleanup

- HTTP, length, hash, and proxy egress all passed simultaneously: 58/60; failed: 2.

| Node | Mode | MB | Elapsed s | Sent bytes | curl/HTTP | Failure Stage | Error |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| jp | packet-up | 512 | 140.2704 | 278855380 | 56/0 | upload_stream | curl: (56) Recv failure: Connection reset by peer |
| us | packet-up | 32 | 83.0699 | 28507861 | 28/0 | upload_stream | curl: (28) Operation too slow. Less than 8192 bytes/sec transferred the last 60 seconds |

- Post-test `connIdle` across two templates and two live configs: JP all 3600, SG all 3600, US all 3600.
- All three temporary receiver routes removed, all three receiver and client processes stopped, and temporary credential configs plus ~3 GB of payloads deleted.
- Pre-test vs. delayed-check Agent, Xray, Xray-TCP, and Caddy PID/start-time/auto-restart comparison: JP changed (see JSON), SG changed (see JSON), US changed (see JSON).
- Actual upload window: `2026-10-18T04:29:09Z` to `2026-10-18T04:46:17Z`; cleanup receipts postdate the last upload, and SSH control time is excluded from curl request timings.
- Redacted journal searches show no Xray/Xray-TCP restarts during the two failure windows; root causes for both failures remain undetermined. A delayed check observed an Accounts-sync restart at UTC 05:16 (13:16 CST), after the final upload and cleanup, so it cannot explain the UTC 04:38/04:39 failures. All four `connIdle` values remained 3600 afterward, confirming no config regression.
- `auto` scored 30/30; `packet-up` scored 28/30. This case does not declare full pass, nor does it mask failures with reruns. Follow-up investigation is required for the JP `packet-up` large-file reset and US `packet-up` brief stall; single-run results do not establish general protocol superiority.
- Single round, one execution per item, three concurrent paths; do not extrapolate long-term stability, end-user ISP speeds, or general protocol superiority.

Item-level fields and raw records: [CSV](evidence/xconnect-free-proxy-upload-2026-10-18/xconnect-free-proxy-upload-2026-10-18.csv), [full JSON](evidence/xconnect-free-proxy-upload-2026-10-18/xconnect-free-proxy-upload-2026-10-18.json), and [Mac control and canceled baseline](evidence/xconnect-free-proxy-upload-2026-10-18/xconnect-free-proxy-upload-2026-10-18-mac-baseline.json). JSON includes the payload hash manifest, service state snapshots, and cleanup receipts; it contains no node UUIDs, auth tokens, or SSH private keys.
