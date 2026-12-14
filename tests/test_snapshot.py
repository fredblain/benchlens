"""P7.4: `landscape snapshot <week>` freezes a dated copy of the site."""

import json
import shutil

import pytest
from test_page import DATA, chromium, needs_browser

from landscape.build import build
from landscape.cli import main
from landscape.snapshot import SnapshotError, check_week, snapshot


def test_week_format():
    assert check_week("2027-W06") == "2027-W06"
    for bad in ("2027-6", "2027-W6", "W06-2027", "2027-W00", "2027-W54"):
        with pytest.raises(SnapshotError):
            check_week(bad)
    with pytest.raises(SnapshotError, match="no week 53"):
        check_week("2027-W53")  # 2027 has 52 ISO weeks
    assert check_week("2026-W53") == "2026-W53"


def test_snapshot_freezes_the_site_and_refuses_to_overwrite(tmp_path):
    root = tmp_path / "lectures"
    out = snapshot(DATA, "2027-W06", root)
    pages = sorted(p.name for p in out.glob("*.html"))
    assert "index.html" in pages and "why.html" in pages
    for page in pages:
        html = (out / page).read_text()
        assert "Frozen copy for course week 2027-W06" in html, page
        assert html.count('class="frozen"') == 1
    meta = json.loads((out / "data.json").read_text())["meta"]
    assert meta["frozen"] == "2027-W06"
    frozen_js = (out / "data.js").read_text()
    with pytest.raises(SnapshotError, match="--force"):
        snapshot(DATA, "2027-W06", root)
    # the data changes later: the frozen copy does not
    changed = DATA | {"results": DATA["results"][:3]}
    build(changed, tmp_path / "site", lectures=root)
    assert (out / "data.js").read_text() == frozen_js
    assert (
        tmp_path / "site" / "lectures" / "2027-W06" / "data.js"
    ).read_text() == frozen_js
    live = json.loads((tmp_path / "site" / "data.json").read_text())
    assert live["lectures"] == [{"week": "2027-W06", "as_of": meta["as_of"]}]
    assert "frozen" not in live["meta"]
    snapshot(changed, "2027-W06", root, force=True)
    assert (out / "data.js").read_text() != frozen_js


def test_cli_snapshot(tmp_path, capsys):
    data_dir = tmp_path / "data"
    shutil.copytree("data", data_dir)
    args = [
        "snapshot",
        "2027-W06",
        "--data",
        str(data_dir),
        "--lectures",
        str(tmp_path / "lec"),
    ]
    assert main(args) == 0
    assert (tmp_path / "lec" / "2027-W06" / "index.html").exists()
    assert main(args) == 1
    assert "nothing written" in capsys.readouterr().err
    assert main(["snapshot", "2027-6", "--lectures", str(tmp_path / "lec")]) == 1


@needs_browser
def test_frozen_copy_opens_from_file_and_is_listed(tmp_path):
    root = tmp_path / "lectures"
    snapshot(DATA, "2027-W06", root)
    dom = chromium("--dump-dom", (root / "2027-W06" / "index.html").as_uri())
    assert "Frozen copy for course week 2027-W06" in dom
    assert (
        f"{len(DATA['results'])}</span> results" in dom
    )  # the page rendered from its own data.js
    build(DATA, tmp_path / "site", lectures=root)
    live = chromium(
        "--dump-dom", (tmp_path / "site" / "changelog.html").as_uri()
    )  # listed under Changelog
    assert 'href="lectures/2027-W06/index.html"' in live
    assert "Frozen copies for lectures" in live
