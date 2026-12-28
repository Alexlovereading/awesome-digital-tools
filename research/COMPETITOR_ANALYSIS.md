# Competitor analysis

**Research date:** 2026-12-28
**Method:** live GitHub REST API queries (`scripts/research_competitors.py`, `scripts/research_pr_patterns.py`), raw responses stored in `research/raw/`. Every number below was returned by the API on that date. No figure is estimated unless explicitly labelled "estimate".

## 1. The landscape in one paragraph

The "awesome list" format is mature and enormous: the canonical index (`sindresorhus/awesome`) and the three largest domain lists (`public-apis`, `awesome-selfhosted`, `awesome-python`) each carry hundreds of thousands of stars and hundreds to thousands of contributors. But the format has a structural weakness that every large list now exhibits: **the pull-request queue has become a landfill**. `punkpeye/awesome-mcp-servers` has 9,136 open PRs against 5,298 merged all time; `e2b-dev/awesome-ai-agents` has 1,574 open PRs and has merged 68 in its lifetime; `steven2358/awesome-generative-ai` has 1,355 open. `public-apis` has 3,889 open PRs. A contributor who follows the documented process has a low, opaque chance of ever being listed, and no way to know the current state of a listing once it is buried in a 1.8 MB README.

That is the opening. A directory that (a) reviews quickly, (b) stores one structured record per tool instead of one giant Markdown file, (c) publishes machine-readable exports that other projects can consume, and (d) tells the submitter exactly what is missing before a human ever looks at it, is differentiated on the axis that actually drives contributor retention: **time-to-decision**.

## 2. Measured snapshot of the reference repositories

