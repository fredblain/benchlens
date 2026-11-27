"""Terminal-Bench home page -> Raw rows for its lead table (the current version)."""

import re
from html.parser import HTMLParser

MODEL_EFFORT = re.compile(r"^(.*?)\s*\(([^)]*)\)$")
RATE = re.compile(r"([\d.]+)%\s*±\s*([\d.]+)%")


class _Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self._row, self._cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th"):
            self._cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None and self._row is not None:
            self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def parse(content: bytes, source, fetched: str) -> list:
    from landscape.parse import Raw

    reader = _Rows()
    reader.feed(content.decode("utf-8", "replace"))
    raws = []
    for row in reader.rows:
        # data rows: rank, model (effort), agent, rate ± ci, release date, tokens, cost
        if len(row) != 7 or not row[0].isdigit():
            continue
        rate = RATE.search(row[3])
        if not rate:
            continue
        name, effort = row[1], None
        if m := MODEL_EFFORT.match(row[1]):
            name, effort = m.group(1), m.group(2)
        score, ci = float(rate.group(1)), float(rate.group(2))
        fields = {
            "benchmark_id": "terminal-bench-4-1",
            "benchmark_version": "4.1",
            "metric": "resolve_rate",
            "score": score,
            "ci_low": round(max(score - ci, 0), 2),
            "ci_high": round(min(score + ci, 100), 2),
            "effort": None if effort in (None, "none") else effort,
            "reported_by": "maintainer",
            "source_url": str(source.url),
            "source_type": "leaderboard",
            # the page's date column is the model's release date, not the result's
            "date_reported": fetched,
            "date_fetched": fetched,
            "locator": f'leaderboard table, row "{row[1]}" with agent "{row[2]}"',
        }
        raws.append(Raw(name, fields, scaffold=row[2]))
    return raws
