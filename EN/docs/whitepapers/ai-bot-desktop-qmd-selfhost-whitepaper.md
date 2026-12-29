---
title: Open-Source Autonomous AI Bot, Cloud Desktop, and Three-Tier Memory Full-Stack Self-Hosting Technical Whitepaper
description: "Complete open-source self-hosted solution and production engineering specification integrating DeepSeek Harness AI Bot, DSH Session SuperAgent, AI Desktop (IceWM/DISPLAY=:1), QMD TaskBoard and three-tier memory, AI Aggregator gateway, and XConnect zero-trust overlay networking."
entity: open-platform
doc_type: whitepaper
lang: en
slug: ai-bot-desktop-qmd-selfhost-whitepaper
status: approved
date: 2026-11-14
category: reference
tags:
- ai-bot
- deepseek-harness
- ai-desktop
- qmd
- postgresql
- pgvector
- ai-aggregator
- xconnect
- xworkmate-app
- self-host
- zero-trust
version: 1.0-release
---

# Open-Source Autonomous AI Bot, Cloud Desktop, and Three-Tier Memory Full-Stack Self-Hosting Technical Whitepaper

**Version: 1.0-release · Status: Approved & Archived · Scope: AI Workspace / DeepSeek Harness / AI Desktop / Storage & Connectivity**

---

## Executive Summary

As large language models (LLMs) evolve from single-turn text Q&A into autonomous agents capable of tool calling, environmental perception, and self-directed loops, developers face unprecedented demands for **self-sovereign control**, **data sovereignty**, and **runtime execution capability**. Traditional commercial SaaS agents and closed cloud desktops suffer from three critical flaws:
1. **Black-box hosting and loss of data sovereignty**: Core source code, terminal execution logs, and long-/short-term memory reside on third-party platforms, introducing severe compliance and leakage risks.
2. **Disconnection between execution sandbox and graphical environment**: Most agents are confined to basic shell execution inside stateless containers, lacking a full graphical desktop (GUI), browser session, persistent local workspace, and real-time human-in-the-loop takeover channel.
3. **Lack of multi-tier memory and concurrency control**: Multi-agent collaboration easily triggers race conditions, memory overwrites, or context contamination without a multi-tier memory foundation combining "microsecond-level vector retrieval" and "ACID transaction guarantees."

To solve these industry pain points, **AI Workspace Lab** builds and publishes this **full-stack open-source, security-closed, privately self-hostable AI Bot and cloud desktop solution** with the open-source ecosystem. It deeply integrates six core subsystems:
- **AI Execution Host (AI Desktop)**: Built on a lightweight Linux IceWM session (`DISPLAY=:1`), Chrome browser, and persistent terminal sandbox for deterministic GUI and CLI execution.
- **Autonomous Agent Orchestrator (DeepSeek Harness & DSH Session SuperAgent)**: Integrates the Cordis extension architecture with a built-in QMD TaskBoard auto-claim engine (`qmd-watch`) for lock-free concurrent polling, task state machines, and automatic wakeup.
- **Remote Streaming & Zero-Trust Pairing (`ds-harness-remote` & `xworkmate-app`)**: Eliminates third-party platform dependencies using the standard `xworkmate-pairing-v1` protocol and HD WebRTC streaming for secure mobile/cross-platform QR pairing and remote takeover.
- **State Board & Three-Tier Memory (QMD + PostgreSQL/pgvector)**: Establishes an L1 hot retrieval layer (QMD `:8181`), L2 authoritative source of truth (PostgreSQL 17+ / `pgvector` / `pg_jieba` / `pgmq` `:5432`), and L3 cold archive layer (S3/object storage).
- **Unified Model Aggregator Gateway (AI Aggregator)**: Combines Caddy automatic TLS dual-layer auth + New API multi-tenant metering + CPA (CLIProxyAPI) credential proxying to serve standard `/v1/chat/completions` and stable model aliases.
- **Zero-Trust Overlay Network (XConnect-Gateway & XConnect-One)**: Uses a WireGuard overlay wrapped in Xray VLESS/XHTTP + TLS for "zero inbound exposure" cross-NAT cloud desktop connectivity.

This document details the system architecture, data/control-plane flows, protocol specifications, full self-hosting deployment scripts, and production troubleshooting runbooks as a ready-to-use, industrial-grade reference specification for enterprises and power developers.

---

## 1. System Topology and Six-Layer Decoupling Model

The architecture follows three design principles—**control/data-plane separation**, **hot/cold memory decoupling**, and **strong execution-environment isolation**—organized into a vertically integrated six-layer topology.

### 1.1 System Architecture Diagram

