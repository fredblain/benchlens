"""The page renders from the data and its controls work, opened from file:// (P4.3-P4.8)."""

import itertools
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from landscape.build import build
from landscape.conflicts import canonical, group
from landscape.links import panel_links
from landscape.memory import estimate
from landscape.schema import ChangelogEntry, Model, Result, load_and_validate

CANDIDATES = [
    os.environ.get("CHROMIUM", ""),
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("chromium") or "",
    shutil.which("google-chrome") or "",
]
BROWSER = next((c for c in CANDIDATES if c and Path(c).exists()), None)
needs_browser = pytest.mark.skipif(
    BROWSER is None, reason="no Chromium or Chrome found (set CHROMIUM)"
)
DATA = load_and_validate(Path("data"), Path("sources.yaml"))[0]


def latest_rows(data=None):
    """Rows the results table shows: each source's latest row (older ones are history, D4)."""
    from landscape.build import site_data

    return [r for r in site_data(data or DATA)["results"] if r["latest"]]


# Runs in a harness page next to an iframe of the site; the results are written
# into <pre id="out"> as JSON, which --dump-dom then prints.
SCRIPT = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument, out = {};
  const rows = () => [...d.querySelectorAll("#results-body tbody tr")].map((tr) => ({
    model: tr.querySelector(".m").textContent,
    score: parseFloat(tr.querySelector(".val").textContent),
    by: tr.children[3].textContent,
  }));
  const header = (label) =>
    [...d.querySelectorAll("button.sort")].find((b) => b.textContent.startsWith(label));
  const toggle = (sel) => {
    const x = d.querySelector(sel); x.checked = !x.checked; x.dispatchEvent(new Event("change"));
  };
  const cards = () => [...d.querySelectorAll("#directory article")].map((a) => ({
    id: a.id.replace("bench-", ""),
    retired: a.classList.contains("retired"),
    labels: [...a.querySelectorAll("dt")].map((x) => x.textContent),
    text: a.textContent,
    top: [...a.querySelectorAll("ol.top li")].map((li) => ({
      model: li.querySelector(".m").textContent, score: parseFloat(li.querySelector(".val").textContent),
    })),
  }));
  toggle("#show-all");
  out.all = rows();
  out.cards = cards();
  header("Score").click(); out.scoreDown = rows();
  header("Score").click(); out.scoreUp = rows();
  header("System").click(); out.bySystem = rows().map((r) => r.model);
  toggle("#hide-self"); out.noSelf = rows(); out.noSelfCount = d.getElementById("count").textContent;
  out.cardsNoSelf = cards();
  toggle("#hide-self");
  const t = d.getElementById("text");
  t.value = "opus 4.6"; t.dispatchEvent(new Event("input")); out.opus = rows();
  t.value = ""; t.dispatchEvent(new Event("input"));
  out.headers = [...d.querySelectorAll("#results-body th")].map((th) => th.textContent.trim());
  out.text = d.getElementById("results-body").textContent;
  d.querySelector("#bench-swe-bench-verified button.show").click();
  out.shown = [...d.querySelectorAll("#results-body tbody tr td.bench")].map((td) => td.textContent);
  out.find = d.getElementById("text").value;
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


def chromium(*args: str) -> str:
    # Chromium on macOS may exit with status 2 from a teardown watchdog after
    # printing the page, so the output is checked instead of the exit code.
    out = subprocess.run(
        [BROWSER, "--headless", "--disable-gpu", *args],
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    ).stdout
    assert "</html>" in out, "Chromium printed no page"
    return out


def drive(site: Path, tmp_path: Path, script: str = SCRIPT, hash: str = "") -> dict:
    harness = tmp_path / "harness.html"
    page = (site / "index.html").as_uri()
    harness.write_text(
        '<!doctype html><body><pre id="out"></pre>'
        f'<iframe id="f" src="{page}{hash}" width="1200" height="800"></iframe>'
        f'<script>const PAGE = "{page}";{script}</script></body>'
    )
    dom = chromium(
        "--allow-file-access-from-files",
        "--virtual-time-budget=5000",
        "--dump-dom",
        harness.as_uri(),
    )
    raw = re.search(r'<pre id="out">(.*?)</pre>', dom, re.DOTALL).group(1)
    return json.loads(
        raw.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    )


@needs_browser
def test_every_section_renders_from_data(tmp_path):
    build(DATA, tmp_path / "site")
    dom = chromium("--dump-dom", (tmp_path / "site" / "index.html").as_uri())
    summary = re.search(r'id="summary">(.*?)</p>', dom).group(1)
    assert "Data as of <b>" in summary
    assert f"{len(DATA['results'])} results" in summary
    preset = DATA["watchlist"].presets[DATA["watchlist"].default_preset].models
    expected = sum(1 for r in DATA["results"] if r.model_id in preset)
    body = dom.split('id="results-body"')[1].split("</table>")[0]
    assert body.count("<tr>") - 1 == expected  # minus the header row
    assert dom.count('class="entry') == len(
        DATA["benchmarks"]
    )  # older versions are "entry retired"
    sources = dom.split('id="source-list"')[1].split("</ul>")[0]
    assert sources.count("<li>") == len(DATA["sources"])
    changes = dom.split('id="changes"')[1].split("</section>")[0]
    latest = DATA["changelog"][0]
    assert latest.text in re.sub("<[^>]+>", "", changes)  # P6.4: the last run is shown
    assert changes.index(str(latest.date)) < changes.index(
        str(DATA["changelog"][-1].date)
    )


@needs_browser
def test_sorting_self_reported_filter_and_text_filter(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path)
    assert len(out["all"]) == len(latest_rows())
    down = [r["score"] for r in out["scoreDown"]]
    assert down == sorted(down, reverse=True)
    up = [r["score"] for r in out["scoreUp"]]
    assert up == sorted(up)
    blocks = [
        m for i, m in enumerate(out["bySystem"]) if out["bySystem"][i - 1 : i] != [m]
    ]
    assert len(blocks) == len(set(blocks))  # each model's variants sit together
    shown = latest_rows()
    n_self = sum(1 for r in shown if r["reported_by"] == "self")
    assert len(out["noSelf"]) == len(shown) - n_self
    assert all(r["by"] != "self-reported" for r in out["noSelf"])
    assert "self-reported hidden" in out["noSelfCount"]
    assert out["opus"]
    # the Find box also matches sources, so a model name with its version is used
    assert all(r["model"] == "Claude Opus 4.6" for r in out["opus"])
    headers = [h.rstrip(" ▲▼") for h in out["headers"]]
    assert headers[:3] == ["System", "Benchmark", "Score (%)"]


