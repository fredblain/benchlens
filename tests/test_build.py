import json
from pathlib import Path

from landscape.build import build, site_data
from landscape.conflicts import find_conflicts, group
from landscape.schema import load_and_validate

DATA = load_and_validate(Path("data"), Path("sources.yaml"))[0]


def test_build_writes_site_with_identical_json_and_js(tmp_path):
    files = build(DATA, tmp_path / "site")
    web = Path("landscape/web")
    copied = {str(p.relative_to(web)) for p in web.rglob("*") if p.is_file()}
    downloads = {"data/benchlens-results.csv", "data/benchlens.json"}  # P7c.6
    assert (
        set(files) == copied | {"data.json", "data.js"} | downloads
    )  # every page and asset
    assert {"index.html", "assets/app.js", "assets/vendor/chart.umd.min.js"} <= copied
    js = (tmp_path / "site" / "data.js").read_text()
    assert js.startswith("window.LANDSCAPE = ") and js.endswith(";\n")
    from_js = json.loads(js.removeprefix("window.LANDSCAPE = ").removesuffix(";\n"))
    from_json = json.loads((tmp_path / "site" / "data.json").read_text())
    assert from_js == from_json
    assert from_json["meta"]["counts"]["results"] == len(DATA["results"])
    html = (tmp_path / "site" / "index.html").read_text()
    assert '<script src="data.js">' in html  # file:// can load a script, not fetch()


def test_two_builds_are_byte_identical(tmp_path):
    build(DATA, tmp_path / "a")
    build(DATA, tmp_path / "b")
    for name in ("data.json", "data.js"):
        assert (tmp_path / "a" / name).read_bytes() == (
            tmp_path / "b" / name
        ).read_bytes()


def test_build_removes_stale_files(tmp_path):
    out = tmp_path / "site"
    out.mkdir()
    (out / "old.html").write_text("stale")
    build(DATA, out)
    assert not (out / "old.html").exists()


def test_canonical_flags_match_conflicts():
    board = DATA["results"][0]
    vendor = type(board).model_validate(
        {
            **board.model_dump(),
            "score": board.score + 3,
            "reported_by": "self",
            "source_type": "blog",
            "source_url": "https://example.org/launch",
        }
    )
    results = [*DATA["results"], vendor]
    rows = site_data({**DATA, "results": results})["results"]
    groups = group(results)
    assert sum(r["canonical"] for r in rows) == len(groups)  # one per comparison
    [c] = find_conflicts(results)
    pair = [r for r in rows if r["conflict_gap"] is not None]
    assert [r["conflict_gap"] for r in pair] == [c.gap, c.gap]
    by_source = {r["reported_by"]: r for r in pair}
    assert by_source[board.reported_by]["canonical"] is (c.canonical is board)
    assert by_source["self"]["canonical_no_self"] is False
    assert all(r["system"].startswith(r["model_id"]) for r in rows)


def test_succeeded_by_is_the_reverse_of_successor_of():
    old = DATA["benchmarks"][0]
    new = type(old).model_validate(
        {**old.model_dump(), "id": "next-gen", "successor_of": old.id}
    )
    rows = {
        b["id"]: b
        for b in site_data({**DATA, "benchmarks": [*DATA["benchmarks"], new]})[
            "benchmarks"
        ]
    }
    assert rows[old.id]["succeeded_by"] == ["next-gen"]
    assert rows["next-gen"]["succeeded_by"] == []


def test_every_page_has_the_footer_and_copyright(tmp_path):
    """Footer as on LoopLab and AlgoLab (Fred, 2026-11-29): one per page, filled at build."""
    from importlib.metadata import version

    from landscape.build import FOOTER_MARK

    build(DATA, tmp_path / "site")
    pages = sorted((tmp_path / "site").glob("*.html"))
    assert len(pages) == 9  # + Sources and Changelog (menu pages)
    as_of = site_data(DATA)["meta"]["as_of"]
    day = str(int(as_of[8:]))
    for page in pages:
        html = page.read_text()
        assert FOOTER_MARK not in html, page.name
        assert html.count('<footer class="site-footer">') == 1, page.name
        assert html.index("Copyright (c) 2026 Frédéric Blain") < html.index("</head>")
        foot = html.split('<footer class="site-footer">')[1].split("</footer>")[0]
        for text in (
            "CC BY 4.0",
            "MIT License",
            "not legal advice",
            "leaves your browser",
            f"BenchLens {version('agentic-landscape')}.",
            f"Data as of {day} ",
            "https://github.com/fredblain/benchlens/issues",
        ):
            assert text in foot, (page.name, text)