```mermaid
flowchart TD
    subgraph L0["Layer 0: Client & Control Terminals (Presentation Tier)"]
        App["xworkmate-app (Flutter cross-platform client)\n• TaskBoard aggregation [Bridge/QMD]\n• WebRTC live viewing & control\n• xworkmate-pairing-v1 secure QR pairing"]
    end

    subgraph L1["Layer 1: Zero-Trust Overlay Network"]
        XGW["XConnect-Gateway (public relay node)\n• Exposes TCP 443 only (VLESS/XHTTP + TLS)\n• WireGuard tunnel forwarding"]
        XOne["XConnect-One (host intranet client)\n• Outbound-only secure persistent connection\n• Zero open inbound ports on host (0 Inbound)"]
    end

    subgraph L2["Layer 2: AI Execution Host & Sandbox (AI Desktop Execution Domain)"]
        subgraph HostDesktop["Linux Host / Contabo VPS (5.189.172.69)"]
            IceWM["IceWM X11 Window Environment (DISPLAY=:1)\n• Resolution: 1920x1080\n• Automated wallpaper & status panel"]
            Browser["Chrome Automated Browser\n• DevTools Protocol support\n• Isolated Cookie/Session state"]
            Term["PTY Interactive Terminal / Shell\n• Workspace: /var/lib/xworkmate/workspaces\n• Build toolchain & Git credential sandbox"]
        end
    end

    subgraph L3["Layer 3: Autonomous Agent Engine"]
        DSHCore["DeepSeek Harness Bot Core\n• Cordis plugin system\n• Agent lifecycle & tool dispatch"]
        SuperAgent["dsh-session-superagent\n• QMD TaskBoard poller (qmd-watch)\n• task_claim primitive & advisory-lock claim\n• Auto-wakeup context builder"]
        RemoteServer["ds-harness-remote\n• WebRTC streaming service\n• xworkmate-pairing-v1 QR pairing service\n• Virtual keyboard/mouse event injection"]
    end

    subgraph L4["Layer 4: State Board & Three-Tier Memory"]
        subgraph MemoryL1["L1: Hot Retrieval & TaskBoard (QMD Server)"]
            QMD["QMD Engine (:8181)\n• TaskBoard HTTP & MCP interface\n• Task state machine: pending/claimed/done\n• Millisecond vector recall (rebuildable anytime)"]
        end
        subgraph MemoryL2["L2: Authoritative Source of Truth (SSOT Database)"]
            PG["PostgreSQL 17+ (:5432 / :15432)\n• pgvector dense vector index\n• pg_jieba / pg_trgm Chinese full-text search\n• pgmq reliable message queue\n• Authoritative durable persistence layer"]
        end
        subgraph MemoryL3["L3: Cold Archive Storage"]
            Drive["S3 / MinIO / WebDAV Cloud Drive\n• GGUF weight cache\n• >=30-day historical session snapshots\n• Attachments & immutable artifacts (sha256)"]
        end
    end

    subgraph L5["Layer 5: Unified Model Aggregator Gateway"]
        Caddy["Caddy Reverse Proxy\n• Automatic TLS cert renewal\n• Dual-layer token auth & anti-crawl protection"]
        NewAPI["New API Aggregator Hub (:3000)\n• Ledger, quota audit & multi-tenancy\n• Exposes unified /v1 endpoints"]
        CPA["CPA (CLIProxyAPI) / LiteLLM\n• Local OAuth credential persistence\n• Model alias mapping (deepseek-chat, etc.)"]
    end

    %% Connections
    App <==>|"WebRTC stream / pairing signaling"| RemoteServer
    App <==>|"HTTPS / REST API"| XGW
    XGW <==>|"VLESS/XHTTP 443 TLS tunnel"| XOne
    XOne -.->|"Internal tunnel access"| IceWM

    RemoteServer -->|"Capture X11 display"| IceWM
    RemoteServer -->|"Inject key & pointer events"| IceWM

    SuperAgent -->|"Long polling & status reports"| DSHCore
    SuperAgent -->|"Poll & claim tasks (task_claim)"| QMD
    DSHCore -->|"Tool calls & script execution"| Term
    DSHCore -->|"Page control & content fetching"| Browser
    DSHCore -->|"Inference /v1/chat/completions"| Caddy

    Caddy --> NewAPI --> CPA
    QMD <==>|"Read/write data & vector sync"| PG
    PG -.->|"Archive backup"| Drive
```

### 1.2 Six-Layer Responsibilities and Interaction Rules

| Layer | Core Components | Tech Stack | Core Responsibilities | Prohibited Actions |
| :--- | :--- | :--- | :--- | :--- |
| **L0 Presentation** | `xworkmate-app` | Flutter, WebRTC Native | Unified mobile/desktop interaction, task display, approvals, live viewing, and remote control | Must not write directly to L2 DB; must not bypass Bridge to call internal executor APIs |
| **L1 Connectivity** | `XConnect-Gateway`<br>`XConnect-One` | Go, Xray-Core, WireGuard | Zero-trust virtual private overlay traversing complex NATs and hiding cloud desktop real IP | Never expose raw WireGuard UDP ports or unauthenticated HTTP ports on the host firewall |
| **L2 Sandbox** | `AI Desktop` | Linux, IceWM, X11, Chrome | Isolated GUI rendering plane, browser environment, and standard workspace filesystem | Never mount sensitive host root paths (e.g., `/etc/shadow`, `~/.ssh`) inside the sandbox |
| **L3 Agents** | `DeepSeek Harness`<br>`dsh-session-superagent`<br>`ds-harness-remote` | Node.js, TypeScript, Cordis, WebRTC | Task orchestration, QMD TaskBoard autonomous claiming (`task_claim`), remote video streaming | Do not hardcode external platform OAuth flows; never log model API keys to remote logs |
| **L4 Memory** | `QMD Server`<br>`PostgreSQL (pgvector)`<br>`Cloud Drive/S3` | Rust/Go, Node, PostgreSQL 17+, MinIO | L1 millisecond task locks & search, L2 transactional persistence & vector SSOT, L3 immutable large-file archive | L1 must never hold exclusive data; writes must persist to L2 or be reconstructible from L2 |
| **L5 Gateway** | `Caddy` + `New API` + `CPA` | Go, Vue, Python | Unified LLM API abstraction, stable aliases (`deepseek-chat`), quota deduction, multi-upstream load balancing | Never expose `/v1` over plaintext HTTP; never persist raw upstream keys to disk |

---

## 2. Core Subsystem Specifications and Protocols

### 2.1 Autonomous Agent Task Scheduler (`dsh-session-superagent` + QMD)

Traditional multi-agent systems rely on centralized master-worker dispatch; if the master fails or partitions, collaboration stalls immediately. This solution adopts a **decentralized competitive claiming mechanism based on the QMD TaskBoard**.

#### 2.1.1 Task Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> pending: Task submitted (App / Bridge / CLI)
    pending --> claimed: SuperAgent polls & claims (task_claim)
    claimed --> in_progress: DSH initializes runtime & wakes Bot
    in_progress --> in_progress: Heartbeat renew (task_heartbeat) / note (task_note)
    in_progress --> completed: Goal reached; artifacts & audit log saved
    in_progress --> failed: Unrecoverable error; root cause recorded
    in_progress --> handed_off: Beyond scope; handed to specialist Agent (task_handoff)
    claimed --> pending: Claim lease expired (Heartbeat Timeout); auto-released
    completed --> [*]
    failed --> [*]
    handed_off --> pending: Re-enters TaskBoard awaiting takeover
