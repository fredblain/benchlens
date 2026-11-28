"""Worked examples for the methodology page (P7c.4), computed from the data at build
time, never written by hand. Each one follows the same rule the page itself applies,
on the same rows the page shows (the build's results, with their latest and
canonical flags), so the numbers on method.html are the page's own numbers.
"""

from collections import Counter, defaultdict

from landscape.radar import MIN_BENCHMARKS

DATE_FMT = "%Y-%m-%d"


def _host(url: str) -> str:
    return url.split("/")[2].removeprefix("www.")


def _setting(r: dict) -> tuple:
    """D17's comparison key: same system (D1) and benchmark setting."""
    return (
        r["benchmark_id"],
        r["benchmark_version"],
        r.get("split"),
        r["model_id"],
        r.get("effort"),
        r["scaffold_id"],
        r["metric"],
        r.get("k"),
    )


def examples(site: dict) -> dict:
    results = site["results"]
    bench = {b["id"]: b for b in site["benchmarks"]}
    fams = {f["id"]: f for f in site["families"]}
    names = {m["id"]: m["name"] for m in site["models"]}
    latest = [r for r in results if r["latest"]]
    eligible = {
        b["id"]
        for b in site["benchmarks"]
        if b["status"] == "active" and not b["succeeded_by"]
    }
    main = [
        r
        for r in latest
        if r["canonical"] and r["metric"] == bench[r["benchmark_id"]]["primary_metric"]
    ]
    out = {}

    # D2: who reported the latest results
    out["sources"] = {
        "latest": len(latest),
        **Counter(r["reported_by"] for r in latest),
    }

    # D17: one system and setting reported by several sources, and the canonical row
    groups = defaultdict(list)
    for r in latest:
        groups[_setting(r)].append(r)
    several = [g for g in groups.values() if len({r["source_url"] for r in g}) >= 2]
    if several:
        g = max(
            several,
            key=lambda g: (
                len({r["reported_by"] for r in g}),
                max(x["score"] for x in g) - min(x["score"] for x in g),
            ),
        )
        out["canonical"] = {
            "benchmark": bench[g[0]["benchmark_id"]]["name"],
            "model": names[g[0]["model_id"]],
            "rows": sorted(
                (
                    {
                        "score": r["score"],
                        "reported_by": r["reported_by"],
                        "source_type": r["source_type"],
                        "date": r["date_reported"],
                        "host": _host(r["source_url"]),
                        "canonical": r["canonical"],
                    }
                    for r in g
                ),
                key=lambda x: (not x["canonical"], -x["score"]),
            ),
            "gap": round(max(r["score"] for r in g) - min(r["score"] for r in g), 2),
        }

    # D17's last clause: two sources, same model and benchmark, different setups -> not a
    # conflict; both are kept. The pair with the largest gap, ties by name.
    pairs = defaultdict(list)
    for r in latest:
        pairs[(r["model_id"], r["benchmark_id"])].append(r)
    differ = []
    for (model_id, bench_id), g in pairs.items():
        by_source = {}
        for r in g:
            by_source.setdefault(r["source_url"], r)
        if len(by_source) < 2:
            continue
        keys = {_setting(r) for r in by_source.values()}
        if len(keys) < len(by_source):
            continue  # two sources share a setup: that is the canonical case above
        rows = list(by_source.values())
        gap = round(max(r["score"] for r in rows) - min(r["score"] for r in rows), 2)
        differ.append((gap, names[model_id], bench[bench_id]["name"], rows))
    if differ:
        gap, model, benchmark, rows = max(differ, key=lambda x: (x[0], x[1], x[2]))
        out["not_conflict"] = {
            "model": model,
            "benchmark": benchmark,
            "gap": gap,
            "rows": [
                {
                    "score": r["score"],
                    "reported_by": r["reported_by"],
                    "scaffold": r["scaffold_id"],
                    "effort": r.get("effort"),
                    "split": r.get("split"),
                    "version": r["benchmark_version"],
                    "host": _host(r["source_url"]),
                }
                for r in sorted(rows, key=lambda r: -r["score"])
            ],
        }

    # D3c: a benchmark replaced by a newer version is shown but not counted
    replaced = [b for b in site["benchmarks"] if b["succeeded_by"]]
    if replaced:
        b = replaced[0]
        out["replaced"] = {
            "name": b["name"],
            "by": [bench[x]["name"] for x in b["succeeded_by"]],
            "rows": sum(1 for r in latest if r["benchmark_id"] == b["id"]),
        }

    # D5 and D3a: one model's value on one task type, benchmark by benchmark
    best = {}
    for r in main:
        best[r["benchmark_id"]] = max(best.get(r["benchmark_id"], 0), r["score"])
    mine = defaultdict(dict)  # (model, family) -> {benchmark: best score}
    for r in main:
        b = bench[r["benchmark_id"]]
        if r["benchmark_id"] in eligible:
            d = mine[(r["model_id"], b["family"])]
            d[r["benchmark_id"]] = max(d.get(r["benchmark_id"], 0), r["score"])
    per_family = defaultdict(list)
    for b in site["benchmarks"]:
        if b["id"] in eligible and fams[b["family"]].get("on_radar", True) is not False:
            per_family[b["family"]].append(b["id"])
    candidates = [(k, v) for k, v in mine.items() if len(v) >= 2 and k[1] in per_family]
    if candidates:
        (model_id, fam_id), scores = max(candidates, key=lambda kv: (len(kv[1]), kv[0]))
        parts = [
            {
                "benchmark": bench[b]["name"],
                "score": s,
                "best": best[b],
                "share": round(s / best[b] * 100, 1),
            }
            for b, s in sorted(scores.items(), key=lambda x: bench[x[0]]["name"])
        ]
        out["share"] = {
            "model": names[model_id],
            "family": fams[fam_id]["name"],
            "parts": parts,
            "value": round(
                sum(s / best[b] for b, s in scores.items()) / len(scores) * 100
            ),
            "n": len(scores),
            "m": len(per_family[fam_id]),
        }
    # P7c.5: the confidence word of every model's task-type value, counted; ranges that differ
    top = {}  # (model, family) -> {benchmark: the row behind the value}
    for r in main:
        fam = bench[r["benchmark_id"]]["family"]
        if r["benchmark_id"] in eligible and fam in per_family:
            d = top.setdefault((r["model_id"], fam), {})
            if r["benchmark_id"] not in d or r["score"] > d[r["benchmark_id"]]["score"]:
                d[r["benchmark_id"]] = r
    by_setting = defaultdict(list)
    for r in latest:
        by_setting[_setting(r)].append(r)
    words = Counter()
    ranges = 0
    for rows in top.values():
        same = [by_setting[_setting(r)] for r in rows.values()]
        vouched = any(x["reported_by"] != "self" for g in same for x in g)
        n = len(rows)
        words[
            "high"
            if n >= 2 and vouched
            else "low"
            if n == 1 and not vouched
            else "medium"
        ] += 1
        ranges += any(len({x["score"] for x in g}) > 1 for g in same)
    if top:
        out["certainty"] = {"values": len(top), "ranges": ranges,
                            **{w: words.get(w, 0) for w in ("high", "medium", "low")}}  # fmt: skip

    lineages = defaultdict(set)
    for b in site["benchmarks"]:
        if b["id"] in eligible:
            lineages[b["family"]].add(b.get("lineage") or b["id"])
    out["axes"] = {
        "drawn": [
            f["name"]
            for f in site["families"]
            if f.get("on_radar", True) is not False
            and len(lineages[f["id"]]) >= MIN_BENCHMARKS
        ],
        "not_yet": [
            f["name"]
            for f in site["families"]
            if f.get("on_radar", True) is not False
            and len(lineages[f["id"]]) < MIN_BENCHMARKS
        ],
    }

    # D1: one model, several systems on one benchmark; the model level takes the best
    systems = defaultdict(list)
    for r in main:
        systems[(r["model_id"], r["benchmark_id"])].append(r)
    multi = [
        (k, v)
        for k, v in systems.items()
        if len({(r.get("effort"), r["scaffold_id"]) for r in v}) >= 3
    ]
    if multi:
        (model_id, bench_id), rows = max(multi, key=lambda kv: (len(kv[1]), kv[0]))
        by_system = {}
        for r in rows:
            k = (r.get("effort"), r["scaffold_id"])
            by_system[k] = max(by_system.get(k, 0), r["score"])
        out["systems"] = {
            "model": names[model_id],
            "benchmark": bench[bench_id]["name"],
            "rows": [
                {"effort": e, "scaffold": s, "score": v}
                for (e, s), v in sorted(by_system.items(), key=lambda x: -x[1])
            ],
            "model_level": max(by_system.values()),
        }
    return out
