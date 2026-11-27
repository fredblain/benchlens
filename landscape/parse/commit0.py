"""Commit0 leaderboard page (commit-0.github.io/analysis) -> Raw rows.

Two HTML tables, "Leaderboard (lite)" and "Leaderboard (all)"; the measure is
"Tests Passed" (share of unit tests passed). Rows read "Claude Sonnet 3.5 - <setting>"
(the Commit0 baseline agent with that setting) or an agent name alone (OpenHands,
SWE-Agent), whose model the page does not state: held, never guessed. "Reference
(Gold)" and "(subset of all)" rows (a run on all libraries, scored on the lite ones)
are skipped.
"""

import re
from html.parser import HTMLParser

SETTINGS = {"Fill-in": "commit0-fill-in"}


class _Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self.heading, self._h, self._row, self._cell, self._in = (
            [],
            "",
            False,
            None,
            None,
            None,
        )

    def handle_starttag(self, tag, attrs):
        if tag in ("h2", "h3"):
            self._h, self.heading = True, ""
        elif tag == "table":
            self.tables.append((self.heading.strip(), []))
        elif tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = ""

    def handle_endtag(self, tag):
        if tag in ("h2", "h3"):
            self._h = False
        elif tag in ("td", "th") and self._row is not None and self._cell is not None:
            self._row.append(" ".join(self._cell.split()))
            self._cell = None
        elif tag == "tr" and self._row is not None and self.tables:
            self.tables[-1][1].append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._h:
            self.heading += data
        if self._cell is not None:
            self._cell += data


def parse(content: bytes, source, fetched: str) -> list:
    from landscape.parse import Raw

    reader = _Tables()
    reader.feed(content.decode("utf-8", "replace"))
    raws = []
    for heading, rows in reader.tables:
        m = re.search(r"\((lite|all)\)", heading, re.IGNORECASE)
        if not m or not rows:
            continue
        split = m.group(1).lower()
        head = rows[0]
        col = {name: i for i, name in enumerate(head)}
        tests = next(i for i, h in enumerate(head) if h.startswith("Tests Passed"))
        for row in rows[1:]:
            name = row[col["Name"]]
            if name.startswith("Reference") or "(subset of all" in name:
                continue
            date = row[col["Date"]]
            if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", date):
                continue
            mm, dd, yyyy = date.split("/")
            fields = {
                "benchmark_id": "commit0",
                "benchmark_version": "unversioned",
                "split": split,
                "metric": "test_pass_rate",
                "score": float(row[tests].rstrip("%")),
                "reported_by": "maintainer",
                "source_url": str(source.url),  # the leaderboard page itself
                "source_type": "leaderboard",
                "date_reported": f"{yyyy}-{mm}-{dd}",
                "date_fetched": fetched,
                "locator": f'table "{heading}", row "{name}", column "{head[tests]}"',
            }
            if " - " in name:
                model, setting = (x.strip() for x in name.split(" - ", 1))
                sid = SETTINGS.get(setting)
                if sid:
                    raws.append(Raw(model, fields, scaffold_id=sid))
                else:
                    raws.append(
                        Raw(
                            model,
                            fields,
                            scaffold=f"Commit0 baseline ({setting.lower()})",
                        )
                    )
            else:
                raws.append(Raw("model not stated", fields, scaffold=name))
    return raws
