"""Phase 7 guide pages: built from data.js in the browser, linked by a shared nav."""

import re
from pathlib import Path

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


def test_every_nav_link_resolves():
    for page in GUIDES:
        html = (WEB / page).read_text()
        nav = html.split('<nav class="site"')[1].split("</nav>")[0]
        targets = re.findall(r'href="([^"#]+)"', nav)
        assert targets and targets[0] == "index.html", page
        for t in targets:
            assert (WEB / t).exists(), f"{page} links to missing {t}"
        assert nav.count('aria-current="page"') == 1, page
        assert f'href="{page}" aria-current="page"' in nav, page
    navs = {
        page: re.findall(r'href="([^"]+)"', (WEB / page).read_text().split("</nav>")[0])
        for page in GUIDES
    }
    assert len({tuple(v[-len(GUIDES) :]) for v in navs.values()}) == 1  # same nav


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
