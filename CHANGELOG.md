# Changelog

Format: one section per release, newest first. Dates are ISO. Data changes are listed with their ids so
a listing's history is traceable.

## Unreleased — private bootstrap

### Added

- Repository structure, MIT code licence, CC0 data licence.
- `schema/tool.schema.json` v1.0.0 — one JSON file per tool as the canonical record.
- Taxonomy: 94 categories (8 groups), 50 capabilities, 41 use cases, 11 platform values.
- 204 reviewed listings in `data/tools/`; 1 unverified candidate in `data/candidates/`; evidence files
  for every listing in `data/evidence/`.
- Validation: schema, duplicate detection, controlled vocabulary, URL normalisation, content-safety scan
  (prompt injection, invisible characters, base64 payloads), verification consistency rules.
- Generation: `exports/tools.json|jsonl|csv`, `CATALOG.md`, 55 category pages, 5 collections,
  4 comparisons, `README.md`, `llms.txt`, `llms-full.txt`.
- Static site: 210+ pages, server-rendered, no JavaScript required, light/dark, sitemap, Atom feed,
  `robots.txt`, JSON-LD (SoftwareApplication, BreadcrumbList, CollectionPage, FAQPage).
- Read-only MCP server with 14 tools, zero dependencies.
- GitHub workflows: validation, generation drift check, link check, stale-listing report, issue-form to
  entry pipeline, unit tests, dependency review.
- Research: competitor analysis with measured GitHub numbers, keyword research with autocomplete
  evidence, GitHub discovery plan, AI discovery notes, growth and distribution research, sources list.
- Analytics baseline framework and 120 AI visibility prompts (all marked not-measurable until launch).

### Notes

- Nothing is published. Repository is private, Pages is disabled, no external submission has been made.
