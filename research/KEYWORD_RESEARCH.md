# Keyword and search-intent research

**Research date:** 2026-12-28
**Data sources actually used:**
1. Google Autocomplete (`suggestqueries.google.com/complete/search?client=firefox&hl=en`) — 56 seed queries, 246 returned suggestions, raw in `research/raw/google_autocomplete.json`.
2. GitHub Search API `total_count` for 10 repository queries — raw in `research/raw/github_repos_*.json`.
3. Direct reading of competitor READMEs and headings (`research/raw/readmes/`).

**Explicit limitation:** no keyword-volume API (Ahrefs / Semrush / DataForSEO) was available at build time. **We therefore report no search-volume numbers.** Autocomplete presence is used only as a *demand-exists* signal (Google would not suggest a phrase nobody types), and GitHub `total_count` as a *supply* signal (how many repos already target the phrase). Anything below is labelled as observation, not volume.

## 1. What people actually type (autocomplete evidence)

| Seed | Representative suggestions returned | Reading |
|---|---|---|
| `open source alternatives` | "open source alternatives to popular software", "open source alternatives list", "open source alternatives to claude code", "open source alternatives to wispr flow", "best open source vscode alternative" | **Highest-value cluster.** Strong "X alternative" entity intent, including brand-new 2025–26 products (claude code, wispr flow). Requires per-entity comparison pages. |
| `free online tools` | "best free online tools", "best free online tools website", "best free web tools", "best free online tools for students" | Broad, browser-tool intent. Best served by `/tools/free/` and per-task pages ("free PDF tools without signup"). |
| `open source postman alternative` | "open source postman alternative", "…github", "…reddit", "…linux", "free open source postman alternative" | **A single high-intent comparison keyword** with explicit GitHub/Reddit/Linux modifiers — our postman-alternatives comparison is the target page. |
| `mcp server directory` | "mcp server directory github", "mcp server list", "mcp server list for claude code", "mcp server list for developers", "mcp server list in vscode" | MCP intent is client-specific (claude code, vscode, cursor). Pages should be organised by *client compatibility*, not just by category. |
| `image metadata remover` | "…online", "…free", "…online free", "…github", "can you remove metadata from a photo", "how to remove metadata from picture" | Task-level utility intent → a "privacy-first image tools" collection plus an exact-match tool page (ExifCleaner / Metadata Cleaner etc.). |
| `self hosted software` | "self hosted software list", "self hosted software linux server", "self hosted accounting software", "self hosted forum software", "self hosted vs hosted", "self hosted alternatives" | Established cluster owned by awesome-selfhosted; we compete only on *filtered* views (self-hosted + no account + MCP/API), not on the head term. |
| `ai tools directory` | "ai tools directory website", "ai tools directory github", "ai tools directory submit", "ai tools directory 2026" | Crowded, low differentiation, and "submit" intent means low-quality inbound. We do not target the head term. |
| `free pdf tools` | "free pdf tools online", "free pdf tools for windows", "free pdf tools github", "free pdf tools website" | Platform-modifier intent (windows/mac/online). Good for a filtered collection page. |
| `developer tools directory` | "developer tools directory", "developer tools list", "developer tools examples" | Low volume signal (few long-tail variants) — not a priority. |
| `awesome digital tools` | "best digital tools for teaching and learning", "best digital tools for teachers", "cool digital tools", "best digital tools for students" | **Important negative finding.** On Google, "digital tools" is dominated by *education* intent. "Awesome" adds nothing. So the project name is a GitHub/developer-facing brand, not a Google head-term play. Do not target it on the website; target the task and alternative phrases instead. |

## 2. Intent clusters we will build for (ranked)

| # | Cluster | Example query | Target page | Competition | Why we can win |
|---|---|---|---|---|---|
| 1 | Open-source alternative to X | "open source postman alternative" | `comparisons/open-source-postman-alternatives.md` → website | Medium (few directories publish real comparison tables) | Sourced comparison table + verified pricing/licence dates |
| 2 | Free tool, no signup | "free pdf tools no signup", "image metadata remover online free" | filtered collection + tool pages | High volume, low quality | We *encode* `no_signup`, `pricing.model`, `privacy.account_required` as fields, so the filtered page is accurate by construction |
| 3 | MCP / agent tooling | "mcp server list for claude code" | `categories/mcp-servers.md`, `collections/mcp-servers-for-developers.md` | Very high (punkpeye, registry, Glama) | Our edge is metadata (free/self-hosted/CLI/API) + an MCP server that queries the catalogue |
| 4 | Platform-specific utility | "free pdf tools for windows", "…for mac" | tool page with `supported_platforms` | Medium | `supported_platforms` is a structured field, so platform pages are generated from facts |
| 5 | Self-hosted + privacy | "self hosted alternatives", "privacy friendly image tools" | `collections/privacy-first-tools.md` | High | Filter on `privacy.local_processing` / `self_hosted` |
| 6 | "best X for Y" roundups | "best free online tools for students" | collections | High | Only where we can research it honestly; otherwise skip |

