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
