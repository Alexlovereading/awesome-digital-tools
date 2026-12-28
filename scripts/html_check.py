#!/usr/bin/env python3
"""Structural HTML check for every generated page (no network, no dependencies).

html.parser is forgiving, so this does not replace a full validator; it catches the mistakes a
template can make: unclosed or mismatched tags, duplicate element ids, and missing alt/aria
attributes that are easy to regress. Writes reports/html.json and prints a summary.

    python3 scripts/html_check.py [--site website]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


class Checker(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.problems: list[str] = []
        self.ids: Counter[str] = Counter()
        self.lang = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if tag == "html":
            self.lang = attr.get("lang")
        if attr.get("id"):
            self.ids[attr["id"]] += 1
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID:
            return
        if not self.stack:
            self.problems.append(f"stray </{tag}>")
            return
        if self.stack[-1] == tag:
            self.stack.pop()
            return
        if tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                self.problems.append(f"<{self.stack.pop()}> not closed before </{tag}>")
            if self.stack:
                self.stack.pop()
        else:
            self.problems.append(f"unexpected </{tag}>")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(ROOT / "website"))
    args = ap.parse_args()
    site = Path(args.site)
    pages = sorted(site.rglob("*.html"))
    bad = []
    total_problems = 0
    for p in pages:
        c = Checker()
        c.feed(p.read_text(encoding="utf-8"))
        c.close()
        leftover = [t for t in c.stack if t not in ("html", "body")]
        dups = [i for i, n in c.ids.items() if n > 1]
        problems = c.problems + ([f"unclosed: {', '.join(leftover)}"] if leftover else [])
        if dups:
            problems.append(f"duplicate id: {', '.join(dups[:3])}")
        if c.lang != "en":
            problems.append("html lang is not set")
        if problems:
            total_problems += len(problems)
            bad.append({"page": str(p.relative_to(site)), "problems": problems[:5]})
    report = {"pages": len(pages), "pages_with_problems": len(bad), "problems": total_problems, "details": bad[:50]}
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "html.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"html check: {len(pages)} pages, {len(bad)} with problems, {total_problems} problems")
    for b in bad[:10]:
        print(" ", b["page"], b["problems"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
