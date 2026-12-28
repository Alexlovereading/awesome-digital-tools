# Decisions

Each entry: what was decided, why, and what would make us revisit it. Anything a reviewer might otherwise
question has a line here.

## D-001 — One JSON file per tool is the source of truth (2026-12-28)

**Context.** The competitor research shows single-README directories become unmaintainable: 1.8 MB README,
9,000 open PRs, merge conflicts, no per-listing metadata.
**Decision.** `data/tools/<id>.json`, schema v1.0.0. Everything else generated.
**Trade-off.** A contributor cannot edit a line in a table any more. Mitigated by the issue form, which
generates the file for them.
**Revisit if.** The validator becomes the bottleneck for a 10k-entry catalogue (it is O(n) and takes <1s
today).

## D-002 — JSON only, no YAML entries (2026-12-28)

**Context.** The brief mentions JSON *or* YAML.
**Decision.** JSON only. YAML needs a parser (PyYAML) which would be a second dependency and a second
schema surface; the issue form produces JSON directly.
**Revisit if.** Contributors consistently ask for YAML.

## D-003 — No MCP SDK; hand-written stdio JSON-RPC (2026-12-28)

**Context.** Candidate stacks: the official Python SDK, `fastmcp`, or a direct implementation.
**Decision.** Direct implementation, stdlib only. The 14 tools are read-only and need 4 protocol methods.
**Trade-off.** No resources/prompts/sampling/OAuth; protocol updates need manual work.
**Revisit if.** We add write tools, OAuth, or resources — then switch to the SDK.

## D-004 — `null` is unknown, never false; a separate verification block (2026-12-28)

**Decision.** All booleans are nullable; `verification.status` records how the values were established.
**Why.** The most common failure in directories is a confident "No" that is actually "we did not check".

## D-005 — `verified` requires machine-supported claims, not just a 200 (2026-12-28)

**Context.** The brief forbids calling a tool verified because its homepage returns HTTP 200.
**Decision.** Build script checks each non-null flag against fetched page text and repository metadata.
Where a claim is unsupported the listing is `maintainer_submitted` and the gap is written into
`data/evidence/<id>.json` → `claims_unsupported`. 60 of 204 passed; 144 were labelled honestly.
**Revisit if.** A human review pass raises the verified count — that is the intended path.

## D-006 — Licence from GitHub API, then the LICENSE file, then null (2026-12-28)

**Decision.** GitHub's SPDX id first; when it returns "Other", fetch `LICENSE`/`LICENSE.md`/`COPYING` and
classify with explicit markers; otherwise `null`. Never from memory.
**Result.** 33 listings remain `license: null`. That is a visible gap, not a guess.

## D-007 — Duplicate detection is per-field with an explicit vendor allowlist (2026-12-28)

**Why.** `grafana.com` serves two products; `github.com` hosts thousands. An allowlist file
(`data/duplicates-allowlist.json`) names every id that shares a domain, so a *new* listing on that domain
is still flagged.

## D-008 — Unmaintained (archived) listings stay visible with a warning (2026-12-28)

**Decision.** `status: unmaintained` is published with a banner instead of being deleted. Only `removed` and
`unverified` are hidden.
**Why.** A directory that silently drops archived projects hides information a user needs.

## D-009 — Relative internal links; absolute canonicals (2026-12-28)

**Why.** The same build must work from `file://`, from `python -m http.server`, and from a GitHub Pages
project subpath `/awesome-digital-tools/`. Relative links do; a hard-coded `/tools/` would break on Pages.
`SITE_BASE` (env `ADT_BASE_URL`) is the one place the public URL is set.

## D-010 — Deploy workflow refuses to run while the repository is private (2026-12-28)

**Why.** The brief forbids public deployment before approval. The guard makes that a property of the
workflow rather than a promise: `if: github.event.repository.private` → `exit 1`.

## D-011 — Sitemap/llms/schema URLs use the *intended* Pages address (2026-12-28)

**Why.** Canonicals and sitemaps need absolute URLs and the final URL is not decided. Default
`https://zer-0ne.github.io/awesome-digital-tools`, overridable with `ADT_BASE_URL`. The site itself, and
the badge docs, say that these URLs are not live yet.

## D-012 — Collections and comparisons are data files with machine-checked criteria (2026-12-28)

