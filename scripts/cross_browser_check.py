#!/usr/bin/env python3
"""Run the site in every installed Playwright browser and report layout/interaction problems.

Needs the local server:  python3 -m http.server 8123 --directory website
Checks: horizontal overflow at three widths, console errors, theme toggle, mobile menu,
and the tools filter on each engine. Browsers that are not installed are reported as skipped
(they are not silently treated as passing).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://localhost:8123"
PAGES = ["/", "/tools/", "/tools/bruno.html", "/categories/api-testing.html", "/data/", "/contribute.html"]
WIDTHS = [(360, 720), (768, 900), (1280, 900)]
ENGINES = ["chromium", "firefox", "webkit"]


def main() -> int:
    results = {}
    with sync_playwright() as p:
        for engine in ENGINES:
            try:
                browser = getattr(p, engine).launch()
            except Exception as exc:  # noqa: BLE001
                results[engine] = {"status": "skipped", "reason": str(exc).splitlines()[0][:160]}
                continue
            out = {"status": "ok", "errors": [], "overflow": [], "checks": {}}
            for w, h in WIDTHS:
                ctx = browser.new_context(viewport={"width": w, "height": h})
                page = ctx.new_page()
                page.on("pageerror", lambda e: out["errors"].append(str(e)))
                for path in PAGES:
                    page.goto(BASE + path, wait_until="networkidle")
                    bad = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth + 1")
                    if bad:
                        out["overflow"].append({"path": path, "width": w})
                ctx.close()
            ctx = browser.new_context(viewport={"width": 1280, "height": 900})
            page = ctx.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            before = page.get_attribute("html", "data-theme")
            page.click(".js-theme-toggle")
            after = page.get_attribute("html", "data-theme")
            out["checks"]["theme_toggle"] = bool(before != after and after)
            ctx.close()
            ctx = browser.new_context(viewport={"width": 390, "height": 844})
            page = ctx.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            page.click("#menu-btn")
            out["checks"]["mobile_menu_opens"] = page.is_visible("#mobile-nav")
            page.keyboard.press("Escape")
            out["checks"]["mobile_menu_escapes"] = not page.is_visible("#mobile-nav")
            ctx.close()
            ctx = browser.new_context(viewport={"width": 1280, "height": 900})
            page = ctx.new_page()
            page.goto(BASE + "/tools/", wait_until="networkidle")
            page.fill('input[name="q"]', "pdf")
            page.wait_for_timeout(800)
            out["checks"]["filter_pdf"] = page.inner_text("#result-count")
            page.fill('input[name="q"]', "zzzzzz-no-such-tool")
            page.wait_for_timeout(600)
            out["checks"]["empty_state_visible"] = page.is_visible("#no-results")
            ctx.close()
            browser.close()
            results[engine] = out
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "cross-browser.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    for engine, r in results.items():
        print(engine, "->", r["status"], r.get("checks"), "overflow:", len(r.get("overflow", [])), "errors:", len(r.get("errors", [])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
