"""Public changelog (P6.4): accepted CHANGES.md lines -> dated, neutral entries.

One entry per model and kind of change, e.g. "Claude Opus 4.5: 2 new results
on SWE-bench Verified (self-reported)". Facts only, never rankings (D12).
Names come from data/, ids are kept alongside for links.
"""

from collections import defaultdict

FIELD_NAMES = {
    "context_length": "context length",
    "params_total": "parameter count",
    "params_active": "active parameter count",
    "licence": "licence",
    "licence_type": "licence type",
    "download_size_gb": "download size",
    "memory_gb": "memory requirement",
    "architecture": "architecture details",
}
KIND = {"new_result": "results", "changed_score": "scores"}
ORDER = ["results", "scores", "prices", "metadata"]


def _list(names: list[str]) -> str:
    names = sorted(set(names))
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _s(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


def entries(lines, names: dict, access: dict, today: str) -> list[dict]:
    """names: id -> display name (models and benchmarks); access: id -> model_id."""
    groups: dict[tuple[str, str], list] = defaultdict(list)
    for line in lines:
        p = line.payload or {}
        if "result" in p:
            groups[(p["result"].model_id, KIND[line.kind])].append(line)
        elif line.kind == "price_change":
            groups[(access.get(p["target"], line.model_id), "prices")].append(line)
        elif line.kind == "metadata_change":
            groups[(p["target"], "metadata")].append(line)
    out = []
    for (model_id, kind), group in sorted(
        groups.items(),
        key=lambda g: (names.get(g[0][0], g[0][0]), ORDER.index(g[0][1])),
    ):
        model = names.get(model_id, model_id)
        entry = {"date": today, "kind": kind, "models": [model_id]}
        if kind in ("results", "scores"):
            rows = [x.payload["result"] for x in group]
            benches = sorted({r.benchmark_id for r in rows})
            on = _list([names.get(b, b) for b in benches])
            if kind == "results":
                text = f"{model}: {_s(len(rows), 'new result')} on {on}"
            else:
                text = f"{model}: score changed on {on}"
            if all(r.reported_by == "self" for r in rows):
                text += " (self-reported)"
            entry["benchmarks"] = benches
        elif kind == "prices":
            text = f"{model}: price updated"
        else:
            what = sorted(
                {
                    FIELD_NAMES.get(x.payload["what"].split(".")[0], "details")
                    for x in group
                }
            )
            text = f"{model}: {_list(what)} updated"
        entry["text"] = text
        out.append(entry)
    return out