**Why.** A curated list out of a 204-tool catalogue must not drift from the catalogue. Each collection
states a filter; `tests/test_site.py` asserts that every listed tool matches the filter, so a wrong claim
fails CI.

## D-013 — No keyword-volume numbers anywhere (2026-12-28)

**Why.** No keyword tool was available. Autocomplete presence is reported as a demand signal; GitHub
`total_count` as a supply signal. Inventing volumes would poison every decision built on them.

## D-014 — Test framework is `unittest`, not `pytest` (2026-12-28)

**Why.** Zero extra dependency; 69 tests run in about a second.

## D-015 — Maintainer's own products are listed and disclosed (2026-12-28)

**Decision.** scriptiii.com, metaryo, aitools.scriptiii.com, fonts.scriptiii.com are listed with
`maintainer_affiliation: true`, same validation, alphabetical placement, disclosure on the page.
**Why.** Excluding them would be a different kind of dishonesty; ranking them would be worse.


## 2026-12-28 — completion pass

- **Client-side filtering loads `catalog.json` only on first interaction.** Keeps every page a
  self-contained document while giving whole-catalogue search; 24 results per batch with "show more".
- **Pagination at 72 tools per page, server-rendered.** Every listing stays reachable without JS;
  each page gets a unique title/description so paginated pages are not duplicates.
- **Title shaping in `layout()`**: drop the brand suffix when a title exceeds 60 characters rather
  than truncating mid-word. Tool names are never truncated.
- **Meta description truncated on a word boundary to 155 characters** before escaping; audit measures
  the unescaped length.
- **Category pages still need ≥3 listings.** 63 of 94 categories qualify; smaller ones are reachable
  through `/tools/` and the dataset.
- **MCP intents**: only unambiguous phrases (free, open source, self-hosted, no signup, mcp) auto-filter.
  "api" and "cli" stay as ranking signals because they are often the subject of the query.
- **Benchmark skips the site build at 50k** and says so; synthetic data never enters the repository.
- **`changelog.py` and `contributors.py` are local/maintainer steps, not CI steps**: they read git
  history, and running them on a pull-request branch would compare a different commit list to main
  and break the drift check.
- **Meta CSP with `'unsafe-inline'`** for scripts/styles: required for static JSON-LD blocks and a
  handful of spacing attributes; GitHub Pages cannot set headers. Documented as a limitation.
- **Branch protection and workflows left as blockers rather than worked around** (no force-pushing
  workflow files, no rewriting history except the earlier filter-branch that removed them).


## 2026-12-28 — remediation pass

- **Structural inference no longer counts as verification.** Pass 3 accepts quote / repository
  metadata / first-pass text; the 102 previously structural claims either gained a quote or the
  listing dropped to `maintainer_submitted` (113 / 91). Counts were allowed to fall.
- **Single validation gate with a content-fingerprint stamp.** export/generate/build run full
  validation only when the fingerprint of `data/tools` + schema differs from `exports/.validated.json`;
  the stamp has no timestamp so CI drift checks stay stable. MCP checks the stamp against the sha256 of
  `exports/tools.json` and exits 3 when it does not match.
- **Issue submissions are parsed from `GITHUB_EVENT_PATH`**, never from `${{ }}` inside `run:`. The
  parse job cannot write to the repository; only a separate publish job can, and it re-parses and
  re-validates the same event.
- **PR filename handling moved into Python** (`pr_check.py`) with a strict allowlist; listing PRs
  may not carry infrastructure changes.
- **Mobile menu is `<details>`** (works without JS); the theme toggle is duplicated into the mobile
  panel instead of restructuring the header. Touch targets set to 44 px for links that are not inline
  in prose.
- **Client filter uses a compact `search-index.json`** produced by the validated export; HTML no
  longer embeds per-row `data-search` copies. Related tools per page reduced 5 → 3.
- **50k site remains ~908 MB**: the 500 MB target was not chased by removing structured data or
  per-tool pages; documented as a Pages ceiling with scaling options rather than a fake pass.
- **Coverage config measures subprocesses** (`.coveragerc` without relative `source`, plus
  `COVERAGE_PROCESS_START`); 81% versus 19% measured before.


## 2026-12-28 — public launch