```

#### 2.1.2 Advisory Locking and Lock-Free Contention Primitives (`lib/qmd-watch.js`)

`dsh-session-superagent` uses the built-in `qmd-watch` module for efficient long-polling and safe claiming against the QMD TaskBoard:
1. **Task filtering & partitioning (`partitionQmdTasks`)**: Filters `[Bridge/QMD]`-tagged tasks and selects candidates where `status === 'pending'`.
2. **Atomic claim primitive (`task_claim`)**: Sends a `task_claim` request to the QMD MCP interface:
   ```json
   {
     "taskId": "task-uuid-v4",
     "assignee": "dsh-desktop-superagent-01",
     "leaseTimeoutMs": 300000
   }
   ```
   Internally, QMD uses PostgreSQL row-level exclusive locking (`SELECT ... FOR UPDATE SKIP LOCKED`) so only one agent can win the claim at a time, eliminating split-brain and duplicate execution.
3. **Wakeup prompt generation (`buildQmdWakeText`)**: On successful claim, constructs structured injected context:
   ```markdown
   [QMD Task Trigger Wakeup]
   - Task ID: task-5739-prod-delivery
   - Title: Automate build and deploy verification service on cloud desktop
   - Priority: HIGH
   - Constraints: Follow three-tier memory zero-disk-leak rule; store artifacts in workspace/artifacts
   Inspect the relevant code and workspace immediately, execute the instructions, and update task_note.
   ```

---

### 2.2 Remote Control and Decentralized Secure Pairing (`ds-harness-remote` & `xworkmate-app`)

To fix security flaws and fragile dependencies caused by legacy hardcoded third-party platforms (e.g., Zhihu QR codes, DSH Go), this whitepaper specifies the new **`xworkmate-pairing-v1` native pairing and control protocol**.

#### 2.2.1 Pairing Handshake and Signaling Flow

```mermaid
sequenceDiagram
    autonumber
    participant DSH as ds-harness-remote (AI Desktop)
    participant Relay as XConnect-Gateway / Signaling Relay
    participant App as xworkmate-app (Mobile/Desktop)

    Note over DSH: Host generates ephemeral pairing token (TTL: 180s)
    DSH->>DSH: Generate xworkmate-pairing-v1 payload in memory
    DSH-->>App: Display pairing QR code (Base64) or terminal ASCII QR
    Note over App: Mobile camera scans / pastes key
    App->>Relay: Establish TLS signaling connection, submit pairing request
    Relay->>DSH: Verify Pairing Token signature
    DSH-->>Relay: Confirm pairing, generate short-lived WebRTC creds
    DSH->>App: Exchange SDP Offer / Answer & ICE Candidates
    Note over DSH,App: End-to-end encrypted WebRTC tunnel via DTLS-SRTP
    DSH-->>App: Stream HD video (H.264/VP8, 1080P @ 30FPS)
    App-->>DSH: Send mouse move, click & keyboard DataChannel events
```

#### 2.2.2 Protocol Payload Specification (`xworkmate-pairing-v1`)

Scanning the pairing QR code must yield structured JSON conforming to:

```json
{
  "version": "xworkmate-pairing-v1",
  "sessionId": "sess_89f02c7a102b4d8e",
  "name": "Contabo-Tokyo-AI-Desktop",
  "relayUrl": "wss://gateway.svc.plus/webrtc/signaling",
  "publicKey": "ed25519_pk_7b9a12c8e3f...",
  "authChallenge": "chal_6d9e01fbc34a",
  "expiresAt": 1794648000
}
```

**Security constraints**:
- Strictly prohibit any hardcoded third-party OAuth redirects;
- Generate tokens purely in memory without writing to disk, with default TTL ≤ 300 seconds;
- Invalidate one-time challenges immediately upon pairing completion to prevent replay attacks.

#### 2.2.3 Direct WebRTC Remote Graphical Desktop and Unified Auth Reuse (`xworkmate-remote-desktop`)

To deliver millisecond-level seamless visual connectivity between DSH clients and cloud Linux graphical desktops (X11) without hardcoding third-party platforms (such as Zhihu QR login or commercial DSH Go hosting), remote desktop and agent channels are decoupled into two generic layers:

1. **Two-layer capability decoupling**:
   - **L1 remote graphical desktop layer (`xworkmate-remote-desktop`)**: Uses Go + Pion WebRTC + GStreamer (`ximagesrc ! videoconvert ! x264enc`) to capture X11 display `:1`, encode H.264 RTP video (1080P @ 60FPS), and push it over a WebRTC Video Track; bidirectional control rides DataChannel `input` (ordered reliable, keys and clicks) and `input-move` (unordered low-latency, pointer motion) straight into host `xdotool`.
   - **L2 agent RPC & tool channel layer (`ds-harness-remote`)**: Handles RPC tool calls for the DSH agent runtime (ACP protocol, Codex Streams, bidirectional filesystem read/write, and PTY pseudo-terminal sessions).

2. **Generic server endpoint discovery and sanitization**:
   - Purge the hardcoded third-party public URL `dsh.r2049.cn` from source and drive endpoints via config and env vars: `serverUrl: https://desktop.svc.plus` (overridable via `DSH_REMOTE_SERVER` or `XWORKMATE_REMOTE_SERVER`).
   - Pin a **"WebRTC Direct Graphical Remote Desktop Card"** at the top of the DSH Desktop remote workbench dialog that dynamically reads the configured endpoint and offers one-click passwordless launch of the 60fps desktop stream.
   - Sanitize the login-provider list by removing irrelevant third-party QR plugins, retaining only standard workspace Bearer tokens, unified-account SSO, and `xworkmate-pairing-v1` device pairing.

3. **Dual-mode unified authentication convergence (SSO & Token)**:
   - **Production unified SSO (`accounts_session`)**: `desktop.svc.plus` integrates natively with `https://accounts.svc.plus`. Clients automatically pass the `xc_session` cookie across the shared `.svc.plus` parent domain for session introspection—achieving single sign-on across desktop and gateway.
   - **Workspace static token (`static_token`)**: Supports `Authorization: Bearer <token>` and SDP body `token` validation aligned with `AI_WORKSPACE_AUTH_TOKEN` for LAN and private break-glass operations.
   - **Standard error envelope & DSH contract alignment**: All API routes accept both `/api/...` and `/api/v1/...` prefixes. Unmatched API routes strictly return HTTP `404` JSON errors, preventing fallback to `index.html` from breaking client JSON parsing (eliminating the "Server returned an invalid control message" error); the login endpoint returns `token`, `expiresAt`, `account`, and `isAdmin` as required by DSH Remote `validateWebLogin`.

