# GitHub discovery strategy

**Research date:** 2026-12-28

## 1. How GitHub search actually ranks repositories

GitHub repository search matches `name`, `description`, `topics` and (for the `in:readme` qualifier) README content. Ranking is a blend of text-match quality and signals such as stars, forks, watchers, recency of push, and topic/tag alignment; exact weights are not published. Practical consequences we can control:

1. **Exact-phrase name match is the strongest lever available to a new repo.** `awesome-digital-tools` is an exact match for the query "awesome digital tools", a phrase that only 108 repositories match at all (measured, `research/KEYWORD_RESEARCH.md` §3).
2. **Description must contain the nouns people search**, in the first 100 characters where GitHub truncates in list views.
3. **Topics are indexed** — max 20, lowercase, hyphenated, and irrelevant topics dilute relevance. We use 20 genuinely applicable ones.
4. **README H1+H2 text contributes** to `in:readme` searches; the first ~200 words are what GitHub's own summary and most third-party indexes pick up.
5. **Recency of push** matters; a scheduled job that only runs when there is real work to do is fine, an empty daily commit is not (and is prohibited by our own rules).

## 2. Configured repository metadata

**Description** (final, 191 chars):

> A curated directory of useful digital tools, open-source software, developer utilities, AI agents, MCP servers, APIs, self-hosted apps, and SaaS products — with machine-readable data for humans and AI agents.

**Topics (20):** `awesome`, `awesome-list`, `digital-tools`, `developer-tools`, `open-source`, `free-tools`, `tool-directory`, `software-directory`, `self-hosted`, `public-apis`, `mcp`, `mcp-servers`, `ai-tools`, `ai-agents`, `agent-tools`, `open-data`, `developer-productivity`, `automation`, `saas`, `web-tools`

All 20 were checked against the candidate list in the brief; `awesome-resources` and `web-tools` — `web-tools` kept because browser-based utilities are a real first-class category. Dropped candidates from the brief: none were dropped for irrelevance except that we swapped `awesome-list` in and kept the count at 20.

## 3. Search queries to track (baseline)

Measured on 2026-12-28 while the repo was private, so "our position" is `not indexed (private)` for all. These are the queries re-measured after launch:

| Query | `total_count` baseline | Our target |
|---|---:|---|
| `awesome digital tools` | 108 | top 5 for the exact phrase |
| `awesome digital tools in:name` | (subset of above) | #1 |
| `digital tools directory` | — | top 10 |
| `awesome tools` | 11,836 | top 30 (unrealistic to lead; used as a relative trend) |
| `awesome ai tools` | 2,596 | top 50 |
| `mcp servers directory` | 198,564 (`mcp servers`) | not targeted head-on |
| `self-hosted software directory` | 19 | top 5 |
| `free online tools developer` | 6,430 | top 20 |
| `public api directory` | 523 | top 20 |
| `agent tools directory` | 419 | top 10 |

**Rule:** we never claim a ranking we have not measured after launch. `analytics/VISIBILITY_REPORT.md` records `not measured (private)` for everything until then.

## 4. README design rules derived from competitor analysis

| Finding | Rule |
|---|---|
| 1.8 MB READMEs are unreadable and unmergeable | README stays under ~40 KB; the catalogue lives in files |
| Keyword-stuffed titles read as spam | H1 ≤ 40 chars, plain-English H2s |
| Directory readers want to *find a tool in 5 seconds* | Category grid + "Recently added" + "Popular filters" above the fold; search box / filter links |
| Contributors want to know how to submit before reading 3,000 lines | "Submit a tool" section at ~60% depth, with a direct link to the issue form |
| Agents need a machine entry point | `AGENTS.md` link + `llms.txt` + `exports/` links in the first screen |
| Stars follow usefulness, not requests | No "star this repo" begging; a "How to help" section with non-star actions |

## 5. Discovery via topics and ecosystem lists

We will *not* spam PRs into other awesome lists. Instead, after launch approval, we prepare one factual submission per relevant list, only where the list's own CONTRIBUTING rules explicitly accept directories (checked per list, see `LAUNCH_CHECKLIST.md` → "External submissions"). Highest-probability targets, judged by their existing scope:

| Target | Why it qualifies | Risk |
|---|---|---|
| `sindresorhus/awesome` (miscellaneous section) | General lists are accepted there | Long queue; needs an established repo |
| `awesome-foss/awesome-sysadmin` | No — scope is sysadmin tooling, not directories | — |
| `punkpeye/awesome-mcp-servers` → not applicable (MCP servers only) | — | — |
| `public-apis/public-apis` → no | APIs only | — |

Honest conclusion: **there is no big "lists of lists" surface that will accept us on day one except `sindresorhus/awesome`'s Miscellaneous section**, and that requires the repo to be established and non-trivial. Our own growth therefore must come from the data being consumed by other projects and from the individual tool pages ranking for "X alternative" queries, not from meta-list placement.

## 6. What we deliberately did not do

- No fake stars, no bought followers, no sockpuppets.
- No automated PRs to other repositories.
- No keyword-spam topics (we did not add `ai`, `startup`, `crypto`, `python`, etc. just for reach).
- No duplicate repository or mirror farm.

## 7. Post-launch measurement procedure

`scripts/measure_visibility.py` (built, runs without the repo being public) calls the GitHub search API for each tracked query with `in:name,description,topics sort:stars` and with `user:Zer-0ne` scope, and records whether `Zer-0ne/awesome-digital-tools` appears and at which rank, plus repo stars/forks/watchers/clones (clones need push access, available to the owner). Output: `analytics/visibility_<date>.json`. Required environment: a token with `repo` scope for private-repo checks, `public_repo`-only is enough after launch.
