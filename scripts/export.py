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
import hashlib
import io
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import adt  # noqa: E402
import validate as V  # noqa: E402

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


def _atomic_write(path: Path, text: str) -> None:
    """Write through a temp file in the same directory and rename, so a failed run never
    leaves a half-written (or freshly invalid) export in place of a good one."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp-", suffix=path.suffix)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def search_index(tools: list[dict[str, Any]], generated: str) -> dict[str, Any]:
    """Compact client-side search payload: only the fields assets/app.js filters on."""
    rows = []
    for t in tools:
        rows.append({
            "id": t["id"], "name": t["name"], "description": t["description"], "categories": t["categories"],
            "tags": t.get("tags", []), "capabilities": t.get("capabilities", []),
            "use_cases": t.get("use_cases", []), "alternatives_to": t.get("alternatives_to", []),
            "supported_platforms": t.get("supported_platforms", []),
            "pricing": {"model": t["pricing"]["model"]},
            "open_source": t.get("open_source"), "self_hosted": t.get("self_hosted"),
            "no_signup": t.get("no_signup"), "status": t.get("status"),
            "integrations": {k: (t.get("integrations") or {}).get(k) for k in ("api", "cli", "mcp")},
            "verification": {"status": t["verification"]["status"]},
        })
    return {"generated_at": generated, "count": len(rows), "tools": rows}


def main() -> int:
    errors = V.gate()
    if errors:
        for f in errors[:20]:
            print(f"  {f}")
        print(f"export: refused — {len(errors)} validation error(s); nothing was written. Run scripts/validate.py")
        return 1

    tools = [public_view(t) for t in adt.published_tools()]
    tools.sort(key=lambda t: t["name"].lower())
    adt.EXPORTS.mkdir(parents=True, exist_ok=True)
    # Deterministic timestamp: the latest data date, not "now" — otherwise every CI run would
    # rewrite tools.json and trip the generated-files drift check.
    stamps = [t.get("updated_at") or "" for t in adt.load_tools()]
    generated = (max(stamps) if stamps and max(stamps) else datetime.now(timezone.utc).strftime("%Y-%m-%d")) + "T00:00:00Z"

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
    jsonl = "".join(json.dumps(t, ensure_ascii=False, sort_keys=True) + "\n" for t in tools)

    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for t in tools:
        row = flat_row(t)
        writer.writerow({k: csv_safe(v) for k, v in row.items()})

    cat_doc = adt.load_category_doc()
    counts: dict[str, int] = {}
    for t in tools:
        for c in t.get("categories", []):
            counts[c] = counts.get(c, 0) + 1
    for c in cat_doc["categories"]:
        c["count"] = counts.get(c["id"], 0)

    outputs: dict[str, str] = {
        "tools.json": json.dumps(envelope, indent=1, ensure_ascii=False) + "\n",
        "tools.jsonl": jsonl,
        "tools.csv": buf.getvalue(),
        "categories.json": json.dumps(cat_doc, indent=1, ensure_ascii=False) + "\n",
        "taxonomy.json": json.dumps(adt.load_taxonomy(), indent=1, ensure_ascii=False) + "\n",
        "schema.json": adt.SCHEMA_FILE.read_text(encoding="utf-8"),
    }
    for name, text in outputs.items():
        _atomic_write(adt.EXPORTS / name, text)

    # The static site serves these at its root; the browser filter uses the smaller search index.
    adt.WEBSITE.mkdir(parents=True, exist_ok=True)
    for src, name in (("tools.json", "catalog.json"), ("tools.jsonl", "catalog.jsonl"), ("tools.csv", "catalog.csv"),
                      ("categories.json", "categories.json"), ("schema.json", "schema.json")):
        _atomic_write(adt.WEBSITE / name, outputs[src])
    _atomic_write(adt.WEBSITE / "search-index.json",
                  json.dumps(search_index(tools, generated), ensure_ascii=False, separators=(",", ":")) + "\n")

    V.write_stamp(V.data_fingerprint(), hashlib.sha256(outputs["tools.json"].encode()).hexdigest())
    print(f"exports: {len(tools)} tools -> exports/tools.json|jsonl|csv, website/catalog.json|jsonl|csv, search-index.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
