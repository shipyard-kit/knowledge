---
title: XConnect-One Phase 1 Embedded Runtime (Trimmed xray-core / libXray + wireguard-go + Cross-Platform netConfigurator) Architecture Plan
description: 'Plans the single-binary embedded data-plane runtime for XConnect-One (--runtime=embedded|external): minimal xray-core/libXray registration, in-process wireguard-go UAPI with millisecond Level-1 hot restart, cross-platform netConfigurator replacing wg-quick, and delivery task breakdown.'
entity: xconnect-zero
doc_type: reference
lang: en
slug: xconnect-one-embedded-runtime-libxray-wireguard-go
status: published
tags:
- xconnect
- xconnect-zero
- xconnect-one
- libxray
- xray-core
- wireguard-go
- tun
- embedded-runtime
- cross-platform
- planning
---

# XConnect-One Phase 1 Embedded Runtime (Trimmed `xray-core` / `libXray` + `wireguard-go` + Cross-Platform `netConfigurator`) Architecture Plan

> [!IMPORTANT]
> This document defines the target architecture and cross-platform engineering spec for `XConnect-One` **Phase 1 single-binary embedded data-plane runtime (`Embedded Runtime`)**. By embedding a trimmed `xray-core` (aligned with `xconnect-app/libXray`), `wireguard-go` (in-process UAPI control), and a native `netConfigurator` (replacing external `wg-quick` / `wg` / `xray` CLIs), a single binary covers **Linux (systemd hosts + non-systemd Grok Bot containers), macOS, and Windows**—eliminating external dependency conflicts, fragile process-identity checks, and stale TUN/route residue.
>
> **Five Engineering Red Lines**:
> 1. **Smooth dual-runtime cutover (`--runtime=embedded|external`)**: Add `overlay/runtime/embedded` behind the existing `overlay/runtime.Lifecycle` (`Apply` / `Status` / `Diagnose` / `Down` / `Cleanup`), `RestartTransport`, and `DataPlaneHealth` interfaces, keeping `--runtime=external` as a one-flag rollback toggle until `embedded` completes acceptance.
> 2. **Minimal binary footprint & zero extra subprocesses**: Register only the **minimal protocol subset** (`dokodemo-door` inbound, `vless` + `freedom` outbound, `xhttp` + `tls`/`xtls` transport), and **exclude the ~29 MB `geoip.dat` / `geosite.dat` assets by default** (gated behind `-tags embed_geo`). Start/stop `core.Instance` and query `wireguard-go` UAPI in-process—dropping dependencies on external `xray` / `wg` / `wg-quick` / Homebrew `bash 4+` / `/bin/ps` / `/proc` / `lsof`.
> 3. **fd-scoped cleanup to eliminate zombie interfaces**: On macOS (`utun`), non-systemd Linux containers (e.g., Grok Bot), and Windows (Wintun), the TUN handle is owned directly by the `xconnect-one` process. On graceful exit or crash, the kernel tears down the interface and attached routes immediately as the fd closes.
> 4. **Millisecond Level-1 transport hot restart**: When `NetworkMonitor` detects a network switch or wake-from-sleep jump, `RestartTransport()` closes and recreates only the `xray-core` `core.Instance`—**keeping the TUN interface, dynamically assigned `10.66.0.x` IP, and system routes uninterrupted**—and then calls `device.IpcSet(...)` to nudge an immediate WireGuard re-handshake.
> 5. **Dynamic IPs & zero-CGO default builds**: `10.66.0.x` addresses, `AllowedIPs`, and `LocalPort` come strictly from signed control-plane `model.Config`; standard CLI/daemon builds remain pure-Go `CGO_ENABLED=0`, with Windows loading/embedding signed `wintun.dll` per arch as needed.

---

## 1. Pain Points and Repository Baseline Audit (2026-11-22)

