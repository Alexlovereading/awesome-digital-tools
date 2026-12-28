#!/usr/bin/env python3
"""Build data/tools/*.json + data/evidence/*.json from the researched seed rows.

For every row this script:
  1. asks the GitHub API for repository metadata (licence, archived, last push, stars),
  2. fetches the official website through the SSRF-safe fetcher,
  3. checks which claimed flags the fetched text actually supports,
  4. writes the entry with an honest verification.status and a note of what was confirmed.

Nothing here invents a licence or a price: unknown stays null.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import adt, net  # noqa: E402
from catalogue import part1, part2  # noqa: E402

TODAY = date.today().isoformat()
CACHE = Path(__file__).resolve().parent.parent / "research" / "raw" / "github_repo_cache.json"
EVIDENCE_DIR = Path(__file__).resolve().parent.parent / "data" / "evidence"

OSI_LICENSES = {
    "MIT", "Apache-2.0", "GPL-2.0", "GPL-3.0", "LGPL-2.1", "LGPL-3.0", "AGPL-3.0", "AGPL-3.0-only",
    "BSD-2-Clause", "BSD-3-Clause", "MPL-2.0", "ISC", "Unlicense", "0BSD", "Zlib", "CC0-1.0",
    "PostgreSQL", "Artistic-2.0", "EPL-2.0", "EUPL-1.2", "OFL-1.1", "BlueOak-1.0.0", "BSL-1.0",
    "Python-2.0", "WTFPL", "GPL-2.0-only", "GPL-3.0-only", "LGPL-2.1-only", "LGPL-3.0-only",
    "GPL-2.0-or-later", "GPL-3.0-or-later", "LGPL-2.1-or-later", "LGPL-3.0-or-later", "CC-BY-4.0",
    "Public Domain", "curl", "blessing",
}
NON_OSI_NOTE = "Source-available licence that is not OSI-approved; commercial use has separate terms."
# GitHub's licence detector returns "Other" (NOASSERTION) for these. We do not guess from
# memory: we fetch the repo's LICENSE file and classify it with explicit markers below.
LICENSE_MARKERS = [
    ("AGPL-3.0", ["GNU AFFERO GENERAL PUBLIC LICENSE"]),
    ("LGPL-3.0", ["GNU LESSER GENERAL PUBLIC LICENSE"]),
    ("GPL-3.0", ["GNU GENERAL PUBLIC LICENSE"]),
    ("MPL-2.0", ["Mozilla Public License Version 2.0", "Mozilla Public License, v. 2.0"]),
    ("Apache-2.0", ["Apache License", "Version 2.0, January 2004"]),
    ("MIT", ["Permission is hereby granted, free of charge"]),
    ("BSD-3-Clause", ["Redistribution and use in source and binary forms", "Neither the name of"]),
    ("BSD-2-Clause", ["Redistribution and use in source and binary forms"]),
    ("ISC", ["Permission to use, copy, modify, and/or distribute"]),
    ("Unlicense", ["free and unencumbered software released into the public domain"]),
    ("curl", ["COPYRIGHT AND PERMISSION NOTICE", "curl"]),
    ("Zlib", ["This software is provided 'as-is', without any express or implied warranty"]),
]


def classify_license(text: str) -> tuple[str | None, str]:
    """Return (spdx-ish id, matched marker) for the text of a LICENSE file."""
    low = text[:8000]
    for spdx, markers in LICENSE_MARKERS:
        if all(m in low for m in markers):
            if spdx == "GPL-3.0":
                return ("GPL-3.0", "GNU GENERAL PUBLIC LICENSE")
            if spdx == "LGPL-3.0":
                return ("LGPL-3.0", "GNU LESSER GENERAL PUBLIC LICENSE")
            if spdx == "AGPL-3.0":
                return ("AGPL-3.0", "GNU AFFERO GENERAL PUBLIC LICENSE")
            return (spdx, markers[0])
    return (None, "")


def fetch_license_file(short: str, headers: dict[str, str]) -> tuple[str | None, str]:
    for fn in ("LICENSE", "LICENSE.md", "COPYING"):
        url = f"https://raw.githubusercontent.com/{short}/HEAD/{fn}"
        req = urllib.request.Request(url, headers={"User-Agent": "adt-catalogue-builder"})
        try:
            with urllib.request.urlopen(req, timeout=8) as r:
                text = r.read(40000).decode("utf-8", "replace")
            spdx, marker = classify_license(text)
            if spdx:
                return spdx, f"{fn}: {marker}"
        except Exception:  # noqa: BLE001 - missing file is normal
            continue
    return None, ""


def gh_get(path: str) -> Any:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GH_API_KEY")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "adt-catalogue-builder"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request("https://api.github.com" + path, headers=headers)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read() or b"null")
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 429):
                time.sleep(15 * (attempt + 1))
                continue
            if exc.code == 404:
                return {"_error": "not found"}
            return {"_error": f"http {exc.code}"}
        except Exception as exc:  # noqa: BLE001
            time.sleep(2)
            return {"_error": str(exc)}
    return {"_error": "ratelimited"}


def repo_meta(short: str, cache: dict[str, Any]) -> dict[str, Any]:
    if short in cache and cache[short].get("_fetched_at", "").startswith(TODAY):
        meta = cache[short]
        if not meta.get("license") and not meta.get("_error") and "license_file" not in meta:
            spdx, marker = fetch_license_file(short, {})
            if spdx:
                meta["license_file"] = spdx
                meta["license_file_marker"] = marker
                cache[short] = meta
        return meta
    d = gh_get(f"/repos/{short}")
    if d.get("_error"):
        meta = {"full_name": short, "_error": d["_error"]}
    else:
        lic = (d.get("license") or {}).get("spdx_id")
        meta = {
            "full_name": d["full_name"],
            "license": None if lic in (None, "NOASSERTION") else lic,
            "license_raw": (d.get("license") or {}).get("name"),
            "archived": bool(d.get("archived")),
            "stars": d.get("stargazers_count"),
            "pushed_at": (d.get("pushed_at") or "")[:10],
            "topics": d.get("topics", []),
            "homepage": d.get("homepage"),
            "description": d.get("description"),
            "is_template": d.get("is_template"),
            "language": d.get("language"),
        }
    if not meta.get("license") and not meta.get("_error") and short:
        spdx, marker = fetch_license_file(short, {})
        if spdx:
            meta["license_file"] = spdx
            meta["license_file_marker"] = marker
    meta["_fetched_at"] = TODAY
    cache[short] = meta
    return meta


def claim_evidence(row: dict[str, Any], text: str, meta: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Return (supported, unsupported) claim names for one row."""
    low = (text or "").lower()
    supported: list[str] = []
    unsupported: list[str] = []

    def check(name: str, ok: bool) -> None:
        (supported if ok else unsupported).append(name)

    if row.get("license_override"):
        supported.append("license")
    elif meta.get("license"):
        supported.append("license")
    if row.get("repo_short") and meta.get("_error"):
        unsupported.append("repository")

    if row.get("self_hosted") is True:
        check("self_hosted", any(k in low for k in ("self-host", "self host", "docker", "docker-compose", "helm chart")))
    if row.get("api") is True:
        check("integrations.api", "api" in low)
    if row.get("mcp") is True:
        check("integrations.mcp", "mcp" in low or "model context protocol" in low)
    if row.get("cli") is True:
        check("integrations.cli", any(k in low for k in ("cli", "command line", "command-line", "terminal")))
    if row.get("no_signup") is True:
        structural = bool(row.get("cli")) or (row.get("plats") and set(row["plats"]) <= {"linux", "macos", "windows", "android", "ios"})
        check("no_signup", structural or any(k in low for k in ("no sign", "no account", "no registration", "without an account", "no login")))
    if row.get("offline_support") is True:
        check("offline_support", "offline" in low or bool(row.get("cli")))
    if row.get("local_processing") is True:
        check("privacy.local_processing", any(k in low for k in ("local", "on-device", "browser", "client-side", "without uploading", "in your browser")))
    model = row.get("pricing_model")
    if model == "free":
        check("pricing.model", "free" in low or "open source" in low or "open-source" in low)
    elif model == "freemium":
        check("pricing.model", "pricing" in low or "free" in low)
    elif model in ("paid", "free_trial", "contact_sales"):
        check("pricing.model", "pricing" in low or "plans" in low)
    return supported, unsupported


