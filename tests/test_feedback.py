"""P8.4: the "This number is wrong" issue form and the links to it."""

from pathlib import Path

import yaml

from landscape.build import REPO_URL, REPORT_URL, footer, site_data
from landscape.schema import load_and_validate

FORMS = Path(".github/ISSUE_TEMPLATE")
FORM = yaml.safe_load((FORMS / "wrong-number.yml").read_text())
FIELDS = {f["id"]: f for f in FORM["body"] if "id" in f}
FORM_IDS = set(FIELDS)


def test_form_asks_for_the_source():
    assert FORM["name"] == "This number is wrong" and FORM["title"]
    required = {
        i for i, f in FIELDS.items() if f.get("validations", {}).get("required")
    }
    assert {"system", "benchmark", "shown", "source", "where"} <= required
    assert {"correct", "notes"}.isdisjoint(required)
    assert FIELDS["where"]["type"] == "textarea"


def test_form_url_is_the_one_the_page_uses():
    assert REPORT_URL == f"{REPO_URL}/issues/new?template=wrong-number.yml"
    assert REPORT_URL.endswith(next(FORMS.glob("wrong-number.yml")).name)
    assert f'href="{REPORT_URL}">Report it on GitHub' in footer({"as_of": "2026-11-30"})
    data = load_and_validate(Path("data"), Path("sources.yaml"))[0]
    assert site_data(data)["meta"]["report_url"] == REPORT_URL


def test_other_issues_stay_open_and_prs_point_to_the_form():
    assert yaml.safe_load((FORMS / "config.yml").read_text())["blank_issues_enabled"]
    assert REPORT_URL in Path(".github/pull_request_template.md").read_text()