@needs_browser
def test_conflict_note_and_reliability_column(tmp_path):
    board = next(r for r in DATA["results"] if r.benchmark_id == "swe-bench-verified")
    base = board.model_dump(mode="json", exclude_none=True)
    vendor = Result.model_validate(
        {
            **base,
            "score": board.score + 3,
            "reported_by": "self",
            "source_type": "blog",
            "source_url": "https://example.org/launch",
        }
    )
    passk = Result.model_validate({**base, "metric": "pass^k", "k": 5, "score": 41.0})
    build({**DATA, "results": [*DATA["results"], vendor, passk]}, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path)
    assert "Reliability" in out["headers"]
    assert "pass^5 41" in out["text"]
    assert "differs from the canonical score" in out["text"]
    assert "other sources differ by up to 3" in out["text"]
    assert len(out["all"]) == len(latest_rows()) + 1  # pass^k is a column, not a row


LABELS = [
    "Family", "What it asks", "Example", "A score means", "Caveats", "Checked against",
    "Size", "Graded by", "Built as", "Primary metric",
    "Status", "Lineage", "Top systems", "Results", "Homepage",
]  # fmt: skip


def top3(results, benchmark, hide_self=False):
    best = {}
    for rows in group(results).values():
        r = canonical(rows, hide_self=hide_self)
        if r is None or r.benchmark_id != benchmark.id:
            continue
        if r.metric != benchmark.primary_metric:
            continue
        system = (r.model_id, r.effort, r.scaffold_id)
        if system not in best or r.score > best[system]:
            best[system] = r.score
    return sorted(best.values(), reverse=True)[:3]


@needs_browser
def test_every_benchmark_has_a_card_with_top_systems(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path)
    assert sorted(c["id"] for c in out["cards"]) == sorted(
        b.id for b in DATA["benchmarks"]
    )
    for c in out["cards"]:
        assert c["labels"] == LABELS, c["id"]
    swe = next(b for b in DATA["benchmarks"] if b.id == "swe-bench-verified")
    card = next(c for c in out["cards"] if c["id"] == swe.id)
    no_self = next(c for c in out["cardsNoSelf"] if c["id"] == swe.id)
    assert [t["score"] for t in card["top"]] == top3(DATA["results"], swe)
    assert [t["score"] for t in no_self["top"]] == top3(
        DATA["results"], swe, hide_self=True
    )
    assert out["find"] == swe.name
    assert out["shown"] and all(swe.name in t for t in out["shown"])


@needs_browser
def test_lineage_links_and_saturating_card(tmp_path):
    old = next(b for b in DATA["benchmarks"] if b.id == "swe-bench-verified")
    dump = old.model_dump(mode="json", exclude_none=True)
    new = type(old).model_validate(
        {
            **dump,
            "id": "swe-bench-next",
            "name": "SWE-bench Next",
            "successor_of": old.id,
        }
    )
    sat = type(old).model_validate(
        {
            **dump,
            "id": "sat",
            "name": "Sat Bench",
            "lineage": "sat",
            "status": "saturating",
        }
    )
    board = next(r for r in DATA["results"] if r.benchmark_id == old.id)
    leader = Result.model_validate(
        {
            **board.model_dump(mode="json", exclude_none=True),
            "effort": "synthetic",
            "score": 99.0,
            "reported_by": "self",
            "source_type": "blog",
            "source_url": "https://example.org/launch",
        }
    )
    build(
        {
            **DATA,
            "benchmarks": [*DATA["benchmarks"], new, sat],
            "results": [*DATA["results"], leader],
        },
        tmp_path / "site",
    )
    out = drive(tmp_path / "site", tmp_path)
    cards = {c["id"]: c for c in out["cards"]}
    no_self = {c["id"]: c for c in out["cardsNoSelf"]}
    assert cards[old.id]["top"][0]["score"] == 99.0  # the self-reported leader
    assert (
        no_self[old.id]["top"][0]["score"] != 99.0
    )  # gone when self-reported is hidden
    assert "succeeded by SWE-bench Next" in cards[old.id]["text"]
    assert "successor of SWE-bench Verified" in cards["swe-bench-next"]["text"]
    assert cards[old.id]["retired"] and cards["sat"]["retired"]
    assert "not used in radar scores" in cards["sat"]["text"]
    assert not cards["swe-bench-next"]["retired"]
    assert "first in its line" in cards["commit0"]["text"]


# P4.6: the view is read back from a fresh page opened on the copied hash.
VIEW = """
const snap = (d) => ({
  rows: [...d.querySelectorAll("#results-body tbody tr")].map((tr) => tr.textContent),
  count: d.getElementById("count").textContent,
  preset: d.getElementById("preset").value,
  models: [...d.querySelectorAll("#models input:checked")].map((x) => x.value),
  families: [...d.querySelectorAll("#families input:checked")].map((x) => x.value),
  hideSelf: d.getElementById("hide-self").checked,
  one: d.getElementById("canonical-only").checked,
  text: d.getElementById("text").value,
  note: d.getElementById("hash-note").hidden ? "" : d.getElementById("hash-note").textContent,
  req: d.getElementById("req-out").textContent,
  ranked: [...d.querySelectorAll("#r-ranked tbody tr")].map((tr) => [...tr.children].map((td) => td.textContent)),
  unknown: d.getElementById("r-unknown") ? d.getElementById("r-unknown").textContent : "",
  excluded: d.getElementById("r-excluded") ? d.getElementById("r-excluded").textContent : "",
});
const f = document.getElementById("f"), out = {};
f.onload = () => {
  const d = f.contentDocument, w = f.contentWindow;
  out.startHash = w.location.hash;
  out.start = snap(d);
  if (typeof ACT === "function") ACT(d);
  out.hash = w.location.hash;
  out.before = snap(d);
  const g = document.createElement("iframe");
  g.width = 1200; g.height = 800;
  g.onload = () => {
    out.after = snap(g.contentDocument);
    out.afterHash = g.contentWindow.location.hash;
    document.getElementById("out").textContent = JSON.stringify(out);
  };
  g.src = PAGE + out.hash;
  document.body.append(g);
};
"""

