# What "verified" means

A listing carries one verification status and a date. The status describes **how much of the record
is backed by official evidence**, not how good the product is.

| Status | Meaning |
|---|---|
| `verified` | **Every non-null claim** in the listing (flags, integrations, pricing model, open-source flag) has supporting evidence of kind `quote` (a passage from the vendor's official site, docs or README), `metadata` (a fact read from repository metadata, e.g. the licence file), or `pass1_text` (a keyword match on the fetched official homepage from the first pass). |
| `maintainer_submitted` | At least one non-null claim could not be backed by official text or metadata. The unconfirmed claims are listed in `data/evidence/<id>.json` → `verification_pass_3.unconfirmed`. |
| `unverified` | Candidate only (`data/candidates/`), never published. |
| `stale` | Was `verified`, but `last_checked` is older than 180 days. The validator rejects a stale date on a `verified` record. |

## What does *not* count (changed in verification pass 3, 2026-12-28)

Pass 2 also accepted a third kind of support: `structural`, an inference from the product's
distribution model — e.g. "an installed desktop application therefore needs no signup". Those are
reasoned guesses, not observations. **Pass 3 excludes them**: a claim supported only structurally is
treated as unconfirmed and the listing drops to `maintainer_submitted`.

Before pass 3, 148 listings were `verified`, of which 102 supporting claims were structural.
After pass 3 the catalogue has **113 `verified`** and **91 `maintainer_submitted`**; the 4 listings
mentioned in the independent audit (`activepieces`, `authentik`, `baserow`, `formbricks`) now carry a
quoted open-source/licence claim instead of the missing one.

## Field-level levels

`data/evidence/<id>.json → verification_pass_3.claims[]` records, per claim:
`{claim, supported, kind, source, quote}` with `kind` in `quote | metadata | pass1_text`. The
`unconfirmed` array lists claims with no acceptable evidence. Nothing is deleted when a claim fails:
`unknown`/`null` stays unknown, and a false value is only stored when a source says so.

## What was actually checked in pass 3

- Licence/open-source: GitHub metadata or a quoted `LICENSE`/README line.
- Pricing model: quoted from the homepage, pricing page or README; `pricing.price` remains `null`
  everywhere (prices change monthly and were not read one by one).
- Flags (self-hosted, no signup, offline, local processing) and integrations (API, CLI, MCP): a fresh
  quote search over the official website and README using the pass-2 keyword rules.
- Nothing was marked verified because a URL returned HTTP 200. HTTP status is stored separately as
  `website.status` in the evidence file.

## Known limits

- A quote is **documentation evidence**, not hands-on testing: we did not install each tool.
- Keyword matching can miss a claim that the vendor words differently; that only causes a
  conservative `maintainer_submitted`, never a false `verified`.
- Claims are matched against the text that existed on 2026-12-28.
- `verification.checked_by` is `verification-pass-3` for machine-supported listings; a human
  maintainer pass is still welcome and can upgrade a listing with a manual note.
