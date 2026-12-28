#!/usr/bin/env python3
"""Measure PR acceptance patterns + README structure of the strongest competitor lists.

Everything is pulled live from the GitHub API / raw.githubusercontent.com.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "research" / "raw"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GH_API_KEY") or ""
H = {"Accept": "application/vnd.github+json", "User-Agent": "adt-research"}
if TOKEN:
    H["Authorization"] = f"Bearer {TOKEN}"

TARGETS = [
    "public-apis/public-apis",
    "awesome-selfhosted/awesome-selfhosted",
    "awesome-foss/awesome-sysadmin",
    "agarrharr/awesome-cli-apps",
    "punkpeye/awesome-mcp-servers",
    "ripienaar/free-for-dev",
    "e2b-dev/awesome-ai-agents",
    "steven2358/awesome-generative-ai",
    "modelcontextprotocol/registry",
    "Lissy93/awesome-privacy",
]


def get(url: str, raw: bool = False):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "adt-research", **({"Authorization": H["Authorization"]} if "api.github" in url else {})} if not raw else {"User-Agent": "adt-research"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
                return data.decode("utf-8", "replace") if raw else json.loads(data or b"null")
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                time.sleep(20)
                continue
            sys.stderr.write(f"{e.code} {url}\n")
            return None
        except Exception as e:  # pragma: no cover
            sys.stderr.write(f"{e} {url}\n")
            time.sleep(3)
    return None


def search_count(q: str) -> int | None:
    d = get(f"https://api.github.com/search/issues?q={urllib.parse.quote(q)}&per_page=1")
    return d.get("total_count") if d else None


def main() -> int:
    (RAW / "readmes").mkdir(parents=True, exist_ok=True)
    out = {}
    for full in TARGETS:
        now = datetime.now(timezone.utc)
        d90 = (now - timedelta(days=90)).strftime("%Y-%m-%d")
        d365 = (now - timedelta(days=365)).strftime("%Y-%m-%d")
        row = {
            "prs_merged_total": search_count(f"repo:{full} type:pr is:merged"),
            "prs_merged_90d": search_count(f"repo:{full} type:pr is:merged merged:>{d90}"),
            "prs_open": search_count(f"repo:{full} type:pr is:open"),
            "issues_open": search_count(f"repo:{full} type:issue is:open"),
            "issues_closed_90d": search_count(f"repo:{full} type:issue is:closed closed:>{d90}"),
            "external_prs_merged_365d": search_count(
                f"repo:{full} type:pr is:merged merged:>{d365} -author:{full.split('/')[0]}"
            ),
        }
        # README structure
        name = full.split("/")[1]
        readme = None
        for fn in ("README.md", "readme.md", "README.rst"):
            readme = get(f"https://raw.githubusercontent.com/{full}/HEAD/{fn}", raw=True)
            if readme and not readme.startswith("404"):
                break
            readme = None
        if readme:
            (RAW / "readmes" / f"{name}.md").write_text(readme)
            lines = readme.splitlines()
            heads = [l.strip() for l in lines if l.startswith("#")]
            row["readme"] = {
                "chars": len(readme),
                "lines": len(lines),
                "h2_count": sum(1 for h in heads if h.startswith("## ")),
                "h3_count": sum(1 for h in heads if h.startswith("### ")),
                "has_toc": bool(re.search(r"table of contents|<!-- toc", readme, re.I)),
                "has_contributing_link": "CONTRIBUTING" in readme,
                "has_badges": readme.count("badge") > 3,
                "first_heading": heads[0] if heads else None,
                "top_level_headings": [h[:60] for h in heads if h.startswith("## ")][:18],
            }
        out[full] = row
        print(full, {k: v for k, v in row.items() if k != "readme"})
    (RAW / "pr_patterns.json").write_text(
        json.dumps({"fetched_at": datetime.now(timezone.utc).isoformat(), "repos": out}, indent=1)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