| Component / Repo | Current Baseline | Remaining External-Mode Pain Points | Phase 1 Embedded Target |
| :--- | :--- | :--- | :--- |
| `XConnect-One` | `main` `f9aba0a` (`build 26`, `go 1.26.4`); `go.mod` currently depends only on `golang.org/x/sys` and `golang.org/x/term` | `overlay/runtime/desktop.go` shells out to `xray`, `wg`, `wg-quick`, `ip`/`route`, `pgrep`/`ps`/`/proc`, `lsof`; macOS requires Homebrew `bash 4+` and `libexec/xray` wrapper unpacking (`desktop_os_darwin.go`); hard kills in non-systemd containers can orphan `xconone0` and processes | Add `overlay/runtime/embedded` as a single binary for `linux/amd64`, `linux/arm64`, `darwin/arm64`, `darwin/amd64`, `windows/amd64`, preserving 100% interface parity with `Lifecycle`, `DataPlaneHealth`, `RestartTransport`, and `cmd/xconnect/main.go` |
| `xconnect-app/libXray` | `ai-workspace-xstream/xconnect-app/libXray` (`go 1.26.3`, `github.com/xtls/xray-core v1.260327.1-0.20260728075948-5ca6f4b7d4dc`) | `xray/xray.go` line 11 blank-imports `_ "github.com/xtls/xray-core/main/distro/all"` (all protocols + routing) and manages a package-global singleton `coreServer *core.Instance` + `coreServerMu`, hindering multi-instance hot restarts and trimming | Introduce a lightweight build tag (`-tags xconnect_minimal`) and non-singleton instance wrapper so mobile/desktop share the same trimmed transport and memory-reclaim strategy (`memory.InitForceFree`) |

---

## 2. Overall Architecture and `--runtime=embedded|external` Layering

```mermaid
flowchart TB
    CLI["cmd/xconnect/main.go (--runtime=embedded|external)"]
    SEL["Runtime Selector (defaults to external during transition -> switches to embedded after acceptance)"]
    EXT["overlay/runtime.Desktop (existing external wg-quick + xray process mode)"]
    EMB["overlay/runtime/embedded.Runtime (implements Lifecycle + Supervisable)"]

    CLI --> SEL
    SEL -->|"external"| EXT
    SEL -->|"embedded"| EMB

    subgraph EMBEDDED["XConnect-One Single-Binary Embedded Data Plane"]
        XHOST["xray_host.go: core.Instance (dokodemo-door UDP -> vless/xhttp/tls)"]
        WGHOST["wg_host.go: wireguard-go device.Device (in-memory IpcSet / IpcGet)"]
        NETCFG["netcfg_*.go: NetConfigurator (Linux netlink / macOS utun / Windows winipcfg+Wintun)"]
        MON["Existing NetworkMonitor + DataPlaneHealth + RestartTransport"]
        MON -->|"Level-1 hot restart"| XHOST
        MON -->|"Nudge peer handshake"| WGHOST
        WGHOST <-->|"Local 127.0.0.1:local_port UDP"| XHOST
        WGHOST <-->|"tun.Device frame R/W"| NETCFG
    end
```

---

## 3. Exact Design of the Three Core Modules

### 3.1 Module 1: Trimmed `xray-core` Registration and `libXray` Integration

#### 3.1.1 Minimal Protocol Registration List (Replacing `main/distro/all`)

In `overlay/runtime/embedded/xray_register.go` (and the future trimmed `libXray` build tag), **never import `github.com/xtls/xray-core/main/distro/all`**; explicitly blank-import only the minimal XConnect Zero subset:

