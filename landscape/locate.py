"""`landscape locate` (P7c.2): give every result row in data/ a locator, the place in
its source where the number was read.

Extracted rows already carry their quote, which becomes the locator. For rows parsed
from a board, every saved snapshot of every parsed source is read again with today's
parser (which now writes locators), and a data row takes the locator of the parsed
row that is the same claim: same system and setting (D17's comparison key), same
source URL, same report date and same score. Nothing is guessed: a row with no such
match is listed and left without a locator.
"""

import json
from pathlib import Path

from landscape.conflicts import comparison_key
from landscape.parse import PARSERS, resolve


def _key(r) -> tuple:
    return (comparison_key(r), str(r.source_url), str(r.date_reported), float(r.score))


def snapshot_locators(data: dict, snapshots: Path) -> dict[tuple, str]:
    found: dict[tuple, str] = {}
    for source in data["sources"]:
        if not source.numbers or source.id not in PARSERS:
            continue
        for meta in sorted((snapshots / source.id).glob("*.meta.json")):
            day = meta.name.removesuffix(".meta.json")
            [content] = [p for p in meta.parent.glob(f"{day}.*") if p != meta]
            fetched = json.loads(meta.read_text())["fetched_at"][:10]
            raws = PARSERS[source.id](content.read_bytes(), source, fetched)
            for row in resolve(raws, data).candidates:
                if row.locator:
                    found.setdefault(_key(row), row.locator)
    return found


def locate(data: dict, snapshots: Path) -> tuple[dict[int, str], list]:
    """{index in data["results"]: locator} for rows missing one, and the rows left over."""
    found = snapshot_locators(data, snapshots)
    filled, missing = {}, []
    for i, r in enumerate(data["results"]):
        if r.locator:
            continue
        loc = f'"{r.source_quote}"' if r.source_quote else found.get(_key(r))
        if loc:
            filled[i] = loc
        else:
            missing.append(r)
    return filled, missing


def write(data_dir: Path, data: dict, filled: dict[int, str]) -> None:
    rows = []
    for i, r in enumerate(data["results"]):
        if i in filled:
            r = r.model_copy(update={"locator": filled[i]})
        rows.append(json.dumps(r.model_dump(mode="json", exclude_none=True)) + "\n")
    (data_dir / "results.jsonl").write_text("".join(rows))
