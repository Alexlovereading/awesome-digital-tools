# Final report — Awesome Digital Tools

**Report date:** 2026-12-28 · **State:** private repository, public deployment disabled, nothing
published or submitted anywhere. One approval is requested at the end.

| | |
|---|---|
| Repository | https://github.com/Zer-0ne/awesome-digital-tools |
| Visibility | **PRIVATE** (`private: true`, `has_pages: false`) |
| Default branch | `main` |
| Final commit | `94611db` (`main`); only documentation commits follow the commit named here — `git log -1` is authoritative |
| Repository ZIP | `../awesome-digital-tools-main.zip` (also `dist/`, git-ignored — see "Artifacts") |
| Local preview | `python3 -m http.server 8000 --directory website` → http://localhost:8000/ |
| Licence | code MIT · catalogue data CC0-1.0 |

---

## 1. What this is

A curated, machine-readable directory of 204 digital tools — open-source software, developer
utilities, AI agents, MCP servers, public APIs, self-hosted apps and SaaS. One JSON file per tool
is the source of truth; the Markdown, JSON, JSONL, CSV, HTML site, `llms.txt` and MCP server are all
generated from it. Every factual field is either backed by a listed source with a check date, or
`null` meaning unknown.

- `data/tools/*.json` — 204 listings · `data/evidence/*.json` — 204 evidence files
- `data/candidates/` — 1 unverified candidate, excluded from every output
- 94 categories (8 groups) in `data/categories.json`; 72 in use; 63 category pages (≥3 listings each)
- 5 collections, 4 comparisons, 1 embeddable widget, 14-tool read-only MCP server

## 2. Status of every acceptance criterion

Marked from evidence in this repository. `PASS` = verified by a test or tool output quoted below.

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Repository exists under the right account | PASS | `Zer-0ne/awesome-digital-tools`, owner confirmed against `/user` |
| 2 | Repository is private | PASS | API `private: true`, `has_pages: false` |
| 3 | README complete and professional | PASS | generated, 1,319 words; section test in `tests/test_site.py` |
| 4 | Description and topics configured | PASS | description + 20 topics set via API |
| 5 | Licensing documented | PASS | `LICENSE` (MIT), `DATA_LICENSE` (CC0-1.0), README licence section |
| 6 | Real, supported listings | PASS | 204 listings with evidence files |
| 7 | Unverified listings separated | PASS | 1 in `data/candidates/`, excluded by `published_tools()` |
| 8 | Contribution workflow functional | PARTIAL | forms + parser + `submission.yml` written; parser covered by tests; the workflow has never run on GitHub (B-12) |
| 9 | JSON Schema validation passes | PASS | `scripts/validate.py` → 0 errors |
| 10 | Duplicate detection works | PASS | name/domain/repo/description tests + lifecycle duplicate case |
| 11 | Generated catalogues consistent | PASS | drift check in `validate.yml`; export↔data tests |
| 12 | Static website builds | PASS | 294 pages + 404, 5.7 MB |
| 13 | Website responsive and accessible | PASS (automated) | axe 0 violations/34 renders; 0 overflow/84 combos; CLS 0.0004; **no screen-reader pass** |
| 14 | Search and filtering work | PASS | static `?q=` form + client filter over `catalog.json`; exercised in Chromium + Firefox |
| 15 | MCP server works locally | PASS | 16 tests, 14/14 tools smoke-tested |
| 16 | Security checks pass or limits documented | PASS | `docs/SECURITY_AUDIT.md` |
| 17 | Automated tests pass | PASS | **102 tests, 1 skipped** (PyYAML outside venv) |
| 18 | GitHub Actions configured and tested where possible | **BLOCKED** | 6 workflows written, YAML-valid, SHA-pinned, staged in `ci/workflows/`; token lacks `workflow` scope → never executed, **no run URLs** |
| 19 | Public deployment disabled | PASS | `pages.yml` is manual-only and refuses private repos |
| 20 | No secrets committed | PASS | tree scan test; history scan → one third-party public key ID, redacted |
| 21 | No external promotion | PASS | nothing posted or submitted |
| 22 | Launch strategy ready | PASS | `LAUNCH_CHECKLIST.md`, `docs/community/` |
| 23 | Owner review documentation | PASS | this file + status/test/decisions/blockers ledgers |
| 24 | Branch protection on `main` | **BLOCKED** | GitHub 403: needs public repo or paid plan (B-13) |
| 25 | Automatic regeneration after merge | PARTIAL | scripts + drift check ready; not executed on Actions (B-12) |
| 26 | Benchmarks 1k/10k/50k | PASS | `docs/PERFORMANCE.md` |
| 27 | Chrome, Firefox, WebKit | PARTIAL | Chromium + Firefox pass; **WebKit NOT TESTED** (B-14) |
| 28 | SEO / AEO / GEO audit | PASS | `docs/SEO_AUDIT.md` — 0 findings |
| 29 | MCP registry metadata prepared | PASS (prepared only) | `mcp-server/server.json`, `registry.md`, `glama.json`, `pyproject.toml` |
| 30 | Search Console / IndexNow prepared | PASS (prepared only) | env-driven meta tags; `scripts/indexnow.py` dry-run default |
| 31 | Changelog / contributors / digest automation | PASS | three scripts + `docs/digests/2026-W53.md` |
| 32 | Embeddable widget | PASS | `website/assets/widget.js`, `/embed.html` |
| 33 | Issue forms and templates valid | PASS | 6 forms + config YAML; parser tested against the real form labels |

