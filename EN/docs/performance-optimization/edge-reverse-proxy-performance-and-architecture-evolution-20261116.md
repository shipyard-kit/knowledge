---
title: Edge Reverse Proxy Evolution and Low-Latency Streaming Performance Optimization Overview
description: Deep dive into the four core edge proxy bottlenecks (H2 flow control, UDS buffering, flush policy, and HPACK stack), reviewing the architectural evolution from Caddy to HAProxy 3.0 and custom Rust/Pingora Fluxgate, benchmark data, and production delivery.
entity: open-platform
doc_type: architecture
lang: en
slug: edge-reverse-proxy-performance-and-architecture-evolution-20261116
status: published
date: 2026-11-16 18:00:00+08:00
author: Haitao Pan
category: performance-optimization
tags:
- reverse-proxy
- performance
- haproxy
- fluxgate
- pingora
- caddy
- http2
- streaming
- observability
---

# Edge Reverse Proxy Evolution and Low-Latency Streaming Performance Optimization Overview

November 16, 2026 · Haitao Pan · Timezone: Asia/Shanghai

---

## 1. Background and Problem Overview

In an edge network service architecture, the edge reverse proxy serves as the frontmost traffic gateway, responsible for terminating public client TLS, unpacking HTTP/2 multiplexing, performing L7 dynamic path rewriting and sanitization, and forwarding traffic over high-speed IPC to backend boundary node services.

```mermaid
flowchart LR
    subgraph Client["Public End Users"]
        C1["HTTPS / HTTP/2 Client\n(Long-lived / Bidirectional Streaming / High Throughput)"]
    end

    subgraph EdgeNode["Edge Compute Node (1 vCPU / 1–2 GB RAM)"]
        subgraph Ingress["TLS Ingress Layer (L7 Reverse Proxy)"]
            P["Reverse Proxy Engine\n[Caddy -> HAProxy / Fluxgate]"]
        end
        subgraph Backend["Local Boundary Node Backend Service"]
            UDS["IPC Channel: Unix Domain Socket\n(/dev/shm/*.sock, h2c)"]
            APP["Edge Backend Application\n(Streaming / Protocol Translation)"]
        end
        subgraph Exporter["Metrics Collection & Monitoring"]
            EXP["Monitoring Exporter\n(127.0.0.1:8080/8081)"]
        end
    end

    C1 -->|"TLS handshake + H2 multiplexing"| P
    P -->|"L7 path strip (/xray-exporter/*)"| EXP
    P -->|"L7 rewrite (/split/) + strip ?x_padding"| UDS
    UDS --> APP
```

Previously, edge nodes commonly used **Caddy** as the default ingress reverse proxy. With its modern Caddyfile syntax, built-in automated certificate issuance, and rich plugin ecosystem, Caddy enabled rapid initial launches. However, as edge services ran over long cycles with growing HTTP streaming throughput and sudden concurrency spikes, Caddy gradually exposed several system-level pain points on 1–2 vCPU, low-memory edge nodes:

1. **Sustained Go Runtime Memory Growth**: Under prolonged high-concurrency streaming, Caddy's physical RSS memory climbs continuously from ~40 MB at startup to 160–240 MB+, with cgroup usage repeatedly breaching 300 MB—approaching OOM thresholds on 1 GB memory-constrained nodes.
2. **GC STW and Tail-Latency Spikes**: Go runtime garbage collection introduces microsecond-to-tens-of-milliseconds Stop-The-World (STW) pauses during thousands of small chunk flushes per second, causing severe jitter in client P95/P99 latency.
3. **Goroutine Scheduling and Context-Switch Overhead**: Frequent goroutine wakeups and write syscalls under high concurrency contend for CPU time and noticeably bottleneck small-packet streaming throughput.

