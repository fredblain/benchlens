"""`landscape build` (P4.1): data/ -> site/, a static page that opens with no server.

site/data.json holds everything the page needs, denormalised. site/data.js holds
the same data as `window.LANDSCAPE = …;`, because a page opened from the
filesystem (file://) may not fetch() a JSON file but may load a script. The
canonical flags (D17, D3c) are computed here so the page never re-implements them.
Output is deterministic: the same data gives byte-identical files.
"""

import json
import shutil
from datetime import date
from importlib.metadata import version
from pathlib import Path

from landscape import export, memory, method, radar
from landscape.conflicts import canonical, comparison_key, find_conflicts, group
from landscape.links import runtime_links

WEB = Path(__file__).parent / "web"
SCHEMA_VERSION = 1
REPO_URL = "https://github.com/fredblain/benchlens"
REPORT_URL = f"{REPO_URL}/issues/new?template=wrong-number.yml"  # P8.4: the issue form

# Every page carries the same footer and copyright note, as LoopLab and AlgoLab
# do on fredblain.github.io/edu/ (Fred, 2026-11-29). The pages hold a marker; the
# build fills it, so the text lives in one place and needs no script to show.
FOOTER_MARK = "<!-- site-footer -->"
COPYRIGHT = """<head>
<!--
  BenchLens. Copyright (c) 2026 Frédéric Blain.
  Data licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/),
  code under the MIT License (see LICENSE-DATA and LICENSE in the repository).
-->"""


def footer(meta: dict) -> str:
    """The footer of every page: who made it, the licences, privacy, version,
    data date, the stance (D12, D15) and where to report a wrong number."""
    as_of = date.fromisoformat(meta["as_of"]) if meta.get("as_of") else None
    when = f"Data as of {as_of.day} {as_of:%b %Y}. " if as_of else ""
    return f"""<footer class="site-footer">
<p class="site-foot">Designed and edited by <a href="https://fredblain.github.io">Frédéric Blain</a>, with drafting assistance from Claude (Anthropic).
  Data licensed under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> (each source keeps its own terms), code under the MIT License (see <a href="{REPO_URL}/blob/main/LICENSE-DATA"><code>LICENSE-DATA</code></a> and <a href="{REPO_URL}/blob/main/LICENSE"><code>LICENSE</code></a>).
  Nothing you choose here leaves your browser: no accounts, cookies or tracking.</p>
<p class="site-meta"><strong>BenchLens {version("agentic-landscape")}.</strong><span>{when}Published results, collected and checked; it recommends nothing. Licence and data-region details are as stated by providers, not legal advice. Found a wrong number?</span><span class="fbslot"><a href="{REPORT_URL}">Report it on GitHub</a> · <a href="{REPO_URL}">Source code</a></span></p>
</footer>"""


def _dump(entity) -> dict:
    return entity.model_dump(mode="json", exclude_none=True)


def _results(results: list) -> list[dict]:
    groups = group(results)
    latest = {id(r) for rows in groups.values() for r in rows}
    best = {key: canonical(rows) for key, rows in groups.items()}
    best_no_self = {
        key: canonical(rows, hide_self=True) for key, rows in groups.items()
    }
    gaps = {c.key: c.gap for c in find_conflicts(results)}
    out = []
    for r in results:
        key = comparison_key(r)
        row = _dump(r)
        row["system"] = " · ".join(filter(None, [r.model_id, r.effort, r.scaffold_id]))
        row["latest"] = id(r) in latest
        row["canonical"] = best[key] is r
        row["canonical_no_self"] = best_no_self[key] is r
        row["conflict_gap"] = gaps.get(key)
        out.append(row)
    return sorted(
        out,
        key=lambda x: (
            x["benchmark_id"],
            x["system"],
            x["metric"],
            x.get("split") or "",
            x["date_reported"],
            x["source_url"],
        ),
    )


