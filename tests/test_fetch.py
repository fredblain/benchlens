import hashlib
import json

import pytest
from conftest import BODY

from landscape.fetch import FetchError, fetch, save_snapshot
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
