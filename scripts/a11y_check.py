#!/usr/bin/env python3
"""Run axe-core (WCAG 2.2 A/AA rules) against the built site in Chromium, light and dark.

Needs: the local server on :8123 and axe-core at AXE_PATH (default ~/.cache/axe/node_modules/axe-core/axe.min.js).
Writes reports/a11y-axe.json and prints a summary. axe is a machine check, not a substitute
for a screen-reader pass.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
AXE = Path(os.environ.get("AXE_PATH", Path.home() / ".cache/axe/node_modules/axe-core/axe.min.js"))
BASE = "http://localhost:8123"
PAGES = ["/", "/tools/", "/tools/bruno.html", "/categories/", "/categories/api-testing.html", "/collections/",
         "/collections/mcp-servers-for-developers.html", "/comparisons/", "/comparisons/open-source-postman-alternatives.html",
         "/data/", "/contribute.html", "/embed.html", "/recent.html", "/docs/", "/docs/agents.html",
         "/docs/listing-policy.html", "/404.html"]


def main() -> int:
    if not AXE.exists():
        print(f"axe-core not found at {AXE}", file=sys.stderr)
        return 2
    axe_source = AXE.read_text(encoding="utf-8")
    out: dict = {"axe_version": None, "pages": []}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme in ("light", "dark"):
            for path in PAGES:
                ctx = browser.new_context(viewport={"width": 1280, "height": 900}, color_scheme=scheme)
                page = ctx.new_page()
                page.goto(BASE + path, wait_until="networkidle")
                page.add_script_tag(content=axe_source)
                res = page.evaluate(
                    """async () => {
                        const r = await axe.run(document, {
                          runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}
                        });
                        return {version: axe.version, violations: r.violations.map(v => ({
                            id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.length,
                            targets: v.nodes.slice(0,3).map(n => n.target.join(' '))
                        })), passes: r.passes.length, incomplete: r.incomplete.length};
                    }"""
                )
                out["axe_version"] = res["version"]
                out["pages"].append({"path": path, "scheme": scheme, "violations": res["violations"],
                                     "passes": res["passes"], "incomplete": res["incomplete"]})
                ctx.close()
        browser.close()

    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "a11y-axe.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

    bad = [p for p in out["pages"] if p["violations"]]
    ids: dict[str, int] = {}
    for p in out["pages"]:
        for v in p["violations"]:
            ids[v["id"]] = ids.get(v["id"], 0) + 1
    print(f"axe-core {out['axe_version']}: {len(out['pages'])} page renders, {len(bad)} with violations")
    for k, n in sorted(ids.items(), key=lambda x: -x[1]):
        print(f"  {k}: {n}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
