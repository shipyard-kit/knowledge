# Skill: content-taxonomy

在 `shipyard-kit/knowledge` 新增或修改 docs、blogs、ebooks 时使用。目标是让后续 Agent 按同一套目录、双语和分类约束写入，并由 Pull Request 检查兜底。

词表只维护一份：[vocabulary.yaml](vocabulary.yaml)。标签现状与优化依据见 [analysis-report.md](analysis-report.md)。检查脚本是 [scripts/check_content_taxonomy.py](../../../scripts/check_content_taxonomy.py)。仓库总规范是根目录 [AGENTS.md](../../../AGENTS.md)。

本 skill 不授权移动已发布文章、不授权改公开 URL，也不授权批量重写历史标签。

## 写入前

1. 读根目录 `AGENTS.md` 的目录边界、只读目录和 URL 规则。
2. 读 `vocabulary.yaml`，确认产品、专栏、技术领域和内容形态。
3. 判断内容属于 docs、blogs 还是 ebooks，再选已有目录。不能判定时停止写入，不要新建一级目录。

## 目录

中文在 `CN/`，英文在 `EN/`。

| 站点 | 源目录 | 公开地址 |
| --- | --- | --- |
| docs | `CN/docs/`、`EN/docs/` | `https://xworktech.com/docs/`、`https://xworktech.com/docs/en/` |
| blogs | `CN/content/`、`EN/content/` | `https://xworktech.com/blogs/`、`https://xworktech.com/blogs/en/` |
| ebooks | `CN/ebooks/`、`EN/ebooks/`，封面在 `ebooks/covers/` | `https://xworktech.com/ebooks/`、`https://xworktech.com/ebooks/en/` |

docs 只能放进 `vocabulary.yaml` 的 `docs_top_level`。不要新建 `docs/` 一级目录，也不要新建 `products/`、`solution/`、`columns/`、`solutions/` 这类侧边栏分组目录。

`01-console`、`02-accounts`、`03-rag-server`、`04-postgresql` 是只读镜像，不要在这里手工改内容。

blogs 只能放进这八个专栏目录：

| 目录 | 中文专栏 | 英文专栏 |
| --- | --- | --- |
| `00-global` | 全局观察 | Global Perspectives |
| `01-id-security` | 身份与安全 | Identity & Security |
| `02-iac-devops` | IaC 与 DevOps | IaC & DevOps |
| `03-observability` | 可观测性 | Observability |
| `04-infra-platform` | 基础设施与平台 | Infrastructure & Platforms |
| `05-data-ai` | 数据与 AI | Data & AI |
| `06-workshops` | 工作坊 | Workshops |
| `07-product-updates` | 产品动态 | Product Updates |

目录决定主专栏。文章还要出现在另一个专栏时，写 `categories`，不要移动文件。中文文件的 `categories` 用中文专栏名，英文文件用英文专栏名。目前已有的额外归类是「工作坊」/ `Workshop` 和「产品动态」/ `Product Updates`。

ebooks 的书稿在 `shipyard-kit/ebooks`。本仓库只维护 `catalog.json`、目录说明和共享封面。`catalog.json` 契约冻结，不要为了加标签去改它。中英文目录里的 `slug` 必须一致。

## 双语

1. 同一篇内容的中英文使用相同的相对路径。
2. `lang` 在 `CN/` 下为 `zh`，在 `EN/` 下为 `en`。
3. 标签使用同一套英文小写 slug，不要给中文文章写中文标签。
4. 两边都存在时，`tags` 必须相同。
5. 只改一种语言时，在 PR 里说明另一种语言是否需要跟进。

## 标签

标签只表达主题，分成三类。专栏归属用目录和 `categories`，不要再用标签重复专栏。

产品或服务：

`xworkmate`、`xconnect`、`xconnect-zero`、`open-platform`、`ai-workspace`、`fluxgate`

技术领域：

`architecture`、`gitops`、`observability`、`security`、`zero-trust`、`networking`、`multi-cloud`、`cloud-neutral`、`cloudflare`、`k3s`、`vault`、`postgresql`、`mcp`、`agent-teams`、`ai-agents`、`ai-gateway`、`ai-collaboration`、`deepseek-harness`、`sre`、`finops`、`performance`、`operations`

内容形态：

`workshop`、`whitepaper`、`runbook`

每篇建议 2 到 4 个标签：通常 1 个产品或服务，加 1 到 3 个技术领域；内容形态最多 1 个。上限 5 个。

`xconnect` 和 `xconnect-zero` 是不同产品，不要合并。

不要新写入这些历史标签：`docs`、`website`、`release`、`indie-dev`、`ai-saas-observability`。旧文件里已经有的可以保留，除非这次就是在整理该文件的标签。

## 提交前

```bash
python3 scripts/check_content_taxonomy.py --base origin/main
```

检查只针对本次相对基线改动的文件。失败时先改内容，再提交。不要为了通过检查而移动目录或改 URL。
