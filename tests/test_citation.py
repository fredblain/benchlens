"""CITATION.cff (P8.3): GitHub's "Cite this repository" reads this file."""

import tomllib
from pathlib import Path

import yaml

CFF = yaml.safe_load(Path("CITATION.cff").read_text())


def test_has_the_fields_cff_requires():
    assert CFF["cff-version"] == "1.2.0"
    for key in ("message", "title", "authors"):
        assert CFF[key], key


def test_cites_the_data_under_its_licence():
    assert CFF["type"] == "dataset"
    # LICENSE-DATA; the code's licence (MIT) is named in the abstract
    assert CFF["license"] == "CC-BY-4.0"
    assert "MIT" in CFF["abstract"] and "CC BY 4.0" in CFF["abstract"]


def test_matches_the_package_and_the_live_page():
    project = tomllib.loads(Path("pyproject.toml").read_text())["project"]
    assert CFF["version"] == project["version"]
    assert CFF["url"] == "https://fredblain.github.io/res/benchlens/"  # D10
    assert CFF["repository-code"] == "https://github.com/fredblain/benchlens"


def test_author_has_an_orcid():
    (author,) = CFF["authors"]
    assert author["family-names"] == "Blain"
    assert author["orcid"].startswith("https://orcid.org/")