**Summary:** 25 PASS · 4 PARTIAL · 2 BLOCKED · 1 not tested (WebKit). No FAIL.

## 3. Catalogue

| Metric | Value |
|---|---:|
| Reviewed listings | 204 |
| `verified` (every non-null claim backed by sources) | 148 |
| `maintainer_submitted` (vendor material only) | 56 |
| Held-back candidates | 1 (`screaming-frog`, site returns 403 to bots) |
| `unmaintained` (archived upstream repo, kept with a warning) | 5 |
| Open source / self-hostable / free to use | 166 / 71 / 195 |
| MCP-capable | 5 |
| Categories defined / in use / with a page | 94 / 72 / 63 |
| Listings with `license: null` | 33 |
| Listings with `documentation: null` | 204 |

Verification is conservative and documented in `docs/METHODOLOGY.md` and `docs/VERIFICATION.md`.
Two verification passes upgraded 88 listings; the remaining 56 keep `maintainer_submitted` because a
machine could not confirm every claim on a marketing page. HTTP 200 is never treated as verification.
The owner's own products (scriptiii.com, metaryo.scriptiii.com, aitools.scriptiii.com,
fonts.scriptiii.com) are listed under the same rules with `maintainer_affiliation: true` and no
ranking preference.

## 4. Website

```
$ python3 scripts/seo_audit.py
seo audit: 294 pages, 0 errors, 0 warnings, 0 notes
$ python3 scripts/a11y_check.py
axe-core 4.14.1: 34 page renders, 0 with violations
$ python3 scripts/screenshot_site.py
overflow incidents: [] count 0
tools page CLS after filtering: 0.0004 | result count text: 10 tools
```

- Server-rendered static HTML, no framework, no third-party requests, works with JavaScript disabled;
  structure check (`scripts/html_check.py`) passes on all 295 pages (it caught an `<em>` inside a code
  span on `docs/agents.html`, fixed in `md_inline`).
- Light and dark themes (system default + toggle), mobile-first nav, skip link, breadcrumbs,
  pagination (72 per page), category pages, 5 collections, 4 comparisons, `/recent.html`,
  `/contribute.html`, `/data/`, `/embed.html`, `/docs/`.
- Search/filter: static form; with JS, loads `catalog.json` once and filters the whole catalogue.
- 1200×630 OG card at `website/assets/og.png`; sitemap, Atom feed, robots.

