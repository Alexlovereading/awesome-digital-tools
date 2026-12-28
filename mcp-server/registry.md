# Registry metadata — prepared, not submitted

Everything here is ready so publication is a few commands **after** the owner approves a public
repository and (if needed) a package.

Checked against the official docs on **2026-12-28**.

## Official MCP Registry (preview)

- Registry URL: <https://registry.modelcontextprotocol.io> · docs: <https://modelcontextprotocol.io/registry/quickstart>
- The registry is **in preview** ("breaking changes or data resets may occur").
- Names are reverse-DNS and the namespace must be owned: `io.github.Zer-0ne/awesome-digital-tools`.
- It hosts **metadata only**, not artifacts. A server is published either
  1. **as a package** (npm, PyPI, NuGet, OCI, MCPB) with ownership evidence in the package
     metadata, or
  2. **as a remote** (`remotes[]` with a public `streamable-http` URL).
- Publishing uses the `mcp-publisher` CLI. GitHub authentication is supported.

### Status for this server

| Requirement | State |
|---|---|
| `server.json` | Written: `mcp-server/server.json` (schema `2025-12-11`) |
| Public repository | **No** — repo is private until launch (B-1) |
| Package on PyPI/npm | **No** — `mcp-server/pyproject.toml` is ready (`awesome-digital-tools-mcp`), nothing uploaded |
| Public remote endpoint | **No** — this server is stdio only by design |

So the registry step is blocked on: make the repo public → publish the Python package to PyPI
(from a machine with a PyPI token) → fill `packages[]` in `server.json` with the PyPI entry →
`mcp-publisher publish`.

## Glama

- <https://glama.ai/mcp/servers> — 154,160 servers listed on 2026-12-26 (their counter).
- Glama indexes public GitHub repositories and scores licence, quality and maintenance. It has an
  API for the directory (`https://glama.ai/mcp/reference`).
- `mcp-server/glama.json` (`maintainers: ["Zer-0ne"]`) lets the owner claim the listing.

Blocked on the repository becoming public.

## Other legitimate directories

| Directory | What it needs | Status |
|---|---|---|
| Smithery (`smithery.ai`) | Public repo or hosted URL; builds an image from the repo | Blocked on B-1 |
| PulseMCP | Public repo / public endpoint | Blocked on B-1 |
| awesome-mcp-servers (punkpeye) | PR adding one line to the list | Draft ready in `docs/community/`; do not send before launch |
| MCP Registry aggregators | They mirror the official registry | Automatic after the registry entry exists |

## What is deliberately not done

- Nothing is published to PyPI, npm, Glama, Smithery, PulseMCP or the official registry.
- `server.json` has empty `packages` and `remotes` on purpose: an empty entry would be rejected and a
  fake remote would be dishonest.
