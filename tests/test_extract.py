import json
import subprocess
from datetime import datetime, timedelta

import pytest
from test_schema import SAMPLE

from landscape import extract
from landscape.extract import (
    ExtractError,
    UsageLimit,
    cached_extract,
    quote_check,
    reset_time,
    run_claude,
    with_limit_retry,
)
from landscape.parse import llm_extract, resolve
from landscape.schema import Benchmark, Model, Scaffold, Source

PAGE = "<h1>Launch</h1><p>Astra  scores 62.1% on Terminal-Bench 4.1.</p>"
TEXT = "Launch Astra scores 62.1% on Terminal-Bench 4.1."


def row(**overrides):
    base = {
        "benchmark": "Terminal-Bench 4.1",
        "model": "Astra",
        "score": 62.1,
        "source_quote": "Astra scores 62.1% on Terminal-Bench 4.1.",
    }
    return {**base, **overrides}


def test_quote_check():
    assert quote_check(row(), TEXT) is None  # whitespace differences don't matter
    assert quote_check(row(source_quote="Astra scores 70% overall."), TEXT) == (
        "quote not found on the page"
    )
    assert quote_check(row(score=63.0), TEXT) == "score 63 not in its quote"


def test_reset_time():
    now = datetime(2026, 11, 25, 14, 0)
    assert reset_time("limit reached|1795600000", now) == datetime.fromtimestamp(
        1795600000
    )
    assert reset_time("5-hour limit reached, resets 3pm", now) == now.replace(hour=15)
    assert reset_time("resets 9am", now) == datetime(2026, 11, 26, 9, 0)
    assert reset_time("usage limit reached", now) is None


def fake_runner(stdout, stderr=""):
    def run(*args, **kwargs):
        return subprocess.CompletedProcess(args, 0, stdout=stdout, stderr=stderr)

    return run


def test_run_claude_reads_structured_output_and_limits():
    ok = json.dumps({"is_error": False, "structured_output": {"rows": []}})
    assert run_claude("text", runner=fake_runner(ok)) == {"rows": []}
    limited = json.dumps(
        {"is_error": True, "api_error_status": 429, "result": "limit, resets 3pm"}
    )
    with pytest.raises(UsageLimit):
        run_claude("text", runner=fake_runner(limited))
    with pytest.raises(UsageLimit):
        run_claude(
            "text", runner=fake_runner("", "Claude usage limit reached|1795600000")
        )
    with pytest.raises(ExtractError):
        run_claude("text", runner=fake_runner("", "something else broke"))


def test_limit_waits_for_reset_then_retries():
    clock = [datetime(2026, 11, 25, 14, 0)]
    slept, calls = [], []

    def call(text):
        calls.append(text)
        if len(calls) == 1:
            raise UsageLimit("limit", clock[0] + timedelta(hours=1))
        return {"rows": []}

    def sleep(seconds):
        slept.append(seconds)
        clock[0] += timedelta(seconds=seconds)

    result = with_limit_retry(
        call, "t", sleep=sleep, now=lambda: clock[0], log=lambda m: None
    )
    assert result == {"rows": []} and len(calls) == 2
    assert slept == [3720.0]  # one hour plus the 2-minute margin


def test_limit_gives_up_after_max_wait():
    clock = [datetime(2026, 11, 25, 14, 0)]

    def call(text):
        raise UsageLimit("limit", None)  # no reset time: poll every 15 min

    def sleep(seconds):
        clock[0] += timedelta(seconds=seconds)

    with pytest.raises(ExtractError, match="still in force"):
        with_limit_retry(
            call, "t", sleep=sleep, now=lambda: clock[0], log=lambda m: None
        )


