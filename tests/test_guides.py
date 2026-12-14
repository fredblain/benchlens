"""Phase 7 guide pages: built from data.js in the browser, linked by a shared nav."""

import re
from pathlib import Path

import pytest
from test_page import DATA, chromium, needs_browser

from landscape.build import build

WEB = Path("landscape/web")
GUIDES = sorted(p.name for p in WEB.glob("*.html"))


def dom_of(site: Path, page: str) -> str:
    return chromium("--dump-dom", (site / page).as_uri())


def section(dom: str, element_id: str) -> str:
    return dom.split(f'id="{element_id}"')[1].split("</section>")[0]


def rows(part: str) -> list[list[str]]:
    body = part.split("<tbody>")[1].split("</tbody>")[0]
    return [
        [
            re.sub("<[^>]+>", "", c).strip()
            for c in re.findall(r"<td[^>]*>(.*?)</td>", tr)
        ]
        for tr in re.findall(r"<tr>(.*?)</tr>", body)
    ]


MENU_ONLY = {"sources.html", "changelog.html"}  # reached from the menu, not the toolbar


def test_every_nav_link_resolves():
    navs = {}
    for page in GUIDES:
        html = (WEB / page).read_text()
        nav = html.split('<nav class="site"')[1].split("</nav>")[0]
        navs[page] = re.findall(r'href="([^"]+)"', nav)
        targets = re.findall(r'href="([^"#]+)"', nav)
        assert targets and targets[0] == "index.html", page
        for t in targets:
            assert (WEB / t).exists(), f"{page} links to missing {t}"
        if page in MENU_ONLY:
            assert 'aria-current="page"' not in nav, page
        else:
            assert nav.count('aria-current="page"') == 1, page
            assert f'href="{page}" aria-current="page"' in nav, page
    assert len({tuple(v) for v in navs.values()}) == 1  # same nav
    assert not MENU_ONLY & set(navs["index.html"])


def test_every_menu_lists_sources_and_changelog():
    for page in GUIDES:
        html = (WEB / page).read_text()
        menu = html.split('id="menu"')[1].split("</div>")[0]
        assert re.findall(r'<a href="([^"]+)"', menu) == [
            "sources.html",
            "changelog.html",
        ]
        current = re.findall(r'<a href="([^"]+)" aria-current="page"', menu)
        assert current == ([page] if page in MENU_ONLY else []), page


@needs_browser
def test_why_page_shows_a_real_case_per_cause(tmp_path):
    """P7.2: each cause is illustrated with rows that exist in data/."""
    build(DATA, tmp_path / "site")
    dom = dom_of(tmp_path / "site", "why.html")
    scores = {round(r.score, 2) for r in DATA["results"]}
    for sid in ("ex-scaffold", "ex-split", "ex-budget", "ex-who", "ex-contamination"):
        part = section(dom, sid)
        assert "No example" not in part, sid
        table = rows(part)
        assert len(table) >= 2, sid
        found = {
            float(x)
            for row in table
            for x in re.findall(r"\b\d+\.?\d*\b", " ".join(row))
            if "-" not in x
        }
        assert found & scores, sid  # the numbers shown are scores from the data
    scaffold = rows(section(dom, "ex-scaffold"))
    assert len({row[0] for row in scaffold}) == len(scaffold)  # one scaffold per row
    assert len({row[1] for row in scaffold}) == 1  # and one reporter
    who = rows(section(dom, "ex-who"))
    assert any(row[0] == "self-reported" for row in who)
    assert any(row[0] != "self-reported" for row in who)


@needs_browser
def test_why_page_never_invents_an_example(tmp_path):
    one = DATA["results"][:1]
    build(DATA | {"results": one}, tmp_path / "site")
    dom = dom_of(tmp_path / "site", "why.html")
    for sid in ("ex-scaffold", "ex-split", "ex-budget", "ex-who", "ex-contamination"):
        assert "No example in the current data." in section(dom, sid), sid


