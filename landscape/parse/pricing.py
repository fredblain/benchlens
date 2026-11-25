"""Pricing and model-metadata pages (P3.4, D18): page -> quote-checked facts.

The LLM is asked only about models we already track. Every fact must quote the
page, and its value as printed must be in the quote. Values are then converted to
our units (USD per million tokens, billions of parameters, tokens, GB). Facts for
models we don't track are counted and skipped, not queued: pricing pages list
hundreds of models, and only prices of tracked models matter.
"""

import re
from pathlib import Path

from landscape.extract import (
    PRICING_PROMPT,
    PRICING_SCHEMA,
    cached_extract,
    quote_check,
)
from landscape.fetch import visible_text
from landscape.identity import Resolver, UnknownName

PRICE_FIELDS = ("per_mtok_in", "per_mtok_out", "per_month")


def is_metadata_source(source) -> bool:
    """Pricing pages and model pages without benchmark results."""
    return source.kind == "pricing" or (
        source.kind == "model-card" and source.method in ("html", "json-api")
    )


def _number(value) -> float | None:
    if isinstance(value, int | float):
        return float(value)
    m = re.search(r"\d[\d,]*(?:\.\d+)?", str(value))
    return float(m.group().replace(",", "")) if m else None


ARCH_FIELDS = ("layers", "kv_heads", "head_dim", "kv_lora_rank", "rope_dim")


def convert(field: str, value, unit: str | None):
    """The value in our units, or None when it can't be read safely."""
    if field == "licence":
        return str(value).strip()
    n = _number(value)
    if n is None:
        return None
    u = (unit or "").replace(" ", "").casefold()
    if field in ("per_mtok_in", "per_mtok_out"):
        if "1k" in u or "thousand" in u:
            n *= 1000
        return round(n, 6)
    if field in ("params_total", "params_active"):
        if n >= 1e5:  # a raw count, e.g. 684531386000
            n /= 1e9
        elif u.startswith("m"):
            n /= 1000
        return round(n, 2)
    if field == "context_length":
        if u.startswith("k"):
            n *= 1000
        elif u.startswith("m"):
            n *= 1_000_000
        return int(n)
    if field in ARCH_FIELDS:
        return int(n) if n == int(n) and n > 0 else None
    if field in ("download_size_gb", "memory_gb"):
        if u.startswith("mb"):
            n /= 1000
        elif u.startswith("tb"):
            n *= 1000
        return round(n, 2)
    return n  # per_month


def parse(content: bytes, source, fetched: str, data: dict, engine: str, cache: Path):
    """Return (facts, skipped, invalid) for one pricing or metadata page."""
    page = visible_text(content).decode("utf-8", "replace")
    names = sorted({n for m in data["models"] for n in (m.name, *m.aliases)})
    prompt = PRICING_PROMPT.format(models=", ".join(names))
    answer = cached_extract(page, cache, engine, prompt, PRICING_SCHEMA)
    models = Resolver("model", data["models"])
    facts, skipped, invalid = [], 0, []
    for item in answer.get("facts", []):
        if problem := quote_check(item, page, field="value"):
            invalid.append(f"unverified ({problem}): {item['source_quote'][:80]}")
            continue
        try:
            model_id = models.resolve(item["model"])
        except UnknownName:
            skipped += 1
            continue
        value = convert(item["field"], item["value"], item.get("unit"))
        if value is None:
            invalid.append(f"unreadable value '{item['value']}' for {item['field']}")
            continue
        fact = {
            "model_id": model_id,
            "type": item["type"],
            "offering": item.get("offering"),
            "field": item["field"],
            "value": value,
            "quantisation": item.get("quantisation"),
            "source_quote": item["source_quote"],
            "source_id": source.id,
            "source_url": str(source.url),
            "date_fetched": fetched,
        }
        if fact not in facts:
            facts.append(fact)
    return facts, skipped, invalid
