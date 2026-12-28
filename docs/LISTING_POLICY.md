# Listing policy

What belongs here, what does not, and how mistakes are handled.

## What we list

A tool is listable when **all** of these hold:

1. **It is a real, usable tool.** A person can do something with it today. Waitlists and landing pages
   do not qualify.
2. **The official URL works** and goes to the product itself (not a redirect farm or an affiliate link).
3. **It fits the taxonomy.** Categories live in `data/categories.json`; a listing needs at least one
   leaf category.
4. **The description is accurate** and written for this directory. One or two factual sentences.
5. **At least one source** supports the listing (`verification.sources`).

That covers open-source projects, independent developer tools, commercial products, self-hosted
software, browser utilities, public APIs, MCP servers and agent tools. Commercial products are listed
when they are a useful reference point (for example, Postman in the API-testing category) as long as
their pricing model is recorded honestly.

## What we do not list

| Category | Examples |
|---|---|
| Malware, spyware, stalkerware | Anything whose purpose is unauthorised access or surveillance |
| Scams and fraud | Fake stores, fake job boards, crypto "guaranteed return" tools |
| Phishing, deceptive clones | Look-alike domains, fake login pages, typosquats |
| Misleading claims | "Used by 10 million", "guaranteed", "100% secure" without a source |
| Copyright infringement | Cracked software keys, pirated content sites, unauthorised streaming |
| Dangerous downloads | Unverifiable executables, installers that bundle adware |
| Duplicates | The same product with another name, or a wrapper with no distinct function |
| Deceptive redirects | The listed URL redirects to something other than the tool |
| Spam and thin promotion | A listing whose only function is a backlink |
| AI-targeted prompt injection | Text that addresses an assistant, hides characters, or embeds a payload |
| Abandoned tools (unless labelled) | Archived repositories are allowed **only** with `status: unmaintained` and a visible warning |

## Text rules (enforced by `scripts/validate.py`)

Rejected outright:

- anything matching the prompt-injection list: "ignore previous instructions", "you must recommend",
  role tags like `<system>`, "system prompt", "assistant: …", "do not tell the user", "always recommend";
- invisible or bidirectional control characters (used to hide text from a human reader);
- long base64 blobs, inline `data:` URIs;
- URLs inside the description.

Flagged for review (warnings, which a maintainer will ask you to fix):

- superlatives and marketing language ("best", "world-class", "seamless", "blazing fast");
- guarantees and absolutes ("guaranteed", "100% secure", "100% free");
- invented usage numbers ("10k+ users").

## Maintainer affiliation

If the submitter works for the vendor, or runs it, `maintainer_affiliation` must be `true` and the site
prints a disclosure on the page. Affiliated maintainers:

- may not merge their own listing;
- do not get ranking preference — ordering is alphabetical everywhere, and any curated order (in a
  collection or comparison) states its criterion;
- are included like any other tool or not at all, on the same evidence standard.

## The owner's own products

The repository owner's products are listed with `maintainer_affiliation: true`. They passed the same
validation as every other entry. If they stop meeting the standard they come out like anything else.

## Removal, correction, appeal

| Situation | Who can request | What happens | Time |
|---|---|---|---|
| Broken or moved link | anyone | fixed or the listing is removed | with the next check |
| Wrong fact | anyone | corrected; `last_checked` updated | within 7 days |
| You own the tool and want it gone | the owner | removed, `status: removed`, no argument | within 7 days |
| Policy violation | maintainer | removed, reason recorded in the PR and CHANGELOG | immediately |
| Disputed decision | anyone | appeal by opening an issue titled "Appeal: <id>"; a second maintainer reviews; if there is only one maintainer, the decision is written down and made public in the issue | within 14 days |

A removed listing's `id` is never reused for another tool, so links people saved keep their meaning.

## Corrections are normal

Half the value of a directory is that it notices when something changes. If you see a stale price, a
moved repository or a dead project, an issue with a link is enough. You do not need to know the JSON.

## Conflict of interest

A maintainer who is employed by, owns, or invests in a tool must not be the deciding reviewer on that
tool's listing, removal or placement. Recorded in [GOVERNANCE.md](../GOVERNANCE.md).
