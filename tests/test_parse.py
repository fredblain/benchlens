import json

import yaml
from test_schema import SAMPLE

from landscape.parse import (
    mle_bench,
    resolve,
    swe_bench,
    terminal_bench,
    update_unresolved,
)
from landscape.schema import Benchmark, Model, Scaffold, Source

SRC = Source.model_validate(
    {
        "id": "board",
        "name": "Board",
        "url": "https://example.org/board",
        "kind": "leaderboard",
        "method": "html",
        "benchmarks": [],
        "trust": "primary",
    }
)
BENCH = SAMPLE["benchmarks"][0]
DATA = {
    "benchmarks": [
        Benchmark.model_validate({**BENCH, "id": b, "lineage": b})
        for b in ("swe-bench-verified", "terminal-bench-4-1", "mle-bench")
    ],
    "models": [
        Model.model_validate(
            {
                **SAMPLE["models"][0],
                "id": "opus",
                "name": "Opus 5.5",
                "aliases": ["o55"],
            }
        )
    ],
    "scaffolds": [
        Scaffold.model_validate({"id": i, "name": n, "open_source": True})
        for i, n in [
            ("mini-swe-agent-v2", "mini-SWE-agent 2.x"),
            ("claude-code", "Claude Code"),
            ("aibuildai", "AIBuildAI"),
        ]
    ],
}


def test_swe_bench_rows_and_holding():
    board = {
        "leaderboards": [
            {
                "name": "Verified",
                "results": [
                    {
                        "name": "a",
                        "tags": ["Model: o55"],
                        "resolved": 70.2,
                        "date": "2026-02-17",
                        "mini-swe-agent_version": "2.0.0",
                        "reasoning_effort": "high",
                    },
                    {
                        "name": "b",
                        "tags": ["Model: mystery-1"],
                        "resolved": 50,
                        "date": "2026-01-01",
                        "agent": "Unknown Agent",
                    },
                    {
                        "name": "c",
                        "tags": ["Model: o55", "Model: other"],
                        "resolved": 60,
                        "date": "2026-01-01",
                        "agent": "Claude Code",
                    },
                ],
            }
        ]
    }
    raws = swe_bench.parse(json.dumps(board).encode(), SRC, "2026-11-25")
    parsed = resolve(raws, DATA)
    [row] = parsed.candidates
    assert (row.model_id, row.scaffold_id, row.effort, row.score) == (
        "opus",
        "mini-swe-agent-v2",
        "high",
        70.2,
    )
    assert row.reported_by == "maintainer"
    assert parsed.held == {
        ("model", "mystery-1"): 1,
        ("scaffold", "Unknown Agent"): 1,
        ("multi-model", "o55 + other"): 1,
    }


def test_terminal_bench_table():
    html = b"""<table><tr><th>RANK</th><th>MODEL</th><th>AGENT</th><th>RESOLUTION RATE</th>
    <th>RELEASE DATE</th><th>TOKENS</th><th>COST</th></tr>
    <tr><td>1</td><td>Opus 5.5(max)</td><td>Claude Code</td><td>65.8% <span>\xc2\xb1</span> 3.1%</td>
    <td>Sep 22, 2026</td><td>8.0B</td><td>$4.7k</td></tr></table>"""
    [row] = resolve(terminal_bench.parse(html, SRC, "2026-11-25"), DATA).candidates
    assert (row.model_id, row.effort, row.score, row.ci_low, row.ci_high) == (
        "opus",
        "max",
        65.8,
        62.7,
        68.9,
    )
    assert str(row.date_reported) == "2026-11-25"  # the page's date is a release date


def test_mle_bench_main_table_only():
    md = b"""## Leaderboard
| Agent | LLM(s) used | Low | Medium | High | All | Hours | Date | Src | Rep |
|---|---|---|---|---|---|---|---|---|---|
| [AIBuildAI](https://x) | o55[^4] | 77.27 \xc2\xb1 0.00 | 61.40 \xc2\xb1 0.88 | 46.67 \xc2\xb1 0.00 | 63.11 \xc2\xb1 0.44 | 12 | 2026-03-06 | X | Y |
| [R&D](https://y) | o55 + other | 51.52 \xc2\xb1 4.01 | 1 \xc2\xb1 0 | 1 \xc2\xb1 0 | 1 \xc2\xb1 0 | 24 | 2025-08-15 | X | Y |
### Additional Leaderboard Submissions
| [Late](https://z) | o55 | 90 \xc2\xb1 0 | 90 \xc2\xb1 0 | 90 \xc2\xb1 0 | 90 \xc2\xb1 0 | 24 | 2026-02-03 | X | Y |
"""
    parsed = resolve(mle_bench.parse(md, SRC, "2026-11-25"), DATA)
    assert [r.split for r in parsed.candidates] == ["low", "medium", "high", "all"]
    assert {r.effort for r in parsed.candidates} == {"12h"}  # not the 24 h default
    assert parsed.held == {("multi-model", "o55 + other"): 4}  # "Late" row skipped


