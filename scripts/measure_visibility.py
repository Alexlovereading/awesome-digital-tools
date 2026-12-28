#!/usr/bin/env python3
"""Record visibility measurements. Writes analytics/visibility_<date>.json.

Two kinds of measurement, both real:

  1. GitHub (works now, even private):
       - repository stats (stars, forks, watchers, subscribers)
       - clones and views for the last 14 days (needs push access; owner token only)
       - GitHub search: does the repository appear for each tracked query, at what position
  2. Answer engines: NOT automated here. Consumer interfaces forbid scraping and results are
     non-deterministic. Use analytics/AI_BENCHMARK_PROMPTS.json and record manually.

Usage:
  GH_TOKEN=... python3 scripts/measure_visibility.py
  python3 scripts/measure_visibility.py --queries-only     # skip traffic endpoints

Nothing in this script posts, promotes or changes the repository.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "Zer-0ne/awesome-digital-tools"
API = "https://api.github.com"

TRACKED = [
    "awesome digital tools",
    "awesome digital tools in:name",
    "digital tools directory",
    "awesome free tools",
    "free online tools",
    "self-hosted software list",
    "public api directory",
    "agent tools directory",
    "developer tools list",
    "useful software tools",
]


def get(path: str, token: str, accept: str = "application/vnd.github+json"):
    req = urllib.request.Request(API + path, headers={
        "Authorization": f"Bearer {token}", "Accept": accept,
        "User-Agent": "adt-visibility", "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
        return json.loads(raw) if accept.endswith("json") else raw.decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return {"_error": f"http {exc.code}"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--queries-only", action="store_true")
    args = ap.parse_args(argv)
    token = os.environ.get("GH_TOKEN") or os.environ.get("GH_API_KEY") or ""
    if not token:
        print("GH_TOKEN is required", file=sys.stderr)
        return 2

    report: dict = {"measured_at": date.today().isoformat(), "repo": REPO, "queries": [], "traffic": {}}

    repo = get(f"/repos/{REPO}", token)
    if "_error" in repo:
        report["repo_error"] = repo["_error"]
    else:
        report["repository"] = {
            "private": repo.get("private"), "stars": repo.get("stargazers_count"),
            "forks": repo.get("forks_count"), "watchers": repo.get("subscribers_count"),
            "open_issues": repo.get("open_issues_count"), "pushed_at": repo.get("pushed_at"),
        }

    for q in TRACKED:
        time.sleep(2.5)  # search API: 30 requests/min authenticated
        d = get(f"/search/repositories?q={urllib.parse.quote(q)}&sort=stars&order=desc&per_page=100", token)
        if "_error" in d:
            report["queries"].append({"query": q, "error": d["_error"]})
            continue
        names = [i["full_name"] for i in d.get("items", [])]
        pos = names.index(REPO) + 1 if REPO in names else None
        report["queries"].append({
            "query": q, "total_count": d.get("total_count"), "our_position": pos,
            "in_top_100": pos is not None,
            "note": "private repository: GitHub returns it only to authenticated users with access, so this position is not what a public searcher sees" if repo.get("private") else None,
        })

    if not args.queries_only:
        for key in ("views", "clones"):
            d = get(f"/repos/{REPO}/traffic/{key}", token)
            report["traffic"][key] = d if "_error" in d else {"count": d.get("count"), "uniques": d.get("uniques"), "days": len(d.get("views", d.get("clones", [])))}

    out = ROOT / "analytics" / f"visibility_{date.today().isoformat()}.json"
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"wrote {out}")
    for row in report["queries"]:
        print(f"  {row['query']:34s} position={row.get('our_position')} total={row.get('total_count')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
