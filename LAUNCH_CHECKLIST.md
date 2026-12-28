# Launch checklist

**Nothing in the public sections may be done without explicit owner approval.** State: repository
private, Pages disabled, no packages published, no promotional posts.

## A. Done (private)

- [x] Repository private; description + 20 topics; 18 labels
- [x] 204 listings: 113 `verified`, 91 `maintainer_submitted`, 1 candidate held back, 5 `unmaintained`
- [x] Verification pass 3: structural inference excluded, 138 unconfirmed claims listed per listing
- [x] Fail-closed validation gate in export/generate/build; atomic exports; validation stamp; MCP
      refuses unvalidated or tampered exports
- [x] Security: SEC-1..4 fixed (issue-body shell injection, path handling, credentials, export
      bypass) with 19 regression tests; pip-audit clean
- [x] Website: 294 pages + 404; mobile theme toggle; `<details>` nav works without JS; ≥44 px targets;
      corrected no-JS wording; compact `search-index.json`
- [x] QA: axe 0 violations (34 renders), 0 document overflow (143 combos), 0 console errors, CLS 0.0004
- [x] Chromium + Firefox pass; **WebKit not tested** (B-14)
- [x] MCP: 14 tools, strict input validation, official MCP SDK 2.4.1 client pass
- [x] 128 tests; coverage 81% (scripts + MCP) with subprocess tracing
- [x] Benchmarks 1k/10k/50k complete pipeline, all exit 0 (`docs/PERFORMANCE.md`)
- [x] Docs updated: ACCESSIBILITY, PERFORMANCE, SECURITY_AUDIT, VERIFICATION, METHODOLOGY,
      TEST_REPORT, IMPLEMENTATION_STATUS, BLOCKERS, this file

## A2. Blocked on the token / plan (owner action)

- [ ] **B-12**: give the token `workflow` scope, then
      `mkdir -p .github/workflows && cp ci/workflows/*.yml .github/workflows/ && git add .github/workflows && git commit -m "ci: install workflows" && git push`
- [ ] First run of `validate` (expect green); first `pr-check` on a fixture PR; first `submission`
      test issue. Record run URLs.
- [ ] After the repo is public: branch protection (B-13) with required checks `catalogue` and
      `submission check`, code-owner review; enable "require pinned actions" (B-15)

## B. Owner review — the gate

- [ ] Read `FINAL_REPORT.md`, `TEST_REPORT.md`, `BLOCKERS.md`, `DECISIONS.md`
- [ ] Local preview: `python3 -m http.server 8000 --directory website`
- [ ] Decide on visibility, Pages, 50k hosting ceiling (B-16), launch window

## C. Public launch (only after approval)

1. Make the repository public; check README, topics, social preview (`website/assets/og.png`).
2. Install the workflows (A2) and confirm a green `validate` run.
3. Enable Pages (GitHub Actions source), run `pages.yml` manually, confirm
   `https://zer-0ne.github.io/awesome-digital-tools/`.
4. Search Console + Bing Webmaster: add property, set `ADT_GOOGLE_SITE_VERIFICATION` /
   `ADT_BING_SITE_VERIFICATION`, rebuild, submit `sitemap.xml`; optional `INDEXNOW_KEY=… scripts/indexnow.py --send`.
5. MCP: publish `awesome-digital-tools-mcp` to PyPI, fill `packages[]` in `server.json`,
   `mcp-publisher publish`; claim Glama with `mcp-server/glama.json`.
6. Community launch, one per day, following each community's current rules (`docs/community/`):
   HN Show, Product Hunt, r/selfhosted megathread, r/opensource, Dev.to, Indie Hackers, awesome-list PRs.
7. Post-launch weekly: `scripts/measure_visibility.py`, `scripts/weekly_digest.py`,
   `scripts/check_links.py`, process submissions, run `changelog.py` + `contributors.py` after merges,
   sample AI prompts manually.

## D. Never

No purchased stars/followers, sockpuppets, automated voting, mass unsolicited messages, forced
backlinks, fabricated reviews or statistics.
