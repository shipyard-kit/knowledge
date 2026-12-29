---
title: XConnect Edge Node 8-Role Responsibility Boundaries, Ownership Matrix, and Composition Plan
description: Based on live runtime state on root@ph-xconnect.svc.plus (2026-11-18), defines responsibility boundaries, resource ownership, variable namespaces, dependency direction, ingress snippet contracts, composition scenarios, and migration steps for xconnect-edge-agent, xconnect-proxy, xconnect-gateway, caddy, fluxgate, haproxy, xray-core, and xray-exporter under roles/vhosts.
entity: xconnect-zero
doc_type: reference
lang: en
slug: xconnect-edge-node-role-decomposition-and-orchestration
status: published
tags:
- xconnect
- xconnect-zero
- xconnect-edge-agent
- xconnect-gateway
- xconnect-proxy
- xray-core
- xray-exporter
- fluxgate
- caddy
- haproxy
- ansible
- architecture
- planning
---

# XConnect Edge Node 8-Role Responsibility Boundaries, Ownership Matrix, and Composition Plan

> [!NOTE]
> This is an **Architecture & Implementation Baseline** document. Section 3 ("Runtime Baseline") reflects live inspections run on 2026-11-18 against `root@ph-xconnect.svc.plus` (`165.154.32.241`, Ubuntu 24.04) via `systemctl` / `ss` / `nft` / `ls`; Sections 10 and 11 record the 8 roles implemented in `ai-workspace-infra/playbooks` (`main` `fca7cc57`) and reconciliation with the live host.

---

## 1. Goals and Scope

### 1.1 Goal

Split edge-node Ansible roles into 8 **single-responsibility, unidirectional-dependency, freely composable** units so any node topology (classic Agent Proxy, pure Zero Gateway, or hybrid) can be assembled purely via the playbook's `roles:` list without hardcoding cross-role calls inside roles.

### 1.2 The 8 Roles in Scope

| # | Target Role Path | Layer |
|---|---|---|
| 1 | `roles/vhosts/xray-core` | L0 Foundation |
| 2 | `roles/vhosts/caddy` | L1 Ingress Engine |
| 3 | `roles/vhosts/fluxgate` | L1 Ingress Engine |
| 4 | `roles/vhosts/haproxy` | L1 Ingress Engine |
| 5 | `roles/vhosts/xconnect-proxy` | L2 Data-Plane Runtime |
| 6 | `roles/vhosts/xconnect-gateway` | L2 Data-Plane Runtime |
| 7 | `roles/vhosts/xray-exporter` | L3 Observability |
| 8 | `roles/vhosts/xconnect-edge-agent` | L3 Control Plane |

### 1.3 Out of Scope (Adjacent, Outside These 8 Roles)

| Runtime Unit | Owning Role | Notes |
|---|---|---|
| `vector.service` (`127.0.0.1:8686`) | `roles/vhosts/vector-agent` | Log/billing snapshot collector consuming `xray-exporter` and access logs |
| `xconnect-host-metrics.service` | `roles/vhosts/process_exporter` / `node_exporter` | Host-level metrics |
| `xconnect-journal-vacuum.timer` | `roles/vhosts/xconnect_node_log_policy` | journald retention policy |
| Kernel / qdisc baseline (`apply-fq-qdisc`) | Currently in `xconnect_proxy/tasks/network_baseline.yml`; move to `kernel_tuning` | Independent of protocol runtime |

---

## 2. Design Principles

1. **One Role, One Job**
   - Ingress engines manage only engine lifecycle and the `conf.d/` container directory—never business vhosts.
   - `xray-core` manages only the binary and geo assets, with no daemon.
   - Runtime roles manage only their own processes, config templates, sockets, and ingress snippets.
   - The control-plane role manages only the Agent binary, `/etc/agent/` config, and Agent service.
2. **Unidirectional dependencies**: Higher layers consume **artifacts** (file paths, sockets, ports) produced by lower layers; lower layers never reference upper-layer variables or paths.
3. **No cross-role `include_role`**: Composition lives strictly in the playbook `roles:` list; `meta/main.yml` declares hard dependencies only on L0 (`xray-core`).
4. **Pluggable ingress snippets**: Business roles drop vhost snippets into the active ingress engine's `conf.d/`; the engine is agnostic to snippet internals.
5. **Variable namespace isolation**: Each role reads/writes only its own prefix; shared cross-role contract variables use the `xconnect_` prefix (Section 6).
6. **Single owner per resource**: Every file, systemd unit, and port is created and modified by exactly one role (Section 5).
7. **Compatibility**: Keep legacy variable mappings (`agent_proxy_*` → new prefix) during renames so existing `-e` overrides keep working; never commit secrets to Git.
8. **Expose only port 443 publicly**: Nodes expose only `TCP 443` publicly (`80` only for ACME and HTTPS redirect). All traffic enters on `443` and splits by domain/path to local Unix sockets: Agent Proxy on `/split`, Zero Gateway on `/xconnect`, with WireGuard UDP encapsulated inside `/xconnect` VLESS. All other listeners (`51820/udp`, `1443`, Stats, exporters) stay private, protected by **both cloud firewall and host firewall**—never relying on just one layer.

---

## 3. Runtime Baseline: `ph-xconnect.svc.plus` (Audited 2026-11-18)

### 3.1 Processes and systemd Units

