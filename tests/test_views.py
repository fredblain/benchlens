"""Phase 7b: the question-first views (D22)."""

from test_page import DATA, drive, needs_browser

from landscape.build import build

SHELL = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument, w = f.contentWindow, out = {};
  const shown = () => [...d.querySelectorAll(".view")].filter((v) => !v.hidden).map((v) => v.id);
  out.start = shown();
  out.cards = [...d.querySelectorAll("#questions button.q")].map((b) => [b.dataset.view, b.querySelector("b").textContent]);
  d.querySelector('#questions [data-view="smallest"]').click();
  out.opened = shown();
  out.hash = w.location.hash;
  d.querySelector('#view-smallest button.back').click();
  out.back = shown();
  out.backHash = w.location.hash;
  d.querySelector('#questions [data-view="compare"]').click();
  w.history.back();
  setTimeout(() => {
    out.history = shown();
    document.getElementById("out").textContent = JSON.stringify(out);
  }, 300);
};
"""


@needs_browser
def test_start_screen_opens_each_question_and_comes_back(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, SHELL)
    assert out["start"] == ["view-start"]
    assert [c[0] for c in out["cards"]] == [
        "smallest",
        "fit",
        "compare",
        "cost",
        "disagree",
    ]
    assert out["cards"][0][1].startswith("What is the smallest model")
    assert out["opened"] == ["view-smallest"] and "view=smallest" in out["hash"]
    assert out["back"] == ["view-start"] and out["backHash"] in ("", "#")
    assert out["history"] == ["view-start"]  # the browser's Back button too


OLD = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument;
  const shown = [...d.querySelectorAll(".view")].filter((v) => !v.hidden).map((v) => v.id);
  const ticked = [...d.querySelectorAll("#models input:checked")].map((i) => i.value);
  document.getElementById("out").textContent = JSON.stringify({ shown, ticked, hash: f.contentWindow.location.hash });
};
"""


@needs_browser
def test_old_links_open_explore_with_their_state(tmp_path):
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, OLD, "#v=1&m=deepseek-r1")
    assert out["shown"] == ["view-explore"]
    assert out["ticked"] == ["deepseek-r1"]
    assert "view=explore" in out["hash"]  # the cleaned link names the view
    out = drive(tmp_path / "site", tmp_path, OLD, "#v=1&view=nope")
    assert out["shown"] == ["view-start"]  # an unknown view is dropped


def reference_smallest(fam_id, bar, open_only=True, by="params_total"):
    """Python reference for P7b.2: model-level D5 shares, smallest clearing the bar."""
    from landscape.build import site_data

    site = site_data(DATA)
    benches = {
        b["id"]: b
        for b in site["benchmarks"]
        if b["family"] == fam_id and b["status"] == "active" and not b["succeeded_by"]
    }
    rows = [
        r
        for r in site["results"]
        if r["latest"]
        and r["canonical"]
        and r["benchmark_id"] in benches
        and r["metric"] == benches[r["benchmark_id"]]["primary_metric"]
    ]
    best = {
        b: max(r["score"] for r in rows if r["benchmark_id"] == b)
        for b in {r["benchmark_id"] for r in rows}
    }
    out = []
    for m in DATA["models"]:
        mine = {}
        for r in rows:
            if r["model_id"] == m.id:
                mine[r["benchmark_id"]] = max(
                    mine.get(r["benchmark_id"], 0), r["score"]
                )
        if not mine or (open_only and not m.open_weights) or not getattr(m, by):
            continue
        share = sum(v / best[b] for b, v in mine.items()) / len(mine)
        if share * 100 >= bar - 1e-9:
            out.append((getattr(m, by), m.name, m.id))
    return min(out)[2] if out else ""


