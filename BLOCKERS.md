# Blockers and open issues

Items that cannot be finished without the owner, an external account, or a paid GitHub plan.
Updated 2026-12-28 after remediation.

| # | Item | Why it is blocked | What unblocks it | Owner action? |
|---|---|---|---|---|
| B-1 | Public launch, repo visibility, Pages | Requires explicit owner approval | Approval → flip visibility, install workflows, run deploy | **yes** |
| B-2 | Indexing in Google / Bing | Needs a verified Search Console / Webmaster account and a live URL | Verify domain, submit `sitemap.xml` (or `scripts/indexnow.py --send`) | **yes** |
| B-3 | Official MCP Registry listing | Registry (preview) needs a public package (PyPI) or public remote endpoint | Make repo public, publish `awesome-digital-tools-mcp` to PyPI, fill `packages[]`, `mcp-publisher publish` | **yes** (PyPI account) |
| B-4 | Glama / Smithery / PulseMCP | They index public repositories | B-1 first | **yes** |
| B-5 | AI citation baseline | Cannot cite a private repo; 120 prompts recorded as `null` with reasons | After B-1, sample manually | no |
| B-6 | `screaming-frog` held back | Vendor site returns 403 to automated clients | Manual review | no |
| B-7 | 33 listings have `license: null` | No source states a licence | Contributor updates | no |
| B-8 | 91 listings `maintainer_submitted` (138 unconfirmed claims) | Official text does not mention the claim (mostly `privacy.local_processing` 58, `no_signup` 30, `offline_support` 15) | Vendor clarification or manual review | no |
| B-9 | `pricing.price` null for all 204 | Prices change monthly; not read one by one | Out of scope for v1 | no |
| B-10 | GitHub public search position | Private repo invisible publicly | B-1 | no |
| B-11 | Billing / sponsored listings | By design | Out of scope | **yes** if wanted |
| B-12 | Workflows staged in `ci/workflows/`, not installed | Token has `repo` scope only. Re-confirmed 2026-12-28: pushing a branch containing `.github/workflows/validate.yml` → `refusing to allow a Personal Access Token to create or update workflow … without workflow scope` | Grant `workflow` scope, then copy `ci/workflows/*.yml` → `.github/workflows/`, commit, push, watch the first runs | **yes** (token scope) |
| B-13 | Branch protection on `main` | GitHub 403: "Upgrade to GitHub Pro or make this repository public" | Enable after B-1 (public free repos support protection) or a paid plan | **yes** (B-1) |
| B-14 | WebKit/Safari testing | Playwright WebKit refuses to launch: "Host system is missing dependencies to run browsers"; installing them needs root (`playwright install-deps`) | Run the cross-browser script on macOS or a runner where deps are installed | no (needs root) |
| B-15 | Repo setting `sha_pinning_required: false`, `allowed_actions: all` | Needs repo admin UI/plan; enforcement is currently by convention + tests | Enable in Settings → Actions after launch | **yes** |
| B-16 | 50k website is 907.6 MB vs 500 MB target | Reaching it would mean dropping per-tool pages or structured data; GitHub Pages 1 GB cap → practical ceiling ~50k | Decide hosting (Cloudflare Pages) or accept the ceiling; see `docs/PERFORMANCE.md` | **yes** (strategy) |

## Not blockers, but known limits

- Workflows have never executed on GitHub (B-12). The scripts they call are covered by 128 tests
  including an isolated end-to-end lifecycle test.
- No screen-reader audit; axe-core + keyboard checks only.
- Meta CSP needs `'unsafe-inline'` for JSON-LD blocks; GitHub Pages cannot set headers.
- One public third-party AWS key *ID* remains in git history (redacted at HEAD); not a credential of
  this project.