#### 2.2.4 Native AI Agent Operation and Visual Perception Interface (`xworkmate-remote-desktop` Computer-Use & MCP)

To give autonomous agents (DeepSeek Harness, Google Antigravity, Claude Computer-Use, OSWorld, OpenClaw) full perception and control over cloud Linux desktops, `xworkmate-remote-desktop` exposes a native suite of atomic control and perception endpoints alongside the human WebRTC stream:

```mermaid
flowchart TD
    subgraph HumanClient["Human Interaction Plane (Human-in-the-Loop)"]
        Browser["Web Browser / DSH Viewport"]
        WebRTCStream["WebRTC Live Video Stream (H.264 @ 60FPS)"]
        DataChannelInput["DataChannel (pointer / key input)"]
    end

    subgraph AgentClient["AI Agent Control Plane (Autonomous Agent)"]
        AIAgent["AI Agent (DSH / Antigravity / Claude)"]
        MCP["MCP Server / REST Client"]
    end

    subgraph ServerPlane["XWorkmate Remote Desktop (:8090)"]
        Router["Unified API Router (/api/v1 & /api)"]
        AuthLayer["Unified Auth Layer (SSO Cookie / Bearer Token)"]
        AgentCtrl["AgentController (Perception & Control Hub)"]
        WebRTCSrv["WebRTC Service (Pion + GStreamer)"]
        Xdotool["Xdotool & X11 Driver"]
    end

    subgraph LinuxDesktop["Linux X11 Display Environment (:1)"]
        X11["X11 Root Window / Xvfb"]
        WindowManager["Window Manager (IceWM)"]
        Apps["App Containers (Chrome, Terminal, VSCode)"]
    end

    Browser -->|Watch live session| WebRTCStream
    WebRTCSrv -->|Push stream| WebRTCStream
    Browser -->|Manual takeover| DataChannelInput
    DataChannelInput -->|Inject| Xdotool

    AIAgent -->|"MCP tool call / REST"| MCP
    MCP -->|"Bearer Token / API"| Router
    Router --> AuthLayer
    AuthLayer --> AgentCtrl

    AgentCtrl -->|"Capture screenshot (image/png / base64)"| X11
    AgentCtrl -->|Atomic / batch actions| Xdotool
    AgentCtrl -->|Clipboard sync| X11
    AgentCtrl -->|Window query & focus| WindowManager
    Xdotool -->|Key & mouse events| Apps
```

##### 1. AI Visual Perception Plane
- **Viewport metadata & capabilities (`GET /api/v1/desktop/info`)**:
  Returns current screen geometry (e.g., `1280x720`), real-time absolute pointer position, active focused window (ID, Title, PID, Geometry), and supported agent actions.
- **High-fidelity screenshots (`GET /api/v1/desktop/screenshot`)**:
  - Binary stream mode (`?raw=true`): returns `Content-Type: image/png` or `image/jpeg`, ideal for piping straight into vision models;
  - Structured JSON mode: returns `{ "format": "png", "width": 1280, "height": 720, "base64": "...", "timestamp": ... }` for convenient LLM agent parsing.

##### 2. AI Actuation Plane
- **Unified action endpoint (`POST /api/v1/desktop/action`)**:
  - **Adaptive coordinate normalization**: Accepts both `[0.0 .. 1.0]` normalized floats (relative coordinates from vision models) and `[0 .. W, 0 .. H]` absolute pixel integers, converting to physical pixels server-side.
  - **Full action set**:
    - Mouse: `click`, `double_click`, `triple_click`, `right_click`, `middle_click`, `move`, `mouse_down`, `mouse_up`, `drag` (start/end coordinates), `scroll` (wheel up/down);
    - Keyboard: `key` (combos such as `ctrl+c`, `alt+Tab`, `Return`), `key_down`, `key_up`, `type` (text injection);
    - Timing: `sleep` (pause for specified milliseconds);
  - **Action pipelines with immediate viewport return (`Batch Actions with return_screenshot`)**:
    Accepts an `actions: [...]` macro array with optional `return_screenshot: true`, appending the latest viewport screenshot in the same network round trip to reduce perceive-act latency over cross-border links.

##### 3. Clipboard and Window Management Coordination
- **Direct clipboard read/write (`GET/POST /api/v1/desktop/clipboard`)**: Interfaces directly with the X11 Clipboard selection, avoiding slow character-by-character typing and escaping errors for large code blocks and Markdown.
- **Window management & app launch (`GET /api/v1/desktop/windows`, `POST /api/v1/desktop/windows/focus`, `POST /api/v1/desktop/launch`)**: Enumerates desktop windows, raises focus, and launches applications.

##### 4. Native Model Context Protocol (MCP) Integration
- Directly exposes `/api/v1/desktop/mcp/manifest` and `/api/v1/openapi.json` so any MCP-compatible agent (Antigravity, Cursor, Claude, OpenClaw) registers native desktop tools in one step without custom glue drivers.

---

### 2.3 Zero-Trust Overlay Network (`XConnect-Gateway` & `XConnect-One`)

AI Desktop hosts typically sit behind public-cloud NATs or Home-Lab routers; opening inbound ports `22/80/443` invites constant internet scanning and zero-day attacks. This architecture adopts **XConnect dual-end traversal**:

```text
+-----------------------+                    +--------------------------+
|  xworkmate-app (User) |                    | XConnect-Gateway (Relay) |
|  - Holds net creds    |                    | - tw-xconnect.svc.plus   |
+-----------+-----------+                    | - Exposes TCP 443 only   |
            |                                +------------+-------------+
            | Secure access                               ^
            v                                             | Outbound VLESS/XHTTP
+-----------+-----------+                                 | 443 TLS persistent link
| XConnect Client (TUN) | <===============================+
+-----------------------+           (Zero Inbound Ports)
                                                          |
                                             +------------+-------------+
                                             | XConnect-One (Host dmn)  |
                                             | - Virtual WireGuard NIC  |
                                             | - Internal IP: 10.99.0.2 |
                                             +------------+-------------+
                                                          |
                                             +------------v-------------+
                                             |   AI Desktop / QMD / DSH |
                                             |   (127.0.0.1 loopback)   |
                                             +--------------------------+
```

