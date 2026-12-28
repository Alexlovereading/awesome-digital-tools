# Design system — "Quiet Luxury · Contemporary Editorial"

The site is still **Python-generated static HTML** (`scripts/build_site.py`). This folder only adds a
build-time **Tailwind CSS v4** step that compiles `input.css` into `website/assets/style.css`.
No React, no runtime framework, no Tailwind CDN, no external requests.

```
design/
  input.css       design tokens (@theme), base typography, component layer (.btn, .row, .panel, …)
  package.json    devDependency: tailwindcss + @tailwindcss/cli (build time only)
  README.md       this file
```

## Build

```bash
cd design && npm install          # once (node_modules is git-ignored)
npm run build                     # compiles input.css -> ../website/assets/style.css (minified)
cd .. && python3 scripts/build_site.py && python3 -m unittest discover -s tests
```

Rebuild the stylesheet whenever `design/input.css` or the class names emitted by
`scripts/build_site.py` / `website/assets/app.js` change, and commit the generated
`website/assets/style.css` (the site build itself has no Node dependency).

## v2 refinement (2026-12-28, PR #8)

Review verdict was "editorial but newspaper-like"; v2 targets *Contemporary Quiet Luxury*:
- Typography: sentence-case functional UI (nav 15, buttons 15, tags/pills 12, metadata 13); IBM Plex
  Mono only for counters, dates, section numbers; hero 38–72 px (2 lines at every width); section
  headings 26–40 px; body 16–17 px (compact rows 16 px); radius 8 px controls / 12 px cards.
- Homepage: hero rebuilt as copy → search → actions grid (search moved directly under the headline on
  mobile), gold (brushed accent) Search CTA is the single filled hero action; Browse is an outline
  button, Submit is a quiet link; stats moved to a slim 4-column trust band under the hero.
- Recently added: compact rows without index numbers or tag chips (date · pricing · status only),
  descriptions clamped to 2 lines — desktop section 1163 → 643 px (−45%), mobile 1531 → 870 px (−43%).
- Category cards: heading + count + one-sentence description + "Explore →" (tag clouds moved back to
  category detail pages); 2-column compact grid without description on mobile.
- Search panel: 48–52 px controls with search icon, 16 px input text, category select + Search,
  horizontally-wrapped 40/44 px popular chips (no clipped scroller), labels visible.
- Footer: editorial direction kept; column headings and legal row in Manrope (not uppercase mono).

Measured at 1440×900: homepage 5573 → 4138 px (−25.7%), hero 591 → 508 px; at 390×844: homepage
8626 → 5622 px (−34.8%), hero 947 → 778 px. CSS 17.5 → ~41 KB raw / ~9 KB gzip; fonts 78 KB; 0
third-party requests.

## v3 final polish (2026-12-28, PR #8)

- Directory: meta column 21.5 rem, tags + status share one wrapping line, rows 86–109 px at 1440
  (−28% vs 118–139), persistent underline on tool names, focus ring; still editorial rows, not cards.
- Tool page: actions→Facts gap 0 → 36 px, consistent h2 rhythm, facts table as compact two-column
  grid (label 10.5 rem max, 14 px gap instead of full-width space-between).
