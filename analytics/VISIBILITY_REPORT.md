# Visibility report

**Report date:** 2026-12-28 · **Phase:** private bootstrap, pre-launch
**This report contains no achieved rankings, because none have been measured.**

## Summary

| Area | Status | Evidence |
|---|---|---|
| GitHub metrics | **measured 2026-12-28**: 0 stars, 0 forks, 0 watchers, 0 views, 0 clones (private, no traffic yet) | `analytics/visibility_2026-12-28.json` |
| GitHub search position | **measured, authenticated owner view only**: `awesome digital tools` #75/108, `awesome digital tools in:name` #4/8. Not what a public searcher sees — the repo is private | same file |
| Competitor metrics | measured: 23 repos, stars/forks/contributors/PR backlogs | `research/COMPETITIVE_MATRIX.csv` |
| Website metrics | **not applicable** — site is built locally, not deployed | `website/` exists; `pages.yml` refuses to run until the repo is public |
| AI citations (120 prompts) | **not measured** — every prompt is recorded as `null` with a reason | `analytics/AI_BENCHMARK_PROMPTS.json` |
| Contributor metrics | **not applicable** — no public submissions yet | issue forms ready |

## What was actually measured

See `analytics/BASELINE.md` §1. In short: 204 listings (113 verified after pass 3, 91 maintainer-submitted), 94
categories, 63 category pages, 294 site pages, 128 tests passing, 23 competitor repositories measured
with real star/fork/contributor numbers on 2026-12-28.

## Competitor position (measured, for context)

| Repository | Stars | Contributors | Open PRs | Merged PRs (90d) |
|---|---:|---:|---:|---:|
| sindresorhus/awesome | 559,717 | 678 | n/a | n/a |
| public-apis/public-apis | 506,746 | 2,792 | 3,889 | 1,080 |
| awesome-selfhosted/awesome-selfhosted | 350,658 | 1,363 | issues disabled | 0 (moved to a data repo) |
| punkpeye/awesome-mcp-servers | 99,668 | 5,165 | 9,136 | 995 |
| e2b-dev/awesome-ai-agents | 31,519 | 62 | 1,574 | 1 |
| ripienaar/free-for-dev | 146,632 | 2,494 | 5 | 262 |

The gap between contribution demand and review throughput in the leaders is the opportunity this
project is built around. See `research/COMPETITOR_ANALYSIS.md` §3.

## First report after launch

The next version of this file will contain, with dates:

1. GitHub stars, forks, watchers, clones (14-day), unique visitors (14-day) — from the API with the
   owner's token.
2. Position for the 10 tracked queries — from `scripts/measure_visibility.py`.
3. Search Console: indexed pages, impressions, clicks, top queries (after verification).
4. A first sample of the 120 AI prompts (minimum 20 prompts, 3 runs each, raw answers kept).
5. Submission statistics: issues opened, median time to first response, median time to merge.

## Rules for this report

- Actuals and targets never share a column.
- Every number carries a date and a source.
- A metric that was not measured says "not measured", not "0" and not "n/a" without a reason.