ACT = """
function ACT(d) {
  const change = (sel, value) => {
    const x = d.querySelector(sel);
    if (x.type === "checkbox") x.checked = value; else x.value = value;
    x.dispatchEvent(new Event(x.type === "text" || x.type === "search" ? "input" : "change"));
  };
  change("#preset", "teaching");
  change('#models input[value="minimax-m2-5"]', false);
  for (const x of d.querySelectorAll("#families input")) if (x.value !== "issue-resolution") change(`#families input[value="${x.value}"]`, false);
  change("#hide-self", true);
  change("#text", "opus");
  const score = () => [...d.querySelectorAll("button.sort")].find((b) => b.textContent.startsWith("Score"));
  score().click(); score().click();
  change("#canonical-only", true);
}
"""


@needs_browser
def test_copied_hash_reproduces_the_view(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, ACT + VIEW)
    assert out["startHash"] == ""  # the default view has an empty hash
    before, after = out["before"], out["after"]
    assert before["rows"], "the chosen view should show some rows"
    assert after == before
    assert out["afterHash"] == out["hash"]
    for part in (
        "p=teaching",
        "m=",
        "fam=issue-resolution",
        "self=0",
        "q=opus",
        "sort=-score",
        "one=1",
    ):
        assert part in out["hash"], part
    assert before["preset"] == "teaching"
    assert "minimax-m2-5" not in before["models"]


@needs_browser
def test_unknown_ids_in_a_link_are_dropped_with_a_note(tmp_path):
    build(DATA, tmp_path / "site")
    hash = "#v=1&m=claude-opus-4-5,no-such-model&fam=nope&sort=-score"
    out = drive(tmp_path / "site", tmp_path, VIEW, hash)
    assert out["start"]["models"] == ["claude-opus-4-5"]
    assert "1 model that is no longer tracked (no-such-model)" in out["start"]["note"]
    assert "Unknown families were ignored (nope)" in out["start"]["note"]
    assert "no-such-model" not in out["hash"]  # the page rewrites the hash without them


@needs_browser
def test_empty_hash_gives_the_default_view(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, VIEW)
    watch = DATA["watchlist"]
    assert out["start"]["preset"] == watch.default_preset
    assert sorted(out["start"]["models"]) == sorted(
        watch.presets[watch.default_preset].models
    )
    assert out["start"]["note"] == ""
    assert out["hash"] == ""


# P4.7: the requirements panel on synthetic models (D13, D20).
def synthetic():
    board = next(r for r in DATA["results"] if r.benchmark_id == "swe-bench-verified")
    base = {"provider": "x", "release_date": "2026-06-01"}
    specs = [
        ("tiny-14b", "Tiny 14B", {"open_weights": True, "licence_type": "permissive", "params_total": 14,
                                  "architecture": {"layers": 48, "kv_heads": 8, "head_dim": 128}}, 50.0),
        ("big-70b", "Big 70B", {"open_weights": True, "licence_type": "permissive", "params_total": 70}, 60.0),
        ("closed-x", "Closed X", {"open_weights": False, "licence_type": "proprietary"}, 70.0),
        ("nolic-7b", "Nolic 7B", {"open_weights": True, "params_total": 7}, 40.0),
    ]  # fmt: skip
    models, results = [], []
    for mid, name, extra, score in specs:
        models.append(Model.model_validate({"id": mid, "name": name, **base, **extra}))
        row = board.model_dump(mode="json", exclude_none=True)
        results.append(Result.model_validate({**row, "model_id": mid, "score": score}))
    return (
        {
            **DATA,
            "models": [*DATA["models"], *models],
            "results": [*DATA["results"], *results],
        },
        models[0],
        board,
    )


@needs_browser
def test_requirements_rank_open_permissive_models_that_fit(tmp_path):
    data, tiny, board = synthetic()
    build(data, tmp_path / "site")
    hash = "#v=1&ow2=1&lic=permissive&mem=16&quant=4-bit&rank=family:issue-resolution"
    start = drive(tmp_path / "site", tmp_path, VIEW, hash)["start"]
    [row] = start["ranked"]  # only the 14B model fits
    assert row[1] == "Tiny 14B"
    assert row[2] == f"{tiny.params_total:g}B"  # size column
    scaffold = next(s.name for s in DATA["scaffolds"] if s.id == board.scaffold_id)
    assert scaffold in row[3]  # the best system names its scaffold
    in_family = [
        b
        for b in DATA["benchmarks"]
        if b.family == "issue-resolution"
        and b.status == "active"
        and not any(n.successor_of == b.id for n in DATA["benchmarks"])
    ]
    assert row[5] == f"1/{len(in_family)} benchmarks"  # coverage of the family
    assert (
        row[6] == f"{estimate(tiny, '4-bit', 32_000).gb} GB (estimate)"
    )  # page = Python
    assert (
        "Big 70B: needs at least 39.4 GB at 4-bit (weights alone)" in start["excluded"]
    )
    assert "Closed X: closed weights" in start["excluded"]
    assert "Nolic 7B: licence type not stated" in start["unknown"]
    assert "ranked on 1 shared benchmark" in start["req"]


ACT_REQ = """
function ACT(d) {
  const change = (sel, value, ev) => {
    const x = d.querySelector(sel);
    if (x.type === "checkbox") x.checked = value; else x.value = value;
    x.dispatchEvent(new Event(ev || "change"));
  };
  change("#r-ow", true);
  change("#r-lic", "permissive");
  change("#r-mem", "16", "input");
  change("#r-ctx", "8000");
  change("#r-rank", "mean");
  d.getElementById("r-use-selection").click();
}
"""


@needs_browser
def test_requirements_round_trip_through_the_hash(tmp_path):
    data, _, _ = synthetic()
    build(data, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, ACT_REQ + VIEW)
    for part in (
        "ow2=1",
        "lic=permissive",
        "mem=16",
        "ctx=8000",
        "rank=mean",
        "m=tiny-14b",
    ):
        assert part in out["hash"], part
    assert out["before"]["models"] == ["tiny-14b"]  # "Use as selection"
    assert out["after"] == out["before"]