| Layer | Required Packages (`github.com/xtls/xray-core`) | Purpose (matches `desktop.go:1066 renderXrayConfig`) | Explicitly Excluded (Size & Attack Surface) |
| :--- | :--- | :--- | :--- |
| **Core & JSON loader** | `app/dispatcher`, `app/proxyman/inbound`, `app/proxyman/outbound`, `main/json` (only if reusing `renderXrayConfig` JSON directly; omitted if constructing `core.Config` protobuf directly) | Builds and runs `core.New(pbConfig)` / `serial.ToTypedMessage(...)` | `router` (GeoIP/Geosite matcher), `stats` (WG handles stats client-side), `api`, `dns`, `fakedns`, `observatory` |
| **Inbound** | `proxy/dokodemo` | `dokodemo-door` on `127.0.0.1:<local_port>` UDP (plus `127.0.0.1:51821` TCP Peer Relay when `Mesh != nil`) | `vmess`, `trojan`, `shadowsocks`, `socks`, `http`, `wireguard` (built-in), `tun` |
| **Outbound** | `proxy/vless/outbound`, `proxy/freedom`, `proxy/blackhole` | `vless` (connects to Gateway `Transport.Server:Port`) + `freedom` (dial `sockopt`) | All other proxy outbounds removed |
| **Transport & Security** | `transport/internet/splithttp` (XHTTP), `transport/internet/tls`, `transport/internet/tcp`, `transport/internet/udp` | `xhttp` (`path` / `mode` / `host`) + `tls` (`serverName` / `fingerprint: "chrome"` / XTLS deps) + `sockopt` (`tcpKeepAliveIdle: 30`, `tcpKeepAliveInterval: 15`) | `ws`, `grpc`, `kcp`, `httpupgrade`, `reality` (conditionally compiled if needed later) |
| **Geo assets (~29 MB)** | Excluded by default; opt-in via `//go:build embed_geo` | XConnect Zero split routing happens at the TUN layer via `AllowedIPs`; Xray only encapsulates `dokodemo-door -> vless` | Saves **25–30 MB** binary size and load-time memory spike by default |

#### 3.1.2 Lifecycle and `renderXrayConfig` Reuse Strategy

- **Build & start/stop**:
  1. Reuse the semantics of `renderXrayConfig(config model.Config)` in `overlay/runtime/desktop.go`, **preferring direct `*core.Config` protobuf construction** (`serial.ToTypedMessage(&core.Config{Inbound: ..., Outbound: ...})`) to avoid temporary `xray.json` files on disk.
  2. Call `instance, err := core.New(pbConfig)` and `instance.Start()`; stop via `instance.Close()` (releases `127.0.0.1:<local_port>` in milliseconds).
  3. Adopt the same explicit memory-return policy as `libXray/memory`: invoke `debug.FreeOSMemory()` after startup and after `RestartTransport` closes the old instance (critical on mobile and low-RAM containers).
- **Three fragile checks eliminated**: no external `xray` binary lookup, no `/bin/ps` or `/proc` process-identity scraping, and no `lsof` local-port probing.

#### 3.1.3 Direct `XConnect-One` Integration vs. Deep `xconnect-app/libXray` Reuse

| Dimension | Option A: Direct Trimmed `xray-core` in `XConnect-One` | Option B: Refactor & Reuse `xconnect-app/libXray` | Combined Decision (Synergy) |
| :--- | :--- | :--- | :--- |
| **Instance isolation** | Native independent `core.Instance` objects with no global lock—ideal for Level-1 `RestartTransport()` | `libXray/xray/xray.go` currently holds global `coreServer` and `coreServerMu`, complicating dual-instance switchovers and tests | **`XConnect-One` (CLI/container/desktop daemon) embeds native `core.Instance` with minimal registration**; in parallel, submit a backward-compatible PR to `xconnect-app/libXray` adding `xconnect_minimal` build tag and non-singleton `InstanceHandle` for iOS `PacketTunnel` / Android `VpnService` |
| **Dependency hygiene** | `XConnect-One` `go.mod` pins `github.com/xtls/xray-core` directly without mobile glue (`cgo_bridge` / `android_wrapper`) | `libXray` pulls in Apple/Android bridges, Clash Meta parsing, Geo downloads, and batch ping | Clean separation: CLI/Daemon carries zero mobile deps; Flutter App shares the trimmed core via `libXray` FFI |
| **Binary delta (to measure)** | Minimal protocols + no Geo: far smaller than stock `xray` | Importing `main/distro/all` bloats the artifact | Compare `ls -lh` and `go tool nm` after the first minimal build |

---

### 3.2 Module 2: Embedded `wireguard-go` and UAPI Control (`overlay/runtime/embedded/wg_host.go`)

