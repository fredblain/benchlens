"""Co-Design Bench data/site-data.json -> Raw rows (overall strict score only).

Every model ran in Claude Code at low reasoning effort (paper, arXiv 2610.35138).
Strict completion is the mean share of a task's criteria passed, on a 0-1 scale.
The per-track scores (me, re) are left out: the page takes a system's best row
across splits, so a track would stand in for the whole benchmark.
"""

import json


def parse(content: bytes, source, fetched: str) -> list:
    from landscape.parse import Raw

    page = json.loads(content)
    raws = []
    for m in page["models"]:
        fields = {
            "benchmark_id": "co-design-bench",
            "benchmark_version": "unversioned",
            "metric": "criteria_pass_rate",
            "score": round(page["overall"][m["id"]]["strict"] * 100, 1),
            "effort": "low",
            # several authors are at Alibaba, which makes Qwen (D2)
            "reported_by": "self" if m["org"] == "Qwen" else "maintainer",
            "source_url": str(source.homepage or source.url),
            "source_type": "leaderboard",
            "date_reported": page["meta"]["generated"],
            "date_fetched": fetched,
            "locator": f'data/site-data.json, "overall" entry "{m["id"]}", "strict"',
        }
        raws.append(Raw(m["name"], fields, scaffold="Claude Code"))
    return raws
