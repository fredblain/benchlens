"""The page renders from the data and its controls work, opened from file:// (P4.3, P4.4)."""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from landscape.build import build
from landscape.schema import Result, load_and_validate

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
  toggle("#show-all");
  out.all = rows();
  header("Score").click(); out.scoreDown = rows();
  header("Score").click(); out.scoreUp = rows();
  header("System").click(); out.bySystem = rows().map((r) => r.model);
  toggle("#hide-self"); out.noSelf = rows(); out.noSelfCount = d.getElementById("count").textContent;
  toggle("#hide-self");
  const t = d.getElementById("text");
  t.value = "opus"; t.dispatchEvent(new Event("input")); out.opus = rows();
  t.value = ""; t.dispatchEvent(new Event("input"));
  out.headers = [...d.querySelectorAll("#results-body th")].map((th) => th.textContent.trim());
  out.text = d.getElementById("results-body").textContent;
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


def drive(site: Path, tmp_path: Path) -> dict:
    harness = tmp_path / "harness.html"
    page = (site / "index.html").as_uri()
    harness.write_text(
        '<!doctype html><body><pre id="out"></pre>'
        f'<iframe id="f" src="{page}" width="1200" height="800"></iframe>'
        f"<script>{SCRIPT}</script></body>"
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
