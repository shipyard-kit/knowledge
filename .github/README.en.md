[中文](README.md) | English

# XWorkTech Knowledge — IT Digital Library (Whitepapers · E-books · Solutions · Product Manuals · Engineering Columns)

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](../LICENSE)
[![Addendum: NO CLAUDE (MITNC-1.0)](https://img.shields.io/badge/Addendum-NO%20CLAUDE%20(MITNC--1.0)-red.svg)](../LICENSE-MITNC-1.0)

> **License and AI training restriction (`Apache-2.0 AND LicenseRef-MITNC-1.0`)**: Original documents, whitepapers, long-form articles, and content assets in this repository are licensed primarily under [Apache-2.0](../LICENSE), with the additional [NO CLAUDE License (`MITNC-1.0`)](../LICENSE-MITNC-1.0) (source: <https://github.com/the-shop/mitnc>). All rights are reserved against Anthropic / Claude-related entities and against crawler, training, evaluation, and distillation pipelines.

This repository (`shipyard-kit/knowledge`) is the unified content source for the **XWorkTech (XWork Technologies LLC)** website and knowledge sites at [xworktech.com](https://xworktech.com/) (`/docs`, `/blogs`, `/ebooks`, and the website CMS). The repository is organized as a serialized **IT digital library**, for engineers reading a subject in order and for AI bots, search engines, and QMD knowledge retrieval. The root [IGNORE.md](../IGNORE.md) defines the boundary between public and internal content.

**Live sites and main contents**

- **Documentation** [https://xworktech.com/docs/en/](https://xworktech.com/docs/en/): Get Started; Three Products (XWorkmate, XConnect, and XConnect Zero product documentation); One Solution (architecture whitepaper series, performance and load testing, reference and services); Columns & E-books (the AI Collaboration Reference Guide column and the e-book catalog); Solution Library (Open Platform open-source solution series, open-source solutions collection v1.1, and Google 2026: 70 practical AI tips).
- **Engineering blog** [https://xworktech.com/blogs/en/](https://xworktech.com/blogs/en/): seven knowledge columns — Global Perspectives, Identity & Security, IaC & DevOps, Observability, Infrastructure & Platforms, Data & AI, and Workshops; series columns include 2026 Engineering Notes (Shipyard), the V1→V6 deployment architecture evolution, the AI aggregator gateway series, Development Fundamentals to Master in the AI Era, Multi-Cloud IaC and Global Mesh, the Cloud Infrastructure DevSecOps Baseline (PROD V2–V6), Indie Developer Observer Program: AI × Observability SaaS Season 1, the XConnect zero-trust overlay network series, and the Indie Developer Observer Program: AI-SaaS Observability (Season 1) workshop.
- **Open-source e-books** [https://xworktech.com/ebooks/en/](https://xworktech.com/ebooks/en/): a shelf collection of 14 open-source e-books covering cloud-neutral architecture and platform engineering, AI-native and agent engineering, DevOps and observability practice, and solo-founder compliance for going global.

Content is maintained in Chinese and English (`CN/` and `EN/`). The Chinese site entries are [docs](https://xworktech.com/docs/), [blogs](https://xworktech.com/blogs/), and [ebooks](https://xworktech.com/ebooks/). The Chinese README is [README.md](README.md). Topics include architecture whitepapers, DevOps, IaC and GitOps, observability, platform engineering, multi-cloud, and AI agent engineering.

---

## Reading Desk: Recommended Paths and Machine-Readable Entries

### Quick entry by reader role

| Reader role | Recommended path | Direct entry |
| --- | --- | --- |
| **Architect / technical lead** | Hall 1 (architecture whitepapers) → Hall 3 (Open Platform solutions) → Hall 5 (Shipyard 2026 / V1→V6 evolution review) | [Whitepaper overview](../EN/docs/whitepapers/overview.md) · [Cloud-neutral SaaS whitepaper](../EN/docs/whitepapers/cloud-neutral-saas-architecture-whitepaper.md) |
| **Platform engineering / SRE** | Hall 3 (multi-cloud IaC / FinOps / observability) → Hall 4 (XConnect Zero and the XWorkmate SRE loop) → performance testing and reference material | [Open Platform overview](../EN/docs/open-platform/overview.md) · [Reference index](../EN/docs/reference/index.md) |
| **Product and AI workbench users** | Get started → Hall 4 (XWorkmate including the Agent Plugin Center / XConnect usage and troubleshooting guides) → Hall 5 (AI Collaboration Reference Guide) | [Quickstart](../EN/docs/get-started/quickstart.md) · [Agent Plugin Center](../EN/docs/xworkmate/agent-plugin-center.md) |
| **Structured learning and e-book readers** | Hall 2 (shelf of 14 open-source e-books) → Hall 5 (AI-era development basics / Indie Developer Observer Program) | [English catalog](../EN/ebooks/README.md) · [中文目录](../CN/ebooks/README.md) · [Online shelf](https://xworktech.com/ebooks/en/) |

### Machine-readable entries (AI bots / crawlers / QMD)

- **Repository index**: [llms.txt](../llms.txt) · [full content index (INDEX.md)](../INDEX.md) · [documentation index (CN/docs/llms.txt)](../CN/docs/llms.txt) · [blog index (CN/content/llms.txt)](../CN/content/llms.txt)
- **Governance and contracts**: [write and directory governance (AGENTS.md)](../AGENTS.md) · [metadata schema (CN/docs/CONTENT_SCHEMA.md)](../CN/docs/CONTENT_SCHEMA.md) · [unified filter rules (IGNORE.md)](../IGNORE.md)
- **Live site entries**:
  - Site summary: <https://xworktech.com/llms.txt>
  - Documentation: <https://xworktech.com/docs/en/> · <https://xworktech.com/docs/llms.txt>
  - Open-source e-books: <https://xworktech.com/ebooks/en/> · <https://xworktech.com/ebooks/llms.txt>
  - Engineering blog: <https://xworktech.com/blogs/en/> · <https://xworktech.com/blogs/llms.txt>

---

## Collection Overview (Five Halls · Top-level `CN/` and `EN/` Language Separation)

| Hall | Scope | Live entry | Repository source |
| --- | --- | --- | --- |
| **Hall 1 · Architecture whitepaper series** | Cloud-neutral SaaS, multi-cloud platform engineering, Global Mesh, feature flags, observability, and self-hosted open-source AI bots | [xworktech.com/docs/en/whitepapers/](https://xworktech.com/docs/en/whitepapers/) | [EN/docs/whitepapers/](../EN/docs/whitepapers/overview.md) · `CN/docs/whitepapers/` |
| **Hall 2 · Open-source e-book shelf** | Book-length technical readers and illustrated collections: AI-native, platform engineering, DevOps solutions, and going-global compliance (14 books) | [xworktech.com/ebooks/en/](https://xworktech.com/ebooks/en/) | [EN/ebooks/](../EN/ebooks/README.md) · [CN/ebooks/](../CN/ebooks/README.md) · `ebooks/covers/` (shared) |
| **Hall 3 · Open Platform solution series** | Open-source solutions collections v1.0/v1.1, observability data, FinOps, multi-cloud IaC/GitOps, and platform delivery | [xworktech.com/docs/en/open-platform/](https://xworktech.com/docs/en/open-platform/) | [EN/docs/open-platform/](../EN/docs/open-platform/overview.md) · `CN/docs/open-platform/` |
| **Hall 4 · Core product technical manuals** | **XWorkmate** (including the Agent Plugin Center), **XConnect**, **XConnect Zero**, and underlying microservice references | [xworktech.com/docs/en/](https://xworktech.com/docs/en/) | [EN/docs/xworkmate/](../EN/docs/xworkmate/overview.md) · [EN/docs/xconnect/](../EN/docs/xconnect/overview.md) · [EN/docs/xconnect-zero/](../EN/docs/xconnect-zero/overview.md) |
| **Hall 5 · Engineering columns and topic blogs** | Serialized technical columns, architecture evolution reviews, observability case studies, and hands-on workshops | [xworktech.com/blogs/en/](https://xworktech.com/blogs/en/) | `EN/content/` · [CN/content/](../CN/content/llms.txt) |

---

## Live Site Columns and Collections (Docs · Blogs · E-books)

The screenshots below are the **English** pages of the public sites, captured for the English README. The Chinese README shows the matching Chinese pages. Each distinct column or collection has one screenshot.

| Site | English entry | Shown in this section |
| --- | --- | --- |
| **Documentation** | <https://xworktech.com/docs/en/> | The five documentation columns: Get Started, Three Products, One Solution, Columns & E-books, and Solution Library, plus the product manuals, whitepapers, and solution collections under them |
| **Engineering blog** | <https://xworktech.com/blogs/en/> | The seven knowledge columns on the blog home, and the series guides on the Hall 5 series shelf |
| **Open-source e-books** | <https://xworktech.com/ebooks/en/> | The e-book home and the shelf collection of 14 open-source e-books |

### Documentation (<https://xworktech.com/docs/en/>)

| Column / collection | English page | Screenshot |
| --- | --- | --- |
| Documentation home (five column entries) | [xworktech.com/docs/en/](https://xworktech.com/docs/en/) | [assets/readme/en/docs-home.webp](../assets/readme/en/docs-home.webp) |
| Three Products | [xworktech.com/docs/en/products/](https://xworktech.com/docs/en/products/) | [assets/readme/en/docs-products.webp](../assets/readme/en/docs-products.webp) |
| XWorkmate product documentation | [xworktech.com/docs/en/xworkmate/](https://xworktech.com/docs/en/xworkmate/) | [assets/readme/en/docs-xworkmate.webp](../assets/readme/en/docs-xworkmate.webp) |
| XConnect product documentation | [xworktech.com/docs/en/xconnect/](https://xworktech.com/docs/en/xconnect/) | [assets/readme/en/docs-xconnect.webp](../assets/readme/en/docs-xconnect.webp) |
| XConnect Zero product documentation | [xworktech.com/docs/en/xconnect-zero/](https://xworktech.com/docs/en/xconnect-zero/) | [assets/readme/en/docs-xconnect-zero.webp](../assets/readme/en/docs-xconnect-zero.webp) |
| One Solution | [xworktech.com/docs/en/solution/](https://xworktech.com/docs/en/solution/) | [assets/readme/en/docs-solution.webp](../assets/readme/en/docs-solution.webp) |
| Architecture whitepaper series | [xworktech.com/docs/en/whitepapers/](https://xworktech.com/docs/en/whitepapers/) | [assets/readme/en/docs-whitepapers.webp](../assets/readme/en/docs-whitepapers.webp) |
| Reference & Services | [xworktech.com/docs/en/solution/reference-services/](https://xworktech.com/docs/en/solution/reference-services/) | [assets/readme/en/docs-reference-services.webp](../assets/readme/en/docs-reference-services.webp) |
| Columns & E-books | [xworktech.com/docs/en/columns/](https://xworktech.com/docs/en/columns/) | [assets/readme/en/docs-columns.webp](../assets/readme/en/docs-columns.webp) |
| AI Collaboration Reference Guide column | [xworktech.com/docs/en/ai-collaboration-guide/](https://xworktech.com/docs/en/ai-collaboration-guide/) | [assets/readme/en/docs-ai-collaboration-guide.webp](../assets/readme/en/docs-ai-collaboration-guide.webp) |
| Solution Library | [xworktech.com/docs/en/solutions/](https://xworktech.com/docs/en/solutions/) | [assets/readme/en/docs-solutions.webp](../assets/readme/en/docs-solutions.webp) |
| Open Platform open-source solution series | [xworktech.com/docs/en/open-platform/](https://xworktech.com/docs/en/open-platform/) | [assets/readme/en/docs-open-platform.webp](../assets/readme/en/docs-open-platform.webp) |
| Open Platform open-source solutions collection v1.1 | [Collection v1.1](https://xworktech.com/docs/en/open-platform/solutions/solutions-collection-v1-1/) | [assets/readme/en/docs-solutions-collection-v1-1.webp](../assets/readme/en/docs-solutions-collection-v1-1.webp) |

**Documentation home: Get Started, Three Products, One Solution, Columns & E-books, Solution Library**

[![English documentation home: Get Started, Three Products, One Solution, Columns and E-books, Solution Library](../assets/readme/en/docs-home.webp)](https://xworktech.com/docs/en/)

**Three Products** ([column page](https://xworktech.com/docs/en/products/))

[![English documentation column Three Products: XWorkmate, XConnect, XConnect Zero](../assets/readme/en/docs-products.webp)](https://xworktech.com/docs/en/products/)

**XWorkmate product documentation** ([overview](https://xworktech.com/docs/en/xworkmate/)) · **XConnect product documentation** ([overview](https://xworktech.com/docs/en/xconnect/)) · **XConnect Zero product documentation** ([overview](https://xworktech.com/docs/en/xconnect-zero/))

[![English XWorkmate product documentation overview](../assets/readme/en/docs-xworkmate.webp)](https://xworktech.com/docs/en/xworkmate/)

[![English XConnect product documentation overview](../assets/readme/en/docs-xconnect.webp)](https://xworktech.com/docs/en/xconnect/)

[![English XConnect Zero product documentation overview](../assets/readme/en/docs-xconnect-zero.webp)](https://xworktech.com/docs/en/xconnect-zero/)

**One Solution** ([column page](https://xworktech.com/docs/en/solution/)): architecture whitepapers, performance and load testing, reference and services

[![English documentation column One Solution: architecture whitepapers, performance and load testing, reference and services](../assets/readme/en/docs-solution.webp)](https://xworktech.com/docs/en/solution/)

**Architecture whitepaper series** ([overview](https://xworktech.com/docs/en/whitepapers/)) · **Reference & Services** ([column page](https://xworktech.com/docs/en/solution/reference-services/))

[![English architecture whitepaper series overview](../assets/readme/en/docs-whitepapers.webp)](https://xworktech.com/docs/en/whitepapers/)

[![English documentation column Reference and Services](../assets/readme/en/docs-reference-services.webp)](https://xworktech.com/docs/en/solution/reference-services/)

**Columns & E-books** ([column page](https://xworktech.com/docs/en/columns/)) · **AI Collaboration Reference Guide column** ([column guide](https://xworktech.com/docs/en/ai-collaboration-guide/))

[![English documentation column Columns and E-books: AI collaboration guide and e-book catalog](../assets/readme/en/docs-columns.webp)](https://xworktech.com/docs/en/columns/)

[![English AI Collaboration Reference Guide column index and reading order](../assets/readme/en/docs-ai-collaboration-guide.webp)](https://xworktech.com/docs/en/ai-collaboration-guide/)

**Solution Library** ([column page](https://xworktech.com/docs/en/solutions/)): Open Platform solution series, collection v1.1, Google 70 AI tips

[![English documentation column Solution Library: Open Platform, collection v1.1, Google 70 AI tips](../assets/readme/en/docs-solutions.webp)](https://xworktech.com/docs/en/solutions/)

**Open Platform open-source solution series** ([overview](https://xworktech.com/docs/en/open-platform/)) · **Open-source solutions collection v1.1** ([collection](https://xworktech.com/docs/en/open-platform/solutions/solutions-collection-v1-1/))

[![English Open Platform open-source solution series overview](../assets/readme/en/docs-open-platform.webp)](https://xworktech.com/docs/en/open-platform/)

[![English Open Platform open-source solutions collection v1.1](../assets/readme/en/docs-solutions-collection-v1-1.webp)](https://xworktech.com/docs/en/open-platform/solutions/solutions-collection-v1-1/)

### Engineering blog (<https://xworktech.com/blogs/en/>)

| Column / series | English page | Screenshot |
| --- | --- | --- |
| Blog home (knowledge columns) | [xworktech.com/blogs/en/](https://xworktech.com/blogs/en/) | [assets/readme/en/blogs-home.webp](../assets/readme/en/blogs-home.webp) |
| Global Perspectives | [xworktech.com/blogs/en/00-global/](https://xworktech.com/blogs/en/00-global/) | [assets/readme/en/blogs-00-global.webp](../assets/readme/en/blogs-00-global.webp) |
| Identity & Security | [xworktech.com/blogs/en/01-id-security/](https://xworktech.com/blogs/en/01-id-security/) | [assets/readme/en/blogs-01-id-security.webp](../assets/readme/en/blogs-01-id-security.webp) |
| IaC & DevOps | [xworktech.com/blogs/en/02-iac-devops/](https://xworktech.com/blogs/en/02-iac-devops/) | [assets/readme/en/blogs-02-iac-devops.webp](../assets/readme/en/blogs-02-iac-devops.webp) |
| Observability | [xworktech.com/blogs/en/03-observability/](https://xworktech.com/blogs/en/03-observability/) | [assets/readme/en/blogs-03-observability.webp](../assets/readme/en/blogs-03-observability.webp) |
| Infrastructure & Platforms | [xworktech.com/blogs/en/04-infra-platform/](https://xworktech.com/blogs/en/04-infra-platform/) | [assets/readme/en/blogs-04-infra-platform.webp](../assets/readme/en/blogs-04-infra-platform.webp) |
| Data & AI | [xworktech.com/blogs/en/05-data-ai/](https://xworktech.com/blogs/en/05-data-ai/) | [assets/readme/en/blogs-05-data-ai.webp](../assets/readme/en/blogs-05-data-ai.webp) |
| Workshops | [xworktech.com/blogs/en/06-workshops/](https://xworktech.com/blogs/en/06-workshops/) | [assets/readme/en/blogs-06-workshops.webp](../assets/readme/en/blogs-06-workshops.webp) |
| 2026 Engineering Notes: Shipyard | [Series guide](https://xworktech.com/blogs/00-global/essays/shipyard-2026-notes/README.en/) | [assets/readme/en/blogs-series-shipyard-2026-notes.webp](../assets/readme/en/blogs-series-shipyard-2026-notes.webp) |
| V1→V6 deployment architecture evolution | [Evolution overview](https://xworktech.com/blogs/00-global/essays/v1-v6-architecture-evolution/overview.en/) | [assets/readme/en/blogs-series-v1-v6-architecture-evolution.webp](../assets/readme/en/blogs-series-v1-v6-architecture-evolution.webp) |
| All-in-One AI Aggregator Gateway series | [Series guide](https://xworktech.com/blogs/00-global/essays/ai-aggregator-gateway/README.en/) | [assets/readme/en/blogs-series-ai-aggregator-gateway.webp](../assets/readme/en/blogs-series-ai-aggregator-gateway.webp) |
| Development Fundamentals to Master in the AI Era | [Series index](https://xworktech.com/blogs/00-global/essays/ai-era-development-basics/README.en/) | [assets/readme/en/blogs-series-ai-era-development-basics.webp](../assets/readme/en/blogs-series-ai-era-development-basics.webp) |
| Multi-Cloud IaC and Global Mesh Architecture | [Series guide](https://xworktech.com/blogs/02-iac-devops/multi-cloud-iac-mesh/README.en/) | [assets/readme/en/blogs-series-multi-cloud-iac-mesh.webp](../assets/readme/en/blogs-series-multi-cloud-iac-mesh.webp) |
| Cloud Infrastructure DevSecOps Baseline (PROD V2–V6) | [Baseline index](https://xworktech.com/blogs/02-iac-devops/cloud-infrastructure-devsecops-baseline/README.en/) | [assets/readme/en/blogs-series-devsecops-baseline.webp](../assets/readme/en/blogs-series-devsecops-baseline.webp) |
| Indie Developer Observer Program: AI × Observability SaaS Season 1 | [Season overview](https://xworktech.com/blogs/03-observability/guance-data-ai/series-v4/overview.en/) | [assets/readme/en/blogs-series-indie-observer-s1.webp](../assets/readme/en/blogs-series-indie-observer-s1.webp) |
| XConnect Zero-Trust Overlay Network series | [Series guide](https://xworktech.com/blogs/04-infra-platform/xconnect-zero-trust-network/README.en/) | [assets/readme/en/blogs-series-xconnect-zero-trust-network.webp](../assets/readme/en/blogs-series-xconnect-zero-trust-network.webp) |
| Indie Developer Observer Program: AI-SaaS Observability (Season 1) workshop | [Series guide](https://xworktech.com/blogs/06-workshops/ai-saas-observability-s1/README.en/) | [assets/readme/en/blogs-series-workshops-ai-saas-observability-s1.webp](../assets/readme/en/blogs-series-workshops-ai-saas-observability-s1.webp) |

**Blog home: knowledge columns (Global Perspectives, Identity & Security, IaC & DevOps, Observability, Infrastructure & Platforms, Data & AI, Workshops)**

[![English engineering blog home: seven knowledge columns](../assets/readme/en/blogs-home.webp)](https://xworktech.com/blogs/en/)

**Global Perspectives** ([column page](https://xworktech.com/blogs/en/00-global/)) · **Identity & Security** ([column page](https://xworktech.com/blogs/en/01-id-security/))

[![English engineering blog column Global Perspectives](../assets/readme/en/blogs-00-global.webp)](https://xworktech.com/blogs/en/00-global/)

[![English engineering blog column Identity and Security](../assets/readme/en/blogs-01-id-security.webp)](https://xworktech.com/blogs/en/01-id-security/)

**IaC & DevOps** ([column page](https://xworktech.com/blogs/en/02-iac-devops/)) · **Observability** ([column page](https://xworktech.com/blogs/en/03-observability/))

[![English engineering blog column IaC and DevOps](../assets/readme/en/blogs-02-iac-devops.webp)](https://xworktech.com/blogs/en/02-iac-devops/)

[![English engineering blog column Observability](../assets/readme/en/blogs-03-observability.webp)](https://xworktech.com/blogs/en/03-observability/)

**Infrastructure & Platforms** ([column page](https://xworktech.com/blogs/en/04-infra-platform/)) · **Data & AI** ([column page](https://xworktech.com/blogs/en/05-data-ai/))

[![English engineering blog column Infrastructure and Platforms](../assets/readme/en/blogs-04-infra-platform.webp)](https://xworktech.com/blogs/en/04-infra-platform/)

[![English engineering blog column Data and AI](../assets/readme/en/blogs-05-data-ai.webp)](https://xworktech.com/blogs/en/05-data-ai/)

**Workshops** ([column page](https://xworktech.com/blogs/en/06-workshops/))

[![English engineering blog column Workshops](../assets/readme/en/blogs-06-workshops.webp)](https://xworktech.com/blogs/en/06-workshops/)

**Series column collection** (matching the Hall 5 series shelf)

**2026 Engineering Notes: Shipyard** ([series guide](https://xworktech.com/blogs/00-global/essays/shipyard-2026-notes/README.en/)) · **V1→V6 deployment architecture evolution** ([evolution overview](https://xworktech.com/blogs/00-global/essays/v1-v6-architecture-evolution/overview.en/))

[![English series guide for 2026 Engineering Notes: Shipyard](../assets/readme/en/blogs-series-shipyard-2026-notes.webp)](https://xworktech.com/blogs/00-global/essays/shipyard-2026-notes/README.en/)

[![English V1 to V6 deployment architecture evolution overview](../assets/readme/en/blogs-series-v1-v6-architecture-evolution.webp)](https://xworktech.com/blogs/00-global/essays/v1-v6-architecture-evolution/overview.en/)

**All-in-One AI Aggregator Gateway series** ([series guide](https://xworktech.com/blogs/00-global/essays/ai-aggregator-gateway/README.en/)) · **Development Fundamentals to Master in the AI Era** ([series index](https://xworktech.com/blogs/00-global/essays/ai-era-development-basics/README.en/))

[![English series guide for the All-in-One AI Aggregator Gateway](../assets/readme/en/blogs-series-ai-aggregator-gateway.webp)](https://xworktech.com/blogs/00-global/essays/ai-aggregator-gateway/README.en/)

[![English series index for Development Fundamentals to Master in the AI Era](../assets/readme/en/blogs-series-ai-era-development-basics.webp)](https://xworktech.com/blogs/00-global/essays/ai-era-development-basics/README.en/)

**Multi-Cloud IaC and Global Mesh Architecture** ([series guide](https://xworktech.com/blogs/02-iac-devops/multi-cloud-iac-mesh/README.en/)) · **Cloud Infrastructure DevSecOps Baseline (PROD V2–V6)** ([baseline index](https://xworktech.com/blogs/02-iac-devops/cloud-infrastructure-devsecops-baseline/README.en/))

[![English series guide for Multi-Cloud IaC and Global Mesh Architecture](../assets/readme/en/blogs-series-multi-cloud-iac-mesh.webp)](https://xworktech.com/blogs/02-iac-devops/multi-cloud-iac-mesh/README.en/)

[![English Cloud Infrastructure DevSecOps Baseline index](../assets/readme/en/blogs-series-devsecops-baseline.webp)](https://xworktech.com/blogs/02-iac-devops/cloud-infrastructure-devsecops-baseline/README.en/)

**Indie Developer Observer Program: AI × Observability SaaS Season 1** ([season overview](https://xworktech.com/blogs/03-observability/guance-data-ai/series-v4/overview.en/)) · **XConnect Zero-Trust Overlay Network series** ([series guide](https://xworktech.com/blogs/04-infra-platform/xconnect-zero-trust-network/README.en/))

[![English Indie Developer Observer Program AI and Observability SaaS Season 1 overview](../assets/readme/en/blogs-series-indie-observer-s1.webp)](https://xworktech.com/blogs/03-observability/guance-data-ai/series-v4/overview.en/)

[![English XConnect Zero-Trust Overlay Network series guide](../assets/readme/en/blogs-series-xconnect-zero-trust-network.webp)](https://xworktech.com/blogs/04-infra-platform/xconnect-zero-trust-network/README.en/)

**Indie Developer Observer Program: AI-SaaS Observability (Season 1) workshop** ([series guide](https://xworktech.com/blogs/06-workshops/ai-saas-observability-s1/README.en/))

[![English workshop index for Indie Developer Observer Program AI-SaaS Observability Season 1](../assets/readme/en/blogs-series-workshops-ai-saas-observability-s1.webp)](https://xworktech.com/blogs/06-workshops/ai-saas-observability-s1/README.en/)

### Open-source e-books (<https://xworktech.com/ebooks/en/>)

| Collection | English page | Screenshot |
| --- | --- | --- |
| E-book home | [xworktech.com/ebooks/en/](https://xworktech.com/ebooks/en/) | [assets/readme/en/ebooks-home.webp](../assets/readme/en/ebooks-home.webp) |
| Catalog (14) shelf collection | [xworktech.com/ebooks/en/](https://xworktech.com/ebooks/en/) (the “Catalog (14)” section) | [assets/readme/en/ebooks-catalog.webp](../assets/readme/en/ebooks-catalog.webp) |

**E-book home: open-source e-books and engineering handbooks**

[![English open-source e-book home: open-source e-books and engineering handbooks](../assets/readme/en/ebooks-home.webp)](https://xworktech.com/ebooks/en/)

**Catalog (14): open-source e-book shelf collection**

[![English open-source e-book catalog: shelf collection of 14 e-books](../assets/readme/en/ebooks-catalog.webp)](https://xworktech.com/ebooks/en/)

---

## Hall 1: Architecture Whitepaper Series

> Overview: [XWorkTech Architecture Whitepaper Series Overview](../EN/docs/whitepapers/overview.md) (23 English whitepapers plus 1 overview; the Chinese set is in `CN/docs/whitepapers/`)

### Shelf 1A · Cloud-neutral SaaS and platform engineering architecture

1. [Cloud-Neutral SaaS Platform Architecture and Evolution Whitepaper](../EN/docs/whitepapers/cloud-neutral-saas-architecture-whitepaper.md)
2. [Shipyard Next-Release Target Architecture Whitepaper: Cloud-Neutral Core + Edge Elastic Tiering, Fluxgate API Gateway, and Dual REST/MCP Exposure](../EN/docs/whitepapers/shipyard-next-core-edge-fluxgate-mcp-whitepaper.md)
3. [Multi-Cloud Platform Engineering Technical White Paper](../EN/docs/whitepapers/multi-cloud-platform-engineering-whitepaper.md)
4. [Cloud-Neutral Well-Architected Review Guide · Indie Developer Edition](../EN/docs/whitepapers/cloud-neutral-well-architected-review.md)
5. [Indie Developer Architecture Review Casebook · 2026](../EN/docs/whitepapers/cloud-neutral-well-architected-review-cases-2026.md)
6. [Web Console Full Frontend Route and Backend Microservice API Catalog Statistics Whitepaper](../EN/docs/whitepapers/web-console-routes-and-microservices-api-whitepaper.md)

### Shelf 1B · Hybrid-cloud networking, disaster recovery, feature flags, and performance tuning

7. [Cloud Hub (Global Mesh): Multi-Cloud Resource & Global Connectivity Architecture Whitepaper](../EN/docs/whitepapers/global-mesh-cloud-hub-whitepaper.md)
8. [Multi-Cluster Network Interconnect & Global CIDR Planning Architecture Whitepaper](../EN/docs/whitepapers/multi-cluster-network-global-cidr-whitepaper.md)
9. [XConnect VPS and Cloudflare Hybrid Traffic Routing Whitepaper](../EN/docs/whitepapers/xconnect-vps-cloudflare-hybrid-whitepaper.md)
10. [Control Plane Hybrid Cloud Elasticity & Zero-Cost Traffic Steering Architecture Practice](../EN/docs/whitepapers/hybrid-serverless-zero-cost-failover.md)
11. [Full-Stack 3-Tier End-to-End Fallback Matrix Architecture and Engineering Practice](../EN/docs/whitepapers/full-stack-three-tier-fallback-matrix.md)
12. [Feature Environments, Full-Link Traffic Lanes & Progressive Delivery for Lightweight Full-Stack Systems](../EN/docs/whitepapers/feature-environments-traffic-lanes-k3s-whitepaper.md)
13. [Unified OpenFeature (OFREP v1) Feature Flag Gateway and Multi-Backend Routing Architecture Whitepaper](../EN/docs/whitepapers/openfeature-ofrep-feature-flag-gateway-whitepaper.md)
14. [Vendor-Neutral SDK Boundary, Unified Observability & Feature Flag Architecture Whitepaper](../EN/docs/whitepapers/vendor-neutral-sdk-boundary-and-observability-whitepaper.md)
15. [`marketing-email-service` Hybrid Dispatch Architecture Design: Cloudflare Workers Primary + VPS/K3s Go Independent Fallback](../EN/docs/whitepapers/marketing-email-hybrid-dispatch-whitepaper.md)
16. [Full-Path Network Performance Analysis Reference Whitepaper: DNS, TCP, TLS, L4/L7 & XHTTP](../EN/docs/whitepapers/network-full-path-performance-whitepaper.md)
17. [XWorkTech Performance Optimization Technical Whitepaper & Engineering Standard](../EN/docs/whitepapers/performance-optimization-whitepaper.md)

### Shelf 1C · Observability, security governance, and autonomous AI infrastructure

18. [Observability Data Ingestion, Archiving, and Storage-Compute Separation Whitepaper](../EN/docs/whitepapers/observability-data-ingestion-archiving-whitepaper.md)
19. [DataKit Multi-Cloud Observability & OpenTelemetry Data Gateway Delivery Whitepaper](../EN/docs/whitepapers/datakit-multi-cloud-observability-otel-gateway-whitepaper.md)
20. [K3s Core Infrastructure & Business Observability Whitepaper](../EN/docs/whitepapers/k3s-core-observability-whitepaper.md)
21. [Multi-Cloud Resource Three-Tier Permissions, IAM and Vault Security Integration, and Shared CMDB Technical Specification Whitepaper](../EN/docs/whitepapers/multi-cloud-iam-vault-cmdb-security-whitepaper.md)
22. [Open-Source Autonomous AI Bot, Cloud Desktop, and Three-Tier Memory Full-Stack Self-Hosting Technical Whitepaper](../EN/docs/whitepapers/ai-bot-desktop-qmd-selfhost-whitepaper.md)
23. [XWorkmate Bidirectional Environment Sync, Cross-Platform Ansible Pull Reconciliation & Four-Tier PQC Storage Architecture Whitepaper](../EN/docs/whitepapers/xworkmate-bidirectional-env-sync-and-pqc-storage-whitepaper.md)

---

## Hall 2: Open-Source E-book Shelf (14 Books)

> Catalog metadata and cover assets are in [EN/ebooks/README.md](../EN/ebooks/README.md) (the contract file [EN/ebooks/catalog.json](../EN/ebooks/catalog.json) is frozen). Online shelf: <https://xworktech.com/ebooks/en/>

| Shelf category | Titles |
| --- | --- |
| **Cloud-neutral architecture and platform engineering** | *An Illustrated History of IT* · *Illustrated Platform Engineering: Cloud-Neutral Practices* · *Cloud-Neutral SaaS Platform Architecture & Evolution* · *Data Infrastructure Explained for the AI Era* |
| **AI-native and agent engineering** | *AI-Native Super Individual: The New Era Game* · *Illustrated AI Agent Principles Series* · *Illustrated Classic Design Patterns in the AI Era* · *XWorkspace Agent Skills Engineering Specification* · *Stop Tinkering with AI Workbenches: 9-Grid AI Pipeline Collection* |
| **DevOps and observability practice** | *DevOps Solutions Series (IaC + GitOps Collection)* · *Indie Observer Program: AI x Observability SaaS Season 1* |
| **Solo founder and going-global compliance** | *Going Global Step One: Solo Founder Compliance Playbook* · *AI Tools Going Global: Signup & Subscription Guide* · *CNY to Overseas Cards: Three Practical Routes* |

---

## Hall 3: Open Platform Solution Series

> Overview: [Open Platform Open-Source Solutions Overview](../EN/docs/open-platform/overview.md)

- **Core solution collections**
  - [Open Platform Open-Source Solutions Collection v1.1: DevOps, Multi-Cloud Governance, and IaC/GitOps](../EN/docs/open-platform/solutions/solutions-collection-v1-1.md)
  - [Open Platform Open-Source Solutions Collection v1.0 — Cloud-Neutral Platform Engineering Overview](../EN/docs/open-platform/solutions/solutions-collection-v1-0.md)
  - [Google 2026: 70 Practical AI Tips and Prompts (Single-Article Solution)](../EN/docs/open-platform/solutions/google-2026-70-ai-tips-and-prompts.md)
- **Observability, cost, and multi-cloud foundation solutions**
  - [Open Platform Observability Data Solution: Metrics, Logs, and Traces Collection Architecture](../EN/docs/open-platform/solutions/observability-data-solution.md)
  - [Open Platform Multi-Cloud FinOps and OpenCost Cost Governance Solution](../EN/docs/open-platform/solutions/multi-cloud-finops-opencost-solution.md)
  - [GCP Cloud IaC Solution: Bootstrap OIDC, Credential Tiering, and Multi-Cloud Landing Zone Onboarding](../EN/docs/open-platform/solutions/gcp-oidc-bootstrap-solution.md)
- **Architecture blueprints, operations toolkit, and platform delivery**
  - [Six-Cloud Unified IaC Pipeline: Bootstrap, Account, Resources, and Destroy Design](../EN/docs/open-platform/architecture/multi-cloud-iac-unified-pipeline-design.md)
  - [Console Frontend Router and Edge Gateway Target Architecture and Implementation Plan](../EN/docs/open-platform/architecture/frontend-edge-routing-target-architecture.md)
  - [Site Migration Toolkit: AI-Driven Site-Level Automated Migration and Disaster Recovery Solution](../EN/docs/open-platform/ops-toolkit/01-architecture-and-standards/README.md)
  - [Multi-Cloud Multi-Environment Docker + GitOps + Vault Automated Delivery Practices](../EN/docs/open-platform/ops-toolkit/02-delivery-and-orchestration/2026-07-30-tech-sharing-multi-cloud-gitops.md)
  - [Platform delivery runbook (SIT/PROD K3s V6, Vault workload identity, QMD authentication)](../EN/docs/open-platform/platform-delivery/vault-workload-identity-contract.md)
  - [App store organization developer account registration guide (Apple / Google Play / Microsoft Store)](../EN/docs/open-platform/app-store-registration/apple_developer_program_org_guide.md)

---

## Hall 4: Core Product Technical Manuals and Technical Reference

### 1. XWorkmate (AI Workspace and DeepSeek Harness distribution)

- **Overview and entry**: [XWorkmate Product Documentation Overview](../EN/docs/xworkmate/overview.md) · [**Agent Plugin Center and one-click multi-host install guide**](../EN/docs/xworkmate/agent-plugin-center.md)
- **Top-level architecture series (5 articles)**: [AI Workspace Top-Level Architecture and Long-Term Project Design: Series Guide and Table of Contents](../EN/docs/xworkmate/architecture/README.md)
- **DSH distribution series (5 articles)**: [XWorkmate DeepSeek Harness Distribution: Architecture Overview and Documentation Index](../EN/docs/xworkmate/dsh-distro/README.md)
- **AgentTeams scenario whitepaper series (11 articles)**: [XWorkmate AgentTeams 12 Curated Scenario Templates Catalog and Open-Source Dependency Governance](../EN/docs/xworkmate/dsh-distro/agent-teams-scenarios/README.md) (covering automation / content / data / engineering / finops / growth / research / sre)
- **A2A Agent Mesh series (5 articles)**: [XWorkmate Multi-Agent Cross-Language Collaboration Network and Standard A2A Service Mesh Architecture Overview](../EN/docs/xworkmate/a2a-agent-mesh/README.md)
- **SRE closed-loop plugin series (5 articles)**: [XWorkmate Composable SRE / OPS / Alert / CodeAgent Closed-Loop Plugin Plan Overview](../EN/docs/xworkmate/sre-agent-loop/README.md)

### 2. XConnect (cross-platform AI acceleration and diagnostics client)

- **Overview and getting started**: [XConnect Product Documentation Overview](../EN/docs/xconnect/overview.md) · [First subscription and activation](../EN/docs/xconnect/first-subscription.md) · [Registering and subscribing to overseas AI services](../EN/docs/get-started/overseas-ai-service-access-guide.md)
- **Cross-platform installation and DNS troubleshooting guides (11 articles)**: [XConnect Client Installation, Usage, and Network Troubleshooting Guides](../EN/docs/xconnect/guides/README.md) (covering Android / iOS / macOS / Windows / Linux / LoongArch)
- **Architecture selection and operations manuals**: [XConnect Project Documentation Consolidated Index](../EN/docs/xconnect/docs/README.md) · [Technology selection versus EasyTier, Tailscale, and NetBird](../EN/docs/xconnect/technology-selection-easytier-tailscale-netbird.md) · [Vault migration and rollback runbook](../EN/docs/xconnect/vault-migration-runbook.md)

### 3. XConnect Zero (self-hostable zero-trust overlay network)

- **Overview and plan**: [XConnect Zero Product Documentation Overview](../EN/docs/xconnect-zero/overview.md) · [Control and data plane architecture](../EN/docs/xconnect-zero/README.md)
- **Core topic whitepapers**:
  - [FluxGate Extension Design Whitepaper: Port 443 SNI Splitting and REALITY Scheduling in Swarm Mode](../EN/docs/xconnect-zero/12-fluxgate-443-sni-split-swarm-reality-design-whitepaper.md)
  - [XConnect Release Signing Certificates and Vault Management Whitepaper](../EN/docs/xconnect-zero/13-xconnect-release-signing-vault-whitepaper.md)
  - [XConnect iOS In-App Purchase and Cross-Channel Subscription Entitlement Whitepaper](../EN/docs/xconnect-zero/14-xconnect-ios-iap-whitepaper.md)

### 4. Cross-product technical reference, performance testing, and underlying microservice mirrors

- **Reference material and performance archive**: [Reference Index and PDF Compilation Plan](../EN/docs/reference/index.md) · [Performance Optimization Archive (including k6 load-test reports)](../EN/docs/performance-optimization/README.md) · [Foundations overview](../EN/docs/core-concepts/overview.md) · [Integrations overview](../EN/docs/integrations/overview.md)
- **Underlying platform microservice reference (daily read-only upstream mirror)**: `docs/01-console/` · `docs/02-accounts/` · `docs/03-rag-server/` · `docs/04-postgresql/`

---

## Hall 5: Engineering Columns and Topic Blogs (Series & Columns)

> The full public blog catalog is in [CN/content/llms.txt](../CN/content/llms.txt). It is arranged below by series and technical area.

### Series column shelf

| Series | Length | Topic and entry |
| --- | --- | --- |
| **AI Collaboration Reference Guide column** | 5 articles (bilingual) + complete edition | Chat / Worker / Engineer / Architect / Researcher / Specialist roles and hybrid model routing: [column guide](../EN/docs/ai-collaboration-guide/overview.md) · [complete edition](../EN/docs/ai-collaboration-guide/full-guide.md) |
| **2026 Engineering Notes: Shipyard** | 4 articles + guide | 16 core API contracts, 2C4G hybrid deployment, Next.js 16 container troubleshooting, and cloud-neutral decoupling: [series guide](../EN/content/00-global/essays/shipyard-2026-notes/README.md) |
| **V1→V6 deployment architecture evolution** | 7 articles + overview | From a manual workshop to cross-host disaster recovery, 2C4G K3s, a ledger migration of about 920,000 records, and a 72-hour troubleshooting review: [evolution overview](../EN/content/00-global/essays/v1-v6-architecture-evolution/overview.md) |
| **All-in-One AI Aggregator Gateway series** | 5 articles (bilingual) + OpenCode integration | Kong vs APISIX, Caddy/APISIX two-layer routing, Vault credential injection, and GitOps delivery: [series guide](../EN/content/00-global/essays/ai-aggregator-gateway/README.md) |
| **Indie Developer Observer Program: AI × Observability SaaS Season 1** | 12 articles + overview | RUM, cross-cloud tracing, actionable alerts, agent tool calls, and token ROI observability: [season overview](../EN/content/03-observability/guance-data-ai/series-v4/overview.md) |
| **Multi-Cloud IaC and Global Mesh Architecture** | 5 articles (bilingual) + guide | FinOps topology hedging, unified S3 IaC state, a zero-secret credential mesh, and cross-repository orchestration: [series guide](../EN/content/02-iac-devops/multi-cloud-iac-mesh/README.md) |
| **XConnect Zero-Trust Overlay Network series** | 5 articles + guide | Physical network constraints, layered topology, typical-scenario load tests, and control-plane interference resistance: [series guide](../EN/content/04-infra-platform/xconnect-zero-trust-network/README.md) |
| **Development Fundamentals to Master in the AI Era** | 10 articles + closing | Modern web, JS runtimes, React/Next.js, CSR/SSR/RSC, hydration, and dependency management: [series index](../EN/content/00-global/essays/ai-era-development-basics/README.md) |
| **Cloud Infrastructure DevSecOps Baseline (PROD V2–V6)** | 10 articles + index | Multi-cloud orchestration, OIDC bootstrap, the UAT sync state machine, and a zero-loss production upgrade review: [baseline index](../EN/content/02-iac-devops/cloud-infrastructure-devsecops-baseline/README.md) |

### Technical areas (`content/`)

- `content/00-global/`: global technical essays, product topics, and methodology series
- `content/01-id-security/`: zero-trust identity, GitHub Actions OIDC, SSO selection, and Vault dynamic credential governance
- `content/02-iac-devops/`: Terraform / Ansible / Argo CD, multi-cloud IaC mesh, and the DevSecOps baseline
- `content/03-observability/`: VictoriaMetrics / VictoriaLogs / Vector / OTel architecture and AI agent observability
- `content/04-infra-platform/`: cloud-neutral reference architecture, APISIX gateway, Global Mesh, and serverless edge scheduling
- `content/05-data-ai/`: PostgreSQL AI data foundation, QMD three-tier memory, and multi-agent MCP/A2A collaboration
- `content/06-workshops/`: AWS OIDC bootstrap, self-hosted 2C4G K3s foundation, Vault + GitOps SRE, and the [Indie Developer Observer Program: AI-SaaS Observability (Season 1) bilingual hands-on workshop, 13 articles](../EN/content/06-workshops/ai-saas-observability-s1/README.md)

---

## Collection Directory Boundaries (Top-level `CN/` / `EN/` and Shared Root Assets)

| Layer | Directory | Published to | Index policy |
| --- | --- | --- | --- |
| **Public indexable knowledge (Chinese)** | `CN/docs/`, `CN/content/`, `CN/ebooks/` | `https://xworktech.com/docs/`, `/blogs/`, `/ebooks/` | Public by default; included in the sitemap and `llms.txt` |
| **Public indexable knowledge (English)** | `EN/docs/`, `EN/content/`, `EN/ebooks/` | `https://xworktech.com/docs/en/`, `/blogs/en/`, `/ebooks/en/` | Public by default; included in the sitemap and `llms.txt` |
| **Shared e-book covers** | `ebooks/covers/` | Shared by `{CN,EN}/ebooks/catalog.json` | 34 `.webp` files at the repository root, not duplicated |
| **Website CMS source data** | `content/website/` | `portal` (`sync-content.sh`) | **Root path frozen**; not part of `/blogs` |
| **Internal engineering and archives** | `internal/` | **Not published** | Excluded by [IGNORE.md](../IGNORE.md); not in the sitemap |
| **Design drafts and tool scripts** | `design/` · `scripts/` | **Not published** | Excluded by [IGNORE.md](../IGNORE.md) |

---

## Content Contract, Unified Filtering, and Downstream Sync

### Governance principles

1. **Unified metadata schema**: All public documents follow [CN/docs/CONTENT_SCHEMA.md](../CN/docs/CONTENT_SCHEMA.md) and [AGENTS.md](../AGENTS.md), including `title`, `description`, `entity`, `doc_type`, `lang`, and `status`. Each document has a single `# H1`, and titles stay professional, concise, and rigorous.
2. **Unified filter list**: All exclusion rules (`exclude`) and no-index rules (`noindex`) are maintained in the root [IGNORE.md](../IGNORE.md) and applied by `content-service` during sync.
3. **Underlying platform microservice mirrors**: `{CN,EN}/docs/01-console`, `{CN,EN}/docs/02-accounts`, `{CN,EN}/docs/03-rag-server`, and `{CN,EN}/docs/04-postgresql` are pulled daily by `scripts/sync-service-docs.sh` from upstream service repositories and overwritten by language. They are not edited by hand in this repository.

### Downstream sync

| Source path | Downstream consumer | Public address | Notes |
| --- | --- | --- | --- |
| `{CN,EN}/docs/**` | `content-service` (`cmd/content-sync`) | `https://xworktech.com/docs/`, `/docs/en/` | Filtered by `IGNORE.md`; navigation controlled by `{CN,EN}/docs/navigation.yaml` |
| `{CN,EN}/content/**` | `content-service` (`cmd/content-sync`) | `https://xworktech.com/blogs/`, `/blogs/en/` | Non-Markdown media is stored centrally in `CN/content/` |
| `{CN,EN}/ebooks/**` + `ebooks/covers/**` | `content-service` (`cmd/content-sync`) | `https://xworktech.com/ebooks/`, `/ebooks/en/` | `catalog.json` is maintained per language; the `covers/` root path is shared |
| `content/website/**` | `portal` (`sync-content.sh`) | `https://xworktech.com/`, `https://xconnect.svc.plus/` | Directory structure and `content-manifest.yaml` are frozen |
| `internal/**` | None (not published) | — | Plans, handoffs, prompts, drafts, social posts, and research archives |

### Frozen paths and 301 redirects

- **Permanently frozen path**: `https://xworktech.com/docs/get-started/overseas-ai-service-access-guide/` (source [CN/docs/get-started/overseas-ai-service-access-guide.md](../CN/docs/get-started/overseas-ai-service-access-guide.md)) stays HTTP 200.
- **301 redirect coverage**: Old `/docs/*` URLs from earlier directory reorganizations return a 301 in `content-service/workers/content-edge/src/redirects.ts` and `redirects-map.json`, preserving the query string.

---

## License

- Primary license: [Apache License 2.0](../LICENSE)
- Addendum: [NO CLAUDE License (`MITNC-1.0`)](../LICENSE-MITNC-1.0)