1. **Outbound-first principle**: `XConnect-One` initiates an encrypted persistent connection (VLESS + XHTTP transport) over standard HTTPS/443 to the public `XConnect-Gateway`, matching normal HTTPS traffic patterns.
2. **Zero inbound exposure**: The AI Desktop host firewall can enforce **`INPUT DROP`** with zero public inbound rules.
3. **Inner WireGuard protection**: Wraps a standard WireGuard tunnel inside for end-to-end Curve25519 encryption and efficient peer-to-peer routing.

---

### 2.4 Three-Tier Memory Architecture Details

```mermaid
erDiagram
    QMD_L1 ||--o{ PG_L2 : "Periodic write-back & failure recovery (Sync/Restore)"
    PG_L2 ||--o{ DRIVE_L3 : "Periodic cold archive & large-file offload (Archive)"

    QMD_L1 {
        string task_id PK "Unique task identifier"
        string status "pending / claimed / done"
        string assignee "Claiming Agent identifier"
        vector embedding "Local fast semantic search (768/1536 dim)"
    }

    PG_L2 {
        uuid id PK "Global unique event UUID"
        text content "Session context & execution details"
        jsonb metadata "Agent evidence & token usage"
        vector embedding "HNSW/IVFFlat dense vector index"
        tsvector tsv_body "pg_jieba Chinese full-text inverted index"
        timestamp created_at "Authoritative ingestion timestamp"
    }

    DRIVE_L3 {
        string file_key PK "S3/WebDAV object path"
        string sha256 "Immutable content hash check"
        bigint size_bytes "File size"
        jsonb provenance "Agent session lineage producing artifact"
    }
```

- **L1 hot retrieval layer (QMD Server)**: Optimized for lightweight speed, maintaining hot context and the active TaskBoard. On node failure or restart, **L1 data may be wiped completely** and rebuilt from L2 via replay scripts.
- **L2 authoritative source of truth (PostgreSQL + pgvector)**: Acts as the sole SSOT; all task-claim logs, session events, and code diffs commit transactionally with `pg_jieba` Chinese tokenization and `pg_trgm` fuzzy search.
- **L3 cold archive layer (Object Storage / Cloud Drive)**: Stores historical session backups, multimodal screen recordings, fine-tuned weights, and large outputs protected by SHA-256 tamper verification.

---

### 2.5 Unified Model Aggregator Gateway and DSH Long-Horizon WORK Model Routing

In complex engineering delivery, cross-session development, and large refactorings (Long-Horizon Tasks), small single-turn models suffer context truncation, instruction drift, and hallucinations. This architecture consolidates model endpoints behind the **AI Aggregator gateway (Caddy + New API + CPA)**, redirecting DSH's model resolution to the gateway's standard `/v1` API and standardizing on **WORK-grade long-horizon models**.

#### 2.5.1 DSH Aggregator Gateway Routing Topology

```mermaid
flowchart LR
    DSH["DeepSeek Harness Bot / SuperAgent\n(@deepseek-ai/dsh-llm-pi-ai)"] -->|"Standard /v1 API (OpenAI protocol)"| GW["AI Aggregator Gateway (http://127.0.0.1:3000/v1)"]
    GW --> CPA1["CPA Claude (200K context / 8K output)\nclaude-3-5-sonnet / claude-3-7-sonnet"]
    GW --> CPA2["CPA DeepSeek (64K-128K context / 8K output)\ndeepseek-chat (V3) / deepseek-reasoner (R1)"]
    GW --> CPA3["CPA OpenAI (128K context)\ngpt-4o / codex-main"]
```

#### 2.5.2 Primary Long-Horizon WORK Model Matrix

| Stable Model Alias | Upstream Model | Context Window | Max Tokens | Primary Use Cases & WORK Role |
| :--- | :--- | :--- | :--- | :--- |
| **`claude-3-5-sonnet`** | Claude 3.5 Sonnet (20241022) | 200,000 | 8,192 | **Primary WORK model**: deep code review, multi-file refactoring, complex chained tool calls |
| **`claude-3-7-sonnet`** | Claude 3.7 Sonnet | 200,000 | 8,192 | **Advanced reasoning model**: complex architecture evolution, modeling, end-to-end debugging |
| **`deepseek-chat`** | DeepSeek V3 | 65,536 | 8,192 | **Cost-efficient daily WORK model**: routine coding, ops automation scripts, QMD task triage |
| **`deepseek-reasoner`** | DeepSeek R1 | 65,536 | 8,192 | **Long-chain reasoning model**: algorithm design, tough deadlocks, concurrency edge cases |
| **`gpt-4o`** | OpenAI GPT-4o / Codex | 128,000 | 4,096 | **All-around WORK model**: multimodal screenshot diagnostics, cross-language codegen & porting |

#### 2.5.3 DSH Profile Configuration Specification (`cordis.patch.yml`)

The DSH client redirects models and binds the default WORK model via the following patch declaration:

```yaml
- id: agent-default-model
  name: "@deepseek-ai/dsh-agent-default-model"
  config:
    provider: ai-aggregator
    model: claude-3-5-sonnet

- id: llm-pi-ai
  name: "@deepseek-ai/dsh-llm-pi-ai"
  config:
    providers:
      ai-aggregator:
        displayName: "AI Aggregator (Work Gateway)"
        api: openai-completions
        baseURL: "http://127.0.0.1:3000/v1"
        apiKeyEnv: AI_WORKSPACE_AUTH_TOKEN
        models:
          - id: claude-3-5-sonnet
            name: "Claude 3.5 Sonnet (WORK - Long Task)"
            contextWindow: 200000
            maxTokens: 8192
          - id: claude-3-7-sonnet
            name: "Claude 3.7 Sonnet (WORK - Advanced)"
            contextWindow: 200000
            maxTokens: 8192
          - id: deepseek-chat
            name: "DeepSeek V3 (Chat/Work)"
            contextWindow: 65536
            maxTokens: 8192
          - id: deepseek-reasoner
            name: "DeepSeek R1 (Reasoner/Work)"
            contextWindow: 65536
            maxTokens: 8192
          - id: gpt-4o
            name: "GPT-4o (Work)"
            contextWindow: 128000
            maxTokens: 4096
```

