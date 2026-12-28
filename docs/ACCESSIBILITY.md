# Accessibility and design QA — luxury editorial redesign

**Last QA run:** 2026-12-28 (v2 refinement) on the `design/luxury-editorial` feature branch (not yet deployed).

## Automated results

| Check | Result |
|---|---|
| axe-core 4.14.1 (WCAG 2.2 A/AA + best-practice), 17 pages × light/dark = 34 renders | **0 violations** |
| Responsive overflow: 15 widths (320, 360, 375, 390, 414, 480, 640, 768, 820, 1024, 1280, 1440, 1536, 1920, 2560) × 7 page types | **0 document overflow, 0 protruding elements** |
| Touch targets < 24 × 24 px at 390 px (all links/buttons/inputs/summary) | **0 undersized** |
| Console / page errors (desktop, mobile, dark) | **0** |
| Fonts loaded: Bodoni Moda, Manrope, IBM Plex Mono; external requests | loaded · **0 third-party requests** |
| `html_check.py` (295 pages) | **0 problems** |
| `seo_audit.py` (294 pages) | **0 errors, 0 warnings, 0 notes** |
| CLS (Chromium, homepage load) | **0.010** (good) |
| Keyboard: theme toggle (buttons), `<details>` menu (Escape / click-outside), visible `:focus-visible` double brass ring, skip link | manual + Playwright checks |

## Browser matrix

| Engine | Result |
|---|---|
| Chromium 143 | PASS — overflow 0, theme toggle, menu, search (`pdf` → 10 tools), fonts, dark mode |
| Firefox 146 | PASS — fonts loaded, overflow 0, theme toggle → dark, search `pdf` → 10 tools |
| WebKit | **NOT TESTED** — Playwright WebKit cannot launch on this host (missing system libs; needs root) |

## Design system (see `design/README.md`)

- Palette: light Ivory & Champagne (`#F8F6F0` bg, `#FFFEFA` surface, `#171715` ink, `#A68A56` accent,
  `#80663E` strong gold, `#DED9CF` border; muted darkened to `#6B6358` for AA); dark Obsidian &
  Brushed Gold (`#101110`, `#1B1C1A`, `#F0EDE5`, `#C5AA78`, `#AAA79F`, `#35332D`).
- Type: Bodoni Moda (display), Manrope (body/interface), IBM Plex Mono (technical metadata only);
  self-hosted WOFF2 (78 KB total, OFL-1.1, `website/assets/fonts/LICENSES.md`), `font-display: swap`.
  Fluid scale: hero 38–72 px, section headings 26–40 px, tool titles 18–22 px, body 16–17 px,
  navigation/buttons 15 px, metadata 12–13 px, eyebrow 12 px; sentence-case navigation, buttons,
  tags, pills, breadcrumbs and table headers (uppercase reserved for the eyebrow and footer brand).
- Layout: 12/8/4 column editorial grid (`.ed-grid`), 4→128 px spacing scale, 2 px radii,
  hairline rules instead of shadows, numbered sections via CSS counters, numbered tool rows.
- Homepage hero: asymmetric 7.5/4.5 grid — editorial headline left, search module right (search
  field + category + gold Search CTA + popular chips + stats band beneath the hero).
- Components: masthead, nav + `<details>` mobile menu, theme toggle, kicker, hero, buttons,
  filters/fields, tool rows, tags, verification pills, panels, ledger/facts dotted leaders,
  breadcrumbs, pagination, callouts, tables (`.table-scroll`), prose, invitation band, editorial
  footer with mega-link, 404/empty/error states.
- Reduced motion: transitions/animations collapsed under `prefers-reduced-motion`;
  `html { scroll-behavior: auto }`. Print styles hide chrome.
- Progressive enhancement unchanged: all content in HTML; search/filter needs JS and says so;
  the `<details>` menu works without JS; theme follows system preference without JS.

## Known gaps

