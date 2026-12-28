# Launch checklist

**Nothing in the "public" sections may be done without explicit owner approval.** This is the sequence,
not an authorisation. State: repository private, Pages disabled, nothing published or submitted.

## A. Done (private)

- [x] Repository private, description + 20 topics set
- [x] 204 reviewed listings (148 `verified`, 56 `maintainer_submitted`), 1 candidate held back, 5 archived
      listings labelled `unmaintained`, evidence file per listing
- [x] Schema, validator, duplicate detection, content-safety scan, CSV-injection guard
- [x] Generated README / CATALOG / 63 category pages / 5 collections / 4 comparisons / llms files
- [x] Static site: 294 pages + 404, OG image, sitemap, Atom feed, robots, JSON-LD, CSP meta
- [x] Website QA: axe 0 violations (34 renders), 0 overflow (84 combos), CLS 0.0004, Chromium + Firefox
- [x] MCP server, 14 tools, 14/14 smoke, 16 protocol tests
- [x] 102 automated tests including a full lifecycle test
- [x] Workflows written and YAML-validated (staged in `ci/workflows/`, **not installed** — B-12)
- [x] `LICENSE`, `DATA_LICENSE`, `SECURITY.md`, `GOVERNANCE.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`
- [x] Research, benchmark, SEO audit, accessibility report, security audit, analytics baseline
- [x] Changelog / contributors / weekly-digest automation
- [x] Registry metadata prepared (`mcp-server/server.json`, `registry.md`, `glama.json`, `pyproject.toml`)

## A2. Blocked on the token / plan (owner action)

- [ ] **B-12**: give the token `workflow` scope, then
      `mkdir -p .github/workflows && cp ci/workflows/*.yml .github/workflows/ && git add .github/workflows && git commit -m "ci: install workflows" && git push`
- [ ] Watch the first `validate` run; fix anything real; record the run URL in `FINAL_REPORT.md`
- [ ] Create the labels the automation uses: `submission`, `needs-review`, `update`, `correction`,
      `broken-link`, `taxonomy`, `security`, `maintenance`
- [ ] **B-13**: enable branch protection on `main` after the repository is public (required checks:
      `catalogue`, `submission check`)

## B. Owner review — the gate

- [ ] Read `FINAL_REPORT.md`, `TEST_REPORT.md`, `BLOCKERS.md`, `DECISIONS.md`
- [ ] Local preview: `python3 -m http.server 8000 --directory website` → <http://localhost:8000/>
- [ ] Decide on visibility, Pages, and the launch window

## C. Public launch (only after approval)

1. **Make the repository public** (Settings → Danger zone). Re-check: description, topics, social preview
   (uses `website/assets/og.png`), README renders.
2. **Install the workflows** (A2) and confirm a green `validate` run.
3. **Enable Pages**: Settings → Pages → Source "GitHub Actions", then run `pages.yml` manually.
   Confirm `https://zer-0ne.github.io/awesome-digital-tools/`.
4. **Search engines**: add the property to Google Search Console and Bing Webmaster Tools, set
   `ADT_GOOGLE_SITE_VERIFICATION` / `ADT_BING_SITE_VERIFICATION`, rebuild, submit `sitemap.xml`.
   Optional: `INDEXNOW_KEY=... python3 scripts/indexnow.py --send`.
5. **MCP**: publish `awesome-digital-tools-mcp` to PyPI, fill `packages[]` in `server.json`,
   `mcp-publisher publish`; claim on Glama via `glama.json`.
6. **Community launch** — one community per day, in this order, following each community's current rules:
   `docs/community/README.md` has the drafts and the rules notes.
   - [ ] Hacker News (Show HN, weekday morning US time)
   - [ ] Product Hunt (needs a launch date; assets: OG image + screenshots)
   - [ ] r/selfhosted (megathread rules), r/opensource, r/devops — read pinned rules first
   - [ ] Indie Hackers, Dev.to, Hashnode
   - [ ] awesome-list PRs (e.g. `punkpeye/awesome-mcp-servers` for the MCP server)
7. **Post-launch monitoring** (weekly, ~20 minutes):
   - `python3 scripts/measure_visibility.py` (GitHub metrics + search positions)
   - `python3 scripts/weekly_digest.py` → `docs/digests/`
   - `python3 scripts/check_links.py` → fix broken links
   - review issue-form submissions, run `scripts/changelog.py` + `scripts/contributors.py` after merges
   - record AI visibility samples manually in `analytics/AI_BENCHMARK_PROMPTS.json`

## D. Never

- No purchased stars/followers, no sockpuppets, no automated voting, no mass unsolicited messages,
  no backlink requirements, no fake reviews or statistics.
