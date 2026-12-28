# Performance and scalability

Measured on the build machine (2 vCPU ARM64, Python 3.14) on 2026-12-28 with
`python3 scripts/benchmark.py`. Each size uses a throwaway `ADT_ROOT`: real schema, taxonomy,
docs and collection definitions plus N generated listings (unique ids and URLs, descriptions
recycled from real entries with a suffix so they stay unique). Nothing synthetic is committed.
Raw result: `reports/benchmark.json` · table: `reports/benchmark.md`.

| Tools | validate | export | generate | build site | pages | site size | exports | MCP median | MCP p95 | validate RSS |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,000 | 1.44s | 0.22s | 0.22s | 0.52s | 1,119 | 22.3 MB | 3.8 MB | 3.8 ms | 3.9 ms | 36.8 MB |
| 10,000 | 13.14s | 2.33s | 1.95s | 7.53s | 10,244 | 215.3 MB | 37.6 MB | 33.8 ms | 38.5 ms | 121.8 MB |
| 50,000 | 73.99s | 10.68s | 49.60s | not run | — | — | 188.0 MB | 173.8 ms | 184.5 ms | 478.5 MB |

The 50,000-tool row skips the site build on purpose: 50k HTML pages in a temporary directory is a
multi-gigabyte tree with no added information. Site time scales linearly (0.52 s → 7.53 s for
10x), so the extrapolation is ~38 s, not a measurement.

## Bottlenecks found and fixed

| Problem | Effect | Fix |
|---|---|---|
| `overlapping_names()` compared every pair of listings | O(n²): validation at 10k took **63 s** and most of it was this loop | Bucket names by first/last four characters; substring matches almost always share a bucket. 10k validation: **63 s → 13 s**. Output compared with the naive version on the live catalogue (same 15 warnings). |
| `schema_errors()` built a new `Draft202012Validator` for every entry | 10k entries re-parsed the schema 10k times | One cached validator (`get_validator()`). |
| Synthetic benchmark URLs shared one domain | Validation correctly failed on duplicate domains, masking timings | Benchmark now gives each listing a unique domain. |

## What the numbers mean

- **10,000 listings**: full validate + export + generate + site build is ~25 s on 2 vCPUs, under
  500 MB peak for the largest step (site build at 10k: 454 MB observed in the earlier run). That
  fits comfortably in GitHub Actions' default runners.
- **Search**: the MCP server loads `exports/tools.json` once (33 MB at 10k, 188 MB at 50k) and does
  a linear scan. 34 ms median at 10k, 174 ms at 50k. Linear, no index — acceptable for a local
  stdio tool, and noted as the first thing to change if 50k+ becomes real.
- **Site size** is dominated by per-tool HTML (about 21 KB per page including the list markup on
  category pages). GitHub Pages serves 1 GB per site; 10k tools is ~215 MB, 50k would need the
  paginated build to be split or the tool pages trimmed.
- **Pagination**: the tools index is split at 72 per page; at 10k that is 139 list pages, all
  static, each linking prev/next.

## Not measured

- Real-world latency through GitHub Pages CDN (nothing deployed while the repository is private).
- Incremental builds: every script rewrites its whole output. At 204 listings this is fast enough;
  at 10k the site build is 7.5 s, so incremental rebuilding is not yet worth the complexity.
