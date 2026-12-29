---
title: XConnect Three-Tier Traffic-Split Routing and Multi-Client Compatibility Task Breakdown (with Pilot Baseline Verification)
description: Executable task breakdown for three-tier split routing, GitOps declaration sync, transparent third-party vless:// support, and xconnect-app auto-override, grounded in live baseline audits of jp-xconnect-free-01 (Shared), ph-xconnect (Plus), and jp-xconnect-pro-01 (Pro) plus source scans.
entity: xconnect-zero
doc_type: reference
lang: en
slug: xconnect-zero-implementation-task-breakdown-and-pilot-verification
status: published
tags:
- xconnect
- task-breakdown
- pilot-verification
- xconnect-edge-agent
- xconnect-app
- accounts
- portal
- gitops
---

# XConnect Three-Tier Traffic-Split Routing and Multi-Client Compatibility Task Breakdown (with Pilot Baseline Verification)

> [!NOTE]
> This document is the engineering execution checklist for [05-three-tier-traffic-split-routing-and-observability.md](05-three-tier-traffic-split-routing-and-observability.md). All file paths, symbols, and pilot-node baseline facts come from live audits and source scans performed in this cycle.
>
> **Node safety boundary**: The initial pilot covers only `jp-xconnect-free-01.svc.plus` (`Shared`), `ph-xconnect.svc.plus` (`Plus`), and `jp-xconnect-pro-01.svc.plus` (`Pro`). **`jp-xconnect-01.svc.plus`, `us-xconnect.svc.plus`, and `us-xconnect-los-angeles-custom-01.svc.plus` remain untouched.**

---

## 1. Pilot Node Live Baseline Verification Report

| Pilot Node | Tier / Target Pool | Hardware / OS | Ingress & Core Services | Xray Assets & `/scrape` Readiness | Issues Found & Prerequisites |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **`jp-xconnect-free-01.svc.plus`** | `Shared` → `Media-Pool` | 1 vCPU / 967 MiB / Debian 13 (Linode) | `fluxgate` (`active`)<br>`xray` / `xray-tcp` (`active`)<br>`xconnect-edge-agent` (`active`)<br>`xray-exporter-xhttp/tcp` (`active`)<br>**`vector.service` (`failed`)** | Xray `26.3.27`; `geoip.dat` & `geosite.dat` present; `statsOutboundUplink/Downlink` on; `8080/scrape` exports `dimension="outbound"` | 1. **`vector.service` failed to start**: error `vector-agent-domain-env: Agent config must contain a valid agent.id`; populate `/etc/agent/account-agent.yaml` and restart Vector.<br>2. `xhttp` inbound does not yet have `sniffing` enabled. |
| **`ph-xconnect.svc.plus`** | `Plus` → `Media-Pool` | 1 vCPU / 960 MiB / Ubuntu 24 (KVM) | `fluxgate` (`active`)<br>`xray` / `xray-tcp` (`active`)<br>`xconnect-edge-agent` (`active`)<br>`xray-exporter-xhttp/tcp` (`active`)<br>`vector.service` (`active`) | Xray `26.3.27`; `geoip.dat` & `geosite.dat` present; `statsOutboundUplink/Downlink` on; `8080/scrape` carries live `direct` up/down bytes | 1. `xhttp` inbound does not yet have `sniffing` enabled.<br>2. `/etc/vector/vector.toml` does not yet inject `routing_pool` / `pricing_group` labels. |
| **`jp-xconnect-pro-01.svc.plus`** | `Pro` → `Pro-EC2-Pool` | AWS Tokyo (`t4g.small` / `c8g`) | `fluxgate` (`active`)<br>`xray` / `xray-tcp` (`active`)<br>`xconnect-edge-agent` (`active`) | Xray `26.3.27`; `pool-pro-ai-dev` + `pool-pro-unclassified` high-speed egress enabled | Visible to `Pro` subscriptions and metered against high-speed quota; hidden from `Plus`. |

---

## 2. Client Compatibility and GitOps Sync Closed Loop

