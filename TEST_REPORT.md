# Test report

**Run:** 2026-12-28, Python 3.14, `python3 -m unittest discover -s tests`

## Result

```
Ran 69 tests in ~1.2s
OK
```

| Suite | Tests | Covers |
|---|---:|---|
| `tests/test_catalogue.py` | 31 | schema file is valid; every listing validates; no duplicates; candidates not published; vocab and category ids exist; affiliation disclosed; 14 individual validation rules; URL normalisation; validator CLI; issue-form parser |
| `tests/test_mcp.py` | 16 | real JSON-RPC over stdio: initialize, 14 tools listed, ping, ranking, determinism, pagination, limit cap, unknown id error, category listing, capability search, all six flag finders return only true values, compare, sources, stats, unknown method, **no write tools** |
| `tests/test_site.py` | 22 | exports match data; JSONL/CSV shape; no private paths; README sections; no prompt injection in generated markdown; collection/comparison criteria truthful; every page has title/description/canonical/one H1; unique titles; internal links resolve; HTML contains the list (not JS-only); no third-party assets; JSON-LD parses and matches visible content; sitemap ↔ files; robots allows AI crawlers |

## Other checks that were run

| Check | Command | Result |
|---|---|---|
| Full catalogue validation | `python3 scripts/validate.py` | 0 errors, 15 warnings |
| Markdown lint | `python3 scripts/lint_markdown.py` | 86 files, 0 problems |
| Markdown audit | `python3 scripts/audit.py` | 204 tools, 0 stale, 5 archived labelled |
| Near-duplicate sweep | `python3 scripts/deduplicate.py` | 1 signal (scriptiii / scriptiii-ai-tools — different products, reviewed) |
| Output regeneration | `export.py && generate.py && build_site.py` | idempotent (drift check is empty) |
| Workflow YAML | `yaml.safe_load` on all 13 files | all parse |
| Visual | `scripts/screenshot_site.py` (Playwright, Chromium) | 10 pages, 0 console errors, JSON-LD parses, one H1 each |
| Link check | `scripts/check_links.py` | run at build time as the enricher; a fresh whole-catalogue run is listed below |

## Known gaps in testing

- **GitHub Actions have not executed.** YAML is valid and the scripts they call are unit-tested; the
  workflows' own logic (issue form → PR, drift check, deploy guard) is unverified by a real run.
- **No screen-reader pass.** Automated checks cover language, title, H1, labels, focus outlines and
  landmarks; that is not the same as a WCAG audit.
- **Search/filter verified in Chromium only.** The no-JS path is the plain form GET, which is what the test
  exercises.
- **No fuzzing of the validator** beyond the rule-level unit tests.
