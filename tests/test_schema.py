from pathlib import Path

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
            "lineage": "example-bench",
            "primary_metric": "resolve_rate",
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


def write(tmp_path, data):
    for key in FILES:
        (tmp_path / f"{key}.yaml").write_text(yaml.safe_dump(data.get(key, [])))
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
