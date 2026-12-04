"""P9.3: the generated data model matches the schema; every decision links to code."""

import re
from pathlib import Path

from landscape import reference, schema

ROOT = Path(__file__).parent.parent
DECISION = re.compile(r"^\| (D\d+[a-z]?) \|(.*)$", re.MULTILINE)
LINK = re.compile(r"`([^`]+?)::([^`]+)`")


def test_data_model_matches_the_schema():
    written = (ROOT / "docs/data-model.md").read_text(encoding="utf-8")
    assert written == reference.render(), "run `uv run landscape reference`"


def test_every_schema_model_is_documented():
    found = {
        c
        for c in vars(schema).values()
        if isinstance(c, type) and issubclass(c, schema.Strict)
    }
    assert found - {schema.Strict, schema.Entity} == {c for c, *_ in reference.ENTITIES}


def test_every_field_is_described():
    missing = [
        f"{cls.__name__}.{name}"
        for cls, _, _ in reference.ENTITIES
        for name, field in cls.model_fields.items()
        if not field.description
    ]
    assert not missing


def test_every_decision_links_to_its_code():
    decided = dict(DECISION.findall((ROOT / "docs/decisions.md").read_text("utf-8")))
    mapped = dict(DECISION.findall((ROOT / "docs/architecture.md").read_text("utf-8")))
    assert set(mapped) == set(decided)
    for decision, row in mapped.items():
        links = LINK.findall(row)
        assert links or "page only" in row or "not in code" in row, decision
        for path, text in links:
            assert text in (ROOT / path).read_text("utf-8"), (
                f"{decision}: {path}: {text}"
            )