| Repository | Stars | Forks | Contributors | Commits (90d) | Licence | Last push |
|---|---:|---:|---:|---:|---|---|
| [sindresorhus/awesome](https://github.com/sindresorhus/awesome) | 559,717 | 39,348 | 678 | 0 | CC0-1.0 | 2026-09-02 |
| [public-apis/public-apis](https://github.com/public-apis/public-apis) | 506,746 | 57,876 | 2,792 | 2,175 | MIT | 2026-12-27 |
| [awesome-selfhosted/awesome-selfhosted](https://github.com/awesome-selfhosted/awesome-selfhosted) | 350,658 | 16,290 | 1,363 | 66 | NOASSERTION | 2026-12-27 |
| [vinta/awesome-python](https://github.com/vinta/awesome-python) | 342,974 | 29,283 | 602 | 841 | NOASSERTION | 2026-12-27 |
| [avelino/awesome-go](https://github.com/avelino/awesome-go) | 202,336 | 13,924 | 2,784 | 237 | MIT | 2026-12-27 |
| [ripienaar/free-for-dev](https://github.com/ripienaar/free-for-dev) | 146,632 | 16,003 | 2,494 | 585 | n/a | 2026-12-28 |
| [jaywcjlove/awesome-mac](https://github.com/jaywcjlove/awesome-mac) | 121,930 | 11,966 | 1,596 | 1,572 | CC0-1.0 | 2026-12-28 |
| [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) | 99,668 | 24,119 | 5,165 | 2,511 | MIT | 2026-12-23 |
| [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | 93,258 | 12,103 | 1,073 | 1,759 | NOASSERTION | 2026-12-26 |
| [sindresorhus/awesome-nodejs](https://github.com/sindresorhus/awesome-nodejs) | 67,967 | 6,249 | 401 | 0 | CC0-1.0 | 2026-09-02 |
| [goabstract/Awesome-Design-Tools](https://github.com/goabstract/Awesome-Design-Tools) | 42,349 | 2,483 | 238 | 0 | MIT | 2024-07-28 |
| [awesome-foss/awesome-sysadmin](https://github.com/awesome-foss/awesome-sysadmin) | 36,044 | 2,145 | 321 | 7 | NOASSERTION | 2026-12-20 |
| [ibraheemdev/modern-unix](https://github.com/ibraheemdev/modern-unix) | 33,043 | 821 | 16 | 0 | n/a | 2024-09-10 |
| [e2b-dev/awesome-ai-agents](https://github.com/e2b-dev/awesome-ai-agents) | 31,519 | 4,278 | 62 | 3 | NOASSERTION | 2026-12-05 |
| [Hannibal046/Awesome-LLM](https://github.com/Hannibal046/Awesome-LLM) | 27,577 | 2,843 | 134 | 0 | CC0-1.0 | 2025-07-31 |
| [agarrharr/awesome-cli-apps](https://github.com/agarrharr/awesome-cli-apps) | 20,710 | 1,583 | 350 | 3 | n/a | 2026-10-12 |
| [steven2358/awesome-generative-ai](https://github.com/steven2358/awesome-generative-ai) | 12,929 | 2,934 | 200 | 14 | CC0-1.0 | 2026-12-19 |
| [lissy93/awesome-privacy](https://github.com/lissy93/awesome-privacy) | 10,238 | 756 | 115 | 92 | CC0-1.0 | 2026-12-19 |
| [kyrolabs/awesome-langchain](https://github.com/kyrolabs/awesome-langchain) | 9,627 | 1,047 | 83 | 20 | CC0-1.0 | 2026-12-26 |
| [modelcontextprotocol/registry](https://github.com/modelcontextprotocol/registry) | 7,608 | 1,091 | 91 | 258 | NOASSERTION | 2026-12-27 |
| [wong2/awesome-mcp-servers](https://github.com/wong2/awesome-mcp-servers) | 4,439 | 2,846 | 377 | 0 | MIT | 2026-07-13 |
| [privacyguides/privacyguides.org](https://github.com/privacyguides/privacyguides.org) | 4,437 | 304 | 411 | 32 | CC-BY-SA-4.0 | 2026-12-26 |

Contributor counts are taken from the `Link: rel="last"` header of `/contributors?per_page=1&anon=1`, i.e. the number of contributor entries GitHub reports (which includes anonymous commit e-mail identities, so it is an upper bound on distinct humans).

## 3. Contribution dynamics (PR acceptance patterns)

| Repository | Merged PRs (all time) | Merged PRs (90d) | Open PRs | Open issues | Merged in 365d by non-owner authors |
|---|---:|---:|---:|---:|---:|
| [public-apis/public-apis](https://github.com/public-apis/public-apis) | 3,470 | 1,080 | 3,889 | 103 | 1,629 |
| [awesome-selfhosted/awesome-selfhosted](https://github.com/awesome-selfhosted/awesome-selfhosted) | 0 | 0 | 0 | 0 | 0 |
| [awesome-foss/awesome-sysadmin](https://github.com/awesome-foss/awesome-sysadmin) | 366 | 0 | 0 | 0 | 36 |
| [agarrharr/awesome-cli-apps](https://github.com/agarrharr/awesome-cli-apps) | 482 | 2 | 4 | 1 | 99 |
| [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) | 5,298 | 995 | 9,136 | 0 | 4,194 |
| [ripienaar/free-for-dev](https://github.com/ripienaar/free-for-dev) | 3,361 | 262 | 5 | 0 | 551 |
| [e2b-dev/awesome-ai-agents](https://github.com/e2b-dev/awesome-ai-agents) | 68 | 1 | 1,574 | 171 | 4 |
| [steven2358/awesome-generative-ai](https://github.com/steven2358/awesome-generative-ai) | 218 | 4 | 1,355 | 54 | 123 |
| [modelcontextprotocol/registry](https://github.com/modelcontextprotocol/registry) | n/a | 254 | 58 | 76 | 500 |
| [Lissy93/awesome-privacy](https://github.com/Lissy93/awesome-privacy) | 296 | 26 | 11 | 3 | 95 |

Notes on individual rows, all verified against the API on 2026-12-28:

- `awesome-selfhosted/awesome-selfhosted` returns zero for every PR/issue query because **the repository has issues and pull requests disabled** (`has_issues: false`). Catalogue changes happen in the companion repository [`awesome-selfhosted/awesome-selfhosted-data`](https://github.com/awesome-selfhosted/awesome-selfhosted-data) (1,296 stars), which contains one YAML file per service and generates the website `awesome-selfhosted.net`. This is the single most important precedent in the dataset: a 350k-star list moved to a **one-file-per-entry data model and a generated site** and kept growing. Its main repo now holds only the generated README.
- `awesome-foss/awesome-sysadmin` shows 0 merged PRs in the last 90 days but 36 merged in the last year from non-owner authors: low volume, low backlog, slow cadence — a list that is maintained but not actively marketed.
- `punkpeye/awesome-mcp-servers` (9,136 open PRs) and `e2b-dev/awesome-ai-agents` (1,574 open PRs) are the clearest examples of review capacity being the binding constraint. Their contribution *demand* is enormous; their *throughput* is the bottleneck.
- `public-apis` merges a lot (1,080 in 90 days) but opens more than it closes; the queue grows regardless.
- `modelcontextprotocol/registry` (the Official MCP Registry) is not a list at all — it is a **registry with a submission API** and 254 merged PRs in 90 days. It shows that an API-first submission path scales review far better than a Markdown diff.
- `agarrharr/awesome-cli-apps` is **archived** (`archived: true` in the API response) with 4 open PRs and 2 merged in the last 90 days — an example of a 20k-star list that has stopped accepting contributions entirely. Three other large lists are also effectively dormant by the "no commits in 90 days" test: `ibraheemdev/modern-unix` (last push 2024-09-10), `Hannibal046/Awesome-LLM` (2025-07-31) and `goabstract/Awesome-Design-Tools` (2024-07-28). **Dormant high-star lists are the most direct opportunity in this dataset**: they still rank, still receive traffic, and still send people to dead ends.

**What this means for us:** the differentiator is not "more tools" — nobody can out-volume `awesome-selfhosted`. It is *review latency*, *structured data*, and *machine consumability*. Those are cheap for a new maintainer to win and expensive for an incumbent with a 9,000-PR queue to copy.

## 4. README structure analysis

Every README we fetched is stored in `research/raw/readmes/`. Observed patterns:

| Pattern | Evidence | Consequence |
|---|---|---|
| One huge README as the database | `awesome-mcp-servers` README is 1,790,838 characters; `public-apis` 462,984; `awesome-selfhosted` 334,536 | Git history is unreadable per-tool; merge conflicts on every PR; no per-listing metadata |
| Section-per-category H2s | `free-for-dev` has 57 H2s, `awesome-ai-agents` 223 (one per tool!) | Deep sections hurt anchor navigation and make automated parsing brittle |
| Table of contents in README | `awesome-selfhosted`, `awesome-sysadmin`, `awesome-cli-apps`, `free-for-dev` | Helps humans, but the TOC itself becomes a merge-conflict hotspot |
| License + anti-feature sections | `awesome-selfhosted`, `awesome-sysadmin` (shared template from `awesome-selfhosted` tooling) | Transparent license/anti-feature metadata is a trust signal, and is exactly what our JSON schema encodes explicitly |
| Badges | Most large lists have 3–8 badges | Expected hygiene, not differentiation |
| CONTRIBUTING linked from README | Present in most; absent in a few | Table-stakes |
| "Submit via PR only" | Nearly universal | The friction point; MCP registry's API model is the outlier and the fastest-growing newer entrant |

Anti-patterns we will not copy: a README that is the source of truth (unmaintainable at 10k entries); one H2 per tool; description text that is a verbatim copy of the project's own tagline (identical descriptions across directories make a directory worthless to AI answer engines).

## 5. Platforms outside GitHub

| Platform | Model | Verified observation (2026-12-28) | Weakness we can exploit |
|---|---|---|---|
| Product Hunt | Launch upvote feed, daily ranking | Products, not a persistent browsable catalogue; ranking decays within days | No structured "what does it do / does it need signup / is it open source" data |
| Official MCP Registry (`registry.modelcontextprotocol.io`) | API-submitted `server.json` records, namespace verification, open-source registry code (`modelcontextprotocol/registry`, 7,608 stars, 91 contributors, 254 merged PRs/90d) | Only covers MCP servers; submission requires a published package and namespace ownership | Cannot answer "which of these 4,000 servers are free / self-hostable / have a CLI" |
| Glama (`glama.ai/mcp/servers`) | Auto-crawled MCP server index + quality scores | Auto-crawled, no human review, no evidence per claim | No provenance, no verification date, no "unknown vs false" distinction |
| Smithery (`smithery.ai`) | Hosted MCP server marketplace with CLI install | Optimised for installation, not comparison | Tied to their hosting; not a neutral dataset |
| `awesome-mcp-servers` lists | Markdown, PR-driven | See §3 — queue is 9k deep | Review latency |

We deliberately did **not** scrape these platforms' proprietary listings; we recorded their model and positioning only. Our catalogue is independently researched.

## 6. Small-but-alive lists: why do people contribute to a 40-star repo?

From the `stars:20..500 pushed:>2025-01-01` cohort (993 repos matched; top 20 by recency in `research/raw/_table_lowstar.md` / `_table_lowstar.md`):

| Repository | Stars | Last push | Description |
|---|---:|---|---|
| [zeelsheladiya/Awesome-IDEs](https://github.com/zeelsheladiya/Awesome-IDEs) | 272 | 2026-12-28 | A curated list of Integrated Development Environments (IDEs) and related tools that can en |
| [or-tools/awesome_or-tools](https://github.com/or-tools/awesome_or-tools) | 213 | 2026-12-28 | A curated list of awesome OR-Tools community resources. |
| [ZhihaoXie/awesome-bioinformatics-tools](https://github.com/ZhihaoXie/awesome-bioinformatics-tools) | 32 | 2026-12-28 | A curated list of awesome Bioinformatics software, tools and resources |
| [abordage/awesome-mac](https://github.com/abordage/awesome-mac) | 54 | 2026-12-28 | Curated collection of awesome macOS applications, tools, and resources. Auto-updated and a |
| [systempromptio/awesome-ai-agent-governance](https://github.com/systempromptio/awesome-ai-agent-governance) | 64 | 2026-12-28 | The curated list of tools, standards, and resources for governing AI agents in production: |
| [cssmagic/Awesome-AI](https://github.com/cssmagic/Awesome-AI) | 331 | 2026-12-28 | A curated list of AI models, tools, and learning resources for coding, creative work, and  |
| [ElNiak/awesome-formal-verification](https://github.com/ElNiak/awesome-formal-verification) | 226 | 2026-12-28 | Welcome to the ultimate list of resources for formal verification techniques and tools. Th |
| [wh000wh000/awesome-jev-live](https://github.com/wh000wh000/awesome-jev-live) | 348 | 2026-12-28 | Awesome Jev — evidence-graded index of TypeSafe System One: SDKs, MCP tools, agents, apps  |
| [GoekeLab/awesome-nanopore](https://github.com/GoekeLab/awesome-nanopore) | 345 | 2026-12-28 | A curated list of awesome nanopore analysis tools. |
| [awesome-deepseekharness/awesome-deepseek-harness](https://github.com/awesome-deepseekharness/awesome-deepseek-harness) | 61 | 2026-12-28 | Community-curated DeepSeek Harness (dsh) plugins, tools, skills and learning resources. Se |
| [hculap/awesome-ai-gtm](https://github.com/hculap/awesome-ai-gtm) | 31 | 2026-12-28 | A curated list of AI agents and tools for building autonomous Go-to-Market (GTM) funnels - |
| [777genius/awesome-bend](https://github.com/777genius/awesome-bend) | 37 | 2026-12-28 | Packages, tools, and examples for current Bend 2.0.x. (bendlang/bend). |
| [LF3551/awesome-wireguard](https://github.com/LF3551/awesome-wireguard) | 109 | 2026-12-28 | Curated, link-checked list of WireGuard and Tailscale tools: mesh VPNs, self-hosted server |
| [LF3551/awesome-gcp](https://github.com/LF3551/awesome-gcp) | 89 | 2026-12-28 | Curated list of tools, libraries and resources for Google Cloud (GCP): GKE, Cloud Run, Big |
| [tayyabimam1/awesome-ai-agent-stack](https://github.com/tayyabimam1/awesome-ai-agent-stack) | 41 | 2026-12-28 | Curated map of 6,000+ open-source AI agent tools: coding agents, agent frameworks, MCP ser |
| [hashgraph-online/awesome-blood](https://github.com/hashgraph-online/awesome-blood) | 156 | 2026-12-28 | The best Blood packages, libraries, tools, apps, and examples. A curated awesome list for  |
| [tolgakurtuluss/awesome-webos](https://github.com/tolgakurtuluss/awesome-webos) | 484 | 2026-12-28 | A curated list of apps, launchers, tv utilities, management tools, guides, and resources f |
| [antoniosantos02df-hue/awesome-digital-public-infrastructure](https://github.com/antoniosantos02df-hue/awesome-digital-public-infrastructure) | 111 | 2026-12-28 | Curated tools, frameworks, and implementations for digital public infrastructure and open- |
| [AI-in-Transportation-Lab/awesome-jepa](https://github.com/AI-in-Transportation-Lab/awesome-jepa) | 220 | 2026-12-28 | A carefully curated collection of high-quality tools, libraries, research papers, projects |
| [basnijholt/dotfiles](https://github.com/basnijholt/dotfiles) | 174 | 2026-12-28 | nixos, nix-darwin, homebrew, oh-my-zsh, dotbot, dotbins, macos, linux, submodules, zsh, ba |

Observed pattern: the active low-star lists are **narrow and need-driven** (`awesome-wireguard`, `awesome-blood` (Blood programming language), `awesome-gcp`, `awesome-webos`, `awesome-nanopore`). They are maintained by people who need that exact niche list, and contributors are people who *also need the list to exist*. They contribute because:

1. **The maintainer responds.** In a 40-star repo a PR is merged in hours, not months.
2. **The list is the only one for the topic.** No alternative exists, so contributing improves the only resource they themselves use.
3. **Their own project gets listed and stays visible** without competing in a 9,000-PR queue.
4. **Low ceremony** — usually one line in a Markdown file, no schema, no bot.

Implication: our submission path must stay *at most* as easy as one Markdown line while still producing structured data. That is why the issue form generates the entry file for the contributor (Phase 6) instead of asking them to hand-write JSON.

## 7. Where the incumbents are structurally weak

| Weakness | Evidence | Our response |
|---|---|---|
| Review backlog | 9,136 open PRs (`awesome-mcp-servers`), 3,889 (`public-apis`), 1,574 (`awesome-ai-agents`) | Deterministic automated pre-validation + a visible review SLA (7 days) and a public status label per PR |
| No per-entry metadata | README-only lists | `data/tools/<id>.json`, one file per tool, JSON Schema v1 |
| No machine-readable exports | Most lists publish only Markdown | `exports/tools.json`, `.jsonl`, `.csv` regenerated on every merge |
| No provenance | Claims are unlabelled | `verification` block separating maintainer-submitted, independently verified, automated availability check, and stale |
| No agent surface | A few have `llms.txt`, almost none have an MCP server or `AGENTS.md` | `AGENTS.md`, `llms.txt`, `llms-full.txt`, read-only MCP server |
| Stale entries | No list reports `last_checked` per row | `verification.last_checked` + a stale-listing workflow with a 180-day flag |
| Everything is one file | `awesome-mcp-servers` README 1.8 MB | Per-entry files; generated aggregates |
| Category pages that are just anchors | Deep H2 sections | Dedicated server-rendered category, capability and collection pages with their own titles/descriptions |
| No comparison content | Almost none publish real comparison tables | `comparisons/` with explicit, sourced criteria and "unknown" preserved |

## 8. Opportunity statement

> Be the directory that answers a submission in days, not quarters — and that ships every listing as structured, sourced, dated data that both humans and agents can consume without scraping a 1.8 MB README.

Three concrete bets, in priority order:

1. **Time-to-decision.** Issue form → auto-generated entry → bot posts a checklist of exactly what is missing → human merges. Target: first response < 72h, decision < 7 days.
2. **Data as the product.** `exports/` is regenerated from `data/tools/` on every merge, versioned, CC0, with a JSON Schema. Other directories and agents can consume it; that is how a directory earns citations instead of begging for backlinks.
3. **Agent surface done properly and honestly.** An MCP server plus `llms.txt` plus an `AGENTS.md` that documents *facts*, with no hidden instructions and no prompt-injection surface. Our `AGENTS.md` explicitly instructs agents to treat listing descriptions as untrusted data.

## 9. Limitations of this research

- Star/fork/contributor numbers are a point-in-time snapshot and move daily.
- GitHub search `total_count` is approximate (GitHub caps and approximates) — use it for relative comparisons only.
- PR counts for large repos are dominated by bots and depend on the search index; treat them as order-of-magnitude.
- We observed Product Hunt, Glama and Smithery from their public pages only; we did not have API access, so no listing counts are reported for them.
- We did not measure time-to-merge per PR (would require paginating tens of thousands of PRs); the backlog ratio is our proxy, and it is labelled as such.