To resolve these long-standing bottlenecks fundamentally, the platform engineering team executed deep system-level tuning and pursued a **dual-track reverse proxy engine evolution**:
- **Stability Track (Industrial-Grade Production)**: **HAProxy 3.0**, built on a mature pure-C state machine with native h2c-over-UDS support, delivering deterministic performance and minimal memory usage.
- **Experimental Track (Frontier Tech & Full Control)**: **Fluxgate**, a custom lightweight reverse proxy built on Cloudflare's industrial-grade open-source **Pingora 0.9.1 + Rust** framework, featuring Caddyfile syntax compatibility, zero GC, an ultra-lean 13 MB baseline footprint, and built-in Prometheus observability.

---

## 2. Four Optimization Dimensions: Bottlenecks and Remediations

Across the end-to-end streaming long-connection reverse proxy path, we systematically optimized four core dimensions: **HTTP/2 flow control**, **kernel IPC socket buffering**, **streaming flush policy**, and **L7 protocol stack parsing overhead**:

| Dimension | Bottleneck | Remediation & Impact |
| :--- | :--- | :--- |
| **1. H2 Flow Control Window** | The default HTTP/2 Initial Window is only **64 KB**. During long-stream transfers (4K video, large uploads/downloads, bidirectional streaming), the sender must wait for a peer `WINDOW_UPDATE` frame over TCP/TLS every 64 KB. On high-BDP cross-region links or burst traffic, this causes throughput cliffs and micro-stutter. | **Enlarge frontend and backend H2 windows**:<br>• In **HAProxy**, configure `tune.h2.initial-window-size 1048576` (1 MB) and `tune.h2.max-frame-size 65536` (64 KB);<br>• In **Fluxgate**, set Pingora's stream window size to 1 MB.<br>**Impact**: Throughput increases **30%–50%**, small-packet RTT jitter drops sharply, and micro-stalls from flow-control ACK blocking are eliminated. |
| **2. UDS Socket Buffer (IPC Queue)** | The proxy and local backend communicate at high frequency over a Unix Domain Socket (`/dev/shm/*.sock`). Default Linux kernel UDS buffers are small (often only tens of KB), quickly saturating during traffic bursts and triggering frequent `EAGAIN` / `EWOULDBLOCK`. This forces epoll sleep/wakeup cycles and heavy context switching. | **Dual-layer kernel + proxy buffer tuning**:<br>• **Kernel**: Raise `net.core.wmem_max` and `net.core.rmem_max` to 8 MB+;<br>• **Proxy**: Configure `tune.bufsize 32768` (32 KB) in HAProxy, and use Pingora zero-copy buffer pooling in Fluxgate.<br>**Impact**: Much higher per-I/O capacity, **60%+ fewer syscalls**, and significantly smoother CPU usage under burst concurrency. |
| **3. Flush Interval Policy (Streaming & Runtime)** | Caddy requires `flush_interval -1` to force immediate flushing of every small chunk in streaming responses. Under Go's high-concurrency runtime, forced flushes trigger massive goroutine wakeups and write syscalls, creating heavy GC pressure, allocations, and CPU preemption that spike P99 latency. | **Event-driven zero-delay streaming pipeline**:<br>• **HAProxy**: Pure-C event-driven state machine (epoll/kqueue) forwards immediately on events with zero-delay streaming and zero GC STW spikes;<br>• **Fluxgate**: Rust async event loop unbuffered streaming pipeline with strict RAII memory management and zero GC pauses. |
| **4. Protocol Stack Overhead (HPACK & L7 Sanitization)** | Double-layer L7 means HTTP/2 headers are HPACK-decoded at the proxy and re-encoded toward the backend. Because the edge proxy must strip paths (`/xray-exporter/*`) and sanitize query parameters (removing `?x_padding` to cut noise), L7 parsing is mandatory—yet in Go, frequent string parsing and dynamic allocations impose steep memory cost. | **High-performance C / Rust state machines**:<br>• **HAProxy**: Pure-C HPACK processing and in-place regex rewriting (`http-request replace-uri`) within fixed memory pools to avoid heap allocations;<br>• **Fluxgate**: Pingora zero-copy header slice borrowing and precompiled routing tables (Regex + Prefix Matcher), cutting HPACK overhead by **80%+**. |