### Screenshots (real, from the last build)

| Desktop | Mobile | Dark |
|---|---|---|
| `assets/screenshots/home-desktop.png` | `assets/screenshots/home-mobile.png` | `assets/screenshots/home-dark.png` |
| `assets/screenshots/tools-desktop.png` | `assets/screenshots/tools-mobile.png` | `assets/screenshots/tool-bruno-dark.png` |
| `assets/screenshots/tool-bruno.png` | `assets/screenshots/category-api-testing.png` | `assets/screenshots/home-wide.png` (2560 px) |
| `assets/screenshots/comparison-postman.png` | `assets/screenshots/collection-mcp.png` | `assets/screenshots/data.png` |
| `assets/screenshots/contribute.png` | `assets/screenshots/embed.png` | `assets/screenshots/docs-agents.png` |

Machine report: `assets/screenshots/report.json` (15 renders, 0 overflow, 0 console errors).

## 5. SEO, AEO and GEO

- Unique titles (≤60 chars) and descriptions (50–160) on all 294 pages; canonicals; one H1 per page.
- JSON-LD actually emitted: WebSite+SearchAction ×1, BreadcrumbList ×293, CollectionPage ×67,
  ItemList ×55, SoftwareApplication ×204, FAQPage ×9 — all describing visible content.
- `robots.txt` allows search engines and AI crawlers (GPTBot, OAI-SearchBot, ClaudeBot,
  PerplexityBot, Google-Extended, Applebot-Extended) and points to the sitemap.
- `/llms.txt` (index) and `/llms-full.txt` (whole catalogue), `AGENTS.md`, `catalog.json|jsonl|csv`,
  `schema.json`, `categories.json` at stable site-root URLs.
- No rankings or citations are claimed; nothing is deployed yet. Full audit: `docs/SEO_AUDIT.md`.

## 6. MCP and agent ecosystem

- `mcp-server/server.py` — stdio JSON-RPC 2.0, standard library only, 14 read-only tools.
- Natural-language matching: intent phrases (free / open source / self-hosted / no signup / mcp)
  become filters and are removed from the ranked terms; stemming; stop-words; exact category boost;
  deterministic ordering `(-score, name, id)`.
  `"api testing"` → bruno, hoppscotch, httpie, insomnia, postman; `"pdf metadata remover"` → pdfjs,
  pdfcpu, qpdf, stirling-pdf; `"self hosted analytics"` → plausible, matomo, posthog, umami.
- 14/14 tools answered in a smoke run; JSON-RPC shapes validated in tests.
- Publication metadata prepared, nothing published (official registry is in preview and needs a
  PyPI package or a public remote; see `mcp-server/registry.md`).

## 7. Security

`docs/SECURITY_AUDIT.md`. Highlights: `pip-audit` no vulnerabilities; 22 security tests; CSV
formula-injection neutralised on export; 15 blocked SSRF targets (loopback, private, metadata,
IPv6); prompt-injection/zero-width/base64 scan on submissions; all output HTML-escaped; CSP `<meta>`
on every page; workflows SHA-pinned, least privilege, no `pull_request_target`, no contributor code
executed. Known limits: meta CSP cannot set `frame-ancestors`; DNS-rebinding window in the link
checker; no external pentest; workflows never ran.

## 8. Performance

| Tools | validate | export | generate | build site | site size | MCP median |
|---:|---:|---:|---:|---:|---:|---:|
| 1,000 | 1.44 s | 0.22 s | 0.22 s | 0.52 s | 22.3 MB | 3.8 ms |
| 10,000 | 13.14 s | 2.33 s | 1.95 s | 7.53 s | 215.3 MB | 33.8 ms |
| 50,000 | 73.99 s | 10.68 s | 49.60 s | not run | — | 173.8 ms |

Fixed in this pass: O(n²) near-name check (10k validation 63 s → 13 s), validator re-instantiated per
entry, duplicate-domain bug in the benchmark harness. Details: `docs/PERFORMANCE.md`.

