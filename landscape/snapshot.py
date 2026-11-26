"""`landscape snapshot <week>` (P7.4): a frozen, dated copy of the whole site
for a course week, so lecture slides can cite fixed numbers.

The copy lives in lectures/<week>/ (committed); `landscape build` publishes
lectures/ under site/lectures/. Every page of a frozen copy carries a banner.
"""

import json
import re
from datetime import date
from pathlib import Path

from landscape.build import build

WEEK = re.compile(r"^(\d{4})-W(\d{2})$")


class SnapshotError(ValueError):
    pass


def check_week(week: str) -> str:
    m = WEEK.match(week)
    if not m:
        raise SnapshotError(f"'{week}' is not an ISO week like 2027-W06")
    try:
        date.fromisocalendar(int(m[1]), int(m[2]), 1)
    except ValueError:
        raise SnapshotError(f"{week}: {m[1]} has no week {int(m[2])}") from None
    return week


def banner(week: str, as_of: str | None) -> str:
    data = f", data as of {as_of}" if as_of else ""
    return (
        f'<p class="frozen" role="note"><b>Frozen copy for course week {week}</b>{data}. '
        "The numbers here do not change. "
        '<a href="../../index.html">Live page</a></p>'
    )


def snapshot(data: dict, week: str, root: Path, force: bool = False) -> Path:
    check_week(week)
    out = root / week
    if out.exists() and not force:
        raise SnapshotError(f"{out} exists; pass --force to replace it")
    build(data, out, lectures=None, frozen=week)
    as_of = json.loads((out / "data.json").read_text())["meta"].get("as_of")
    note = banner(week, as_of)
    for page in sorted(out.glob("*.html")):
        html = page.read_text()
        html = re.sub(
            r'(<div class="wrap[^"]*">)', lambda m: m[1] + "\n" + note, html, count=1
        )
        page.write_text(html)
    return out
