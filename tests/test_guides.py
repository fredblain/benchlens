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
