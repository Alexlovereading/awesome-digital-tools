# Accessibility review

Automated checks on the last local build (2026-12-28), plus a manual keyboard pass. This is not a
screen-reader audit; see "Not done" at the end.

## axe-core (WCAG 2.2 A/AA + best-practice rules)

`python3 scripts/a11y_check.py` — axe-core **4.14.1**, Chromium, 17 pages × 2 colour schemes
(34 renders), 3,000 px wide viewport, tags `wcag2a wcag2aa wcag21a wcag21aa wcag22aa best-practice`.

- **Result: 0 violations on all 34 renders.**
- Earlier runs found `heading-order` on 10 renders (h1 → h3 inside panels). Fixed by promoting
  panel headings to h2 on the index pages; the check now passes.
- Raw: `reports/a11y-axe.json` (not committed — regenerate with the script).

## Layout and interaction checks

`python3 scripts/screenshot_site.py` (Chromium, 15 screenshots, light/dark, 390/1280/2560 px):

- horizontal overflow: **0 of 84** page × width combinations (12 pages at 320, 360, 768, 1024,
  1280, 1920, 2560 px)
- layout shift after the client-side filter re-renders the list: **CLS 0.0004**
- console errors: **0** on every screenshot page
- one `<h1>` per page, parseable JSON-LD, every form control inside a `<label>`, no `<img>` without
  `alt` (there are no `<img>` elements at all outside the OG card)

`python3 scripts/cross_browser_check.py` — Chromium and Firefox: no overflow at 360/768/1280,
theme toggle works, mobile menu opens and closes with Escape, filter returns results and the empty
state shows for a nonsensical query. **WebKit was not tested**: Playwright's WebKit build needs
system libraries that are not installed on this machine (see `BLOCKERS.md`).

## What is implemented

- Skip link to `#main`; landmarks `header`, `nav`, `main`, `footer`; `aria-current` on the active
  nav item, breadcrumb and pagination page.
- Mobile menu is a `button` with `aria-expanded` / `aria-controls`, closes on Escape and moves
  focus to the first link when opened.
- Visible `:focus-visible` outline on every interactive element; tap targets are at least 24 px
  (the theme toggle and pagination numbers are the smallest).
- Theme: follows `prefers-color-scheme`, with a labelled toggle (`aria-pressed`). Text contrast in
  both themes is checked by axe's colour-contrast rule, which is part of the WCAG AA tag set.
- Forms: every input has a label; errors and result counts are announced with `aria-live="polite"`.
- Tables have `<caption>`, `<th>` in the header row, and scroll inside the page at narrow widths
  rather than forcing horizontal page scroll.
- `prefers-reduced-motion`: the only transition is a 0.12 s hover colour change; nothing moves.
- Pages are usable with JavaScript disabled: search form submits with `GET`, filters on page 1
  work, the list is complete HTML.

## Known gaps

- No screen-reader walkthrough (VoiceOver/NVDA/Orca). Automated rules catch roughly a third of
  real barriers.
- `<details>`-style accordions are not used, so no focus-management edge cases there; the mobile
  menu is the only disclosure widget.
- The embeddable widget (`assets/widget.js`) renders its own input and has no visible label, only
  `aria-label`; tested by hand, not by axe.