| systemd Unit | State | ExecStart / Key Args | User | Target Owner Role |
|---|---|---|---|---|
| `fluxgate.service` | enabled, running | `fluxgate run --config /etc/fluxgate/Fluxgatefile` (`ExecStartPre` runs `validate`) | root | `fluxgate` |
| `caddy.service` / `caddy-api.service` | **disabled** (installed, off) | — | — | `caddy` (mutually exclusive with fluxgate) |
| `xray.service` | enabled, running | `xray run -config /usr/local/etc/xray/config.json` (XHTTP) | `xray` | `xconnect-proxy` |
| `xray-tcp.service` | enabled, running | `xray run -config /usr/local/etc/xray/tcp-config.json` (TCP) | `caddy` | `xconnect-proxy` |
| `xconnect-gateway-xray.service` | enabled, running | `xray run -config /var/lib/xconnect-gateway/runtime/xray.json` | root | `xconnect-gateway` |
| `xconnect-gateway-sync.timer` → `.service` | enabled, every 1 min | `xconnect-gateway` signed-config sync | root | `xconnect-gateway` |
| `xconnect-gateway.service` | alias | — | — | `xconnect-gateway` |
| `xconnect-edge-agent.service` | enabled, running | `agent-proxy -config /etc/agent/account-agent.yaml` (also loads `conf.d/*.yaml`) | root | `xconnect-edge-agent` |
| `xray-exporter-xhttp.service` | enabled, running | `xray-exporter -l 127.0.0.1:8080 -e 127.0.0.1:10086 -u -p /var/log/xray/access.log --node-id ph-xconnect.svc.plus-xhttp` | root | `xray-exporter` |
| `xray-exporter-tcp.service` | enabled, running | `xray-exporter -l 127.0.0.1:8081 -e 127.0.0.1:10087 -u -p /var/log/xray/access.log --node-id ph-xconnect.svc.plus-tcp` | root | `xray-exporter` |

### 3.2 Listening Ports and Sockets

| Listener | Process | Purpose | Owner Role |
|---|---|---|---|
| `0.0.0.0:80`, `[::]:80` | fluxgate | HTTP / ACME | `fluxgate` |
| `0.0.0.0:443`, `[::]:443` | fluxgate | Unified TLS entry, routed by Host | `fluxgate` |
| `127.0.0.1:9102` | fluxgate | Engine metrics | `fluxgate` |
| `unix:/dev/shm/xray.sock` | xray (XHTTP) | Agent Proxy XHTTP backend (`/split`) | `xconnect-proxy` |
| `127.0.0.1:10086` | xray (XHTTP) | Stats / user API | `xconnect-proxy` |
| `*:1443` | xray (TCP) | Agent Proxy TCP entry; bound on all addresses locally, **blocked publicly** by cloud firewall (see 3.5) | `xconnect-proxy` |
| `127.0.0.1:10087` | xray (TCP) | Stats / user API | `xconnect-proxy` |
| `unix:/run/xconnect-gateway/xray.sock` (`0660`) | xray (Gateway) | Gateway VLESS/XHTTP backend (`/xconnect`) | `xconnect-gateway` |
| `0.0.0.0:51820/udp`, `[::]:51820/udp` | kernel WireGuard | `xconzero0` (`10.66.0.1/32`). **Not public**: WireGuard UDP arrives encapsulated in VLESS over `443 /xconnect` and is redirected by Gateway Xray's `freedom` outbound to `127.0.0.1:51820`. Kernel WireGuard cannot bind only `127.0.0.1`; public access is blocked by cloud firewall (see 3.5) | `xconnect-gateway` |
| `127.0.0.1:8080` / `127.0.0.1:8081` | xray-exporter | XHTTP / TCP metrics | `xray-exporter` |
| `127.0.0.1:10088` (**planned**) | xray (Gateway) | Gateway Stats API for billing separation (Section 7) | `xconnect-gateway` |
| `127.0.0.1:8082` (**planned**) | xray-exporter | Gateway metrics | `xray-exporter` |
| `127.0.0.1:8686` | vector | Out of scope (`vector-agent`) | — |

> [!WARNING]
> **Port fact correction**: Earlier drafts of `README.md` listed `XConnect-Gateway` Stats at `127.0.0.1:10087`. In reality, `10087` belongs to `xray-tcp.service` (Agent Proxy TCP), and Gateway Xray currently has **no** Stats API port enabled. When adding Gateway Stats, allocate a fresh port (recommended `127.0.0.1:10088`)—never reuse `10087`.

### 3.3 Filesystem

| Path | Contents | Owner Role |
|---|---|---|
| `/usr/local/bin/xray` | Xray binary (shared by all three Xray instances) | `xray-core` |
| `/usr/local/share/xray/{geoip,geosite}.dat` | Routing assets | `xray-core` |
| `/usr/local/bin/fluxgate`, `/etc/fluxgate/Fluxgatefile` | Engine and base config (`metrics 127.0.0.1:9102` + `import /etc/fluxgate/conf.d/*.conf`) | `fluxgate` |
| `/etc/fluxgate/tls/` | Certificates (both vhosts currently share `agent-proxy.crt/.key`) | `fluxgate` (dir); cert delivery owns contents |
| `/etc/fluxgate/conf.d/ph-xconnect.conf` | `ph-xconnect.svc.plus`: `/split` → `/dev/shm/xray.sock`, `/xray-exporter/{xhttp,tcp}/*` → `:8080/:8081` | `xconnect-proxy` (snippet) |
| `/etc/fluxgate/conf.d/ph-xconnect-gateway.conf` | `ph-xconnect-gateway-01.svc.plus`: `/xconnect` → `/run/xconnect-gateway/xray.sock`, plus exporter paths | `xconnect-gateway` (snippet) |
| `/usr/local/etc/xray/config.json`, `tcp-config.json` | Runtime configs generated by Agent from templates + control plane users | Generator: `xconnect-edge-agent` process; template owner: `xconnect-proxy` |
| `/usr/local/etc/xray/templates/xray.{xhttp,tcp}.template.json` | Runtime config templates | `xconnect-proxy` |
| `/var/log/xray/access.log` (group `xray-access`, `0660`) | Shared access log | `xconnect-proxy` (create); `xray-exporter` (read-only) |
| `/usr/local/bin/xconnect-gateway` | Gateway CLI | `xconnect-gateway` |
| `/var/lib/xconnect-gateway/state.json` | Enrollment identity (device credential) | `xconnect-gateway` (sensitive; never in Git/logs) |
| `/var/lib/xconnect-gateway/runtime/{signed-config.json,xray.json,xconzero0.conf,xray-applied.sha256,overlay-status.json,gateway-telemetry.json}` | Signed config & runtime state | `xconnect-gateway`; `overlay-status.json` / `gateway-telemetry.json` read by `xconnect-edge-agent` |
| `/usr/local/bin/agent-proxy` | Edge Agent binary | `xconnect-edge-agent` |
| `/etc/agent/account-agent.yaml` | Shared base config (Controller URL, Token, timeout, Region) | `xconnect-edge-agent` (sensitive) |
| `/etc/agent/conf.d/01-agent-proxy.yaml` | Agent Proxy profile (`role: agent-proxy`) | `xconnect-edge-agent` |
| `/etc/agent/conf.d/02-ph-xconnect-gateway.yaml` | Gateway profile (`role: gateway`, `networkId: net-ph-xconnect`) | `xconnect-edge-agent` |