def test_cache_means_one_call_per_page(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(
        extract, "run_claude", lambda text, **kw: calls.append(1) or {"rows": []}
    )
    cached_extract("page", tmp_path)
    cached_extract("page", tmp_path)
    assert len(calls) == 1
    cached_extract("changed page", tmp_path)
    assert len(calls) == 2


def launch_world():
    """One tracked benchmark, model and scaffold, and a vendor launch page."""
    bench = SAMPLE["benchmarks"][0]
    data = {
        "benchmarks": [
            Benchmark.model_validate(
                {
                    **bench,
                    "id": "terminal-bench-4-1",
                    "version": "4.1",
                    "aliases": ["Terminal-Bench 4.1"],
                }
            )
        ],
        "models": [
            Model.model_validate(
                {**SAMPLE["models"][0], "id": "astra", "name": "Astra"}
            )
        ],
        "scaffolds": [
            Scaffold.model_validate(
                {"id": "unspecified", "name": "Unspecified", "open_source": False}
            )
        ],
    }
    source = Source.model_validate(
        {
            "id": "launch",
            "name": "Launch",
            "url": "https://example.org/launch",
            "kind": "model-card",
            "method": "llm-extract",
            "benchmarks": [],
            "trust": "self-reported",
        }
    )
    return data, source


def test_llm_extract_parse_checks_resolves_and_holds(tmp_path, monkeypatch):
    answer = {
        "published": "2026-11-17",
        "published_quote": "Launch",
        "rows": [
            row(),
            row(score=99.0, source_quote="Astra is best at everything."),  # invented
            row(benchmark="Mystery-Bench", source_quote="Astra scores 62.1%"),
        ],
    }
    monkeypatch.setattr(llm_extract, "cached_extract", lambda *a: answer)
    data, source = launch_world()
    raws, held, invalid = llm_extract.parse(
        PAGE.encode(), source, "2026-11-25", data, "claude", tmp_path
    )
    [candidate] = resolve(raws, data).candidates
    assert (candidate.benchmark_id, candidate.score, candidate.scaffold_id) == (
        "terminal-bench-4-1",
        62.1,
        "unspecified",
    )
    assert candidate.reported_by == "self"
    assert (
        candidate.source_type == "model-card"
    )  # from the source's kind, not always "blog"
    assert str(candidate.date_reported) == "2026-11-17"
    assert candidate.source_quote.startswith("Astra scores 62.1%")
    assert len(invalid) == 1 and invalid[0].startswith("unverified")
    assert held == {("benchmark", "Mystery-Bench"): 1}


def test_unconfirmed_date_takes_the_date_data_holds_for_the_page(tmp_path, monkeypatch):
    """D21 (Q3): a page date the model can't quote falls back to data/'s date."""
    answer = {"published": "2026-11-17", "published_quote": "not on the page"}
    answer["rows"] = [row()]
    monkeypatch.setattr(llm_extract, "cached_extract", lambda *a: answer)
    data, source = launch_world()

    def date_of(data):
        raws, _, _ = llm_extract.parse(
            PAGE.encode(), source, "2026-11-25", data, "claude", tmp_path
        )
        return str(resolve(raws, data).candidates[0].date_reported)

    assert date_of(data) == "2026-11-25"  # nothing known: the fetch date
    [known] = resolve(
        llm_extract.parse(
            PAGE.encode(), source, "2026-11-25", data, "claude", tmp_path
        )[0],
        data,
    ).candidates
    old = known.model_copy(
        update={"date_reported": known.date_reported.replace(year=2025)}
    )
    other = old.model_copy(
        update={
            "source_url": "https://example.org/other",
            "date_reported": known.date_reported,
        }
    )
    assert date_of(data | {"results": [old, other]}) == "2025-11-25"


def test_pass_at_1_with_k_is_kept_as_plain_pass_at_1(tmp_path, monkeypatch):
    """A row read as metric pass@1 with k=1 (Opus 4.5 card, CyberGym) used to fail
    validation ("k: only allowed with pass@k, ..."); k belongs only to the k-metrics."""
    answer = {"published": "2026-11-17", "published_quote": "Launch"}
    answer["rows"] = [row(metric="pass@1", k=1), row(metric="pass@k", k=5)]
    monkeypatch.setattr(llm_extract, "cached_extract", lambda *a: answer)
    data, source = launch_world()
    raws, _, invalid = llm_extract.parse(
        PAGE.encode(), source, "2026-11-25", data, "claude", tmp_path
    )
    got = sorted((c.metric, c.k) for c in resolve(raws, data).candidates)
    assert got == [("pass@1", None), ("pass@k", 5)]
    assert not invalid