---

## 3. Full-Stack Open-Source Self-Hosting Implementation Guide

This section provides step-by-step instructions to deploy the self-hosted stack on a fresh Linux server (Ubuntu 22.04 / 24.04 LTS or Debian 12; recommended: 4 vCPU / 8GB RAM / 50GB SSD).

### 3.1 Infrastructure and Runtime Preparation

Install Docker Engine, Docker Compose v2, and required system toolchains on the host:

```bash
# 1. Update system and install prerequisites
sudo apt-get update && sudo apt-get install -y \
    ca-certificates curl gnupg lsb-release jq git xvfb x11vnc icewm dbus-x11

# 2. Install Docker and the Compose plugin
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt-get update && sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# 3. Create isolated workspace directories
sudo mkdir -p /var/lib/xworkmate/{workspaces,storage,certs}
sudo chmod 700 /var/lib/xworkmate
```

---

### 3.2 Declarative Service Orchestration (`docker-compose.yml`)

Create the unified orchestration file `/var/lib/xworkmate/docker-compose.yml`. Following the **"no disk persistence, no plaintext config"** security red line, all sensitive variables use `${VAR:?VAR is required}`:

```yaml
version: "3.8"

networks:
  xworkmate-net:
    driver: bridge
    ipam:
      config:
        - subnet: 172.28.0.0/16

services:
  # =========================================================================
  # 1. L2 Authoritative Source of Truth: PostgreSQL 17 + pgvector
  # =========================================================================
  workspace-postgres:
    image: pgvector/pgvector:pg17
    container_name: workspace-postgres
    restart: always
    environment:
      POSTGRES_DB: xworkmate
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?Required}
    volumes:
      - /var/lib/xworkmate/storage/postgres-data:/var/lib/postgresql/data
    networks:
      - xworkmate-net
    # Bind to loopback or internal network only; never expose port 5432 publicly in production
    ports:
      - "127.0.0.1:15432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d xworkmate"]
      interval: 5s
      timeout: 5s
      retries: 5

  # =========================================================================
  # 2. L1 Hot Memory & TaskBoard: QMD Server
  # =========================================================================
  workspace-qmd:
    image: ghcr.io/ai-workspace-lab/qmd:latest
    container_name: workspace-qmd
    restart: always
    environment:
      QMD_BACKEND: postgres
      QMD_PG_DSN: postgres://postgres:${POSTGRES_PASSWORD}@workspace-postgres:5432/xworkmate?sslmode=disable
      QMD_MCP_TOKEN: ${QMD_MCP_TOKEN:?Required}
      QMD_INGEST_TOKEN: ${QMD_INGEST_TOKEN:?Required}
    depends_on:
      workspace-postgres:
        condition: service_healthy
    networks:
      - xworkmate-net
    ports:
      - "127.0.0.1:8181:8181"
    healthcheck:
      test: ["CMD", "node", "-e", "require('http').get('http://127.0.0.1:8181/mcp', r => process.exit(r.statusCode < 500 ? 0 : 1))"]
      interval: 10s
      timeout: 5s
      retries: 3

  # =========================================================================
  # 3. AI Aggregator Gateway & Model Proxy: New API + CPA
  # =========================================================================
  workspace-ai-aggregator:
    image: calciumion/new-api:latest
    container_name: workspace-ai-aggregator
    restart: always
    environment:
      SQL_DSN: "postgres://postgres:${POSTGRES_PASSWORD}@workspace-postgres:5432/xworkmate?sslmode=disable"
      GLOBAL_WEB_TOKEN: ${GLOBAL_WEB_TOKEN:?Required}
    depends_on:
      workspace-postgres:
        condition: service_healthy
    networks:
      - xworkmate-net
    ports:
      - "127.0.0.1:3000:3000"

  # =========================================================================
  # 4. Edge Security Ingress Reverse Proxy: Caddy
  # =========================================================================
  workspace-caddy:
    image: caddy:2-alpine
    container_name: workspace-caddy
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - /var/lib/xworkmate/Caddyfile:/etc/caddy/Caddyfile:ro
      - /var/lib/xworkmate/certs:/data
    networks:
      - xworkmate-net
    depends_on:
      - workspace-qmd
      - workspace-ai-aggregator
```

---

### 3.3 Edge Reverse Proxy Configuration (`/var/lib/xworkmate/Caddyfile`)

```caddyfile
# Production self-hosted domain (replace with your own registered domain or dynamic DNS)
desktop.yourdomain.com {
    # Enforce TLS and HSTS
    tls internal # Replace with admin email on public domains for automatic Let's Encrypt certs
    
    # 1. Unified LLM API gateway
    handle_path /v1/* {
        reverse_proxy workspace-ai-aggregator:3000 {
            header_up Host {upstream_hostport}
            header_up X-Real-IP {remote_host}
        }
    }

    # 2. QMD memory and TaskBoard API
    handle_path /qmd/* {
        @token_check {
            header Authorization "Bearer {$QMD_INGEST_TOKEN}"
        }
        handle @token_check {
            reverse_proxy workspace-qmd:8181
        }
        handle {
            respond "Unauthorized Access to Memory Hub" 401
        }
    }

    # 3. Default desktop bootstrap and status page
    handle {
        respond "AI Workspace Sovereign Host Online" 200
    }
}
```

---

### 3.4 AI Desktop Host Graphics and Remote Daemons

#### 3.4.1 X11 and IceWM Systemd Unit (`/etc/systemd/system/xworkmate-desktop.service`)

```ini
[Unit]
Description=AI Desktop Virtual X11 & IceWM Session (:1)
After=network.target

[Service]
Type=simple
User=root
Environment=DISPLAY=:1
Environment=HOME=/root
ExecStartPre=/bin/sh -c 'rm -f /tmp/.X1-lock /tmp/.X11-unix/X1'
ExecStart=/usr/bin/xinit /usr/bin/icewm-session -- /usr/bin/Xvfb :1 -screen 0 1920x1080x24 -ac +extension GLX +render -noreset
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

#### 3.4.2 Agent Remote Viewing and Pairing Daemon (`/etc/systemd/system/dsh-remote.service`)

```ini
[Unit]
Description=DeepSeek Harness Remote Control & WebRTC Server
After=xworkmate-desktop.service
Requires=xworkmate-desktop.service