def site_data(data: dict) -> dict:
    families = {f.id: f for f in data["families"]}
    models = {m.id: m for m in data["models"]}
    benchmarks = []
    for b in sorted(data["benchmarks"], key=lambda b: b.id):
        row = _dump(b)
        row["family_name"] = families[b.family].name
        row["succeeded_by"] = sorted(
            n.id for n in data["benchmarks"] if n.successor_of == b.id
        )
        benchmarks.append(row)
    model_rows = []
    for m in sorted(data["models"], key=lambda m: m.id):
        row = _dump(m)
        if m.base_model:
            row["base_model_name"] = models[m.base_model].name
        row["runtime_links"] = runtime_links(m)  # P4.8: same URLs as `landscape links`
        model_rows.append(row)
    dates = [r.date_fetched for r in data["results"]]
    dates += [a.as_of for a in data["access"]]
    w = data["watchlist"]
    return {
        "meta": {
            "schema_version": SCHEMA_VERSION,
            "as_of": max(dates).isoformat() if dates else None,
            "report_url": REPORT_URL,
            "counts": {
                k: len(data[k])
                for k in ("families", "benchmarks", "models", "scaffolds", "access")
            }
            | {"results": len(data["results"])},
            # D3a: the page draws radar axes with the same threshold as landscape.radar
            "radar_min_benchmarks": radar.MIN_BENCHMARKS,
            # D20: the page's memory estimate uses the same constants as landscape.memory
            "memory": {
                "bits": memory.BITS,
                "overhead": memory.OVERHEAD,
                "kv_bytes": memory.KV_BYTES,
            },
        },
        "families": [
            _dump(f) for f in sorted(data["families"], key=lambda f: f.axis_order)
        ],
        "benchmarks": benchmarks,
        "models": model_rows,
        "scaffolds": [_dump(s) for s in sorted(data["scaffolds"], key=lambda s: s.id)],
        "access": [_dump(a) for a in sorted(data["access"], key=lambda a: a.id)],
        "watchlist": w.model_dump(mode="json"),
        "sources": [
            {
                k: getattr(s, k)
                for k in ("id", "name", "kind", "trust", "numbers", "benchmarks")
            }
            | {"url": str(s.homepage or s.url), "notes": s.notes}
            for s in sorted(data.get("sources", []), key=lambda s: s.id)
        ],
        "results": _results(data["results"]),
        "glossary": [  # P7.3: alphabetical
            _dump(g)
            for g in sorted(data.get("glossary", []), key=lambda g: g.term.lower())
        ],
        "changelog": [  # P6.4: newest first; file order within a day
            _dump(e)
            for e in sorted(
                data.get("changelog", []), key=lambda e: e.date, reverse=True
            )
        ],
    }


def lecture_list(lectures: Path | None) -> list[dict]:
    """Frozen copies for course weeks (P7.4), newest first, with their data date."""
    if lectures is None or not lectures.is_dir():
        return []
    out = []
    for d in sorted(lectures.iterdir(), reverse=True):
        meta = d / "data.json"
        if d.is_dir() and meta.exists():
            as_of = json.loads(meta.read_text())["meta"].get("as_of")
            out.append({"week": d.name, "as_of": as_of})
    return out


def build(
    data: dict, out: Path, lectures: Path | None = None, frozen: str | None = None
) -> dict[str, int]:
    """Write site/ from validated data; returns file sizes in bytes.

    lectures: frozen weeks to publish under site/lectures/ (P7.4). frozen: the
    week this build is a frozen copy for (set by `landscape snapshot`).
    """
    site = site_data(data)
    site["method"] = method.examples(site)  # P7c.4: method.html's worked examples
    files = export.export(data, site["meta"]["as_of"], SCHEMA_VERSION)  # P7c.6
    site["meta"]["download"] = {
        "files": [{"name": n, "bytes": len(b)} for n, b in files.items()],
        "licence": export.LICENCE["name"],
        "licence_url": export.LICENCE["url"],
    }
    site["lectures"] = lecture_list(lectures)
    if frozen:
        site["meta"]["frozen"] = frozen
    payload = json.dumps(site, sort_keys=True, ensure_ascii=False, indent=1)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(WEB, out)
    foot = footer(site["meta"])
    for page in sorted(out.glob("*.html")):
        html = page.read_text()
        if html.count(FOOTER_MARK) != 1 or html.count("<head>") != 1:
            raise ValueError(f"{page.name}: needs one <head> and one {FOOTER_MARK}")
        page.write_text(html.replace("<head>", COPYRIGHT).replace(FOOTER_MARK, foot))
    if site["lectures"]:
        shutil.copytree(lectures, out / "lectures")
    (out / "data").mkdir()
    for name, body in files.items():
        (out / "data" / name).write_bytes(body)
    (out / "data.json").write_text(payload + "\n")
    (out / "data.js").write_text(f"window.LANDSCAPE = {payload};\n")
    return {
        str(p.relative_to(out)): p.stat().st_size
        for p in sorted(out.rglob("*"))
        if p.is_file() and p.relative_to(out).parts[0] != "lectures"
    }
