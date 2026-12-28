# Security policy

## Reporting a vulnerability or a malicious listing

Please do not open a public issue for an undisclosed vulnerability. Use GitHub's private reporting:

**Security → Report a vulnerability** on this repository, or e-mail the maintainer listed in
`.github/CODEOWNERS`.

Include: what you found, the URL or file, and how to reproduce it. A listing that points at malware, a
phishing page, an exfiltration endpoint or an AI prompt-injection payload is treated as a security
issue, not a quality complaint.

**Response target:** acknowledgement within 72 hours, assessment within 7 days.

## Scope

In scope:

- malicious or deceptive listings (malware, phishing, misleading redirects, prompt injection in listing text);
- a submission that could make CI fetch an internal address (SSRF) — `scripts/lib/net.py` blocks private
  IPs, non-HTTPS schemes, IP literals and shorteners; bypasses are in scope;
- workflow or token misuse: `.github/workflows/*` run with least privilege and never check out or
  execute contributor-controlled code in a privileged context;
- script injection through a listing field into generated HTML or Markdown.

Out of scope:

- the security of the tools that are listed (report those to their maintainers; we will update the
  listing and note the advisory);
- denial of service against the static site;
- missing hardening headers on GitHub Pages (we do not control the platform's headers; the built site
  uses no cookies, no third-party scripts, and a restrictive CSP where it is honoured).

## What the repository does to reduce risk

- Listing text is data: escaped on render, scanned for prompt-injection patterns, invisibles and
  base64 blobs before merge.
- Link checking is SSRF-safe and rate limited.
- No secrets are stored in the repository; the site requires no API keys.
- The MCP server is read-only.
- Dependency surface: one test-time dependency (`jsonschema`). Scripts are standard library only.
