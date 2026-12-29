---
title: AI Workspace Three Architecture Variants Diagrams and Migration Acceptance Index
description: Editable SVGs, PNGs, responsibility diffs, and migration acceptance contracts for Variant A (historical multi-runtime), Variant B (DSH plugin transition compatibility), and Variant C (streamlined DSH target).
slug: ai-workspace-agent-memory-variants
lang: en
date: 2026-10-12
version: 0.1-variants
status: published
tags:
- ai-workspace
- dsh
- opencode
- codex-cli
- architecture-variants
- migration
category: reference
entity: xworkmate
doc_type: reference
---

# AI Workspace Three Architecture Variants Diagrams and Migration Acceptance Index

This document is the architecture variant diagram index and migration acceptance appendix for [AI Workspace, XWorkmate Multi-Executor, and Three-Tier Memory Technical Whitepaper Plan](ai-workspace-agent-memory-whitepaper-plan.md). All three diagram sets use public-safe logical names and contain no real accounts, internal network addresses, credentials, or local absolute paths.

## 1. Variant Positioning

| Variant | Positioning | Entry & Orchestration | Coding Executors | Bridge Responsibility | Status |
| --- | --- | --- | --- | --- | --- |
| A | Redraw of original multi-runtime design | Bridge directly selects/dispatches multiple executors | OpenCode, dsh, Codex CLI, Claude Code, Grok CLI candidates | Shared control plane, policy selection, events, authorization relay | Historical design; not current deployment fact |
| B | DSH + plugin transition compatibility | DSH + plugins handle task orchestration, tool calls, task-level retry/escalation | DSH plugins dispatch OpenCode, Codex CLI, Claude Code CLI, Grok Build CLI | Connection, session mapping, event forwarding, approval return | Transition design; compatibility path pending migration |
| C | Streamlined DSH target | DSH + plugins are the sole entry for orchestration and role policy | DSH dispatches OpenCode, Codex CLI, Claude Code CLI, Grok Build CLI by capability | Thin connection, session mapping, event forwarding, approval return | Confirmed target structure; still pending acceptance |

Shared constraints: XWorkmate App acts purely as a clean entry point for approvals, progress, and results; DS Bot is an interaction/delegation plugin under DSH whose concrete interfaces and maturity remain to be verified; WebRTC is a screen-viewing, remote-control, and human-takeover channel, never persisting tasks or spawning a separate orchestrator. Role capabilities (`Chat`, `Worker`, `Engineer`, `Architect`, `Researcher`, `Specialist`) do not equal six separate services. Three-tier memory is a shared capability, and the AI Aggregator Gateway handles model connectivity, access control, and usage/ledger tracking—it does not decide who executes a business task.

## 2. Responsibility Differences

| Component / Responsibility | A (Historical) | B (Transition) | C (Target) |
| --- | --- | --- | --- |
| App | Chat/Work/Code/Bot & approval display | Clean entry, approval, progress, results | Clean entry, approval, progress, results |
| Bridge | Shared control plane; selects/dispatches executors directly | Connects, maps sessions, forwards events and approval results only | Thin connectivity layer; no planning, retrying, or escalating |
| DSH + plugins | Possible executor / candidate path | Task orchestration, tool calls, sole policy consumer | Task orchestration, tool calls, sole policy consumer |
| DS Bot | Not in main chain | Interaction/delegation plugin under DSH | Interaction/delegation plugin under DSH; interface maturity pending verification |
| OpenCode | Multi-runtime executor candidate | Coding executor | Cross-vendor compatibility candidate; dispatched on demand by capability |
| Codex CLI | Retained candidate; integration status pending evidence | Coding executor candidate | Retained/integrable candidate sharing uniform interface with other CLIs |
| Claude Code CLI | First-party CLI candidate; capability pending verification | Coding executor candidate | DSH plugin adapter; matching native vendor models is a selection principle |
| Grok Build CLI | User-designated adapter pending verification | Coding executor candidate | DSH plugin adapter; must not fabricate protocols or versions |
| OpenClaw | Not in main execution chain | Optional channel, wakeup, compatibility connector | Does not own global routing, role policy, or task retries |
| WebRTC | Not in main chain | Screen viewing, remote control, human takeover | Media/control channel; no persistence, queuing, or orchestration |
| AI Aggregator Gateway | Optional model connector | Shared model interface for DSH and all four CLIs | Model connectivity, access control, usage; never picks business executors |
| Role policy | GitOps single source; historically consumed by Bridge | Single source consumed by DSH orchestration entry | Single source consumed by DSH orchestration entry |
| Task retry / escalation | Historical flow pending verification | Coordinated by DSH | Coordinated by DSH; adapters perform only bounded protocol recovery |

