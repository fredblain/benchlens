"""Fetchers: a Source becomes a raw, dated snapshot (P2.2). They never write to data/.

Repeat runs are cheap (P2.5): the previous ETag / Last-Modified are sent, and a
response with the same content hash as the latest snapshot is not written again.
"""

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from html import unescape
from pathlib import Path, PurePosixPath
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse

from landscape.fetch import http

# method -> function(url, etag, last_modified) -> (status, content, caching headers)
FETCHERS = {
    "github": http.get,
    "html": http.get,
    "json-api": http.get,
    "rss": http.get,
    "llm-extract": http.get,
    "download": http.get,  # a data file or archive (P7c.1: Epoch AI's zip)
}
METHOD_EXT = {
    "html": "html",
    "json-api": "json",
    "github": "txt",
    "rss": "xml",
    "llm-extract": "html",
    "download": "bin",
}
KNOWN_SUFFIXES = {"json", "jsonl", "md", "csv", "yaml", "html", "txt", "pdf", "zip"}
PDF_MAGIC = b"%PDF-"


class FetchError(RuntimeError):
    pass


@dataclass(frozen=True)
class Fetched:
    source_id: str
    url: str
    fetched_at: str  # UTC, ISO 8601
    status: int
    content_hash: str  # sha256
    content: bytes
    ext: str
    unchanged: str | None = None  # "304" or "same hash"; None = new content
    etag: str | None = None
    last_modified: str | None = None
    volatile: tuple[str, ...] = ()
    hash_on: str = "raw"


def _ext(url: str, method: str, content: bytes = b"") -> str:
    if content.startswith(
        PDF_MAGIC
    ):  # e.g. a system card served without .pdf in the URL
        return "pdf"
    suffix = PurePosixPath(urlparse(url).path).suffix.lstrip(".").lower()
    return suffix if suffix in KNOWN_SUFFIXES else METHOD_EXT.get(method, "bin")


def pdf_text(content: bytes) -> bytes:
    """The text layer of a PDF (charts drawn as images have none)."""
    from io import BytesIO

    from pypdf import PdfReader

    pages = PdfReader(BytesIO(content)).pages
    text = " ".join(page.extract_text() or "" for page in pages)
    return re.sub(r"\s+", " ", text).strip().encode()


def visible_text(html: bytes) -> bytes:
    """What a reader sees: scripts, styles, comments and tags removed (P5.3: PDFs too)."""
    if html.startswith(PDF_MAGIC):
        return pdf_text(html)
    text = re.sub(rb"(?is)<(script|style|noscript|template)\b.*?</\1>", b" ", html)
    text = re.sub(rb"(?s)<!--.*?-->", b" ", text)
    text = re.sub(rb"(?s)<[^>]+>", b" ", text)
    text = unescape(text.decode("utf-8", "replace")).encode()  # &#x27; -> '
    return re.sub(rb"\s+", b" ", text).strip()


def content_hash(content: bytes, volatile=(), hash_on: str = "raw") -> str:
    """sha256 of the content (or its visible text), volatile parts blanked out."""
    if hash_on == "text":
        content = visible_text(content)
    for pattern in volatile:
        content = re.sub(pattern.encode(), b"", content)
    return hashlib.sha256(content).hexdigest()


def _latest_meta_path(root: Path, source_id: str) -> Path | None:
    metas = sorted((root / source_id).glob("*.meta.json"))
    return metas[-1] if metas else None


def latest_meta(root: Path, source_id: str) -> dict | None:
    path = _latest_meta_path(root, source_id)
    return json.loads(path.read_text()) if path else None


def fetch(source, previous: dict | None = None) -> Fetched:
    """Fetch a source; `previous` is the latest .meta.json, used to skip unchanged content."""
    url = str(source.url)
    get = FETCHERS.get(source.method)
    if get is None:
        raise FetchError(f"{source.id}: no fetcher for method '{source.method}'")
    prev = previous or {}
    try:
        status, content, caching = get(url, prev.get("etag"), prev.get("last_modified"))
    except http.Blocked as e:
        raise FetchError(f"{source.id}: {url}: {e}") from None
    except HTTPError as e:
        raise FetchError(f"{source.id}: {url}: HTTP {e.code}") from None
    except (URLError, TimeoutError) as e:
        raise FetchError(f"{source.id}: {url}: {getattr(e, 'reason', e)}") from None

    if status == 304:
        new_hash, unchanged = prev["content_hash"], "304"
    else:
        new_hash = content_hash(content, source.volatile, source.hash_on)
        unchanged = "same hash" if new_hash == prev.get("content_hash") else None
    return Fetched(
        source_id=source.id,
        url=url,
        fetched_at=datetime.now(UTC).isoformat(timespec="seconds"),
        status=status,
        content_hash=new_hash,
        content=content,
        ext=_ext(url, source.method, content),
        unchanged=unchanged,
        etag=caching.get("etag"),
        last_modified=caching.get("last_modified"),
        volatile=tuple(source.volatile),
        hash_on=source.hash_on,
    )


def save_snapshot(fetched: Fetched, root: Path = Path("snapshots")) -> Path | None:
    """Write snapshots/<source>/<date>.<ext> and its <date>.meta.json; return the path.

    Unchanged content is not written. Only the latest meta's caching headers are
    refreshed, if the server sent new ones, so the next run can get a 304.
    """
    if fetched.unchanged:
        latest = _latest_meta_path(root, fetched.source_id)
        if latest and (fetched.etag or fetched.last_modified):
            meta = json.loads(latest.read_text())
            fresh = {"etag": fetched.etag, "last_modified": fetched.last_modified}
            if any(meta.get(k) != v for k, v in fresh.items() if v):
                meta.update({k: v for k, v in fresh.items() if v})
                latest.write_text(json.dumps(meta, indent=2) + "\n")
        return None

    folder = root / fetched.source_id
    folder.mkdir(parents=True, exist_ok=True)
    day = fetched.fetched_at[:10]
    path = folder / f"{day}.{fetched.ext}"
    path.write_bytes(fetched.content)
    meta = {
        "url": fetched.url,
        "fetched_at": fetched.fetched_at,
        "status": fetched.status,
        "content_hash": fetched.content_hash,
        "size": len(fetched.content),
        "etag": fetched.etag,
        "last_modified": fetched.last_modified,
    }
    if fetched.volatile:
        meta["hash_ignores"] = list(fetched.volatile)
    if fetched.hash_on != "raw":
        meta["hash_on"] = fetched.hash_on
    (folder / f"{day}.meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    return path
