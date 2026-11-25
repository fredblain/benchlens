"""The next-steps links (P4.8): what is collected, and how failures are reported. Offline."""

from pathlib import Path

from landscape.links import check, panel_links, runtime_links
from landscape.schema import load_and_validate

DATA = load_and_validate(Path("data"), Path("sources.yaml"))[0]


def test_every_kind_of_link_is_collected():
    where = panel_links(DATA)
    r1 = next(m for m in DATA["models"] if m.id == "deepseek-r1")
    assert "https://ollama.com/library/deepseek-r1:671b" in where
    assert [x["url"] for x in runtime_links(r1)] == [
        "https://ollama.com/library/deepseek-r1:671b",
        "https://huggingface.co/deepseek-ai/DeepSeek-R1",
    ]
    for a in DATA["access"]:
        assert str(a.docs_url) in where and str(a.source_url) in where
    for s in DATA["scaffolds"]:
        if s.docs_url:
            assert str(s.docs_url) in where


def test_check_reports_only_failures():
    codes = {
        "https://a.example/": 200,
        "https://b.example/": 404,
        "https://c.example/": "timed out",
    }
    assert check(codes, fetch=codes.get) == {
        "https://b.example/": 404,
        "https://c.example/": "timed out",
    }
