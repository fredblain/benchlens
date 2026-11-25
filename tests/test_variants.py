import pytest
from pydantic import ValidationError
from test_schema import RESULT, SAMPLE, write

from landscape.schema import Model, load_and_validate, results_for

BASE = SAMPLE["models"][0]


def variant(id="example-model-q4", base="example-model", **extra):
    return {
        **BASE,
        "id": id,
        "name": id,
        "aliases": [],
        "base_model": base,
        "variant": "quantised",
        **extra,
    }


def errors_for(tmp_path, models):
    return load_and_validate(write(tmp_path, {**SAMPLE, "models": models}))[1]


def test_valid_variant_has_no_scores_of_its_own(tmp_path):
    q4 = variant(quantisation="q4_k_m")
    data, errors = load_and_validate(
        write(tmp_path, {**SAMPLE, "models": [BASE, q4], "results": [RESULT]})
    )
    assert errors == []
    assert len(results_for("example-model", data["results"])) == 1
    assert results_for("example-model-q4", data["results"]) == []


def test_unknown_base_fails(tmp_path):
    assert errors_for(tmp_path, [BASE, variant(base="nope")]) == [
        "models.yaml: entry example-model-q4: base_model: unknown model 'nope'"
    ]


def test_own_base_fails(tmp_path):
    assert errors_for(tmp_path, [BASE, variant(base="example-model-q4")]) == [
        "models.yaml: entry example-model-q4: base_model: a model cannot be its own base"
    ]


def test_cycle_fails(tmp_path):
    a = variant(id="model-a", base="model-b")
    b = variant(id="model-b", base="model-a")
    errors = errors_for(tmp_path, [BASE, a, b])
    assert "models.yaml: entry model-a: base_model: cycle through 'model-a'" in errors


@pytest.mark.parametrize(
    ("fields", "message"),
    [
        (
            {"base_model": "example-model"},
            "base_model and variant must be set together",
        ),
        ({"quantisation": "q4_k_m"}, "quantisation: only allowed on a variant"),
    ],
)
def test_field_pairing(fields, message):
    with pytest.raises(ValidationError, match=message):
        Model.model_validate({**BASE, **fields})
