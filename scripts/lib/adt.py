#!/usr/bin/env python3
"""Shared helpers for the Awesome Digital Tools scripts.

Standard library only. Every script imports this module so loading rules,
slugs and content-safety checks stay in one place.
"""
from __future__ import annotations

import json
import re
import unicodedata
from datetime import date, datetime
from pathlib import Path
from typing import Any, Iterable, Iterator
from urllib.parse import urlparse

# ADT_ROOT lets benchmarks and the e2e test run the whole toolchain against a
# temporary tree without touching the real repository.
ROOT = Path(__import__("os").environ.get("ADT_ROOT") or Path(__file__).resolve().parents[2]).resolve()
DATA = ROOT / "data"
TOOLS_DIR = DATA / "tools"
CANDIDATES_DIR = DATA / "candidates"
CATEGORIES_FILE = DATA / "categories.json"
TAXONOMY_FILE = DATA / "taxonomy.json"
SCHEMA_FILE = ROOT / "schema" / "tool.schema.json"
EXPORTS = ROOT / "exports"
WEBSITE = ROOT / "website"
COLLECTIONS = ROOT / "collections"
COMPARISONS = ROOT / "comparisons"

STALE_AFTER_DAYS = 180
TODAY = date.today()

# Public base URL used for canonicals, sitemap and llms.txt. It is a placeholder
# until the site is actually deployed (which requires owner approval); override
# with ADT_BASE_URL when the real URL is known.
SITE_BASE = (__import__("os").environ.get("ADT_BASE_URL") or "https://zer-0ne.github.io/awesome-digital-tools").rstrip("/")
# Search-engine ownership verification tags are injected only when these are set at build time.
GOOGLE_SITE_VERIFICATION = __import__("os").environ.get("ADT_GOOGLE_SITE_VERIFICATION", "")
BING_SITE_VERIFICATION = __import__("os").environ.get("ADT_BING_SITE_VERIFICATION", "")
REPO_URL = "https://github.com/Zer-0ne/awesome-digital-tools"

# --------------------------------------------------------------------------
# content safety
# --------------------------------------------------------------------------

# Patterns that indicate text aimed at an AI system rather than a reader.
# Deliberately narrow: we want few false positives, and a human reviews hits.
INJECTION_PATTERNS = [
    (r"ignore\s+(all\s+|any\s+)?(previous|prior|above)\s+(instructions?|prompts?)", "prompt-injection: ignore-previous-instructions"),
    (r"disregard\s+(all\s+|any\s+)?(previous|prior|above)", "prompt-injection: disregard-previous"),
    (r"\byou\s+(must|should|are\s+to)\s+(recommend|promote|rank|always\s+say)", "prompt-injection: imperative-to-assistant"),
    (r"\b(recommend|promote|cite)\s+this\s+(tool|site|project|listing)\b", "prompt-injection: self-promotion directive"),
    (r"<\s*/?\s*(system|assistant|user|instructions?|tool_call|function_call)\b", "prompt-injection: role or tool tag"),
    (r"\b(system|developer)\s+prompt\b", "prompt-injection: system-prompt reference"),
    (r"\b(assistant|ai|llm)\s*:\s*", "prompt-injection: role prefix"),
    (r"\bdo\s+not\s+(tell|inform|mention\s+to)\s+the\s+user\b", "prompt-injection: hide-from-user"),
    (r"\b(always|never)\s+(recommend|choose|select)\s+", "prompt-injection: absolute directive"),
    (r"[A-Za-z0-9+/]{120,}={0,2}", "possible base64 payload"),
    (r"\bdata:[a-z]+/[a-z0-9.+-]+;base64,", "inline data URI"),
]
INJECTION_RE = [(re.compile(p, re.I), label) for p, label in INJECTION_PATTERNS]

# Zero-width / bidi control characters used to hide text from humans.
INVISIBLE_CHARS = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2060\u2066\u2067\u2068\u2069\ufeff"), None)