Imports standard upstream pure-Go WireGuard packages: `golang.zx2c4.com/wireguard/device`, `golang.zx2c4.com/wireguard/conn`, and `golang.zx2c4.com/wireguard/tun`.

1. **In-process init & config push (replacing `wg` CLI)**:
   - Construct `*device.Device` from `conn.NewDefaultBind()` and the `tun.Device` returned by `NetConfigurator.CreateTUN(...)`.
   - Convert Base64 WireGuard private key and Gateway public key to **lowercase hex** for WireGuard UAPI.
   - Push configuration atomically via `wgDevice.IpcSet(uapiConfig)`:
     ```text
     private_key=<hex_private_key>
     replace_peers=true
     public_key=<hex_gateway_pubkey>
     endpoint=127.0.0.1:<local_port>
     persistent_keepalive_interval=25
     allowed_ip=10.66.0.0/24
     ```
   - Bring up the protocol state machine: `wgDevice.Up()`.
2. **In-process zero-fork telemetry (replacing `wg show <iface> dump`)**:
   - `wgHost.Stats()` reads `wgDevice.IpcGet()` in memory (zero `fork/exec`) and parses `last_handshake_time_sec`, `rx_bytes`, and `tx_bytes`.
   - Feeds directly into existing `DataPlaneHealth(ctx)` (matching `wg_stats.go`) so containers without a `wg` binary accurately detect stale handshakes and recover.
3. **Millisecond Level-1 hot restart (`RestartTransport(ctx)`)**:
   - Triggered on Wi-Fi/cellular handoff, macOS wake-from-sleep, or repeated `DataPlaneHealth` failures while local TUN remains healthy.
   - Execution sequence (single-digit to tens of milliseconds total):
     1. Leave `tun.Device`, kernel-assigned `10.66.0.x` IP, and all `AllowedIPs` routes **completely untouched** (existing app TCP sessions stay alive).
     2. Close old `xrayHost.Close()` and immediately construct + `Start()` a fresh `xray` `core.Instance` (clean XHTTP/TLS pool to Gateway).
     3. Issue an incremental `IpcSet` (without `replace_peers=true`) on the running `wgDevice`:
        ```text
        public_key=<hex_gateway_pubkey>
        endpoint=127.0.0.1:<local_port>
        ```
        Forcing `wireguard-go` to drop stale UDP timers and immediately send a handshake packet into the new local `dokodemo-door` port.

---

### 3.3 Module 3: Cross-Platform `NetConfigurator` Abstraction (Replacing `wg-quick`)

Unified interface (`overlay/runtime/embedded/netcfg.go`):

```go
type NetConfigurator interface {
	// CreateTUN creates (or opens) the TUN device and returns the instance plus real kernel interface name (utunN on macOS)
	CreateTUN(desiredName string, mtu int) (tun.Device, string, error)
	// Configure sets IPv4/IPv6 CIDR, MTU, up state, and static AllowedIPs routes
	Configure(ctx context.Context, ifaceName string, localAddr netip.Prefix, mtu int, allowedIPs []netip.Prefix) error
	// Teardown removes attached host routes and releases interface resources (device itself vanishes on tun.Device.Close())
	Teardown(ctx context.Context, ifaceName string) error
}
```

#### Three-Platform Implementation Matrix

