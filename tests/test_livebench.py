from types import SimpleNamespace

from landscape.parse import livebench

TABLE = b"""model,long_agentic,coding
claude-fable-5.2,82.9,79.2
gpt-6-astra,74.7,87.5
new-model,10.0,
"""


def test_coding_column_only_with_release_date_and_effort():
    source = SimpleNamespace(
        url="https://livebench.ai/data/20261106/table.csv",
        homepage="https://livebench.ai/",
    )
    raws = livebench.parse(TABLE, source, "2026-12-09")
    assert [(r.model, r.fields["score"], r.fields["effort"]) for r in raws] == [
        ("claude-fable-5.2", 79.2, "xhigh"),
        ("gpt-6-astra", 87.5, "highest supported"),
    ]  # the model with no coding score is left out
    assert {r.fields["date_reported"] for r in raws} == {"2026-11-06"}
    assert {r.scaffold for r in raws} == {"LiveBench harness"}