### 3.4 Runtime Topology

```text
            [ Public entry: TCP 443 only (80 for ACME / redirect) — verified 2026-11-18 ]
            [ TCP 1443 & UDP 51820 bind locally but are blocked publicly by cloud firewall ]
                                         │
                                         ▼
                          [ fluxgate.service :80/:443 ]
                            (fluxgate)
                                         │ Routed by Host
   ┌─────────────────────────────────────┴──────────────────────────┐
   ▼ ph-xconnect.svc.plus                                           ▼ ph-xconnect-gateway-01.svc.plus
   conf.d/ph-xconnect.conf                                          conf.d/ph-xconnect-gateway.conf
   (Snippet owner: xconnect-proxy)                                  (Snippet owner: xconnect-gateway)
   │ /split                                                         │ /xconnect (VLESS over XHTTP carrying WG UDP)
   ▼ h2c over unix                                                  ▼ h2c over unix
 /dev/shm/xray.sock                                               /run/xconnect-gateway/xray.sock
 [ xray.service ]                                                 [ xconnect-gateway-xray.service ]
   │ Stats :10086                                                   │ inbound xconnect-vless-in
   │ (xray-tcp :1443 / Stats :10087)                                │ → outbound xconnect-wireguard
   ▼                                                                │   freedom redirect 127.0.0.1:51820
 [ xray-exporter-xhttp :8080 ]                                      ▼
 [ xray-exporter-tcp   :8081 ]  ◀── /var/log/xray/access.log      [ xconzero0 :51820/udp, loopback only ]
   (xray-exporter)                                                  ▲ signed-config apply
                                                                 [ xconnect-gateway-sync.timer ]

 ───────────────────────────────────────────────────────────────────────────
 [ xconnect-edge-agent.service ]  (xconnect-edge-agent)
   ├─ /etc/agent/account-agent.yaml           shared: controller / token / region
   ├─ conf.d/01-agent-proxy.yaml       ──▶ writes /usr/local/etc/xray/*.json, reloads xray / xray-tcp
   └─ conf.d/02-ph-xconnect-gateway.yaml ──▶ reads overlay-status / gateway-telemetry, reports to accounts
   ↕ HTTPS: https://accounts.svc.plus (/api/agent-server/v1/*)
```

### 3.5 Public Entry and Firewall Probe Results (2026-11-18)

Active probes from external host `prod-k3s-v6.svc.plus` to `ph-xconnect.svc.plus` (`165.154.32.241`) with concurrent `tcpdump` on `eth0`:

| Port / Path | External Probe | Host `eth0` Capture | Actual State & Mechanism |
|---|---|---|---|
| `TCP 443` (`/split/`, `/xconnect/`) | Reachable; HTTP/2 `400` (reached XHTTP parser) | Full TLS handshake & payload | Sole public business entry; routed by `fluxgate` to `/dev/shm/xray.sock` or `/run/xconnect-gateway/xray.sock` |
| `TCP 80` | `open` | — | ACME / HTTPS redirect |
| `TCP 1443` / `10086` / `8080` | `closed/filtered` (timeout) | `0 packets` | Blocked upstream by cloud firewall |
| `UDP 51820` | No UDP reply | `0 packets captured` | Blocked upstream by cloud firewall |

Findings:
1. **UDP-over-VLESS path works**: `xconnect-vless-in` in `/var/lib/xconnect-gateway/runtime/xray.json` listens on `/run/xconnect-gateway/xray.sock,0660` (`xhttp`, path `/xconnect`) and sends everything to `freedom` outbound `xconnect-wireguard` (`redirect: "127.0.0.1:51820"`) into kernel `xconzero0` (`ListenPort = 51820`).
2. **Host firewall layer gap (needs defense-in-depth)**: `ufw` was `inactive`, `iptables` defaulted to `INPUT ACCEPT`, and `nftables` only held Fail2ban (`sshd`), leaving `51820/udp` and `1443/tcp` protected solely by the cloud security group. Per Principle 8, `xconnect-gateway` must add an `nftables` rule allowing `51820/udp` **strictly on `iif "lo"`**.

---

## 4. Eight Role Responsibility Cards

Each card defines **Responsibility**, **Owned Resources**, **Inputs**, **Outputs**, and **Explicitly Forbidden**.

### 4.1 `xray-core` (L0)

- **Responsibility**: Install pinned, sha256-verified Xray binary and geo routing assets.
- **Owns**: `/usr/local/bin/xray`, `/usr/local/share/xray/`, cache `/var/cache/xray-core/`.
- **Inputs**: None (only `ansible_architecture`).
- **Outputs**: `xray_core_binary_path`, `xray_core_asset_dir`, `xray_core_version`; handler event `xray-core binary changed` (via `listen`, subscribed by runtime roles).
- **Forbidden**: Creating systemd units, config files, groups, or log dirs; knowing about XHTTP / TCP / Gateway.

### 4.2 `caddy` (L1)

- **Responsibility**: Install Caddy, base `Caddyfile`, `conf.d/` dir, lifecycle, and optional metrics.
- **Owns**: `/usr/bin/caddy`, `/etc/caddy/Caddyfile` (`import conf.d/*.caddy` & `*.conf`), `/etc/caddy/conf.d/`, `/etc/caddy/tls/`, `caddy.service`.
- **Inputs**: Active only when `xconnect_ingress_engine == 'caddy'`.
- **Outputs**: `caddy_conf_d_dir`, handler `Reload caddy` (`listen: reload ingress`).
- **Forbidden**: Rendering business vhosts (`agent-proxy.Caddyfile`, `/split`, `/xconnect`, etc.).

### 4.3 `fluxgate` (L1)

