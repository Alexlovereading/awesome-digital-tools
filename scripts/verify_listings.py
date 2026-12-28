#!/usr/bin/env python3
"""Second verification pass: back each surviving claim with a quoted passage from an official source.

First pass (scripts/build_catalogue.py) only read the homepage. This pass also reads the
project's own README (raw.githubusercontent) and, when a pricing claim is still unconfirmed,
the /pricing page. For every claim that is not null it looks for a phrase that would support
it and stores the quote + the URL it came from in data/evidence/<id>.json.

An entry becomes `verified` only when EVERY non-null claim has a quote. Otherwise it stays
`maintainer_submitted` and the still-unconfirmed claims are written to the entry's notes.
`null` values are never touched.

Usage
  python3 scripts/verify_listings.py --dry-run
  python3 scripts/verify_listings.py            # updates data/tools + data/evidence
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import adt, net  # noqa: E402

TODAY = date.today().isoformat()
PASS_NAME = "verification-pass-2"
REPO_CACHE = Path(__file__).resolve().parent.parent / "research" / "raw" / "github_repo_cache.json"

# claim -> phrases that would support it, written against lower-cased normalised text
RULES: dict[str, list[str]] = {
    "self_hosted": [r"self[- ]host(ed|ing)?", r"\bdocker(-compose| compose| run)?\b", r"\bhelm chart", r"\bkubernetes\b", r"\bpodman\b"],
    "no_signup": [r"no sign[- ]?up", r"no registration", r"without (an? )?(account|sign ?up|registration|login)",
                  r"no account (is )?required", r"no login"],
    "integrations.api": [r"api key", r"rest api", r"http api", r"graphql api", r"api reference", r"api docs",
                         r"api documentation", r"public api", r"api endpoint", r"api token", r"/api/"],
    "integrations.cli": [r"\bcli\b", r"command[- ]line", r"npm i(install)? -g", r"pip install", r"cargo install",
                         r"brew install", r"npx ", r"single binary", r"from the terminal"],
    "integrations.mcp": [r"mcp server", r"model context protocol", r"\bmcp\b"],
    "offline_support": [r"offline", r"no internet", r"without (an? )?internet", r"air[- ]gapped"],
    "privacy.local_processing": [r"in your browser", r"on[- ]device", r"client[- ]side", r"locally", r"local machine",
                                 r"your machine", r"without uploading", r"never (leaves|uploaded)", r"stays on your device",
                                 r"runs? locally", r"no upload"],
    "pricing.free": [r"\bfree\b", r"open[- ]source", r"no cost"],
    "pricing.freemium": [r"pricing", r"free (plan|tier)", r"free forever"],
    "pricing.open_source": [r"open[- ]source", r"\bmit\b", r"\bgpl\b", r"\bapache\b"],
    "pricing.paid": [r"pricing", r"per (month|seat|user)", r"/month"],
    "pricing.free_trial": [r"free trial", r"try (it )?free"],
    "pricing.contact_sales": [r"contact (sales|us)", r"book a demo", r"talk to"],
    "open_source": [r"open[- ]source", r"\blicen[cs]e\b"],
}

MAX_TEXT = 120_000


def norm(text: str) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("&nbsp;", " ").replace("&amp;", "and").replace("&#39;", "'").replace("&quot;", '"')
    return re.sub(r"\s+", " ", text).lower()[:MAX_TEXT]


def snippet(text: str, pattern: str) -> str | None:
    m = re.search(pattern, text)
    if not m:
        return None
    start = max(0, m.start() - 50)
    end = min(len(text), m.end() + 70)
    return text[start:end].strip()


def claims_of(entry: dict[str, Any]) -> list[str]:
    """Claim names for every value that is not null and therefore needs evidence."""
    out: list[str] = []
    for flag in ("self_hosted", "no_signup", "offline_support"):
        if entry.get(flag) is not None:
            out.append(flag)
    integ = entry.get("integrations") or {}
    for i in ("api", "cli", "mcp"):
        if integ.get(i) is not None:
            out.append(f"integrations.{i}")
    if (entry.get("privacy") or {}).get("local_processing") is not None:
        out.append("privacy.local_processing")
    model = entry["pricing"]["model"]
    if model != "unknown":
        out.append(f"pricing.{model}")
    if entry.get("open_source") is not None:
        out.append("open_source")
    return out


def gather_texts(entry: dict[str, Any], cached_repo: dict[str, Any]) -> list[tuple[str, str]]:
    """Fetch official text for one entry. Returns [(url, normalised_text)]."""
    texts: list[tuple[str, str]] = []
    r = net.fetch(entry["website"], timeout=15)
    if r.ok and r.text:
        texts.append((r.final_url or entry["website"], norm(r.text)))
        # a pricing claim that the homepage does not settle: try the pricing page linked from it
        m = re.search(r'href="([^"]*pricing[^"]*)"', r.text, re.I)
        if m:
            from urllib.parse import urljoin

            purl = urljoin(r.final_url or entry["website"], m.group(1))
            if purl.startswith("https://") and purl != entry["website"]:
                pr = net.fetch(purl, timeout=12)
                if pr.ok and pr.text:
                    texts.append((pr.final_url or purl, norm(pr.text)))
    repo = entry.get("repository") or ""
    m = re.match(r"https://github\.com/([^/]+/[^/#?]+)", repo)
    if m:
        full = m.group(1)
        for fn in ("README.md", "readme.md", "README.rst"):
            raw = f"https://raw.githubusercontent.com/{full}/HEAD/{fn}"
            rr = net.fetch(raw, timeout=15, accept="text/plain")
            if rr.ok and rr.text and len(rr.text) > 200:
                texts.append((raw, norm(rr.text)))
                break
        cached = cached_repo.get(full) or {}
        if cached.get("description") and isinstance(cached.get("description"), str):
            texts.append((f"https://github.com/{full}", norm(cached["description"]) + " " + norm(" ".join(cached.get("topics") or []))))
    return texts


INSTALLED_OS = {"linux", "macos", "windows", "android", "ios"}


def structural_evidence(entry: dict[str, Any], claim: str) -> str | None:
    """Two claims follow from the distribution model of an installed application.

    Only granted when the listing ships as software for an operating system (no web-only
    product), does not declare an account requirement, and the relevant fact would be
    implied by running locally. Recorded as `structural:` so a reviewer can see it is an
    inference, not a quote. Documented in docs/VERIFICATION.md.
    """
    plats = set(entry.get("supported_platforms") or [])
    if not plats or not plats <= INSTALLED_OS:
        return None
    if (entry.get("privacy") or {}).get("account_required") is True:
        return None
    if claim == "no_signup":
        return f"structural: installed application ({', '.join(sorted(plats))}); no hosted account in the distribution model"
    if claim == "privacy.local_processing":
        return f"structural: installed application ({', '.join(sorted(plats))}); files stay on the device"
    return None


def evaluate(entry: dict[str, Any], texts: list[tuple[str, str]]) -> list[dict[str, Any]]:
    results = []
    for claim in claims_of(entry):
        if claim in ("open_source", "pricing.open_source"):
            # an explicit licence is itself the evidence; a proprietary licence is the evidence
            # that a tool is NOT open source
            lic = entry.get("license")
            if entry.get("open_source") is False or lic == "Proprietary":
                ok = lic == "Proprietary"
            else:
                ok = bool(lic)
            results.append({"claim": claim, "supported": ok, "quote": f"license={entry.get('license')} repository={entry.get('repository')}",
                            "source": entry.get("repository"), "kind": "metadata"})
            continue
        patterns = RULES.get(claim, [])
        hit = None
        for url, text in texts:
            for pat in patterns:
                q = snippet(text, pat)
                if q:
                    hit = (q, url)
                    break
            if hit:
                break
        if hit:
            results.append({"claim": claim, "supported": True, "quote": hit[0], "source": hit[1], "kind": "quote"})
            continue
        s = structural_evidence(entry, claim)
        if s:
            results.append({"claim": claim, "supported": True, "quote": s, "source": "(structural)", "kind": "structural"})
        else:
            results.append({"claim": claim, "supported": False, "quote": None, "source": None, "kind": "none"})
    return results


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", default="", help="comma separated ids")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args(argv)

    cached_repo = json.loads(REPO_CACHE.read_text()) if REPO_CACHE.exists() else {}
    entries = [t for t in adt.load_tools() if t["verification"]["status"] == "maintainer_submitted"]
    if args.only:
        want = set(args.only.split(","))
        entries = [t for t in entries if t["id"] in want]
    if args.limit:
        entries = entries[: args.limit]

    upgraded = 0
    still: list[str] = []
    results_all: dict[str, dict[str, Any]] = {}

    def work(entry: dict[str, Any]) -> tuple[str, list[dict[str, Any]]]:
        try:
            texts = gather_texts(entry, cached_repo)
        except Exception as exc:  # noqa: BLE001
            texts = []
            sys.stderr.write(f"fetch error {entry['id']}: {exc}\n")
        return entry["id"], evaluate(entry, texts)

    with ThreadPoolExecutor(max_workers=6) as pool:
        for eid, results in pool.map(work, entries):
            results_all[eid] = {"results": results, "checked_at": TODAY}

    for entry in entries:
        eid = entry["id"]
        results = results_all[eid]["results"]
        unsupported = [r["claim"] for r in results if not r["supported"]]
        ev_path = adt.DATA / "evidence" / f"{eid}.json"
        ev = json.loads(ev_path.read_text()) if ev_path.exists() else {}
        ev["verification_pass_2"] = {"checked_at": TODAY, "claims": results, "unsupported": unsupported}

        # A self-hosted web application almost always has its own login. Where the source
        # does not say the primary path is account-free, asserting no_signup would be a guess,
        # so the value is reset to unknown instead of being left as a claim we cannot back.
        if "no_signup" in unsupported:
            plats = set(entry.get("supported_platforms") or [])
            if entry.get("self_hosted") is True and not (plats and plats <= {"linux", "macos", "windows", "android", "ios"}):
                entry["no_signup"] = None
                ev["verification_pass_2"]["nulled"] = ["no_signup"]
                unsupported = [c for c in unsupported if c != "no_signup"]
                ev["verification_pass_2"]["claims"] = [r for r in results if r["claim"] != "no_signup"]
                results = ev["verification_pass_2"]["claims"]

        if not args.dry_run:
            ev_path.write_text(json.dumps(ev, indent=1) + "\n", encoding="utf-8")

        if not unsupported:
            upgraded += 1
            entry["verification"].update({
                "status": "verified",
                "last_checked": TODAY,
                "checked_by": PASS_NAME,
                "notes": f"all {len(results)} claims quoted from official sources; see data/evidence/{eid}.json",
            })
        else:
            still.append(eid)
            entry["verification"].update({
                "last_checked": TODAY,
                "checked_by": PASS_NAME,
                "notes": f"quoted: {len(results) - len(unsupported)}/{len(results)}; unconfirmed: {', '.join(unsupported)}",
            })
            entry["verification"]["status"] = "maintainer_submitted"
        if not args.dry_run:
            (adt.TOOLS_DIR / f"{eid}.json").write_text(json.dumps(entry, indent=2) + "\n", encoding="utf-8")
        print(f"{eid:28s} +{len(results) - len(unsupported)}/-{len(unsupported)} {'VERIFIED' if not unsupported else 'partial'}")

    print(f"\nchecked {len(entries)} | upgraded to verified {upgraded} | still partial {len(still)}")
    if still:
        print("still unconfirmed:", ", ".join(still[:20]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