GRID = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument, out = {};
  const fams = [...d.querySelectorAll("#sm-fam button.chip")].map((b) => b.dataset.fam);
  for (const fam of fams) {
    d.querySelector(`#sm-fam [data-fam="${fam}"]`).click();
    for (const bar of [50, 70, 80, 90]) {
      const s = d.getElementById("sm-bar");
      s.value = String(bar);
      s.dispatchEvent(new Event("input"));
      const a = d.getElementById("sm-sentence");
      out[`${fam}|${bar}`] = { model: a.dataset.model, text: a.textContent,
        summary: (d.getElementById("sm-summary") || {}).textContent || "" };
    }
  }
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_smallest_matches_the_python_reference(tmp_path):
    """P7b.2: for every kind of work and bar, the page names the same model."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, GRID, "#v=1&view=smallest")
    assert len(out) >= 4 * 4
    for k, v in out.items():
        fam, bar = k.split("|")
        assert v["model"] == reference_smallest(fam, int(bar)), (k, v["text"])
        if v["model"]:
            assert v["text"].startswith("The smallest open-weights model")
            assert "Filled points clear your bar" in v["summary"]
        else:
            assert v["text"].startswith("No open-weights model")


@needs_browser
def test_smallest_starts_empty_until_a_kind_of_work_is_picked(tmp_path):
    from test_page import chromium

    build(DATA, tmp_path / "site")
    dom = chromium(
        "--dump-dom", (tmp_path / "site" / "index.html").as_uri() + "#v=1&view=smallest"
    )
    assert "Pick a kind of coding work above" in dom
    assert 'aria-pressed="true"' not in dom.split('id="sm-fam"')[1].split("</div>")[0]


FIT = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument;
  const names = (id) => [...d.querySelectorAll(`#${id} tbody tr`)].map((tr) => tr.children[1].textContent);
  const items = (id) => [...d.querySelectorAll(`#${id} li b`)].map((b) => b.textContent).sort();
  document.getElementById("out").textContent = JSON.stringify({
    fit: names("fit-ranked"), panel: names("r-ranked"),
    fitUnknown: items("fit-unknown"), panelUnknown: items("r-unknown"),
    fitOut: items("fit-excluded"), panelOut: items("r-excluded"),
    sentence: d.getElementById("fit-sentence").textContent,
    run: d.getElementById("fit-run").value, ow: d.getElementById("r-ow").checked,
  });
};
"""


@needs_browser
def test_fit_view_and_panel_agree(tmp_path):
    """P7b.3: one state, one logic: the view lists what the panel lists, in order."""
    build(DATA, tmp_path / "site")
    for settings in (
        "",
        "&ow2=1&mem=64",
        "&run=own",
        "&budget=25",
        "&run=service",
        "&lic=permissive",
    ):
        out = drive(tmp_path / "site", tmp_path, FIT, "#v=1&view=fit" + settings)
        assert out["fit"] == out["panel"], settings
        assert out["fitUnknown"] == out["panelUnknown"], settings
        assert out["fitOut"] == out["panelOut"], settings
        n = len(out["fit"]) + 0
        assert out["sentence"].split(" models fit")[0].split(" of ")[0].isdigit()
        if "run=own" in settings or "ow2=1" in settings:
            assert out["run"] == "own" and out["ow"]  # the two controls stay in sync
        assert n >= 0


@needs_browser
def test_fit_view_shows_every_outcome(tmp_path):
    """Fits, could not be checked, and does not fit, on the P4.7 synthetic models."""
    from test_page import synthetic

    data, tiny, _ = synthetic()
    build(data, tmp_path / "site")
    hash = "#v=1&view=fit&run=own&mem=16&lic=permissive&rank=family:issue-resolution"
    out = drive(tmp_path / "site", tmp_path, FIT, hash)
    assert out["fit"] == [tiny.name]
    assert "Nolic 7B" in out["fitUnknown"]  # licence type not stated
    assert "Big 70B" in out["fitOut"] and "Closed X" in out["fitOut"]
    assert (
        out["sentence"].startswith("1 of ")
        and "could not be checked" in out["sentence"]
    )
    assert out["fit"] == out["panel"]
