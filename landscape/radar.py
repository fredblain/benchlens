"""The D3a radar rule: which families are drawn as radar axes."""

MIN_BENCHMARKS = 1  # Fred, 2026-11-26: was 2 (P1.4, P5.1)


def radar_families(families: list, benchmarks: list) -> list[str]:
    """Ids of on-radar families with at least MIN_BENCHMARKS active benchmarks,
    in axis order. Benchmarks are counted once per lineage.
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
