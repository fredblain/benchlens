"""P6.6: held names become reviewed entities, all or nothing."""

import shutil
from pathlib import Path

import pytest
import yaml

from landscape.admit import AdmitError, apply, draft, key
from landscape.schema import load_and_validate

DATA = load_and_validate(Path("data"), Path("sources.yaml"))[0]


def held(name, kind="model", rows=1, source="board"):
    return {"kind": kind, "name": name, "source": source, "rows": rows}


def test_grouping_keeps_snapshots_and_sizes_apart():
    assert key("https://huggingface.co/Acme/Acme-Coder-30B-A3B-Instruct") == key(
        "Acme-Coder-30B-A3B-Instruct"
    )
    assert key("acme-chat-20240620") != key("acme-chat-20241022")
    assert key("Acme-Coder-30B-A3B-Instruct") != key("Acme-Coder-480B-A35B-Instruct")
    entries, never = draft(
        DATA,
        [
            held("Acme-Coder-30B-A3B-Instruct", rows=2),
            held(
                "https://huggingface.co/Acme/Acme-Coder-30B-A3B-Instruct", source="b2"
            ),
            held("acme-chat-20240620"),
            held("acme-chat-20241022", rows=5),
            held("Undisclosed", rows=24),
            held("acme-5 (low verbosity/effort)"),
            held("Claude Opus 4.6"),  # already admitted: never proposed again
            held("Acme Agent", kind="scaffold", rows=3),
            held("Mystery-Bench", kind="benchmark"),
        ],
    )
    ids = [e["id"] for e in entries]
    assert ids[0] == "acme-chat-20241022"  # most rows first
    qwen = next(e for e in entries if e["id"].startswith("acme-coder"))
    assert qwen["rows"] == 3 and len(qwen["aliases"]) == 2
    assert qwen["sources"] == ["b2", "board"]
    assert "acme-chat-20240620" in ids
    assert not any("opus-4-6" in i for i in ids)
    assert not any("mystery" in i for i in ids)
    assert len(never) == 1 and "Undisclosed" in never[0]
    gpt = next(e for e in entries if e["id"].startswith("acme-5"))
    assert (
        gpt["note"].startswith("ambiguous")
        and gpt["id"] == "acme-5-low-verbosity-effort"
    )
    aide = next(e for e in entries if e["kind"] == "scaffold")
    assert aide["open_source"] is None and "docs_url" in aide
    assert all(e["approve"] is False for e in entries)
    assert draft(DATA, [held("x", rows=1)], min_rows=2)[0] == []


def entry(**kw):
    base = {
        "kind": "model",
        "approve": True,
        "id": "acme-coder-30b-a3b-instruct",
        "name": "Acme-Coder-30B-A3B-Instruct",
        "provider": "Acme",
        "open_weights": True,
        "aliases": ["Acme-Coder-30B-A3B-Instruct"],
        "evidence_url": "https://huggingface.co/Acme/Acme-Coder-30B-A3B-Instruct",
        "rows": 3,
        "note": "",
    }
    return {**base, **kw}


@pytest.fixture
def data_dir(tmp_path):
    d = tmp_path / "data"
    shutil.copytree("data", d)
    return d


def test_apply_merges_only_approved_entries(data_dir):
    scaffold = {
        "kind": "scaffold",
        "approve": True,
        "id": "acme-agent",
        "name": "Acme Agent",
        "vendor": "Weco AI",
        "open_source": True,
        "docs_url": "https://github.com/WecoAI/aideml",
        "aliases": ["Acme Agent"],
        "evidence_url": "https://github.com/WecoAI/aideml",
    }
    new = apply(data_dir, [entry(), entry(id="other", approve=False), scaffold])
    assert set(new) == {"models.yaml", "scaffolds.yaml"}
    data, errors = load_and_validate(data_dir)
    assert errors == []
    model = next(m for m in data["models"] if m.id == "acme-coder-30b-a3b-instruct")
    assert model.open_weights and model.provider == "Acme"
    assert not any(m.id == "other" for m in data["models"])
    assert "evidence_url" not in (data_dir / "models.yaml").read_text()


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"evidence_url": ""}, "evidence_url"),
        ({"open_weights": None}, "open_weights"),
        ({"provider": ""}, "provider"),
        ({"id": "claude-opus-4-6"}, "exists"),
        ({"aliases": ["Claude Opus 4.6"]}, "would not validate"),  # alias collision
    ],
)
def test_apply_is_all_or_nothing(data_dir, change, message):
    before = {p.name: p.read_text() for p in data_dir.iterdir()}
    with pytest.raises(AdmitError, match=message):
        apply(
            data_dir, [entry(id="fine", name="Fine", aliases=["fine"]), entry(**change)]
        )
    assert {p.name: p.read_text() for p in data_dir.iterdir()} == before


def test_dry_run_writes_nothing(data_dir):
    before = (data_dir / "models.yaml").read_text()
    assert "models.yaml" in apply(data_dir, [entry()], dry_run=True)
    assert (data_dir / "models.yaml").read_text() == before
    assert yaml.safe_load(before)  # still the original file
