# Performance and scalability

Measured 2026-12-28 on the build machine (2 vCPU Neoverse-N1 ARM64, 11 GB RAM, Python 3.14.9) with
`python3 scripts/benchmark.py --sizes 1000,10000,50000`. Each size runs the **complete pipeline**
(validate → export → generate → build site) in a throwaway `ADT_ROOT` with N generated listings.
Nothing synthetic is committed. Raw: `reports/benchmark.json`.

| Tools | validate | export | generate | build site | pages | site size | exports | MCP median | MCP p95 | validate RSS | site RSS | exit codes |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:--|
| 1,000 | 1.45 s | 0.38 s | 0.31 s | 0.70 s | 1,119 | 18.8 MB | 3.6 MB | 3.9 ms | 4.2 ms | 38.5 MB | 69.8 MB | 0/0/0/0 |
| 10,000 | 13.82 s | 2.75 s | 1.98 s | 5.94 s | 10,244 | 178.7 MB | 35.7 MB | 34.4 ms | 36.7 ms | 122.5 MB | 399.5 MB | 0/0/0/0 |
| 50,000 | 68.88 s | 54.56 s | 10.00 s | 54.49 s | 50,800 | 907.6 MB | 178.8 MB | 180.6 ms | 186.0 ms | 475.4 MB | 1,879.7 MB | 0/0/0/0 |

Complete 50k pipeline: **≈188 s** wall, all four steps exit 0 (previous audit: the 50k site build was
never part of the benchmark and, when run by the auditor, exited 1 because `llms.txt` had not been
generated).

## What changed in the remediation

| Change | Effect |
|---|---|
| `build_site.py` calls `generate.main()` if `llms.txt`/`llms-full.txt` are missing | the isolated 50k build now completes (exit 0); no manual step ordering |
| Validation gate in `export.py`, `generate.py`, `build_site.py` with a **content-fingerprint stamp** (`exports/.validated.json`) | fail-closed on invalid data without validating three times: 50k validate once (69 s), the other steps reuse the stamp. Export at 50k rose to 54.6 s mainly because it now writes validated output atomically (11 files, ~0.7 GB with the website copies) |
| `row_html` no longer embeds `data-search`/`data-*` copies of every description | tool/listing HTML shrinks; search payload moved out of HTML |
| Compact `website/search-index.json` (only fields the filter uses) | 33% of `catalog.json` at 204 tools (115 KB vs 350 KB); at 50k ≈ 60 MB instead of 180 MB for the browser filter |
| Related tools per page: 5 → 3; compact JSON-LD separators | smaller per-page HTML |
| 50k site size | 907.6 MB (was 911.6 MB with pre-remediation HTML; the earlier "not run" failure is fixed) |

## The 500 MB target at 50k

**Not reached: the complete 50k site is 907.6 MB** (50,800 pages, ~18.7 KB each) with peak build RSS
1.88 GB. Reaching 500 MB would require dropping the per-tool pages or their structured data, which
the brief rules out ("preserve crawlable, useful individual listing pages"). Facts:

- GitHub Pages has a ~1 GB published-site limit; 50k listings leaves ~10% headroom, so **the
  practical ceiling on GitHub Pages is ~50,000 listings**, and 10k (179 MB) is comfortable.
- Further reduction without quality loss would need a different host (Cloudflare Pages has no 1 GB
  site limit) or splitting tool pages per category, which breaks stable `/tools/<id>.html` URLs.
- Recommended scaling past ~25k: keep the dataset (JSON/JSONL/CSV + search index) on Pages, move
  individual tool pages behind a host with no 1 GB cap, or shard the catalogue into per-category
  sub-sites.

## Bottlenecks

- **Validation at 50k: 69 s** — dominated by `jsonschema` per-entry checks (~1.3 ms each). Fine for
  CI; the stamp avoids repeating it.
- **Site build at 50k: 54 s, 1.9 GB RSS** — 50k file writes dominate; memory is page HTML held per
  page, not the whole site.
- **Export at 50k: 55 s** — serialising and atomically writing ~0.7 GB. It is the next thing to
  optimise (stream JSONL directly to disk instead of building it in memory).
- **MCP search: 35 ms median at 10k, 181 ms at 50k** — linear scan, no index. Acceptable locally;
  the first thing to index past 50k.
- **Cold start** of the MCP server: ~51 ms (spawn + tools/list).

Not measured: real latency through GitHub Pages (nothing deployed); incremental rebuilds (every
script rewrites its whole output; the stamp skips validation, not serialisation).
