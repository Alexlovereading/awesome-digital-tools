#!/usr/bin/env python3
"""Benchmark the toolchain on synthetic catalogues of 1k / 10k / 50k tools.

Each size gets a throwaway ADT_ROOT with real schema/taxonomy plus N generated listings
(ids and URLs are synthetic; descriptions are recycled from real entries). Nothing is
written into the repository's own data directory. Results go to reports/benchmark.json
and a Markdown table that docs/PERFORMANCE.md embeds.

Usage:  python3 scripts/benchmark.py [--sizes 1000,10000] [--skip-site]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT_DIR = ROOT / "scripts"


def copy_scaffold(dst: Path) -> None:
    for name in ("schema", "docs", "collections", "comparisons"):
        src = ROOT / name
        if src.exists():
            shutil.copytree(src, dst / name)
    for name in ("CONTRIBUTING.md", "AGENTS.md"):
        if (ROOT / name).exists():
            shutil.copy(ROOT / name, dst / name)
    (dst / "data").mkdir(parents=True, exist_ok=True)
    for name in ("categories.json", "taxonomy.json", "duplicates-allowlist.json"):
        shutil.copy(ROOT / "data" / name, dst / "data" / name)
    (dst / "website" / "assets").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "website" / "assets").glob("*"):
        if f.is_file():
            shutil.copy(f, dst / "website" / "assets" / f.name)
    (dst / "assets").mkdir(exist_ok=True)
    if (ROOT / "assets" / "badge.svg").exists():
        shutil.copy(ROOT / "assets" / "badge.svg", dst / "assets" / "badge.svg")


def make_tools(dst: Path, n: int) -> None:
    real = [json.loads(p.read_text()) for p in sorted((ROOT / "data" / "tools").glob("*.json"))]
    tools_dir = dst / "data" / "tools"
    tools_dir.mkdir(parents=True, exist_ok=True)
    for i in range(n):
        base = dict(real[i % len(real)])
        base["id"] = f"tool-{i:05d}"
        base["name"] = f"{base['name']} {i}"
        base["website"] = f"https://tool-{i:05d}.adt-demo.dev"
        base["repository"] = f"https://github.com/adt-demo/tool-{i:05d}"
        base["description"] = (base["description"][:210].rstrip(". ") + f". Synthetic benchmark entry {i}.")[:320]
        base["verification"] = dict(base["verification"])
        base["verification"]["sources"] = [base["website"], base["repository"]]
        (tools_dir / f"tool-{i:05d}.json").write_text(json.dumps(base))


def run(cmd: list[str], env: dict[str, str]) -> dict:
    out = Path(tempfile.mkstemp(suffix=".time")[1])
    t0 = time.time()
    with out.open("w") as fh:
        rc = subprocess.run(["/usr/bin/time", "-f", "%M", "-o", str(out)] + cmd, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE).returncode
    wall = time.time() - t0
    rss_kb = int(out.read_text().strip().splitlines()[-1]) if out.exists() and out.read_text().strip() else 0
    out.unlink(missing_ok=True)
    return {"seconds": round(wall, 2), "peak_rss_mb": round(rss_kb / 1024, 1), "exit": rc}


def mcp_latency(root: Path, queries: list[str]) -> dict:
    env = dict(os.environ, ADT_ROOT=str(root), PYTHONPATH=str(ROOT / "scripts"))
    proc = subprocess.Popen([sys.executable, str(ROOT / "mcp-server" / "server.py")],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
    assert proc.stdin and proc.stdout
    lat = []
    for q in queries:
        msg = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "search_tools", "arguments": {"query": q, "limit": 10}}}
        t0 = time.time()
        proc.stdin.write(json.dumps(msg) + "\n")
        proc.stdin.flush()
        proc.stdout.readline()
        lat.append(time.time() - t0)
    proc.stdin.close()
    proc.wait(timeout=10)
    lat.sort()
    return {"queries": len(lat), "median_ms": round(1000 * lat[len(lat) // 2], 1),
            "p95_ms": round(1000 * lat[int(len(lat) * 0.95) - 1], 1)}


def dir_size(p: Path) -> float:
    return round(sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 1_048_576, 1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default="1000,10000,50000")
    ap.add_argument("--skip-site", action="store_true")
    args = ap.parse_args()
    sizes = [int(s) for s in args.sizes.split(",")]
    queries = ["api testing", "pdf", "self hosted notes", "mcp server", "free image converter"]
    rows = []

    for n in sizes:
        with tempfile.TemporaryDirectory(prefix=f"adt-bench-{n}-") as td:
            root = Path(td)
            copy_scaffold(root)
            gen0 = time.time()
            make_tools(root, n)
            gen_s = time.time() - gen0
            env = dict(os.environ, ADT_ROOT=str(root), PYTHONPATH=str(SCRIPT_DIR))
            row = {"tools": n, "generate_s": round(gen_s, 1)}
            row["validate"] = run([sys.executable, str(SCRIPT_DIR / "validate.py"), "--quiet"], env)
            row["export"] = run([sys.executable, str(SCRIPT_DIR / "export.py")], env)
            row["generate"] = run([sys.executable, str(SCRIPT_DIR / "generate.py")], env)
            if not args.skip_site:
                row["site"] = run([sys.executable, str(SCRIPT_DIR / "build_site.py")], env)
                row["site_mb"] = dir_size(root / "website")
                row["site_pages"] = len(list((root / "website").rglob("*.html")))
            row["exports_mb"] = dir_size(root / "exports")
            row["mcp"] = mcp_latency(root, queries)
            rows.append(row)
            print(json.dumps(row))

    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "benchmark.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    md = ["| Tools | validate | export | generate | build site | pages | site size | exports | MCP median | MCP p95 | validate RSS | site RSS | exit codes |",
          "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        site = f"{r['site']['seconds']}s" if "site" in r else "not run"
        exits = f"v{r['validate']['exit']} e{r['export']['exit']} g{r['generate']['exit']} s{r.get('site', {}).get('exit', '—')}"
        md.append(
            f"| {r['tools']:,} | {r['validate']['seconds']}s | {r['export']['seconds']}s | {r['generate']['seconds']}s | "
            f"{site} | {r.get('site_pages', '—')} | {r.get('site_mb', '—')} MB | {r['exports_mb']} MB | "
            f"{r['mcp']['median_ms']} ms | {r['mcp']['p95_ms']} ms | {r['validate']['peak_rss_mb']} MB | "
            f"{r.get('site', {}).get('peak_rss_mb', '—')} MB | {exits} |"
        )
    (ROOT / "reports" / "benchmark.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