1. **Zero impact on third-party `vless://` clients**:
   - Standard `vless://` URIs remain untouched (no proprietary non-standard query params).
   - Picking a node physically binds the server-side entitlement and policy: `Media-Pool` nodes (`jp-xconnect-free-01` / `ph-xconnect`) act as unrestricted VPS traffic pools; `Pro-EC2-Pool` nodes (`jp-xconnect-pro-01`) represent **high-speed traffic** with no streaming or download restrictions (`media_on_pro_action: "allow"`, `pool-pro-unclassified`), visible only to `Pro` subscriptions (`Pro` nodes stay hidden from `Plus`); `Custom` dedicated nodes remain **whitelist-bound with no usage limits**.
2. **Automatic push-override in `xconnect-app`**:
   - `DesktopSyncService.syncNow` pulls the three-tier routing policy from `/api/agent-server/v1/nodes`, idempotently overwrites local `node-<code>-config.json` while preserving `domainStrategy` (no longer forced back to `AsIs` by `buildSecureDnsRoutingConfig`), and hot-restarts the active connection when config changes are detected so new split rules apply immediately.
3. **Web Console updates synced to GitOps**:
   - Store the Clash/Mihomo-equivalent three-tier `proxy-groups` (`Media-Pool`, `Pro-EC2-Pool`) and `rules` declaration in the GitOps repo (`ai-workspace-infra/gitops` `topology/xconnect/routing-policy.yaml`). Web Console provides visual editing / GitOps PR submission, and both `accounts` and `xconnect-edge-agent` consume that single source of truth.

---

## 3. Per-Repository Executable Task Breakdown

### Workstream A: `ai-workspace-service/accounts` (Control Plane, 5+1 Group Mapping, GitOps Source & Multi-Format Subscriptions)

| Task ID | Target Files & Symbols | Implementation Details | Verification Command |
| :---: | :--- | :--- | :--- |
| **A1** | `accounts/internal/routingpolicy/` *(new pkg)*<br>`accounts/internal/agentproto/types.go` | 1. Define the three-tier rule spec package: Tier 1 (`DIRECT`), Tier 2 (`Media-Pool` priority & `MATCH` fallback, unrestricted), Tier 3 (`Pro-EC2-Pool` high-speed pool, default `MediaOnProAction: "allow"` with no streaming/download block), loaded from GitOps YAML.<br>2. Add `RoutingPolicy` struct to `agentproto.types` (with reserved `SubPoolTags []string` and `PublicResource bool`), embed into `ClientListResponse`, and include in SHA-256 `Revision` calculation inside `authorizedAgentClients`. | `go test ./internal/agentproto ./internal/routingpolicy` |
| **A2** | `accounts/internal/store/store.go`<br>`accounts/api/network_access.go`<br>`accounts/api/admin_plan_groups.go`<br>`accounts/api/free_quota.go`<br>`accounts/api/regional_pools.go` | 1. Standardize `5+1` group semantics and fix `segment:quota:free-3gb` vs `free-5gb` naming drift.<br>2. Add `agentResourceCustom = "custom"` and `Custom-Dedicated` whitelist isolation checks: forbid `agent:configure-public` from claiming `resource:custom`, and guarantee in `registeredRegionalPools` / `regionalPoolsForUser` that `Custom` nodes are **visible only to explicitly whitelisted users with no usage limits** and never leak into public pools.<br>3. Keep `Plus` / `Free` / `Shared` restricted to `Media-Pool` (`Pro` nodes hidden), while `Pro` sees both `Media-Pool` and `Pro-EC2-Pool` (e.g., ¥50 plan = 30GB high-speed + 50GB VPS traffic).<br>4. Implement dual-bucket quota metering across `billing-service` / `accounts`: deduct `high_speed_quota` vs. `vps_quota` per `node_id` pool (`Custom-Dedicated` exempt). | `go test ./api -run "TestAgentResource\|TestRegionalPools"` |
| **A3** | `accounts/internal/subscription/` *(new pkg)*<br>`accounts/api/config_sync.go`<br>`accounts/api/user_agents.go`<br>`accounts/api/api.go`<br>`accounts/api/accounting.go` | 1. Build a multi-format subscription generator (Clash / Mihomo / Sing-box / Xray / One) emitting the three-tier template per `AllowPro` / `AllowCustom` (`Plus` drops `Pro-EC2-Pool`, `Media-Pool` precedes `Pro-EC2-Pool`, ending with `MATCH,Media-Pool`).<br>2. Complete `routes` in `config_sync.go` `respondSyncConfigSnapshot`, return `routingPool` / `pricingGroup` on `GET /api/agent-server/v1/nodes` for `xconnect-app`, and split high-speed vs. VPS usage in `/api/account/usage/summary`.<br>3. Keep standard `vless://` output untouched for zero third-party client impact. | `bash scripts/test.sh` |

