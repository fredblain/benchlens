import shutil
from pathlib import Path

import pytest

from landscape.accept import (
    AcceptError,
    accept,
    parse_ticks,
    remember_rejections,
    select,
)
from landscape.diff import build_report, load_rejected
from landscape.schema import Result, load_and_validate

PRICE = {
    "model_id": "claude-opus-5-5",
    "type": "api",
    "offering": None,
    "field": "per_mtok_in",
    "value": 5.0,
    "quantisation": None,
    "source_quote": "Input $5 / MTok",
    "source_id": "anthropic-pricing",
    "source_url": "https://platform.claude.com/docs/en/about-claude/pricing",
    "date_fetched": "2026-11-26",
}


@pytest.fixture
def world(tmp_path):
    data_dir = tmp_path / "data"
    shutil.copytree("data", data_dir)
    data = load_and_validate(data_dir)[0]
    watched = next(r for r in data["results"] if r.model_id == "claude-opus-4-6")
    other = next(r for r in data["results"] if r.model_id == "claude-sonnet-4-5")
    new_row = Result.model_validate({**watched.model_dump(), "effort": "max"})
    other_row = Result.model_validate({**other.model_dump(), "effort": "max"})
    candidates = {"board": [new_row, other_row]}
    report, _ = build_report(data, candidates, [PRICE], [], Path("x"), "2026-11-26")
    return data_dir, data, candidates, report


def tick(report: str, needle: str, mark: str = "x") -> str:
    out = []
    for line in report.splitlines():
        if needle in line and line.startswith("- [ ]"):
            line = line.replace("- [ ]", f"- [{mark}]", 1)
        out.append(line)
    return "\n".join(out)


def files(data_dir: Path) -> dict[str, str]:
    return {p.name: p.read_text() for p in sorted(data_dir.iterdir())}


def run(data_dir, data, candidates, md, rejected=frozenset()):
    lines = select(data, candidates, [PRICE], parse_ticks(md), set(rejected))
    return accept(data_dir, lines)


def test_only_ticked_lines_reach_data(world):
    data_dir, data, candidates, report = world
    before = files(data_dir)
    md = tick(tick(report, "claude-opus-4-6 · max"), "price.per_mtok_in")
    run(data_dir, data, candidates, md)
    after = files(data_dir)
    changed = {n for n in before if before[n] != after[n]}
    assert changed == {"results.jsonl", "access.yaml"}
    new_lines = after["results.jsonl"].splitlines()[
        len(before["results.jsonl"].splitlines()) :
    ]
    assert len(new_lines) == 1 and '"effort": "max"' in new_lines[0]
    diff = [
        (a, b)
        for a, b in zip(
            before["access.yaml"].splitlines(), after["access.yaml"].splitlines()
        )
        if a != b
    ]
    assert diff == [
        ("    per_mtok_in: 4", "    per_mtok_in: 5"),
        ("  as_of: '2026-11-25'", "  as_of: '2026-11-26'"),
    ]
    assert load_and_validate(data_dir)[1] == []


def test_nothing_ticked_changes_nothing(world):
    data_dir, data, candidates, report = world
    before = files(data_dir)
    assert run(data_dir, data, candidates, report) == {}
    assert files(data_dir) == before


def test_stale_id_writes_nothing(world):
    data_dir, data, candidates, report = world
    before = files(data_dir)
    md = tick(report, "price.per_mtok_in") + "\n- [x] `deadbeef` gone\n"
    with pytest.raises(AcceptError, match="deadbeef"):
        run(data_dir, data, candidates, md)
    assert files(data_dir) == before


def test_all_others_accepts_only_the_bulk_section(world):
    data_dir, data, candidates, report = world
    md = report.replace("- [ ] `all-others`", "- [x] `all-others`")
    run(data_dir, data, candidates, md)
    text = (data_dir / "results.jsonl").read_text()
    assert '"model_id": "claude-sonnet-4-5", "effort": "max"' in text
    assert '"model_id": "claude-opus-4-6", "effort": "max"' not in text


def test_rejected_line_is_hidden_next_time(world, tmp_path):
    _, data, candidates, report = world
    ticks = parse_ticks(tick(report, "price.per_mtok_in", "-"))
    assert len(ticks.rejected) == 1 and not ticks.accepted
    path = tmp_path / "review" / "rejected.txt"
    assert remember_rejections(path, ticks.rejected) == 1
    assert remember_rejections(path, ticks.rejected) == 0  # no duplicates
    again, _ = build_report(
        data, candidates, [PRICE], [], Path("x"), "2026-11-26", load_rejected(path)
    )
    assert "price.per_mtok_in" not in again
    assert "1 rejected ids hidden" in again


def test_invalid_merge_writes_nothing(world):
    data_dir, data, candidates, report = world
    before = files(data_dir)
    bad = Result.model_validate(
        {**candidates["board"][0].model_dump(), "scaffold_id": "ghost-agent"}
    )
    candidates = {"board": [bad]}
    report, _ = build_report(data, candidates, [], [], Path("x"), "2026-11-26")
    with pytest.raises(AcceptError, match="would not validate"):
        run(data_dir, data, candidates, tick(report, "ghost-agent"))
    assert files(data_dir) == before