TERM_SCRIPT = """
const f = document.getElementById("f");
f.onload = () => {
  const d = f.contentDocument, w = f.contentWindow;
  const terms = () => [...d.querySelectorAll("a.term")];
  const before = terms().map((a) => a.dataset.term).sort();
  const nested = terms().filter((a) => a.parentElement.closest("a, button, label, option, h1, h2, h3, th, nav")).length;
  // running the linker again adds nothing
  w.linkTerms(d.querySelector(".wrap"));
  const again = terms().map((a) => a.dataset.term).sort();
  // a re-render keeps one link per term and section, and every term still linked
  d.getElementById("canonical-only").click();
  const rerendered = [...new Set(terms().map((a) => a.dataset.term))].sort();
  const perSection = [...d.querySelectorAll("section")].map((s) => {
    const ids = [...s.querySelectorAll("a.term")].map((a) => a.dataset.term);
    return ids.length === new Set(ids).size;
  });
  document.getElementById("out").textContent = JSON.stringify({ before, again, rerendered, nested, perSection });
};
"""


@needs_browser
def test_every_glossary_term_is_linked_from_the_landscape(tmp_path):
    """P7.3: each term links at least once; once per section; stable on re-render."""
    from test_page import drive

    build(DATA, tmp_path / "site")
    out = drive(tmp_path / "site", tmp_path, TERM_SCRIPT)
    ids = {g.id for g in DATA["glossary"]}
    assert set(out["before"]) == ids
    assert out["again"] == out["before"]  # idempotent
    assert set(out["rerendered"]) == ids
    assert out["nested"] == 0
    assert all(out["perSection"])


@needs_browser
def test_glossary_page_lists_every_term_with_an_anchor(tmp_path):
    build(DATA, tmp_path / "site")
    dom = dom_of(tmp_path / "site", "glossary.html")
    names = [
        re.sub("<[^>]+>", "", t)
        for t in re.findall(r"<dt id=\"[^\"]+\">(.*?)</dt>", dom)
    ]
    assert names == sorted((g.term for g in DATA["glossary"]), key=str.lower)
    for g in DATA["glossary"]:
        assert f'<dt id="{g.id}">' in dom
        for ref in g.see_also:
            assert f'href="#{ref}"' in dom
    assert "arxiv.org/abs/2107.03374" in dom


@needs_browser
def test_panel_links_to_both_guides(tmp_path):
    """P7.5: both pages are linked from the requirements panel."""
    build(DATA, tmp_path / "site")
    dom = dom_of(tmp_path / "site", "index.html")
    panel = dom.split('id="requirements"')[1].split("</section>")[0]
    assert 'href="choose.html"' in panel and 'href="run-locally.html"' in panel
    nxt = dom.split('id="next-steps"')[1].split("</section>")[0]
    assert 'href="run-locally.html"' in nxt


@needs_browser
def test_memory_example_uses_a_real_model_and_the_panel_formula(tmp_path):
    from landscape.memory import BITS

    build(DATA, tmp_path / "site")
    dom = dom_of(tmp_path / "site", "choose.html")
    part = re.sub("<[^>]+>", "", section(dom, "memory"))
    models = [m for m in DATA["models"] if m.open_weights and m.params_total]
    m = min(models, key=lambda m: (m.params_total, m.name))
    assert f"{m.name} has {m.params_total:g} billion parameters" in part
    weights = round(m.params_total * BITS["4-bit"] / 8, 1)
    assert f"= {weights:g} GB" in part


def test_guide_links_are_checked():
    from landscape.links import guide_links, panel_links

    found = {url: page for page, url in guide_links()}
    assert "https://ollama.com/download" in found
    assert "https://github.com/ggml-org/llama.cpp" in found
    where = panel_links(DATA)
    assert all(url in where for url in found)


@needs_browser
def test_families_page_has_a_section_per_family(tmp_path):
    """P7.6: one section per family, in radar order, plus what isn't a family."""
    build(DATA, tmp_path / "site")
    dom = dom_of(tmp_path / "site", "families.html")
    ids = re.findall(r'<section id="([^"]+)"', dom)
    order = [f.id for f in sorted(DATA["families"], key=lambda f: f.axis_order)]
    assert ids == [*order, "not-families"]
    for f in DATA["families"]:
        part = re.sub("<[^>]+>", "", section(dom, f.id))
        assert f.description in part and f.why in part, f.id
    swe = re.sub("<[^>]+>", "", section(dom, "issue-resolution"))
    assert "SWE-bench Verified" in swe and "On the radar" in swe
    assert 'href="index.html#at=swe-bench-verified"' in dom