def test_unresolved_keeps_first_seen_and_other_sources(tmp_path):
    path = tmp_path / "unresolved.yaml"
    update_unresolved(path, "a", {("model", "X"): 2}, "2026-11-01")
    update_unresolved(path, "b", {("scaffold", "Y"): 1}, "2026-11-02")
    update_unresolved(path, "a", {("model", "X"): 5}, "2026-11-25")
    entries = yaml.safe_load(path.read_text())
    x = next(e for e in entries if e["name"] == "X")
    assert (x["rows"], x["first_seen"]) == (5, "2026-11-01")
    assert any(e["name"] == "Y" for e in entries)


def test_unknown_fixed_scaffold_id_is_held_not_passed_through():
    """A parser that builds a scaffold id (mini-swe-agent-v<major>) must not invent
    one: an id missing from data/ is held like any unknown name."""
    from pathlib import Path

    from landscape.parse import Raw, resolve
    from landscape.schema import load_and_validate

    data = load_and_validate(Path("data"))[0]
    row = next(r for r in data["results"] if r.scaffold_id == "mini-swe-agent-v1")
    fields = row.model_dump(mode="json", exclude={"model_id", "scaffold_id"})
    parsed = resolve(
        [
            Raw(row.model_id, fields, scaffold_id="mini-swe-agent-v1"),
            Raw(row.model_id, fields, scaffold_id="mini-swe-agent-v0"),
        ],
        data,
    )
    assert [c.scaffold_id for c in parsed.candidates] == ["mini-swe-agent-v1"]
    assert parsed.held == {("scaffold", "mini-swe-agent-v0"): 1}


def test_hf_api_facts_are_read_from_the_json_without_an_llm():
    import json as _json
    from pathlib import Path

    from landscape.parse import hf_api
    from landscape.schema import Source, load_and_validate

    data = load_and_validate(Path("data"))[0]
    source = Source.model_validate(
        {
            "id": "hf-x",
            "name": "x",
            "url": "https://huggingface.co/api/models/Qwen/Qwen3-Coder-30B-A3B-Instruct",
            "kind": "model-card",
            "method": "json-api",
            "benchmarks": [],
            "trust": "primary",
        }
    )
    assert hf_api.is_hf_api(source)
    doc = {
        "id": "Qwen/Qwen3-Coder-30B-A3B-Instruct",
        "downloads": 12345,
        "safetensors": {"total": 30532122624},
        "cardData": {"license": "apache-2.0"},
    }
    content = _json.dumps(doc, separators=(",", ":")).encode()
    facts, skipped, invalid = hf_api.parse(content, source, "2026-11-26", data)
    got = {f["field"]: (f["value"], f["source_quote"]) for f in facts}
    assert got["params_total"] == (30.53, '"total":30532122624')
    assert got["params_active"][0] == 3.0
    assert got["licence"] == ("apache-2.0", '"license":"apache-2.0"')
    assert got["licence_type"][0] == "permissive"
    assert (skipped, invalid) == (0, [])
    doc["downloads"] = 99999  # the counter changes every fetch: same facts
    again = hf_api.parse(_json.dumps(doc).encode(), source, "2026-11-26", data)[0]
    assert [f["value"] for f in again] == [f["value"] for f in facts]
    doc["id"] = "Someone/Unknown-Model"
    assert hf_api.parse(_json.dumps(doc).encode(), source, "2026-11-26", data)[:2] == (
        [],
        1,
    )
    # a repository named in a model's local_runtime matches that model, even when
    # the repository name is not a spelling of the model's name
    entry = next(
        m for m in data["models"] if m.local_runtime and m.local_runtime.huggingface
    )
    doc["id"] = entry.local_runtime.huggingface
    facts = hf_api.parse(_json.dumps(doc).encode(), source, "2026-11-26", data)[0]
    assert {f["model_id"] for f in facts} == {entry.id}
