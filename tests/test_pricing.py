from pathlib import Path

from landscape.parse import pricing
from landscape.parse.pricing import convert, is_metadata_source
from landscape.schema import load_and_validate

DATA = load_and_validate(Path("data"), Path("sources.yaml"))[0]
SOURCES = {s.id: s for s in DATA["sources"]}
PAGE = (
    b"<h2>Claude Opus 5.5</h2><table><tr><td>Input</td><td>$5 / MTok</td></tr>"
    b"<tr><td>Output</td><td>$25 / MTok</td></tr></table>"
    b"<p>Mystery Model: $1 / MTok</p>"
)


def test_metadata_sources():
    assert is_metadata_source(SOURCES["anthropic-pricing"])
    assert is_metadata_source(SOURCES["hf-deepseek-r1"])
    assert not is_metadata_source(SOURCES["openai-gpt-6-2-launch"])
    assert not is_metadata_source(SOURCES["swe-bench-leaderboards"])


def test_convert_to_our_units():
    assert convert("per_mtok_in", "0.00036", "per 1K tokens") == 0.36
    assert convert("per_mtok_out", "$25", "per 1M tokens") == 25
    assert convert("params_total", 684531386000, None) == 684.53
    assert convert("params_active", "37", "B") == 37
    assert convert("context_length", "128", "K") == 128000
    assert convert("context_length", "163,840", "tokens") == 163840
    assert convert("download_size_gb", "404", "GB") == 404
    assert convert("licence", " MIT ", None) == "MIT"
    assert convert("per_month", "n/a", None) is None


def test_parse_checks_quotes_and_skips_untracked(tmp_path, monkeypatch):
    def fact(**kw):
        base = {"model": "Claude Opus 5.5", "type": "api", "field": "per_mtok_in"}
        return {**base, **kw}

    answer = {
        "facts": [
            fact(value=5, unit="per 1M tokens", source_quote="Input $5 / MTok"),
            fact(field="per_mtok_out", value=25, source_quote="Output $25 / MTok"),
            fact(field="per_mtok_out", value=30, source_quote="Output $30 / MTok"),
            fact(model="Mystery Model", value=1, source_quote="Mystery Model: $1"),
        ]
    }
    seen = {}

    def fake(page, cache, engine, prompt, schema):
        seen["prompt"] = prompt
        return answer

    monkeypatch.setattr(pricing, "cached_extract", fake)
    facts, skipped, invalid = pricing.parse(
        PAGE, SOURCES["anthropic-pricing"], "2026-11-25", DATA, "claude", tmp_path
    )
    assert "Claude Opus 5.5" in seen["prompt"]  # only tracked models are asked for
    assert [(f["model_id"], f["field"], f["value"]) for f in facts] == [
        ("claude-opus-5-5", "per_mtok_in", 5),
        ("claude-opus-5-5", "per_mtok_out", 25),
    ]
    assert skipped == 1
    assert len(invalid) == 1 and invalid[0].startswith("unverified")
