---
title: "AI Didn't Crash—It's Just Spinning in Circles"
description: 'Explains how to use observability data to locate a task loop when an agent has not crashed but keeps spinning in place.'
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
---

# AI Didn't Crash—It's Just Spinning in Circles

> Status: Outline (evidence pending, not ready for final draft)

![loop-detect](diagrams/gif/loop-detect-xhs.gif)

AI didn't crash, yet it's spinning in place. Watch repeated tool calls and retry counts in the same Session to catch loops. Don't group alerts by `session`—high cardinality will auto-pause the monitor. Never collect credentials or full prompts.

[TBD: Measured screenshot]: Agent Monitoring retry-field docs (verify); place redacted screenshot here—don't publish without a real screenshot.

Bottom line: No errors doesn't mean forward progress.

Previous: Spending more tokens doesn't mean getting more done | Next: AI finished coding—how do you confirm nothing regressed?

#indiedev #observability #guancecloud #AI
