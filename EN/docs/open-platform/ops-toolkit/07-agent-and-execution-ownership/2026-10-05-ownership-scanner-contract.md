---
title: Toolkit Ownership Scanner Behavior Contract (2026-10-05)
description: This batch modifies only the scanner, frozen registry, and non-mutating tests — it does not switch callers, delete executors, or access Vault/cloud resources/hosts. Baseline Toolkit ec7bc9b1. Subsequent migrations still require owner → caller → verification → cleanup; the scanner's owner field is a review hint, not ownership authorization…
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - architecture
---

# Toolkit Ownership Scanner Behavior Contract (2026-10-05)

This batch modifies only the scanner, frozen registry, and non-mutating tests — it does not switch callers, delete executors, or access Vault/cloud resources/hosts. Baseline Toolkit `ec7bc9b1`. Subsequent migrations still require owner → caller → verification → cleanup; the scanner's `owner` field is a review hint, not ownership authorization or UAT evidence.

## Corrected Behaviors

- Captures invoked shell SSH/Provider arrays and common scalar wrappers, env-prefixed AWS invocations, and local host `systemctl`/`sysctl`/WireGuard/package operations.
- Captures `curl` variable request methods, argument arrays, and implicit data/upload writes. Unknown HTTP writes use `http_execution_review` rather than automatically attributing arbitrary HTTP POSTs to IaC.
- Applies bounded proof for Vault `/v1/`, OIDC, and Accounts internal bootstrap URLs/aliases as control-plane requests, without giving blanket exemptions based on headers or Vault appearing elsewhere in the same file. Aliases reassigned to unknown endpoints are not exempted.
- Recognizes only exact read-only gates: `gcloud run services/revisions describe`, `docker buildx imagetools inspect`, and `aws sts get-caller-identity`; other writes in the same file still reject new additions. Removed the directory rule that mapped everything under `/serverless/` to Playbooks.
- Independently checks the SHA of each registered legacy file's actual bytes; changing command spelling or stripping markers cannot bypass the freeze. Actual file deletion still passes the scanner, but cannot prove cleanup acceptance — reviewers must verify separately.

## Rechecked Frozen Registry

Of the scanner's original 8 candidates: 3 were control-plane false positives, and 5 remain execution/mixed debt; this round added 10 previously missed legacy scripts, totaling **15**. The higher count reflects improved detection coverage only — not newly introduced execution, migration regression, or completed cleanup.

| Category | Path / Behavior Evidence | Current Disposition |
| --- | --- | --- |
| Control-plane false positives (3) | Agent-proxy / database credential initializers perform only Vault KV orchestration; `verify_cloud_run_image_digest.sh` is a Cloud Run describe + OCI inspect release gate | Removed from execution-debt registry with original script bytes unchanged; not deletion, migration, or runtime acceptance |
| Original real debt (5) | SMTP Secret Manager; existing-One deploy; lab deploy/enroll/run | Kept frozen at original SHA; SMTP provider owner hint corrected to IaC; mixed scripts must still be split rather than moved wholesale by label |
| Missed Caddy/DNS (4) | Caddy uses an `ssh_command` array; UAT/SIT/gateway DNS use dynamic `curl` writes | Newly frozen; Caddy #570/#1273 and gateway owner #393 do not mean all callers/UAT/cleanup are finished; old copies retained |
| Missed XConnect (6) | `desktop`, `gateway`, `lease`, `prepare.py`, `remote-client-observation`, `remote-gateway-observation` | Real SSH/host probe/installation or AWS provider/state operations; newly registered at original SHA, callers not switched |

`lease.sh`'s S3 state operations belong to IaC while expiry cleanup dispatch belongs to Toolkit; `prepare.py`'s Provider read/resource facts still require an IaC contract. Composite `host+provider+unknown HTTP` markers must be reviewed behavior by behavior without letting a single inferred owner obscure mixed boundaries.

## Verification and Limitations

Tests cover dynamic host/provider invocations, unknown HTTP owner review, Vault headers failing to exempt foreign endpoints, same-file Vault + other writes, read-only gate + writes, directory independence, marker-removal SHA bypass, and real repository candidate/control-plane regressions. Fixtures write only to temporary Git repos and read source files without executing them.

This is a bounded static review aid — not a full shell/Python parser, security attestation, or caller graph. Dynamic `eval`, complex alias/data flow, cross-file executors, and new CLIs still require manual review; we do not claim these 15 items are all existing debt. In particular, thin wrappers under `.github/scripts` can call older executors in other directories, so a marker-free scanner result must never be cited as proof that ownership has converged.
