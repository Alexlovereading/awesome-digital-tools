# Blockers and open issues

Nothing here is a bug in the repository; these are things that **cannot be finished without the owner** or
without an external account.

| # | Item | Why it is blocked | What unblocks it | Owner action? |
|---|---|---|---|---|
| B-1 | Public launch, repo visibility, Pages | Explicitly requires owner approval (the brief says so) | Owner approval → flip repo public, run the deploy workflow | **yes** |
| B-2 | Indexing in Google/Bing | Needs a verified Search Console / Webmaster account and a live URL | Owner verifies the domain; submit `sitemap.xml` | **yes** |
| B-3 | Official MCP Registry listing | Registry (preview) requires a public package or a public remote endpoint; this server is local stdio only | Publish an npm wrapper for `server.py`, then `mcp-publisher publish` | **yes** (npm account) |
| B-4 | Glama / Smithery / PulseMCP | They require a public repository URL | B-1 first | **yes** |
| B-5 | AI visibility baseline | Cannot cite a private repo / undeployed site; consumer engines also forbid scraping | B-1, then manual sampling of `analytics/AI_BENCHMARK_PROMPTS.json` | no |
| B-6 | 1 listing held back (`screaming-frog`) | Vendor site returns HTTP 403 to automated clients; we will not verify by guessing | Manual review by a maintainer with a browser | no |
| B-7 | 33 listings have `license: null` | GitHub API, the LICENSE file and the vendor page all failed to give a licence | Manual review pass; or a contributor update | no |
| B-8 | 144 listings are `maintainer_submitted` | Machine evidence cannot confirm every flag on a marketing page | Human review pass, one listing per PR | no |
| B-9 | `pricing.price` is null everywhere | Prices move monthly and were not read one by one | Not planned; the pricing *model* is recorded instead | no |
| B-10 | GitHub search position, stars, clones | Private repository: search API hides it and traffic API needs the owner's push token | B-1, then `scripts/measure_visibility.py` | no |
| B-11 | No billing/payment, no sponsored listings | By design; no monetisation exists | Out of scope for v1 | **yes** if wanted |
| B-12 | Workflows are staged in `ci/workflows/`, not `.github/workflows/` | The token used for the build has `repo` scope only; GitHub rejects any change under `.github/workflows/**` without `workflow` scope (confirmed: a normal file created via API returns 201, the same file under `.github/workflows/` returns 404) | Grant `workflow` scope to the token, then `mkdir -p .github/workflows && cp ci/workflows/*.yml .github/workflows/ && git add .github/workflows && git commit -m "ci: install workflows" && git push` — see `ci/README.md` | **yes** (token scope) |

## Not a blocker, but worth knowing

- **GitHub Actions are configured but have not executed** (the repo is private and had no commits when they
  were written). The workflows are YAML-validated and their scripts are covered by tests, but a first
  successful run is unverified — see `TEST_REPORT.md`.
- **`gh auth login` rejected the token** for missing `read:org`. Everything uses the REST API with the
  `repo`-scoped token instead; no workflow depends on `gh auth`.
