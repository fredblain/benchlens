from test_schema import SAMPLE

from landscape.radar import radar_families
from landscape.schema import Benchmark, Family

FAMILIES = [
    Family(id="a", name="A", description="", why="w", axis_order=2),
    Family(id="b", name="B", description="", why="w", axis_order=1),
    Family(
        id="base", name="Base", description="", why="w", axis_order=3, on_radar=False
    ),
]


def bench(id, family, lineage=None, status="active"):
    return Benchmark.model_validate(
        {
            **SAMPLE["benchmarks"][0],
            "id": id,
            "family": family,
            "lineage": lineage or id,
            "status": status,
        }
    )


def test_one_active_benchmark_makes_an_axis():
    """Fred, 2026-11-26: the threshold is one active benchmark (was two)."""
    assert radar_families(FAMILIES, [bench("a1", "a")]) == ["a"]
    assert radar_families(FAMILIES, [bench("a1", "a"), bench("a2", "a")]) == ["a"]


def test_axes_follow_axis_order():
    benches = [bench(f"{f}{n}", f) for f in ("a", "b") for n in (1, 2)]
    assert radar_families(FAMILIES, benches) == ["b", "a"]


def test_no_benchmark_no_axis():
    assert radar_families(FAMILIES, []) == []


def test_same_lineage_counts_once():
    benches = [bench("a-v1", "a", "a"), bench("a-v2", "a", "a")]
    assert radar_families(FAMILIES, benches) == ["a"]  # one lineage is enough


def test_inactive_benchmarks_do_not_count():
    benches = [
        bench("a1", "a", status="archived"),
        bench("a2", "a", status="saturating"),
    ]
    assert radar_families(FAMILIES, benches) == []


def test_baseline_never_on_radar():
    benches = [bench("x1", "base"), bench("x2", "base")]
    assert radar_families(FAMILIES, benches) == []
