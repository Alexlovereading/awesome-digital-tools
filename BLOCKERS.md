# Blockers and open issues

Nothing here is a bug in the repository; these are items that cannot be finished without the owner,
an external account, or a paid GitHub plan.

| # | Item | Why it is blocked | What unblocks it | Owner action? |
|---|---|---|---|---|
| B-1 | Public launch, repo visibility, Pages | The brief requires explicit approval | Approval → flip visibility, install workflows, run deploy | **yes** |
| B-2 | Indexing in Google / Bing | Needs a verified Search Console / Webmaster account and a live URL | Verify domain, submit `sitemap.xml` (or `scripts/indexnow.py --send`) | **yes** |
| B-3 | Official MCP Registry listing | Registry (preview) needs a public package (PyPI/npm) or a public remote endpoint | Make repo public, publish `awesome-digital-tools-mcp` to PyPI, fill `packages[]`, run `mcp-publisher` | **yes** (PyPI account) |
| B-4 | Glama / Smithery / PulseMCP | They index public repositories | B-1 first | **yes** |
| B-5 | AI citation baseline | Consumer AI engines cannot cite a private repo; the benchmark of 120 prompts is recorded as `null` with reasons | After B-1: sample manually, record dates | no |
| B-6 | `screaming-frog` listing held back | Vendor site returns HTTP 403 to automated clients; refused to guess | Manual review in a browser | no |
| B-7 | 33 listings have `license: null` | GitHub API, LICENSE file and vendor page all silent | Contributor updates | no |
| B-8 | 56 listings are `maintainer_submitted` | Machine evidence cannot confirm every flag on a marketing page | Human review, one PR each | no |
| B-9 | `pricing.price` null everywhere | Prices move monthly and were not read one by one | Not planned in v1; the pricing *model* is recorded | no |
| B-10 | GitHub search position for the public | Private repo is invisible to public search | B-1, then `scripts/measure_visibility.py` | no |
| B-11 | No billing / sponsored listings | By design | Out of scope for v1 | **yes** if wanted |
| B-12 | Workflows staged in `ci/workflows/`, not `.github/workflows/` | Token has `repo` scope only. Confirmed again 2026-12-28: pushing a branch with `.github/workflows/validate.yml` → `refusing to allow a Personal Access Token to create or update workflow … without workflow scope` | Add `workflow` scope, then copy `ci/workflows/*.yml` into `.github/workflows/`, commit, push, watch the first runs | **yes** (token scope) |
| B-13 | Branch protection on `main` | GitHub API: 403 "Upgrade to GitHub Pro or make this repository public to enable this feature" | Enable after B-1 (public repos get protection on the free plan), or a paid plan | **yes** (B-1) |
| B-14 | WebKit/Safari testing | Playwright's WebKit build needs OS libraries not installed here (`playwright install-deps` requires root) | Run the cross-browser script on a macOS runner or install deps | no (needs root) |

## Known limitations that are not blockers

- GitHub Actions have **never run** — see B-12. Their scripts are covered by 102 local tests,
  including an isolated end-to-end lifecycle test.
- 56 listings are maintained on vendor material only; they are labelled `maintainer_submitted` in
  the data, the site and `llms-full.txt`.
- No screen-reader audit; axe-core and keyboard checks only.
- The CSP is a `<meta>` policy (GitHub Pages cannot set headers); it needs `'unsafe-inline'` for
  JSON-LD blocks.
- `git log -p` shows one public AWS key *ID* inside a captured third-party README (an expired S3
  link). Redacted in the tree, still present in an older commit; not a credential of this project.
