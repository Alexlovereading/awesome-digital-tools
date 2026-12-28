#!/usr/bin/env python3
"""Generate the reusable, CC0-licensed datasets from data/tools/*.json.

Outputs
  exports/tools.json      full catalogue with metadata envelope
  exports/tools.jsonl     one JSON object per line
  exports/tools.csv       flat table for spreadsheets
  exports/categories.json the taxonomy
  exports/schema.json     copy of the JSON Schema
  website/data/*          the same files, for the static site to serve as /catalog.json etc.
"""
from __future__ import annotations

import csv
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import adt  # noqa: E402

CSV_COLUMNS = [
    "id", "name", "description", "website", "repository", "documentation", "categories", "tags",
    "capabilities", "use_cases", "supported_platforms", "pricing_model", "open_source", "license",
    "self_hosted", "no_signup", "offline_support", "local_processing", "account_required",
    "data_collection", "has_api", "has_cli", "has_mcp", "alternatives_to", "limitations",
    "verification_status", "last_checked", "maintainer_affiliation", "added_at", "updated_at", "status",
]

SOURCE_URL = "https://github.com/Zer-0ne/awesome-digital-tools"

# Spreadsheet applications evaluate a cell that begins with = + - @ (or tab/CR) as a formula.
# Every cell that comes from contributor text is therefore prefixed with an apostrophe so a
# downloaded tools.csv cannot execute anything. See SECURITY.md.
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def csv_safe(value: Any) -> Any:
    if isinstance(value, str) and value.startswith(FORMULA_PREFIXES):
        return "'" + value
    return value


def public_view(entry: dict[str, Any]) -> dict[str, Any]:
    out = {k: v for k, v in entry.items() if not k.startswith("_")}
    return out


def flat_row(e: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": e["id"],
        "name": e["name"],
        "description": e["description"],
        "website": e["website"],
        "repository": e.get("repository") or "",
        "documentation": e.get("documentation") or "",
        "categories": "|".join(e.get("categories", [])),
        "tags": "|".join(e.get("tags", [])),
        "capabilities": "|".join(e.get("capabilities", [])),
        "use_cases": "|".join(e.get("use_cases", [])),
        "supported_platforms": "|".join(e.get("supported_platforms", [])),
        "pricing_model": e["pricing"]["model"],
        "open_source": e.get("open_source"),
        "license": e.get("license") or "",
        "self_hosted": e.get("self_hosted"),
        "no_signup": e.get("no_signup"),
        "offline_support": e.get("offline_support"),
        "local_processing": (e.get("privacy") or {}).get("local_processing"),
        "account_required": (e.get("privacy") or {}).get("account_required"),
        "data_collection": (e.get("privacy") or {}).get("data_collection") or "unknown",
        "has_api": (e.get("integrations") or {}).get("api"),
        "has_cli": (e.get("integrations") or {}).get("cli"),
        "has_mcp": (e.get("integrations") or {}).get("mcp"),
        "alternatives_to": "|".join(e.get("alternatives_to", [])),
        "limitations": " | ".join(e.get("limitations", [])),
        "verification_status": e["verification"]["status"],
        "last_checked": e["verification"].get("last_checked") or "",
        "maintainer_affiliation": e.get("maintainer_affiliation", False),
        "added_at": e.get("added_at") or "",
        "updated_at": e.get("updated_at") or "",
        "status": e.get("status") or "",
    }


def main() -> int:
    tools = [public_view(t) for t in adt.published_tools()]
    tools.sort(key=lambda t: t["name"].lower())
    adt.EXPORTS.mkdir(parents=True, exist_ok=True)
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    envelope = {
        "name": "Awesome Digital Tools",
        "description": "Curated directory of digital tools, open-source software, developer utilities, AI agents, MCP servers, APIs and self-hosted apps.",
        "version": "1.0.0",
        "schema_version": "1.0.0",
        "generated_at": generated,
        "count": len(tools),
        "license": "CC0-1.0",
        "source": SOURCE_URL,
        "schema": f"{SOURCE_URL}/blob/main/schema/tool.schema.json",
        "fields": "null means unknown. verification.status distinguishes verified, maintainer_submitted and stale.",
        "tools": tools,
    }
    adt.write_json(adt.EXPORTS / "tools.json", envelope)

    with (adt.EXPORTS / "tools.jsonl").open("w", encoding="utf-8") as fh:
        for t in tools:
            fh.write(json.dumps(t, ensure_ascii=False, sort_keys=True) + "\n")

    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for t in tools:
        row = flat_row(t)
        writer.writerow({k: csv_safe(v) for k, v in row.items()})
    (adt.EXPORTS / "tools.csv").write_text(buf.getvalue(), encoding="utf-8")

    cat_doc = adt.load_category_doc()
    counts: dict[str, int] = {}
    for t in tools:
        for c in t.get("categories", []):
            counts[c] = counts.get(c, 0) + 1
    for c in cat_doc["categories"]:
        c["count"] = counts.get(c["id"], 0)
    adt.write_json(adt.EXPORTS / "categories.json", cat_doc)
    adt.write_json(adt.EXPORTS / "taxonomy.json", adt.load_taxonomy())
    (adt.EXPORTS / "schema.json").write_text(adt.SCHEMA_FILE.read_text(encoding="utf-8"), encoding="utf-8")

    # The static site serves these at the root: /catalog.json, /catalog.jsonl, /catalog.csv,
    # /categories.json, /schema.json — the stable URLs promised in llms.txt and AGENTS.md.
    adt.WEBSITE.mkdir(parents=True, exist_ok=True)
    for src, name in (
        (adt.EXPORTS / "tools.json", "catalog.json"),
        (adt.EXPORTS / "tools.jsonl", "catalog.jsonl"),
        (adt.EXPORTS / "tools.csv", "catalog.csv"),
        (adt.EXPORTS / "categories.json", "categories.json"),
        (adt.EXPORTS / "schema.json", "schema.json"),
    ):
        (adt.WEBSITE / name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")

    print(f"exports: {len(tools)} tools -> exports/tools.json|jsonl|csv, website/catalog.json|jsonl|csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