# P4.8: next steps for every model (D15).
NEXT = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument;
  const all = d.getElementById("show-all"); all.checked = true; all.dispatchEvent(new Event("change"));
  const blocks = [...d.querySelectorAll("#next .next-block")].map((b) => ({
    id: b.id.replace("next-", ""),
    rows: [...b.querySelectorAll("ul.access li")].map((li) => ({
      type: li.dataset.type,
      sentence: li.querySelector(".sentence").textContent,
      hrefs: [...li.querySelectorAll("a")].map((a) => a.href),
    })),
    harnesses: [...b.querySelectorAll(".harnesses a")].map((a) => a.href),
    text: b.textContent,
  }));
  const notice = d.getElementById("next-notice").textContent;
  document.getElementById("out").textContent = JSON.stringify({ blocks, notice });
};
"""


@needs_browser
def test_next_steps_show_access_and_links_for_every_model(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, NEXT)
    blocks = {b["id"]: b for b in out["blocks"]}
    assert set(blocks) == {m.id for m in DATA["models"]}
    known = set(panel_links(DATA))
    for m in DATA["models"]:
        block = blocks[m.id]
        options = [a for a in DATA["access"] if a.model_id == m.id]
        assert len(block["rows"]) == len(options), m.id
        if not options:
            assert "No access option recorded yet." in block["text"]
        for row in block["rows"]:
            assert row["sentence"], m.id
            external = {h for h in row["hrefs"] if h.startswith("http")}
            assert external and external <= known, (m.id, row["hrefs"])
            guide = [h for h in row["hrefs"] if h.endswith("/run-locally.html")]
            assert len(guide) == (row["type"] == "local"), (m.id, row["hrefs"])  # P7.5
        assert set(block["harnesses"]) <= known
    local = next(r for r in blocks["deepseek-r1"]["rows"] if r["type"] == "local")
    assert "Ollama: deepseek-r1:671b" in local["sentence"]
    assert "https://ollama.com/library/deepseek-r1:671b" in local["hrefs"]
    api = next(r for r in blocks["claude-opus-5-5"]["rows"] if r["type"] == "api")
    assert (
        "USD 4 per million input tokens, USD 20 per million output tokens"
        in api["sentence"]
    )
    assert "not legal advice" in out["notice"]


# P5.1: radar of family profiles (D3a, D5).
RADAR = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument;
  const canvas = d.querySelector("#radar-box canvas");
  const table = [...d.querySelectorAll("#main-profile tbody tr")].map((tr) => [...tr.children].map((c) => c.textContent));
  const off = d.getElementById("radar-off").textContent;
  const notYet = [...d.querySelectorAll("#radar-not-yet li")].map((li) => li.textContent);
  document.getElementById("out").textContent = JSON.stringify({
    radar: canvas ? JSON.parse(canvas.dataset.series) : null, table, off, notYet,
  });
};
"""


def radar_data():
    tb = next(b for b in DATA["benchmarks"] if b.id == "terminal-bench-4-1")
    cz = next(b for b in DATA["benchmarks"] if b.id == "commit0")
    extra = [
        type(tb).model_validate({**tb.model_dump(mode="json", exclude_none=True),
                                 "id": "term-two", "name": "Term Two", "lineage": "term-two"}),
        type(cz).model_validate({**cz.model_dump(mode="json", exclude_none=True),
                                 "id": "build-two", "name": "Build Two", "lineage": "build-two"}),
    ]  # fmt: skip
    board = next(r for r in DATA["results"] if r.benchmark_id == "swe-bench-verified")
    row = board.model_dump(mode="json", exclude_none=True)
    models = [
        Model.model_validate(
            {"id": m, "name": n, "provider": "x", "open_weights": False}
        )
        for m, n in (("sys-a", "System A"), ("sys-b", "System B"))
    ]
    scores = {
        "sys-a": {"swe-bench-verified": 76.0, "swe-bench-pro": 50.0, "terminal-bench-4-1": 10.0, "term-two": 12.0},
        "sys-b": {"swe-bench-verified": 30.0, "swe-bench-pro": 20.0, "terminal-bench-4-1": 95.0,  # above every real score
                  "term-two": 80.0, "commit0": 18.0},
    }  # fmt: skip
    by_id = {b.id: b for b in [*DATA["benchmarks"], *extra]}
    results = [
        Result.model_validate({**row, "model_id": m, "benchmark_id": b, "benchmark_version": by_id[b].version,
                               "metric": by_id[b].primary_metric, "score": s, "split": None,
                               "source_url": f"https://example.org/{b}"})
        for m, per in scores.items() for b, s in per.items()
    ]  # fmt: skip
    return {
        **DATA,
        "benchmarks": [*DATA["benchmarks"], *extra],
        "models": [*DATA["models"], *models],
        "results": [*DATA["results"], *results],
    }


@needs_browser
def test_radar_shows_different_shapes_and_gaps(tmp_path):
    data = radar_data()
    build(data, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, RADAR, "#v=1&m=sys-a,sys-b&lv=system")
    radar = out["radar"]
    flat = [" ".join(x) if isinstance(x, list) else x for x in radar["labels"]]
    replaced = {b.successor_of for b in data["benchmarks"] if b.successor_of}
    with_bench = {
        b.family
        for b in data["benchmarks"]
        if b.status == "active" and b.id not in replaced
    }
    assert flat == [  # one active benchmark makes an axis (Fred, 2026-11-26)
        f.name
        for f in sorted(data["families"], key=lambda f: f.axis_order)
        if f.on_radar is not False and f.id in with_bench
    ]
    assert "Issue resolution" in flat and "Data, ML and scientific code" in flat
    series = {s["key"].split("~")[0]: s for s in radar["series"]}
    a, b = series["sys-a"]["data"], series["sys-b"]["data"]
    assert a[3] is not None and a[2] is None  # A has no build result: a gap, not a zero
    assert series["sys-a"]["coverage"][2] == [0, 2]
    assert max(range(5), key=lambda i: a[i] or 0) == 0  # A: issue resolution
    assert max(range(5), key=lambda i: b[i] or 0) == 3  # B: terminal
    assert series["sys-b"]["coverage"][2] == [1, 2]
    rows = {r[0].strip(): r for r in out["table"]}
    a_row = next(v for k, v in rows.items() if k.startswith("System A"))
    assert a_row[3].startswith("— · 0/2")
    issue_n = len(
        [
            b
            for b in data["benchmarks"]
            if b.family == "issue-resolution" and b.id not in replaced
        ]
    )
    assert a_row[1].startswith(f"{round(a[0])}% · 2/{issue_n}")


@needs_browser
def test_radar_draws_on_real_data(tmp_path):
    """Fred, 2026-11-26: one active benchmark makes an axis, so real data has a radar."""
    from landscape.radar import radar_families

    axes = radar_families(DATA["families"], DATA["benchmarks"])
    assert len(axes) >= 3
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, RADAR)
    assert out["radar"] is not None
    assert len(out["radar"]["labels"]) == len(axes)  # labels may be wrapped
    assert out["notYet"] == []
    assert "needs at least 3 families" not in out["off"]
    assert out["table"]  # the table is always there


