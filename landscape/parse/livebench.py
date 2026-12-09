"""LiveBench 2.0 release table (data/<release>/table.csv) -> Raw rows (Coding column only).

One run per model, at its highest supported effort. LiveBench's page notes the exceptions:
a different setting is shown in the model's name, and Claude Fable 5.2 is shown at xhigh.
Scores are mean task scores on 0-100; the release date is in the URL.
"""

import csv
import io
import re

EFFORT = "highest supported"
EFFORT_EXCEPTIONS = {
    "claude-fable-5.2": "xhigh"
}  # LiveBench's notes.json, release 20261106


def parse(content: bytes, source, fetched: str) -> list:
    from landscape.parse import Raw

    release = re.search(r"/data/(\d{4})(\d{2})(\d{2})/", str(source.url))
    reported = "-".join(release.groups())
    raws = []
    for row in csv.DictReader(io.StringIO(content.decode("utf-8"))):
        if not row.get("coding"):
            continue
        fields = {
            "benchmark_id": "livebench-coding",
            "benchmark_version": "2.0",
            "metric": "mean_task_score",
            "score": float(row["coding"]),
            "effort": EFFORT_EXCEPTIONS.get(row["model"], EFFORT),
            "reported_by": "maintainer",
            "source_url": str(source.homepage or source.url),
            "source_type": "leaderboard",
            "date_reported": reported,
            "date_fetched": fetched,
            "locator": f'table.csv, row "{row["model"]}", column "coding"',
        }
        raws.append(Raw(row["model"], fields, scaffold="LiveBench harness"))
    return raws
