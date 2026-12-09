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
    "criteria_pass_rate",  # mean share of a task's criteria passed (Co-Design Bench)
    "mean_task_score",  # mean task score, partial credit allowed (LiveBench)
]
K_METRICS = ("pass@k", "mean@k", "worst@k", "pass^k")
Quality = Literal["reliability", "code_quality", "integrity", "efficiency"]  # D3f


class Strict(BaseModel):
    # A misspelt field must fail, not be silently dropped.
    model_config = ConfigDict(extra="forbid", protected_namespaces=())


class Entity(Strict):
    id: Id = Field(
        description="Canonical id: lowercase letters, digits, dots and hyphens"
    )


class Family(Entity):
    name: str = Field(description="Display name")
    description: str = Field(description="The kind of task in this family (D3a)")
    why: str = Field(
        min_length=1, description="Why it is a separate kind of task (P7.6)"
    )
    axis_order: int = Field(description="Position of the radar axis; unique")
    on_radar: bool = Field(
        default=True, description="Whether the family is an axis on the radar"
    )


class Explainer(Strict):
    """Plain-words explainer for one benchmark (P7.1), checked against its sources."""

    summary: str = Field(
        min_length=1, description="What the agent must do and how it is graded"
    )
    example: str = Field(min_length=1, description="One task, in plain words")
    score_means: str = Field(min_length=1, description="What a score of X% means")
    caveats: list[str] = Field(
        min_length=1,
        max_length=3,
        description="What to keep in mind when reading a score",
    )
    sources: list[HttpUrl] = Field(
        min_length=1, description="Pages that every statement is on"
    )
    checked: date = Field(
        description="Date the statements were checked against the sources"
    )


class Benchmark(Entity):
    name: str = Field(description="Display name")
    family: Id = Field(description="The one family it belongs to (D3b)")
    version: str = Field(description="Version as results name it")
    task_count: int | None = Field(default=None, ge=1, description="Number of tasks")
    languages: list[str] = Field(
        default=[], description="Programming languages of the tasks"
    )
    grading: Literal["tests", "rubric", "llm-judge", "competition-metric"] = Field(
        description="How a task is judged"
    )
    status: Literal["active", "saturating", "archived"] = Field(
        description="Only active benchmarks count towards family scores (D3c)"
    )
    successor_of: Id | None = Field(
        default=None, description="The benchmark this one replaces"
    )
    homepage: HttpUrl = Field(description="The benchmark's own page")
    explainer: Explainer | None = Field(
        default=None,
        description="Plain-words explainer (P7.1); required for active benchmarks",
    )
    suite: str | None = Field(default=None, description="Suite it was split from (D3b)")
    tags: list[str] = Field(
        default=[], description="Secondary aspects, for filtering (D3b)"
    )
    lineage: str = Field(
        description="Shared by the versions of one benchmark; only the current one counts (D3c)"
    )
    primary_metric: Metric = Field(
        description="The metric that counts towards family scores (D3c)"
    )
    aliases: list[str] = Field(
        default=[], description="Spellings sources use, including the version (P3.2)"
    )
    contamination_resistant: bool = Field(
        description="Built to limit leakage into training data; a filter, never a family (D3e)"
    )
    horizon: Literal["single-step", "multi-step", "long-horizon"] = Field(
        description="Length of a task (D3e)"
    )
    interaction: Literal["autonomous", "simulated-user"] = Field(
        description="Whether a simulated user takes part (D3e)"
    )
    quality_metrics: dict[Metric, Quality] = Field(
        default={}, description="Which reported metrics measure which quality (D3f)"
    )


class LocalRuntime(Strict):
    ollama: str | None = Field(default=None, description="Ollama tag")
    huggingface: str | None = Field(default=None, description="Hugging Face repository")


class Architecture(Strict):
    """Numbers from the model's config, for the KV-cache part of the memory estimate (D20)."""

    layers: int | None = Field(default=None, gt=0, description="Number of layers")
    kv_heads: int | None = Field(
        default=None, gt=0, description="Number of key-value heads"
    )
    head_dim: int | None = Field(
        default=None, gt=0, description="Dimension of one head"
    )
    kv_lora_rank: int | None = Field(
        default=None,
        gt=0,
        description="Compressed key-value rank, for latent attention (MLA)",
    )
    rope_dim: int | None = Field(
        default=None, gt=0, description="Rotary position dimension"
    )


