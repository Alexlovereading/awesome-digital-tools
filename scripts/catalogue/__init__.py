"""Catalogue seed helpers.

The seed rows are the *research notes*: license values are filled from the GitHub
API by scripts/build_catalogue.py, never from this file.
"""
from __future__ import annotations

from typing import Any


def t(
    name: str,
    slug: str,
    website: str,
    repo: str | None,
    cats: list[str],

    pm: str,
    desc: str,
    *,
    sh: bool | None = None,
    ns: bool | None = None,
    off: bool | None = None,
    lp: bool | None = None,
    ar: bool | None = None,
    dc: str = "unknown",
    api: bool | None = None,
    cli: bool | None = None,
    mcp: bool | None = None,
    mcp_ep: str | None = None,
    apidoc: str | None = None,
    plats: tuple[str, ...] = (),
    caps: tuple[str, ...] = (),
    ucs: tuple[str, ...] = (),
    alt: tuple[str, ...] = (),
    lim: tuple[str, ...] = (),
    lic: str | None = None,
    tags: tuple[str, ...] = (),
    own: bool = False,
    docs: str | None = None,
    repo_url: str | None = None,
) -> dict[str, Any]:
    return {
        "name": name,
        "id": slug,
        "website": website,
        "repo_short": repo,
        "categories": cats,
        "pricing_model": pm,
        "description": desc,
        "self_hosted": sh,
        "no_signup": ns,
        "offline_support": off,
        "local_processing": lp,
        "account_required": ar,
        "data_collection": dc,
        "api": api,
        "cli": cli,
        "mcp": mcp,
        "mcp_endpoint": mcp_ep,
        "api_documentation": apidoc,
        "platforms": list(plats),
        "capabilities": list(caps),
        "use_cases": list(ucs),
        "alternatives_to": list(alt),
        "limitations": list(lim),
        "license_override": lic,
        "tags": list(tags),
        "maintainer_affiliation": own,
        "documentation": docs,
    }
