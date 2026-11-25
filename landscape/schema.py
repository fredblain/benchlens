"""Curated entities (D3a, D3b, D3c, D13, D14 fields) and the checks behind `landscape validate`."""

from datetime import date
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, ValidationError

Id = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9.-]*$")]
Metric = Literal["resolve_rate", "pass@1", "pass@k", "mean@k"]


class Strict(BaseModel):
    # A misspelt field must fail, not be silently dropped.
    model_config = ConfigDict(extra="forbid", protected_namespaces=())


class Entity(Strict):
    id: Id


class Family(Entity):
    name: str
    description: str
    axis_order: int
    on_radar: bool = True


class Benchmark(Entity):
    name: str
    family: Id
    version: str
    task_count: int | None = Field(default=None, ge=1)
    languages: list[str] = []
    grading: Literal["tests", "rubric", "llm-judge"]
    status: Literal["active", "saturating", "archived"]
    successor_of: Id | None = None
    homepage: HttpUrl
    explainer: str = ""
    suite: str | None = None
    tags: list[str] = []
    lineage: str
    primary_metric: Metric


class LocalRuntime(Strict):
    ollama: str | None = None
    huggingface: str | None = None


class Model(Entity):
    name: str
    provider: str
    open_weights: bool
    release_date: date | None = None
    aliases: list[str] = []
    params_total: float | None = Field(default=None, gt=0)  # billions
    params_active: float | None = Field(default=None, gt=0)  # billions
    licence: str | None = None
    licence_type: Literal["permissive", "restricted", "proprietary"] | None = None
    download_size_gb: dict[str, float] = {}  # quantisation -> GB
    local_runtime: LocalRuntime | None = None
    context_length: int | None = Field(default=None, gt=0)


class Scaffold(Entity):
    name: str
    vendor: str | None = None
    open_source: bool
    aliases: list[str] = []


class Price(Strict):
    per_mtok_in: float | None = Field(default=None, ge=0)
    per_mtok_out: float | None = Field(default=None, ge=0)
    per_month: float | None = Field(default=None, ge=0)


class AccessOption(Entity):
    model_id: Id
    scaffold_id: Id | None = None
    type: Literal["local", "api", "subscription"]
    provider: str
    price: Price = Price()
    usage_limits: str | None = None
    data_region: str | None = None  # as stated by the provider
    data_policy_url: HttpUrl | None = None
    docs_url: HttpUrl
    setup_url: HttpUrl | None = None
    as_of: date
    source_url: HttpUrl


FILES = {
    "families": Family,
    "benchmarks": Benchmark,
    "models": Model,
    "scaffolds": Scaffold,
    "access": AccessOption,
}


def _load(path: Path, cls: type[Entity], errors: list[str]) -> list[Entity]:
    if not path.exists():
        errors.append(f"{path.name}: missing")
        return []
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    except yaml.YAMLError as e:
        errors.append(f"{path.name}: not valid YAML: {e}")
        return []
    if not isinstance(raw, list):
        errors.append(f"{path.name}: expected a list of entries")
        return []
    items, seen = [], set()
    for n, entry in enumerate(raw, 1):
        label = (
            entry.get("id") if isinstance(entry, dict) and entry.get("id") else f"#{n}"
        )
        try:
            item = cls.model_validate(entry)
        except ValidationError as e:
            for err in e.errors():
                field = ".".join(str(p) for p in err["loc"]) or "-"
                errors.append(f"{path.name}: entry {label}: {field}: {err['msg']}")
            continue
        if item.id in seen:
            errors.append(f"{path.name}: entry {item.id}: id: duplicate id")
        seen.add(item.id)
        items.append(item)
    return items


def _check_refs(data: dict[str, list], errors: list[str]) -> None:
    def ids(key: str) -> set[str]:
        return {e.id for e in data[key]}

    families, benchmarks, models, scaffolds = (
        ids("families"),
        ids("benchmarks"),
        ids("models"),
        ids("scaffolds"),
    )
    orders = [f.axis_order for f in data["families"]]
    for f in data["families"]:
        if orders.count(f.axis_order) > 1:
            errors.append(
                f"families.yaml: entry {f.id}: axis_order: {f.axis_order} is used twice"
            )
    for b in data["benchmarks"]:
        if b.family not in families:
            errors.append(
                f"benchmarks.yaml: entry {b.id}: family: unknown family '{b.family}'"
            )
        if b.successor_of and b.successor_of not in benchmarks:
            errors.append(
                f"benchmarks.yaml: entry {b.id}: successor_of: "
                f"unknown benchmark '{b.successor_of}'"
            )
    for a in data["access"]:
        if a.model_id not in models:
            errors.append(
                f"access.yaml: entry {a.id}: model_id: unknown model '{a.model_id}'"
            )
        if a.scaffold_id and a.scaffold_id not in scaffolds:
            errors.append(
                f"access.yaml: entry {a.id}: scaffold_id: "
                f"unknown scaffold '{a.scaffold_id}'"
            )


def load_and_validate(data_dir: Path) -> tuple[dict[str, list], list[str]]:
    """Load every curated file in data_dir; return the entities and readable errors."""
    errors: list[str] = []
    data = {
        key: _load(data_dir / f"{key}.yaml", cls, errors) for key, cls in FILES.items()
    }
    _check_refs(data, errors)
    return data, errors
