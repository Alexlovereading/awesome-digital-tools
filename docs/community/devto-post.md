# Draft: Dev.to / Hashnode post

**Title:** 204 tools, one JSON file each: why this directory is not a README

**Tags:** opensource, github, data, productivity

---

Most "awesome lists" are one Markdown file. That works until the file is 1.8 MB, the pull-request queue is
9,000 deep, and you cannot tell whether a price was true last week or last year. I checked: `awesome-mcp-servers`
had 9,136 open pull requests against 5,298 merged in its entire history, and `awesome-ai-agents` had 1,574
open against 68 merged. Those numbers are from the GitHub API on 28 December 2026 and they are in my repo's
research folder with the raw responses.

So I built the opposite shape for **Awesome Digital Tools**: one JSON file per tool, everything else
generated.

## The data model is the interesting part

Every listing carries more than a link:

```json
{
  "id": "bruno",
  "pricing": { "model": "open_source" },
  "open_source": true,
  "license": "MIT",
  "self_hosted": null,
  "no_signup": true,
  "integrations": { "api": null, "cli": true, "mcp": null },
  "verification": { "status": "verified", "last_checked": "2026-12-28", "sources": ["https://usebruno.com"] }
}
```

`null` means *we did not verify it*. It never means "no". `verification.status` says whether a maintainer
read the sources or the vendor just said so. Those two rules killed most of my own sloppy claims: of 204
listings, only 60 had every claim supported by evidence I could point at. The other 144 are labelled
`maintainer_submitted` with the exact unconfirmed fields written into `data/evidence/`.

## Three things I got wrong first

1. Duplicate detection flagged every project whose site is a GitHub URL, because they all share the domain
   `github.com`. Fixed with a shared-host allowlist plus an explicit vendor allowlist for `grafana.com` and
   `langchain.com`.
2. I marked a listing "verified" because its homepage returned 200. That proves the page loads, not that the
   price is right. Availability now lives in a separate evidence file and does not touch verification status.
3. `awesome-cli-apps` was listed as "quiet but working" in my notes until the API told me it is archived.

## What automation can and cannot do

The validator catches schema errors, duplicates, contradictions (`no_signup: true` with
`account_required: true`), non-HTTPS URLs, and text that tries to talk to an AI system ("ignore previous
instructions", invisible characters, base64 blobs). That last check exists because a directory that feeds
AI agents is a prompt-injection target.

What it cannot do is tell you the pricing page changed. That is why every listing has `last_checked` and
anything older than 180 days becomes `stale`.

## Try it

Repo: <link — only after launch>
Data: `/catalog.json`, `/catalog.jsonl`, `/catalog.csv` — CC0, no attribution needed
MCP server: 14 read-only tools, no dependencies, no SDK

If you have a tool that belongs there, the submission form is five fields and a bot turns it into the file.
