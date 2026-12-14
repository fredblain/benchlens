"""P7c.6: the open data download (site/data/), its round trip and its links."""

import json
import re

from test_page import DATA, chromium, needs_browser

from landscape.build import build
from landscape.export import CSV_NAME, JSON_NAME, read_csv
from landscape.schema import Benchmark, Family, Model, Result, Scaffold


def built(tmp_path):
    build(DATA, tmp_path / "site")
    return tmp_path / "site"


def key(r: Result) -> str:
    return json.dumps(r.model_dump(mode="json"), sort_keys=True)


def test_download_validates_against_the_schema(tmp_path):
    doc = json.loads((built(tmp_path) / "data" / JSON_NAME).read_text())
    for name, cls in [("results", Result), ("models", Model), ("scaffolds", Scaffold),
                      ("benchmarks", Benchmark), ("families", Family)]:  # fmt: skip
        rows = [cls.model_validate(x) for x in doc[name]]
        assert len(rows) == len(DATA[name]), name
    assert sorted(
        map(key, (Result.model_validate(x) for x in doc["results"]))
    ) == sorted(map(key, DATA["results"]))
    assert any(b.get("explainer") for b in doc["benchmarks"])  # explainers travel
    assert (
        doc["licence"]["name"] == "CC BY 4.0"
        and doc["as_of"] in doc["licence"]["attribution"]
    )
    hosts = {
        str(r.source_url).split("/")[2].removeprefix("www.") for r in DATA["results"]
    }
    assert {c["host"] for c in doc["credits"]} == hosts
    assert sum(c["rows"] for c in doc["credits"]) == len(DATA["results"])


def test_every_csv_row_round_trips_to_the_same_result(tmp_path):
    text = (built(tmp_path) / "data" / CSV_NAME).read_text(encoding="utf-8")
    back = read_csv(text)
    assert len(back) == len(DATA["results"])
    assert sorted(map(key, back)) == sorted(map(key, DATA["results"]))
    header = text.splitlines()[0].split(",")
    assert header[: len(Result.model_fields)] == list(Result.model_fields)
    assert header[-3:] == ["model_name", "scaffold_name", "benchmark_name"]


def test_download_excludes_what_is_not_reviewed_data(tmp_path):
    doc = json.loads((built(tmp_path) / "data" / JSON_NAME).read_text())
    assert set(doc) == {"schema_version", "as_of", "licence", "credits", "results",
                        "models", "scaffolds", "benchmarks", "families"}  # fmt: skip
    assert "access" not in doc and "snapshot" not in json.dumps(doc["licence"])


@needs_browser
def test_page_links_both_files(tmp_path):
    site = built(tmp_path)
    for page, holder in (
        ("sources.html", "download"),
        ("method.html", "download-line"),
    ):
        dom = chromium(
            "--virtual-time-budget=3000", "--dump-dom", (site / page).as_uri()
        )
        part = dom.split(f'id="{holder}"')[1].split("</p>")[0]
        files = re.findall(r'href="data/([^"]+)"', part)
        assert sorted(files) == sorted([CSV_NAME, JSON_NAME]), page
        assert all((site / "data" / f).is_file() for f in files)
        assert "CC BY 4.0" in part, page