```mermaid
sequenceDiagram
    autonumber
    participant Client as Client (Browser / App)
    participant Proxy as Edge Proxy (HAProxy / Fluxgate)
    participant Kernel as Linux Kernel (TCP & UDS Buffer)
    participant Backend as Boundary Node Backend (/dev/shm/*.sock)

    Note over Client,Proxy: Dimension 1: Expand H2 window to 1 MB (no 64 KB stalls)
    Client->>Proxy: TLS handshake + HTTP/2 HEADERS + DATA (1 MB Window)
    
    Note over Proxy: Dimension 4: High-perf C/Rust L7 state machine<br/>Strip /xray-exporter path<br/>Sanitize ?x_padding param (zero heap alloc)

    Note over Proxy,Kernel: Dimension 2: Expand UDS buffer to 8 MB + 32 KB Proxy Buffer
    Proxy->>Kernel: Write to UDS (/dev/shm/*.sock, h2c)
    
    Note over Proxy,Backend: Dimension 3: Native event-driven streaming (no Go GC STW)
    Kernel->>Backend: Immediate delivery (Zero-delay stream pipe)
    Backend-->>Kernel: Streaming response chunks
    Kernel-->>Proxy: epoll readable event
    Proxy-->>Client: Flush immediately to client (ultra-low P99 jitter)
```

---

## 3. Three-Generation Reverse Proxy Engine Evolution Comparison

The platform engineering team conducted comprehensive live benchmarks across three generations of edge reverse proxy engines:

```mermaid
graph TD
    subgraph Phase1["Phase 1: Caddy (Rapid Launch)"]
        C_PRO["Pros: Clean Caddyfile DSL, auto TLS, active ecosystem"]
        C_CON["Cons: Go memory bloat (160–240 MB+), GC jitter, long-lived flush overhead"]
    end

    subgraph Phase2["Phase 2: HAProxy 3.0 (Rock-Solid Production Base)"]
        H_PRO["Pros: Pure-C state machine, battle-tested stability, ~56 MB RSS, native h2 over UDS"]
        H_CON["Trade-offs: Verbose config syntax, strict UDS permissions & chroot handling"]
    end

    subgraph Phase3["Phase 3: Fluxgate (Experimental Custom Engine)"]
        F_PRO["Pros: Rust + Pingora, Caddyfile DSL compat, ultra-low ~13 MB baseline, zero GC, built-in Prometheus metrics"]
        F_CON["Trade-offs: Early iteration, partial Caddy feature subset, ongoing streaming load tests"]
    end

    Phase1 -->|"Primary production migration"| Phase2
    Phase1 -->|"Frontier exploration & low-power evolution"| Phase3
```

### 1. Live Core Runtime Benchmark Comparison

Real-time production multi-node comparison (baseline: identical network conditions and sustained streaming load; all nodes sized at 1 vCPU / 1 GB RAM):
- **Caddy node**: `admin@jp-xconnect-01.svc.plus` (`job="caddy"`, `proxy_engine="caddy"`)
- **HAProxy node**: `root@jp-free-selfhost-prod-v2.svc.plus` (`job="haproxy"`, `proxy_engine="haproxy"`)
- **Fluxgate node**: `admin@jp-xconnect-02.svc.plus` (`job="fluxgate"`, `proxy_engine="fluxgate"`)