The gateway must not choose business executors. This document does not pre-judge the superiority of OpenCode vs Codex CLI; selection must rely on tests covering patch quality, tool execution, approval isolation, session resumption, and cost. Neither option may be depicted as already deployed end-to-end or deprecated.

## 3. Diagram Sources and PNG Previews

Each variant set includes five diagrams: overall layered architecture, role routing sequence, three-tier memory data flow, independent instance deployment topology, and role-vs-executor capability matrix. `.svg` files are editable sources; `.png` files are 1600×1000 widescreen previews rendered via macOS Quick Look from the SVG viewBox with export margins cropped.

### 3.1 Variant A: Historical Multi-Runtime

#### A-01 Overall Layered Architecture

![Variant A Overall Layered Architecture](assets/ai-workspace-agent-memory/variants/a-historical-multi-runtime/01-overall-layered-architecture.png)

Editable source: [A-01 SVG](assets/ai-workspace-agent-memory/variants/a-historical-multi-runtime/01-overall-layered-architecture.svg); status: redraw of historical design, not current deployment fact.

#### A-02 Role Routing Sequence

![Variant A Role Routing Sequence](assets/ai-workspace-agent-memory/variants/a-historical-multi-runtime/02-routing-sequence.png)

Editable source: [A-02 SVG](assets/ai-workspace-agent-memory/variants/a-historical-multi-runtime/02-routing-sequence.svg); status: historical flow input; executor and directory capabilities pending verification.

#### A-03 Three-Tier Memory Data Flow

![Variant A Three-Tier Memory Data Flow](assets/ai-workspace-agent-memory/variants/a-historical-multi-runtime/03-memory-data-flow.png)

Editable source: [A-03 SVG](assets/ai-workspace-agent-memory/variants/a-historical-multi-runtime/03-memory-data-flow.svg); status: logical adapter view; storage authority remains governed by ADR.

#### A-04 Independent Instance Deployment Topology

![Variant A Independent Instance Deployment Topology](assets/ai-workspace-agent-memory/variants/a-historical-multi-runtime/04-independent-instance-deployment.png)

Editable source: [A-04 SVG](assets/ai-workspace-agent-memory/variants/a-historical-multi-runtime/04-independent-instance-deployment.svg); status: topology design input; does not represent deployed connectivity.

#### A-05 Role and Executor Capability Matrix

![Variant A Role and Executor Capability Matrix](assets/ai-workspace-agent-memory/variants/a-historical-multi-runtime/05-role-executor-capability-matrix.png)

Editable source: [A-05 SVG](assets/ai-workspace-agent-memory/variants/a-historical-multi-runtime/05-role-executor-capability-matrix.svg); status: candidate capabilities; requires benchmark, tool-call, and permission evidence.

### 3.2 Variant B: Transition Compatibility

#### B-01 Overall Layered Architecture

![Variant B Overall Layered Architecture](assets/ai-workspace-agent-memory/variants/b-transition-dsh-plugins/01-overall-layered-architecture.png)

Editable source: [B-01 SVG](assets/ai-workspace-agent-memory/variants/b-transition-dsh-plugins/01-overall-layered-architecture.svg); status: DSH + plugin transition design; migration path pending acceptance.

