#!/usr/bin/env python3
"""Render the issue comment from scripts/issue_to_entry.py --dry-run output.

The JSON is produced by our own parser, but it still contains contributor text; every line is
emitted as a plain Markdown list item with backticks escaped, and the length is capped.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def esc(value: object, limit: int = 200) -> str:
    text = str(value if value is not None else "").replace("`", "'").replace("\r", " ").replace("\n", " ")
    return text[:limit]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--result", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        data = json.loads(Path(args.result).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        Path(args.out).write_text("### Could not read the submission\n", encoding="utf-8")
        return 0
    problems = data.get("problems") or []
    entry = data.get("entry") or {}
    lines = []
    if problems:
        lines += ["### Needs changes before review", ""] + [f"- {esc(p)}" for p in problems[:20]]
    else:
        lines += ["### Ready for review", "",
                  f"Parsed as `{esc(entry.get('id'), 60)}`: {esc(entry.get('name'))} → {esc(', '.join(entry.get('categories') or []))}.",
                  "", "The validator will run on the pull request; a maintainer reviews it there."]
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
