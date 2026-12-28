# What "verified" means

The word is used in one specific way here, and the field is deliberately narrow.

| `verification.status` | What it claims | What it does not claim |
|---|---|---|
| `verified` | A maintainer read the official sources listed in `verification.sources` on `last_checked` and confirmed **every value shown in the listing** | That the tool is good, safe, actively developed, or that its own marketing is true |
| `maintainer_submitted` | The values come from the vendor's own material (or the submitter's notes) and were **not** independently confirmed | Nothing beyond "this is what they say" |
| `stale` | It was verified, but `last_checked` is older than 180 days | Nothing current |
| `unverified` | A candidate that has not been checked. Kept in `data/candidates/`, never published | — |

## A 200 response is not verification

An availability check proves the page loads. That is recorded separately, in `data/evidence/<id>.json`
(`website.status`, `website.final_url`), and it does **not** change `verification.status`. A site can
return 200 while the price, the licence and the feature list on it are all different from what a
directory says.

## `null` is not `false`

Every boolean can be `true`, `false` or `null`. `null` means **we did not verify it**. `false` is stored
only when a source says so. So:

- `"self_hosted": null` — we do not know whether it can be self-hosted.
- `"self_hosted": false` — the vendor's own material says it cannot.
- `"no_signup": true` — the primary use path needs no account.

This is why the schema allows `null` everywhere and why the site prints "unknown" rather than blank.

## What the validator enforces

- `verified` requires `last_checked`; if that date is more than 180 days old, the status must be changed
  to `stale` (the validator fails the build otherwise).
- `maintainer_submitted` requires `submitted_by`.
- `verified` should have `checked_by` set (a warning, not an error, so the build does not break on a
  recovered stale entry).
- At least one `https://` source is required for every listing, and private IPs, URL shorteners and
  non-HTTPS links are rejected.

## The 180-day rule

`verification.last_checked` older than 180 days is stale. A scheduled workflow flags stale entries and
opens an issue listing them. The listing stays visible, labelled stale, until someone re-checks it.
Silently deleting a tool because nobody re-checked it would make the catalogue worse, not better.

## How to move an entry from `maintainer_submitted` to `verified`

1. Open the first source URL. Check pricing model, licence, and the flags that are `true` or `false`.
2. Fix anything that is wrong. Set `null` for anything you could not confirm.
3. Set `verification.last_checked` to today, `updated_at` to today.
4. Set `verification.status` to `verified`, `verification.checked_by` to your handle.
5. Write what you actually saw in `verification.notes` — one line is enough, e.g.
   "pricing page lists free tier + $9/mo team plan; repo MIT; self-host via docker confirmed".
6. Run `python3 scripts/validate.py --entry data/tools/<id>.json`.

## What the initial pass actually confirmed

From `docs/METHODOLOGY.md`:

- licence — from the GitHub API, or from the repository `LICENSE` file when GitHub's detector returned
  "Other", or from the vendor page for a handful of non-GitHub projects;
- identity and availability — official homepage fetched; status and title recorded;
- explicit flags — matched against the fetched page text, with the unmatched ones recorded in
  `data/evidence/<id>.json` → `claims_unsupported`;
- 148 of 204 listings have every non-null claim supported and are marked `verified`; 56 are
  `maintainer_submitted` with the gaps recorded per entry (`data/evidence/<id>.json`).