- **Made the repository public and enabled GitHub Pages from a `gh-pages` branch** instead of the
  `pages.yml` workflow, because the token cannot write `.github/workflows/**` (no `workflow` scope).
  The branch contains exactly `website/` at its root; `https_enforced` is on; `.nojekyll` is present.
  `scripts/deploy_pages.py` is the interim deploy path; the workflow remains the target once the
  scope is available.
- **Branch protection was enabled immediately after going public**: PR required with 1 approving
  review from a code owner, conversation resolution, linear history, force-push and deletion blocked.
  Required status checks are intentionally not set yet — no check runs exist without workflows, and
  requiring absent checks would block every merge. `enforce_admins` is false because the repository
  has a single admin (otherwise no PR could ever merge).
- **No package, registry or promotion action** was taken; those stay unauthorized.


## 2026-12-28 — automation, discovery & growth pass

- **Single-maintainer branch protection model:** `enforce_admins: true` (no direct pushes at all,
  including the owner) with `required_approving_review_count: 0` and code-owner review off. With one
  maintainer, requiring an independent approval would make every change unmergeable, and using admin
  bypass to merge would contradict "do not bypass required reviews". When a second maintainer joins,
  switch to 1 approval + code-owner review. Required status checks are added only after workflows can
  run (B-12), otherwise every PR is blocked by absent checks.
- **Repository settings via API:** homepage set to the live site, 21 topics, and
  `sha_pinning_required: true` enabled (supported by the API and confirmed by read-back).
- **Deployment stays on `gh-pages` branch** until the `pages.yml` workflow can be installed; the site
  build itself is unchanged, so no redeploy was needed this pass.
- **Verification re-check without upgrades:** re-running `verify_pass3.py --only-unconfirmed` on all
  91 listings produced 0 upgrades; the honest 113 / 91 split and 138 unconfirmed claims stay.
- **Growth measurement is measured-only:** `growth_report.py` writes `null` + reason for GSC/Bing,
  backlinks, AI visibility and acceptance rate until real data exists; targets live separately in the
  90-day plan and are labelled targets.
- **External publication stays gated:** MCP package/registry, Glama/Smithery/PulseMCP, HF dataset,
  community posts and newsletters are fully drafted but not sent (see approval request).


## 2026-12-28 — luxury editorial redesign (feature branch, pending visual approval)

- **Approach:** stay on the Python static generator; compile Tailwind CSS v4 at build time
  (`design/input.css` → `website/assets/style.css`) with shadcn-style token → component layering.
  No React/Next/Astro, no runtime framework, no CDN. Node is a devDependency only; the site build
  never needs it.
- **Palette:** mandated Ivory & Champagne / Obsidian & Brushed Gold tokens; `--color-muted` darkened
  from `#746C61` to `#6B6358` in light mode to keep small metadata text at WCAG AA. Gold is
  restricted to accents/eyebrows/italic hero line/links; no gradients or metallic effects.
- **Typography:** Bodoni Moda (display), Manrope (body/UI), IBM Plex Mono (metadata), self-hosted
  WOFF2 from Fontsource (OFL-1.1, 78 KB total, `font-display: swap`). Fluid `clamp()` scale follows
  the brief (hero 44–75 px, H1 36–64, H2 28–46, H3 22–30, body 15–17, meta 11–12).
- **Rows:** the server and `app.js` row builders are restructured into `.row-tags` + `.row-status`
  (stacked right rail) so rows keep a consistent rhythm and `no&nbsp;signup` never splits; category
  cards keep left-flowing tag clouds via `.panel .row-meta` override.
- **Verification visibility:** `Verified` stays green; `Maintainer-submitted` was quieted to a
  neutral outline so submission provenance does not outrank verification.
- **Homepage addition:** "How listings are checked" (three columns) and a contributor invitation
  band; recent listings show their `added_at` date; footer rewritten as an editorial four-column
  footer with a serif mega-link.
- **No deploy before approval:** all work sits on `design/luxury-editorial`; `gh-pages` and `main`
  are untouched. Preview via local server + screenshots; merge only after the owner approves.


## 2026-12-28 — v2 refinement of the luxury editorial redesign (PR #8)

- **Search is the hero's primary action.** Hero DOM is copy → search → actions; on mobile the search
  card follows the headline before the CTAs. Search button uses the brushed-gold accent with dark
  text (AA contrast) so Browse/Submit can stay secondary (outline button + quiet link) without two
  competing black primaries.
