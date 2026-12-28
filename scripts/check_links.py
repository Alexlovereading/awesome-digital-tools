#!/usr/bin/env python3
"""Check that listed URLs still respond.

Every request goes through scripts/lib/net.py, which blocks private IPs, non-HTTPS
schemes, IP literals, URL shortener hosts and more than four redirects. Requests are
rate limited and bounded so a scheduled run cannot hammer anyone's site.

Usage
  python3 scripts/check_links.py            # check every website + repository
  python3 scripts/check_links.py --limit 50 # sample for a quick run
  python3 scripts/check_links.py --json     # machine readable, writes reports/link-check.json
  python3 scripts/check_links.py --entry data/tools/bruno.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import adt, net  # noqa: E402

RATE_SECONDS = 0.4  # per worker, keeps bursts gentle
CONCURRENCY = 4


def check(url: str) -> dict[str, Any]:
    time.sleep(RATE_SECONDS)
    r = net.fetch(url, timeout=15)
    return {
        "url": url,
        "status": r.status,
        "ok": r.ok,
        "final_url": r.final_url,
        "error": r.error,
        "elapsed_ms": r.elapsed_ms,
        "title": r.title[:120],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--entry", help="check one entry file")
    ap.add_argument("--soft", action="store_true", help="always exit 0 (record results only)")
    args = ap.parse_args(argv)

    if args.entry:
        entries = [adt.load_json(Path(args.entry))]
    else:
        entries = adt.load_tools()
    if args.limit:
        entries = entries[: args.limit]

    targets: list[tuple[str, str, str]] = []
    for t in entries:
        targets.append((t["id"], "website", t["website"]))
        if t.get("repository"):
            targets.append((t["id"], "repository", t["repository"]))

    results: dict[str, list[dict[str, Any]]] = {}
    with ThreadPoolExecutor(max_workers=CONCURRENCY) as pool:
        futures = {pool.submit(check, url): (tid, kind) for tid, kind, url in targets}
        for fut in futures:
            tid, kind = futures[fut]
            res = fut.result()
            results.setdefault(tid, []).append({**res, "kind": kind})

    broken = []
    for tid, rows in results.items():
        for row in rows:
            if not row["ok"]:
                broken.append({"id": tid, "kind": row["kind"], **row})

    report = {
        "checked_at": date.today().isoformat(),
        "entries": len(entries),
        "urls": len(targets),
        "ok": sum(1 for r in results.values() for x in r if x["ok"]),
        "broken": broken,
    }
    reports = adt.ROOT / "reports"
    reports.mkdir(exist_ok=True)
    (reports / "link-check.json").write_text(json.dumps(report, indent=1), encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=1))
    else:
        print(f"checked {report['urls']} URLs across {report['entries']} entries: {report['ok']} ok, {len(broken)} failed")
        for b in broken:
            print(f"  {b['id']:28s} {b['kind']:10s} {b['status'] or '-':>4} {b['error'][:60]:60s} {b['url']}")
    return 0 if (args.soft or not broken) else 1


if __name__ == "__main__":
    raise SystemExit(main())
