"""The review report (P3.4): candidates vs data/ -> CHANGES.md. Never writes data/.

Every proposed change is one line with a checkbox and a short id, so P3.5 can
merge the ticked ones. Watched systems (D11) come first for careful review; the
rest sit in a section that can be accepted in bulk. Conflicts (D17), unresolved
names and facts we don't track yet are information only: they have no checkbox.
"""

import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import yaml

from landscape.conflicts import comparison_key, find_conflicts
from landscape.identity import normalise
from landscape.memory import bits_key
from landscape.parse import latest_snapshot
from landscape.parse.pricing import ARCH_FIELDS, PRICE_FIELDS
from landscape.schema import Result

MODEL_FIELDS = (
    "params_total",
    "params_active",
    "context_length",
    "licence",
    "download_size_gb",
    "memory_gb",
    *ARCH_FIELDS,
)
TOP_UNRESOLVED = 20
PARAMS_TOLERANCE = 0.005  # 229 vs 228.69 B is rounding, not a change


@dataclass
class Line:
    model_id: str | None  # groups the line; None for benchmark-level lines
    kind: str  # new_result, changed_score, conflict, price_change, ...
    text: str
    key: str = ""  # what the change is, for the id; empty = not tickable
    payload: dict | None = None  # what `landscape accept` applies (P3.5)

    @property
    def id(self) -> str:
        return hashlib.sha256(self.key.encode()).hexdigest()[:8]

    def render(self) -> str:
        if self.key:
            return f"- [ ] `{self.id}` {self.text}"
        return f"- {self.text}"


def load_candidates(
    folder: Path, sources: set[str] | None = None
) -> tuple[dict[str, list[Result]], list[dict]]:
    """Result candidates per source id, and pricing/metadata facts.

    With `sources`, files left behind by a removed or disabled source are ignored.
    """
    rows, facts = {}, []
    for path in sorted(folder.glob("*.jsonl")):
        source = path.name.removesuffix(".jsonl").removesuffix(".access")
        if sources is not None and source not in sources:
            continue
        lines = [x for x in path.read_text().splitlines() if x.strip()]
        if path.name.endswith(".access.jsonl"):
            facts += [json.loads(x) for x in lines]
        else:
            rows[path.stem] = [Result.model_validate_json(x) for x in lines]
    return rows, facts


def _link(url) -> str:
    return f"[source]({url})"


def _fmt(v) -> str:
    if v is None:
        return "—"
    return f"{v:g}" if isinstance(v, float | int) else str(v)


def _system(r) -> str:
    return " · ".join(filter(None, [r.model_id, r.effort, r.scaffold_id]))


def _setting(r) -> str:
    extra = ", ".join(filter(None, [r.benchmark_version, r.split, r.metric]))
    k = f", k={r.k}" if r.k else ""
    return f"**{r.benchmark_id}** ({extra}{k})"


def _who(r) -> str:
    who = "**self-reported**" if r.reported_by == "self" else r.reported_by
    return f"{who} · {r.date_reported}"


CLAIM_IGNORES = {"date_reported", "date_fetched", "source_quote", "locator"}


def claim_key(r: Result) -> str:
    """What a result line claims, for its id: dates and quote left out, so a
    re-dated or re-quoted row keeps its id and stays rejected (D21, Q3)."""
    return json.dumps(
        r.model_dump(mode="json", exclude_none=True, exclude=CLAIM_IGNORES)
    )


def result_lines(data: dict, candidates: dict[str, list[Result]], rejected=()):
    """New and changed results, plus counts of unchanged rows per source."""
    latest: dict[tuple, Result] = {}
    for r in data["results"]:
        k = (comparison_key(r), str(r.source_url))
        if k not in latest or r.date_reported > latest[k].date_reported:
            latest[k] = r
    # a board can list one system several times, once per dated submission (D4: a new
    # date is a new row): a candidate is compared with the row of its own date when we
    # have one; an older submission we do not have yet is a new row, not a change
    dated = {
        (comparison_key(r), str(r.source_url), r.date_reported): r
        for r in data["results"]
    }
    systems = {(r.model_id, r.effort, r.scaffold_id) for r in data["results"]}
    lines, proposed, unchanged = [], [], Counter()
    for source_id, rows in candidates.items():
        for r in rows:
            k = (comparison_key(r), str(r.source_url))
            old = dated.get((*k, r.date_reported))
            if old is None:
                old = latest.get(k)
                if old is not None and r.date_reported < old.date_reported:
                    old = None
            if old is not None and old.score == r.score:
                unchanged[source_id] += 1
                continue
            key = claim_key(r)
            if Line(None, "", "", key).id in rejected:
                continue
            proposed.append(r)
            if old is None:
                new = (r.model_id, r.effort, r.scaffold_id) not in systems
                tag = " · new system" if new else ""
                text = f"{_setting(r)} · {_system(r)}: {_fmt(r.score)}{tag}"
                kind = "new_result"
            else:
                text = f"{_setting(r)} · {_system(r)}: {_fmt(old.score)} → "
                text += _fmt(r.score)
                kind = "changed_score"
            text += f" · {_who(r)} · {_link(r.source_url)}"
            payload = {"result": r, "old": old}
            lines.append(Line(r.model_id, kind, text, key, payload))
    return lines, proposed, unchanged


