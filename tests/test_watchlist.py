from test_schema import SAMPLE, write

from landscape.schema import load_and_validate

MODEL = SAMPLE["models"][0]
FIVE = [
    {**MODEL, "id": f"model-{n}", "name": f"Model {n}", "aliases": [f"M{n} alias"]}
    for n in range(1, 6)
]
IDS = [m["id"] for m in FIVE]


def errors_for(tmp_path, watchlist):
    data = {**SAMPLE, "models": [*SAMPLE["models"], *FIVE], "watchlist": watchlist}
    return load_and_validate(write(tmp_path, data))[1]


def watchlist(models=IDS, preset_models=IDS):
    return {
        "models": models,
        "presets": {"main": {"models": preset_models}},
        "default_preset": "main",
    }


def test_five_models_validate(tmp_path):
    assert errors_for(tmp_path, watchlist()) == []


def test_unknown_id_fails(tmp_path):
    errors = errors_for(tmp_path, watchlist(models=[*IDS, "nope"]))
    assert errors == ["watchlist.yaml: models: unknown model 'nope'"]


def test_alias_fails_with_canonical_hint(tmp_path):
    errors = errors_for(
        tmp_path, watchlist(models=["M1 alias", *IDS[1:]], preset_models=IDS[1:])
    )
    assert errors == [
        "watchlist.yaml: models: use canonical id 'model-1' (not 'M1 alias')"
    ]


def test_preset_model_outside_watchlist_fails(tmp_path):
    errors = errors_for(tmp_path, watchlist(models=IDS[:4]))
    assert errors == [
        "watchlist.yaml: presets.main.models: 'model-5' is not in the watchlist"
    ]
