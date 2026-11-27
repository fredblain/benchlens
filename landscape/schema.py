"""Curated entities, result rows (D1, D2, D4) and the checks behind `landscape validate`."""

import json
import re
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    ValidationError,
    field_validator,
    model_validator,
)

from landscape.identity import Resolver, UnknownName, index_errors

Id = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9.-]*$")]
Metric = Literal[
    "resolve_rate",
    "pass@1",
    "pass@k",
    "mean@k",
    "worst@k",
    "pass^k",
    "medal_rate",  # MLE-bench "Any Medal %"
    "test_pass_rate",  # share of unit tests passed (Commit0)
]
K_METRICS = ("pass@k", "mean@k", "worst@k", "pass^k")
Quality = Literal["reliability", "code_quality", "integrity", "efficiency"]  # D3f


class Strict(BaseModel):
    # A misspelt field must fail, not be silently dropped.
    model_config = ConfigDict(extra="forbid", protected_namespaces=())


class Entity(Strict):
    id: Id


class Family(Entity):
    name: str
    description: str
    why: str = Field(min_length=1)  # P7.6: why it is a separate kind of task
    axis_order: int
    on_radar: bool = True


class Explainer(Strict):
    """Plain-words explainer for one benchmark (P7.1), checked against its sources."""

    summary: str = Field(min_length=1)  # what the agent must do, how it's graded
    example: str = Field(min_length=1)  # one task, in plain words
    score_means: str = Field(min_length=1)  # what a score of X% means
    caveats: list[str] = Field(min_length=1, max_length=3)
    sources: list[HttpUrl] = Field(min_length=1)  # every statement is on one of these
    checked: date


class Benchmark(Entity):
    name: str
    family: Id
    version: str
    task_count: int | None = Field(default=None, ge=1)
    languages: list[str] = []
    grading: Literal["tests", "rubric", "llm-judge", "competition-metric"]
    status: Literal["active", "saturating", "archived"]
    successor_of: Id | None = None
    homepage: HttpUrl
    explainer: Explainer | None = None  # P7.1; required for active benchmarks
    suite: str | None = None
    tags: list[str] = []
    lineage: str
    primary_metric: Metric
    aliases: list[str] = []  # spellings sources use, incl. version (P3.2)
    # D3e: how the benchmark is built; tags and filters, never families
    contamination_resistant: bool
    horizon: Literal["single-step", "multi-step", "long-horizon"]
    interaction: Literal["autonomous", "simulated-user"]
    # D3f: which reported metrics measure which quality
    quality_metrics: dict[Metric, Quality] = {}


class LocalRuntime(Strict):
    ollama: str | None = None
    huggingface: str | None = None


class Architecture(Strict):
    """Numbers from the model's config, for the KV-cache part of the memory estimate (D20)."""

    layers: int | None = Field(default=None, gt=0)
    kv_heads: int | None = Field(default=None, gt=0)
    head_dim: int | None = Field(default=None, gt=0)
    kv_lora_rank: int | None = Field(default=None, gt=0)  # latent attention (MLA)
    rope_dim: int | None = Field(default=None, gt=0)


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
    # D20: memory a source states, per quantisation ("4-bit", "8-bit", "16-bit")
    memory_gb: dict[Literal["4-bit", "8-bit", "16-bit"], float] = {}
    architecture: Architecture | None = None
    # D16: distilled / quantised / fine-tuned versions are separate models
    base_model: Id | None = None
    variant: Literal["distilled", "quantised", "fine-tuned"] | None = None
    quantisation: str | None = None

    @model_validator(mode="after")
    def _variant_fields(self):
        if (self.base_model is None) != (self.variant is None):
            raise ValueError("variant: base_model and variant must be set together")
        if self.quantisation and self.variant is None:
            raise ValueError("quantisation: only allowed on a variant")
        return self


class Scaffold(Entity):
    name: str
    vendor: str | None = None
    open_source: bool
    aliases: list[str] = []
    docs_url: HttpUrl | None = None  # official docs or repo (D15)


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


