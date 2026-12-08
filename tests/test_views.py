"""Phase 7b: the question-first views (D22)."""

from urllib.parse import parse_qsl, urlsplit

import pytest
from test_feedback import FORM_IDS
from test_page import DATA, drive, needs_browser

from landscape.build import REPORT_URL, build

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
  const fams = [...d.querySelectorAll("#sm-fam button.chip:not(:disabled)")].map((b) => b.dataset.fam);
  out._disabled = [...d.querySelectorAll("#sm-fam button.chip:disabled")].map((b) => b.dataset.fam);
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
    """P7b.2: for every task type and bar, the page names the same model."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, GRID, "#v=1&view=smallest")
    disabled = out.pop("_disabled")
    # listed, not choosable: task types with no main-measure result yet
    scored = {
        b.family
        for b in DATA["benchmarks"]
        for r in DATA["results"]
        if r.benchmark_id == b.id and r.metric == b.primary_metric
    }
    assert "testing" in disabled  # no benchmark at all
    assert not set(disabled) & scored, disabled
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
    fitUnknown: [...items("fit-unknown"), ...items("fit-likely")].sort(), panelUnknown: items("r-unknown"),
    fitLikely: items("fit-likely"),
    fitOut: items("fit-excluded"), panelOut: items("r-excluded"),
    sentence: d.getElementById("fit-sentence").textContent,
    run: d.getElementById("fit-run").value,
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
            assert out["run"] == "own"  # "open weights" means running it yourself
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


def reference_shares():
    """Python reference for P7b.4: per model and family, the model-level profile
    value (mean D5 share over the family's eligible benchmarks it has) and n/m."""
    from landscape.build import site_data

    site = site_data(DATA)
    fams = {f["id"] for f in site["families"] if f.get("on_radar") is not False}
    benches = {
        b["id"]: b
        for b in site["benchmarks"]
        if b["family"] in fams and b["status"] == "active" and not b["succeeded_by"]
    }
    per_fam = {}
    for b in benches.values():
        per_fam.setdefault(b["family"], []).append(b["id"])
    rows = [
        r
        for r in site["results"]
        if r["latest"]
        and r["canonical"]
        and r["benchmark_id"] in benches
        and r["metric"] == benches[r["benchmark_id"]]["primary_metric"]
    ]
    best = {}
    for r in rows:
        best[r["benchmark_id"]] = max(best.get(r["benchmark_id"], 0), r["score"])
    out = {}
    for m in DATA["models"]:
        mine = {}
        for r in rows:
            if r["model_id"] == m.id:
                b = r["benchmark_id"]
                mine[b] = max(mine.get(b, 0), r["score"])
        for fam, ids in per_fam.items():
            have = [b for b in ids if b in mine]
            if have:
                share = sum(mine[b] / best[b] for b in have) / len(have)
                out.setdefault(m.id, {})[fam] = (share, f"{len(have)}/{len(ids)}")
    return out


CMP = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument, out = {};
  const read = () => {
    const cols = [...d.querySelectorAll("#cmp-rows thead th")]
      .map((th) => th.dataset.empty || (th.querySelector("button.sort") || { dataset: {} }).dataset.sort).filter(Boolean).slice(2);
    return { cols, rows: [...d.querySelectorAll("#cmp-rows tbody tr")].map((tr) => ({
      key: tr.dataset.key,
      cells: [...tr.querySelectorAll("td[data-v]")].map((td) => [td.dataset.v, td.dataset.n || ""]),
    })) };
  };
  out.first = read();
  out.summary = d.getElementById("cmp-summary").textContent;
  const col = out.first.cols.filter((c) => d.querySelector(`#cmp-rows button.sort[data-sort="${c}"]`)).pop();
  d.querySelector(`#cmp-rows button.sort[data-sort="${col}"]`).click();
  out.sortedBy = col;
  out.sorted = read();
  d.querySelector(`#cmp-rows button.link[data-fam="${col}"]`).click();
  out.drill = !!d.getElementById("cmp-drill-table");
  out.hash = f.contentWindow.location.hash;
  d.getElementById("cmp-level").value = "system";
  d.getElementById("cmp-level").dispatchEvent(new Event("change"));
  out.systemHead = d.querySelector("#cmp-rows thead button.sort").textContent;
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_compare_cells_match_the_model_profile(tmp_path):
    """P7b.4: every cell is the model-level profile value for that model and family."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, CMP, "#v=1&view=compare")
    ref = reference_shares()
    first = out["first"]
    assert first["cols"] and first["rows"]
    assert {r["key"] for r in first["rows"]} == {f"model:{m}" for m in ref}
    for row in first["rows"]:
        mine = ref[row["key"][6:]]
        for fam, (v, n) in zip(first["cols"], row["cells"], strict=True):
            if fam in mine:
                assert abs(float(v) - mine[fam][0]) < 1e-9, (row["key"], fam)
                assert n == mine[fam][1], (row["key"], fam)
            else:
                assert v == "", (row["key"], fam)  # a gap, never a zero
    with_results = {f for m in ref.values() for f in m}
    with_bench = {
        b.family
        for b in DATA["benchmarks"]
        if b.status == "active"
        and not any(n.successor_of == b.id for n in DATA["benchmarks"])
        and next(f for f in DATA["families"] if f.id == b.family).on_radar is not False
    }
    assert (
        set(first["cols"]) == with_bench >= with_results
    )  # empty task types stay listed
    assert "models with results" in out["summary"]

    # sorting by a column: best first, gaps last
    i = out["sorted"]["cols"].index(out["sortedBy"])
    vals = [r["cells"][i][0] for r in out["sorted"]["rows"]]
    filled = [float(v) for v in vals if v]
    assert vals[: len(filled)] == [v for v in vals if v]
    assert filled == sorted(filled, reverse=True)
    assert f"cms=-{out['sortedBy']}" in out["hash"]
    assert out["drill"] and f"fd={out['sortedBy']}" in out["hash"]
    assert out["systemHead"].startswith("System")


COST = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument, out = {};
  const answer = () => { const a = d.getElementById("cost-sentence");
    return a ? { model: a.dataset.model, tier: a.dataset.tier, local: a.dataset.local, text: a.textContent } : null; };
  out.base = answer();
  out.have = {};
  const tick = (v) => d.querySelector(`#cost-have input[value="${v}"]`).click(); // re-rendered on every change
  for (const v of [...d.querySelectorAll("#cost-have input")].map((b) => b.value)) {
    tick(v);
    out.have[v] = answer();
    tick(v);
  }
  out.tierCanvas = !!d.querySelector("#cv-tier-box canvas") && !d.getElementById("cost-panel-tier").hidden;
  d.getElementById("cost-tab-task").click();
  const c = d.querySelector("#cv-task-box canvas");
  out.taskPoints = c ? JSON.parse(c.dataset.points) : null;
  out.taskShown = !d.getElementById("cost-panel-task").hidden && d.getElementById("cost-panel-tier").hidden;
  out.hash = f.contentWindow.location.hash;
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


def reference_cheapest(fam, bar, have=frozenset()):
    """Python reference for P7b.5: the service tier key of every model at or above
    the bar (1 already have, 2 cheapest subscription, 3 pay per use by token price)."""
    shares = reference_shares()
    access = {}
    for a in DATA["access"]:
        access.setdefault(a.model_id, []).append(a)
    keys = {}
    for m, by_fam in shares.items():
        if fam not in by_fam or by_fam[fam][0] * 100 < bar - 1e-9:
            continue
        options = [a for a in access.get(m, []) if a.type != "local"]
        if any(a.id in have or f"api:{a.provider}" in have for a in options):
            keys[m] = (1, 0, 0)
            continue
        subs = [
            a.price.per_month
            for a in options
            if a.type == "subscription" and a.price and a.price.per_month is not None
        ]
        priced = sorted(
            (
                a
                for a in options
                if a.type == "api"
                and a.price
                and a.price.per_mtok_in is not None
                and a.price.per_mtok_out is not None
            ),
            key=lambda a: bool(a.data_region),
        )
        if subs:
            keys[m] = (2, min(subs), 0)
        elif priced:
            keys[m] = (3, 0, priced[0].price.per_mtok_in + priced[0].price.per_mtok_out)
        elif any(a.type == "api" for a in options):
            keys[m] = (3, 0, float("inf"))  # price not recorded: last
    return keys


@needs_browser
def test_cost_names_the_cheapest_model_meeting_the_bar(tmp_path):
    """P7b.5: the answer is the cheapest service option at or above the bar, and a
    tool under "already have" moves the answer to that tool's model."""
    build(DATA, tmp_path / "site")
    access = {}
    for a in DATA["access"]:
        access.setdefault(a.model_id, []).append(a)
    for fam in ("issue-resolution", "terminal-environment"):
        out = drive(tmp_path / "site", tmp_path, COST, f"#v=1&view=cost&sm={fam}")
        keys = reference_cheapest(fam, 80)
        assert out["base"]["model"] in keys, fam
        assert keys[out["base"]["model"]] == min(keys.values()), fam
        assert out["base"]["text"].startswith("The cheapest way to use a model")
        changed = 0
        for tool, ans in out["have"].items():
            mine = reference_cheapest(fam, 80, {tool})
            if any(k[0] == 1 for k in mine.values()):
                assert ans["tier"] == "Already have", (fam, tool)
                assert mine[ans["model"]][0] == 1, (fam, tool)  # that tool's model
                assert "already have" in ans["text"]
                changed += (
                    ans["model"] != out["base"]["model"]
                    or ans["tier"] != out["base"]["tier"]
                )
            else:
                assert ans == out["base"], (fam, tool)
        assert changed, fam
    assert out["tierCanvas"]


@needs_browser
def test_cost_view_draws_both_charts(tmp_path):
    from test_page import Result

    def with_cost(model, cost):
        r = next(
            r for r in DATA["results"]
            if r.model_id == model and r.benchmark_id == "swe-bench-verified"
        )  # fmt: skip
        return Result.model_validate(
            {
                **r.model_dump(),
                "cost_per_task": cost,
                "source_url": f"https://example.org/{model}",
            }
        )

    extra = [with_cost("claude-sonnet-4-5", 2.0), with_cost("claude-opus-4-6", 9.0)]
    build({**DATA, "results": [*DATA["results"], *extra]}, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, COST, "#v=1&view=cost&sm=issue-resolution")
    assert out["tierCanvas"] and out["taskShown"]
    assert {p["model"] for p in out["taskPoints"]} >= {
        "claude-sonnet-4-5",
        "claude-opus-4-6",
    }
    assert "ct=task" in out["hash"]


WHY = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument, out = {};
  const read = () => [...d.querySelectorAll("#why-table tbody tr")].map((tr) => ({
    score: tr.children[0].textContent, top: tr.classList.contains("top"), causes: tr.dataset.causes,
    links: [...tr.querySelectorAll("a.cause")].map((a) => a.getAttribute("href")) }));
  const pick = (id, v) => { const s = d.getElementById(id); s.value = v; s.dispatchEvent(new Event("change")); };
  for (const m of [...d.querySelectorAll("#why-m option")].map((o) => o.value)) {
    pick("why-m", m);
    for (const b of [...d.querySelectorAll("#why-b option")].map((o) => o.value)) {
      pick("why-b", b);
      out[`${m}|${b}`] = read();
    }
  }
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_every_score_but_the_highest_has_a_cause(tmp_path):
    """P7b.6 on real data: each pair's rows, each non-top row labelled, links to the guide."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, WHY, "#v=1&view=disagree")
    assert out
    for pair, rows in out.items():
        assert len(rows) >= 2, pair
        assert sum(r["top"] for r in rows) == 1, pair
        top = max(float(r["score"]) for r in rows)
        for r in rows:
            if r["top"]:
                assert float(r["score"]) == top and not r["links"]
            else:
                assert r["causes"] and r["links"], (pair, r)
                assert all(h.startswith("why.html#") for h in r["links"])


@needs_browser
def test_each_cause_is_named_when_only_that_differs(tmp_path):
    """One synthetic row per cause, differing from the highest in that field only."""
    from test_page import Model, Result

    board = next(r for r in DATA["results"] if r.benchmark_id == "swe-bench-verified")
    other = next(s.id for s in DATA["scaffolds"] if s.id != board.scaffold_id)
    model = Model.model_validate(
        {"id": "nums-x", "name": "Nums X", "provider": "x", "open_weights": False}
    )
    base = {
        **board.model_dump(mode="json", exclude_none=True),
        "model_id": "nums-x",
        "effort": "high",
        "reported_by": "independent",
        "date_reported": "2026-06-01",
    }
    variants = {
        "top": {},
        "harness": {"scaffold_id": other},
        "effort": {"effort": "low"},
        "split": {"split": "lite"},
        "reporter": {"reported_by": "self"},
        "date": {"date_reported": "2025-12-01"},
        "same": {},
    }
    rows = [
        Result.model_validate(
            {
                **base,
                **change,
                "score": 90.0 - 5 * i,
                "source_url": f"https://example.org/{name}",
            }
        )
        for i, (name, change) in enumerate(variants.items())
    ]
    data = {
        **DATA,
        "models": [*DATA["models"], model],
        "results": [*DATA["results"], *rows],
    }
    build(data, tmp_path / "site")
    hash = "#v=1&view=disagree&dm=nums-x&db=swe-bench-verified"
    out = drive(tmp_path / "site", tmp_path, WHY, hash)
    got = {r["score"]: r["causes"] for r in out["nums-x|swe-bench-verified"]}
    for i, name in enumerate(variants):
        assert got[f"{90.0 - 5 * i:g}"] == ("" if name == "top" else name), name


TOC = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument, w = f.contentWindow, out = {};
  out.sections = [...d.querySelectorAll("#view-explore section[id]")].map((s) => s.id);
  out.links = [...d.querySelectorAll("#explore-index a[data-section]")].map((a) => a.dataset.section);
  const before = w.location.hash;
  out.jumps = {};
  for (const id of out.links) {
    d.querySelector(`#explore-index a[data-section="${id}"]`).click();
    const top = d.getElementById(id).getBoundingClientRect().top - d.querySelector("header.top").getBoundingClientRect().bottom;
    out.jumps[id] = { near: (top >= -1 && top < 30) || w.scrollY + w.innerHeight >= d.documentElement.scrollHeight - 2,
      hashKept: w.location.hash === before, shown: !d.getElementById("view-explore").hidden };
  }
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_explore_index_reaches_every_section(tmp_path):
    """P7b.7: every section of Explore is in the index, and its link scrolls there
    without touching the state in the hash."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, TOC, "#v=1&view=explore&all=1")
    # Filters (three steps) first, then the sections they narrow, Sources and Changelog last
    # (Fred, 2026-11-27); "Who reported what" left Explore
    assert out["sections"] == [
        "filters",
        "profiles",
        "results",
        "trends-s",
        "cost",
        "benchmarks",
        "next-steps",
        "sources",
        "changelog",
    ]
    assert out["links"] == out["sections"]  # same order as the page
    for id, j in out["jumps"].items():
        assert j["near"] and j["hashKept"] and j["shown"], id


PHONE = """
const f = document.getElementById("f");
f.onload = async () => {
  f.width = "390";
  const d = f.contentDocument, w = f.contentWindow, out = {};
  const wait = () => new Promise((r) => setTimeout(r, 150));
  for (const v of ["start", "smallest", "fit", "compare", "cost", "disagree", "explore"]) {
    w.location.hash = `#v=1&view=${v}&all=1&sm=issue-resolution&cmr=1&fd=issue-resolution`;
    await wait();
    out[v] = [d.documentElement.clientWidth, d.documentElement.scrollWidth];
  }
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_no_view_scrolls_sideways_on_a_phone(tmp_path):
    """P7b.8: at 390px wide, wide tables scroll inside their box; the page never does."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, PHONE)
    assert len(out) == 7
    for view, (client, scroll) in out.items():
        assert client <= 390 and scroll <= client, (view, client, scroll)


@needs_browser
def test_fit_says_which_models_probably_fit(tmp_path):
    """P7b.8 dry run, task 2: models whose weights fit but whose context memory is not
    published are named as probably fitting, not lumped with what cannot be checked."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, FIT, "#v=1&view=fit&run=own&mem=32")
    assert out["fitLikely"]
    assert "probably fit" in out["sentence"]
    assert "Their weights fit in your 32 GB" in out["sentence"]
    assert out["fitUnknown"] == out["panelUnknown"]  # the panel's logic is unchanged


IMPACT = """
const f = document.getElementById("f");
f.onload = async () => {
  const d = f.contentDocument, w = f.contentWindow, out = { errors: [], impact: {} };
  w.addEventListener("error", (e) => out.errors.push(String(e.message)));
  const wait = () => new Promise((r) => setTimeout(r, 120));
  const ids = [...d.querySelectorAll("#view-explore section[id]")].map((s) => s.id);
  const sig = () => Object.fromEntries(ids.map((id) => {
    const s = d.getElementById(id);
    return [id, s.textContent + [...s.querySelectorAll("canvas")].map((c) => (c.dataset.series || "") + (c.dataset.points || "")).join("|")];
  }));
  const set = (id, v, ev = "change") => { const e = d.getElementById(id); if (e.type === "checkbox") e.checked = v; else e.value = v; e.dispatchEvent(new Event(ev)); };
  const actions = {
    preset: () => set("preset", "teaching"),
    family: () => { for (const x of [...d.querySelectorAll("#families input")]) if (x.value !== "data-ml-science") d.querySelector(`#families input[value="${x.value}"]`).click(); },
    hideSelf: () => set("hide-self", true),
    openWeights: () => set("open-weights", true),
    region: () => set("r-region", "local"),
  };
  for (const [name, act] of Object.entries(actions)) {
    w.location.hash = "#v=1&view=explore"; await wait();
    const base = sig();
    act(); await wait();
    const now = sig();
    out.impact[name] = ids.filter((id) => now[id] !== base[id]);
  }
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_explore_systems_and_filters_narrow_every_score_section(tmp_path):
    """Fred, 2026-11-27: the Filters (task types and benchmarks, models, your setup)
    narrow every Explore section that shows scores; Sources and Changelog never change."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, IMPACT)
    assert not out["errors"]
    impact = {k: set(v) for k, v in out["impact"].items()}
    scores = {"profiles", "results", "trends-s", "cost", "benchmarks"}
    assert impact["preset"] >= scores | {"next-steps"}
    assert impact["openWeights"] >= scores | {"next-steps"}
    assert impact["region"] >= scores | {
        "next-steps"
    }  # a failed requirement leaves the page
    assert impact["family"] >= scores  # cost: its quality basis is filtered out
    assert impact["hideSelf"] >= scores
    for name, changed in impact.items():
        assert not changed & {"sources", "changelog"}, name


FIND = """
const f = document.getElementById("f");
f.onload = async () => {
  const d = f.contentDocument, w = f.contentWindow, out = {};
  const listed = () => [...d.querySelectorAll("#models input")].map((i) => i.value);
  const ticked = () => [...d.querySelectorAll("#models input:checked")].map((i) => i.value).sort();
  out.order = [...d.querySelectorAll("#view-explore section[id]")].map((s) => s.id).slice(0, 1);
  out.inFilters = !!d.querySelector("#filters #systems") && !!d.querySelector("#filters #requirements");
  out.all = listed(); out.ticked = ticked(); out.hash = w.location.hash;
  const box = d.getElementById("model-find");
  box.value = "qwen"; box.dispatchEvent(new Event("input"));
  out.found = listed(); out.foundTicked = ticked(); out.hashAfter = w.location.hash;
  out.count = d.getElementById("models-count").textContent;
  out.numbered = getComputedStyle(d.querySelector("#systems h3"), "::before").content;
  out.title = d.querySelector("#systems h3").textContent;
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_systems_lists_every_model_and_search_only_narrows_the_list(tmp_path):
    """Fred, 2026-11-27: one Filters section first (task types, models, your setup);
    the models list shows every model, all ticked by default, with a search box that never
    changes the selection or the link; no numbers."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, FIND, "#v=1&view=explore")
    assert out["order"] == ["filters"] and out["inFilters"]
    assert sorted(out["all"]) == sorted(m.id for m in DATA["models"])
    assert sorted(out["ticked"]) == sorted(m.id for m in DATA["models"])
    assert out["found"] and all("qwen" in m for m in out["found"])
    assert out["hashAfter"] == out["hash"]  # a display aid, not state
    assert out["count"].startswith(f"all of {len(DATA['models'])} selected")
    assert out["numbered"] in ("none", "normal", "") and not out["title"][0].isdigit()


PROFILE_ROWS = """
const f = document.getElementById("f");
f.onload = async () => {
  const d = f.contentDocument, w = f.contentWindow, out = {};
  const wait = () => new Promise((r) => setTimeout(r, 120));
  const read = () => ({
    rows: [...d.querySelectorAll("#main-profile tbody tr")].map((tr) => tr.dataset.key),
    pool: [...d.querySelectorAll("#radar-pick-table tbody tr")].map((tr) => tr.dataset.key),
    radar: [...d.querySelectorAll("#main-profile tbody tr.on-radar")].map((tr) => tr.dataset.key) });
  out.base = read();
  const ow = d.getElementById("open-weights"); ow.checked = true; ow.dispatchEvent(new Event("change")); await wait();
  out.openWeights = read();
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


def multi_family_models():
    """Models with results on 2 or more radar task types: the radar's pool."""
    return {m for m, per in reference_shares().items() if len(per) >= 2}


@needs_browser
def test_profiles_table_lists_every_selected_model_and_follows_filters(tmp_path):
    """The table lists every selected model with results; the radar draws only models
    with results on 2+ task types (Fred, 2026-11-27), and filters still apply."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, PROFILE_ROWS, "#v=1&view=explore")
    scored = set(reference_shares())  # every model is selected by default (2026-11-27)
    multi = multi_family_models()
    assert {k[6:] for k in out["base"]["rows"]} == scored
    assert {k[6:] for k in out["base"]["pool"]} == multi
    assert set(out["base"]["radar"]) <= set(out["base"]["pool"])
    assert len(out["base"]["radar"]) == min(4, len(out["base"]["pool"]))
    open_ids = {m.id for m in DATA["models"] if m.open_weights}
    rows = {k[6:] for k in out["openWeights"]["rows"]}
    assert rows and rows <= open_ids
    assert {k[6:] for k in out["openWeights"]["radar"]} <= open_ids & multi


FAMS = """
const f = document.getElementById("f");
f.onload = async () => {
  const d = f.contentDocument, w = f.contentWindow, out = {};
  const wait = () => new Promise((r) => setTimeout(r, 120));
  const boxes = () => [...d.querySelectorAll("#families input")];
  const axes = () => { const c = d.querySelector("#radar-box canvas"); return c ? JSON.parse(c.dataset.series).labels : null; };
  out.checked = boxes().filter((b) => b.checked).length; out.total = boxes().length;
  out.marked = [...d.querySelectorAll("#families > div")].filter((l) => l.textContent.includes("no benchmark yet")).map((l) => l.querySelector("input").value);
  out.hash0 = w.location.hash;
  out.axes0 = axes(); out.note0 = d.getElementById("radar-off").textContent;
  out.dir = [...d.querySelectorAll("#directory > article")].map((a) => a.id.replace("bench-", ""));
  out.dirOthers = [...d.querySelectorAll("#bench-others article")].map((a) => a.id.replace("bench-", ""));
  d.querySelector('#families input[value="feature-evolution"]').click(); await wait();
  out.hash1 = w.location.hash; out.axes1 = axes();
  for (const v of boxes().filter((b) => b.checked).map((b) => b.value).slice(1)) { d.querySelector(`#families input[value="${v}"]`).click(); await wait(); }
  out.last = boxes().filter((b) => b.checked).map((b) => [b.value, b.disabled]);
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_families_ticked_by_default_and_radar_axes_follow_them(tmp_path):
    """Fred, 2026-11-27: every family ticked by default (the link stays empty);
    families without a benchmark say so; the radar's axes are the ticked families
    with a benchmark; the directory leads with the selection's benchmarks."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, FAMS, "#v=1&view=explore")
    with_bench = {b.family for b in DATA["benchmarks"] if b.status == "active"}
    fams = {f.id: f for f in DATA["families"]}
    assert out["checked"] == out["total"] == len(fams)
    assert "fam=" not in out["hash0"]
    assert set(out["marked"]) == set(fams) - with_bench
    radar = {fams[i].name for i in with_bench if fams[i].on_radar is not False}
    assert set(out["axes0"]) == radar
    assert "no benchmark tracked yet" in out["note0"]
    assert "fam=" in out["hash1"] and "feature-evolution" not in out["hash1"]
    assert fams["feature-evolution"].name not in out["axes1"]
    assert len(out["last"]) == 1 and out["last"][0][1]  # the last ticked family stays
    mine = {
        r.benchmark_id for r in DATA["results"]
    }  # every model is selected by default
    assert set(out["dir"]) == mine
    assert set(out["dirOthers"]) == {b.id for b in DATA["benchmarks"]} - mine


THEME = """
const f = document.getElementById("f");
f.onload = async () => {
  const d = f.contentDocument, w = f.contentWindow, out = {};
  const wait = (ms = 150) => new Promise((r) => setTimeout(r, ms));
  try { w.localStorage.removeItem("theme"); } catch (e) {}
  w.location.hash = "#v=1&view=explore&theme=light"; await wait();
  out.linked = d.documentElement.dataset.theme;
  const btn = d.getElementById("themeBtn");
  out.label0 = btn.getAttribute("aria-label"); out.icon0 = btn.innerHTML.includes("<path fill");
  const radar0 = d.querySelector("#radar-box canvas");
  btn.click(); await wait();
  out.after = d.documentElement.dataset.theme;
  out.saved = w.localStorage.getItem("theme");
  out.hash = w.location.hash;
  out.label1 = btn.getAttribute("aria-label");
  out.redrawn = d.querySelector("#radar-box canvas") !== radar0;
  out.oldButton = !!d.getElementById("theme");
  f.onload = async () => {
    await wait();
    out.guide = f.contentDocument.documentElement.dataset.theme;
    out.guideButton = !!f.contentDocument.getElementById("themeBtn");
    try { f.contentWindow.localStorage.removeItem("theme"); } catch (e) {}
    document.getElementById("out").textContent = JSON.stringify(out);
  };
  f.src = f.src.split("index.html")[0] + "why.html";
};
"""


@needs_browser
def test_theme_button_saves_the_choice_for_every_page(tmp_path):
    """Fred, 2026-11-27: the theme switch works as in LoopLab and AlgoLab: an icon button,
    the choice saved in the browser (not the link) and shared with the guide pages."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, THEME)
    assert out["linked"] == "light"  # a theme in an older link still applies
    assert out["label0"] == "Switch to dark theme" and out["icon0"]  # the moon
    assert out["after"] == "dark" and out["saved"] == "dark"
    assert "theme=" not in out["hash"]
    assert out["label1"] == "Switch to light theme"
    assert out["redrawn"]  # charts take the new colours
    assert not out["oldButton"]
    assert out["guide"] == "dark" and out["guideButton"]


STICKY = """
const f = document.getElementById("f");
f.onload = async () => {
  const d = f.contentDocument, w = f.contentWindow, out = {};
  const wait = () => new Promise((r) => setTimeout(r, 150));
  w.location.hash = "#v=1&view=explore"; await wait();
  w.scrollTo(0, 3000); await wait();
  const h = d.querySelector("header.top").getBoundingClientRect();
  out.top = h.top; out.height = h.height;
  out.summaryInHeader = !!d.querySelector("header.top #summary");
  out.pad = getComputedStyle(d.documentElement).scrollPaddingTop;
  document.getElementById("out").textContent = JSON.stringify(out);
};
"""


@needs_browser
def test_header_stays_on_screen_while_the_page_scrolls(tmp_path):
    """Fred, 2026-11-27: the header is always shown; jumps inside the page stop below it."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, STICKY)
    assert abs(out["top"]) < 1 and out["height"] > 40
    assert not out["summaryInHeader"]  # the description line scrolls away
    assert float(out["pad"].replace("px", "")) >= out["height"]


RADAR_STATUS = """
const f = document.getElementById("f");
const series = (d) => JSON.parse(d.querySelector("#radar-box canvas").dataset.series).series;
f.onload = () => setTimeout(() => {
  const d = f.contentDocument, out = {};
  out.status = d.getElementById("radar-status").textContent;
  out.count = d.getElementById("models-count").textContent;
  out.rows = d.querySelectorAll("#main-profile tbody tr").length;
  out.pool = [...d.querySelectorAll("#radar-pick-table tbody tr")].map((tr) => tr.dataset.key);
  out.howto = !!d.querySelector("#explore-howto summary");
  out.top5 = [...d.querySelectorAll("#top5 figure")].map((fg) => [fg.dataset.fam,
    [...fg.querySelectorAll("li")].map((li) => [li.dataset.key, parseInt(li.querySelector(".t5-val").textContent, 10)])]);
  out.sorted = [...d.querySelectorAll("#main-profile thead th")].findIndex((th) => th.getAttribute("aria-sort") === "descending");
  out.firstCol = [...d.querySelectorAll("#main-profile tbody tr")].map((tr) => (tr.children[out.sorted] || {}).dataset ? tr.children[out.sorted].dataset.v || "" : "");
  out.before = series(d).map((s) => s.key);
  const add = d.querySelector("#radar-pick-table input:not(:checked)");
  out.added = add.value;
  add.click();
  setTimeout(() => {
    out.after = series(d).map((s) => [s.key, s.shape, s.dash]);
    d.querySelector(`#radar-pick-table input[value="${out.added}"]`).click();
    setTimeout(() => { out.after2 = series(d).map((s) => s.key); document.getElementById("out").textContent = JSON.stringify(out); }, 300);
  }, 300);
}, 1500);
"""


@needs_browser
def test_radar_says_what_it_shows_and_rows_can_be_put_on_it(tmp_path):
    """Fred, 2026-11-27: the radar draws models with results on 2+ task types, picked
    in the table beside it (up to 8, colour + point shape); top 5 per task type below;
    then every model, sorted on the first task type, best first."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, RADAR_STATUS, "#v=1&view=explore&all=1")
    scored = {r.model_id for r in DATA["results"]}
    multi = multi_family_models()
    assert out["howto"]
    assert (
        out["count"]
        == f"all of {len(DATA['models'])} selected, {len(scored)} with results"
    )
    assert {k[6:] for k in out["pool"]} == multi
    assert out["status"].startswith(
        f"On the radar: 4 of {len(multi)} models with results on 2 or more"
    )
    # a model with no result is named, or counted in "and N more", never silently dropped
    unscored = [
        m.name for m in sorted(DATA["models"], key=lambda m: m.id) if m.id not in scored
    ]
    if unscored:
        named = unscored if len(unscored) <= 6 else unscored[:5]
        for name in named:
            assert name in out["status"]
        if len(unscored) > 6:
            assert f"and {len(unscored) - 5} more" in out["status"]
    # top 5: at most five per task type, best first, matching the Python reference
    shares = reference_shares()
    for fam, items in out["top5"]:
        assert 1 <= len(items) <= 5
        values = [v for _, v in items]
        assert values == sorted(values, reverse=True)
        best = max(per[fam][0] for per in shares.values() if fam in per)
        assert values[0] == round(best * 100)
    # every model table: sorted on its first task type column, best first
    col = [float(v) for v in out["firstCol"] if v]
    assert out["sorted"] == 1 and col == sorted(col, reverse=True)
    # ticking a fifth line adds it with its own shape and a dashed line; unticking removes it
    assert len(out["before"]) == 4 and out["added"] not in out["before"]
    assert [k for k, _, _ in out["after"]] == out["before"] + [out["added"]]
    shapes = [s for _, s, _ in out["after"]]
    assert len(set(shapes)) == 5 and out["after"][4][2] is True
    assert out["after2"] == out["before"]


EVIDENCE = """
const f = document.getElementById("f");
f.onload = () => setTimeout(() => {
  const d = f.contentDocument, out = {};
  for (const type of ["leaderboard", "model-card", "paper"]) {
    const b = d.querySelector(`#results-body button.evidence-btn[data-type="${type}"]`);
    if (!b) { out[type] = null; continue; }
    b.click();
    const dlg = d.getElementById("evidence");
    out[type] = { open: dlg.open, score: b.textContent.trim(), text: dlg.textContent,
      href: dlg.querySelector("dd a") && dlg.querySelector("dd a").href,
      locator: dlg.querySelector(".locator") && dlg.querySelector(".locator").textContent,
      report: dlg.querySelector("a.report") && dlg.querySelector("a.report").href };
    dlg.close();
  }
  document.getElementById("out").textContent = JSON.stringify(out);
}, 1200);
"""


@needs_browser
def test_a_score_opens_its_evidence_for_each_source_type(tmp_path):
    """P7c.2: every row carries a locator; a score opens the panel with the source link,
    what was read, who reported it and both dates."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, EVIDENCE, "#v=1&view=explore&all=1")
    for type in ("leaderboard", "model-card", "paper"):
        ev = out[type]
        assert ev and ev["open"], type
        rows = [
            r
            for r in DATA["results"]
            if r.source_type == type and str(r.source_url) == ev["href"]
        ]
        assert rows, type
        assert ev["locator"] in {r.locator for r in rows}, type
        assert "Reported by" in ev["text"] and "Fetched" in ev["text"], type
        # P8.4: "Report this number" opens the issue form, pre-filled from this row
        url = urlsplit(ev["report"])
        assert f"{url.scheme}://{url.netloc}{url.path}" == REPORT_URL.split("?")[0]
        q = dict(parse_qsl(url.query))
        assert q.pop("template") == "wrong-number.yml" and q.pop("title")
        assert set(q) <= FORM_IDS, type
        assert q["shown"] == ev["score"] and q["source"] == ev["href"], type
        assert q["system"] and q["benchmark"], type


def test_every_result_row_has_a_locator(tmp_path):
    """P7c.2: validation fails for a row without one."""
    import json
    import shutil

    from landscape.schema import load_and_validate

    assert all(r.locator for r in DATA["results"])
    data = tmp_path / "data"
    shutil.copytree("data", data)
    lines = (data / "results.jsonl").read_text().splitlines()
    row = json.loads(lines[0])
    row.pop("locator")
    (data / "results.jsonl").write_text("\n".join([json.dumps(row), *lines[1:]]) + "\n")
    errors = load_and_validate(data)[1]
    assert any("line 1: locator: missing" in e for e in errors)


def disagreement_pairs():
    """Python reference (P7c.3): model|benchmark pairs with two or more latest score rows
    (quality rows aside, as in the disagree view)."""
    from collections import Counter

    from landscape.build import site_data

    site = site_data(DATA)
    bench = {b["id"]: b for b in site["benchmarks"]}

    def quality(r):
        b = bench[r["benchmark_id"]]
        if (b.get("quality_metrics") or {}).get(r["metric"]):
            return True
        return (
            r["metric"] in ("worst@k", "pass^k") and r["metric"] != b["primary_metric"]
        )

    n = Counter(
        f"{r['model_id']}|{r['benchmark_id']}"
        for r in site["results"]
        if r["latest"] and not quality(r)
    )
    return {k for k, c in n.items() if c >= 2}


MARKS = """
const f = document.getElementById("f");
f.onload = () => setTimeout(() => {
  const d = f.contentDocument, out = {};
  const marked = (el) => (el.querySelector("button.disagree-mark") ? el.querySelector("button.disagree-mark").dataset.pairs.split(" ") : []);
  out.results = [...d.querySelectorAll("#results-body tr[data-pair]")].map((tr) => [tr.dataset.pair, marked(tr)]);
  out.cards = [...d.querySelectorAll("#directory ol.top li[data-pair]")].map((li) => [li.dataset.pair, marked(li)]);
  out.cells = [...d.querySelectorAll("#main-profile tbody td")].flatMap((td) => marked(td));
  out.top5 = [...d.querySelectorAll("#top5 li")].map((li) => [li.closest("figure").dataset.fam, li.dataset.key, marked(li)]);
  document.getElementById("out").textContent = JSON.stringify(out);
}, 1500);
"""


@needs_browser
def test_disagreement_marker_wherever_a_pair_has_several_scores(tmp_path):
    """P7c.3: every pair with 2+ latest scores carries the marker in the results table and on
    the benchmark cards, and no pair with one score does; table cells and the top 5 mark only
    real pairs."""
    pairs = disagreement_pairs()
    assert pairs  # real data has several
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, MARKS, "#v=1&view=explore&all=1")
    assert out["results"] and out["cards"]
    for where in ("results", "cards"):
        for pair, marks in out[where]:
            assert (pair in pairs) == (marks == [pair]), (where, pair, marks)
    assert out["cells"] and set(out["cells"]) <= pairs
    fam_of = {b.id: b.family for b in DATA["benchmarks"]}
    for fam, key, marks in out["top5"]:
        assert all(
            p in pairs
            and fam_of[p.split("|")[1]] == fam
            and p.startswith(key[6:] + "|")
            for p in marks
        )


def reference_certainty(data=DATA):
    """Python reference for P7c.5: per model and family, the range (lowest and highest
    value from each benchmark's latest scores for the same system and setting, D17) and the
    confidence word (high: 2+ benchmarks and a maintainer or independent score; low: a
    single self-reported score; medium otherwise)."""
    from landscape.build import site_data

    site = site_data(data)
    fams = {f["id"] for f in site["families"] if f.get("on_radar") is not False}
    benches = {
        b["id"]: b
        for b in site["benchmarks"]
        if b["family"] in fams and b["status"] == "active" and not b["succeeded_by"]
    }
    latest = [r for r in site["results"] if r["latest"]]
    main = [
        r
        for r in latest
        if r["canonical"]
        and r["benchmark_id"] in benches
        and r["metric"] == benches[r["benchmark_id"]]["primary_metric"]
    ]
    best = {}
    for r in main:
        best[r["benchmark_id"]] = max(best.get(r["benchmark_id"], 0), r["score"])
    setting = ("benchmark_id", "benchmark_version", "split", "model_id", "effort",
               "scaffold_id", "metric", "k")  # fmt: skip
    key = lambda r: tuple(r.get(f) for f in setting)
    out = {}
    for m in data["models"]:
        top = {}
        for r in main:
            if r["model_id"] == m.id and (
                r["benchmark_id"] not in top
                or r["score"] > top[r["benchmark_id"]]["score"]
            ):
                top[r["benchmark_id"]] = r
        per_fam = {}
        for b, r in top.items():
            same = [x for x in latest if key(x) == key(r)]
            per_fam.setdefault(benches[b]["family"], []).append(
                (
                    min(x["score"] for x in same) / best[b],
                    max(x["score"] for x in same) / best[b],
                    any(x["reported_by"] != "self" for x in same),
                )
            )
        for fam, parts in per_fam.items():
            n = len(parts)
            vouched = any(p[2] for p in parts)
            conf = (
                "high"
                if n >= 2 and vouched
                else "low"
                if n == 1 and not vouched
                else "medium"
            )
            lo = sum(p[0] for p in parts) / n
            hi = sum(p[1] for p in parts) / n
            out.setdefault(m.id, {})[fam] = (lo, hi, conf)
    return out


SURE = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument;
  const cols = [...d.querySelectorAll("#cmp-rows thead th")]
    .map((th) => th.dataset.empty || (th.querySelector("button.sort") || { dataset: {} }).dataset.sort).filter(Boolean).slice(2);
  const rows = [...d.querySelectorAll("#cmp-rows tbody tr")].map((tr) => ({ key: tr.dataset.key,
    cells: [...tr.querySelectorAll("td[data-v]")].map((td) => td.dataset.v ? [+td.dataset.lo, +td.dataset.hi, td.dataset.conf, td.textContent] : null) }));
  document.getElementById("out").textContent = JSON.stringify({ cols, rows });
};
"""


@needs_browser
def test_every_value_carries_the_reference_range_and_confidence(tmp_path):
    """P7c.5 on real data: every compare cell (the same cell as Profiles) has the range and
    confidence word of the Python reference, and shows the word."""
    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, SURE, "#v=1&view=compare")
    ref = reference_certainty()
    checked = 0
    for row in out["rows"]:
        mine = ref[row["key"][6:]]
        for fam, cell in zip(out["cols"], row["cells"], strict=True):
            if cell is None:
                assert fam not in mine
                continue
            lo, hi, conf, text = cell
            assert lo == pytest.approx(mine[fam][0]) and hi == pytest.approx(
                mine[fam][1]
            ), (row["key"], fam)
            assert conf == mine[fam][2] and conf in text, (row["key"], fam)
            checked += 1
    assert checked == sum(len(v) for v in ref.values())
    assert {c for v in ref.values() for (_, _, c) in v.values()} >= {"low", "medium"}


@needs_browser
def test_confidence_words_and_range_on_synthetic_rows(tmp_path):
    """One self-reported score reads "low"; several independent scores on 2 benchmarks read
    "high"; two sources disagreeing on the same setup give a range, never an adjusted value."""
    from test_page import Model, Result

    board = next(r for r in DATA["results"] if r.benchmark_id == "swe-bench-verified")
    base = {**board.model_dump(mode="json", exclude_none=True), "effort": "high"}
    new = [Model.model_validate({"id": i, "name": i.upper(), "provider": "x", "open_weights": False})
           for i in ("conf-low", "conf-high")]  # fmt: skip
    row = lambda **kw: Result.model_validate({**base, **kw})
    rows = [
        row(model_id="conf-low", score=40.0, reported_by="self", source_type="blog",
            source_url="https://example.org/low"),
        row(model_id="conf-high", score=50.0, reported_by="independent",
            source_url="https://example.org/a"),
        row(model_id="conf-high", score=60.0, reported_by="independent",
            source_url="https://example.org/b"),
        row(model_id="conf-high", benchmark_id="swe-bench-pro", score=30.0,
            reported_by="independent", source_url="https://example.org/c"),
    ]  # fmt: skip
    data = {
        **DATA,
        "models": [*DATA["models"], *new],
        "results": [*DATA["results"], *rows],
    }
    build(data, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, SURE, "#v=1&view=compare")
    ref = reference_certainty(data)
    fam = next(b.family for b in DATA["benchmarks"] if b.id == "swe-bench-verified")
    cells = {
        r["key"]: dict(zip(out["cols"], r["cells"], strict=True)) for r in out["rows"]
    }
    low, high = cells["model:conf-low"][fam], cells["model:conf-high"][fam]
    assert low[2] == "low" == ref["conf-low"][fam][2] and low[0] == low[1]
    assert high[2] == "high" == ref["conf-high"][fam][2]
    assert high[0] < high[1]  # the 50 and 60 sources
    assert "–" in high[3]  # shown as a range
    assert high[0] == pytest.approx(ref["conf-high"][fam][0])
