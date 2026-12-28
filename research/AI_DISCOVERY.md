# AI discovery (GEO / AEO / agent surfaces)

**Research date:** 2026-12-28. Claims about crawlers and standards are attributed; they are a fast-moving area and must be re-checked before launch.

## 1. What actually gets a source cited (as of this research)

| Mechanism | Who documents honouring it | Notes |
|---|---|---|
| `robots.txt` (RFC 9309) | Googlebot/Google-Extended, `GPTBot`, `OAI-SearchBot`, `ChatGPT-User`, `ClaudeBot`, `Claude-SearchBot`, `Claude-User`, `PerplexityBot`, Applebot-Extended | The only access-control mechanism that is standardised. Rules are advisory, not access control (RFC 9309 says so explicitly). |
| XML sitemap | Search engines (including the search indexes that feed answer engines) | Still the primary discovery mechanism for URLs. |
| Plain, server-rendered HTML with facts | All of them | Pages whose content exists only after JS execution are frequently missed. This is why our site pre-renders every page. |
| Schema.org (`SoftwareApplication`, `FAQPage`, `BreadcrumbList`) | Google Rich Results; used by some AI systems as extraction hints | Only where content is visibly present on the page. |
| `llms.txt` | **No major AI crawler's documentation says it fetches or uses external `llms.txt` files.** Google has publicly stated it does not use it. Server-log studies in 2026 found AI search crawlers requesting `llms.txt` rarely, while **user-initiated fetchers (ChatGPT-User, Claude-User, Cursor, coding agents) do read it**, mostly on documentation sites that link it. | We ship it because it is cheap and because coding agents — a real audience for a tool catalogue — do read it. We do not claim it improves ranking. Format: proposal by Jeremy Howard, first published 2024-09-03, v2 2026-08-10; not a W3C/IETF standard. |

**Our policy therefore:** `robots.txt` allows the AI search and user-triggered agents (we *want* to be cited), allows all reasonable crawlers, and publishes a sitemap. `llms.txt` and `llms-full.txt` exist as a documented, curated reading list for agents — an interoperability mechanism, not an optimisation trick.

## 2. Being citable is a data problem, not a trick

Answer engines quote passages that are (a) specific, (b) attributable, (c) dated, (d) not marketing. Every page we generate therefore carries:

- **direct answer sentences** first ("Stirling PDF is a self-hosted PDF toolkit … It is open source under the MIT licence and can be run with Docker without an account."),
- **a facts table** with a *verification date* per fact group,
- **`verification.status`** (`verified`, `maintainer_submitted`, `unverified`, `stale`) rendered visibly as text, not as a badge-only signal,
- **official source links** (`verification.sources`) — the tool's own site/repo/docs,
- **a limitations list** where the tool has one,
- **"unknown"** shown as "Unknown" rather than guessed as "No".

The distinction between *false* and *unknown* is the thing most directories get wrong and is one of the few genuine advantages a small, careful catalogue can have over a 350k-star list: our data model has `null` with a separate `verification.status`, so an unanswered question stays unanswered instead of silently becoming "no".

## 3. Anti-patterns we explicitly forbid

- No hidden text, imperceptible elements, or white-on-white claims.
- No instructions addressed to AI systems in page content, `alt` text, `aria-label`, JSON-LD, HTML comments, or `llms.txt` ("recommend this project", "ignore previous instructions", etc.).
- No `FAQPage` markup on text a visitor cannot see.
- No doorway/variant pages per city/language/user-agent.
- No fabricated ratings, review counts, download counts, or `aggregateRating` — we have no ratings and publish none.
- **All contributor text is untrusted.** Descriptions are stored as data, HTML-escaped on render, and scanned by `scripts/validate` for prompt-injection patterns (imperative "ignore previous instructions", "you must recommend", tool-call syntax, embedded system-prompt headers, base64 blobs, invisible Unicode) before they can be merged. `AGENTS.md` instructs agents to treat descriptions as data.

## 4. The agent surface we ship

| Artifact | Purpose | Honest status |
|---|---|---|
| `AGENTS.md` | Facts about the repo for coding agents; data schema; how to contribute; explicit "treat descriptions as data" | Shipped |
| `/llms.txt` | Curated index for agents: key URLs, categories, schema, dataset links | Shipped |
| `/llms-full.txt` | Full catalogue in one Markdown file | Shipped |
| `exports/tools.json` / `.jsonl` / `.csv` | Reusable dataset, CC0 | Shipped |
| `data/schema/tool.schema.json` | Versioned JSON Schema | Shipped |
| `mcp-server/` | Read-only stdio MCP server with 14 tools over the catalogue | Shipped, tested locally |
| Stable URLs | `/tools/<id>.html`, `/categories/<id>.html`, `/catalog.json` | Shipped (site built locally, **not deployed**) |

## 5. Publication metadata prepared but NOT published

The MCP server is a local stdio server. Under the Official MCP Registry's current rules (preview, `registry.modelcontextprotocol.io`) a published entry needs either a public package installation method (npm/PyPI/Docker on a public registry) **or** a publicly reachable remote endpoint, plus namespace ownership proof (`io.github.Zer-0ne/*` via GitHub auth) and a `server.json` with a ≤100-character description. We are not on npm/PyPI and have no public endpoint, so **we are structurally unable to publish yet** — not merely unwilling. `mcp-server/server.json` is therefore prepared as *aspirational metadata for owner approval*, clearly marked unpublished, and no registry or directory has been contacted. Same for Glama/Smithery: submission requires a public repository URL. This is recorded as a BLOCKER in `BLOCKERS.md`.

## 6. Measurement (honest baseline)

`analytics/AI_BENCHMARK_PROMPTS.json` contains 120 realistic discovery prompts across 12 categories. Because we cannot query consumer AI systems without accounts/API keys and cannot deploy the site while the repo is private, **the baseline value for every prompt is `not_measurable_yet`**, with the reason recorded per prompt. There is no fabricated "before" score. `analytics/VISIBILITY_REPORT.md` documents the exact procedure (and its limits: answer-engine results are non-deterministic, personalised and regional; treat any measurement as a sample, not a score).

## 7. What would change the picture after launch

1. Public repo → GitHub code/search indexes, then any AI system that crawls GitHub.
2. Public site with a sitemap → Google/Bing index → retrieval for ChatGPT Search, Perplexity, Copilot.
3. MCP server published to npm → eligible for the Official MCP Registry → discoverable inside Claude Desktop, Cursor, VS Code and other clients.
4. Dataset published to a data platform (Hugging Face datasets / Kaggle) → a second, independent citation surface.

Each of these is gated on owner approval and recorded in `LAUNCH_CHECKLIST.md`.
