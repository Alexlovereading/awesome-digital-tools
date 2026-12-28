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
