"""The page renders from the data and its controls work, opened from file:// (P4.3-P4.8)."""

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
from landscape.schema import Model, Result, load_and_validate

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
  t.value = "opus"; t.dispatchEvent(new Event("input")); out.opus = rows();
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
    assert dom.count('class="entry"') == len(DATA["benchmarks"])
    sources = dom.split('id="source-list"')[1].split("</ul>")[0]
    assert sources.count("<li>") == len(DATA["sources"])
    assert "No published changes yet." in dom


@needs_browser
def test_sorting_self_reported_filter_and_text_filter(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path)
    assert len(out["all"]) == len(DATA["results"])
    down = [r["score"] for r in out["scoreDown"]]
    assert down == sorted(down, reverse=True)
    up = [r["score"] for r in out["scoreUp"]]
    assert up == sorted(up)
    blocks = [
        m for i, m in enumerate(out["bySystem"]) if out["bySystem"][i - 1 : i] != [m]
    ]
    assert len(blocks) == len(set(blocks))  # each model's variants sit together
    n_self = sum(1 for r in DATA["results"] if r.reported_by == "self")
    assert len(out["noSelf"]) == len(DATA["results"]) - n_self
    assert all(r["by"] != "self-reported" for r in out["noSelf"])
    assert "self-reported hidden" in out["noSelfCount"]
    assert out["opus"]
    assert all("Claude Opus" in r["model"] for r in out["opus"])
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
    assert len(out["all"]) == len(DATA["results"]) + 1  # pass^k is a column, not a row


LABELS = [
    "Family", "A task", "Size", "Graded by", "Built as", "Primary metric",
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
  change('#families input[value="issue-resolution"]', true);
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
    scaffold = next(s.name for s in DATA["scaffolds"] if s.id == board.scaffold_id)
    assert scaffold in row[2]  # the best system names its scaffold
    assert row[4] == "1/2 benchmarks"  # coverage of the issue-resolution family
    assert (
        row[5] == f"{estimate(tiny, '4-bit', 32_000).gb} GB (estimate)"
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
            assert row["hrefs"] and set(row["hrefs"]) <= known, (m.id, row["hrefs"])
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
