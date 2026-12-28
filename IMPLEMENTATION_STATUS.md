# Implementation status

Status per acceptance criterion from the brief. Evidence column points at the thing that proves it.

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Repository exists under the correct GitHub account | PASS | `Zer-0ne/awesome-digital-tools` via API, owner verified as `Zer-0ne` |
| 2 | Repository is PRIVATE | PASS | `isPrivate: true`, verified before and after every step |
| 3 | README complete and professional | PASS | 11 KB, generated sections, 69-test check for required sections |
| 4 | Description and topics configured | PASS | description set at create; 20 topics set via API (see `research/GITHUB_DISCOVERY.md`) |
| 5 | Licensing documented | PASS | `LICENSE` (MIT), `DATA_LICENSE` (CC0), README licence section |
| 6 | Initial listings are real and supported | PASS | 204 `data/tools/*.json`, `data/evidence/*.json` per listing |
| 7 | Unverified listings clearly separated | PASS | `data/candidates/` (1) excluded by `adt.published_tools()`; test asserts no overlap |
| 8 | Contribution workflow functional | PARTIAL | issue forms + parser + workflow written; parser tested (`test_issue_form_parser`); the workflow itself needs one live run on GitHub (B-4) |
| 9 | JSON Schema validation passes | PASS | `python3 scripts/validate.py` → 0 errors |
| 10 | Duplicate detection works | PASS | unit tests for name/domain/repo/description duplicates + allowlist |
| 11 | Generated catalogues consistent | PASS | drift check in `validate.yml`; `tests/test_site.py` |
| 12 | Static website builds | PASS | 289 pages, 3.7 MB, `scripts/build_site.py` |
| 13 | Website responsive and accessible | PARTIAL | responsive CSS + Playwright checks at 390 px and 1280 px, one H1 per page, skip link, labels, focus styles; **no full screen-reader audit** (not tested) |
| 14 | Search and filtering work | PASS | server-side `?q=` form + JS filter; verified in headless Chromium with a filter that returns results and one that returns none |
| 15 | MCP server works locally | PASS | 16 tests over real JSON-RPC on stdio |
| 16 | Security checks pass or limits documented | PARTIAL | content scan, SSRF-safe fetcher, least-privilege workflows, pinned actions; **no external pentest**; `pip-audit` not run (single pinned dependency) |
| 17 | Automated tests pass | PASS | 69 tests, ~1.5 s |
| 18 | Actions configured and tested where possible | PARTIAL | 6 workflows written, YAML-valid, action SHAs pinned, but **staged in `ci/workflows/`** because the token lacks `workflow` scope (B-12); they have never executed |
| 19 | Public deployment disabled | PASS | `pages.yml` only `workflow_dispatch`, refuses private repos |
| 20 | No secrets committed | PASS | secret scan pass, no tokens in files; `.env` never created |
| 21 | No external promotion | PASS | nothing posted, submitted or published |
| 22 | Launch strategy ready | PASS | `LAUNCH_CHECKLIST.md`, `docs/community/` drafts |
| 23 | Owner review documentation complete | PASS | this file, `TEST_REPORT.md`, `DECISIONS.md`, `BLOCKERS.md`, `LAUNCH_CHECKLIST.md` |

## What is genuinely not done

- The workflows have never run on GitHub (they were written before the first push).
- No contributor has submitted anything yet — the funnel is designed, not exercised.
- 144 of 204 listings are `maintainer_submitted`: accurate enough to publish, not yet human-verified.
- `screaming-frog` is held back because its site blocks automated clients.
- Visual review was done by screenshot at two widths, not by a screen reader.
