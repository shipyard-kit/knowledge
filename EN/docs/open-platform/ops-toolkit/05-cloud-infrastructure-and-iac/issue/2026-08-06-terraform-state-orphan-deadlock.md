---
title: "Case Study: Orphaned Instance in Terraform State Permanently Deadlocks Provision (2026-08-06)"
description: The UAT platform-ops pipeline failed repeatedly in the provision stage and would not self-heal on rerun — plan refresh threw {"error":"instance not found","status":404}, turning the first job red and skipping the remaining 11 jobs.
entity: open-platform
doc_type: reference
lang: en
status: published
tags:
  - open-platform
  - gitops
---

# Case Study: Orphaned Instance in Terraform State Permanently Deadlocks Provision (2026-08-06)

## TL;DR

The UAT `platform-ops` pipeline failed repeatedly during `provision`, and **reruns would not self-heal**:
the `plan` refresh phase threw `{"error":"instance not found","status":404}`, failing the very first job and skipping all 11 downstream jobs.

The root cause was a chain of three independent defects, each looking merely "intermittent" on its own:

1. The Vultr provider set the backup schedule immediately after instance creation, hitting a Vultr-side race and failing — yet the instance had already been created and its ID written into state, leaving a **half-baked record**;
2. Once that VM disappeared, the provider's `Read` failed hard instead of treating `404` as "resource gone", so the orphaned ID in state made **every subsequent `plan` fail hard**, with manual `terraform state rm` as the only escape hatch;
3. An earlier `destroy` ran against an empty workspace, reported `0 destroyed`, and **exited successfully**, leaving the machine running and billed while the pipeline stayed green — hiding the problem for several more hours.