class Result(Strict):
    """One score for one system (model + effort + scaffold, D1) on one benchmark."""

    benchmark_id: Id
    benchmark_version: str
    split: str | None = None
    model_id: Id
    effort: str | None = None
    scaffold_id: Id
    metric: Metric
    k: int | None = Field(default=None, ge=1)
    score: float = Field(ge=0, le=100)  # percent
    ci_low: float | None = Field(default=None, ge=0, le=100)
    ci_high: float | None = Field(default=None, ge=0, le=100)
    n_trials: int | None = Field(default=None, ge=1)
    cost_per_task: float | None = Field(default=None, ge=0)  # USD
    time_per_task: float | None = Field(default=None, ge=0)  # seconds
    # D14 (P5.7): token use per task, so API $/task can be estimated as tokens x price
    tokens_in_per_task: float | None = Field(default=None, ge=0)
    tokens_out_per_task: float | None = Field(default=None, ge=0)
    reported_by: Literal["self", "independent", "maintainer"]  # D2
    source_url: HttpUrl
    source_type: Literal["leaderboard", "aggregator", "model-card", "paper", "blog"]
    date_reported: date  # D4
    date_fetched: date
    source_quote: str | None = None  # exact sentence or cell, for extracted rows (P3.2)
    # P7c.2: where in the source the number was read: the quoted sentence for extracted rows,
    # the board record or table row for parsed ones; required for every row in data/
    locator: str | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def _consistent(self):
        needs_k = self.metric in K_METRICS
        if needs_k and self.k is None:
            raise ValueError(f"k: {self.metric} needs k")
        if not needs_k and self.k is not None:
            raise ValueError(f"k: only allowed with {', '.join(K_METRICS)}")
        if self.ci_low is not None and self.ci_low > self.score:
            raise ValueError(f"ci_low: {self.ci_low} is above score {self.score}")
        if self.ci_high is not None and self.ci_high < self.score:
            raise ValueError(f"ci_high: {self.ci_high} is below score {self.score}")
        if self.date_fetched < self.date_reported:
            raise ValueError("date_fetched: earlier than date_reported")
        return self

    def key(self) -> tuple:
        """Identity of a row; D4 makes a new date a new row, never an overwrite."""
        return (
            self.benchmark_id,
            self.benchmark_version,
            self.split,
            self.model_id,
            self.effort,
            self.scaffold_id,
            self.metric,
            self.k,
            str(self.source_url),
            self.date_reported,
        )


class Source(Entity):
    """A place results come from (P2.1); fetchers are driven by this registry."""

    name: str
    url: HttpUrl
    homepage: HttpUrl | None = None
    kind: Literal["leaderboard", "aggregator", "model-card", "paper", "feed", "pricing"]
    method: Literal[
        "hf-dataset", "json-api", "github", "html", "llm-extract", "rss", "download"
    ]
    benchmarks: list[Id]
    trust: Literal["primary", "aggregator", "self-reported"]  # D2
    enabled: bool = True
    # P7c.1 (Fred): False for a source whose terms do not allow reusing its numbers; it is
    # linked from the page (sources, benchmark cards) but never fetched or parsed for scores
    numbers: bool = True
    notes: str = ""
    # Regexes blanked out before hashing only (e.g. render timestamps), so a page
    # that differs only in those parts counts as unchanged (P2.5). Snapshots keep
    # the content exactly as downloaded.
    volatile: list[str] = []
    # "text" hashes only the visible text of an HTML page (scripts, styles and tags
    # removed), for pages whose scripts change on every request (P2.7).
    hash_on: Literal["raw", "text"] = "raw"
    # Feeds only (P2.6): keep items whose title, summary or categories match
    # (case-insensitive; categories appear as "category:<name>").
    match: str | None = None

    @field_validator("volatile", "match")
    @classmethod
    def _valid_regexes(cls, value):
        for pattern in [value] if isinstance(value, str) else value or []:
            try:
                re.compile(pattern)
            except re.error as e:
                raise ValueError(f"not a valid regex {pattern!r}: {e}") from None
        return value


def load_sources(path: Path) -> tuple[list[Source], list[str]]:
    """Just the registry, without needing data/ to be valid (used by fetch)."""
    errors: list[str] = []
    return _load(path, Source, errors), errors


