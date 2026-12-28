# Master plan

The build was executed in the 16 phases of the brief. This file is the map; `EXECUTION_LEDGER.md` is the
record of what actually happened, in order.

| Phase | What it covers | Where the output lives | State |
|---|---|---|---|
| 0 | Competitor research | `research/` | done, 23 repos + 10 searches measured 2026-12-28 |
| 1 | Architecture | repo layout, `scripts/` | done |
| 2 | Taxonomy | `data/categories.json`, `data/taxonomy.json` | done, 94 categories / 50 capabilities / 41 use cases |
| 3 | Schema | `schema/tool.schema.json` v1.0.0 | done |
| 4 | Listings | `data/tools/` (204), `data/candidates/` (1), `data/evidence/` | done |
| 5 | GitHub search visibility | README, topics, description, `research/GITHUB_DISCOVERY.md` | done (topics set on the repo) |
| 6 | Contribution engine | `.github/ISSUE_TEMPLATE/*`, `scripts/issue_to_entry.py`, `submission.yml` | done |
| 7 | Agent discoverability | `AGENTS.md`, `llms.txt`, `exports/` | done |
| 8 | MCP server | `mcp-server/` | done, 14 tools, 16 tests |
| 9 | Static site | `website/` | done, 289 pages |
| 10 | SEO / GEO / AEO | per-page metadata, JSON-LD, sitemap, robots, collections, comparisons | done |
| 11 | Growth strategy | `research/GROWTH_OPPORTUNITIES.md`, `docs/community/` | researched, nothing published |
| 12 | Automation | `ci/workflows/` → move to `.github/workflows/` (token scope blocker B-12) | written, YAML-valid, not yet installed |
| 13 | Quality, security, governance | `validate.py`, `SECURITY.md`, `GOVERNANCE.md`, `docs/LISTING_POLICY.md` | done |
| 14 | Measurement | `analytics/` | framework done, baseline honest about what cannot be measured |
| 15 | 90-day roadmap | `ROADMAP.md` | done |
| 16 | Owner approval gate | `LAUNCH_CHECKLIST.md` | **waiting on the owner** |

## Architecture in one diagram

```
              data/tools/<id>.json  (canonical, one per tool, JSON Schema v1)
                       |
      validate.py  <---+--->  data/categories.json, data/taxonomy.json
           |                     |
           v                     v
      export.py --------->  exports/tools.json|jsonl|csv  -->  website/catalog.json|jsonl|csv
           |
      generate.py -------->  README.md, CATALOG.md, categories/*.md, collections/*.md,
           |                comparisons/*.md, llms.txt, llms-full.txt
           v
     build_site.py -------> website/**.html + sitemap.xml + feed.xml + robots.txt
           |
      mcp-server/server.py --> reads exports/tools.json, serves 14 read-only tools over stdio
```

Why this shape: one file per tool keeps diffs reviewable at 10,000 entries, lets git history answer "when
did this price change", and makes duplicate detection a directory scan instead of a regex over a 2 MB
README. Every generated artifact is disposable, which is what makes automation safe to add.

## Constraints honoured

- No database, no server, no paid API, no JS framework. Cost of operation: $0.
- One third-party dependency (`jsonschema`) and only at test/validate time.
- GitHub Actions: least-privilege permissions, pinned action SHAs, no `pull_request_target`, no execution of
  contributor code in a privileged context.
- Nothing published: private repo, Pages workflow refuses to run while private, no external submissions.
