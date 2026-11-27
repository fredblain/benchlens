"""SWE-bench leaderboards.json -> Raw rows for the Verified board."""

import json


def parse(content: bytes, source, fetched: str) -> list:
    from landscape.parse import Raw

    board = next(
        lb for lb in json.loads(content)["leaderboards"] if lb["name"] == "Verified"
    )
    raws = []
    for r in board["results"]:
        tagged = [
            t.split(":", 1)[1].strip()
            for t in r.get("tags", [])
            if t.startswith("Model:")
        ]
        if len(tagged) > 1:
            model = tagged
        else:
            model = tagged[0] if tagged else (r.get("model_display") or r["name"])
        version = r.get("mini-swe-agent_version")
        fields = {
            "benchmark_id": "swe-bench-verified",
            "benchmark_version": "unversioned",
            "metric": "resolve_rate",
            "score": float(r["resolved"]),
            "effort": r.get("reasoning_effort") or None,
            # bash-only rows are run by the SWE-bench team; others are submissions (D2)
            "reported_by": "maintainer" if version else "self",
            "source_url": str(source.homepage or source.url),
            "source_type": "leaderboard",
            "date_reported": r["date"][:10],
            "date_fetched": fetched,
            "locator": f'"Verified" board, entry "{r["name"]}"'
            + (f" (folder {r['folder']})" if r.get("folder") else ""),
        }
        if version:  # 1.x and 2.x are "not necessarily comparable": separate scaffolds
            raws.append(
                Raw(
                    model,
                    fields,
                    scaffold_id=f"mini-swe-agent-v{version.split('.')[0]}",
                )
            )
        else:
            raws.append(Raw(model, fields, scaffold=r.get("agent") or r["name"]))
    return raws
