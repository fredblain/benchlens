import yaml
from conftest import BODY

from landscape.cli import main


def registry(tmp_path, url, enabled=True):
    path = tmp_path / "sources.yaml"
    entry = {
        "id": "dummy",
        "name": "Dummy",
        "url": url,
        "kind": "leaderboard",
        "method": "json-api",
        "benchmarks": [],
        "trust": "primary",
        "enabled": enabled,
    }
    path.write_text(yaml.safe_dump([entry]))
    return path


def run(tmp_path, sources, source="dummy"):
    snaps = tmp_path / "snapshots"
    code = main(["fetch", source, "--sources", str(sources), "--snapshots", str(snaps)])
    return code, snaps


def test_fetch_writes_snapshot(server, tmp_path, capsys):
    code, snaps = run(tmp_path, registry(tmp_path, f"{server}/board.json"))
    assert code == 0
    files = sorted((snaps / "dummy").iterdir())
    content, meta = files  # <date>.json sorts before <date>.meta.json
    assert meta.name == content.name.replace(".json", ".meta.json")
    assert content.read_bytes() == BODY
    assert "dummy: fetched, 200" in capsys.readouterr().out


def test_unknown_source(server, tmp_path, capsys):
    code, snaps = run(tmp_path, registry(tmp_path, f"{server}/board.json"), "nope")
    assert code == 1
    assert "unknown source 'nope'; known: dummy" in capsys.readouterr().err
    assert not snaps.exists()


def test_disabled_source(server, tmp_path, capsys):
    sources = registry(tmp_path, f"{server}/board.json", enabled=False)
    code, snaps = run(tmp_path, sources)
    assert code == 1
    assert "dummy is disabled" in capsys.readouterr().err
    assert not snaps.exists()


def test_fetch_error_writes_nothing(server, tmp_path, capsys):
    code, snaps = run(tmp_path, registry(tmp_path, f"{server}/missing.json"))
    assert code == 1
    assert "HTTP 404" in capsys.readouterr().err
    assert not snaps.exists()


def test_fetch_all_continues_past_a_failure(server, tmp_path, capsys):
    good = {
        "id": "good",
        "name": "Good",
        "url": f"{server}/board.json",
        "kind": "leaderboard",
        "method": "json-api",
        "benchmarks": [],
        "trust": "primary",
    }
    broken = {**good, "id": "broken", "url": f"{server}/missing.json"}
    sources = tmp_path / "sources.yaml"
    sources.write_text(yaml.safe_dump([broken, good]))
    snaps = tmp_path / "snapshots"
    code = main(
        ["fetch", "--all", "--sources", str(sources), "--snapshots", str(snaps)]
    )
    out = capsys.readouterr()
    assert code == 1
    assert "broken:" in out.err and "HTTP 404" in out.err
    assert "1 fetched, 0 unchanged, 1 failed" in out.out
    assert (snaps / "good").is_dir() and not (snaps / "broken").exists()