def conflict_lines(data: dict, proposed: list[Result]) -> list[Line]:
    """Conflicts that the proposed rows would create or change (D17)."""
    before = {c.key: c.gap for c in find_conflicts(data["results"])}
    lines = []
    for c in find_conflicts(data["results"] + proposed):
        if before.get(c.key) == c.gap:
            continue
        r = c.canonical
        others = "; ".join(
            f"{_fmt(o.score)} ({_who(o)}, {_link(o.source_url)})" for o in c.others
        )
        text = (
            f"conflict on {_setting(r)} · {_system(r)}: gap {_fmt(c.gap)} points. "
            f"Canonical {_fmt(r.score)} ({_who(r)}, {_link(r.source_url)}); "
            f"also {others}"
        )
        lines.append(Line(r.model_id, "conflict", text))
    return lines


def _match_access(fact: dict, access: list):
    options = [
        a
        for a in access
        if a.model_id == fact["model_id"]
        and a.type == fact["type"]
        and str(a.source_url) == fact["source_url"]
    ]
    if len(options) > 1 and fact.get("offering"):
        named = normalise(fact["offering"])
        options = [a for a in options if named in a.id]
    return options[0] if len(options) == 1 else None


def _licence(name) -> str:
    return normalise(str(name)).removesuffix("-license").removesuffix("-licence")


def _same(field: str, old, new) -> bool:
    if field == "licence":
        return old is not None and _licence(old) == _licence(new)
    if isinstance(old, int | float) and isinstance(new, int | float):
        if field in ("params_total", "params_active"):
            return abs(old - new) <= PARAMS_TOLERANCE * max(old, new)
        return abs(old - new) < 1e-9
    return old == new


def fact_lines(data: dict, facts: list[dict]) -> list[Line]:
    """Price and model-metadata changes, and facts we don't track yet."""
    models = {m.id: m for m in data["models"]}
    lines, seen = [], set()
    for f in facts:
        tail = f"`{f['source_quote']}` · {_link(f['source_url'])}"
        field, value = f["field"], f["value"]
        if field in PRICE_FIELDS:
            option = _match_access(f, data["access"])
            if option is None:
                offering = f" ({f['offering']})" if f.get("offering") else ""
                text = (
                    f"not tracked: {f['model_id']} {f['type']}{offering} "
                    f"{field} {_fmt(value)} · {tail}"
                )
                lines.append(Line(f["model_id"], "new_access", text))
                continue
            target, old = option.id, getattr(option.price, field)
            what = f"price.{field}"
            if option.data_region:  # the page may quote another region's price
                tail += f" · check the region: this option is {option.data_region}"
        else:
            model = models[f["model_id"]]
            target, what = model.id, field
            if field in ARCH_FIELDS:
                arch = model.architecture
                old = getattr(arch, field) if arch else None
                what = f"architecture.{field}"
            elif field == "memory_gb":
                key = bits_key(f.get("quantisation"))
                if key is None:  # a size for an unnamed quantisation can't be used
                    continue
                old, what = model.memory_gb.get(key), f"memory_gb.{key}"
            else:
                old = getattr(model, field)
            if field == "download_size_gb":
                q = f.get("quantisation") or ""
                key = next((k for k in old if k.endswith(f"-{q}")), None)
                if key is None:  # sizes of other tags are other models (D16)
                    continue
                old, what = old[key], f"download_size_gb.{key}"
        if _same(field, old, value):
            continue
        if (target, what, value) in seen:
            continue
        seen.add((target, what, value))
        kind = "price_change" if field in PRICE_FIELDS else "metadata_change"
        text = f"{target} {what} {_fmt(old)} → {_fmt(value)} · {tail}"
        key = json.dumps([target, what, value, f["source_url"]])
        payload = {"fact": f, "target": target, "what": what}
        lines.append(Line(f["model_id"], kind, text, key, payload))
    return lines


def benchmark_lines(data: dict, proposed: list[Result], held: list[dict]):
    with_results = {r.benchmark_id for r in data["results"]}
    first = Counter(
        r.benchmark_id for r in proposed if r.benchmark_id not in with_results
    )
    lines = [
        Line(None, "first_results", f"**{b}**: first {n} results (listed above)")
        for b, n in sorted(first.items())
    ]
    for e in held:
        text = (
            f"held benchmark '{e['name']}' from {e['source']} ({e['rows']} rows): "
            "add it (family D3a, properties D3e) or leave it out"
        )
        lines.append(Line(None, "held_benchmark", text))
    return lines


