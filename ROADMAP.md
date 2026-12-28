# Roadmap

Dates are targets, not promises. See `analytics/VISIBILITY_REPORT.md` for what was actually measured.

## Now — private bootstrap (done)

- [x] Competitor research with measured numbers
- [x] Taxonomy, schema v1, validator, generators, site, MCP server
- [x] 204 reviewed listings, evidence file per listing
- [x] Contribution forms + issue-to-entry workflow
- [x] Tests and CI workflows
- [ ] Owner review of the private repository (waiting)

## Days 1–7 after approval

- [ ] Flip repository public, set description and 20 topics, enable Pages via Actions
- [ ] Publish v1.0.0 release
- [ ] Submit sitemap to Google Search Console and Bing Webmaster (needs the owner's accounts)
- [ ] Re-run `scripts/measure_visibility.py` for a real baseline

## Days 8–30

- [ ] Grow reviewed listings to 250+; promote `maintainer_submitted` entries to `verified` where evidence
      supports it
- [ ] Answer every submission within 72 hours
- [ ] Publish the CC0 dataset on one dataset platform
- [ ] Publish the MCP server to npm so the Official MCP Registry can accept it
- [ ] Two technical write-ups (Dev.to, Hashnode), original text

## Days 31–60

- [ ] 500 reviewed listings; 20 external contributors
- [ ] Add categories only where the data justifies a page
- [ ] First AI-visibility measurement from real answers
- [ ] Automate stale re-checks for the oldest 100 listings

## Days 61–90

- [ ] 800 reviewed listings; 50 external contributors
- [ ] A published growth report with actuals against the targets in `analytics/`
- [ ] Reduce maintainer time per submission (better bot feedback, fewer manual edits)
- [ ] Decide whether a hosted search index is worth it — only if the static search is demonstrably
      insufficient

## Explicitly not planned

- Paid placement, sponsored ordering or "featured" listings.
- A database or a server. Static files and a CDN keep the cost at zero and the surface small.
- Auto-merging submissions.
- Buying stars, followers or backlinks.
