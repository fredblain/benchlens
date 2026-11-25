"""Every link the next-steps panel can show (P4.8, D15), and a check that they work.

The page gets runtime links from build.py (runtime_links), so the page and this
check always see the same URLs. The check needs the network and runs only by
hand (`landscape links`), never in the tests.
"""

import urllib.request
from collections.abc import Callable
from urllib.error import HTTPError, URLError

from landscape.fetch.http import USER_AGENT

TIMEOUT = 20


def runtime_links(model) -> list[dict]:
    rt = model.local_runtime
    out = []
    if rt and rt.ollama:
        out.append(
            {
                "label": "Ollama",
                "id": rt.ollama,
                "url": f"https://ollama.com/library/{rt.ollama}",
            }
        )
    if rt and rt.huggingface:
        out.append(
            {
                "label": "Hugging Face",
                "id": rt.huggingface,
                "url": f"https://huggingface.co/{rt.huggingface}",
            }
        )
    return out


def panel_links(data: dict) -> dict[str, list[str]]:
    """url -> where it is used, for every link the panel can show."""
    where: dict[str, list[str]] = {}

    def add(url, label):
        if url:
            where.setdefault(str(url), []).append(label)

    for a in data["access"]:
        add(a.docs_url, f"{a.id} docs")
        add(a.source_url, f"{a.id} pricing")
        add(a.data_policy_url, f"{a.id} data policy")
        add(a.setup_url, f"{a.id} setup")
    for s in data["scaffolds"]:
        add(s.docs_url, f"{s.id} docs")
    for m in data["models"]:
        for link in runtime_links(m):
            add(link["url"], f"{m.id} {link['label']}")
    return where


def status(url: str) -> int | str:
    """HTTP status after redirects; HEAD first, GET when HEAD is refused."""
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(
            url, method=method, headers={"User-Agent": USER_AGENT}
        )
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                return response.status
        except HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 501):
                continue
            return e.code
        except (URLError, TimeoutError) as e:
            return str(getattr(e, "reason", e))
    return "no answer"


def check(urls, fetch: Callable[[str], int | str] = status) -> dict[str, int | str]:
    """The links that did not answer with 2xx (redirects are followed)."""
    failed = {}
    for url in urls:
        code = fetch(url)
        if not (isinstance(code, int) and 200 <= code < 300):
            failed[url] = code
    return failed