@needs_browser
def test_every_family_view_links_to_its_section(tmp_path):
    """P7.6: drill-down (opened from an axis), table headings and cards link here."""
    build(DATA, tmp_path / "site")
    site = tmp_path / "site"
    index = dom_of(site, "index.html")
    profile = index.split('id="profile-table"')[1].split("</table>")[0]
    for f in DATA["families"]:
        dom = chromium("--dump-dom", (site / "index.html").as_uri() + f"#fd={f.id}")
        drill = dom.split('id="drill"')[1].split("</table>")[0]
        assert f'href="families.html#{f.id}"' in drill, f.id
    benched = {b.family for b in DATA["benchmarks"]}
    for fid in benched:
        assert f'href="families.html#{fid}"' in profile, fid
    cards = index.split('id="directory"')[1]
    assert all(f'href="families.html#{fid}"' in cards for fid in benched)


def method_examples(data=DATA):
    from landscape import method
    from landscape.build import site_data

    return method.examples(site_data(data))


def lookup(tree, path: str):
    for part in path.split("."):
        tree = tree[int(part)] if isinstance(tree, list) else tree.get(part, 0)
    return tree


@needs_browser
def test_method_page_names_every_rule(tmp_path):
    """P7c.4: each rule of D1, D2, D3a, D3c, D5 and D17 has its section, by its code."""
    build(DATA, tmp_path / "site")
    dom = dom_of(tmp_path / "site", "method.html")
    for code, sid in [("D2", "sources"), ("D17", "canonical"), ("D3c", "counts"),
                      ("D5", "share"), ("D3a", "share"), ("D1", "systems")]:  # fmt: skip
        assert f"Rule {code}<" in section(dom, sid), code
    for sid in ("uncertainty", "not"):
        assert f'id="{sid}"' in dom


@needs_browser
def test_method_examples_equal_the_python_computation(tmp_path):
    """P7c.4: every number in a worked example is method.examples() on the same data, and
    the share example is the page's own profile value (the P7b.4 reference)."""
    from test_views import reference_shares

    build(DATA, tmp_path / "site")
    dom = dom_of(tmp_path / "site", "method.html")
    ex = method_examples()
    shown = re.findall(r'data-ex="([^"]+)"[^>]*>([^<]*)<', dom)
    paths = {p for p, _ in shown}
    for need in ("sources.latest", "share.value", "share.n", "share.m", "systems.model_level",
                 "replaced.rows", "certainty.low"):  # fmt: skip
        assert need in paths, need
    assert "canonical.gap" in paths or "not_conflict.gap" in paths
    for path, text in shown:
        assert float(text.rstrip("%")) == pytest.approx(lookup(ex, path), abs=0.005), (
            path
        )
    # independently of method.py: counts, the profile value, the model-level best
    latest = _latest_rows()  # each source's latest row per setting (D17, D4)
    assert ex["sources"]["latest"] == len(latest)
    assert ex["sources"]["self"] == sum(r.reported_by == "self" for r in latest)
    by_name = {m.name: m.id for m in DATA["models"]}
    fam = {f.name: f.id for f in DATA["families"]}[ex["share"]["family"]]
    share, cov = reference_shares()[by_name[ex["share"]["model"]]][fam]
    assert ex["share"]["value"] == round(share * 100)
    assert cov == f"{ex['share']['n']}/{ex['share']['m']}"
    from collections import Counter

    from test_views import reference_certainty

    words = Counter(
        c for v in reference_certainty().values() for (_, _, c) in v.values()
    )
    ce = ex["certainty"]
    assert (ce["high"], ce["medium"], ce["low"]) == (
        words["high"],
        words["medium"],
        words["low"],
    )
    assert ce["values"] == sum(words.values())
    sy = ex["systems"]
    assert sy["model_level"] == max(r["score"] for r in sy["rows"])
    assert (
        len({(r["effort"], r["scaffold"]) for r in sy["rows"]}) == len(sy["rows"]) >= 3
    )


