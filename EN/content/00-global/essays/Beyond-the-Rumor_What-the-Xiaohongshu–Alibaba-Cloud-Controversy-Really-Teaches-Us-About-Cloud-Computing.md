---
title: "Cloud Computing Architecture Review: What the \"De-Clouding\" Controversy Reveals About Multi-Cloud Evolution and Provider Boundaries"
description: Recently, a seemingly simple piece of news stirred up quite a ripple in China's cloud computing circle. On one side came claims that "Xiaohongshu, a benchmark Alibaba Cloud customer, has moved off the cloud"; on the other, Alibaba Cloud quickly responded by calling it a "rumor." Viewed on the surface, it looked like a PR skirmish...
entity: open-platform
doc_type: blog
lang: en
status: published
cover: /content/00-global/assets/cover-column.webp
tags:
  - open-platform
  - multi-cloud
  - architecture
---

# Cloud Computing Architecture Review: What the "De-Clouding" Controversy Reveals About Multi-Cloud Evolution and Provider Boundaries

Recently, a seemingly simple piece of news stirred up quite a ripple in China's cloud computing circle. On one side came claims that "Xiaohongshu, a benchmark Alibaba Cloud customer, has moved off the cloud"; on the other, Alibaba Cloud quickly responded by calling it a "rumor." Viewed on the surface, it looked like a PR skirmish against internet chatter. Pull the camera back a bit, however, and you realize:

> **This is actually a discussion about "how cloud services should be used in the first place."**

---

## Behind the Dispute: Xiaohongshu Really Is a Major Alibaba Cloud Customer

Let's get one fact straight first: Xiaohongshu has long been one of Alibaba Cloud's major customers. Whether in user ingress, CDN, elastic compute, or business systems, the two have collaborated deeply. That is neither a secret nor something worth denying. Precisely because of this, the phrase "leaving the cloud" sounded especially jarring. After all, public news has documented Xiaohongshu—with hundreds of millions of monthly active users—migrating roughly 500 PB of data-lake storage onto Alibaba Cloud, plus supporting compute resources. We have no access to the commercial contract numbers, yet a conservative estimate for full public-cloud annual spend at that scale runs around RMB 800 million to 1 billion. Anywhere in the market, that is a marquee account.

---

## The Heart of the Controversy Isn't "On-Cloud vs. Off-Cloud"

Boiling the question down to one line—**Did Xiaohongshu stop using Alibaba Cloud?**—creates a false premise. There is only one engineering question truly worth debating:

- For a business with tens of millions of DAU, dominated by images and video, and driven by heavy recommendation algorithms,  
- Is it still suitable to run 100% of workloads long-term and steadily on the public cloud?

Inside the industry, consensus has actually converged strongly: no. Notice what this conclusion is—and is not:

- It is not aimed at Alibaba Cloud
- It is not aimed at any specific cloud provider
- It is dictated jointly by **scale, workload shape, and economics**

The core advantage of cloud computing comes down to one word: **elasticity**. The defining characteristic of a content platform comes down to two words: **sustained heaviness**. When "elastic" collides with "sustained," the cloud begins shifting from an "advantage" into a "cost."

---

## What Makes Xiaohongshu Truly "Bold" Isn't Leaving the Cloud—It's Never Being Locked In

Many observers miss a crucial piece of context: **not every company has earned the right to even debate whether to leave the cloud.**

Most companies never had a "choice" in the first place. Earlier on, they became deeply welded into a single cloud vendor's technical stack—databases, message queues, monitoring, scheduling, and operations all tied to proprietary managed services. Over the years, Xiaohongshu made several key architectural moves right.

---

### 1️⃣ Full Containerization + Kubernetes: Turning "the Cloud" Into a Replaceable Foundation

Xiaohongshu is a heavy user of Kubernetes in China. A vast share of core services runs in containers, with scheduling, deployment, and scaling built around the K8s ecosystem.

> **Application ≠ a cloud provider's VMs / PaaS services**

The same business system can run on Alibaba Cloud ECS, on bare metal inside self-built IDCs, or migrate to another cloud provider. From the application layer's perspective, differences in underlying infrastructure are flattened as much as possible.

### 2️⃣ Embracing Open-Source Middleware Instead of Getting Hooked on Managed Services

At the database and middleware layer, Xiaohongshu has long favored:

- Self-managed MySQL clusters;
- Self-managed MongoDB;
- Self-managed Redis;
- Deep customization and tuning atop open-source foundations

rather than handing its core data lifeline completely over to one vendor's closed managed services. The direct consequences are:

- Migration **does not require rewriting business logic**;
- Effort focuses primarily on **data sync, networking, and scheduling**;
- Technical risk is **assessable, drillable, and reversible**.

That is precisely why Xiaohongshu actually holds the leverage to "discuss architectural choices."

---

## Why "All-In Cloud" Actually Becomes Less Stable at This Stage

A common non-technical misconception goes:

> "The cloud is always more reliable than self-hosting."

Once scale arrives, reality flips. The biggest threat to reliability is no longer a single server dying—it is:

- Region-wide outages;
- Cloud control-plane anomalies;
- Network jitter and cascading amplification;
- Being forced to accept the vendor's change cadence.

For a content platform, Feed, Recommendations, and Search are the lifeline. Any single cloud vendor naturally constitutes a "potential single point of failure." At that level of system complexity, a technical choice stops being a matter of relationship preference and becomes a serious engineering decision.

---

## The Industry Sorted Itself Into Categories Long Ago

Set emotion aside and look strictly at industry facts—the trajectory is remarkably consistent:

| Company Type | Mainstream Architecture Choice |
|---|---|
| Startups / DAU < 1M | Almost entirely public cloud |
| Mid-sized internet companies | Cloud-primary |
| Major content + algorithm platforms | Deep hybrid cloud |
| Hyper-scale giants | Self-hosted primary + cloud supplement |

Xiaohongshu unmistakably sits in the third tier. This isn't "abandoning the cloud"—it is the **inevitable evolution** of maturity. Gradually returning to a **controllable, predictable, cost-optimal** hybrid architecture is just as inevitable.

> What gets debunked is the emotional headline—not the architectural evolution itself.

---

## One Final "Engineering Truth Table"

| Scenario | Recommendation |
|---|---|
| Traffic spikes / bursts | Cloud |
| Dev / Test | Cloud |
| CDN / edge ingress | Cloud |
| Core recommendation compute | Self-hosted / Hybrid |
| Massive content storage | Self-hosted |
| Sustained 24×7 heavy load | Self-hosted |
| Global market experiments | Cloud |
| Extremely cost-sensitive | Self-hosted |

---

## Conclusion: Cloud Isn't a Religion—It's a Tool and a Service

What is genuinely worth remembering from the "Xiaohongshu de-clouding" debate isn't who won the PR cycle. It is an increasingly clear industry consensus:

> **The cloud is not the destination; it is leverage.**

Truly mature companies always combine both:

- The elasticity of the cloud
- The determinism of self-hosting

This is neither anti-cloud nor blindly pro-cloud—it moves toward the place more and more organizations eventually reach: choosing open source and neutrality. **Once technical conversations return to engineering common sense, many "controversies" simply evaporate.**

## Observability Closed-Loop Flow

```mermaid
flowchart LR
  App["Business Services & AI Agents"] --> Pipe["OTel / Vector Collection & Cleansing Pipeline"]
  Pipe --> Store["Unified Metrics / Logs / Traces Storage"]
  Store --> View["Aligned Dashboards & Actionable Alerts"]
  Store --> MCP["Read-Only Observability Evidence & Continuous Retrospectives"]
```