#### B-02 Role Routing Sequence

![Variant B Role Routing Sequence](assets/ai-workspace-agent-memory/variants/b-transition-dsh-plugins/02-routing-sequence.png)

Editable source: [B-02 SVG](assets/ai-workspace-agent-memory/variants/b-transition-dsh-plugins/02-routing-sequence.svg); status: four CLI families and unified Gateway interface pending empirical verification.

#### B-03 Three-Tier Memory Data Flow

![Variant B Three-Tier Memory Data Flow](assets/ai-workspace-agent-memory/variants/b-transition-dsh-plugins/03-memory-data-flow.png)

Editable source: [B-03 SVG](assets/ai-workspace-agent-memory/variants/b-transition-dsh-plugins/03-memory-data-flow.svg); status: shared logical contract; L1/L2/L3 providers pending ADR.

#### B-04 Independent Instance Deployment Topology

![Variant B Independent Instance Deployment Topology](assets/ai-workspace-agent-memory/variants/b-transition-dsh-plugins/04-independent-instance-deployment.png)

Editable source: [B-04 SVG](assets/ai-workspace-agent-memory/variants/b-transition-dsh-plugins/04-independent-instance-deployment.svg); status: independent profile target; compatibility boundaries pending acceptance.

#### B-05 Role and Executor Capability Matrix

![Variant B Role and Executor Capability Matrix](assets/ai-workspace-agent-memory/variants/b-transition-dsh-plugins/05-role-executor-capability-matrix.png)

Editable source: [B-05 SVG](assets/ai-workspace-agent-memory/variants/b-transition-dsh-plugins/05-role-executor-capability-matrix.svg); status: role capabilities ≠ services; CLI adapter capabilities pending verification.

### 3.3 Variant C: Streamlined DSH Target

#### C-01 Overall Layered Architecture (Target · v2.1)

![Variant C Overall Layered Architecture (Target · v2.1)](assets/ai-workspace-agent-memory/ai-workspace-layered-architecture-v2.1.png)

*Figure C-01: Evolved v2.1 target overview (covering WebRTC remote human takeover, DSH + DS Bot stdio orchestration, multi-executor coordination, and the three-tier memory architecture). Historical editable source: [C-01 SVG](assets/ai-workspace-agent-memory/variants/c-target-dsh-minimal/01-overall-layered-architecture.svg) / [Historical v1 PNG](assets/ai-workspace-agent-memory/variants/c-target-dsh-minimal/01-overall-layered-architecture.png); status: target structural direction confirmed.*

#### C-02 Role Routing Sequence

![Variant C Role Routing Sequence](assets/ai-workspace-agent-memory/variants/c-target-dsh-minimal/02-routing-sequence.png)

Editable source: [C-02 SVG](assets/ai-workspace-agent-memory/variants/c-target-dsh-minimal/02-routing-sequence.svg); status: single DSH orchestration entry and shared Gateway interface pending empirical verification.

#### C-03 Three-Tier Memory Data Flow

![Variant C Three-Tier Memory Data Flow](assets/ai-workspace-agent-memory/variants/c-target-dsh-minimal/03-memory-data-flow.png)

Editable source: [C-03 SVG](assets/ai-workspace-agent-memory/variants/c-target-dsh-minimal/03-memory-data-flow.svg); status: QMD/embedding and L2/L3 authoritative ownership still pending acceptance/ADR.

#### C-04 Independent Instance Deployment Topology

![Variant C Independent Instance Deployment Topology](assets/ai-workspace-agent-memory/variants/c-target-dsh-minimal/04-independent-instance-deployment.png)

Editable source: [C-04 SVG](assets/ai-workspace-agent-memory/variants/c-target-dsh-minimal/04-independent-instance-deployment.svg); status: independent operation of Mac, Home-Lab, and future profiles remains a target constraint.

#### C-05 Role and Executor Capability Matrix

