#!/usr/bin/env python3
"""Render the Open Graph / social card (1200x630) as a PNG.

SVG previews are not supported by most social crawlers, so the card is rendered with
Playwright once and committed at website/assets/og.png. Re-run if the headline changes.

    python3 scripts/make_og.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "website" / "assets" / "og.png"
sys.path.insert(0, str(ROOT / "scripts"))
from lib import adt  # noqa: E402

CARD = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
body{width:1200px;height:630px;background:#F8F6F0;color:#171715;font-family:Georgia,"Times New Roman",serif;
     padding:62px 76px;display:flex;flex-direction:column;justify-content:space-between;border-top:10px solid #A68A56}
.brand{font-family:"Helvetica Neue",Arial,sans-serif;font-size:19px;font-weight:600;letter-spacing:.2em;text-transform:uppercase}
.brand span{font-family:"SF Mono",Menlo,monospace;font-size:15px;font-weight:500;letter-spacing:.06em;color:#80663E;margin-left:16px;text-transform:none}
h1{font-size:74px;line-height:1.03;letter-spacing:-.02em;max-width:16ch;font-weight:400}
h1 em{font-style:italic;color:#A68A56}
.kick{font-family:"SF Mono",Menlo,monospace;font-size:15px;letter-spacing:.22em;text-transform:uppercase;color:#80663E;margin-bottom:18px}
.foot{display:flex;justify-content:space-between;align-items:flex-end;font-family:"Helvetica Neue",Arial,sans-serif;font-size:19px;color:#746C61}
.rule{height:1px;background:#DED9CF;margin:24px 0}
b{font-weight:600;color:#171715}
</style></head><body>
<div class="brand">Awesome Digital Tools<span>__SITE__</span></div>
<div><div class="kick">Independent · Sourced · Dated</div><h1>Exceptional tools. <em>Considered choices.</em></h1><div class="rule"></div>
<div class="foot"><div><b>__N__</b> reviewed listings · open source, self-hosted, APIs, MCP</div><div>__LIC__</div></div></div>
</body></html>"""


def main() -> int:
    tools = adt.published_tools()
    verified = sum(1 for t in tools if t["verification"]["status"] == "verified")
    site_host = os.environ.get("ADT_BASE_URL", "https://zer-0ne.github.io/awesome-digital-tools").replace("https://", "").replace("http://", "").rstrip("/")
    html = (CARD.replace("__SITE__", site_host)
                .replace("__N__", str(len(tools))).replace("__LIC__", "CC0 data · MIT code"))
    tmp = ROOT / "reports" / "_og_card.html"
    tmp.parent.mkdir(exist_ok=True)
    tmp.write_text(html, encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        page.goto(tmp.as_uri())
        page.screenshot(path=str(OUT))
        b.close()
    tmp.unlink(missing_ok=True)
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size // 1024} KB ({len(tools)} tools, {verified} verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