---

### Workstream B: `ai-workspace-service/portal` (Web Console `/panel/gateway` & GitOps Sync UI)

| Task ID | Target Files & Symbols | Implementation Details | Verification Command |
| :---: | :--- | :--- | :--- |
| **B1** | `portal/src/app/panel/gateway/page.tsx` *(new)*<br>`portal/src/modules/extensions/builtin/user-center/routes/gateway.tsx` *(new)*<br>`.github/capabilities/modules.yaml`<br>`portal/src/config/feature-toggles.json` | Register and implement the `/panel/gateway` route and capability declaration (currently missing from both portal repos). | `yarn capabilities:generate && yarn capabilities:check` |
| **B2** | `portal/src/modules/extensions/builtin/user-center/lib/routingPolicy.ts`<br>`AccountPanels.tsx` (`NodesTable`)<br>`UserGroupManagement.tsx`<br>`GatewayRoutingPolicyCard.tsx` | 1. Replace hostname regex guessing with backend `routingPool` / `resourceClass` badges (`Media-Pool VPS Traffic`, `Pro-EC2-Pool High-Speed Traffic`, `Custom Dedicated Unlimited`).<br>2. Unify `segment:quota:free-3gb` / `free-5gb` constants and add `5+1` group filters.<br>3. Reuse the GitOps edit/submit component pattern so admins can edit `proxy-groups` and `rules` in Web Console and open PRs against `ai-workspace-infra/gitops` (`topology/xconnect/routing-policy.yaml`). | `yarn typecheck && yarn lint && yarn test:unit` |

---

### Workstream C: `ai-workspace-xstream/xconnect-edge-agent` & `xray-exporter` (Edge Three-Tier Rendering & Stats)

| Task ID | Target Files & Symbols | Implementation Details | Verification Command |
| :---: | :--- | :--- | :--- |
| **C1** | `xconnect-edge-agent/internal/agentproto/types.go`<br>`internal/config/config.go`<br>`internal/agentmode/runner.go` | 1. Receive `RoutingPolicy` in `ClientListResponse` / `xrayconfig.Client`.<br>2. Update `runner.go` to pass `opts.Agent.Pool` and `opts.Agent.PricingGroup` into `xrayconfig.Generator` as the local fallback baseline. | `go test ./internal/agentmode ./internal/config` |
| **C2** | `xconnect-edge-agent/internal/xrayconfig/templates.go`<br>`generator.go`<br>`syncer.go`<br>`config/xray.xhttp.template.json` | 1. Enable `inbounds[].sniffing` (`enabled: true, destOverride: ["http","tls","quic"]`) and `policy.system.statsOutboundUplink/Downlink: true` in `defaultTemplate` and xhttp/tcp templates.<br>2. Add `applyRoutingPolicy` in `Generator.Render`: `Pro-EC2-Pool` directs streaming and general traffic to `pool-pro-unclassified` (`freedom`, unrestricted); `Media-Pool` renders `pool-media-stream` + `pool-media-fallback` (`freedom`, unrestricted); `Custom-Dedicated` stays whitelist-bound and direct/unrestricted.<br>3. **Critical fix in `syncer.go` (`PeriodicSyncer.sync`)**: hot user additions via `xray api adu` do not reload `routing`/`outbounds`; force a full config rewrite and `restartCommand` whenever `RoutingPolicy` or `configHash` changes. | `go test ./...` |
| **C3** | `xray-exporter/exporter_test.go` *(new)* | `exporter.go` already exports `xray_traffic_{uplink,downlink}_bytes_total{dimension="outbound",target=...}` to `/scrape` without polluting billing snapshots; add mock gRPC `StatsServiceClient` regression unit tests to guarantee it is never filtered out. | `go vet ./... && go test ./...` |