![Variant C Role and Executor Capability Matrix](assets/ai-workspace-agent-memory/variants/c-target-dsh-minimal/05-role-executor-capability-matrix.png)

Editable source: [C-05 SVG](assets/ai-workspace-agent-memory/variants/c-target-dsh-minimal/05-role-executor-capability-matrix.svg); status: four CLI adapters, permissions, and model evidence still pending verification.

## 4. Memory and Instance Boundaries

All three designs commit only to logical interfaces: context retrieval, facts & decisions, task records, and artifact references. L0–L5 denote role tiers, whereas L1–L3 denote memory tiers; never conflate the two.

- The local baseline is QMD 2.8.3.
- `Qwen3-Embedding-0.6B Q8_0`, 1024 dimensions, is a planned item—not yet verified with real inference or deployment acceptance.
- Previously, the user requested QMD for sessions, PG for state metadata, and local or private S3 for large files; the original diagram also showed PG as authoritative L2 and Drive as L3. Authoritative ownership of session transcripts, PG content scope, L3 provider, and migration policy must continue to be decided via ADR.
- Mac, Home-Lab, and future instances can all run independently; instances synchronize via authorized asynchronous events, versions, checkpoints, and receipt/hash records without depending on Home-Lab.

## 5. Migration Order and Acceptance Contract

```text
A  Historical multi-runtime
    ↓ Preserve legacy execution paths; record evidence & compatibility boundaries
B  DSH + plugins transition
    ↓ Thin the Bridge; DSH takes over orchestration; OpenCode/Codex CLI share interface
C  Streamlined DSH target
    ↓ Thin Bridge; single policy entry; on-demand coding runtimes; explicit removal requires separate approval
```

Every stage must verify and retain evidence bound to version/environment/target:

1. Cancellation propagation, approval rejection, and human gates on high-risk actions;
2. Task-level retries, intra-role escalation, budget caps, and zero silent provider fallbacks;
3. Adapters perform only bounded connection/protocol recovery; side-effecting actions prohibit replay without idempotency protection;
4. Restart recovery, out-of-order / duplicate events, idempotent retries, and event compensation;
5. DSH dispatches OpenCode, Codex CLI, Claude Code CLI, and Grok Build CLI via DS Bot/plugins using consistent task, event, cancellation, approval, memory, and acceptance interfaces;
6. Model requests from DSH and all four CLIs route through the same AI Aggregator Gateway interface; the gateway only connects, enforces access, and meters usage;
7. Background tasks continue after App/WebRTC disconnect and resume progress on reconnect; offline Workspace hosts are surfaced visibly and never report fake success;
8. Cross-instance authorization, version/checkpoint, offline queuing, lease/heartbeat, replay, deduplication, and receipt/hash; human takeover uses a single-controller lease;
9. L1/L2/L3 writes, L3 commits, redaction quarantine, rebuilds, and negative test cases for storage ADRs.

These are acceptance contracts, not automatic assumptions about existing capabilities in DSH, the gateway, executors, or storage systems. Any claim of "deployed", "connected", or "legacy service removed" must cite exact artifacts, run receipts, and authorization records.

## 6. Open Decisions

- Exact gateway protocol compatibility and the unified adapter contract for DSH/OpenCode/Codex CLI;
- Unified adapter contract, auth, protocol, tool invocation, streaming, and session-resumption compatibility across DSH and OpenCode, Codex CLI, Claude Code CLI, and Grok Build CLI;
- Actual maturity/capabilities of DS Bot interfaces, WebRTC remote control, and single-controller leases;
- Empirical conclusions across the four CLIs for patch quality, tool execution, approval isolation, session resumption, and cost;
- Authoritative ownership of session transcripts and the allowed summary / restricted-text scope stored in PG;
- Provider choice (local, private S3, or Drive), retention period, migration, and exit strategy for L3;
- Decommission checklist, compatibility window, rollback points, and approvers for retiring legacy paths in A→B→C;
- Real three-tier memory deployment, embedding inference, and cross-instance end-to-end acceptance.
