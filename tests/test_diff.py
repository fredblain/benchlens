from pathlib import Path

from landscape.cli import unparsed_sources
from landscape.diff import build_report, load_candidates
from landscape.parse import PARSERS, drop_unresolved
from landscape.schema import Result, load_and_validate

DATA = load_and_validate(Path("data"), Path("sources.yaml"))[0]
WATCHED = next(r for r in DATA["results"] if r.model_id == "claude-opus-4-6")
OTHER = next(r for r in DATA["results"] if r.model_id == "claude-sonnet-4-5")


def fact(**kw):
    base = {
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
    return {**base, **kw}


def changed(r, **kw):
    return Result.model_validate({**r.model_dump(), **kw})


def report(candidates=None, facts=(), unresolved=()):
    text, counts = build_report(
        DATA, candidates or {}, list(facts), list(unresolved), Path("x"), "2026-11-26"
    )
    return text, counts


def test_price_change_appears():
    text, counts = report(facts=[fact()])
    line = next(x for x in text.splitlines() if "price.per_mtok_in" in x)
    assert "claude-opus-5-5-api price.per_mtok_in 4 → 5" in line
    assert line.startswith("- [ ] `")
    assert "[source](https://platform.claude.com/docs/en/about-claude/pricing)" in line
    assert counts["price_change"] == 1


def test_same_price_metadata_and_untracked_access():
    text, counts = report(
        facts=[
            fact(value=4.0),  # unchanged: no line
            fact(
                model_id="deepseek-r1",
                type="local",
                field="context_length",
                value=163841,
                source_url="https://huggingface.co/api/models/x",
            ),
            fact(
                type="subscription",
                field="per_month",
                value=200.0,
                offering="Enterprise",
                source_url="https://claude.com/pricing",
            ),
        ]
    )
    assert "price_change" not in counts
    old = next(m for m in DATA["models"] if m.id == "deepseek-r1").context_length
    assert f"deepseek-r1 context_length {old} → 163841" in text
    assert (
        "- not tracked: claude-opus-5-5 subscription (Enterprise) per_month 200" in text
    )


def test_variant_download_sizes_are_not_the_base_models():
    text, _ = report(
        facts=[
            fact(
                model_id="deepseek-r1",
                type="local",
                field="download_size_gb",
                value=4.7,
                quantisation="7b",
            )
        ]
    )
    assert "download_size_gb" not in text  # 7b is a distilled variant (D16)


def test_results_new_changed_unchanged_and_split():
    candidates = {
        "board": [
            WATCHED,  # unchanged
            changed(WATCHED, score=WATCHED.score + 1),  # changed score
            changed(OTHER, effort="max"),  # new system, not watched
        ]
    }
    text, counts = report(candidates)
    assert counts == {"changed_score": 1, "new_result": 1}
    watched, others = text.split("## Other systems")
    assert f"{WATCHED.score:g} → {WATCHED.score + 1:g}" in watched
    assert "new system" in others and "`all-others`" in others
    assert "- board: 1 rows already in data" in text


def test_conflict_is_information_only():
    vendor = changed(
        WATCHED,
        score=WATCHED.score + 5,
        reported_by="self",
        source_type="blog",
        source_url="https://example.org/launch",
    )
    text, counts = report({"blog": [vendor]})
    [line] = [x for x in text.splitlines() if "conflict on" in x]
    assert line.startswith("- conflict on") and "gap 5 points" in line
    assert counts["conflict"] == 1


def test_held_benchmarks_and_unresolved():
    held = [
        {"kind": "benchmark", "name": "Mystery-Bench", "source": "s", "rows": 2},
        {"kind": "model", "name": "Undisclosed", "source": "s", "rows": 24},
    ]
    text, _ = report(unresolved=held)
    assert "held benchmark 'Mystery-Bench' from s (2 rows)" in text
    assert "1 names held in `unresolved.yaml` (24 rows)" in text


def test_load_candidates_splits_rows_and_facts(tmp_path):
    (tmp_path / "board.jsonl").write_text(WATCHED.model_dump_json() + "\n")
    (tmp_path / "p.access.jsonl").write_text('{"field": "per_mtok_in"}\n')
    rows, facts = load_candidates(tmp_path)
    assert list(rows) == ["board"] and facts == [{"field": "per_mtok_in"}]


def test_licence_spelling_and_param_rounding_are_not_changes():
    text, counts = report(
        facts=[
            fact(
                model_id="minimax-m2-5",
                type="local",
                field="licence",
                value="modified-mit",
            ),
            fact(
                model_id="deepseek-r1",
                type="local",
                field="licence",
                value="MIT License",
            ),
            fact(
                model_id="minimax-m2-5",
                type="local",
                field="params_total",
                value=228.69,
            ),
            fact(
                model_id="deepseek-r1", type="local", field="params_total", value=684.49
            ),
        ]
    )
    assert counts == {"metadata_change": 1}
    assert "deepseek-r1 params_total 671 → 684.49" in text


def test_regional_option_warns():
    text, _ = report(
        facts=[
            fact(
                model_id="minimax-m2-5",
                value=0.3,
                source_url="https://aws.amazon.com/bedrock/pricing/",
            )
        ]
    )
    line = next(x for x in text.splitlines() if "minimax-m2-5-bedrock-eu" in x)
    assert "0.36 → 0.3" in line and "check the region" in line


def test_rejection_survives_a_new_date_but_not_a_new_score():
    """D21 (Q3): a line's id ignores dates and quote; a changed score is new."""
    from datetime import timedelta

    from landscape.diff import collect

    new = changed(WATCHED, effort="max")
    [line] = [x for x in collect(DATA, {"b": [new]}, [])[0] if x.key]
    later = new.date_reported + timedelta(days=365)
    redated = changed(new, date_reported=later, date_fetched=later, source_quote="x")
    rescored = changed(new, score=new.score - 1)
    lines, _, _ = collect(DATA, {"b": [redated, rescored]}, [], {line.id})
    assert [x.payload["result"].score for x in lines if x.key] == [new.score - 1]


def test_older_submissions_of_one_system_are_not_changes():
    """A board lists one system once per dated submission: each is its own row (D4)."""
    from datetime import date

    new = changed(OTHER, score=62.8, date_reported=date(2025, 2, 28))
    old = changed(OTHER, score=55.4, date_reported=date(2024, 12, 12))
    older = changed(OTHER, score=39.6, date_reported=date(2024, 10, 29))
    data = {**DATA, "results": [new, old]}
    text, counts = build_report(
        data, {"board": [new, old, older]}, [], [], Path("x"), "2026-11-26"
    )
    assert "changed_score" not in counts  # 55.4 is held already: unchanged
    assert counts["new_result"] == 1  # 39.6, an older submission we lack
    assert "62.8 → " not in text and ": 39.6" in text
    later = changed(OTHER, score=70.0, date_reported=date(2025, 2, 28))
    _, counts = build_report(data, {"board": [later]}, [], [], Path("x"), "2026-11-26")
    assert counts["changed_score"] == 1  # same date, new score: a real change


def test_candidates_of_a_removed_or_disabled_source_are_ignored(tmp_path):
    (tmp_path / "gone.jsonl").write_text("")
    (tmp_path / "gone.access.jsonl").write_text('{"x": 1}\n')
    (tmp_path / "kept.access.jsonl").write_text('{"x": 2}\n')
    rows, facts = load_candidates(tmp_path, {"kept"})
    assert rows == {} and facts == [{"x": 2}]


def test_held_names_of_a_removed_source_are_forgotten(tmp_path):
    path = tmp_path / "unresolved.yaml"
    path.write_text("- {source: gone, name: a}\n- {source: kept, name: b}\n")
    drop_unresolved(path, {"kept"})
    assert "gone" not in path.read_text() and "kept" in path.read_text()


def test_every_result_source_is_read_and_every_parser_has_a_source():
    """Adding or removing a source must update both sides."""
    data, errors = load_and_validate(Path("data"), Path("sources.yaml"))
    assert not errors and not unparsed_sources(data)
    assert set(PARSERS) <= {s.id for s in data["sources"]}