| Platform | `CreateTUN` Strategy | IP / MTU / Link Up | Route Programming (`AllowedIPs`) | Zombie Interface Prevention & `Teardown` | Privileges Required |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Linux** (`netcfg_linux.go`)<br>systemd + Grok Bot containers | `tun.CreateTUN(desiredName, mtu)` opening `/dev/net/tun` as `xconone0` | Pure Go **`github.com/vishvananda/netlink`**: `LinkByName` -> `LinkSetMTU` -> `AddrReplace` -> `LinkSetUp` (zero `ip` / `wg-quick` / `bash`) | `netlink.RouteReplace(&netlink.Route{LinkIndex: idx, Dst: dstNet})`, skipping conflicts overlapping `localAddr` | `/dev/net/tun` fd is exclusively owned; on exit or SIGKILL, the kernel auto-destroys the interface and routes. Startup optionally cleans rare legacy `xconone0` remnants | `root` or Docker `--cap-add=NET_ADMIN --device=/dev/net/tun` |
| **macOS** (`netcfg_darwin.go`) | `tun.CreateTUN("utun", mtu)`; kernel assigns an unused `utunN` (`dev.Name()`), avoiding name collisions | `ifconfig <utunN> inet <ip> <ip> netmask <mask> mtu <mtu> up` (or BSD `SIOCAIFADDR` `ioctl`; uses stock `/sbin/ifconfig`, no Homebrew) | `/sbin/route -n add -net <cidr> -interface <utunN>` (`replace` semantics); records `utunN` and pubkey fingerprint in `.state/runtime-state.json` | Closing `tun.Device` fd immediately reclaims `utunN` in macOS kernel; `Teardown` removes recorded routes and closes fd; LaunchDaemon uses `up --foreground --no-sudo` | `root` (`sudo` or LaunchDaemon) |
| **Windows** (`netcfg_windows.go`) | `tun.CreateTUN(desiredName, mtu)` creating a Wintun adapter via embedded/adjacent signed `wintun.dll` | Native **`golang.zx2c4.com/wireguard/windows/tunnel/winipcfg`** (`LUID` calling `SetIPAddressesForFamily` + `SetIPInterface` for `NLMTU`), avoiding localized `netsh` parsing bugs | Writes routes directly into the NDIS/IP stack via `winipcfg.LUID.SetRoutesForFamily(...)` (keeping `route`/`netsh` read-only for diagnostics) | `Teardown()` deletes interface routes and calls Wintun adapter `Close()` | Administrator / Windows Service (`LocalSystem`) |

---

## 4. Proposed Code Layout, Build Flags, and Size Baseline

### 4.1 New Directory Layout in `XConnect-One`

```text
XConnect-One/
└── overlay/
    └── runtime/
        ├── embedded/
        │   ├── runtime.go          # Implements runtime.Lifecycle + DataPlaneHealth + RestartTransport
        │   ├── xray_register.go    # Default minimal registration (dokodemo-door/vless/freedom/xhttp/tls)
        │   ├── xray_register_geo.go# //go:build embed_geo optional geoip/geosite assets (off by default)
        │   ├── xray_host.go        # core.New(pbConfig) / instance.Start() / Close() + FreeOSMemory
        │   ├── wg_host.go          # wireguard-go device + UAPI IpcSet / IpcGet + Level-1 NudgePeer
        │   ├── netcfg.go           # NetConfigurator interface and shared CIDR/route helpers
        │   ├── netcfg_linux.go     # vishvananda/netlink TUN IP/MTU/Route management
        │   ├── netcfg_darwin.go    # utun allocation and BSD inet/route setup
        │   ├── netcfg_windows.go   # wintun.dll + winipcfg native LUID IP/MTU/Route management
        │   ├── wintun_windows.go   # //go:embed per-arch wintun.dll loader (Windows builds only)
        │   └── runtime_test.go     # In-memory loopback unit tests (UAPI hex, config mapping, hot restart)
        └── runtime.go              # Existing interface unchanged
```

### 4.2 `go.mod` and Build Strategy

- **Core Go dependency additions**: `github.com/xtls/xray-core`, `golang.zx2c4.com/wireguard`, `github.com/vishvananda/netlink` (Linux), `golang.zx2c4.com/wireguard/windows` (Windows build tag).
- **Cross-compilation matrix (retaining `CGO_ENABLED=0`)**:
  - `GOOS=linux GOARCH=amd64 CGO_ENABLED=0 go build -trimpath ./cmd/xconnect` (covers systemd and Grok Bot Alpine/Debian/Distroless containers)
  - `GOOS=linux GOARCH=arm64 CGO_ENABLED=0 go build -trimpath ./cmd/xconnect`
  - `GOOS=darwin GOARCH=arm64 CGO_ENABLED=0 go build -trimpath ./cmd/xconnect`
  - `GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath ./cmd/xconnect`
  - *Note: All cross-builds are verified in CI; actual binary sizes will be recorded in this whitepaper after the first build, comparing against dropping `geoip/geosite` (~29 MB) and unused protocols.*