[Service]
Type=simple
User=root
WorkingDirectory=/var/lib/xworkmate/workspaces/ds-harness-remote
Environment=DISPLAY=:1
Environment=NODE_ENV=production
Environment=PORT=8090
ExecStart=/usr/local/bin/node apps/server/dist/index.js --port 8090 --pairing-protocol xworkmate-pairing-v1
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

#### 3.4.3 Autonomous Agent Polling Daemon (`/etc/systemd/system/dsh-superagent.service`)

```ini
[Unit]
Description=DSH Session SuperAgent Autonomous QMD Watcher
After=dsh-remote.service
Requires=dsh-remote.service

[Service]
Type=simple
User=root
WorkingDirectory=/var/lib/xworkmate/workspaces/dsh-session-superagent
Environment=NODE_ENV=production
Environment=QMD_URL=http://127.0.0.1:8181
Environment=POLL_INTERVAL_MS=3000
ExecStart=/usr/local/bin/node bin/dsh-session-superagent.js --watch qmd://default --auto-claim
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

---

### 3.5 Minimal One-Click Safe Launch Script (`launch-all.sh`)

Create the startup script enforcing **"in-memory secret injection only, wipe env vars immediately on exit"**:

```bash
#!/usr/bin/env bash
set -euo pipefail

# Suppress debug tracing to prevent secret leakage
set +x

echo "=========================================================="
echo "    Starting AI Workspace / AI Bot Self-Hosted Stack"
echo "=========================================================="

# 1. Generate high-entropy random credentials purely in memory
export POSTGRES_PASSWORD=$(openssl rand -hex 24)
export QMD_MCP_TOKEN="qmd_mcp_$(openssl rand -hex 16)"
export QMD_INGEST_TOKEN="qmd_ing_$(openssl rand -hex 16)"
export GLOBAL_WEB_TOKEN="ai_gw_$(openssl rand -hex 20)"

# 2. Cleanup trap to wipe secret environment variables when script exits
trap 'unset POSTGRES_PASSWORD QMD_MCP_TOKEN QMD_INGEST_TOKEN GLOBAL_WEB_TOKEN; echo "[Security] Secret variables wiped from memory."' EXIT

# 3. Start infrastructure and memory substrate
cd /var/lib/xworkmate
docker compose up -d

# 4. Activate and start desktop and Agent services
systemctl daemon-reload
systemctl restart xworkmate-desktop.service
systemctl restart dsh-remote.service
systemctl restart dsh-superagent.service

# 5. Wait for readiness probe
echo "[Health] Running service readiness probes..."
for i in {1..30}; do
    if curl -s -f http://127.0.0.1:8181/mcp >/dev/null 2>&1; then
        echo "[Health] QMD memory and TaskBoard service is ready!"
        break
    fi
    sleep 1
done

# 6. Print one-time standard delivery card
echo "=========================================================================="
echo "         AI Workspace / AI Bot Self-Hosted Stack Ready!"
echo "=========================================================================="
echo " Runtime Mode    : Sovereign Self-Hosted (All-in-One Hardened)"
echo " AI Desktop      : DISPLAY=:1 (Resolution: 1920x1080)"
echo " Model Gateway   : http://127.0.0.1:3000/v1 (Proxy: https://desktop.yourdomain.com/v1)"
echo " QMD TaskBoard   : http://127.0.0.1:8181"
echo " QMD Ingest Token: ${QMD_INGEST_TOKEN}"
echo " QMD MCP Token   : ${QMD_MCP_TOKEN}"
echo ""
echo "📱 [XWorkmate App Connection Guide]"
echo "   1. Open XWorkmate App -> Settings -> Account & Sync"
echo "   2. Scan the xworkmate-pairing-v1 QR code generated on AI Desktop"
echo "   3. The sidebar TaskBoard will auto-mount [Bridge/QMD] and enable live WebRTC control"
echo "=========================================================================="
```

---

## 4. Operations Acceptance, Monitoring, and Troubleshooting Runbook

### 4.1 Production Readiness Golden Acceptance Checklist

Before declaring the system live, run all 10 mandatory gate checks below:

| Check ID | Item | Verification Command / Method | Expected Output | Severity |
| :---: | :--- | :--- | :--- | :---: |
| **AC-01** | PostgreSQL vector extensions | `docker exec workspace-postgres psql -U postgres -d xworkmate -c "SELECT extname FROM pg_extension WHERE extname IN ('vector', 'pg_trgm');"` | Returns at least 2 rows (`vector`, `pg_trgm`) | Blocker |
| **AC-02** | QMD MCP endpoint reachability | `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8181/mcp` | HTTP status `< 500` (typically `200` or `400` missing params) | Blocker |
| **AC-03** | TaskBoard auto-claim | Inject a `status: pending` test task and check Agent logs | Log prints `[qmd-watch] claimed task: <id>` and status moves to `claimed` | Blocker |
| **AC-04** | AI Desktop render pipeline | `DISPLAY=:1 xwininfo -root` | Prints root window geometry (e.g., `1920x1080`) | Blocker |
| **AC-05** | WebRTC remote stream | Connect via XWorkmate App and view live desktop stream | Latency `< 150ms`, crisp image, responsive keyboard/mouse | Critical |
| **AC-06** | Zero inbound port compliance | `sudo ss -tuln \| grep -E ':(5432\|8181\|3000)'` | Listen addresses are all `127.0.0.1`; zero `0.0.0.0` exposure | Blocker |
| **AC-07** | Secret zero-leak audit | `grep -rn "${POSTGRES_PASSWORD}" /var/lib/xworkmate/ /var/log/` | Zero matches (nothing persisted in plaintext) | Blocker |
| **AC-08** | Model gateway compatibility | `curl -s http://127.0.0.1:3000/v1/models` | Returns standard OpenAI-format JSON model list | Critical |
| **AC-09** | XConnect tunnel keepalive | `xconnect status` | Returns `Connected` with stable latency | Critical |
| **AC-10** | Memory & daemon health | `systemctl is-active dsh-superagent dsh-remote xworkmate-desktop` | All return `active` | Critical |

