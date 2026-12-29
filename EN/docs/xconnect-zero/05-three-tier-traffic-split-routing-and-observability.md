---
title: XConnect Three-Tier Smart Split Routing, 5+1 Node Pool Tag Groups, and Grafana Traffic Scheduling Monitoring Plan
description: End-to-end engineering plan across ai-workspace-service and ai-workspace-xstream implementing "direct CN & LAN -> Media-Pool VPS traffic (streaming priority + MATCH fallback) -> Pro-EC2-Pool high-speed traffic (no streaming/download limits; Pro sees both pools, Plus sees only Media-Pool with Pro hidden)" plus Grafana monitoring dashboards.
entity: xconnect-zero
doc_type: reference
lang: en
slug: xconnect-zero-three-tier-traffic-split-routing-and-observability
status: published
tags:
- xconnect
- routing
- traffic-split
- media-pool
- pro-ec2-pool
- observability
- grafana
---

# XConnect Three-Tier Smart Split Routing, 5+1 Node Pool Tag Groups, and Grafana Traffic Scheduling Monitoring Plan

> [!IMPORTANT]
> This document defines the **simplified three-tier smart split-routing design**, **subscription visibility and quota model**, and **end-to-end traffic-type observability** across **`ai-workspace-service`** (`accounts`, `portal`), **`ai-workspace-infra/gitops`** (`topology/xconnect/routing-policy.yaml`), and **`ai-workspace-xstream`** (`xconnect-edge-agent`, `xray-exporter`, `xconnect-app` / `XConnect-One`).
>
> **Core Design Principles & Subscription Boundaries**:
> 1. **Tier 1 (Domestic & LAN) → `DIRECT`**: `GEOIP,private`, `GEOSITE,cn`, and `GEOIP,cn` egress locally without consuming any node quota.
> 2. **Tier 2 `Media-Pool` tag group (`Free` / `Shared` / `Plus` VPS pool: VPS traffic, streaming priority & `MATCH` fallback, unlimited)**: carries everyday traffic, streaming, downloads, speedtests, and global `MATCH` fallback with **zero traffic-type restrictions on client or server** (schema reserves future sub-tags across multiple VPS nodes for **video / shopping / AI apps**, all unified under `Media-Pool` today).
> 3. **Tier 3 `Pro-EC2-Pool` tag group (`Pro` commercial premium pool, AWS EC2 `t4g.small` / `c8g`: defined as "high-speed traffic", no streaming/download limits)**: high-SLA low-latency pool that automatically attracts AI, dev, and office allowlist traffic. No `blackhole` blocking on the server and no streaming-restriction notices on the client; every request through `Pro` nodes egresses cleanly via `freedom` and meters against high-speed quota (`mediaOnProAction: "allow"`).
> 4. **Subscription Permission & Node Visibility Matrix**:
>    - **`Pro` subscriptions**: access both **`Media-Pool` and `Pro-EC2-Pool`** public resources (e.g., **¥50 plan: 30GB high-speed (`Pro-EC2-Pool`) + 50GB VPS (`Media-Pool`)**).
>    - **`Plus` subscriptions (plus `Free` / `Shared`)**: **use `Media-Pool` only; `Pro` nodes stay invisible** (subscription and node-discovery endpoints automatically filter out `Pro-EC2-Pool`).
>    - **`Custom` dedicated nodes (`Custom-Dedicated`: whitelist-bound, unlimited)**: non-public resources served exclusively to explicitly whitelisted Custom users, never mixed into public pools, with zero usage or traffic-type limits.

---

## 1. Background and Existing 5+1 Node Group Mapping Baseline