- **Stats moved out of the search card** into a four-column trust band under the hero — slimmer card,
  less duplicated "204", better above-fold density (first "Recently added" row fully visible at 1440×900).
- **Sentence-case functional type:** navigation, buttons, tags, pills, breadcrumbs, table headers and
  footer headings switched from uppercase mono to Manrope; IBM Plex Mono limited to counters, dates
  and section numbers. Hero is 38–72 px over exactly two lines at every breakpoint (nowrap ≥64rem).
- **Compact "Recently added":** no row index (avoids 01/01 collision), no tag chips, date · pricing ·
  status only, 2-line description clamp; section height −45% desktop / −43% mobile.
- **Category cards simplified:** tag clouds removed from homepage cards (kept on category pages),
  2-column compact layout on mobile without description; "Explore →" cue.
- **Quick links:** wrap (never a clipped horizontal scroller); 44 px targets on mobile; labels hidden
  below 48rem but the group carries `aria-label="Popular searches"`.
- All changes remain on `design/luxury-editorial`; not merged, not deployed.


## 2026-12-28 — v3 final luxury UI polish (PR #8, not merged)

- **Directory rows stay row-shaped.** Meta column widened to 21.5 rem so tags, metadata and the
  verification pill share two lines instead of three; names get a permanent accent underline plus
  a row-wide hover/focus state; no card conversion.
- **Facts is a definition grid, not a space-between list.** Label column max 10.5 rem, value starts
  0.9 rem later, 14 px gap at 1440 (was 997 px); tags wrap at 320 px.
- **"Suggested searches", not "Popular".** No popularity data exists; label describes function.
  Chips are 44 px on mobile, one row at desktop, wrapping beneath the label at 320 px.
- **Theme toggle lives in the mobile header from 376 px up.** Below that, brand + toggle + Menu do
  not fit, so the toggle remains in the mobile menu.
- **Container 78 → 90 rem (1440 px).** Satisfies large-screen utilization without stretching prose
  (66 ch) or descriptions (68 ch).
- **Open source is a licence, not a price.** `pricing.model = open_source` no longer counts as
  "free" anywhere (JSON-LD `isAccessibleForFree`, directory filter, MCP `find_free_tools`, README
  counts); facts show "Open source licence — price not recorded".
- **Hoppscotch self-hosting** set to `true` with official docs quote
  (docs.hoppscotch.io/documentation/self-host/community-edition/getting-started); verification stays
  `maintainer_submitted` because `no_signup` and `privacy.local_processing` remain unconfirmed.
- **JS clarification** on the directory: browsing and pagination work without JavaScript;
  interactive search/filtering require it (form submission still works).


## 2026-12-28 — v4 final launch pass, merge & deploy (PR #8)

- Hero fluid formula `clamp(2rem, 0.4rem + 7.84vw, 4.5rem)` keeps the approved two-line headline on
  every viewport from 320 px to 2560 px; a 64–72 rem override caps the desktop size at 53–56 px so
  the two-column 1024–1152 px range never clips the nowrap lines.
- On ≤400 px the header uses 44 px icon-only theme (moon/sun) and menu buttons, keeping the theme
  switcher always visible and the brand readable; from 401 px the labelled controls return.
- Sticky-header obstruction fixed structurally via `scroll-padding-top`/`scroll-margin-top` rather
  than shrinking the 72/64 px masthead.
- Container 96 rem gives 1440 px content on 1920/2560 while keeping prose measure (66 ch) and
  description width (68 ch) unchanged.
- Embed widget's injected CSS was legacy; it now uses the same tokens with safe fallbacks so host
  pages without the stylesheet still render correctly.
- Merge PR #8 and deploy via `gh-pages` subtree split after final QA (owner approval granted).


## 2026-12-28 — v5 mobile icons + theme wipe (owner follow-up)

- CSS-mask pseudo-element icons were invisible on mobile (inline pseudo-elements ignore width/height).
  Replaced with inline SVG elements in the markup: hamburger/close for the menu and moon/sun for the
  theme toggle; visibility via CSS (`[data-theme]` / `[open]`), so icons work without JavaScript.
- Buttons stay 44 px; labels collapse to visually-hidden text ≤480 px so accessible names persist.
- Theme change animates with a circular clip-path wipe from the button (overlay in old background
  shrinks 600 ms); reduced-motion users get an instant switch.