---

### 4.2 Common Pitfalls and Troubleshooting Runbook

#### Pitfall 1: Port `15432` Conflict (`port is already allocated`)
- **Root cause**: An existing PostgreSQL container or DB instance on the host already occupies `15432`, causing container creation to fail.
- **Diagnosis & fix**:
  ```bash
  # Find the current owner
  sudo lsof -i :15432 || sudo ss -tulpn | grep 15432
  # Recommended fix: shift the host port in docker-compose.yml to 15433 or communicate via Unix Domain Socket
  ```

#### Pitfall 2: QMD Container Permanently Reports `Unhealthy`
- **Root cause**: Slim Node.js images do not ship `curl`, so a `curl`-based healthcheck always exits with code `127`.
- **Recommended fix**: Use a lightweight native Node.js HTTP probe with no external binary dependency:
  ```json
  ["CMD", "node", "-e", "require('http').get('http://127.0.0.1:8181/mcp', r => process.exit(r.statusCode < 500 ? 0 : 1))"]
  ```

#### Pitfall 3: Black Screen on WebRTC Stream or ICE Traversal Failure
- **Root cause**: Cloud host sits behind strict NAT without a properly configured STUN/TURN server, or UDP traversal packets are dropped.
- **Diagnosis & fix**:
  1. Confirm `ds-harness-remote` includes a highly available public STUN server (e.g., `stun:stun.l.google.com:19302`).
  2. If both peers sit behind symmetric NAT, route WebRTC media packets through the `XConnect-Gateway` relay path.

#### Pitfall 4: QMD Task Backlog; Agent Fails to Auto-Wake
- **Root cause**: Tasks lack the `[Bridge/QMD]` tag, or a previously crashed Agent failed to release its lock so tasks remain stuck in `claimed`.
- **Diagnosis & fix**:
  ```bash
  # Inspect expired tasks and reset status to pending
  docker exec workspace-postgres psql -U postgres -d xworkmate -c "
    UPDATE qmd_tasks 
    SET status = 'pending', assignee = NULL 
    WHERE status = 'claimed' AND updated_at < NOW() - INTERVAL '10 minutes';
  "
  ```

---

## 5. Open-Source Ecosystem Collaboration and Future Roadmap

### 5.1 Repository Collaboration Matrix and Upstream Fork Provenance

This solution builds on strong open-source projects and community contributions. To honor open-source licenses and preserve clear engineering lineage, each core component documents its upstream provenance:

#### 5.1.1 Repository Collaboration and Upstream Provenance Matrix

| Organization / Repository | Role & Responsibility | License | Fork Base (Upstream Baseline) | Key Derived Enhancements |
| :--- | :--- | :--- | :--- | :--- |
| **`ai-workspace-lab/ds-harness-remote`** | Desktop video streaming & keyboard/mouse relay | MIT | [liguobao/ds-harness-remote](https://github.com/liguobao/ds-harness-remote) | Removed Zhihu/WeChat third-party dependencies; integrated native `xworkmate-pairing-v1` pairing and XConnect zero-trust tunneling |
| **`ai-workspace-lab/dsh-session-superagent`** | Autonomous Agent polling & state bus | MIT | [MYCF711/dsh-session-superagent](https://github.com/MYCF711/dsh-session-superagent) | Aligned with XWorkmate ecosystem specs; added QMD TaskBoard long-polling and lock-free claiming (`qmd-watch`) |
| **`ai-workspace-lab/deepseek-harness`** | Agent microkernel & lifecycle orchestration | Apache-2.0 | [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) | Provides Cordis plugin spec, tool pipeline context, and `@deepseek-ai/dsh-llm-pi-ai` aggregator gateway routing |
| **`ai-workspace-lab/xworkmate-app`** | Cross-platform multimodal interactive client | GPL-3.0 | Original | Consumes Bridge Catalog, aggregates QMD task lists, and provides native WebRTC remote video and QR pairing |
| **`ai-workspace-xstream/xconnect-gateway`** | Zero-trust cross-network traversal server | MPL-2.0 | Original | Provides VLESS/XHTTP 443 transport relay and signed device pairing |
| **`shipyard-products/xconnect-one`** | Lightweight endpoint daemon client | MPL-2.0 | Original | Maintains local WireGuard virtual NIC and outbound-only persistent encrypted link (transferred from `ai-workspace-xstream/XConnect-One`) |

### 5.2 Future Roadmap

1. **Hybrid multi-executor collaboration network (v2.2)**: Extend `dsh-session-superagent` to plug in diverse execution engines such as OpenCode, Codex CLI, and Claude Code, routing dynamically by task type (architecture, coding, refactoring/testing).
2. **On-device small-model assistant routing (v2.3)**: Integrate lightweight local models (e.g., DeepSeek-R1-Distill-7B) inside AI Desktop via Ollama / `llama.cpp` to handle high-frequency micro-tasks (AST parsing, regex matching, log triage), cutting cloud API token cost and delivering sub-second responsiveness.
3. **Distributed global memory sync mesh (v3.0)**: Expand QMD three-tier memory into a multi-active distributed mesh supporting cross-region, decentralized zero-knowledge encrypted memory synchronization across mobile, laptop, and cloud AI Desktops.

---

## 6. Archive and References

- **Master index archive**: [docs/reference/index.md](../reference/index.md) (Item 51: Open-Source Autonomous AI Bot, Cloud Desktop, and Three-Tier Memory Full-Stack Self-Hosting Technical Whitepaper)
- **Memory specification**: [QMD + PG + Cloud Drive Three-Tier Task Aggregation and Memory System Spec](../reference/qmd-pg-cloud-drive-three-tier-memory-spec.md)
- **Multi-cloud architecture whitepaper**: [Multi-Cloud Platform Engineering Technical Whitepaper](multi-cloud-platform-engineering-whitepaper.md)
- **Zero-trust technology selection**: [XConnect vs EasyTier, Tailscale, and NetBird Technical Selection Report](../xconnect/technology-selection-easytier-tailscale-netbird.md)
- **Platform observability delivery spec**: [Infrastructure-MCP-Server Deployment and QMD Delivery Specification](../reference/infrastructure-mcp-observability-cmdb-qmd-delivery-spec.md)