# P5.2: same model, different harnesses (D1).
MODEL_VIEW = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument;
  const rows = (id) => [...d.querySelectorAll(`#${id} tbody tr`)].map((tr) => [...tr.children].map((c) => c.textContent.trim()));
  const canvas = d.querySelector("#model-radar-box canvas");
  const out = {
    model: d.getElementById("hm").value,
    checked: [...d.querySelectorAll("#hs input:checked")].map((x) => x.value),
    raw: rows("model-raw-table"),
    head: [...d.querySelectorAll("#model-raw-table thead th")].map((th) => th.textContent.trim()),
    radar: canvas ? JSON.parse(canvas.dataset.series) : null,
  };
  if (typeof ACT === "function") {
    ACT(d);
    out.hash = f.contentWindow.location.hash;
    out.checkedAfter = [...d.querySelectorAll("#hs input:checked")].map((x) => x.value);
  }
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


OPUS_45 = ",".join(
    f"claude-opus-4-5~{e}~{s}"
    for e, s in (
        ("high", "mini-swe-agent-v2"),
        ("medium", "mini-swe-agent-v1"),
        ("no thinking", "unspecified"),
    )
)


@needs_browser
def test_same_model_view_shows_the_harness_effect(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(
        tmp_path / "site", tmp_path, MODEL_VIEW, "#v=1&hm=claude-opus-4-5&hs=" + OPUS_45
    )
    assert out["model"] == "claude-opus-4-5"
    assert len(out["checked"]) == 3
    col = out["head"].index("SWE-bench Verified")
    by_label = {r[0]: r[col] for r in out["raw"]}
    assert by_label["mini-SWE-agent 2.x, high"] == "76.8"
    assert by_label["mini-SWE-agent 1.x, medium"] == "74.4"
    assert (
        by_label["harness not stated, no thinking"] == "80.9"
    )  # the vendor's own number (P5.3)
    assert by_label["Spread (points)"] == "6.5"


@needs_browser
def test_same_model_radar_draws_one_polygon_per_harness(tmp_path):
    data = radar_data()
    sys_b = [r for r in data["results"] if r.model_id == "sys-b"]
    moved = [
        Result.model_validate(
            {**r.model_dump(), "model_id": "sys-a", "scaffold_id": "codex"}
        )
        for r in sys_b
    ]
    data = {**data, "results": [*data["results"], *moved]}
    build(data, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, MODEL_VIEW, "#v=1&hm=sys-a")
    series = out["radar"]["series"]
    assert len(series) == 2
    tops = {max(range(3), key=lambda i: s["data"][i] or 0) for s in series}
    assert tops == {
        0,
        2,
    }  # one harness peaks on issue resolution, the other on terminal


ACT_MODEL = """
function ACT(d) {
  const box = d.querySelector("#hs input:checked");
  box.checked = false;
  box.dispatchEvent(new Event("change"));
}
"""


@needs_browser
def test_same_model_choice_round_trips_through_the_hash(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(
        tmp_path / "site",
        tmp_path,
        ACT_MODEL + MODEL_VIEW,
        "#v=1&hm=claude-opus-4-5&hs=" + OPUS_45,
    )
    assert "hm=claude-opus-4-5" in out["hash"] and "hs=" in out["hash"]
    assert len(out["checkedAfter"]) == 2
    again = drive(tmp_path / "site", tmp_path, MODEL_VIEW, out["hash"])
    assert sorted(again["checked"]) == sorted(out["checkedAfter"])


# P5.3: who reported what (D1, D2, D17).
WHO = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument;
  const rows = [...d.querySelectorAll("#who-table tbody tr:not(.earlier-h)")].map((tr) =>
    [...tr.children].map((c) => c.textContent.trim()));
  document.getElementById("out").textContent = JSON.stringify({
    b: d.getElementById("who-b").value, m: d.getElementById("who-m").value,
    summary: d.getElementById("who-summary").textContent, rows,
    groups: d.getElementById("who-groups") ? d.getElementById("who-groups").textContent : "",
    body: d.getElementById("who-body").textContent,
  });
};
"""


@needs_browser
def test_who_reported_what_shows_board_and_vendor(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(
        tmp_path / "site",
        tmp_path,
        WHO,
        "#v=1&db=swe-bench-verified&dm=claude-opus-4-5",
    )
    assert (out["b"], out["m"]) == ("swe-bench-verified", "claude-opus-4-5")
    by_score = {r[1].split()[0]: r for r in out["rows"]}
    vendor, board = by_score["80.9"], by_score["76.8"]
    assert vendor[2:6] == [
        "self-reported",
        "model card",
        "harness not stated",
        "no thinking",
    ]
    assert vendor[7] == "2025-11-24" and vendor[8] == "anthropic.com"
    assert board[2:6] == [
        "benchmark maintainer",
        "leaderboard",
        "mini-SWE-agent 2.x",
        "high",
    ]
    assert board[8] == "swebench.com"
    assert "different systems (D1)" in out["body"]
    assert "null" not in out["body"]


@needs_browser
def test_who_reported_what_brackets_the_same_system(tmp_path):
    board = next(
        r for r in DATA["results"]
        if r.benchmark_id == "swe-bench-verified" and r.model_id == "claude-opus-4-5" and r.effort == "high"
    )  # fmt: skip
    vendor = Result.model_validate(
        {**board.model_dump(), "score": board.score + 1.5, "reported_by": "self",
         "source_type": "blog", "source_url": "https://example.org/launch"}
    )  # fmt: skip
    build({**DATA, "results": [*DATA["results"], vendor]}, tmp_path / "site")
    out = drive(
        tmp_path / "site",
        tmp_path,
        WHO,
        "#v=1&db=swe-bench-verified&dm=claude-opus-4-5",
    )
    lettered = [r for r in out["rows"] if r[0] == "A"]
    assert len(lettered) == 2  # the board row and the vendor row are one system
    assert any(
        "canonical" in r[2] and r[2].startswith("benchmark maintainer")
        for r in lettered
    )  # D17
    assert "Same system from 2 sources: they differ by 1.5 points" in out["groups"]
    assert "the canonical row is swebench.com" in out["groups"]


# P5.4: trends, best score so far by report date (D4).
TRENDS = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument;
  const read = () => Object.fromEntries([...d.querySelectorAll("#trends figure.trend")].map((fig) => [
    fig.id.replace("trend-", ""),
    { records: JSON.parse(fig.querySelector("canvas").dataset.records), one: !!fig.querySelector(".one-date"),
      note: fig.querySelector(".one-date") ? fig.querySelector(".one-date").textContent : "" },
  ]));
  const out = { all: read() };
  const x = d.getElementById("hide-self"); x.checked = true; x.dispatchEvent(new Event("change"));
  out.noSelf = read();
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_trends_rise_over_report_dates(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(
        tmp_path / "site", tmp_path, TRENDS, "#v=1&all=1"
    )  # trends follow the selection
    swe = out["all"]["swe-bench-verified"]["records"]
    assert len(swe) >= 2
    assert [r["date"] for r in swe] == sorted(r["date"] for r in swe)
    assert all(a["score"] < b["score"] for a, b in itertools.pairwise(swe))
    assert not out["all"]["swe-bench-verified"]["one"]
    assert out["all"]["swe-bench-pro"]["one"]  # a single report date so far
    assert (
        "the day it was fetched" in out["all"]["swe-bench-pro"]["note"]
    )  # the board gives no date
    assert any(r["self"] for r in swe)  # the vendor's 80.9 is a record
    assert not any(r["self"] for r in out["noSelf"]["swe-bench-verified"]["records"])


@needs_browser
def test_an_update_adds_a_point_to_the_line(tmp_path):
    pro = [r for r in DATA["results"] if r.benchmark_id == "swe-bench-pro"]
    top = max(pro, key=lambda r: r.score)
    update = Result.model_validate(
        {**top.model_dump(), "score": top.score + 2, "date_reported": "2026-12-01",
         "date_fetched": "2026-12-01", "source_url": "https://example.org/next-board"}
    )  # fmt: skip
    build({**DATA, "results": [*DATA["results"], update]}, tmp_path / "site")
    out = drive(
        tmp_path / "site", tmp_path, TRENDS, "#v=1&all=1"
    )  # trends follow the selection
    line = out["all"]["swe-bench-pro"]
    assert [r["score"] for r in line["records"]] == [top.score, top.score + 2]
    assert not line["one"]


# P5.5: usable with charts hidden.
NO_CHARTS = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument;
  const before = { summaries: [...d.querySelectorAll("p.summary")].length };
  d.getElementById("charts").click();
  const visible = [...d.querySelectorAll("canvas")].filter((c) => c.offsetParent !== null).length;
  const trends = [...d.querySelectorAll("#trends figure.trend")].map((fig) => ({
    id: fig.id, summary: fig.querySelector("p.summary").textContent,
    open: fig.querySelector("details.numbers").open,
    described: fig.querySelector("canvas").getAttribute("aria-describedby"),
  }));
  document.getElementById("out").textContent = JSON.stringify({
    before, visible, trends, canvases: d.querySelectorAll("canvas").length,
    radarSummary: d.getElementById("main-summary") ? d.getElementById("main-summary").textContent : "",
    radarTable: d.getElementById("main-profile").textContent,
    trendText: d.getElementById("trends").textContent,
    pressed: d.getElementById("charts").getAttribute("aria-pressed"),
    hash: f.contentWindow.location.hash,
  });
};
"""


@needs_browser
def test_page_is_usable_with_charts_hidden(tmp_path):
    build(radar_data(), tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, NO_CHARTS, "#v=1&m=sys-a,sys-b&lv=system")
    assert out["canvases"] > 0 and out["visible"] == 0  # charts exist, none shown
    assert out["pressed"] == "true" and "nc=1" in out["hash"]
    assert (
        "System A" in out["radarSummary"]
        and "strongest on issue resolution" in out["radarSummary"]
    )
    assert re.search(
        r"\d+% · \d+/\d+", out["radarTable"]
    )  # the radar's numbers as text
    assert out["trends"] and all(t["open"] for t in out["trends"])
    assert all(t["summary"].startswith("Best score") for t in out["trends"])
    assert all(
        t["described"] == t["id"].replace("trend-", "trend-sum-") for t in out["trends"]
    )
    assert (
        "System A" in out["trendText"]
    )  # a trend record as text, from the selected systems


# P5.6: family drill-down (D3d).
DRILL = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument, out = { opened: {} };
  const read = () => ({
    title: d.querySelector("#drill h4") ? d.querySelector("#drill h4").textContent : "",
    rows: [...d.querySelectorAll("#drill-table tbody tr")].map((tr) => ({
      bench: tr.querySelector("th").textContent, greyed: tr.classList.contains("greyed"),
      cells: [...tr.querySelectorAll("td")].map((c) => c.textContent),
    })),
    foot: [...d.querySelectorAll("#drill-table tfoot tr")].map((tr) => [...tr.children].map((c) => c.textContent)),
    hash: f.contentWindow.location.hash,
  });
  const names = [...d.querySelectorAll("#main-profile thead button.fam")].map((b) => b.textContent);
  for (const name of names) {
    [...d.querySelectorAll("#main-profile thead button.fam")].find((b) => b.textContent === name).click();
    out.opened[name] = read();
  }
  out.table = [...d.querySelectorAll("#main-profile tbody tr")].map((tr) => [...tr.children].map((c) => c.textContent.trim()));
  out.head = [...d.querySelectorAll("#main-profile thead th")].map((th) => th.textContent.trim());
  if (window.AXIS) {
    d.querySelector("#drill-family").value = ""; d.querySelector("#drill-family").dispatchEvent(new Event("change"));
    const canvas = d.querySelector("#radar-box canvas"); // re-rendered: take the current one
    const chart = f.contentWindow.Chart.getChart(canvas);
    const item = chart.scales.r._pointLabelItems[window.AXIS];
    // Headless Chromium runs no animation frames in the iframe, and Chart.js delivers canvas
    // events on one, so the chart's click handler is called directly at the label's centre.
    chart.options.onClick({ type: "click", x: (item.left + item.right) / 2, y: (item.top + item.bottom) / 2 }, [], chart);
    out.axisClick = read();
  }
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_each_family_heading_opens_its_benchmarks(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, DRILL)
    assert out["opened"], "family headings are buttons"
    for name, view in out["opened"].items():
        assert name in view["title"]
        fam = next(f for f in DATA["families"] if f.name == name)
        benches = [b.name for b in DATA["benchmarks"] if b.family == fam.id]
        assert sorted(r["bench"].split(" ")[0] for r in view["rows"]) == sorted(
            b.split(" ")[0] for b in benches
        )
        assert view["foot"][0][0] == "Coverage"
        assert f"fd={fam.id}" in view["hash"]
    issue = out["opened"]["Issue resolution"]
    assert {r["bench"].split(" resolve")[0] for r in issue["rows"]} == {
        b.name for b in DATA["benchmarks"] if b.family == "issue-resolution"
    }
    assert any(
        c.strip() not in ("—", "") for r in issue["rows"] for c in r["cells"]
    )  # raw scores


@needs_browser
def test_radar_axis_click_and_saturating_benchmark(tmp_path):
    data = radar_data()
    pro = next(b for b in data["benchmarks"] if b.id == "swe-bench-pro")
    old = type(pro).model_validate(
        {**pro.model_dump(mode="json", exclude_none=True), "id": "old-bench", "name": "Old Bench",
         "lineage": "old-bench", "status": "saturating"}
    )  # fmt: skip
    data = {**data, "benchmarks": [*data["benchmarks"], old]}
    build(data, tmp_path / "site")
    out = drive(
        tmp_path / "site",
        tmp_path,
        "window.AXIS = 3;" + DRILL,
        "#v=1&m=sys-a,sys-b&lv=system",
    )
    assert "Terminal and environment" in out["axisClick"]["title"]  # fourth axis
    issue = out["opened"]["Issue resolution"]
    old_row = next(r for r in issue["rows"] if r["bench"].startswith("Old Bench"))
    assert old_row["greyed"] and "saturating" in old_row["bench"]
    # the footer values are the profile table's values for the same systems (the table
    # is sorted on its own, so compare them as sets of values)
    col = next(i for i, h in enumerate(out["head"]) if h.startswith("Issue resolution"))
    table_values = [row[col].split(" · ")[0] for row in out["table"]]
    foot_values = [c.replace(" of best", "") for c in issue["foot"][1][1:-1]]
    assert sorted(foot_values) == sorted(table_values)


# P5.7: cost and quality (D14).
COST = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument;
  const pts = (id) => { const c = d.querySelector(`#${id} canvas`); return c ? JSON.parse(c.dataset.points) : null; };
  const rows = (id) => [...d.querySelectorAll(`#${id} tbody tr`)].map((tr) => [...tr.children].map((c) => c.textContent.trim()));
  const out = { tier: pts("cq-tier-box"), tierRows: rows("cq-tier-table"), task: pts("cq-task-box"),
    taskRows: rows("cq-task-table"), empty: d.getElementById("cq-task-empty") ? d.getElementById("cq-task-empty").textContent : "" };
  if (window.HAVE) {
    const box = d.querySelector(`#r-have input[value="${window.HAVE}"]`);
    box.checked = true; box.dispatchEvent(new Event("change"));
    out.tierAfter = pts("cq-tier-box"); out.tierRowsAfter = rows("cq-tier-table");
  }
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_access_tier_frontier_and_already_have(tmp_path):
    build(DATA, tmp_path / "site")
    script = 'window.HAVE = "claude-pro-claude-code";' + COST
    out = drive(
        tmp_path / "site", tmp_path, script, "#v=1&all=1&cq=terminal-environment"
    )
    tier = {r[0]: r for r in out["tierRows"]}
    assert tier["Claude Opus 5.5"][2] == "USD 20 / month"
    assert tier["GPT-6.2 Astra"][2] == "API (pay per use)"
    # the frontier follows the data: Opus 5.5 (cheapest tier) is on it, and no frontier
    # point is both cheaper and better than another
    front = [p for p in out["tier"] if p["frontier"]]
    for p in front:
        assert not any(
            q is not p and q["x"] < p["x"] and q["y"] > p["y"] for q in front
        )
    assert "claude-opus-5-5" in {p["model"] for p in front}
    after = {r[0]: r for r in out["tierRowsAfter"]}
    assert after["Claude Opus 5.5"][2] == "Already have"  # moved to zero extra cost
    moved = next(p for p in out["tierAfter"] if p["model"] == "claude-opus-5-5")
    assert moved[
        "frontier"
    ]  # the axis lists only tiers in use, so the label shows the move
    assert "No source reports cost or tokens per task yet." in out["empty"]


@needs_browser
def test_dollars_per_task_frontier_with_estimates(tmp_path):
    def with_cost(model, **extra):
        r = next(
            r for r in DATA["results"]
            if r.model_id == model and r.benchmark_id == "swe-bench-verified"
        )  # fmt: skip
        return Result.model_validate(
            {**r.model_dump(), **extra, "source_url": f"https://example.org/{model}"}
        )

    extra = [
        with_cost("claude-opus-4-5", effort="no thinking", scaffold_id="unspecified",
                  tokens_in_per_task=1_000_000, tokens_out_per_task=100_000, score=80.9),
        with_cost("claude-sonnet-4-5", cost_per_task=2.0),
        with_cost("claude-opus-4-6", cost_per_task=9.0),
    ]  # fmt: skip
    build({**DATA, "results": [*DATA["results"], *extra]}, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, COST, "#v=1&all=1")
    pts = {p["model"]: p for p in out["task"]}
    assert (
        pts["claude-opus-4-5"]["estimate"] and pts["claude-opus-4-5"]["x"] == 7.5
    )  # 1M x $5 + 0.1M x $25
    assert (
        not pts["claude-sonnet-4-5"]["estimate"]
        and pts["claude-sonnet-4-5"]["x"] == 2.0
    )
    assert pts["claude-sonnet-4-5"]["frontier"] and pts["claude-opus-4-5"]["frontier"]
    assert not pts["claude-opus-4-6"]["frontier"]  # costlier and not better
    assert any("estimate" in r[2] for r in out["taskRows"])


# P5.8: qualities radar (D3f).
QUAL = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument;
  const c = d.querySelector("#qual-box canvas");
  document.getElementById("out").textContent = JSON.stringify({
    radar: c ? JSON.parse(c.dataset.series) : null,
    side: d.getElementById("qual-side").textContent,
    visibleWhenHidden: null,
  });
};
"""


def quality_data():
    data = radar_data()
    by_id = {b.id: b for b in data["benchmarks"]}
    term = by_id["term-two"]
    term2 = type(term).model_validate(
        {**term.model_dump(mode="json", exclude_none=True),
         "quality_metrics": {"pass@1": "code_quality", "mean@k": "integrity"}}
    )  # fmt: skip
    benches = [term2 if b.id == "term-two" else b for b in data["benchmarks"]]
    results = []
    for r in data["results"]:
        if r.model_id in ("sys-a", "sys-b") and r.benchmark_id == "swe-bench-verified":
            r = Result.model_validate(
                {
                    **r.model_dump(),
                    "cost_per_task": 2.0 if r.model_id == "sys-a" else 1.0,
                }
            )
        results.append(r)
    base = next(
        r for r in results if r.model_id == "sys-a" and r.benchmark_id == "term-two"
    ).model_dump()

    def q(model, bench, metric, score, k=None):
        v = by_id[bench].version
        return Result.model_validate({**base, "model_id": model, "benchmark_id": bench, "benchmark_version": v,
                                      "metric": metric, "k": k, "score": score,
                                      "source_url": f"https://example.org/{model}/{bench}/{metric}"})  # fmt: skip

    results += [
        q("sys-a", "swe-bench-verified", "pass^k", 40.0, 5), q("sys-b", "swe-bench-verified", "pass^k", 20.0, 5),
        q("sys-a", "term-two", "pass@1", 70.0),
        q("sys-a", "term-two", "mean@k", 30.0, 3), q("sys-b", "term-two", "mean@k", 90.0, 3),
    ]  # fmt: skip
    return {**data, "benchmarks": benches, "results": results}


@needs_browser
def test_qualities_radar_shapes_and_gap(tmp_path):
    build(quality_data(), tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, QUAL, "#v=1&m=sys-a,sys-b&lv=system")
    radar = out["radar"]
    assert radar["labels"] == ["Reliability", "Code quality", "Integrity", "Efficiency"]
    s = {x["key"].split("~")[0]: x["data"] for x in radar["series"]}
    assert s["sys-a"] == [100.0, 100.0, 33.3, 50.0]
    assert s["sys-b"] == [
        50.0,
        None,
        100.0,
        100.0,
    ]  # no code-quality data: a gap, not a zero
    assert "strongest on" in out["side"]


@needs_browser
def test_qualities_radar_says_why_on_real_data(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, QUAL)
    assert out["radar"] is None
    assert "No quality data yet" in out["side"]


def test_changelog_groups_dates_and_folds_older(tmp_path):
    """P6.4: newest date first, the last 5 dates open, the rest under "Show older"."""
    model = DATA["models"][0]
    entries = [
        ChangelogEntry(
            date=f"2026-12-0{d}", kind="results", text=f"entry {d}", models=[model.id]
        )
        for d in range(1, 8)
    ]
    build(DATA | {"changelog": entries}, tmp_path / "site")
    dom = chromium("--dump-dom", (tmp_path / "site" / "index.html").as_uri())
    changes = dom.split('id="changes"')[1].split("</section>")[0]
    assert changes.count('class="change-day"') == 7
    head, older = changes.split('class="change-older"')
    assert head.index("2026-12-07") < head.index("2026-12-03")
    assert "2026-12-02" not in head and "2026-12-01" in older
    assert "Show older (2 dates)" in older
    assert f'href="#all=1&amp;m={model.id}"' in changes
    assert f'aria-label="Show {model.name} in all views"' in changes


def test_cards_show_explainers_and_fallback(tmp_path):
    """P7.1: explained benchmarks show the five parts; others keep the family fallback."""
    bench = DATA["benchmarks"][0]
    bare = type(bench).model_validate(
        {
            **bench.model_dump(mode="json", exclude_none=True, exclude={"explainer"}),
            "id": "bare-bench",
            "name": "Bare Bench",
            "lineage": "bare-bench",
            "status": "archived",
            "aliases": [],
        }
    )
    build(DATA | {"benchmarks": [*DATA["benchmarks"], bare]}, tmp_path / "site")
    dom = chromium("--dump-dom", (tmp_path / "site" / "index.html").as_uri())
    card = dom.split(f'id="bench-{bench.id}"')[1].split("</article>")[0]
    x = bench.explainer
    plain = re.sub("<[^>]+>", "", card)  # term links (P7.3) split the text
    for text in (x.summary, x.example, x.score_means, *x.caveats):
        assert text in plain
    assert card.count("<li>") >= len(x.caveats)
    assert str(x.checked) in card
    other = dom.split('id="bench-bare-bench"')[1].split("</article>")[0]
    assert "benchmark explainer to come" in other


@needs_browser
def test_model_level_radar_joins_a_models_systems(tmp_path):
    """Fred, 2026-11-26: the radar can compare models, each benchmark taking the
    model's best system; systems stay one switch away (D1)."""
    build(radar_data(), tmp_path / "site")
    site = tmp_path / "site"
    out = drive(
        site, tmp_path, RADAR, "#v=1&m=sys-a,sys-b"
    )  # model level is the default
    series = {s["key"]: s for s in out["radar"]["series"]}
    assert set(series) == {"model:sys-a", "model:sys-b"}
    out_sys = drive(site, tmp_path, RADAR, "#v=1&m=sys-a,sys-b&lv=system")
    assert all("~" in s["key"] for s in out_sys["radar"]["series"])
    # one system each here, so both levels draw the same values
    by_model = {s["key"].split("~")[0]: s["data"] for s in out_sys["radar"]["series"]}
    assert series["model:sys-a"]["data"] == by_model["sys-a"]