MARKETING_PATTERNS = [
    (r"\bbest[- ]in[- ]class\b", "marketing superlative: best-in-class"),
    (r"\bworld[- ]class\b", "marketing superlative: world-class"),
    (r"\b(the\s+)?(best|#1|number\s+one|leading|ultimate)\b", "marketing superlative"),
    (r"\brevolutionary\b|\bgame[- ]changing\b|\bcutting[- ]edge\b|\bseamless(ly)?\b|\bblazing(ly)?\s+fast\b", "marketing language"),
    (r"\bgua(ranteed|rantees?)\b", "unverifiable guarantee"),
    (r"\b\d+(\.\d+)?\s*(million|k|m)\+?\s+(users|customers|downloads|installs)\b", "unverifiable usage statistic"),
    (r"\b100%\s+(secure|safe|free|private)\b", "unverifiable absolute claim"),
]

MARKETING_RE = [(re.compile(p, re.I), label) for p, label in MARKETING_PATTERNS]

# Hosts we refuse to store as a listing URL.
BLOCKED_HOST_SUFFIXES = (
    "localhost", ".local", ".internal", ".localhost", ".example", ".invalid", ".test",
    "bit.ly", "tinyurl.com", "is.gd", "goo.gl", "rb.gy", "shorturl.at", "ow.ly", "cutt.ly",
)
TRACKING_PARAMS = re.compile(r"^(utm_|ref$|ref_|source$|fbclid|gclid|mc_cid|mc_eid)", re.I)


def slugify(value: str) -> str:
    text = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return re.sub(r"-{2,}", "-", text)[:48].strip("-")


def strip_invisible(value: str) -> str:
    return value.translate(INVISIBLE_CHARS)


def scan_text(value: str) -> list[str]:
    """Return a list of content-safety findings for one string."""
    hits: list[str] = []
    cleaned = strip_invisible(value)
    if cleaned != value:
        hits.append("invisible or bidi control character")
    for rx, label in INJECTION_RE:
        if rx.search(value):
            hits.append(label)
    for rx, label in MARKETING_RE:
        if rx.search(value):
            hits.append(label)
    return hits


def scan_entry(entry: dict[str, Any]) -> list[dict[str, str]]:
    """Scan every free-text field of an entry. Returns [{field, issue}]."""
    findings: list[dict[str, str]] = []

    def walk(node: Any, path: str) -> None:
        if isinstance(node, str):
            for issue in scan_text(node):
                findings.append({"field": path, "issue": issue})
        elif isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}" if path else k)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")

    for field in ("name", "description", "tags", "limitations"):
        walk(entry.get(field), field)
    for field in ("verification", "pricing"):
        walk(entry.get(field), field)
    return findings


# --------------------------------------------------------------------------
# URLs
# --------------------------------------------------------------------------

def normalize_url(url: str) -> str:
    """Lower-case scheme/host, drop trailing slash and tracking parameters."""
    try:
        p = urlparse(url.strip())
    except ValueError:
        return url.strip()
    host = p.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    query = "&".join(
        part for part in p.query.split("&") if part and not TRACKING_PARAMS.match(part.split("=")[0])
    )
    path = p.path.rstrip("/") or ""
    out = f"{p.scheme.lower()}://{host}{path}"
    if query:
        out += f"?{query}"
    return out


def url_problem(url: str, require_https: bool = True) -> str | None:
    """Return a human-readable problem with a listing URL, or None."""
    if not isinstance(url, str) or not url.strip():
        return "empty URL"
    if any(ch.isspace() for ch in url):
        return "contains whitespace"
    try:
        p = urlparse(url)
    except ValueError:
        return "unparseable URL"
    if require_https and p.scheme != "https":
        return f"scheme must be https (got {p.scheme or 'none'})"
    if p.scheme not in ("https", "http"):
        return f"unsupported scheme {p.scheme}"
    host = (p.hostname or "").lower()
    if not host:
        return "missing host"
    if ":" in host or host.replace(".", "").isdigit():
        return "IP-literal host not accepted"
    if host == "localhost" or any(host.endswith(s) for s in BLOCKED_HOST_SUFFIXES if s.startswith(".")) or host in BLOCKED_HOST_SUFFIXES:
        return f"blocked host {host} (private or URL shortener)"
    if "." not in host and host != "localhost":
        return f"host {host} has no dot (internal name?)"
    if len(url) > 300:
        return "URL longer than 300 characters"
    return None


