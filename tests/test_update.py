"""P6.1: `landscape update` chains discover, fetch, parse and diff, and never
overwrites a CHANGES.md whose ticks have not been applied yet."""

import shutil
from pathlib import Path

import pytest

from landscape import cli
from landscape.diff import build_report
from landscape.schema import Result, load_and_validate


@pytest.fixture
def stages(monkeypatch):
    calls = []

    def fake(name, code=0):
        def run(args):
            calls.append((name, args))
            return code

        monkeypatch.setattr(cli, name, run)

    for name in ("discover", "fetch_source", "parse", "diff"):
        fake(name)
    return calls, fake


def args(tmp_path, *extra):
    changes, log = tmp_path / "CHANGES.md", tmp_path / "runs.log"
    return ["update", "--changes", str(changes), "--log", str(log), *extra]


def test_runs_every_stage_in_order(stages, tmp_path, capsys):
    calls, _ = stages
    assert cli.main(args(tmp_path, "--engine", "ollama")) == 0
    assert [n for n, _ in calls] == ["discover", "fetch_source", "parse", "diff"]
    by = dict(calls)
    assert by["fetch_source"].all and by["parse"].all
    assert by["parse"].engine == "ollama"
    assert by["diff"].out == tmp_path / "CHANGES.md"
    assert by["discover"].out == Path("discovery/to-look-at.md")
    out = capsys.readouterr().out
    assert "landscape accept --dry-run" in out
    assert "problems" not in out


def test_a_failed_stage_does_not_stop_the_rest(stages, tmp_path, capsys):
    calls, fake = stages
    fake("fetch_source", 1)
    assert cli.main(args(tmp_path)) == 1
    assert [n for n, _ in calls] == ["discover", "fetch_source", "parse", "diff"]
    assert "problems in fetch" in capsys.readouterr().out


def test_skip_fetch(stages, tmp_path):
    calls, _ = stages
    assert cli.main(args(tmp_path, "--skip-fetch")) == 0
    assert [n for n, _ in calls] == ["parse", "diff"]


@pytest.fixture
def ticked(tmp_path):
    """A report with one ticked line that has not been accepted yet."""
    data_dir = tmp_path / "data"
    shutil.copytree("data", data_dir)
    data = load_and_validate(data_dir)[0]
    row = next(r for r in data["results"] if r.model_id == "claude-opus-4-6")
    new = Result.model_validate({**row.model_dump(), "effort": "max"})
    folder = tmp_path / "candidates"
    folder.mkdir()
    (folder / "terminal-bench.jsonl").write_text(
        new.model_dump_json(exclude_none=True) + "\n"
    )
    report, _ = build_report(
        data, {"terminal-bench": [new]}, [], [], Path("x"), "2026-11-26"
    )
    line = next(x for x in report.splitlines() if x.startswith("- [ ] `"))
    line_id = line.split("`")[1]
    changes = tmp_path / "CHANGES.md"
    changes.write_text(report.replace(line, line.replace("- [ ]", "- [x]", 1)))
    extra = ["--data", str(data_dir), "--candidates", str(folder)]
    extra += ["--rejected", str(tmp_path / "rejected.txt")]
    return changes, line_id, extra


def test_pending_ticks_stop_the_run(stages, ticked, tmp_path, capsys):
    calls, _ = stages
    changes, line_id, extra = ticked
    before = changes.read_text()
    assert cli.main(args(tmp_path, *extra)) == 1
    assert calls == []
    assert changes.read_text() == before
    err = capsys.readouterr().err
    assert line_id in err and "--force" in err


def test_force_overrides_pending_ticks(stages, ticked, tmp_path):
    calls, _ = stages
    _, _, extra = ticked
    assert cli.main(args(tmp_path, *extra, "--force")) == 0
    assert len(calls) == 4


def test_ticks_already_applied_do_not_stop_the_run(stages, ticked, tmp_path):
    calls, _ = stages
    _, _, extra = ticked
    (tmp_path / "candidates" / "terminal-bench.jsonl").write_text(
        ""
    )  # nothing left to apply
    assert cli.main(args(tmp_path, *extra)) == 0
    assert len(calls) == 4


def log_lines(tmp_path):
    return (tmp_path / "runs.log").read_text().splitlines()[1:]  # after the header


def test_each_run_appends_one_log_line(stages, tmp_path, monkeypatch):
    """P6.2: the stages' counts end up in one line per run."""

    def fetch(args):
        args.stats.update(fetched=10, unchanged=5, fetch_failed=1)
        args.stats["failures"].append("fetch openai-pricing (HTTP 503)")
        return 1

    def parse(args):
        args.stats.setdefault("held", set()).update({("model", "x"), ("model", "y")})
        return 0

    def diff(args):
        args.stats["report"] = {"new_result": 4, "new_access": 2, "conflict": 1}
        return 0

    for name, run in (("fetch_source", fetch), ("parse", parse), ("diff", diff)):
        monkeypatch.setattr(cli, name, run)
    assert cli.main(args(tmp_path)) == 1
    assert cli.main(args(tmp_path, "--skip-fetch")) == 0
    first, second = log_lines(tmp_path)
    assert first.endswith(
        " update · fetched 10, unchanged 5, failed 1 · feeds 0 new · proposed 6 "
        "(4 new result, 2 new access) · held 2 names · conflicts 1 · "
        "failures: fetch openai-pricing (HTTP 503)"
    )
    assert " update (no fetch) · proposed 6 " in second
    assert second.endswith("failures: none")


def test_a_stage_failing_without_details_is_still_named(stages, tmp_path):
    _, fake = stages
    fake("diff", 1)
    cli.main(args(tmp_path))
    assert log_lines(tmp_path)[0].endswith("failures: diff failed")


def test_a_stopped_run_is_logged(stages, ticked, tmp_path):
    _, _, extra = ticked
    cli.main(args(tmp_path, *extra))
    assert log_lines(tmp_path)[0].endswith(" update · stopped: 1 ticks not applied")


def test_accept_logs_its_line(ticked, tmp_path):
    changes, _, extra = ticked
    log = tmp_path / "runs.log"
    base = ["accept", "--changes", str(changes), "--log", str(log), *extra]
    assert cli.main([*base, "--dry-run"]) == 0
    assert not log.exists()  # a dry run leaves no trace
    assert cli.main(base) == 0
    [line] = log_lines(tmp_path)
    assert line.endswith(
        " accept · accepted 1, rejected 0 · data: changelog.yaml, results.jsonl"
    )


def test_problems_are_listed_in_changes(stages, tmp_path, monkeypatch):
    """P6.3: failures reach the review report, as information only."""

    def fetch(args):
        args.stats["failures"].append("fetch gone (HTTP 404)")
        return 1

    def diff(args):
        args.out.write_text("# Changes\n")
        return 0

    monkeypatch.setattr(cli, "fetch_source", fetch)
    monkeypatch.setattr(cli, "diff", diff)
    assert cli.main(args(tmp_path)) == 1
    text = (tmp_path / "CHANGES.md").read_text()
    assert text.endswith("## Problems in this run\n\n- fetch gone (HTTP 404)\n")
    assert "- [ ]" not in text