- No screen-reader (VoiceOver/NVDA/Orca) walkthrough; axe covers roughly a third of real barriers.
- WebKit/Safari untested (issue #4).
- Very long single-word tool names at 320 px were spot-checked only through the overflow suite.


## v3 polish pass (2026-12-28)

- **320 → 2560 verified**: overflow 0 across 15 widths × 9 page types (including 320 px on tool
  detail and directory pages); `facts` category tags wrap inside the value column at 320 px.
- **Directory rows** tightened: 1440 px row height 118–139 → **86–109 px**, page height 10,279 →
  **8,119 px** (−21%); baseline alignment kept across number / name / description / meta columns;
  names carry a permanent underline (accent 72%) plus row-wide hover and 2 px focus ring; status
  pill and metadata now share a wrapping right-aligned line instead of three stacked rows.
- **Tool detail**: 36 px gap between the primary actions and the Facts heading (was 0 px);
  36 px consistent rhythm between `.wrap > h2` sections; Facts rows are a two-column grid
  (label min 6.5–10.5 rem, value beside it, 14 px gap — was 997 px of space-between at 1440),
  left-aligned values; category tags wrap at narrow widths.
- **Homepage search**: chips sit under a "Suggested searches" label (no popularity claim);
  all four chips render on one row at 1440/1920/2560 and 390 (44 px targets); 320 px wraps
  cleanly instead of clipping.
- **Mobile header**: theme toggle is a direct 44 px header control from 390 px up (hidden below
  376 px where the brand + toggle + Menu would not fit; the toggle stays in the mobile menu);
  hero gap to search reduced 24 → 18 px; 320 px home 6,472 px, no overflow.
- **Large screens**: editorial container 78 rem → **90 rem (1440 px)**; content width capped at
  1344 px at 1920 and 2560 (centred); prose measure remains 66 ch; descriptions capped at 68 ch.
- **Content semantics**: pricing model is never treated as licence or as "free"; `isAccessibleForFree`
  only for `pricing.model = free`; "free" filter and `find_free_tools` use `free` only; tool facts
  read "Open source licence — price not recorded"; directory copy states browsing/pagination work
  without JS while interactive search and filtering require JS; Hoppscotch `self_hosted` = yes,
  backed by official self-host documentation (comparison prose and table now agree).


## v4 final launch pass (2026-12-28)

- **Narrow mobile typography**: hero now scales fluidly from **32 px @320 → 37 px @390 → 72 px @1440**
  (2-line headline at every width, verified 320–2560). The 1024–1152 px two-column range caps at
  53–56 px so the headline never overflows its column. Eyebrow tracking drops to 0.1em below 480 px.
- **Mobile theme switcher always visible**: 44 px control in the header at every width; at ≤400 px it
  is an icon-only moon/sun button (masked SVG, dark theme flips to sun) with an accessible name
  (`aria-label="Switch colour theme"`) and text state. Menu becomes a 44 px icon button ≤400 px.
- **Sticky header**: `html { scroll-padding-top: 5.75rem }` + `[id] { scroll-margin-top }`; skip link
  lands at 93 px with the 73 px header clear; tab focus never lands under the header.
- **Large screens**: container 96 rem (1536 px outer) → **1440 px content** at 1920 and 2560,
  centred; prose stays 66 ch, descriptions 68 ch, hero 72 px.
- **Remaining design-system gap closed**: the embed widget (widget.js) now ships its own token-based
  styles (48 px input, 8 px radius, focus ring, editorial list rows, accent-soft mark) instead of
  legacy grey/blue defaults; footer legal row spaced; comparison pricing column reads
  "open source licence"; data page documents pricing.model vs licence; verified on all 16 page
  types in light and dark.
- Final gate: 128 tests OK (1 skip), html_check 295 pages 0 problems, seo_audit 0/0/0, axe 0/34,
  overflow 0 across 320–2560, touch 0, console 0, Firefox smoke pass, widget search returns results.
