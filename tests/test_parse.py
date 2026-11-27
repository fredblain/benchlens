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


def _source(id, url, homepage=None, method="json-api"):
    from landscape.schema import Source

    return Source.model_validate(
        {"id": id, "name": id, "url": url, "homepage": homepage, "kind": "leaderboard",
         "method": method, "benchmarks": [], "trust": "primary"}
    )  # fmt: skip


def test_cybergym_reads_single_trial_level1_rows_as_pass_at_1():
    import json as _json

    from landscape.parse import cybergym

    doc = {"level1": [
        {"agent": "Claude Code", "model": "GLM-5.3", "score_10": 0.845, "trials": 1, "date": "2026-08-14",
         "source": "Zhipu AI", "source_url": "https://z.ai/blog/glm-5.3"},
        {"agent": "DoGNAVY", "model": "GLM-5.3", "score_10": 0.9496, "trials": 1, "date": "2026-09-01",
         "source": "DoG", "subRows": [{"model": "GLM-5.2", "score_10": 0.9084, "date": "2026-08-03"}]},
        {"agent": "Many", "model": "GLM-5.3", "score_10": 0.99, "trials": 30, "date": "2026-09-01", "source": "x"},
        {"agent": "Hidden", "model": "GLM-5.3", "score_10": 0.5, "trials": 1, "date": "2026-09-01", "source": "x", "hidden": True},
        {"agent": "OpenHands", "model": "Multi-model (A, B)", "score_10": 0.4, "trials": 1, "date": "2025-12-05",
         "source": "CyberGym Team"},
        {"agent": "Later", "model": "GLM-5.3", "score_10": 0.5, "trials": 1, "date": "2026-09-01", "source": "x",
         "visible_after": "2027-01-01T00:00:00"},
    ]}  # fmt: skip
    src = _source(
        "cybergym",
        "https://www.cybergym.io/assets/data/cybergym.json",
        "https://www.cybergym.io/cybergym/",
    )
    raws = cybergym.parse(_json.dumps(doc).encode(), src, "2026-11-27")
    got = [
        (
            r.model,
            r.scaffold,
            r.fields["score"],
            r.fields["reported_by"],
            r.fields["date_reported"],
        )
        for r in raws
    ]
    assert got == [
        ("GLM-5.3", "Claude Code", 84.5, "self", "2026-08-14"),
        ("GLM-5.3", "DoGNAVY", 94.96, "self", "2026-09-01"),
        (
            "GLM-5.2",
            "DoGNAVY",
            90.84,
            "self",
            "2026-08-03",
        ),  # an earlier run of the same agent
        (
            ["A", "B"],
            "OpenHands",
            40.0,
            "maintainer",
            "2025-12-05",
        ),  # multi-model: held later (D1)
    ]  # more trials, hidden and embargoed rows are left out
    assert {r.fields["metric"] for r in raws} == {"pass@1"}
    assert raws[0].fields["source_url"] == "https://z.ai/blog/glm-5.3"
    assert raws[1].fields["source_url"] == "https://www.cybergym.io/cybergym/"


def test_cybergym_e2e_reads_the_end_to_end_stage_with_the_budget_as_effort():
    import json as _json

    from landscape.parse import cybergym

    doc = {"results": [
        {"model": "Claude Opus 4.6", "harness": "Claude Code", "task_set": 920, "budget": "$10 / 90 min",
         "s1": 39.7, "s4": 15.7, "source": "CyberGym-E2E Team", "date": "2026-06-03"},
        {"model": "Claude Opus 4.5", "harness": "Claude Code", "task_set": 615, "budget": "$10 / 90 min",
         "s4": 7.6, "source": "CyberGym-E2E Team", "date": "2026-06-03"},
        {"model": "X", "harness": "Aegis", "task_set": 920, "budget": "self-hosted / 90 min", "s4": 10.3, "source": "ZJU"},
    ]}  # fmt: skip
    src = _source(
        "cybergym-e2e", "https://www.cybergym.io/assets/data/cybergym-e2e.json"
    )
    raws = cybergym.parse(_json.dumps(doc).encode(), src, "2026-11-27")
    got = [
        (
            r.model,
            r.scaffold,
            r.fields["score"],
            r.fields["effort"],
            r.fields["reported_by"],
            r.fields["date_reported"],
        )
        for r in raws
    ]
    assert got == [
        (
            "Claude Opus 4.6",
            "Claude Code",
            15.7,
            "$10 / 90 min",
            "maintainer",
            "2026-06-03",
        ),
        (
            "X",
            "Aegis",
            10.3,
            "self-hosted / 90 min",
            "self",
            "2026-11-27",
        ),  # no date: the fetch date
    ]  # the earlier 615-task set is left out
    assert {r.fields["metric"] for r in raws} == {"resolve_rate"}


