"""`landscape admit` (P6.6): held model and scaffold names become data/ entities,
in batches Fred reviews.

--draft groups the held spellings of unresolved.yaml into one proposed entry per
model or scaffold and writes a review file; the facts (name, provider, open
weights …) are filled in and checked against each entry's own page before Fred
approves. --apply merges the approved entries into data/, all or nothing.
Nothing here guesses: generic names are flagged, never mapped.
"""

import re
import shutil
import tempfile
from collections import defaultdict
from pathlib import Path

import yaml

from landscape.accept import YAML_STYLE, _yaml_entries
from landscape.identity import Resolver, UnknownName, normalise
from landscape.schema import load_and_validate

KINDS = ("model", "scaffold")
NEVER = {"undisclosed", "unknown", "n-a", "na", "none", ""}
HF = re.compile(r"^https?://huggingface\.co/[^/]+/")
# a qualifier inside a name ("gpt-5 (low verbosity/effort)") is a setting, not a model
AMBIGUOUS = re.compile(r"[()\[\]]|verbosity|effort|thinking", re.IGNORECASE)
MODEL_FIELDS = ("id", "name", "provider", "open_weights", "aliases")
SCAFFOLD_FIELDS = ("id", "name", "vendor", "open_source", "aliases", "docs_url")


class AdmitError(ValueError):
    pass


def key(name: str) -> str:
    """Grouping key: the normalised name, with a Hugging Face URL reduced to the
    repository name. Dates and sizes stay in the key, so snapshots and sizes
    remain separate models (D16)."""
    return normalise(HF.sub("", name.strip()))


def draft(data: dict, unresolved: list[dict], kinds=KINDS, min_rows=1, limit=None):
    """Proposed entries (biggest row counts first) and the names never admitted."""
    resolvers = {
        "model": Resolver("model", data["models"]),
        "scaffold": Resolver("scaffold", data["scaffolds"]),
    }
    groups: dict[tuple[str, str], dict] = {}
    never = []
    for e in unresolved:
        kind = e["kind"]
        if kind not in kinds:
            continue
        try:
            resolvers[kind].resolve(e["name"])
            continue  # admitted since this name was held
        except UnknownName:
            pass
        k = key(e["name"])
        if k in NEVER:
            never.append(f"{kind} '{e['name']}' ({e['source']}): not a {kind} name")
            continue
        g = groups.setdefault(
            (kind, k), {"spellings": set(), "sources": set(), "rows": 0}
        )
        g["spellings"].add(e["name"])
        g["sources"].add(e["source"])
        g["rows"] += e.get("rows", 0)
    entries = []
    for (kind, k), g in groups.items():
        if g["rows"] < min_rows:
            continue
        spellings = sorted(g["spellings"])
        entry = {
            "kind": kind,
            "approve": False,
            "rows": g["rows"],
            "sources": sorted(g["sources"]),
            "id": re.sub(r"-{2,}", "-", re.sub(r"[^a-z0-9.-]", "-", k)).strip("-."),
            "name": "",
        }
        if kind == "model":
            entry |= {"provider": "", "open_weights": None}
        else:
            entry |= {"vendor": "", "open_source": None, "docs_url": ""}
        entry |= {"aliases": spellings, "evidence_url": "", "note": ""}
        if any(AMBIGUOUS.search(s) for s in spellings):
            entry["note"] = "ambiguous: a setting in the name; keep held or map by hand"
        entries.append(entry)
    entries.sort(key=lambda x: (-x["rows"], x["kind"], x["id"]))
    return (entries[:limit] if limit else entries), sorted(never)


def write_draft(path: Path, entries: list[dict], never: list[str]) -> None:
    head = (
        "# Proposed entities (P6.6). Fill name and the facts from each entry's own page,\n"
        "# put that page in evidence_url, set approve: true, then `landscape admit --apply`.\n"
        "# Never admitted (not entity names):\n" + "".join(f"#   {n}\n" for n in never)
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(head + yaml.safe_dump(entries, **YAML_STYLE))


def _entity(e: dict) -> tuple[str, dict]:
    kind = e.get("kind")
    if kind not in KINDS:
        raise AdmitError(f"{e.get('id')}: kind must be model or scaffold")
    if not e.get("evidence_url"):
        raise AdmitError(f"{e.get('id')}: approved without evidence_url")
    fields = MODEL_FIELDS if kind == "model" else SCAFFOLD_FIELDS
    flag = "open_weights" if kind == "model" else "open_source"
    if not e.get("name") or e.get(flag) is None:
        raise AdmitError(f"{e.get('id')}: name and {flag} are required")
    if kind == "model" and not e.get("provider"):
        raise AdmitError(f"{e.get('id')}: provider is required")
    out = {f: e[f] for f in fields if e.get(f) not in (None, "")}
    return kind, out


def apply(data_dir: Path, review: list[dict], dry_run: bool = False) -> dict[str, str]:
    """Merge approved entries into models.yaml / scaffolds.yaml; all or nothing."""
    approved = [e for e in review if e.get("approve") is True]
    if not approved:
        return {}
    files = {"model": data_dir / "models.yaml", "scaffold": data_dir / "scaffolds.yaml"}
    current = {k: _yaml_entries(p) for k, p in files.items()}
    added = defaultdict(list)
    for e in approved:
        kind, entity = _entity(e)
        if entity["id"] in {x["id"] for x in current[kind] + added[kind]}:
            raise AdmitError(f"{entity['id']}: a {kind} with this id exists")
        added[kind].append(entity)
    new = {
        files[k].name: yaml.safe_dump(current[k] + added[k], **YAML_STYLE)
        for k in added
    }
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "data"
        shutil.copytree(data_dir, copy)
        for name, text in new.items():
            (copy / name).write_text(text)
        _, errors = load_and_validate(copy)
        if errors:
            raise AdmitError(
                "the merged data would not validate:\n" + "\n".join(errors)
            )
    if not dry_run:
        for name, text in new.items():
            (data_dir / name).write_text(text)
    return new
