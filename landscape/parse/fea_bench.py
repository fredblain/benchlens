"""FEA-Bench leaderboards.json -> Raw rows (Lite and full splits).

The FEA-Bench site uses the SWE-bench template: one JSON file with boards "Lite"
(200 tasks) and "Test" (the full 1,401). A row's name is "<harness> + <model>";
the model is also in its "Model:" tag, which is used. The paper's baselines (RAG
with BM25 retrieval, Agentless) were run by the FEA-Bench team; later rows are
submissions.
"""

import json

SPLITS = {"Lite": "lite", "Test": "full"}
MAINTAINER_HARNESSES = {"RAG", "Agentless", "Agentless Lite"}


def parse(content: bytes, source, fetched: str) -> list:
    from landscape.parse import Raw

    raws = []
    for board in json.loads(content)["leaderboards"]:
        split = SPLITS.get(board["name"])
        if not split:
            continue
        for r in board["results"]:
            tagged = [
                t.split(":", 1)[1].strip()
                for t in r.get("tags", [])
                if t.startswith("Model:")
            ]
            model = tagged if len(tagged) > 1 else (tagged[0] if tagged else r["name"])
            harness = (
                r["name"].split(" + ")[0].strip() if " + " in r["name"] else r["name"]
            )
            fields = {
                "benchmark_id": "fea-bench",
                "benchmark_version": "unversioned",
                "split": split,
                "metric": "resolve_rate",
                "score": float(r["resolved"]),
                "reported_by": "maintainer"
                if harness in MAINTAINER_HARNESSES
                else "self",
                "source_url": str(source.homepage or source.url),
                "source_type": "leaderboard",
                "date_reported": r["date"][:10],
                "date_fetched": fetched,
            }
            raws.append(Raw(model, fields, scaffold=harness))
    return raws
