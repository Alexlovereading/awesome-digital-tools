#!/usr/bin/env python3
"""Catalogue audit: what is missing, what is stale, how good is the coverage.

Writes reports/audit.json and prints a short summary. Used by the monthly stale
workflow and by maintainers deciding where the next review pass should go.

  python3 scripts/audit.py --out reports
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import adt  # noqa: E402

FIELDS = ["website", "repository", "documentation", "license", "open_source", "self_hosted", "no_signup",
          "offline_support", "privacy.local_processing", "privacy.account_required", "integrations.api",
          "integrations.cli", "integrations.mcp", "pricing.free_plan"]


def get(entry: dict[str, Any], dotted: str) -> Any:
    node: Any = entry
    for part in dotted.split("."):
        if not isinstance(node, dict):
            return None
        node = node.get(part)
    return node


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="reports")
    args = ap.parse_args(argv)

    tools = adt.published_tools()
    out_dir = adt.ROOT / args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    missing: dict[str, list[str]] = {f: [t["id"] for t in tools if get(t, f) is None] for f in FIELDS}
    stale = [
        {"id": t["id"], "last_checked": t["verification"].get("last_checked")}
        for t in tools if adt.is_stale(t)
    ]
    unmaintained = [t["id"] for t in tools if t.get("status") == "unmaintained"]
    status_counts = Counter(t["verification"]["status"] for t in tools)
    cats = adt.load_categories()
    counts = {c["id"]: sum(1 for t in tools if c["id"] in t["categories"]) for c in cats.values()}
    thin_categories = sorted([(cid, n) for cid, n in counts.items() if n < 3], key=lambda x: x[1])

    report = {
        "generated_at": date.today().isoformat(),
        "tools": len(tools),
        "verification": dict(status_counts),
        "stale": stale,
        "unmaintained": unmaintained,
        "missing_by_field": {f: len(ids) for f, ids in missing.items()},
        "missing_examples": {f: ids[:5] for f, ids in missing.items() if ids},
        "thin_categories": thin_categories,
    }
    (out_dir / "audit.json").write_text(json.dumps(report, indent=1), encoding="utf-8")

    print(f"audit: {len(tools)} tools, verification {dict(status_counts)}, {len(stale)} stale, "
          f"{len(unmaintained)} archived projects")
    worst = sorted(report["missing_by_field"].items(), key=lambda x: -x[1])[:6]
    print("most-missing fields: " + ", ".join(f"{k}={v}" for k, v in worst))
    if stale:
        print("stale ids:", ", ".join(s["id"] for s in stale[:10]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