- **Responsibility**: Install Fluxgate (Pingora), base `Fluxgatefile`, `conf.d/` dir, `validate` check, and lifecycle.
- **Owns**: `/usr/local/bin/fluxgate`, `/etc/fluxgate/Fluxgatefile`, `/etc/fluxgate/conf.d/`, `/etc/fluxgate/tls/`, `fluxgate.service`, `127.0.0.1:9102`.
- **Inputs**: `xconnect_ingress_engine == 'fluxgate'`.
- **Outputs**: `fluxgate_conf_d_dir`, handler `Reload fluxgate` (`listen: reload ingress`).
- **Forbidden**: Rendering business vhosts by default (`fluxgate_vhost_enabled` kept only as a compat flag defaulting to `false`).

### 4.4 `haproxy` (L1)

- **Responsibility**: Install HAProxy, `haproxy.cfg` skeleton, PEM assembly, stats, and lifecycle.
- **Owns**: `/usr/sbin/haproxy`, `/etc/haproxy/haproxy.cfg`, `/etc/haproxy/conf.d/`, `/etc/haproxy/certs/`, `haproxy.service`, `127.0.0.1:8404`.
- **Inputs**: `xconnect_ingress_engine == 'haproxy'`.
- **Outputs**: `haproxy_conf_d_dir`, handler `Reload haproxy` (`listen: reload ingress`).
- **Forbidden**: Hardcoding backend sockets or business domains.
- **Note**: HAProxy handles h2c-over-unix XHTTP differently than Caddy/Fluxgate, requiring its own `.cfg` snippet template.

### 4.5 `xconnect-proxy` (L2)

- **Responsibility**: Classic Agent Proxy Xray data plane (XHTTP + TCP dual instances) plus its ingress snippet.
- **Owns**:
  - `xray.service` (user `xray`), `xray-tcp.service` (currently user `caddy`, legacy — see Section 12)
  - `/usr/local/etc/xray/templates/xray.{xhttp,tcp}.template.json`
  - Users/groups: `xray`, `xray-access`
  - `/var/log/xray/access.log`, `/etc/logrotate.d/xray-access`, journald retention drop-in
  - Ingress snippet: `{{ xconnect_ingress_conf_d_dir }}/{{ xconnect_proxy_domain }}.conf` (`/split` → `/dev/shm/xray.sock`)
- **Inputs**: `xray_core_binary_path` from `xray-core`; `xconnect_ingress_engine` / `xconnect_ingress_conf_d_dir`.
- **Outputs**: `/dev/shm/xray.sock`, `*:1443`, `127.0.0.1:10086`, `127.0.0.1:10087`, `/var/log/xray/access.log`; appends `xhttp` and `tcp` entries to `xray_exporter_instances` (labeled `service: xconnect-proxy`, `billing_scope: proxy`).
- **Xray config requirement**: Fixed inbound tags (`proxy-xhttp-in`, `proxy-tcp-in`) must never be omitted from templates.
- **Forbidden**: Downloading Xray; installing `agent-proxy`; rendering `/etc/agent/*`; creating `xconnect-edge-agent.service`; rendering Gateway profiles; calling Controller enrollment.

### 4.6 `xconnect-gateway` (L2)

- **Responsibility**: XConnect Zero data-plane gateway: `xconnect-gateway` CLI, enrollment (`join`), signed-config sync, WireGuard interface, dedicated Xray instance, and its ingress snippet.
- **Owns**:
  - `/usr/local/bin/xconnect-gateway`, `/var/lib/xconnect-gateway/` (`state.json` and `runtime/`)
  - `xconnect-gateway-xray.service`, `xconnect-gateway-sync.{service,timer}`, `xconnect-gateway.service` alias
  - `xconzero0` (`ListenPort 51820`, loopback-only traffic redirected from Gateway Xray `freedom`)
  - Host firewall rule dropping non-loopback `51820/udp` (`nftables`, table `xconnect_gateway`)
  - Ingress snippet: `{{ xconnect_ingress_conf_d_dir }}/{{ xconnect_gateway_domain }}.conf` (`/xconnect` → `/run/xconnect-gateway/xray.sock`)
- **Inputs**: `xray-core`; `wireguard-tools`; one-time join URI (from Vault, `no_log: true`); `xconnect_ingress_*`.
- **Outputs**: `/run/xconnect-gateway/xray.sock`, `xconzero0`, `overlay-status.json`, `gateway-telemetry.json`; facts `xconnect_gateway_id`, `xconnect_gateway_network_id`, `xconnect_gateway_state_dir`, `xconnect_gateway_domain`; appends `gateway` entry to `xray_exporter_instances` (`service: xconnect-gateway`, `billing_scope: zero`, `gateway_id`, `network_id`).
- **Xray config requirement (planned)**: Enable `stats`/`api` (`127.0.0.1:10088`), per-user `policy` traffic stats, and separate log `/var/log/xray/gateway-access.log`. Because `xconnect-gateway` generates this file from signed config, the change belongs in `xconnect-zero-gateway` source code, not Ansible alone.
- **Forbidden**: Rendering `/etc/agent/conf.d/*` (owned by `xconnect-edge-agent`); modifying `xray.service`; repeating `join` once `state.json` exists.

### 4.7 `xray-exporter` (L3 Observability)

- **Responsibility**: Export Xray Stats API and access logs as Prometheus metrics and billing snapshots carrying **source labels** separating `xconnect-proxy` from `xconnect-gateway` (Section 7).
- **Owns**: `/usr/local/bin/xray-exporter`, `xray-exporter-<instance>.service` (one per Xray instance), `/var/lib/xray-exporter/<instance>-snapshots.json`, `127.0.0.1:8080/8081/8082`.
- **Inputs**: `xray_exporter_instances` populated by runtime roles:
  - `xconnect-proxy` appends `xhttp` (`:10086`) and `tcp` (`:10087`);
  - `xconnect-gateway` appends `gateway` (`:10088`, planned).
- **Outputs**: One local port per instance; metrics and snapshots stamped with Section 7 labels.
- **Forbidden**: Modifying Xray configs; creating access logs; guessing Proxy vs. Gateway ownership (labels must come explicitly from the runtime role); rendering public vhosts (target is a dedicated `00-xray-exporter.snippet` imported by business snippets — see Section 12).

### 4.8 `xconnect-edge-agent` (L3 Control Plane)

