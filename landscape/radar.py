"""The D3a radar rule: which families are drawn as radar axes."""

MIN_BENCHMARKS = 2


def radar_families(families: list, benchmarks: list) -> list[str]:
    """Ids of on-radar families with at least 2 active benchmarks, in axis order.

    Benchmarks are counted once per lineage, so two active versions of the
    same benchmark cannot make an axis on their own.
    """
    lineages: dict[str, set[str]] = {}
    for b in benchmarks:
        if b.status == "active":
            lineages.setdefault(b.family, set()).add(b.lineage)
    return [
        f.id
        for f in sorted(families, key=lambda f: f.axis_order)
        if f.on_radar and len(lineages.get(f.id, ())) >= MIN_BENCHMARKS
    ]
