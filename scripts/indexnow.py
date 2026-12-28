#!/usr/bin/env python3
"""Submit site URLs to IndexNow (Bing, Yandex, Seznam, Naver) after launch.

IndexNow needs a key file at https://host/<key>.txt containing the key itself. This script
writes `website/<key>.txt` from the INDEXNOW_KEY environment variable and POSTs the URL list
to api.indexnow.org. Default mode is DRY RUN: nothing is sent unless --send is passed.

    INDEXNOW_KEY=... python3 scripts/indexnow.py            # preview, writes key file
    INDEXNOW_KEY=... python3 scripts/indexnow.py --send     # real submission

Only run this once the site is publicly reachable. Submitting a private URL wastes the quota
and tells search engines the host is not ready.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from lib import adt  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true", help="actually POST to IndexNow")
    ap.add_argument("--limit", type=int, default=10000)
    args = ap.parse_args()
    key = os.environ.get("INDEXNOW_KEY", "").strip()
    if not key or not re.fullmatch(r"[A-Za-z0-9-]{8,128}", key):
        print("INDEXNOW_KEY missing or malformed (8-128 chars, letters/digits/hyphen). Nothing sent.")
        return 2
    site = ROOT / "website"
    (site / f"{key}.txt").write_text(key, encoding="utf-8")
    sitemap = site / "sitemap.xml"
    urls = re.findall(r"<loc>(.*?)</loc>", sitemap.read_text(encoding="utf-8"))[: args.limit]
    host = adt.SITE_BASE.split("//", 1)[1].split("/", 1)[0]
    payload = {"host": host, "key": key, "keyLocation": f"{adt.SITE_BASE}/{key}.txt", "urlList": urls}
    print(f"{len(urls)} URLs for host {host}; key file written to website/{key}.txt")
    if not args.send:
        print("dry run — pass --send to POST to https://api.indexnow.org/indexnow")
        return 0
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - fixed https endpoint
        print("IndexNow response:", resp.status)
    return 0


if __name__ == "__main__":
    sys.exit(main())
