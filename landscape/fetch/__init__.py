"""Fetchers: a Source becomes a raw, dated snapshot (P2.2). They never write to data/."""

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse

from landscape.fetch import http

# method -> function(url) -> (status, content)
FETCHERS = {"github": http.get, "html": http.get, "json-api": http.get}
METHOD_EXT = {"html": "html", "json-api": "json", "github": "txt"}
KNOWN_SUFFIXES = {"json", "jsonl", "md", "csv", "yaml", "html", "txt"}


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


def _ext(url: str, method: str) -> str:
    suffix = PurePosixPath(urlparse(url).path).suffix.lstrip(".").lower()
    return suffix if suffix in KNOWN_SUFFIXES else METHOD_EXT.get(method, "bin")


def fetch(source) -> Fetched:
    url = str(source.url)
    get = FETCHERS.get(source.method)
    if get is None:
        raise FetchError(f"{source.id}: no fetcher for method '{source.method}'")
    try:
        status, content = get(url)
    except HTTPError as e:
        raise FetchError(f"{source.id}: {url}: HTTP {e.code}") from None
    except (URLError, TimeoutError) as e:
        raise FetchError(f"{source.id}: {url}: {getattr(e, 'reason', e)}") from None
    return Fetched(
        source_id=source.id,
        url=url,
        fetched_at=datetime.now(UTC).isoformat(timespec="seconds"),
        status=status,
        content_hash=hashlib.sha256(content).hexdigest(),
        content=content,
        ext=_ext(url, source.method),
    )


def save_snapshot(fetched: Fetched, root: Path = Path("snapshots")) -> Path:
    """Write snapshots/<source>/<date>.<ext> and its <date>.meta.json; return the path."""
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
    }
    (folder / f"{day}.meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    return path
