#!/usr/bin/env python3
"""Render the built site locally and save screenshots + basic accessibility/HTML checks.

Run the static server first:  python3 -m http.server 8123 --directory website
Then:                        python3 scripts/screenshot_site.py

This is a QA helper, not part of the build. It reports, for each page:
  * title, meta description, canonical, h1 count
  * whether JSON-LD parses
  * console errors
and saves PNGs into assets/screenshots/.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "screenshots"
BASE = "http://localhost:8123"

PAGES = [
    ("home", "/", 1280, 900, True),
    ("home-mobile", "/", 390, 844, True),
    ("tools", "/tools/", 1280, 900, False),
    ("tool-bruno", "/tools/bruno.html", 1280, 900, True),
    ("category-api-testing", "/categories/api-testing.html", 1280, 900, True),
    ("comparison-postman", "/comparisons/open-source-postman-alternatives.html", 1280, 900, True),
    ("collection-mcp", "/collections/mcp-servers-for-developers.html", 1280, 900, True),
    ("data", "/data/", 1280, 900, True),
    ("docs-agents", "/docs/agents.html", 1280, 900, True),
    ("home-dark", "/", 1280, 900, False),
]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    report = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, path, w, h, full in PAGES:
            ctx = browser.new_context(viewport={"width": w, "height": h}, color_scheme="dark" if name.endswith("dark") else "light")
            page = ctx.new_page()
            errors: list[str] = []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto(BASE + path, wait_until="networkidle")
            info = page.evaluate(
                """() => {
                    const t = document.querySelector('title');
                    const d = document.querySelector('meta[name=description]');
                    const c = document.querySelector('link[rel=canonical]');
                    const lds = [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => {
                        try { JSON.parse(s.textContent); return 'ok'; } catch (e) { return 'BAD'; }
                    });
                    return {
                        title: t ? t.textContent : null,
                        description: d ? d.getAttribute('content') : null,
                        canonical: c ? c.getAttribute('href') : null,
                        h1: document.querySelectorAll('h1').length,
                        ld: lds,
                        lang: document.documentElement.lang,
                        images_without_alt: [...document.querySelectorAll('img')].filter(i => !i.hasAttribute('alt')).length,
                        links: document.querySelectorAll('a[href]').length,
                    };
                }"""
            )
            file = OUT / f"{name}.png"
            page.screenshot(path=str(file), full_page=full)
            entry = {"name": name, "path": path, **info, "console_errors": errors, "screenshot": str(file.relative_to(ROOT))}
            report.append(entry)
            ctx.close()
        browser.close()
    (ROOT / "assets" / "screenshots" / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    for r in report:
        print(f"{r['name']:22s} h1={r['h1']} ld={r['ld']} errs={len(r['console_errors'])} -> {r['screenshot']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