- **Responsibility**: Edge Agent binary, configuration (base + `conf.d/` multi-profile), and service lifecycle—**nothing else**.
- **Owns**:
  - `/usr/local/bin/agent-proxy` (GitHub Release + sha256; never `go build` on target host)
  - `/etc/agent/account-agent.yaml` (`0600`, holds Token)
  - `/etc/agent/conf.d/NN-*.yaml` (rendered from `xconnect_edge_agent_profiles`)
  - `xconnect-edge-agent.service`; retirement of legacy `agent-proxy` / `agent-svc-plus` units
  - Post-deploy Controller probe (`/api/agent-server/v1/status`, `no_log: true`)
- **Inputs**:
  - Controller URL / Token (Vault)
  - If paired with `xconnect-proxy`: template paths, rendered output paths, unit names to reload
  - If paired with `xconnect-gateway`: `xconnect_gateway_id`, `network_id`, `state_dir`, and both telemetry paths
- **Outputs**: Generates `/usr/local/etc/xray/config.json` / `tcp-config.json` at runtime; ships Gateway telemetry.
- **Forbidden**: Calling `include_role` on other roles (move legacy `ingress_exclusivity`, `xconnect_proxy`, `xray-exporter`, `vector-agent` calls into playbooks); installing Xray; writing ingress snippets; stopping k3s.

---

## 5. Single-Owner Resource Matrix

`O` = Owner (creates/edits); `R` = Read-only consumer; `G` = Runtime-generated by process; blank = unrelated.

| Resource | xray-core | caddy | fluxgate | haproxy | xconnect-proxy | xconnect-gateway | xray-exporter | xconnect-edge-agent |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| `/usr/local/bin/xray` | O | | | | R | R | | |
| `/usr/local/share/xray/*.dat` | O | | | | R | R | | |
| Engine binary + base config + `conf.d/` dir | | O | O | O | | | | |
| `conf.d/<proxy-domain>.conf` | | R | R | R | O | | | |
| `conf.d/<gateway-domain>.conf` | | R | R | R | | O | | |
| `xray.service` / `xray-tcp.service` | | | | | O | | | |
| `xray.{xhttp,tcp}.template.json` | | | | | O | | | R |
| `/usr/local/etc/xray/{config,tcp-config}.json` | | | | | R | | | G |
| `/var/log/xray/access.log` + logrotate | | | | | O | | R | |
| `/dev/shm/xray.sock`, `:1443`, `:10086`, `:10087` | | R | R | R | O | | R | |
| `/usr/local/bin/xconnect-gateway` | | | | | | O | | |
| `/var/lib/xconnect-gateway/state.json` | | | | | | O | | |
| `runtime/overlay-status.json`, `gateway-telemetry.json` | | | | | | G | | R |
| `xconnect-gateway-xray.service`, `-sync.timer` | | | | | | O | | |
| `/run/xconnect-gateway/xray.sock` | | R | R | R | | O | | |
| `xconzero0` / `51820/udp` (loopback only) + host firewall | | | | | | O | | |
| `xray-exporter-*.service`, `:8080/:8081/:8082` | | | | | | | O | |
| Instance entries & labels in `xray_exporter_instances` | | | | | O (xhttp/tcp) | O (gateway) | R | |
| `/var/log/xray/gateway-access.log` (planned) | | | | | | O | R | |
| `/usr/local/bin/agent-proxy` | | | | | | | | O |
| `/etc/agent/account-agent.yaml` | | | | | | | | O |
| `/etc/agent/conf.d/*.yaml` | | | | | | | | O |
| `xconnect-edge-agent.service` | | | | | | | | O |

---

## 6. Cross-Role Contract Variables