def watched_models(watchlist) -> set[str]:
    ids = set(watchlist.models)
    for preset in watchlist.presets.values():
        ids |= set(preset.models)
    return ids


ORDER = [
    "new_result",
    "changed_score",
    "conflict",
    "price_change",
    "metadata_change",
    "new_access",
]


def _by_model(lines: list[Line]) -> list[str]:
    groups = defaultdict(list)
    for line in lines:
        groups[line.model_id].append(line)
    out = []
    for model_id in sorted(groups):
        out.append(f"\n### {model_id}\n")
        out += [
            line.render()
            for line in sorted(groups[model_id], key=lambda x: ORDER.index(x.kind))
        ]
    return out


def collect(data: dict, candidates, facts: list[dict], rejected=frozenset()):
    """Every report line (rejected ones left out), the proposed rows, unchanged."""
    results, proposed, unchanged = result_lines(data, candidates, rejected)
    lines = results + conflict_lines(data, proposed)
    lines += [x for x in fact_lines(data, facts) if x.id not in rejected]
    return lines, proposed, unchanged


def split_watched(data: dict, lines: list[Line]) -> tuple[list[Line], list[Line]]:
    watched = watched_models(data["watchlist"])
    return (
        [x for x in lines if x.model_id in watched],
        [x for x in lines if x.model_id not in watched],
    )


def load_rejected(path: Path) -> set[str]:
    if not path.exists():
        return set()
    lines = (x.split("#")[0].strip() for x in path.read_text().splitlines())
    return {x for x in lines if x}


def build_report(
    data: dict,
    candidates: dict[str, list[Result]],
    facts: list[dict],
    unresolved: list[dict],
    snapshots: Path,
    today: str,
    rejected=frozenset(),
) -> tuple[str, Counter]:
    lines, proposed, unchanged = collect(data, candidates, facts, rejected)
    mine, rest = split_watched(data, lines)
    held_benchmarks = [e for e in unresolved if e["kind"] == "benchmark"]
    names = [e for e in unresolved if e["kind"] != "benchmark"]
    bench = benchmark_lines(data, proposed, held_benchmarks)
    counts = Counter(x.kind for x in lines)

    sources = sorted(set(candidates) | {f["source_id"] for f in facts})
    dated = []
    for s in sources:
        found = latest_snapshot(snapshots, s)
        dated.append(f"{s} ({found[1]['fetched_at'][:10]})" if found else s)

    out = [
        f"# Changes proposed on {today}",
        "",
        (
            "Tick lines to accept (`[x]`), mark `[-]` to reject for good, leave or "
            "delete the rest; then run `landscape accept`. Lines without a "
            "checkbox are information only. Nothing in `data/` has changed yet."
        ),
        "",
        f"Sources: {', '.join(dated) or 'none'}",
        "",
        *(
            [f"{len(rejected)} rejected ids hidden (`review/rejected.txt`).", ""]
            if rejected
            else []
        ),
        "| | Watched | Others |",
        "| --- | --- | --- |",
    ]
    for kind in ORDER:
        a = sum(x.kind == kind for x in mine)
        b = sum(x.kind == kind for x in rest)
        if a or b:
            out.append(f"| {kind.replace('_', ' ')} | {a} | {b} |")
    out += ["", "## Watched systems"]
    out += _by_model(mine) if mine else ["", "Nothing new for watched systems."]
    out += ["", "## Other systems: accept in bulk", ""]
    if rest:
        out.append("- [ ] `all-others` accept every line in this section")
        out += _by_model(rest)
    else:
        out.append("Nothing new.")
    out += ["", "## Benchmarks", ""]
    out += [x.render() for x in bench] or ["No new benchmarks."]
    out += ["", "## Unresolved names", ""]
    if names:
        top = sorted(names, key=lambda e: -e["rows"])[:TOP_UNRESOLVED]
        out.append(
            f"{len(names)} names held in `unresolved.yaml` "
            f"({sum(e['rows'] for e in names)} rows); the top {len(top)}:"
        )
        out.append("")
        out += [
            f"- {e['kind']} '{e['name']}' · {e['source']} · {e['rows']} rows"
            for e in top
        ]
    else:
        out.append("None.")
    out += ["", "## Unchanged", ""]
    out += [f"- {s}: {n} rows already in data" for s, n in sorted(unchanged.items())]
    if not unchanged:
        out.append("None.")
    return "\n".join(out) + "\n", counts


def load_unresolved(path: Path) -> list[dict]:
    return (yaml.safe_load(path.read_text()) or []) if path.exists() else []
