---
title: "Users Say It's Laggy—Where Is the AI-Written Page Slow?"
description: 'Explains how to locate performance problems in an AI-generated page from real user experience and traces when users say it feels slow.'
entity: open-platform
doc_type: blog
lang: en
status: published
tags:
  - open-platform
  - observability
---

# Users Say It's Laggy—Where Is the AI-Written Page Slow?

> Status: Outline (evidence pending, not ready for final draft)

![ux-before-cpu](diagrams/gif/ux-before-cpu-xhs.gif)

Users say it's laggy, yet CPU is idle. Where is the AI-written page actually slow? Start in the browser: page load, slow assets, JS errors—then follow `trace_id` to the backend. Free tier allows 5,000 PVs/day; enable only in UAT. Masking runs in the SDK—the platform won't redact for you.

[TBD: Measured screenshot]: Put a redacted RUM screenshot of one real slow page in UAT here; don't publish without a real screenshot.

Bottom line: Check UX first, then backend, and CPU last.

Previous: Migrating dashboards—the hardest part is matching query semantics | Next: Where did one login request actually go?

#indiedev #observability #guancecloud #AI