def results_for(model_id: str, results: list) -> list:
    """Only this model's own rows, never its base's or its variants' (D16)."""
    return [r for r in results if r.model_id == model_id]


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
    for b in data["benchmarks"]:  # P7.1: every active benchmark is explained
        if b.status == "active" and b.explainer is None:
            errors.append(f"benchmarks.yaml: entry {b.id}: explainer: missing (P7.1)")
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
    by_id = {m.id: m for m in data["models"]}
    for m in data["models"]:
        if m.base_model is None:
            continue
        where = f"models.yaml: entry {m.id}: base_model:"
        if m.base_model == m.id:
            errors.append(f"{where} a model cannot be its own base")
            continue
        if m.base_model not in by_id:
            errors.append(f"{where} unknown model '{m.base_model}'")
            continue
        node, seen = m, set()
        while node.base_model in by_id and node.id not in seen:
            seen.add(node.id)
            node = by_id[node.base_model]
        if node.id in seen:
            errors.append(f"{where} cycle through '{node.id}'")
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


def _load_results(path: Path, errors: list[str]) -> list[tuple[int, Result]]:
    if not path.exists():
        errors.append(f"{path.name}: missing")
        return []
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            raw = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"{path.name}: line {n}: not valid JSON: {e.msg}")
            continue
        try:
            rows.append((n, Result.model_validate(raw)))
        except ValidationError as e:
            for err in e.errors():
                field = ".".join(str(p) for p in err["loc"]) or "-"
                errors.append(f"{path.name}: line {n}: {field}: {err['msg']}")
    return rows


def _check_results(
    rows: list[tuple[int, Result]], data: dict[str, list], errors: list[str]
) -> None:
    known = {
        key: {e.id for e in data[key]} for key in ("benchmarks", "models", "scaffolds")
    }
    first_line: dict[tuple, int] = {}
    for n, r in rows:
        for field, key, value in (
            ("benchmark_id", "benchmarks", r.benchmark_id),
            ("model_id", "models", r.model_id),
            ("scaffold_id", "scaffolds", r.scaffold_id),
        ):
            if value not in known[key]:
                errors.append(f"results.jsonl: line {n}: {field}: unknown '{value}'")
        if not r.locator:
            errors.append(
                f"results.jsonl: line {n}: locator: missing (where the number was read, P7c.2)"
            )
        if r.key() in first_line:
            errors.append(
                f"results.jsonl: line {n}: duplicate of line {first_line[r.key()]}"
            )
        first_line.setdefault(r.key(), n)


class Preset(Strict):
    description: str = ""
    models: list[str]  # plain str so an alias reaches the canonical-id hint
    scaffolds: list[str] = []


class Watchlist(Strict):
    """D11: the systems the page opens on, plus named presets."""

    models: list[str]
    scaffolds: list[str] = []  # empty = every scaffold variant of the models
    presets: dict[str, Preset]
    default_preset: str


class GlossaryEntry(Entity):
    """A term the pages link to (P7.3)."""

    term: str
    aliases: list[str] = []
    definition: str = Field(min_length=1)
    see_also: list[Id] = []
    sources: list[HttpUrl] = []


def _load_glossary(path: Path, errors: list[str]) -> list:
    """data/glossary.yaml; a missing file is an empty glossary."""
    if not path.exists():
        return []
    entries = _load(path, GlossaryEntry, errors)
    ids = {e.id for e in entries}
    spellings: dict[str, str] = {}
    for e in entries:
        for ref in e.see_also:
            if ref not in ids:
                errors.append(
                    f"{path.name}: entry {e.id}: see_also: unknown term '{ref}'"
                )
        for spelling in [e.term, *e.aliases]:
            key = spelling.lower()
            if key in spellings and spellings[key] != e.id:
                errors.append(
                    f"{path.name}: entry {e.id}: '{spelling}' is also used by {spellings[key]}"
                )
            spellings[key] = e.id
    return entries


class ChangelogEntry(Strict):
    """One dated line of the public changelog (P6.4). Neutral facts only (D12)."""

    date: date
    kind: Literal["results", "scores", "prices", "metadata", "added", "start"]
    text: str
    models: list[Id] = []
    benchmarks: list[Id] = []


