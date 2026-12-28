# Test report

**Run:** 2026-12-28 (after remediation) · Python 3.14.9

```
python3 -m unittest discover -s tests              -> Ran 128 tests, OK (skipped=1: PyYAML outside .venv)
.venv/bin/python -m unittest discover -s tests      -> Ran 128 tests, OK
```

| Suite | Tests | Added in remediation | Covers |
|---|---:|---:|---|
| `tests/test_catalogue.py` | 34 | +2 | schema; all listings valid; no duplicates; candidates unpublished; vocabulary; affiliation; 14 rules; URL normalisation; issue parser; **verified listings have no structural-only claims** |
| `tests/test_mcp.py` | 21 | +5 | JSON-RPC over stdio: init, 14 tools, ping, ranking, determinism, pagination; **strict limit/offset/filter validation; no raw exception text; malformed arguments; unknown method; compare id validation** |
| `tests/test_site.py` | 22 | – | exports ↔ data; HTML safety; titles/descriptions/canonical; internal links; JSON-LD; sitemap; robots |
| `tests/test_security.py` | 22 | – | CSV formula, SSRF (15 URLs), escaping, CSP, workflow pins/permissions/no `pull_request_target`, secrets scan |
| `tests/test_lifecycle.py` | 10 | – | isolated end-to-end: submit → reject invalid → validate → duplicate fails → exports → markdown → site → MCP → changelog |
| `tests/test_remediation.py` | 19 | +19 | **SEC-1..4**: no `${{ }}` in `run:` blocks; no eval/curl-pipe; checkout credentials dropped; privilege split in `submission.yml`; hostile PR filenames as data; mixed infra PR rejected; event-JSON parsing + author sanitising + body cap; comment escaping; **export fail-closed + atomic + preserves previous output**; MCP refuses unvalidated/tampered export; structural inference does not verify |

## Coverage (with subprocess tracing)

`COVERAGE_FILE=$PWD/.coverage COVERAGE_PROCESS_START=$PWD/.coveragerc .venv/bin/python -m coverage run --parallel-mode -m unittest discover -s tests && coverage combine && coverage report --include="$PWD/scripts/*,$PWD/mcp-server/*"`

**Total: 81%** (2,292 statements, 443 missed) — up from 19% in the audit, because `.coveragerc`
(`parallel = true`, no relative `source`) plus `COVERAGE_PROCESS_START` now trace the scripts and the
MCP server that tests launch as subprocesses.

| Module | Coverage |
|---|---:|
| `scripts/export.py` | 99% |
| `scripts/build_site.py` | 92% |
| `mcp-server/server.py` | 89% |
| `scripts/validate.py` | 89% |
| `scripts/generate.py` | 88% |
| `scripts/issue_to_entry.py` | 88% |
| `scripts/pr_check.py` | 88% |
| `scripts/submission_comment.py` | 85% |
| `scripts/lib/adt.py` | 82% |
| `scripts/changelog.py` | 77% |
| `scripts/lib/net.py` | 73% |
| `scripts/verify_listings.py` / `verify_pass3.py` | 22% / 48% (one-off network passes) |

Security-critical modules are all ≥73%. Uncovered critical paths: `lib/net.py` redirect/DNS-rebinding
branches, `verify_pass3` fetch/fallback error paths, and CLI error branches of `pr_check.py`.

## Other checks (re-run after remediation)

| Check | Command | Result |
|---|---|---|
| Catalogue validation | `python3 scripts/validate.py` | 0 errors, 15 warnings |
| SEO / AEO static audit | `python3 scripts/seo_audit.py` | 294 pages, 0 findings |
| HTML structure | `python3 scripts/html_check.py` | 295 pages, 0 problems |
| Accessibility (axe-core 4.14.1) | `python3 scripts/a11y_check.py` | 34 renders, 0 violations |
| Responsive | audit script, 11 widths × 13 pages | 0 document overflow; 0 touch targets < 24 px |
| Cross-browser | `python3 scripts/cross_browser_check.py` | Chromium PASS, Firefox PASS, WebKit **not installed** |
| MCP client | official MCP SDK 2.4.1 (`mcp`), stdio | initialize, list, ping, search, get, compare, invalid args, clean close — PASS |
| Export integrity | `TestExportGate` | fail-closed, atomic, previous output preserved |
| Dependency audit | `pip-audit -r requirements-dev.txt` | no known vulnerabilities |
| Benchmark | `python3 scripts/benchmark.py --sizes 1000,10000,50000` | 1k/10k/50k complete pipeline, all exit 0 — `docs/PERFORMANCE.md` |
| Workflow YAML | PyYAML (`.venv`) | 6/6 parse |
| Workflow install | `git push` probe branch with `.github/workflows/validate.yml` | **rejected**: token lacks `workflow` scope (unchanged) |

## Not tested

- **GitHub-hosted execution** — workflows still cannot be installed (B-12): 0 runs, no run URLs.
- **WebKit** — Playwright reports missing host libraries; installing them needs root (B-14).
- **Screen reader** — no VoiceOver/NVDA pass.
- Branch protection — 403 on a private repo on the free plan (B-13).
