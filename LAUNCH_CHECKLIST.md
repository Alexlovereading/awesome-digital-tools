# Launch checklist

**Nothing in the "public" sections may be done without explicit owner approval.** This file is the
sequence, not an authorisation.

## A. Ready now (already done, private)

- [x] Repository private, description set, 20 topics set
- [x] 204 reviewed listings, 1 candidate held back, evidence per listing
- [x] Schema, validator, duplicate detection, content-safety scan
- [x] Generated README / CATALOG / category pages / collections / comparisons / llms files
- [x] Static site built locally (289 pages), screenshots taken
- [x] MCP server with 14 tools, tested end to end
- [x] 69 automated tests, markdown lint clean
- [x] Workflows written, actions pinned, deploy refused while private
- [x] `LICENSE`, `DATA_LICENSE`, `SECURITY.md`, `GOVERNANCE.md`, `CODE_OF_CONDUCT.md`
- [x] Research, analytics baseline, roadmap, changelog

## A2. Before anything runs on GitHub (needs a token with `workflow` scope)

- [ ] Install the six workflows: `mkdir -p .github/workflows && cp ci/workflows/*.yml .github/workflows/`
      then commit and push (see `ci/README.md`)
- [ ] Create the labels the automation uses: `submission`, `needs-review`, `update`, `correction`,
      `broken-link`, `taxonomy`, `security`, `maintenance`
- [ ] Watch the first `validate` run and fix anything the first real execution turns up

## B. Owner review — the gate

- [ ] Owner reads `IMPLEMENTATION_STATUS.md`, `TEST_REPORT.md`, `BLOCKERS.md`, `DECISIONS.md`
- [ ] Owner checks the local preview (`python3 -m http.server 8000 --directory website`)
- [ ] Owner decides the public URL and, if not `https://zer-0ne.github.io/awesome-digital-tools`,
      sets `ADT_BASE_URL` and rebuilds before deploying
- [ ] Owner approves: visibility flip, Pages enablement, npm publication, dataset publication, any posts

## C. Launch day (only after B)

1. [ ] `gh repo edit Zer-0ne/awesome-digital-tools --visibility public --accept-visibility-change-consequences`
2. [ ] Confirm topics and description are intact
3. [ ] Create release `v1.0.0` with the CHANGELOG text
4. [ ] Actions → "deploy site" → run workflow (it will refuse while private; now it should pass)
5. [ ] Verify: `/`, `/tools/`, one tool page, `/catalog.json`, `/sitemap.xml`, `/robots.txt`, `/llms.txt`
6. [ ] Settings → Pages → source: GitHub Actions (already implied by the workflow)
7. [ ] Check the Actions run for the drift check and the link check
8. [ ] Google Search Console: add property, verify, submit sitemap
9. [ ] Bing Webmaster Tools: import from GSC, submit sitemap
10. [ ] Run `GH_TOKEN=… python3 scripts/measure_visibility.py` → first real `visibility_<date>.json`

## D. Distribution (owner-approved, one at a time)

- [ ] Publish the CC0 dataset on one dataset platform (Hugging Face datasets / Kaggle)
- [ ] Publish the npm wrapper for the MCP server, then `mcp-publisher publish`
- [ ] Submit to the Official MCP Registry; then Glama / Smithery / PulseMCP
- [ ] One technical post on Dev.to, one on Hashnode (original text, not syndicated duplicates)
- [ ] r/selfhosted: weekly New Project Megathread while under 3 months old; read the rules that day
- [ ] Hacker News: **not Show HN** (lists are excluded by the Show HN guidelines); only a regular
      submission if there is a real engineering story
- [ ] `sindresorhus/awesome` Miscellaneous — only after at least three months of history
- [ ] 3–5 relevant newsletters (plain text, one paragraph)
- [ ] Never: fake stars, vote solicitation, mass DMs, automated PRs into other repositories

## E. First week after launch

- [ ] Answer every submission within 72 hours (target)
- [ ] Check the issue-form workflow actually created a valid listing file
- [ ] Re-read the site's canonical URLs now that they resolve to a live host
- [ ] Update `analytics/BASELINE.md` with the first real numbers

## F. Acceptance criteria for calling the launch done

- Site loads with JS disabled and all catalogue content present
- `catalog.json` is fetchable and validates against the published schema
- A first-time visitor can submit a tool in under two minutes and sees a response within 72 hours
- No secret, token or private path is in the public history (verified with a scan)
- `LAUNCH_CHECKLIST.md` §B and §C are all checked