Only the `xconnect_` variables below may cross role boundaries (placed in `group_vars/` or playbook `vars:`, never inside a role's `defaults/`).

| Variable | Default | Producer | Consumer | Notes |
|---|---|---|---|---|
| `xconnect_ingress_engine` | `fluxgate` | playbook / inventory | 3 ingress engines, `xconnect-proxy`, `xconnect-gateway` | One of `fluxgate` / `caddy` / `haproxy` (mutually exclusive) |
| `xconnect_ingress_conf_d_dir` | derived: `/etc/{fluxgate,caddy,haproxy}/conf.d` | ingress role (`set_fact`) | business roles | Target directory for snippets |
| `xconnect_ingress_tls_dir` | `/etc/<engine>/tls` | ingress role | business roles | Certificate directory |
| `xconnect_proxy_domain` | `inventory_hostname` | inventory | `xconnect-proxy`, `xconnect-edge-agent` | e.g., `ph-xconnect.svc.plus` |
| `xray_exporter_instances` | `[]` | `xconnect-proxy`, `xconnect-gateway` (append) | `xray-exporter` | API addr, listen port, access log, Section 7 labels |
| `xconnect_gateway_id` | `{{ inventory_hostname_short }}-gateway-01` | inventory | `xconnect-gateway`, `xconnect-edge-agent` | e.g., `ph-xconnect-gateway-01` |
| `xconnect_gateway_domain` | — | inventory | `xconnect-gateway`, `xconnect-edge-agent` | e.g., `ph-xconnect-gateway-01.svc.plus` |
| `xconnect_gateway_network_id` | — | inventory / join | `xconnect-gateway`, `xconnect-edge-agent` | e.g., `net-ph-xconnect` |
| `xconnect_gateway_state_dir` | `/var/lib/xconnect-gateway` | `xconnect-gateway` | `xconnect-edge-agent` | Root dir for telemetry files |
| `xconnect_controller_url` | `https://accounts.svc.plus` | inventory | `xconnect-edge-agent`, `xconnect-gateway` | Controller base URL |

Private role prefixes: `xray_core_*`, `caddy_*`, `fluxgate_*`, `haproxy_*`, `xconnect_proxy_*` (compat fallback `xray_*` / `agent_proxy_*`), `xconnect_gateway_*`, `xray_exporter_*`, `xconnect_edge_agent_*` (compat fallback `agent_*` / `agent_proxy_*`).

---

## 7. `xray-exporter` Traffic and Billing Label Spec (Proxy vs. Gateway)

### 7.1 Problem: Live Data Cannot Be Separated Today

Audit of `ph-xconnect.svc.plus` on 2026-11-18 surfaced these gaps:

| Observation | Impact |
|---|---|
| `xray-exporter` metrics (`xray_traffic_uplink_bytes_total{dimension,target}`, `xray_unique_users`) carry **no node or service labels** | Scrapers can only guess origin by `instance` port |
| Only `xhttp` and `tcp` exporters exist—**no Gateway instance** | Gateway traffic never enters metrics or billing |
| Gateway Xray (`/var/lib/xconnect-gateway/runtime/xray.json`) has **no `stats`/`api`/`policy`**, only `log.loglevel: warning` | Adding an exporter alone collects nothing |
| Both `xhttp` and `tcp` exporters read the same `/var/log/xray/access.log` | Log-based user metrics get double-counted |
| Agent Proxy XHTTP inbound has no tag (Gateway uses `xconnect-vless-in`) | Cannot filter by inbound dimension |
| Billing snapshots distinguish instances solely via `--node-id` (e.g., `ph-xconnect.svc.plus-xhttp`) | Billing must parse string suffixes—fragile |

### 7.2 Label Dictionary

Every metric, billing snapshot, and Vector event from an exporter instance must carry these labels (passed through verbatim from `xray_exporter_instances`):

| Label | Required | Values | Purpose |
|---|:-:|---|---|
| `service` | ✅ | `xconnect-proxy` \| `xconnect-gateway` | Primary split dimension |
| `billing_scope` | ✅ | `proxy` \| `zero` | Billing classification (`proxy` = Agent Proxy sub, `zero` = XConnect Zero) |
| `transport` | ✅ | `xhttp` \| `tcp` \| `gateway-xhttp` | Transport inside service |
| `instance` | ✅ | `xhttp` \| `tcp` \| `gateway` | Matches systemd unit `xray-exporter-<instance>` |
| `node` | ✅ | `inventory_hostname`, e.g., `ph-xconnect.svc.plus` | Physical host |
| `region` | ✅ | e.g., `PH` | Regional reporting |
| `environment` | ✅ | `prod` \| `uat` \| `sit` | Environment isolation (`--environment`) |
| `inbound_tag` | ✅ | `proxy-xhttp-in` \| `proxy-tcp-in` \| `xconnect-vless-in` | Matches Xray inbound tag |
| `gateway_id` | Gateway req | e.g., `ph-xconnect-gateway-01` | Zero gateway dimension |
| `network_id` | Gateway req | e.g., `net-ph-xconnect` | Zero tenant network billing rollup |

> [!IMPORTANT]
> - High-cardinality user identifiers (`user` / `email` / device ID) belong strictly on `-u` traffic metrics and billing snapshots—**never** in the common labels above.
> - Gateway `-u` identifies Zero devices while Proxy identifies subscribed emails; keep them separate via `service` / `billing_scope` and never merge colliding strings in billing.

### 7.3 Billing Snapshot `node_id` Convention

| Instance | `node_id` | Snapshot File |
|---|---|---|
| Proxy XHTTP | `<node>:xconnect-proxy:xhttp`, e.g., `ph-xconnect.svc.plus:xconnect-proxy:xhttp` | `/var/lib/xray-exporter/xhttp-snapshots.json` |
| Proxy TCP | `ph-xconnect.svc.plus:xconnect-proxy:tcp` | `/var/lib/xray-exporter/tcp-snapshots.json` |
| Gateway | `<node>:xconnect-gateway:<gateway_id>`, e.g., `ph-xconnect.svc.plus:xconnect-gateway:ph-xconnect-gateway-01` | `/var/lib/xray-exporter/gateway-snapshots.json` |

> [!WARNING]
> Live `node_id`s are `ph-xconnect.svc.plus-xhttp` / `-tcp`. Renaming them creates new node rows in `accounts` and orphans history. Recommendation: **keep existing `node_id`s and add `service` / `billing_scope` fields** (after ensuring `accounts` accepts unknown fields cleanly).

Snapshots add `service`, `billing_scope`, `transport`, `gateway_id`, and `network_id`.

### 7.4 Example `xray_exporter_instances` (`ph-xconnect.svc.plus`)

```yaml
xray_exporter_common_labels:
  node: "{{ inventory_hostname }}"
  region: "{{ xconnect_region }}"
  environment: "{{ xconnect_environment | default('prod') }}"

# appended by xconnect-proxy
- name: xhttp
  api: 127.0.0.1:10086
  listen: 127.0.0.1:8080
  access_log: /var/log/xray/access.log
  node_id: ph-xconnect.svc.plus-xhttp          # retain live value
  labels:
    service: xconnect-proxy
    billing_scope: proxy
    transport: xhttp
    instance: xhttp
    inbound_tag: proxy-xhttp-in

- name: tcp
  api: 127.0.0.1:10087
  listen: 127.0.0.1:8081
  access_log: /var/log/xray/tcp-access.log     # planned: split from xhttp
  node_id: ph-xconnect.svc.plus-tcp
  labels:
    service: xconnect-proxy
    billing_scope: proxy
    transport: tcp
    instance: tcp
    inbound_tag: proxy-tcp-in

# appended by xconnect-gateway
- name: gateway
  api: 127.0.0.1:10088
  listen: 127.0.0.1:8082
  access_log: /var/log/xray/gateway-access.log
  node_id: "ph-xconnect.svc.plus:xconnect-gateway:ph-xconnect-gateway-01"
  labels:
    service: xconnect-gateway
    billing_scope: zero
    transport: gateway-xhttp
    instance: gateway
    inbound_tag: xconnect-vless-in
    gateway_id: ph-xconnect-gateway-01
    network_id: net-ph-xconnect
```

Resulting metrics:

```text
xray_traffic_uplink_bytes_total{service="xconnect-proxy",billing_scope="proxy",transport="xhttp",instance="xhttp",node="ph-xconnect.svc.plus",region="PH",environment="prod",inbound_tag="proxy-xhttp-in",dimension="inbound",target="proxy-xhttp-in"} 1.2e+09
xray_traffic_uplink_bytes_total{service="xconnect-gateway",billing_scope="zero",transport="gateway-xhttp",instance="gateway",gateway_id="ph-xconnect-gateway-01",network_id="net-ph-xconnect",node="ph-xconnect.svc.plus",region="PH",environment="prod",inbound_tag="xconnect-vless-in",dimension="inbound",target="xconnect-vless-in"} 3.4e+08
```

### 7.5 Where Labels Are Applied

Today `xray-exporter` exposes only `--node-id` / `--environment` (no generic constant-label flag). Roll out in two steps:

| Phase | Approach | Where |
|---|---|---|
| Transition | Apply on scrape side: Vector `prometheus_scrape` → `remap` keyed by port (`8080`/`8081`/`8082`), or Prometheus `static_configs.labels`, rendered by `xray-exporter` role | `vector-agent` template, `xray-exporter` role |
| Target | Add repeatable `--const-label key=value` (+ env var) to `xray-exporter` so all metrics and snapshots carry labels natively | `xray-exporter` repo + service template |

### 7.6 Implementation Responsibilities

| Role / Repo | Required Work |
|---|---|
| `xconnect-proxy` | Add inbound tags `proxy-xhttp-in` / `proxy-tcp-in`; split TCP access log; append two items to `xray_exporter_instances` |
| `xconnect-gateway` | Append `gateway` to `xray_exporter_instances`; expose no new public ports (`10088`/`8082` on `127.0.0.1`, `51820/udp` loopback-only) |
| `xconnect-zero-gateway` source | Emit `stats`, `api` (`HandlerService` + `StatsService` on `127.0.0.1:10088`), `policy` (`statsUserUplink`/`statsUserDownlink`/inbound), and `log.access` → `/var/log/xray/gateway-access.log` |
| `xray-exporter` role | Loop over `xray_exporter_instances` to render `xray-exporter-<instance>.service`; render scrape labels (transition) or `--const-label` (target) |
| `xray-exporter` source | Implement `--const-label`; add `service` / `billing_scope` / `transport` / `gateway_id` / `network_id` to snapshots |
| `vector-agent` role | Tag by port during transition; forward labels into billing and log pipelines |
| `accounts` | Accept new snapshot fields; split billing by `billing_scope`, attributing Zero traffic to network owner via `network_id` |
| `xconnect-edge-agent` | Attach `gateway_id` / `network_id` to Gateway telemetry matching exporter labels for console reconciliation |

### 7.7 Acceptance Criteria

1. `curl -s 127.0.0.1:8080/scrape`, `:8081/scrape`, `:8082/scrape` (or scraped Vector/Prometheus series) carry `service` and `billing_scope` = `proxy/proxy/zero`.
2. `sum by (service) (rate(xray_traffic_uplink_bytes_total[5m]))` yields both `xconnect-proxy` and `xconnect-gateway` series.
3. Pushing 100 MB through the Gateway tunnel increments only `billing_scope="zero"` by ~100 MB (`proxy` unchanged), and vice versa.
4. Daily snapshots in `accounts` aggregate cleanly by `billing_scope` and `network_id`, summing to total node bytes (`< 1%` error).
5. A user holding both a Proxy subscription and a Zero device appears as two separate billing records (`proxy` vs. `zero`).

---

## 8. Dependency Direction and Handler Contract

```mermaid
flowchart BT
  core["xray-core (L0)"]
  caddy["caddy (L1)"]
  flux["fluxgate (L1)"]
  hap["haproxy (L1)"]
  proxy["xconnect-proxy (L2)"]
  gw["xconnect-gateway (L2)"]
  exp["xray-exporter (L3)"]
  agent["xconnect-edge-agent (L3)"]

  proxy -->|meta hard dep| core
  gw -->|meta hard dep| core
  proxy -.->|write snippet to conf.d| flux
  gw -.->|write snippet to conf.d| flux
  proxy -.-> caddy
  gw -.-> caddy
  proxy -.-> hap
  gw -.-> hap
  exp -.->|read Stats API / access log| proxy
  exp -.->|read Stats API / access log| gw
  agent -.->|read templates, render config, reload| proxy
  agent -.->|read telemetry files| gw
```

- Solid lines: hard `meta/main.yml` deps (L0 only).
- Dashed lines: runtime file/port contracts (skipped via `when:` if absent, never invoked via `include_role`).
- **Handlers**:
  - Ingress reload handlers declare `listen: reload ingress`; business roles notify `reload ingress` without knowing which engine is active.
  - `xray-core` declares `listen: xray-core binary changed`; runtime roles subscribe to restart only their own units.
  - Validate snippets (`fluxgate validate` / `caddy validate` / `haproxy -c`) before reloading.

---

## 9. Composition Scenarios (Playbook Layer Only)

### Scenario 1: Classic Agent Proxy Node

```yaml
- hosts: xconnect_proxy_nodes
  vars:
    xconnect_ingress_engine: fluxgate      # or caddy / haproxy
  roles:
    - roles/vhosts/fluxgate
    - roles/vhosts/xray-core
    - roles/vhosts/xconnect-proxy
    - roles/vhosts/xray-exporter
    - roles/vhosts/xconnect-edge-agent     # profiles: [agent-proxy]
```

### Scenario 2: Pure Zero Gateway Node

```yaml
- hosts: xconnect_gateway_nodes
  vars:
    xconnect_ingress_engine: fluxgate
  roles:
    - roles/vhosts/fluxgate
    - roles/vhosts/xray-core
    - roles/vhosts/xconnect-gateway
    - roles/vhosts/xconnect-edge-agent     # optional, profiles: [gateway], telemetry reporting
```

### Scenario 3: Hybrid Full-Feature Node (`ph-xconnect.svc.plus`)

```yaml
- hosts: ph-xconnect.svc.plus
  vars:
    xconnect_ingress_engine: fluxgate
    xconnect_proxy_domain: ph-xconnect.svc.plus
    xconnect_gateway_id: ph-xconnect-gateway-01
    xconnect_gateway_domain: ph-xconnect-gateway-01.svc.plus
    xconnect_gateway_network_id: net-ph-xconnect
  roles:
    - roles/vhosts/fluxgate
    - roles/vhosts/xray-core
    - roles/vhosts/xconnect-proxy
    - roles/vhosts/xconnect-gateway
    - roles/vhosts/xray-exporter
    - roles/vhosts/xconnect-edge-agent     # profiles: [agent-proxy, gateway]
```

Example `xconnect_edge_agent_profiles`:

```yaml
xconnect_edge_agent_profiles:
  - file: 01-agent-proxy.yaml
    role: agent-proxy
    agent_id: "{{ xconnect_proxy_domain }}"
  - file: 02-{{ xconnect_gateway_id }}.yaml
    role: gateway
    agent_id: "{{ xconnect_gateway_id }}"
    entry_point: "{{ xconnect_gateway_domain }}"
    network_id: "{{ xconnect_gateway_network_id }}"
```

### Composition Truth Table

| Role | Scenario 1 Proxy | Scenario 2 Gateway | Scenario 3 Hybrid |
|---|:-:|:-:|:-:|
| fluxgate / caddy / haproxy (pick one) | ✅ | ✅ | ✅ |
| xray-core | ✅ | ✅ | ✅ |
| xconnect-proxy | ✅ | — | ✅ |
| xconnect-gateway | — | ✅ | ✅ |
| xray-exporter | ✅ | — | ✅ |
| xconnect-edge-agent | ✅ | Optional | ✅ |

---

## 10. Implementation Status and Reconciliation (`ai-workspace-infra/playbooks`, `main` `fca7cc57`)

As of 2026-11-18, all 8 roles are split, merged to `ai-workspace-infra/playbooks` `main` (`5780de5e` and `fca7cc57`), and converged via `ansible-pull` on `root@ph-xconnect.svc.plus`:

| Target Role | Code Directory | Implementation Status | Live Reconciliation & Next Step |
|---|---|---|---|
| `xray-core` | `roles/vhosts/xray-core` | **Implemented.** Downloads Xray, verifies sha256, manages geo assets, emits `xray-core binary changed`. | Matches `/usr/local/bin/xray` and `/usr/local/share/xray/`. |
| `caddy` | `roles/vhosts/caddy` | **Implemented.** Pure engine container, `conf.d/` dynamic import, `listen: reload ingress`. | `fluxgate` is active live; `caddy` remains `disabled` ready. |
| `fluxgate` | `roles/vhosts/fluxgate` | **Implemented.** Decoupled snippets, `listen: reload ingress`, `validate` check. | `/etc/fluxgate/Fluxgatefile` imports `conf.d/*.conf`; `active (running)`. |
| `haproxy` | `roles/vhosts/haproxy` | **Implemented.** Multi-snippet assembly and separate cert layout. | Standby engine; contracts aligned. |
| `xconnect-proxy` | `roles/vhosts/xconnect_proxy` | **Implemented.** Dropped Xray download & Agent lifecycle; owns `xray.service`/`xray-tcp.service`, `/split` snippet, and fixed tags (`proxy-xhttp-in` / `proxy-tcp-in`). | Matches `/dev/shm/xray.sock`, `:1443`, and `0660` log perms. |
| `xconnect-gateway` | `roles/vhosts/xconnect_gateway` | **Implemented.** Owns CLI, enrollment, sync timer, `xconzero0`, Gateway Xray, `/xconnect` snippet, and loopback-only nftables rule. | `xconzero0` (`10.66.0.1/32`) and `/run/xconnect-gateway/xray.sock` healthy. |
| `xray-exporter` | `roles/vhosts/xray-exporter` | **Implemented.** Multi-instance deployment with label injection (`service`, `billing_scope`, etc.). | Runs `:8080` (XHTTP) & `:8081` (TCP); Gateway `:10088`/`:8082` queued next. |
| `xconnect-edge-agent` | `roles/vhosts/xconnect-edge-agent` | **Implemented.** Removed nested `include_role`; manages `agent-proxy` and `/etc/agent/conf.d/*.yaml` multi-profiles. | Runs `01-agent-proxy.yaml` + `02-ph-xconnect-gateway.yaml` concurrently. |

---

## 11. Completed Migration and Verification Steps

1. **L0 `xray-core` extraction**: eliminated duplicate downloads and version drift.
2. **L1 ingress contract standardization**: `fluxgate`, `caddy`, and `haproxy` export `xconnect_ingress_conf_d_dir` and listen on `reload ingress`.
3. **L2 snippet decoupling**: `/split` and `/xconnect` snippets emitted separately by `xconnect-proxy` and `xconnect-gateway`, triggering graceful reload.
4. **L3 control-plane decoupling**: `xconnect-edge-agent` handles both Proxy accounts and Gateway telemetry via Profiles.
5. **Hostname Guard for `ansible-pull`**: added `common_resolved_hostname` defense for `ansible-pull -i localhost,` inside `pull_observability_agent.yml`, preventing hostname overwrite to `localhost`.
6. **Live validation (`ph-xconnect.svc.plus`)**:
   - All 9 core units `active (running)`;
   - `pull_convergence.yml` succeeded keeping hostname `ph-xconnect.svc.plus`;
   - Vector `.tags.host` retains canonical hostname;
   - External scan sees only `80` and `443`; `1443/tcp` and `51820/udp` stay behind loopback and firewall.

---

## 12. Open Decisions

| # | Question | Options | Recommendation |
|---|---|---|---|
| 1 | Naming: target hyphen (`xconnect-proxy`) vs. existing underscore (`xconnect_proxy`, `xconnect_gateway`) | A. Unify to hyphens; B. Keep underscores | A, updating `tests/` paths in the same commit |
| 2 | Owner of public `/xray-exporter/*` paths | A. Standalone snippet owned by `xray-exporter`; B. Repeat in each business vhost | A, avoids duplication |
| 3 | `xray-tcp.service` running as `caddy` user | A. Dedicated `xray-tcp` user; B. Keep as-is | A, scheduled with cert perm adjustment |
| 4 | Enable Stats API on Gateway Xray? | — | **Decided YES**: `127.0.0.1:10088`, scraped by `xray-exporter` `gateway` (`127.0.0.1:8082`) for Proxy/Gateway billing split (Section 7) |
| 5 | Shared cert `agent-proxy.crt` across both vhosts | A. Per-domain cert; B. Shared SAN cert | Decided by cert pipeline, outside these 8 roles |

---

## 13. Related Documents

- [README.md](README.md): XConnect Zero control/data plane overall plan
- [01-architecture-and-hybrid-deployment.md](01-architecture-and-hybrid-deployment.md): Agent Proxy & Gateway hybrid deployment
- [02-wire-contracts-and-apis.md](02-wire-contracts-and-apis.md): Gateway local telemetry & Edge Agent reporting contracts
- [03-task-breakdown-and-roadmap.md](03-task-breakdown-and-roadmap.md): Cross-repo task breakdown
