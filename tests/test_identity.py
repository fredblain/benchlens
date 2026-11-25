import pytest
from test_schema import SAMPLE, write

from landscape.identity import Resolver, UnknownName, normalise
from landscape.schema import Model, load_and_validate

OPUS = Model(
    id="claude-opus-5-5",
    name="Claude Opus 5.5",
    provider="anthropic",
    open_weights=False,
    aliases=["Opus 5.5"],
)


@pytest.mark.parametrize("spelling", ["Opus 5.5", "claude-opus-5-5", "Claude Opus 5.5"])
def test_three_spellings_resolve_to_one_id(spelling):
    assert Resolver("model", [OPUS]).resolve(spelling) == "claude-opus-5-5"


def test_normalise_keeps_version_digits_apart():
    assert normalise("GPT 5.1") == "gpt-5-1" != normalise("GPT 51")


def test_unknown_name_raises():
    with pytest.raises(UnknownName, match="unknown model 'Opus 6'"):
        Resolver("model", [OPUS]).resolve("Opus 6")


def test_shared_alias_fails_validate(tmp_path):
    other = {**SAMPLE["models"][0], "aliases": ["Example Model"]}
    twin = {**other, "id": "example-model-2", "name": "Twin"}
    data = {**SAMPLE, "models": [other, twin]}
    errors = load_and_validate(write(tmp_path, data))[1]
    assert errors == [
        (
            "models.yaml: entry example-model-2: aliases: "
            "'example-model' also matches example-model"
        )
    ]


def test_unicode_dashes_match():
    assert (
        normalise("GPT\u20116.2 Astra") == normalise("GPT-6.2 Astra") == "gpt-6-2-astra"
    )
