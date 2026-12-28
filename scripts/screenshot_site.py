#!/usr/bin/env python3
"""Render the built site locally and save screenshots + accessibility/layout checks.

Run the static server first:  python3 -m http.server 8123 --directory website
Then:                        python3 scripts/screenshot_site.py

Pages are rendered at several widths; each page is checked for: title, description,
canonical, one H1, parseable JSON-LD, console errors, horizontal overflow, labelled
inputs. Layout shift (CLS) is measured on the tools page after a client-side filter.

Saves PNGs to assets/screenshots/ and a machine report to assets/screenshots/report.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "screenshots"
BASE = "http://localhost:8123"

SHOTS = [
    ("home-desktop", "/", 1280, 900, True, "light"),
    ("home-mobile", "/", 390, 844, True, "light"),
    ("home-dark", "/", 1280, 900, False, "dark"),
    ("home-wide", "/", 2560, 1200, False, "light"),
    ("tools-desktop", "/tools/", 1280, 900, False, "light"),
    ("tools-mobile", "/tools/", 390, 844, False, "light"),
    ("tool-bruno", "/tools/bruno.html", 1280, 900, True, "light"),
    ("tool-bruno-dark", "/tools/bruno.html", 1280, 900, False, "dark"),
    ("category-api-testing", "/categories/api-testing.html", 1280, 900, False, "light"),
    ("comparison-postman", "/comparisons/open-source-postman-alternatives.html", 1280, 900, True, "light"),
    ("collection-mcp", "/collections/mcp-servers-for-developers.html", 1280, 900, True, "light"),
    ("data", "/data/", 1280, 900, True, "light"),
    ("contribute", "/contribute.html", 1280, 900, True, "light"),
    ("embed", "/embed.html", 1280, 900, True, "light"),
    ("docs-agents", "/docs/agents.html", 1280, 900, False, "light"),
]

OVERFLOW_PAGES = ["/", "/tools/", "/tools/bruno.html", "/categories/", "/categories/api-testing.html",
                  "/comparisons/open-source-postman-alternatives.html", "/collections/", "/data/",
                  "/contribute.html", "/docs/listing-policy.html", "/embed.html", "/recent.html"]
WIDTHS = [(320, 700), (360, 700), (768, 900), (1024, 800), (1280, 900), (1920, 1000), (2560, 1200)]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    report = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, path, w, h, full, scheme in SHOTS:
            ctx = browser.new_context(viewport={"width": w, "height": h}, color_scheme=scheme)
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
                        overflow: document.documentElement.scrollWidth > window.innerWidth + 1,
                        images_without_alt: [...document.querySelectorAll('img')].filter(i => !i.hasAttribute('alt')).length,
                        unlabeled_inputs: [...document.querySelectorAll('input,select,textarea')].filter(el => {
                            if (el.type === 'hidden') return false;
                            if (el.getAttribute('aria-label')) return false;
                            if (el.id && document.querySelector('label[for="' + el.id + '"]')) return false;
                            return !el.closest('label');
                        }).length,
                    };
                }"""
            )
            file = OUT / f"{name}.png"
            page.screenshot(path=str(file), full_page=full)
            report.append({"name": name, "path": path, "width": w, **info, "console_errors": errors,
                           "screenshot": str(file.relative_to(ROOT))})
            ctx.close()

        overflow = []
        for path in OVERFLOW_PAGES:
            for w, h in WIDTHS:
                ctx = browser.new_context(viewport={"width": w, "height": h})
                page = ctx.new_page()
                page.goto(BASE + path, wait_until="domcontentloaded")
                bad = page.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")
                if bad["sw"] > bad["iw"] + 1:
                    overflow.append({"path": path, "width": w, "scrollWidth": bad["sw"]})
                ctx.close()

        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        page.add_init_script("""
            window.__cls = 0;
            new PerformanceObserver((list) => {
              for (const e of list.getEntries()) { if (!e.hadRecentInput) window.__cls += e.value; }
            }).observe({type: 'layout-shift', buffered: true});
        """)
        page.goto(BASE + "/tools/", wait_until="networkidle")
        page.fill('input[name="q"]', "pdf")
        page.wait_for_timeout(700)
        cls = page.evaluate("() => window.__cls")
        results_count = page.inner_text("#result-count")
        ctx.close()
        browser.close()

    (OUT / "report.json").write_text(json.dumps({"pages": report, "overflow": overflow, "tools_cls": cls,
                                                 "tools_search_count": results_count}, indent=1), encoding="utf-8")
    for r in report:
        print(f"{r['name']:22s} h1={r['h1']} overflow={r['overflow']} errs={len(r['console_errors'])} ld={r['ld']} -> {r['screenshot']}")
    print("overflow incidents:", overflow[:10], "count", len(overflow))
    print("tools page CLS after filtering:", round(cls, 4), "| result count text:", results_count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
