"""P6.3: a broken source is reported and skipped; it never blocks the run and
never deletes data."""

import shutil
from pathlib import Path

import yaml

from landscape import cli
from landscape.parse import Parsed


def registry(tmp_path, server):
    def entry(i, url):
        return {
            "id": i,
            "name": i,
            "url": url,
            "kind": "leaderboard",
            "method": "json-api",
            "benchmarks": [],
            "trust": "primary",
        }

    path = tmp_path / "sources.yaml"
    path.write_text(
        yaml.safe_dump(
            [
                entry("good", f"{server}/board.json"),
                entry("gone", f"{server}/missing.json"),  # HTTP 404
                entry("odd", f"{server}/board.json"),  # the fetcher raises
            ]
        )
    )
    return path


def test_fetch_skips_any_failure(server, tmp_path, monkeypatch, capsys):
    real = cli.fetch

    def fetch(source, meta):
        if source.id == "odd":
            raise ValueError("unexpected page")
        return real(source, meta)

    monkeypatch.setattr(cli, "fetch", fetch)
    snaps = tmp_path / "snapshots"
    sources = registry(tmp_path, server)
    code = cli.main(
        ["fetch", "--all", "--sources", str(sources), "--snapshots", str(snaps)]
    )
    assert code == 1
    assert [p.name for p in snaps.iterdir()] == ["good"]  # the rest completed
    out = capsys.readouterr()
    assert "1 fetched, 0 unchanged, 2 failed" in out.out
    assert "HTTP 404" in out.err and "odd: unexpected page" in out.err


def files(folder: Path) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in sorted(folder.iterdir()) if p.is_file()}


def test_parse_skips_broken_and_emptied_sources(tmp_path, monkeypatch, capsys):
    data_dir, cands = tmp_path / "data", tmp_path / "candidates"
    shutil.copytree("data", data_dir)
    cands.mkdir()
    shutil.copy("candidates/terminal-bench.jsonl", cands)  # last run's rows
    shutil.copy("candidates/mle-bench.jsonl", cands)
    before = files(data_dir), files(cands)

    def parse_source(source, data, snapshots, engine):
        if source.id == "mle-bench":
            raise KeyError("results table")  # the layout changed under the parser
        return Parsed()  # terminal-bench now yields nothing; the others never had rows

    monkeypatch.setattr(cli, "parse_source", parse_source)
    stats = {"failures": []}
    args = cli.argparse.Namespace(
        source=None,
        all=True,
        data=data_dir,
        sources=Path("sources.yaml"),
        snapshots=tmp_path / "snaps",
        candidates=cands,
        unresolved=tmp_path / "unresolved.yaml",
        engine="claude",
        stats=stats,
    )
    assert cli.parse(args) == 1
    after = files(cands)
    assert files(data_dir) == before[0]  # data/ is never touched
    for name in ("terminal-bench.jsonl", "mle-bench.jsonl"):
        assert after[name] == before[1][name]  # previous candidates kept
    assert len(after) > 2  # the other sources completed
    joined = "\n".join(stats["failures"])
    assert "parse mle-bench (KeyError: 'results table')" in joined
    assert "parse terminal-bench (0 rows, had" in joined
    assert "layout may have changed" in capsys.readouterr().err


def test_a_big_drop_is_only_a_warning(tmp_path):
    path = tmp_path / "x.jsonl"
    path.write_text("a\nb\nc\nd\n")
    stats = {"failures": []}
    assert not cli._layout_changed(path, 1, "x", stats)
    assert stats["failures"] == ["parse x (warning: 1 rows, had 4)"]
    assert not cli._layout_changed(path, 3, "x", stats)
    assert len(stats["failures"]) == 1