The fix landed in two PRs: [iac_modules#232](https://github.com/ai-workspace-infra/iac_modules/pull/232) (eliminating the race) and [platform-ops-toolkit#272](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/272) (state reconciliation + destroy scope assertion + backup reconciliation).

This document focuses on "how to prevent it" — none of these three flaws are specific to Vultr; any system combining "real remote resources + local state records" can reproduce them.

## Background

- Job 0 of `platform-ops.yaml` (`Prepare | profile + infra`) renders Terraform, runs init/plan/apply/destroy, and outputs the CMDB as the sole inventory for all downstream deployment jobs. **When it turns red, the rest of the pipeline stops.**
- State lives in an S3-compatible backend, sharded by `<env>/<cloud>/<project>/<profile>.tfstate`, with matching workspace names.
- Affected profile: `uat` + `web-saas + agent-proxy` → workspace `uat-vultr-vps-platform-ops-toolkit-web-saas-agent-proxy`.

## Timeline

All events occurred on 2026-08-06 (UTC) in the same UAT environment:

| Time | Run | Action | Result |
|---|---|---|---|
| 03:09 | [31067359006](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/31067359006) | destroy, `web-saas + agent-proxy` | `No objects need to be destroyed` — state really was empty at this time |
| 04:39 | [31071358398](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/31071358398) | deploy | apply succeeded and created 2 VMs (`b88e1017` / `56d18492`); later deploy step failed |
| 07:31 | [31075932843](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/31075932843) | deploy | **provider crash**: `terraform-provider-vultr_v2.32.0 plugin crashed`, `nil pointer dereference` |
| 07:37 | [31081666778](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/31081666778) | destroy, `all` | **false green**: routed to `...-web-saas` (without `agent-proxy`), `0 destroyed`, exit code 0 |
| 08:00 | [31082261506](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/31082261506) | deploy | created `e6820ea3` / `0f41a228`, then `error setting backup schedule: {"error":"Invalid instance-id.","status":404}` — apply failed, **yet the IDs were already in state** |
| 14:40 | [31085433584](https://github.com/ai-workspace-infra/platform-ops-toolkit/actions/runs/31085433584) | deploy | plan refresh hit two 404s, `Planning failed`; every subsequent rerun failed identically |

Note the 07:37 row: **it was green**. Had someone checked "how many instances did destroy actually delete?", the next 7 hours of debugging would never have happened.

## Root Cause Chain

### Layer 1: Creation-Time Race Inserts a Half-Baked Record Into State

**Symptom**: `apply` reported `error setting backup schedule: {"error":"Invalid instance-id.","status":404}`, yet checking the Vultr console showed the instances **had been created**.

**Root cause**: Right after an instance reaches `status=active`, the provider's `resourceVultrInstanceCreate` immediately calls `POST /v2/instances/{id}/backup-schedule`:

```go
d.SetId(instance.ID)                                    // ← ID 已经进 state
_, err = waitForServerAvailable(ctx, d, "active", ...)  // 等 active
if backups == "enabled" {
    if _, err := client.Instance.SetBackupSchedule(context.Background(), instance.ID, backupReq); err != nil {
        return diag.Errorf("error setting backup schedule: %v", err)  // ← 这里失败
    }
}
```

On Vultr's side, `status=active` does not guarantee the instance is already registered in the backup subsystem; calling `backup-schedule` during that window returns `404 Invalid instance-id`. Create returns an error — yet `d.SetId()` has already run, so Terraform records the resource in state (marked tainted). **"apply failed" and "nothing was left behind in the cloud" are not the same thing.**

Also note `context.Background()`: that call is not even bounded by `d.Timeout(schema.TimeoutCreate)`, a separate suspicious detail in the provider.

### Layer 2: Provider `Read` Does Not Recognize `404`, Preventing Orphaned State From Self-Healing

**Symptom**: `refresh` fails hard with `Planning failed`, and **every rerun produces the exact same error**.

```
Error: error getting instance (0f41a228-...): {"error":"instance not found","status":404}
  with module.compute_console_nat_onwalk_net.vultr_instance.this
```

**Root cause**: Normal Terraform semantics are that if `refresh` finds a resource missing in the cloud, it removes it from state and plans recreation next time. That depends on the provider's `Read` properly recognizing "resource gone." In `2.21.0`, the implementation is:

```go
instance, _, err := client.Instance.Get(ctx, d.Id())
if err != nil {
    if strings.Contains(err.Error(), "invalid instance ID") {
        d.SetId("")   // 认作 gone
        return nil
    }
    return diag.Errorf("error getting instance (%s): %v", d.Id(), err)  // ← 走到这里
}
```

Vultr now returns the wording `instance not found`, which **fails to match that substring**, taking the `diag.Errorf` branch and failing hard.

> **Important**: The repo had already downgraded the provider from `2.32.0` to `2.21.0` in [iac_modules efbcf28](https://github.com/ai-workspace-infra/iac_modules/commit/efbcf28) (to avoid the panic in run 3).
> However, **downgrading cannot solve this problem** — `2.21.0` uses the substring match above, whereas `2.32.0` switched to `checkIsMissing()` checking HTTP status codes, which is actually more correct. When choosing versions, keep "crashes" and "404 handling" separate.

**Consequence**: Once such an ID enters state, the pipeline enters an **infinite loop** — every run fails in the same place, and the failure never alters the condition causing it. Without human intervention, it never recovers.

### Layer 3: `destroy` Targets an Empty Workspace and Reports Success

**Symptom**: The 07:37 destroy printed `Destroy complete! Resources: 0 destroyed.` and exited `0` — pipeline all green — while the instances kept running and billing in Vultr.

**Root cause**: `terraform destroy` destroys only what exists in state. The user had selected `target_domains=all`, and the routing script mapped `all` to the `web-saas` declaration alone, selecting workspace `...-web-saas` while the real resources lived in `...-web-saas-agent-proxy`. Running `destroy` against an empty state **looks completely successful to Terraform**.

This belongs to the **same failure class** as Layer 2 in [`2026-07-31-web-saas-tls-persistence-deadlock.md`](../../cases/runbook/2026-07-31-web-saas-tls-persistence-deadlock.md) (health checks running only during traffic cutover) and earlier Pitfall #12 (Ansible matching 0 hosts still exits 0): *an operation over a set "succeeds" on the empty set, even though the caller intended "this set is non-empty."*

## Fix

### Eliminate the Race ([iac_modules#232](https://github.com/ai-workspace-infra/iac_modules/pull/232))

Instances are always created with `backups = "disabled"` — no `backup-schedule` call runs during creation, removing the Layer 1 race window entirely. Backups are applied afterward by an idempotent reconciliation step once the instance is long active. `ignore_changes = [backups, backups_schedule]` ensures subsequent `plan` runs do not revert backups back to `disabled`.

The same PR also fixed a rendering drift bug: when multiple resource declarations merged into one workspace (`web-saas + agent-proxy`), the merged tfvars retained only the last file's `name_prefix`, rendering web-saas hosts as `agent-proxy-uat-console-nat.onwalk.net`. Because `label` is the anchor used by resize preflight to look up live instances by name, having it drift with profile combinations broke that self-healing path. Fixed to use each host's own declared prefix.

### State Reconciliation ([platform-ops-toolkit#272](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/272))

Added `platform-ops_provision_reconcile-terraform-state.sh`, scheduled **before** `plan`/`apply`/`destroy`: every Vultr resource in state is queried live by ID; any returning `404` are removed from state so `refresh` sees only resources that actually exist.

This turns "someone runs `terraform state rm` by hand" into a routine step before every pipeline run — breaking the Layer 2 loop and making **reruns effective again**.

Decision criteria strictly distinguish responses:

| HTTP | Meaning | Action |
|---|---|---|
| 200 | Resource still exists | Keep |
| 404 | Resource is genuinely gone | `state rm`, record in step summary |
| 401/403 | Credential error | **Fail hard, leave state untouched** |
| Other | Unknown | **Fail hard, leave state untouched** |

A single false positive would erase a live VM from state and cause the next `apply` to create a duplicate — so anything other than `200`/`404` refuses to guess.

### Destroy Scope Assertion (Same PR)

Added `platform-ops_provision_assert-destroy-scope.sh`, scheduled before `destroy`.
The criterion is **"do any instances declared by this profile still exist in the cloud?"**, not "is state empty?":

- Instances present in state → proceed with normal destroy;
- State empty, and no matching labels found in the cloud → genuinely already destroyed; **allow** (repeated destroys must remain idempotent);
- State empty, yet matching labels exist in the cloud → **fail hard and report the instance IDs and IPs**.

Labels come from `hosts_manifest.json` written during the `render` phase, without depending on `cmdb.json` (which only exists after `apply`).

### Backup Reconciliation (Same PR)

Added `platform-ops_provision_reconcile-backup-schedules.sh`, scheduled after `apply`, to apply backup schedules idempotently from `hosts_manifest.json`: it `GET`s current state first and sends zero write requests when already matching.
It compares only fields present in the declaration — Vultr populates `dow`/`dom` even on daily schedules, so comparing against undeclared fields would report false drift and rewrite the same schedule on every run.

## How to Prevent It: Reusable Design Principles

### 1. "Operation Failed" ≠ "Nothing Happened" — Ask What Every State-Mutating Failure Path Left Behind

Layer 1 in essence: `apply` turned red, yet two VMs were added in the cloud and two records added to state. Human intuition says "failed means nothing happened," whereas side-effecting creates are almost always the opposite.

> **Actionable rule**: When reviewing any "create resource + post-configure" path, explicitly answer "what happens to the created resource if post-configuration fails?" Either make post-configuration impossible to fail during creation (move it out of create, as done here) or explicitly roll back on failure. Failing halfway and leaving residue for the next run is the worst option.

### 2. Systems With Real Remote Resources + Local State Must Have a Pre-Action Reconciliation Path

Layer 2 in essence: once state diverges from reality, the system has no self-healing mechanism and must wait for a human. This is not specific to Vultr/Terraform — the same applies to CMDBs, Ansible inventories, and any cache.

The test is simple: **"If this fails, will rerunning fix it?"** If the answer is "no, someone must manually edit state," you are missing a reconciliation path.

> **Actionable rule**: Safe reconciliation meets three conditions: (a) subtractive only (remove stale records) — additions/mutations require human confirmation; (b) decidable criteria — ambiguous responses fail hard rather than guessing; (c) zero writes when there is no drift, so it can run unconditionally and repeatedly.

### 3. Never Infer "Set Is Non-Empty" From "Operation Over Set Succeeded"

Layer 3 in essence is isomorphic to Layer 2 of the TLS case and Pitfall #12: `destroy` 0 VMs succeeds, health-check 0 endpoints succeeds, Ansible matches 0 hosts succeeds. **Operations over the empty set always succeed.**

> **Actionable rule**: Any step acting on a batch of targets must explicitly assert that the target count matches expectations. Ground the assertion in **external reality** (does this VM really exist in the cloud?) rather than internal records (is it in state?) — because corrupt internal records are precisely what you are guarding against. Also preserve idempotency: "already cleanly destroyed" must continue to pass.

### 4. When Depending on a Third-Party Provider/SDK, Review How It Detects "Resource Gone" as Part of Its Interface

A counterintuitive lesson from Layer 2: **downgrading to a "more stable" older version kept a more fragile 404 handler**. `2.21.0` substring-matched upstream error text, breaking whenever wording changed; `2.32.0` checked HTTP status codes, which is more correct.

> **Actionable rule**: When selecting or upgrading versions, check not only "does it crash?" but also "how does it behave when a resource no longer exists?" That path stays dormant until an incident, making it hard to test and costly when it fails. Treat substring matching on upstream error wording as a known fragility and back it with your own reconciliation.

### 5. Identical Declarations Must Render Identically Across Combinations

`name_prefix` was overwritten by a later file, causing a host's label to drift depending on profile combinations. Bugs like this do not explode immediately — they silently break callers relying on that identifier (such as resize lookup by name).

> **Actionable rule**: When merging multiple configs, separate "truly shared fields" (`region`) from "declaration-scoped fields" (`name_prefix`). Never put the latter into a merged global namespace; attach each value directly to its owning object during merge.

## How to Verify Independently (Without Running a Full Pipeline)

```bash
# 1. 看某个 workspace 的 state 里到底有哪些实例 ID（只读 state，不触发 refresh）
terraform workspace select uat-vultr-vps-platform-ops-toolkit-web-saas-agent-proxy
terraform show -json | jq -r '
  def resources: .. | objects | select(has("resources")) | .resources[];
  [ (.values.root_module? // empty) | resources ]
  | map(select(.mode == "managed" and .type == "vultr_instance"))
  | .[] | "\(.address)\t\(.values.id)"'

# 2. 逐个 ID 现查是否还存在（404 = 孤儿；401/403 是凭据问题，不要当成 404）
curl -sS -o /dev/null -w '%{http_code}\n' \
  -H "Authorization: Bearer ${VULTR_API_KEY}" \
  "https://api.vultr.com/v2/instances/<instance-id>"

# 3. 按 label 反查云上真实存在哪些实例（destroy 假绿的判据来源）
curl -sS -H "Authorization: Bearer ${VULTR_API_KEY}" \
  'https://api.vultr.com/v2/instances?per_page=500' \
  | jq -r '.instances[] | "\(.label)\t\(.id)\t\(.main_ip)"'

# 4. 确认某台实例的备份计划是否已按声明落实
curl -sS -H "Authorization: Bearer ${VULTR_API_KEY}" \
  "https://api.vultr.com/v2/instances/<instance-id>/backup-schedule" | jq .

# 5. 应急：手工剔除孤儿（对账步骤上线后，正常情况下不该再需要这一步）
terraform state pull > /tmp/state-backup.json   # 先留底
terraform state rm module.compute_<host>.vultr_instance.this
```

## Entry Points for Triaging These Symptoms

When `provision` hits `Planning failed` and **every rerun produces the exact same error**, check in this order:

1. Does the error name a specific resource address and ID? Yes → state likely diverged from reality; run verification steps 1 and 2 above.
2. Scroll back to the **last successful `destroy`** and check whether `Resources: N destroyed` had `N = 0`. If `0` → that was a false green and the real resources may live in another workspace.
3. Find the last failed `apply` and check whether `Creation complete` appeared **before** the error. If so → those instances entered state and are the source of the orphans.

## Related PR Index

| Layer | Fix | PR |
|---|---|---|
| Layer 1: creation-time race | Always create instances with `backups=disabled`; apply backup schedules after `apply` | [iac_modules#232](https://github.com/ai-workspace-infra/iac_modules/pull/232) |
| Rendering drift | Per-host `label`/tags prefix from its own declaration; added `hosts_manifest.json` | [iac_modules#232](https://github.com/ai-workspace-infra/iac_modules/pull/232) |
| Layer 2: orphaned state won't self-heal | Check each ID live before `plan` and remove `404` entries | [platform-ops-toolkit#272](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/272) |
| Layer 3: false-green `destroy` | Assert destroy scope by label before `destroy` | [platform-ops-toolkit#272](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/272) |
| Companion | Reconcile backup schedules idempotently after `apply` | [platform-ops-toolkit#272](https://github.com/ai-workspace-infra/platform-ops-toolkit/pull/272) |
| Context | Vultr provider `2.32.0` → `2.21.0` (avoided panic; unrelated to 404 handling) | [iac_modules#231](https://github.com/ai-workspace-infra/iac_modules/pull/231) |

## Remaining Debt

`target_domains=all` in the routing script still maps solely to the `web-saas` declaration — the direct trigger for the 07:37 destroy hitting an empty workspace. Changing that requires rearranging workspace/state layout, carrying far more risk than this fix; the scope assertion now guarantees it **can no longer pass as a false green**, but the underlying semantics (selecting `all` yet processing only one domain) remain unfixed.

## Cross-References

- [`2026-07-31-web-saas-tls-persistence-deadlock.md`](../../cases/runbook/2026-07-31-web-saas-tls-persistence-deadlock.md) — Layer 3 ("operations over the empty set always succeed") is another instance of the same failure class as Layer 2 there and Pitfall #12
- [`docs/resize-instance.md`](../../resize-instance.md) — resize replacement/adoption flow; this case's state reconciliation shares the same state-operation pattern as `adopt-resize-replacement` (reconciliation is subtractive only; adoption requires a human-specified target)
