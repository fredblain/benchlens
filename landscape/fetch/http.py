"""Polite HTTP GET, shared by the github, html and json-api methods (P2.2, P2.5).

robots.txt is checked per host, requests to one host are spaced out, the previous
ETag / Last-Modified are sent so an unchanged file is not downloaded again, and
anything behind a login is refused. No cookies or credentials are ever sent.
"""

import gzip
import re
import time
import urllib.request
import urllib.robotparser
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse

USER_AGENT = "agentic-landscape/0.1 (+https://github.com/fredblain/benchlens)"  # P8.1
TIMEOUT = 60  # seconds
MIN_DELAY = 2.0  # seconds between requests to the same host
LOGIN_PATH = re.compile(r"/(login|signin|sign-in|auth)(/|$)", re.IGNORECASE)

_robots: dict[str, urllib.robotparser.RobotFileParser] = {}
_last_request: dict[str, float] = {}


class Blocked(Exception):
    """The site does not want us here (robots.txt) or wants a login."""


def _origin(url: str) -> str:
    parts = urlparse(url)
    return f"{parts.scheme}://{parts.netloc}"


def _allowed(url: str) -> bool:
    origin = _origin(url)
    rules = _robots.get(origin)
    if rules is None:
        rules = urllib.robotparser.RobotFileParser()
        request = urllib.request.Request(
            f"{origin}/robots.txt", headers={"User-Agent": USER_AGENT}
        )
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                rules.parse(response.read().decode("utf-8", "replace").splitlines())
        except HTTPError as e:
            # Standard reading: 401/403 means "keep out", anything else means no rules.
            keep_out = ["User-agent: *", "Disallow: /"] if e.code in (401, 403) else []
            rules.parse(keep_out)
        except URLError:
            rules.parse([])  # unreachable host: the fetch itself will fail
        _robots[origin] = rules
    return rules.can_fetch(USER_AGENT, url)


def _wait_turn(origin: str) -> None:
    last = _last_request.get(origin)
    if last is not None:
        remaining = MIN_DELAY - (time.monotonic() - last)
        if remaining > 0:
            time.sleep(remaining)
    _last_request[origin] = time.monotonic()


def get(
    url: str, etag: str | None = None, last_modified: str | None = None
) -> tuple[int, bytes, dict]:
    """Return (status, content, caching headers). Status 304 means unchanged."""
    if not _allowed(url):
        raise Blocked("blocked by robots.txt")
    _wait_turn(_origin(url))
    headers = {"User-Agent": USER_AGENT}
    if etag:
        headers["If-None-Match"] = etag
    if last_modified:
        headers["If-Modified-Since"] = last_modified
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            final_url = response.geturl()
            status, content = response.status, response.read()
            if response.headers.get("Content-Encoding") == "gzip":
                content = gzip.decompress(content)  # some servers compress unasked
            caching = {
                "etag": response.headers.get("ETag"),
                "last_modified": response.headers.get("Last-Modified"),
            }
    except HTTPError as e:
        if e.code == 304:
            return 304, b"", {}
        if e.code in (401, 403):
            raise Blocked(f"requires login (HTTP {e.code})") from None
        raise
    if LOGIN_PATH.search(urlparse(final_url).path):
        raise Blocked(f"requires login (ended at {final_url})")
    return status, content, caching
