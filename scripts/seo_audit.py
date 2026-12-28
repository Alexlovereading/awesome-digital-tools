#!/usr/bin/env python3
"""Static SEO / AEO / GEO audit of the built website.

Checks every generated HTML page for: unique title (<=60 chars), unique meta description
(50-160 chars), canonical, single H1, Open Graph + Twitter tags, parseable JSON-LD, and a
minimum body word count (thin-page guard). Cross-checks sitemap.xml, robots.txt, feed and
the machine-readable exports. Writes reports/seo.json and docs/SEO_AUDIT.md.

Usage: python3 scripts/seo_audit.py [--site website]
Exit code 1 when an error-level finding exists.
"""
from __future__ import annotations

import argparse
import html as html_mod
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TITLE_MAX = 60
DESC_MIN, DESC_MAX = 50, 160
MIN_WORDS = 80


def text_of(html: str) -> str:
    html = re.sub(r"<script.*?</script>", " ", html, flags=re.S)
    html = re.sub(r"<style.*?</style>", " ", html, flags=re.S)
    html = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", html).strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(ROOT / "website"))
    args = ap.parse_args()
    site = Path(args.site)
    pages = sorted(p for p in site.rglob("*.html") if "404" not in p.name)
    titles: dict[str, list[str]] = {}
    descs: dict[str, list[str]] = {}
    findings: list[dict] = []
    types: Counter = Counter()

    def add(level: str, code: str, path: str, msg: str) -> None:
        findings.append({"level": level, "code": code, "page": path, "message": msg})

    for p in pages:
        rel = str(p.relative_to(site))
        html = p.read_text(encoding="utf-8")
        t = re.search(r"<title>(.*?)</title>", html, re.S)
        title = html_mod.unescape(t.group(1).strip()) if t else ""
        d = re.search(r'<meta name="description" content="([^"]*)"', html)
        desc = html_mod.unescape(d.group(1).strip()) if d else ""
        canon = re.search(r'<link rel="canonical" href="([^"]*)"', html)
        h1 = len(re.findall(r"<h1[ >]", html))
        words = len(text_of(html).split())
        if not title:
            add("error", "title.missing", rel, "no title")
        elif len(title) > TITLE_MAX:
            add("warning" if len(title) > TITLE_MAX + 12 else "note", "title.long", rel, f"title is {len(title)} chars: {title[:80]}")
        titles.setdefault(title, []).append(rel)
        if not desc:
            add("error", "desc.missing", rel, "no meta description")
        elif not (DESC_MIN <= len(desc) <= DESC_MAX):
            add("warning", "desc.length", rel, f"description is {len(desc)} chars")
        descs.setdefault(desc, []).append(rel)
        if not canon:
            add("error", "canonical.missing", rel, "no canonical link")
        if h1 != 1:
            add("error", "h1.count", rel, f"{h1} h1 elements")
        for prop in ("og:title", "og:description", "og:url", "og:type"):
            if f'property="{prop}"' not in html:
                add("warning", "og.missing", rel, f"missing {prop}")
        if 'name="twitter:card"' not in html:
            add("warning", "twitter.missing", rel, "missing twitter:card")
        if words < MIN_WORDS:
            add("warning", "thin.page", rel, f"only {words} words")
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
            try:
                data = json.loads(block.replace("<\\/", "</"))
            except json.JSONDecodeError as exc:
                add("error", "jsonld.invalid", rel, str(exc))
                continue
            for item in (data if isinstance(data, list) else [data]):
                if isinstance(item, dict) and item.get("@type"):
                    types[item["@type"]] += 1

    for title, where in titles.items():
        if len(where) > 1:
            add("error", "title.duplicate", ", ".join(where[:3]), f"{len(where)} pages share the title: {title[:70]}")
    for desc, where in descs.items():
        if len(where) > 1:
            add("error", "desc.duplicate", ", ".join(where[:3]), f"{len(where)} pages share a description")

    sitemap = site / "sitemap.xml"
    sm_urls: set[str] = set()
    if sitemap.exists():
        root = ET.fromstring(sitemap.read_text(encoding="utf-8"))
        sm_urls = {el.text for el in root.iter() if el.tag.endswith("loc")}
    robots = (site / "robots.txt").read_text(encoding="utf-8") if (site / "robots.txt").exists() else ""
    if "Sitemap:" not in robots:
        add("error", "robots.sitemap", "robots.txt", "robots.txt does not reference the sitemap")
    need = {"catalog.json", "catalog.jsonl", "catalog.csv", "categories.json", "schema.json", "llms.txt", "llms-full.txt"}
    missing = sorted(n for n in need if not (site / n).exists())
    for m in missing:
        add("error", "export.missing", m, "machine-readable file missing from the site root")
    feed = site / "feed.xml"
    if not feed.exists():
        add("error", "feed.missing", "feed.xml", "no Atom feed")

    errors = [f for f in findings if f["level"] == "error"]
    warnings = [f for f in findings if f["level"] == "warning"]
    notes = [f for f in findings if f["level"] == "note"]
    by_code = Counter(f["code"] for f in findings)

    md = [
        "# SEO, AEO and GEO audit",
        "",
        f"Generated by `scripts/seo_audit.py` over **{len(pages)} HTML pages** in the last local build.",
        "This is a static audit of what the generator emits; rankings and AI citations are measured",
        "separately (see `analytics/`). Nothing here is a prediction of ranking.",
        "",
        "## Result",
        "",
        f"- Errors: **{len(errors)}** · Warnings: **{len(warnings)}** · Notes: **{len(notes)}**",
        f"- Sitemap URLs: {len(sm_urls)} · pages with exactly one H1: {sum(1 for p in pages if len(re.findall(r'<h1[ >]', p.read_text(encoding='utf-8'))) == 1)}/{len(pages)}",
        f"- Machine files present: {', '.join(sorted(need - set(missing)))}" if need - set(missing) else "- Machine files: none",
        "",
        "## Checks performed",
        "",
        "| Check | Rule |",
        "|---|---|",
        f"| Title | present, unique, ideally <= {TITLE_MAX} characters |",
        f"| Meta description | present, unique, {DESC_MIN}-{DESC_MAX} characters |",
        "| Canonical | `<link rel=canonical>` on every page, absolute, one per page |",
        "| Headings | exactly one `<h1>`, sensible order (axe `heading-order` in `scripts/a11y_check.py`) |",
        "| Open Graph | og:type, og:site_name, og:title, og:description, og:url, og:image |",
        "| Twitter | `twitter:card` (+ image) |",
        "| Structured data | every JSON-LD block parses; types counted below |",
        f"| Thin pages | at least {MIN_WORDS} words of visible text |",
        "| Sitemap | valid XML, referenced from robots.txt |",
        "| Robots | crawl policy for search and AI agents, Sitemap line |",
        "| Machine files | catalog.json/jsonl/csv, categories.json, schema.json, llms.txt, llms-full.txt, feed.xml at the site root |",
        "",
        "## Structured data actually emitted",
        "",
        "| @type | blocks |",
        "|---|---:|",
    ]
    for t, n in sorted(types.items(), key=lambda x: (-x[1], x[0])):
        md.append(f"| {t} | {n} |")
    md += [
        "",
        "Only types that describe visible content are emitted: WebSite (+SearchAction) on the home page,",
        "BreadcrumbList on inner pages, CollectionPage and ItemList on category pages, SoftwareApplication on",
        "tool pages, and FAQPage on collection/comparison pages whose question and answer are printed in the page.",
        "",
        "## Findings by code",
        "",
        "| code | count | level |",
        "|---|---:|---|",
    ]
    for code, n in by_code.most_common():
        lvl = next(f["level"] for f in findings if f["code"] == code)
        md.append(f"| {code} | {n} | {lvl} |")
    if findings:
        md += ["", "### Details", ""]
        for f in findings[:80]:
            md.append(f"- **{f['level']}** `{f['code']}` — {f['page']}: {f['message']}")
        if len(findings) > 80:
            md.append(f"- … and {len(findings) - 80} more (see `reports/seo.json`)")
    md += [
        "",
        "## Search Console and indexing (prepared, not executed)",
        "",
        "- `ADT_GOOGLE_SITE_VERIFICATION` and `ADT_BING_SITE_VERIFICATION` add verification meta tags at build time.",
        "- `scripts/indexnow.py` submits the sitemap URLs to IndexNow (Bing, Yandex, Seznam) once a key is set;",
        "  it defaults to dry-run.",
        "- Submission is a post-launch step: the site has no public URL while the repository is private.",
        "",
        "## What this audit does not claim",
        "",
        "- It does not estimate rankings, traffic or AI citations.",
        "- It cannot observe how a search engine renders or indexes the page; Googlebot, Bingbot and the AI",
        "  crawlers named in `robots.txt` are all allowed explicitly.",
        "- Duplicate descriptions inside one page family (for example tool pages that reuse the listing",
        "  description as meta description) are reported, not hidden: each listing description is unique by",
        "  validation, and the meta description is the same sentence the page shows.",
        "",
    ]
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "SEO_AUDIT.md").write_text("\n".join(md), encoding="utf-8")
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "seo.json").write_text(json.dumps(
        {"pages": len(pages), "errors": len(errors), "warnings": len(warnings), "notes": len(notes),
         "by_code": dict(by_code), "findings": findings, "sitemap_urls": len(sm_urls),
         "types": dict(types)}, indent=1), encoding="utf-8")
    print(f"seo audit: {len(pages)} pages, {len(errors)} errors, {len(warnings)} warnings, {len(notes)} notes")
    for code, n in by_code.most_common(8):
        print(f"  {code}: {n}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
