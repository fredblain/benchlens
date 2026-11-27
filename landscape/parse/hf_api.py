"""Hugging Face model API (huggingface.co/api/models/<repo>): model facts read
directly from the JSON, with no LLM (D18 facts, deterministic).

The JSON changes on every fetch (download counts), so LLM extraction gave a
different answer each run; the numbers we need are plain fields:
- params_total: safetensors.total (stored parameters, in billions);
- params_active: only when the repository name states it ("…-30B-A3B-…");
- licence: cardData.license_name, else cardData.license (not "other");
- licence_type: only for licences whose kind is unambiguous.
Every fact quotes the exact text it came from.
"""

import json
import re

from landscape.identity import Resolver, UnknownName

ACTIVE = re.compile(r"-A(\d+(?:\.\d+)?)B(?:-|$)", re.IGNORECASE)
LICENCE_TYPE = {
    "mit": "permissive",
    "apache-2.0": "permissive",
    "bsd-3-clause": "permissive",
    "llama3": "restricted",
    "llama3.1": "restricted",
    "llama3.2": "restricted",
    "llama3.3": "restricted",
}


def _quote(page: str, key: str) -> str | None:
    """The exact '"key":value' text in the page, for the evidence."""
    m = re.search(rf'"{re.escape(key)}"\s*:\s*("[^"]*"|[0-9.]+)', page)
    return m.group(0) if m else None


def parse(content: bytes, source, fetched: str, data: dict):
    """Return (facts, skipped, invalid) for one Hugging Face model API snapshot."""
    page = content.decode("utf-8", "replace")
    try:
        doc = json.loads(page)
    except json.JSONDecodeError as e:
        return [], 0, [f"not JSON: {e}"]
    repo = doc.get("id") or doc.get("modelId") or ""
    models = Resolver("model", data["models"])
    # the repository a model entry names is the surest match ("…-120B-A12B-BF16"
    # is not a spelling of the model's name)
    model_id = next(
        (
            m.id
            for m in data["models"]
            if m.local_runtime
            and (m.local_runtime.huggingface or "").lower() == repo.lower()
        ),
        None,
    )
    for name in () if model_id else (repo, repo.split("/")[-1]):
        try:
            model_id = models.resolve(name)
            break
        except UnknownName:
            continue
    if model_id is None:
        return [], 1, []

    facts = []

    def add(field, value, quote):
        facts.append(
            {
                "model_id": model_id,
                "type": "local",
                "offering": None,
                "field": field,
                "value": value,
                "quantisation": None,
                "source_quote": quote,
                "source_id": source.id,
                "source_url": str(source.url),
                "date_fetched": fetched,
            }
        )

    total = (doc.get("safetensors") or {}).get("total")
    if isinstance(total, int | float) and total > 0:
        add(
            "params_total",
            round(total / 1e9, 2),
            _quote(page, "total") or f'"total":{total}',
        )
    m = ACTIVE.search(repo.split("/")[-1])
    if m:
        add("params_active", float(m.group(1)), f'"id":"{repo}"')
    card = doc.get("cardData") or {}
    licence = card.get("license_name") or card.get("license")
    if isinstance(licence, str) and licence and licence != "other":
        key = "license_name" if card.get("license_name") else "license"
        add("licence", licence, _quote(page, key) or f'"{key}":"{licence}"')
        if licence.lower() in LICENCE_TYPE:
            add("licence_type", LICENCE_TYPE[licence.lower()], _quote(page, key))
    return facts, 0, []


def is_hf_api(source) -> bool:
    return source.method == "json-api" and "huggingface.co/api/models/" in str(
        source.url
    )
