---
title: "AI Said 'Done'—I Want to See What It Did"
description: 'Explains how to check what an AI actually did, using tool-call records, after it says the work is done.'
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
---

# AI Said 'Done'—I Want to See What It Did

> Status: Outline (evidence pending, not ready for final draft)

![agent-chain](diagrams/gif/agent-chain-xhs.gif)

AI says "done," but what did it actually do? Break down one Codex task: Session, model calls, tool calls, and the final deliverable. Guance Cloud's Agent Monitoring shares the 20K Traces/day quota with APM. Never collect credentials or full prompts—log only tool name, latency, and status.

[TBD: Measured screenshot]: Put a redacted execution chain screenshot of one Codex task here; don't publish without a real screenshot.

Bottom line: Check the execution chain before trusting "done."

Previous: Too many alerts—can AI help filter them? | Next: Spending more tokens doesn't mean getting more done

#indiedev #observability #guancecloud #AI
