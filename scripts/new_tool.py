#!/usr/bin/env python3
"""Create a new listing file interactively or from flags, then validate it.

Developer path (no fork of the whole repo needed for the flags version):

  python3 scripts/new_tool.py --name "Acme Notes" --website https://acme.example/notes \
      --repository https://github.com/acme/notes --category note-taking --pricing open_source \
      --description "Local-first Markdown notes with a CLI and a web reader."

It writes data/tools/<id>.json with verification.status=maintainer_submitted because the
submitter is the vendor until a maintainer re-checks it.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import adt  # noqa: E402


def prompt(label: str, default: str = "", required: bool = False) -> str:
    while True:
        suffix = f" [{default}]" if default else ""
        value = input(f"{label}{suffix}: ").strip() or default
        if value or not required:
            return value
        print("  required")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name")
    ap.add_argument("--website")
    ap.add_argument("--repository")
    ap.add_argument("--category", action="append")
    ap.add_argument("--pricing", default="unknown")
    ap.add_argument("--description")
    ap.add_argument("--id")
    ap.add_argument("--tags", default="")
    ap.add_argument("--self-hosted", action="store_true")
    ap.add_argument("--no-signup", action="store_true")
    ap.add_argument("--api", action="store_true")
    ap.add_argument("--cli", action="store_true")
    ap.add_argument("--mcp", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    interactive = not args.name
    name = args.name or prompt("Tool name", required=True)
    website = args.website or prompt("Website (https://…)", required=True)
    repository = args.repository if args.repository is not None else prompt("Repository URL (blank if none)")
    description = args.description or prompt("One factual sentence about what it does", required=True)
    category = args.category or [prompt("Primary category id (see data/categories.json)", required=True)]
    pricing = args.pricing if not interactive else prompt("Pricing model", default="unknown")
    slug = args.id or adt.slugify(name)
    today = date.today().isoformat()

    entry = {
        "$schema_version": "1.0.0",
        "id": slug,
        "name": name,
        "description": description,
        "website": adt.normalize_url(website),
        "repository": adt.normalize_url(repository) if repository else None,
        "documentation": None,
        "categories": category,
        "tags": [t for t in (args.tags.split(",") if args.tags else []) if t.strip()],
        "capabilities": [],
        "use_cases": [],
        "supported_platforms": [],
        "pricing": {"model": pricing, "free_plan": None, "price": None, "currency": None, "limitations": []},
        "open_source": None,
        "license": None,
        "self_hosted": True if args.self_hosted else None,
        "no_signup": True if args.no_signup else None,
        "offline_support": None,
        "privacy": {"local_processing": None, "account_required": None, "data_collection": "unknown"},
        "integrations": {
            "api": True if args.api else None,
            "api_documentation": None,
            "mcp": True if args.mcp else None,
            "mcp_endpoint": None,
            "cli": True if args.cli else None,
            "webhooks": None,
        },
        "alternatives_to": [],
        "limitations": [],
        "verification": {
            "status": "maintainer_submitted",
            "last_checked": today,
            "sources": [adt.normalize_url(website)] + ([adt.normalize_url(repository)] if repository else []),
            "checked_by": "submitter",
            "notes": "Submitted by the vendor; not independently confirmed yet.",
        },
        "submitted_by": "submitter",
        "maintainer_affiliation": False,
        "added_at": today,
        "updated_at": today,
        "status": "active",
    }

    target = adt.TOOLS_DIR / f"{slug}.json"
    if target.exists():
        print(f"ERROR: {target} already exists. Use an 'update listing' issue instead of overwriting.")
        return 1
    print(json.dumps(entry, indent=2))
    if args.dry_run:
        return 0
    target.write_text(json.dumps(entry, indent=2) + "\n", encoding="utf-8")
    print(f"\nwrote {target.relative_to(adt.ROOT)}")
    import subprocess

    rc = subprocess.call([sys.executable, str(adt.ROOT / "scripts" / "validate.py"), "--entry", str(target)])
    print("\nNext: fill in capabilities/use_cases/platforms from data/taxonomy.json, then run scripts/validate.py and open a PR.")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
