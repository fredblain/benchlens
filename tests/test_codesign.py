import json
from types import SimpleNamespace

from landscape.parse import codesign

PAGE = {
    "meta": {"generated": "2026-10-19"},
    "models": [
        {"id": "opus-5", "name": "opus-5", "org": "Anthropic"},
        {"id": "qwen3.8-27b", "name": "qwen3.8-27b", "org": "Qwen"},
    ],
    "overall": {"opus-5": {"strict": 0.661}, "qwen3.8-27b": {"strict": 0.644}},
}


def test_overall_strict_rows_with_the_vendors_own_marked_self():
    source = SimpleNamespace(homepage="https://codesignbench.github.io/", url="x")
    raws = codesign.parse(json.dumps(PAGE).encode(), source, "2026-12-08")
    assert [(r.model, r.fields["score"], r.fields["reported_by"]) for r in raws] == [
        ("opus-5", 66.1, "maintainer"),
        ("qwen3.8-27b", 64.4, "self"),
    ]
    assert {(r.scaffold, r.fields["effort"]) for r in raws} == {("Claude Code", "low")}
