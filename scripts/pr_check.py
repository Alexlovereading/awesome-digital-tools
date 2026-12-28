#!/usr/bin/env python3
"""Validate only the listing data changed by a pull request.

The workflow hands this script two NUL-delimited file lists produced by `git diff -z`, so a
filename can contain spaces, quotes, `$`, `;` or newlines without ever reaching a shell.

Rules
  * accepted listing paths: data/tools/<id>.json and data/evidence/<id>.json (id = [a-z0-9-], 3-50)
  * every other path in the changed set fails the check (a listing PR must touch only listing data)
  * if the pull request also changes infrastructure paths (scripts/, schema/, tests/, .github/,
    ci/, mcp-server/, requirements-dev.txt) while touching listings, it is rejected so the two get
    separate reviews
  * each accepted JSON file is validated with scripts/validate.py --entry

Exit codes: 0 ok, 1 validation errors, 2 disallowed path or mixed change.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ID = r"[a-z0-9][a-z0-9-]{1,48}[a-z0-9]"
ALLOWED = {
    "tool": re.compile(rf"^data/tools/{ID}\.json$"),
    "evidence": re.compile(rf"^data/evidence/{ID}\.json$"),
}
INFRA_PREFIXES = ("scripts/", "schema/", "tests/", ".github/", "ci/", "mcp-server/")
INFRA_FILES = {"requirements-dev.txt", "AGENTS.md", "CONTRIBUTING.md"}


def read_nul(path: str) -> list[str]:
    data = Path(path).read_bytes()
    return [p.decode("utf-8", "replace") for p in data.split(b"\0") if p]


def classify(paths: list[str]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {"tools": [], "evidence": [], "infra": [], "other": [], "unsafe": []}
    for p in paths:
        if "\x00" in p or p.startswith("/") or ".." in Path(p).parts or "\\" in p:
            out["unsafe"].append(p)
        elif ALLOWED["tool"].match(p):
            out["tools"].append(p)
        elif ALLOWED["evidence"].match(p):
            out["evidence"].append(p)
        elif p in INFRA_FILES or p.startswith(INFRA_PREFIXES):
            out["infra"].append(p)
        else:
            out["other"].append(p)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--changed", required=True, help="NUL-delimited list of added/modified files")
    ap.add_argument("--all-changed", help="NUL-delimited list of every changed file (defaults to --changed)")
    ap.add_argument("--log", default="", help="write validator output here")
    ap.add_argument("--comment", default="", help="write a Markdown comment here")
    args = ap.parse_args(argv)

    changed = read_nul(args.changed)
    all_changed = read_nul(args.all_changed) if args.all_changed else changed
    cls = classify(changed)
    infra = classify(all_changed)["infra"]

    log: list[str] = []
    problems: list[str] = []
    for p in cls["unsafe"]:
        problems.append(f"rejected unsafe path: {p!r}")
    for p in cls["other"]:
        problems.append(f"not a listing data path: {p!r}")
    if (cls["tools"] or cls["evidence"]) and infra:
        problems.append("pull request mixes listing data with infrastructure changes ("
                        + ", ".join(sorted(set(infra))[:5]) + ") — split it into two PRs")

    rc = 0
    for tool_file in sorted(cls["tools"]):
        proc = subprocess.run([sys.executable, str(Path(__file__).with_name("validate.py")),
                               "--entry", tool_file], capture_output=True, text=True)
        log.append(f"$ validate --entry {tool_file}\n{proc.stdout.strip()}")
        if proc.returncode != 0:
            rc = 1
    for ev in sorted(cls["evidence"]):
        try:
            json.loads(Path(ev).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"{ev}: invalid evidence JSON ({exc.__class__.__name__})")
            rc = 1
    if problems:
        rc = 2

    if args.log:
        Path(args.log).write_text("\n".join(x for x in log if x) + "\n", encoding="utf-8")

    lines = ["### Listing check", ""]
    if cls["tools"] or cls["evidence"]:
        lines.append(f"Files: {len(cls['tools'])} listing(s), {len(cls['evidence'])} evidence file(s).")
        lines.append("")
    if problems:
        lines += ["**Problems — this pull request cannot be merged as is:**", ""] + [f"- {p}" for p in problems] + [""]
    elif not (cls["tools"] or cls["evidence"]):
        lines += ["No listing files were changed by this pull request.", ""]
    else:
        lines += ["Allowed paths only. Validator output:", ""]
    if log:
        lines += ["```", *[x for x in log if x][:60], "```", ""]
    lines += ["Local check: `python3 scripts/validate.py --entry data/tools/<id>.json`"]
    if args.comment:
        Path(args.comment).write_text("\n".join(lines) + "\n", encoding="utf-8")

    for line in problems:
        print("problem:", line)
    for block in log:
        print(block)
    print(f"pr_check: {len(cls['tools'])} listing(s), {len(cls['evidence'])} evidence, "
          f"{len(problems)} problem(s), {len(infra)} infra path(s)")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
