from test_schema import RESULT, SAMPLE, write

from landscape.conflicts import canonical, corroborated, find_conflicts, group
from landscape.schema import load_and_validate

BOARD = {**RESULT, "score": 71.2, "ci_low": None, "ci_high": None}
BOARD["reported_by"] = "maintainer"
VENDOR = {
    **BOARD,
    "score": 74.6,
    "reported_by": "self",
    "source_url": "https://example.org/launch-post",
    "source_type": "blog",
    "date_reported": "2026-11-17",
}


def load(tmp_path, rows):
    data, errors = load_and_validate(write(tmp_path, {**SAMPLE, "results": rows}))
    assert errors == []
    return data["results"]


def test_two_conflicting_sources_keep_both_rows(tmp_path):
    results = load(tmp_path, [BOARD, VENDOR])
    assert len(results) == 2
    [conflict] = find_conflicts(results)
    assert conflict.canonical.reported_by == "maintainer"
    assert conflict.canonical.score == 71.2
    assert [r.score for r in conflict.others] == [74.6]
    assert conflict.gap == 3.4


def test_hide_self_falls_back_or_goes_missing(tmp_path):
    [rows] = group(load(tmp_path, [BOARD, VENDOR])).values()
    assert canonical(rows, hide_self=True).score == 71.2
    vendor_only = load(tmp_path, [VENDOR])
    assert canonical(vendor_only) is vendor_only[0]
    assert canonical(vendor_only, hide_self=True) is None


def test_rounding_counts_as_corroborated(tmp_path):
    results = load(tmp_path, [BOARD, {**VENDOR, "score": 71.25}])
    assert find_conflicts(results) == []
    assert len(corroborated(results)) == 1


def test_same_source_on_two_dates_is_history_not_conflict(tmp_path):
    older = {**BOARD, "score": 60.0, "date_reported": "2026-10-01"}
    results = load(tmp_path, [older, BOARD])
    assert find_conflicts(results) == []
    [rows] = group(results).values()
    assert [r.score for r in rows] == [71.2]  # only the latest row takes part


def test_other_scaffold_is_another_system(tmp_path):
    scaffolds = SAMPLE["scaffolds"]
    other = {**scaffolds[0], "id": "other-agent", "name": "Other"}
    rows = [BOARD, {**VENDOR, "scaffold_id": "other-agent"}]
    data, errors = load_and_validate(
        write(tmp_path, {**SAMPLE, "scaffolds": [*scaffolds, other], "results": rows})
    )
    assert errors == [] and find_conflicts(data["results"]) == []


def test_tie_breaks_on_source_type_then_date(tmp_path):
    paper = {**VENDOR, "reported_by": "independent", "source_type": "paper"}
    agg = {
        **paper,
        "source_type": "aggregator",
        "source_url": "https://example.org/agg",
        "date_reported": "2026-11-20",
    }
    [rows] = group(load(tmp_path, [agg, paper])).values()
    assert canonical(rows).source_type == "paper"
    newer = {
        **paper,
        "source_url": "https://example.org/paper2",
        "date_reported": "2026-11-20",
    }
    [rows] = group(load(tmp_path, [paper, newer])).values()
    assert str(canonical(rows).source_url) == "https://example.org/paper2"


def test_cli_prints_canonical_others_and_gap(tmp_path, capsys):
    from landscape.cli import main

    write(tmp_path, {**SAMPLE, "results": [BOARD, VENDOR]})
    (tmp_path / "sources.yaml").write_text("[]\n")
    args = ["--data", str(tmp_path), "--sources", str(tmp_path / "sources.yaml")]
    assert main(["conflicts", *args]) == 0
    out = capsys.readouterr().out
    assert "gap 3.4 points" in out
    assert "canonical: 71.2 (maintainer, leaderboard" in out
    assert "also:      74.6 (self, blog, 2026-11-17)" in out
    assert out.endswith("1 conflicts, 0 corroborated\n")