## 3. GitHub search supply (what already exists)

| GitHub search query | Total repositories matched | Top result (stars) |
|---|---:|---|
| `awesome digital tools` | 108 | [ivbeg/awesome-forensicstools](https://github.com/ivbeg/awesome-forensicstools) (569) |
| `awesome tools in:name,description` | 11,836 | [vinta/awesome-python](https://github.com/vinta/awesome-python) (342,975) |
| `tool directory in:name,description` | 15,988 | [OJ/gobuster](https://github.com/OJ/gobuster) (14,453) |
| `developer tools list in:name,description` | 954 | [bradtraversy/design-resources-for-developers](https://github.com/bradtraversy/design-resources-for-developers) (67,673) |
| `awesome ai tools in:name,description` | 2,596 | [fighting41love/funNLP](https://github.com/fighting41love/funNLP) (85,281) |
| `mcp servers in:name,description` | 198,564 | [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) (99,668) |
| `free online tools in:name,description` | 6,430 | [jeecgboot/jimureport](https://github.com/jeecgboot/jimureport) (8,672) |
| `self-hosted software directory in:name,description` | 19 | [BEKO2210/european-alternatives.eu-free-open-source](https://github.com/BEKO2210/european-alternatives.eu-free-open-source) (63) |
| `public api directory in:name,description` | 523 | [Sfedfcv/redesigned-pancake](https://github.com/Sfedfcv/redesigned-pancake) (291) |
| `agent tools directory in:name,description` | 419 | [0xNyk/awesome-hermes-agent](https://github.com/0xNyk/awesome-hermes-agent) (6,201) |

Reading:
- `awesome digital tools` → **108 repos** total and the top result is a *digital forensics* list (569 stars), not a general directory. The exact phrase is essentially unclaimed on GitHub. That is a discoverability gift: a well-optimised repo can plausibly own this query with a fraction of the effort needed for "awesome tools" (11,836 repos).
- `self-hosted software directory` → only 19 repos. Small, uncontested.
- `awesome ai tools` → 2,596; `mcp servers` → 198,564. Do not fight head-on; be discoverable via the filters instead.

## 4. Keyword-to-surface map

| Surface | Primary phrases |
|---|---|
| Repo name | `awesome-digital-tools` (exact-match for GitHub search) |
| Repo description (≤350 chars) | "curated directory", "digital tools", "open-source software", "developer utilities", "AI agents", "MCP servers", "APIs", "self-hosted apps", "SaaS" |
| Topics (max 20) | `awesome`, `awesome-list`, `digital-tools`, `developer-tools`, `open-source`, `free-tools`, `tool-directory`, `self-hosted`, `public-apis`, `mcp`, `mcp-servers`, `ai-agents`, `ai-tools`, `agent-tools`, `software-directory`, `open-data`, `developer-productivity`, `automation`, `saas`, `awesome-resources` |
| README H1/H2 | "Awesome Digital Tools", "Browse by category", "Free tools", "Open-source", "Self-hosted", "MCP servers", "For AI agents", "How to submit a tool" |
| Website `<title>` | `<Tool> — <category> tool | Awesome Digital Tools` (unique per page) |
| Website meta description | Factual, per-page, includes "free"/"open source"/"self-hosted" only when the page actually is that |
| Collection pages | "…without signup", "…alternatives", "…for developers", "…for macOS/Linux/Windows" |

## 5. What we will NOT do

- No doorway pages per city/state/language.
- No page for a category with fewer than 3 listings (thin content).
- No keyword-stuffed title tags; no "best" claims without a stated, documented criterion.
- No invented search-volume figures in any report.

## 6. Measurement plan

`analytics/KEYWORDS.json` holds the tracked query list with the GitHub `total_count` baseline and our planned target URL. Because the repo is private, **no ranking measurement can exist yet**; the baseline records only supply-side numbers. After launch, `scripts/measure_visibility.py` re-runs the same queries against the GitHub API and appends to `analytics/`, giving a real time series.
