"""Parsers (P3.1): a source's latest snapshot becomes candidate Result rows. Never data/.

Each board module turns a snapshot into Raw rows, spelled as the source spells them.
`resolve()` maps names through the alias tables (P1.3). A row whose model or
scaffold is unknown is held, and the name goes to unresolved.yaml for review.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from pydantic import ValidationError

from landscape.identity import Resolver, UnknownName
from landscape.parse import (
    codesign,
    commit0,
    cybergym,
    epoch,
    fea_bench,
    livebench,
    mle_bench,
    swe_bench,
    terminal_bench,
)
from landscape.schema import Result

PARSERS = {
    "swe-bench-leaderboards": swe_bench.parse,
    "terminal-bench": terminal_bench.parse,
    "mle-bench": mle_bench.parse,
    "cybergym": cybergym.parse,
    "cybergym-e2e": cybergym.parse,
    "fea-bench-leaderboard": fea_bench.parse,
    "commit0-leaderboard": commit0.parse,
    "epoch-ai": epoch.parse,
    "codesign-bench": codesign.parse,
    "livebench": livebench.parse,
}


@dataclass
class Raw:
    model: str | list[str]  # a list means a multi-model system (held, D1)
    fields: dict  # every Result field except model_id and scaffold_id
    scaffold: str | None = None  # as spelled by the source
    scaffold_id: str | None = None  # when the parser already knows the canonical id


@dataclass
class Parsed:
    candidates: list[Result] = field(default_factory=list)
    held: dict[tuple[str, str], int] = field(
        default_factory=dict
    )  # (kind, name) -> rows
    invalid: list[str] = field(default_factory=list)
    facts: list[dict] = field(default_factory=list)  # pricing and metadata (D18)
    skipped: int = 0  # facts about models we don't track


def latest_snapshot(root: Path, source_id: str) -> tuple[Path, dict] | None:
    metas = sorted((root / source_id).glob("*.meta.json"))
    if not metas:
        return None
    meta_path = metas[-1]
    day = meta_path.name.removesuffix(".meta.json")
    [content] = [p for p in meta_path.parent.glob(f"{day}.*") if p != meta_path]
    return content, json.loads(meta_path.read_text())


def resolve(raws: list[Raw], data: dict) -> Parsed:
    models = Resolver("model", data["models"])
    scaffolds = Resolver("scaffold", data["scaffolds"])
    out = Parsed()

    def hold(kind: str, name: str) -> None:
        out.held[(kind, name)] = out.held.get((kind, name), 0) + 1

    for raw in raws:
        if isinstance(raw.model, list):
            hold("multi-model", " + ".join(raw.model))
            continue
        ids = {}
        for kind, resolver, name in (
            ("model", models, raw.model),
            ("scaffold", scaffolds, raw.scaffold),
        ):
            if kind == "scaffold" and raw.scaffold_id:
                # a parser's fixed id must exist too; never pass an unknown one through
                if raw.scaffold_id in {s.id for s in data["scaffolds"]}:
                    ids[kind] = raw.scaffold_id
                else:
                    hold(kind, raw.scaffold_id)
                continue
            try:
                ids[kind] = resolver.resolve(name or "")
            except UnknownName:
                hold(kind, name or "(none)")
        if len(ids) < 2:
            continue
        try:
            out.candidates.append(
                Result.model_validate(
                    {
                        **raw.fields,
                        "model_id": ids["model"],
                        "scaffold_id": ids["scaffold"],
                    }
                )
            )
        except ValidationError as e:
            first = e.errors()[0]
            out.invalid.append(f"{raw.model}: {first['loc']}: {first['msg']}")
    return out


def parse_source(
    source,
    data: dict,
    snapshots: Path,
    engine: str = "claude",
    cache: Path = Path("candidates/.extract-cache"),
) -> Parsed | None:
    found = latest_snapshot(snapshots, source.id)
    if found is None:
        return None
    content_path, meta = found
    from landscape.parse import hf_api, pricing

    if hf_api.is_hf_api(source):  # deterministic: no LLM for plain JSON fields
        facts, skipped, invalid = hf_api.parse(
            content_path.read_bytes(), source, meta["fetched_at"][:10], data
        )
        return Parsed(invalid=invalid, facts=facts, skipped=skipped)
    if pricing.is_metadata_source(source):
        facts, skipped, invalid = pricing.parse(
            content_path.read_bytes(),
            source,
            meta["fetched_at"][:10],
            data,
            engine,
            cache,
        )
        return Parsed(invalid=invalid, facts=facts, skipped=skipped)
    if source.method == "llm-extract":
        from landscape.parse import llm_extract

        raws, held, invalid = llm_extract.parse(
            content_path.read_bytes(),
            source,
            meta["fetched_at"][:10],
            data,
            engine,
            cache,
        )
        parsed = resolve(raws, data)
        for key, n in held.items():
            parsed.held[key] = parsed.held.get(key, 0) + n
        parsed.invalid = invalid + parsed.invalid
        return parsed
    raws = PARSERS[source.id](
        content_path.read_bytes(), source, meta["fetched_at"][:10]
    )
    return resolve(raws, data)


def write_facts(path: Path, facts: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(f) + "\n" for f in facts))


def write_candidates(path: Path, rows: list[Result]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r.model_dump(mode="json", exclude_none=True)) for r in rows]
    path.write_text("".join(line + "\n" for line in lines))


def drop_unresolved(path: Path, sources: set[str]) -> None:
    """Forget the held names of sources that are no longer registered and enabled."""
    if not path.exists():
        return
    old = yaml.safe_load(path.read_text()) or []
    kept = [e for e in old if e["source"] in sources]
    if len(kept) != len(old):
        path.write_text(yaml.safe_dump(kept, sort_keys=False, allow_unicode=True))


def update_unresolved(path: Path, source_id: str, held: dict, today: str) -> None:
    """Replace this source's entries; keep other sources' and each name's first_seen."""
    old = (yaml.safe_load(path.read_text()) or []) if path.exists() else []
    first_seen = {(e["kind"], e["name"], e["source"]): e["first_seen"] for e in old}
    entries = [e for e in old if e["source"] != source_id]
    for (kind, name), rows in sorted(held.items(), key=lambda kv: (-kv[1], kv[0])):
        entries.append(
            {
                "kind": kind,
                "name": name,
                "source": source_id,
                "rows": rows,
                "first_seen": first_seen.get((kind, name, source_id), today),
            }
        )
    path.write_text(yaml.safe_dump(entries, sort_keys=False, allow_unicode=True))
