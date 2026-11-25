"""The memory estimate (D20) and the facts that feed it."""

import shutil
from pathlib import Path

import pytest

from landscape.accept import accept, parse_ticks, select
from landscape.diff import build_report
from landscape.memory import bits_key, estimate, kv_cache_gb
from landscape.parse.pricing import convert
from landscape.schema import Architecture, Model, load_and_validate


def model(**kw):
    base = {"id": "m", "name": "M", "provider": "x", "open_weights": True}
    return Model.model_validate({**base, **kw})


def test_dense_model_weights_kv_and_overhead():
    m = model(
        params_total=14, architecture={"layers": 48, "kv_heads": 8, "head_dim": 128}
    )
    e = estimate(m, "4-bit", 32_000)
    assert e.kind == "estimate"
    assert e.weights == pytest.approx(7.875)  # 14 B x 4.5 bits / 8
    assert e.kv == pytest.approx(6.291456)  # 2 x 48 x 8 x 128 x 32000 x 2 bytes
    assert e.gb == 15.6  # (7.875 + 6.29) x 1.1


def test_latent_attention_uses_the_compressed_cache():
    arch = Architecture(layers=61, kv_lora_rank=512, rope_dim=64)
    assert kv_cache_gb(arch, 1000) == pytest.approx(61 * 576 * 1000 * 2 / 1e9)


def test_stated_memory_wins_and_missing_architecture_is_a_lower_bound():
    stated = model(params_total=14, memory_gb={"4-bit": 9.0})
    assert estimate(stated, "4-bit", 32_000).kind == "stated"
    bare = model(params_total=70)
    e = estimate(bare, "4-bit", 32_000)
    assert (e.kind, e.gb) == ("lower-bound", 39.4)
    assert estimate(model(), "4-bit", 32_000) is None


def test_quantisation_names():
    assert bits_key("Q4_K_M") == "4-bit"
    assert bits_key("int8") == "8-bit"
    assert bits_key("bf16") == "16-bit"
    assert bits_key("671b") is None  # a size tag, not a quantisation
    assert convert("layers", "61", None) == 61
    assert convert("layers", "6.5", None) is None


def fact(field, value, quantisation=None):
    return {
        "model_id": "deepseek-r1",
        "type": "local",
        "offering": None,
        "field": field,
        "value": value,
        "quantisation": quantisation,
        "source_quote": str(value),
        "source_id": "x",
        "source_url": "https://huggingface.co/deepseek-ai/DeepSeek-R1",
        "date_fetched": "2026-11-26",
    }


def test_architecture_and_memory_facts_reach_models_yaml(tmp_path):
    data_dir = tmp_path / "data"
    shutil.copytree("data", data_dir)
    data = load_and_validate(data_dir)[0]
    facts = [
        fact("layers", 61),
        fact("memory_gb", 420.0, "Q4_K_M"),
        fact("memory_gb", 9.9, "671b"),  # quantisation not named: no line
    ]
    report, _ = build_report(data, {}, facts, [], Path("x"), "2026-11-26")
    assert "deepseek-r1 architecture.layers — → 61" in report
    assert "deepseek-r1 memory_gb.4-bit — → 420" in report
    assert "9.9" not in report
    ticked = report.replace("- [ ]", "- [x]")
    accept(data_dir, select(data, {}, facts, parse_ticks(ticked), set()))
    r1 = next(
        m for m in load_and_validate(data_dir)[0]["models"] if m.id == "deepseek-r1"
    )
    assert r1.architecture.layers == 61
    assert r1.memory_gb == {"4-bit": 420}