def _latest_rows():
    from landscape.conflicts import group

    return [r for rows in group(DATA["results"]).values() for r in rows]


@needs_browser
def test_method_page_never_invents_an_example(tmp_path):
    one = DATA["results"][:1]
    build(DATA | {"results": one}, tmp_path / "site")
    dom = dom_of(tmp_path / "site", "method.html")
    for sid in ("ex-canonical", "ex-share", "ex-systems"):
        assert "No example in the current data." in dom.split(f'id="{sid}"')[1][:400], (
            sid
        )


def test_views_link_to_their_method_section():
    """P7c.4: Profiles, Results, the smallest-model and compare views and the disagree view
    point to the section that explains them."""
    index = (WEB / "index.html").read_text()
    method_page = (WEB / "method.html").read_text()
    for anchor in ("share", "canonical", "systems"):
        assert f'href="method.html#{anchor}"' in index, anchor
        assert f'<section id="{anchor}"' in method_page, anchor
    for sid in ("profiles", "results"):
        part = index.split(f'<section id="{sid}"')[1].split("</section>")[0]
        assert 'href="method.html#' in part, sid


@needs_browser
def test_no_guide_page_scrolls_sideways_on_a_phone(tmp_path):
    """P7c.4: at 390px wide, the method page (and every guide) fits; tables scroll in their box."""
    import json

    build(DATA, tmp_path / "site")
    pages = [p for p in GUIDES if p != "index.html"]
    frames = "".join(
        f'<iframe src="{(tmp_path / "site" / p).as_uri()}" width="390" height="800"></iframe>'
        for p in pages
    )
    harness = tmp_path / "phone.html"
    harness.write_text(
        f'<!doctype html><body><pre id="out"></pre>{frames}<script>'
        "window.onload = () => { const out = {};"
        " document.querySelectorAll('iframe').forEach((f) => { const d = f.contentDocument.documentElement;"
        " out[f.src.split('/').pop()] = [d.clientWidth, d.scrollWidth]; });"
        " document.getElementById('out').textContent = JSON.stringify(out); };"
        "</script></body>"
    )
    dom = chromium("--allow-file-access-from-files", "--virtual-time-budget=5000",
                   "--dump-dom", harness.as_uri())  # fmt: skip
    out = json.loads(re.search(r'<pre id="out">(.*?)</pre>', dom, re.DOTALL).group(1))
    assert set(out) == set(pages)
    for page, (client, scroll) in out.items():
        assert client <= 390 and scroll <= client, (page, client, scroll)


FIND = """
const names = () => [...d.querySelectorAll("#source-list li:not([hidden])")].map((li) => li.querySelector("a").textContent);
const type = (v) => { const i = d.getElementById("source-find"); i.value = v; i.dispatchEvent(new w.Event("input")); };
out.all = [names().length, d.getElementById("source-count").textContent];
type("SELF-reported"); out.kind = [names(), d.getElementById("source-count").textContent];
type("swe verified"); out.words = names().length;
type("zzzzzz"); out.none = [names().length, d.getElementById("source-count").textContent];
type(""); out.cleared = names().length;
"""


@needs_browser
def test_source_search_matches_name_kind_trust_and_benchmark(tmp_path):
    from test_whiteboard import run

    site = tmp_path / "site"
    build(DATA, site)
    out = run(site, tmp_path, FIND, page="sources.html")
    total = len(DATA["sources"])
    assert out["all"] == [total, f"{total} sources"]
    self_reported = [s.name for s in DATA["sources"] if s.trust == "self-reported"]
    assert sorted(out["kind"][0]) == sorted(self_reported)
    assert out["kind"][1] == f"{len(self_reported)} of {total} sources"
    assert 0 < out["words"] < total  # both words must match (a benchmark name)
    assert out["none"] == [0, "No source matches."] and out["cleared"] == total