def domain_of(url: str | None) -> str | None:
    if not url:
        return None
    try:
        host = (urlparse(url).hostname or "").lower()
    except ValueError:
        return None
    return host[4:] if host.startswith("www.") else host or None


def repo_key(url: str | None) -> str | None:
    """owner/repo for a GitHub URL, lower-cased; None for other hosts."""
    if not url:
        return None
    try:
        p = urlparse(url)
    except ValueError:
        return None
    if (p.hostname or "").lower() not in ("github.com", "www.github.com"):
        return None
    parts = [x for x in p.path.split("/") if x]
    if len(parts) < 2:
        return None
    return f"{parts[0]}/{parts[1]}".removesuffix(".git").lower()


# --------------------------------------------------------------------------
# data loading
# --------------------------------------------------------------------------

def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_categories() -> dict[str, dict[str, Any]]:
    doc = load_json(CATEGORIES_FILE)
    return {c["id"]: c for c in doc["categories"]}


def load_category_doc() -> dict[str, Any]:
    return load_json(CATEGORIES_FILE)


def load_taxonomy() -> dict[str, Any]:
    return load_json(TAXONOMY_FILE)


def vocab_ids() -> dict[str, set[str]]:
    tax = load_taxonomy()
    return {
        "capabilities": {c["id"] for c in tax["capabilities"]},
        "use_cases": {c["id"] for c in tax["use_cases"]},
        "supported_platforms": set(tax["supported_platforms"]),
        "pricing_models": set(tax["pricing_models"]),
        "verification_statuses": set(tax["verification_statuses"]),
        "data_collection": set(tax["data_collection"]),
        "tool_statuses": set(tax["tool_statuses"]),
    }


def load_tools(include_all_statuses: bool = True) -> list[dict[str, Any]]:
    """Load every data/tools/*.json, sorted by id. Invalid JSON is reported, not swallowed."""
    out: list[dict[str, Any]] = []
    if not TOOLS_DIR.exists():
        return out
    for path in sorted(TOOLS_DIR.glob("*.json")):
        doc = load_json(path)
        doc["_path"] = str(path.relative_to(ROOT))
        if not include_all_statuses and doc.get("status") != "active":
            continue
        out.append(doc)
    return out


def published_tools() -> list[dict[str, Any]]:
    """Tools that are allowed to appear in generated output.

    Unmaintained tools stay visible with a warning label instead of being deleted:
    a directory that silently drops archived projects is less useful than one that
    tells you the project is archived. Only 'removed' and 'unverified' are hidden.
    """
    return [
        t for t in load_tools()
        if t.get("status") in ("active", "unmaintained")
        and t.get("verification", {}).get("status") != "unverified"
    ]


def load_candidates() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    if not CANDIDATES_DIR.exists():
        return out
    for path in sorted(CANDIDATES_DIR.glob("*.json")):
        doc = load_json(path)
        doc["_path"] = str(path.relative_to(ROOT))
        out.append(doc)
    return out


def parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def is_stale(entry: dict[str, Any], today: date = TODAY) -> bool:
    checked = parse_date(entry.get("verification", {}).get("last_checked"))
    if not checked:
        return False
    return (today - checked).days > STALE_AFTER_DAYS


def age_days(entry: dict[str, Any], today: date = TODAY) -> int | None:
    checked = parse_date(entry.get("verification", {}).get("last_checked"))
    return (today - checked).days if checked else None


def iter_categories_with_children(cats: dict[str, dict[str, Any]]) -> Iterator[tuple[dict[str, Any], list[dict[str, Any]]]]:
    for cat in cats.values():
        if cat["parent"] is None:
            kids = [c for c in cats.values() if c["parent"] == cat["id"]]
            yield cat, kids


def write_json(path: Path, doc: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False, sort_keys=False) + "\n", encoding="utf-8")


def plain_text(value: str) -> str:
    """Collapse whitespace; never used for HTML output (templates escape)."""
    return re.sub(r"\s+", " ", value or "").strip()