@needs_browser
def test_model_level_takes_the_best_system_per_benchmark(tmp_path):
    from landscape.radar import radar_families

    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, RADAR, "#v=1&rs=model:claude-opus-4-6")
    [s] = out["radar"]["series"]
    axes = radar_families(DATA["families"], DATA["benchmarks"])
    covered = [axes[i] for i, v in enumerate(s["data"]) if v is not None]
    families = {
        b.family for b in DATA["benchmarks"]
        if any(r.model_id == "claude-opus-4-6" and r.benchmark_id == b.id for r in DATA["results"])
    }  # fmt: skip
    assert set(covered) == families & set(axes) and len(covered) >= 2


@needs_browser
def test_model_sizes_are_shown(tmp_path):
    """Sizes appear in the model list and in Next steps; closed models say so."""
    big = next(m for m in DATA["models"] if m.id == "deepseek-r1")
    build(DATA, tmp_path / "site")
    dom = chromium(
        "--dump-dom", (tmp_path / "site" / "index.html").as_uri() + "#v=1&all=1"
    )
    models = dom.split('id="models"')[1].split("</fieldset>")[0]
    assert f"{big.name}<span" in models and f"{round(big.params_total)}B" in models
    nxt = dom.split(f'id="next-{big.id}"')[1].split("</article>")[0]
    assert (
        f"Open weights · {round(big.params_total)}B parameters, {round(big.params_active)}B active"
        in nxt
    )
    closed = next(m for m in DATA["models"] if not m.open_weights)
    nxt = dom.split(f'id="next-{closed.id}"')[1].split("</article>")[0]
    assert "Closed weights · size not published" in nxt
