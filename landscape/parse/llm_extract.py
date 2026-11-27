"""Parser for `method: llm-extract` sources (P3.2): page -> quote-checked Raw rows."""

from pathlib import Path
from typing import get_args

from landscape.extract import _norm, cached_extract, quote_check
from landscape.fetch import visible_text
from landscape.identity import Resolver, UnknownName
from landscape.schema import K_METRICS, Metric

SOURCE_TYPE = {
    "model-card": "model-card",
    "paper": "paper",
}  # other pages are blog posts


def parse(content: bytes, source, fetched: str, data: dict, engine: str, cache: Path):
    """Return (raws, held, invalid) for one llm-extract page."""
    from landscape.parse import Raw

    page = visible_text(content).decode("utf-8", "replace")
    answer = cached_extract(page, cache, engine)
    quote = answer.get("published_quote") or ""
    if answer.get("published") and quote and _norm(quote) in _norm(page):
        published = answer["published"][:10]
    else:  # unconfirmed: the date data/ already holds for this page (D21)
        known = [
            r.date_reported.isoformat()
            for r in data.get("results", [])
            if str(r.source_url) == str(source.url)
        ]
        published = max(known, default=fetched)

    benchmarks = Resolver("benchmark", data["benchmarks"])
    by_id = {b.id: b for b in data["benchmarks"]}
    raws, held, invalid = [], {}, []
    for row in answer.get("rows", []):
        if problem := quote_check(row, page):
            invalid.append(
                f"unverified ({problem}): {row.get('source_quote', '')[:80]}"
            )
            continue
        name = " ".join(filter(None, [row["benchmark"], row.get("version")]))
        try:
            bench = by_id[benchmarks.resolve(name)]
        except UnknownName:
            held[("benchmark", name)] = held.get(("benchmark", name), 0) + 1
            continue
        metric = row.get("metric") if row.get("metric") in get_args(Metric) else None
        fields = {
            "benchmark_id": bench.id,
            "benchmark_version": bench.version,
            "split": row.get("split"),
            "metric": metric or bench.primary_metric,
            # k belongs only to the k-metrics; "pass@1" with k=1 is plain pass@1 (CyberGym, 2026-11-27)
            "k": row.get("k")
            if (metric or bench.primary_metric) in K_METRICS
            else None,
            "score": row["score"],
            "effort": row.get("effort"),
            "reported_by": "self",  # a vendor's own page (D2)
            "source_url": str(source.url),
            "source_type": SOURCE_TYPE.get(source.kind, "blog"),  # ranks rows (D17)
            "source_quote": row["source_quote"],
            "locator": f'"{row["source_quote"]}"',
            "date_reported": published,
            "date_fetched": fetched,
        }
        scaffold = row.get("scaffold")
        if scaffold:
            raws.append(Raw(row["model"], fields, scaffold=scaffold))
        else:  # the page names no harness (P1.5 rule)
            raws.append(Raw(row["model"], fields, scaffold_id="unspecified"))
    return raws, held, invalid
