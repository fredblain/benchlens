import json
from pathlib import Path

import pytest
import yaml

from landscape.schema import FILES, load_and_validate

DATA = Path(__file__).parents[1] / "data"

# Fictitious entries: they test the schema, not real benchmarks or models.
SAMPLE = {
    "families": [
        {
            "id": "example-family",
            "name": "Example family",
            "description": "A kind of task.",
            "why": "It is a different kind of task.",
            "axis_order": 1,
        }
    ],
    "benchmarks": [
        {
            "id": "example-bench",
            "name": "Example Bench",
            "family": "example-family",
            "version": "1.0",
            "grading": "tests",
            "status": "active",
            "homepage": "https://example.org/bench",
            "explainer": {
                "summary": "The agent fixes an issue; tests check it.",
                "example": "One task fixes a crash.",
                "score_means": "50% means half the tasks were fixed.",
                "caveats": ["Tasks are public."],
                "sources": ["https://example.org/bench"],
                "checked": "2026-11-26",
            },
            "lineage": "example-bench",
            "primary_metric": "resolve_rate",
            "contamination_resistant": False,
            "horizon": "multi-step",
            "interaction": "autonomous",
            "quality_metrics": {"pass^k": "reliability"},
        }
    ],
    "models": [
        {
            "id": "example-model",
            "name": "Example Model",
            "provider": "example",
            "open_weights": True,
            "download_size_gb": {"q4_k_m": 1.0},
            "local_runtime": {"ollama": "example:1b"},
        }
    ],
    "scaffolds": [
        {"id": "example-agent", "name": "Example Agent", "open_source": True}
    ],
    "access": [
        {
            "id": "example-model-local",
            "model_id": "example-model",
            "type": "local",
            "provider": "example",
            "docs_url": "https://example.org/docs",
            "as_of": "2026-11-25",
            "source_url": "https://example.org",
        }
    ],
}


RESULT = {
    "benchmark_id": "example-bench",
    "benchmark_version": "1.0",
    "model_id": "example-model",
    "effort": "high",
    "scaffold_id": "example-agent",
    "metric": "resolve_rate",
    "score": 50.0,
    "ci_low": 45.0,
    "ci_high": 55.0,
    "reported_by": "independent",
    "source_url": "https://example.org/leaderboard",
    "source_type": "leaderboard",
    "date_reported": "2026-11-01",
    "date_fetched": "2026-11-25",
    "locator": "leaderboard table, row 'example-model'",  # P7c.2: required in data/
}
SAMPLE["results"] = [RESULT]


WATCHLIST = {
    "models": ["example-model"],
    "presets": {"all": {"models": ["example-model"]}},
    "default_preset": "all",
}


def write(tmp_path, data):
    for key in FILES:
        (tmp_path / f"{key}.yaml").write_text(yaml.safe_dump(data.get(key, [])))
    watchlist = data.get("watchlist", WATCHLIST)
    (tmp_path / "watchlist.yaml").write_text(yaml.safe_dump(watchlist))
    rows = data.get("results", [])
    (tmp_path / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return tmp_path


def errors_for(tmp_path, data):
    return load_and_validate(write(tmp_path, data))[1]


def test_repo_data_files_validate():
    assert load_and_validate(DATA)[1] == []


def test_sample_validates(tmp_path):
    assert errors_for(tmp_path, SAMPLE) == []


def test_unknown_family_fails(tmp_path):
    data = {**SAMPLE, "benchmarks": [{**SAMPLE["benchmarks"][0], "family": "nope"}]}
    assert errors_for(tmp_path, data) == [
        "benchmarks.yaml: entry example-bench: family: unknown family 'nope'"
    ]


def test_misspelt_field_fails(tmp_path):
    bench = {**SAMPLE["benchmarks"][0], "homepgae": "https://example.org"}
    data = {**SAMPLE, "benchmarks": [bench]}
    assert (
        "benchmarks.yaml: entry example-bench: homepgae: Extra inputs are not permitted"
        in errors_for(tmp_path, data)
    )


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        ({"score": 140}, "line 1: score: Input should be less than or equal to 100"),
        ({"ci_low": 60.0}, "line 1: -: Value error, ci_low: 60.0 is above score 50.0"),
        ({"metric": "pass@k"}, "line 1: -: Value error, k: pass@k needs k"),
        ({"metric": "pass^k"}, "line 1: -: Value error, k: pass^k needs k"),
        ({"model_id": "nope"}, "line 1: model_id: unknown 'nope'"),
        (
            {"tokens_in_per_task": -1},
            "line 1: tokens_in_per_task: Input should be greater than or equal to 0",
        ),
    ],
)
def test_bad_result_fails(tmp_path, change, expected):
    data = {**SAMPLE, "results": [{**RESULT, **change}]}
    assert errors_for(tmp_path, data) == [f"results.jsonl: {expected}"]


def test_duplicate_result_fails(tmp_path):
    data = {**SAMPLE, "results": [RESULT, RESULT]}
    assert errors_for(tmp_path, data) == ["results.jsonl: line 2: duplicate of line 1"]


def test_same_source_new_date_is_a_new_row(tmp_path):
    later = {**RESULT, "date_reported": "2026-11-20", "score": 52.0}
    assert errors_for(tmp_path, {**SAMPLE, "results": [RESULT, later]}) == []


def test_active_benchmark_needs_an_explainer(tmp_path):
    """P7.1: validate fails an active benchmark without an explainer."""
    import copy

    sample = copy.deepcopy(SAMPLE)
    del sample["benchmarks"][0]["explainer"]
    errors = errors_for(tmp_path, sample)
    assert any("explainer: missing" in e for e in errors)
    sample["benchmarks"][0]["status"] = "archived"
    assert not any("explainer" in e for e in errors_for(tmp_path, sample))


def test_explainer_needs_a_source_and_a_caveat(tmp_path):
    import copy

    sample = copy.deepcopy(SAMPLE)
    sample["benchmarks"][0]["explainer"]["sources"] = []
    sample["benchmarks"][0]["explainer"]["caveats"] = []
    errors = " ".join(errors_for(tmp_path, sample))
    assert "explainer.sources" in errors and "explainer.caveats" in errors


def test_glossary_checks_references_and_spellings(tmp_path):
    import shutil

    import yaml

    data_dir = tmp_path / "data"
    shutil.copytree("data", data_dir)
    entries = yaml.safe_load((data_dir / "glossary.yaml").read_text())
    entries[0]["see_also"] = ["nope"]
    entries[1]["aliases"] = [entries[2]["term"]]
    (data_dir / "glossary.yaml").write_text(yaml.safe_dump(entries))
    errors = load_and_validate(data_dir)[1]
    assert any("see_also: unknown term 'nope'" in e for e in errors)
    assert any("is also used by" in e for e in errors)


def test_validate_names_models_without_results():
    from landscape.cli import models_without_results

    data = load_and_validate(Path("data"))[0]
    scored = {r.model_id for r in data["results"]}
    assert models_without_results(data) == sorted(
        m.id for m in data["models"] if m.id not in scored
    )