class Model(Entity):
    name: str = Field(description="Display name")
    provider: str = Field(description="Who publishes the model")
    open_weights: bool = Field(description="Whether the weights can be downloaded")
    release_date: date | None = Field(default=None, description="Release date")
    aliases: list[str] = Field(default=[], description="Other spellings sources use")
    params_total: float | None = Field(
        default=None, gt=0, description="Total parameters, in billions"
    )
    params_active: float | None = Field(
        default=None, gt=0, description="Active parameters per token, in billions"
    )
    licence: str | None = Field(default=None, description="Licence name")
    licence_type: Literal["permissive", "restricted", "proprietary"] | None = Field(
        default=None, description="Kind of licence (D13)"
    )
    download_size_gb: dict[str, float] = Field(
        default={}, description="Download size in GB, by quantisation"
    )
    local_runtime: LocalRuntime | None = Field(
        default=None, description="Where to get it for a local run"
    )
    context_length: int | None = Field(
        default=None, gt=0, description="Context window, in tokens"
    )
    memory_gb: dict[Literal["4-bit", "8-bit", "16-bit"], float] = Field(
        default={}, description="Memory a source states, by quantisation (D20)"
    )
    architecture: Architecture | None = Field(
        default=None, description="Config numbers for the memory estimate (D20)"
    )
    base_model: Id | None = Field(
        default=None,
        description="Model this variant was made from (D16); set together with variant",
    )
    variant: Literal["distilled", "quantised", "fine-tuned"] | None = Field(
        default=None, description="How it was made from its base (D16)"
    )
    quantisation: str | None = Field(
        default=None, description="Quantisation of the variant; only on a variant"
    )

    @model_validator(mode="after")
    def _variant_fields(self):
        """base_model and variant are set together; quantisation only on a variant (D16)."""
        if (self.base_model is None) != (self.variant is None):
            raise ValueError("variant: base_model and variant must be set together")
        if self.quantisation and self.variant is None:
            raise ValueError("quantisation: only allowed on a variant")
        return self


class Scaffold(Entity):
    name: str = Field(description="Display name")
    vendor: str | None = Field(default=None, description="Who publishes the harness")
    open_source: bool = Field(description="Whether its code is open source")
    aliases: list[str] = Field(default=[], description="Other spellings sources use")
    docs_url: HttpUrl | None = Field(
        default=None, description="Official docs or repository (D15)"
    )


class Price(Strict):
    per_mtok_in: float | None = Field(
        default=None, ge=0, description="Price per million input tokens"
    )
    per_mtok_out: float | None = Field(
        default=None, ge=0, description="Price per million output tokens"
    )
    per_month: float | None = Field(default=None, ge=0, description="Price per month")


class AccessOption(Entity):
    model_id: Id = Field(description="Model this gives access to")
    scaffold_id: Id | None = Field(
        default=None, description="Harness, if the option is tied to one"
    )
    type: Literal["local", "api", "subscription"] = Field(
        description="Run locally, call an API or subscribe (D14)"
    )
    provider: str = Field(description="Who offers it")
    price: Price = Field(default=Price(), description="Price as the provider states it")
    usage_limits: str | None = Field(default=None, description="Limits, as text")
    data_region: str | None = Field(
        default=None, description="Data region, as stated by the provider"
    )
    data_policy_url: HttpUrl | None = Field(
        default=None, description="Provider's data policy"
    )
    docs_url: HttpUrl = Field(description="Official docs")
    setup_url: HttpUrl | None = Field(default=None, description="How to set it up")
    as_of: date = Field(description="Date the facts were read")
    source_url: HttpUrl = Field(description="Page the facts were read on")


