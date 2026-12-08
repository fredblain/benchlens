"""P10.1: the whiteboard header and start screen."""

import json
import re

from test_page import DATA, chromium, needs_browser

from landscape.build import build


def run(site, tmp_path, script, page="index.html", width=1300) -> dict:
    """Load a page in a frame of a given width and collect what the script puts in `out`."""
    harness = tmp_path / "harness.html"
    harness.write_text(
        '<!doctype html><body><pre id="out"></pre>'
        f'<iframe id="f" src="{(site / page).as_uri()}" width="{width}" height="800"></iframe>'
        '<script>const f = document.getElementById("f");'
        "f.onload = async () => { const d = f.contentDocument, w = f.contentWindow, out = {};"
        f"const wait = () => new Promise((r) => setTimeout(r, 100)); {script}"
        'document.getElementById("out").textContent = JSON.stringify(out); };</script>'
    )
    dom = chromium(
        "--allow-file-access-from-files",
        "--window-size=1500,900",
        "--virtual-time-budget=5000",
        "--dump-dom",
        harness.as_uri(),
    )
    found = re.search(r'<pre id="out">(.*?)</pre>', dom, re.DOTALL)
    assert found, "the harness printed nothing"
    return json.loads(found[1].replace("&amp;", "&"))


HINTS = """
const shown = () => [...d.querySelectorAll(".margin-note, .margin-arrow")].filter((n) => n.getClientRects().length).length;
out.start = shown();
out.focusable = d.querySelectorAll(".hints :is(a, button, input, select, textarea, [tabindex])").length;
out.hidden = d.querySelector(".hints").getAttribute("aria-hidden");
out.h1 = {};
for (const v of ["start", "smallest", "fit", "compare", "cost", "disagree", "explore"]) {
  w.location.hash = "#v=1&view=" + v; await wait();
  out.h1[v] = [...d.querySelectorAll("h1")].filter((h) => h.getClientRects().length).length;
  if (v !== "start") out[v] = shown();
}
"""


@needs_browser
def test_notes_are_only_on_a_wide_start_view(tmp_path):
    site = tmp_path / "site"
    build(DATA, site)
    out = run(site, tmp_path, HINTS)
    assert out["start"] == 10 and out["focusable"] == 0 and out["hidden"] == "true"
    for view in ("smallest", "fit", "compare", "cost", "disagree", "explore"):
        assert out[view] == 0, view
    assert set(out["h1"].values()) == {1}, out["h1"]
    # tablet widths keep the notes; this 800px-high frame drops only the "?" one
    assert run(site, tmp_path, HINTS, width=800)["start"] == 8
    assert run(site, tmp_path, HINTS, width=720)["start"] == 0
    for page in site.glob("*.html"):
        assert ('class="hints' in page.read_text()) == (page.name == "index.html")


MENU = """
const button = d.getElementById("menu-btn"), panel = d.getElementById("menu");
const state = () => [!panel.hidden, button.getAttribute("aria-expanded")];
out.first = state();
button.click(); out.opened = state();
button.click(); out.again = state();
button.click(); d.getElementById("copy-link").focus();
d.dispatchEvent(new w.KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
out.escape = state(); out.focus = d.activeElement.id;
button.click(); d.querySelector(".intro").click(); out.outside = state();
button.click(); d.getElementById("copy-link").click(); await wait();
out.copied = !d.getElementById("copy-box").hidden || d.getElementById("copy-link").textContent === "Link copied";
const charts = d.getElementById("charts");
if (charts) { charts.click(); out.charts = [d.documentElement.dataset.charts, charts.textContent]; }
out.still = state();
"""


@needs_browser
def test_menu_opens_closes_and_keeps_its_actions_working(tmp_path):
    site = tmp_path / "site"
    build(DATA, site)
    closed, opened = [False, "false"], [True, "true"]
    for page in ("index.html", "why.html"):
        out = run(site, tmp_path, MENU, page=page)
        assert out["first"] == out["again"] == out["escape"] == closed, page
        assert out["outside"] == closed and out["opened"] == out["still"] == opened
        assert out["focus"] == "menu-btn" and out["copied"], page
        if page == "index.html":
            assert out["charts"] == ["off", "Show charts"]


QUESTIONS = """
const buttons = () => [...d.querySelectorAll("#questions button.q")];
out.items = buttons().map((b) => [b.dataset.view, b.querySelector("b").textContent,
  b.querySelector(".tag").textContent, b.querySelector("svg").innerHTML.length > 0]);
out.opened = [];
for (const b of buttons()) {
  b.click(); await wait();
  out.opened.push([...d.querySelectorAll(".view")].filter((v) => !v.hidden).map((v) => v.id).join());
  w.location.hash = "#v=1&view=start"; await wait();
}
"""


@needs_browser
def test_questions_have_icon_question_and_tag_and_open_their_view(tmp_path):
    site = tmp_path / "site"
    build(DATA, site)
    out = run(site, tmp_path, QUESTIONS)
    views = ["smallest", "fit", "compare", "cost", "disagree"]
    assert [i[0] for i in out["items"]] == views
    assert [i[2] for i in out["items"]] == [
        "Find",
        "Find",
        "Compare",
        "Compare",
        "Understand",
    ]
    assert all(question.endswith("?") and icon for _, question, _, icon in out["items"])
    assert out["opened"] == [f"view-{v}" for v in views]


def test_fonts_are_served_by_the_site(tmp_path):
    site = tmp_path / "site"
    build(DATA, site)
    assert (site / "assets/fonts/Kalam-Regular.ttf").stat().st_size > 100_000
    assert (site / "assets/fonts/OFL-Kalam.txt").exists()
    for path in site.rglob("*"):
        if path.suffix in {".html", ".css", ".js"}:
            text = path.read_text()
            assert "fonts.googleapis" not in text and "fonts.gstatic" not in text, path


FILTERS = """
const names = () => [...d.querySelectorAll("#families .fam-benches button")].map((b) => b.textContent);
out.names = names();
const box = d.querySelector('#families input[value="frontend-apps"]');
box.click(); await wait();
out.off = [...d.querySelectorAll("#families li.off button")].map((b) => b.textContent);
"""


@needs_browser
def test_filters_name_every_counted_benchmark_under_its_task_type(tmp_path):
    site = tmp_path / "site"
    build(DATA, site)
    out = run(site, tmp_path, FILTERS)
    replaced = {b.successor_of for b in DATA["benchmarks"] if b.successor_of}
    counted = [
        b for b in DATA["benchmarks"] if b.status == "active" and b.id not in replaced
    ]
    assert sorted(out["names"]) == sorted(b.name for b in counted)
    assert out["off"] == [b.name for b in counted if b.family == "frontend-apps"]
