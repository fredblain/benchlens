"""Conflicting results (P3.3, D17): keep every source's row, pick one canonical.

Rows from different sources that score the same system (D1) on the same benchmark
setting are compared. Every row stays in data/; the canonical row and the gap are
computed here, never stored. Only the latest row per source takes part: older rows
from the same source are history (D4), not conflicts.
"""

from dataclasses import dataclass

from landscape.schema import Result

REPORTER_RANK = {"maintainer": 0, "independent": 1, "self": 2}  # D2
SOURCE_RANK = {
    "leaderboard": 0,
    "paper": 1,
    "aggregator": 2,
    "model-card": 3,
    "blog": 4,
}
TOLERANCE = 0.05  # points; smaller differences are rounding


def comparison_key(r) -> tuple:
    """Same system, same benchmark setting; source and date left out."""
    return (
        r.benchmark_id,
        r.benchmark_version,
        r.split,
        r.model_id,
        r.effort,
        r.scaffold_id,
        r.metric,
        r.k,
    )


def group(results: list) -> dict[tuple, list]:
    """Comparison groups, each holding the latest row of every source."""
    latest: dict[tuple, dict[str, Result]] = {}
    for r in results:
        per_source = latest.setdefault(comparison_key(r), {})
        url = str(r.source_url)
        if url not in per_source or r.date_reported > per_source[url].date_reported:
            per_source[url] = r
    return {key: list(rows.values()) for key, rows in latest.items()}


def _rank(r) -> tuple:
    return (
        REPORTER_RANK[r.reported_by],
        SOURCE_RANK[r.source_type],
        -r.date_reported.toordinal(),
        -(r.n_trials or 0),
        str(r.source_url),
    )


def canonical(rows: list, hide_self: bool = False):
    """The row to use for this system and benchmark (D3c), or None if missing."""
    eligible = [r for r in rows if not (hide_self and r.reported_by == "self")]
    return min(eligible, key=_rank, default=None)


@dataclass
class Conflict:
    key: tuple
    canonical: object
    others: list
    gap: float  # points between the highest and lowest source


def find_conflicts(results: list, tolerance: float = TOLERANCE) -> list[Conflict]:
    found = []
    for key, rows in group(results).items():
        if len(rows) < 2:
            continue
        scores = [r.score for r in rows]
        gap = round(max(scores) - min(scores), 4)
        if gap <= tolerance:  # sources agree: corroborated, not a conflict
            continue
        best = canonical(rows)
        others = sorted((r for r in rows if r is not best), key=_rank)
        found.append(Conflict(key, best, others, gap))
    return sorted(found, key=lambda c: (-c.gap, c.key))


def corroborated(results: list, tolerance: float = TOLERANCE) -> list[tuple]:
    """Keys where two or more sources agree within the tolerance."""
    return [
        key
        for key, rows in group(results).items()
        if len(rows) > 1
        and max(r.score for r in rows) - min(r.score for r in rows) <= tolerance
    ]