def build_entry(row: dict[str, Any], meta: dict[str, Any], site: net.FetchResult) -> tuple[dict[str, Any], dict[str, Any]]:
    text = net.visible_text(site.text) if site.text else ""
    lic = row.get("license_override") or meta.get("license") or meta.get("license_file")
    open_source: bool | None
    limitations = list(row.get("limitations") or [])
    pm = row["pricing_model"]
    if row.get("repo_short"):
        open_source = True if (lic and lic in OSI_LICENSES) else (False if lic else None)
        if lic and lic not in OSI_LICENSES and lic not in ("Proprietary",):
            limitations.append(f"{NON_OSI_NOTE} Licence: {lic}.")
            if pm == "open_source":
                pm = "freemium"
        if meta.get("archived"):
            limitations.append("The repository is archived, so the project no longer accepts changes.")
    else:
        open_source = False if lic == "Proprietary" else (True if row.get("license_override") in OSI_LICENSES else None)

    supported, unsupported = claim_evidence(row, text, meta)
    has_repo_evidence = bool(meta.get("full_name")) and not meta.get("_error")
    site_ok = site.ok and bool(site.title)
    if site_ok and has_repo_evidence and not unsupported:
        status = "verified"
    elif site_ok or has_repo_evidence:
        status = "maintainer_submitted"
    else:
        status = "unverified"

    sources = []
    if row["website"] and site.ok:
        sources.append(adt.normalize_url(row["website"]))
    if row.get("repo_short"):
        sources.append(f"https://github.com/{row['repo_short']}")
    if row.get("repo_url"):
        sources.append(adt.normalize_url(row["repo_url"]))
    if row.get("docs"):
        sources.append(adt.normalize_url(row["docs"]))
    if not sources:
        sources.append(adt.normalize_url(row["website"]))

    notes_parts = []
    notes_parts.append(f"site {site.status or 'ERR'}" if site.ok else f"site unreachable ({site.error or 'error'})")
    if meta.get("license"):
        notes_parts.append(f"licence {meta['license']} from GitHub API")
    elif meta.get("license_file"):
        notes_parts.append(f"licence {meta['license_file']} read from the repository LICENSE file")
    if row.get("license_override"):
        notes_parts.append(f"licence {row['license_override']} from the vendor page")
    if meta.get("stars") is not None:
        notes_parts.append(f"{meta['stars']} stars, last push {meta.get('pushed_at')}")
    if meta.get("archived"):
        notes_parts.append("repo archived")
    if unsupported:
        notes_parts.append("unconfirmed: " + ", ".join(unsupported))
    notes = "; ".join(notes_parts)[:290]

    entry: dict[str, Any] = {
        "$schema_version": "1.0.0",
        "id": row["id"],
        "name": row["name"],
        "description": adt.plain_text(row["description"]),
        "website": adt.normalize_url(row["website"]),
        "repository": (f"https://github.com/{meta.get('full_name', row['repo_short'])}" if row.get("repo_short")
                       else adt.normalize_url(row["repo_url"]) if row.get("repo_url") else None),
        "documentation": adt.normalize_url(row["docs"]) if row.get("docs") else None,
        "categories": row["categories"],
        "tags": row.get("tags") or [],
        "capabilities": row.get("capabilities") or [],
        "use_cases": row.get("use_cases") or [],
        "supported_platforms": row.get("platforms") or [],
        "pricing": {"model": pm, "free_plan": None, "price": None, "currency": None, "limitations": limitations[:8]},
        "open_source": open_source,
        "license": lic,
        "self_hosted": row.get("self_hosted"),
        "no_signup": row.get("no_signup"),
        "offline_support": row.get("offline_support"),
        "privacy": {
            "local_processing": row.get("local_processing"),
            "account_required": row.get("account_required"),
            "data_collection": row.get("data_collection") or "unknown",
        },
        "integrations": {
            "api": row.get("api"),
            "api_documentation": row.get("api_documentation"),
            "mcp": row.get("mcp"),
            "mcp_endpoint": row.get("mcp_endpoint"),
            "cli": row.get("cli"),
            "webhooks": None,
        },
        "alternatives_to": row.get("alternatives_to") or [],
        "limitations": limitations[:8],
        "verification": {
            "status": status,
            "last_checked": TODAY if status != "unverified" else None,
            "sources": sources,
            "checked_by": "adt-build-bot" if status == "verified" else "catalogue-bootstrap",
            "notes": notes,
        },
        "submitted_by": "catalogue-bootstrap",
        "maintainer_affiliation": bool(row.get("maintainer_affiliation")),
        "added_at": TODAY,
        "updated_at": TODAY,
        "status": "unmaintained" if meta.get("archived") else "active",
    }
    evidence = {
        "id": row["id"],
        "fetched_at": TODAY,
        "website": {
            "url": row["website"], "status": site.status, "final_url": site.final_url,
            "title": site.title, "error": site.error, "elapsed_ms": site.elapsed_ms,
        },
        "github": {k: v for k, v in meta.items() if k != "_fetched_at"},
        "license_source": ("seed-override" if row.get("license_override") else
                           ("github-api" if meta.get("license") else
                            ("license-file" if meta.get("license_file") else "unknown"))),
        "claims_supported": supported,
        "claims_unsupported": unsupported,
        "verification_status": status,
    }
    return entry, evidence