In [Available Gateways (`console.svc.plus/panel/gateway`)](https://console.svc.plus/panel/gateway), the platform manages edge Agent identities, health, heartbeats, and config sync ACKs grouped as **`Free`, `Shared`, `Plus`, `Pro`, `Custom`, and `Team` (5+1)**.

We map these `5+1` business groups onto **Routing Pool Tag Groups**:

### 1.1 Existing Node Inventory and Routing Pool Mapping Matrix

| Node Domain (`AgentID`) | `5+1` Category | Status | Routing Pool Tag (`routingPoolTag`) | Traffic Positioning, Visibility & Quota Policy |
| :--- | :---: | :---: | :---: | :--- |
| `jp-xconnect-free-01.svc.plus` | `Shared` | Healthy | **`Media-Pool` (VPS pool, unlimited)** | High-transfer base VPS / Lightsail (3TB bundle); serves streaming, downloads, and global `MATCH` fallback, **no restrictions** |
| `jp-xconnect-01.svc.plus` | `Plus` | Healthy | **`Media-Pool` (VPS pool, unlimited)** | High-transfer VPS node (HAProxy / Fluxgate); **primary carrier for Plus/Pro VPS traffic, streaming, and `MATCH` fallback, no restrictions** |
| `ph-xconnect.svc.plus` | `Plus` | Healthy | **`Media-Pool` (VPS pool, unlimited)** | Southeast Asia high-transfer VPS; serves regional VPS traffic, streaming, and `MATCH` fallback, **no restrictions** |
| `jp-xconnect-pro-01.svc.plus` | `Pro` | Healthy | **`Pro-EC2-Pool` (high-speed pool, unlimited)** | **AWS EC2 `t4g.small` / `c8g` premium node** (Fluxgate), defined as **high-speed traffic**; **visible only to `Pro` subscriptions** (hidden from `Plus`/`Free`/`Shared`), **no streaming/download blocks**, metered against high-speed quota (e.g., 30GB) |
| `us-xconnect-los-angeles-custom-01.svc.plus` | `Custom` | Healthy | **`Custom-Dedicated` (non-public dedicated, unlimited)** | **Non-public resource**: strictly bound to Custom whitelisted users, **never enters public subscription pools**, all traffic direct/unlimited |
| `us-xconnect.svc.plus` | `Custom` | Healthy | **`Custom-Dedicated` (non-public dedicated, unlimited)** | **Non-public resource**: strictly bound to Custom whitelisted users, **never enters public subscription pools**, all traffic direct/unlimited |

### 1.2 Subscription Tier Visibility and Quota Examples

| Subscription / Entitlement | Visible Pools | Quota & Usage Limits | Hidden / Isolated Scope |
| :--- | :--- | :--- | :--- |
| **`Pro` subscription** | `Media-Pool` + `Pro-EC2-Pool` | e.g., **¥50 plan**: `30GB` high-speed (`Pro-EC2-Pool`) + `50GB` VPS (`Media-Pool`), no streaming/download restrictions | `Custom-Dedicated` (unless also whitelisted) |
| **`Plus` subscription** | **`Media-Pool` only** | Plan VPS traffic quota | **`Pro-EC2-Pool` hidden from Plus users**; `Custom-Dedicated` hidden |
| **`Free` / `Shared`** | **`Media-Pool` only** (`Shared` / `Free` nodes) | Base/trial VPS traffic quota | Both `Pro-EC2-Pool` and `Custom-Dedicated` hidden |
| **`Custom` dedicated (whitelist)** | **`Custom-Dedicated`** (plus own subscription's public pool) | **Whitelist-bound, no usage limits** (`unlimited: true`, no streaming, download, or quota limits) | Completely hidden from non-whitelisted users; never in public pools |

### 1.3 Reserved `Media-Pool` Sub-Tags (Schema Reserved, Not Yet Implemented)

As regional VPS nodes scale inside `Media-Pool`, `RoutingPolicy` reserves `subPoolTags: []string` for future fine-grained scheduling (**schema placeholder only; everything executes under `Media-Pool` today**):
- `media:video` (dedicated VPS for YouTube / Netflix / Disney+ / TikTok / Twitch streaming)
- `media:shopping` (dedicated VPS for Amazon / eBay / Shopee / cross-border e-commerce image CDNs)
- `media:ai-app` (high-bandwidth generative AI media apps and model weight downloads)

---

## 2. Simplified Three-Tier Split-Routing Spec (Client Smart Split + Server Quota Control)

```mermaid
flowchart TD
    Req["Client outbound connection"] --> P1{"Tier 1: Domestic & LAN<br/>GEOIP:private / GEOSITE:cn / GEOIP:cn"}
    P1 -- "Match" --> Out1["DIRECT (local client direct egress)"]
    P1 -- "No match" --> P2{"Tier 2: High-volume streaming / downloads / speedtest (VPS pool first)<br/>youtube / netflix / disney / tiktok / twitch / spotify / speedtest / steam"}
    P2 -- "Match" --> Out2["Media-Pool (VPS traffic; saves high-speed quota by default)<br/>outboundTag: pool-media-stream"]
    P2 -- "No match" --> P3{"Tier 3: AI / Dev / Office low-latency allowlist<br/>openai / anthropic / claude / cursor / github / google / cloudflare"}
    P3 -- "Match (Pro subscription)" --> Out3A["Pro-EC2-Pool (high-speed low-latency pool)<br/>outboundTag: pool-pro-ai-dev<br/>(Manual switch to Pro for video/downloads passes & bills high-speed quota)"]
    P3 -- "No match (MATCH fallback)" --> Out3B["Media-Pool (VPS traffic fallback)<br/>outboundTag: pool-media-fallback"]
```

### 2.1 Three-Tier Rule and Server Execution Matrix

| Order | Traffic Class | Default Client Target | `Media-Pool` (VPS) Server Behavior & `outboundTag` | `Pro-EC2-Pool` (High-Speed EC2) Server Behavior & `outboundTag` | Purpose |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **1** | **Domestic & LAN**<br>(`geoip:private`, `geosite:cn`, `geoip:cn`) | **`DIRECT`** | Private IPs → `blocked-private` (`blackhole`); CN → `direct-cn` (`freedom`) | Private IPs → `blocked-private` (`blackhole`); CN → `direct-cn` (`freedom`) | Zero node consumption; SSRF protection |
| **2 (Priority)** | **Streaming / downloads / speedtests**<br>(`youtube`, `netflix`, `disney`, `tiktok`, `twitch`, `spotify`, `bilibili`, `speedtest`, `steamcontent`, etc.) | **`Media-Pool`**<br>*(defaults to VPS pool)* | **Allow (`freedom`)**<br>`outboundTag: pool-media-stream` | **Allow (`freedom`)**<br>`outboundTag: pool-pro-unclassified`<br>*(unrestricted; billed to high-speed quota)* | Saves Pro users' 30GB high-speed quota under smart routing while keeping manual Pro selection unrestricted |
| **3-A** | **AI / Dev / Office low-latency allowlist**<br>(`openai`, `anthropic`, `claude`, `cursor`, `github`, `google`, `cloudflare`, etc.) | **`Pro-EC2-Pool`** *(Pro only)*<br>**`Media-Pool`** *(Plus/Shared)* | **Allow (`freedom`)**<br>`outboundTag: pool-pro-ai-dev` | **Allow (`freedom`)**<br>`outboundTag: pool-pro-ai-dev` | Automatic EC2 low latency for Pro AI/dev/office traffic; VPS path for Plus |
| **3-B** | **Unclassified long-tail (`MATCH` fallback)**<br>(all remaining overseas traffic) | **`Media-Pool`**<br>*(VPS fallback)* | **Allow (`freedom`)**<br>`outboundTag: pool-media-fallback` | **Allow (`freedom`)**<br>`outboundTag: pool-pro-unclassified` | Routes long-tail requests to 50GB VPS quota instead of burning 30GB high-speed quota |

---

## 3. Cross-Repository Server and Client Implementation (`gitops` / `ai-workspace-service` / `ai-workspace-xstream`)

### 3.1 Repository Ownership Summary

| Repo | Component / Path | Modules & Responsibilities |
| :--- | :--- | :--- |
| **`ai-workspace-infra/gitops`** | `topology/xconnect/routing-policy.yaml` | Single source of truth (SSOT): defines `Media-Pool`, `Pro-EC2-Pool`, and `Custom-Dedicated`; sets `media_on_pro_action: "allow"` and `server_outbound_tag_on_pro_pool: "pool-pro-unclassified"` for `Pro-EC2-Pool`. |
| **`ai-workspace-service/accounts`** | `internal/routingpolicy/policy.go`<br>`internal/agentserver/registry.go`<br>`internal/subscription/*.go`<br>`api/regional_pools*.go` | 1. Maps `5+1` categories to `routingPoolTag` (`Media-Pool` / `Pro-EC2-Pool` / `Custom-Dedicated`);<br>2. **Visibility isolation**: `Plus`/`Free`/`Shared` receive **only `Media-Pool` (`Pro-EC2-Pool` hidden)**; `Pro` receives both;<br>3. Dispatches `RoutingPolicy` (default `MediaOnProAction: "allow"`) to `xconnect-edge-agent`. |
| **`ai-workspace-service/portal`** | `src/modules/extensions/builtin/user-center/*`<br>`src/app/api/panel/gateway/routing-policy/*` | Displays routing policy and pool tags at `console.svc.plus/panel/gateway`; edits commit directly to GitOps `topology/xconnect/routing-policy.yaml`. |
| **`ai-workspace-xstream/xconnect-edge-agent`** | `internal/xrayconfig/templates.go`<br>`internal/xrayconfig/generator.go` | 1. Enables Xray `sniffing` and `statsOutboundUplink/Downlink`;<br>2. On `Pro-EC2-Pool`, sends streaming rules to `pool-pro-unclassified` (`freedom`, no `blackhole`); on `Media-Pool`, sends to `pool-media-stream` / `pool-media-fallback`. |
| **`ai-workspace-xstream/xconnect-app`** | `lib/screens/home_screen.dart`<br>`lib/l10n/app_localizations.dart` | Keeps minimal node selection and split override UX (no Pro streaming-block warnings); relies on server visibility and quota enforcement. |
| **`ai-workspace-xstream/xray-exporter`** | `exporter.go` | Scrapes `outbound>>>{outboundTag}>>>traffic>>>uplink/downlink`, exporting per-tag bytes for `pool-media-stream`, `pool-media-fallback`, `pool-pro-ai-dev`, and `pool-pro-unclassified` for Grafana and quota reconciliation. |

---

### 3.2 `ai-workspace-service` Control Plane and Subscription Generation

#### 1. Routing Policy Contract (`accounts/internal/routingpolicy/policy.go`)

```go
const (
    // Public Resource Pools
    RoutingPoolMediaPriority = "Media-Pool"   // Free / Shared / Plus public VPS pool: streaming priority + MATCH fallback, unlimited
    RoutingPoolProEC2        = "Pro-EC2-Pool" // Pro public high-speed pool (EC2 t4g.small / c8g): AI/dev/office low latency; streaming/downloads allowed

    // Non-Public / Whitelist-Bound Entitlement
    RoutingPoolCustomDedicated = "Custom-Dedicated" // Custom dedicated nodes: strictly whitelist-bound, never in public pools, unlimited
)

type RoutingPolicy struct {
    Revision            string   `json:"revision"`
    PoolTag             string   `json:"poolTag"`               // "Media-Pool" | "Pro-EC2-Pool" | "Custom-Dedicated"
    PublicResource      bool     `json:"publicResource"`        // true: Media-Pool / Pro-EC2-Pool; false: Custom-Dedicated / Team
    SubPoolTags         []string `json:"subPoolTags,omitempty"` // reserved (not yet implemented): ["media:video", "media:shopping", "media:ai-app"]
    MediaOnProAction    string   `json:"mediaOnProAction"`      // unified default "allow" (no streaming/download block; metered via high-speed quota)
}
```

#### 2. Client Subscription Split & Permission Boundaries (`accounts` Subscription Center)

- **`Pro` subscriptions**: receive both public `Media-Pool` (`jp-xconnect-01.svc.plus`, `ph-xconnect.svc.plus`, `jp-xconnect-free-01.svc.plus` — billed to VPS quota) and public `Pro-EC2-Pool` (`jp-xconnect-pro-01.svc.plus` — billed to high-speed quota, e.g., ¥50 plan = `30GB` high-speed + `50GB` VPS).
- **`Plus` / `Free` / `Shared` subscriptions**: receive **`Media-Pool` only; `Pro-EC2-Pool` stays completely hidden**.
- **`Custom` dedicated nodes**: emitted as `Custom-Dedicated` group only for matching whitelisted users.
- **Smart split template (Pro subscription example)**:

```yaml
proxy-groups:
  - name: "Media-Pool"          # Public VPS traffic pool (streaming priority + MATCH fallback, unlimited)
    type: url-test
    url: https://cp.cloudflare.com/generate_204
    interval: 300
    proxies:
      - jp-xconnect-01.svc.plus      # Plus (public)
      - ph-xconnect.svc.plus         # Plus (public)
      - jp-xconnect-free-01.svc.plus # Shared (public)

  - name: "Pro-EC2-Pool"        # Public high-speed EC2 pool (Pro only; no streaming/download restrictions)
    type: url-test
    url: https://cp.cloudflare.com/generate_204
    interval: 180
    proxies:
      - jp-xconnect-pro-01.svc.plus  # Pro (public AWS EC2 high-speed node; hidden from Plus)

rules:
  # [Tier 1] Domestic & LAN -> DIRECT
  - GEOIP,private,DIRECT,no-resolve
  - GEOSITE,cn,DIRECT
  - GEOIP,cn,DIRECT,no-resolve

  # [Tier 2: Media-Pool Priority] High-volume streaming / downloads / speedtests -> Media-Pool (VPS quota)
  - GEOSITE,youtube,Media-Pool
  - GEOSITE,netflix,Media-Pool
  - GEOSITE,disney,Media-Pool
  - GEOSITE,tiktok,Media-Pool
  - GEOSITE,twitch,Media-Pool
  - GEOSITE,spotify,Media-Pool
  - GEOSITE,bilibili,Media-Pool
  - DOMAIN-SUFFIX,speedtest.net,Media-Pool
  - DOMAIN-SUFFIX,fast.com,Media-Pool
  - DOMAIN-SUFFIX,steamcontent.com,Media-Pool
  - DOMAIN-SUFFIX,icloud-content.com,Media-Pool
  - DOMAIN-SUFFIX,mega.nz,Media-Pool

  # [Tier 3-A: Pro-EC2-Pool] AI / Dev / Office low-latency -> Pro-EC2-Pool (high-speed quota)
  - GEOSITE,openai,Pro-EC2-Pool
  - GEOSITE,anthropic,Pro-EC2-Pool
  - DOMAIN-SUFFIX,claude.ai,Pro-EC2-Pool
  - DOMAIN-SUFFIX,cursor.sh,Pro-EC2-Pool
  - DOMAIN-SUFFIX,cursor.com,Pro-EC2-Pool
  - GEOSITE,github,Pro-EC2-Pool
  - GEOSITE,google,Pro-EC2-Pool
  - GEOSITE,cloudflare,Pro-EC2-Pool

  # [Tier 3-B: Global Fallback] All remaining overseas long-tail traffic -> Media-Pool (VPS quota)
  - MATCH,Media-Pool
```

---

### 3.3 `ai-workspace-xstream` Edge Xray Server Config Rendering (`Pro-EC2-Pool` Unrestricted Metering)

In `xconnect-edge-agent/internal/xrayconfig/generator.go`, server `outbounds` and `routing.rules` are rendered by the node's `PoolTag` (`Pro-EC2-Pool` vs `Media-Pool`):

#### 1. `Pro-EC2-Pool` Node (e.g., `jp-xconnect-pro-01.svc.plus`) Server Xray Config (High-Speed, Unrestricted)

```json
{
  "policy": {
    "levels": { "0": { "statsUserUplink": true, "statsUserDownlink": true } },
    "system": {
      "statsInboundUplink": true,
      "statsInboundDownlink": true,
      "statsOutboundUplink": true,
      "statsOutboundDownlink": true
    }
  },
  "inbounds": [
    {
      "tag": "xhttp-vless",
      "listen": "/dev/shm/xray.sock,0666",
      "protocol": "vless",
      "settings": { "clients": [], "decryption": "none" },
      "sniffing": {
        "enabled": true,
        "destOverride": ["http", "tls", "quic"],
        "metadataOnly": false
      },
      "streamSettings": {
        "network": "xhttp",
        "xhttpSettings": { "mode": "auto", "path": "/split" }
      }
    }
  ],
  "outbounds": [
    {
      "tag": "pool-pro-ai-dev",
      "protocol": "freedom",
      "settings": { "domainStrategy": "UseIP" }
    },
    {
      "tag": "pool-pro-unclassified",
      "protocol": "freedom",
      "settings": { "domainStrategy": "UseIP" }
    },
    {
      "tag": "direct-cn",
      "protocol": "freedom",
      "settings": { "domainStrategy": "UseIP" }
    },
    {
      "tag": "blocked-private",
      "protocol": "blackhole",
      "settings": {}
    }
  ],
  "routing": {
    "domainStrategy": "IPIfNonMatch",
    "rules": [
      {
        "type": "field",
        "ip": ["geoip:private"],
        "outboundTag": "blocked-private"
      },
      {
        "type": "field",
        "domain": ["geosite:cn"],
        "ip": ["geoip:cn"],
        "outboundTag": "direct-cn"
      },
      {
        "type": "field",
        "domain": [
          "geosite:youtube",
          "geosite:netflix",
          "geosite:disney",
          "geosite:tiktok",
          "geosite:twitch",
          "geosite:spotify",
          "geosite:bilibili",
          "domain:speedtest.net",
          "domain:fast.com",
          "domain:steamcontent.com",
          "domain:icloud-content.com",
          "domain:mega.nz"
        ],
        "outboundTag": "pool-pro-unclassified"
      },
      {
        "type": "field",
        "domain": [
          "geosite:openai",
          "geosite:anthropic",
          "domain:claude.ai",
          "domain:cursor.sh",
          "domain:cursor.com",
          "geosite:github",
          "geosite:google",
          "geosite:cloudflare"
        ],
        "outboundTag": "pool-pro-ai-dev"
      },
      {
        "type": "field",
        "network": "tcp,udp",
        "outboundTag": "pool-pro-unclassified"
      }
    ]
  },
  "stats": {}
}
```

#### 2. `Media-Pool` Node (e.g., `jp-xconnect-01.svc.plus`) Server Xray Config (Streaming Priority + Fallback)

On `Media-Pool` nodes, rule 3 (streaming) sets `outboundTag: "pool-media-stream"` (`freedom`) and the final fallback rule sets `outboundTag: "pool-media-fallback"` (`freedom`), cleanly separating **`pool-media-stream`** from **`pool-media-fallback`**.

---

### 3.4 High-Speed (`Pro-EC2-Pool`) vs. VPS (`Media-Pool`) Metering and Dual-Bucket Quota Design

> [!NOTE]
> Because `Pro-EC2-Pool` and `Media-Pool` run on physically separate nodes, mapping `node_id -> routing_pool` achieves exact dual-bucket metering without maintaining high-cardinality `user × outbound` cross-counters inside Xray.

#### 1. Physical Pool Separation and Billing Pipeline

```mermaid
flowchart LR
    Xray["Edge Xray-core<br/>user>>>{email}>>>traffic>>>uplink/downlink"] --> Exp["xray-exporter<br/>Minute Snapshot keyed by AccountUUID<br/>with node_id / env / inbound_tag"]
    Exp -- "POST :8686" --> Vec["Local Vector (xray_snapshot_input)<br/>512MiB disk buffer + retries"]
    Vec -- "sinks.billing_snapshot_ingest" --> Bill["billing-service / accounts<br/>writes traffic_minute_buckets<br/>maps node_id -> routing_pool"]
    Bill --> BucketPro["High-speed quota bucket<br/>(node_id ∈ Pro-EC2-Pool)"]
    Bill --> BucketVPS["VPS quota bucket<br/>(node_id ∈ Media-Pool)"]
    Bill --> BucketCustom["Custom whitelist audit<br/>(node_id ∈ Custom-Dedicated, unlimited)"]
```

1. **Why mapping `node_id -> routing_pool` gives 100% clean separation**:
   - `xray-exporter` (`internal/snapshot/service.go`) scrapes Xray gRPC `user>>>{email}>>>traffic>>>uplink/downlink`, normalizes to `AccountUUID`, and packages a `Snapshot` carrying **`node_id`** and **`collected_at`**.
   - Because `Pro-EC2-Pool` (`jp-xconnect-pro-01.svc.plus`) and `Media-Pool` (`jp-xconnect-01.svc.plus`, `ph-xconnect.svc.plus`, `jp-xconnect-free-01.svc.plus`) run on separate edge hosts:
     - Bytes from **`Pro-EC2-Pool` nodes** count 100% toward **High-Speed Quota**.
     - Bytes from **`Media-Pool` nodes** count 100% toward **VPS Quota**.
     - Bytes from **`Custom-Dedicated` nodes** are recorded solely for observability/audit—**whitelist-bound, zero deduction, no usage limits**.
2. **Reliability & reconciliation**:
   - **Billing channel**: `xray-exporter` pushes to local Vector `127.0.0.1:8686` (`sources.xray_snapshot_input`), buffered on `512MiB` disk (`sinks.billing_snapshot_ingest`) to `billing-service`, accumulated in PostgreSQL `traffic_minute_buckets` keyed by `(storageNodeID, sample.UUID)`.
   - **Metrics channel**: concurrently exports `dimension="outbound", target="pool-pro-ai-dev" | "pool-pro-unclassified" | "pool-media-stream" | "pool-media-fallback"` to VictoriaMetrics to cross-check against `user`-dimension totals.

#### 2. Dual-Bucket Quota Model and Overage Admission (¥50 Pro Plan Example)

| Subscription Tier | High-Speed Bucket (`Pro-EC2-Pool`) | VPS Bucket (`Media-Pool`) | Behavior on Exhaustion |
| :--- | :--- | :--- | :--- |
| **`Pro` subscription** (e.g., ¥50 plan) | **`30GB` high-speed**<br>Sums `total_bytes` only for `node_id ∈ Pro-EC2-Pool` | **`50GB` VPS**<br>Sums `total_bytes` only for `node_id ∈ Media-Pool` | 1. When `30GB` high-speed hits 0 while `50GB` VPS remains: revoke access **only on `Pro-EC2-Pool`** (`/api/agent-server/v1/users` drops Pro nodes), **keeping `Media-Pool` active**.<br>2. Enter global `quota_exhausted` only when both buckets hit 0 (and no unlimited override exists).<br>3. `/api/account/usage/summary` returns `highSpeedUsedBytes / highSpeedQuotaBytes` and `vpsUsedBytes / vpsQuotaBytes` separately. |
| **`Plus` subscription** | **`0` (hidden / not granted)** | **Plan VPS quota** | Node discovery, subscriptions, and `authorizedAgentClients` **always filter out `Pro-EC2-Pool` (`Pro` nodes hidden)**; deducts only `Media-Pool`. |
| **`Custom` whitelist** | — | — | **Whitelist-bound, no usage limits**; exempt from `quotaExhausted`. |

#### 3. Smooth Additive Schema Evolution (`accounts` / `billing-service`)

- **`traffic_minute_buckets`**: keep PK `(bucket_start, node_id, account_uuid)`; add `routing_pool` (or join `node_id -> registry.RoutingPool`) and `line_code` (e.g., `pro-ec2` vs `vps-media`) for zero-migration backward compatibility.
- **`billing_plans` / `account_quota_states`**: keep `included_quota_bytes` / `remaining_included_quota` as the primary VPS/base bucket and add **`high_speed_quota_bytes`** and **`remaining_high_speed_quota`**.

---

## 4. Traffic-Type Observability and Grafana Scheduling Dashboard Design

### 4.1 Unified `target` (`outboundTag`) Metric Dictionary

`xray-exporter` scrapes `xray_traffic_downlink_bytes_total{dimension="outbound", target="<outboundTag>"}` and `xray_traffic_uplink_bytes_total`, Vector attaches `routing_pool` and `pricing_group` (`5+1`), and ships to `observability.svc.plus`:

| `target` (`outboundTag`) | Pool (`routing_pool`) | Meaning | Expected Behavior |
| :--- | :---: | :--- | :--- |
| `pool-media-stream` | `Media-Pool` | **Streaming / downloads / speedtests** (VPS priority) | Majority of `Media-Pool` bandwidth |
| `pool-media-fallback` | `Media-Pool` | **Global `MATCH` long-tail fallback** | General web and long-tail traffic |
| `pool-pro-ai-dev` | `Pro-EC2-Pool` (& `Media-Pool`) | **AI / dev / office low-latency high-speed traffic** | Core premium traffic on `Pro-EC2-Pool` |
| `pool-pro-unclassified` | `Pro-EC2-Pool` | **General / streaming / unclassified traffic allowed on Pro** | Allowed and metered against high-speed quota (never blocked) |
| `direct-cn` / `blocked-private` | All nodes | Domestic direct / private SSRF block | `blocked-private` blocks intranet probing |

---

### 4.2 Grafana Dashboard Panels (`xconnect-traffic-split-scheduling-overview`)

#### Panel 1: Global Real-Time Throughput Stacked by Traffic Type (`target`)
```promql
sum by (target) (
  rate(xray_traffic_downlink_bytes_total{dimension="outbound", routing_pool=~"$routing_pool", instance=~"$instance"}[5m])
  +
  rate(xray_traffic_uplink_bytes_total{dimension="outbound", routing_pool=~"$routing_pool", instance=~"$instance"}[5m])
) * 8
```

#### Panel 2: `Pro-EC2-Pool` Traffic Mix (AI/Dev Allowlist vs. General Allowed)
```promql
# Share of AI / Dev / Office allowlist traffic inside Pro-EC2-Pool (%)
sum(rate(xray_traffic_downlink_bytes_total{dimension="outbound", routing_pool="Pro-EC2-Pool", target="pool-pro-ai-dev"}[5m]))
/
clamp_min(sum(rate(xray_traffic_downlink_bytes_total{dimension="outbound", routing_pool="Pro-EC2-Pool"}[5m])), 1)
* 100
```

#### Panel 3: `Media-Pool` (VPS) vs. `Pro-EC2-Pool` (High-Speed) 24h Cumulative Traffic (GB)
```promql
# 24h cumulative bytes per pool and traffic type (GB)
sum by (routing_pool, pricing_group, instance, target) (
  increase(xray_traffic_downlink_bytes_total{dimension="outbound"}[24h])
  +
  increase(xray_traffic_uplink_bytes_total{dimension="outbound"}[24h])
) / 1024 / 1024 / 1024
```

#### Panel 4: `Pro-EC2-Pool` (`t4g.small`) CPU Credit Baseline (≤20–25%) and Gateway Memory
```promql
# EC2 node CPU utilization
100 - (avg by (instance) (rate(node_cpu_seconds_total{mode="idle", routing_pool="Pro-EC2-Pool"}[5m])) * 100)
```

---

## 5. Phased Rollout Plan

1. **Phase 1 (GitOps policy & edge Xray high-speed pass-through)**:
   - Commit routing policy to `ai-workspace-infra/gitops/topology/xconnect/routing-policy.yaml` with `media_on_pro_action: "allow"` on `Pro-EC2-Pool`.
   - In `ai-workspace-xstream/xconnect-edge-agent`, route general and streaming traffic on `Pro-EC2-Pool` to `pool-pro-unclassified` (`freedom`, removing `blackhole`), keeping `pool-media-stream` + `pool-media-fallback` on `Media-Pool`.
2. **Phase 2 (`accounts` subscription alignment & client simplification)**:
   - `ai-workspace-service/accounts` gives `Pro` both `Media-Pool` and `Pro-EC2-Pool` (e.g., ¥50 plan: `30GB` high-speed + `50GB` VPS), while `Plus`/`Free`/`Shared` see only `Media-Pool` (`Pro` hidden).
   - `ai-workspace-xstream/xconnect-app` drops any Pro streaming-block notices, relying purely on server-side quotas.
3. **Phase 3 (Console `/panel/gateway` alignment & capacity monitoring)**:
   - Display `Media-Pool` and `Pro-EC2-Pool` policies with GitOps sync in `console.svc.plus/panel/gateway`, tracking P95 latency and quota burn via `k6-performance` and Grafana.
4. **Phase 4 (Dual-bucket metering & zero-downtime upgrade)**:
   - See standalone engineering and rollout spec: [07-dual-bucket-quota-metering-and-smooth-upgrade-plan.md](07-dual-bucket-quota-metering-and-smooth-upgrade-plan.md) (`Expand -> Shadow -> Verify -> Enforce`, `billing-service` pool deduction, independent `Pro` gate flag, and `< 30s` lossless rollback).
