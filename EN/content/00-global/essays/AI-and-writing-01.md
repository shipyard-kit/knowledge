---
title: AI and Everyday Life · From Topic Selection to AI-Assisted Writing
description: Almost everyone pauses the first time they use AI as a writing tool—not out of fear of technology or obsession with efficiency, but from a vague sense that when words no longer start purely from a blank page, ownership of expression shifts. Yet what truly stalls most people isn't whether AI writing counts as original...
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/00-global/assets/cover-column.webp
tags:
  - open-platform
  - architecture
---

# AI and Everyday Life · From Topic Selection to AI-Assisted Writing

## Starting a Creative Pipeline

Almost everyone pauses the first time they use AI as a tool—not out of fear of technology or obsession with efficiency, but from a vague sense that when words no longer start purely from a blank page, ownership of expression shifts. Yet what truly stalls most people isn't "does writing with AI count as original?" It's an earlier step: what do I write today, how do I start, and is it worth writing? I'm not a professional writer—I just spend my spare time combining AI tools to organize and share ideas, while letting Tencent's recommendation algorithm pay a little ad revenue in return. In an era when even customer-service calls are AI bots and first-pass article reviews aren't human either, as long as you weave in your own thoughts and polish repeatedly, I consider it original. As for how to produce consistently, I usually start like this:

1. Brainstorm topics with GPT, then organize scattered thoughts into a prompt
2. Use Codex to generate Markdown and commit it to a Git repository as a draft
3. Convert the formatting via https://md.newkit.site/
4. Finally, check for "AI flavor" using https://matrix.tencent.com/ai-detect/ai_gen

Then polish it once more before publishing. The goal of the entire pipeline isn't "letting AI finish the piece for you," but compressing tedious tool operations so your time stays focused on perspective and argument.

---

## Brainstorming Topics with ChatGPT/Codex

Everyday inspiration usually arrives in fragments: a sentence, a scene, a conversation. Open ChatGPT/Codex and let it act like a partner who questions, expands, and narrows down. My approach:

- Give ChatGPT a goal, bound the scope, and ask it to include "counterarguments" for each angle
- Pick the two that excite me most and draft a 3-sentence outline: thesis, example, conclusion
- Organize the prompt and hand it to ChatGPT's Codex service, which outputs Markdown written into the Git repository

The upside is that **AI helps you eliminate "sounds good, can't actually write it" ideas faster**, instead of locking in the final draft for you.

---

## Organizing Markdown Drafts

Once the outline is set, write straight inside a Markdown file in the local repository. Stick to one simple rule: the repository is the single source of truth for content. That brings several benefits:

- Traceable versions: every commit carries context and rolls back cleanly
- Clear collaboration: comments and pull requests revolve around the same text
- Measurable iteration: you can track how a piece evolves from outline to finished draft

Following the existing directory layout, I create a new file under `content/00-global/essays/`, put down the subheadings and key facts first, then fill in paragraph by paragraph. If I call on Codex again mid-draft, I explicitly pass it the existing outline and target audience so it doesn't drift.

---

## Converting Formatting

After finishing the draft, I paste the Markdown into the online formatter https://md.newkit.site/. Why? Simply because the WeChat Official Account editor is painful—a genuine test of a writer's patience where you finish writing only to wrestle with clunky layout controls.

1. Keep heading levels consistent and verify lists, blockquotes, and code blocks render properly.
2. Check whether images or external links need to be localized so they don't break after publishing.
3. Export with the cleanest possible styling—no flashy extras injected.

This step decouples "text content" from "visual layout," so you only have to focus on whether the prose reads smoothly.

---

## Polishing Repeatedly

Next, I drop the formatted text into https://matrix.tencent.com/ai-detect/ai_gen to check its "AI-generated" probability. It's not purely to "pass a detector," but to remind myself:

- If the AI flavor scores high, check whether sentences sound overly smooth and lack human texture.
- Compare before and after edits—add more personal details, timelines, or counterintuitive observations.
- Avoid template-style openings and closings; finish in your own voice.

The sole purpose of checking is to encourage the recommendation algorithm to distribute a bit of traffic. That isn't cheating—the very first gatekeeper you face isn't always a human reader, it's the invisible reader known as the recommendation algorithm.

## Publishing

Before hitting publish, I generally do three things: read the entire piece aloud (if a sentence sounds awkward spoken, it reads stiffly too); cut repetition so every piece carries one core message; verify links and figures have sources, noting them in the repo when needed.

Finally, commit the update to Git with a clear commit message for future searchability. After publishing, whenever feedback or new ideas come in, return to the same file and keep iterating—turning the creative pipeline into a loop rather than a one-shot process.

---

- > **Treat AI as an assistive tool. It cannot experience life for you, and it certainly cannot decide "why you are writing"!**

## AI-Native Engineering Loop

```mermaid
flowchart LR
  Goal["Goal Setting & Architecture Boundaries"] --> Agents["Multi-AI Agent Collaborative Execution"]
  Agents --> Repo["Git Source of Truth & Persistent Knowledge"]
  Repo --> Gate["Automated Build & Acceptance Gates"]
```
