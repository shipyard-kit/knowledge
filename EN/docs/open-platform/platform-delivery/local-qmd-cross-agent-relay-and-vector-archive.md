---
title: 'Local QMD Knowledge Index: Cross-Code-Agent Task Handoff and Knowledge Vector Archiving'
description: 'Date: 2026-11-03. Requirement: share task progress, decisions, and next steps across Code APPs without copying chat threads; commit final docs to Knowledge and update the QMD document index and vectors after archiving. Source fixes are tracked by QMD #11 / PR #12, and docs are tracked by Knowledge #355.'
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - ai-agents
---

# Local QMD: Cross-Code-APP Handoff and Knowledge Vector Archiving

Date: 2026-11-03. Requirement: share task progress, decisions, and next steps across Code APPs without copying chat threads; final documentation goes into [Knowledge](https://github.com/ai-workspace-services/knowledge), and the QMD document index and vectors are updated after archiving. Source fixes are tracked by [QMD #11](https://github.com/ai-workspace-lab/qmd/issues/11) / [PR #12](https://github.com/ai-workspace-lab/qmd/pull/12), and documentation is tracked by [Knowledge #355](https://github.com/ai-workspace-services/knowledge/issues/355).

## Data Ownership and Connections

| Content | Source and Responsibility |
| --- | --- |
| Current task, driver, decisions, blockers, next steps | QMD task state in the same PostgreSQL database, shared across MCP processes |
| Final plans, runbooks, factual summaries, delivery conclusions | Git commits / PRs in Knowledge |
| Full-text document index and embeddings | QMD, rebuildable from pinned versions of Knowledge |
| Raw responses, sensitive live evidence | Controlled artifacts; only redacted summaries and references are archived |

QMD's document collection vector index and PostgreSQL (PG) memory vectors are two independent paths: the former serves `query` / `vsearch`, and the latter serves `memory_search`. Task handoff uses structured threads in PG and does not depend on whether embeddings are ready.

```mermaid
flowchart LR
    A[Code APP MCP] --> Q[Local QMD]
    Q --> T[PG Task and Handoff State]
    K[Pinned Knowledge Commit] --> D[QMD Document Collection]
    K --> M[PG Memory Namespace]
    D --> O[Local Ollama Embedding]
    M --> O
    Q --> D
    Q --> M
```

The local QMD stdio configurations for Codex, Claude, and Antigravity have been verified to use the same database, and OpenCode has been given the same QMD launch entry. Independent MCP processes do not interfere with shared state, eliminating the need to copy task content between apps. The configuration files are `~/.codex/config.toml`, `~/.claude.json`, `~/.gemini/config/mcp_config.json`, and `~/.config/opencode/opencode.json`; never commit connection strings from these files to Git.

The existing `127.0.0.1:8181` is the containerized bridge backend, which requires a token and returns `401` on unauthenticated calls to the task API. A new native desktop service has been added on `127.0.0.1:8182`; both the local task API and `/mcp` support tokenless read/write access. Remote bridge authentication for the container remains unchanged. Do not mix the two addresses; passwordless local access must point to `8182` or use stdio directly.

The native service runs as the current desktop user and starts automatically via LaunchAgent. It enables `QMD_LOCAL_NO_AUTH=1` and binds strictly to a loopback address; binding to a non-loopback address such as `0.0.0.0` causes startup to fail even if a remote token is configured. Host/Origin validation remains enabled. Trusted origins are never inferred from forwarding headers, PostgreSQL's own authentication is left unmodified, and administrative database credentials are never emitted in receipts.

## Handoff Steps

1. A new client first calls `task_catalog`, passing the same normalized repository scope, e.g., `github.com/ai-workspace-services/knowledge`. After the fix, both text and structured responses include the recent task's `thread_id`, branch, and status.
2. Call `task_resume` with the existing `thread_id` and the real client identifier. Across different worktrees, branches, or default `main`, do not create a new "same task" solely based on the current directory. The default branch cannot uniquely identify a task; discover it from the catalog and resume it.
3. Save the returned `sessionId`. When setting direction, acquire the driver lease and save `fence`. Record redacted decisions, verification results, blockers, and next steps promptly using `task_note`, referencing Knowledge relative paths and commit/PR IDs.
4. For handoff, call `task_handoff` with a single executable next step, passing the current session and fence to release the driver. The next client resumes the same thread and acquires a new fence after handoff. While an active driver has not yet handed off, contribute as a peer rather than forcibly preempting it.

These operations transfer shared state; they do not automatically send chat messages to another APP or guarantee that the other APP is running. The receiving side retrieves context from the task catalog without pasting full prompts again.

This round of verification used two independent stdio MCP protocol clients plus one HTTP client: unauthenticated HTTP write -> stdio A read, write, handoff -> stdio B resume, write -> HTTP read. All steps succeeded, and the driver fence incremented properly. The isolated acceptance thread is `3c27f23e-be1b-4b32-88a8-7a7135f1ed1d`. Note that this validates the protocol and storage layer, not the complete end-to-end GUI workflow. Already-running legacy MCP processes must reconnect to load the new code and tool schemas.

The actual Antigravity panel check task has already been written to the same task database under thread `631f504e-e2d6-4530-974a-738a155058da`, scope `github.com/ai-workspace-services/knowledge`, linked to Knowledge PR #356, with status `handed_off`. The recorded next step is to read the dedicated prompt, verify the current CMDB identities for JP/US/SG, and dispatch five read-only diagnostic workers.

## Generating Vectors After Archiving in Knowledge

Ollama's `qwen3-embedding:0.6b` was selected locally and connected to QMD via `http://127.0.0.1:11434/v1/embeddings`. The model is licensed under [Apache 2.0](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B), and the Ollama distribution is approximately [639 MB](https://ollama.com/library/qwen3-embedding:0.6b), making it well suited for Chinese, multilingual, and code documentation retrieval. The model handles embeddings only; the task database, archiving workflow, and full-text index remain the responsibility of their respective components.

The initial weight download stalled because Go failed to resolve the weight storage domain, whereas native system DNS and official registry Range requests worked normally. Adding `GODEBUG=netdns=cgo` to the Ollama service switched it to the system resolver while keeping TLS verification and official weight digest checks intact and leaving global DNS and `hosts` unchanged.

QMD uses `models.embed: qwen3-embedding:0.6b` and `QMD_EMBED_API_BASE_URL=http://127.0.0.1:11434/v1`. The local loopback embedding API requires no API key and does not send a fake Bearer header; remote embedding endpoints still require credentials. This change does not alter generation model or reranker choices; vector acceptance uses pure `vsearch` to avoid interference from other model dependencies.

The PG memory module also requires `QMD_EMBED_MODEL=qwen3-embedding:0.6b`. This round fixed a wiring bug where that module reverted to the default provider. The existing PostgreSQL 17.11 and pgvector 0.8.1 setup is healthy; before onboarding, the vector table was empty, existing tasks and 4 memories in the default namespace were preserved, and a protected QMD database backup was created. New documents are imported into an isolated namespace, `knowledge-platform-delivery`, separate from task state and existing default memories.

The unified local CLI is `~/.local/bin/qmd`, reusing the desktop service's private configuration. Both the native QMD service and Ollama autostart under the current desktop user with LaunchAgent labels `plus.svc.qmd-local` and `plus.svc.ollama-local`; Ollama listens on `127.0.0.1:11434`. Ollama's custom LaunchAgent preserves the system DNS setting so Homebrew cannot overwrite the fix when regenerating service files. The local QMD deployment runs the PR #12 fix commit `1a3477c` and does not represent an unmerged fix as an official upstream release. All 14 targeted tests and the TypeScript build passed; see below for live indexing acceptance.

Standard sequence:

1. Commit and push the final documents to a Knowledge branch, recording the commit and PR. While unmerged, explicitly label them as a PR archive version rather than `main`.
2. Create a read-only index snapshot from the selected commit and point the collection to that archived snapshot; never treat uncommitted files from dirty checkouts as archived content.
3. Update the collection and run `qmd embed -c knowledge-platform-delivery` for it. When the model or dimensionality changes, rebuild the collection's vectors; never mix old vectors from different models.
4. Run the Chinese pure-vector query `qmd vsearch 'Grafana 三个节点面板数据流排查' -c knowledge-platform-delivery --format json` to confirm the archived prompt is hit, and run a second cross-APP handoff query to confirm this document is hit. Record the document count, chunk count, vector dimensionality, model digest, and source commit.
5. Record the indexing/retrieval receipt in the shared task; add any conclusions that need to be persisted back into Knowledge and update incrementally. After merging to `main`, switch the collection to the new merged snapshot.

Do not declare "vectorization complete" just because document entries exist, full-text search returns hits, or task records exist. Actual embedding writes and pure-vector hit evidence are required. If model downloads or embeddings are still in progress, mark the status accordingly.

An MCP query that uses only the deployed embedding model (without triggering query expansion or reranker model dependencies) looks like this:

```json
{
  "searches": [{"type": "vec", "query": "Grafana 三个节点面板数据流排查"}],
  "collections": ["knowledge-platform-delivery"],
  "rerank": false,
  "limit": 5
}
```

For PG memory retrieval, call `memory_search` with `namespace: "knowledge-platform-delivery"` and the query text. Resuming tasks via `task_catalog` and `task_resume` does not require calling these vector tools.

PG imports can read directly from the archived snapshot files without manually copying text. The batch command is shown below, where `snapshot` must point to the selected Git commit snapshot described earlier; record the source commit and import receipt in the shared task upon completion:

```sh
for document in "$snapshot"/docs/reference/platform-delivery/*.md; do
  qmd memory add "docs/reference/platform-delivery/${document##*/}" \
    --namespace knowledge-platform-delivery < "$document"
done
```

## 2026-11-03 Runtime Acceptance Receipt

The initial indexing source was Knowledge commit `fc9bba78f049fa196c523a0b635e88331e274acf` (the PR #356 archive branch, not `main`). Model weights were downloaded and passed official SHA-256 verification; unauthenticated requests to Ollama 0.40.13 `/v1/embeddings` returned 1024-dimensional, finite, non-constant vectors.

| Check Item | Actual Result |
| --- | --- |
| Model | `qwen3-embedding:0.6b`; manifest digest `ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d` |
| QMD document collection | 19 documents, 127 vector chunks; pure `vsearch` returned the prompt and handoff doc as the #1 result for their respective queries |
| PG memory | 19 document memories and 98 1024-dimensional chunks in the isolated namespace; model name correct; HNSW index present |
| PG pure-vector query | Chinese Grafana query and English cross-APP handoff query each returned their target doc as #1 using cosine distance directly, with no full-text fallback |
| MCP | Both `query` with `vec` + `rerank:false` and `memory_search` returned the Antigravity prompt |
| Existing memories | All 4 original records in the default namespace remained intact; no tasks or historical memories were cleared |
| Four Code APP configs | The actual MCP launch commands for Codex, Claude, Antigravity, and OpenCode were each tested in standalone processes; all read the same active handoff task and exposed memory read/write tools |

After this receipt is added to Knowledge, continue importing incrementally from new commits; the latest index source and counts are stored in the shared task receipt. This round vectorized only these 19 platform-delivery documents and makes no claim that other existing collections have been rebuilt. Existing legacy MCP processes inside live GUIs still need to reconnect; protocol-client checks do not substitute for full GUI acceptance.

Previously, the index-update command counted missing vectors using the default provider instead of the configured model; this has also been fixed. Globally, 196 other documents remain unvectorized, which is distinct from this completed collection. Importing a new version into PG retains cached vectors for older content hashes; acceptance counts and queries always reflect vectors referenced by currently active documents and do not count retained cache entries as active chunks.

## Rollback and Scope Boundaries

Source edits were made in an isolated worktree; untracked deployment files in the existing QMD primary worktree were left untouched. Desktop client configs have protected local backups, the native service can be stopped, and clients can revert to their previous executable paths. Shared tasks remain in the original database—do not roll back by deleting the database. When switching embedding models, revert both the model config and corresponding vectors together; never mix vectors from different models.

This round covers only local QMD task discovery, passwordless access, handoff, and Knowledge vector search. Production data-stream remediation for the 21 Grafana panels is handed off via the [Antigravity Dedicated Prompt](Antigravity-21个Grafana面板数据流检查与修复提示词.md).
