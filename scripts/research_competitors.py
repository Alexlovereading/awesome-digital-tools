#!/usr/bin/env python3
"""Collect real, timestamped competitor data from the GitHub REST API.

Writes raw JSON to research/raw/ and a normalised CSV to research/COMPETITIVE_MATRIX.csv.
Run:  GH_TOKEN=... python3 scripts/research_competitors.py
No numbers are hard-coded; everything comes from the API response.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "research" / "raw"
API = "https://api.github.com"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GH_API_KEY") or ""
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "awesome-digital-tools-research",
    "X-GitHub-Api-Version": "2022-11-28",
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"

# Curated seed list of directories, lists and discovery platforms.
SEED_REPOS = """
sindresorhus/awesome
public-apis/public-apis
awesome-selfhosted/awesome-selfhosted
awesome-foss/awesome-sysadmin
punkpeye/awesome-mcp-servers
agarrharr/awesome-cli-apps
ibraheemdev/modern-unix
steven2358/awesome-generative-ai
e2b-dev/awesome-ai-agents
kyrolabs/awesome-langchain
Hannibal046/Awesome-LLM
modelcontextprotocol/servers
modelcontextprotocol/registry
wong2/awesome-mcp-servers
Lissy93/awesome-privacy
privacyguides/privacyguides.org
ripienaar/free-for-dev
vinta/awesome-python
avelino/awesome-go
rust-community/awesome-rust
jaywcjlove/awesome-mac
goabstract/Awesome-Design-Tools
sindresorhus/awesome-nodejs
mattermost/mattermost  # intentionally non-list control is excluded below
""".strip().splitlines()

SEARCH_QUERIES = [
    "awesome digital tools",
    "awesome tools in:name,description",
    "tool directory in:name,description",
    "developer tools list in:name,description",
    "awesome ai tools in:name,description",
    "mcp servers in:name,description",
    "free online tools in:name,description",
    "self-hosted software directory in:name,description",
    "public api directory in:name,description",
    "agent tools directory in:name,description",
]

LOW_STAR_ACTIVE = (
    "awesome tools stars:20..500 pushed:>2025-01-01 in:name,description"
)


def api(path: str, retries: int = 3):
    url = path if path.startswith("http") else API + path
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
                link = r.headers.get("Link", "")
                return json.loads(body) if body else None, link
        except urllib.error.HTTPError as e:
            if e.code in (403, 429) and attempt < retries - 1:
                time.sleep(10 * (attempt + 1))
                continue
            sys.stderr.write(f"HTTP {e.code} for {url}\n")
            return None, ""
        except Exception as e:  # pragma: no cover - network flake
            sys.stderr.write(f"ERR {e} for {url}\n")
            time.sleep(3)
    return None, ""


def last_page(link: str) -> int | None:
    m = re.search(r'[?&]page=(\d+)>; rel="last"', link or "")
    return int(m.group(1)) if m else None


def repo_row(full: str) -> dict:
    d, _ = api(f"/repos/{full}")
    if not d:
        return {"repo": full, "error": "not found"}
    c, link = api(f"/repos/{full}/contributors?per_page=1&anon=1")
    contributors = last_page(link) or (len(c) if isinstance(c, list) else None)
    # commits in the last 90 days (a maintenance signal)
    since = (datetime.now(timezone.utc) - __import__("datetime").timedelta(days=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
    cm, clink = api(f"/repos/{full}/commits?since={since}&per_page=1")
    commits_90d = last_page(clink) or (len(cm) if isinstance(cm, list) else 0)
    return {
        "repo": d["full_name"],
        "name": d["name"],
        "owner": d["owner"]["login"],
        "description": d.get("description"),
        "stars": d["stargazers_count"],
        "forks": d["forks_count"],
        "watchers": d["subscribers_count"],
        "open_issues": d["open_issues_count"],
        "topics": d.get("topics", []),
        "license": (d.get("license") or {}).get("spdx_id"),
        "created_at": d["created_at"],
        "pushed_at": d["pushed_at"],
        "archived": d["archived"],
        "has_pages": d.get("has_pages"),
        "homepage": d.get("homepage"),
        "contributors": contributors,
        "commits_last_90d": commits_90d,
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()

    repos: list[dict] = []
    for full in SEED_REPOS:
        full = full.split("#")[0].strip()
        if not full or full.startswith("mattermost"):
            continue
        row = repo_row(full)
        repos.append(row)
        print(f"{full:45s} stars={row.get('stars')} contributors={row.get('contributors')}")

    # GitHub search: discovery surface measurements
    search_out = {}
    for q in SEARCH_QUERIES:
        d, _ = api(f"/search/repositories?q={urllib.request.quote(q)}&sort=stars&order=desc&per_page=30")
        if d:
            search_out[q] = {
                "total_count": d.get("total_count"),
                "items": [
                    {
                        "full_name": i["full_name"],
                        "stars": i["stargazers_count"],
                        "description": i.get("description"),
                        "pushed_at": i["pushed_at"],
                        "topics": i.get("topics", []),
                    }
                    for i in d.get("items", [])
                ],
                "fetched_at": today,
            }
            print(f"search '{q}': total={d.get('total_count')}")

    # Low-star but actively pushed lists — the "small but alive" cohort
    low, _ = api(
        f"/search/repositories?q={urllib.request.quote(LOW_STAR_ACTIVE)}&sort=updated&order=desc&per_page=50"
    )

    payload = {
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repos": repos,
        "search": search_out,
        "low_star_active": low,
    }
    (RAW / f"github_repos_{today}.json").write_text(json.dumps(payload, indent=1))

    # Normalised matrix (real numbers only)
    fields = [
        "repo", "stars", "forks", "contributors", "commits_last_90d", "license",
        "created_at", "pushed_at", "archived", "has_pages", "homepage", "topics",
    ]
    with (ROOT / "research" / "COMPETITIVE_MATRIX.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in repos:
            if "error" in r:
                continue
            w.writerow({k: (",".join(r[k]) if k == "topics" else r.get(k)) for k in fields})
    print(f"wrote research/COMPETITIVE_MATRIX.csv ({len(repos)} repos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