## 9. Competitor research (measured, not estimated)

23 repositories via the GitHub API on 2026-12-28, plus 10 search queries and 20 low-star/active
projects: `such as sindresorhus/awesome` (559,717 stars), `public-apis/public-apis` (506,746),
`awesome-selfhosted/awesome-selfhosted` (350,658), `punkpeye/awesome-mcp-servers` (99,668),
`modelcontextprotocol/servers` (93,258), and the Glama directory at 154,160 MCP servers.
Findings, white space (structured per-tool data, verification with dates, machine-readable exports,
MCP access) and sources: `research/COMPETITOR_ANALYSIS.md`, `research/COMPETITIVE_MATRIX.csv`,
`research/KEYWORD_RESEARCH.md`, `research/GITHUB_DISCOVERY.md`, `research/AI_DISCOVERY.md`,
`research/GROWTH_OPPORTUNITIES.md`, `research/SOURCES.md`.

## 10. Artifacts, commits, actions

- Repository at `70219a34c377`; full history since 2026-12-28; workflows staged in `ci/workflows/` (B-12).
- ZIP without `.git`, `.venv`, caches and secrets: see §12.
- **GitHub Actions run URLs: none.** The six workflows cannot be installed with the current token
  (`repo` scope only). This is the single largest unverified area.

## 11. Remaining blockers and issues

| ID | Issue | Owner action |
|---|---|---|
| B-1 | Public launch, visibility, Pages | **approval** |
| B-12 | Workflows staged, token lacks `workflow` scope | **yes** — add scope |
| B-13 | Branch protection needs public repo or paid plan | after B-1 |
| B-2/3/4 | Search Console, official MCP Registry, Glama | after B-1 (+ PyPI account for B-3) |
| B-5 | AI citation baseline (120 prompts recorded as `null`) | after B-1 |
| B-6/7/8 | 1 candidate held, 33 licences unknown, 56 maintainer-submitted | contributor updates |
| B-14 | WebKit not tested | needs root to install libs, or a macOS runner |

## 12. Local preview and verification commands

```bash
python3 -m http.server 8000 --directory website      # http://localhost:8000/
python3 scripts/validate.py                          # 0 errors, 15 warnings
python3 scripts/export.py && python3 scripts/generate.py && python3 scripts/build_site.py
python3 scripts/seo_audit.py                         # 294 pages, 0 findings
python3 scripts/screenshot_site.py                   # needs the server on :8123
python3 scripts/a11y_check.py                        # needs axe-core at ~/.cache/axe or AXE_PATH
python3 scripts/cross_browser_check.py
python3 scripts/benchmark.py --sizes 1000,10000
python3 -m unittest discover -s tests                # 102 tests
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 mcp-server/server.py
```

## 13. Estimated operating cost

| Item | Cost |
|---|---|
| GitHub private repo, Actions minutes, Pages hosting | $0 (free plan; public repo has unlimited Actions for standard runners, Pages 1 GB) |
| Domain (optional) | only if a custom domain is added |
| MCP server | runs locally on the user's machine; no hosting |
| Data pipeline | no database, no paid API, one Python dependency (`jsonschema`, dev + CI only) |
| Search Console, Bing Webmaster, IndexNow | $0 |
| PyPI / npm (for the MCP package) | $0 |
| **Total** | **$0/month** |

## 14. Launch checklist

See `LAUNCH_CHECKLIST.md` — the public steps (visibility, workflow install, Pages, Search Console,
registry, community posts) are written out there in order and none of them has been executed.

## 15. Owner approval requested

Everything executable without a public launch is done, tested and committed. The next action is a
public one and needs your explicit approval:

1. make `Zer-0ne/awesome-digital-tools` public,
2. enable GitHub Pages (workflow-driven, `workflow_dispatch`),
3. allow the MCP server to be published (PyPI) and listed in the official registry / Glama.

**Nothing will change visibility, deploy, publish or post until you say so.**