---

### Workstream D: `ai-workspace-xstream/xconnect-app` (Client Auto-Override & Third-Party Transparency)

| Task ID | Target Files & Symbols | Implementation Details | Verification Command |
| :---: | :--- | :--- | :--- |
| **D1** | `lib/services/sync/desktop_sync_service.dart`<br>`lib/services/vpn_config_service.dart`<br>`lib/services/sqlite_node_store.dart` | 1. Keep `parseVlessUri` / `tryGenerateXrayJsonFromVlessUri` clean and standard for transparent manual/third-party `vless://` imports.<br>2. Extend `SyncedNodeMetadata`, `_parseNode`, `VpnNode`, and `SqliteNodeStore` (`vpn_nodes` migration adding `routing_pool` / `pricing_group`) to parse and persist control-plane three-tier policies and pool tags.<br>3. Add idempotent `VpnConfig.applySyncedRoutingConfig`, and fix `buildSecureDnsRoutingConfig` (line 1420) unconditionally overwriting `routing['domainStrategy'] = 'AsIs'` (preserve `IPIfNonMatch`). | `flutter analyze && flutter test` |
| **D2** | `lib/services/sync/desktop_sync_service.dart`<br>`lib/services/sync/xray_config_writer.dart`<br>`lib/utils/native_bridge.dart` | 1. Compute SHA-256 in `XrayConfigWriter.writeConfigForNode` to detect changes while overwriting in-place by `serviceName` under `owner` scopes without creating duplicate nodes.<br>2. In `DesktopSyncService.syncNow`, detect if the **currently connected active node's** config changed and automatically call `NativeBridge` to reload the TUN / Proxy tunnel (no manual reconnect needed), refreshing the persisted iOS `PacketTunnelProfile` in sync. | `flutter analyze && flutter test` |

---

### Workstream E: `ai-workspace-infra/playbooks` (Pilot Fixes, GitOps Source & Grafana Dashboard)

| Task ID | Target Files & Symbols | Implementation Details | Verification Command |
| :---: | :--- | :--- | :--- |
| **E1** | Pilot prerequisite fixes & GitOps source | 1. Fix `vector.service` / config alignment on `jp-xconnect-free-01.svc.plus`.<br>2. Commit the three-tier GitOps declaration to `ai-workspace-infra/gitops` (`topology/xconnect/routing-policy.yaml`) as the single source of truth for Web Console and `accounts`. | `ruby -ryaml -e 'YAML.load_file("topology/xconnect/routing-policy.yaml")'` |
| **E2** | `roles/vhosts/vector-agent/defaults/main.yml`<br>`templates/xray-metrics.toml.j2`<br>`deploy_observability_agent.yml` / `pull_observability_agent.yml` | Inject `.tags.routing_pool` (`Media-Pool` / `Pro-EC2-Pool` / `Custom-Dedicated`) and `.tags.pricing_group` (`5+1`) inside `add_xray_xhttp_labels`, `add_xray_tcp_labels` (and optional `add_labels`) VRL transforms. | `ansible-playbook --syntax-check deploy_observability_agent.yml pull_observability_agent.yml` |
| **E3** | `roles/docker/observability-server/files/xconnect-traffic-split-scheduling.json` *(new)*<br>`tasks/xhttp_monitoring.yml` | Build the Grafana traffic-split scheduling dashboard (`datasource.uid: "victoriametrics"`, `schemaVersion: 39`) tracking live bandwidth and 24h high-speed vs. VPS pool reconciliation across `pool-media-stream`, `pool-media-fallback`, `pool-pro-ai-dev`, and `pool-pro-unclassified`. | `python3 -m json.tool roles/docker/observability-server/files/xconnect-traffic-split-scheduling.json > /dev/null` |