- Home: chips under "Suggested searches" label, 44 px on mobile, single row desktop, wrap at 320.
- Mobile: header theme toggle ≥376 px, hero→search gap 18 px, 320 px overflow-free.
- Large screens: container 90 rem (1440 px); prose 66 ch; descriptions 68 ch.
- Semantics: pricing model ≠ licence; open source does not imply free (`isAccessibleForFree` only for
  `free`, free filter / MCP `find_free_tools` free-only, facts text "Open source licence — price not
  recorded"); JS/no-JS copy clarified; Hoppscotch self-hosting verified from official docs and consistent.

## v4 final launch pass (2026-12-28)

- Hero 32→72 px fluid (2 lines at 320–2560; 53–56 px cap on 1024–1152 two-column range).
- Header theme toggle always present on mobile: 44 px icon-only moon/sun ≤400 px (text at 401–895 px,
  nav toggle ≥896 px); Menu also icon-only ≤400 px; brand 15.7 px below 400 px.
- `scroll-padding-top` 5.75 rem / `scroll-margin-top` for the sticky header; skip link and tab focus
  clear the 73 px header.
- Container 96 rem → 1440 px content at 1920/2560.
- Embed widget restyled with design tokens (min 48 px input, focus ring, editorial rows).
- Comparison pricing column uses "open source licence"; data page explains pricing.model semantics.

## v5 header controls + theme wipe (2026-12-28)

- Header controls use real inline SVG icons (lucide-style strokes): hamburger → close (X) on menu open,
  moon in light theme, sun in dark theme. Icon-only 44 px buttons ≤480 px (label visually hidden,
  accessible name kept); icon + label ("Menu", "Dark"/"Light") from 481 px to 895 px; desktop nav
  toggle ≥896 px.
- Theme switch runs a circular `clip-path` wipe from the clicked button: an overlay in the outgoing
  background shrinks over 600 ms revealing the incoming theme. Works in both directions; skipped when
  `prefers-reduced-motion: reduce`; overlay removed on finish (no stale layer).
- `app.js` updates the inner `.theme-toggle-text` span instead of replacing button children, and
  repaints labels after the state change (Dark → Light / aria-label follows the current theme).

## Design tokens (mandated palette, WCAG-adjusted where needed)

Light — *Ivory & Champagne*: `--color-bg #F8F6F0`, surface `#FFFEFA`, ink `#171715`,
accent `#A68A56`, muted `#6B6358` (darkened from #746C61 for AA), border `#DED9CF`,
strong gold text `#80663E`. Dark — *Obsidian & Brushed Gold*: bg `#101110`, surface `#1B1C1A`,
ink `#F0EDE5`, accent `#C5AA78`, muted `#AAA79F`, border `#35332D`. Dark mode follows
`prefers-color-scheme` and is overridden by `html[data-theme]` (the header toggle).

Type: **Bodoni Moda** (display serif, 400–900 variable, headings/hero/tool names), **Manrope**
(interface/body, variable), **IBM Plex Mono** (metadata, eyebrows, labels, numbers). Self-hosted
WOFF2 in `website/assets/fonts/` (OFL-1.1, ~78 KB total), `font-display: swap`.

Spacing scale: 4, 8, 12, 16, 24, 32, 48, 64, 80, 96, 128 px via rem utilities/clamps.
Editorial grid: `.ed-grid` = 12 columns desktop (≥64rem), 8 tablet (≥48rem), 4 mobile; content
container 78rem.

## Components (shadcn-style split: semantic tokens → composable classes)

`masthead` (.site-header/.bar/.brand), `.nav` + `.mobile-menu` (native `<details>`), `.theme-toggle`,
`.skip`, `.kicker` (eyebrow), hero (`.hero/.hero-copy/.hero-stats`), `.btn` / `.btn-ghost`,
`.more`, `.field`/`.filters` (search + selects), `.rows`/`.row`/`.row-*` (numbered editorial list),
`.tag`, `.pill` (+`-verified`/`-submitted`/`-archived`), `.panel`, `.grid-2/.grid-3`,
`.cat-list`, `.ledger`/`.facts` (dotted leaders), `.breadcrumbs`, `.pagination`, `.callout`
(+`-warn`), `.table-scroll` + `table`, `.prose` (docs), `.block`/`.block-head` (numbered sections
via CSS counters), `.invite` band, `.site-footer` + `.footer-*`.

Rules encoded here: no shadows on cards (1px hairlines only), radius 2px for controls except
pills/tags (999px), gold used only for accents/eyebrows/links (never body text), one visible
focus ring (`:focus-visible` brass double ring), reduced-motion overrides, print rules.

## Design QA (outside the repo)

`/home/ubuntu/adt-audit/design-preview/` — screenshots; `evidence/design_qa.json` — 15 widths ×
7 pages overflow/touch/font/console audit. Run after any CSS change:

```bash
python3 scripts/a11y_check.py     # axe-core 4.14.1, 34 renders
python3 scripts/html_check.py && python3 scripts/seo_audit.py
python3 scripts/screenshot_site.py   # full set into (git-ignored) assets/screenshots/
```
