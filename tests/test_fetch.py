import hashlib
import json

import pytest
from conftest import BODY

from landscape.fetch import FetchError, fetch, http, latest_meta, save_snapshot
from landscape.schema import Source


def source(url, method="json-api"):
    return Source.model_validate(
        {
            "id": "dummy",
            "name": "Dummy",
            "url": url,
            "kind": "leaderboard",
            "method": method,
            "benchmarks": [],
            "trust": "primary",
        }
    )


def test_fetch_and_snapshot(server, tmp_path):
    fetched = fetch(source(f"{server}/board.json"))
    assert fetched.status == 200
    assert fetched.content == BODY
    assert fetched.content_hash == hashlib.sha256(BODY).hexdigest()
    assert fetched.ext == "json"

    path = save_snapshot(fetched, root=tmp_path / "snapshots")
    day = fetched.fetched_at[:10]
    assert path == tmp_path / "snapshots" / "dummy" / f"{day}.json"
    assert path.read_bytes() == BODY
    meta = json.loads((path.parent / f"{day}.meta.json").read_text())
    assert meta["content_hash"] == fetched.content_hash
    assert meta["size"] == len(BODY)


def test_ext_falls_back_to_method(server):
    assert fetch(source(f"{server}/", method="html")).ext == "html"


def test_404_raises_and_writes_nothing(server, tmp_path):
    with pytest.raises(FetchError, match="HTTP 404"):
        fetch(source(f"{server}/missing.json"))
    assert not (tmp_path / "snapshots").exists()


def test_unknown_method_raises(server):
    with pytest.raises(FetchError, match="no fetcher for method 'hf-dataset'"):
        fetch(source(f"{server}/board.json", method="hf-dataset"))


def test_second_fetch_is_304_and_writes_nothing(server, tmp_path):
    root = tmp_path / "snapshots"
    src = source(f"{server}/board.json")
    save_snapshot(fetch(src), root=root)
    files = sorted((root / "dummy").iterdir())
    before = [f.read_bytes() for f in files]
    again = fetch(src, latest_meta(root, "dummy"))
    assert again.unchanged == "304" and again.content == b""
    assert save_snapshot(again, root=root) is None
    assert [f.read_bytes() for f in sorted((root / "dummy").iterdir())] == before


def test_same_hash_without_caching_headers_writes_nothing(server, tmp_path):
    root = tmp_path / "snapshots"
    src = source(f"{server}/board.json")
    save_snapshot(fetch(src), root=root)
    meta = latest_meta(root, "dummy")
    meta.pop("etag"), meta.pop("last_modified")  # a server that sends neither
    again = fetch(src, meta)
    assert again.unchanged == "same hash"


def test_robots_disallow_blocks(server, tmp_path):
    (tmp_path / "site" / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    with pytest.raises(FetchError, match="blocked by robots.txt"):
        fetch(source(f"{server}/board.json"))


def test_login_page_is_refused(server, tmp_path):
    (tmp_path / "site" / "login").mkdir()
    (tmp_path / "site" / "login" / "board.json").write_bytes(BODY)
    with pytest.raises(FetchError, match="requires login"):
        fetch(source(f"{server}/login/board.json"))


def test_requests_to_one_host_are_spaced(server, monkeypatch):
    import time

    monkeypatch.setattr(http, "MIN_DELAY", 0.2)
    src = source(f"{server}/board.json")
    start = time.monotonic()
    fetch(src)
    fetch(src)
    assert time.monotonic() - start >= 0.2


def test_volatile_parts_do_not_count_as_changes(server, tmp_path):
    page = tmp_path / "site" / "page.html"
    page.write_text('<p>score 50</p><script>{"renderedAt":1}</script>')
    src = source(f"{server}/page.html", method="html")
    src = src.model_copy(update={"volatile": [r'"renderedAt":\d+']})
    root = tmp_path / "snapshots"
    first = fetch(src)
    save_snapshot(first, root=root)
    meta = latest_meta(root, "dummy")
    meta.pop("etag"), meta.pop("last_modified")  # force a full download
    page.write_text('<p>score 50</p><script>{"renderedAt":2}</script>')
    assert fetch(src, meta).unchanged == "same hash"
    page.write_text('<p>score 51</p><script>{"renderedAt":3}</script>')
    assert fetch(src, meta).unchanged is None


def test_unasked_gzip_is_decompressed(server):
    assert fetch(source(f"{server}/gzipped.json")).content == BODY


def test_hash_on_text_ignores_script_changes(server, tmp_path):
    page = tmp_path / "site" / "prices.html"
    page.write_text("<p>Pro $20</p><script>session=1</script>")
    src = source(f"{server}/prices.html", method="html")
    src = src.model_copy(update={"hash_on": "text"})
    root = tmp_path / "snapshots"
    save_snapshot(fetch(src), root=root)
    meta = latest_meta(root, "dummy")
    assert meta["hash_on"] == "text"
    meta.pop("etag"), meta.pop("last_modified")  # force a full download
    page.write_text("<p>Pro $20</p><script>session=2</script>")
    assert fetch(src, meta).unchanged == "same hash"
    page.write_text("<p>Pro $25</p><script>session=3</script>")
    assert fetch(src, meta).unchanged is None


def test_visible_text_decodes_entities():
    from landscape.fetch import visible_text

    assert visible_text(b"<p>Fable 5.2&#x27;s score</p>") == b"Fable 5.2's score"