class Result(Strict):
    """One score for one system (model + effort + scaffold, D1) on one benchmark."""

    benchmark_id: Id = Field(description="Benchmark")
    benchmark_version: str = Field(description="Version the source ran")
    split: str | None = Field(
        default=None, description="Subset of the benchmark, if not the whole"
    )
    model_id: Id = Field(description="Model")
    effort: str | None = Field(default=None, description="Effort or thinking setting")
    scaffold_id: Id = Field(description="Harness")
    metric: Metric = Field(description="What the score measures")
    k: int | None = Field(
        default=None,
        ge=1,
        description="The k of a k metric; required for those, not allowed otherwise",
    )
    score: float = Field(ge=0, le=100, description="Score, in percent")
    ci_low: float | None = Field(
        default=None, ge=0, le=100, description="Lower confidence bound, in percent"
    )
    ci_high: float | None = Field(
        default=None, ge=0, le=100, description="Upper confidence bound, in percent"
    )
    n_trials: int | None = Field(default=None, ge=1, description="Number of trials")
    cost_per_task: float | None = Field(
        default=None, ge=0, description="Cost per task, in USD"
    )
    time_per_task: float | None = Field(
        default=None, ge=0, description="Time per task, in seconds"
    )
    tokens_in_per_task: float | None = Field(
        default=None,
        ge=0,
        description="Input tokens per task, to estimate API cost (D14)",
    )
    tokens_out_per_task: float | None = Field(
        default=None,
        ge=0,
        description="Output tokens per task, to estimate API cost (D14)",
    )
    reported_by: Literal["self", "independent", "maintainer"] = Field(
        description="Who reported the number (D2)"
    )
    source_url: HttpUrl = Field(description="Where the number was published")
    source_type: Literal["leaderboard", "aggregator", "model-card", "paper", "blog"] = (
        Field(description="Kind of page")
    )
    date_reported: date = Field(description="Date the source reports it (D4)")
    date_fetched: date = Field(description="Date we read it; not before date_reported")
    source_quote: str | None = Field(
        default=None, description="Exact sentence or cell, for extracted rows (P3.2)"
    )
    locator: str | None = Field(
        default=None,
        min_length=1,
        description="Where in the source the number was read (P7c.2); required for every row in data/",
    )

    @model_validator(mode="after")
    def _consistent(self):
        """k only and always for k metrics; the score lies inside its confidence bounds; date_fetched is not before date_reported."""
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

    name: str = Field(description="Display name")
    url: HttpUrl = Field(description="What the fetcher reads")
    homepage: HttpUrl | None = Field(
        default=None, description="Human-facing page, if different"
    )
    kind: Literal[
        "leaderboard", "aggregator", "model-card", "paper", "feed", "pricing"
    ] = Field(description="Kind of source")
    method: Literal[
        "hf-dataset", "json-api", "github", "html", "llm-extract", "rss", "download"
    ] = Field(description="How it is fetched or read")
    benchmarks: list[Id] = Field(description="Benchmarks it reports")
    trust: Literal["primary", "aggregator", "self-reported"] = Field(
        description="Who publishes the numbers (D2)"
    )
    enabled: bool = Field(default=True, description="Whether runs use it")
    numbers: bool = Field(
        default=True,
        description="False if its terms do not allow reusing its numbers: linked only (P7c.1)",
    )
    notes: str = Field(default="", description="Anything a maintainer must know")
    volatile: list[str] = Field(
        default=[],
        description="Regexes blanked out before hashing only (P2.5); the snapshot keeps the content as downloaded",
    )
    hash_on: Literal["raw", "text"] = Field(
        default="raw",
        description="text hashes only the visible text of an HTML page, for pages whose scripts change on every request (P2.7)",
    )
    match: str | None = Field(
        default=None,
        description='Feeds only: keep items whose title, summary or categories match, case-insensitive; categories appear as "category:<name>" (P2.6)',
    )

    @field_validator("volatile", "match")
    @classmethod
    def _valid_regexes(cls, value):
        """volatile and match must be valid regular expressions."""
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
    """Ids that point elsewhere exist; axis_order is unique; active benchmarks have an explainer; no model is its own base, directly or in a cycle."""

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
    """Every row names a known benchmark, model and harness, has a locator, and no two rows share a key."""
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
    description: str = Field(default="", description="What the preset is for")
    # plain str, so an alias reaches the canonical-id hint
    models: list[str] = Field(description="Model ids, all in the watchlist")
    scaffolds: list[str] = Field(default=[], description="Harness ids")


class Watchlist(Strict):
    """D11: the systems the page opens on, plus named presets."""

    models: list[str] = Field(description="Models of interest (D11)")
    scaffolds: list[str] = Field(
        default=[],
        description="Harnesses of interest; empty means every harness variant",
    )
    presets: dict[str, Preset] = Field(description="Named selections")
    default_preset: str = Field(description="Preset the page opens on")


class GlossaryEntry(Entity):
    """A term the pages link to (P7.3)."""

    term: str = Field(description="The term")
    aliases: list[str] = Field(default=[], description="Other spellings")
    definition: str = Field(min_length=1, description="Plain-words definition")
    see_also: list[Id] = Field(default=[], description="Related terms")
    sources: list[HttpUrl] = Field(
        default=[], description="Pages that support the definition"
    )


def _load_glossary(path: Path, errors: list[str]) -> list:
    """see_also refers to known terms; no spelling is used by two terms; a missing file is an empty glossary."""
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

    date: Annotated[date, Field(description="Date of the change")]
    kind: Literal["results", "scores", "prices", "metadata", "added", "start"] = Field(
        description="Kind of change"
    )
    text: str = Field(description="One neutral sentence (D12)")
    models: list[Id] = Field(default=[], description="Models concerned")
    benchmarks: list[Id] = Field(default=[], description="Benchmarks concerned")


def _load_changelog(path: Path, data: dict, errors: list[str]) -> list:
    """Newest first; models and benchmarks are known ids; a missing file is an empty changelog."""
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
    """Watchlist and presets use canonical ids; presets stay inside the watchlist; the default preset exists."""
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
