"""The open data download (P7c.6): the reviewed data as CSV and JSON, written by
`landscape build` into site/data/. Only data/ goes out: no snapshots, candidates,
review files, access options or prices (providers' terms; the page links them).

The CSV has one row per result, every Result field in schema order (an empty cell
means none), then the model, harness and benchmark names for reading in a
spreadsheet. `read_csv` turns it back into Result rows, so a test can check the
round trip. Output is deterministic: the same data gives byte-identical files.
"""

import csv
import io
import json
from collections import Counter

from landscape.schema import Result

CSV_NAME = "benchlens-results.csv"
JSON_NAME = "benchlens.json"
LICENCE = {
    "name": "CC BY 4.0",
    "url": "https://creativecommons.org/licenses/by/4.0/",
    "attribution": "BenchLens",
    "note": "Each score was published by the source on its row; that source's own terms apply to its numbers.",
}
FIELDS = list(Result.model_fields)
NAMES = ["model_name", "scaffold_name", "benchmark_name"]


def _dump(entity) -> dict:
    return entity.model_dump(mode="json", exclude_none=True)


def _host(url: str) -> str:
    return str(url).split("/")[2].removeprefix("www.")


def _order(r: Result) -> tuple:
    return (r.benchmark_id, r.model_id, r.effort or "", r.scaffold_id, r.metric,
            r.split or "", str(r.date_reported), str(r.source_url))  # fmt: skip


def credits(data: dict) -> list[dict]:
    """Every source host with rows in the download, the rows it gave and the registered
    sources (sources.yaml) on that host."""
    rows = Counter(_host(r.source_url) for r in data["results"])
    named = {}
    for s in data.get("sources", []):
        for url in filter(None, (s.url, s.homepage)):
            named.setdefault(_host(url), set()).add(s.name)
    return [{"host": h, "rows": n, "sources": sorted(named.get(h, ()))}
            for h, n in sorted(rows.items())]  # fmt: skip


def export(data: dict, as_of: str | None, schema_version: int) -> dict[str, bytes]:
    results = sorted(data["results"], key=_order)
    names = {
        "model_name": {m.id: m.name for m in data["models"]},
        "scaffold_name": {s.id: s.name for s in data["scaffolds"]},
        "benchmark_name": {b.id: b.name for b in data["benchmarks"]},
    }
    keys = {
        "model_name": "model_id",
        "scaffold_name": "scaffold_id",
        "benchmark_name": "benchmark_id",
    }
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\r\n")  # RFC 4180
    out.writerow(FIELDS + NAMES)
    for r in results:
        row = r.model_dump(mode="json")
        out.writerow([("" if row[f] is None else row[f]) for f in FIELDS]
                     + [names[n][row[keys[n]]] for n in NAMES])  # fmt: skip
    doc = {
        "schema_version": schema_version,
        "as_of": as_of,
        "licence": {**LICENCE, "attribution": f"BenchLens, data as of {as_of}"},
        "credits": credits(data),
        "results": [_dump(r) for r in results],
        "models": [_dump(m) for m in sorted(data["models"], key=lambda m: m.id)],
        "scaffolds": [_dump(s) for s in sorted(data["scaffolds"], key=lambda s: s.id)],
        "benchmarks": [
            _dump(b) for b in sorted(data["benchmarks"], key=lambda b: b.id)
        ],
        "families": [
            _dump(f) for f in sorted(data["families"], key=lambda f: f.axis_order)
        ],
    }
    return {
        CSV_NAME: buf.getvalue().encode("utf-8"),
        JSON_NAME: (
            json.dumps(doc, sort_keys=True, ensure_ascii=False, indent=1) + "\n"
        ).encode("utf-8"),
    }


def read_csv(text: str) -> list[Result]:
    """The CSV back to Result rows: empty cells are None, names are dropped."""
    rows = csv.DictReader(io.StringIO(text))
    return [
        Result.model_validate({f: row[f] for f in FIELDS if row[f] != ""})
        for row in rows
    ]