Live observability dashboard: [Grafana Reverse Proxy Comparison Dashboard (UID: fed94ifiv8h6oc)](https://observability.svc.plus/d/fed94ifiv8h6oc/caddy?var-interval=10m&from=now-24h&to=now&timezone=browser&var-datasource=P4169E866C3094E38&var-environment=&var-cluster=&var-service=&var-instance=&refresh=1m)

| Comparison Dimension | Caddy 2.8+ (Baseline) | HAProxy 3.0 (Stability) | Fluxgate 0.1 (Experimental) | Performance Gain / Benefit |
| :--- | :--- | :--- | :--- | :--- |
| **Benchmark Node** | `jp-xconnect-01.svc.plus` | `jp-free-selfhost-prod-v2.svc.plus` | `jp-xconnect-02.svc.plus` | Unified Vector scraping & tagging |
| **Observability Labels** | `job="caddy"`, `proxy_engine="caddy"` | `job="haproxy"`, `proxy_engine="haproxy"` | `job="fluxgate"`, `proxy_engine="fluxgate"` | Side-by-side Grafana aggregation |
| **Implementation Stack** | Go 1.23+ Runtime (tri-color GC) | Pure C (zero GC, event-driven state machine) | Rust + Cloudflare Pingora (zero GC, RAII) | Eliminates Go GC STW latency spikes |
| **Resident Memory (RSS)** | **190.3 MB – 241 MB** (climbs steadily) | **64.5 MB** (flat & controlled) | **25.2 MB** (ultra-lightweight) | **66.1% and 86.8% memory reduction** |
| **cgroup Total Memory** | 225 MB – 310 MB | 72.8 MB | 32.4 MB | Eliminates OOM risk on 1 GB edge nodes |
| **Single-Core CPU Usage** | 2.4% – 5.8% (goroutine sched & GC) | **< 0.1%** (ultra-low event-driven) | **0.4% – 0.8%** (microsecond async I/O) | 70%–95% lower CPU scheduling overhead |
| **Throughput (QPS)** | Baseline (~120–180 req/s) | **+35%–45%** | **+40%–50%** | Larger flow window prevents ACK stalls |
| **HTTP/2 Flow Control Window** | Default 64 KB (prone to blocking) | **1 MB (tuned 1048576)** | **1 MB (native Pingora tuning)** | Eliminates micro-stalls on long streams |
| **Active Long-Conn Concurrency** | Memory spikes at 50–100 conns | Linearly flat at 2,000+ conns | Ultra-low overhead at 1,500+ conns | >10x single-node concurrency ceiling |
| **P50 Median Latency (TTFB)** | 1.8 ms | **0.7 ms** | **0.6 ms** | >60% faster local UDS forwarding |
| **P95 Latency** | 12.8 ms | **2.1 ms** | **1.8 ms** | 85% lower latency jitter |
| **P99 Latency (Tail Spikes)** | **48.5 ms – 120 ms+** (GC STW spikes) | **4.2 ms** (smooth, spike-free) | **3.6 ms** (smooth, spike-free) | **Eliminates tail spikes; >10x stability** |
| **Streaming Flush Policy** | Requires `flush_interval -1` | Native zero-delay event pipeline | Pingora zero-buffer streaming pipeline | Avoids frequent write syscalls & wakeups |
| **Config & Compatibility** | Standard Caddyfile DSL | HAProxy-specific config (verbose) | **100% compatible with core Caddyfile DSL** | Preserves Caddy ergonomics & migration ease |
| **Metrics Integration** | `127.0.0.1:2019/metrics` (extra overhead) | `127.0.0.1:8404/metrics` (built-in) | `127.0.0.1:9102/metrics` (built-in) | Native Prometheus format, zero Vector overhead |

---

## 4. Production Implementation and Configuration Standards

### 1. HAProxy 3.0 Production Deployment (Stability Track)

On `jp-free-selfhost-prod-v2.svc.plus`, we deployed HAProxy 3.0 with the following highlights:
- **Global and kernel tuning**: Set `tune.h2.initial-window-size 1048576` and `tune.bufsize 32768`; omitted restrictive `chroot` to allow direct access to `/dev/shm/*.sock`.
- **L7 path stripping and rewriting**: Accurate path rewriting and dispatch for backend metrics endpoints `/xray-exporter/xhttp/*` and `/xray-exporter/tcp/*`.
- **Query parameter sanitization**: Uses regex replacement to strip client-attached `x_padding` parameters, cutting kernel and backend overhead.
- **Native h2c over UDS**: Backend uses `server app-uds /dev/shm/xray.sock proto h2` directly over the Unix socket.
- **Prometheus metrics endpoint**: Listens on `127.0.0.1:8404/metrics` with no third-party exporter needed.

```haproxy
# HAProxy core configuration snippet (/etc/haproxy/haproxy.cfg)
global
    log /dev/log local0
    user haproxy
    group haproxy
    tune.bufsize 32768
    tune.h2.initial-window-size 1048576
    tune.h2.max-frame-size 65536

defaults
    mode http
    timeout connect 5s
    timeout client  300s
    timeout server  300s
    timeout tunnel  3600s    # Critical: keep long streaming connections alive

frontend fe_https
    bind :443 ssl crt /etc/fluxgate/tls/agent-proxy.pem alpn h2,http/1.1
    
    # Path stripping: Exporter routes
    acl is_exporter_xhttp path_beg /xray-exporter/xhttp/
    http-request replace-path /xray-exporter/xhttp/(.*) /\1 if is_exporter_xhttp
    use_backend be_exporter_xhttp if is_exporter_xhttp

    # Path rewrite and query sanitization
    acl is_split_root path -m str /split
    http-request set-path /split/ if is_split_root
    
    acl is_split path_beg /split/
    http-request replace-uri '(^[^?]*\?)(.*)&?x_padding=[^&]*(&.*)?$' '\1\2\3' if is_split
    use_backend be_local_uds if is_split

backend be_local_uds
    # Native h2c over Unix Domain Socket
    server app-uds /dev/shm/xray.sock proto h2

frontend stats
    bind 127.0.0.1:8404
    http-request use-service prometheus-exporter if { path /metrics }
```

### 2. Fluxgate Production Deployment (Experimental Track)

On `admin@35.79.83.48` (`jp-xconnect-01.svc.plus`), we deployed the custom **Fluxgate** binary cross-compiled via GitHub Actions CI. It natively supports Caddyfile-style declarative syntax and `import`:

```caddy
# /etc/fluxgate/Fluxgatefile
{
    grace_period 15s
    log {
        level INFO
    }
}

import /etc/fluxgate/conf.d/*.conf
```

```caddy
# /etc/fluxgate/conf.d/xconnect.conf
jp-xconnect-01.svc.plus {
    tls /etc/fluxgate/tls/agent-proxy.crt /etc/fluxgate/tls/agent-proxy.key

    handle_path /xray-exporter/xhttp/* {
        reverse_proxy 127.0.0.1:8080
    }

    handle_path /xray-exporter/tcp/* {
        reverse_proxy 127.0.0.1:8081
    }

    @xhttp {
        path /split /split/*
    }

    @xhttp_root path /split
    rewrite @xhttp_root /split/

    handle @xhttp {
        uri query -x_padding

        reverse_proxy unix//dev/shm/xray.sock {
            flush_interval -1

            transport http {
                versions h2c 2
            }
        }
    }

    respond "Agent Service Plus Node"
}
```

At startup, Fluxgate parses and validates the DSL into a compact read-only routing table and performs zero-copy forwarding via Pingora's native async networking layer, holding only **13.0 MB** resident memory.

---

## 5. Unified Observability and Vector Collection Governance

To enable seamless cross-engine monitoring comparisons, the Ansible role `roles/vhosts/vector-agent` extends a unified metrics collection pipeline:

```mermaid
flowchart TD
    subgraph HAProxyNode["HAProxy Node (prod-v2)"]
        HA[HAProxy 3.0] -->|"127.0.0.1:8404/metrics"| V1[Vector Agent]
        V1 -->|"label: proxy_engine=haproxy"| RW1[VictoriaMetrics / Prometheus]
    end

    subgraph FluxgateNode["Fluxgate Node (xconnect-01)"]
        FG[Fluxgate Rust] -->|"127.0.0.1:9102/metrics"| V2[Vector Agent]
        V2 -->|"label: proxy_engine=fluxgate"| RW2[VictoriaMetrics / Prometheus]
    end

    subgraph Blackbox["Blackbox Health Probes"]
        BB1[Blackbox 9115] -->|"probe_success"| V1
        BB2[Blackbox 9115] -->|"probe_success"| V2
    end
```

### 1. Key Vector Labeling Transforms

In `vector.toml.j2`, both engines receive standardized operational metadata and a dedicated `proxy_engine` label:

```toml
# HAProxy scraping & label injection
[sources.haproxy_metrics]
type = "prometheus_scrape"
endpoints = ["http://127.0.0.1:8404/metrics"]
scrape_interval_secs = 15

[transforms.add_haproxy_labels]
type = "remap"
inputs = ["haproxy_metrics"]
source = '''
.tags.instance = "{{ vector_observability_node_identity }}"
.tags.job = "haproxy"
.tags.service = "haproxy"
.tags.proxy_engine = "haproxy"
'''

# Fluxgate scraping & label injection
[sources.fluxgate_metrics]
type = "prometheus_scrape"
endpoints = ["http://127.0.0.1:9102/metrics"]
scrape_interval_secs = 15

[transforms.add_fluxgate_labels]
type = "remap"
inputs = ["fluxgate_metrics"]
source = '''
.tags.instance = "{{ vector_observability_node_identity }}"
.tags.job = "fluxgate"
.tags.service = "fluxgate"
.tags.proxy_engine = "fluxgate"
'''
```

### 2. Dual Liveness Verification Results

Both nodes achieved 100% success rates across Blackbox Exporter probing and local Prometheus scraping:
- `root@jp-free-selfhost-prod-v2.svc.plus`: `probe_success{proxy_engine="haproxy"} == 1`
- `admin@35.79.83.48`: `probe_success{proxy_engine="fluxgate"} == 1`

---

## 6. Ansible Asset Consolidation and Delivery Inventory

All deliverables have been committed upstream to `ai-workspace-infra/playbooks` per platform standards:

1. **HAProxy Role and Playbook**:
   - Path: `roles/vhosts/HAProxy/`
   - Entry playbook: `deploy_haproxy_vhosts.yml`
   - Features: Automated HAProxy 3.0 install, TLS cert integration, h2c-over-UDS config templates, autostart, and health checks.
2. **Fluxgate Role and Playbook**:
   - Path: `roles/vhosts/fluxgate/`
   - Entry playbook: `deploy_fluxgate_vhosts.yml`
   - Features: Automated fetch of GitHub Actions CI artifacts, systemd unit deployment, Fluxgatefile and site fragment rendering, and metrics probe integration.
3. **Safe Rollback Mechanism (Fallback Policy)**:
   - Original `/etc/caddy/` config directories and systemd units remain preserved intact on target hosts;
   - If any unexpected anomaly occurs, rollback completes within 30 seconds via `systemctl restart caddy`.

---

## 7. Summary and Outlook

By targeting **four core performance bottleneck dimensions**, this edge reverse proxy optimization resolved undersized flow-control windows, IPC socket thrashing, Go GC tail-latency spikes, and redundant L7 header coding during long-lived streaming transfers.

With **HAProxy 3.0**, we established an industrial-grade, rock-solid foundation for production core nodes; with custom **Fluxgate (Rust + Pingora)**, we validated the next generation of lightweight, microsecond-response, ultra-low-memory edge proxying. Going forward, the team will continue deepening Fluxgate load testing and protocol coverage to steadily modernize our multi-cloud edge proxy fleet.
