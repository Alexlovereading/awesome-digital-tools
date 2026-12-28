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
