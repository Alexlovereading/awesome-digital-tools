# Methodology

How the initial catalogue was researched, and how later listings are checked. The point of writing this
down is that you can audit it.

## What a listing is

One JSON file at `data/tools/<id>.json`. Everything else — `CATALOG.md`, category pages, the website,
`exports/tools.json`, `llms-full.txt` — is generated from those files by `scripts/generate.py`,
`scripts/export.py` and `scripts/build_site.py`. Nothing hand-edits the generated output.

## How the first 200+ listings were produced

1. **Candidate selection.** Tools were chosen per category from the official project sites and
   repositories: established open-source projects, smaller independent ones, self-hosted software,
   browser utilities and a small number of commercial products needed as comparison points (Postman,
   Photopea, TablePlus, LM Studio and others). Owner-affiliated products were included and disclosed.
2. **Repository facts.** For every listing with a GitHub repository, the API was queried on
   **2026-12-28** for the licence, archive status, last push and star count. Where GitHub's detector
   returned "Other", the repository's `LICENSE` file was fetched and classified by explicit markers
   (see `LICENSE_MARKERS` in `scripts/build_catalogue.py`). Those raw responses are kept in
   `data/evidence/<id>.json`.
3. **Site facts.** Each official homepage was fetched through the SSRF-safe fetcher in
   `scripts/lib/net.py`. The response status, title and final URL are stored in the evidence file.
4. **Claim checking.** Each non-null boolean claim (`self_hosted`, `no_signup`, `api`, `mcp`,
   `offline_support`, `local_processing`) and the pricing model were checked against the fetched text
   with keyword evidence. A claim with no supporting evidence is listed in
   `claims_unsupported` for that entry.
5. **Status assignment.**
   - `verified` — every non-null claim has evidence of kind `quote` (official text), `metadata`
     (licence/repository facts) or `pass1_text` (first-pass homepage keyword match). Structural
     inference from a distribution model is **not** accepted after pass 3. Current count: **113**.
   - `maintainer_submitted` — one or more claims could not be backed by official text or metadata.
     **91** listings. The unconfirmed claims are listed per entry in
     `data/evidence/<id>.json → verification_pass_3.unconfirmed`.
   - `unverified` — no usable official page. 1 candidate (Screaming Frog returns HTTP 403 to automated
     clients), kept in `data/candidates/` and not published.
   - `unmaintained` — the repository is archived. 5 listings (MinIO, Flowise, File Browser, AutoGen,
     Watchtower were archived as of this date). They stay visible with a warning rather than vanishing.
6. **Descriptions.** Written for this directory, not copied from the projects. Banned patterns
   (superlatives, guarantees, invented user counts) are enforced by the validator's content scan.

## What we did not do

- We did not copy entries from other directories, including the ones in the competitor research.
- We did not claim a price. `price` is null for every listing in this pass; only the pricing *model* is
  recorded. Prices move monthly and a wrong number is worse than an empty field.
- We did not mark anything "verified" because a homepage returned HTTP 200. Availability is recorded
  separately in the evidence file and is not a verification.
- We did not invent download counts, ratings, reviews or testimonials. There is no `aggregateRating`
  in the structured data because there are no ratings on the page.
- We did not run a keyword-volume tool; none was available. See `research/KEYWORD_RESEARCH.md` for what
  was measured instead and what was not measured at all.

## Known limits of the initial pass

- **Breadth over depth.** 204 listings got a real check of identity, licence and explicit flags; none got
  a human reading of every pricing page. That is why 91 are still labelled `maintainer_submitted` and the
  number of `verified` entries is reported honestly rather than inflated.
- **English only.** Descriptions are English. The taxonomy is English.
- **Pricing detail is thin on purpose.** `pricing.price` is null throughout. Free-plan availability is
  null unless the vendor states it plainly.
- **Feature claims are conservative.** Where a capability was not clearly documented, it is absent from
  `capabilities` rather than assumed.
- **One point in time.** Everything is dated 2026-12-28. Repositories get archived and pricing pages
  change; that is what `check-links` and the stale rule (180 days) are for.

## How to re-run or extend the research

```bash
GH_TOKEN=... python3 scripts/build_catalogue.py     # re-fetch metadata for the seed rows
python3 scripts/validate.py                         # schema + duplicate + content checks
python3 scripts/audit.py                            # coverage report: what is unknown where
python3 scripts/check_links.py                      # are the URLs still alive
```

`scripts/audit.py` prints the fields with the most `null` values per category, which is where the next
review pass should go.

## Reviewing an update (for maintainers)

1. `python3 scripts/validate.py --entry data/tools/<id>.json`
2. Open the first source in `verification.sources`. Check price, licence and the flagged booleans.
3. Edit the file if the numbers changed; set `verification.last_checked` to today and bump `updated_at`.
4. If you checked everything, set `verification.status` to `verified`, `verification.checked_by` to your
   handle, and put what you saw in `verification.notes`.
5. If the source is gone, set `status` to `removed` (or `unmaintained` if the project is archived) and
   say why in `limitations` or the issue.

## Corrections

Anyone can report an incorrect listing. A correction that cites a source is applied within the review
target (7 days) and the listing keeps its history in the commit that changed it.


## Pricing model vs licence (clarified 2026-12-28)

`pricing.model` and `license` are different facts and are never substituted for each other:

- **`license`** (SPDX id or `proprietary`) describes the software licence.
- **`pricing.model = open_source`** records that a product is open-source licensed. It does **not**
  assert that the hosted service or paid tiers are free of charge. The listing shows "Open source
  licence — price not recorded" unless a price is verified.
- **`pricing.model = free`** means the vendor states the core product costs nothing. Only this value
  drives the "free" filter, the `find_free_tools` MCP filter and `isAccessibleForFree` in JSON-LD.
- **`unknown`/`null`** stays unknown; no price or licence is inferred from another field.
