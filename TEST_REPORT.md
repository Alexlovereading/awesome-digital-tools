# Test report

**Run:** 2026-12-28 · Python 3.14 · `python3 -m unittest discover -s tests`

```
Ran 102 tests in 2.9s
OK (skipped=1)
```

The one skip is `test_workflows_are_valid_yaml` — PyYAML is only installed in `.venv`, and the
suite runs on the system interpreter. Run `.venv/bin/python -m unittest discover -s tests` to
exercise it (verified separately: all six workflow files parse).

| Suite | Tests | Covers |
|---|---:|---|
| `tests/test_catalogue.py` | 32 | schema is valid against draft 2020-12; every listing validates; no duplicates; candidates stay unpublished; vocabulary and category ids exist; affiliation disclosure; 14 individual validation rules; URL normalisation; validator CLI; issue-form parser incl. the `can it be self-hosted` regression |
| `tests/test_mcp.py` | 16 | real JSON-RPC over stdio: initialize, 14 tools listed, ping, ranking, determinism, pagination, limit cap, unknown id error, categories, capability search, flag finders return only true values, compare, sources, stats, unknown method, no write tools |
| `tests/test_site.py` | 22 | exports match data; JSONL/CSV shape; no private paths; README sections; no prompt injection in generated Markdown; collection criteria truthful; every page has title/description/canonical/one H1; unique titles; internal links resolve; list present in HTML; no third-party requests; JSON-LD parses and matches visible content; sitemap ↔ files; robots allows AI crawlers |
| `tests/test_security.py` | 22 | CSV formula neutralisation (unit + every cell of `exports/tools.csv`); 15 blocked SSRF URLs and host checks; HTML/Markdown escaping; `rel=noopener`; meta CSP present; `javascript:`/`data:` rejected; role-tag and base64 injection rejected; workflows: no `pull_request_target`, SHA-pinned actions, `permissions:` declared, deploy refuses private repos; secret-pattern scan of the tree |
| `tests/test_lifecycle.py` | 10 | isolated `ADT_ROOT`: issue form → listing → invalid submission rejected with nothing written → validation → duplicate domain fails → exports → Markdown/llms → site + feed + sitemap → MCP `get_tool`/`search_tools` → changelog from git; repo data untouched |

## Other checks run in this pass

| Check | Command | Result |
|---|---|---|
| Full catalogue validation | `python3 scripts/validate.py` | 0 errors, 15 warnings |
| SEO / AEO static audit | `python3 scripts/seo_audit.py` | 294 pages, 0 errors, 0 warnings, 0 notes |
| HTML structure | `python3 scripts/html_check.py` | 295 pages, 0 unclosed tags, 0 duplicate ids |
| Accessibility (axe-core 4.14.1) | `python3 scripts/a11y_check.py` | 34 renders (17 pages × light/dark), 0 violations |
| Responsive / overflow | `python3 scripts/screenshot_site.py` | 0 overflow in 84 page×width combos; CLS 0.0004; 0 console errors |
| Cross-browser | `python3 scripts/cross_browser_check.py` | Chromium + Firefox pass; **WebKit skipped** (missing system libraries) |
| Link checker | `python3 scripts/check_links.py` | see `reports/` — run is opt-in because it makes network requests |
| Markdown lint | `python3 scripts/lint_markdown.py` | clean on the committed docs |
| Catalogue audit | `python3 scripts/audit.py` | 204 tools, 5 archived labelled `unmaintained` |
| Dependency audit | `pip-audit -r requirements-dev.txt` | no known vulnerabilities |
| MCP smoke (all tools) | script over stdio | 14/14 tools answered, JSON-RPC shapes valid |
| Benchmarks | `python3 scripts/benchmark.py` | 1k/10k/50k — `docs/PERFORMANCE.md` |
| Workflow YAML | `.venv/bin/python` + `yaml.safe_load` | 6/6 parse |
| Workflow scope probe | push a branch containing `.github/workflows/validate.yml` | **rejected** by GitHub: token lacks `workflow` scope (branch deleted) |

## Not tested, and why

- **GitHub Actions have never executed** — the token cannot install them (B-12). YAML parses and the
  scripts they call are covered by the tests above.
- **WebKit / Safari** — Playwright's WebKit needs system libraries not present on this machine.
- **Screen reader** — no VoiceOver/NVDA/Orca pass.
- **Branch protection** — GitHub returns 403 for private repos on a free plan (B-13).
- **Live Pages deployment** — deliberately disabled until approval.