---

## 5. Phased Task Breakdown and Acceptance Matrix (Phase 1A – 1E)

| Task ID | Phase | Target Files / Repo | Core Deliverable | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **`Task E1-1`** | Phase 1A | `XConnect-One/overlay/runtime/embedded/` (`xray_register.go`, `xray_host.go`, `xray_register_geo.go`) | Minimal protocol registry + `core.Instance` built from `model.Config` + optional `embed_geo` flag | Unit test starts `dokodemo-door (127.0.0.1:0) -> vless/xhttp/tls` in memory, runs fast `Start()`/`Close()`, releases port cleanly, zero `xray` binary dependency |
| **`Task E1-2`** | Phase 1B | `XConnect-One/overlay/runtime/embedded/` (`wg_host.go`) | Embed `wireguard-go` (`device`/`conn`/`tun`), implement `IpcSet` (Base64→Hex keys), in-memory `IpcGet` feeding `DataPlaneHealth`, and Level-1 `RestartTransport()` | Unit test (using `tun/tuntest.NewChannelTUN`) verifies `IpcSet`/`IpcGet`, nondisruptive peer replay, and `RestartTransport()` triggering re-handshake without rebuilding TUN |
| **`Task E1-3`** | Phase 1C | `XConnect-One/overlay/runtime/embedded/` (`netcfg.go`, `netcfg_linux.go`, `netcfg_darwin.go`, `netcfg_windows.go`) | Implement and integrate three-platform `NetConfigurator` | 1. Minimal Linux image without `wg-quick`/`ip` creates `xconone0`, assigns `10.66.0.x/32` + `/24` route, leaves 0 residue after kill;<br>2. macOS allocates `utunN`, pings `10.66.0.1` bidirectionally, drops `utunN` on `Ctrl+C`;<br>3. Windows creates adapter and routes via Wintun + `winipcfg` without locale parsing bugs |
| **`Task E1-4`** | Phase 1D | `XConnect-One/cmd/xconnect/main.go` + CI workflow + install scripts | Add `--runtime=embedded|external` (or `XCONNECT_ONE_RUNTIME`); wire existing `NetworkMonitor` + `RestartTransport`; ship single-binary artifacts on all 4 targets | Both Mac (`10.66.0.2`) and Grok Bot container (`10.66.0.4`, with `wg`/`wg-quick`/`xray` deleted) connect to `ph-xconnect.svc.plus (10.66.0.1)` via the single binary; `RestartTransport()` keeps TUN IP up |
| **`Task E1-5`** | Phase 1E (Optional) | `ai-workspace-xstream/xconnect-app/libXray` | Add `//go:build xconnect_minimal` and multi-instance handle API to `libXray` so Flutter mobile/desktop share the trimmed core | `xconnect-app` builds iOS/Android FFI artifacts cleanly under `xconnect_minimal` with markedly smaller size |

---

## 6. Joint Evolution Path with Gateway Forwarding Policies (`08` Doc)

1. **Client and Gateway evolve independently for best fit**:
   - Client side (**this plan `09`**): converges **Mac / Windows / Linux systemd / Grok Bot container** onto one zero-dependency `xconnect-one` binary via the `embedded` runtime;
   - Gateway control & forwarding side (**preceding plan `08`**): `XConnect-Gateway` runs on Linux hosts/privileged containers (e.g., `ph-xconnect.svc.plus`), enforcing inter-node policies from `console.svc.plus/panel/xconnect-zero` via the `XCONNECT_ZERO_FWD` chain.
2. **Recommended delivery cadence**:
   - Ship **doc `08` Step 1 (`XConnect-Gateway` policy enforcer)** first—closing the console automation loop for manual rules on `ph-xconnect.svc.plus`;
   - Then proceed smoothly to **doc `09` Phases 1A–1D (`XConnect-One` `embedded` runtime)**—covering Mac and Grok Bot containers with one binary and eliminating external dependency and restart-residue issues.
