"""SSRF-safe HTTP fetching for build-time enrichment and link checking.

Threat model: URLs come from contributor-controlled entry files. We must not let a
submission make CI fetch an internal address (cloud metadata, localhost, admin
ports). Every request therefore:
  * allows https only,
  * resolves the hostname and rejects private/loopback/link-local/reserved IPs,
  * blocks IP-literal hosts and known internal suffixes,
  * caps redirects and validates each redirect target the same way,
  * enforces a connect/read timeout and a maximum body size,
  * never sends credentials or cookies.
"""
from __future__ import annotations

import http.client
import ipaddress
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field

MAX_BYTES = 400_000
TIMEOUT = 15
MAX_REDIRECTS = 4
USER_AGENT = "AwesomeDigitalToolsBot/1.0 (+https://github.com/Zer-0ne/awesome-digital-tools; link checker)"

BLOCKED_SUFFIXES = (".local", ".localhost", ".internal", ".home.arpa", ".lan", ".corp", ".invalid", ".test", ".example")
BLOCKED_HOSTS = {"localhost", "metadata", "metadata.google.internal", "instance-data"}


@dataclass
class FetchResult:
    url: str
    final_url: str = ""
    status: int | None = None
    title: str = ""
    text: str = ""
    error: str = ""
    elapsed_ms: int = 0
    headers: dict[str, str] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.status is not None and 200 <= self.status < 400 and not self.error


class BlockedURL(Exception):
    pass


def _reject_host(host: str) -> None:
    host = (host or "").strip().lower().rstrip(".")
    if not host:
        raise BlockedURL("empty host")
    if host in BLOCKED_HOSTS or any(host.endswith(s) for s in BLOCKED_SUFFIXES):
        raise BlockedURL(f"host {host} is internal/blocked")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    if ip is not None and (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified):
        raise BlockedURL(f"ip {host} is not public")
    # DNS resolution check for names
    try:
        infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    except socket.gaierror as exc:
        raise BlockedURL(f"cannot resolve {host}: {exc}") from exc
    for info in infos:
        addr = info[4][0]
        try:
            ip = ipaddress.ip_address(addr)
        except ValueError:
            continue
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified:
            raise BlockedURL(f"{host} resolves to non-public address {addr}")


def _check_scheme(url: str) -> urllib.parse.ParseResult:
    p = urllib.parse.urlparse(url)
    if p.scheme != "https":
        raise BlockedURL(f"scheme {p.scheme or 'none'} not allowed (https only)")
    if not p.hostname:
        raise BlockedURL("missing host")
    return p


class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    max_redirections = MAX_REDIRECTS

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        try:
            newurl = urllib.parse.urljoin(req.full_url, newurl)
            _check_scheme(newurl)
            _reject_host(urllib.parse.urlparse(newurl).hostname or "")
        except BlockedURL as exc:
            raise urllib.error.URLError(f"blocked redirect: {exc}") from exc
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url: str, *, timeout: int = TIMEOUT, max_bytes: int = MAX_BYTES, accept: str = "text/html,application/xhtml+xml") -> FetchResult:
    """Fetch a URL safely. Never raises for network errors; inspect .error instead."""
    started = time.time()
    res = FetchResult(url=url)
    try:
        _reject_host(urllib.parse.urlparse(url).hostname or "")
        _check_scheme(url)
    except BlockedURL as exc:
        res.error = f"blocked: {exc}"
        return res

    ctx = ssl.create_default_context()
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=ctx),
        _SafeRedirect(),
    )
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept, "Accept-Language": "en"})
    try:
        with opener.open(req, timeout=timeout) as r:
            res.status = r.status
            res.final_url = r.geturl()
            res.headers = {k.lower(): v for k, v in r.headers.items()}
            raw = r.read(max_bytes + 1)
            if len(raw) > max_bytes:
                raw = raw[:max_bytes]
            charset = r.headers.get_content_charset() or "utf-8"
            body = raw.decode(charset, "replace")
            res.text = body
            import re

            m = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
            res.title = re.sub(r"\s+", " ", m.group(1)).strip()[:200] if m else ""
    except urllib.error.HTTPError as exc:
        res.status = exc.code
        res.error = f"http {exc.code}"
    except urllib.error.URLError as exc:
        res.error = f"network: {exc.reason}"
    except (TimeoutError, socket.timeout):
        res.error = "timeout"
    except http.client.HTTPException as exc:
        res.error = f"protocol: {exc}"
    except Exception as exc:  # noqa: BLE001 - never crash a build on one bad URL
        res.error = f"error: {type(exc).__name__}: {exc}"
    res.elapsed_ms = int((time.time() - started) * 1000)
    return res


def visible_text(html: str, limit: int = 6000) -> str:
    """Crude tag-stripping for keyword checks; not used for rendering."""
    import re

    body = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", body)
    text = re.sub(r"&nbsp;?", " ", text)
    text = re.sub(r"&amp;?", "and", text)
    return re.sub(r"\s+", " ", text).strip()[:limit]
