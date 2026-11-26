"""Merge the ticked lines of CHANGES.md into data/ (P3.5). Nothing else changes.

`- [x] \\`id\\`` accepts a line, `- [-] \\`id\\`` rejects it for good (its id goes to
review/rejected.txt and `landscape diff` hides it), anything else is left for
later. Ticked ids are matched against the report recomputed from the current
candidates and data, so a stale report writes nothing. The new data is validated
in a temporary copy before any file in data/ is touched: all or nothing.
"""

import json
import re
import shutil
import tempfile
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import yaml

from landscape import changelog
from landscape.diff import Line, collect, split_watched
from landscape.schema import Result, load_and_validate

TICK = re.compile(r"^\s*- \[([ xX-])\] `([0-9a-f]{8}|all-others)`", re.MULTILINE)
YAML_STYLE = {"sort_keys": False, "allow_unicode": True, "width": 120}


class AcceptError(ValueError):
    pass


@dataclass
class Ticks:
    accepted: set[str] = field(default_factory=set)
    rejected: set[str] = field(default_factory=set)
    all_others: bool = False


def parse_ticks(markdown: str) -> Ticks:
    ticks = Ticks()
    for mark, line_id in TICK.findall(markdown):
        if line_id == "all-others":
            ticks.all_others = mark in "xX"
        elif mark in "xX":
            ticks.accepted.add(line_id)
        elif mark == "-":
            ticks.rejected.add(line_id)
    return ticks


def select(data, candidates, facts, ticks: Ticks, rejected_before: set[str]):
    """The lines to apply; raises if a ticked id is not in the current report."""
    lines, _, _ = collect(data, candidates, facts)
    by_id = {x.id: x for x in lines if x.key}
    unknown = sorted((ticks.accepted | ticks.rejected) - set(by_id))
    if unknown:
        raise AcceptError(
            f"ids not in the current report: {', '.join(unknown)}. "
            "Candidates or data changed since `landscape diff`; run it again."
        )
    chosen = {i: by_id[i] for i in ticks.accepted}
    if ticks.all_others:
        visible, _, _ = collect(data, candidates, facts, rejected_before)
        _, rest = split_watched(data, visible)
        chosen |= {x.id: x for x in rest if x.key and x.id not in ticks.rejected}
    return list(chosen.values())


def _number(v):
    return int(v) if isinstance(v, float) and v.is_integer() else v


def _yaml_entries(path: Path) -> list[dict]:
    text = path.read_text()
    entries = yaml.safe_load(text) or []
    if yaml.safe_dump(entries, **YAML_STYLE) != text:
        raise AcceptError(f"{path} would be reformatted on write; fix its layout first")
    return entries


def _entry(entries: list[dict], entry_id: str, path: Path) -> dict:
    for e in entries:
        if e["id"] == entry_id:
            return e
    raise AcceptError(f"{path}: no entry {entry_id}")


def apply_lines(data_dir: Path, lines: list[Line]) -> dict[str, str]:
    """New contents of each data file that changes (nothing is written here)."""
    out: dict[str, str] = {}
    rows_path = data_dir / "results.jsonl"
    rows = [x for x in rows_path.read_text().splitlines() if x.strip()]
    keys = [Result.model_validate_json(x).key() for x in rows]
    access_path, models_path = data_dir / "access.yaml", data_dir / "models.yaml"
    access = models = None
    for line in lines:
        p = line.payload
        if "result" in p:
            r = p["result"]
            row = json.dumps(r.model_dump(mode="json", exclude_none=True))
            if r.key() in keys:  # same source and date: the source corrected it
                rows[keys.index(r.key())] = row
            else:
                rows.append(row)
                keys.append(r.key())
            out["results.jsonl"] = "".join(x + "\n" for x in rows)
        elif line.kind == "price_change":
            access = access if access is not None else _yaml_entries(access_path)
            entry = _entry(access, p["target"], access_path)
            field_name = p["what"].removeprefix("price.")
            entry.setdefault("price", {})[field_name] = _number(p["fact"]["value"])
            entry["as_of"] = p["fact"]["date_fetched"]
            out["access.yaml"] = yaml.safe_dump(access, **YAML_STYLE)
        else:  # metadata_change
            models = models if models is not None else _yaml_entries(models_path)
            entry = _entry(models, p["target"], models_path)
            value = _number(p["fact"]["value"])
            group, _, key = p["what"].partition(".")
            if key:  # download_size_gb.<tag>, memory_gb.<bits>, architecture.<field>
                entry.setdefault(group, {})[key] = value
            else:
                entry[p["what"]] = value
            out["models.yaml"] = yaml.safe_dump(models, **YAML_STYLE)
    return out


def changelog_text(data_dir: Path, lines: list[Line], today: str) -> str | None:
    """data/changelog.yaml with this accept's entries on top (P6.4)."""
    if not lines:
        return None
    names = {
        e["id"]: e["name"]
        for f in ("models.yaml", "benchmarks.yaml")
        for e in yaml.safe_load((data_dir / f).read_text()) or []
    }
    access = {
        e["id"]: e["model_id"]
        for e in yaml.safe_load((data_dir / "access.yaml").read_text()) or []
    }
    new = changelog.entries(lines, names, access, today)
    path = data_dir / "changelog.yaml"
    old = _yaml_entries(path) if path.exists() else []
    return yaml.safe_dump(new + old, **YAML_STYLE)


def accept(
    data_dir: Path, lines: list[Line], dry_run: bool = False, today: str | None = None
) -> dict:
    """Validate the new data in a temporary copy, then write it unless dry_run."""
    new = apply_lines(data_dir, lines)
    log = changelog_text(data_dir, lines, today or date.today().isoformat())
    if log is not None:
        new["changelog.yaml"] = log
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "data"
        shutil.copytree(data_dir, copy)
        for name, text in new.items():
            (copy / name).write_text(text)
        _, errors = load_and_validate(copy)
        if errors:
            raise AcceptError(
                "the merged data would not validate:\n" + "\n".join(errors)
            )
    if not dry_run:
        for name, text in new.items():
            (data_dir / name).write_text(text)
    return new


def remember_rejections(path: Path, ids: set[str]) -> int:
    old = (
        path.read_text()
        if path.exists()
        else (
            "# Ids rejected in CHANGES.md ([-]); `landscape diff` hides them (P3.5).\n"
        )
    )
    known = set(re.findall(r"^([0-9a-f]{8})", old, re.MULTILINE))
    added = sorted(ids - known)
    if added:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(old + "".join(f"{i}\n" for i in added))
    return len(added)