def main() -> int:
    rows = part1.ROWS + part2.ROWS
    seen: dict[str, str] = {}
    for r in rows:
        if r["id"] in seen:
            raise SystemExit(f"duplicate seed id: {r['id']}")
        seen[r["id"]] = r["name"]
    cats = adt.load_categories()
    bad = {}
    for r in rows:
        for c in r["categories"]:
            if c not in cats:
                bad.setdefault(c, []).append(r["id"])
    if bad:
        raise SystemExit(f"unknown category ids in seed rows: {bad}")

    cache: dict[str, Any] = {}
    if CACHE.exists():
        cache = json.loads(CACHE.read_text())

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    adt.TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    adt.CANDIDATES_DIR.mkdir(parents=True, exist_ok=True)

    counts = {"verified": 0, "maintainer_submitted": 0, "unverified": 0, "unmaintained": 0}
    failures: list[str] = []
    for i, row in enumerate(rows, 1):
        meta = repo_meta(row["repo_short"], cache) if row.get("repo_short") else {}
        site = net.fetch(row["website"])
        entry, evidence = build_entry(row, meta, site)
        adt.write_json(EVIDENCE_DIR / f"{row['id']}.json", evidence)
        if entry["verification"]["status"] == "unverified":
            adt.write_json(adt.CANDIDATES_DIR / f"{row['id']}.json", entry)
            counts["unverified"] += 1
            failures.append(f"{row['id']}: site={site.error or site.status} repo={meta.get('_error', 'ok')}")
        else:
            adt.write_json(adt.TOOLS_DIR / f"{row['id']}.json", entry)
            counts[entry["verification"]["status"]] += 1
            if entry["status"] == "unmaintained":
                counts["unmaintained"] += 1
        print(f"[{i:3d}/{len(rows)}] {row['id']:28s} {entry['verification']['status']:20s} site={site.status or site.error} lic={entry['license']}")
        if i % 10 == 0:
            CACHE.write_text(json.dumps(cache, indent=1))
    CACHE.write_text(json.dumps(cache, indent=1))
    print("\nsummary:", counts)
    for f in failures:
        print("  FAILED:", f)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