def _load_changelog(path: Path, data: dict, errors: list[str]) -> list:
    """data/changelog.yaml, newest first; a missing file is an empty changelog."""
    if not path.exists():
        return []
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    except yaml.YAMLError as e:
        errors.append(f"{path.name}: not valid YAML: {e}")
        return []
    models = {m.id for m in data["models"]}
    benchmarks = {b.id for b in data["benchmarks"]}
    entries = []
    for i, item in enumerate(raw if isinstance(raw, list) else []):
        try:
            entry = ChangelogEntry.model_validate(item)
        except ValidationError as e:
            for err in e.errors():
                field = ".".join(str(p) for p in err["loc"]) or "-"
                errors.append(f"{path.name}: entry {i + 1}: {field}: {err['msg']}")
            continue
        for m in entry.models:
            if m not in models:
                errors.append(f"{path.name}: entry {i + 1}: unknown model '{m}'")
        for b in entry.benchmarks:
            if b not in benchmarks:
                errors.append(f"{path.name}: entry {i + 1}: unknown benchmark '{b}'")
        entries.append(entry)
    return entries


def _load_watchlist(path: Path, errors: list[str]) -> Watchlist | None:
    if not path.exists():
        errors.append(f"{path.name}: missing")
        return None
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return Watchlist.model_validate(raw)
    except yaml.YAMLError as e:
        errors.append(f"{path.name}: not valid YAML: {e}")
    except ValidationError as e:
        for err in e.errors():
            field = ".".join(str(p) for p in err["loc"]) or "-"
            errors.append(f"{path.name}: {field}: {err['msg']}")
    return None


def _check_watchlist(w: Watchlist, data: dict[str, list], errors: list[str]) -> None:
    kinds = {
        "model": (Resolver("model", data["models"]), {m.id for m in data["models"]}),
        "scaffold": (
            Resolver("scaffold", data["scaffolds"]),
            {s.id for s in data["scaffolds"]},
        ),
    }

    def check(where: str, kind: str, ids: list[str]) -> None:
        resolver, canonical = kinds[kind]
        for i in ids:
            if i in canonical:
                continue
            try:
                hint = resolver.resolve(i)
            except UnknownName:
                errors.append(f"watchlist.yaml: {where}: unknown {kind} '{i}'")
                continue
            errors.append(
                f"watchlist.yaml: {where}: use canonical id '{hint}' (not '{i}')"
            )

    check("models", "model", w.models)
    check("scaffolds", "scaffold", w.scaffolds)
    for name, p in w.presets.items():
        check(f"presets.{name}.models", "model", p.models)
        check(f"presets.{name}.scaffolds", "scaffold", p.scaffolds)
        for m in p.models:
            if m not in w.models:
                errors.append(
                    f"watchlist.yaml: presets.{name}.models: '{m}' is not in the watchlist"
                )
        for sc in p.scaffolds:
            if w.scaffolds and sc not in w.scaffolds:
                errors.append(
                    f"watchlist.yaml: presets.{name}.scaffolds: "
                    f"'{sc}' is not in the watchlist"
                )
    if w.default_preset not in w.presets:
        errors.append(
            f"watchlist.yaml: default_preset: no preset named '{w.default_preset}'"
        )


def load_and_validate(
    data_dir: Path, sources_path: Path | None = None
) -> tuple[dict, list[str]]:
    """Load every curated file in data_dir; return the entities and readable errors."""
    errors: list[str] = []
    data = {
        key: _load(data_dir / f"{key}.yaml", cls, errors) for key, cls in FILES.items()
    }
    errors += index_errors("models", data["models"])
    errors += index_errors("scaffolds", data["scaffolds"])
    rows = _load_results(data_dir / "results.jsonl", errors)
    data["results"] = [r for _, r in rows]
    _check_refs(data, errors)
    _check_results(rows, data, errors)
    data["watchlist"] = _load_watchlist(data_dir / "watchlist.yaml", errors)
    data["changelog"] = _load_changelog(data_dir / "changelog.yaml", data, errors)
    data["glossary"] = _load_glossary(data_dir / "glossary.yaml", errors)
    if data["watchlist"]:
        _check_watchlist(data["watchlist"], data, errors)
    if sources_path is not None:
        data["sources"] = _load(sources_path, Source, errors)
        benchmarks = {b.id for b in data["benchmarks"]}
        for src in data["sources"]:
            for b in src.benchmarks:
                if b not in benchmarks:
                    errors.append(
                        f"{sources_path.name}: entry {src.id}: benchmarks: "
                        f"unknown benchmark '{b}'"
                    )
    return data, errors
