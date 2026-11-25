"""The page renders every section from the data, opened from file:// (P4.3)."""

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from landscape.build import build
from landscape.schema import load_and_validate

CANDIDATES = [
    os.environ.get("CHROMIUM", ""),
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("chromium") or "",
    shutil.which("google-chrome") or "",
]
BROWSER = next((c for c in CANDIDATES if c and Path(c).exists()), None)


@pytest.mark.skipif(
    BROWSER is None, reason="no Chromium or Chrome found (set CHROMIUM)"
)
def test_every_section_renders_from_data(tmp_path):
    data = load_and_validate(Path("data"), Path("sources.yaml"))[0]
    build(data, tmp_path / "site")
    dom = subprocess.run(
        [
            BROWSER,
            "--headless",
            "--disable-gpu",
            "--dump-dom",
            (tmp_path / "site" / "index.html").as_uri(),
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    ).stdout
    summary = re.search(r'id="summary">(.*?)</p>', dom).group(1)
    assert "Data as of <b>" in summary and f"{len(data['results'])} results" in summary
    preset = data["watchlist"].presets[data["watchlist"].default_preset].models
    expected = sum(1 for r in data["results"] if r.model_id in preset)
    body = dom.split('id="results-body"')[1].split("</table>")[0]
    assert body.count("<tr>") - 1 == expected  # minus the header row
    assert dom.count('class="entry"') == len(data["benchmarks"])
    sources = dom.split('id="source-list"')[1].split("</ul>")[0]
    assert sources.count("<li>") == len(data["sources"])
    assert "No published changes yet." in dom
