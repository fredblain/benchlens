"""`landscape reference` (P9.3): docs/data-model.md, generated from the pydantic
schema so it cannot drift; tests/test_reference.py compares the two."""

import types
from inspect import getdoc
from typing import Annotated, Literal, Union, get_args, get_origin

from landscape import schema as s

# (entity, the file it lives in, or the entity it is nested in; the checks across entries)
ENTITIES = [
    (s.Family, "data/families.yaml", None),
    (s.Benchmark, "data/benchmarks.yaml", None),
    (s.Explainer, "inside Benchmark", None),
    (s.Model, "data/models.yaml", None),
    (s.LocalRuntime, "inside Model", None),
    (s.Architecture, "inside Model", None),
    (s.Scaffold, "data/scaffolds.yaml", None),
    (s.AccessOption, "data/access.yaml", None),
    (s.Price, "inside AccessOption", None),
    (s.Result, "data/results.jsonl (one JSON object per line)", s._check_results),
    (s.Source, "sources.yaml", None),
    (s.Watchlist, "data/watchlist.yaml", s._check_watchlist),
    (s.Preset, "inside Watchlist", None),
    (s.GlossaryEntry, "data/glossary.yaml", s._load_glossary),
    (s.ChangelogEntry, "data/changelog.yaml", s._load_changelog),
]
NAMES = {cls for cls, _, _ in ENTITIES}
ID_PATTERN = get_args(s.Id)[1].metadata[0].pattern
LIMITS = {"ge": "≥ {}", "gt": "> {}", "le": "≤ {}", "lt": "< {}"} | {
    "min_length": "length ≥ {}",
    "max_length": "length ≤ {}",
    "pattern": "pattern `{}`",
}


def _type(t) -> str:
    if t == s.Id:
        return "id"
    origin, args = get_origin(t), get_args(t)
    if origin is Annotated:
        return _type(args[0])
    if origin is Literal:
        return " / ".join(f"`{a}`" for a in args)
    if origin in (Union, types.UnionType):
        return " / ".join(_type(a) for a in args if a is not type(None))
    if origin is list:
        return f"list of {_type(args[0])}"
    if origin is dict:
        return f"map of {_type(args[0])} to {_type(args[1])}"
    if t in NAMES:
        return f"[{t.__name__}](#{t.__name__.lower()})"
    return {"str": "text", "HttpUrl": "URL"}.get(t.__name__, t.__name__)


def _limits(field) -> str:
    found = []
    for m in field.metadata:
        for name, text in LIMITS.items():
            if (value := getattr(m, name, None)) is not None:
                found.append(text.format(value))
    return ", ".join(found)


def _default(field) -> str:
    if field.is_required():
        return "required"
    value = field.get_default(call_default_factory=True)
    if value is None or value in ([], {}, "") or isinstance(value, s.Strict):
        return "empty"
    return f"`{str(value).lower() if isinstance(value, bool) else value}`"


def _row(*cells: str) -> str:
    return "| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |"


def render() -> str:
    out = [
        "# Data model",
        "",
        "<!-- Generated from landscape/schema.py by `uv run landscape reference`. Do not edit. -->",
        "",
        "Every entity the pipeline reads, with its fields. Unknown fields are rejected. An `id` is",
        "lowercase letters, digits, dots and hyphens. `uv run landscape validate` applies these rules.",
    ]
    for cls, where, check in ENTITIES:
        out += ["", f"## {cls.__name__}", "", f"In: {where}."]
        # the class's own docstring only, never an inherited one
        if cls.__doc__:
            out += ["", getdoc(cls)]
        out += ["", _row("Field", "Type", "Default", "Limits", "Meaning")]
        out.append(_row(*["---"] * 5))
        for name, f in cls.model_fields.items():
            kind = f.annotation
            limits = _limits(f)
            if limits == f"pattern `{ID_PATTERN}`":
                kind, limits = s.Id, ""
            out.append(
                _row(f"`{name}`", _type(kind), _default(f), limits, f.description or "")
            )
        decorators = cls.__pydantic_decorators__
        rules = [
            getdoc(getattr(cls, name))
            for name in [*decorators.field_validators, *decorators.model_validators]
        ]
        if check:
            rules.append(getdoc(check))
        if cls in s.FILES.values():
            rules.append("Ids are unique within the file.")
        if rules:
            out += ["", "Rules:", ""] + [f"- {r}" for r in rules]
    out += ["", "## Across files", "", getdoc(s._check_refs)]
    return "\n".join(out) + "\n"
