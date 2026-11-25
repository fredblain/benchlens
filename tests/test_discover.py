import json
from pathlib import Path

import yaml

from landscape.cli import main
from landscape.discover import add_to_inbox, parse_items, recent
from landscape.schema import load_sources

RSS = b"""<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>New coding agent benchmark</title><link>https://example.org/a</link>
<guid>a</guid><pubDate>Mon, 24 Nov 2026 10:00:00 +0000</pubDate></item>
<item><title>Company picnic</title><link>https://example.org/b</link><guid>b</guid></item>
</channel></rss>"""

ATOM = b"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom">
<entry><id>tag:x,1</id><title>Release v2</title><link href="https://example.org/r2"/>
<updated>2026-11-20T00:00:00Z</updated></entry></feed>"""

COMMITS = json.dumps(
    [
        {
            "sha": "abc123",
            "html_url": "https://github.com/x/y/commit/abc123",
            "commit": {
                "message": "Add new results\n\nmore",
                "author": {"date": "2026-11-21T09:00:00Z"},
            },
        }
    ]
).encode()


def test_parse_rss_atom_and_commits():
    rss = parse_items(RSS)
    assert [(i.id, i.date) for i in rss] == [("a", "2026-11-24"), ("b", "")]
    assert parse_items(ATOM)[0].link == "https://example.org/r2"
    assert parse_items(COMMITS)[0].title == "Add new results"


def test_repo_feed_patterns_are_valid():
    sources, errors = load_sources(Path(__file__).parents[1] / "sources.yaml")
    assert errors == []
    openai = next(s for s in sources if s.id == "openai-news")
    assert "category:(Research" in openai.match


def test_discover_lists_new_then_nothing(server, tmp_path, capsys):
    site = tmp_path / "site"
    (site / "news.xml").write_bytes(RSS)
    (site / "commits.json").write_bytes(COMMITS)
    feed = {"kind": "feed", "benchmarks": [], "trust": "primary"}
    sources = tmp_path / "sources.yaml"
    sources.write_text(
        yaml.safe_dump(
            [
                {
                    **feed,
                    "id": "news",
                    "name": "News",
                    "method": "rss",
                    "url": f"{server}/news.xml",
                    "match": "benchmark",
                },
                {
                    **feed,
                    "id": "commits",
                    "name": "Commits",
                    "method": "json-api",
                    "url": f"{server}/commits.json",
                },
            ]
        )
    )
    args = [
        "discover",
        "--sources",
        str(sources),
        "--state",
        str(tmp_path / "seen.json"),
        "--out",
        str(tmp_path / "out.md"),
    ]

    args += ["--first-run-days", "100000"]  # the fixtures are dated 2026
    assert main(args) == 0
    first = capsys.readouterr().out
    assert "New coding agent benchmark" in first and "Company picnic" not in first
    assert "Add new results" in first and "2 new, 0 feeds failed" in first
    inbox = (tmp_path / "out.md").read_text()
    assert "### news (1 new)" in inbox

    assert main(args) == 0
    assert "0 new, 0 feeds failed" in capsys.readouterr().out
    assert (tmp_path / "out.md").read_text() == inbox  # nothing new: inbox untouched


def test_first_run_window_drops_old_and_undated_items():
    items = parse_items(RSS)  # one dated 2026-11-24, one undated
    assert [i.id for i in recent(items, "2026-11-01")] == ["a"]
    assert recent(items, "2026-12-01") == []


def test_inbox_puts_newest_run_first(tmp_path):
    inbox = tmp_path / "inbox.md"
    [item] = parse_items(ATOM)
    add_to_inbox(inbox, "2026-11-20", {"feed": [item]})
    add_to_inbox(inbox, "2026-11-25", {"feed": [item]})
    text = inbox.read_text()
    assert text.index("Run of 2026-11-25") < text.index("Run of 2026-11-20")
    assert text.count("# To look at") == 1


def test_match_sees_categories():
    rss = b"""<rss version="2.0"><channel>
<item><title>Quarterly update</title><guid>r</guid><category>Research</category></item>
<item><title>How X uses ChatGPT</title><guid>s</guid></item>
</channel></rss>"""
    research, story = parse_items(rss)
    assert research.categories == ("Research",) and story.categories == ()
    assert "category:Research" in research.text()