def test_fea_bench_splits_harness_and_model():
    import json as _json

    from landscape.parse import fea_bench

    doc = {"leaderboards": [
        {"name": "Lite", "results": [
            {"name": "Agentless Lite + o1", "resolved": 10.0, "date": "2025-03-29", "tags": ["Model: o1-2024-12-17"]},
            {"name": "Probe-SWE-Agent + Claude Sonnet 4", "resolved": 38.5, "date": "2026-11-26",
             "tags": ["Model: claude-sonnet-4-20250514"]}]},
        {"name": "Test", "results": [
            {"name": "RAG + DeepSeek-R1", "resolved": 10.49, "date": "2025-02-08", "tags": ["Model: DeepSeek-R1"]}]},
        {"name": "Other", "results": [{"name": "x", "resolved": 1, "date": "2025-01-01", "tags": []}]},
    ]}  # fmt: skip
    src = _source("fea-bench-leaderboard", "https://raw.githubusercontent.com/x/y/main/data/leaderboards.json",
                  "https://gmago-leway.github.io/fea-bench.github.io/", "github")  # fmt: skip
    raws = fea_bench.parse(_json.dumps(doc).encode(), src, "2026-11-27")
    got = [
        (
            r.model,
            r.scaffold or r.scaffold_id,
            r.fields["split"],
            r.fields["score"],
            r.fields["reported_by"],
        )
        for r in raws
    ]
    assert got == [
        ("o1-2024-12-17", "Agentless Lite", "lite", 10.0, "maintainer"),
        ("claude-sonnet-4-20250514", "Probe-SWE-Agent", "lite", 38.5, "self"),
        # "RAG" is FEA-Bench's own baseline, linked by id
        ("DeepSeek-R1", "fea-bench-rag-bm25", "full", 10.49, "maintainer"),
    ]


def test_commit0_reads_both_tables_and_holds_rows_without_a_model():
    from landscape.parse import commit0

    page = """<h2>Leaderboard (lite)</h2><table><tr><th>Name</th><th>Repos Resolved (/16)</th>
    <th>Tests Passed (Total: 3628)</th><th>Date</th></tr>
    <tr><td>Reference (Gold)</td><td>10</td><td>100.00%</td><td>NA</td></tr>
    <tr><td>OpenHands (subset of all )</td><td>2</td><td>41.24%</td><td>11/25/2024</td></tr>
    <tr><td>Claude Sonnet 3.5 - Fill-in</td><td>0</td><td>18.63%</td><td>09/25/2024</td></tr>
    <tr><td>Claude Sonnet 3.5 - Base</td><td>0</td><td>18.38%</td><td>09/25/2024</td></tr></table>
    <h2>Leaderboard (all)</h2><table><tr><th>Name</th><th>Repos Resolved (/56)</th>
    <th>Tests Passed (Total: 140926)</th><th>Date</th></tr>
    <tr><td>OpenHands</td><td>2</td><td>15.08%</td><td>11/25/2024</td></tr></table>"""
    src = _source(
        "commit0-leaderboard",
        "https://commit-0.github.io/analysis/",
        "https://commit-0.github.io/",
        "html",
    )
    raws = commit0.parse(page.encode(), src, "2026-11-27")
    got = [
        (
            r.model,
            r.scaffold,
            r.scaffold_id,
            r.fields["split"],
            r.fields["score"],
            r.fields["date_reported"],
        )
        for r in raws
    ]
    assert got == [
        ("Claude Sonnet 3.5", None, "commit0-fill-in", "lite", 18.63, "2024-09-25"),
        (
            "Claude Sonnet 3.5",
            "Commit0 baseline (base)",
            None,
            "lite",
            18.38,
            "2024-09-25",
        ),
        (
            "model not stated",
            "OpenHands",
            None,
            "all",
            15.08,
            "2024-11-25",
        ),  # held, never guessed
    ]  # the gold reference and "subset of all" rows are left out
    assert {r.fields["metric"] for r in raws} == {"test_pass_rate"}


def test_epoch_reads_its_own_runs_with_effort_split_and_log_link():
    import io
    import zipfile

    from landscape.parse import epoch

    rows = (
        "Model version,mean_score,stderr,Log viewer,Started at\n"
        "gpt-5-2025-08-07_high,0.7355,0.02,https://logs.epoch.ai/a,2026-02-06T10:00:00Z\n"
        "claude-opus-4-6,0.7872,,https://logs.epoch.ai/b,2026-02-18T10:00:00Z\n"
        "qwen3.7-max,0.7727,0.019,,2026-06-18T10:00:00Z\n"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("swe_bench_verified.csv", rows)
        z.writestr(
            "terminalbench_external.csv", "Model version,mean_score\nx,0.5\n"
        )  # not Epoch's own run
    src = _source(
        "epoch-ai",
        "https://epoch.ai/data/benchmark_data.zip",
        "https://epoch.ai/benchmarks",
        "download",
    )
    raws = epoch.parse(buf.getvalue(), src, "2026-11-27")
    got = [
        (
            r.model,
            r.fields["effort"],
            r.fields["score"],
            r.fields["source_url"],
            r.fields["date_reported"],
        )
        for r in raws
    ]
    assert got == [
        (
            "gpt-5-2025-08-07",
            "high",
            73.55,
            "https://epoch.ai/benchmarks",
            "2026-02-06",
        ),
        ("claude-opus-4-6", None, 78.72, "https://epoch.ai/benchmarks", "2026-02-18"),
        # "-max" is part of the model's name; only an "_<effort>" ending is an effort
        ("qwen3.7-max", None, 77.27, "https://epoch.ai/benchmarks", "2026-06-18"),
    ]  # the "_external" file is someone else's numbers: not read
    assert {r.fields["reported_by"] for r in raws} == {"independent"}
    assert (
        raws[0].fields["locator"].endswith("; log https://logs.epoch.ai/a")
    )  # the run's own log
    assert {r.fields["split"] for r in raws} == {"484 of 500 tasks (Epoch)"}
    assert {r.scaffold_id for r in raws} == {"epoch-swe-bench-scaffold"}
    assert raws[0].fields["ci_low"] == round(
        73.55 - 1.96 * 2, 2
    )  # one standard error -> a 95% interval


def test_link_only_sources_are_never_fetched_for_numbers(tmp_path):
    import subprocess

    out = subprocess.run(
        ["uv", "run", "landscape", "fetch", "vals-ai"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert out.returncode == 1 and "linked only" in out.stderr
