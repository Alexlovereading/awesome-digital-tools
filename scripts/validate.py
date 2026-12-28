#!/usr/bin/env python3
"""Validate every listing in data/tools/ against the schema, the taxonomy and the edit rules.

Usage
  python3 scripts/validate.py                 # validate the whole catalogue
  python3 scripts/validate.py --entry FILE    # validate one file (used by PR checks)
  python3 scripts/validate.py --json          # machine-readable result
  python3 scripts/validate.py --strict        # treat warnings as errors

Exit code 0 when there are no errors, 1 otherwise. Warnings never fail by default.

Rules that are not obvious are documented in docs/LISTING_POLICY.md and docs/VERIFICATION.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import adt  # noqa: E402

try:  # jsonschema is the only third-party dependency and only needed here
    import jsonschema
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError:  # pragma: no cover
    jsonschema = None  # type: ignore[assignment]
    Draft202012Validator = None  # type: ignore[assignment]
    FormatChecker = None  # type: ignore[assignment]

REQUIRED_KEYS = ("id", "name", "description", "website", "categories", "pricing", "verification", "status", "added_at", "updated_at")


class Finding(dict):
    def __init__(self, severity: str, code: str, message: str, entry: str = "", field: str = "") -> None:
        super().__init__(severity=severity, code=code, message=message, entry=entry, field=field)

    def __str__(self) -> str:
        where = f"{self['entry']}" + (f" [{self['field']}]" if self["field"] else "")
        return f"{self['severity'].upper():7s} {self['code']:28s} {where}: {self['message']}"


_VALIDATOR = None


def get_validator():
    """Build the validator once: constructing it per entry dominated validation time."""
    global _VALIDATOR
    if _VALIDATOR is None:
        if Draft202012Validator is None:
            return None
        _VALIDATOR = Draft202012Validator(adt.load_json(adt.SCHEMA_FILE), format_checker=FormatChecker())
    return _VALIDATOR


def schema_errors(entry: dict[str, Any]) -> list[Finding]:
    validator = get_validator()
    if validator is None:
        return [Finding("error", "schema.no_validator", "jsonschema is not installed: pip install -r requirements-dev.txt")]
    out = []
    for err in sorted(validator.iter_errors(entry), key=lambda e: list(e.absolute_path)):
        field = ".".join(str(p) for p in err.absolute_path) or "(root)"
        out.append(Finding("error", "schema.invalid", err.message, entry.get("id", "?"), field))
    return out


def deep_copy_public(entry: dict[str, Any]) -> dict[str, Any]:
    return json.loads(json.dumps(entry))


def validate_entry(entry: dict[str, Any], cats: dict[str, Any], vocab: dict[str, set[str]], path: Path | None = None) -> list[Finding]:
    eid = entry.get("id") or (path.stem if path else "?")
    f: list[Finding] = []
    pub = deep_copy_public(entry)
    pub.pop("_path", None)

    for key in REQUIRED_KEYS:
        if key not in pub:
            f.append(Finding("error", "required.missing", f"missing required field '{key}'", eid, key))
    if f:
        return f

    f.extend(schema_errors(pub))

    # id must equal the filename
    if path is not None and path.stem != pub.get("id"):
        f.append(Finding("error", "id.filename_mismatch", f"id '{pub.get('id')}' does not match filename '{path.name}'", eid, "id"))
    if adt.slugify(pub.get("name", "")) and not pub.get("id", "").startswith(adt.slugify(pub["name"])[:3]):
        f.append(Finding("warning", "id.name_mismatch", "id does not resemble the name; fine if intentional", eid, "id"))

    # categories
    cats_field = pub.get("categories", [])
    for cid in cats_field:
        if cid not in cats:
            f.append(Finding("error", "category.unknown", f"unknown category '{cid}' (see data/categories.json)", eid, "categories"))
    if cats_field and not any(cats.get(cid, {}).get("parent") for cid in cats_field):
        f.append(Finding("warning", "category.no_leaf", "no leaf category; prefer at least one specific (child) category", eid, "categories"))

    # controlled vocabulary
    for field, key in (("capabilities", "capabilities"), ("use_cases", "use_cases"), ("supported_platforms", "supported_platforms")):
        for value in pub.get(field, []) or []:
            if value not in vocab[key]:
                f.append(Finding("error", f"vocab.{field}", f"'{value}' is not in the {field} vocabulary (data/taxonomy.json)", eid, field))
    model = (pub.get("pricing") or {}).get("model")
    if model and model not in vocab["pricing_models"]:
        f.append(Finding("error", "vocab.pricing_model", f"unknown pricing.model '{model}'", eid, "pricing.model"))
    dc = (pub.get("privacy") or {}).get("data_collection")
    if dc and dc not in vocab["data_collection"]:
        f.append(Finding("error", "vocab.data_collection", f"unknown privacy.data_collection '{dc}'", eid, "privacy.data_collection"))

    # URLs
    for field in ("website", "repository", "documentation"):
        url = pub.get(field)
        if url:
            problem = adt.url_problem(url)
            if problem:
                f.append(Finding("error", f"url.{field}", f"{field}: {problem}", eid, field))
            if url != adt.normalize_url(url):
                f.append(Finding("error", f"url.{field}_not_normalised", f"{field} should be '{adt.normalize_url(url)}' (lower-case host, no 'www.', no tracking parameters, no trailing slash)", eid, field))
    for i, src in enumerate(pub.get("verification", {}).get("sources", [])):
        problem = adt.url_problem(src)
        if problem:
            f.append(Finding("error", "url.source", f"sources[{i}]: {problem}", eid, "verification.sources"))

    # evidence / verification consistency
    v = pub.get("verification", {})
    if v.get("status") not in vocab["verification_statuses"]:
        f.append(Finding("error", "verification.status", f"unknown verification.status '{v.get('status')}'", eid, "verification.status"))
    if not v.get("sources"):
        f.append(Finding("error", "verification.no_source", "at least one official source URL is required", eid, "verification.sources"))
    if v.get("status") in ("verified", "stale", "maintainer_submitted") and not v.get("last_checked"):
        f.append(Finding("error", "verification.no_date", f"verification.status '{v.get('status')}' requires last_checked", eid, "verification.last_checked"))
    if v.get("status") == "verified" and adt.is_stale(pub):
        f.append(Finding("error", "verification.verified_but_stale", f"last_checked is older than {adt.STALE_AFTER_DAYS} days — status must be 'stale' until re-checked", eid, "verification.status"))
    if v.get("status") == "stale" and not adt.is_stale(pub):
        f.append(Finding("warning", "verification.marked_stale", "status is 'stale' but last_checked is recent", eid, "verification.status"))
    if v.get("status") == "maintainer_submitted" and not pub.get("submitted_by"):
        f.append(Finding("error", "verification.submitted_by", "maintainer_submitted requires submitted_by", eid, "submitted_by"))
    if v.get("status") == "verified" and not v.get("checked_by"):
        f.append(Finding("warning", "verification.checked_by", "verified without checked_by (who confirmed it?)", eid, "verification.checked_by"))
    added = adt.parse_date(pub.get("added_at"))
    updated = adt.parse_date(pub.get("updated_at"))
    if added and updated and updated < added:
        f.append(Finding("error", "dates.updated_before_added", "updated_at is earlier than added_at", eid, "updated_at"))
    checked = adt.parse_date(v.get("last_checked"))
    if added and checked and checked < added:
        f.append(Finding("error", "dates.checked_before_added", "verification.last_checked is earlier than added_at", eid, "verification.last_checked"))

    # publication gate
    if pub.get("status") == "active" and v.get("status") == "unverified":
        f.append(Finding("error", "gate.unverified_active", "an 'unverified' listing cannot have status 'active' — keep it in data/candidates/ instead", eid, "status"))

    # cross-field consistency (never store a contradiction)
    if pub.get("no_signup") is True and (pub.get("privacy") or {}).get("account_required") is True:
        f.append(Finding("error", "consistency.no_signup_vs_account", "no_signup=true contradicts privacy.account_required=true", eid, "no_signup"))
    if (pub.get("privacy") or {}).get("account_required") is False and pub.get("no_signup") is False:
        f.append(Finding("warning", "consistency.account_vs_no_signup", "account_required=false but no_signup=false", eid, "no_signup"))
    if pub.get("open_source") is True and not pub.get("license"):
        f.append(Finding("warning", "consistency.open_source_no_license", "open_source=true without a licence value", eid, "license"))
    if pub.get("open_source") is True and not pub.get("license"):
        f.append(Finding("error", "consistency.open_source_no_license", "open_source=true requires a licence value", eid, "license"))
    if pub.get("open_source") is True and not pub.get("repository"):
        f.append(Finding("warning", "consistency.open_source_no_repository", "open_source=true without a repository URL (hosted elsewhere?)", eid, "repository"))
    if (pub.get("integrations") or {}).get("mcp") is True and not (pub.get("integrations") or {}).get("mcp_endpoint"):
        f.append(Finding("warning", "consistency.mcp_no_endpoint", "mcp=true without mcp_endpoint (documentation URL?)", eid, "integrations.mcp_endpoint"))
    if (pub.get("pricing") or {}).get("model") == "free" and (pub.get("pricing") or {}).get("free_plan") is False:
        f.append(Finding("error", "consistency.free_model_paid_plan", "pricing.model=free contradicts free_plan=false", eid, "pricing.free_plan"))

    # text hygiene
    desc = pub.get("description", "")
    if len(desc) < 60:
        f.append(Finding("warning", "text.short_description", f"description is only {len(desc)} chars; aim for one complete factual sentence", eid, "description"))
    if re.search(r"https?://|www\.", desc, re.I):
        f.append(Finding("error", "text.url_in_description", "do not put URLs in the description", eid, "description"))
    if desc.endswith("!") or "!!" in desc:
        f.append(Finding("warning", "text.exclamation", "avoid exclamation marks in descriptions", eid, "description"))
    if pub.get("name", "").lower() in (desc.lower()[: len(pub.get("name", "")) + 2],):
        f.append(Finding("warning", "text.name_starts_description", "description begins with the tool name; save those characters", eid, "description"))
    for hit in adt.scan_entry(pub):
        sev = "error" if "prompt-injection" in hit["issue"] or "invisible" in hit["issue"] or "base64" in hit["issue"] or "data URI" in hit["issue"] else "warning"
        f.append(Finding(sev, "content.scan", hit["issue"], eid, hit["field"]))
    return f


SHARED_HOSTS = {"github.com", "gitlab.com", "codeberg.org", "sourceforge.net"}


def load_domain_allowlist() -> dict[str, set[str]]:
    """data/duplicates-allowlist.json: domains that legitimately host several listings.

    Example: grafana.com serves both Grafana and Grafana Loki. Each exception must
    list every id that shares the domain and a reason; a new id on that domain is
    still flagged until someone adds it here.
    """
    path = adt.DATA / "duplicates-allowlist.json"
    if not path.exists():
        return {}
    doc = adt.load_json(path)
    return {d["domain"]: set(d["ids"]) for d in doc.get("domains", [])}


def cross_entry_findings(entries: list[dict[str, Any]]) -> list[Finding]:
    """Duplicates across the catalogue: name, website domain, repository, description."""
    f: list[Finding] = []
    allow = load_domain_allowlist()
    seen: dict[tuple[str, str], str] = {}
    domain_members: dict[str, set[str]] = {}
    for e in entries:
        dom = adt.domain_of(e.get("website")) or ""
        if dom:
            domain_members.setdefault(dom, set()).add(e.get("id", "?"))
    for e in entries:
        eid = e.get("id", "?")
        pushed = []
        if e.get("name"):
            pushed.append(("name", adt.plain_text(e["name"]).lower(), f"duplicate name (also used by {eid})"))
        if e.get("website"):
            dom = adt.domain_of(e["website"]) or ""
            # github.com/gitlab.com host thousands of unrelated projects; only the full URL matters there
            if dom not in SHARED_HOSTS:
                pushed.append(("domain", dom, f"duplicate website domain (also used by {eid})"))
            pushed.append(("url", adt.normalize_url(e["website"]), f"duplicate website URL (also used by {eid})"))
        if e.get("repository"):
            key = adt.repo_key(e["repository"]) or adt.normalize_url(e["repository"])
            pushed.append(("repository", key, f"duplicate repository (also used by {eid})"))
        if e.get("description"):
            pushed.append(("description", adt.plain_text(e["description"]).lower(), f"identical description (also used by {eid})"))
        for kind, value, msg in pushed:
            if not value:
                continue
            key = (kind, value)
            if key in seen:
                if kind == "domain" and value in allow and domain_members.get(value, set()) <= allow[value]:
                    continue  # reviewed exception for a vendor that ships several products
                f.append(Finding("error", f"duplicate.{kind}", msg.replace("{eid}", eid), eid, kind))
            else:
                seen[key] = eid
    return f


def overlapping_names(entries: list[dict[str, Any]]) -> list[Finding]:
    """Names that are substrings of another listing's name (review, don't block).

    Comparing every pair is O(n^2) — at 10k listings that is 100M comparisons and it
    dominated validation time. Names are bucketed by their first four characters (and by
    their last four), because a substring relation almost always shares one of them.
    """
    f: list[Finding] = []
    buckets: dict[str, list[tuple[str, str, str]]] = {}
    for e in entries:
        name = e["name"].lower().strip()
        keys = {name[:4]}
        if len(name) >= 5:
            keys.add("~" + name[-4:])
        for k in keys:
            buckets.setdefault(k, []).append((name, e["id"], e["name"]))
    seen: set[tuple[str, str]] = set()
    for bucket in buckets.values():
        if len(bucket) < 2:
            continue
        for i in range(len(bucket)):
            na, ia, oa = bucket[i]
            for nb, ib, ob in bucket[i + 1:]:
                if ia == ib or na == nb:
                    continue
                short, long = (na, nb) if len(na) <= len(nb) else (nb, na)
                if len(short) >= 5 and short in long:
                    key = tuple(sorted((ia, ib)))
                    if key in seen:
                        continue
                    seen.add(key)
                    f.append(Finding("warning", "duplicate.near_name",
                                     f"name '{oa}' overlaps '{ob}' — check they are different products", ia, "name"))
    return f


STAMP = adt.EXPORTS / ".validated.json"


def data_fingerprint() -> str:
    """sha256 over every listing file plus the schema: changes whenever the catalogue changes."""
    h = hashlib.sha256()
    for fp in sorted(adt.TOOLS_DIR.glob("*.json")):
        h.update(fp.name.encode())
        h.update(fp.read_bytes())
    h.update(adt.SCHEMA_FILE.read_bytes())
    return h.hexdigest()


def write_stamp(fingerprint: str, exports_sha: str | None = None) -> None:
    """Record a validated state. A plain validate run must not wipe the export hash written by
    export.py for the same fingerprint, otherwise the MCP server would refuse to start."""
    if exports_sha is None:
        prev = read_stamp()
        if prev.get("fingerprint") == fingerprint and prev.get("exports_tools_sha256"):
            exports_sha = prev["exports_tools_sha256"]
    adt.EXPORTS.mkdir(parents=True, exist_ok=True)
    # Deterministic on purpose: a timestamp here would make every CI run rewrite the stamp and
    # trip the generated-files drift check.
    STAMP.write_text(json.dumps({
        "fingerprint": fingerprint,
        "exports_tools_sha256": exports_sha,
        "algorithm": "sha256",
    }, indent=1) + "\n", encoding="utf-8")


def read_stamp() -> dict:
    try:
        data = json.loads(STAMP.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def gate() -> list["Finding"]:
    """Fail-closed validation gate for export/generate/build_site.

    If the validation stamp matches the current data fingerprint, the catalogue was already
    validated in this exact state and the check is skipped (this is what keeps a 50k build
    from validating three times). Otherwise the full validation runs; errors are returned and
    the caller must refuse to write. On success the stamp is refreshed.
    """
    fp = data_fingerprint()
    if read_stamp().get("fingerprint") == fp:
        return []
    errors = [f for f in validate_catalog() if f["severity"] == "error"]
    if errors:
        return errors
    write_stamp(fp)
    return []


def validate_catalog() -> list["Finding"]:
    """Validate every listing in data/tools plus cross-entry rules. Reused by export/generate/build."""
    cats = adt.load_categories()
    vocab = adt.vocab_ids()
    findings: list[Finding] = []
    entries = []
    for path in sorted(adt.TOOLS_DIR.glob("*.json")):
        try:
            entry = adt.load_json(path)
        except json.JSONDecodeError as exc:
            findings.append(Finding("error", "json.parse", str(exc), path.stem))
            continue
        entries.append(entry)
        findings.extend(validate_entry(entry, cats, vocab, path))
    findings.extend(cross_entry_findings(entries))
    findings.extend(overlapping_names(entries))
    return findings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entry", help="validate a single entry file")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    ap.add_argument("--strict", action="store_true", help="warnings become errors")
    ap.add_argument("--quiet", action="store_true", help="only print the summary")
    args = ap.parse_args(argv)

    cats = adt.load_categories()
    vocab = adt.vocab_ids()
    findings: list[Finding] = []

    if args.entry:
        path = Path(args.entry)
        try:
            entry = adt.load_json(path)
        except json.JSONDecodeError as exc:
            print(f"ERROR   json.parse {path}: {exc}")
            return 1
        findings.extend(validate_entry(entry, cats, vocab, path))
    else:
        findings.extend(validate_catalog())

    errors = [x for x in findings if x["severity"] == "error"]
    warnings = [x for x in findings if x["severity"] == "warning"]
    if args.json:
        print(json.dumps({"errors": len(errors), "warnings": len(warnings), "findings": findings}, indent=2))
    else:
        if not args.quiet:
            for x in findings:
                print(str(x))
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    if not args.entry and not errors:
        # a clean catalogue validation is remembered so later steps need not repeat it
        write_stamp(data_fingerprint())
    if args.strict and warnings:
        return 1
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
