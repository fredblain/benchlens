from pathlib import Path

import yaml
from test_schema import SAMPLE, write

from landscape.schema import load_and_validate

REPO = Path(__file__).parents[1]
SOURCE = {
    "id": "example-board",
    "name": "Example board",
    "url": "https://example.org/board.json",
    "kind": "leaderboard",
    "method": "json-api",
    "benchmarks": ["example-bench"],
    "trust": "primary",
}


def errors_for(tmp_path, sources):
    data_dir = write(tmp_path, SAMPLE)
    path = tmp_path / "sources.yaml"
    path.write_text(yaml.safe_dump(sources))
    return load_and_validate(data_dir, path)[1]


def test_repo_sources_validate():
    data, errors = load_and_validate(REPO / "data", REPO / "sources.yaml")
    assert errors == []
    assert len(data["sources"]) >= 3


def test_valid_source(tmp_path):
    assert errors_for(tmp_path, [SOURCE]) == []


def test_unknown_benchmark_fails(tmp_path):
    bad = {**SOURCE, "benchmarks": ["nope"]}
    assert errors_for(tmp_path, [bad]) == [
        "sources.yaml: entry example-board: benchmarks: unknown benchmark 'nope'"
    ]


def test_duplicate_id_fails(tmp_path):
    assert errors_for(tmp_path, [SOURCE, SOURCE]) == [
        "sources.yaml: entry example-board: id: duplicate id"
    ]
