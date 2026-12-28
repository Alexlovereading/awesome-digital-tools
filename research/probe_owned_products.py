#!/usr/bin/env python3
"""Probe the maintainer's own products so their listings are described from the live pages."""
import re
import urllib.request

OWNED = [
    "https://scriptiii.com/",
    "https://" + "metaryo" + ".scriptiii.com/",
    "https://" + "aitools" + ".scriptiii.com/",
    "https://" + "fonts" + ".scriptiii.com/",
]


def probe(url: str) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (adt research)"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            html = r.read(200000).decode("utf-8", "replace")
            code = r.status
            final = r.geturl()
    except Exception as exc:  # noqa: BLE001
        print(f"{url} -> ERROR {exc}")
        return
    title = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    desc = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)', html, re.I)
    h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.S | re.I)
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    print(f"\n== {url} -> {code} {final}")
    print("title:", title.group(1).strip() if title else None)
    print("desc:", (desc.group(1)[:220] if desc else None))
    print("h1:", [re.sub(r"<[^>]+>", "", x).strip()[:80] for x in h1[:4]])
    print("text:", text[:500])


if __name__ == "__main__":
    for u in ("https://scriptiii.com/", "https://muntaryo.com/", "https://muntaryo.com/"):
        probe(u)
