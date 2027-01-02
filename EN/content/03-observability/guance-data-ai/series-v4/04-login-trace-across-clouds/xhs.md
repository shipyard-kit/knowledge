---
title: "Where Did One Login Request Actually Go? 🧭"
description: "One failed UAT login: check Workers logs first, then Cloud Run, then Supabase. None share a request ID, so you're stuck aligning timestamps. Supabase Free has no Log Drain and retains logs for 1 day—by tomorrow the evidence is incomplete."
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
---

# Where Did One Login Request Actually Go? 🧭

![evidence-chain](diagrams/gif/evidence-chain-xhs.gif)

## P1 Postmortem 🔍
One failed UAT login: check Workers logs first, then Cloud Run, then Supabase. None share a request ID, so you're stuck aligning timestamps. Supabase Free has no Log Drain and retains logs for 1 day—by tomorrow the evidence is incomplete.

## P2 Root Cause 💡
One request crossed three clouds with no thread connecting it. Trace length depends on whether every hop forwards W3C trace context—break one hop, break the chain.

## P3 How to Connect It 🔗
AI drafts the OTel SDK config and Collector exporter declaration, human reviews PR; Playbook deploys the exporter pointing to DataKit, toggle off by default, write token injected by Vault. DataKit recommends gRPC; HTTP only accepts protobuf. Standardize `env`, `service`, `route`, `revision`, `release_tag`, and `trace_id`.

## P4 Honest Blind Spots 🙈
Whether Workers forwards trace context [TBD: Measured]; Supabase internals aren't visible—only app-side DB call latency. Anything unlinked gets labeled "blind spot."

## P5 Who It's For 🙋
Indie devs whose requests cross multiple managed platforms and who juggle several consoles to debug. If you need managed DB execution plans, Supabase Free can't give you that.

[TBD: Measured screenshot]: Put a redacted Trace waterfall of one real login request here; don't publish without a real screenshot.

Bottom line: Traces are wired together, not bought—every hop has to pass the context along.

Previous: Users say it's laggy—which part of the AI-written page is slow? | Next: Too many alerts—can AI help filter them?

#observability #Trace #guancecloud #Cloudflare #indiedev
