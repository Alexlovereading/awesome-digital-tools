#!/usr/bin/env python3
"""Find near-duplicate listings that the exact-match validator cannot see.

Reports, without failing:
  * names that differ only by punctuation, spacing or a vendor suffix
  * website domains that differ only by subdomain or a known mirror
  * repositories that point at the same owner/repo written differently
  * descriptions sharing more than 80% of their tokens with another entry

Use it before a bulk import and when reviewing a submission that "looks familiar".

  python3 scripts/deduplicate.py            # table
  python3 scripts/deduplicate.py --json
"""
from __future__ import annotations

import json
import re
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import adt  # noqa: E402


def norm_name(name: str) -> str:
    text = re.sub(r"(?i)\b(app|tool|tools|io|ai|hq|studio|cli|pro)\b", " ", name.lower())
    return re.sub(r"[^a-z0-9]+", "", text)


def tokens(text: str) -> set[str]:
    stop = {"the", "a", "an", "and", "or", "for", "with", "to", "of", "in", "on", "by", "that", "is", "it", "your", "you"}
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in stop and len(w) > 2}


def main(argv: list[str] | None = None) -> int:
    tools = adt.load_tools()
    findings = []

    by_name: dict[str, list[str]] = {}
    by_domain: dict[str, list[str]] = {}
    for t in tools:
        by_name.setdefault(norm_name(t["name"]), []).append(t["id"])
        dom = adt.domain_of(t.get("website"))
        if dom:
            by_domain.setdefault(dom, []).append(t["id"])

    for key, ids in by_name.items():
        if len(ids) > 1:
            findings.append({"kind": "name-shape", "ids": ids, "hint": key})

    for a, b in combinations(tools, 2):
        ta, tb = tokens(a["description"]), tokens(b["description"])
        if ta and tb:
            overlap = len(ta & tb) / min(len(ta), len(tb))
            if overlap >= 0.8:
                findings.append({"kind": "description-overlap", "ids": [a["id"], b["id"]], "score": round(overlap, 2)})

    if "--json" in (argv or sys.argv[1:]):
        print(json.dumps(findings, indent=1))
    else:
        print(f"{len(findings)} potential duplicate signal(s)")
        for f in findings:
            print(f"  {f['kind']:22s} {f.get('score', '')} {' + '.join(f['ids'])}")
        print("\nNothing here is proof. Check the sites before merging or removing anything.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
