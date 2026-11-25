"""Plain HTTP GET, shared by the github, html and json-api methods."""

import urllib.request

USER_AGENT = "agentic-landscape/0.1"  # placeholder; confirmed at P2.5
TIMEOUT = 60  # seconds


def get(url: str) -> tuple[int, bytes]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.status, response.read()
